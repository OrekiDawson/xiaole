"""小鲸童蹦床场景：比例参考与连续弹跳动作示意。

只使用 Pillow。输出：
  trampoline-scale-reference.png  正面比例与部件参考（cm）
  trampoline-motion-guide.gif     1.2 s 连续弹跳动作示意（正面）
  trampoline-motion-phases.png    六个关键相位对照
  trampoline-motion-params.json   动作参数

示意内容不是最终美术稿；角色、衣料、围网和跳布以 GPT 美术与后续分层为准。
"""

import json
from math import cos, exp, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

# 尺寸（厘米）。
MAT_RIM = 45.0
MAT_RADIUS = 55.0
FRAME_RADIUS = 76.0
PADDING_RADIUS = 69.0
NET_HEIGHT = 180.0
NET_TOP = MAT_RIM + NET_HEIGHT
CHILD_HEIGHT = 140.0
JUMP_HEIGHT = 35.0
MAT_SAG = 10.0

# 动作（秒）。
LOOP = 1.2
T_LIFT = 0.22
FLIGHT = 0.534
T_LAND = T_LIFT + FLIGHT
T_PUSH = T_LIFT
T_COMPRESS = LOOP - T_LAND

PALETTE = {
    "paper": "#F7EFDF",
    "ink": "#263A40",
    "sub": "#6F6152",
    "frame": "#3F7FA6",
    "frame_dark": "#2C5F80",
    "net": "#8FB7C8",
    "padding": "#F4ECDE",
    "padding_edge": "#3F7FA6",
    "mat": "#4E9A95",
    "mat_dark": "#3A807C",
    "leg": "#F1E9DB",
    "shadow": "#E0D8CB",
    "skin": "#E8AE8F",
    "hair": "#26323A",
    "jacket": "#3D7FB5",
    "jacket_white": "#F3EFE7",
    "shorts": "#20365A",
    "sock": "#F4F1E9",
    "sock_band": "#2F5F96",
    "shoe": "#2F5F96",
    "shoe_white": "#F4F1E9",
    "whale": "#2F7F8E",
}


def font(size):
    try:
        return ImageFont.truetype(FONT, size, index=2)
    except OSError:
        return ImageFont.load_default()


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def mat_sag(t):
    """跳布中心下沉量（cm，正为向下）。"""
    if t < T_LIFT:
        return MAT_SAG * (1 - smooth(t / T_LIFT))
    if t < T_LAND:
        dt = t - T_LIFT
        return -4.0 * exp(-5.0 * dt) * sin(2 * pi * dt / 0.35)
    return MAT_SAG * smooth((t - T_LAND) / T_COMPRESS)


def feet_z(t):
    t = t % LOOP
    if t < T_LIFT:
        return MAT_RIM - mat_sag(t)
    if t < T_LAND:
        u = (t - T_LIFT) / FLIGHT
        return MAT_RIM + 4 * JUMP_HEIGHT * u * (1 - u)
    return MAT_RIM - mat_sag(t)


def hip_height(t):
    t = t % LOOP
    if t < T_LIFT:
        return 52 + 22 * smooth(t / T_LIFT)
    if t < T_LAND:
        u = (t - T_LIFT) / FLIGHT
        return 74 - 4 * sin(pi * u)
    return 74 - 22 * smooth((t - T_LAND) / T_COMPRESS)


def arm_angle(t):
    """手臂离开身体向外的角度（度，从自然下垂起算）。"""
    t = t % LOOP
    if t < T_LIFT:
        return 15 + 55 * smooth(t / T_LIFT)
    if t < T_LAND:
        u = (t - T_LIFT) / FLIGHT
        mid = T_LIFT + FLIGHT / 2
        if t < mid:
            return 70 + 10 * smooth((t - T_LIFT) / (FLIGHT / 2))
        return 80 - 25 * smooth((t - mid) / (FLIGHT / 2))
    return 55 - 40 * smooth((t - T_LAND) / T_COMPRESS)


def in_flight(t):
    t = t % LOOP
    return T_LIFT <= t < T_LAND


def head_top(t):
    return feet_z(t) + hip_height(t) + 14 + 4 + 36 + 14


