#!/usr/bin/env python3
"""生成拍手踏步全掌承重版与开心蹦跳的对齐关键帧过渡预演与接触校对图。

来源是 t92v4i 的四张定帧与已归档的准备/腾空帧。先按双眼瞳孔距离与地面参考
归一化到共同画布；拍手回收后叠加 ttdy42 的 heel-v1 落跟补片与 tu7hkk 的
plant-v1 全掌承重补片，再用带相位的整帧软过渡生成无声 GIF。本脚本不做角色分层、
骨架绑定或 Live2D 导出。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
DEFAULT_PLAN = HERE / "action-plan.json"
DEFAULT_REVIEW = HERE / "review"
PREVIEW_SIZE = (520, 780)
PREVIEW_FPS = 10
PAPER = (250, 247, 240)
FONT_REGULAR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_FALLBACK = "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf"
FONT_INDEX = 2
GROUND_MARKER = (53, 139, 96)
TOE_MARKER = (220, 126, 52)
PALM_MARKER = (191, 76, 116)
SHADOW_LINE = (89, 113, 133)
INK = (36, 52, 63)
MUTED = (107, 122, 134)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def paper_color(image: Image.Image) -> tuple[int, int, int]:
    """取画面顶部两角的小块均值作为纸张底色，用于补画布边缘与上下留白。"""
    width, height = image.size
    size = max(8, min(48, width // 30, height // 30))
    patches = [image.crop((0, 0, size, size)), image.crop((width - size, 0, width, size))]
    values = [pixel for patch in patches for pixel in patch.getdata()]
    count = len(values)
    return (
        round(sum(value[0] for value in values) / count),
        round(sum(value[1] for value in values) / count),
        round(sum(value[2] for value in values) / count),
    )


def place_with_edge_replication(
    image: Image.Image,
    translate: tuple[float, float],
    canvas_wh: tuple[int, int],
) -> Image.Image:
    """把缩好的图贴到目标画布，空出来的边缘用最近边缘像素延展，避免明显的平色拼缝。"""
    target_w, target_h = canvas_wh
    source_w, source_h = image.size
    tx, ty = round(translate[0]), round(translate[1])

    vertical = Image.new("RGB", (source_w, target_h))
    if ty > 0:
        top = image.crop((0, 0, source_w, 1)).resize(
            (source_w, ty), Image.Resampling.NEAREST
        )
        vertical.paste(top, (0, 0))
    vertical.paste(image, (0, ty))
    if ty + source_h < target_h:
        bottom_height = target_h - (ty + source_h)
        bottom = image.crop((0, source_h - 1, source_w, source_h)).resize(
            (source_w, bottom_height), Image.Resampling.NEAREST
        )
        vertical.paste(bottom, (0, ty + source_h))

    canvas = Image.new("RGB", (target_w, target_h))
    if tx > 0:
        left = vertical.crop((0, 0, 1, target_h)).resize(
            (tx, target_h), Image.Resampling.NEAREST
        )
        canvas.paste(left, (0, 0))
    canvas.paste(vertical, (tx, 0))
    if tx + source_w < target_w:
        right_width = target_w - (tx + source_w)
        right = vertical.crop((source_w - 1, 0, source_w, target_h)).resize(
            (right_width, target_h), Image.Resampling.NEAREST
        )
        canvas.paste(right, (tx + source_w, 0))
    return canvas


def normalize_frame(path: Path, size_wh: list[int], scale: float, translate: tuple[float, float], canvas_wh: tuple[int, int]) -> Image.Image:
    with Image.open(path) as image:
        source = image.convert("RGB")
    if list(source.size) != list(size_wh):
        raise SystemExit(f"源图尺寸不符：{path} 实际 {source.size}，预期 {size_wh}")
    width = max(1, round(source.width * scale))
    height = max(1, round(source.height * scale))
    resized = source.resize((width, height), Image.Resampling.LANCZOS)
    return place_with_edge_replication(resized, translate, canvas_wh)


def load_normalized_frames(plan: dict) -> tuple[dict[str, Image.Image], dict[str, dict]]:
    frames: dict[str, Image.Image] = {}
    source_hashes: dict[str, dict] = {}
    for group in ("clap", "hop"):
        canvas_wh = tuple(plan["normalization"][group]["canvas_wh"])
        for name, spec in plan["source_frames"].items():
            if not name.startswith("clap_" if group == "clap" else "hop_"):
                continue
            path = (HERE / spec["file"]).resolve()
            if not path.exists():
                raise SystemExit(f"找不到来源帧：{path}")
            digest = sha256_file(path)
            if digest != spec["sha256"]:
                raise SystemExit(f"来源帧 SHA-256 不符：{path}")
            transform = plan["normalization"][group]["frames"][name]
            frames[name] = normalize_frame(
                path,
                spec["size_wh"],
                float(transform["scale"]),
                tuple(transform["translate"]),
                canvas_wh,
            )
            source_hashes[name] = {"file": str(path), "sha256": digest}
    # 派生帧：在同一画布上叠加透明补片（当前只有拍手回收后的落跟帧）。
    for name, spec in plan.get("derived_frames", {}).items():
        base = frames.get(spec.get("base"))
        if base is None:
            raise SystemExit(f"派生帧 {name} 的 base 不存在")
        manifest_path = (HERE / spec["manifest"]).resolve()
        overlay_path = (HERE / spec["overlay"]).resolve()
        if not manifest_path.exists() or not overlay_path.exists():
            raise SystemExit(f"派生帧 {name} 的补片或清单缺失")
        if sha256_file(manifest_path) != spec["manifest_sha256"]:
            raise SystemExit(f"派生帧 {name} 的补片清单哈希不符")
        if sha256_file(overlay_path) != spec["overlay_sha256"]:
            raise SystemExit(f"派生帧 {name} 的透明补片哈希不符")
        manifest = load_json(manifest_path)
        manifest_source_sha = manifest.get("source_sha256") or manifest.get("source", {}).get("sha256")
        if manifest_source_sha != spec["base_sha256"]:
            raise SystemExit(f"派生帧 {name} 的补片来源与原帧不一致")
        with Image.open(overlay_path) as overlay_image:
            overlay = overlay_image.convert("RGBA")
        if list(overlay.size) != list(spec["size_wh"]):
            raise SystemExit(f"派生帧 {name} 的补片尺寸不符")
        frames[name] = Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")
    return frames, source_hashes


def smoothstep(value: float) -> float:
    value = max(0.0, min(1.0, value))
    return value * value * (3.0 - 2.0 * value)


def phase_at(action: dict, t: float) -> dict:
    phases = action["phases"]
    for phase in phases:
        if phase["start"] <= t < phase["end"]:
            return phase
    return phases[-1]


def render_frame(action: dict, t: float, frames: dict[str, Image.Image]) -> Image.Image:
    phase = phase_at(action, t)
    if phase["kind"] == "hold":
        return frames[phase["image"]].copy()
    if phase["kind"] == "blend":
        u = (t - phase["start"]) / (phase["end"] - phase["start"])
        weight = smoothstep(u)
        return Image.blend(frames[phase["from"]], frames[phase["to"]], weight)
    raise SystemExit(f"未知相位类型：{phase['kind']}")


def fit_on_preview(image: Image.Image, background: tuple[int, int, int]) -> Image.Image:
    width, height = image.size
    scale = min(PREVIEW_SIZE[0] / width, PREVIEW_SIZE[1] / height)
    resized = image.resize(
        (max(1, round(width * scale)), max(1, round(height * scale))),
        Image.Resampling.LANCZOS,
    )
    offset = ((PREVIEW_SIZE[0] - resized.width) / 2, (PREVIEW_SIZE[1] - resized.height) / 2)
    return place_with_edge_replication(resized, offset, PREVIEW_SIZE)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_REGULAR
    try:
        return ImageFont.truetype(path, size, index=FONT_INDEX)
    except OSError:
        return ImageFont.truetype(FONT_FALLBACK, size)


def add_label(frame: Image.Image, action: dict, phase_label: str) -> Image.Image:
    overlay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    title_font = load_font(17, bold=True)
    note_font = load_font(13)
    mode = "循环" if action["loop"] else "单次"
    title = f"{action['title']} · {action['duration_s']:.1f} s · {mode}"
    subtitle = f"{phase_label} · 关键帧过渡预演"
    title_box = draw.textbbox((0, 0), title, font=title_font)
    subtitle_box = draw.textbbox((0, 0), subtitle, font=note_font)
    title_width, title_height = title_box[2] - title_box[0], title_box[3] - title_box[1]
    subtitle_width, subtitle_height = subtitle_box[2] - subtitle_box[0], subtitle_box[3] - subtitle_box[1]
    left, top = 12, 12
    right = left + max(title_width, subtitle_width) + 22
    bottom = top + title_height + subtitle_height + 26
    draw.rounded_rectangle(
        (left, top, right, bottom),
        radius=10,
        fill=(255, 251, 242, 232),
        outline=(188, 176, 160, 220),
        width=1,
    )
    draw.text((left + 11 - title_box[0], top + 8 - title_box[1]), title, font=title_font, fill=(54, 64, 72, 255))
    draw.text(
        (left + 11 - subtitle_box[0], top + 14 + title_height - subtitle_box[1]),
        subtitle,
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


def render_action(action: dict, frames: dict[str, Image.Image], background: tuple[int, int, int], output_path: Path, fps: int) -> dict:
    times = preview_times(action, fps)
    output_frames = []
    for t in times:
        phase = phase_at(action, t)
        raw = render_frame(action, t, frames)
        preview = fit_on_preview(raw, background)
        output_frames.append(add_label(preview, action, phase["label"]))
    quantized = quantize_frames(output_frames)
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
        "raw_frames": len(output_frames),
        "fps": fps,
        "duration_s": round(len(output_frames) / fps, 6),
    }


def normalized_point(plan: dict, group: str, frame_name: str, point: list[float]) -> tuple[float, float]:
    transform = plan["normalization"][group]["frames"][frame_name]
    scale = float(transform["scale"])
    tx, ty = transform["translate"]
    return point[0] * scale + tx, point[1] * scale + ty


def draw_check(plan: dict, frames: dict[str, Image.Image], group: str, output_path: Path) -> None:
    action = next(item for item in plan["actions"] if (item["id"] == "clap_step") == (group == "clap"))
    spec = plan["normalization"][group]
    canvas_wh = spec["canvas_wh"]
    panel_w = 320
    panel_h = round(panel_w * canvas_wh[1] / canvas_wh[0])
    margin, gap = 24, 16
    header_h, label_h, footer_h = 96, 38, 40
    panel_count = 5 if group == "clap" else 3
    width = margin * 2 + panel_w * panel_count + gap * (panel_count - 1)
    height = header_h + panel_h + label_h + footer_h
    canvas = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(canvas)
    title_font = load_font(28, bold=True)
    subtitle_font = load_font(15)
    label_font = load_font(18, bold=True)
    marker_font = load_font(13)
    footer_font = load_font(14)
    title = "拍手踏步 · 对齐、落跟与全掌承重校对" if group == "clap" else "开心蹦跳 · 对齐与腾空校对"
    if group == "clap":
        subtitle = "来源 t92v4i 定帧 + ttdy42 落跟 + tu7hkk 全掌承重补片；按双眼距离和地面参考对齐后，用于无声关键帧过渡预演。"
    else:
        subtitle = "来源 t92v4i 定帧；按双眼距离和地面参考对齐后，用于无声关键帧过渡预演。"
    draw.text((margin, 18), title, font=title_font, fill=INK)
    draw.text((margin, 58), subtitle, font=subtitle_font, fill=MUTED)
    if group == "clap":
        frame_names = ["clap_prepare", "clap_contact", "clap_recovery", "clap_heel_down", "clap_plant"]
        labels = ["准备 · 鞋尖点地", "合掌 · 掌心接触", "回收 · 鞋尖点地", "落跟 · 鞋跟着地", "双脚平放 · 待机"]
        ground_y = spec["ground_target_xy"][1]
    else:
        frame_names = ["hop_takeoff", "hop_airborne", "hop_landing"]
        labels = ["起跳 · 准备", "腾空 · 鞋底离地", "落地 · 双脚接触"]
        ground_y = spec["ground_shadow_bottom_y"]

    def to_panel(point: tuple[float, float]) -> tuple[float, float]:
        return (point[0] * panel_w / canvas_wh[0], point[1] * panel_h / canvas_wh[1])

    for index, (name, label) in enumerate(zip(frame_names, labels)):
        panel = frames[name].resize((panel_w, panel_h), Image.Resampling.LANCZOS)
        x = margin + index * (panel_w + gap)
        canvas.paste(panel, (x, header_h))
        draw.rectangle((x, header_h, x + panel_w - 1, header_h + panel_h - 1), outline=(198, 192, 181), width=1)
        draw.text((x + 3, header_h + panel_h + 6), label, font=label_font, fill=INK)
        # 地面参考线
        gy = header_h + round(ground_y * panel_h / canvas_wh[1])
        draw.line((x, gy, x + panel_w - 1, gy), fill=SHADOW_LINE, width=1)
        # 支撑/落地足标记
        source_landmarks = plan["source_frames"].get(name, {}).get("landmarks", {})
        if group == "clap":
            if name == "clap_plant":
                support = plan["source_frames"]["clap_recovery"]["landmarks"]["support_sole_xy"]
                sx, sy = to_panel((support[0], support[1]))
                draw.ellipse((x + sx - 5, header_h + sy - 5, x + sx + 5, header_h + sy + 5), outline=GROUND_MARKER, width=2)
                plant = plan["plant_patch"]
                for key in ("screen_right_forefoot_xy", "screen_right_heel_xy"):
                    px, py = to_panel(tuple(plant[key]))
                    draw.ellipse((x + px - 5, header_h + py - 5, x + px + 5, header_h + py + 5), outline=TOE_MARKER, width=2)
            elif name == "clap_heel_down":
                support = plan["source_frames"]["clap_recovery"]["landmarks"]["support_sole_xy"]
                sx, sy = to_panel((support[0], support[1]))
                draw.ellipse((x + sx - 5, header_h + sy - 5, x + sx + 5, header_h + sy + 5), outline=GROUND_MARKER, width=2)
                heel = plan["heel_patch"]
                ax, ay = to_panel(tuple(heel["target_ankle_xy"]))
                draw.ellipse((x + ax - 6, header_h + ay - 6, x + ax + 6, header_h + ay + 6), outline=TOE_MARKER, width=2)
                sole_y = header_h + round(float(heel["floor_y"]) * panel_h / canvas_wh[1])
                x1 = x + round(float(heel["sole_near_floor_x_range"][0]) * panel_w / canvas_wh[0])
                x2 = x + round(float(heel["sole_near_floor_x_range"][1]) * panel_w / canvas_wh[0])
                draw.line((x1, sole_y, x2, sole_y), fill=TOE_MARKER, width=2)
            else:
                support = source_landmarks.get("support_sole_xy")
                if support:
                    sx, sy = to_panel(normalized_point(plan, group, name, support))
                    draw.ellipse((x + sx - 5, header_h + sy - 5, x + sx + 5, header_h + sy + 5), outline=GROUND_MARKER, width=2)
                toe = source_landmarks.get("right_toe_xy")
                if toe:
                    tx, ty = to_panel(normalized_point(plan, group, name, toe))
                    draw.ellipse((x + tx - 5, header_h + ty - 5, x + tx + 5, header_h + ty + 5), outline=TOE_MARKER, width=2)
                palms = source_landmarks.get("palms_touch_xy")
                if palms:
                    px, py = to_panel(normalized_point(plan, group, name, palms))
                    draw.ellipse((x + px - 6, header_h + py - 6, x + px + 6, header_h + py + 6), outline=PALM_MARKER, width=2)
        else:
            for key, color in (("left_forefoot_xy", GROUND_MARKER), ("right_forefoot_xy", GROUND_MARKER), ("left_sole_xy", GROUND_MARKER), ("right_sole_xy", GROUND_MARKER)):
                point = source_landmarks.get(key)
                if point:
                    sx, sy = to_panel(normalized_point(plan, group, name, point))
                    draw.ellipse((x + sx - 4, header_h + sy - 4, x + sx + 4, header_h + sy + 4), outline=color, width=2)
            if name == "hop_airborne":
                shoe_y = float(plan["source_frames"]["hop_airborne"]["landmarks"]["shoe_bottom_y"])
                mapped_shoe_y = normalized_point(plan, group, "hop_airborne", [0.0, shoe_y])[1]
                sy_panel = header_h + round(mapped_shoe_y * panel_h / canvas_wh[1])
                draw.line((x + 18, sy_panel, x + panel_w - 18, sy_panel), fill=TOE_MARKER, width=2)
                draw.line((x + 24, sy_panel, x + 24, gy), fill=TOE_MARKER, width=1)
                draw.text((x + 30, sy_panel + 2), "鞋底离地约 133 px", font=marker_font, fill=TOE_MARKER)
    draw.text(
        (margin, height - 28),
        "绿圈 支撑/落地足 · 橙圈 右脚尖/踝点/前掌后跟/腾空鞋底 · 粉圈 掌心接触 · 灰线 地面参考；缺口与 Live2D 接入见 README。",
        font=footer_font,
        fill=MUTED,
    )
    canvas.save(output_path, optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    parser.add_argument("--output", type=Path, default=DEFAULT_REVIEW)
    parser.add_argument(
        "--still",
        nargs=3,
        metavar=("ACTION", "TIME", "OUTPUT"),
        help="渲染某一动作某时刻到 PNG（不贴标签）",
    )
    args = parser.parse_args()
    plan = load_json(args.plan)
    frames, source_hashes = load_normalized_frames(plan)
    args.output.mkdir(parents=True, exist_ok=True)
    background = paper_color(frames[plan["actions"][0]["start_image"]])
    if args.still:
        action_id, time_text, output_text = args.still
        action = next(item for item in plan["actions"] if item["id"] == action_id)
        frame = fit_on_preview(render_frame(action, float(time_text), frames), background)
        frame.save(Path(output_text))
        print(f"已写入 {output_text}")
        return
    for action in plan["actions"]:
        result = render_action(
            action, frames, background, args.output / action["preview_file"].split("/")[-1], PREVIEW_FPS
        )
        print(f"{action['id']}: {result['raw_frames']} 帧 / {result['duration_s']:.3f} s -> {args.output / action['preview_file'].split('/')[-1]}")
    draw_check(plan, frames, "clap", args.output / "clap-check.png")
    print(f"拍手对齐/落跟全掌校对 -> {args.output / 'clap-check.png'}")
    draw_check(plan, frames, "hop", args.output / "hop-check.png")
    print(f"蹦跳对齐/腾空校对 -> {args.output / 'hop-check.png'}")


if __name__ == "__main__":
    main()
