"""Paint reusable props using material samples from the archived Pudding candidate."""

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parent.parent
PHOTO = DESIGN / "baselines/pet-cats/reference/pudding-sleeping-20261225.jpg"
ART = DESIGN / "character-proposals/2026-12-25-pet-cats-life-pose/xiaole-pudding-sleeping-02.png"
SIZE = (1120, 740)

BED = [
    (122, 365), (125, 301, 239, 221, 411, 191), (605, 153, 829, 182, 942, 262),
    (1015, 304, 1044, 353, 1030, 420), (1020, 486, 979, 556, 919, 596),
    (821, 660, 573, 685, 359, 644), (232, 620, 160, 562, 137, 498), (120, 454, 114, 402, 122, 365),
]
LIP = [
    (121, 365), (125, 301, 239, 221, 411, 191), (605, 153, 829, 182, 942, 262),
    (1015, 304, 1045, 354, 1030, 406), (1014, 473, 925, 531, 810, 558),
    (635, 599, 409, 579, 259, 527), (154, 492, 104, 430, 121, 365),
]
WELL = [
    (175, 371), (177, 319, 277, 254, 433, 222), (588, 193, 786, 212, 900, 280),
    (965, 314, 998, 353, 976, 403), (948, 463, 844, 500, 751, 521),
    (578, 560, 388, 542, 272, 502), (211, 480, 166, 425, 175, 371),
]
PAD = [
    (209, 407), (210, 367, 288, 319, 402, 293), (540, 263, 710, 268, 841, 317),
    (917, 343, 961, 377, 958, 417), (935, 463, 827, 503, 736, 523),
    (571, 551, 386, 534, 276, 489), (234, 473, 205, 440, 209, 407),
]
BLANKET = [
    (173, 340), (159, 315, 168, 280, 217, 270), (267, 254, 309, 267, 350, 248),
    (402, 223, 465, 217, 522, 234), (559, 246, 596, 234, 630, 216),
    (681, 191, 741, 205, 790, 231), (827, 250, 855, 245, 885, 259),
    (927, 278, 949, 306, 971, 344), (986, 365, 983, 388, 963, 413),
    (948, 432, 961, 461, 976, 487), (999, 526, 982, 590, 947, 613),
    (912, 637, 881, 622, 849, 591), (818, 558, 807, 540, 777, 548),
    (743, 555, 718, 580, 684, 569), (651, 560, 639, 545, 606, 552),
    (575, 559, 555, 579, 521, 580), (485, 581, 472, 569, 438, 584),
    (395, 603, 355, 609, 315, 623), (276, 638, 254, 658, 217, 647),
    (178, 635, 170, 615, 177, 582), (186, 541, 211, 508, 211, 466),
    (211, 424, 196, 399, 173, 340),
]
FOREGROUND = [
    (25, 473), (125, 457, 165, 465, 213, 484), (300, 525, 439, 564, 562, 542),
    (635, 529, 654, 554, 718, 536), (761, 524, 790, 509, 832, 501),
    (912, 488, 934, 447, 986, 451), (1032, 452, 1065, 447, 1091, 455),
    (1107, 499, 1104, 688, 1091, 727), (837, 736, 277, 736, 25, 727),
]
FOLDS = [
    ([(186, 329), (216, 349, 240, 378, 235, 425), (230, 467, 225, 512, 205, 563)], -38, 15),
    ([(232, 278), (295, 286, 329, 305, 348, 355), (370, 417, 312, 500, 295, 555)], 20, 28),
    ([(278, 339), (315, 422, 265, 483, 269, 527)], -23, 16),
    ([(360, 251), (414, 283, 463, 278, 502, 307)], -33, 17),
    ([(507, 249), (532, 281, 547, 299, 590, 292), (628, 287, 647, 267, 667, 245)], 22, 21),
    ([(641, 243), (680, 269, 723, 280, 758, 277)], -32, 15),
    ([(769, 243), (802, 268, 774, 302, 808, 324), (840, 345, 876, 334, 902, 379)], 25, 27),
    ([(905, 280), (916, 323, 883, 377, 908, 422), (923, 452, 946, 485, 946, 528)], -38, 16),
    ([(943, 333), (957, 373, 920, 414, 939, 465), (954, 510, 970, 578, 937, 602)], 27, 16),
    ([(230, 465), (298, 481, 361, 510, 410, 516), (465, 526, 536, 516, 583, 506),
      (639, 492, 672, 530, 724, 509), (778, 480, 822, 452, 886, 461)], -41, 20),
    ([(196, 573), (232, 597, 298, 565, 345, 564), (399, 563, 440, 532, 499, 551),
      (538, 560, 574, 523, 622, 524), (663, 523, 686, 552, 729, 534),
      (758, 519, 789, 493, 823, 512), (861, 535, 899, 585, 936, 568)], 29, 22),
    ([(815, 532), (865, 529, 874, 597, 921, 605)], -23, 14),
]