def velocity(t, fn, dt=0.02):
    return (fn(t) - fn(t - dt)) / dt


def new_canvas(width, height, floor_y, scale, cx=0.0):
    image = Image.new("RGBA", (width, height), PALETTE["paper"])
    pen = ImageDraw.Draw(image)
    pen.font = font(14)

    def P(x, z):
        return (width / 2 + (x - cx) * scale, floor_y - z * scale)

    return image, pen, P


def ellipse(pen, P, x, z, rx, rz, **kwargs):
    x0, y0 = P(x - rx, z + rz)
    x1, y1 = P(x + rx, z - rz)
    pen.ellipse([x0, y0, x1, y1], **kwargs)


def rounded(pen, P, x0, x1, z0, z1, radius=2, **kwargs):
    a = P(x0, z1)
    b = P(x1, z0)
    pen.rounded_rectangle([a[0], a[1], b[0], b[1]], radius=radius, **kwargs)


def line(pen, P, pts, **kwargs):
    pen.line([P(x, z) for x, z in pts], **kwargs)


def draw_trampoline(pen, P, sag, *, net_front=True, layer=None):
    """画固定蹦床。layer='back' 画围网后层，'main' 画主体，'front' 画前网。"""
    if layer in (None, "back"):
        # 地面软影
        ellipse(pen, P, 0, 1.5, 90, 11, fill=PALETTE["shadow"])
        # 后侧网面
        for x in (-66, -44, -22, 0, 22, 44, 66):
            line(pen, P, [(x, 50), (x, NET_TOP)], fill="#C8DCE4", width=1)
        for z in (75, 105, 135, 165, 195, 218):
            ellipse(pen, P, 0, z, 73, 9, outline="#C8DCE4", width=1)
        # 支撑腿（正面可见四根，规格为 6 根）
        for x in (-66, -24, 24, 66):
            rounded(pen, P, x - 4, x + 4, 0, 50, radius=4, fill=PALETTE["leg"],
                    outline=PALETTE["frame"], width=2)
            rounded(pen, P, x - 7, x + 7, 0, 4, radius=3, fill=PALETTE["frame"])
        # 外框与弹簧护垫（厚环）
        ellipse(pen, P, 0, 46, FRAME_RADIUS, 12, fill=PALETTE["frame_dark"])
        ellipse(pen, P, 0, 46, FRAME_RADIUS - 2, 11, fill=PALETTE["frame"])
        ellipse(pen, P, 0, 47, PADDING_RADIUS, 10, fill=PALETTE["padding"],
                outline=PALETTE["frame"], width=2)
        ellipse(pen, P, 0, 46, MAT_RADIUS + 1, 6.5, fill=PALETTE["paper"])

    if layer in (None, "main"):
        # 弹性跳布（中心随动作下沉/回弹）
        xs = [-MAT_RADIUS + i * (2 * MAT_RADIUS / 20) for i in range(21)]
        top = [(x, MAT_RIM - sag * (1 - (x / MAT_RADIUS) ** 2)) for x in xs]
        bottom = [(x, z - 3.0) for x, z in reversed(top)]
        pts = [P(x, z) for x, z in top + bottom]
        pen.polygon(pts, fill=PALETTE["mat"], outline=PALETTE["mat_dark"])
        for x in (-36, -18, 0, 18, 36):
            z = MAT_RIM - sag * (1 - (x / MAT_RADIUS) ** 2)
            line(pen, P, [(x, z - 0.5), (x, z - 2.3)], fill=PALETTE["mat_dark"], width=1)
        # 跳布边缘的弹簧示意（在护垫下缘露出一点）
        for x in range(-66, 67, 8):
            line(pen, P, [(x, 44.5), (x + 2.5, 43.5)], fill="#C9CFD2", width=1)


