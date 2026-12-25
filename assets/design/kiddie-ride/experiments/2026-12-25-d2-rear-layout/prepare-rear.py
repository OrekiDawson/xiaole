"""从候选 02 提取后罩局部，并保留全幅套准坐标。"""

import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
BASE = EXPERIMENTS / "2026-12-25-d2-r2-seedream" / "kiddie-ride-d2-r2-candidate-02.png"
MASKS = EXPERIMENTS / "2026-12-25-d2-local-edit" / "masks"
CROP = (904, 1024, 1928, 1744)
# 分界从原有绿色叉耳左侧穿过车底空隙，落在前支承右侧的底座平面。
REAR_LIMIT = [(978, 1200), (978, 1440), (992, 1524), (992, 1670),
              (1870, 1670), (1870, 1170), (978, 1170)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="新建的校样输出目录")
    args = parser.parse_args()
    with Image.open(BASE) as original:
        base = original.convert("RGBA")
    gate = Image.new("L", base.size)
    ImageDraw.Draw(gate).polygon(REAR_LIMIT, fill=255)
    with Image.open(MASKS / "d2-compositing-mask.png") as original:
        rear = ImageChops.multiply(gate, original).crop(CROP)
    with Image.open(MASKS / "d2-edit-envelope.png") as original:
        envelope = ImageChops.multiply(gate, original).crop(CROP)
    crop = base.crop(CROP)
    # 用可见的色块展示边界，原始参考图不带任何遮罩标记。
    pink = Image.new("RGBA", crop.size, (239, 56, 127))
    pink.putalpha(envelope.point(lambda value: value * 64 // 255))
    preview = Image.alpha_composite(crop, pink)
    assert ImageChops.multiply(rear, ImageChops.invert(envelope)).getbbox() is None
    args.output.mkdir(parents=True, exist_ok=False)
    for name, value in (("target", crop), ("mask", rear), ("mask-preview", preview)):
        value.save(args.output / f"kiddie-ride-d2-rear-{name}.png")


if __name__ == "__main__":
    main()
