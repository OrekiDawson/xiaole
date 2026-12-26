#!/usr/bin/env python3
"""Rebuild the plush idle blink replacements from the archived painting."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
LAYERS = HERE.parent / "layers-v1"
SOURCE = HERE.parents[3] / "玩具/毛绒玩具/xiaojingtong-plush-whale-idle-01.png"
SOURCE_SHA256 = "827b3f0936769278b99e503b782d2d51dca849721e10ec3c1f0751032b69088f"
LAYERS_SHA256 = "51b9ced1f235e64bb060411ee466bd37320af5d2e493b53383cf9f3d92580ee9"

sys.dont_write_bytecode = True
sys.path.insert(0, str(LAYERS))
from rebuild_layers import trace_polygon  # noqa: E402


EYES = {
    "eye-screen-left": {
        "crop": (650, 646, 770, 744),
        "skin": (
            "M 669 689 C 668 670 696 655 718 661 C 736 664 748 680 750 695 "
            "C 755 707 743 725 727 726 C 710 728 690 722 680 709 C 673 702 671 695 669 689 Z"
        ),
        "axis": (710, 694, 0.30),
        "lid": ((679, 687), (691, 704), (721, 714), (741, 700)),
        "crease": ((683, 683), (699, 694), (719, 700), (730, 695)),
    },
    "eye-screen-right": {
        "crop": (808, 605, 946, 716),
        "skin": (
            "M 829 650 C 830 638 842 632 858 627 C 880 623 908 626 922 636 "
            "C 933 641 931 653 924 659 C 918 681 897 699 873 702 "
            "C 846 699 826 677 829 650 Z"
        ),
        "axis": (875, 661, -0.18),
        "lid": ((839, 651), (850, 674), (889, 674), (918, 644)),
        "crease": ((844, 650), (858, 659), (881, 661), (902, 650)),
    },
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rgba(path):
    with Image.open(path) as image:
        if image.mode != "RGBA":
            raise ValueError(f"Expected RGBA: {path}")
        return image.copy()


def skin_plate(source, open_eye, geometry, texture):
    x0, y0, x1, y1 = geometry["crop"]
    patch = source.crop(geometry["crop"])
    width, height = patch.size
    eye_alpha = open_eye.getchannel("A")
    domain = Image.new("L", patch.size)
    points = trace_polygon(geometry["skin"], (1, 1))
    ImageDraw.Draw(domain).polygon([(x - x0, y - y0) for x, y in points], fill=255)
    domain = ImageChops.lighter(domain, eye_alpha.filter(ImageFilter.MaxFilter(9)))
    feather = domain.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(2))
    alpha = ImageChops.lighter(eye_alpha, ImageChops.darker(feather, domain))

    # Interpolate the light and color from surrounding cheek and upper-lid pixels.
    # The clipped patch keeps a fixed outer boundary throughout the solve.
    pixels = patch.tobytes()
    mask = domain.tobytes()
    old = [list(pixels[channel::3]) for channel in range(3)]
    fill = [channel.copy() for channel in old]
    interior = [i for i, value in enumerate(mask) if value]
    if not interior or any(
        not (width <= i < width * (height - 1) and 0 < i % width < width - 1)
        for i in interior
    ):
        raise ValueError(f"Skin patch must be inside its crop: {geometry['crop']}")
    boundary = {
        neighbor for i in interior for neighbor in (i - 1, i + 1, i - width, i + width)
        if not mask[neighbor]
    }
    for channel in fill:
        initial = sum(channel[i] for i in boundary) / len(boundary)
        for i in interior:
            channel[i] = initial
        for _ in range(480):
            for i in interior:
                mean = (channel[i - 1] + channel[i + 1] + channel[i - width] + channel[i + width]) * 0.25
                channel[i] += 1.65 * (mean - channel[i])

    # Retain a hint of the original paper texture using a clean patch of cheek.
    texture_base = texture.filter(ImageFilter.GaussianBlur(2))
    raw = texture.tobytes()
    blur = texture_base.tobytes()
    tw, th = texture.size
    output = bytearray(pixels)
    for i in interior:
        tx, ty = i % width % tw, i // width % th
        detail = (ty * tw + tx) * 3
        for k in range(3):
            grain = 0.65 * (raw[detail + k] - blur[detail + k])
            output[i * 3 + k] = round(max(0, min(255, fill[k][i] + grain)))
    rgba = Image.frombytes("RGB", patch.size, bytes(output)).convert("RGBA")
    rgba.putalpha(alpha)
    return rgba


def half_eye(open_eye, geometry):
    # Vertical compression about the slanted eye axis keeps horizontal gaze.
    center_x, center_y, slope = geometry["axis"]
    x0, y0, _, _ = geometry["crop"]
    height_ratio = 0.47
    inverse = 1 / height_ratio
    line_factor = 1 - inverse
    return open_eye.transform(
        open_eye.size,
        Image.Transform.AFFINE,
        (1, 0, 0, line_factor * slope, inverse,
         line_factor * (center_y - y0 - slope * (center_x - x0))),
        Image.Resampling.BICUBIC,
    )


def closed_lid(size, geometry):
    scale = 4
    supersampled = Image.new("RGBA", (size[0] * scale, size[1] * scale))
    x0, y0, _, _ = geometry["crop"]
    for key, weight, tint in (
        ("crease", 1.15, (153, 73, 51, 74)),
        ("lid", 3.0, (86, 44, 34, 225)),
    ):
        stroke = Image.new("RGBA", supersampled.size)
        draw = ImageDraw.Draw(stroke)
        for n in range(121):
            t = n / 120
            u = 1 - t
            x, y = (
                u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d
                for a, b, c, d in zip(*geometry[key])
            )
            radius = (0.18 + weight * math.sin(math.pi * t) ** 0.75) * scale / 2
            x, y = (x - x0) * scale, (y - y0) * scale
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=tint)
        supersampled.alpha_composite(stroke)
    return supersampled.resize(size, Image.Resampling.LANCZOS)


def write_asset(path, image):
    image.save(path, compress_level=9)
    return {
        "file": path.name,
        "origin_xy": [0, 0],
        "size_wh": list(image.size),
        "bbox_xyxy": list(image.getchannel("A").getbbox()),
        "sha256": sha256(path),
    }


def rgb_difference(a, b):
    red, green, blue = ImageChops.difference(a.convert("RGB"), b.convert("RGB")).split()
    return ImageChops.lighter(red, ImageChops.lighter(green, blue))


def rebuild(out):
    if sha256(SOURCE) != SOURCE_SHA256 or sha256(LAYERS / "manifest.json") != LAYERS_SHA256:
        raise RuntimeError("Archived painting or v1 layer manifest does not match")
    with Image.open(SOURCE) as image:
        source = image.convert("RGB")
    assets = json.loads((LAYERS / "manifest.json").read_text(encoding="utf-8"))
    base = Image.new("RGBA", source.size)
    open_pose = Image.new("RGBA", source.size)
    eye_records = {}
    out.mkdir(parents=True, exist_ok=True)

    for record in assets["layers"]:
        path = LAYERS / record["file"]
        if sha256(path) != record["sha256"]:
            raise RuntimeError(f"v1 layer changed: {path}")
        cut = read_rgba(path)
        if record["id"] in EYES:
            eye_records[record["id"]] = (record, cut)
        else:
            base.alpha_composite(cut)
        open_pose.alpha_composite(cut)
    if open_pose.tobytes() != source.convert("RGBA").tobytes():
        raise RuntimeError("Open pose does not reproduce the archived painting")

    texture = source.crop((835, 705, 878, 737))
    states = {state: base.copy() for state in ("skin", "half", "closed")}
    permits = {state: Image.new("L", source.size) for state in states}
    allowed_region = Image.new("L", source.size)
    eye_manifest = {}
    for eye_id, geometry in EYES.items():
        record, open_eye = eye_records[eye_id]
        crop = geometry["crop"]
        underlay = skin_plate(source, open_eye.crop(crop), geometry, texture)
        half = Image.alpha_composite(underlay, half_eye(open_eye.crop(crop), geometry))
        closed = Image.alpha_composite(underlay, closed_lid(underlay.size, geometry))
        eye_manifest[eye_id] = {
            "open": {
                "file": f"../layers-v1/{record['file']}",
                "origin_xy": [0, 0],
                "size_wh": record["size_wh"],
                "bbox_xyxy": record["bbox_xyxy"],
                "sha256": record["sha256"],
            },
            "edit_region_xyxy": list(crop),
        }
        ImageDraw.Draw(allowed_region).rectangle((crop[0], crop[1], crop[2] - 1, crop[3] - 1), fill=255)
        for variant, patch in (("skin", underlay), ("half", half), ("closed", closed)):
            layer = Image.new("RGBA", source.size)
            layer.paste(patch, crop[:2])
            eye_manifest[eye_id][variant] = write_asset(out / f"{eye_id}-{variant}.png", layer)
            permits[variant] = ImageChops.lighter(permits[variant], layer.getchannel("A"))
            states[variant].alpha_composite(layer)

    for variant, state in states.items():
        if state.getchannel("A").getextrema() != (255, 255):
            raise RuntimeError(f"Transparent pixels remain in the {variant} pose")
        diff = rgb_difference(state, open_pose)
        untouched = permits[variant].point(lambda alpha: 0 if alpha else 255)
        if ImageChops.darker(diff, untouched).getbbox():
            raise RuntimeError(f"Changed pixels outside the replacement alpha in {variant}")
        if ImageChops.darker(diff, ImageChops.invert(allowed_region)).getbbox():
            raise RuntimeError(f"Changed pixels outside eye crops in {variant}")

    review_box = (602, 519, 1016, 821)
    w, h = review_box[2] - review_box[0], review_box[3] - review_box[1]
    gutter = 6
    review = Image.new("RGB", (w * 3 + gutter * 2, h), (245, 235, 219))
    for index, state in enumerate((open_pose, states["half"], states["closed"])):
        review.paste(state.crop(review_box).convert("RGB"), (index * (w + gutter), 0))
    review_path = out / "blink-preview.png"
    review.save(review_path, compress_level=9)
    manifest = {
        "source_file": f"../{SOURCE.name}",
        "source_sha256": SOURCE_SHA256,
        "v1_manifest_sha256": LAYERS_SHA256,
        "placement": "每只眼沿用首版眼层的位置，每次选择一张全幅 RGBA 图层替换。",
        "eyes": eye_manifest,
        "preview": {"file": review_path.name, "sha256": sha256(review_path), "source_crop_xyxy": review_box, "left_to_right": ["open", "half", "closed"]},
        "validation": {
            "open_pose_byte_exact": True,
            "recomposed_alpha_fully_opaque": list(states),
            "pixels_changed_outside_eye_crops": 0,
        },
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("睁眼逐像素还原，三组替换层无透明洞，眼区外像素一致。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE, help="Output directory")
    rebuild(parser.parse_args().out)
