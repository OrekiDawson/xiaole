"""从新版原画取出固定罩口；为活动件预留正确的叠放顺序。"""

import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "review/kiddie-ride-gouache-ride-01-full.png"
OUT = HERE / "layer-prep"
BOX = (970, 1605, 1518, 1706)
RIM = (
    (976, 1629), (981, 1625), (987, 1628), (1000, 1631), (1050, 1641),
    (1120, 1657), (1182, 1672), (1197, 1676), (1210, 1674), (1250, 1665),
    (1280, 1659), (1300, 1656), (1350, 1647), (1400, 1637), (1450, 1627),
    (1488, 1619), (1494, 1619), (1500, 1621), (1505, 1626), (1508, 1631),
    (1506, 1637), (1502, 1632), (1498, 1629), (1492, 1630), (1450, 1638),
    (1400, 1648), (1350, 1658), (1300, 1667), (1250, 1676), (1210, 1685),
    (1205, 1688), (1201, 1694), (1200, 1702), (1191, 1702), (1190, 1691),
    (1192, 1684), (1182, 1680), (1120, 1666), (1050, 1648), (1000, 1639),
    (984, 1635), (981, 1636), (978, 1640), (974, 1637),
)


def main():
    OUT.mkdir(exist_ok=True)
    with Image.open(SOURCE) as source:
        image = source.crop(BOX).convert("RGBA")
        canvas = source.size
        profile = source.info.get("icc_profile")
    scale = 4
    alpha = Image.new("L", tuple(d * scale for d in image.size))
    vertices = [((x - BOX[0]) * scale, (y - BOX[1]) * scale) for x, y in RIM]
    ImageDraw.Draw(alpha).polygon(vertices, fill=255)
    alpha = alpha.resize(image.size, Image.Resampling.LANCZOS)
    # 护框为冷灰。去除手工轮廓边缘混入的紫裙、橙杆、绿叉耳和暖纸像素。
    alpha.putdata([
        value if r - g <= 8 and g - b <= 24 else 0
        for value, (r, g, b, _) in zip(alpha.getdata(), image.getdata(), strict=True)
    ])
    layer = Image.new("RGBA", image.size)
    layer.paste(image, (0, 0), alpha.point(lambda value: 255 if value else 0))
    layer.putalpha(alpha)

    # 固定边框在参考相位叠回，原画须逐像素还原。
    assert Image.alpha_composite(image, layer).tobytes() == image.tobytes()
    assert layer.getpixel((1250 - BOX[0], 1670 - BOX[1]))[3] == 255
    assert layer.getpixel((1259 - BOX[0], 1688 - BOX[1]))[3] == 0
    assert alpha.getextrema() == (0, 255)

    name = "kiddie-ride-fixed-guard-rim"
    layer.save(OUT / f"{name}.png", icc_profile=profile)
    data = {
        "canvas": canvas,
        "bounds_px": BOX,
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "coordinate_space": "full_image_px",
        "parent": "fixed_base",
        "drawn_above": ["drive_rod", "moving_skirt"],
    }
    (OUT / f"{name}.json").write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
