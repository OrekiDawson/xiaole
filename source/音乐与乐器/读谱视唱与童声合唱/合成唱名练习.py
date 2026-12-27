"""在原画纸页上合成原创唱名练习，保留纸纹、光影和原图标识。"""
from argparse import ArgumentParser
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin


def practice_ink(font_path, right=False):
    ink = Image.new('RGBA', (620, 880))
    pen = ImageDraw.Draw(ink)
    heading = ImageFont.truetype(str(font_path), 50)
    body = ImageFont.truetype(str(font_path), 41)
    gray = (81, 68, 51, 180)
    pen.text((310, 118), '唱名练习' if right else '跟着数拍', fill=gray, font=heading, anchor='mm')
    for index, row in enumerate(('1  do', '2  re', '3  mi') if right else ('预备', '轻点', '停稳')):
        y = 278 + index * 160
        pen.text((310, y), row, fill=gray, font=body, anchor='mm')
        pen.line((156, y + 58, 464, y + 58), fill=(118, 103, 84, 96), width=3)
    return ink


def warp_ink(ink, size, points):
    width, height = ink.size
    scale = size[0] / 1050
    matrix, values = [], []
    for (px, py), (u, v) in zip(points, ((0, 0), (width, 0), (width, height), (0, height))):
        x, y = px * scale, py * scale
        matrix.extend(((x, y, 1, 0, 0, 0, -u * x, -u * y), (0, 0, 0, x, y, 1, -v * x, -v * y)))
        values.extend((u, v))
    coeff = np.linalg.solve(matrix, values)
    return ink.transform(size, Image.Transform.PERSPECTIVE, coeff, Image.Resampling.BICUBIC)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--font', required=True, type=Path)
    args = parser.parse_args()
    with Image.open(args.source) as original:
        source = original.convert('RGBA')
        metadata = PngImagePlugin.PngInfo()
        for key, value in original.text.items():
            metadata.add_text(key, value)
        profile = original.info.get('icc_profile')
        exif = original.info.get('exif')
    left = ((848, 329), (873, 339), (771, 525), (743, 507))
    right = ((880, 338), (922, 345), (807, 545), (776, 527))
    source.alpha_composite(warp_ink(practice_ink(args.font), source.size, left))
    source.alpha_composite(warp_ink(practice_ink(args.font, right=True), source.size, right))
    options = {'pnginfo': metadata}
    if profile:
        options['icc_profile'] = profile
    if exif:
        options['exif'] = exif
    source.convert('RGB').save(args.output, **options)


if __name__ == '__main__':
    main()
