#!/usr/bin/env python3
"""生成歌本精修页的读谱、抬眼与无声哼唱 2.5D 预演。

底稿是 tjtg75 精修歌本页 b9ecb8c（原候选仍保留作对照）；嘴型使用 tmnbs1 的 half/closed 全幅局部层；
读谱、抬眼与哼唱的动作轨道在 action-plan.json。预演只做无声动作，
不引入音乐或歌词，不是 Live2D 绑定或客户端成品。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
DEFAULT_PLAN = HERE / "action-plan.json"
DEFAULT_REVIEW = HERE / "review"
PREVIEW_SIZE = (520, 780)
PREVIEW_SCALE = 0.3125
PREVIEW_FPS = 10
PAPER = (250, 247, 240)
FONT_REGULAR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_FALLBACK = "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf"
FONT_INDEX = 2


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def ellipse_mask(
    size: tuple[int, int],
    center: tuple[float, float],
    radius: tuple[float, float],
    feather: float = 0.0,
    supersample: int = 4,
) -> Image.Image:
    width, height = size
    big = Image.new("L", (width * supersample, height * supersample), 0)
    draw = ImageDraw.Draw(big)
    cx, cy = center
    rx, ry = radius
    draw.ellipse(
        (
            (cx - rx) * supersample,
            (cy - ry) * supersample,
            (cx + rx) * supersample,
            (cy + ry) * supersample,
        ),
        fill=255,
    )
    mask = big.resize((width, height), Image.Resampling.LANCZOS)
    if feather > 0:
        mask = mask.filter(ImageFilter.GaussianBlur(feather))
    return mask


def load_source(plan: dict, package_dir: Path, size: tuple[int, int]) -> Image.Image:
    source_path = (package_dir / plan["source"]["file"]).resolve()
    if not source_path.exists():
        raise SystemExit(f"找不到歌本底稿：{source_path}")
    if sha256_file(source_path) != plan["source"]["sha256"]:
        raise SystemExit("歌本底稿 SHA-256 与动作计划不一致")
    with Image.open(source_path) as image:
        full = image.convert("RGB")
    if list(full.size) != list(plan["source"]["size_wh"]):
        raise SystemExit(f"歌本底稿尺寸异常：{full.size}")
    return full.resize(size, Image.Resampling.LANCZOS)


def load_mouth(plan: dict, package_dir: Path, size: tuple[int, int]) -> dict:
    spec = plan["mouth_layers"]
    manifest_path = (package_dir / spec["manifest"]).resolve()
    if not manifest_path.exists():
        raise SystemExit(f"找不到嘴型清单：{manifest_path}")
    if sha256_file(manifest_path) != spec["manifest_sha256"]:
        raise SystemExit("嘴型清单 SHA-256 与动作计划不一致")
    manifest = load_json(manifest_path)
    mouth_source_sha = manifest.get("source", {}).get("sha256")
    if mouth_source_sha != plan["source"]["sha256"]:
        # 换源场景：嘴型清单建立在原候选上；只有当前底图由精修页替换了书页、
        # 而书页差异不与嘴部编辑区相交时才允许沿用。
        refined = plan.get("refined_page", {})
        if (
            not refined
            or mouth_source_sha != refined.get("original_sha256")
            or plan["source"]["sha256"] != refined.get("sha256")
        ):
            raise SystemExit("嘴型清单的底稿与动作计划不一致")
        original_path = (package_dir / refined.get("original_file", "")).resolve()
        refined_path = (package_dir / plan["source"]["file"]).resolve()
        if not original_path.exists() or not refined_path.exists():
            raise SystemExit("换源对照图缺失，无法确认嘴型层对位")
        with Image.open(original_path) as original_image, Image.open(refined_path) as refined_image:
            diff_bbox = ImageChops.difference(
                original_image.convert("RGB"), refined_image.convert("RGB")
            ).getbbox()
        changed_bbox = tuple(refined.get("changed_bbox_xyxy", []))
        mouth_bbox = tuple(manifest.get("edit", {}).get("bbox_xyxy", []))
        if (
            diff_bbox != changed_bbox
            or not mouth_bbox
            or (
                diff_bbox[0] < mouth_bbox[2]
                and diff_bbox[2] > mouth_bbox[0]
                and diff_bbox[1] < mouth_bbox[3]
                and diff_bbox[3] > mouth_bbox[1]
            )
        ):
            raise SystemExit("精修差异超出书页或与嘴部编辑区相交，嘴型层不可直接沿用")
    if manifest.get("task") != spec.get("task"):
        raise SystemExit("嘴型清单任务号与动作计划不一致")
    layers: dict[str, Image.Image] = {}
    for state in ("half", "closed"):
        path = (manifest_path.parent / manifest["states"][state]["file"]).resolve()
        if not path.exists():
            raise SystemExit(f"找不到嘴型层：{path}")
        expected = manifest["states"][state]["sha256"]
        if expected != spec.get(f"{state}_sha256"):
            raise SystemExit("动作计划与嘴型清单的层哈希不一致")
        if sha256_file(path) != expected:
            raise SystemExit(f"嘴型层文件哈希不符：{path}")
        with Image.open(path) as image:
            layers[state] = image.convert("RGBA").resize(size, Image.Resampling.LANCZOS)
    return layers


def build_masks(plan: dict, size: tuple[int, int]) -> dict[str, Image.Image]:
    scale = size[0] / plan["source"]["size_wh"][0]
    masks: dict[str, Image.Image] = {}
    for name, spec in plan["masks"].items():
        if spec.get("kind") != "ellipse":
            raise SystemExit(f"未知遮罩类型：{name}")
        center = (spec["center_xy"][0] * scale, spec["center_xy"][1] * scale)
        radius = (spec["radius_xy"][0] * scale, spec["radius_xy"][1] * scale)
        feather = spec.get("feather_px", 0.0) * scale
        masks[name] = ellipse_mask(size, center, radius, feather)
    return masks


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


def ease(u: float, easing: str) -> float:
    if easing == "linear":
        return u
    if easing == "sine":
        return 0.5 - 0.5 * math.cos(math.pi * u)
    return u * u * (3.0 - 2.0 * u)


def interpolate(keys: list, t: float, easing: str):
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
            u = ease((t - t0) / (t1 - t0), easing)
            if isinstance(v0, (list, tuple)):
                return [a + (b - a) * u for a, b in zip(v0, v1)]
            return v0 + (v1 - v0) * u
    return keys[-1][1]


class Renderer:
    def __init__(
        self,
        plan: dict,
        source: Image.Image,
        masks: dict[str, Image.Image],
        size: tuple[int, int],
        mouth_layers: dict[str, Image.Image],
        grid_step: int = 20,
    ):
        self.plan = plan
        self.source = source
        self.masks = masks
        self.size = size
        self.mouth_layers = mouth_layers
        self.scale = size[0] / plan["source"]["size_wh"][0]
        if abs(self.scale - size[1] / plan["source"]["size_wh"][1]) > 1e-9:
            raise SystemExit("预览尺寸与原画宽高比不一致")
        self.regions = plan["regions"]
        self.pivots = plan["pivots"]
        self.parents = {name: spec.get("parent") for name, spec in self.regions.items()}
        self.leaf_regions = sorted(masks)
        self.mouth_open_min = plan["mouth_layers"]["preview_thresholds"]["open_min"]
        self.mouth_half_min = plan["mouth_layers"]["preview_thresholds"]["half_min"]

        width, height = size
        nx = max(1, round(width / grid_step))
        ny = max(1, round(height / grid_step))
        self.xs = [round(index * width / nx) for index in range(nx + 1)]
        self.ys = [round(index * height / ny) for index in range(ny + 1)]
        self.nodes = []
        for y in self.ys:
            for x in self.xs:
                sample_x = min(width - 1, max(0, round(x)))
                sample_y = min(height - 1, max(0, round(y)))
                weights = []
                total = 0.0
                for region in self.leaf_regions:
                    weight = masks[region].getpixel((sample_x, sample_y)) / 255.0
                    if weight > 0.0005:
                        weights.append((region, weight))
                        total += weight
                if total > 1.0:
                    weights = [(region, weight / total) for region, weight in weights]
                self.nodes.append((float(x), float(y), weights))

    def matrices_at(self, action: dict, t: float) -> dict[str, tuple]:
        values: dict[str, dict[str, object]] = {name: {} for name in self.regions}
        for track in action["tracks"]:
            if track.get("preview", True) is False:
                continue
            target = track["target"]
            if target in self.regions:
                values[target][track["property"]] = interpolate(
                    track["keys"], t, track.get("easing", "smoothstep")
                )
        local: dict[str, tuple] = {}
        for name, spec in self.regions.items():
            item = values.get(name, {})
            pivot_full = (
                self.pivots.get(spec.get("pivot"), [0.0, 0.0])
                if spec.get("pivot")
                else [0.0, 0.0]
            )
            # 动作计划的 pivot 与位移是全幅像素，预览坐标必须一起乘 scale。
            pivot = (pivot_full[0] * self.scale, pivot_full[1] * self.scale)
            translate_full = item.get("translate", [0.0, 0.0])
            translate = [component * self.scale for component in translate_full]
            local[name] = local_matrix(
                pivot,
                translate,
                float(item.get("rotate", 0.0)),
                item.get("scale", [1.0, 1.0]),
            )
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

    def mouth_state(self, action: dict, t: float) -> str:
        value = 0.0
        for track in action["tracks"]:
            if track["target"] == "ParamMouthOpenY":
                value = float(
                    interpolate(track["keys"], t, track.get("easing", "smoothstep"))
                )
                break
        if value >= self.mouth_open_min:
            return "open"
        if value >= self.mouth_half_min:
            return "half"
        return "closed"

    def render(self, action: dict, t: float) -> Image.Image:
        total = self.matrices_at(action, t)
        inverses = {region: inverse(total[region]) for region in self.leaf_regions}
        width, height = self.size
        source_nodes = []
        for x, y, weights in self.nodes:
            source_x, source_y = x, y
            for region, weight in weights:
                mapped_x, mapped_y = apply_affine(inverses[region], x, y)
                source_x += weight * (mapped_x - x)
                source_y += weight * (mapped_y - y)
            source_nodes.append(
                (
                    min(width - 1.0, max(0.0, source_x)),
                    min(height - 1.0, max(0.0, source_y)),
                )
            )
        mesh = []
        nx = len(self.xs) - 1
        ny = len(self.ys) - 1
        for iy in range(ny):
            row = iy * (nx + 1)
            row_next = (iy + 1) * (nx + 1)
            y0, y1 = self.ys[iy], self.ys[iy + 1]
            for ix in range(nx):
                x0, x1 = self.xs[ix], self.xs[ix + 1]
                nw = source_nodes[row + ix]
                sw = source_nodes[row_next + ix]
                se = source_nodes[row_next + ix + 1]
                ne = source_nodes[row + ix + 1]
                quad = (nw[0], nw[1], sw[0], sw[1], se[0], se[1], ne[0], ne[1])
                mesh.append(((x0, y0, x1, y1), quad))
        frame = self.source.transform(
            (width, height),
            Image.Transform.MESH,
            mesh,
            resample=Image.Resampling.BILINEAR,
            fillcolor=PAPER,
        )
        state = self.mouth_state(action, t)
        if state != "open":
            layer = self.mouth_layers.get(state)
            if layer is not None:
                # 嘴型层和原图同坐标；嘴部随 head 的总变换贴回。
                head_inverse = inverse(total["head"])
                frame_rgba = frame.convert("RGBA")
                warped_mouth = layer.transform(
                    (width, height),
                    Image.Transform.AFFINE,
                    head_inverse,
                    resample=Image.Resampling.BICUBIC,
                    fillcolor=(0, 0, 0, 0),
                )
                frame_rgba.alpha_composite(warped_mouth)
                frame = frame_rgba.convert("RGB")
        return frame


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_REGULAR
    try:
        return ImageFont.truetype(path, size, index=FONT_INDEX)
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
    note = action.get("preview_note_short") or "无声预演 · 2.5D · 口型随参数开合"
    note_bbox = draw.textbbox((0, 0), note, font=note_font)
    note_height = note_bbox[3] - note_bbox[1] + 8
    box_width = max(text_width, note_bbox[2] - note_bbox[0])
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
    palette = frames[0].quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    return [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]


def render_action(render_at, action: dict, output_path: Path, key_pose_store: dict, fps: int) -> dict:
    times = preview_times(action, fps)
    key_times = {round(value, 6) for value in action.get("key_poses_s", [])}
    frames = []
    raw_key_frames = {}
    for t in times:
        raw = render_at(action, t)
        raw_key = round(t, 6)
        if raw_key in key_times:
            raw_key_frames[raw_key] = raw.copy()
        frames.append(add_action_label(raw, action))
    quantized = quantize_frames(frames)
    quantized[0].save(
        output_path,
        save_all=True,
        append_images=quantized[1:],
        duration=round(1000 / fps),
        loop=0,
        optimize=True,
    )
    key_pose_store[action["id"]] = raw_key_frames
    return {
        "action": action["id"],
        "file": output_path.name,
        "frames": len(frames),
        "fps": fps,
        "duration_s": round(len(frames) / fps, 6),
    }


def draw_key_pose_sheet(plan: dict, key_pose_store: dict, output_path: Path) -> None:
    preview_actions = [action for action in plan["actions"] if action["preview"]]
    cell_width, cell_height = 240, 360
    gap = 12
    margin = 24
    header_height = 110
    row_label_height = 30
    row_gap = 16
    row_height = row_label_height + cell_height + row_gap
    width = margin * 2 + 4 * cell_width + 3 * gap
    height = header_height + row_height * len(preview_actions) + 86
    image = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(image)
    title_font = load_font(34, bold=True)
    subtitle_font = load_font(17)
    row_font = load_font(22, bold=True)
    time_font = load_font(14, bold=True)
    footer_font = load_font(15)

    draw.text((margin, 26), "小鲸童歌本 · 读谱、抬眼与哼唱关键姿势", font=title_font, fill=(36, 52, 63))
    draw.text(
        (margin, 76),
        "2.5D 预演：嘴型用 tmnbs1 半闭/闭合局部层，视线与表情以参数轨道交付；没有音乐或歌词。",
        font=subtitle_font,
        fill=(107, 122, 134),
    )
    for row_index, action in enumerate(preview_actions):
        row_top = header_height + row_index * row_height
        mode = "循环" if action["loop"] else "单次"
        draw.text(
            (margin, row_top),
            f"{action['title']} · {action['duration_s']:.1f} s · {mode}",
            font=row_font,
            fill=(36, 52, 63),
        )
        frames = key_pose_store.get(action["id"], {})
        for column, key_time in enumerate(action.get("key_poses_s", [])):
            x = margin + column * (cell_width + gap)
            y = row_top + row_label_height
            frame = frames.get(round(key_time, 6))
            if frame is None:
                placeholder = Image.new("RGB", (cell_width, cell_height), (245, 242, 235))
                image.paste(placeholder, (x, y))
                draw.text((x + 20, y + 20), "未渲染", font=subtitle_font, fill=(107, 122, 134))
            else:
                image.paste(frame.resize((cell_width, cell_height), Image.Resampling.LANCZOS), (x, y))
            draw.rectangle((x, y, x + cell_width - 1, y + cell_height - 1), outline=(198, 192, 181), width=1)
            label = f"t = {key_time:.1f} s"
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
    footer_top = header_height + row_height * len(preview_actions) + 8
    draw.text(
        (margin, footer_top),
        "底稿 精修歌本页 b9ecb8c · 嘴型层 tmnbs1（bbd280a）· 动作：低头读谱、抬眼、轻轻哼唱",
        font=footer_font,
        fill=(107, 122, 134),
    )
    draw.text(
        (margin, footer_top + 24),
        "读谱与抬眼的视线只交参数轨道；预演没有移动瞳孔或眨眼替换，也没有音乐或歌词。",
        font=footer_font,
        fill=(107, 122, 134),
    )
    draw.text(
        (margin, footer_top + 48),
        "本图不是 Live2D 绑定、客户端播放或用户最终审美确认；原候选与精修页来源均保留。",
        font=footer_font,
        fill=(107, 122, 134),
    )
    image.save(output_path, optimize=True)


def draw_mouth_check(render_at, plan: dict, output_path: Path) -> None:
    actions = {action["id"]: action for action in plan["actions"]}
    samples = (
        ("张口 · 待机", actions["reading"], 0.0),
        ("闭合 · 读谱", actions["reading"], 2.0),
        ("半闭 · 抬眼过渡", actions["look_up"], 1.1),
        ("张口 · 哼唱", actions["singing"], 1.2),
    )
    crop = (150, 55, 300, 225)
    panel_w, panel_h = 420, 476
    margin, gap = 24, 16
    header_h, label_h, footer_h = 96, 36, 44
    width = margin * 2 + 4 * panel_w + 3 * gap
    height = header_h + panel_h + label_h + footer_h
    canvas = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(canvas)
    title_font = load_font(30, bold=True)
    subtitle_font = load_font(16)
    label_font = load_font(19)
    footer_font = load_font(14)
    draw.text((margin, 18), "歌本动作 · 嘴型与头部局部校样", font=title_font, fill=(36, 52, 63))
    draw.text(
        (margin, 60),
        "嘴部 half/closed 来自 tmnbs1；头部与身体由 2.5D 网格变形，视线参数不在预演里移动瞳孔。",
        font=subtitle_font,
        fill=(107, 122, 134),
    )
    for index, (label, action, t_s) in enumerate(samples):
        frame = render_at(action, t_s).crop(crop).resize(
            (panel_w, panel_h), Image.Resampling.LANCZOS
        )
        x = margin + index * (panel_w + gap)
        canvas.paste(frame, (x, header_h))
        draw.rectangle((x, header_h, x + panel_w - 1, header_h + panel_h - 1), outline=(198, 192, 181), width=1)
        draw.text((x + 3, header_h + panel_h + 6), label, font=label_font, fill=(54, 64, 72))
    draw.text(
        (margin, height - 28),
        "面部局部放大；口型阈值 open ≥ 0.5、half ≥ 0.2、closed < 0.2；预演不是 Live2D 绑定。",
        font=footer_font,
        fill=(107, 122, 134),
    )
    canvas.save(output_path, optimize=True)


def render_sequence(render_at, actions: dict, sequence: dict, output_path: Path, fps: int) -> dict:
    frame_specs: list[tuple[dict, float]] = []
    for index, action_id in enumerate(sequence["actions"]):
        action = actions[action_id]
        times = preview_times(action, fps)
        if index < len(sequence["actions"]) - 1:
            times = times[:-1]
        frame_specs.extend((action, t) for t in times)
    label_action = {
        "title": sequence["title"],
        "duration_s": sequence["duration_s"],
        "loop": sequence["loop"],
        "preview_note_short": "无声预演 · 112 帧 · 口型随参数开合",
    }
    frames = [add_action_label(render_at(action, t), label_action) for action, t in frame_specs]
    quantized = quantize_frames(frames)
    quantized[0].save(
        output_path,
        save_all=True,
        append_images=quantized[1:],
        duration=round(1000 / fps),
        loop=0,
        optimize=True,
    )
    return {
        "file": output_path.name,
        "frames": len(frames),
        "fps": fps,
        "duration_s": round(len(frames) / fps, 6),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    parser.add_argument("--output", type=Path, default=DEFAULT_REVIEW)
    parser.add_argument(
        "--only",
        default="",
        help="只生成指定 action id（逗号分隔）；跳过关键姿势、嘴型校样与序列",
    )
    parser.add_argument(
        "--still",
        nargs=3,
        metavar=("ACTION", "TIME", "OUTPUT"),
        help="只渲染某一动作的一个时刻到 PNG（用于调试，无标签）",
    )
    args = parser.parse_args()

    plan = load_json(args.plan)
    source = load_source(plan, HERE, PREVIEW_SIZE)
    mouth_layers = load_mouth(plan, HERE, PREVIEW_SIZE)
    masks = build_masks(plan, PREVIEW_SIZE)
    renderer = Renderer(plan, source, masks, PREVIEW_SIZE, mouth_layers)
    actions = {action["id"]: action for action in plan["actions"]}

    def render_at(action: dict, t: float) -> Image.Image:
        return renderer.render(action, t)

    if args.still:
        action_id, time_text, output_text = args.still
        if action_id not in actions:
            raise SystemExit(f"未知动作：{action_id}")
        frame = render_at(actions[action_id], float(time_text))
        frame.save(Path(output_text))
        print(f"已写入 {output_text}")
        return

    args.output.mkdir(parents=True, exist_ok=True)
    selected = [action for action in plan["actions"] if action["preview"]]
    if args.only:
        wanted = {item.strip() for item in args.only.split(",") if item.strip()}
        selected = [action for action in selected if action["id"] in wanted]
        missing = wanted - {action["id"] for action in selected}
        if missing:
            raise SystemExit(f"这些动作不存在或没有预演：{sorted(missing)}")

    key_pose_store: dict = {}
    for action in selected:
        output_path = args.output / action["preview_file"].split("/")[-1]
        result = render_action(render_at, action, output_path, key_pose_store, PREVIEW_FPS)
        print(f"{action['id']}: {result['frames']} 帧 / {result['duration_s']:.3f} s -> {output_path}")

    if not args.only:
        draw_key_pose_sheet(plan, key_pose_store, args.output / "key-poses.png")
        print(f"关键姿势图 -> {args.output / 'key-poses.png'}")
        draw_mouth_check(render_at, plan, args.output / "mouth-check.png")
        print(f"嘴型与头部校样 -> {args.output / 'mouth-check.png'}")
        result = render_sequence(
            render_at, actions, plan["sequence"], args.output / "read-look-sing.gif", PREVIEW_FPS
        )
        print(
            f"序列：{result['frames']} 帧 / {result['duration_s']:.3f} s -> "
            f"{args.output / 'read-look-sing.gif'}"
        )


if __name__ == "__main__":
    main()
