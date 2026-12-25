"""Apply the three local Seedream edits to the unchanged character reference."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageChops


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('--folder', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    folder = args.folder
    layout = json.loads((folder / 'xiaole-mark-placement.json').read_text(encoding='utf-8'))
    verify_digest(args.baseline, layout['baseline_sha256'])
    baseline = Image.open(args.baseline).convert('RGB')
    raw_file = folder / 'xiaole-mark-fabric-01.png'
    receipt = json.loads(raw_file.with_suffix('.json').read_text(encoding='utf-8-sig'))
    verify_digest(raw_file, receipt['output']['sha256'])
    raw = Image.open(raw_file).convert('RGB')
    assert raw.size == tuple(layout['raw_size'])
    crop_box = tuple(layout['baseline_crop_xyxy'])
    cropped_base = baseline.crop(crop_box)
    mask = Image.open(folder / 'xiaole-mark-mask.png').convert('L')
    assert mask.size == cropped_base.size
    protected = Image.new('L', baseline.size)
    protected.paste(mask.point(lambda v: 255 if v else 0), crop_box[:2])
    for key, region in layout['source_panels_xyxy'].items():
        panel = raw.crop(tuple(region)).resize(mask.size, Image.Resampling.LANCZOS)
        result = baseline.copy()
        result.paste(panel, crop_box[:2], mask)
        outside = ImageChops.darker(ImageChops.difference(result,baseline), ImageChops.invert(protected).convert('RGB'))
        assert outside.getbbox() is None, key
        result.save(folder / f'xiaole-mark-{key}-chest.png')
        result.crop(crop_box).save(folder / f'xiaole-mark-{key}-detail.png')
        print(key, 'protected pixels unchanged')


def verify_digest(path, expected):
    actual = sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f'SHA-256 mismatch: {path.name}')


if __name__ == '__main__':
    main()
