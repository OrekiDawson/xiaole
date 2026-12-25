"""Render the painted floor cushion and verify its foreground split."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
DEFAULT_FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SIZE = (1120, 720)
REST = [
    (158, 428), (175, 378, 235, 307, 285, 265), (314, 237, 340, 225, 388, 224),
    (500, 216, 653, 217, 751, 226), (798, 228, 823, 242, 850, 272),
    (898, 322, 943, 370, 966, 420), (985, 459, 974, 486, 933, 510),
    (867, 541, 706, 551, 569, 550), (433, 552, 254, 545, 189, 515),
    (149, 497, 141, 466, 158, 428),
]
PRESSED = [
    (158, 428), (175, 378, 235, 307, 285, 265), (314, 237, 341, 228, 388, 228),
    (495, 228, 645, 229, 751, 230), (798, 231, 823, 242, 850, 272),
    (898, 322, 943, 370, 966, 420), (985, 459, 975, 487, 933, 512),
    (866, 545, 695, 562, 569, 567), (435, 565, 254, 549, 189, 515),
    (149, 497, 141, 466, 158, 428),
]
BOTTOM = [
    (158, 427), (198, 371, 237, 307, 289, 263), (319, 238, 345, 226, 390, 225),
    (493, 221, 659, 219, 751, 227), (799, 231, 824, 243, 850, 272),
    (902, 320, 954, 384, 968, 420), (995, 483, 981, 530, 940, 553),
    (873, 585, 706, 594, 568, 595), (427, 595, 256, 586, 186, 554),
    (141, 532, 134, 482, 158, 427),
]


def curve(path):
    result = [path[0]]
    for x1, y1, x2, y2, x3, y3 in path[1:]:
        x0, y0 = result[-1]
        for fraction in np.linspace(0, 1, 37)[1:]:
            rest = 1 - fraction
            first, second = 3 * rest**2 * fraction, 3 * rest * fraction**2
            result.append((rest**3 * x0 + first*x1 + second*x2 + fraction**3*x3,
                           rest**3 * y0 + first*y1 + second*y2 + fraction**3*y3))
    return result


def silhouette(path):
    alpha = Image.new('L', (SIZE[0] * 2, SIZE[1] * 2))
    ImageDraw.Draw(alpha).polygon([(x*2, y*2) for x, y in curve(path)], fill=255)
    return alpha.resize(SIZE, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(.85))


def stroke(path, width, blur):
    mask = Image.new('L', SIZE)
    ImageDraw.Draw(mask).line(curve(path), fill=255, width=width, joint='curve')
    return np.asarray(mask.filter(ImageFilter.GaussianBlur(blur)), dtype=np.float32) / 255


def wash(rng, width, height):
    samples = rng.integers(0, 256, (height, width), dtype=np.uint8)
    return np.asarray(Image.fromarray(samples).resize(SIZE, Image.Resampling.BICUBIC), dtype=np.float32) / 128 - 1


def fabric_texture(source):
    sample = source.resize((1133, 850), Image.Resampling.LANCZOS).crop((601, 639, 692, 670)).convert('L')
    threads = np.asarray(sample, dtype=np.float32) - np.asarray(sample.filter(ImageFilter.GaussianBlur(3)), dtype=np.float32)
    stripes = np.concatenate((threads, np.fliplr(threads)), axis=1)
    sample = np.concatenate((stripes, np.flipud(stripes)), axis=0)
    return np.clip(np.tile(sample, (SIZE[1] // sample.shape[0] + 1, SIZE[0] // sample.shape[1] + 1))[:SIZE[1], :SIZE[0]], -14, 14)


def color_layer(color, value, alpha):
    rgb = np.asarray(color) + value[:, :, None]
    layer = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))).convert('RGBA')
    layer.putalpha(alpha)
    return layer


def cushion(pressed, texture, x, y):
    top_path = PRESSED if pressed else REST
    top = silhouette(top_path)
    bottom = silhouette(BOTTOM)
    light = 18 - (x - 370) * .019 - (y - 300) * .025
    shade = 28 * np.exp(-((y-594)/31)**2 - ((x-690)/370)**2)
    seam_y = 566 if pressed else 550
    lip = [(171, 489), (248, 542, 416, seam_y, 568, seam_y), (722, seam_y, 885, 542, 958, 488)]
    rim = stroke(lip, 12, 5)
    side = color_layer((129, 142, 127), texture + light - shade - rim*23, bottom)
    top_light = 19*np.exp(-((x-438)/355)**2 - ((y-326)/122)**2)
    dent_depth = 37 if pressed else 8
    dent = dent_depth*np.exp(-((x-563)/195)**2 - ((y-419)/67)**2)
    folds = (
        ([(157, 459), (201, 443, 222, 457, 254, 460)], -18, 31),
        ([(181, 473), (219, 465, 243, 478, 271, 481)], 15, 36),
        ([(942, 448), (905, 441, 872, 452, 844, 465)], -18, 33),
        ([(944, 479), (904, 465, 876, 471, 847, 485)], 14, 35),
        ([(449, 518), (460, 503, 489, 485, 510, 482)], -15, 27),
        ([(636, 535), (676, 513, 696, 504, 703, 493)], -16, 32),
        ([(313, 310), (331, 291, 363, 275, 385, 270)], 18, 28),
        ([(201, 442), (211, 425, 238, 400, 269, 389)], -18, 27),
        ([(236, 493), (270, 501, 312, 501, 353, 492)], 16, 29),
        ([(838, 418), (886, 424, 907, 433, 924, 445)], 15, 27),
    )
    creases = sum(stroke(path, width, width*.40) * strength for path, strength, width in folds)
    panel = color_layer((153, 168, 145), texture + light + top_light - dent + creases, top)
    stitch_path = [(211, 485), (279, 524, 429, seam_y-9, 568, seam_y-10),
                   (706, seam_y-9, 851, 524, 929, 486)]
    seam = stroke([(211, 485), (294, 531, 430, seam_y-7, 568, seam_y-7),
                   (707, seam_y-7, 859, 526, 930, 487)], 5, 1.5)
    inner_edge = np.asarray(ImageChops.subtract(top, top.filter(ImageFilter.MinFilter(9))), dtype=np.float32) / 255
    filament = Image.new('L', SIZE)
    segments = curve(stitch_path)
    for index in range(1, len(segments)-1, 2):
        ImageDraw.Draw(filament).line(segments[index:index+2], width=2, fill=115)
    stitches = np.asarray(filament.filter(ImageFilter.GaussianBlur(.65)), dtype=np.float32) / 255
    detail = np.asarray(top, dtype=np.float32) / 255
    trim_alpha = np.clip((stitches*.78 + inner_edge*.42) * detail * 255, 0, 255)
    ribbon = color_layer((201, 192, 154), texture*.54 + light, Image.fromarray(np.uint8(trim_alpha)))
    inner_seam = color_layer((119, 137, 121), texture*.45, Image.fromarray(np.uint8(seam * detail * 90)))
    side.alpha_composite(panel)
    side.alpha_composite(inner_seam)
    side.alpha_composite(ribbon)
    return Image.alpha_composite(Image.new("RGBA", SIZE), side)


def floor_shadow(x, y):
    wide = 78 * np.exp(-((x-590)/390)**2 - ((y-553 - (x-590)*.028)/40)**2)
    contact = 59 * np.exp(-((x-566)/372)**2 - ((y-580)/15)**2)
    shadow = Image.new('RGBA', SIZE, '#697c88')
    inset = np.minimum(x, SIZE[0] - 1 - x)
    taper = np.clip((inset - 18) / 105, 0, 1)
    taper = taper**2 * (3 - 2*taper)
    alpha = np.clip(wide + contact - 2, 0, 255) * taper
    shadow.putalpha(Image.fromarray(np.uint8(alpha)))
    return shadow


def split_front(art):
    region = [(119, 520), (240, 510, 379, 558, 562, 561), (740, 563, 932, 505, 1006, 506),
              (1016, 550, 1016, 614, 1006, 644), (826, 653, 318, 653, 119, 644), (106, 606, 106, 555, 119, 520)]
    matte = silhouette(region).point(lambda value: 255 if value >= 128 else 0)
    zero = Image.new('RGBA', SIZE)
    back = Image.composite(zero, art, matte)
    front = Image.composite(art, zero, matte)
    recomposed = np.array(Image.alpha_composite(back, front))
    original = np.array(art)
    assert np.array_equal(recomposed[:, :, 3], original[:, :, 3])
    assert np.array_equal(recomposed[original[:, :, 3] > 0], original[original[:, :, 3] > 0])
    return back, front


def preview(rest, shadow, back, front, toy, paper, font):
    sheet = Image.new('RGB', (1180, 575), '#f7eee0')
    text = ImageDraw.Draw(sheet)
    for i, title in enumerate(('空垫 · 侧前方', '毛绒接触 · 承重状态')):
        scene = paper.copy()
        scene.alpha_composite(shadow)
        if i == 0:
            scene.alpha_composite(rest)
        else:
            scene.alpha_composite(back)
            yy, xx = np.indices((SIZE[1], SIZE[0]))
            touch = 83*np.exp(-((xx-562)/137)**2-((yy-454)/24)**2)
            touch += 85*np.exp(-((xx-595)/60)**2-((yy-462)/9)**2)
            touch += 54*np.exp(-((xx-466)/51)**2-((yy-446)/10)**2)
            touch = np.clip(touch, 0, 255)
            seat_shadow = Image.new('RGBA', SIZE, '#68746d')
            seat_shadow.putalpha(Image.fromarray(np.uint8(touch)))
            scene.alpha_composite(seat_shadow)
            scene.alpha_composite(toy, (377, 80))
            scene.alpha_composite(front)
        sheet.paste(scene.resize((590, 436), Image.Resampling.LANCZOS).convert('RGB'), (i*590, 42))
        text.text((i*590+26, 15), title, fill='#4b5146', font=font)
    text.text((26, 512), '织物包边、软填充，前缘与地面影可以单独叠放', fill='#4b5146', font=font)
    return sheet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=HERE.parents[3])
    parser.add_argument('--font', default=DEFAULT_FONT)
    parser.add_argument('--output', type=Path, default=HERE / 'exports')
    args = parser.parse_args()
    design = args.root / 'assets/design'
    source = design / 'character-proposals/2026-12-25-pet-cats-life-pose/xiaole-pudding-sleeping-02.png'
    bear = design / 'plush-toys/plush-bear-01/cutout-v1/plush-bear-01-rgba.png'
    args.output.mkdir(parents=True, exist_ok=True)
    x, y = np.meshgrid(np.arange(SIZE[0]), np.arange(SIZE[1]))
    rng = np.random.default_rng(9251)
    cloud = wash(rng, 17, 12) * 8 + wash(rng, 71, 57) * 4.5 + wash(rng, 312, 212) * 1.5
    with Image.open(source) as art:
        texture = fabric_texture(art) * .83 + cloud
    rest = cushion(False, texture, x, y)
    pressed = cushion(True, texture, x, y)
    assert ImageChops.difference(rest, pressed).getchannel('A').getbbox()
    shade = floor_shadow(x, y)
    back, front = split_front(pressed)
    for name, layer in (('cushion-rest', rest), ('cushion-pressed', pressed), ('floor-shadow', shade), ('pressed-back', back), ('pressed-front', front)):
        alpha = layer.getchannel('A')
        left, top, right, bottom = alpha.getbbox()
        assert 0 < left < right < SIZE[0] and 0 < top < bottom < SIZE[1]
        layer.save(args.output / (name + '.png'), optimize=True)
    warm = Image.fromarray(np.uint8(np.clip(245 + texture*.41, 0, 255)))
    paper = ImageOps.colorize(warm, '#9a7860', '#fff8e9').convert('RGBA')
    with Image.open(bear) as toy:
        rendered_toy = toy.resize((354, 390), Image.Resampling.LANCZOS)
    font = ImageFont.truetype(args.font, 24, index=2 if args.font == DEFAULT_FONT else 0)
    preview(rest, shade, back, front, rendered_toy, paper, font).save(args.output / 'contact-preview.webp', quality=91, method=6)
    record = {
        'canvas_px': list(SIZE),
        'nominal_size_cm': [60, 56, 7],
        'position': '斜前方，暖光从左上。先放地面投影，再放坐垫。承重前后底边基本对齐。',
        'support_area_px': [[410, 368], [706, 366], [768, 467], [361, 477]],
        'seat_contact_px': [562, 456],
        'floor_baseline_y_px': 593,
        'loaded_layer_order': ['floor-shadow.png', 'pressed-back.png', '<坐在垫上的角色或道具与接触影>', 'pressed-front.png'],
        'source': {str(p.relative_to(args.root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in (source, bear)},
        'verification': '承重后垫的前、后层可逐像素复合为完整承重状态。接触校样使用独立小熊，地面阴影和坐面接触影分别处理。',
    }
    (args.output / 'layout.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
