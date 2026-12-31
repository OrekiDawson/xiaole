"""Rebuild the visible paper and hand layers and the silent page-lift proof."""

import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageSequence

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "创作归档" / "学习与校园" / "翻阅绘本·旧衣章版.png"


def mask_from_path(size, path):
    points = [path[0]]
    for x1, y1, x2, y2, x3, y3 in path[1:]:
        start = np.asarray(points[-1])
        first = np.array([x1, y1])
        second = np.array([x2, y2])
        end = np.array([x3, y3])
        for step in range(1, 21):
            t = step / 20
            rest = 1 - t
            point = rest**3 * start + 3 * rest**2 * t * first + 3 * rest * t**2 * second + t**3 * end
            points.append(tuple(point))
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).polygon([tuple(point) for point in points], fill=255)
    return mask


def cut(pixels, mask):
    layer = Image.composite(pixels, Image.new("RGB", pixels.size), mask).convert("RGBA")
    layer.putalpha(mask)
    return layer


def composite(layers):
    canvas = Image.new("RGBA", layers[0].size)
    for layer in layers:
        canvas.alpha_composite(layer)
    return canvas


def motion_weights(trace, x, y):
    heel, toe = np.array(trace["hinge"], dtype=np.float32)
    grip = np.array(trace["pinch"], dtype=np.float32)
    wrist = np.array(trace["wrist"], dtype=np.float32)
    axis = toe - heel
    grip_side = axis[0] * (grip[1] - heel[1]) - axis[1] * (grip[0] - heel[0])
    paper = (axis[0] * (y - heel[1]) - axis[1] * (x - heel[0])) / grip_side
    paper = np.clip(paper, 0, 1.4) ** 1.25
    hand = np.clip((x - wrist[0]) / (grip[0] - wrist[0]), 0, 1)
    hand = hand**2 * (3 - 2 * hand)
    return paper.astype(np.float32), hand.astype(np.float32)


