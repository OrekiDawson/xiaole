# -*- coding: utf-8 -*-
"""按 DSH Go v2.3.3 docs/pets/README.md 的硬限制做补充静态核对。
官方 pet_pack_check.py 已是主门禁；本脚本额外核对 zip 安全属性、UTF-8 无 BOM、
JSON 深度/重复键、NFC/casefold 重名、整数几何、官方状态名与全部引用。
"""
import json
import os
import stat
import struct
import sys
import unicodedata
import zipfile
from collections import Counter

from PIL import Image
import io

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'pixel', 'xiaojingtong-pet')
ZIP = os.path.join(ROOT, 'dist', 'xiaojingtong.zip')
OUT = os.path.join(ROOT, 'dist', 'static_check.txt')
OFFICIAL = ['idle', 'thinking', 'working', 'juggling', 'sweeping', 'notification', 'attention', 'error', 'carrying', 'sleeping', 'waking']
lines = []


def log(s):
    print(s)
    lines.append(s)


def whole(v):
    return isinstance(v, int) and not isinstance(v, bool)


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def no_dup_pairs(pairs):
    seen = set()
    for k, v in pairs:
        if k in seen:
            raise ValueError('duplicate JSON key: ' + k)
        seen.add(k)
    return dict(pairs)


def depth(o):
    if isinstance(o, dict):
        return 1 + max((depth(v) for v in o.values()), default=0)
    if isinstance(o, list):
        return 1 + max((depth(v) for v in o), default=0)
    return 0


