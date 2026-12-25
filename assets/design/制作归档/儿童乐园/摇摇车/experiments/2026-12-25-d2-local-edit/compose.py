"""D2 局部合成与静态校样。坐标以 1952×2080 的候选 02 高清图为准。"""

import argparse
import hashlib
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "2026-12-25-d2-r2-seedream" / "kiddie-ride-d2-r2-candidate-02.png"
SIZE = (1952, 2080)
BASE_SHA256 = "214306a1b22e77836a86283464c8e83a0c4ac2e504ff6ce8dbe0b42f3126d5d0"
# 从左侧底座前缘沿车头灯与活动车壳下缘描到后罩，再沿底座上沿闭合。
EDIT_OUTLINE = (
    (507, 1507), (563, 1497), (576, 1460), (607, 1443), (653, 1438),
    (690, 1428), (705, 1418), (717, 1406), (725, 1386), (729, 1363),
    (800, 1355), (877, 1347), (958, 1338), (1021, 1331), (1065, 1327),
    (1097, 1324), (1132, 1320), (1168, 1317), (1240, 1311), (1285, 1303),
    (1315, 1290), (1346, 1268), (1370, 1249), (1390, 1241), (1450, 1231),
    (1528, 1221), (1548, 1213), (1555, 1238),
    (1563, 1254),
    (1628, 1265), (1735, 1290), (1795, 1323), (1817, 1360), (1828, 1412),
    (1828, 1597), (1800, 1621), (1650, 1636), (1470, 1646), (1285, 1654),
    (1122, 1654), (1025, 1646), (930, 1634), (835, 1624), (722, 1615),
    (614, 1615), (527, 1607), (501, 1586), (499, 1539),
)
CHASSIS = (470, 1175, 1850, 1668)
FACE = (765, 55, 1185, 465)


def open_image(path):
    with Image.open(path) as source:
        return source.convert("RGBA"), source.info.get("icc_profile")


def save(image, path, profile=None):
    with path.open("xb") as stream:
        image.save(stream, format="PNG", icc_profile=profile)


def make_masks():
    envelope = Image.new("L", SIZE)
    ImageDraw.Draw(envelope).polygon(EDIT_OUTLINE, fill=255)
    # 先内缩再羽化。相乘确保羽化权重完全限制在允许修改的区域内。
    inner = envelope.filter(ImageFilter.MinFilter(5))
    alpha = ImageChops.multiply(envelope, inner.filter(ImageFilter.GaussianBlur(1.4)))
    return envelope, alpha


def verify_protected(base, result, envelope):
    outside = ImageChops.invert(envelope)
    for before, after in zip(base.split(), result.split(), strict=True):
        diff = ImageChops.difference(before, after)
        if ImageChops.multiply(diff, outside).getbbox():
            raise ValueError("允许修改区外出现像素变化。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="新建的输出目录")
    parser.add_argument("--aligned-edit", type=Path, help="已人工对齐到底图坐标的 RGBA/RGB 全图")
    args = parser.parse_args()
    if hashlib.sha256(BASE.read_bytes()).hexdigest() != BASE_SHA256:
        parser.error("底图校验值与遮罩对应的候选 02 原件不符。")
    base, profile = open_image(BASE)
    if base.size != SIZE:
        parser.error("底图尺寸与候选 02 的遮罩坐标不符。")
    envelope, alpha = make_masks()
    if args.aligned_edit:
        edit, edit_profile = open_image(args.aligned_edit)
        if edit.size != SIZE or edit.getchannel("A").getextrema() != (255, 255):
            parser.error("编辑图必须已人工套准 1952×2080 底图且完全不透明。")
        if edit_profile and edit_profile != profile:
            parser.error("编辑图的 ICC 配置与底图不同，请先统一色彩空间。")
        composite = Image.composite(edit, base, alpha)
        verify_protected(base, composite, envelope)
        portrait = composite.copy()
        portrait.thumbnail((90, 90), Image.Resampling.LANCZOS)
        preview = Image.new("RGBA", (90, 90), (0, 0, 0, 0))
        preview.paste(portrait, ((90 - portrait.width) // 2, (90 - portrait.height) // 2))
        outputs = {
            "d2-full.png": composite,
            "d2-face.png": composite.crop(FACE),
            "d2-90dp-1x.png": preview,
            "d2-chassis.png": composite.crop(CHASSIS),
        }
    else:
        overlay = Image.new("RGBA", SIZE, (235, 46, 110, 0))
        overlay.putalpha(alpha.point(lambda value: value * 72 // 255))
        outputs = {
            "d2-edit-envelope.png": envelope,
            "d2-compositing-mask.png": alpha,
            "d2-mask-preview.png": Image.alpha_composite(base, overlay).crop(CHASSIS),
        }
    args.output.mkdir(parents=True, exist_ok=False)
    for name, image in outputs.items():
        path = args.output / name
        save(image, path, profile if image.mode == "RGBA" else None)
        print(f"{name}	{image.width}×{image.height}	{hashlib.sha256(path.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
