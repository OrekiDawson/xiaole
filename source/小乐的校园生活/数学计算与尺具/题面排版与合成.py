"""重建 S02 的三角形草稿、春秋校服长裤和正式待审画面。"""

import argparse
from pathlib import Path
from runpy import run_path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, PngImagePlugin

SOURCE = Path(__file__).resolve().parent
PERSPECTIVE = run_path(
    str(SOURCE.parent / "图形化编程" / "屏幕绘制与合成.py")
)["perspective_coefficients"]
PAPER = ((1078, 1233), (758, 1031), (1137, 913), (1455, 1065))
TROUSERS_ON_PREVIEW = (
    (603, 780), (782, 706), (853, 670), (916, 643), (963, 645),
    (973, 690), (947, 731), (901, 756), (826, 793), (820, 900),
    (607, 900), (593, 861),
)


def draw_exercise(font_file):
    sheet = Image.new("RGBA", (960, 700))
    draw = ImageDraw.Draw(sheet)
    ink = (70, 67, 63, 211)
    main_font = ImageFont.truetype(font_file, 52)
    label_font = ImageFont.truetype(font_file, 42)
    draw.line(((200, 302), (410, 110), (712, 302), (200, 302)), fill=ink, width=6)
    for top in range(117, 300, 25):
        draw.line((410, top, 410, min(top + 14, 302)), fill=ink, width=4)
    draw.line(((410, 281), (431, 281), (431, 302)), fill=ink, width=4)
    draw.text((451, 339), "8 m", font=label_font, fill=ink, anchor="mm")
    draw.text((435, 228), "3 m", font=label_font, fill=ink, anchor="lm")
    draw.text((176, 434), "8 m × 3 m ÷ 2", font=main_font, fill=ink, anchor="la")
    draw.text((275, 520), "= 12 m²", font=main_font, fill=ink, anchor="la")
    return sheet


def color_shoes(image):
    outlines = (
        ((549, 890), (555, 875), (571, 858), (590, 851), (600, 840),
         (601, 859), (594, 900), (548, 900)),
        ((627, 830), (646, 839), (675, 837), (692, 829), (693, 843),
         (702, 855), (701, 867), (680, 876), (648, 886), (626, 889)),
        ((696, 894), (705, 884), (715, 881), (735, 888), (749, 900), (699, 900)),
    )
    mask = Image.new("L", image.size)
    draw = ImageDraw.Draw(mask)
    for outline in outlines:
        draw.polygon(
            [(round(x * image.width / 1350), round(y * image.height / 900)) for x, y in outline],
            fill=255,
        )
    hue, saturation, value = image.convert("HSV").split()
    blue = hue.point(lambda h: round(255 * max(0, min((h - 123) / 17, (183 - h) / 12, 1))))
    colored = saturation.point(lambda s: round(255 * max(0, min((s - 26) / 48, 1))))
    selected = ImageChops.multiply(ImageChops.multiply(blue, colored), mask.filter(ImageFilter.GaussianBlur(2)))
    warm_gray = Image.merge("RGB", tuple(value.point(lambda v: round(71 + v * .68 + offset)) for offset in (9, 7, 3)))
    return Image.composite(warm_gray, image, selected), selected


def composite(base, revision, sheet):
    repaired = revision.resize(base.size, Image.Resampling.LANCZOS)
    clothing_mask = Image.new("L", base.size)
    mask_points = [
        (round(x * base.width / 1350), round(y * base.height / 900))
        for x, y in TROUSERS_ON_PREVIEW
    ]
    ImageDraw.Draw(clothing_mask).polygon(mask_points, fill=255)
    clothing_mask = clothing_mask.filter(ImageFilter.GaussianBlur(8))
    seated = Image.composite(repaired, base, clothing_mask)
    seated, shoe_mask = color_shoes(seated)
    width, height = sheet.size
    transform = PERSPECTIVE(PAPER, ((0, 0), (width, 0), (width, height), (0, height)))
    ink = sheet.transform(base.size, Image.Transform.PERSPECTIVE, transform, Image.Resampling.BICUBIC)
    finished = Image.alpha_composite(seated.convert("RGBA"), ink).convert("RGB")
    edited = ImageChops.lighter(ImageChops.lighter(clothing_mask, shoe_mask), ink.getchannel("A"))
    outside = edited.point(lambda alpha: 0 if alpha else 255).convert("RGB")
    assert not ImageChops.multiply(ImageChops.difference(finished, base), outside).getbbox()
    return finished


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="成图输出目录")
    parser.add_argument(
        "--font", type=Path,
        default=Path("/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"),
    )
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    original = Image.open(SOURCE / "空白纸面原始回图-01.png")
    assert original.size == (2496, 1664)
    revision = Image.open(SOURCE / "长裤精修原始回图-01.png").convert("RGB")
    sheet = draw_exercise(args.font)
    finished = composite(original.convert("RGB"), revision, sheet)
    metadata = PngImagePlugin.PngInfo()
    for name, value in original.text.items():
        metadata.add_text(name, value)
    metadata.add_itxt("Description", "AI 生成底稿与裤装局部精修，原创数学题面确定性排版合成。")
    sheet.save(args.output / "三角形面积题面-01.png")
    finished.save(args.output / "课桌前算三角形面积-01.png", pnginfo=metadata)
    finished.resize((1800, 1200), Image.Resampling.LANCZOS).save(
        args.output / "课桌前算三角形面积-01.webp", quality=91
    )


if __name__ == "__main__":
    main()
