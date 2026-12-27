import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, PngImagePlugin
import numpy as np


ROOT = Path(__file__).resolve().parent
SIZE = (1200, 900)
INK = '#263b35'
MUTED = '#465d55'
FONT_PATH = Path('C:/Windows/Fonts/msyh.ttc')
BOLD_PATH = Path('C:/Windows/Fonts/msyhbd.ttc')
if not FONT_PATH.exists():
    FONT_PATH = Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
    BOLD_PATH = Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')


def label(draw, text, position, size, *, color=INK, bold=False, ipa=False):
    font_file = BOLD_PATH if bold else FONT_PATH
    if ipa and Path('C:/Windows/Fonts/segoeui.ttf').exists():
        font_file = Path('C:/Windows/Fonts/segoeui.ttf')
    index = 2 if 'NotoSans' in font_file.name else 0
    font = ImageFont.truetype(str(font_file), size, index=index)
    draw.text(position, text, fill=color, font=font, anchor='lt')


def leaf(draw, origin, scale=1):
    # 纸面同款的示意叶片。每一条侧脉都接到主脉。
    x, y = origin

    def points(coords):
        return [(x + u * scale, y + v * scale) for u, v in coords]

    draw.polygon(points([(26, 247), (34, 171), (72, 110), (130, 69),
                         (194, 42), (273, 32), (349, 38), (419, 16),
                         (387, 81), (368, 149), (334, 215), (279, 269),
                         (211, 298), (143, 302), (75, 280)]), fill='#3d714a')
    draw.polygon(points([(26, 247), (34, 171), (72, 110), (130, 69),
                         (194, 42), (273, 32), (349, 38), (419, 16),
                         (334, 93), (258, 151), (177, 190), (102, 222)]),
                 fill='#568554')
    draw.line(points([(9, 265), (102, 222), (177, 190), (258, 151),
                      (334, 93), (404, 31)]), fill='#f0e4a1', width=max(2, round(9 * scale)), joint='curve')
    for coords in [[(102, 222), (83, 171), (82, 123)], [(177, 190), (160, 146), (159, 86)],
                   [(258, 151), (246, 106), (258, 53)], [(334, 93), (328, 58)],
                   [(102, 222), (149, 255), (196, 280)], [(177, 190), (239, 216), (278, 242)],
                   [(258, 151), (309, 167), (337, 183)], [(334, 93), (372, 105)]]:
        draw.line(points(coords), fill='#d9df9a', width=max(2, round(5 * scale)), joint='curve')


def screen(kind):
    art = Image.new('RGB', SIZE, '#f4f1e7')
    d = ImageDraw.Draw(art)
    headings = {'video': '科普短片', 'dictionary': '电子词典', 'online': '线上课堂'}
    d.rectangle((0, 0, 1200, 135), fill='#284e4a')
    label(d, headings[kind], (60, 48), 55, color='#ffffff', bold=True)

    if kind == 'video':
        d.rounded_rectangle((60, 172, 1140, 712), radius=26, fill='#dce7c7')
        leaf(d, (540, 252), 1.22)
        label(d, '叶脉', (102, 285), 118, bold=True)
        label(d, '找一找主脉', (110, 457), 62)
        d.rounded_rectangle((62, 750, 1136, 856), radius=28, fill='#e5eae0')
        d.rounded_rectangle((105, 785, 116, 822), radius=3, fill=INK)
        d.rounded_rectangle((126, 785, 137, 822), radius=3, fill=INK)
        d.rounded_rectangle((192, 797, 905, 810), radius=6, fill='#b3c5b4')
        d.rounded_rectangle((192, 797, 438, 810), radius=6, fill='#396e60')
        d.ellipse((426, 790, 451, 817), fill='#396e60')
        label(d, '0:24', (952, 781), 47)
    elif kind == 'dictionary':
        d.rounded_rectangle((60, 166, 1140, 269), radius=26, fill='#ffffff', outline='#a8bdb1', width=4)
        d.ellipse((99, 198, 137, 236), outline='#37675a', width=6)
        d.line((131, 230, 147, 246), fill='#37675a', width=6)
        label(d, '查词  vein', (178, 188), 58)
        d.rounded_rectangle((60, 305, 1140, 842), radius=28, fill='#ffffff')
        label(d, 'vein', (102, 354), 108, bold=True)
        label(d, '/veɪn/', (108, 480), 58, color=MUTED, ipa=True)
        label(d, '名词 · 叶脉', (108, 576), 61, bold=True)
        leaf(d, (715, 380), .79)
        d.line((108, 681, 1094, 681), fill='#cbd7ce', width=4)
        label(d, 'I can see the veins in this leaf.', (107, 735), 49)
    else:
        d.rounded_rectangle((60, 172, 855, 702), radius=25, fill='#dce7c7')
        d.rounded_rectangle((882, 172, 1140, 471), radius=25, fill='#dbe7e6')
        d.ellipse((952, 204, 1074, 330), fill='#354746')
        d.ellipse((965, 225, 1064, 329), fill='#e9b58b')
        d.pieslice((955, 203, 1069, 284), 180, 348, fill='#354746')
        d.ellipse((989, 270, 997, 279), fill=INK)
        d.ellipse((1033, 270, 1041, 279), fill=INK)
        d.arc((1001, 282, 1034, 309), start=15, end=150, fill='#775247', width=4)
        d.pieslice((928, 331, 1096, 434), start=180, end=360, fill='#446c77')
        label(d, '老师', (963, 403), 44)
        label(d, '观察叶脉', (100, 214), 82, bold=True)
        leaf(d, (256, 359), .93)
        d.rounded_rectangle((60, 744, 1140, 848), radius=26, fill='#284e4a')
        label(d, '你能指出哪一条是主脉吗？', (100, 770), 54, color='#ffffff', bold=True)
    return art


