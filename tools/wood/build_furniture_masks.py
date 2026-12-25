"""按 masks.json 复算搭积木与木火车两场景的家具局部编辑掩膜。

用法：
    python3 tools/wood/build_furniture_masks.py \\
        --blocks /path/to/xiaojingtong-wooden-blocks-01.png \\
        --train /path/to/xiaojingtong-toy-train-01.png \\
        --layers /path/to/toy-train/push-v1 \\
        --out /tmp/furniture-masks

--layers 指向 art/laptop-toy-train-push 的 push-v1 目录，用其中的轨道、车体、
车轮和推车手 alpha 保护木火车场景的玩具。缺少该目录时仍可生成掩膜，但只保留
多边形保护；输出会提示未扣除道具层。
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
MASK_JSON = ROOT / "assets/design/制作归档/评审记录/2026-12-25-furniture-consistency/masks.json"
BASE_SIZE = (2368, 1776)


def build(size, allowed, protect, layers, dilate):
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    sx, sy = size[0] / BASE_SIZE[0], size[1] / BASE_SIZE[1]
    for polygon in allowed:
        draw.polygon([(round(x * sx), round(y * sy)) for x, y in polygon], fill=255)
    for polygon in protect:
        draw.polygon([(round(x * sx), round(y * sy)) for x, y in polygon], fill=0)
    if layers:
        union = Image.new("L", size, 0)
        for name in layers:
            layer = Image.open(name).convert("RGBA").getchannel("A")
            if layer.size != size:
                layer = layer.resize(size)
            bit = layer.point(lambda x: 255 if x > 8 else 0)
            union = Image.composite(Image.new("L", size, 255), union, bit)
        if dilate:
            union = union.filter(ImageFilter.MaxFilter(dilate * 2 + 1))
        mask = Image.composite(Image.new("L", size, 0), mask, union)
    return mask


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blocks", required=True)
    ap.add_argument("--train", required=True)
    ap.add_argument("--layers", help="push-v1 目录，含 track.png、train-body.png 等")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    data = json.loads(MASK_JSON.read_text(encoding="utf-8"))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for scene, image_path in (("blocks", args.blocks), ("train", args.train)):
        info = data[scene]
        im = Image.open(image_path)
        layers = []
        if scene == "train":
            if args.layers:
                layers = [str(Path(args.layers) / name) for name in info["protect_layers"]]
            else:
                print("提示：未提供 --layers，木火车掩膜未扣除轨道、车体、车轮和推车手。")
        mask = build(im.size, info["allowed_polygons"], info["protect_polygons"],
                     layers, info.get("protect_layer_dilate_px", 0))
        target = out / f"{scene}-furniture-mask.png"
        mask.save(target)
        print(f"{scene}: {target} 允许区域 {sum(mask.histogram()[128:]) / (im.width * im.height):.1%}")


if __name__ == "__main__":
    main()
