from pathlib import Path
from struct import pack
from sys import argv
from PIL import ImageChops, Image, ImageDraw, ImageFilter, PngImagePlugin

stage = Path(__file__).parent
with Image.open(stage / 's18-recess-01.png') as im:
    base = im.convert('RGB')
    metadata = PngImagePlugin.PngInfo()
    if chromaticity := im.info.get('chromaticity'):
        metadata.add(b'cHRM', pack('>8I', *(round(value * 100000) for value in chromaticity)))
    for key, value in im.text.items():
        metadata.add_text(key, value)
with Image.open(stage / 's18-recess-02.png') as im:
    edit = im.convert('RGB').resize(base.size, Image.Resampling.LANCZOS)

def px(value):
    return round(value * base.width / 1110)

def region(x0, y0, x1, y1):
    return tuple(px(value) for value in (x0, y0, x1, y1))

def apply_patch(target, box, *, feather, inset):
    patch = edit.crop(box)
    inset = px(inset)
    mask = Image.new('L', patch.size)
    ImageDraw.Draw(mask).rectangle((inset, inset, patch.width - inset - 1, patch.height - inset - 1), fill=255)
    target.paste(patch, box[:2], mask.filter(ImageFilter.GaussianBlur(px(feather))))

# 从精修回图取素色胸口布料和补绘的树冠。
apply_patch(base, region(382, 395, 425, 437), feather=2, inset=5)
apply_patch(base, region(668, 45, 938, 191), feather=8, inset=13)

# 从蓝天中提取白云，移到手势所指的天空间隙。
cloud = edit.crop(region(356, 59, 497, 135))
red = cloud.getchannel('R')
alpha = red.point(lambda v: max(0, min(255, (v - 164) * 7)))
edge = Image.new('L', cloud.size)
ImageDraw.Draw(edge).ellipse((px(2),px(1),cloud.width-px(2),cloud.height-px(2)),fill=255)
cloud.putalpha(ImageChops.multiply(alpha, edge.filter(ImageFilter.GaussianBlur(px(2)))))
cloud = cloud.resize((px(92),px(50)), Image.Resampling.LANCZOS)
base.paste(cloud, (px(670),px(186)), cloud)
base.save(Path(argv[1]), pnginfo=metadata)
