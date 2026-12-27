import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, PngImagePlugin

ROOT = Path(__file__).resolve().parent
FONT = Path('C:/Windows/Fonts/segoeui.ttf')
if not FONT.exists():
    FONT = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')


def color_shoes(image):
    scale = image.width / 1100
    mask = Image.new('L', image.size)
    draw = ImageDraw.Draw(mask)
    outlines = [
        [(418, 713), (428, 690), (443, 692), (443, 733), (415, 733)],
        [(454, 730), (454, 691), (477, 688), (489, 666), (504, 665),
         (521, 685), (533, 686), (540, 714), (519, 730)],
        [(503, 733), (534, 708), (552, 708), (567, 724), (578, 723),
         (586, 708), (597, 699), (610, 705), (618, 733)],
    ]
    for outline in outlines:
        draw.polygon([(round(x * scale), round(y * scale)) for x, y in outline], fill=255)
    hsv = np.asarray(image.convert('HSV'), dtype=np.float32)
    hue, saturation, value = np.moveaxis(hsv, -1, 0)
    blue = np.clip((hue - 120) / 16, 0, 1) * np.clip((175 - hue) / 12, 0, 1)
    blue *= np.clip((saturation - 36) / 45, 0, 1)
    alpha = blue * (np.asarray(mask.filter(ImageFilter.GaussianBlur(scale)), dtype=np.float32) / 255)
    target = (75 + value * .70)[..., None] + np.array([9, 8, 5])
    data = np.asarray(image, dtype=np.float32)
    return Image.fromarray(np.rint(data + (target - data) * alpha[..., None]).clip(0, 255).astype('uint8'))


def chalkboard(size):
    scale = size[0] / 1100
    layer = Image.new('RGBA', size)
    d = ImageDraw.Draw(layer)
    chalk = (246, 239, 211, 240)
    yellow = (249, 224, 155, 230)

    def position(x, y):
        return (round(x * scale), round((y - .063 * (x - 535)) * scale))

    def line(points, color, width=2.2):
        d.line([position(x, y) for x, y in points], fill=color,
               width=max(1, round(width * scale)), joint='curve')

    def text(x, y, content, font_size, fill=chalk, anchor='lt'):
        font = ImageFont.truetype(str(FONT), round(font_size * scale))
        d.text(position(x, y), content, font=font, fill=fill, anchor=anchor)

    # 板面左侧是三角形示意，底为 8 m，高为 3 m。小方角标示垂直。
    line([(615, 276), (712, 199.5), (819, 276), (615, 276)], chalk)
    for y in range(203, 266, 12):
        line([(712, y), (712, y + 7)], yellow, 1.7)
    line([(712, 265), (723, 265), (723, 276)], yellow, 1.7)
    text(717, 294, '8 m', 22, anchor='mt')
    text(722, 240, '3 m', 19, fill=yellow)

    # 粉笔指向算式首项 8，下划线从笔尖落点起。
    text(536, 104, '8 × 3 ÷ 2 = 12 m²', 27)
    line([(537, 135), (545, 135), (555, 135)], chalk, 2)
    data = np.array(layer)
    rng = np.random.default_rng(17)
    opacity = rng.integers(173, 256, size=data.shape[:2], dtype=np.uint16)
    data[:, :, 3] = (data[:, :, 3].astype(np.uint16) * opacity) // 255
    return Image.fromarray(data)


def provenance(raw):
    info = PngImagePlugin.PngInfo()
    for key, value in raw.text.items():
        info.add_text(key, value)
    info.add_text('Description', 'AI 生成的绘本原画，经局部修订')
    return info


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    cases = [('s17-listen', '数学课上听讲-01'), ('s17-raise', '举手等老师点名-01'),
             ('s17-board03', '黑板前解三角形面积-02')]
    for raw_name, name in cases:
        with Image.open(ROOT / f'{raw_name}.png') as raw:
            if raw_name == 's17-board03':
                layer = chalkboard(raw.size)
                layer.save(out / '三角形面积·板书层.png')
                picture = Image.alpha_composite(raw.convert('RGBA'), layer).convert('RGB')
            else:
                picture = color_shoes(raw.convert('RGB'))
            picture.save(out / f'{name}.png', pnginfo=provenance(raw), icc_profile=raw.info.get('icc_profile'))
        picture.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
        picture.save(out / f'{name}.webp', quality=88, method=6)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='导出 S17 同一课堂原画及独立板书')
    parser.add_argument('output', type=Path)
    build(parser.parse_args().output)
