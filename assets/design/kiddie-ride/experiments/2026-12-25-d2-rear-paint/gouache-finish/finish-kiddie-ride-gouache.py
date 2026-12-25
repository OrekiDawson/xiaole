"""参考木火车原画的纸纹，给已经合成的车底定点补色。"""

import argparse
import hashlib
from io import BytesIO
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "closed-bay/review"
NAME = "kiddie-ride-d2-rear-paint"
PREFIX = "kiddie-ride-d2-gouache"
CROP = (448, 1096, 1880, 1676)
FACE = (765, 55, 1185, 465)
REFERENCE = (
    "83e0b7fb1369fb9399cea091ca6ac23389070d2d:assets/design/character-proposals/"
    "2026-12-25-toy-train/xiaojingtong-toy-train-01.png"
)
REFERENCE_SHA256 = "96b6279e0ab826dcee82966244265ebf218e49db78eb80a1ed7588ce15377425"
PAPER_CROP = (1630, 48, 2290, 382)
BOUNDS = (735, 130, 1342, 554)

# 手工定出各笔覆盖的位置。所有宽度坐标以原尺寸裁片为准。
STROKES = (
    (((755, 485), (793, 514), (949, 544), (1155, 541), (1326, 492), (1344, 525),
       (1258, 544), (1039, 566), (830, 556), (751, 520)), (-13, -12, -10), 13),
    (((764, 316), (857, 334), (960, 352), (954, 384), (878, 368), (768, 356)),
     (15, 17, 15), 17),
    (((772, 458), (903, 443), (959, 451), (977, 509), (863, 508), (763, 471)),
     (-6, -7, -5), 21),
    (((1098, 272), (1202, 283), (1285, 291), (1214, 312), (1133, 321)),
     (11, 15, 14), 13),
    (((1006, 370), (1146, 327), (1267, 321), (1291, 337), (1218, 369), (1035, 402)),
     (14, 16, 12), 20),
    (((1056, 520), (1140, 495), (1247, 486), (1310, 467), (1289, 507), (1153, 529)),
     (10, 13, 10), 13),
    (((853, 229), (950, 212), (976, 221), (963, 261), (895, 277), (848, 268)),
     (13, 9, 10), 16),
    (((991, 152), (1038, 144), (1034, 230), (1016, 254), (990, 235)), (15, 14, 9), 12),
    (((997, 411), (1027, 405), (1047, 415), (1034, 446), (1000, 449)), (7, 5, 2), 8),
)


def stroke_mask(size, polygon, radius):
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(radius))


def paper_grain():
    source = subprocess.check_output(["git", "cat-file", "blob", REFERENCE], cwd=HERE.parents[5])
    assert hashlib.sha256(source).hexdigest() == REFERENCE_SHA256
    with Image.open(BytesIO(source)) as image:
        paper = image.crop(PAPER_CROP).convert("L").resize(
            (BOUNDS[2] - BOUNDS[0], BOUNDS[3] - BOUNDS[1]), Image.Resampling.LANCZOS)
    detail = np.asarray(paper, dtype=np.float32) - np.asarray(paper.filter(ImageFilter.GaussianBlur(4)))
    # 只转移纸张的灰度细节。光线、形状和原画配色不随参考图迁移。
    detail = np.clip(detail * 1.75, -10, 10)
    return detail


def finish(patch, envelope):
    values = np.asarray(patch, dtype=np.float32).copy()
    for polygon, color, radius in STROKES:
        strength = np.asarray(stroke_mask(patch.size, polygon, radius), dtype=np.float32) / 255
        values += strength[:, :, None] * color

    # 只在后罩表面柔化数字图形的硬边，保留细销和窗框连线。
    pane = ((755, 295), (1091, 248), (1321, 291), (1323, 500), (990, 547), (759, 507))
    strength = np.asarray(stroke_mask(patch.size, pane, 8), dtype=np.float32) / 255
    softened = np.asarray(patch.filter(ImageFilter.GaussianBlur(.92)), dtype=np.float32)
    values += (softened - np.asarray(patch)) * strength[:, :, None] * .55

    grain = np.zeros(strength.shape, dtype=np.float32)
    x0, y0, x1, y1 = BOUNDS
    grain[y0:y1, x0:x1] = paper_grain()
    grain_zone = ((765, 299), (839, 225), (978, 146), (1068, 133), (1159, 173),
                  (1319, 288), (1326, 508), (982, 552), (757, 507))
    paper_weight = np.asarray(stroke_mask(patch.size, grain_zone, 12), dtype=np.float32) / 255
    values += (grain * paper_weight)[:, :, None]
    paint = Image.fromarray(np.clip(values.round(), 0, 255).astype(np.uint8))
    return Image.composite(paint, patch, envelope)


