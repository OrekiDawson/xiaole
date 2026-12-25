"""从新版成图的读点生成同画幅的接触标定与 R2 轨迹。"""

import hashlib
import json
from math import degrees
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
DRIVE_MARKS = {"O": (1250, 1781), "P": (1282, 1767), "Q": (1252, 1634)}
DRIVE_CROP = (930, 1470, 1525, 1885)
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
    image_points = np.array((FIXED["front_pivot"], *DRIVE_MARKS.values()))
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


def drive_reference(geometry, motion, matrix):
    transform = np.array(matrix)
    first = motion["frames"][0]

    def pose(p, q, pitch):
        points = {}
        for name, point in (("P", p), ("Q", q)):
            delta = (np.array(point) - first[name])[[0, 2]]
            points[name] = np.round(DRIVE_MARKS[name] + delta @ transform, 3).tolist()
        return dict(pitch_deg=round(pitch, 6), **points)

    # R2 极位由原几何脚本求取，与时序的 12 fps 取样分别记录。
    low, high = geometry["verify"]()
    extremes = {
        "lowest": pose(low[0], low[1], degrees(low[2])),
        "reference": pose(first["P"], first["Q"], first["body_pitch_deg"]),
        "highest": pose(high[0], high[1], degrees(high[2])),
    }
    assert extremes["lowest"]["pitch_deg"] < 0 < extremes["highest"]["pitch_deg"]
    assert extremes["highest"]["Q"][1] < extremes["lowest"]["Q"][1]
    frames = [dict(t=f["t"], **pose(f["P"], f["Q"], f["body_pitch_deg"])) for f in motion["frames"]]
    for start, end in ((0, 72), (24, 48)):
        assert all(frames[start][key] == frames[end][key] for key in ("P", "Q", "pitch_deg"))
    return dict(coordinate_space="gouache_full_image_px", O=DRIVE_MARKS["O"],
                extremes=extremes, frames=frames)


def drive_preview(art, drive):
    base = art.crop(DRIVE_CROP).convert("RGB")
    width, height = base.size
    header = 35
    result = Image.new("RGB", (width, 3 * (height + header)), "#f7efdf")
    pen = ImageDraw.Draw(result)
    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 18)
    labels = {"lowest": "车尾最低", "reference": "成图参考相位", "highest": "车尾最高"}
    offsets = {"O": (-24, 0), "P": (8, -2), "Q": (-23, -20)}
    for index, (key, current) in enumerate(drive["extremes"].items()):
        top = index * (height + header)
        result.paste(base, (0, top + header))
        pen.text((10, top + 5), f"{labels[key]}  {current['pitch_deg']:+.2f}°  /  R2 轴销投影",
                 fill="#263c39", font=font)
        markers = {"O": drive["O"], "P": current["P"], "Q": current["Q"]}
        points = {name: (x - DRIVE_CROP[0], y - DRIVE_CROP[1] + top + header)
                  for name, (x, y) in markers.items()}
        for start, end, color in (("O", "P", "#ffd276"), ("P", "Q", "#baf6e1")):
            pen.line((points[start], points[end]), width=6, fill="#202c36")
            pen.line((points[start], points[end]), width=3, fill=color)
        for name, (x, y) in points.items():
            pen.ellipse((x - 4, y - 4, x + 4, y + 4), fill="#f7fbff", outline="#202c36")
            dx, dy = offsets[name]
            pen.text((x + dx, y + dy), name, fill="#f7fbff", font=font,
                     stroke_width=2, stroke_fill="#202c36")
    return result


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
        drive = drive_reference(geometry, motion, matrix)
        drive_preview(source, drive).save(HERE / "review/kiddie-ride-gouache-drive-extremes.png")
    drive.update(canvas=canvas, source_sha256=digest(BASE), motion_sha256=digest(MOTION),
                 geometry_sha256=digest(GEOMETRY), fps=motion["fps"])
    (HERE / "kiddie-ride-gouache-drive.json").write_text(
        json.dumps(drive, indent=2) + "\n", encoding="utf-8", newline="\n")
    record = dict(canvas=canvas, source_sha256=digest(BASE), motion_sha256=digest(MOTION),
                  fixed=FIXED, fit_xz_to_image=matrix, fit_residual_pixels=residual,
                  fps=motion["fps"], frames=frames)
    (HERE / f"{PREFIX}.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
