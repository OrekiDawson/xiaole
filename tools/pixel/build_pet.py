# -*- coding: utf-8 -*-
"""把小鲸童的 22 段动画组装成 DSH Go 可导入的宠物包。

输出：
  dist/xiaojingtong/pack.json + *.png
  dist/xiaojingtong.zip
  dist/build_report.json

遵循 DSH Go 内置 pet-theme 技能的 schema 1 规范；命中框、锚点、contentBox 用与
官方 make_pet_pack.py 相同的度量算法（逻辑像素）计算。
"""
import json
import math
import os
import shutil
import sys
import zipfile
from collections import Counter

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anims  # noqa: E402
import petart as A  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "pixel", "xiaojingtong-pet")
DIST = os.path.join(ROOT, 'dist')
PACK_ID = 'xiaojingtong'
PACK_DIR = os.path.join(DIST, PACK_ID)
SCALE = A.EXPORT
OPAQUE = 128
OCCUPANCY = 0.25
WIDE_MARGIN = 2
OWN_MARGIN = 8
VACATE = 0.5
CATCH = 0.9
MAX_SHEET = 4096


# ------------------------------------------------------------- measurements
def ground(fr):
    ys = np.nonzero((fr[..., 3] >= OPAQUE).any(axis=1))[0]
    return int(ys[-1]) + 1 if len(ys) else None


def mode(values):
    c = Counter(v for v in values if v is not None)
    best = max(c.values())
    return min(v for v, k in c.items() if k == best)


def measure(idle_frames):
    baseline = mode(ground(f) for f in idle_frames)
    xs = []
    union = np.zeros(idle_frames[0].shape[:2], bool)
    for f in idle_frames:
        m = f[..., 3] >= OPAQUE
        union |= m
        xs.append((np.nonzero(m)[1] + 0.5).mean())
    ax = round(float(np.mean(xs)) * 2) / 2
    ys, xs_ = np.nonzero(union)
    box = dict(x=int(xs_.min()), y=int(ys.min()))
    box['w'] = int(xs_.max()) + 1 - box['x']
    box['h'] = int(ys.max()) + 1 - box['y']
    return dict(anchor={'x': ax, 'baseline': baseline}, contentBox=box)


