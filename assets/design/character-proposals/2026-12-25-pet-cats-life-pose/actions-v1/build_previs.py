#!/usr/bin/env python3
"""布丁/曲奇自然动作轻量预演：从已归档的静态首选候选做局部、可复算的呼吸与尾尖轻摆。

只做单层局部形变预演，不是正式分层、绑定或 Live2D 动画验收。运行：
    uv run --with pillow --with numpy python build_previs.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PET_DIR = HERE.parent
REPO = HERE.parents[4]

SOURCES = {
    "pudding": REPO / "assets/design/布丁和曲奇/布丁午睡-02.png",
    "cookie": PET_DIR / "xiaole-cookie-chair-resting-02.png",
}


def loop_path(stem: str) -> Path:
    preview_names = {
        "xiaole-pudding-sleep-breath-v1": "布丁午睡呼吸-预演.webp",
        "xiaole-cookie-chair-breath-tail-v1": "曲奇呼吸与摆尾-预演.webp",
    }
    return REPO / "assets/design/布丁和曲奇" / preview_names[stem]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def prepare(src: Path, crop: tuple[int, int, int, int], size: tuple[int, int]) -> Image.Image:
    im = Image.open(src).convert("RGB")
    return im.crop(crop).resize(size, Image.Resampling.LANCZOS)


def normalized_grid(size: tuple[int, int]) -> tuple[np.ndarray, np.ndarray]:
    w, h = size
    x = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :].repeat(h, 0)
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None].repeat(w, 1)
    return x, y


def smooth_ellipse(x: np.ndarray, y: np.ndarray, cx: float, cy: float,
                   rx: float, ry: float, inner: float = 0.35, outer: float = 1.0) -> np.ndarray:
    d = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
    t = np.clip((outer - d) / (outer - inner), 0.0, 1.0)
    return (t * t * (3.0 - 2.0 * t)).astype(np.float32)


def polyline_band(x: np.ndarray, y: np.ndarray, points: list[tuple[float, float]],
                  sigma_px: float = 24.0, fade_from: float = 0.28) -> tuple[np.ndarray, np.ndarray]:
    """带权重（距尾巴中线的高斯带宽）与沿尾方向的渐入权重。

    距离在输出图像素空间计算，输入点用归一化坐标；返回 (mask, arc_fraction)。
    """
    w = x.shape[1]
    h = x.shape[0]
    xx = x * w
    yy = y * h
    pts = np.asarray([(px * w, py * h) for px, py in points], dtype=np.float32)
    seg_len = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    total = float(seg_len.sum())
    cum = np.concatenate([[0.0], np.cumsum(seg_len)])
    best = np.full_like(xx, 1.0e9)
    arc = np.zeros_like(xx)
    for i in range(len(pts) - 1):
        a = pts[i]
        v = pts[i + 1] - a
        l2 = float(v @ v)
        t = np.clip(((xx - a[0]) * v[0] + (yy - a[1]) * v[1]) / l2, 0.0, 1.0)
        px = a[0] + t * v[0]
        py = a[1] + t * v[1]
        d = np.sqrt((xx - px) ** 2 + (yy - py) ** 2)
        closer = d < best
        best = np.where(closer, d, best)
        arc = np.where(closer, (cum[i] + t * seg_len[i]) / total, arc)
    band = np.exp(-0.5 * (best / sigma_px) ** 2)
    along = np.clip((arc - fade_from) / (1.0 - fade_from), 0.0, 1.0)
    along = along * along * (3.0 - 2.0 * along)
    return (band * along).astype(np.float32), arc.astype(np.float32)


def bilinear_remap(image: np.ndarray, dx: np.ndarray, dy: np.ndarray) -> np.ndarray:
    h, w = image.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sx = xx + dx
    sy = yy + dy
    x0 = np.floor(sx).astype(np.int32)
    y0 = np.floor(sy).astype(np.int32)
    x1 = x0 + 1
    y1 = y0 + 1
    x0 = np.clip(x0, 0, w - 1); x1 = np.clip(x1, 0, w - 1)
    y0 = np.clip(y0, 0, h - 1); y1 = np.clip(y1, 0, h - 1)
    wx = np.clip(sx - np.floor(sx), 0.0, 1.0)[..., None]
    wy = np.clip(sy - np.floor(sy), 0.0, 1.0)[..., None]
    return (
        image[y0, x0].astype(np.float32) * (1 - wx) * (1 - wy)
        + image[y0, x1].astype(np.float32) * wx * (1 - wy)
        + image[y1, x0].astype(np.float32) * (1 - wx) * wy
        + image[y1, x1].astype(np.float32) * wx * wy
    ).round().clip(0, 255).astype(np.uint8)


def make_frames(base: Image.Image, spec: dict) -> list[Image.Image]:
    size = base.size
    x, y = normalized_grid(size)
    h, w = size[1], size[0]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    img = np.asarray(base)
    frames = []
    for i in range(spec["frames"]):
        phase = 2.0 * np.pi * i / spec["frames"]
        # 吸气从静息 0 平滑到最大膨胀，再呼回；首尾相位连续。
        breath = 0.5 - 0.5 * np.cos(phase)
        dy = np.zeros((h, w), dtype=np.float32)
        dx = np.zeros((h, w), dtype=np.float32)
        if "breath" in spec:
            b = spec["breath"]
            m = smooth_ellipse(x, y, b["cx"], b["cy"], b["rx"], b["ry"])
            # 以身体下缘附近为支点竖向扩张；只抬上身，支点与接触处基本不动。
            dy += -b["amount"] * breath * (yy - b["pivot_y"] * h) * m
        if "tail" in spec:
            t = spec["tail"]
            m, _ = polyline_band(x, y, t["points"], t.get("sigma_px", 24.0), t.get("fade_from", 0.28))
            # 尾尖左右轻摆；相位与呼吸略错开，避免机械同步。
            dx += t["amount"] * np.sin(phase - t.get("phase_lag", 0.6)) * m
        frames.append(Image.fromarray(bilinear_remap(img, dx, dy)))
    return frames


def save_loop(frames: list[Image.Image], stem: str, fps: int) -> None:
    duration_ms = int(round(1000 / fps))
    frames[0].save(loop_path(stem), save_all=True, append_images=frames[1:],
                   duration=duration_ms, loop=0, quality=88, method=6)


def contact_sheet(frames: list[Image.Image], title: str, out: Path) -> None:
    indexes = [0, len(frames) // 4, len(frames) // 2, 3 * len(frames) // 4]
    w, h = frames[0].size
    cell = (w // 2, h // 2)
    sheet = Image.new("RGB", (cell[0] * len(indexes), cell[1] + 34), "white")
    from PIL import ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 18, index=2)
    except OSError:
        font = ImageFont.load_default()
    draw = ImageDraw.Draw(sheet)
    for j, idx in enumerate(indexes):
        thumb = frames[idx].resize(cell, Image.Resampling.LANCZOS)
        sheet.paste(thumb, (j * cell[0], 0))
        draw.text((j * cell[0] + 8, cell[1] + 6), f"{title} · {idx / len(frames):.0%}", fill=(35, 35, 35), font=font)
    sheet.save(out, quality=90)


def detail_sheet(frames: list[Image.Image], title: str, crop: tuple[int, int, int, int], out: Path) -> None:
    from PIL import ImageDraw, ImageFont
    a = frames[0].convert("RGB").crop(crop)
    b = frames[len(frames) // 2].convert("RGB").crop(crop)
    scale = 2
    a = a.resize((a.width * scale, a.height * scale), Image.Resampling.LANCZOS)
    b = b.resize((b.width * scale, b.height * scale), Image.Resampling.LANCZOS)
    sheet = Image.new("RGB", (a.width * 2, a.height + 34), "white")
    sheet.paste(a, (0, 0)); sheet.paste(b, (a.width, 0))
    try:
        font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 18, index=2)
    except OSError:
        font = ImageFont.load_default()
    draw = ImageDraw.Draw(sheet)
    draw.text((8, a.height + 6), f"{title} · 静息 0%", fill=(35, 35, 35), font=font)
    draw.text((a.width + 8, a.height + 6), f"{title} · 吸气峰值 50%", fill=(35, 35, 35), font=font)
    sheet.save(out, quality=90)


def main() -> None:
    specs = {
        "pudding": {
            "source": SOURCES["pudding"],
            "crop": (150, 150, 2200, 1690),
            "size": (820, 616),
            "frames": 30, "fps": 10,
            "stem": "xiaole-pudding-sleep-breath-v1",
            "title": "布丁 睡眠呼吸",
            "breath": {"cx": 0.46, "cy": 0.37, "rx": 0.14, "ry": 0.11, "pivot_y": 0.60, "amount": 0.020},
            "detail_crop": (300, 150, 700, 480),
        },
        "cookie": {
            "source": SOURCES["cookie"],
            "crop": (0, 0, 1900, 1760),
            "size": (760, 704),
            "frames": 30, "fps": 10,
            "stem": "xiaole-cookie-chair-breath-tail-v1",
            "title": "曲奇 椅憩呼吸与尾尖轻摆",
            "breath": {"cx": 0.72, "cy": 0.44, "rx": 0.13, "ry": 0.13, "pivot_y": 0.64, "amount": 0.018},
            "tail": {"points": [(0.78, 0.62), (0.72, 0.70), (0.64, 0.78), (0.56, 0.85), (0.47, 0.89)],
                     "sigma_px": 24.0, "fade_from": 0.30, "amount": 7.0, "phase_lag": 0.6},
            "detail_crop": (250, 170, 650, 610),
        },
    }
    report = {"method": "single-layer local warp previs; not layered/bound/Live2D", "loops": []}
    for name, spec in specs.items():
        base = prepare(spec["source"], spec["crop"], spec["size"])
        frames = make_frames(base, spec)
        save_loop(frames, spec["stem"], spec["fps"])
        contact_sheet(frames, spec["title"], HERE / f"{spec['stem']}-contact.webp")
        detail_sheet(frames, spec["title"], spec["detail_crop"], HERE / f"{spec['stem']}-detail.webp")
        report["loops"].append({
            "name": name,
            "stem": spec["stem"],
            "source": str(spec["source"].relative_to(REPO)),
            "source_sha256": sha256(spec["source"]),
            "crop": spec["crop"],
            "size": spec["size"],
            "frames": spec["frames"],
            "fps": spec["fps"],
            "duration_ms": round(1000 * spec["frames"] / spec["fps"]),
            "loop": True,
            "breath": spec.get("breath"),
            "tail": spec.get("tail"),
            "detail_crop": spec.get("detail_crop"),
        })
    (HERE / "previs.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
