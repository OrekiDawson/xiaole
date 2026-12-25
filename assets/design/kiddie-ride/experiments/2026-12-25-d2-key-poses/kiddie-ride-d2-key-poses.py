"""绘制 D2 投币至离开的无声关键姿态校样。"""

import json
from math import degrees, radians
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
R2 = runpy.run_path(str(HERE.parent / "2026-12-25-d2-geometry" / "kiddie-ride-d2-r2-geometry.py"))
INK = "#294855"
BOOTH = (222, 189)
BUTTON = (252, 191)
GRIP_LEFT, GRIP_RIGHT = (305, 127), (322, 119)
SEAT = (386, 145)
FOOT_LEFT, FOOT_RIGHT = (347, 171), (365, 171)
PIVOT = (294, 182)


def xy(point):
    return " ".join(map(str, point))


def path(points, color, width):
    return f'<polyline points="{" ".join(",".join(map(str, p)) for p in points)}" fill="none" stroke="{color}" stroke-width="{width}"/>'


def point(position, color, radius=4):
    x, y = position
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}" stroke="{INK}" stroke-width="1.2"/>'


def route(points, color, width):
    return path(points, INK, width + 3) + path(points, color, width)


def body(head, shoulder, hip, arms, legs, face="attentive"):
    x, y = head
    sx, sy = shoulder
    hx, hy = hip
    parts = [route((hip, *leg), "#475774", 13) for leg in legs]
    parts += [route(((shoe[0] - 9, shoe[1]), shoe, (shoe[0] + 5, shoe[1])), "#9cd8d6", 8)
              for _, shoe in legs]
    parts.append(f'<path fill="#416d97" stroke="{INK}" stroke-width="2.5" d="M{sx-15} {sy} Q{sx} {sy-7} {sx+15} {sy+2} L{hx+12} {hy+7} Q{hx} {hy+12} {hx-13} {hy+6} Z"/>')
    parts.append(route(((x, y + 13), (sx, sy + 3)), "#e6ad8e", 8))
    for ax, (elbow, hand) in zip((-11, 11), arms, strict=True):
        parts.append(route(((sx + ax, sy + 4), elbow, hand), "#f5edda", 12))
        parts.append(point(hand, "#f3bc98", 6))
    parts.append(f'<g transform="translate({x} {y})"><ellipse cx="0" cy="0" rx="18" ry="19" fill="#f3bc98" stroke="{INK}" stroke-width="2.4"/><path fill="#413937" d="M-17 4C-23 -10 -13 -21 -4 -21Q1 -26 4 -22C18 -23 23 -5 17 4L11 -4 9 -12 4 -8 2 -13 -10 -7 -15 2Z"/>')
    parts.append('<circle cx="-6" cy="1" r="1.7" fill="#513f38"/><circle cx="6" cy="1" r="1.7" fill="#513f38"/>')
    mouth = "M-4 9Q1 14 7 7" if face == "smile" else "M-4 8Q1 10 5 8"
    parts.append(f'<path d="{mouth}" stroke="#995045" stroke-width="1.9" fill="none"/></g>')
    return "".join(parts)


def fixed_base(lit):
    fill = "#f7cd70" if lit else "#ceb478"
    return f'''<path d="M204 177H470L484 207Q482 214 469 214H200Q188 214 192 205Z" fill="#387a79" stroke="{INK}" stroke-width="2.5"/>
<path d="M206 214v7h22v-7m218 0v7h22v-7" fill="#36555e" stroke="{INK}" stroke-width="2"/>
<rect x="215" y="182" width="14" height="22" rx="3" fill="#c3cecb" stroke="{INK}" stroke-width="2"/><path d="M222 186v6" stroke="{INK}" stroke-width="2.8"/>
<circle cx="252" cy="191" r="7" fill="{fill}" stroke="{INK}" stroke-width="2"/><rect x="264" y="186" width="19" height="8" rx="4" fill="{fill}"/>'''


def shell(lit):
    warm = "#ffd884" if lit else "#e3ba73"
    return f'''<path d="M229 141Q226 114 250 101Q268 88 293 96Q312 101 321 123L341 132H397Q414 125 430 129L442 114Q447 99 449 87Q457 73 467 79Q457 98 460 104Q472 91 489 91Q494 103 474 116L461 135Q466 164 442 176H255Q232 174 229 141Z" fill="#81c3b8" stroke="{INK}" stroke-width="3"/>
<path d="M249 155Q275 149 291 159T336 164T386 156T441 154" stroke="#f5e4bd" stroke-width="8" fill="none"/>
<path d="M229 145Q225 126 241 124L280 123Q299 122 305 143L307 168Q282 177 247 173Q231 169 229 145Z" fill="#4faaa1" stroke="{INK}" stroke-width="2.5"/>
<path d="M343 170H384M382 146h31l4-12" fill="none" stroke="#2d6470" stroke-width="5"/>
<circle cx="247" cy="148" r="9" fill="{warm}" stroke="{INK}" stroke-width="2"/>
<path d="M315 139L313 129" stroke="#b36a52" stroke-width="5"/><ellipse cx="314" cy="124" rx="14" ry="7" fill="none" stroke="#a35143" stroke-width="4"/>'''