def body_cells(fr):
    grid = fr[..., 3] >= OPAQUE
    h, w = grid.shape
    seen = np.zeros_like(grid)
    best = []
    for y0, x0 in zip(*np.nonzero(grid)):
        if seen[y0, x0]:
            continue
        seen[y0, x0] = True
        stack, blob = [(int(y0), int(x0))], []
        while stack:
            y, x = stack.pop()
            blob.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and grid[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        if len(blob) > len(best):
            best = blob
    out = np.zeros_like(grid)
    for y, x in best:
        out[y, x] = True
    return out


def body_box(frames, durs):
    cache, occ = {}, None
    for fr, ms in zip(frames, durs):
        k = fr.tobytes()
        if k not in cache:
            cache[k] = body_cells(fr)
        b = cache[k] * ms
        occ = b if occ is None else occ + b
    occ = occ / sum(durs)
    ys, xs = np.nonzero(occ >= OCCUPANCY)
    return {'x': int(xs.min()), 'y': int(ys.min()),
            'w': int(xs.max()) + 1 - int(xs.min()), 'h': int(ys.max()) + 1 - int(ys.min())}, occ


def catches(b, occ):
    return float(occ[b['y']:b['y'] + b['h'], b['x']:b['x'] + b['w']].sum() / occ.sum())


def union_box(boxes):
    x0 = min(b['x'] for b in boxes)
    y0 = min(b['y'] for b in boxes)
    x1 = max(b['x'] + b['w'] for b in boxes)
    y1 = max(b['y'] + b['h'] for b in boxes)
    return {'x': x0, 'y': y0, 'w': x1 - x0, 'h': y1 - y0}


def reach(b, d):
    return max(d['x'] - b['x'], b['x'] + b['w'] - d['x'] - d['w'],
               d['y'] - b['y'], b['y'] + b['h'] - d['y'] - d['h'], 0)


def covered(b, d):
    w = min(b['x'] + b['w'], d['x'] + d['w']) - max(b['x'], d['x'])
    h = min(b['y'] + b['h'], d['y'] + d['h']) - max(b['y'], d['y'])
    return max(0, w) * max(0, h) / (d['w'] * d['h'])


def hit_boxes(raw, order):
    measured = {n: body_box(raw[n]['frames'], raw[n]['durs']) for n in order}
    boxes = {n: b for n, (b, _) in measured.items()}
    default = boxes['idle']
    sleeping_anims = ['sleeping']
    wide_anims, by_anim = [], {}
    for n in order:
        if n == 'idle' or n in sleeping_anims:
            continue
        b, occ = measured[n]
        if covered(b, default) < VACATE or reach(b, default) > OWN_MARGIN:
            by_anim[n] = b
        elif reach(b, default) > WIDE_MARGIN or catches(default, occ) < CATCH:
            wide_anims.append(n)
    hits = {
        'default': default,
        'wide': union_box([default] + [boxes[n] for n in wide_anims]),
        'sleeping': union_box([boxes[n] for n in sleeping_anims]),
        'byAnim': by_anim,
        'wideAnims': wide_anims,
        'sleepingAnims': sleeping_anims,
    }
    report = {}
    for n in order:
        box = (by_anim.get(n) or (hits['sleeping'] if n in sleeping_anims else None)
               or (hits['wide'] if n in wide_anims else default))
        share = catches(box, measured[n][1])
        report[n] = {'bodyBox': boxes[n], 'hitBox': box, 'catch': round(share, 3)}
        if share < CATCH:
            print(f'  WARN {n}: hit box catches only {share:.0%}')
    return hits, report


# ------------------------------------------------------------------- sheets
def save_png(arr, path):
    img = Image.fromarray(arr, 'RGBA')
    flat = arr.reshape(-1, 4)
    colors, inverse = np.unique(flat, axis=0, return_inverse=True)
    if len(colors) <= 256:
        im = Image.fromarray(inverse.reshape(arr.shape[:2]).astype(np.uint8), 'P')
        im.putpalette(colors[:, :3].astype(np.uint8).tobytes())
        im.save(path, optimize=True, transparency=colors[:, 3].astype(np.uint8).tobytes())
        back = np.array(Image.open(path).convert('RGBA'))
        assert np.array_equal(back, arr), f'{path}: indexed PNG round trip mismatch'
    else:
        img.save(path, optimize=True)


def write_anim(name, imgs, durs, loop, out_dir):
    arrays = [np.array(im) for im in imgs]
    union = np.zeros(arrays[0].shape[:2], bool)
    for a in arrays:
        union |= a[..., 3] > 0
    ys, xs = np.nonzero(union)
    bx, by = int(xs.min()), int(ys.min())
    bw, bh = int(xs.max()) + 1 - bx, int(ys.max()) + 1 - by
    fw, fh = bw * SCALE, bh * SCALE
    cells, index, seq = [], {}, []
    for a in arrays:
        crop = np.ascontiguousarray(a[by:by + bh, bx:bx + bw])
        k = crop.tobytes()
        if k not in index:
            index[k] = len(cells)
            big = Image.fromarray(crop, 'RGBA').resize((fw, fh), Image.NEAREST)
            cells.append(np.array(big))
        seq.append(index[k])
    n = len(cells)
    max_cols = MAX_SHEET // fw
    assert max_cols >= 1
    rows = math.ceil(n / max_cols)
    cols = math.ceil(n / rows)
    assert rows * fh <= MAX_SHEET
    sheet = np.zeros((rows * fh, cols * fw, 4), np.uint8)
    for i, c in enumerate(cells):
        r, k = divmod(i, cols)
        sheet[r * fh:(r + 1) * fh, k * fw:(k + 1) * fw] = c
    file = f'{name}.png'
    save_png(sheet, os.path.join(out_dir, file))
    return {
        'sheet': file, 'frameW': fw, 'frameH': fh, 'cols': cols,
        'box': {'x': bx, 'y': by, 'w': bw, 'h': bh},
        'loop': bool(loop), 'ms': int(sum(durs)),
        'frames': [{'i': i, 'ms': int(d)} for i, d in zip(seq, durs)],
    }


# --------------------------------------------------------------------- main
def main():
    os.makedirs(DIST, exist_ok=True)
    if os.path.isdir(PACK_DIR):
        shutil.rmtree(PACK_DIR)
    os.makedirs(PACK_DIR)

    raw = {}
    titles = {}
    roles = {}
    for name, fn, title, role in anims.ANIMS:
        built = fn()
        frames, loop = built[0], built[1]
        raw[name] = {'frames': [im for im, _ in frames], 'durs': [ms for _, ms in frames], 'loop': loop}
        titles[name] = title
        roles[name] = role
        assert all(im.size == (A.W, A.H) and im.mode == 'RGBA' for im in raw[name]['frames'])

    for n, a in raw.items():
        assert len(a['frames']) == len(a['durs']) > 0
        assert all(a['frames'][0].size == f.size for f in a['frames'])

    # 与官方 anim_order 类似：状态顺序 → 分级/池/彩蛋 → 反应
    order = ['idle', 'thinking', 'typing', 'building', 'music', 'conducting', 'error', 'happy',
             'smile-hearts', 'thumbs-up', 'notification', 'compacting', 'carrying', 'sleeping',
             'waking', 'roam', 'idle-look', 'idle-spout', 'poke-left', 'poke-right', 'tickle', 'drag']
    assert set(order) == set(raw)

    arr = {n: [np.array(im) for im in raw[n]['frames']] for n in order}
    m = measure(arr['idle'])
    hits, report = hit_boxes({n: {'frames': arr[n], 'durs': raw[n]['durs']} for n in order}, order)
    animations = {n: write_anim(n, raw[n]['frames'], raw[n]['durs'], raw[n]['loop'], PACK_DIR) for n in order}

    total_ms = lambda n: sum(raw[n]['durs'])  # noqa: E731
    timings = {
        'minDisplay': {'attention': 2 * total_ms('happy'), 'error': total_ms('error'),
                       'sweeping': total_ms('compacting'), 'notification': 3 * total_ms('notification'),
                       'carrying': 2 * total_ms('carrying'), 'working': 1000, 'thinking': 1000},
        'autoReturn': {'attention': 2 * total_ms('happy'), 'error': total_ms('error'),
                       'sweeping': 300000, 'carrying': 2 * total_ms('carrying')},
        'wakeMs': total_ms('waking'),
    }
    pack = {
        'schema': 1,
        'id': PACK_ID,
        'name': '小鲸童 Deepy Boy',
        'author': '听雨（dsh-2）',
        'license': 'CC-BY-4.0',
        'source': 'DSH Go 房间 m381b 原创 · 像素桌宠素材（tvmrv6）',
        # 逻辑像素 72 行的高分辨率像素画，导出倍率 3；用平滑缩放按 contentBox 定
        # 标准 30dp 身高（官方 pet_sprite.dart 的 petScale 规则）。若写 true，标准档
        # 会按 round(30*dpr/72) 取整到至少 1 设备像素/美术像素，在低 DPI 屏上偏大。
        'pixelArt': False,
        'scale': SCALE,
        'canvas': {'w': A.W, 'h': A.H},
        'anchor': m['anchor'],
        'contentBox': m['contentBox'],
        'hitBoxes': hits,
        'animations': animations,
        'idlePool': {
            'everyMs': {'mean': 120000, 'min': 45000, 'max': 300000},
            'anims': [{'anim': 'idle-look', 'ms': 2 * total_ms('idle-look'), 'weight': 1},
                      {'anim': 'idle-spout', 'ms': 2 * total_ms('idle-spout'), 'weight': 1}],
        },
        'states': {
            'idle': ['idle'], 'thinking': ['thinking'], 'working': ['typing'], 'juggling': ['music'],
            'error': ['error'], 'attention': ['happy'], 'notification': ['notification'],
            'sweeping': ['compacting'], 'carrying': ['carrying'], 'sleeping': ['sleeping'],
            'waking': ['waking'], 'roam': ['roam'],
        },
        'bonus': {'attention': {'anims': ['smile-hearts', 'thumbs-up'], 'chance': 0.2}},
        'tiers': {
            'working': [{'min': 3, 'anim': 'building'}, {'min': 2, 'anim': 'music'}, {'min': 1, 'anim': 'typing'}],
            'juggling': [{'min': 2, 'anim': 'conducting'}, {'min': 1, 'anim': 'music'}],
        },
        'timings': timings,
        'reactions': {'tapLeft': 'poke-left', 'tapRight': 'poke-right', 'tickle': 'tickle', 'drag': 'drag'},
        'roam': {'anim': 'roam', 'faces': 'front'},
        'sleep': {'afterMs': 60000},
    }
    with open(os.path.join(PACK_DIR, 'pack.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(pack, fh, ensure_ascii=False, indent=2)
        fh.write('\n')

    zip_path = os.path.join(DIST, PACK_ID + '.zip')
    if os.path.exists(zip_path):
        os.remove(zip_path)
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.write(os.path.join(PACK_DIR, 'pack.json'), 'pack.json')
        for n in order:
            z.write(os.path.join(PACK_DIR, animations[n]['sheet']), animations[n]['sheet'])

    nframes = sum(len(raw[n]['durs']) for n in order)
    report_out = {
        'pack': pack['name'], 'id': PACK_ID, 'scale': SCALE,
        'animations': len(order), 'frames': nframes,
        'totalMs': sum(total_ms(n) for n in order),
        'sheetBytes': sum(os.path.getsize(os.path.join(PACK_DIR, f)) for f in os.listdir(PACK_DIR)),
        'zipBytes': os.path.getsize(zip_path),
        'anchor': m['anchor'], 'contentBox': m['contentBox'],
        'titles': titles, 'roles': roles, 'hit': report, 'hitBoxes': hits,
        'animationsMeta': {n: {k: animations[n][k] for k in ('sheet', 'frameW', 'frameH', 'cols', 'box', 'loop', 'ms')} | {'frames': len(animations[n]['frames']), 'unique': len(set(f['i'] for f in animations[n]['frames']))}
                            for n in order},
        'timings': timings,
    }
    with open(os.path.join(DIST, 'build_report.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(report_out, fh, ensure_ascii=False, indent=2)
        fh.write('\n')

    print(f'pack built: {len(order)} animations, {nframes} frames, total {report_out["totalMs"]} ms')
    print(f'  sheets+json {report_out["sheetBytes"]/1024:.0f} KB, zip {report_out["zipBytes"]/1024:.0f} KB')
    print('  anchor', m['anchor'], 'contentBox', m['contentBox'])
    print('  hitBoxes default', hits['default'], 'wide', hits['wide'], 'sleeping', hits['sleeping'])
    print('  wideAnims', hits['wideAnims'], 'byAnim', list(hits['byAnim']))
    low = [(n, r['catch']) for n, r in report.items() if r['catch'] < CATCH]
    print('  lowest catches:', sorted([(n, r['catch']) for n, r in report.items()], key=lambda x: x[1])[:6])
    for n, c in low:
        print('  LOW CATCH', n, c)


if __name__ == '__main__':
    main()
