"""从新版原画提取固定罩口及握持方向盘的两只手。"""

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
HANDS = {
    "screen-left": {
        "box": (575, 730, 698, 836),
        "anchor": (652, 777),
        "sample": (614, 792),
        "outlines": (
            ((584, 802), (583, 796), (586, 789), (586, 782), (590, 774),
             (594, 769), (596, 757), (602, 752), (609, 749), (616, 741),
             (625, 739), (631, 735), (642, 732), (650, 733), (663, 736),
             (670, 739), (674, 744), (664, 747), (654, 753), (647, 760),
             (642, 766), (644, 779), (653, 795), (651, 799), (647, 804),
             (649, 807), (644, 815), (640, 817), (638, 822), (631, 826),
             (618, 830), (607, 828), (598, 826), (591, 820), (587, 813)),
            ((652, 803), (658, 795), (669, 789), (680, 785), (688, 786),
             (690, 794), (688, 802), (685, 812), (681, 809), (674, 803),
             (668, 799), (660, 807), (655, 808)),
        ),
    },
    "screen-right": {
        "box": (792, 795, 933, 900),
        "anchor": (855, 859),
        "sample": (868, 846),
        "outlines": (
            ((795, 838), (799, 830), (807, 822), (820, 813), (830, 806),
             (840, 802), (851, 798), (860, 799), (869, 802), (887, 811),
             (906, 822), (917, 826), (922, 834), (926, 847), (928, 858),
             (928, 872), (925, 879), (913, 887), (902, 893), (890, 895),
             (879, 895), (866, 890), (859, 889), (847, 891), (835, 895),
             (827, 895), (820, 892), (815, 887), (814, 880), (808, 875),
             (805, 868), (806, 863), (800, 857), (797, 853), (796, 849),
             (793, 846)),
        ),
    },
}


def make_cutout(image, box, outlines, keep):
    crop = image.crop(box)
    scale = 4
    alpha = Image.new("L", tuple(d * scale for d in crop.size))
    pen = ImageDraw.Draw(alpha)
    for outline in outlines:
        pen.polygon([((x - box[0]) * scale, (y - box[1]) * scale) for x, y in outline], fill=255)
    alpha = alpha.resize(crop.size, Image.Resampling.LANCZOS)
    r, g, b, _ = (channel.tobytes() for channel in crop.split())
    alpha.frombytes(bytes(value if keep(red, green, blue) else 0
                          for value, red, green, blue in zip(alpha.tobytes(), r, g, b, strict=True)))
    layer = Image.new("RGBA", crop.size)
    layer.paste(crop, (0, 0), alpha.point(lambda value: 255 if value else 0))
    layer.putalpha(alpha)
    assert Image.alpha_composite(crop, layer).tobytes() == crop.tobytes()
    assert alpha.getextrema() == (0, 255)
    return layer


def save_layer(name, layer, data, profile):
    layer.save(OUT / f"{name}.png", icc_profile=profile)
    (OUT / f"{name}.json").write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def main():
    OUT.mkdir(exist_ok=True)
    with Image.open(SOURCE) as source:
        image = source.convert("RGBA")
        profile = source.info.get("icc_profile")
    shared = dict(canvas=image.size, coordinate_space="full_image_px",
                  source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest())
    layer = make_cutout(image, BOX, (RIM,), lambda r, g, b: r - g <= 8 and g - b <= 24)
    assert layer.getpixel((1250 - BOX[0], 1670 - BOX[1]))[3] == 255
    assert layer.getpixel((1259 - BOX[0], 1688 - BOX[1]))[3] == 0
    save_layer("kiddie-ride-fixed-guard-rim", layer,
               dict(shared, bounds_px=BOX, parent="fixed_base", drawn_above=["drive_rod", "moving_skirt"]),
               profile)
    for side, hand in HANDS.items():
        box = hand["box"]
        layer = make_cutout(image, box, hand["outlines"], lambda r, g, b: r - g >= 22 and g - b >= 4)
        x, y = hand["sample"]
        assert layer.getpixel((x - box[0], y - box[1]))[3] == 255
        save_layer(f"kiddie-ride-grip-{side}", layer,
                   dict(shared, bounds_px=box, grip_anchor_px=hand["anchor"], drawn_above=["steering_wheel"]),
                   profile)


if __name__ == "__main__":
    main()
