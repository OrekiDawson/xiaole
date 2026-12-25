"""量取两场景木家具的代表色与纹理对比。

用法：
    python3 tools/wood/measure_wood_patches.py \\
        --blocks /path/to/xiaojingtong-wooden-blocks-01.png \\
        --train /path/to/xiaojingtong-toy-train-01.png

只使用 Pillow。输出为 JSON：每个取样块的均值 RGB、HSV、十六进制色值，以及
高通亮度标准差（grain_sd）。块位以原始 2368×1776 图像像素为准；若输入尺寸不同，
会把块位按比例换算。
"""
import argparse
import colorsys
import json
import statistics

from PIL import Image, ImageFilter

BASE_SIZE = (2368, 1776)
PATCHES = [
    ("blocks_top_clean", "blocks", (540, 1070, 710, 1150)),
    ("blocks_top_left", "blocks", (300, 1120, 560, 1160)),
    ("blocks_leg_left", "blocks", (420, 1300, 480, 1480)),
    ("blocks_leg_right", "blocks", (1500, 1330, 1540, 1600)),
    ("train_top_clean", "train", (1880, 960, 2160, 1060)),
    ("train_top_front", "train", (1400, 1180, 1800, 1220)),
    ("train_leg", "train", (1180, 1310, 1225, 1420)),
    ("train_apron", "train", (1600, 1340, 1800, 1390)),
]


def scale_box(box, size):
    sx = size[0] / BASE_SIZE[0]
    sy = size[1] / BASE_SIZE[1]
    return tuple(int(round(v * (sx if i % 2 == 0 else sy))) for i, v in enumerate(box))


def measure(im, box):
    r = im.crop(box)
    g = r.convert("L")
    hp = g.filter(ImageFilter.GaussianBlur(6))
    px = list(r.getdata())
    n = len(px)
    mr, mg, mb = [sum(p[i] for p in px) / n for i in range(3)]
    h, s, v = colorsys.rgb_to_hsv(mr / 255, mg / 255, mb / 255)
    grain = statistics.pstdev([a - b for a, b in zip(g.getdata(), hp.getdata())])
    return {
        "box": list(box),
        "mean_rgb": [round(mr), round(mg), round(mb)],
        "hex": "#%02X%02X%02X" % (round(mr), round(mg), round(mb)),
        "hsv": [round(h * 360), round(s * 100), round(v * 100)],
        "grain_sd": round(grain, 1),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blocks", required=True)
    ap.add_argument("--train", required=True)
    args = ap.parse_args()
    images = {
        "blocks": Image.open(args.blocks).convert("RGB"),
        "train": Image.open(args.train).convert("RGB"),
    }
    out = {"patches": {}}
    for name, scene, box in PATCHES:
        im = images[scene]
        out["patches"][name] = measure(im, scale_box(box, im.size))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
