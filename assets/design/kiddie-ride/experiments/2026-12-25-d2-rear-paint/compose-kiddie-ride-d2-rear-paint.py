"""把后罩重绘放回第二轮合成稿，校验保留区。"""

import argparse
import hashlib
from pathlib import Path
from random import Random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "2026-12-25-d2-chassis-refine"
BASE = PREVIOUS / "review" / "kiddie-ride-d2-chassis-refine-full.png"
CROP = (448, 1096, 1880, 1676)
FACE = (765, 55, 1185, 465)
# 后罩原轮廓与新投影共同占据的区域，沿上车壳的边缘收口。
REAR = [(553, 239), (657, 228), (736, 218), (787, 210), (831, 196),
        (877, 164), (920, 151), (984, 141), (1064, 128), (1099, 155),
        (1202, 181), (1288, 210), (1350, 244), (1398, 300), (1398, 462),
        (1361, 512), (1304, 539), (1200, 549), (1050, 557), (902, 569),
        (745, 568), (623, 552), (591, 515), (584, 451), (584, 380),
        (561, 335), (561, 280)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("render", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with Image.open(BASE) as image:
        before = image.convert("RGBA")
        profile = image.info.get("icc_profile")
    with Image.open(args.render) as image:
        paint = image.convert("RGBA")
    underlay = before.crop(CROP)
    if paint.size != underlay.size:
        parser.error("重绘画幅必须为 1432×580。")
    with Image.open(PREVIOUS / "seam-mask" / "kiddie-ride-d2-chassis-refine-envelope.png") as image:
        previous_allowed = image.crop(CROP)
    outline = Image.new("L", paint.size)
    ImageDraw.Draw(outline).polygon(REAR, fill=255)
    # 原先窄缝上段包含残余绿色挂件，清除范围止于车壳下缘。
    ImageDraw.Draw(previous_allowed).polygon(
        [(553, 239), (650, 228), (650, 252), (553, 260)], fill=255)
    envelope = ImageChops.multiply(outline, previous_allowed)
    crisp = envelope.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    feather = envelope.filter(ImageFilter.MinFilter(19)).filter(ImageFilter.GaussianBlur(12))
    blend_zones = Image.new("L", paint.size)
    guides = ImageDraw.Draw(blend_zones)
    # 加宽天空与底座上的过渡，保留车壳接线、窗框和新零件边缘。
    guides.rectangle((552, 307, 671, 425), fill=255)
    guides.rectangle((1322, 195, 1431, 548), fill=255)
    guides.rectangle((685, 565, 1350, 579), fill=255)
    alpha = ImageChops.multiply(envelope, Image.composite(
        feather, crisp, blend_zones.filter(ImageFilter.GaussianBlur(8))))
    # 固定种子的低幅纸纹独立于旧图，避免把旧窗框的轮廓混回新罩。
    random = Random(232)
    grain = Image.frombytes("L", paint.size,
                            bytes(128 + random.randrange(-3, 4) for _ in range(paint.width * paint.height)))
    paint = Image.merge("RGBA", (*[ImageChops.add(channel, grain, offset=-128)
                                   for channel in paint.split()[:3]],
                        paint.getchannel("A")))
    merged = Image.composite(paint, underlay, alpha)
    untouched = ImageChops.invert(envelope)
    for a, b in zip(merged.split(), underlay.split(), strict=True):
        assert ImageChops.multiply(ImageChops.difference(a, b), untouched).getbbox() is None
    full = before.copy()
    full.paste(merged, CROP[:2])
    tiny = full.copy()
    tiny.thumbnail((90, 90), Image.Resampling.LANCZOS)
    square = Image.new("RGBA", (90, 90))
    square.paste(tiny, ((90 - tiny.width) // 2, (90 - tiny.height) // 2))
    args.output.mkdir(parents=True, exist_ok=False)
    outputs = {"full": full, "face": full.crop(FACE), "90dp-1x": square,
               "chassis": merged, "rear-envelope": envelope}
    for name, image in outputs.items():
        path = args.output / f"kiddie-ride-d2-rear-paint-{name}.png"
        image.save(path, icc_profile=profile if image.mode == "RGBA" else None)
        print(path.name, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