def coefficients(source, target):
    equations = []
    values = []
    for (x, y), (u, v) in zip(source, target, strict=True):
        equations.extend(([x, y, 1, 0, 0, 0, -u*x, -u*y],
                          [0, 0, 0, x, y, 1, -v*x, -v*y]))
        values.extend((u, v))
    return np.linalg.solve(equations, values)


def composite(base, texture, corners, foreground=()):
    texture = texture.resize((720, 540), Image.Resampling.LANCZOS)
    width, height = texture.size
    target = [(0, 0), (width-1, 0), (width-1, height-1), (0, height-1)]
    transform = coefficients(corners, target)
    projected = texture.convert('RGBA').transform(base.size, Image.Transform.PERSPECTIVE,
                                                   transform, Image.Resampling.BICUBIC)
    mask = Image.new('L', base.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.polygon(corners, fill=255)
    if foreground:
        draw.polygon(foreground, fill=0)
    mask = mask.filter(ImageFilter.GaussianBlur(.7))
    # 留少量原画屏幕底色，衔接水粉边框。前景笔尖保留原画像素。
    result = Image.composite(Image.blend(base, projected.convert('RGB'), .92), base, mask)
    return result


def recolor_wardrobe(image):
    # 两个底稿机位一致。宽度归一到校样 1100，按衣片位置限定调色范围。
    def shape(points):
        mask = Image.new('L', image.size)
        ratio = image.width / 1100
        ImageDraw.Draw(mask).polygon([(round(x * ratio), round(y * ratio)) for x, y in points], fill=255)
        return np.asarray(mask.filter(ImageFilter.GaussianBlur(image.width / 1200)), dtype=np.float32) / 255

    data = np.asarray(image, dtype=np.float32)
    hsv = np.asarray(image.convert('HSV'), dtype=np.float32)
    hue, saturation, value = np.moveaxis(hsv, -1, 0)
    fabric = np.clip((hue - 23) / 8, 0, 1) * np.clip((87 - hue) / 12, 0, 1)
    fabric *= np.clip((saturation - 18) / 17, 0, 1)
    pants = shape([(545, 641), (647, 627), (690, 639), (699, 648), (709, 657),
                   (728, 667), (744, 678), (758, 692), (772, 707),
                   (789, 721), (810, 734), (546, 734)])
    shirt = shape([(571, 382), (658, 329), (789, 279), (855, 279),
                   (925, 332), (966, 447), (987, 732), (548, 733),
                   (577, 593), (708, 549), (580, 478)])
    emblem = shape([(712, 415), (783, 429), (801, 520), (711, 513)])
    # 衣服保留原画明暗、褶皱和笔触，胸前的橙果与小花沿用原色。
    shirt_tone = np.clip((value - 105) / 150, 0, 1)
    pants_tone = np.clip((value - 63) / 147, 0, 1)
    top_color = np.array([117, 49, 36]) + shirt_tone[..., None] * [130, 105, 83]
    shorts_color = np.array([24, 48, 65]) + pants_tone[..., None] * [63, 91, 98]
    top_alpha = (fabric * shirt * (1 - pants) * (1 - emblem * np.clip((33 - hue) / 6, 0, 1)))[..., None]
    shorts_alpha = (fabric * pants)[..., None]
    result = data + (top_color - data) * top_alpha + (shorts_color - data) * shorts_alpha
    return Image.fromarray(np.rint(result).clip(0, 255).astype('uint8'))


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    masters = {}
    # 顺序是左上、右上、右下、左下。笔尖遮挡按 01 底稿的原始像素坐标描边。
    points01 = [(306, 687), (718, 583), (865, 923), (481, 1073)]
    pen = [(771, 803), (788, 786), (833, 763), (859, 750),
           (869, 763), (844, 779), (795, 802), (773, 807)]
    poses = {
        'video': ('s15-pose01', points01, pen, '观看叶脉科普'),
        'dictionary': ('s15-pose01', points01, pen, '用电子词典查叶脉'),
        'online': ('s15-pose02', [(188, 422), (441, 357), (531, 559), (295, 659)], (), '线上课举手观察叶脉'),
    }
    for kind, (pose, corners, foreground, title) in poses.items():
        if pose not in masters:
            with Image.open(ROOT / f'{pose}.png') as raw:
                base = recolor_wardrobe(raw.convert('RGB'))
                info = PngImagePlugin.PngInfo()
                for key, value in raw.text.items():
                    info.add_text(key, value)
                profile = raw.info.get('icc_profile')
            info.add_text('Description', 'AI 生成姿势原画，已对照参考校正服装颜色')
            base.save(output / f'{pose}-可换屏.png', pnginfo=info, icc_profile=profile)
            masters[pose] = base, info, profile
        base, info, profile = masters[pose]
        texture = screen(kind)
        texture.save(output / f'{title}·屏幕.png')
        picture = composite(base, texture, corners, foreground)
        picture.save(output / f'{title}-01.png', pnginfo=info, icc_profile=profile)
        picture.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
        picture.save(output / f'{title}-01.webp', quality=88, method=6)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='复算 S15 平板原画和屏幕贴图')
    parser.add_argument('output', type=Path, help='另存复算结果的目录')
    build(parser.parse_args().output)
