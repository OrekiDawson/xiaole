import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, PngImagePlugin

SOURCE = Path(__file__).resolve().parent
BLACK = {1, 3, 6, 8, 10}


def keybed(first, last, tint, seed):
    white = [n for n in range(first, last + 1) if n % 12 not in BLACK]
    black = [n for n in range(first, last + 1) if n % 12 in BLACK]
    unit, depth, thickness = 64, 324, 27
    width = len(white) * unit
    y, x = np.ogrid[:depth, :width]
    rng = np.random.default_rng(seed)
    shading = -12 * np.exp(-y / 62) + 3 * np.sin(x / 425)
    texture = rng.normal(0, 2.4, (depth, width))
    color = np.clip(np.array(tint)[None, None, :] + (texture + shading)[..., None], 0, 255)
    top = Image.fromarray(color.astype('uint8'), 'RGB').convert('RGBA')
    draw = ImageDraw.Draw(top)
    draw.rectangle((0, 0, width - 1, 5), fill=(112, 48, 38))
    for edge in range(unit, width, unit):
        draw.line((edge, 6, edge, depth - 1), fill=(169, 153, 136), width=2)
        draw.line((edge + 2, 8, edge + 2, depth - 1), fill=(222, 211, 194))
    shadow = Image.new('RGBA', top.size)
    draw = ImageDraw.Draw(shadow)
    for note in black:
        edge = white.index(note - 1) * unit + unit
        draw.polygon([(edge - 18, 10), (edge + 20, 10), (edge + 29, 191), (edge - 13, 203)], fill=(64, 48, 39, 89))
    top.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(5)))
    draw = ImageDraw.Draw(top)
    for note in black:
        edge = white.index(note - 1) * unit + unit
        draw.polygon([(edge - 19, 2), (edge + 19, 2), (edge + 20, 178), (edge + 14, 190), (edge - 16, 190), (edge - 21, 179)], fill=(28, 27, 27))
        draw.polygon([(edge - 16, 2), (edge + 13, 2), (edge + 13, 174), (edge - 17, 174)], fill=(56, 52, 48))
        draw.line((edge - 16, 3, edge - 17, 171), fill=(88, 80, 72), width=2)
        draw.polygon([(edge - 17, 174), (edge + 13, 174), (edge + 18, 179), (edge + 12, 186), (edge - 13, 186)], fill=(44, 41, 39))
    face = Image.new('RGBA', (width, thickness))
    draw = ImageDraw.Draw(face)
    for row in range(thickness):
        shade = int(22 + row * 0.9)
        draw.line((0, row, width, row), fill=tuple(c - shade for c in tint))
    for edge in range(unit, width, unit):
        draw.line((edge, 0, edge, thickness - 1), fill=(160, 143, 126), width=5)
    return top, face, len(white), len(black)


def warp(layer, size, corners):
    width, height = layer.size
    target = [(0, 0), (width, 0), (width, height), (0, height)]
    system, values = [], []
    for (x, y), (u, v) in zip(corners, target):
        system.extend([[x, y, 1, 0, 0, 0, -u*x, -u*y], [0, 0, 0, x, y, 1, -v*x, -v*y]])
        values.extend([u, v])
    coefficients = np.linalg.solve(system, values)
    return layer.transform(size, Image.Transform.PERSPECTIVE, coefficients, Image.Resampling.BICUBIC)


def restore_hands(original, edited, hand_regions):
    scale = original.width / 1200
    for points in hand_regions:
        low_x, low_y = np.floor(np.min(points, axis=0) * scale).astype(int)
        high_x, high_y = np.ceil(np.max(points, axis=0) * scale).astype(int)
        box = (low_x, low_y, high_x + 1, high_y + 1)
        patch = original.crop(box)
        region = Image.new('L', patch.size)
        ImageDraw.Draw(region).polygon([(x*scale-low_x, y*scale-low_y) for x, y in points], fill=255)
        colors = np.array(patch.convert('RGB'), dtype=np.int16)
        red, green, blue = colors.transpose((2, 0, 1))
        flesh = np.clip((red - green - 14) * 16, 0, 255) * np.clip((green - blue - 10) * 13, 0, 255) / 255
        flesh[(red < 153) | (blue > 214)] = 0
        mask = Image.fromarray(np.minimum(flesh, np.array(region)).astype('uint8')).filter(ImageFilter.GaussianBlur(0.55))
        edited.paste(patch, box[:2], mask)