def phase_angle(deg):
    return -degrees(R2["solve"](radians(deg))[2])


RIDING = ((352, 79), (356, 104), SEAT,
          (((333, 116), GRIP_LEFT), ((335, 108), GRIP_RIGHT)),
          (((361, 145), FOOT_LEFT), ((372, 151), FOOT_RIGHT)))
POSES = [
    ("投币", "站在底座外，指尖把硬币送进固定投币口", 30, False, False,
     ((152, 116), (165, 137), (158, 174),
      (((160, 158), (155, 175)), ((186, 172), BOOTH)),
      (((146, 196), (140, 224)), ((174, 196), (183, 224))))),
    ("启动", "手按底座按钮，双脚仍落地，曲柄保持静止", 30, False, False,
     ((191, 129), (199, 150), (181, 182),
      (((180, 172), (178, 184)), ((219, 176), BUTTON)),
      (((167, 207), (162, 224)), ((191, 201), (199, 224))))),
    ("坐稳", "确认双手握轮、双脚踩踏板，再进入运动段", 30, True, True, RIDING),
    ("摇摆", "座椅、握轮点与踏板随车身一起俯仰", 210, True, True, RIDING),
    ("停稳", "曲柄回到起始相位，双手暂留在方向盘", 30, True, False, RIDING),
    ("离开", "停稳后下车，双脚落地，再回头挥手", 30, False, False,
     ((167, 115), (154, 139), (142, 178),
      (((132, 159), (123, 182)), ((170, 136), (191, 119))),
      (((126, 199), (106, 224)), ((156, 201), (163, 224))))),
]


def frame(pose, index):
    title, note, phi, riding, lit, skeleton = pose
    col, row = index % 2, index // 2
    x, y = 30 + col * 535, 108 + row * 299
    angle = phase_angle(phi)
    child = body(*skeleton, face="smile" if index >= 2 else "attentive")
    vehicle = shell(lit)
    target = ""
    if index == 0:
        target = f'<ellipse cx="{BOOTH[0]+4}" cy="{BOOTH[1]}" rx="2.5" ry="5" fill="#dce4de" stroke="{INK}"/>'
    else:
        for anchor in (GRIP_LEFT, GRIP_RIGHT, FOOT_LEFT, FOOT_RIGHT):
            if riding:
                vehicle += point(anchor, "#efb680", 2.5)
    if riding:
        vehicle += child
        child = ""
    return (f'<g transform="translate({x} {y})"><rect width="520" height="282" rx="14" fill="#f8f5eb"/>'
            f'<text x="25" y="34" class="pose">{title}</text>'
            f'<path d="M24 230H494" stroke="#bec9bc" stroke-width="1.5" stroke-dasharray="3 7"/>'
            f'{fixed_base(lit)}<g transform="rotate({angle:.5f} {xy(PIVOT)})">{vehicle}</g>'
            f'{child}{target}<text x="25" y="259" class="note">{note}</text></g>')


def main():
    assert POSES[0][-1][3][1][1] == BOOTH
    assert POSES[1][-1][3][1][1] == BUTTON
    assert all(pose[-1][3][0][1] == GRIP_LEFT and pose[-1][3][1][1] == GRIP_RIGHT
               and pose[-1][4][0][1] == FOOT_LEFT and pose[-1][4][1][1] == FOOT_RIGHT
               for pose in POSES if pose[3])
    canvas = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="1020" viewBox="0 0 1120 1020">
<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif;fill:#273e46}.pose{font-size:21px;font-weight:bold}.note{font-size:15px}</style>
<rect width="1120" height="1020" fill="#e7efea"/>
<text x="30" y="45" font-size="32" font-weight="bold">小鲸童坐摇摇车</text>
<text x="30" y="77" font-size="17">关键姿态与接触点校样</text>
<g stroke-linecap="round" stroke-linejoin="round">''']
    for index, pose in enumerate(POSES):
        canvas.append(frame(pose, index))
    canvas.append("</g></svg>")
    (HERE / "kiddie-ride-d2-key-poses.svg").write_text(chr(10).join(canvas) + chr(10),
                                                     encoding="utf-8", newline=chr(10))
    record = {"canvas_panel": [520, 282], "coordinate_space": "panel_svg_units",
              "pivot": PIVOT, "fixed_coin_slot": BOOTH, "fixed_start_button": BUTTON,
              "vehicle_grip": [GRIP_LEFT, GRIP_RIGHT], "vehicle_footrest": [FOOT_LEFT, FOOT_RIGHT],
              "vehicle_seat": SEAT,
              "poses": [{"name": title, "description": note, "crank_phase_deg": phi,
                         "body_rotation_svg_deg": phase_angle(phi), "body_follows_vehicle": riding,
                         "lamps_on": lit, "head": body_points[0], "shoulders": body_points[1],
                         "pelvis": body_points[2], "elbows_and_hands": body_points[3],
                         "knees_and_feet": body_points[4]}
                        for title, note, phi, riding, lit, body_points in POSES]}
    (HERE / "kiddie-ride-d2-key-poses.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8", newline=chr(10))


if __name__ == "__main__":
    main()
