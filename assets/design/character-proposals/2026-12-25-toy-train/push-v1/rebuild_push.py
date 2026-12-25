#!/usr/bin/env python3
"""Cut the wooden train painting and check a short, silent push cycle."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "xiaojingtong-toy-train-01.png"
SOURCE_SHA = "96b6279e0ab826dcee82966244265ebf218e49db78eb80a1ed7588ce15377425"
SIZE = (2368, 1776)
CROP = (1040, 802, 1780, 1162)
RAIL_SLOPE = 0.165
TRAVEL = 16
ROLL_RADIUS = 35
NEAR = [(1394, 1064), (1556, 1090)]
DEPTH = (98, -30)
CONTACT = (1388, 947)
WRIST = (1090, 938)

# Paths use the half-resolution tracing grid. They are sampled on the full canvas.
HAND = [
    (542,453),(548,444),(558,439),(570,433),(589,426),(608,420),(623,415),
    (635,416),(649,419),(666,423),(679,428),(690,433),(697,438),(697,442),
    (691,446),(685,447),(674,444),(657,440),(644,435),(662,445),(674,454),
    (682,462),(691,466),(695,471),(693,478),(687,482),(680,481),(674,478),
    (653,465),(645,456),(650,468),(654,475),(656,480),(655,485),(650,488),
    (645,487),(639,483),(634,478),(631,484),(624,490),(617,493),(609,492),
    (604,489),(600,484),(596,480),(591,480),(581,483),(571,487),(559,486),
    (548,484),(541,482),(541,471),
]
TRAIN = [
    (681,447),(691,440),(707,435),(725,435),(751,438),(769,441),(767,451),
    (765,456),(776,461),(792,464),(795,458),(789,456),(786,452),(787,449),(792,446),(803,446),
    (812,447),(816,450),(816,454),(813,458),(811,462),(810,472),(821,474),
    (832,479),(837,486),(839,495),(837,503),(832,510),(847,512),(855,514),(855,534),
    (849,537),(847,543),(840,548),(831,549),(818,550),(807,548),(801,556),
    (791,562),(781,563),(772,561),(766,556),(762,549),(761,542),(723,535),
    (719,544),(710,548),(699,548),(690,544),(685,537),(684,530),(684,527),
    (674,526),(672,521),(667,519),(664,516),(663,511),(664,507),(668,504),(673,505),(675,500),(677,492),
    (678,476),(676,463),(679,455),
]
WHEELS = [
    [(685,524),(688,517),(695,512),(703,511),(710,514),(716,520),(721,529),
     (722,537),(718,543),(712,547),(700,548),(692,545),(686,538),(684,531)],
    [(764,536),(769,530),(776,526),(785,525),(793,527),(799,532),(803,540),
     (802,550),(798,557),(791,562),(782,563),(773,561),(767,556),(763,548)],
]
TRACK = [
    (614,538),(636,530),(665,524),(699,519),(740,520),(793,525),(845,535),
    (910,547),(1000,562),(1090,578),(1184,595),(1184,660),(1110,646),
    (1010,624),(928,604),(852,585),(780,574),(720,562),(658,553),(617,550),
]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def mask(points):
    matte = Image.new("L", SIZE)
    ImageDraw.Draw(matte).polygon([(int(2*x), int(2*y)) for x,y in points], fill=255)
    return matte


def cut(source, matte):
    layer = Image.new("RGBA", SIZE)
    layer.paste(source.convert("RGBA"), (0, 0), matte)
    layer.putalpha(matte)
    return layer


def move(im, dx, dy):
    return im.transform(
        im.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy),
        Image.Resampling.BICUBIC,
    )


def move_hand(hand, dx, dy):
    # The fingertip follows the train while the cuff side stays fixed.
    width, height = hand.size
    mesh = []
    for left in range(0, width, 10):
        right = min(left + 10, width)
        quad = []
        for x, y in ((left, 0), (left, height), (right, height), (right, 0)):
            t = max(0, min(1, (x + CROP[0] - WRIST[0]) / 246))
            w = t*t*(3-2*t)
            quad.extend((x-dx*w, y-dy*w))
        mesh.append(((left, 0, right, height), quad))
    return hand.transform(hand.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)


def roll_wheel(wheel, center, angle):
    # Turn the painted wheel face within the fixed sidewall silhouette.
    x, y = center[0] - CROP[0], center[1] - CROP[1]
    spun = wheel.rotate(-angle, resample=Image.Resampling.BICUBIC, center=(x, y))
    face = Image.new("L", wheel.size)
    r = ROLL_RADIUS * 0.72
    ImageDraw.Draw(face).ellipse((x-r, y-r, x+r, y+r), fill=255)
    face = face.filter(ImageFilter.GaussianBlur(2))
    face = ImageChops.darker(face, spun.getchannel("A"))
    display = Image.composite(spun, wheel, face)
    display.putalpha(wheel.getchannel("A"))
    return display


def underpaint(source, hole, track):
    """Borrow rail texture along the rail direction and copy nearby background."""
    donor = source.load()
    matte = hole.load()
    rail = track.load()
    result = Image.new("RGBA", SIZE)
    out = result.load()
    x0, y0, x1, y1 = hole.getbbox()
    for y in range(y0, y1):
        for x in range(x0, x1):
            if not matte[x, y]:
                continue
            left_x, left_y = x, y
            while left_x > x0 - 25 and matte[left_x, left_y]:
                left_x -= 1
                left_y = y - round(RAIL_SLOPE * (x - left_x))
            trailing = donor[left_x, left_y][:3]
            if rail[x, y]:
                # The immediately revealed strip should meet the original rail shadow.
                # Farther inside, continue the track with aligned pixels from the open rail.
                sx = x + 500
                sy = y + round(RAIL_SLOPE * 500)
                distant = donor[sx, sy][:3]
                w = max(0, min(1, (x - left_x - 20) / 55))
                color = tuple(round(a*(1-w) + b*w) for a,b in zip(trailing, distant))
            else:
                color = trailing
                if y > 928 and x > 1392 and trailing[0] > trailing[2] * 1.55 and x-left_x > 19:
                    sx, sy = 1740 + (x % 31), max(938, min(1038, y + 16))
                    color = donor[sx, sy][:3]
            out[x,y] = (*color,255)
    return result


def asset(folder, filename, im):
    path = folder / filename
    im.save(path, compress_level=9)
    return {
        "file": filename, "sha256": sha(path), "origin_xy": [0, 0],
        "size_wh": list(im.size), "alpha_bbox_xyxy": list(im.getchannel("A").getbbox()),
    }


def rebuild(out):
    if sha(SOURCE) != SOURCE_SHA:
        raise RuntimeError("Source painting does not match the archived static candidate")
    with Image.open(SOURCE) as painting:
        source = painting.convert("RGBA")
    if source.size != SIZE:
        raise ValueError("Unexpected canvas size")
    out.mkdir(parents=True, exist_ok=True)
    hand_m = mask(HAND)
    train_m = ImageChops.subtract(mask(TRAIN), hand_m)
    wheel_masks = [ImageChops.darker(mask(points), train_m) for points in WHEELS]
    body_m = ImageChops.subtract(train_m, ImageChops.lighter(*wheel_masks))
    hole = ImageChops.lighter(hand_m, train_m)
    rail_m = mask(TRACK)
    track_m = ImageChops.subtract(rail_m, hole)
    background_m = ImageChops.invert(ImageChops.lighter(rail_m, hole))
    cutouts = {
        "background": cut(source, background_m),
        "track": cut(source, track_m),
        "train-body": cut(source, body_m),
        "near-wheel-rear": cut(source, wheel_masks[0]),
        "near-wheel-front": cut(source, wheel_masks[1]),
        "pushing-hand": cut(source, hand_m),
    }

    composite = Image.new("RGBA", SIZE)
    for rgba in cutouts.values():
        composite.alpha_composite(rgba)
    if composite.tobytes() != source.tobytes():
        raise RuntimeError("Recombined rest layers differ from the source")
    rest_assets = [asset(out, name + ".png", im) for name, im in cutouts.items()]

    underlay = underpaint(source, hole, rail_m)
    # The two hidden wheels use the visible wheel silhouettes as construction proxies.
    # Shift both along the same model axle vector to preserve their spacing.
    far_assets = []
    for name in ("near-wheel-rear", "near-wheel-front"):
        wheel = cutouts[name]
        shade = ImageEnhance.Brightness(wheel.convert("RGB")).enhance(0.63).convert("RGBA")
        shade.putalpha(wheel.getchannel("A"))
        hidden = move(shade, *DEPTH)
        far_assets.append(asset(out, name.replace("near", "far-proxy") + ".png", hidden))

    plate = Image.new("RGBA", SIZE)
    for name in ("background", "track"):
        plate.alpha_composite(cutouts[name])
    plate.alpha_composite(underlay)
    if plate.getchannel("A").getextrema() != (255, 255):
        raise RuntimeError("Reconstructed table/rail surface has holes")
    body = cutouts["train-body"].crop(CROP)
    wheels = [cutouts[name].crop(CROP) for name in ("near-wheel-rear", "near-wheel-front")]
    hand = cutouts["pushing-hand"].crop(CROP)
    base = plate.crop(CROP)
    original = source.crop(CROP)

    frames = []
    poses = []
    for i in range(36):
        u = (1 - math.cos(2 * math.pi * i / 35)) * 0.5
        dx, dy = TRAVEL * u, TRAVEL * u * RAIL_SLOPE
        roll = math.degrees(math.hypot(dx, dy) / ROLL_RADIUS)
        if i in (0, 35):
            frame = original.copy()
        else:
            dynamic = body.copy()
            for wheel, center in zip(wheels, NEAR):
                dynamic.alpha_composite(roll_wheel(wheel, center, roll))
            frame = Image.alpha_composite(base, move(dynamic, dx, dy))
            frame.alpha_composite(move_hand(hand, dx, dy))
        if frame.getchannel("A").getextrema() != (255, 255):
            raise RuntimeError(f"Transparent pixels at frame {i}")
        frames.append(frame.convert("RGB"))
        poses.append({
            "time_ms": i * 80, "translation_xy_px": [round(dx, 5), round(dy, 5)],
            "near_wheel_rotation_clockwise_deg": round(roll, 5),
        })

    if frames[0].tobytes() != frames[-1].tobytes():
        raise RuntimeError("Push preview changes at the loop seam")
    preview = out / "toy-train-push.gif"
    thumbs = [frame.resize((555, 270), Image.Resampling.LANCZOS) for frame in frames]
    palette = thumbs[0].quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    encoded = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in thumbs]
    encoded[0].save(preview, save_all=True, append_images=encoded[1:],
                    duration=80, loop=0, optimize=False, disposal=1)
    extremes = Image.new("RGB", (original.width, original.height*2))
    extremes.paste(original, (0, 0))
    extremes.paste(frames[17], (0, original.height))
    extremes_path = out / "toy-train-contact-check.png"
    extremes.save(extremes_path, compress_level=9)
    front, rear = NEAR[1], NEAR[0]
    manifest = {
        "source_file": f"../{SOURCE.name}", "source_sha256": SOURCE_SHA,
        "source_commit": "83e0b7fb1369fb9399cea091ca6ac23389070d2d",
        "canvas_wh": list(SIZE), "rest_layers_back_to_front": rest_assets,
        "motion_underlay": asset(out, "track-and-background-underlay.png", underlay),
        "far_wheel_construction_proxies": far_assets,
        "anchors_xy": {
            "wrist": WRIST, "fingertip_and_cab_contact": CONTACT,
            "near_rear_center": rear, "near_front_center": front,
            "far_rear_estimate": [rear[0]+DEPTH[0], rear[1]+DEPTH[1]],
            "far_front_estimate": [front[0]+DEPTH[0], front[1]+DEPTH[1]],
            "near_rear_tread": [1394, 1096], "near_front_tread": [1556, 1126],
        },
        "axle_spacing_projected_px": math.dist(*NEAR),
        "depth_vector_xy_px": DEPTH, "rail_slope": RAIL_SLOPE,
        "near_wheel_rolling_radius_px": ROLL_RADIUS,
        "preview": {
            "file": preview.name, "sha256": sha(preview),
            "contact_sheet": extremes_path.name, "contact_sheet_sha256": sha(extremes_path),
            "crop_xyxy": CROP, "duration_ms": 36*80, "frames": poses,
        },
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("静态分层逐像素还原，动作帧无透明洞，首尾原姿势一致。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    rebuild(parser.parse_args().out)
