from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
ASSETS = Path(__file__).resolve().parent
OUTPUT = ROOT / 'tmp/globe-blue'


OUTPUT.mkdir(parents=True, exist_ok=True)


def repaint(image, center, radii, light, shadow, bright, seed, mask=None, day_night=False):
    y, x = np.indices((image.height, image.width), dtype=float)
    x = (x - center[0]) / radii[0]
    y = (center[1] - y) / radii[1]
    q = np.hypot(x, y)
    z = np.sqrt(np.maximum(0, 1 - q*q))
    lit = x*light[0] + y*light[1] + z*light[2]
    if day_night:
        t = np.clip((lit + 0.055) / 0.18, 0, 1)
        t = t*t*(3-2*t)
        shade = t * (0.50 + 0.50 * np.maximum(0, lit))
    else:
        shade = np.clip(0.18 + 0.82*lit, 0, 1)
    rgb = np.asarray(shadow) + shade[...,None] * (np.asarray(bright)-np.asarray(shadow))
    rng = np.random.default_rng(seed)
    coarse = Image.fromarray(rng.integers(20, 230, size=(36, 35), dtype=np.uint8))
    grain = (np.asarray(coarse.resize(image.size, Image.Resampling.BICUBIC),dtype=float) - 125) * 0.026
    rgb += (grain + rng.normal(0, 1, q.shape))[...,None]
    opacity = np.clip((1-q)*min(radii)+0.6,0,1)
    if mask is not None:
        opacity *= np.asarray(mask,dtype=float)/255
    layer = Image.fromarray(np.uint8(np.dstack((np.clip(rgb,0,255),opacity*255))))
    result = image.copy()
    result.paste(layer.convert('RGB'), (0,0),layer.getchannel('A'))
    if image.mode == 'RGBA':
        result.putalpha(image.getchannel('A'))
    return result


old = Image.open(ASSETS/'地球仪的两面-01.png').convert('RGB')
box = (1230, 590, 1750, 1145)
patch = old.crop(box)
mask = Image.new('L', patch.size, 255)
ImageDraw.Draw(mask).polygon([(0,283),(39,274),(71,264),(95,260),(111,259),(119,262),(124,268),(125,276),(122,285),(117,292),(105,298),(76,310),(52,322),(24,338),(0,347)],fill=0)
old_rgb = np.asarray(patch, dtype=float)
red = old_rgb[...,0]
green = old_rgb[...,1]
skin = np.clip((red - green - 13) / 22, 0, 1)
paint = np.asarray(mask,dtype=float)/255
mask = Image.fromarray(np.uint8(255 * (1 - (1 - paint) * skin)))
blue = repaint(patch, (273.75, 284), (219.3, 225.2), (0.84, 0.04, 0.54), (40,83,115), (116,173,208), 91, mask, True)
new = old.copy()
new.paste(blue,box[:2])
new.save(OUTPUT/'地球仪上，一边亮一边暗.png')
new.resize((1184,888),Image.Resampling.LANCZOS).save(OUTPUT/'地球仪上，一边亮一边暗.webp',quality=90,method=6)
new.crop((1080,605,1935,1355)).save(OUTPUT/'地球仪指示姿势-02.webp',quality=93,method=6)
new.crop((1230,590,1750,1145)).save(OUTPUT/'球面局部.png')
prop = Image.open(ASSETS/'桌面地球仪-01.png').convert('RGBA')
repaint(prop, (398,383), (278.4,278.4), (-0.4,0.38,0.80), (48,95,124), (114,171,204), 108).save(OUTPUT/'桌面地球仪-02.png')