def add_contact_shadows(edited, surface, positions):
    scale = edited.width / 1200
    shade = Image.new('L', edited.size)
    draw = ImageDraw.Draw(shade)
    for x, y in positions:
        box = tuple(round(v * scale) for v in (x - 4, y - 1, x + 6, y + 4))
        draw.ellipse(box, fill=106)
    blurred = shade.filter(ImageFilter.GaussianBlur(1.1 * scale))
    shadow = Image.new('RGBA', edited.size, (103, 81, 67, 0))
    shadow.putalpha(ImageChops.multiply(blurred, surface.getchannel('A')))
    edited.alpha_composite(shadow)


def replace_local(edited, refined, patches):
    scale = edited.width / 1200
    for polygon in patches:
        mask = Image.new('L', edited.size)
        ImageDraw.Draw(mask).polygon([(round(x * scale), round(y * scale)) for x, y in polygon], fill=255)
        edited.paste(refined, (0, 0), mask.filter(ImageFilter.GaussianBlur(1.35 * scale)))

def composite(output, name, filename, top, face, quad, front, hands, contacts, patches, ends):
    source = Image.open(SOURCE / f'{name}.png')
    original = source.convert('RGBA')
    refined = Image.open(SOURCE / f'{name}-contact.png').convert('RGBA').resize(original.size, Image.Resampling.LANCZOS)
    scale = original.width / 1200
    edited = original.copy()
    replace_local(edited, refined, patches)

    def project(layer, corners):
        oversample = 2
        size = (original.width * oversample, original.height * oversample)
        projected = warp(layer, size, [(x * scale * oversample, y * scale * oversample) for x, y in corners])
        return projected.resize(original.size, Image.Resampling.LANCZOS)

    surface = project(top, quad)
    edited.alpha_composite(project(face, front))
    edited.alpha_composite(surface)
    replace_local(edited, refined, ends)
    add_contact_shadows(edited, surface, contacts)
    restore_hands(refined, edited, hands)
    rgb = edited.convert('RGB')
    png_info = PngImagePlugin.PngInfo()
    for key, value in source.text.items():
        png_info.add_text(key, value)
    rgb.save(output / f'{filename}.png', pnginfo=png_info)
    return rgb

def export_keys(output, name, top, face):
    width, depth = top.size
    canvas = Image.new('RGBA', (width + 56, depth + face.height + 48))
    canvas.alpha_composite(top, (28, 24))
    canvas.alpha_composite(face, (28, depth + 24))
    canvas.save(output / f'{name}.png')


def music_rest(output):
    canvas = Image.new('RGBA', (1024, 620))
    draw = ImageDraw.Draw(canvas)
    rail = (53, 55, 55)
    rim = (97, 103, 103)
    # 黑色开框谱架正面略俯视，底端两根插脚供键盘机身定位。
    draw.polygon([(144,574),(165,574),(183,479),(159,479)], fill=rail)
    draw.polygon([(858,574),(879,574),(865,479),(841,479)], fill=rail)
    draw.polygon([(119,477),(155,67),(869,67),(911,477),(879,470),(842,98),(181,98),(151,470)], fill=rail)
    draw.line([(142,462),(170,83),(855,83),(888,462)], fill=rim, width=4)
    draw.polygon([(484,94),(535,94),(544,467),(480,467)], fill=rail)
    draw.line([(492,101),(490,462)], fill=rim, width=4)
    draw.polygon([(138,432),(890,432),(906,461),(116,461)], fill=(77,81,81))
    draw.polygon([(116,461),(906,461),(906,484),(116,484)], fill=rail)
    draw.line((119,462,903,462), fill=(124,129,126), width=4)
    canvas.save(output / '电子琴插接谱架-01.png')


