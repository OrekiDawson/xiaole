#!/usr/bin/env python3
"""Add a flat-foot recovery sample to the archived clap pose."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "heel-v1"))
import rebuild_heel as heel  # noqa: E402

HEEL_SHA = "dc97813570d7c1cdce820a2be2a8221f361ddf7b151ff761e7521846330ae76d"
ROTATION = 59
FLOOR = 1549
RIGHT_ORIGIN = (611, 1130)
PADDED_BOX = (611, 1130, 1090, 1645)
LEFT_ANKLE = (527, 1401)
LEFT_SHOE = [
    (459,1397),(466,1392),(481,1393),(490,1398),(501,1407),(509,1419),
    (523,1426),(540,1428),(556,1428),(561,1419),(563,1407),(565,1398),
    (575,1396),(585,1401),(590,1408),(589,1421),(593,1446),(597,1473),
    (599,1496),(603,1512),(600,1524),(588,1531),(562,1536),(536,1540),
    (502,1545),(475,1548),(445,1553),(419,1555),(389,1554),(366,1549),
    (350,1545),(338,1538),(335,1525),(339,1511),(346,1497),(360,1483),
    (378,1474),(397,1465),(411,1455),(428,1444),(421,1440),(419,1434),
    (425,1428),(439,1423),(451,1424),(452,1408),
]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def move(layer, dx, dy):
    return layer.transform(layer.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy))


def traced(source, polygon):
    alpha = Image.new("L", source.size)
    ImageDraw.Draw(alpha).polygon(polygon, fill=255)
    result = Image.new("RGBA", source.size)
    result.paste(source, (0, 0), alpha)
    result.putalpha(alpha)
    return result


def sole_points(shoe, bands):
    opaque = shoe.getchannel("A").point(lambda v: 255 if v >= 224 else 0)
    left, top, right, bottom = opaque.getbbox()
    pixels = opaque.load()
    points = {}
    for name, (a, b) in bands.items():
        low = left + math.floor((right-left)*a)
        high = left + math.ceil((right-left)*b)
        y, x = max((y, x) for y in range(top, bottom) for x in range(low, high) if pixels[x, y])
        points[name] = [x, y]
    return points


def rotate_to_plant(source):
    """Rotate on a padded surface so the outsole never clips before placement."""
    x0, y0, _, _ = PADDED_BOX
    source_points = [(x - x0, y - y0) for x,y in heel.SHOE]
    tile = traced(source.crop(PADDED_BOX), source_points)
    pivot = (heel.TOE[0]-x0, heel.TOE[1]-y0)
    turned = tile.rotate(-ROTATION, resample=Image.Resampling.BICUBIC, center=pivot)
    if turned.getbbox()[3] == turned.height:
        raise RuntimeError("Insufficient padding for the rotated outsole")
    # Match the old landmark's horizontal coordinate, then settle the plantar surface.
    landmark = (954, 1413)

    def point_after_rotation(p, degrees):
        theta = math.radians(degrees)
        x, y = p[0]-heel.TOE[0], p[1]-heel.TOE[1]
        return (heel.TOE[0] + math.cos(theta)*x - math.sin(theta)*y,
                heel.TOE[1] + math.sin(theta)*x + math.cos(theta)*y)

    old_x = point_after_rotation(landmark, heel.ROTATION)[0] + heel.TARGET_TOE_X - heel.TOE[0]
    new_x = point_after_rotation(landmark, ROTATION)[0]
    dx = round(old_x-new_x)
    dy = FLOOR - y0 - (turned.getchannel("A").point(lambda v: 255 if v >= 224 else 0).getbbox()[3]-1)
    placed = move(turned, dx, dy).crop((0, 0, heel.BOX[2]-x0, heel.BOX[3]-y0))
    ankle = point_after_rotation(heel.ANKLE, ROTATION)
    return placed, (ankle[0]+dx, ankle[1]+dy), round(old_x, 3)


def settle_forefoot(shoe):
    """Ease the rounded toe down from heel contact without moving the rear sole."""
    width, height = shoe.size
    x0 = RIGHT_ORIGIN[0]
    stops = [(x0,24),(658,24),(690,20),(710,14),(730,8),(750,1),(765,0),(x0+width,0)]
    mesh = []
    for (a, dy_a), (b, dy_b) in zip(stops, stops[1:]):
        left, right = a-x0, b-x0
        quad = (left,-dy_a, left,height-dy_a, right,height-dy_b, right,-dy_b)
        mesh.append(((left,0,right,height), quad))
    return shoe.transform(shoe.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)


def erase_right(full, original, shoe, leg):
    old_shape = ImageChops.lighter(shoe.getchannel("A"), leg.getchannel("A"))
    wide = old_shape.filter(ImageFilter.MaxFilter(37))
    alpha = ImageChops.lighter(
        wide.filter(ImageFilter.MinFilter(13)).filter(ImageFilter.GaussianBlur(3.2)),
        old_shape,
    )
    keep_hem = Image.new("L", original.size, 255)
    d = ImageDraw.Draw(keep_hem)
    stop = heel.HEM-RIGHT_ORIGIN[1]
    d.rectangle((0, 0, original.width, stop), fill=0)
    for offset in range(1, 15):
        d.line((0, stop+offset, original.width-1, stop+offset), fill=round(offset*255/15))

    fill = Image.new("RGBA", original.size)
    donor = full.load()
    result = fill.load()
    a = alpha.load()
    for row in range(fill.height):
        y = row + RIGHT_ORIGIN[1]
        for column in range(fill.width):
            if a[column, row]:
                x = column + RIGHT_ORIGIN[0]
                sample = 1010 + x % 93 if y < 1510 else 1015 + x % 41
                result[column, row] = donor[sample,y]
    fill.putalpha(alpha)
    return fill, keep_hem


def full_layer(tile, size, origin=RIGHT_ORIGIN):
    result = Image.new("RGBA", size)
    result.paste(tile, origin)
    return result


def save_png(out, name, layer):
    path = out / name
    layer.save(path, compress_level=9)
    return {"file": name, "sha256": sha(path), "mode": layer.mode,
            "origin_xy": [0,0], "size_wh": list(layer.size), "bbox_xyxy": list(layer.getbbox())}


def rebuild(out):
    old_heel = HERE.parent / "heel-v1" / "clap-recovery-heel-patch.png"
    if sha(heel.SOURCE) != heel.SOURCE_SHA or sha(old_heel) != HEEL_SHA:
        raise ValueError("The recovery frame or heel-down sample has changed")
    with Image.open(heel.SOURCE) as photo:
        full = photo.convert("RGBA")
    with Image.open(old_heel) as patch:
        heel_pose = Image.alpha_composite(full, patch)
    original = full.crop(heel.BOX)
    old_shoe = heel.layer(original, heel.SHOE)
    original_leg = heel.layer(original, heel.LEG)
    reveal, hem = erase_right(full, original, old_shoe, original_leg)
    right_shoe, right_ankle, heel_x = rotate_to_plant(full)
    right_shoe = settle_forefoot(right_shoe)
    right_leg = heel.stretch_leg(original_leg, right_ankle)
    left_shoe = traced(full, LEFT_SHOE)
    # Sample the cast shadow color from the vicinity of the original right shoe.
    shadow_alpha = Image.new("L", original.size)
    x0, y0 = RIGHT_ORIGIN
    ImageDraw.Draw(shadow_alpha).ellipse(
        (727-x0, FLOOR-y0-6, 897-x0, FLOOR-y0+9), fill=174
    )
    contact_shadow = Image.new("RGBA", original.size, full.getpixel((889,1540)))
    contact_shadow.putalpha(shadow_alpha.filter(ImageFilter.GaussianBlur(4)))
    right_parts = {
        "screen-right-reveal.png": reveal,
        "screen-right-contact-shadow.png": contact_shadow,
        "screen-right-lower-leg.png": right_leg,
        "screen-right-shoe.png": right_shoe,
    }

    right_patch = Image.new("RGBA", original.size)
    for part in right_parts.values():
        right_patch.alpha_composite(part)
    right_patch.putalpha(ImageChops.darker(right_patch.getchannel("A"), hem))
    placed_patch = full_layer(right_patch, full.size)
    plant = Image.alpha_composite(full, placed_patch)
    if plant.getchannel("A").getextrema() != (255,255):
        raise RuntimeError("The contact sample has holes")
    delta = placed_patch.getbbox()
    rgb_diff = ImageChops.difference(full.convert("RGB"), plant.convert("RGB")).getbbox()
    if (rgb_diff is None or delta is None or rgb_diff[0] < delta[0] or rgb_diff[1] < delta[1]
            or rgb_diff[2] > delta[2] or rgb_diff[3] > delta[3]):
        raise RuntimeError("Changed pixels outside the replacement")

    bands = {"forefoot": (0.12,0.4), "heel": (0.70,0.94)}
    right_ground = {
        name: [px+RIGHT_ORIGIN[0], py+RIGHT_ORIGIN[1]]
        for name,(px,py) in sole_points(right_shoe,bands).items()
    }
    left_ground = sole_points(left_shoe,bands)
    if abs(right_ground["forefoot"][1] - right_ground["heel"][1]) > 2:
        raise RuntimeError("The plantar contacts do not share the same ground line")
    if max(abs(p[1]-FLOOR) for p in right_ground.values()) > 3:
        raise RuntimeError("The shoe does not meet the intended ground line")

    out.mkdir(parents=True, exist_ok=True)
    patch_info = save_png(out, "clap-recovery-plant-patch.png", placed_patch)
    layer_info = [
        save_png(out, "screen-left-shoe.png", left_shoe),
        *(save_png(out, name, full_layer(part, full.size)) for name,part in right_parts.items()),
    ]
    # The common top-level fade is exposed for animation rigs that use separate parts.
    hem_path = out / "screen-right-hem-mask.png"
    full_hem = Image.new("L", full.size)
    full_hem.paste(hem, RIGHT_ORIGIN)
    full_hem.save(hem_path, compress_level=9)

    review_box = (303, 1110, 1010, 1570)
    width, height = review_box[2]-review_box[0], review_box[3]-review_box[1]
    preview = Image.new("RGB", (width*3+16,height+26), (240,229,209))
    draw = ImageDraw.Draw(preview)
    for index, (frame, label) in enumerate(((full,"1"),(heel_pose,"2"),(plant,"3"))):
        x = index*(width+8)
        preview.paste(frame.crop(review_box).convert("RGB"),(x,26))
        draw.text((x+11,6),label,fill=(80,47,36))
    preview_path = out / "clap-recovery-plant-check.png"
    preview.save(preview_path, compress_level=9)
    manifest = {
        "source": {"file": f"../frames/{heel.SOURCE.name}", "sha256": heel.SOURCE_SHA},
        "heel_reference": {"file": f"../heel-v1/{old_heel.name}", "sha256": HEEL_SHA},
        "replacement": patch_info,
        "canvas_wh": list(full.size),
        "pose_id": "clap_recovery_foot_plant",
        "target_sequence": [
            "clap_recovery_toe_tap", "clap_recovery_heel_down",
            "clap_recovery_foot_plant", "neutral_foot_hold",
        ],
        "layers": layer_info,
        "screen_right_assembly": list(right_parts),
        "screen_right_group_alpha": {"file": hem_path.name, "sha256": sha(hem_path)},
        "anchors_xy": {
            "screen_left": {"ankle": list(LEFT_ANKLE), **left_ground},
            "screen_right": {"ankle": [round(v,2) for v in right_ankle], **right_ground},
        },
        "screen_right_sole_angle_clockwise_degrees": ROTATION,
        "screen_right_floor_y": FLOOR,
        "screen_right_heel_horizontal_match_x": heel_x,
        "authorized_patch_bbox_xyxy": list(heel.BOX),
        "preview": {"file": preview_path.name, "sha256": sha(preview_path)},
        "validation": {"pose_opaque": True,
                       "screen_right_forefoot_to_heel_ground_row_delta_px":
                           abs(right_ground["forefoot"][1]-right_ground["heel"][1])},
    }
    (out / "manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    rebuild(parser.parse_args().out)
