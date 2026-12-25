#!/usr/bin/env python3
"""把 GPT Image 局部修复输出按羽化区域合成回 Seedream 高清原画。

限制修复范围：只替换双手、双脚及其接触绳索所在的四个局部矩形。
用法：
  python3 build_refined_composite.py \
    --base <原画.png> --repair <GPT局部修复.png> --out <高清合成.png>
"""
from argparse import ArgumentParser
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

# 归一化坐标 (x1, y1, x2, y2)，仅覆盖双手、双脚与接触绳段。
EDIT_BOXES = [
    (0.61, 0.29, 0.80, 0.41),  # 上方握绳手与横绳
    (0.29, 0.41, 0.47, 0.55),  # 下方握绳手与横绳
    (0.36, 0.56, 0.60, 0.72),  # 左脚鞋与横绳
    (0.56, 0.67, 0.74, 0.82),  # 右脚鞋与横绳
]
FEATHER_RADIUS = 18


def build_mask(size):
    width, height = size
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    for x1, y1, x2, y2 in EDIT_BOXES:
        draw.rounded_rectangle(
            [round(x1 * width), round(y1 * height), round(x2 * width), round(y2 * height)],
            radius=28,
            fill=255,
        )
    return mask.filter(ImageFilter.GaussianBlur(FEATHER_RADIUS))


def main():
    parser = ArgumentParser()
    parser.add_argument("--base", required=True, type=Path)
    parser.add_argument("--repair", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    base = Image.open(args.base).convert("RGB")
    repair = Image.open(args.repair).convert("RGB").resize(base.size, Image.Resampling.LANCZOS)
    mask = build_mask(base.size)
    Image.composite(repair, base, mask).save(args.out)
    print(f"saved {args.out} ({base.width}x{base.height})")


if __name__ == "__main__":
    main()
