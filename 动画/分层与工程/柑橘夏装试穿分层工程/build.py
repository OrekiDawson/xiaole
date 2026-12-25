"""Export aligned visible layers from the summer wardrobe try-on pose."""

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "美术资源" / "衣柜" / "柑橘夏装·首版试穿.png"


def polygon(path, scale):
    points = [tuple(path[0])]
    for a, b, c, d, x3, y3 in path[1:]:
        x0, y0 = points[-1]
        for step in range(1, 33):
            t = step / 32
            s = 1 - t
            x = s**3 * x0 + 3 * s**2 * t * a + 3 * s * t**2 * c + t**3 * x3
            y = s**3 * y0 + 3 * s**2 * t * b + 3 * s * t**2 * d + t**3 * y3
            points.append((x, y))
    return [(round(x * scale), round(y * scale)) for x, y in points]


def cut(source, alpha):
    empty = Image.new("RGB", source.size)
    masked = Image.composite(source, empty, alpha).convert("RGBA")
    masked.putalpha(alpha)
    return masked


def detail_sheet(pixels, layers, anchors, out):
    size = (400, 636)
    sheet = Image.new("RGB", (size[0] * 3, size[1]), "#eeeadf")
    sheet.paste(pixels.resize(size, Image.Resampling.LANCZOS), (0, 0))
    tint = pixels.copy()
    draw = ImageDraw.Draw(tint)
    for x, y in anchors.values():
        draw.ellipse((x - 9, y - 9, x + 9, y + 9), fill="#2e7b81", outline="white", width=3)
    sheet.paste(tint.resize(size, Image.Resampling.LANCZOS), (size[0], 0))
    swatch = Image.new("RGBA", pixels.size, "#e4e9e8")
    for layer in layers.values():
        swatch.alpha_composite(layer)
    sheet.paste(swatch.resize(size, Image.Resampling.LANCZOS).convert("RGB"), (2 * size[0], 0))
    sheet.save(out, quality=91)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "exports")
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    trace = json.loads((HERE / "trace.json").read_text(encoding="utf-8"))
    box = tuple(trace["crop_xyxy"])
    scale = trace["trace_to_crop_scale"]
    with Image.open(SOURCE) as original:
        source = original.convert("RGB")
    pixels = source.crop(box)
    occupied = Image.new("L", pixels.size)
    layers = {}
    # At shared boundaries, the visible front article gets the original pixels.
    for name in ("sandals", "socks", "shirt", "shorts"):
        mask = Image.new("L", pixels.size)
        draw = ImageDraw.Draw(mask)
        for path in trace["paths"][name]:
            draw.polygon(polygon(path, scale), fill=255)
        mask = ImageChops.subtract(mask, occupied)
        layers[name] = cut(pixels, mask)
        occupied = ImageChops.lighter(occupied, mask)
    base = cut(pixels, ImageOps.invert(occupied))
    neutral = base.copy()
    for layer in layers.values():
        neutral.alpha_composite(layer)
    assert neutral.getchannel("A").getextrema() == (255, 255)
    full = source.copy()
    full.paste(neutral.convert("RGB"), box[:2])
    assert ImageChops.difference(source, full).getbbox() is None
    anchors = {name: [scale * x, scale * y] for name, (x, y) in trace["anchors"].items()}
    detail_sheet(pixels, layers, anchors, out / "fit-sheet.webp")
    for name, layer in {**layers, "figure-and-paper-visible": base}.items():
        assert layer.getchannel("A").getextrema() == (0, 255)
        layer.save(out / f"{name}.png", optimize=True)
    record = {
        "source": SOURCE.name,
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "crop_xyxy": list(box),
        "canvas": list(pixels.size),
        "anchors_crop_px": anchors,
        "neutral_composite_pixel_exact": True,
    }
    (out / "verification.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