def blend_deck_seam(patch, envelope):
    """以同一张图缝两侧的油漆颜色补齐底座接缝。"""
    original = np.asarray(patch, dtype=np.float32)
    pixels = original.copy()
    low_frequency = np.asarray(patch.filter(ImageFilter.GaussianBlur(2.4)), dtype=np.float32)
    anchors_x = [604, 626, 640, 655, 675, 702, 745, 820, 905, 951, 970]
    anchors_y = [546, 552, 555, 557, 558, 559, 558, 559, 556, 552, 549]
    columns = np.arange(anchors_x[0], anchors_x[-1] + 1)
    center = np.rint(np.interp(columns, anchors_x, anchors_y)).astype(int)
    taper = np.minimum(np.clip((columns - 604) / 28, 0, 1), np.clip((970 - columns) / 75, 0, 1))
    above = low_frequency[center - 8, columns]
    below = low_frequency[center + 6, columns]
    seam = np.zeros(original.shape[:2], dtype=np.uint8)
    for offset in range(-5, 6):
        rows = center + offset
        fraction = (offset + 8) / 14
        interpolated = above + fraction * (below - above)
        texture = np.clip(original[rows, columns] - low_frequency[rows, columns], -2, 2)
        edge_strength = .98 * (1 + np.cos(offset * np.pi / 6)) / 2
        weight = (taper * edge_strength)[:, None]
        pixels[rows, columns] += weight * (interpolated + texture - original[rows, columns])
        seam[rows, columns] = np.where(taper > 0, 255, 0)
    paint = Image.fromarray(np.clip(pixels.round(), 0, 255).astype(np.uint8))
    seam_mask = Image.fromarray(seam)
    return Image.composite(paint, patch, seam_mask), ImageChops.lighter(envelope, seam_mask)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deck-seam", action="store_true", help="同步柔化底座接缝")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    with Image.open(BASE / f"{NAME}-full.png") as image:
        original = image.convert("RGBA")
        profile = image.info.get("icc_profile")
    with Image.open(BASE / f"{NAME}-rear-envelope.png") as image:
        envelope = image.convert("L")
    patch = original.crop(CROP)
    painted = finish(patch.convert("RGB"), envelope)
    if args.deck_seam:
        painted, envelope = blend_deck_seam(painted, envelope)
    merged = painted.convert("RGBA")
    for before, after in zip(patch.split(), merged.split(), strict=True):
        assert ImageChops.multiply(ImageChops.difference(before, after),
                                  ImageChops.invert(envelope)).getbbox() is None
    full = original.copy()
    full.paste(merged, CROP[:2])
    assert full.getchannel("A").getextrema() == (255, 255)
    assert ImageChops.difference(full.crop(FACE).convert("RGB"), original.crop(FACE).convert("RGB")).getbbox() is None
    icon = full.copy()
    icon.thumbnail((90, 90), Image.Resampling.LANCZOS)
    square = Image.new("RGBA", (90, 90))
    square.paste(icon, ((90 - icon.width) // 2, (90 - icon.height) // 2))
    args.output.mkdir(parents=True, exist_ok=True)
    if args.deck_seam:
        envelope.save(args.output / f"{PREFIX}-envelope.png")
    for label, image in {"full": full, "chassis": merged, "face": full.crop(FACE), "90dp-1x": square}.items():
        image.save(args.output / f"{PREFIX}-{label}.png", icc_profile=profile)


if __name__ == "__main__":
    main()