def contact_sheet(output, keyboard, piano):
    canvas = Image.new('RGB', (1740, 1170), (246, 240, 227))
    for row, (art, crops) in enumerate([
        (keyboard, [(475, 244, 842, 608), (252, 444, 637, 775), (675, 185, 928, 426)]),
        (piano, [(234, 306, 717, 538), (479, 470, 936, 795), (328, 156, 586, 362)]),
    ]):
        scale = art.width / 1200
        full = art.copy()
        full.thumbnail((790, 540), Image.Resampling.LANCZOS)
        top = 24 + row * 575
        canvas.paste(full, (24, top))
        for limits, (left, y, width, height) in zip(crops, [(840, top, 870, 300), (840, top + 310, 490, 240), (1345, top + 310, 360, 240)]):
            crop = art.crop(tuple(round(v * scale) for v in limits))
            crop.thumbnail((width, height), Image.Resampling.LANCZOS)
            canvas.paste(crop, (left + (width-crop.width)//2, y + (height-crop.height)//2))
    canvas.save(output / '电子琴与钢琴练习-接触校样-03.png')

def main():
    parser = argparse.ArgumentParser(description="复算 M10 历史 03 版键床与校样。")
    parser.add_argument("--output", required=True, type=Path, help="本次历史复算的 PNG 输出目录")
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)

    keyboard, keyboard_face, white, black = keybed(36, 96, (244, 237, 222), 10)
    assert (white, black) == (36, 25)
    piano, piano_face, white, black = keybed(21, 108, (246, 235, 216), 11)
    assert (white, black) == (52, 36)
    export_keys(output, '电子琴61键床-01', keyboard, keyboard_face)
    export_keys(output, '钢琴88键床-01', piano, piano_face)
    music_rest(output)
    keyboard_art = composite(
        output, 'keyboard', '教室窗边的电子琴', keyboard, keyboard_face,
        [(554, 253), (833, 568), (707, 598), (481, 269)],
        [(481, 269), (707, 598), (704, 616), (482, 285)],
        [[(470,305),(536,304),(561,335),(553,355),(479,352)],
         [(505,375),(566,363),(607,405),(593,427),(507,424)]],
        [(549,337),(593,409)],
        [[(469,312),(485,305),(537,302),(559,333),(555,354),(507,356),(468,350)],
         [(489,386),(538,373),(569,364),(600,388),(608,419),(569,425),(492,428)]],
        [[(704,600),(830,569),(837,571),(830,586),(705,621),(698,615)]],
    )
    piano_art = composite(
        output, 'piano', '旧版居家钢琴-03', piano, piano_face,
        [(236, 479), (642, 313), (706, 332), (321, 519)],
        [(321, 519), (706, 332), (703, 345), (321, 536)],
        [[(501,419),(514,394),(540,385),(576,393),(620,405),(671,414),(674,443),(613,450),(559,440),(529,440),(504,434)],
         [(598,370),(608,340),(636,340),(673,354),(728,357),(728,384),(681,389),(645,379),(609,381)]],
        [(518,421),(604,367)],
        [[(492,385),(537,376),(587,380),(633,394),(685,402),(704,424),(697,449),(628,463),(553,455),(495,450)],
         [(586,347),(609,332),(645,331),(684,342),(734,348),(745,373),(725,394),(678,397),(633,392),(589,387)]],
        [[(296,513),(317,517),(323,525),(335,529),(334,539),(315,546),(297,547)]],
    )
    contact_sheet(output, keyboard_art, piano_art)

if __name__ == '__main__':
    main()
