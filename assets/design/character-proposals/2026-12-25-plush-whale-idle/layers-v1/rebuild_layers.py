#!/usr/bin/env python3
"""Cut the archived PNG using traced paths and verify a lossless recomposite."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import re

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
TOKEN = re.compile(r"[MLCZ]|-?\d+(?:\.\d+)?")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def trace_polygon(path, scale):
    """Flatten one closed path in the M/L/C/Z subset used by masks.json."""
    tokens = TOKEN.findall(path)
    if not tokens or "".join(path.split()) != "".join(tokens) or tokens[0] != "M" or tokens[-1] != "Z":
        raise ValueError(f"Invalid closed path: {path}")
    points = []
    tokens = iter(tokens)
    for command in tokens:
        if command == "Z":
            break
        if command not in {"M", "L", "C"} or (command == "M" and points):
            raise ValueError(f"Invalid command {command} in {path}")
        count = 3 if command == "C" else 1
        coords = [
            (float(next(tokens)) * scale[0], float(next(tokens)) * scale[1])
            for _ in range(count)
        ]
        if command != "C":
            points.extend(coords)
            continue

        start = points[-1]
        control_a, control_b, end = coords
        control_loop = [start, *coords]
        length = sum(math.dist(a, b) for a, b in zip(control_loop, control_loop[1:]))
        steps = max(1, math.ceil(length / 2))
        for index in range(1, steps + 1):
            t = index / steps
            u = 1 - t
            points.append(tuple(
                u ** 3 * start[axis]
                + 3 * u * u * t * control_a[axis]
                + 3 * u * t * t * control_b[axis]
                + t ** 3 * end[axis]
                for axis in range(2)
            ))
    return points


def save_cut(spec, rgb, alpha, output, source):
    if alpha.getextrema() != (0, 255):
        raise RuntimeError(f"Layer {spec['id']} must have visible and transparent pixels")
    # Clear hidden RGB so image editors see only the pixels assigned to this layer.
    rgba = Image.new("RGBA", rgb.size)
    rgba.paste(rgb, (0, 0), alpha)
    rgba.putalpha(alpha)
    filename = f"layers/{spec['id']}.png"
    path = output / filename
    rgba.save(path, compress_level=9)
    histogram = alpha.histogram()
    width, height = rgb.size
    return {
        "id": spec["id"],
        "name": spec["name"],
        "file": filename,
        "mode": "RGBA",
        "origin_xy": [0, 0],
        "size_wh": [width, height],
        "bbox_xyxy": list(alpha.getbbox()),
        "opacity_percent": 100,
        "alpha": {
            "transparent_pixels": histogram[0],
            "partially_transparent_pixels": sum(histogram[1:255]),
            "opaque_pixels": histogram[255],
        },
        "source_id": source["id"],
        "source_sha256": source["sha256"],
        "sha256": sha256(path),
        "note": spec["note"],
    }


def rebuild(out):
    recipe_path = HERE / "masks.json"
    recipe = json.loads(recipe_path.read_text(encoding="utf-8"))
    source = recipe["source"]
    source_path = HERE / source["file"]
    if sha256(source_path) != source["sha256"]:
        raise RuntimeError(f"Unexpected source SHA-256: {source_path}")
    with Image.open(source_path) as image:
        if image.mode != "RGB" or image.size != (1664, 2496):
            raise RuntimeError(f"Unexpected source format: {image.mode} {image.size}")
        rgb = image.copy()

    (out / "layers").mkdir(parents=True, exist_ok=True)
    width, height = rgb.size
    trace_width, trace_height = recipe["trace_size"]
    scale = (width / trace_width, height / trace_height)
    remaining = Image.new("L", rgb.size, 255)
    layers = []
    for spec in recipe["front_to_back"]:
        mask = Image.new("1", rgb.size)
        draw = ImageDraw.Draw(mask)
        for path in spec["paths"]:
            draw.polygon(trace_polygon(path, scale), fill=1)
        for hole in spec.get("holes", []):
            draw.polygon(trace_polygon(hole, scale), fill=0)
        mask = ImageChops.darker(mask.convert("L"), remaining)
        remaining = ImageChops.subtract(remaining, mask)
        layers.append(save_cut(spec, rgb, mask, out, source))
    layers.append(save_cut(recipe["background"], rgb, remaining, out, source))
    layers.reverse()

    composite = Image.new("RGBA", rgb.size)
    for layer in layers:
        with Image.open(out / layer["file"]) as cut:
            composite.alpha_composite(cut)
    rgb_diff = ImageChops.difference(rgb, composite.convert("RGB"))
    if rgb_diff.getbbox() or composite.getchannel("A").getextrema() != (255, 255):
        raise RuntimeError("Recomposite differs from the archived source")
    if sum(layer["alpha"]["opaque_pixels"] for layer in layers) != width * height:
        raise RuntimeError("Layer coverage is not an exclusive partition")

    composite_path = out / "composite.png"
    composite.save(composite_path, compress_level=9)
    manifest = {
        "schema_version": 1,
        "source": {**source, "mode": "RGB", "size_wh": [width, height]},
        "coordinate_system": "full-resolution image pixels; top-left origin; bbox right/bottom exclusive",
        "alpha_method": "binary exclusive visible pixel assignment",
        "masks_sha256": sha256(recipe_path),
        "layer_order": "back_to_front",
        "layers": layers,
        "composite": {
            "file": composite_path.name,
            "mode": "RGBA",
            "size_wh": [width, height],
            "sha256": sha256(composite_path),
            "rgb_difference_pixels": 0,
            "opaque_pixels": width * height,
        },
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"{len(layers)} RGBA layers, {width * height:,} pixels, zero RGB differences")
    print(f"Composite SHA-256: {manifest['composite']['sha256']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE, help="Output directory")
    rebuild(parser.parse_args().out)
