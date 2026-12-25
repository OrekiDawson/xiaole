#!/usr/bin/env python3
"""Rebuild the hidden surface beneath the screen-right hand."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
LAYERS = HERE.parent / "layers-v1"
V1_SHA = "51b9ced1f235e64bb060411ee466bd37320af5d2e493b53383cf9f3d92580ee9"
HAND_ID = "hand-screen-right"
BOX = (840, 1220, 1180, 1470)
PIVOT = (1020, 1300)
# (Rotation around the wrist, translation in full-resolution pixels.)
POSES = ((0, 0), (-2, -2), (4.5, 5))


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def describe(path, rgba):
    rgba.save(path, compress_level=9)
    return {
        "file": path.name,
        "mode": rgba.mode,
        "size_wh": list(rgba.size),
        "origin_xy": [0, 0],
        "bbox_xyxy": list(rgba.getchannel("A").getbbox()),
        "sha256": digest(path),
    }


def hidden_material(original, hand_mask, belly_sample):
    """Extend neighboring colors and use visible source patches for the grain."""
    width, height = original.size
    raw = original.tobytes()
    transparent = hand_mask.tobytes()
    pixels = [i for i, alpha in enumerate(transparent) if alpha]
    labels = Image.new("L", original.size, 0)
    draw = ImageDraw.Draw(labels)
    # Extend the whale belly and dark trousers to meet beneath the palm.
    draw.polygon([(19, 139), (47, 145), (81, 155), (121, 171), (180, 182),
                  (223, 190), (119, 229), (55, 211), (8, 163)], fill=1)
    draw.polygon([(12, 220), (65, 211), (107, 196), (179, 188), (238, 165),
                  (340, 179), (340, 250), (0, 250)], fill=2)
    # The cuff continues behind the palm heel to the wrist seam.
    draw.polygon([(229, 46), (340, 44), (340, 192), (295, 208), (246, 193),
                  (241, 164), (253, 134), (250, 110), (239, 91), (222, 77)], fill=3)
    classes = labels.tobytes()

    # Seed each material from an unobstructed source area in this same crop.
    guides = (
        original.crop((3, 27, 90, 78)),
        belly_sample,
        original.crop((121, 224, 186, 244)),
        original.crop((268, 109, 295, 169)),
    )
    means = [im.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))
             for im in guides]
    fine = [(im.tobytes(), im.filter(ImageFilter.GaussianBlur(2)).tobytes(), im.size)
            for im in guides]
    edges = {}
    for i in pixels:
        group = classes[i]
        neighbors = []
        for j in (i - 1, i + 1, i - width, i + width):
            if classes[j] == group:
                neighbors.append(j)
        edges[i] = neighbors
    result = bytearray(raw)
    for channel in range(3):
        values = list(raw[channel::3])
        for i in pixels:
            values[i] = means[classes[i]][channel]
        for _ in range(230):
            for i in pixels:
                adjacent = edges[i]
                prior = means[classes[i]][channel]
                mean = (sum(values[j] for j in adjacent) + prior * 0.055) / (len(adjacent) + 0.055)
                values[i] += 1.45 * (mean - values[i])
        for i in pixels:
            detail, soft, (tw, th) = fine[classes[i]]
            index = (i // width % th * tw + i % width % tw) * 3 + channel
            noise = (detail[index] - soft[index]) * (0.35 if classes[i] == 1 else 0.58)
            result[i * 3 + channel] = round(max(0, min(255, values[i] + noise)))

    underlay = Image.frombytes("RGB", original.size, bytes(result)).convert("RGBA")
    underlay.putalpha(hand_mask)
    return underlay


def move_hand(hand, angle, dy):
    """Move the fingers and taper the transform to zero at the sleeve join."""
    x, y = PIVOT[0] - BOX[0], PIVOT[1] - BOX[1]
    width, height = hand.size
    mesh = []

    def source_point(px, py):
        amount = max(0, min(1, (245 - px) / 67))
        amount *= amount * (3 - 2 * amount)
        theta = math.radians(angle * amount)
        c, s = math.cos(theta), math.sin(theta)
        dx, offset_y = px - x, py - y - dy * amount
        return (x + c * dx + s * offset_y, y - s * dx + c * offset_y)

    step = 10
    for left in range(0, width, step):
        right = min(left + step, width)
        quad = tuple(value for px, py in ((left, 0), (left, height), (right, height), (right, 0))
                     for value in source_point(px, py))
        mesh.append(((left, 0, right, height), quad))
    return hand.transform(hand.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)


def motion_masks(original, hand):
    """Remove only the narrow mixed-color fringe when the hand leaves its rest pose."""
    mask = hand.getchannel("A")
    inner = mask.filter(ImageFilter.MinFilter(5)).tobytes()
    outer = mask.filter(ImageFilter.MaxFilter(15)).tobytes()
    matte = bytearray(mask.tobytes())
    fill = bytearray(matte)
    rgb = original.convert("RGB").tobytes()
    for i, (red, green, blue) in enumerate(zip(rgb[::3], rgb[1::3], rgb[2::3])):
        x = i % mask.width
        if x >= 245:
            continue
        warm = red - green >= 21 and red - blue >= 32 and red >= 120
        if outer[i] and warm:
            fill[i] = 255
        if matte[i] and not inner[i] and not warm:
            matte[i] = 0
    clean_hand = hand.copy()
    clean_hand.putalpha(Image.frombytes("L", mask.size, bytes(matte)))
    return Image.frombytes("L", mask.size, bytes(fill)), clean_hand


def rebuild(out):
    manifest_path = LAYERS / "manifest.json"
    if digest(manifest_path) != V1_SHA:
        raise ValueError("The v1 layer manifest must match t1oui6")
    v1 = json.loads(manifest_path.read_text(encoding="utf-8"))
    source_path = LAYERS / v1["source"]["file"]
    if digest(source_path) != v1["source"]["sha256"]:
        raise ValueError("Unexpected source painting")
    with Image.open(source_path) as image:
        source = image.convert("RGBA")
    record = next(layer for layer in v1["layers"] if layer["id"] == HAND_ID)
    hand_path = LAYERS / record["file"]
    if digest(hand_path) != record["sha256"]:
        raise ValueError("Unexpected screen-right hand layer")
    with Image.open(hand_path) as image:
        hand = image.crop(BOX)
        if image.getchannel("A").histogram()[255] != hand.getchannel("A").histogram()[255]:
            raise ValueError("The hand crop lost original pixels")

    original = source.crop(BOX)
    mask, moving_hand = motion_masks(original, hand)
    expected = hand.getchannel("A")
    if ImageChops.subtract(expected, mask).getbbox():
        raise ValueError("The fill mask does not fully cover the rest hand")
    belly_sample = source.convert("RGB").crop((632, 1350, 708, 1395))
    patch = hidden_material(original.convert("RGB"), mask, belly_sample)
    clean = Image.composite(patch, original, mask)
    neutral_base = Image.composite(patch, original, expected)
    if Image.alpha_composite(neutral_base, hand).tobytes() != original.tobytes():
        raise ValueError("The original hand no longer recreates the painting")

    out.mkdir(parents=True, exist_ok=True)
    underlay = Image.new("RGBA", source.size)
    underlay.paste(patch, BOX[:2])
    asset = describe(out / "hand-screen-right-underlay.png", underlay)
    motion_layer = Image.new("RGBA", source.size)
    motion_layer.paste(moving_hand, BOX[:2])
    motion_asset = describe(out / "hand-screen-right-motion.png", motion_layer)
    with Image.open(out / asset["file"]) as saved:
        if ImageChops.difference(saved.getchannel("A").crop(BOX), mask).getbbox():
            raise ValueError("The saved underlay alpha differs from the motion mask")

    width, height = original.size
    review = Image.new("RGB", (width * 4, height))
    review.paste(original.convert("RGB"), (0, 0))
    review.paste(clean.convert("RGB"), (width, 0))
    for index, (angle, dy) in enumerate(POSES[1:], start=2):
        pose = Image.alpha_composite(clean, move_hand(moving_hand, angle, dy))
        if pose.getchannel("A").getextrema() != (255, 255):
            raise ValueError("An extreme pose exposes a transparent hole")
        review.paste(pose.convert("RGB"), (index * width, 0))
    preview = out / "petting-underlay-preview.png"
    review.save(preview, compress_level=9)
    manifest = {
        "source_id": v1["source"]["id"],
        "source_sha256": v1["source"]["sha256"],
        "layers_manifest_sha256": V1_SHA,
        "parent_action_commit": "5131f0cd33d803c2af038116e79d948422fbdb25",
        "action": "pet_whale",
        "underlay": asset,
        "motion_hand": motion_asset,
        "original_hand_id": HAND_ID,
        "original_hand_sha256": record["sha256"],
        "insert_immediately_below": HAND_ID,
        "at_rest": "使用原右手层，隐藏动作补底。",
        "during_petting": "显示补底，以动作右手替换原右手；补底与身体保持相对静止。",
        "fixed_cuff_x_px": 1085,
        "wrist_pivot_xy": list(PIVOT),
        "guide_crop_xyxy": list(BOX),
        "preview": {
            "file": preview.name,
            "sha256": digest(preview),
            "order": ["neutral", "hand_hidden", "raised_extreme", "lowered_extreme"],
            "rotation_clockwise_degrees_and_translation_y_px": POSES,
        },
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                       encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE, help="Output directory")
    rebuild(parser.parse_args().out)
