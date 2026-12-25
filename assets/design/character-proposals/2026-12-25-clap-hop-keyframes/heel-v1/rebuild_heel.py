#!/usr/bin/env python3
"""Make a heel-down alternate for the archived clap recovery keyframe."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "frames" / "clap-recovery.png"
SOURCE_SHA = "fd79d569dc687fe94aaf8c2969d85efc176ab2196aea3cdd8d0553cf829b2590"
BOX = (611, 1130, 1065, 1584)
FLOOR = 1549
ROTATION = 51
TOE = (805, 1535)
TARGET_TOE_X = 652
ANKLE = (874, 1351)
HEM = 1155
LEG = [
    (649,1159),(669,1155),(698,1152),(730,1144),(744,1136),(748,1155),
    (751,1169),(765,1182),(790,1201),(806,1220),(824,1246),(837,1275),
    (849,1293),(865,1312),(881,1336),(894,1362),(888,1383),(865,1396),
    (834,1381),(819,1367),(803,1345),(786,1325),(772,1311),
    (748,1284),(729,1260),(703,1231),(672,1205),(657,1180),
]
SHOE = [
    (800,1381),(805,1368),(818,1361),(843,1361),(854,1369),(866,1371),
    (886,1356),(885,1333),(884,1321),(897,1313),(909,1315),(917,1325),
    (916,1334),(932,1347),(952,1364),(963,1382),(966,1393),(957,1411),
    (948,1428),(939,1439),(930,1462),(918,1486),(900,1502),(880,1518),
    (856,1532),(833,1540),(814,1544),(798,1540),(787,1535),(782,1525),
    (781,1510),(785,1493),(792,1474),(801,1459),(804,1443),(811,1428),
    (809,1417),(806,1402),(801,1394),
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def layer(im, points):
    x0, y0, _, _ = BOX
    matte = Image.new("L", im.size)
    ImageDraw.Draw(matte).polygon([(x-x0, y-y0) for x,y in points], fill=255)
    art = im.copy()
    art.putalpha(matte)
    return art


def rotate_shoe(shoe):
    x0, y0, _, _ = BOX
    pivot = (TOE[0]-x0, TOE[1]-y0)
    turned = shoe.rotate(-ROTATION, resample=Image.Resampling.BICUBIC, center=pivot)
    # Derive the vertical translation from the opaque support edge.
    bottom = turned.getchannel("A").point(lambda a: 255 if a >= 210 else 0).getbbox()[3] - 1 + y0
    dx, dy = TARGET_TOE_X-TOE[0], FLOOR-bottom
    turned = turned.transform(turned.size, Image.Transform.AFFINE, (1,0,-dx,0,1,-dy))
    theta = math.radians(ROTATION)
    x, y = ANKLE[0]-TOE[0], ANKLE[1]-TOE[1]
    ankle = (
        TARGET_TOE_X + math.cos(theta)*x - math.sin(theta)*y,
        TOE[1] + dy + math.sin(theta)*x + math.cos(theta)*y,
    )
    return turned, ankle


def stretch_leg(leg, endpoint):
    x0, y0, _, _ = BOX
    width, height = leg.size
    ax, ay = endpoint[0]-ANKLE[0], endpoint[1]-ANKLE[1]
    mesh = []
    # Pin the original hem. Shift the sock/ankle to the rotated shoe while easing in.
    bands = [(y, (y-y0) + max(0, min(1.12, (y-HEM)/(ANKLE[1]-HEM))) * ay)
             for y in range(y0, y0+height+4, 4)]
    for (top, out_top), (bottom, out_bottom) in zip(bands, bands[1:]):
        t0, t1 = (max(0, min(1.12, (y-HEM)/(ANKLE[1]-HEM))) for y in (top, bottom))
        y1, y2 = round(out_top), round(out_bottom)
        if y1 >= height:
            break
        if y2 > y1:
            mesh.append(((0, y1, width, y2), (
                -ax*t0, top-y0, -ax*t1, bottom-y0,
                width-ax*t1, bottom-y0, width-ax*t0, top-y0,
            )))
    return leg.transform(leg.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)


def rebuild(out):
    if digest(SOURCE) != SOURCE_SHA:
        raise ValueError("Unexpected clap recovery keyframe")
    with Image.open(SOURCE) as im:
        full = im.convert("RGBA")
    original = full.crop(BOX)
    shoe, leg = layer(original, SHOE), layer(original, LEG)
    old = ImageChops.lighter(shoe.getchannel("A"), leg.getchannel("A"))
    old = old.filter(ImageFilter.MaxFilter(37))
    clean = original.copy()
    # Take paper from farther right in the same vertical band, preserving the old contact shadow.
    values = full.load()
    for y in range(old.height):
        for x in range(old.width):
            if not old.getpixel((x,y)):
                continue
            px, py = x + BOX[0], y + BOX[1]
            if py < 1510:
                quiet_x = 1010 + (px % 93)
            else:
                quiet_x = 1015 + (px % 41)
            clean.putpixel((x,y), values[quiet_x, py])
    # Blend at the reconstruction edge while leaving the edited hem below the shorts.
    old = ImageChops.lighter(
        old.filter(ImageFilter.MinFilter(13)).filter(ImageFilter.GaussianBlur(3.2)),
        ImageChops.lighter(shoe.getchannel("A"), leg.getchannel("A")),
    )
    top = Image.new("L", original.size, 255)
    draw = ImageDraw.Draw(top)
    draw.rectangle((0, 0, original.width, HEM-BOX[1]), fill=0)
    for dx in range(1, 15):
        y = HEM-BOX[1]+dx
        draw.line((0, y, original.width-1, y), fill=round(dx*255/15))
    old = ImageChops.darker(old, top)
    under = clean.copy()
    under.putalpha(old)
    next_shoe, endpoint = rotate_shoe(shoe)
    next_leg = stretch_leg(leg, endpoint)
    patch = Image.alpha_composite(under, next_leg)
    patch.alpha_composite(next_shoe)
    patch.putalpha(ImageChops.darker(patch.getchannel("A"), top))
    changed = Image.new("RGBA", full.size)
    changed.paste(patch, BOX[:2])
    after = Image.alpha_composite(full, changed)
    if after.getchannel("A").getextrema() != (255,255):
        raise RuntimeError("The recovered keyframe exposes transparent pixels")
    out.mkdir(parents=True, exist_ok=True)
    changed.save(out / "clap-recovery-heel-patch.png", compress_level=9)
    review_box = (292, 1100, 1080, 1605)
    a, b = full.crop(review_box), after.crop(review_box)
    board = Image.new("RGB", (a.width, a.height*2+6), "#efe3ce")
    board.paste(a, (0,0))
    board.paste(b, (0,a.height+6))
    review_path = out / "clap-recovery-heel-check.png"
    board.save(review_path, compress_level=9)
    sole = next_shoe.getchannel("A").load()
    floor_x = [
        x + BOX[0] for x in range(next_shoe.width)
        if max(sole[x, y-BOX[1]] for y in range(FLOOR-7, FLOOR+2)) >= 210
    ]
    data = {
        "source": f"../frames/{SOURCE.name}", "source_sha256": SOURCE_SHA,
        "patch": "clap-recovery-heel-patch.png", "patch_sha256": digest(out/"clap-recovery-heel-patch.png"),
        "preview": review_path.name, "preview_sha256": digest(review_path),
        "canvas_wh": list(full.size), "origin_xy": [0,0],
        "patch_bbox_xyxy": changed.getbbox(), "authorized_crop_xyxy": BOX,
        "shoe_rotation_clockwise_deg": ROTATION, "target_ankle_xy": [round(v,2) for v in endpoint],
        "sole_near_floor_x_range": [min(floor_x),max(floor_x)], "floor_y": FLOOR,
    }
    (out/"manifest.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    rebuild(parser.parse_args().out)
