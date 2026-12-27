from pathlib import Path
from shutil import copyfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, PngImagePlugin

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[2]
ART = ROOT / '童年生活'
WARDROBE = ROOT / '衣柜'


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
    base.paste(patch, (round(14*scale), round(437*scale)), patch)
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
    image.convert('RGB').save(directory / f'{name}.webp', quality=89, method=6)
    return image.convert('RGB')


def start():
    if not ART.is_dir() or not WARDROBE.is_dir():
        raise FileNotFoundError('工作树需要检出童年生活和衣柜目录')
    export('天蓝格纹睡衣平铺-01', WARDROBE, None, SOURCE / 'flat.png')
    original = Image.open(SOURCE / 'fit.png')
    fit = local_overlay(original, Image.open(SOURCE / 'fit-r2.png'), [
        [(107,446),(105,395),(117,333),(139,277),(168,244),(191,270),(174,355),(156,416),(134,459)],
        [(343,242),(373,269),(397,319),(416,393),(413,451),(391,452),(367,420),(353,380),(346,316)],
    ], 3.3)
    export('天蓝格纹睡衣试穿-02', WARDROBE, fit, original)
    original = Image.open(SOURCE / 'stretch.png')
    stretch = local_overlay(original, Image.open(SOURCE / 'stretch-r2.png'), [
        [(0,658),(175,637),(335,609),(476,591),(613,549),(724,566),(893,610),(1050,648),(1200,645),(1200,709),(1023,711),(1023,800),(0,800)]
    ], 5.2)
    stretch = export('小乐在床上伸懒腰-02', ART, stretch, original)
    original = Image.open(SOURCE / 'brush-r2.png')
    brush = local_overlay(original, Image.open(SOURCE / 'brush-feet.png'), [
        [(293,665),(383,660),(482,664),(511,703),(509,769),(440,784),(296,783)],
    ], 3.2)
    brush = export('小乐在洗面盆前刷牙-03', ART, brush, original)
    face = export('小乐用毛巾擦脸-01', ART, None, SOURCE / 'face.png')
    original = Image.open(SOURCE / 'comb.png')
    comb = export('小乐把头发梳顺-02', ART, add_brush_to_comb(original, face), original)
    zipper = export('小乐拉好校服拉链-01', ART, None, SOURCE / 'zip.png')
    original = Image.open(SOURCE / 'lace.png')
    lace = export('小乐坐在玄关系鞋带-02', ART, remove_lace_badge(original), original)
    sheet = contact_sheet((stretch, brush, face, comb, zipper, lace))
    sheet.save(ART / '小乐的早晨-六幅姿势校样-01.png')
    sheet.save(ART / '小乐的早晨-六幅姿势校样-01.webp', quality=90, method=6)


if __name__ == '__main__':
    start()
