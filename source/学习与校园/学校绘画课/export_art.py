from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

source = Path(__file__).resolve().parent
portfolio = source.parents[2] / "学习与校园"
draw = Image.open(portfolio / "窗边的盆栽-彩铅写生-01.png").convert("RGB")
review = Image.open(source / "school-art-view-01.png").convert("RGB")

# 同组写生稿的胸口蓝布随衣褶平移套准，蒙版避开领巾和白袖。
left, top, right, bottom = 852, 851, 975, 964
patch = draw.crop((left, top + 17, right, bottom + 17))
mask = Image.new("L", patch.size)
ImageDraw.Draw(mask).polygon(
    [(17, 48), (26, 33), (27, 15), (70, 12), (90, 28), (106, 25), (113, 38), (108, 65), (85, 94), (42, 102), (14, 86), (10, 62)],
    fill=255,
)
mask = mask.filter(ImageFilter.GaussianBlur(3))
review.paste(patch, (left, top), mask)
review.save(portfolio / "窗边的盆栽-停笔看画-02.png", icc_profile=review.info.get("icc_profile"))

names = ("窗边的盆栽-彩铅写生-01", "窗边的盆栽-停笔看画-02")
for frame, name in zip((draw, review), names):
    preview = frame.copy()
    preview.thumbnail((1440, 1080), Image.Resampling.LANCZOS)
    preview.save(portfolio / f"{name}.webp", quality=88, method=6)

# 姿势校样按原像素叠放两个桌面区域，保留用笔、扶纸和画具摆放。
region = (2, 1000, 1794, 1776)
first, second = (frame.crop(region) for frame in (draw, review))
board = Image.new("RGB", (first.width, first.height + second.height + 16), "#f4eddf")
board.paste(first, (0, 0))
board.paste(second, (0, first.height + 16))
board.save(portfolio / "窗边的盆栽-姿势与画具校样-01.webp", lossless=True, method=6)
