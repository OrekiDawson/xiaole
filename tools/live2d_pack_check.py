#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""小鲸童 Live2D 伙伴包·发布前静态检查（听雨整理，独立于 App 导入）。

依据：DSH Go v2.3.3 docs/live2d/README.md、app/lib/companion/companion_pack.dart。
只做离线结构/引用/文件完整性核对，**不等于** DSH Go 舞台或 Core 运行时实测。
用法：python tools/live2d_pack_check.py <path/to/character.zip>
"""
import io
import json
import os
import stat
import sys
import unicodedata
import zipfile
from collections import Counter

try:
    from PIL import Image
except Exception:  # pragma: no cover
    Image = None

MAX_FILES = 4000
MAX_BYTES = 400 * 1024 * 1024
DATA_EXT = {'.json', '.moc3', '.png', '.jpg', '.jpeg', '.webp', '.wav', '.mp3', '.txt', '.md'}
IGNORE_DATA_EXT = {'.psd', '.cmo3', '.can3', '.clip'}
problems = []
warnings = []
info = []


def bad(code, detail=''):
    problems.append(f'{code}: {detail}' if detail else code)


def warn(code, detail=''):
    warnings.append(f'{code}: {detail}' if detail else code)


def safe_path(p):
    if not p or '\\' in p or p.startswith('/') or '\x00' in p:
        return False
    return all(seg not in ('', '.', '..') for seg in p.split('/'))


def alias(name):
    return unicodedata.normalize('NFC', name).casefold()


def ext(name):
    return os.path.splitext(name)[1].lower()


def load_json(data, name):
    if data.startswith(b'\xef\xbb\xbf'):
        warn('json-bom', name)
    try:
        return json.loads(data.decode('utf-8'))
    except Exception as e:
        bad('json-parse', f'{name}: {e}')
        return None


def main():
    if len(sys.argv) != 2:
        print('usage: python tools/live2d_pack_check.py <zip>')
        return 2
    path = sys.argv[1]
    print('== Live2D pack static check ==')
    print('file:', path)
    if not os.path.isfile(path):
        print('FAIL: file not found')
        return 1
    size = os.path.getsize(path)
    print('zip bytes:', size)
    try:
        z = zipfile.ZipFile(path)
        infos = z.infolist()
    except Exception as e:
        print('FAIL: not a readable zip:', e)
        return 1
    # ---- zip-level checks (mirrors companion_pack.dart import flow) ----
    files = []
    seen = set()
    declared = 0
    for i in infos:
        n = i.filename
        if n.endswith('/') or i.is_dir():
            continue
        if n.startswith('__MACOSX/') or n.split('/')[-1] == '.DS_Store':
            continue
        files.append(i)
    if len(files) > MAX_FILES:
        bad('tooLarge', f'{len(files)} files > {MAX_FILES}')
    pack_mode = any(i.filename.startswith('runtime/') or i.filename.startswith('character/') for i in files)
    if any(i.flag_bits & 1 for i in files):
        bad('encrypted', 'ZIP has encrypted entries')
    for i in files:
        n = i.filename
        if i.compress_type not in (0, 8):
            bad('unsupported-compression', n)
        if not safe_path(n):
            bad('unsafe-path', n)
        if stat.S_ISLNK(i.external_attr >> 16):
            bad('symlink', n)
        a = alias(n)
        if a in seen:
            bad('duplicate-name-after-unicode-casefold', n)
        seen.add(a)
        declared += i.file_size
        if declared > MAX_BYTES:
            bad('tooLarge', f'declared bytes > {MAX_BYTES}')
            break
    if z.testzip() is not None:
        bad('crc', 'zip CRC check failed')
    print('mode:', 'pack (character/ or runtime/ present)' if pack_mode else 'bare-model model3; will be placed under character/')
    if not pack_mode:
        model_files = [i.filename for i in files if i.filename.lower().endswith('.model3.json')]
        if not model_files:
            if any(i.filename.lower().endswith('.moc') for i in files):
                bad('legacyModel', 'Cubism 2 .moc found; only .model3.json + .moc3 supported')
            else:
                bad('noModel', 'no .model3.json found')
    targets = {}
    if pack_mode:
        for i in files:
            n = i.filename
            if not (n.startswith('character/') or n.startswith('runtime/')):
                bad('forbiddenFile', 'pack must contain only character/ and runtime/: ' + n)
                continue
            if n.startswith('character/') and ext(n) not in DATA_EXT:
                bad('forbiddenFile', 'character/ extension not allowed: ' + n)
                continue
            targets[n] = i
    else:
        tops = {i.filename.split('/')[0] for i in files}
        strip = (list(tops)[0] + '/') if len(tops) == 1 and all('/' in i.filename for i in files) else ''
        for i in files:
            n = i.filename[len(strip):]
            if ext(n) in IGNORE_DATA_EXT:
                warn('ignored-design-file', i.filename)
                continue
            if ext(n) not in DATA_EXT:
                warn('ignored-non-data-file', i.filename)
                continue
            targets['character/' + n] = i
    runtime_files = [n for n in targets if n.startswith('runtime/')]
    if runtime_files:
        warn('runtime-included', f'{len(runtime_files)} runtime/ files; author packages should omit runtime (App pins its own digest; mismatch rejects the pack)')
    else:
        info.append('no runtime/ in package (expected for an author character-only pack)')
    if 'character/index.json' in targets:
        warn('index-json-provided', 'character/index.json is regenerated on install; normally should not be shipped')
    # ---- read character files ----
    char_names = sorted(n[len('character/'):] for n in targets if n.startswith('character/'))
    char_set = set(char_names)

    def read_char(rel):
        n = 'character/' + rel
        return z.read(targets[n])

    models = sorted([n for n in char_names if n.lower().endswith('.model3.json')], key=lambda x: x.count('/'))
    print('character files:', len(char_names), '| models:', len(models))
    if not models:
        bad('noModel', 'character/ has no .model3.json')
    cj = None
    if 'character.json' in char_set:
        cj = load_json(read_char('character.json'), 'character/character.json')
        if isinstance(cj, dict):
            if cj.get('schema') != 1:
                bad('character-json-schema', 'character.json schema must be 1')
            for k in ('name', 'model'):
                if k in cj and not isinstance(cj[k], str):
                    bad('character-json-type', k + ' must be string')
            if not cj.get('name'):
                warn('character-json-name', 'character.json has no name')
            model_rel = cj.get('model') or (models[0] if models else None)
            if isinstance(model_rel, str):
                if model_rel not in char_set:
                    bad('character-json-model-missing', model_rel)
                elif not model_rel.lower().endswith('.model3.json'):
                    bad('character-json-model-type', model_rel)
            fr = cj.get('framing')
            if fr is not None:
                if not isinstance(fr, dict):
                    bad('framing-type', 'framing must be object')
                else:
                    zoom = fr.get('zoom', 0.8)
                    if not isinstance(zoom, (int, float)) or not (0.3 <= zoom <= 3):
                        warn('framing-zoom', f'zoom {zoom!r} outside recommended 0.3..3')
                    if 'y' in fr and not isinstance(fr['y'], (int, float)):
                        bad('framing-y', 'framing.y must number')
            zones = cj.get('zones')
            if zones is not None:
                if not isinstance(zones, list):
                    bad('zones-type', 'zones must be list')
                else:
                    for zi, zn in enumerate(zones):
                        if not isinstance(zn, dict) or zn.get('id') not in ('head', 'face', 'body', 'tail', 'legs'):
                            bad('zones-id', f'zones[{zi}] id invalid')
                            continue
                        f, t = zn.get('from'), zn.get('to')
                        if not (isinstance(f, (int, float)) and isinstance(t, (int, float)) and 0 <= f < t <= 1):
                            bad('zones-range', f'zones[{zi}] from/to invalid')
                        xf, xt = zn.get('xFrom'), zn.get('xTo')
                        if (xf is None) != (xt is None):
                            # 官方指南写“必须成对”，但内置 whale-girl 的 tail 区实际只有 xFrom；只警告不拒收。
                            warn('zones-x-pair', f'zones[{zi}] only one of xFrom/xTo set (built-in whale-girl also does this)')
                        if xf is not None and not (isinstance(xf, (int, float)) and isinstance(xt, (int, float)) and xf < xt):
                            if xt is not None:
                                bad('zones-x-range', f'zones[{zi}] xFrom/xTo invalid')
            emo = cj.get('emotions')
            if emo is not None and not isinstance(emo, dict):
                bad('emotions-type', 'emotions must be object')
            act = cj.get('actions')
            if act is not None and not isinstance(act, dict):
                bad('actions-type', 'actions must be object')
            ack = ('schema', 'id', 'name', 'model', 'author', 'license', 'source', 'framing', 'tail', 'zones', 'emotions', 'actions')
            unknown = set(cj) - set(ack) - {'lines', 'mark', 'pose', 'toggles', 'gaze'}
            if unknown:
                warn('character-json-extra', 'unknown keys: ' + ', '.join(sorted(unknown)))
            info.append('character.json: name=%r author=%r license=%r model=%r' % (cj.get('name'), cj.get('author'), cj.get('license'), cj.get('model')))
    else:
        warn('no-character-json', 'no character/character.json; App will derive name from model3 filename')
    # ---- validate model3(s) ----
    refs_all = set()
    for model_rel in models:
        m = load_json(read_char(model_rel), 'character/' + model_rel)
        if not isinstance(m, dict):
            continue
        base = os.path.dirname(model_rel).replace('\\', '/')
        def resolve(rel):
            if not isinstance(rel, str):
                return None
            rel = rel.replace('\\', '/')
            full = (base + '/' + rel) if base else rel
            # normalize simple ./ segments
            parts = []
            for seg in full.split('/'):
                if seg in ('', '.'):
                    continue
                if seg == '..':
                    return None
                parts.append(seg)
            return '/'.join(parts)
        fr = m.get('FileReferences') or {}
        if not isinstance(fr, dict):
            bad('model3-file-references', model_rel)
            continue
        moc_rel = resolve(fr.get('Moc'))
        if not moc_rel:
            bad('model3-missing-moc', model_rel)
        elif moc_rel not in char_set:
            bad('model3-moc-missing-file', moc_rel)
        else:
            mb = read_char(moc_rel)
            if not mb.startswith(b'MOC3'):
                bad('moc3-header', f'{moc_rel}: file does not start with MOC3')
            else:
                ver = mb[4] if len(mb) > 4 else None
                if ver is None or not (1 <= ver <= 6):
                    bad('moc3-version', f'{moc_rel}: version byte {ver!r} outside 1..6')
                else:
                    info.append(f'moc3: {moc_rel} ({len(mb)} bytes), header MOC3, version enum {ver}')
        textures = fr.get('Textures') or []
        if not isinstance(textures, list) or not textures:
            bad('model3-no-textures', model_rel)
            textures = []
        for tr in textures:
            rr = resolve(tr)
            if not rr or rr not in char_set:
                bad('model3-texture-missing', f'{model_rel}: {tr!r}')
                continue
            data = read_char(rr)
            if Image is not None:
                try:
                    im = Image.open(io.BytesIO(data)); im.verify()
                    info.append(f'texture: {rr} ({len(data)} bytes, {im.size[0]}x{im.size[1]}, {im.format})')
                except Exception as e:
                    bad('texture-decode', f'{rr}: {e}')
            else:
                warn('PIL unavailable', 'texture decode skipped')
        def check_ref(rel, label):
            rr = resolve(rel)
            if not rr or rr not in char_set:
                bad('model3-ref-missing', f'{model_rel}: {label}={rel!r}')
                return None
            return rr
        for key in ('Physics', 'DisplayInfo', 'Pose', 'UserData', 'DisplayInfo'):
            if fr.get(key):
                rr = check_ref(fr[key], key)
                if rr and ext(rr) == '.json':
                    load_json(read_char(rr), 'character/' + rr)
        for key in ('Expressions', 'Motions'):
            v = fr.get(key)
            if key == 'Expressions' and v is not None:
                if not isinstance(v, list):
                    bad('model3-expressions-type', model_rel)
                else:
                    for ei, e in enumerate(v):
                        if not isinstance(e, dict) or not e.get('File'):
                            bad('model3-expression-item', f'{model_rel}: Expressions[{ei}]')
                            continue
                        rr = check_ref(e['File'], 'Expressions')
                        if rr and ext(rr) == '.json':
                            load_json(read_char(rr), 'character/' + rr)
                        if not e.get('Name'):
                            warn('model3-expression-name', f'{model_rel}: Expressions[{ei}] has no Name')
                    info.append(f'{model_rel}: expressions={len(v)}')
            if key == 'Motions':
                if v is not None and not isinstance(v, dict):
                    bad('model3-motions-type', model_rel)
                elif isinstance(v, dict):
                    cnt = 0
                    for grp, arr in v.items():
                        if not isinstance(arr, list):
                            bad('model3-motions-group', f'{model_rel}: {grp}')
                            continue
                        for mi, e in enumerate(arr):
                            if not isinstance(e, dict) or not e.get('File'):
                                bad('model3-motion-item', f'{model_rel}: {grp}[{mi}]')
                                continue
                            rr = check_ref(e['File'], f'Motions.{grp}')
                            if rr and ext(rr) == '.json':
                                load_json(read_char(rr), 'character/' + rr)
                            cnt += 1
                    info.append(f'{model_rel}: motions={cnt}')
        for key in ('HitAreas',):
            if key in m and not isinstance(m[key], list):
                bad('model3-hitareas', model_rel)
        info.append(f'{model_rel}: Moc={fr.get("Moc")!r} Textures={len(textures)}')
    # ---- report ----
    print('files checked:', len(files), '| declared bytes:', declared)
    for x in info:
        print('INFO ', x)
    for x in warnings:
        print('WARN ', x)
    print('notes: this is an OFFLINE static check. It cannot prove Core load, parameter deformation, motion/expression behavior, GPU rendering, or DSH Go stage import. Those need separate runtime/real-device acceptance.')
    if problems:
        print(f'FAIL: {len(problems)} problem(s)')
        for p in problems[:60]:
            print(' -', p)
        return 1
    print('PASS: offline static structure checks passed (App/runtime acceptance still required)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