def points(path):
    result = [path[0]]
    for x1, y1, x2, y2, x3, y3 in path[1:]:
        x0, y0 = result[-1]
        for index in range(1, 65):
            t = index / 64
            rest = 1 - t
            x = rest**3 * x0 + 3 * rest**2 * t * x1 + 3 * rest * t**2 * x2 + t**3 * x3
            y = rest**3 * y0 + 3 * rest**2 * t * y1 + 3 * rest * t**2 * y2 + t**3 * y3
            result.append((x, y))
    return result


def shape(path):
    matte = Image.new("L", (SIZE[0] * 2, SIZE[1] * 2))
    ImageDraw.Draw(matte).polygon([(round(x * 2), round(y * 2)) for x, y in points(path)], fill=255)
    return matte.resize(SIZE, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(.55))


def stroke(path, width, blur):
    mask = Image.new("L", SIZE)
    ImageDraw.Draw(mask).line(points(path), fill=255, width=width, joint="curve")
    return np.asarray(mask.filter(ImageFilter.GaussianBlur(blur)), dtype=np.float32) / 255


def noise(rng, size):
    small = rng.integers(0, 256, size[::-1], dtype=np.uint8)
    return np.asarray(Image.fromarray(small).resize(SIZE, Image.Resampling.BICUBIC), dtype=np.float32) / 127.5 - 1


