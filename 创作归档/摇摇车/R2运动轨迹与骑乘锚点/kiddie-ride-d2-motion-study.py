"""导出无声联动校样。所有机构帧复用 R2 几何。"""

import argparse
import json
from math import degrees, dist, radians, tau
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
GEOMETRY = HERE.parents[2] / "技术资料/结构参考/摇摇车/R2结构与关节校核"
R2 = runpy.run_path(str(GEOMETRY / "kiddie-ride-d2-perspective.py"))
SOLVE, BODY = R2["R2"]["solve"], R2["R2"]["body"]
A, O = R2["R2"]["A"], R2["R2"]["O"]
PERIOD = 2.4
FPS = 10
FRAMES_PER_STAGE = round(PERIOD * FPS)
FRAME_COUNT = 3 * FRAMES_PER_STAGE
SIZE = (460, 375)
CONTACTS = {
    "grip_left": (1.55, -.39, 1.52),
    "grip_right": (1.55, .39, 1.52),
    "foot_left": (2.20, -.26, .94),
    "foot_right": (2.20, .26, .94),
    "seat": (3.22, 0., 1.02),
}


def ramp_integral(progress):
    return progress**3 - .5 * progress**4


def crank(frame):
    interval = min(frame // FRAMES_PER_STAGE, 2)
    progress = frame / FRAMES_PER_STAGE - interval
    if interval == 0:
        turns = ramp_integral(progress)
    elif interval == 1:
        turns = .5 + progress
    else:
        turns = 1.5 + progress - ramp_integral(progress)
    return radians(30) + turns * tau


def project(point):
    return R2["project"](point, SIZE, "side")[:2]


def pose_at(frame):
    phi = crank(frame)
    p, q, angle = SOLVE(phi)
    points = {name: BODY(*position, angle) for name, position in CONTACTS.items()}
    assert abs(dist(p, q) - R2["R2"]["ROD"]) < 1e-10
    for name, point in points.items():
        assert abs(dist(point, A) - dist(CONTACTS[name], (0., 0., 0.))) < 1e-10
    return p, q, phi, angle, points


def draw_frame(p, q, angle, contacts):
    image = R2["raster"](R2["make_scene"]((p, q, angle), "side"), SIZE, "side")
    pen = ImageDraw.Draw(image)
    grip, foot, seat = (project(contacts[n]) for n in ("grip_left", "foot_left", "seat"))
    hip = project(BODY(3.25, 0., 1.22, angle))
    chest = project(BODY(2.90, 0., 1.83, angle))
    elbow = project(BODY(2.22, 0., 1.54, angle))
    knee = project(BODY(2.41, 0., 1.32, angle))
    head = project(BODY(2.84, 0., 2.08, angle))
    wheel_base = project(BODY(1.48, 0., .94, angle))
    seat_base = project(BODY(3.22, 0., .94, angle))
    pen.line((wheel_base, grip), fill="#168875", width=3)
    pen.ellipse((grip[0]-6, grip[1]-6, grip[0]+6, grip[1]+6),
                outline="#168875", width=2)
    pen.line((seat_base, seat), fill="#168875", width=5)
    color = "#345362"
    pen.line([grip, elbow, chest, hip, knee, foot], fill=color, width=3, joint="curve")
    pen.line((hip, seat), fill=color, width=3)
    pen.ellipse((head[0]-8, head[1]-8, head[0]+8, head[1]+8), outline=color, width=2)
    for x, y in (grip, foot, seat):
        pen.ellipse((x-3, y-3, x+3, y+3), fill="#dc8262", outline=color)
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    samples = list(map(pose_at, range(FRAME_COUNT + 1)))
    for left, right in ((0, FRAME_COUNT), (FRAMES_PER_STAGE, 2 * FRAMES_PER_STAGE)):
        for index in (0, 1):
            assert dist(samples[left][index], samples[right][index]) < 1e-10
        assert abs(samples[left][3] - samples[right][3]) < 1e-10
    frames = [draw_frame(p, q, angle, contacts) for p, q, _, angle, contacts in samples]
    cues = [{"t": i / FPS, "phase_deg": degrees(phi), "body_pitch_deg": degrees(angle),
             "P": p, "Q": q, "contacts": contacts}
            for i, (p, q, phi, angle, contacts) in enumerate(samples)]
    args.output.mkdir(parents=True, exist_ok=False)
    prefix = args.output / "kiddie-ride-d2-motion-study"
    frames[0].save(prefix.with_suffix(".gif"), save_all=True, append_images=frames[1:],
                   duration=[750] + [100] * (FRAME_COUNT - 1) + [750], loop=0, optimize=True)
    record = {"fps": FPS, "steady_period_s": PERIOD, "stages_s": [0, 2.4, 4.8, 7.2],
              "fixed_A": A, "fixed_O": O, "rod_length": R2["R2"]["ROD"],
              "contact_locations_body_local": CONTACTS, "frames": cues}
    prefix.with_suffix(".json").write_text(json.dumps(record, indent=2) + chr(10),
                                           encoding="utf-8", newline=chr(10))
    sheet = Image.new("RGB", (SIZE[0], SIZE[1] * 3), "white")
    for index, phase in enumerate(FRAMES_PER_STAGE + i * FRAMES_PER_STAGE // 4 for i in range(3)):
        sheet.paste(frames[phase], (0, index * SIZE[1]))
    sheet.save(prefix.with_suffix(".png"))


if __name__ == "__main__":
    main()
