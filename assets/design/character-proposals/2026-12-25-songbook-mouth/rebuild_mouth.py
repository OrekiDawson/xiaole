#!/usr/bin/env python3
"""重建歌本候选的嘴型 half/closed 局部替换层。

来源底稿是 CH-PROP-ARK-55-02 的整幅歌本候选。原图张口直接作为 open；
half 与 closed 是两张 1664×2496 全幅 RGBA 局部层，左上角对齐画布 (0, 0)，
只覆盖嘴部编辑椭圆，叠在原图之上使用。眼睛、头发、服装、书页与背景不改。
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
DEFAULT_SOURCE = HERE.parent / "2026-12-25-seedream55-songbook-candidate-01.png"
DEFAULT_REVIEW = HERE / "review"
SOURCE_SHA256 = "21442f84c533bbc3d4ae492f07c5a1c4c4a1516198986b23a4ddf81746b7a0b7"
SOURCE_SIZE = (1664, 2496)

# 全幅坐标。编辑椭圆只覆盖嘴部与附近皮肤，避免碰到眼睛、头发和衣领。
EDIT_CENTER = (678, 585)
EDIT_RADIUS = (60, 50)
EDIT_FEATHER = 8.0
EDIT_BBOX = (
    EDIT_CENTER[0] - EDIT_RADIUS[0],
    EDIT_CENTER[1] - EDIT_RADIUS[1],
    EDIT_CENTER[0] + EDIT_RADIUS[0] + 1,
    EDIT_CENTER[1] + EDIT_RADIUS[1] + 1,
)
MOUTH_CENTER = (678, 590)
MOUTH_RADIUS = (40, 33)
MOUTH_FEATHER = 2.5
MOUTH_OPEN_BBOX = (646, 558, 712, 614)
MOUTH_COVER_CENTER = (678, 590)
MOUTH_COVER_RADIUS = (34, 25)
HALF_SCALE_X = 0.96
HALF_SCALE_Y = 0.58
CLOSED_LINE = ((649, 588), (678, 601), (707, 588))
CLOSED_LINE_COLOR = (116, 64, 53, 230)
CLOSED_LINE_WIDTH = 3
BOX = (580, 485, 776, 685)
PREVIEW_FACE_BOX = (560, 430, 800, 670)
PREVIEW_PANEL = 480
FONT_REGULAR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_INDEX = 2
PAPER = (247, 244, 237)
INK = (45, 55, 62)
MUTED = (110, 120, 128)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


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


def quadratic_curve(points: tuple[tuple[float, float], ...], count: int = 48) -> list[tuple[float, float]]:
    p0, p1, p2 = points
    result = []
    for index in range(count + 1):
        t = index / count
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        result.append((x, y))
    return result


def load_source(path: Path) -> Image.Image:
    if not path.exists():
        raise SystemExit(f"找不到歌本底稿：{path}")
    if sha256_file(path) != SOURCE_SHA256:
        raise SystemExit("歌本底稿 SHA-256 与重建脚本固定的来源不一致")
    with Image.open(path) as image:
        source = image.convert("RGB")
    if source.size != SOURCE_SIZE:
        raise SystemExit(f"歌本底稿尺寸异常：{source.size}")
    return source


def make_layers(source: Image.Image) -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
    width, height = source.size
    left, top, right, bottom = BOX
    crop_width, crop_height = right - left, bottom - top
    crop = source.crop(BOX)
    edit_center = (EDIT_CENTER[0] - left, EDIT_CENTER[1] - top)
    mouth_center = (MOUTH_CENTER[0] - left, MOUTH_CENTER[1] - top)

    edit_binary = ellipse_mask((crop_width, crop_height), edit_center, EDIT_RADIUS)
    # 只让推补区域严格落在名义编辑椭圆内；填充在椭圆内缘柔和收口，
    # 这样 alpha 羽化可以继续向外，而 RGB 不会在嘴部以外产生变化。
    edit_limit = ellipse_mask(
        (crop_width, crop_height), edit_center, EDIT_RADIUS, supersample=1
    )
    edit_fill = ellipse_mask(
        (crop_width, crop_height),
        edit_center,
        (EDIT_RADIUS[0] - 6, EDIT_RADIUS[1] - 6),
        feather=3.0,
    )
    edit_fill = ImageChops.multiply(edit_fill, edit_limit)
    edit_alpha = ellipse_mask(
        (crop_width, crop_height), edit_center, EDIT_RADIUS, EDIT_FEATHER
    )
    outer = ellipse_mask(
        (crop_width, crop_height),
        edit_center,
        (EDIT_RADIUS[0] + 10, EDIT_RADIUS[1] + 10),
    )

    red = green = blue = count = 0
    for y in range(crop_height):
        for x in range(crop_width):
            if outer.getpixel((x, y)) > 128 and edit_binary.getpixel((x, y)) <= 128:
                r, g, b = crop.getpixel((x, y))
                red += r
                green += g
                blue += b
                count += 1
    if not count:
        raise SystemExit("没有采到嘴部周围的皮肤颜色")
    skin = (round(red / count), round(green / count), round(blue / count))

    fill = crop.copy()
    for y in range(crop_height):
        for x in range(crop_width):
            if edit_fill.getpixel((x, y)) > 0:
                fill.putpixel((x, y), skin)
    for _ in range(80):
        blurred = fill.filter(ImageFilter.GaussianBlur(radius=4))
        fill = Image.composite(blurred, fill, edit_fill)

    # 闭合嘴：在推补后的皮肤上画一条克制的闭口弧线，四倍超采样后缩小。
    scale = 4
    overlay = Image.new("RGBA", (crop_width * scale, crop_height * scale), (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    curve = quadratic_curve(CLOSED_LINE)
    local_curve = [
        ((x - left) * scale, (y - top) * scale)
        for x, y in curve
    ]
    overlay_draw.line(
        local_curve,
        fill=CLOSED_LINE_COLOR,
        width=CLOSED_LINE_WIDTH * scale,
        joint="curve",
    )
    overlay = (
        overlay.resize((crop_width, crop_height), Image.Resampling.LANCZOS)
        .filter(ImageFilter.GaussianBlur(0.45))
    )
    closed = fill.convert("RGBA")
    closed.alpha_composite(overlay)

    # 半闭嘴：取原图嘴部椭圆，压窄高度后覆盖在推补皮肤上，保留原画笔触。
    mouth_box = (
        round(mouth_center[0] - MOUTH_RADIUS[0]),
        round(mouth_center[1] - MOUTH_RADIUS[1]),
        round(mouth_center[0] + MOUTH_RADIUS[0]),
        round(mouth_center[1] + MOUTH_RADIUS[1]),
    )
    mouth_patch = crop.crop(mouth_box).convert("RGBA")
    mouth_alpha = ellipse_mask(
        mouth_patch.size,
        (mouth_patch.width / 2, mouth_patch.height / 2),
        (mouth_patch.width / 2, mouth_patch.height / 2),
        MOUTH_FEATHER,
    )
    mouth_patch.putalpha(mouth_alpha)
    new_width = max(1, round(mouth_patch.width * HALF_SCALE_X))
    new_height = max(1, round(mouth_patch.height * HALF_SCALE_Y))
    mouth_patch = mouth_patch.resize((new_width, new_height), Image.Resampling.LANCZOS)
    half = fill.convert("RGBA")
    half.alpha_composite(
        mouth_patch,
        (
            round(mouth_center[0] - new_width / 2),
            round(mouth_center[1] - MOUTH_RADIUS[1]),
        ),
    )

    def full_layer(patch: Image.Image) -> Image.Image:
        layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        local = patch.copy()
        local.putalpha(edit_alpha)
        layer.paste(local, (left, top))
        return layer

    half_layer = full_layer(half)
    closed_layer = full_layer(closed)
    return half_layer, closed_layer, edit_binary, edit_alpha


def composite(source: Image.Image, layer: Image.Image | None) -> Image.Image:
    if layer is None:
        return source.copy()
    return Image.alpha_composite(source.convert("RGBA"), layer).convert("RGB")


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_REGULAR
    try:
        return ImageFont.truetype(path, size, index=FONT_INDEX)
    except OSError:
        return ImageFont.load_default(size)


def build_preview(source: Image.Image, half: Image.Image, closed: Image.Image) -> Image.Image:
    margin = 24
    gap = 18
    panel = PREVIEW_PANEL
    header = 96
    label_height = 36
    footer = 44
    width = margin * 2 + panel * 3 + gap * 2
    height = header + panel + label_height + footer
    canvas = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(canvas)
    title_font = load_font(30, bold=True)
    subtitle_font = load_font(16)
    label_font = load_font(19)
    footer_font = load_font(14)
    draw.text((margin, 16), "歌本候选 · 嘴型开合局部层", font=title_font, fill=INK)
    draw.text(
        (margin, 58),
        "CH-PROP-ARK-55-02：只替换嘴部局部；眼睛、头发、书页与背景保持原样。",
        font=subtitle_font,
        fill=MUTED,
    )
    panels = (
        ("张口 · open（原图）", source),
        ("半闭 · half（局部层）", composite(source, half)),
        ("闭合 · closed（局部层）", composite(source, closed)),
    )
    for index, (label, image) in enumerate(panels):
        crop = image.crop(PREVIEW_FACE_BOX).resize(
            (panel, panel), Image.Resampling.LANCZOS
        )
        x = margin + index * (panel + gap)
        canvas.paste(crop, (x, header))
        draw.text((x + 2, header + panel + 5), label, font=label_font, fill=INK)
    draw.text(
        (margin, height - 28),
        "原画 SHA-256 21442f84… · 编辑椭圆中心 (678,585)、半径 (60,50) px · 局部放大 2 倍校样",
        font=footer_font,
        fill=MUTED,
    )
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--out", type=Path, default=HERE)
    parser.add_argument("--preview-dir", type=Path, default=DEFAULT_REVIEW)
    args = parser.parse_args()

    source = load_source(args.source)
    half, closed, _, _ = make_layers(source)
    args.out.mkdir(parents=True, exist_ok=True)
    args.preview_dir.mkdir(parents=True, exist_ok=True)
    half_path = args.out / "mouth-half.png"
    closed_path = args.out / "mouth-closed.png"
    half.save(half_path, optimize=True)
    closed.save(closed_path, optimize=True)

    preview = build_preview(source, half, closed)
    preview_path = args.preview_dir / "mouth-preview.png"
    preview.save(preview_path, optimize=True)

    source_relative = args.source.resolve().relative_to(HERE.parent).as_posix()
    manifest = {
        "schema": "songbook-mouth/v1",
        "task": "tmnbs1",
        "for_task": "t2ti40",
        "source": {
            "file": source_relative,
            "sha256": SOURCE_SHA256,
            "size_wh": list(SOURCE_SIZE),
            "note": "CH-PROP-ARK-55-02 歌本候选；原图张口直接作为 open。",
        },
        "mouth": {
            "anchor_xy": list(MOUTH_CENTER),
            "open_bbox_xyxy": list(MOUTH_OPEN_BBOX),
            "cover_ellipse": {
                "center_xy": list(MOUTH_COVER_CENTER),
                "radius_xy": list(MOUTH_COVER_RADIUS),
            },
        },
        "edit": {
            "center_xy": list(EDIT_CENTER),
            "radius_xy": list(EDIT_RADIUS),
            "feather_px": EDIT_FEATHER,
            "bbox_xyxy": list(EDIT_BBOX),
            "note": "全幅局部层只在这里有内容；层 alpha 羽化可略超出该 bbox。",
        },
        "states": {
            "open": {
                "kind": "source",
                "file": source_relative,
                "sha256": SOURCE_SHA256,
                "note": "不叠加任何替换层，直接使用原图。",
            },
            "half": {
                "file": half_path.name,
                "mode": "RGBA",
                "size_wh": list(SOURCE_SIZE),
                "origin_xy": [0, 0],
                "alpha_bbox_xyxy": list(half.getchannel("A").getbbox()),
                "sha256": sha256_file(half_path),
                "note": "由原图嘴部椭圆压窄后覆盖在推补皮肤上，保留原画笔触。",
            },
            "closed": {
                "file": closed_path.name,
                "mode": "RGBA",
                "size_wh": list(SOURCE_SIZE),
                "origin_xy": [0, 0],
                "alpha_bbox_xyxy": list(closed.getchannel("A").getbbox()),
                "sha256": sha256_file(closed_path),
                "note": "推补皮肤覆盖原张口，再画闭口弧线。",
            },
        },
        "preview": {
            "file": preview_path.resolve().relative_to(HERE).as_posix(),
            "size_wh": list(preview.size),
            "sha256": sha256_file(preview_path),
        },
        "integration": {
            "open": "张嘴时用原图，不叠加替换层。",
            "half": "整幅叠加 mouth-half.png。",
            "closed": "整幅叠加 mouth-closed.png。",
            "parameter_suggestion": "ParamMouthOpenY 或等价的自定嘴型参数；本包只交局部层，不绑定 Live2D。",
            "refined_songbook": "tjtg75 只精修书页区域，面部与本层不重叠；精修图合入后用同一编辑区复核对位。",
        },
        "limitations": [
            "只补嘴部，不是完整面部、眼部或服饰分层。",
            "原型是绘本质感；公开正面校样以放大局部展示，不能替代 Live2D 绑定和实际播放验收。",
            "未调用付费服务；由 Pillow 在本地基于原图附近皮肤颜色与纹理重建。",
            "未并入 master，未登记 manifest 或时间线；面部与精修歌本页的对位待 t2ti40 复核。",
        ],
    }
    manifest_path = args.out / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"原画：{args.source}（SHA-256 {SOURCE_SHA256}）")
    print(f"半闭层：{half_path}（alpha bbox {manifest['states']['half']['alpha_bbox_xyxy']}）")
    print(f"闭合层：{closed_path}（alpha bbox {manifest['states']['closed']['alpha_bbox_xyxy']}）")
    print(f"校样：{preview_path}（{preview.size[0]}×{preview.size[1]}）")
    print(f"清单：{manifest_path}")


if __name__ == "__main__":
    main()
