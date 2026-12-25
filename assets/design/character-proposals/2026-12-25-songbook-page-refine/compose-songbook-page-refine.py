#!/usr/bin/env python3
"""Compose the KimiArena songbook-page edit back into the full illustration.
Only pixels inside the open-book page area that actually changed are taken from the edit.
The character, hands, sleeves, badge, background and the rest of the full image stay original.
"""
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import hashlib, json, shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FULL = ROOT / 'assets/design/character-proposals/2026-12-25-seedream55-songbook-candidate-01.png'
RAW = ROOT / 'tmp/seedream/xiaojingtong-songbook-page-refine-01.png'
RAW_JSON = ROOT / 'tmp/seedream/xiaojingtong-songbook-page-refine-01.json'
CROP_BOX = (240, 880, 880, 1320)  # 640x440

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()

full = Image.open(FULL).convert('RGB')
crop = full.crop(CROP_BOX)
raw = Image.open(RAW).convert('RGB')
edit = raw.resize(crop.size, Image.LANCZOS)
edit.save(HERE / 'xiaojingtong-songbook-page-refine-01-aligned-crop.png')

page = Image.new('L', crop.size, 0)
ImageDraw.Draw(page).polygon([
    (30, 90), (250, 150), (490, 125), (545, 195),
    (510, 245), (300, 270), (270, 265), (170, 235), (35, 115)], fill=255)

skin = Image.new('L', crop.size, 0)
sp = skin.load(); cp = crop.load()
for y in range(crop.height):
    for x in range(crop.width):
        r, g, b = cp[x, y]
        if r > 150 and r > g + 25 and r > b + 30:
            sp[x, y] = 255

diff = ImageChops.difference(crop, edit).convert('L')
changed = diff.point(lambda p: 255 if p > 18 else 0)
mask = ImageChops.multiply(page, changed)
mask = ImageChops.multiply(mask, ImageChops.invert(skin))
mask = mask.filter(ImageFilter.GaussianBlur(1.2))
mask.save(HERE / 'songbook-page-edit-mask.png')

out = full.copy()
out.paste(edit, CROP_BOX[:2], mask)
OUT = HERE / 'xiaojingtong-songbook-page-refine-01-full.png'
out.save(OUT, optimize=True)

review = HERE / 'review'
review.mkdir(exist_ok=True)
out.save(review / 'xiaojingtong-songbook-page-refine-01-full.png', optimize=True)
out.crop((240, 880, 880, 1320)).save(review / 'xiaojingtong-songbook-page-refine-01-book-closeup.png')
out.crop((480, 140, 1000, 700)).save(review / 'xiaojingtong-songbook-page-refine-01-face.png')
out.resize((60, 90), Image.LANCZOS).save(review / 'xiaojingtong-songbook-page-refine-01-90dp-1x.png')
sheet = Image.new('RGB', (1280 * 2 + 20, 880), 'white')
sheet.paste(crop.resize((1280, 880), Image.LANCZOS), (0, 0))
sheet.paste(out.crop(CROP_BOX).resize((1280, 880), Image.LANCZOS), (1300, 0))
sheet.save(review / 'xiaojingtong-songbook-page-refine-01-before-after-book.png')
prev = crop.copy()
red = Image.new('RGB', crop.size, (255, 0, 0))
prev = Image.composite(red, prev, mask.point(lambda p: 255 if p > 64 else 0))
prev.save(review / 'xiaojingtong-songbook-page-refine-01-mask-preview.png')

# Copy the raw edit and its actual generation record into the task directory.
shutil.copy2(RAW, HERE / 'xiaojingtong-songbook-page-refine-01.png')
shutil.copy2(RAW_JSON, HERE / 'xiaojingtong-songbook-page-refine-01.json')

changed_full = ImageChops.difference(full, out).getbbox()
audit = {
    'source_full': FULL.name,
    'source_full_sha256': sha(FULL),
    'raw_edit': RAW.name,
    'raw_edit_sha256': sha(RAW),
    'raw_json_sha256': sha(RAW_JSON),
    'composite_full': OUT.name,
    'composite_full_sha256': sha(OUT),
    'composite_full_bytes': OUT.stat().st_size,
    'crop_box': CROP_BOX,
    'changed_bbox_in_full': changed_full,
    'mask_bbox_in_crop': mask.getbbox(),
    'note': 'Only changed pixels inside the open-book page polygon, excluding original skin/hands, were pasted. Character, hands, sleeves, badge, background and the rest of the full image are unchanged.',
}
(HERE / 'composition-audit.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(audit, ensure_ascii=False, indent=2))
