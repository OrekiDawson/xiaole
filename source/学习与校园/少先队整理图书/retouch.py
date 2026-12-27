from pathlib import Path
from struct import pack
from sys import argv

from PIL import Image, ImageDraw, ImageFilter, PngImagePlugin

source = Path(__file__).parent
with Image.open(source / 's20-books-01.png') as original:
    canvas = original.convert('RGB')
    metadata = PngImagePlugin.PngInfo()
    if chromaticity := original.info.get('chromaticity'):
        metadata.add(b'cHRM', pack('>8I', *(round(value * 100000) for value in chromaticity)))
    for key, value in original.text.items():
        metadata.add_text(key, value)

with Image.open(source / 's20-books-02.png') as refined:
    detail = refined.convert('RGB').resize(canvas.size, Image.Resampling.LANCZOS)

# 按半尺寸坐标定位托书手和袖口下方的领巾残片。
for x0, y0, x1, y1 in ((559, 481, 714, 618), (449, 548, 532, 641)):
    bounds = (2*x0, 2*y0, 2*x1, 2*y1)
    patch = detail.crop(bounds)
    mask = Image.new('L', patch.size)
    ImageDraw.Draw(mask).rounded_rectangle((12, 12, patch.width-13, patch.height-13), radius=20, fill=255)
    canvas.paste(patch, bounds[:2], mask.filter(ImageFilter.GaussianBlur(6)))

canvas.save(Path(argv[1]), pnginfo=metadata)
