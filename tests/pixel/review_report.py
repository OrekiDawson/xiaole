# -*- coding: utf-8 -*-
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2] / "assets" / "pixel" / "xiaole-pet"
r=json.loads((ROOT / "dist" / "xiaole-build_report.json").read_text(encoding="utf-8"))
for n,m in r["animationsMeta"].items():
    b=m["box"]; hb=r["hitBoxes"]["byAnim"].get(n) or (r["hitBoxes"]["wide"] if n in r["hitBoxes"]["wideAnims"] else None) or (r["hitBoxes"]["sleeping"] if n=="sleeping" else r["hitBoxes"]["default"])
    print(f'{n:13s} box x{b["x"]:2d} y{b["y"]:2d} w{b["w"]:2d} h{b["h"]:2d} endx={b["x"]+b["w"]:2d} endy={b["y"]+b["h"]:2d} frame {m["frameW"]}x{m["frameH"]} cols{m["cols"]:2d} fr{m["frames"]:2d} uniq{m["unique"]:2d} ms{m["ms"]:4d} loop{str(m["loop"])[0]} catch{r["hit"][n]["catch"]:.3f}')
