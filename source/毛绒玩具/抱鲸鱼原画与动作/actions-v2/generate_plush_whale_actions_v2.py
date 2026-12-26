#!/usr/bin/env python3
"""生成小乐抱鲸鱼的分层动作预演（二版）。

说明：
- 动作来源为同目录 action-plan.json；
- 唯一形象底稿是 CH-PROP-ARK-55-03；
- 使用 layers-v1 的 19 张真实 RGBA 图层逐层合成，不再用单张原画做 2.5D 网格变形；
- pet_whale 使用 petting-underlay-v1 的补底与动作右手，按腕部渐变弯曲；
- sleepy/pet_whale 按 ParamEyeOpen 切换 blink-v1 的睁、半闭、闭眼层；
- 本脚本仍不绑定 Live2D，不在客户端运行，也不修改任何生产分层。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from collections import deque
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
PLUSH = HERE.parent
PLAN = HERE / "action-plan.json"
SOURCE = PLUSH.parents[2] / "玩具/毛绒玩具/xiaojingtong-plush-whale-idle-01.png"
LAYERS_DIR = PLUSH / "layers-v1"
BLINK_DIR = PLUSH / "blink-v1"
UNDERLAY_DIR = PLUSH / "petting-underlay-v1"
REVIEW_DIR = HERE / "review"

PREVIEW_SIZE = (520, 780)
PREVIEW_FPS = 10
PAPER = (243, 236, 224)
FONT_REGULAR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_FALLBACK = "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf"

IDENTITY = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def close(a: float, b: float, tolerance: float = 1e-7) -> bool:
    return abs(a - b) <= tolerance


# ---- 2×3 仿射矩阵：(a, b, tx, d, e, ty)，p' = (a*x + b*y + tx, d*x + e*y + ty) ----


def compose(first: tuple, second: tuple) -> tuple:
    a0, b0, c0, d0, e0, f0 = first
    a1, b1, c1, d1, e1, f1 = second
    return (
        a0 * a1 + b0 * d1,
        a0 * b1 + b0 * e1,
        a0 * c1 + b0 * f1 + c0,
        d0 * a1 + e0 * d1,
        d0 * b1 + e0 * e1,
        d0 * c1 + e0 * f1 + f0,
    )


def inverse(matrix: tuple) -> tuple:
    a, b, c, d, e, f = matrix
    det = a * e - b * d
    if abs(det) < 1e-12:
        raise ZeroDivisionError("不可逆的变形矩阵")
    ia = e / det
    ib = -b / det
    ic = -d / det
    ie = a / det
    return (ia, ib, -(ia * c + ib * f), ic, ie, -(ic * c + ie * f))


def apply_affine(matrix: tuple, x: float, y: float) -> tuple[float, float]:
    a, b, c, d, e, f = matrix
    return a * x + b * y + c, d * x + e * y + f


def is_identity(matrix: tuple) -> bool:
    return all(close(a, b) for a, b in zip(matrix, IDENTITY))


def local_matrix(pivot: tuple[float, float], translate, rotate_deg: float, scale) -> tuple:
    sx, sy = scale
    angle = math.radians(rotate_deg)
    cosine, sine = math.cos(angle), math.sin(angle)
    a = cosine * sx
    b = -sine * sy
    d = sine * sx
    e = cosine * sy
    px, py = pivot
    tx, ty = translate
    return (
        a,
        b,
        px + tx - (a * px + b * py),
        d,
        e,
        py + ty - (d * px + e * py),
    )


def smoothstep(u: float) -> float:
    return u * u * (3.0 - 2.0 * u)


def interpolate(keys: list, t: float, easing: str = "smoothstep"):
    if not keys:
        raise ValueError("空关键帧")
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for index in range(len(keys) - 1):
        t0, v0 = keys[index]
        t1, v1 = keys[index + 1]
        if t0 <= t <= t1:
            if t1 == t0:
                return v0
            u = (t - t0) / (t1 - t0)
            if easing == "linear":
                factor = u
            elif easing == "sine":
                factor = 0.5 - 0.5 * math.cos(math.pi * u)
            else:
                factor = smoothstep(u)
            if isinstance(v0, (list, tuple)):
                return [a + (b - a) * factor for a, b in zip(v0, v1)]
            return v0 + (v1 - v0) * factor
    return keys[-1][1]


def track_value(action: dict, target: str, prop: str, t: float, default=0.0):
    for track in action["tracks"]:
        if track["target"] == target and track["property"] == prop:
            return interpolate(track["keys"], t, track.get("easing", "smoothstep"))
    return default


# ---- 图层资源 ----


class Sprite:
    __slots__ = ("image", "origin")

    def __init__(self, image: Image.Image, origin: tuple[int, int]):
        self.image = image
        self.origin = origin


def crop_sprite(image: Image.Image, pad: int = 4) -> Sprite:
    bbox = image.getchannel("A").getbbox()
    if bbox is None:
        raise ValueError("图层没有可见像素")
    x0, y0, x1, y1 = bbox
    width, height = image.size
    x0 = max(0, x0 - pad)
    y0 = max(0, y0 - pad)
    x1 = min(width, x1 + pad)
    y1 = min(height, y1 + pad)
    return Sprite(image.crop((x0, y0, x1, y1)), (x0, y0))


def build_background_fill(background: Image.Image) -> Image.Image:
    """在角色洞下方推补低分辨率纸面/场景颜色，供小幅位移露边时使用。

    背景层本身在角色轮廓处透明。这里只把洞内像素推补成周围纸面、网架和软垫的
    延展颜色；静止时原角色层会完全盖住它，运动露边时避免露出透明洞。
    使用纯 Pillow，不依赖 numpy。
    """
    width, height = background.size
    small_w = max(2, width // 8)
    small_h = max(2, height // 8)
    small = background.resize((small_w, small_h), Image.Resampling.BOX)
    pixels = small.load()
    known = bytearray(small_w * small_h)
    colors = [[0, 0, 0] for _ in range(small_w * small_h)]
    paper = [243, 235, 223]

    known_values = []
    for y in range(small_h):
        for x in range(small_w):
            red, green, blue, alpha = pixels[x, y]
            index = y * small_w + x
            if alpha > 8:
                known[index] = 1
                colors[index] = [red, green, blue]
                known_values.append((red, green, blue))
    if known_values:
        paper = [
            round(sum(v[channel] for v in known_values) / len(known_values))
            for channel in range(3)
        ]

    queue = deque()
    for y in range(small_h):
        for x in range(small_w):
            if known[y * small_w + x]:
                queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        index = y * small_w + x
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if not (0 <= nx < small_w and 0 <= ny < small_h):
                continue
            neighbor = ny * small_w + nx
            if known[neighbor]:
                continue
            total = [0, 0, 0]
            count = 0
            for ax, ay in ((nx - 1, ny), (nx + 1, ny), (nx, ny - 1), (nx, ny + 1)):
                if 0 <= ax < small_w and 0 <= ay < small_h:
                    other = ay * small_w + ax
                    if known[other]:
                        other_color = colors[other]
                        total[0] += other_color[0]
                        total[1] += other_color[1]
                        total[2] += other_color[2]
                        count += 1
            if count:
                known[neighbor] = 1
                colors[neighbor] = [
                    round(total[0] / count),
                    round(total[1] / count),
                    round(total[2] / count),
                ]
                queue.append((nx, ny))

    for index in range(small_w * small_h):
        if not known[index]:
            colors[index] = list(paper)

    fill_small = Image.new("RGB", (small_w, small_h))
    fill_small.putdata([tuple(value) for value in colors])
    fill_small = fill_small.filter(ImageFilter.GaussianBlur(1.1))
    fill_rgb = fill_small.resize((width, height), Image.Resampling.BICUBIC)
    # 补回纸面细纹：取原画左上角干净纸面，提取高频层并镜像铺满。
    with Image.open(SOURCE) as source:
        patch = source.convert("RGB").crop((40, 40, 552, 552))
    soft = patch.filter(ImageFilter.GaussianBlur(6))
    detail = ImageEnhance.Contrast(
        ImageChops.subtract(patch, soft, scale=1.0, offset=128)
    ).enhance(0.75)
    texture = Image.new("RGB", (width, height))
    tile_width, tile_height = detail.size
    for row, top in enumerate(range(0, height, tile_height)):
        for column, left in enumerate(range(0, width, tile_width)):
            tile = detail
            if column % 2:
                tile = ImageOps.mirror(tile)
            if row % 2:
                tile = ImageOps.flip(tile)
            texture.paste(tile, (left, top))
    fill_rgb = ImageChops.add(fill_rgb, texture, scale=1.0, offset=-128)
    fill = fill_rgb.convert("RGBA")
    fill.putalpha(255)
    return fill


def warp_hand(hand: Image.Image, angle: float, dy: float) -> Image.Image:
    """与 petting-underlay-v1 相同的腕部固定渐变；手只绕腕转动并向指尖渐变下移。"""
    pivot = (1020, 1300)
    box = (840, 1220, 1180, 1470)
    x = pivot[0] - box[0]
    y = pivot[1] - box[1]
    width, height = hand.size

    def source_point(px: float, py: float) -> tuple[float, float]:
        amount = max(0.0, min(1.0, (245.0 - px) / 67.0))
        amount *= amount * (3.0 - 2.0 * amount)
        theta = math.radians(angle * amount)
        cosine, sine = math.cos(theta), math.sin(theta)
        dx, offset_y = px - x, py - y - dy * amount
        return (x + cosine * dx + sine * offset_y, y - sine * dx + cosine * offset_y)

    step = 10
    mesh = []
    for left in range(0, width, step):
        right = min(left + step, width)
        quad = tuple(
            value
            for px, py in ((left, 0), (left, height), (right, height), (right, 0))
            for value in source_point(px, py)
        )
        mesh.append(((left, 0, right, height), quad))
    return hand.transform(
        hand.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC
    )


class Renderer:
    def __init__(self, plan: dict, layers_dir: Path, blink_dir: Path, underlay_dir: Path):
        self.plan = plan
        self.layers_dir = layers_dir
        self.blink_dir = blink_dir
        self.underlay_dir = underlay_dir
        self.pivots = plan["pivots"]
        self.regions = plan["regions"]
        self.parents = {name: spec.get("parent") for name, spec in self.regions.items()}
        self.layer_region = {}
        for region, spec in self.regions.items():
            if spec.get("kind") != "leaf":
                continue
            for layer_id in spec.get("layers", []):
                self.layer_region[layer_id] = region

        self.layers_manifest = load_json(layers_dir / "manifest.json")
        self.layer_order = [layer["id"] for layer in self.layers_manifest["layers"]]
        records = {layer["id"]: layer for layer in self.layers_manifest["layers"]}

        self.background = Image.open(layers_dir / records["background"]["file"]).convert("RGBA")
        if self.background.size != tuple(plan["source_art"]["size_wh"]):
            raise ValueError("背景层尺寸与动作计划不一致")
        self.fill = build_background_fill(self.background)

        self.sprites: dict[str, Sprite] = {}
        for layer_id in self.layer_order:
            if layer_id == "background":
                continue
            path = layers_dir / records[layer_id]["file"]
            with Image.open(path) as image:
                self.sprites[layer_id] = crop_sprite(image.convert("RGBA"))

        blink_manifest = load_json(blink_dir / "manifest.json")
        self.eye_sprites: dict[str, dict[str, Sprite]] = {}
        for eye_id in ("eye-screen-right", "eye-screen-left"):
            self.eye_sprites[eye_id] = {"open": self.sprites[eye_id]}
            for state in ("half", "closed"):
                path = blink_dir / blink_manifest["eyes"][eye_id][state]["file"]
                with Image.open(path) as image:
                    self.eye_sprites[eye_id][state] = crop_sprite(image.convert("RGBA"))

        underlay_manifest = load_json(underlay_dir / "manifest.json")
        with Image.open(underlay_dir / underlay_manifest["underlay"]["file"]) as image:
            self.underlay = crop_sprite(image.convert("RGBA"))
        with Image.open(underlay_dir / underlay_manifest["motion_hand"]["file"]) as image:
            motion = image.convert("RGBA")
        self.motion_hand_box = tuple(underlay_manifest["guide_crop_xyxy"])
        self.motion_hand = motion.crop(self.motion_hand_box)

        self.eye_state_thresholds = plan["layer_preview"]["eye_state_thresholds"]
        self.hand_config = plan["layer_preview"]["hand_underlay"]

        self.upper_layer_ids = [
            layer_id
            for layer_id in self.layer_order
            if layer_id != "background"
            and self.layer_region.get(layer_id)
            and self._region_under_upper(self.layer_region[layer_id])
        ]
        self.static_layer_ids = [
            layer_id
            for layer_id in self.layer_order
            if layer_id != "background" and layer_id not in self.upper_layer_ids
        ]
        static_base = self._build_base()
        for layer_id in self.static_layer_ids:
            sprite = self.sprites[layer_id]
            static_base.alpha_composite(sprite.image, dest=sprite.origin)
        self.static_base = static_base

    def _build_base(self) -> Image.Image:
        """背景外用背景层，角色轮廓内部较深处用原画像素作为临时补底。

        真实补层只覆盖已经交付的手下区域；其他相邻图层在相对位移时仍可能出现
        细缝。这里只在角色轮廓向内收缩一段后的内部，用原画颜色作临时遮挡底：
        外部露边仍显示推补纸面，内部细缝则不会露出白纸。它不替代正式补绘。
        """
        base = self.fill.copy()
        base.alpha_composite(self.background)
        background_alpha = self.background.getchannel("A")
        silhouette = background_alpha.point(lambda value: 255 if value == 0 else 0)
        width, height = silhouette.size
        small_w, small_h = max(2, width // 4), max(2, height // 4)
        eroded = silhouette.resize((small_w, small_h), Image.Resampling.BOX)
        eroded = eroded.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MinFilter(9))
        eroded = eroded.resize((width, height), Image.Resampling.BICUBIC)
        eroded = eroded.filter(ImageFilter.GaussianBlur(6))
        with Image.open(SOURCE) as source:
            source_rgb = source.convert("RGB")
        merged = Image.composite(source_rgb, base.convert("RGB"), eroded)
        return merged.convert("RGBA")

    def _region_under_upper(self, region: str) -> bool:
        seen = set()
        current = region
        while current and current not in seen:
            if current == "upper_body":
                return True
            seen.add(current)
            current = self.parents.get(current)
        return False

    def local_matrices_at(self, action: dict, t: float) -> dict[str, tuple]:
        values: dict[str, dict[str, object]] = {name: {} for name in self.regions}
        for track in action["tracks"]:
            target = track["target"]
            if target not in self.regions:
                continue
            # 画面右手的动作由补底与腕部渐变单独处理，不进入通用层矩阵。
            if target == self.hand_config["original_hand_layer"]:
                continue
            if track.get("preview", True) is False:
                continue
            values[target][track["property"]] = interpolate(
                track["keys"], t, track.get("easing", "smoothstep")
            )
        local: dict[str, tuple] = {}
        for name, spec in self.regions.items():
            item = values.get(name, {})
            pivot_name = spec.get("pivot")
            pivot = self.pivots.get(pivot_name, [0.0, 0.0]) if pivot_name else [0.0, 0.0]
            local[name] = local_matrix(
                (pivot[0], pivot[1]),
                item.get("translate", [0.0, 0.0]),
                float(item.get("rotate", 0.0)),
                item.get("scale", [1.0, 1.0]),
            )
        return local

    def totals_from_local(self, local: dict[str, tuple]) -> dict[str, tuple]:
        total: dict[str, tuple] = {}

        def resolve(name: str) -> tuple:
            if name in total:
                return total[name]
            parent = self.parents.get(name)
            total[name] = local[name] if parent is None else compose(resolve(parent), local[name])
            return total[name]

        for name in self.regions:
            resolve(name)
        return total

    def group_from_local(self, local: dict[str, tuple]) -> dict[str, tuple]:
        """计算相对 upper_body 的层矩阵；upper_body 自身由整组一起应用。"""
        group: dict[str, tuple] = {"upper_body": IDENTITY}

        def resolve(name: str) -> tuple:
            if name in group:
                return group[name]
            parent = self.parents.get(name)
            if parent == "upper_body":
                group[name] = local[name]
            elif parent:
                group[name] = compose(resolve(parent), local[name])
            else:
                group[name] = local[name]
            return group[name]

        for name in self.regions:
            if self._region_under_upper(name):
                resolve(name)
        return group

    def eye_states_at(self, action: dict, t: float) -> dict[str, str]:
        thresholds = self.eye_state_thresholds
        states = {}
        for eye_id, param in (
            ("eye-screen-right", "ParamEyeROpen"),
            ("eye-screen-left", "ParamEyeLOpen"),
        ):
            value = float(track_value(action, param, "value", t, 1.0))
            if value >= thresholds["open_min"]:
                states[eye_id] = "open"
            elif value >= thresholds["closed_below"]:
                states[eye_id] = "half"
            else:
                states[eye_id] = "closed"
        return states

    def hand_state_at(self, action: dict, t: float) -> tuple[str, float, float]:
        if action["id"] != self.hand_config["action"]:
            return "original", 0.0, 0.0
        translate = track_value(action, "hand-screen-right", "translate", t, [0.0, 0.0])
        rotate = float(track_value(action, "hand-screen-right", "rotate", t, 0.0))
        dx = float(translate[0])
        dy = float(translate[1])
        if abs(dx) > 1e-6:
            raise ValueError("petting-underlay-v1 的腕部渐变只支持竖向位移")
        epsilon = float(self.hand_config["rest_epsilon"])
        if max(abs(rotate), abs(dy)) <= epsilon:
            return "original", 0.0, 0.0
        return "underlay", rotate, dy

    def _composite(self, canvas: Image.Image, sprite: Sprite, matrix: tuple) -> None:
        width, height = canvas.size
        if is_identity(matrix):
            canvas.alpha_composite(sprite.image, dest=sprite.origin)
            return

        ox, oy = sprite.origin
        sw, sh = sprite.image.size
        corners = [(ox, oy), (ox + sw, oy), (ox + sw, oy + sh), (ox, oy + sh)]
        mapped = [apply_affine(matrix, x, y) for x, y in corners]
        left = max(0, math.floor(min(x for x, _ in mapped)) - 2)
        top = max(0, math.floor(min(y for _, y in mapped)) - 2)
        right = min(width, math.ceil(max(x for x, _ in mapped)) + 2)
        bottom = min(height, math.ceil(max(y for _, y in mapped)) + 2)
        if right <= left or bottom <= top:
            return

        inv = inverse(matrix)
        ia, ib, ic, id_, ie, if_ = inv
        coefficients = (
            ia,
            ib,
            ic + ia * left + ib * top - ox,
            id_,
            ie,
            if_ + id_ * left + ie * top - oy,
        )
        transformed = sprite.image.transform(
            (right - left, bottom - top),
            Image.Transform.AFFINE,
            coefficients,
            resample=Image.Resampling.BICUBIC,
        )
        canvas.alpha_composite(transformed, dest=(left, top))

    def render(self, action: dict, t: float) -> Image.Image:
        local = self.local_matrices_at(action, t)
        matrices = self.totals_from_local(local)
        group = self.group_from_local(local)
        eye_states = self.eye_states_at(action, t)
        hand_mode, hand_rotate, hand_dy = self.hand_state_at(action, t)

        group_canvas = Image.new("RGBA", self.static_base.size, (0, 0, 0, 0))
        for layer_id in self.layer_order:
            if layer_id not in self.upper_layer_ids:
                continue
            if layer_id == self.hand_config["original_hand_layer"]:
                if hand_mode == "underlay":
                    self._composite(group_canvas, self.underlay, IDENTITY)
                    warped_sprite = Sprite(
                        warp_hand(self.motion_hand, hand_rotate, hand_dy),
                        (self.motion_hand_box[0], self.motion_hand_box[1]),
                    )
                    self._composite(group_canvas, warped_sprite, IDENTITY)
                else:
                    self._composite(
                        group_canvas,
                        self.sprites[layer_id],
                        group[self.layer_region[layer_id]],
                    )
                continue
            if layer_id in self.eye_sprites:
                sprite = self.eye_sprites[layer_id][eye_states[layer_id]]
                self._composite(group_canvas, sprite, group["head"])
                continue
            region = self.layer_region.get(layer_id)
            matrix = group[region] if region else IDENTITY
            self._composite(group_canvas, self.sprites[layer_id], matrix)

        # 先把上体各层在静止坐标中合成为一组，再对整组做 upper_body 变换，
        # 避免相邻硬边图层被分别重采样而在接缝处露出纸面底色。
        group_sprite = crop_sprite(group_canvas, pad=4)
        canvas = self.static_base.copy()
        self._composite(canvas, group_sprite, matrices["upper_body"])
        return canvas


# ---- 预演与校对图 ----


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    if os.name == "nt":
        windows_fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        return ImageFont.truetype(windows_fonts / ("msyhbd.ttc" if bold else "msyh.ttc"), size)
    path = FONT_BOLD if bold else FONT_REGULAR
    try:
        return ImageFont.truetype(path, size, index=2)
    except OSError:
        return ImageFont.truetype(FONT_FALLBACK, size)


def add_action_label(frame: Image.Image, action: dict) -> Image.Image:
    overlay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = load_font(17, bold=True)
    note_font = load_font(13, bold=False)
    mode = "循环" if action["loop"] else "单次"
    text = f"{action['title']} · {action['duration_s']:.1f} s · {mode}"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    note = action.get("preview_note_short") or ""
    note_bbox = draw.textbbox((0, 0), note, font=note_font) if note else None
    note_height = (note_bbox[3] - note_bbox[1] + 8) if note_bbox else 0
    box_width = max(text_width, (note_bbox[2] - note_bbox[0]) if note_bbox else 0)
    left, top = 12, 12
    right = left + box_width + 22
    bottom = top + text_height + 18 + note_height
    draw.rounded_rectangle(
        (left, top, right, bottom),
        radius=10,
        fill=(255, 251, 242, 232),
        outline=(188, 176, 160, 220),
        width=1,
    )
    draw.text((left + 11 - bbox[0], top + 8 - bbox[1]), text, font=font, fill=(54, 64, 72, 255))
    if note_bbox:
        draw.text(
            (left + 11 - note_bbox[0], top + 8 + text_height + 8 - note_bbox[1]),
            note,
            font=note_font,
            fill=(122, 104, 84, 255),
        )
    return Image.alpha_composite(frame.convert("RGBA"), overlay).convert("RGB")


def preview_times(action: dict, fps: int) -> list[float]:
    count = round(action["duration_s"] * fps)
    if action["loop"]:
        return [round(index / fps, 6) for index in range(count)]
    return [round(index / fps, 6) for index in range(count + 1)]


def quantize_frames(frames: list[Image.Image]) -> list[Image.Image]:
    palette = frames[0].quantize(
        colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    return [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]


def render_action(
    renderer: Renderer,
    action: dict,
    output_path: Path,
    fps: int,
) -> tuple[dict, dict[float, Image.Image]]:
    times = preview_times(action, fps)
    key_times = {round(value, 6) for value in action.get("key_poses_s", [])}
    frames = []
    key_full: dict[float, Image.Image] = {}
    eye_counts: dict[str, int] = {}
    hand_counts: dict[str, int] = {}
    for t in times:
        raw = renderer.render(action, t)
        if raw.getchannel("A").getextrema() != (255, 255):
            raise ValueError(f"{action['id']} t={t:.2f} 出现透明洞")
        states = renderer.eye_states_at(action, t)
        for state in states.values():
            eye_counts[state] = eye_counts.get(state, 0) + 1
        hand_mode, _, _ = renderer.hand_state_at(action, t)
        hand_counts[hand_mode] = hand_counts.get(hand_mode, 0) + 1
        if round(t, 6) in key_times:
            key_full[round(t, 6)] = raw.copy()
        preview = raw.resize(PREVIEW_SIZE, Image.Resampling.LANCZOS).convert("RGB")
        frames.append(add_action_label(preview, action))
    quantized = quantize_frames(frames)
    quantized[0].save(
        output_path,
        save_all=True,
        append_images=quantized[1:],
        duration=round(1000 / fps),
        optimize=True,
        **({"loop": 0} if action["loop"] else {}),
    )
    summary = {
        "id": action["id"],
        "file": f"review/{output_path.name}",
        "rendered_frames": len(frames),
        "fps": fps,
        "eye_states": eye_counts,
        "hand_modes": hand_counts,
    }
    with Image.open(output_path) as gif:
        summary["gif_frames"] = gif.n_frames
        duration_ms = 0
        for index in range(gif.n_frames):
            gif.seek(index)
            duration_ms += int(gif.info.get("duration", 0))
    summary["duration_ms"] = duration_ms
    return summary, key_full


def draw_key_pose_sheet(
    renderer: Renderer,
    plan: dict,
    actions: list[dict],
    key_frames: dict[str, dict[float, Image.Image]],
    output_path: Path,
) -> None:
    actions = [action for action in actions if action.get("preview")]
    cell_width, cell_height = 260, 390
    gap = 12
    margin = 24
    header_height = 112
    row_label_height = 30
    row_gap = 16
    row_height = row_label_height + cell_height + row_gap
    width = margin * 2 + 4 * cell_width + 3 * gap
    height = header_height + row_height * len(actions) + 88
    image = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(image)
    title_font = load_font(32, bold=True)
    subtitle_font = load_font(16)
    row_font = load_font(21, bold=True)
    time_font = load_font(14, bold=True)
    footer_font = load_font(14)

    draw.text((margin, 26), "小乐抱鲸鱼 · 分层动作关键姿势", font=title_font, fill=(36, 52, 63))
    draw.text(
        (margin, 74),
        "真实图层合成：右手遮挡补底、腕部弯曲与眼睑开合；口型与 Live2D 绑定未包含。",
        font=subtitle_font,
        fill=(107, 122, 134),
    )

    for row_index, action in enumerate(actions):
        row_top = header_height + row_index * row_height
        mode = "循环" if action["loop"] else "单次"
        draw.text(
            (margin, row_top),
            f"{action['title']} · {action['duration_s']:.1f} s · {mode}",
            font=row_font,
            fill=(36, 52, 63),
        )
        for column, key_time in enumerate(action.get("key_poses_s", [])):
            x = margin + column * (cell_width + gap)
            y = row_top + row_label_height
            raw = key_frames.get(action["id"], {}).get(round(key_time, 6))
            if raw is None:
                draw.rectangle((x, y, x + cell_width - 1, y + cell_height - 1), outline=(198, 192, 181), width=1)
                draw.text((x + 20, y + 20), "未渲染", font=subtitle_font, fill=(107, 122, 134))
                continue
            preview = raw.resize(PREVIEW_SIZE, Image.Resampling.LANCZOS).convert("RGB")
            image.paste(preview.resize((cell_width, cell_height), Image.Resampling.LANCZOS), (x, y))
            draw.rectangle((x, y, x + cell_width - 1, y + cell_height - 1), outline=(198, 192, 181), width=1)
            states = renderer.eye_states_at(action, key_time)
            hand_mode, _, _ = renderer.hand_state_at(action, key_time)
            shape = "睁" if all(v == "open" for v in states.values()) else (
                "半闭" if any(v == "half" for v in states.values()) else "闭眼"
            )
            hand = "补底手" if hand_mode == "underlay" else "原手"
            label = f"t={key_time:.1f}s · {shape} · {hand}"
            bbox = draw.textbbox((0, 0), label, font=time_font)
            label_width = bbox[2] - bbox[0]
            label_height = bbox[3] - bbox[1]
            box_left, box_top = x + 8, y + cell_height - label_height - 20
            draw.rounded_rectangle(
                (box_left, box_top, box_left + label_width + 14, box_top + label_height + 10),
                radius=6,
                fill=(255, 251, 242),
                outline=(190, 180, 165),
                width=1,
            )
            draw.text(
                (box_left + 7 - bbox[0], box_top + 4 - bbox[1]),
                label,
                font=time_font,
                fill=(54, 64, 72),
            )

    footer_top = header_height + row_height * len(actions) + 8
    draw.text(
        (margin, footer_top),
        "来源：CH-PROP-ARK-55-03 · layers-v1 · blink-v1 · petting-underlay-v1",
        font=footer_font,
        fill=(107, 122, 134),
    )
    draw.text(
        (margin, footer_top + 26),
        "抚摸玩偶使用右手遮挡补底与腕部渐变；左手和右袖保持固定，左臂分节与挥手仍待制作。",
        font=footer_font,
        fill=(107, 122, 134),
    )
    draw.text(
        (margin, footer_top + 52),
        "困倦打盹使用真实睁、半闭、闭眼图层；张口哈欠、嘴型与视线仍仅保留参数轨道。",
        font=footer_font,
        fill=(107, 122, 134),
    )
    image.save(output_path, optimize=True)


def draw_detail_sheet(
    title: str,
    subtitle: str,
    footer: str,
    panels: list[tuple[str, Image.Image]],
    output_path: Path,
    panel_size: tuple[int, int] = (640, 500),
) -> None:
    margin = 24
    gap = 16
    header_height = 104
    label_height = 34
    footer_height = 54
    columns = 2
    rows = math.ceil(len(panels) / columns)
    width = margin * 2 + columns * panel_size[0] + (columns - 1) * gap
    height = header_height + rows * (panel_size[1] + label_height) + (rows - 1) * gap + footer_height
    image = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(image)
    title_font = load_font(30, bold=True)
    subtitle_font = load_font(15)
    label_font = load_font(16, bold=True)
    footer_font = load_font(14)
    draw.text((margin, 22), title, font=title_font, fill=(36, 52, 63))
    draw.text((margin, 68), subtitle, font=subtitle_font, fill=(107, 122, 134))
    for index, (label, panel) in enumerate(panels):
        row, column = divmod(index, columns)
        x = margin + column * (panel_size[0] + gap)
        y = header_height + row * (panel_size[1] + label_height + gap)
        image.paste(panel.resize(panel_size, Image.Resampling.LANCZOS), (x, y))
        draw.rectangle((x, y, x + panel_size[0] - 1, y + panel_size[1] - 1), outline=(198, 192, 181), width=1)
        bbox = draw.textbbox((0, 0), label, font=label_font)
        draw.text(
            (x + (panel_size[0] - (bbox[2] - bbox[0])) // 2, y + panel_size[1] + 6),
            label,
            font=label_font,
            fill=(54, 64, 72),
        )
    footer_top = height - footer_height + 10
    draw.text((margin, footer_top), footer, font=footer_font, fill=(107, 122, 134))
    image.save(output_path, optimize=True)


def build_hand_detail(renderer: Renderer, pet_action: dict, key_frames: dict[float, Image.Image], output_path: Path) -> None:
    crop = (800, 1180, 1220, 1510)
    panels = []
    labels = {0.0: "0.0 s  原手静止", 0.7: "0.7 s  压低：+4.5°、+5 px", 1.4: "1.4 s  抬起：−2.0°、−2 px", 2.3: "2.3 s  回落中并眨眼"}
    for t in pet_action["key_poses_s"]:
        frame = key_frames.get(round(t, 6))
        if frame is None:
            continue
        hand_mode, rotate, dy = renderer.hand_state_at(pet_action, t)
        if hand_mode == "underlay":
            label = f"{t:.1f} s  补底手：{rotate:+.1f}°、{dy:+.1f} px"
        else:
            label = f"{t:.1f} s  原手静止"
        panels.append((label, frame.crop(crop)))
    draw_detail_sheet(
        "小乐抱鲸鱼 · 右手遮挡补底与腕部弯曲",
        "裁剪原图 x 800–1220、y 1180–1510 后放大；用于实看袖口固定、指尖渐变的接触与遮挡。",
        "静止极位使用首版原手并隐藏补底；进入抚摸后以动作右手替换原手。左袖、左手的相对动作未包含。",
        panels,
        output_path,
    )


def build_eye_detail(renderer: Renderer, sleepy_action: dict, key_frames: dict[float, Image.Image], output_path: Path) -> None:
    crop = (620, 560, 1000, 840)
    panels = []
    for t in sleepy_action["key_poses_s"]:
        frame = key_frames.get(round(t, 6))
        if frame is None:
            continue
        states = renderer.eye_states_at(sleepy_action, t)
        state = states["eye-screen-left"]
        label = {"open": "睁眼", "half": "半闭", "closed": "闭眼"}[state]
        panels.append((f"{t:.1f} s  {label}", frame.crop(crop)))
    draw_detail_sheet(
        "小乐困倦打盹 · 真实眼睑开合",
        "裁剪原图 x 620–1000、y 560–840 后放大；用于实看睁眼、半闭、闭眼和回睁的真实补层。",
        "口型、张口哈欠与视线没有嘴型分层，只保留参数轨道；此图不替代 Live2D 绑定或客户端验收。",
        panels,
        output_path,
    )


def check_rest(renderer: Renderer, action: dict, t: float, source: Image.Image) -> dict:
    frame = renderer.render(action, t)
    difference = ImageChops.difference(frame.convert("RGB"), source.convert("RGB"))
    bbox = difference.getbbox()
    return {
        "action": action["id"],
        "t": t,
        "identical": bbox is None,
        "diff_bbox": list(bbox) if bbox else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--review-dir", type=Path, default=REVIEW_DIR)
    parser.add_argument("--still", nargs=3, metavar=("ACTION", "TIME", "OUTPUT"))
    parser.add_argument("--no-sheets", action="store_true")
    args = parser.parse_args()

    plan = load_json(args.plan)
    expected_source = plan["source_art"]["sha256"]
    if sha256_file(SOURCE) != expected_source:
        raise SystemExit("原画 SHA-256 与动作计划不一致")
    if sha256_file(LAYERS_DIR / "manifest.json") != plan["layer_interface"]["manifest_sha256"]:
        raise SystemExit("layers-v1 清单 SHA-256 与动作计划不一致")
    if sha256_file(LAYERS_DIR / "manifest.json") != plan["layer_preview"]["layers_manifest_sha256"]:
        raise SystemExit("layers-v1 清单 SHA-256 与二版分层元数据不一致")
    if sha256_file(BLINK_DIR / "manifest.json") != plan["layer_preview"]["blink_manifest_sha256"]:
        raise SystemExit("blink-v1 清单 SHA-256 与动作计划不一致")
    if sha256_file(UNDERLAY_DIR / "manifest.json") != plan["layer_preview"]["underlay_manifest_sha256"]:
        raise SystemExit("petting-underlay-v1 清单 SHA-256 与动作计划不一致")

    with Image.open(SOURCE) as image:
        source = image.convert("RGB")
        if image.size != tuple(plan["source_art"]["size_wh"]):
            raise SystemExit("原画尺寸与动作计划不一致")

    renderer = Renderer(plan, LAYERS_DIR, BLINK_DIR, UNDERLAY_DIR)

    if args.still:
        action_id, time_text, output_text = args.still
        action = next(a for a in plan["actions"] if a["id"] == action_id)
        frame = renderer.render(action, float(time_text))
        frame.convert("RGB").save(output_text)
        print(f"saved still: {output_text}")
        return

    args.review_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "generator": "generate_plush_whale_actions_v2.py",
        "plan_sha256": sha256_file(args.plan),
        "source_sha256": expected_source,
        "layers_manifest_sha256": sha256_file(LAYERS_DIR / "manifest.json"),
        "blink_manifest_sha256": sha256_file(BLINK_DIR / "manifest.json"),
        "underlay_manifest_sha256": sha256_file(UNDERLAY_DIR / "manifest.json"),
        "rest_checks": [],
        "actions": [],
    }
    for action, t in ((next(a for a in plan["actions"] if a["id"] == "pet_whale"), 0.0),
                      (next(a for a in plan["actions"] if a["id"] == "sleepy"), 6.0)):
        report["rest_checks"].append(check_rest(renderer, action, t, source))

    key_frames: dict[str, dict[float, Image.Image]] = {}
    for action in plan["actions"]:
        if not action.get("preview"):
            continue
        summary, action_keys = render_action(
            renderer, action, args.review_dir / Path(action["preview_file"]).name, int(action["fps"])
        )
        report["actions"].append(summary)
        key_frames[action["id"]] = action_keys

    if not args.no_sheets:
        draw_key_pose_sheet(
            renderer,
            plan,
            plan["actions"],
            key_frames,
            args.review_dir / "key-poses-v2.png",
        )
        pet_action = next(a for a in plan["actions"] if a["id"] == "pet_whale")
        sleepy_action = next(a for a in plan["actions"] if a["id"] == "sleepy")
        build_hand_detail(renderer, pet_action, key_frames["pet_whale"], args.review_dir / "hand-detail-v2.png")
        build_eye_detail(renderer, sleepy_action, key_frames["sleepy"], args.review_dir / "eye-detail-v2.png")

    (args.review_dir / "render-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report["actions"], ensure_ascii=False, indent=2))
    for check in report["rest_checks"]:
        print(check)


if __name__ == "__main__":
    main()