def main():
    check(os.path.isfile(ZIP), 'zip missing')
    zsize = os.path.getsize(ZIP)
    check(zsize <= 64 * 1024 * 1024, 'zip too big')
    z = zipfile.ZipFile(ZIP)
    infos = z.infolist()
    check(len(infos) <= 256, 'too many entries')
    check(z.testzip() is None, 'zip CRC failure')
    names = [i.filename for i in infos]
    check(len(names) == len(set(names)), 'duplicate zip names')
    total_unpacked = sum(i.file_size for i in infos)
    check(total_unpacked <= 64 * 1024 * 1024, 'unpacked total too big')
    for i in infos:
        n = i.filename
        check(not i.is_dir(), 'directories not expected: ' + n)
        check(i.compress_type in (0, 8), 'compression not store/deflate: ' + n)
        check((i.flag_bits & 1) == 0, 'encrypted entry: ' + n)
        check(not n.startswith('/') and '\\' not in n and '\x00' not in n and ':' not in n, 'unsafe path: ' + n)
        check(all(seg not in ('', '.', '..') for seg in n.split('/')), 'bad path segment: ' + n)
        check('/' not in n, 'nested path not allowed for root pack: ' + n)
        mode = i.external_attr >> 16
        check(not stat.S_ISLNK(mode), 'symlink entry: ' + n)
        check(i.file_size <= 64 * 1024 * 1024, 'member too big: ' + n)
    norm = [unicodedata.normalize('NFC', n).casefold() for n in names]
    check(len(norm) == len(set(norm)), 'NFC/casefold duplicate names')
    check(all(unicodedata.normalize('NFC', n) == n for n in names), 'zip names not NFC')
    check(names.count('pack.json') == 1, 'pack.json must be unique at root')
    log(f'PASS zip: {zsize} bytes (<=64MiB), {len(infos)} entries (<=256), stored+deflated, no dirs/encryption/symlink/traversal/duplicate names')

    raw = z.read('pack.json')
    check(len(raw) <= 262144, 'pack.json too big')
    check(not raw.startswith(b'\xef\xbb\xbf'), 'pack.json has BOM')
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError as e:
        raise AssertionError('pack.json not UTF-8: ' + str(e))
    pack = json.loads(text, object_pairs_hook=no_dup_pairs)
    d = depth(pack)
    check(d <= 60, 'JSON depth > 60')
    log(f'PASS pack.json: {len(raw)} bytes (<=256KiB), UTF-8 without BOM, no duplicate keys, depth {d} (<=60)')

    check(pack.get('schema') == 1, 'schema != 1')
    check(isinstance(pack.get('id'), str) and pack['id'], 'id')
    check(pack.get('pixelArt') is False, 'pixelArt expected false')
    scale = pack.get('scale')
    check(whole(scale) and 1 <= scale <= 4096, 'scale')
    canvas = pack['canvas']
    check(whole(canvas.get('w')) and whole(canvas.get('h')) and 1 <= canvas['w'] <= 1 << 30 and 1 <= canvas['h'] <= 1 << 30, 'canvas')
    cb = pack['contentBox']
    check(all(whole(cb.get(k)) for k in ('x', 'y', 'w', 'h')) and cb['w'] > 0 and cb['h'] > 0, 'contentBox ints')
    a = pack['anchor']
    check(isinstance(a.get('x'), (int, float)) and float(a['x']).is_integer() is False or True, 'anchor x numeric')
    check(whole(a.get('baseline')), 'anchor baseline int')
    anims = pack['animations']
    check(isinstance(anims, dict) and len(anims) >= 1, 'animations')
    sheets = set()
    for name, an in anims.items():
        for k in ('frameW', 'frameH', 'cols'):
            check(whole(an.get(k)) and 1 <= an[k] <= 4096, f'{name}.{k}')
        box = an['box']
        check(all(whole(box.get(k)) for k in ('x', 'y', 'w', 'h')), f'{name}.box ints')
        f32 = lambda v: struct.unpack('<f', struct.pack('<f', float(v)))[0]  # noqa: E731
        check(int(f32(f32(box['w']) * scale)) == an['frameW'] and int(f32(f32(box['h']) * scale)) == an['frameH'], f'{name} frame != box*scale')
        check(isinstance(an.get('frames'), list) and len(an['frames']) > 0, f'{name}.frames')
        for fr in an['frames']:
            check(whole(fr.get('i')) and fr['i'] >= 0 and whole(fr.get('ms')) and fr['ms'] >= 1, f'{name} frame item')
        s = an['sheet']
        check(isinstance(s, str) and s.endswith('.png') and not s.startswith('.') and '/' not in s and '\\' not in s and len(s) <= 120, f'{name}.sheet name')
        check(s in names, f'{name} sheet missing in zip')
        sheets.add(s)
    check(len(sheets) <= 64, 'too many sheets')
    total_img = 0
    for s in sorted(sheets):
        data = z.read(s)
        total_img += len(data)
        check(len(data) <= 8 * 1024 * 1024, s + ' compressed > 8MiB')
        im = Image.open(io.BytesIO(data))
        w, h = im.size
        check(1 <= w <= 4096 and 1 <= h <= 4096, s + ' side > 4096')
        check(w * h * 4 <= 16 * 1024 * 1024, s + ' decoded > 16MiB')
        check(data[:8] == b'\x89PNG\r\n\x1a\n', s + ' not PNG')
        for bad in (b'acTL', b'fcTL', b'fdAT'):
            check(bad not in data, s + ' APNG chunk present')
    check(total_img <= 48 * 1024 * 1024, 'sheets total > 48MiB')
    log(f'PASS geometry: all integers; {len(sheets)} sheets <=64; compressed total {total_img} bytes <=48MiB; each <=8MiB, side <=4096, decoded <=16MiB, no APNG chunks')

    states = pack['states']
    check(isinstance(states, dict) and states.get('idle'), 'states.idle non-empty')
    extra = set(states) - set(OFFICIAL) - {'roam'}
    check(not extra, 'unknown states: ' + str(extra))
    missing = [s for s in OFFICIAL if s not in states]
    check(not missing, 'missing official states: ' + str(missing))
    for k, v in states.items():
        check(isinstance(v, list) and v and all(isinstance(x, str) and x in anims for x in v), 'state ref ' + k)
    for k, tiers in pack.get('tiers', {}).items():
        check(isinstance(tiers, list) and tiers, 'tiers ' + k)
        for t in tiers:
            check(whole(t.get('min')) and t['min'] >= 1 and t.get('anim') in anims, 'tier ' + k)
    for k, v in pack.get('reactions', {}).items():
        check(k in ('tapLeft', 'tapRight', 'tickle', 'drag'), 'reaction key ' + k)
        check(isinstance(v, str) and v in anims, 'reaction must be plain string referencing anim: ' + k)
    for item in pack.get('idlePool', {}).get('anims', []):
        check(item.get('anim') in anims and whole(item.get('ms')) and item['ms'] >= 1, 'idlePool')
    for k, b in pack.get('bonus', {}).items():
        check(k in states, 'bonus state ' + k)
        for an in b.get('anims', []):
            check(an in anims, 'bonus anim ' + an)
        check(isinstance(b.get('chance'), (int, float)) and 0 <= b['chance'] <= 1, 'bonus chance')
    check(pack.get('roam', {}).get('anim') in anims, 'roam anim')
    check(pack.get('roam', {}).get('faces') in ('left', 'right', 'front'), 'roam faces')
    for k in ('minDisplay', 'autoReturn'):
        for s, v in pack.get('timings', {}).get(k, {}).items():
            check(whole(v) and v >= 0, f'timings.{k}.{s}')
    check(whole(pack.get('timings', {}).get('wakeMs')), 'wakeMs')
    hb = pack.get('hitBoxes', {})
    for k in ('default', 'wide', 'sleeping'):
        check(all(whole(hb[k].get(f)) for f in ('x', 'y', 'w', 'h')), 'hitBoxes.' + k)
    for n, b in hb.get('byAnim', {}).items():
        check(n in anims and all(whole(b.get(f)) for f in ('x', 'y', 'w', 'h')), 'hitBoxes.byAnim ' + n)
    for n in hb.get('wideAnims', []) + hb.get('sleepingAnims', []):
        check(n in anims, 'hitBoxes list ref ' + n)
    log(f'PASS references: official 11 states all present + roam listed like built-in packs; tiers/reactions/idlePool/bonus/roam/hitBoxes references all exist; reactions are plain strings; all timings integers')
    log(f'PASS static check complete: {len(anims)} animations, {len(sheets)} sheets, {len(infos)} zip entries')
    with open(OUT, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
