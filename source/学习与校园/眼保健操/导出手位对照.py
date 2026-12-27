"""从同版原画提取手位局部，导出静态对照。"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[3] / '学习与校园'
CROPS = (
    ('做眼保健操-按揉四白穴-01.png', (895, 335, 1775, 995), '按揉四白穴'),
    ('做眼保健操-揉捏耳垂-01.png', (575, 226, 1135, 646), '揉捏耳垂'),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font', required=True, help='支持简体中文的字体文件')
    parser.add_argument('--font-index', type=int, default=0)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    font = ImageFont.truetype(args.font, 38, index=args.font_index)
    sheet = Image.new('RGB', (1440, 640), '#f8f3e8')
    draw = ImageDraw.Draw(sheet)
    for x, (filename, bounds, caption) in zip((30, 735), CROPS, strict=True):
        with Image.open(ROOT / filename) as image:
            panel = image.crop(bounds).resize((675, 506), Image.Resampling.LANCZOS)
        sheet.paste(panel, (x, 28))
        draw.text((x + 337, 583), caption, fill='#3e3b32', font=font, anchor='mm')
    sheet.save(args.output, quality=93)


if __name__ == '__main__':
    main()
