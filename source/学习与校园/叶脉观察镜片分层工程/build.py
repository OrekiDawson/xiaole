"""Rebuild the reading-science contact layers and silent optics proof."""

import argparse
import hashlib
import json
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageSequence

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "技术资料" / "结构参考" / "学习与校园" / "放大镜看叶脉-坐姿参考.png"


def read_trace():
    return json.loads((HERE / "trace.json").read_text(encoding="utf-8"))


def trace_mask(size, segments):
    points = [tuple(segments[0])]
    for x1, y1, x2, y2, x3, y3 in segments[1:]:
        x0, y0 = points[-1]
        for step in range(1, 25):
            t = step / 24
            inverse = 1 - t
            points.append((
                inverse**3 * x0 + 3 * inverse**2 * t * x1 + 3 * inverse * t**2 * x2 + t**3 * x3,
                inverse**3 * y0 + 3 * inverse**2 * t * y1 + 3 * inverse * t**2 * y2 + t**3 * y3,
            ))
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return mask


def cut(pixels, matte):
    layer = Image.composite(pixels, Image.new("RGB", pixels.size), matte).convert("RGBA")
    layer.putalpha(matte)
    return layer


def scene_under_tool(pixels, earlier_crop, guard, hand):
    # Keep the painted rim out of the inpaint's colour samples. The original
    # take has an unobscured tabletop and leaf below both lens positions.
    fill = ImageChops.subtract(guard.filter(ImageFilter.MaxFilter(5)), hand)
    estimated = cv2.inpaint(np.array(pixels), np.array(fill), 6, cv2.INPAINT_TELEA)
    rows = np.clip((np.arange(pixels.height, dtype=np.float32) - 269) / 12, 0, 1)
    paper_mask = Image.fromarray(np.repeat((rows * 255).astype(np.uint8)[:, None], pixels.width, axis=1))
    restored = Image.composite(earlier_crop, Image.fromarray(estimated), paper_mask)
    return Image.composite(restored, pixels, guard)


def composite(layers):
    canvas = Image.new("RGBA", layers[0].size)
    for layer in layers:
        canvas.alpha_composite(layer)
    return canvas


def migrate_sample(pixels, interior, offset):
    # Move the painted leaf texture gently within the glass; keep the painted
    # edge/reflection available underneath where the moving sample tapers out.
    taper = interior.filter(ImageFilter.MinFilter(23)).filter(ImageFilter.GaussianBlur(5))
    taper = ImageChops.multiply(taper, interior)
    x, y = offset
    shifted = pixels.transform(
        pixels.size, Image.Transform.AFFINE, (1, 0, -x, 0, 1, -y),
        resample=Image.Resampling.BICUBIC,
    )
    return Image.composite(shifted, pixels, taper)


