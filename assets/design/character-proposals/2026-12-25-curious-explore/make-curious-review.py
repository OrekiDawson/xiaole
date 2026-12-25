#!/usr/bin/env python3
"""Copy the curious-pose Seedream output into the task folder and make review crops.
Review only: full PNG stays the original generated file; crops are not edits.
"""
from pathlib import Path
from PIL import Image
import hashlib, json, shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RAW = ROOT / 'tmp/seedream/xiaojingtong-curious-explore-01.png'
RAW_JSON = ROOT / 'tmp/seedream/xiaojingtong-curious-explore-01.json'

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()

shutil.copy2(RAW, HERE / RAW.name)
shutil.copy2(RAW_JSON, HERE / RAW_JSON.name)
im = Image.open(RAW).convert('RGB')
review = HERE / 'review'
review.mkdir(exist_ok=True)
face_box = (620, 200, 1280, 900)
hand_box = (330, 980, 850, 1420)
block_box = (1020, 2140, 1380, 2440)
im.crop(face_box).save(review / 'xiaojingtong-curious-explore-01-face.png')
im.crop(hand_box).save(review / 'xiaojingtong-curious-explore-01-hand.png')
im.crop(block_box).save(review / 'xiaojingtong-curious-explore-01-block.png')
hand = im.crop(hand_box).resize((520, 440), Image.LANCZOS)
block = im.crop(block_box).resize((520, 440), Image.LANCZOS)
sheet = Image.new('RGB', (520 * 2 + 20, 440), 'white')
sheet.paste(hand, (0, 0))
sheet.paste(block, (540, 0))
sheet.save(review / 'xiaojingtong-curious-explore-01-hand-block-sheet.png')
im.resize((60, 90), Image.LANCZOS).save(review / 'xiaojingtong-curious-explore-01-90dp-1x.png')

record = json.loads(RAW_JSON.read_text(encoding='utf-8'))
audit = {
    'raw_image': RAW.name,
    'raw_image_sha256': sha(RAW),
    'raw_image_bytes': RAW.stat().st_size,
    'raw_image_size': [im.width, im.height],
    'raw_json_sha256': sha(RAW_JSON),
    'model': record.get('request', {}).get('model'),
    'scope': record.get('scope'),
    'size_requested': record.get('request', {}).get('size'),
    'references': record.get('references'),
    'review_crops': {
        'face': face_box,
        'hand': hand_box,
        'block': block_box,
        'hand_block_sheet': 'side-by-side hand and block crops, no edits',
        '90dp_1x': [60, 90],
    },
}
(HERE / 'review-audit.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(audit, ensure_ascii=False, indent=2))
