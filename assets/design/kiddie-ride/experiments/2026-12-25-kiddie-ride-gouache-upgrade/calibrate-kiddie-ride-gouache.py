"""从新版成图的读点生成同画幅的接触标定与 R2 轨迹。"""

import hashlib
import json
from pathlib import Path
import runpy

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
BASE = HERE / "review/kiddie-ride-gouache-ride-01-full.png"
MOTION = HERE.parent / "2026-12-25-d2-motion-study/review/kiddie-ride-d2-motion-study.json"
GEOMETRY = HERE.parent / "2026-12-25-d2-geometry/kiddie-ride-d2-r2-geometry.py"
PREFIX = "kiddie-ride-gouache-contacts"
FIXED = {"front_pivot": (690, 1761), "coin_slot": (474, 2016), "start_button": (627, 2028)}
BODY = {
    "grip_screen_left": ((652, 777), "grip_left"),
    "grip_screen_right": ((855, 859), "grip_right"),
    "foot_screen_left_partial": ((748, 1326), "foot_left"),
    "foot_screen_right": ((856, 1370), "foot_right"),
    "seat_estimate": ((1128, 1105), "seat"),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def motion_frame_map(geometry, motion):
    # 用成图可见的前轴中点、盘心、偏心销和 Q 横销中点，拟合 X/Z 位移。
    # 左右接触点的 Y 各自固定，俯仰时只投影相对首帧的 X/Z 变化。
    first = motion["frames"][0]
    image_points = np.array((FIXED["front_pivot"], (1250, 1781), (1282, 1767), (1252, 1634)))
    world = np.array((geometry["A"], geometry["O"], first["P"], first["Q"]))[:, [0, 2]]
    world_delta = world - world[0]
    image_delta = image_points - image_points[0]
    transform, *_ = np.linalg.lstsq(world_delta, image_delta, rcond=None)
    error = np.linalg.norm(world_delta @ transform - image_delta, axis=1)
    frames = []
    for frame in motion["frames"]:
        contacts = {}
        for name, (origin, key) in BODY.items():
            change = np.array(frame["contacts"][key]) - first["contacts"][key]
            contacts[name] = np.round(origin + change[[0, 2]] @ transform, 3).tolist()
        frames.append(dict(t=frame["t"], pitch_deg=frame["body_pitch_deg"], contacts=contacts))
    return transform.tolist(), np.round(error, 3).tolist(), frames


def preview(image):
    scale = .45
    image = image.resize(tuple(round(n * scale) for n in image.size), Image.Resampling.LANCZOS)
    pen = ImageDraw.Draw(image)
    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 17)
    points = [*FIXED.values(), *(point for point, _ in BODY.values())]
    labels = ("前轴", "投币口", "启动按钮", "左握点", "右握点", "远脚（部分遮挡）", "近脚", "座点（估计）")
    offsets = ((-75, 36), (-105, 37), (30, 19), (-80, -40), (64, -37),
               (-165, 12), (58, 29), (72, -25))
    for i, ((x, y), (dx, dy), label) in enumerate(zip(points, offsets, labels, strict=True)):
        x, y = x * scale, y * scale
        ink = "#ffebb4" if i < 3 else "#d5f7e3"
        target = (x + dx, y + dy)
        edge = (target[0] + (pen.textlength(label, font=font) if dx < 0 else 0), target[1])
        pen.line(((x, y), edge), fill="#25464d", width=4)
        pen.line(((x, y), edge), fill=ink, width=2)
        pen.ellipse((x-4, y-4, x+4, y+4), fill=ink, outline="#25464d")
        pen.text((target[0], target[1] - 10), label, fill=ink, stroke_width=2, stroke_fill="#25464d", font=font)
    return image


def main():
    geometry = runpy.run_path(str(GEOMETRY))
    motion = json.loads(MOTION.read_text(encoding="utf-8"))
    matrix, residual, frames = motion_frame_map(geometry, motion)
    assert len(frames) == 73
    assert frames[0]["contacts"] == frames[-1]["contacts"]
    assert frames[24]["contacts"] == frames[48]["contacts"]
    with Image.open(BASE) as source:
        canvas = source.size
        points = [xy for frame in frames for xy in frame["contacts"].values()]
        assert all(0 <= x < canvas[0] and 0 <= y < canvas[1] for x, y in points)
        preview(source.convert("RGB")).save(HERE / f"{PREFIX}.png")
    record = dict(canvas=canvas, source_sha256=digest(BASE), motion_sha256=digest(MOTION),
                  fixed=FIXED, fit_xz_to_image=matrix, fit_residual_pixels=residual,
                  fps=motion["fps"], frames=frames)
    (HERE / f"{PREFIX}.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