def draw_net_front(overlay_pen, P, *, zipper_x=-48):
    """安全围网的前层（半透明）与拉链门示意。"""
    for x in (-66, -44, -22, 0, 22, 44, 66):
        line(overlay_pen, P, [(x, 50), (x, NET_TOP)], fill=(120, 160, 180, 90), width=1)
    for z in (75, 105, 135, 165, 195, 218):
        ellipse(overlay_pen, P, 0, z, 73, 9, outline=(120, 160, 180, 90), width=1)
    # 门拉链
    line(overlay_pen, P, [(zipper_x, 52), (zipper_x, 172)],
         fill=(55, 95, 125, 220), width=2)
    line(overlay_pen, P, [(zipper_x + 5, 52), (zipper_x + 5, 172)],
         fill=(200, 220, 228, 200), width=1)
    ellipse(overlay_pen, P, zipper_x + 2.5, 150, 3, 4, fill=(220, 170, 60, 230))


def draw_poles(pen, P):
    for x in (-74, -37, 37, 74):
        line(pen, P, [(x, 50), (x, NET_TOP)], fill=PALETTE["frame"], width=4)
    ellipse(pen, P, 0, NET_TOP, 74, 9, outline=PALETTE["frame"], width=4)
    ellipse(pen, P, 0, 50, 74, 9, outline=PALETTE["frame"], width=3)
    # 围网顶环的小鲸鱼尾装饰
    line(pen, P, [(72, NET_TOP + 1), (80, NET_TOP + 9)], fill=PALETTE["whale"], width=7)
    line(pen, P, [(80, NET_TOP + 9), (77, NET_TOP + 14)], fill=PALETTE["whale"], width=5)
    line(pen, P, [(80, NET_TOP + 9), (86, NET_TOP + 13)], fill=PALETTE["whale"], width=5)


