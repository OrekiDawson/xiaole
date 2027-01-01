from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, PngImagePlugin

SOURCE = Path(__file__).resolve().parent
def local_overlay(original, revision, patches, feather=2):
    base = original.convert('RGB')
    target = revision.convert('RGB').resize(base.size, Image.Resampling.LANCZOS)
    ratio = base.height / 800
    mask = Image.new('L', base.size)
    draw = ImageDraw.Draw(mask)
    for patch in patches:
        draw.polygon([(x * ratio, y * ratio) for x, y in patch], fill=255)
    return Image.composite(target, base, mask.filter(ImageFilter.GaussianBlur(feather * ratio)))


def remove_lace_badge(original):
    base = original.convert('RGB')
    ratio = base.width / 1200
    box = tuple(round(v * ratio) for v in (743, 183, 821, 230))
    x0, y0, x1, y1 = box
    patch = base.crop(box)
    width, height = patch.size
    pts = [(748,215),(753,207),(756,204),(757,194),(768,190),(784,196),
           (788,205),(792,207),(797,202),(812,204),(817,207),(816,214),
           (809,220),(806,226),(798,224),(789,221),(779,219),(767,219),
           (757,222),(750,225),(747,221)]
    mask = Image.new('L', patch.size)
    ImageDraw.Draw(mask).polygon([(x*ratio-x0, y*ratio-y0) for x, y in pts], fill=255)
    y, x = np.mgrid[:height, :width]
    knee_y = np.interp((x+x0)/ratio, [743,754,767,779,792,805,821], [227,222,219,219,221,225,233])
    colors = np.array(patch, dtype=np.float64)
    red, green, blue = colors.transpose(2, 0, 1)
    near = np.array(mask.filter(ImageFilter.MaxFilter(13))) > 0
    cloth = (blue > 100) & (red > 42) & (red < 132) & (green-red > 12) & (blue-green > 7)
    clean = near & cloth & (np.array(mask) == 0) & ((y+y0)/ratio < knee_y-2)
    xx, yy = x / width - .5, y / height - .5
    features = np.stack([np.ones_like(xx), xx, yy, xx*yy, xx**2, yy**2], axis=-1)
    fit = np.linalg.lstsq(features[clean], colors[clean], rcond=None)[0]
    texture_box = tuple(round(v * ratio) for v in (773, 171, 792, 190))
    texture = base.crop(texture_box).resize(patch.size, Image.Resampling.BICUBIC)
    texture_detail = np.array(texture, dtype=float) - np.array(texture.filter(ImageFilter.GaussianBlur(3.5)), dtype=float)
    replacement = np.clip(features @ fit + texture_detail, 0, 255).astype('uint8')
    base.paste(Image.fromarray(replacement), (x0, y0), mask.filter(ImageFilter.GaussianBlur(1.25 * ratio)))
    return base


def turn_toothbrush_head(original):
    base = original.convert('RGB')
    scale = base.width / 1200
    box = tuple(round(v * scale) for v in (500, 197, 550, 228))
    x0, y0, x1, y1 = box
    crop = base.crop(box)

    def outline(points):
        mask = Image.new('L', crop.size)
        ImageDraw.Draw(mask).polygon([(x * scale - x0, y * scale - y0) for x, y in points], fill=255)
        return mask.filter(ImageFilter.GaussianBlur(.33 * scale))

    head = outline([
        (512.3,208.2),(515,207.6),(519,206),(524,204.7),(526,206.6),
        (527.7,209.4),(529,214.4),(530.3,217.6),(529.6,219.4),(526.6,221.4),
        (523.8,222.6),(521.8,224),(519.7,225),(517.5,224.4),(515.9,222),
        (514.1,217.4),(512.3,213),(511.9,210.5),
    ])
    cleanup = outline([
        (515,207.8),(523,204.6),(526.6,204.5),(529.4,209.3),(532,217.8),
        (530.6,220.9),(525.2,224),(520,225.9),(516.4,224.6),(513.7,218.9),
        (513.3,214),
    ])
    # 取同一行的瓷砖底色填去原来露在嘴外的刷毛。
    pixels = np.array(crop, dtype=np.int16)
    red, green, blue = pixels.transpose(2, 0, 1)
    mouth_color = np.clip((red - green - 17) / 24, 0, 1)
    head = Image.fromarray(np.rint(np.asarray(head) * (1 - mouth_color)).astype('uint8'))
    y, x = np.mgrid[:crop.height, :crop.width]
    sample_x = np.minimum(x + round(17 * scale), crop.width - 1)
    fill = Image.fromarray(np.array(crop)[y, sample_x])
    touched = Image.composite(fill, crop, cleanup)

    # 从原笔触翻转刷头，轴线顺着手柄，露出的刷毛朝向牙面。
    axis = 2 * (518.65 - .25 * 211) * scale + .5 * y0 - 2 * x0
    transform = (-1, .5, axis, 0, 1, 0)
    backing = crop.transform(crop.size, Image.Transform.AFFINE, transform, Image.Resampling.BICUBIC)
    facing_teeth = head.transform(crop.size, Image.Transform.AFFINE, transform, Image.Resampling.BICUBIC)
    touched.paste(backing, (0, 0), facing_teeth)
    base.paste(touched, (x0, y0))
    return base


