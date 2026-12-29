"""绘制纸飞机循环的新屏幕，或把替换贴图放入同一台显示器。"""

import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, PngImagePlugin


SCREEN_SIZE = (1280, 960)
# 空屏底图原始像素，按左上、右上、右下、左下排列。
SCREEN_CORNERS = ((816, 204), (1241, 232), (1258, 587), (846, 646))
INK = '#263c3a'


def draw_interface(repeats, font_path, font_index):
    screen = Image.new('RGB', SCREEN_SIZE, '#edf2e8')
    draw = ImageDraw.Draw(screen)

    def text(position, value, size, fill=INK, anchor='lm'):
        font = ImageFont.truetype(font_path, size, index=font_index)
        draw.text(position, value, font=font, fill=fill, anchor=anchor)

    draw.rounded_rectangle((34, 38, 1246, 146), radius=27, fill='#dbe8d9')
    text((69, 92), '纸飞机路线', 66)
    draw.rounded_rectangle((1028, 57, 1218, 129), radius=20, fill='#226659')
    draw.polygon(((1052, 79), (1052, 106), (1078, 92)), fill='#fffdf2')
    text((1090, 94), '运行', 46, '#fffdf2')

    draw.rounded_rectangle((34, 178, 522, 906), radius=30, fill='#f9f9ef')
    draw.rounded_rectangle((560, 178, 1246, 906), radius=30, fill='#f9f9ef')
    text((64, 232), '指令', 48)
    text((589, 232), '运行结果', 48)

    draw.rounded_rectangle((64, 291, 491, 391), radius=24, fill='#528264')
    text((100, 340), '开始', 54, '#fffdf3')
    draw.rounded_rectangle((64, 405, 491, 754), radius=24, fill='#e6b759')
    text((100, 474), '重复', 56)
    draw.rounded_rectangle((255, 438, 340, 506), radius=18, fill='#fff4d3')
    text((297, 473), str(repeats), 55, anchor='mm')
    text((359, 474), '次', 56)
    draw.rounded_rectangle((105, 548, 472, 682), radius=23, fill='#327784')
    text((289, 613), '向右 1 格', 53, '#fffdf3', anchor='mm')
    text((100, 717), '循环结束', 40)

    x0, y0, cell = 603, 320, 120
    columns, rows = 5, 3
    draw.rounded_rectangle((x0, y0, x0 + columns*cell, y0 + rows*cell), radius=16, fill='#edf3eb', outline='#97aca2', width=4)
    for col in range(1, columns):
        x = x0 + col*cell
        draw.line((x, y0, x, y0 + rows*cell), fill='#a9beb0', width=3)
    for row in range(1, rows):
        y = y0 + row*cell
        draw.line((x0, y, x0 + columns*cell, y), fill='#a9beb0', width=3)

    start_x, route_y = x0 + cell//2, y0 + cell + cell//2
    end_x = start_x + repeats*cell
    draw.line((start_x, route_y, end_x, route_y), fill='#4d8e84', width=9)
    for step in range(repeats + 1):
        x = start_x + step*cell
        draw.ellipse((x-11, route_y-11, x+11, route_y+11), fill='#2f7065')
    draw.polygon(((end_x+47, route_y), (end_x-35, route_y-38), (end_x-22, route_y), (end_x-35, route_y+38)), fill='#d96f46', outline='#9d4b36', width=4)
    draw.line((end_x-22, route_y, end_x+40, route_y), fill='#f4bd87', width=4)
    text((start_x, 727), '起点', 40, anchor='mm')
    text((end_x, 727), '终点', 40, anchor='mm')
    text((902, 830), f'向右飞了 {repeats} 格', 56, anchor='mm')
    return screen


def perspective_coefficients(corners, target_corners):
    equations = []
    for (x, y), (u, v) in zip(corners, target_corners, strict=True):
        equations.append([x, y, 1, 0, 0, 0, -u*x, -u*y, u])
        equations.append([0, 0, 0, x, y, 1, -v*x, -v*y, v])
    for index in range(8):
        pivot = max(range(index, 8), key=lambda row: abs(equations[row][index]))
        equations[index], equations[pivot] = equations[pivot], equations[index]
        row = equations[index]
        divisor = row[index]
        equations[index] = [value/divisor for value in row]
        for row_index, other in enumerate(equations):
            if row_index != index:
                factor = other[index]
                equations[row_index] = [value - factor*reference for value, reference in zip(other, equations[index], strict=True)]
    return tuple(row[-1] for row in equations)


def place_screen(base, screen):
    width, height = screen.size
    xs, ys = zip(*SCREEN_CORNERS, strict=True)
    left, top = min(xs) - 4, min(ys) - 4
    area_size = (max(xs) - left + 5, max(ys) - top + 5)
    scale = 3
    raster_size = (area_size[0]*scale, area_size[1]*scale)
    points = [((x-left)*scale, (y-top)*scale) for x, y in SCREEN_CORNERS]
    coefficients = perspective_coefficients(points, ((0, 0), (width, 0), (width, height), (0, height)))
    raster = screen.transform(raster_size, Image.Transform.PERSPECTIVE, coefficients, Image.Resampling.BICUBIC, fillcolor='#edf2e8')
    shape = Image.new('L', raster_size)
    ImageDraw.Draw(shape).polygon(points, fill=255)
    raster.putalpha(shape)
    layer = Image.new('RGBA', base.size)
    layer.paste(raster.resize(area_size, Image.Resampling.LANCZOS), (left, top))
    mask = layer.getchannel('A')
    composite = Image.composite(layer.convert('RGB'), base, mask)
    outside = mask.point(lambda alpha: 0 if alpha else 255).convert('RGB')
    assert not ImageChops.multiply(ImageChops.difference(composite, base), outside).getbbox()
    return composite, layer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True, help='2816×1584 的现有空屏底图。')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--repeats', type=int, choices=(2, 3), default=3)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument('--font', help='支持中文的字体文件。')
    options.add_argument('--screen', type=Path, help='现成的屏幕内容贴图。')
    parser.add_argument('--font-index', type=int, default=0)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    metadata = PngImagePlugin.PngInfo()
    with Image.open(args.base) as original:
        base = original.copy()
        for name, value in original.text.items():
            metadata.add_text(name, value)
    if base.size != (2816, 1584) or base.mode != 'RGB':
        parser.error('底图须为原始 2816×1584 RGB 图。')
    if args.screen:
        with Image.open(args.screen) as content:
            screen = content.convert('RGB')
    else:
        screen = draw_interface(args.repeats, args.font, args.font_index)
        screen.save(args.output / f'纸飞机路线屏幕-重复{args.repeats}次.png')
    composite, layer = place_screen(base, screen)
    composite.save(args.output / '纸飞机再飞一格-01.png', pnginfo=metadata)
    composite.resize((1920, 1080), Image.Resampling.LANCZOS).save(args.output / '纸飞机再飞一格-01.webp', quality=91)
    layer.save(args.output / '纸飞机路线屏幕投影层.png')


if __name__ == '__main__':
    main()
