"""准备和合成 D2 前铰与车尾的独立编辑区。"""

import argparse
import hashlib
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
BASE = EXP / "2026-12-25-d2-gpt-image" / "composite-review" / "d2-full.png"
BASE_SHA256 = "85471e0caca66b6549d309d70981091c499208f523c85f49c85606793fc5e43a"
OLD_ENVELOPE = EXP / "2026-12-25-d2-local-edit" / "masks" / "d2-edit-envelope.png"
CROP = (448, 1096, 1880, 1676)
FACE = (765, 55, 1185, 465)
FRONT_REACH = [(464, 1512), (528, 1500), (555, 1449), (607, 1444),
               (639, 1440), (640, 1600), (569, 1615), (460, 1606)]


def masks(size, repair_front_seam=False):
    with Image.open(OLD_ENVELOPE) as source:
        old = source.copy()
    edit = Image.new("L", size)
    drawing = ImageDraw.Draw(edit)
    drawing.rectangle((449, 1200, 961, 1640), fill=255)
    drawing.rectangle((992, 1196, 1850, 1659), fill=255)
    if repair_front_seam:
        # 回图的近侧支承跨过原两块遮罩之间的窄缝。
        drawing.rectangle((958, 1341, 995, 1640), fill=255)
    allowed = ImageChops.multiply(old, edit)
    ImageDraw.Draw(allowed).polygon(FRONT_REACH, fill=255)
    return allowed, ImageChops.multiply(
        allowed, allowed.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.4))
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--aligned-crop", type=Path, help="按原裁片坐标套准后的 RGB 或 RGBA PNG")
    parser.add_argument("--repair-front-seam", action="store_true", help="补齐前支承穿过的原遮罩窄缝")
    args = parser.parse_args()
    if hashlib.sha256(BASE.read_bytes()).hexdigest() != BASE_SHA256:
        parser.error("合成底图与已归档版本不一致。")
    with Image.open(BASE) as source:
        base = source.convert("RGBA")
        profile = source.info.get("icc_profile")
    envelope, alpha = masks(base.size, args.repair_front_seam)
    target = base.crop(CROP)
    crop_alpha = alpha.crop(CROP)
    if args.aligned_crop:
        with Image.open(args.aligned_crop) as source:
            edited = source.convert("RGBA")
            if source.info.get("icc_profile") not in (None, profile):
                parser.error("请先统一裁片的颜色空间。")
        if edited.size != target.size or edited.getchannel("A").getextrema() != (255, 255):
            parser.error("裁片尺寸或不透明度与原画框不一致。")
        composite = base.copy()
        composite.paste(Image.composite(edited, target, crop_alpha), CROP[:2])
        outside = ImageChops.invert(envelope)
        for before, after in zip(base.split(), composite.split(), strict=True):
            if ImageChops.multiply(ImageChops.difference(before, after), outside).getbbox():
                raise RuntimeError("检测到允许区外的像素变化。")
        thumb = composite.copy()
        thumb.thumbnail((90, 90), Image.Resampling.LANCZOS)
        square = Image.new("RGBA", (90, 90))
        square.paste(thumb, ((90 - thumb.width) // 2, (90 - thumb.height) // 2))
        images = {"full": composite, "face": composite.crop(FACE),
                  "90dp-1x": square, "chassis": composite.crop(CROP)}
    else:
        pink = Image.new("RGBA", target.size, (239, 56, 127))
        pink.putalpha(crop_alpha.point(lambda value: value * 84 // 255))
        images = {"target": target, "mask": crop_alpha, "envelope": envelope,
                  "mask-preview": Image.alpha_composite(target, pink)}
    args.output.mkdir(parents=True, exist_ok=False)
    for name, image in images.items():
        path = args.output / f"kiddie-ride-d2-chassis-refine-{name}.png"
        image.save(path, icc_profile=profile if image.mode == "RGBA" else None)


if __name__ == "__main__":
    main()