def draw_child(pen, P, t, standing=False):
    if standing:
        feet = MAT_RIM
        hip_h = 72.0
        angle = 8.0
        sag = 0.0
        flight = False
    else:
        feet = feet_z(t)
        hip_h = hip_height(t)
        angle = arm_angle(t)
        sag = mat_sag(t)
        flight = in_flight(t)
    hip = feet + hip_h
    torso_top = hip + 36
    head_c = torso_top + 4 + 14
    v = velocity(t, lambda x: feet_z(x) + hip_height(x)) if not standing else 0.0
    hair_off = max(-6.0, min(6.0, -0.012 * v))
    hem_off = max(-4.0, min(4.0, -0.008 * v))
    # 腿：直腿/屈膝时膝盖外展
    bend = max(0.0, (72.0 - hip_h) / 20.0)
    knee_x = 8 + 9 * min(1.0, bend)
    knee_z = feet + 0.52 * hip_h
    for side in (-1, 1):
        hx = side * 7
        kx = side * knee_x
        fx = side * 8
        # 大腿（短裤）
        line(pen, P, [(hx, hip - 2), (kx, knee_z)], fill=PALETTE["shorts"], width=10)
        # 小腿（袜与蓝条）
        sock_top = min(knee_z, feet + 27)
        line(pen, P, [(kx, knee_z), (fx, feet + 7)], fill=PALETTE["skin"], width=7)
        line(pen, P, [(fx, feet + 7), (fx * 0.95, sock_top)], fill=PALETTE["sock"], width=7)
        for off in (4, 9):
            zz = feet + 10 + off
            if zz < sock_top:
                line(pen, P, [(fx * 0.97, zz), (fx * 0.93, zz)], fill=PALETTE["sock_band"], width=8)
        # 鞋
        ellipse(pen, P, fx, feet + 3.5, 8, 4.5, fill=PALETTE["shoe"])
        ellipse(pen, P, fx, feet + 2.5, 8, 3.2, fill=PALETTE["shoe_white"])
        ellipse(pen, P, fx, feet + 2.2, 8, 2.2, fill=PALETTE["shoe"])
    # 短裤
    rounded(pen, P, -15, 15, hip - 11, hip + 6, radius=4, fill=PALETTE["shorts"])
    # 上衣（下摆有轻微跟随偏移）
    rounded(pen, P, -16, 16, hip + 2, torso_top, radius=5, fill=PALETTE["jacket"])
    # 白色肩部与袖山
    rounded(pen, P, -16, -3, torso_top - 15, torso_top, radius=5, fill=PALETTE["jacket_white"])
    rounded(pen, P, 3, 16, torso_top - 15, torso_top, radius=5, fill=PALETTE["jacket_white"])
    line(pen, P, [(0, hip + 2 + hem_off), (0, torso_top)], fill=PALETTE["jacket_white"], width=2)
    line(pen, P, [(-15, hip + 2 + hem_off), (15, hip + 2 + hem_off)],
         fill=PALETTE["frame_dark"], width=2)
    # 鲸鱼胸章
    ellipse(pen, P, 8, hip + 24, 4.5, 3, fill=PALETTE["jacket_white"])
    ellipse(pen, P, 7, hip + 24, 3, 2.2, fill=PALETTE["jacket"])
    line(pen, P, [(11, hip + 26), (13, hip + 28)], fill=PALETTE["jacket_white"], width=2)
    # 脖子与头
    rounded(pen, P, -5, 5, torso_top, torso_top + 5, radius=2, fill=PALETTE["skin"])
    ellipse(pen, P, 0, head_c, 14, 14, fill=PALETTE["skin"])
    # 头发：上半球 + 呆毛
    hx, hy = P(0, head_c)
    r = 14 * (P(0, 1)[1] - P(0, 0)[1]) * -1
    pen.pieslice([hx - r, hy - r, hx + r, hy + r], 180, 360, fill=PALETTE["hair"])
    line(pen, P, [(0, head_c + 13), (-2, head_c + 21 + hair_off)],
         fill=PALETTE["hair"], width=5)
    line(pen, P, [(-2, head_c + 21 + hair_off), (2, head_c + 25 + hair_off)],
         fill=PALETTE["hair"], width=3)
    # 五官
    for ex in (-5, 5):
        x, y = P(ex, head_c + 0.5)
        pen.ellipse([x - 1.8, y - 2.2, x + 1.8, y + 2.2], fill=PALETTE["ink"])
    # 腮红
    for ex in (-9.5, 9.5):
        ellipse(pen, P, ex, head_c - 4, 2.8, 1.7, fill="#E9967F")
    # 微笑；飞行中张口笑
    if flight or standing:
        ellipse(pen, P, 0, head_c - 6.5, 3.6, 2.3, fill="#9B4B45")
        line(pen, P, [(-3.6, head_c - 5.5), (-2.7, head_c - 4.4), (2.7, head_c - 4.4),
                      (3.6, head_c - 5.5)], fill=PALETTE["ink"], width=1)
    else:
        line(pen, P, [(-4.5, head_c - 5.5), (-2, head_c - 8), (2, head_c - 8),
                      (4.5, head_c - 5.5)], fill=PALETTE["ink"], width=2)
    # 手臂（向外张开；肘部略弯）
    sh_z = torso_top - 7
    for side in (-1, 1):
        a = angle * pi / 180
        sx = side * 16
        ex = sx + side * 16 * sin(a)
        ez = sh_z - 16 * cos(a)
        hx2 = ex + side * 15 * sin(a + 0.25)
        hz2 = ez - 15 * cos(a + 0.25)
        line(pen, P, [(sx, sh_z), (ex, ez)], fill=PALETTE["jacket"], width=8)
        line(pen, P, [(ex, ez), (hx2, hz2)], fill=PALETTE["jacket"], width=7)
        ellipse(pen, P, hx2, hz2, 4.2, 4.2, fill=PALETTE["skin"])


def draw_phase_text(pen, t, width, phase_names):
    label = None
    for limit, name in phase_names:
        if t < limit:
            label = name
            break
    label = label or phase_names[-1][1]
    pen.text((16, 12), f"t = {t:.2f} s  ·  {label}", fill=PALETTE["ink"], font=font(20))
    pen.text((16, 38), "动作与比例示意，非定稿美术", fill=PALETTE["sub"], font=font(13))


PHASES = [(T_LIFT, "屈膝蓄力，跳布下沉"), (T_LAND, "回弹离床，身体上升、双臂张开"),
          (LOOP, "下落、双脚落床、屈膝缓冲")]