def review_sheet(pixels, frames, anchors, masks):
    tile = (pixels.width, 282)
    crop = (0, 83, pixels.width, 365)
    sheet = Image.new("RGB", (2 * tile[0], 2 * (tile[1] + 24)), (246, 239, 224))
    font = ImageFont.load_default(size=15)
    guide = pixels.copy()
    overlay = ImageDraw.Draw(guide)
    for name, point in anchors.items():
        x, y = point
        color = "#d88927" if "hold" in name or "grip" in name else "#007b77"
        overlay.ellipse((x - 5, y - 5, x + 5, y + 5), fill=color, outline="white", width=2)
    for name, color in (("tool", "#156e67"), ("aperture", "#c4f5e7")):
        edge = ImageChops.subtract(masks[name], masks[name].filter(ImageFilter.MinFilter(3)))
        guide.paste(color, mask=edge)
    tiles = [
        (guide, "0°    /    0 px"),
        (frames[len(frames) // 4], "+2.2°    /    +8 px"),
        (frames[0], "0°    /    0 px"),
        (frames[3 * len(frames) // 4], "-2.2°    /    -8 px"),
    ]
    for index, (tile_image, label) in enumerate(tiles):
        x = index % 2 * tile[0]
        y = index // 2 * (tile[1] + 24)
        sheet.paste(tile_image.crop(crop), (x, y + 24))
        ImageDraw.Draw(sheet).text((x + 12, y + 4), label, fill="#2e514d", font=font)
    return sheet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "exports")
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    trace = read_trace()
    original = Image.open(SOURCE).convert("RGB")
    crop = tuple(trace["crop_xyxy"])
    pixels = original.crop(crop)
    with Image.open(HERE.parents[2] / "创作归档" / "学习与校园" / "叶脉观察·原始回图.png") as earlier:
        earlier_crop = earlier.convert("RGB").crop(crop)
    masks = {name: trace_mask(pixels.size, path) for name, path in trace["paths"].items()}
    hand = masks["gripping_hand"]
    tool = ImageChops.subtract(masks["tool"], hand)
    glass = ImageChops.multiply(masks["aperture"], tool)
    ring = ImageChops.subtract(tool, glass)
    hold = masks["resting_hand"]
    leaf = ImageChops.subtract(masks["leaf"], ImageChops.lighter(hold, tool))
    foreground = ImageChops.lighter(ImageChops.lighter(tool, hand), ImageChops.lighter(hold, leaf))
    scene = cut(pixels, ImageOps.invert(foreground))
    ring_layer = cut(pixels, ring)
    glass_layer = cut(pixels, glass)
    gripping_hand = cut(pixels, hand)
    resting_hand = cut(pixels, hold)
    sample_leaf = cut(pixels, leaf)
    layers = {
        "scene-visible": scene,
        "leaf": sample_leaf,
        "gripping-hand": gripping_hand,
        "resting-hand": resting_hand,
        "magnifier-frame": ring_layer,
        "magnifier-glass": glass_layer,
    }
    stack = [scene, sample_leaf, ring_layer, glass_layer, gripping_hand, resting_hand]
    recomposed = composite(stack)
    assert recomposed.getchannel("A").getextrema() == (255, 255)
    assert ImageChops.difference(recomposed.convert("RGB"), pixels).getbbox() is None
    for name, layer in layers.items():
        layer.save(output / f"{name}.png", optimize=True)

    # Wipe the old rim's soft highlight just beyond the traced silhouette.
    guard = ImageChops.subtract(tool.filter(ImageFilter.MaxFilter(9)), hand)
    clean_plate = scene_under_tool(pixels, earlier_crop, guard, hand)
    pivot = tuple(trace["anchors"]["grip_pivot"])
    scan = trace["scan"]
    frames = []
    outside = ImageOps.invert(tool.filter(ImageFilter.MaxFilter(39))).convert("RGB")
    swept_edge = Image.new("L", pixels.size)
    max_changed_pixels = 0
    for index in range(scan["frames"]):
        phase = math.sin(math.tau * index / scan["frames"])
        if index in (0, scan["frames"] // 2):
            frames.append(recomposed.convert("RGB"))
            continue
        angle = scan["pivot_degrees"] * phase
        offset = [component * phase for component in scan["glass_sampling_shift_px"]]
        shifted_sample = cut(migrate_sample(pixels, glass, offset), glass)
        instrument = composite([ring_layer, shifted_sample])
        instrument = instrument.rotate(angle, center=pivot, resample=Image.Resampling.BICUBIC)
        vacated = ImageChops.subtract(guard, instrument.getchannel("A"))
        swept_edge = ImageChops.lighter(swept_edge, vacated)
        eased_edge = Image.blend(pixels, clean_plate, min(abs(phase) * 4, 1))
        backdrop = Image.composite(clean_plate, eased_edge, tool)
        frame = composite([backdrop.convert("RGBA"), instrument, gripping_hand, resting_hand]).convert("RGB")
        difference = ImageChops.difference(frame, pixels)
        assert ImageChops.multiply(difference, outside).getbbox() is None
        max_changed_pixels = max(max_changed_pixels, int(np.any(np.array(difference), axis=-1).sum()))
        frames.append(frame)

    cut(clean_plate, swept_edge.point(lambda value: 255 if value else 0)).save(
        output / "swept-edge-underfill.png", optimize=True,
    )
    review_sheet(pixels, frames, trace["anchors"], masks).save(output / "contact-sheet.webp", quality=91)
    durations = [
        round((i + 1) * 1000 / scan["fps"]) - round(i * 1000 / scan["fps"])
        for i in range(scan["frames"])
    ]
    frames[0].save(
        output / "optics-loop.webp", save_all=True, append_images=frames[1:],
        duration=durations, loop=0, quality=86, method=4,
    )
    with Image.open(output / "optics-loop.webp") as playback:
        assert playback.n_frames == len(frames) and playback.info["loop"] == 0
        encoded_duration = 0
        for frame in ImageSequence.Iterator(playback):
            frame.load()
            encoded_duration += frame.info["duration"]
        assert encoded_duration == sum(durations)
    full = original.copy()
    full.paste(recomposed.convert("RGB"), crop[:2])
    assert ImageChops.difference(full, original).getbbox() is None
    verification = {
        "source": SOURCE.name,
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "canvas": list(original.size),
        "layer_origin": list(crop[:2]),
        "layer_size": list(pixels.size),
        "neutral_composite_exact": True,
        "loop_frames": len(frames),
        "loop_duration_ms": sum(durations),
        "outside_swept_patch_unchanged": True,
        "max_changed_pixels_per_frame": max_changed_pixels,
        "grip_pivot": list(pivot),
        "grip_foreground_unchanged": all(
            ImageChops.multiply(ImageChops.difference(frame, pixels), hand.convert("RGB")).getbbox() is None
            for frame in frames
        ),
    }
    assert verification["grip_foreground_unchanged"]
    (output / "verification.json").write_text(
        json.dumps(verification, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )


if __name__ == "__main__":
    main()
