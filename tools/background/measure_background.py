"""量取场景图四角背景纸面的颜色与纹理对比。

用法：
    python3 tools/background/measure_background.py \\
        --scene 抱鲸鱼=/path/plush.png --scene 搭积木=/path/blocks.png

每个场景取四角内缩 1.2%～7.2% 的方形区块，输出各区块的均值 RGB、HSV 和
亮度标准差。区块亮度标准差大于 15 的角落（生成标记、物体或投影压到角落）
不参与合并均值，并在 `excluded_corners` 中列出。只用 Pillow。
"""
import argparse
import colorsys
import json
import statistics

from PIL import Image


def corner_boxes(w, h):
    return [
        (round(w * 0.012), round(h * 0.012), round(w * 0.072), round(h * 0.072)),
        (w - round(w * 0.072), round(h * 0.012), w - round(w * 0.012), round(h * 0.072)),
        (round(w * 0.012), h - round(h * 0.072), round(w * 0.072), h - round(h * 0.012)),
        (w - round(w * 0.072), h - round(h * 0.072), w - round(w * 0.012), h - round(h * 0.012)),
    ]


def summarize(px):
    n = len(px)
    mr, mg, mb = [sum(p[i] for p in px) / n for i in range(3)]
    h, s, v = colorsys.rgb_to_hsv(mr / 255, mg / 255, mb / 255)
    lum = [0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2] for p in px]
    return {
        "mean_rgb": [round(mr), round(mg), round(mb)],
        "hex": "#%02X%02X%02X" % (round(mr), round(mg), round(mb)),
        "hsv": [round(h * 360), round(s * 100), round(v * 100)],
        "r_minus_b": round(mr - mb),
        "lum_sd": round(statistics.pstdev(lum), 1),
    }


def measure(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    corners = []
    kept = []
    for box in corner_boxes(w, h):
        px = list(im.crop(box).getdata())
        item = summarize(px)
        item["box"] = list(box)
        corners.append(item)
        if item["lum_sd"] <= 15:
            kept.extend(px)
    out = {"size": [w, h], "corners": corners, "excluded_corners": [i + 1 for i, c in enumerate(corners) if c["lum_sd"] > 15]}
    if kept:
        out.update(summarize(kept))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scene", action="append", required=True, help="名称=图片路径")
    args = ap.parse_args()
    result = {"scenes": {}}
    for item in args.scene:
        name, path = item.split("=", 1)
        result["scenes"][name] = measure(path)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
