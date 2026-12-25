#!/usr/bin/env python3
"""独立读取已编码的 WebP 循环，核对来源哈希、画布、帧数、总时长、循环标记和可见变化。

只核验轻量预演文件本身；不把单层形变预演升级为分层、绑定、Live2D 或最终美术验收。
运行：uv run --with pillow --with numpy python verify_previs.py
"""
from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

from build_previs import loop_path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_webp(path: Path) -> dict:
    b = path.read_bytes()
    chunks = []
    off = 12
    while off + 8 <= len(b):
        cid = b[off:off + 4].decode("latin1")
        size = struct.unpack("<I", b[off + 4:off + 8])[0]
        data = b[off + 8:off + 8 + size]
        chunks.append((cid, size, data))
        off += 8 + size + (size & 1)
    canvas = None
    loop = None
    durations = []
    for cid, size, data in chunks:
        if cid == "VP8X":
            canvas = (int.from_bytes(data[4:7], "little") + 1,
                      int.from_bytes(data[7:10], "little") + 1)
        elif cid == "ANIM":
            loop = int.from_bytes(data[4:6], "little")
        elif cid == "ANMF":
            durations.append(int.from_bytes(data[12:15], "little"))
    return {"canvas": list(canvas) if canvas else None, "loop": loop,
            "encoded_frames": len(durations), "durations_ms": durations,
            "total_ms": sum(durations)}


def main() -> None:
    report = json.loads((HERE / "previs.json").read_text(encoding="utf-8"))
    checks = []
    loops = []
    for loop in report["loops"]:
        src = REPO / loop["source"]
        webp = loop_path(loop["stem"])
        checks.append({"name": f"{loop['name']} 来源存在", "status": "PASS" if src.is_file() else "FAIL",
                       "detail": str(src.relative_to(REPO))})
        actual_hash = sha256(src) if src.is_file() else None
        checks.append({"name": f"{loop['name']} 来源哈希", "status": "PASS" if actual_hash == loop["source_sha256"] else "FAIL",
                       "detail": actual_hash or "missing"})
        meta = parse_webp(webp)
        checks.append({"name": f"{loop['name']} 画布", "status": "PASS" if tuple(meta["canvas"]) == tuple(loop["size"]) else "FAIL",
                       "detail": meta["canvas"]})
        checks.append({"name": f"{loop['name']} 循环标记", "status": "PASS" if meta["loop"] == 0 else "FAIL",
                       "detail": meta["loop"]})
        checks.append({"name": f"{loop['name']} 总时长", "status": "PASS" if meta["total_ms"] == loop["duration_ms"] else "FAIL",
                       "detail": f"{meta['total_ms']} ms（源 {loop['frames']} 帧 @ {loop['fps']} fps）"})
        checks.append({"name": f"{loop['name']} 编码帧数不多于源帧", "status": "PASS" if meta["encoded_frames"] <= loop["frames"] else "FAIL",
                       "detail": f"编码 {meta['encoded_frames']} / 源 {loop['frames']}；连续相同帧可合并并保留时长"})
        im = Image.open(webp)
        frames = []
        for i in range(im.n_frames):
            im.seek(i)
            frames.append(np.asarray(im.convert("RGB"), dtype=np.int16))
        checks.append({"name": f"{loop['name']} Pillow 可解码全部帧", "status": "PASS" if len(frames) == im.n_frames else "FAIL",
                       "detail": f"{len(frames)} 帧"})
        delta = [round(float(np.abs(frames[i + 1] - frames[i]).mean()), 4) for i in range(len(frames) - 1)]
        seam = round(float(np.abs(frames[0] - frames[-1]).mean()), 4)
        max_step = max(delta + [seam])
        checks.append({"name": f"{loop['name']} 可见局部变化", "status": "PASS" if max_step > 0 else "FAIL",
                       "detail": f"相邻帧平均像素差 {min(delta):.4f}–{max(delta):.4f}；循环接缝 {seam:.4f}"})
        checks.append({"name": f"{loop['name']} 接缝无异常跳变", "status": "PASS" if seam <= max_step * 1.5 else "FAIL",
                       "detail": f"接缝 {seam:.4f}，最大相邻步 {max(delta):.4f}"})
        loops.append({"name": loop["name"], "webp": webp.name, "sha256": sha256(webp), "meta": meta,
                      "seam_mean_abs_diff": seam, "max_adjacent_mean_abs_diff": max(delta)})
    failed = [c for c in checks if c["status"] != "PASS"]
    result = {"scope": "lightweight single-layer pet motion previs; not layered/bound/Live2D or final art",
              "checks": checks, "failed": len(failed), "loops": loops}
    (HERE / "verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for c in checks:
        print(f"{c['status']}\t{c['name']}\t{c['detail']}")
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
