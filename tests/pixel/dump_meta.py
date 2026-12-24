# -*- coding: utf-8 -*-
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2] / "assets" / "pixel" / "xiaojingtong-pet"
r=json.loads((ROOT / "dist" / "build_report.json").read_text(encoding="utf-8"))
p=json.loads((ROOT / "dist" / "xiaojingtong" / "pack.json").read_text(encoding="utf-8"))
print('titles/roles:')
for n,m in r["animationsMeta"].items():
    print(f'{n}\t{r["titles"][n]}\t{r["roles"][n]}\t{m["frames"]}帧\t{m["ms"]}ms\t{"loop" if m["loop"] else "once"}\t{m["frameW"]}x{m["frameH"]}')
print('timings', json.dumps(p["timings"],ensure_ascii=False))
print('idlePool', json.dumps(p["idlePool"],ensure_ascii=False))
print('bonus', p["bonus"])
print('tiers', p["tiers"])
print('hitBoxes keys', p["hitBoxes"].keys(), p["hitBoxes"]["wideAnims"], list(p["hitBoxes"]["byAnim"].keys()))
print('total bytes', r["sheetBytes"], r["zipBytes"], r["frames"])