def warp(layer, weight, x, y, dx, dy):
    # Two inverse-map refinements keep the weighted deformation attached to
    # the paper and the grip, including as the page silhouette moves.
    map_x = x - dx * weight
    map_y = y - dy * weight
    for _ in range(2):
        local = cv2.remap(weight, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        map_x = x - dx * local
        map_y = y - dy * local
    warped = cv2.remap(np.asarray(layer), map_x, map_y, cv2.INTER_LINEAR)
    # Interpolation sampled transparent black, so restore straight RGB for Pillow.
    alpha = warped[:, :, 3:4].astype(np.float32)
    rgb = warped[:, :, :3].astype(np.float32)
    colors = np.divide(rgb * 255, alpha, out=np.zeros_like(rgb), where=alpha > 0)
    warped[:, :, :3] = np.clip(np.rint(colors), 0, 255).astype(np.uint8)
    return Image.fromarray(warped)


def draw_review(path, original, peak, trace):
    annotated = original.copy()
    draw = ImageDraw.Draw(annotated)
    draw.line([tuple(point) for point in trace["hinge"]], fill="#237f82", width=3)
    for name, color in (("pinch", "#b9612d"), ("page_corner", "#b9612d"), ("holding_finger", "#b9612d")):
        x, y = trace[name]
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=color, outline="white", width=2)
    size = (720, round(original.height * 720 / original.width))
    sheet = Image.new("RGB", (2 * size[0], size[1] + 30), "#f4e9d7")
    font = ImageFont.load_default(size=16)
    for x, image, title in ((0, annotated, "0 px"), (size[0], peak, "+7 px / -15 px")):
        sheet.paste(image.resize(size, Image.Resampling.LANCZOS), (x, 30))
        ImageDraw.Draw(sheet).text((x + 12, 7), title, fill="#315553", font=font)
    sheet.save(path, quality=91)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "exports")
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    trace = json.loads((HERE / "trace.json").read_text())
    source = Image.open(SOURCE).convert("RGB")
    crop = trace["crop_xyxy"].copy()
    top_margin = trace["top_margin_px"]
    crop[1] -= top_margin
    pixels = source.crop(tuple(crop))
    for key in ("pinch", "holding_finger", "page_corner", "wrist"):
        trace[key][1] += top_margin
    for point in trace["hinge"]:
        point[1] += top_margin
    for path in trace["paths"].values():
        for segment in path:
            for index in range(1, len(segment), 2):
                segment[index] += top_margin
    masks = {name: mask_from_path(pixels.size, path) for name, path in trace["paths"].items()}
    grip_mask = masks["pinching_hand"]
    hold_mask = masks["supporting_hand"]
    page_mask = ImageChops.subtract(masks["turning_page"], ImageChops.lighter(grip_mask, hold_mask))
    motion_mask = ImageChops.lighter(page_mask, grip_mask)
    book_mask = ImageChops.subtract(masks["book"], ImageChops.lighter(motion_mask, hold_mask))
    subject = ImageChops.lighter(ImageChops.lighter(motion_mask, hold_mask), book_mask)
    masks = {
        "scene-visible": ImageChops.invert(subject),
        "book-visible": book_mask,
        "page-visible": page_mask,
        "pinching-hand": grip_mask,
        "supporting-hand": hold_mask,
    }
    layers = {name: cut(pixels, mask) for name, mask in masks.items()}
    neutral = composite(list(layers.values()))
    assert neutral.getchannel("A").getextrema() == (255, 255)
    assert ImageChops.difference(neutral.convert("RGB"), pixels).getbbox() is None
    for name, layer in layers.items():
        layer.save(output / f"{name}.png", optimize=True)

    x, y = np.meshgrid(np.arange(pixels.width, dtype=np.float32), np.arange(pixels.height, dtype=np.float32))
    paper, hand = motion_weights(trace, x, y)
    pinch_x, pinch_y = trace["pinch"]
    assert page_mask.getpixel((pinch_x, pinch_y)) == 255
    assert grip_mask.getpixel((pinch_x - 1, pinch_y)) == 255
    assert np.isclose(paper[pinch_y, pinch_x], 1) and hand[pinch_y, pinch_x] == 1
    assert all(paper[hy, hx] == 0 for hx, hy in trace["hinge"])
    # Protect the fixed hand and the gutter while filling only the region
    # opened by the moving contour. This underfill is for this small gesture.
    guard = ImageChops.subtract(motion_mask.filter(ImageFilter.MaxFilter(5)), hold_mask)
    fill_mask = guard.filter(ImageFilter.MaxFilter(5))
    estimate = Image.fromarray(cv2.inpaint(np.asarray(pixels), np.asarray(fill_mask), 5, cv2.INPAINT_TELEA))
    underfill = Image.composite(estimate, pixels, guard)
    swept = Image.new("L", pixels.size)

    fps = trace["fps"]
    lift_frames = trace["lift_frames"]
    frame_count = trace["frames"]
    still_frames = frame_count - lift_frames
    moving = []
    outside = ImageChops.invert(guard.filter(ImageFilter.MaxFilter(53))).convert("RGB")
    holding = hold_mask.convert("RGB")
    max_changed = 0
    for index in range(lift_frames):
        t = index / (lift_frames - 1)
        phase = float(np.sin(np.pi * t) ** 2)
        if index in (0, lift_frames - 1):
            moving.append(pixels)
            continue
        dx, dy = (value * phase for value in trace["lift_px"])
        moving_page = warp(layers["page-visible"], paper, x, y, dx, dy)
        moving_hand = warp(layers["pinching-hand"], hand, x, y, dx, dy)
        moved = ImageChops.lighter(moving_page.getchannel("A"), moving_hand.getchannel("A"))
        assert moved.getbbox()[1] > 0
        swept = ImageChops.lighter(swept, ImageChops.subtract(guard, moved))
        faded_fill = Image.blend(pixels, underfill, min(phase * 4, 1))
        backdrop = Image.composite(underfill, faded_fill, motion_mask)
        frame = composite([backdrop.convert("RGBA"), moving_page, moving_hand, layers["supporting-hand"]]).convert("RGB")
        diff = ImageChops.difference(frame, pixels)
        assert ImageChops.multiply(diff, holding).getbbox() is None
        assert ImageChops.multiply(diff, outside).getbbox() is None
        max_changed = max(max_changed, int(np.any(np.asarray(diff), axis=-1).sum()))
        moving.append(frame)

    cut(underfill, swept.point(lambda value: 255 if value else 0)).save(
        output / "page-lift-underfill.png", optimize=True,
    )
    # Keep the still hold as a single encoded frame to avoid repeated copies.
    durations = [round(still_frames * 1000 / fps)]
    durations.extend(
        round((still_frames + step + 1) * 1000 / fps) - round((still_frames + step) * 1000 / fps)
        for step in range(lift_frames)
    )
    pixels.save(
        output / "page-lift.webp", save_all=True, append_images=moving,
        duration=durations, loop=0, quality=89, method=4,
    )
    with Image.open(output / "page-lift.webp") as playback:
        encoded_frames = playback.n_frames
        encoded_ms = 0
        for frame in ImageSequence.Iterator(playback):
            frame.load()
            encoded_ms += frame.info["duration"]
        assert playback.info["loop"] == 0 and encoded_ms == sum(durations)
        # WebP can merge neighbouring identical samples at the extremes.
        assert encoded_frames >= lift_frames - 3 and max_changed > 0

    full = source.copy()
    full.paste(neutral.convert("RGB"), tuple(crop[:2]))
    assert ImageChops.difference(full, source).getbbox() is None
    draw_review(output / "contact-sheet.webp", pixels, moving[lift_frames // 2], trace)
    (output / "verification.json").write_text(json.dumps({
        "source": SOURCE.name,
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "canvas": list(source.size),
        "layer_origin": crop[:2],
        "layer_size": list(pixels.size),
        "neutral_composite_exact": True,
        "fixed_hand_unchanged": True,
        "outside_swept_patch_unchanged": True,
        "page_and_finger_share_pinch_displacement": True,
        "hinge_endpoints_fixed": True,
        "max_changed_pixels_per_frame": max_changed,
        "sample_frames": frame_count,
        "peak_lift_px": trace["lift_px"],
        "encoded_frames": encoded_frames,
        "encoded_duration_ms": encoded_ms,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