def scene_frame(t, size=(560, 620), labels=True):
    width, height = size
    image, pen, P = new_canvas(width, height, height - 25, min((width - 30) / 175, (height - 80) / 255))
    sag = mat_sag(t % LOOP)
    draw_trampoline(pen, P, sag, layer="back")
    draw_trampoline(pen, P, sag, layer="main")
    draw_child(pen, P, t % LOOP)
    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    op = ImageDraw.Draw(overlay)
    draw_net_front(op, P)
    image = Image.alpha_composite(image, overlay)
    pen = ImageDraw.Draw(image)
    draw_poles(pen, P)
    if labels:
        draw_phase_text(pen, t % LOOP, width, PHASES)
    return image.convert("RGB")


def phase_pose(t):
    return scene_frame(t, (400, 470))


def stagger(v, *args, **kwargs):
    return v


def make_phases():
    key_times = [0.00, 0.12, 0.22, 0.487, 0.62, 0.86]
    key_names = ["0.00 蓄力最低点", "0.12 蹬伸回弹", "0.22 双脚离床", "0.49 最高点",
                 "0.62 下落", "0.86 落床缓冲"]
    cell_w, cell_h = 380, 445
    cols, rows = 3, 2
    sheet = Image.new("RGB", (cols * cell_w + 20, rows * (cell_h + 30) + 50), "#F3EADF")
    pen = ImageDraw.Draw(sheet)
    pen.text((20, 12), "小鲸童玩蹦床 · 连续弹跳关键相位（示意）", fill=PALETTE["ink"], font=font(26))
    for i, (t, name) in enumerate(zip(key_times, key_names)):
        col, row = i % cols, i // cols
        img = scene_frame(t, (cell_w - 20, cell_h - 20), labels=False)
        x = 20 + col * cell_w
        y = 56 + row * (cell_h + 30)
        sheet.paste(img, (x, y + 26))
        pen.text((x + 6, y), name, fill=PALETTE["sub"], font=font(18))
    sheet.save(ROOT / "trampoline-motion-phases.png")


def make_gif():
    frames = []
    fps = 20
    count = round(LOOP * fps)
    for i in range(count):
        frames.append(scene_frame(i / fps))
    frames[0].save(ROOT / "trampoline-motion-guide.gif", save_all=True, append_images=frames[1:],
                   duration=[round(1000 / fps)] * len(frames), loop=0, optimize=True)