def add_brush_to_comb(comb, face):
    base = comb.convert('RGB')
    scale = base.width / 1200
    patch = face.convert('RGB').crop(tuple(round(v*scale) for v in (1021, 461, 1074, 541)))
    pixels = np.array(patch, dtype=np.int16)
    red, green, blue = pixels.transpose(2, 0, 1)
    teal = (green-red > 29) & (blue-red > 24)
    alpha = Image.fromarray(teal.astype('uint8') * 255)
    head = Image.new('L', patch.size)
    ImageDraw.Draw(head).polygon([(x*scale, y*scale) for x, y in [
        (25,2),(37,1),(45,9),(35,33),(25,36),(17,29),(22,19),
    ]], fill=255)
    alpha = Image.fromarray(np.maximum(np.array(alpha), np.array(head)))
    patch.putalpha(alpha.filter(ImageFilter.GaussianBlur(.52 * scale)))
    patch = patch.resize((round(patch.width*.70), round(patch.height*.75)), Image.Resampling.LANCZOS)
    x0, y0 = round(14 * scale), round(437 * scale)
    y, x = np.mgrid[:round(71 * scale), :patch.width]
    bottom = patch.height - 2
    extra = np.maximum(y - bottom, 0)
    # 沿杯中刷柄的原斜率延长末段，在前侧杯沿的内边缘截住。
    sampled_x = np.minimum(x + .36 * extra, patch.width - 1)
    left = np.floor(sampled_x).astype(int)
    right = np.minimum(left + 1, patch.width - 1)
    blend = (sampled_x - left)[:, :, None]
    sampled_y = np.minimum(y, bottom)
    pixels = np.array(patch)
    extended = np.rint(pixels[sampled_y, left] * (1 - blend) + pixels[sampled_y, right] * blend).astype('uint8')
    rim_y = np.interp((x + x0) / scale, [10, 16, 24, 31], [502, 504.8, 506, 506.3]) * scale
    coverage = np.clip(rim_y - (y + y0) + .35, 0, 1)
    extended[:, :, 3] = np.rint(extended[:, :, 3] * coverage).astype('uint8')
    patch = Image.fromarray(extended)
    base.paste(patch, (x0, y0), patch)
    return base


def contact_sheet(images):
    canvas = Image.new('RGB', (1980, 980), (246, 239, 225))
    for i, art in enumerate(images):
        view = art.copy()
        view.thumbnail((626, 445), Image.Resampling.LANCZOS)
        x = 28 + i % 3 * 651 + (626-view.width)//2
        y = 28 + i // 3 * 478 + (445-view.height)//2
        canvas.paste(view, (x, y))
    return canvas

def export(name, directory, image, original=None):
    png = directory / f'{name}.png'
    if image is None:
        copyfile(original, png)
        image = Image.open(png)
    else:
        meta = PngImagePlugin.PngInfo()
        for key, value in original.text.items():
            meta.add_text(key, value)
        image.save(png, pnginfo=meta)
    return image.convert('RGB')


def start(output):
    art = output / '小乐的日常生活'
    wardrobe = output / '天蓝格纹睡衣'
    art.mkdir(parents=True, exist_ok=True)
    wardrobe.mkdir(parents=True, exist_ok=True)
    export('天蓝格纹睡衣平铺-01', wardrobe, None, SOURCE / 'flat.png')
    original = Image.open(SOURCE / 'fit.png')
    fit = local_overlay(original, Image.open(SOURCE / 'fit-r2.png'), [
        [(88,445),(92,385),(113,331),(139,277),(168,244),(191,270),(194,347),(188,391),(169,430),(137,460)],
        [(341,242),(373,269),(397,319),(423,391),(430,447),(387,466),(353,439),(327,398),(321,360),(342,307)],
    ], 3.3)
    export('天蓝格纹睡衣试穿-03', wardrobe, fit, original)
    original = Image.open(SOURCE / 'stretch.png')
    stretch = local_overlay(original, Image.open(SOURCE / 'stretch-r2.png'), [
        [(0,658),(175,637),(335,609),(476,591),(613,549),(724,566),(893,610),(1050,648),(1200,645),(1200,709),(1023,711),(1023,800),(0,800)]
    ], 5.2)
    stretch = export('被窝里伸个懒腰', art, stretch, original)
    original = Image.open(SOURCE / 'brush-r2.png')
    brush = local_overlay(original, Image.open(SOURCE / 'brush-feet.png'), [
        [(293,665),(383,660),(482,664),(511,703),(509,769),(440,784),(296,783)],
    ], 3.2)
    brush = export('早起先刷牙', art, turn_toothbrush_head(brush), original)
    face = export('小毛巾擦擦脸', art, None, SOURCE / 'face.png')
    original = Image.open(SOURCE / 'comb.png')
    comb = export('把翘起来的头发梳顺', art, add_brush_to_comb(original, face), original)
    zipper = export('拉好拉链，准备出门', art, None, SOURCE / 'zip.png')
    original = Image.open(SOURCE / 'lace.png')
    lace = export('出门前系好鞋带', art, remove_lace_badge(original), original)
    sheet = contact_sheet((stretch, brush, face, comb, zipper, lace))
    sheet.save(output / '小乐的早晨-六幅姿势校样-02.png')


if __name__ == '__main__':
    parser = ArgumentParser(description='在指定位置重导早期晨起画稿，仅输出 PNG。')
    parser.add_argument('--output', type=Path, required=True, help='仓库之外的历史画稿输出目录')
    output = parser.parse_args().output.resolve()
    if output.is_relative_to(SOURCE.parents[2]):
        parser.error('输出目录须位于仓库之外，避免覆盖现行画稿')
    start(output)
