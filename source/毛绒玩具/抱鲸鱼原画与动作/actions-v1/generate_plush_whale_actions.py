#!/usr/bin/env python3
"""生成小鲸童抱鲸鱼动作的 2.5D 网格预演、关键姿势图与锚点图。

说明：
- 动作的唯一来源是 action-plan.json；
- 唯一形象底稿是 CH-PROP-ARK-55-03；
- 分层只读沿用 t1oui6 的 layers-v1，用层 alpha 作为软遮罩做分区变形；
- 预演不改写、不复制生产分层，也不假装已经完成 Live2D 绑定。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
DEFAULT_PLAN = HERE / "action-plan.json"
DEFAULT_SOURCE = HERE.parents[3] / "玩具/毛绒玩具/xiaojingtong-plush-whale-idle-01.png"
DEFAULT_LAYERS = HERE.parent / "layers-v1"
DEFAULT_REVIEW = HERE / "review"

PREVIEW_SIZE = (520, 780)
PREVIEW_SCALE = 0.3125
PREVIEW_FPS = 10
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
    def __init__(self, plan: dict, source: Image.Image, masks: dict[str, Image.Image], size: tuple[int, int], grid_step: int = 20):
        self.plan = plan
        self.source = source
        self.masks = masks
        self.size = size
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
            pivot = self.pivots.get(spec.get("pivot"), [0.0, 0.0]) if spec.get("pivot") else [0.0, 0.0]
            local[name] = local_matrix(
                (pivot[0], pivot[1]),
                item.get("translate", [0.0, 0.0]),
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
        return self.source.transform(
            (width, height),
            Image.Transform.MESH,
            mesh,
            resample=Image.Resampling.BILINEAR,
            fillcolor=PAPER,
        )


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
    renderer: Renderer,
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
        raw = renderer.render(action, t)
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

    draw.text((margin, 26), "小鲸童抱鲸鱼 · 童趣动作关键姿势", font=title_font, fill=(36, 52, 63))
    draw.text(
        (margin, 76),
        "2.5D 网格预演，仅验证节奏、幅度与身体关系；眨眼、嘴型与视线由参数轨道交付。",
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
        "原画 CH-PROP-ARK-55-03 · 分层接口 layers-v1 · 动作：安静呼吸、抚摸玩偶、低头微笑、轻轻抱紧、困倦打盹",
        font=footer_font,
        fill=(107, 122, 134),
    )
    draw.text(
        (margin, footer_top + 24),
        "挥手动作只交付绑定参数轨道，未包含在本图；预演不是 Live2D 绑定或客户端验收。",
        font=footer_font,
        fill=(107, 122, 134),
    )
    draw.text(
        (margin, footer_top + 48),
        "抚摸玩偶与轻轻抱紧的手/袖相对位移已写入动作轨道，但需要遮挡补绘，故未在本预演中呈现。",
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

    draw.text((40, 26), "小鲸童抱鲸鱼 · 动作分区与锚点", font=title_font, fill=(36, 52, 63))
    draw.text(
        (40, 76),
        "分层接口 layers-v1（只读）· 全幅坐标 1664 × 2496 · 预演用软遮罩分区；生产绑定仍以分层清单为准",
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
        ("hand-screen-left", "hand-screen-left（画面左手）"),
        ("hand-screen-right", "hand-screen-right（画面右手）"),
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
        "  ├─ jacket / 左右袖 / 左右手 / whale：直接子级",
        "  └─ head（pivot = neck 843,850）",
        "        └─ hair（pivot = hair_root 800,690）",
        "sleeve pivots：shoulder_screen_left/right 690,835 / 1110,830",
        "hand pivots：wrist_screen_left/right 520,1210 / 1020,1300",
        "whale pivot：whale_center 856,1286",
        "translate = 全幅像素；rotate = 度（正值屏幕顺时针）",
        "scale = 倍率；预演将 soft mask 权重归一后混合逆变换",
        "预演不重绘五官；眨眼/嘴型/视线由参数轨道交付",
    ]
    for line in hierarchy_lines:
        draw.text((legend_x, legend_y), line, font=legend_font, fill=(54, 64, 72))
        legend_y += 27

    legend_y += 20
    draw.text((legend_x, legend_y), "动作与限制", font=legend_title_font, fill=(36, 52, 63))
    legend_y += 38
    limits = [
        "预演动作：安静呼吸、抚摸玩偶、低头微笑、",
        "轻轻抱紧、困倦打盹。",
        "挥手：只交参数轨道，待遮挡补绘与手臂",
        "可弯曲绑定后再预演。",
        "遮挡空洞：鲸背/鲸头被手遮挡处、外套被",
        "袖口遮挡处、手臂下方及颈部需要补绘。",
    ]
    for line in limits:
        draw.text((legend_x, legend_y), line, font=legend_font, fill=(107, 122, 134))
        legend_y += 26

    canvas.save(output_path, optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--layers-dir", type=Path, default=DEFAULT_LAYERS)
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
    args.output.mkdir(parents=True, exist_ok=True)

    masks = build_masks(plan, manifest, args.layers_dir, PREVIEW_SIZE, blur=8.0)
    renderer = Renderer(plan, source, masks, PREVIEW_SIZE)

    actions = {action["id"]: action for action in plan["actions"]}
    if args.still:
        action_id, time_text, output_text = args.still
        if action_id not in actions:
            raise SystemExit(f"未知动作：{action_id}")
        frame = renderer.render(actions[action_id], float(time_text))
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
        result = render_action(renderer, action, output_path, key_pose_store, PREVIEW_FPS)
        results.append(result)
        print(
            f"{action['id']}: {result['frames']} 帧 / {result['duration_s']:.3f} s -> {output_path}"
        )

    if selected and not args.only:
        draw_key_pose_sheet(plan, key_pose_store, args.output / "key-poses.png")
        print(f"关键姿势图 -> {args.output / 'key-poses.png'}")

    draw_anchor_map(plan, args.source, manifest, args.layers_dir, args.output / "anchor-map.png")
    print(f"锚点图 -> {args.output / 'anchor-map.png'}")


if __name__ == "__main__":
    main()
