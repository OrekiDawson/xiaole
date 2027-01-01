"""整理尺具刻线和铅笔线起点，保留手指、尺身和纸面。"""

import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, PngImagePlugin

ROOT = Path(__file__).resolve().parent
RULER_EDGES = (
    ((1118, 992), (1550, 794), 60, (-8, -17)),
    ((1072, 980), (1157, 781), 22, (16, 7)),
    ((1404, 688), (1568, 738), 17, (-5, 16)),
)
# 选区位于尺身内侧，避开纸面、手指、尺缘高光与投影。
RULER_STRIPS = (
    ((1103, 996), (1063, 940), (1512, 754), (1543, 750), (1563, 789)),
    ((1068, 984), (1154, 780), (1186, 786), (1104, 989)),
    ((1402, 674), (1582, 729), (1567, 755), (1399, 704)),
)


def ruler_ticks(image):
    mask = Image.new("L", image.size)
    draw = ImageDraw.Draw(mask)
    for area in RULER_STRIPS:
        draw.polygon(area, fill=255)
    # 窄刻线由附近透明尺面的中位色填平，底色明暗仍来自原图。
    box = mask.getbbox()
    left, top, right, bottom = box
    box = (left - 16, top - 16, right + 16, bottom + 16)
    area = image.crop(box)
    smooth = area.filter(ImageFilter.MedianFilter(27)).filter(ImageFilter.GaussianBlur(1.5))
    output = image.copy()
    output.paste(smooth, box[:2], mask.crop(box).filter(ImageFilter.GaussianBlur(2)))
    marks = ImageDraw.Draw(output)
    for (x0, y0), (x1, y1), intervals, (dx, dy) in RULER_EDGES:
        for i in range(intervals + 1):
            x = x0 + (x1 - x0) * i / intervals
            y = y0 + (y1 - y0) * i / intervals
            ratio = 1 if i % 10 == 0 else .66 if i % 5 == 0 else .39
            marks.line((x, y, x + dx * ratio, y + dy * ratio), fill=(104, 130, 137), width=2)
    return output


def trim_graphite(image):
    # 笔线的延伸段下方仍是同一张纸，沿近处纸纹取样。
    box = (965, 1050, 1073, 1110)
    area = image.crop(box)
    sample = image.crop((970, 1069, 1078, 1129))
    mask = Image.new("L", area.size)
    ImageDraw.Draw(mask).line((4, 53, 96, 9), fill=255, width=18)
    area.paste(sample, (0, 0), mask.filter(ImageFilter.GaussianBlur(2.6)))
    output = image.copy()
    output.paste(area, box[:2])
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    original = Image.open(ROOT / "按尺落笔原始回图-01.png")
    assert original.size == (2816, 1584)
    base = original.convert("RGB")
    ruler = ruler_ticks(base)
    finished = trim_graphite(ruler)
    assert ImageChops.difference(finished, base).getbbox()
    info = PngImagePlugin.PngInfo()
    for key, value in original.text.items():
        info.add_text(key, value)
    info.add_itxt("Description", "AI 生成绘本画稿，经尺面刻线与铅笔线端点局部修整。")
    finished.save(args.output / "沿着三角尺画底边-01.png", pnginfo=info)
    finished.resize((1920, 1080), Image.Resampling.LANCZOS).save(
        args.output / "沿着三角尺画底边-01.webp", quality=91
    )


if __name__ == "__main__":
    main()