def draw_scale():
    width, height = 1100, 1000
    image, pen, P = new_canvas(width, height, height - 70, 2.75)
    draw_trampoline(pen, P, 0, layer="back")
    draw_trampoline(pen, P, 0, layer="main")
    draw_child(pen, P, 0, standing=True)
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    op = ImageDraw.Draw(overlay)
    draw_net_front(op, P)
    image = Image.alpha_composite(image, overlay)
    pen = ImageDraw.Draw(image)
    draw_poles(pen, P)
    pen.text((30, 20), "小鲸童圆形蹦床 · 比例与部件参考（示意，单位 cm）", fill=PALETTE["ink"], font=font(30))
    pen.text((30, 62), "5 ft 圆形童用蹦床；人物 140 cm；围网取标准上限 180 cm，包住 35 cm 弹跳的头顶（约 218 cm）。",
             fill=PALETTE["sub"], font=font(18))

    def dim(x, z0, z1, label, side=1):
        a = P(x, z0)
        b = P(x, z1)
        pen.line([a, b], fill=PALETTE["sub"], width=2)
        for zz in (z0, z1):
            p0 = P(x - 6, zz)
            p1 = P(x + 6, zz)
            pen.line([p0, p1], fill=PALETTE["sub"], width=2)
        tx = a[0] + 10 * side
        pen.text((min(tx, width - 150) if side > 0 else max(8, tx - 140), (a[1] + b[1]) / 2 - 8),
                 label, fill=PALETTE["ink"], font=font(19))

    dim(-100, 0, MAT_RIM, "跳布面高 45")
    dim(-126, MAT_RIM, NET_TOP, "围网高 180")
    dim(-152, 0, NET_TOP, "总高 225")
    dim(100, MAT_RIM, MAT_RIM + CHILD_HEIGHT, "小鲸童 140", side=1)
    # 直径尺寸线
    a = P(-FRAME_RADIUS, -12)
    b = P(FRAME_RADIUS, -12)
    pen.line([a, b], fill=PALETTE["sub"], width=2)
    for x in (-FRAME_RADIUS, FRAME_RADIUS):
        pen.line([P(x, -18), P(x, -6)], fill=PALETTE["sub"], width=2)
    pen.text((P(0, 0)[0] - 80, a[1] + 8), "外径 152（5 ft）", fill=PALETTE["ink"], font=font(19))
    # 部件引线
    labels = [
        ("安全围网 180 cm", (60, 190), (128, 190)),
        ("围网立柱（6 根）", (74, 140), (128, 140)),
        ("鲸鱼尾装饰", (84, 232), (128, 232)),
        ("跳布（中心可下沉 10）", (30, 64), (128, 90)),
        ("弹簧护垫（覆盖弹簧）", (66, 48), (128, 42)),
        ("外框与 6 条支撑腿", (68, 22), (128, 18)),
        ("拉链门入口", (-48, 110), (-150, 140)),
        ("脚掌落点：跳布中心", (0, 36), (-150, 70)),
    ]
    for text, (x, z), (tx, tz) in labels:
        p0 = P(x, z)
        p1 = P(tx, tz)
        pen.line([p0, p1], fill=PALETTE["sub"], width=1)
        pen.ellipse([p0[0] - 3, p0[1] - 3, p0[0] + 3, p0[1] + 3], fill=PALETTE["sub"])
        pen.text((p1[0] - (len(text) * 9 if tx < 0 else 0), p1[1] - 22), text,
                 fill=PALETTE["ink"], font=font(18))
    pen.text((30, height - 44),
             "说明：跳布下沉 10 cm、弹跳 35 cm、循环 1.2 s 为动作示意参数；比例取自公开儿童蹦床产品与行业标准范围，不是制造图。",
             fill=PALETTE["sub"], font=font(16))
    image.convert("RGB").save(ROOT / "trampoline-scale-reference.png")


def main():
    make_phases()
    make_gif()
    draw_scale()
    params = {
        "units": "cm",
        "trampoline": {
            "shape": "round",
            "nominal_size": "5 ft / 152 cm",
            "diameter_cm": 152,
            "mat_diameter_cm": 110,
            "mat_height_cm": MAT_RIM,
            "padding_ring_width_cm": 18,
            "legs": 6,
            "springs": "24–36，藏在弹簧护垫下",
            "safety_net_height_cm": NET_HEIGHT,
            "total_height_cm": NET_TOP,
            "net_poles": 6,
            "zipper_door": True,
        },
        "child": {"height_cm": CHILD_HEIGHT, "apex_head_top_cm": round(head_top(0.487), 1)},
        "motion": {
            "loop_s": LOOP,
            "trough_s": 0.0,
            "liftoff_s": T_LIFT,
            "flight_s": round(FLIGHT, 3),
            "apex_s": round(T_LIFT + FLIGHT / 2, 3),
            "touchdown_s": round(T_LAND, 3),
            "next_trough_s": LOOP,
            "jump_height_cm": JUMP_HEIGHT,
            "mat_sag_cm": MAT_SAG,
            "mat_elastic_overshoot_cm": 4.0,
            "phases": [
                {"t": 0.0, "name": "屈膝蓄力，跳布下沉到最低"},
                {"t": 0.22, "name": "蹬伸回弹，双脚离开跳布"},
                {"t": 0.487, "name": "最高点，双臂轻轻张开"},
                {"t": 0.754, "name": "下落触碰跳布"},
                {"t": 1.2, "name": "屈膝缓冲到最低，接下一次弹跳"},
            ],
            "hair_lag_cm_per_cm_s": 0.012,
            "hem_lag_cm_per_cm_s": 0.008,
            "arm_angle_deg": {"trough": 15, "apex": 80, "touchdown": 55},
        },
        "notes": "示意参数，不是最终美术、制造或安全认证；资产英文名 trampoline。",
    }
    (ROOT / "trampoline-motion-params.json").write_text(
        json.dumps(params, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote trampoline reference files")


if __name__ == "__main__":
    main()
