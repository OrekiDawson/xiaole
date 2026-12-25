#!/usr/bin/env python3
"""生成小鲸童抱鲸鱼表演片段的 2.5D 网格预演、关键姿势图与锚点图。

说明：
- 动作的唯一来源是 action-plan.json；
- 唯一形象底稿是 CH-PROP-ARK-55-03；
- 分层只读沿用 t1oui6 的 layers-v1，用层 alpha 作为软遮罩做分区变形；
- 眨眼只读沿用 tn7n3m 的 blink-v1，按左右眼轨选择 open/half/closed；
- 抚摸玩偶在手掌离开静止位置时接入 tc2xfo 的 petting-underlay-v1 补底与
  动作右手；静止时使用原图原手；
- 本目录只含抚摸玩偶、轻轻抱紧、困倦打盹三条表演片段；
- 预演不改写、不复制生产分层，也不假装已经完成 Live2D 绑定。
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
DEFAULT_PLAN = HERE / "action-plan.json"
DEFAULT_SOURCE = HERE.parent / "xiaojingtong-plush-whale-idle-01.png"
DEFAULT_LAYERS = HERE.parent / "layers-v1"
DEFAULT_BLINK = HERE.parent / "blink-v1"
DEFAULT_UNDERLAY = HERE.parent / "petting-underlay-v1"
DEFAULT_REVIEW = HERE / "review"

PREVIEW_SIZE = (520, 780)
PREVIEW_SCALE = 0.3125
PREVIEW_FPS = 10
EYE_OPEN_THRESHOLD = 0.75
EYE_CLOSED_THRESHOLD = 0.25
# 原画里屏幕左眼是角色右眼，屏幕右眼是角色左眼；本轮左右眼轨数值相同，
# 仍按这个对应关系记录，方便后续做单眼差异。
EYE_PARAM_TO_LAYER = {
    "eye-screen-left": "ParamEyeROpen",
    "eye-screen-right": "ParamEyeLOpen",
}
PAPER = (250, 247, 240)
FONT_REGULAR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_FALLBACK = "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf"

REGION_COLORS = {
    "head": (245, 148, 82),
    "hair": (139, 95, 62),
    "jacket": (72, 121, 198),
    "sleeve-screen-left": (46, 156, 151),
    "sleeve-screen-right": (45, 126, 175),
    "hand-screen-left": (213, 88, 91),
    "hand-screen-right": (232, 128, 64),
    "whale": (75, 162, 113),
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_manifest(layers_dir: Path) -> tuple[dict, str]:
    manifest_path = layers_dir / "manifest.json"
    if not manifest_path.exists():
        raise SystemExit(f"找不到分层清单：{manifest_path}")
    digest = sha256_file(manifest_path)
    return load_json(manifest_path), digest


def check_inputs(plan: dict, source_path: Path, layers_dir: Path, manifest: dict, manifest_digest: str) -> Image.Image:
    source_sha = sha256_file(source_path)
    expected_source = plan["source_art"]["sha256"]
    if source_sha != expected_source:
        raise SystemExit(
            "原画 SHA-256 与动作计划不一致：\n"
            f"  期望 {expected_source}\n  实际 {source_sha}\n  文件 {source_path}"
        )
    expected_manifest = plan["layer_interface"]["manifest_sha256"]
    if manifest_digest != expected_manifest:
        raise SystemExit(
            "分层清单 SHA-256 与动作计划不一致：\n"
            f"  期望 {expected_manifest}\n  实际 {manifest_digest}\n"
            f"  文件 {layers_dir / 'manifest.json'}"
        )
    if manifest.get("source", {}).get("sha256") != expected_source:
        raise SystemExit("分层清单的底稿 SHA-256 与动作计划不一致")
    known_layers = {layer["id"] for layer in manifest["layers"]}
    for region, spec in plan["regions"].items():
        if spec.get("kind") != "leaf":
            continue
        missing = [layer for layer in spec["layers"] if layer not in known_layers]
        if missing:
            raise SystemExit(f"区域 {region} 引用了清单里没有的层：{missing}")

    with Image.open(source_path) as image:
        if image.size != tuple(plan["source_art"]["size_wh"]):
            raise SystemExit(f"原画尺寸不是 {plan['source_art']['size_wh']}，实际 {image.size}")
        source = image.convert("RGB").resize(PREVIEW_SIZE, Image.Resampling.LANCZOS)
    return source


def build_masks(plan: dict, manifest: dict, layers_dir: Path, size: tuple[int, int], blur: float) -> dict[str, Image.Image]:
    layers = {layer["id"]: layer for layer in manifest["layers"]}
    masks: dict[str, Image.Image] = {}
    for region, spec in plan["regions"].items():
        if spec.get("kind") != "leaf":
            continue
        union = None
        for layer_id in spec["layers"]:
            layer_path = layers_dir / layers[layer_id]["file"]
            with Image.open(layer_path) as cut:
                alpha = cut.convert("RGBA").getchannel("A").resize(size, Image.Resampling.LANCZOS)
            union = alpha if union is None else ImageChops.lighter(union, alpha)
        if union is None:
            raise SystemExit(f"区域 {region} 没有可用的层")
        if blur > 0:
            union = union.filter(ImageFilter.GaussianBlur(radius=blur))
        masks[region] = union
    return masks


def load_blink(
    plan: dict,
    blink_dir: Path,
    source_sha: str,
    layer_manifest_digest: str,
    size: tuple[int, int],
) -> tuple[dict, str, dict[tuple[str, str], Image.Image]]:
    manifest_path = blink_dir / "manifest.json"
    if not manifest_path.exists():
        raise SystemExit(f"找不到眨眼补层清单：{manifest_path}")
    digest = sha256_file(manifest_path)
    expected = plan["layer_interface"]["blink_v1"]["manifest_sha256"]
    if digest != expected:
        raise SystemExit(
            "眨眼补层清单 SHA-256 与动作计划不一致：\n"
            f"  期望 {expected}\n  实际 {digest}\n  文件 {manifest_path}"
        )
    blink = load_json(manifest_path)
    if blink.get("source_sha256") != source_sha:
        raise SystemExit("眨眼补层清单的底稿 SHA-256 与原画不一致")
    if blink.get("v1_manifest_sha256") != layer_manifest_digest:
        raise SystemExit("眨眼补层清单引用的首版分层 SHA-256 不一致")

    layers: dict[tuple[str, str], Image.Image] = {}
    for eye_id, states in blink.get("eyes", {}).items():
        for state in ("open", "skin", "half", "closed"):
            info = states.get(state)
            if not info:
                raise SystemExit(f"眨眼补层 {eye_id} 缺少 {state}")
            path = (blink_dir / info["file"]).resolve()
            if not path.exists():
                raise SystemExit(f"眨眼补层文件缺失：{path}")
            if sha256_file(path) != info["sha256"]:
                raise SystemExit(f"眨眼补层文件哈希不符：{path}")
            if state == "skin":
                continue
            with Image.open(path) as image:
                layers[(eye_id, state)] = image.convert("RGBA").resize(
                    size, Image.Resampling.LANCZOS
                )
    for eye_id in ("eye-screen-left", "eye-screen-right"):
        for state in ("open", "half", "closed"):
            if (eye_id, state) not in layers:
                raise SystemExit(f"眨眼补层缺少 {eye_id}/{state}")
    return blink, digest, layers


def load_underlay(
    plan: dict,
    underlay_dir: Path,
    source_sha: str,
    layer_manifest_digest: str,
    size: tuple[int, int],
) -> tuple[dict, str, Image.Image, Image.Image]:
    manifest_path = underlay_dir / "manifest.json"
    if not manifest_path.exists():
        raise SystemExit(f"找不到抚摸遮挡补层清单：{manifest_path}")
    digest = sha256_file(manifest_path)
    expected = plan["underlay"]["manifest_sha256"]
    if digest != expected:
        raise SystemExit(
            "抚摸遮挡补层清单 SHA-256 与动作计划不一致：\n"
            f"  期望 {expected}\n  实际 {digest}\n  文件 {manifest_path}"
        )
    underlay = load_json(manifest_path)
    if underlay.get("source_sha256") != source_sha:
        raise SystemExit("抚摸遮挡补层清单的底稿 SHA-256 与原画不一致")
    if underlay.get("layers_manifest_sha256") != layer_manifest_digest:
        raise SystemExit("抚摸遮挡补层清单引用的首版分层 SHA-256 不一致")
    if underlay.get("original_hand_id") != "hand-screen-right":
        raise SystemExit("抚摸遮挡补层不是挂在 hand-screen-right 下")
    if list(underlay.get("wrist_pivot_xy", [])) != list(plan["pivots"]["wrist_screen_right"]):
        raise SystemExit("抚摸遮挡补层的腕部锚点与动作计划不一致")

    images = {}
    for key, field in (("underlay", "underlay"), ("motion_hand", "motion_hand")):
        info = underlay.get(field, {})
        path = (underlay_dir / info["file"]).resolve()
        if not path.exists():
            raise SystemExit(f"抚摸遮挡补层文件缺失：{path}")
        if sha256_file(path) != info["sha256"]:
            raise SystemExit(f"抚摸遮挡补层文件哈希不符：{path}")
        with Image.open(path) as image:
            images[key] = image.convert("RGBA").resize(size, Image.Resampling.LANCZOS)
    return underlay, digest, images["underlay"], images["motion_hand"]


# ---- 2×3 仿射矩阵：(a, b, tx, d, e, ty)，p' = (a*x + b*y + tx, d*x + e*y + ty) ----
IDENTITY = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0)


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
        grid_step: int = 20,
        eye_layers: dict[tuple[str, str], Image.Image] | None = None,
        hand_overlay: Image.Image | None = None,
        hand_region: str = "hand-screen-right",
    ):
        self.plan = plan
        self.source = source
        self.masks = masks
        self.size = size
        self.eye_layers = eye_layers or {}
        self.hand_overlay = hand_overlay
        self.hand_region = hand_region
        self.scale = size[0] / plan["source_art"]["size_wh"][0]
        if abs(self.scale - size[1] / plan["source_art"]["size_wh"][1]) > 1e-9:
            raise SystemExit("预览尺寸与原画宽高比不一致")
        self.regions = plan["regions"]
        self.pivots = plan["pivots"]
        self.parents = {name: spec.get("parent") for name, spec in self.regions.items()}
        self.leaf_regions = sorted(masks)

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
            # 动作计划里的 pivot 与位移均为全幅像素；渲染在缩小后的预览坐标中，
            # 必须同步乘以 scale，否则旋转/位移会被放大 1/scale 倍。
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

    def eye_states(self, action: dict, t: float) -> dict[str, str]:
        values: dict[str, float] = {}
        for param in ("ParamEyeLOpen", "ParamEyeROpen"):
            value = 1.0
            for track in action["tracks"]:
                if track["target"] == param:
                    value = float(
                        interpolate(track["keys"], t, track.get("easing", "smoothstep"))
                    )
                    break
            values[param] = value
        states: dict[str, str] = {}
        for eye_id, param in EYE_PARAM_TO_LAYER.items():
            value = values.get(param, 1.0)
            if value >= EYE_OPEN_THRESHOLD:
                states[eye_id] = "open"
            elif value <= EYE_CLOSED_THRESHOLD:
                states[eye_id] = "closed"
            else:
                states[eye_id] = "half"
        return states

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
        if self.hand_overlay is not None and self.hand_region in total:
            hand_inverse = inverse(total[self.hand_region])
            frame_rgba = frame.convert("RGBA")
            warped_hand = self.hand_overlay.transform(
                (width, height),
                Image.Transform.AFFINE,
                hand_inverse,
                resample=Image.Resampling.BICUBIC,
                fillcolor=(0, 0, 0, 0),
            )
            frame_rgba.alpha_composite(warped_hand)
            frame = frame_rgba.convert("RGB")
        states = self.eye_states(action, t)
        if self.eye_layers and any(state != "open" for state in states.values()):
            # 头、发、眼沿同一个 head 父级移动；半闭/闭眼层含眼下底色，
            # 用 head 的完整总变换贴回，替换原睁眼区域。
            head_inverse = inverse(total["head"])
            frame_rgba = frame.convert("RGBA")
            for eye_id, state in states.items():
                if state == "open":
                    continue
                eye_layer = self.eye_layers.get((eye_id, state))
                if eye_layer is None:
                    continue
                warped_eye = eye_layer.transform(
                    (width, height),
                    Image.Transform.AFFINE,
                    head_inverse,
                    resample=Image.Resampling.BICUBIC,
                    fillcolor=(0, 0, 0, 0),
                )
                frame_rgba.alpha_composite(warped_eye)
            frame = frame_rgba.convert("RGB")
        return frame


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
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


def add_small_time_label(frame: Image.Image, text: str) -> Image.Image:
    overlay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = load_font(14, bold=True)
    bbox = draw.textbbox((0, 0), text, font=font)
    width = bbox[2] - bbox[0]
    height = bbox[3] - bbox[1]
    left, top = 8, frame.size[1] - height - 22
    draw.rounded_rectangle(
        (left, top, left + width + 16, top + height + 12),
        radius=7,
        fill=(255, 251, 242, 228),
        outline=(190, 180, 165, 200),
        width=1,
    )
    draw.text((left + 8 - bbox[0], top + 5 - bbox[1]), text, font=font, fill=(54, 64, 72, 255))
    return Image.alpha_composite(frame.convert("RGBA"), overlay).convert("RGB")


def preview_times(action: dict, fps: int) -> list[float]:
    count = round(action["duration_s"] * fps)
    if action["loop"]:
        return [round(index / fps, 6) for index in range(count)]
    return [round(index / fps, 6) for index in range(count + 1)]


def quantize_frames(frames: list[Image.Image]) -> list[Image.Image]:
    palette = frames[0].quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    return [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]


def render_action(
    render_at,
    action: dict,
    output_path: Path,
    key_pose_store: dict,
    fps: int,
) -> dict:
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

    draw.text((margin, 26), "小鲸童抱鲸鱼 · 抚摸与困倦表演片段", font=title_font, fill=(36, 52, 63))
    draw.text(
        (margin, 76),
        "2.5D 网格预演：抚摸玩偶接入手下补底与动作右手；轻抱与闭眼困倦沿用 blink-v1 与 v2 轨道。",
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
        "原画 CH-PROP-ARK-55-03 · 分层 layers-v1 + 眨眼 blink-v1 + 手下补底 petting-underlay-v1 · 片段：抚摸玩偶、轻轻抱紧、闭眼困倦",
        font=footer_font,
        fill=(107, 122, 134),
    )
    draw.text(
        (margin, footer_top + 24),
        "挥手未启用；未包含在本包；预演不是 Live2D 绑定或客户端验收。",
        font=footer_font,
        fill=(107, 122, 134),
    )
    draw.text(
        (margin, footer_top + 48),
        "抚摸片段静止时用原图原手、移动时用补底与动作右手；轻抱与困倦仍是保守幅度网格预演。",
        font=footer_font,
        fill=(107, 122, 134),
    )
    image.save(output_path, optimize=True)


def tint_mask(base: Image.Image, mask: Image.Image, color: tuple[int, int, int], strength: float) -> Image.Image:
    layer = Image.new("RGBA", base.size, color + (0,))
    layer.putalpha(mask.point(lambda value: int(value * strength)))
    return Image.alpha_composite(base, layer)


def draw_anchor_map(plan: dict, source_path: Path, manifest: dict, layers_dir: Path, output_path: Path) -> None:
    image_size = (640, 960)
    scale = image_size[0] / plan["source_art"]["size_wh"][0]
    with Image.open(source_path) as image:
        base = image.convert("RGBA").resize(image_size, Image.Resampling.LANCZOS)
    masks = build_masks(plan, manifest, layers_dir, image_size, blur=3.5)
    for region, mask in masks.items():
        base = tint_mask(base, mask, REGION_COLORS.get(region, (120, 120, 120)), 0.24)
    base = base.convert("RGB")

    canvas_width, canvas_height = 1400, 1120
    canvas = Image.new("RGB", (canvas_width, canvas_height), PAPER)
    draw = ImageDraw.Draw(canvas)
    title_font = load_font(34, bold=True)
    subtitle_font = load_font(16)
    legend_title_font = load_font(21, bold=True)
    legend_font = load_font(16)
    label_font = load_font(15, bold=True)

    draw.text((40, 26), "小鲸童抱鲸鱼 · 动作分区与锚点（表演片段）", font=title_font, fill=(36, 52, 63))
    draw.text(
        (40, 76),
        "分层 layers-v1 + 眨眼 blink-v1（只读）· 全幅坐标 1664 × 2496 · 预演按 0.3125 缩放 pivot/位移",
        font=subtitle_font,
        fill=(107, 122, 134),
    )
    left, top = 40, 110
    canvas.paste(base, (left, top))
    draw.rectangle((left, top, left + image_size[0] - 1, top + image_size[1] - 1), outline=(190, 184, 174), width=1)

    label_offsets = {
        "seat": (18, 26),
        "chest": (18, -4),
        "neck": (-135, 30),
        "hair_root": (-165, -30),
        "shoulder_screen_left": (-225, -22),
        "shoulder_screen_right": (18, -26),
        "wrist_screen_left": (-190, 12),
        "wrist_screen_right": (16, 34),
        "whale_center": (-150, 40),
    }
    for name, (px, py) in plan["pivots"].items():
        x = left + px * scale
        y = top + py * scale
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 255, 255), outline=(36, 52, 63), width=2)
        draw.line((x, y, x + 3, y + 3), fill=(36, 52, 63), width=1)
        dx, dy = label_offsets.get(name, (14, -22))
        label = f"{name} ({px},{py})"
        bbox = draw.textbbox((0, 0), label, font=label_font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        label_x = x + dx
        label_y = y + dy
        label_x = min(left + image_size[0] - text_width - 8, max(left + 4, label_x))
        label_y = min(top + image_size[1] - text_height - 8, max(top + 4, label_y))
        draw.line((x, y, label_x, label_y + text_height / 2), fill=(90, 100, 110), width=1)
        draw.rounded_rectangle(
            (label_x - 4, label_y - 3, label_x + text_width + 4, label_y + text_height + 3),
            radius=4,
            fill=(255, 252, 245),
            outline=(190, 180, 165),
            width=1,
        )
        draw.text((label_x, label_y - bbox[1]), label, font=label_font, fill=(36, 52, 63))

    legend_x = 720
    legend_y = 116
    draw.text((legend_x, legend_y), "区域与层（z 序沿用 layers-v1）", font=legend_title_font, fill=(36, 52, 63))
    legend_y += 38
    region_rows = [
        ("head", "head + eye-screen-left/right（头颈与双眼）"),
        ("hair", "hair（头发，父级 head）"),
        ("jacket", "jacket（身体与蓝白外套）"),
        ("sleeve-screen-left", "sleeve-screen-left（画面左袖）"),
        ("sleeve-screen-right", "sleeve-screen-right（画面右袖）"),
        ("hand-screen-left", "hand-screen-left（画面左手，父级左袖）"),
        ("hand-screen-right", "hand-screen-right（画面右手，父级右袖）"),
        ("whale", "plush-whale（蓝绿毛绒鲸）"),
    ]
    for region, label in region_rows:
        color = REGION_COLORS.get(region, (120, 120, 120))
        draw.rounded_rectangle(
            (legend_x, legend_y + 2, legend_x + 18, legend_y + 20), radius=4, fill=color
        )
        draw.text((legend_x + 30, legend_y), label, font=legend_font, fill=(54, 64, 72))
        legend_y += 31

    legend_y += 18
    draw.text((legend_x, legend_y), "父级与锚点", font=legend_title_font, fill=(36, 52, 63))
    legend_y += 38
    hierarchy_lines = [
        "upper_body：虚拟父级（pivot = seat 950,1580）",
        "  ├─ jacket / whale：直接子级",
        "  ├─ 左右袖（sleeve，pivot shoulders）",
        "  │    └─ 左右手（hand，pivot wrists）",
        "  └─ head（pivot = neck 843,850）",
        "        └─ hair（pivot = hair_root 800,690）",
        "sleeve pivots：shoulder_screen_left/right 690,835 / 1110,830",
        "hand pivots：wrist_screen_left/right 520,1210 / 1020,1300",
        "whale pivot：whale_center 856,1286",
        "translate = 全幅像素；rotate = 度（正值屏幕顺时针）",
        "scale = 倍率；预演按 0.3125 缩放 pivot/位移",
        "眼层：blink-v1 的 open / half / closed 独立替换",
        "预演不重绘五官；嘴型/视线仍只交参数轨道",
    ]
    for line in hierarchy_lines:
        draw.text((legend_x, legend_y), line, font=legend_font, fill=(54, 64, 72))
        legend_y += 27

    legend_y += 20
    draw.text((legend_x, legend_y), "动作与限制", font=legend_title_font, fill=(36, 52, 63))
    legend_y += 38
    limits = [
        "表演片段：抚摸玩偶、轻轻抱紧、困倦打盹。",
        "抚摸玩偶接入 petting-underlay-v1 补底，",
        "轻抱与困倦沿用 blink-v1 与 v2 轨道。",
        "挥手未启用，待遮挡补绘与右袖分节。",
        "遮挡空洞：鲸背/鲸头被手遮挡处、外套被",
        "袖口遮挡处、手臂下方及颈部需要补绘。",
    ]
    for line in limits:
        draw.text((legend_x, legend_y), line, font=legend_font, fill=(107, 122, 134))
        legend_y += 26

    canvas.save(output_path, optimize=True)


def draw_petting_check(render_at, plan: dict, output_path: Path) -> None:
    action = next(item for item in plan["actions"] if item["id"] == "pet_whale")
    samples = (
        (0.0, "静止 · 原图原手"),
        (0.7, "压手极位 · 补底 + 动作右手"),
        (1.4, "抬手极位 · 补底 + 动作右手"),
        (2.8, "再次压手 · 补底 + 动作右手"),
    )
    crop = (225, 345, 395, 495)
    scale = 3
    cell_w = (crop[2] - crop[0]) * scale
    cell_h = (crop[3] - crop[1]) * scale
    margin = 24
    gap = 16
    header_h = 100
    label_h = 34
    width = margin * 2 + 4 * cell_w + 3 * gap
    height = header_h + cell_h + label_h + 54
    canvas = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(canvas)
    title_font = load_font(34, bold=True)
    subtitle_font = load_font(17)
    label_font = load_font(18, bold=True)
    footer_font = load_font(15)
    draw.text(
        (margin, 24),
        "抚摸玩偶 · 手与毛绒鲸接触极位（裁剪）",
        font=title_font,
        fill=(36, 52, 63),
    )
    draw.text(
        (margin, 72),
        "静止用原图原手；手掌离开静止位置后显示 petting-underlay-v1 补底，并以动作右手替换原右手。",
        font=subtitle_font,
        fill=(107, 122, 134),
    )
    for index, (t_s, label) in enumerate(samples):
        frame = render_at(action, t_s).crop(crop).resize(
            (cell_w, cell_h), Image.Resampling.LANCZOS
        )
        x = margin + index * (cell_w + gap)
        y = header_h
        canvas.paste(frame, (x, y))
        draw.rectangle((x, y, x + cell_w - 1, y + cell_h - 1), outline=(190, 184, 174), width=1)
        draw.text(
            (x + 4, y + cell_h + 6),
            f"t={t_s:.1f} s · {label}",
            font=label_font,
            fill=(54, 64, 72),
        )
    draw.text(
        (margin, height - 26),
        "动作轨：hand-screen-right；腕锚 (1020,1300)；补底 manifest SHA-256 "
        "55a95c3bdb8181cf0574f4d20124b35470532b4136f730ef8d0b57548a84fd3b",
        font=footer_font,
        fill=(107, 122, 134),
    )
    canvas.save(output_path, optimize=True)


def hand_local_values(action: dict, t: float) -> tuple[list[float], float]:
    translate = [0.0, 0.0]
    rotate = 0.0
    for track in action["tracks"]:
        if track["target"] != "hand-screen-right":
            continue
        if track["property"] == "translate":
            translate = [float(value) for value in interpolate(
                track["keys"], t, track.get("easing", "smoothstep")
            )]
        elif track["property"] == "rotate":
            rotate = float(interpolate(
                track["keys"], t, track.get("easing", "smoothstep")
            ))
    return translate, rotate


def hand_at_rest(action: dict, t: float) -> bool:
    translate, rotate = hand_local_values(action, t)
    return (
        abs(translate[0]) <= 0.6
        and abs(translate[1]) <= 0.6
        and abs(rotate) <= 0.6
    )


def build_underlay_renderer(
    plan: dict,
    source: Image.Image,
    masks: dict[str, Image.Image],
    underlay: Image.Image,
    motion_hand: Image.Image,
    eye_layers: dict[tuple[str, str], Image.Image],
) -> Renderer:
    petting_plan = copy.deepcopy(plan)
    petting_plan["regions"]["underlay"] = {
        "kind": "leaf",
        "layers": [],
        "parent": "upper_body",
        "pivot": "seat",
        "note": "petting-underlay-v1 的动作补底；随上身，位于 hand-screen-right 下方。",
    }
    petting_masks = dict(masks)
    petting_masks.pop("hand-screen-right", None)
    petting_masks["underlay"] = underlay.getchannel("A").filter(
        ImageFilter.GaussianBlur(radius=3.0)
    )
    base_source = Image.alpha_composite(
        source.convert("RGBA"), underlay
    ).convert("RGB")
    return Renderer(
        petting_plan,
        base_source,
        petting_masks,
        PREVIEW_SIZE,
        eye_layers=eye_layers,
        hand_overlay=motion_hand,
        hand_region="hand-screen-right",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--layers-dir", type=Path, default=DEFAULT_LAYERS)
    parser.add_argument("--blink-dir", type=Path, default=DEFAULT_BLINK)
    parser.add_argument("--underlay-dir", type=Path, default=DEFAULT_UNDERLAY)
    parser.add_argument("--output", type=Path, default=DEFAULT_REVIEW)
    parser.add_argument(
        "--only",
        default="",
        help="只生成指定 action id（逗号分隔）；仍会生成锚点图",
    )
    parser.add_argument(
        "--still",
        nargs=3,
        metavar=("ACTION", "TIME", "OUTPUT"),
        help="只渲染某一动作的一个时刻到 PNG（用于调试，无标签）",
    )
    args = parser.parse_args()

    plan = load_json(args.plan)
    manifest, manifest_digest = load_manifest(args.layers_dir)
    source = check_inputs(plan, args.source, args.layers_dir, manifest, manifest_digest)
    blink, blink_digest, eye_layers = load_blink(
        plan,
        args.blink_dir,
        plan["source_art"]["sha256"],
        manifest_digest,
        PREVIEW_SIZE,
    )
    underlay, underlay_digest, underlay_img, motion_hand_img = load_underlay(
        plan,
        args.underlay_dir,
        plan["source_art"]["sha256"],
        manifest_digest,
        PREVIEW_SIZE,
    )
    args.output.mkdir(parents=True, exist_ok=True)

    masks = build_masks(plan, manifest, args.layers_dir, PREVIEW_SIZE, blur=8.0)
    base_renderer = Renderer(plan, source, masks, PREVIEW_SIZE, eye_layers=eye_layers)
    underlay_renderer = build_underlay_renderer(
        plan, source, masks, underlay_img, motion_hand_img, eye_layers
    )

    def render_at(action: dict, t: float) -> Image.Image:
        if action.get("render_mode") == "underlay" and not hand_at_rest(action, t):
            return underlay_renderer.render(action, t)
        return base_renderer.render(action, t)

    actions = {action["id"]: action for action in plan["actions"]}
    if args.still:
        action_id, time_text, output_text = args.still
        if action_id not in actions:
            raise SystemExit(f"未知动作：{action_id}")
        frame = render_at(actions[action_id], float(time_text))
        frame.save(Path(output_text))
        print(f"已写入 {output_text}")
        return

    selected = [action for action in plan["actions"] if action["preview"]]
    if args.only:
        wanted = {item.strip() for item in args.only.split(",") if item.strip()}
        selected = [action for action in selected if action["id"] in wanted]
        missing = wanted - {action["id"] for action in selected}
        if missing:
            raise SystemExit(f"这些动作不存在或没有预演：{sorted(missing)}")

    key_pose_store: dict = {}
    results = []
    for action in selected:
        output_path = args.output / action["preview_file"].split("/")[-1]
        result = render_action(render_at, action, output_path, key_pose_store, PREVIEW_FPS)
        results.append(result)
        print(
            f"{action['id']}: {result['frames']} 帧 / {result['duration_s']:.3f} s -> {output_path}"
        )

    if selected and not args.only:
        draw_key_pose_sheet(plan, key_pose_store, args.output / "key-poses.png")
        print(f"关键姿势图 -> {args.output / 'key-poses.png'}")
        draw_petting_check(render_at, plan, args.output / "petting-underlay-check.png")
        print(f"抚摸补底极位图 -> {args.output / 'petting-underlay-check.png'}")

    draw_anchor_map(plan, args.source, manifest, args.layers_dir, args.output / "anchor-map.png")
    print(f"锚点图 -> {args.output / 'anchor-map.png'}")


if __name__ == "__main__":
    main()
