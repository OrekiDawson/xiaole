# -*- coding: utf-8 -*-
"""独立回放校验：只读 dist/xiaojingtong.zip 里的 pack.json 与 PNG，逐帧切图并
还原到画布，与绘制引擎的原始帧（3× 最近邻）逐像素比较；同时核对 zip 完整性。
"""
import hashlib
import io
import json
import os
import sys
import zipfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
TOOLS = os.path.join(REPO, 'tools', 'pixel')
ROOT = os.path.join(REPO, 'assets', 'pixel', 'xiaojingtong-pet')
sys.path.insert(0, TOOLS)
import anims  # noqa: E402
import petart as A  # noqa: E402

ZIP = os.path.join(ROOT, 'dist', 'xiaojingtong.zip')


def main():
    z = zipfile.ZipFile(ZIP)
    bad = z.testzip()
    assert bad is None, bad
    names = z.namelist()
    assert names[0] == 'pack.json'
    assert all('/' not in n and '\\' not in n for n in names)
    pack = json.loads(z.read('pack.json').decode('utf-8'))
    S = pack['scale']
    W, H = pack['canvas']['w'] * S, pack['canvas']['h'] * S
    builders = {n: fn for n, fn, _, _ in anims.ANIMS}
    total = 0
    ok_anims = 0
    for name, anim in pack['animations'].items():
        sheet = Image.open(io.BytesIO(z.read(anim['sheet']))).convert('RGBA')
        frames_ref, loop = builders[name]()
        assert len(frames_ref) == len(anim['frames']), (name, len(frames_ref), len(anim['frames']))
        assert anim['loop'] == loop, (name, anim['loop'], loop)
        assert anim['ms'] == sum(fr['ms'] for fr in anim['frames']) if 'ms' in anim else True
        fw, fh, cols = anim['frameW'], anim['frameH'], anim['cols']
        bx, by = anim['box']['x'] * S, anim['box']['y'] * S
        for k, fr in enumerate(anim['frames']):
            col = fr['i'] % cols
            row = fr['i'] // cols
            cell = sheet.crop((col * fw, row * fh, col * fw + fw, row * fh + fh))
            canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            canvas.paste(cell, (bx, by))
            ref = np.array(frames_ref[k][0].resize((W, H), Image.NEAREST))
            got = np.array(canvas)
            if not np.array_equal(ref, got):
                diff = int((ref != got).any(axis=-1).sum())
                raise AssertionError(f'{name} frame {k}: {diff} differing pixels')
            total += 1
        ok_anims += 1
    sha = hashlib.sha256(open(ZIP, 'rb').read()).hexdigest()
    print(f'REPLAY PASS: {ok_anims} animations, {total} frames reconstructed from ZIP are pixel-identical to the drawing engine output')
    print('ZIP entries:', len(names), '| zip bytes:', os.path.getsize(ZIP), '| sha256:', sha)
    with open(os.path.join(ROOT, 'dist', 'verify_report.txt'), 'w', encoding='utf-8') as f:
        f.write(f'REPLAY PASS: {ok_anims} animations, {total} frames pixel-identical\n')
        f.write(f'ZIP entries: {len(names)} | bytes: {os.path.getsize(ZIP)}\n')
        f.write(f'sha256: {sha}\n')


if __name__ == '__main__':
    main()
