"""把 D2 成图的接触点与 R2 运动坐标对齐。"""

import hashlib
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REAR = HERE.parent
PREFIX = "kiddie-ride-d2-contact-calibration"
BASE = REAR / "closed-bay/review/kiddie-ride-d2-rear-paint-full.png"
MOTION = REAR.parent / "2026-12-25-d2-motion-study/review/kiddie-ride-d2-motion-study.json"
FIXED = {"front_axle_center": (838, 1489), "coin_slot": (566, 1693), "start_button": (718, 1734)}
# 名称按画面左右排列。座点被乘员遮挡，只能估计。
BODY = {
    "grip_screen_left": ((700, 600), "grip_left"),
    "grip_screen_right": ((947, 668), "grip_right"),
    "foot_screen_left": ((843, 1148), "foot_left"),
    "foot_screen_right": ((1002, 1164), "foot_right"),
    "seat_estimate": ((1187, 918), "seat"),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def project_frames(motion, project):
    reference = motion[0]["contacts"]
    rows = []
    for frame in motion:
        contacts = {}
        for name, ((u, v), source) in BODY.items():
            x0, y0 = project(reference[source])
            x, y = project(frame["contacts"][source])
            contacts[name] = [round(u + x - x0, 3), round(v + y - y0, 3)]
        rows.append(dict(t=frame["t"], phase_deg=frame["phase_deg"],
                         pitch_deg=frame["body_pitch_deg"], contacts=contacts))
    return rows


def draw_preview(im):
    scale = .50
    figure = im.resize((round(im.width * scale), round(im.height * scale)), Image.Resampling.LANCZOS)
    pen = ImageDraw.Draw(figure)
    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 19)
    points = [*FIXED.values(), *(point for point, _ in BODY.values())]
    labels = ("前轴", "投币口", "启动按钮", "画面左手", "画面右手", "画面左脚", "画面右脚", "座点（估计）")
    offsets = ((-78, 47), (-105, 40), (38, 29), (-143, -35), (68, -46),
               (-140, 26), (55, 27), (114, -34))
    for i, ((x, y), (dx, dy), label) in enumerate(zip(points, offsets, labels, strict=True)):
        x, y = x * scale, y * scale
        color = "#fbe5a6" if i < len(FIXED) else "#d3ffea"
        tx, ty = x + dx, y + dy
        end_x = tx + pen.textlength(label, font=font) if dx < 0 else tx
        pen.line((x, y, end_x, ty), fill="#284851", width=4)
        pen.line((x, y, end_x, ty), fill=color, width=2)
        pen.ellipse((x - 5, y - 5, x + 5, y + 5), fill=color, outline="#284851", width=2)
        pen.text((tx, ty - 12), label, font=font, fill=color, stroke_width=2, stroke_fill="#284851")
    return figure


def main():
    project = runpy.run_path(str(REAR / "kiddie-ride-d2-rear-paint.py"))["project"]
    motion = json.loads(MOTION.read_text(encoding="utf-8"))
    frames = project_frames(motion["frames"], project)
    assert len(frames) == 73
    assert frames[0]["contacts"] == {key: list(point) for key, (point, _) in BODY.items()}
    assert frames[0]["contacts"] == frames[-1]["contacts"]
    assert frames[24]["contacts"] == frames[48]["contacts"]
    with Image.open(BASE) as source:
        canvas = source.size
        assert all(0 <= x < canvas[0] and 0 <= y < canvas[1] for frame in frames
                   for x, y in frame["contacts"].values())
        draw_preview(source.convert("RGB")).save(HERE / f"{PREFIX}.png")
    metadata = dict(canvas=canvas, source_sha256=digest(BASE), motion_sha256=digest(MOTION),
                    fps=motion["fps"], reference_phase_deg=30, fixed=FIXED, frames=frames)
    (HERE / f"{PREFIX}.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