def grain(art, box):
    patch = art.crop(box).convert("L")
    difference = np.array(patch, dtype=np.float32) - np.array(patch.filter(ImageFilter.GaussianBlur(4)), dtype=np.float32)
    difference = np.clip(difference, -10, 10)
    # Mirror successive patches to avoid seams in the material.
    tiles = np.concatenate((difference, np.fliplr(difference)), axis=1)
    tiles = np.concatenate((tiles, np.flipud(tiles)), axis=0)
    repeats = (SIZE[1] // tiles.shape[0] + 1, SIZE[0] // tiles.shape[1] + 1)
    return np.tile(tiles, repeats)[:SIZE[1], :SIZE[0]]


def paint(color, tone, mask):
    rgb = np.clip(np.asarray(color)[None, None, :] + tone[:, :, None], 0, 255).astype(np.uint8)
    surface = Image.fromarray(rgb).convert("RGBA")
    surface.putalpha(mask)
    return surface


def compose(*layers):
    base = Image.new("RGBA", SIZE)
    for layer in layers:
        base.alpha_composite(layer)
    return base


def split_front(composite):
    matte = shape(FOREGROUND).point(lambda value: 255 if value >= 128 else 0)
    empty = Image.new("RGBA", SIZE)
    above = Image.composite(composite, empty, matte)
    below = Image.composite(empty, composite, matte)
    assert compose(below, above).tobytes() == composite.tobytes()
    return below, above


def make_bed(texture, wash, x, y):
    side, lip, well, pad = map(shape, (BED, LIP, WELL, PAD))
    overall = 24 - .030 * x - .020 * (y - 310)
    shade = np.exp(-((x - 774) / 392)**2 - ((y - 654) / 61)**2) * 31
    woven = wash * 1.16 + texture * .60 + overall
    seam = stroke([(147, 457), (167, 509, 257, 561, 397, 587), (545, 613, 739, 619, 872, 572),
                   (949, 545, 997, 498, 1014, 460)], 3, 1.4) * 18
    rim_shadow = stroke([(161, 438), (247, 541, 447, 577, 602, 581), (765, 588, 972, 520, 1008, 426)], 20, 11) * 40
    shell = paint((199, 172, 140), woven - shade - seam - rim_shadow, side)
    rim_highlight = np.exp(-((x - 345) / 370)**2 - ((y - 385) / 182)**2) * 17
    rim_edge = stroke([(146, 363), (162, 313, 258, 245, 390, 214),
                       (502, 191, 602, 193, 688, 205)], 16, 5) * (18 + wash)
    lining = paint((218, 194, 163), woven + rim_highlight + rim_edge, lip)
    inside = np.exp(-((x - 801) / 305)**2 - ((y - 288) / 106)**2) * 22
    hollow = paint((159, 137, 114), woven + np.clip((y - 245) / 11, 0, 22) - inside,
                   well.filter(ImageFilter.GaussianBlur(1.6)))
    pad_highlight = np.exp(-((x - 504) / 368)**2 - ((y - 425) / 68)**2) * 16
    padding = paint((202, 180, 153), woven + pad_highlight, pad)
    return compose(shell, lining, hollow, padding)


def star(cx, cy, radius, angle, flatten, rng):
    corners = []
    for index in range(10):
        theta = angle + index * math.pi / 5
        length = radius * (.48 if index % 2 else 1) * rng.uniform(.88, 1.09)
        corners.append((cx + math.cos(theta) * length, cy + math.sin(theta) * length * flatten))
    return corners


def make_blanket(texture, wash, x, y, rng):
    fabric = shape(BLANKET)
    folds = sum(stroke(path, int(width * 1.5), width * .44) * depth for path, depth, width in FOLDS)
    lighting = 10 - .019 * (x - 460) - .016 * (y - 350)
    textile = wash + folds + lighting + texture * .83
    body = paint((135, 143, 154), textile, fabric)
    colors = ((221, 201, 162), (228, 211, 182), (187, 153, 141))
    print_masks = [Image.new("L", SIZE) for _ in colors]
    for row, cy in enumerate(range(221, 660, 49)):
        for cx in range(173 + 29 * (row % 2), 997, 65):
            px, py = cx + rng.uniform(-12, 12), cy + rng.uniform(-9, 9)
            radius = rng.uniform(11, 21) * (.75 + .28 * (cy - 215) / 420)
            outline = star(px, py, radius, rng.uniform(-1.95, -1.12), .67 + (cy - 215) / 1150, rng)
            ink = ImageDraw.Draw(print_masks[int(rng.choice(3, p=(.49, .36, .15)))])
            ink.polygon(outline, fill=255)
    patterns = [
        paint(color, textile * .86, ImageChops.multiply(fabric, mask.filter(ImageFilter.GaussianBlur(.9))))
        for color, mask in zip(colors, print_masks)
    ]
    edge = ImageChops.subtract(fabric, fabric.filter(ImageFilter.MinFilter(11)))
    seam = paint((175, 175, 173), textile * .87, edge)
    return compose(body, *patterns, seam)


def contact_sheet(bed, blanket, paper, path):
    sheet = Image.new("RGB", (1440, 1080), (248, 239, 225))
    shadow = Image.new("L", SIZE)
    ImageDraw.Draw(shadow).ellipse((144, 495, 1059, 665), fill=60)
    shadow = shadow.filter(ImageFilter.GaussianBlur(27))
    panels = (
        (compose(bed, blanket), (970, 641), (235, 0)),
        (bed, (720, 476), (0, 604)),
        (blanket, (720, 476), (720, 604)),
    )
    for asset, size, at in panels:
        panel = paper.copy().convert("RGBA")
        if asset is not blanket:
            shade = Image.new("RGBA", SIZE, (110, 87, 78))
            shade.putalpha(shadow)
            panel.alpha_composite(shade)
        panel.alpha_composite(asset)
        sheet.paste(panel.resize(size, Image.Resampling.LANCZOS).convert("RGB"), at)
    sheet.save(path, quality=93)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "exports")
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(61025)
    with Image.open(ART) as source:
        art = source.convert("RGB").resize((1133, 850), Image.Resampling.LANCZOS)
    # Two small painted swatches contain just wool and bed fabric.
    wool = grain(art, (268, 593, 312, 628))
    upholstery = grain(art, (601, 639, 692, 670))
    wash = 10 * noise(rng, (16, 12)) + 6 * noise(rng, (61, 48)) + 2 * noise(rng, (206, 176))
    x, y = np.meshgrid(np.arange(SIZE[0]), np.arange(SIZE[1]))
    bed = make_bed(upholstery, wash, x, y)
    blanket = make_blanket(wool, wash, x, y, rng)
    below, above = split_front(compose(bed, blanket))
    pieces = (("low-cat-bed", bed), ("star-blanket", blanket),
              ("nest-behind-cat", below), ("nest-in-front-of-cat", above))
    for name, asset in pieces:
        alpha = asset.getchannel("A")
        assert asset.size == SIZE and alpha.getextrema() == (0, 255)
        assert alpha.getbbox()[0] > 0 and alpha.getbbox()[2] < SIZE[0]
        asset.save(out / f"{name}.png", optimize=True)
    paper_tone = Image.fromarray(np.uint8(np.clip(247 + wash * .35, 0, 255)))
    paper = ImageOps.colorize(paper_tone, "#d4c3ab", "#f9f0e1")
    contact_sheet(bed, blanket, paper, out / "nest-and-blanket.webp")
    layout = {
        "canvas_px": list(SIZE),
        "reference_photo_sha256": hashlib.sha256(PHOTO.read_bytes()).hexdigest(),
        "paint_material_source_sha256": hashlib.sha256(ART.read_bytes()).hexdigest(),
        "cat_support_polygon": [[292, 398], [383, 332], [706, 324], [867, 382], [768, 498], [418, 518]],
        "floor_contact": [579, 654],
        "suggested_bed_design_cm": [58, 45, 14],
        "suggested_blanket_design_cm": [68, 54],
        "export_order": ["low-cat-bed.png", "star-blanket.png"],
        "composite_order": ["nest-behind-cat.png", "independent-cat", "nest-in-front-of-cat.png"],
        "split_composite_pixel_exact": True,
    }
    (out / "layout.json").write_text(json.dumps(layout, indent=2) + "\n")


if __name__ == "__main__":
    main()
