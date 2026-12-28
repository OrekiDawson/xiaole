"""摇摇车 R3 摆幅对照：统一机构族、全周期检查和 ±8/±10/±12° 动态预览。

以 D2 R2 同一简化机构（前铰 A、偏心盘轴 O、偏心销 P、车身叉耳 Q、连杆 P–Q、
固定外罩、活动内裙）为基础，只改变摆幅相关参数：
  * 偏心半径 R 和连杆长度 ROD 按目标摆幅重新求取（O、A、杠杆长 A–Q 不变）；
  * 车身整体相对前铰抬高 lift，保证 ±θ 时车身平台不碰固定外罩上沿；
  * 活动内裙向下延伸，保证整周内仍然罩住固定外罩上沿；
  * 底座在偏心盘轴下开出曲柄井，保证偏心销整周高于井底；
  * 小鲸童身体随动只用示意惯性：躯干、头部滞后于车身俯仰，手脚留在握点和
    脚踏上，肘膝随 IK 弯曲，躯干长度随角速度轻微伸缩。

只使用 Pillow 和标准库。输出：
  python3 ride-swing-r3.py --out review
生成 review/ride-swing-r3-{8,10,12}.gif、ride-swing-r3-compare.gif / .png 与
ride-swing-r3-params.json。
"""

import argparse
import json
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tau
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_FALLBACK = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"

# R2 的 A、O、杠杆和固定外罩 / 内裙尺寸（示意比例，不提供制造尺寸）。
A = (0.0, 0.0, 2.18)
O = (4.4, 0.0, 1.04)
LEVER = 4.4
ROD_BASE = 1.14
GX, GY, GZ = (3.25, 5.55), 0.76, 2.30
SX, SY = (3.55, 5.20), 0.55
SURFACE = 0.56          # 固定外罩底面（底座上表面）
BASE_BOTTOM_0 = 0.15    # R2 底座底面
PLATFORM_BOTTOM = 0.68  # 车身平台 / 内裙上沿（车身坐标，相对 A）
SKIRT_TOP = 0.68
PLATFORM_X_REAR = 5.55  # 车身平台到固定罩后沿的距离（图中实际车身到 5.70）
FOOTPRINT_X = (5.20, 5.55)
MARGIN = 0.05
HOLD_MS = 750
PERIOD = 2.4
FPS = 10

# 小鲸童接触点（车身坐标，相对 A，未计 lift）。
CONTACTS = {
    "grip": (1.55, 1.52),
    "foot": (2.20, 0.94),
    "seat": (3.22, 1.02),
    "wheel_base": (1.48, 0.94),
}
CHILD = {
    "hip": (3.25, 1.22),
    "chest": (2.90, 1.83),
    "head": (2.84, 2.08),
    "knee_hint": (2.41, 1.32),
    "elbow_hint": (2.22, 1.54),
}
TORSO_LEN = 0.703
HEAD_LEN = 0.953
UPPER_ARM, FOREARM = 0.76, 0.68
THIGH, SHIN = 0.85, 0.44
TORSO_ANGLE = atan2(0.61, -0.35)
HEAD_ANGLE = atan2(0.86, -0.41)
TORSO_FOLLOW = 0.45
HEAD_FOLLOW = 0.65
TORSO_LAG_S = 0.10
HEAD_LAG_S = 0.16
SPRING_GAIN = 0.35


def solve(phi, R, ROD):
    """按 R2 同一分支求 P、Q 与车身俯仰角。"""
    P = (O[0] + R * cos(phi), O[2] + R * sin(phi))
    dx, dz = P[0] - 0.0, P[1] - A[2]
    d = hypot(dx, dz)
    if not (abs(LEVER - ROD) < d < LEVER + ROD):
        raise ValueError("曲柄圆与连杆、杠杆无法装配")
    u = (LEVER * LEVER - ROD * ROD + d * d) / (2 * d)
    h = sqrt(max(0.0, LEVER * LEVER - u * u))
    Q = ((u * dx - h * dz) / d, A[2] + (u * dz + h * dx) / d)
    return P, Q, atan2(Q[1] - A[2], Q[0])


def body_pt(x, z, t, lift):
    """车身坐标 (x, z) 加 lift 后绕 A 旋转 t，返回世界 (x, z)。"""
    zz = z + lift
    return (x * cos(t) - zz * sin(t), A[2] + x * sin(t) + zz * cos(t))


def make_variant(theta_deg):
    """按目标摆幅生成 R3 参数。"""
    theta = radians(theta_deg)
    # 在 O、A、A–Q 不变时，Q± 的极位由两处死点距离确定 R、ROD。
    qp = (LEVER * cos(theta), A[2] + LEVER * sin(theta))
    qm = (LEVER * cos(theta), A[2] - LEVER * sin(theta))
    dp = hypot(O[0] - qp[0], O[2] - qp[1])
    dm = hypot(O[0] - qm[0], O[2] - qm[1])
    R = (dp - dm) / 2
    ROD = (dp + dm) / 2
    # 抬高车身，使负向极位时平台后下角仍高于固定罩上沿 MARGIN。
    lift = (GZ + MARGIN - A[2] + FOOTPRINT_X[1] * sin(theta)) / cos(theta) - PLATFORM_BOTTOM
    # 活动内裙下沿：正向极位时仍在固定罩上沿之下 MARGIN。
    skirt_bottom = (GZ - MARGIN - A[2] - FOOTPRINT_X[0] * sin(theta)) / cos(theta) - lift
    # 偏心销包络（半径 0.065）下方留 0.04，再留 0.06 底座壳厚。
    pin_env = O[2] - R - 0.065
    well_floor = max(0.0, pin_env - 0.04)
    base_bottom = max(0.0, min(BASE_BOTTOM_0, well_floor - 0.06))
    return {
        "name": f"R3-{theta_deg}",
        "target_deg": theta_deg,
        "A": A,
        "O": O,
        "lever": LEVER,
        "eccentric_radius": round(R, 4),
        "rod_length": round(ROD, 4),
        "body_lift": round(lift, 4),
        "skirt_bottom": round(skirt_bottom, 4),
        "skirt_top": SKIRT_TOP,
        "guard": {"x": GX, "y": GY, "top": GZ, "floor": SURFACE},
        "inner_skirt": {"x": SX, "y": SY, "z": (round(skirt_bottom, 4), SKIRT_TOP)},
        "well_floor": round(well_floor, 4),
        "base_bottom": round(base_bottom, 4),
        "contact": {k: v for k, v in CONTACTS.items()},
    }


def checks(v, samples=1440):
    """整圈检查：摆幅、传动角、极位、护罩、内裙、连杆、曲柄井。"""
    R, ROD, lift = v["eccentric_radius"], v["rod_length"], v["body_lift"]
    sb = v["skirt_bottom"]
    ts, trans, pq_x, fork_x, skirt_x = [], [], [], [], []
    p_lo = q_lo = 1e9
    p_hi = q_hi = -1e9
    platform_min = 1e9
    skirt_top_min = 1e9
    skirt_bottom_max = -1e9
    for i in range(samples):
        p, q, t = solve(tau * i / samples, R, ROD)
        ts.append(degrees(t))
        trans.append(abs(cos(t) * (q[1] - p[1]) - sin(t) * (q[0] - p[0])) / ROD)
        p_lo, p_hi = min(p_lo, p[1]), max(p_hi, p[1])
        q_lo, q_hi = min(q_lo, q[1]), max(q_hi, q[1])
        pq_x += [p[0], q[0]]
        fx = [x * cos(t) - (z + lift) * sin(t) for x in (4.26, 4.54) for z in (-0.12, 0.68, 0.23)]
        fork_x += fx
        for x in SX:
            for z in (sb, SKIRT_TOP):
                skirt_x.append(x * cos(t) - (z + lift) * sin(t))
        platform_min = min(platform_min, body_pt(FOOTPRINT_X[1], PLATFORM_BOTTOM, t, lift)[1])
        skirt_top_min = min(skirt_top_min, min(body_pt(x, SKIRT_TOP, t, lift)[1] for x in SX))
        skirt_bottom_max = max(skirt_bottom_max, max(body_pt(x, sb, t, lift)[1] for x in SX))
    return {
        "pitch_deg": [round(min(ts), 4), round(max(ts), 4)],
        "amplitude_deg": round((max(ts) - min(ts)) / 2, 4),
        "transmission_sin_min": round(min(trans), 4),
        "transmission_angle_min_deg": round(degrees(__import__("math").asin(min(trans))), 2),
        "crank_pin_height": [round(p_lo, 4), round(p_hi, 4)],
        "q_height": [round(q_lo, 4), round(q_hi, 4)],
        "q_height_vs_guard_top": [round(q_lo - GZ, 4), round(q_hi - GZ, 4)],
        "platform_guard_clearance": round(platform_min - GZ, 4),
        "skirt_top_guard_gap": round(skirt_top_min - GZ, 4),
        "skirt_guard_overlap": round(GZ - skirt_bottom_max, 4),
        "rod_pq_x": [round(min(pq_x), 4), round(max(pq_x), 4)],
        "rod_guard_open_margin": round(min(min(pq_x) - GX[0], GX[1] - max(pq_x)) - 0.065, 4),
        "fork_x": [round(min(fork_x), 4), round(max(fork_x), 4)],
        "fork_guard_open_margin": round(min(min(fork_x) - GX[0], GX[1] - max(fork_x)), 4),
        "skirt_x": [round(min(skirt_x), 4), round(max(skirt_x), 4)],
        "skirt_guard_x_margin": round(min(min(skirt_x) - GX[0], GX[1] - max(skirt_x)), 4),
        "pin_envelope_bottom": round(O[2] - R - 0.065, 4),
        "well_clearance": round(O[2] - R - 0.065 - v["well_floor"], 4),
        "base_shell_under_well": round(v["well_floor"] - v["base_bottom"], 4),
        "base_bottom": v["base_bottom"],
        "crank_stroke": round(2 * R, 4),
        "skirt_bottom_abs": round(A[2] + lift + sb, 4),
    }


def crank(frame):
    """0–2.4 s 启动，2.4–4.8 s 稳定匀速，4.8–7.2 s 停稳；与 R2 预览同节拍。"""
    span = round(PERIOD * FPS)
    interval = min(frame // span, 2)
    progress = frame / span - interval
    if interval == 0:
        turns = progress ** 3 - 0.5 * progress ** 4
    elif interval == 1:
        turns = 0.5 + progress
    else:
        turns = 1.5 + progress - (progress ** 3 - 0.5 * progress ** 4)
    return radians(30) + turns * tau


def pitch_cont(v, seconds):
    """供惯性滞后使用的连续俯仰角；在首尾保持静止角度。"""
    if seconds <= 0:
        frame = 0.0
    elif seconds >= 3 * PERIOD:
        frame = 3 * PERIOD * FPS
    else:
        frame = seconds * FPS
    frame = max(0.0, min(frame, 3 * PERIOD * FPS))
    phi = crank(frame)
    return solve(phi, v["eccentric_radius"], v["rod_length"])[2]


def ik(root, target, l1, l2, bend):
    """两段杆逆解，bend=+1/-1 选肘、膝方向。"""
    dx, dz = target[0] - root[0], target[1] - root[1]
    d = min(hypot(dx, dz), l1 + l2 - 1e-6)
    d = max(d, abs(l1 - l2) + 1e-6)
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = sqrt(max(0.0, l1 * l1 - a * a))
    ux, uz = dx / d, dz / d
    mx, mz = root[0] + a * ux, root[1] + a * uz
    return (mx - bend * h * uz, mz + bend * h * ux)


def font(size):
    try:
        return ImageFont.truetype(FONT, size, index=2)
    except OSError:
        return ImageFont.truetype(FONT_FALLBACK, size)


PALETTE = {
    "bg": "#F7EFDF", "ink": "#22343C", "fixed": "#7A8D99", "base": "#B7C4CA",
    "moving": "#1B8377", "guard": "#3F6EA6", "glass": "#DCEAF4", "skirt": "#A46BB8",
    "drive": "#E08A2E", "drive_light": "#F4C273", "pin": "#F6DDA4",
    "child": "#284A5C", "child_skin": "#E7A789", "wheel": "#2C8A73",
}


def draw_frame(v, frame, size=(420, 380)):
    """画一帧侧视示意：固定底座、护罩、偏心曲柄、车身、内裙和骑乘的小鲸童。"""
    w, h = size
    scale = min(w / 7.5, h / 5.0)
    cx, cz = 2.6, 2.35
    to_px = lambda x, z: (w / 2 + (x - cx) * scale, h / 2 - (z - cz) * scale)
    image = Image.new("RGB", size, PALETTE["bg"])
    pen = ImageDraw.Draw(image)
    pen.font = font(14)

    def line(points, color, width=2, fill=None):
        pts = [to_px(x, z) for x, z in points]
        if fill:
            pen.polygon(pts, fill=fill)
        pen.line(pts, fill=color, width=width, joint="curve")

    def rect(x0, x1, z0, z1, outline, fill=None, width=2):
        p = [to_px(x0, z0), to_px(x1, z0), to_px(x1, z1), to_px(x0, z1)]
        if fill:
            pen.polygon(p, fill=fill)
        pen.line(p + [p[0]], fill=outline, width=width, joint="curve")

    lift = v["body_lift"]
    R, ROD = v["eccentric_radius"], v["rod_length"]
    phi = crank(frame)
    p, q, t = solve(phi, R, ROD)
    sec = frame / FPS

    # 底座与曲柄井。
    base_bottom = v["base_bottom"]
    well = v["well_floor"]
    rect(-0.85, 5.90, base_bottom, SURFACE, PALETTE["fixed"], PALETTE["base"], 2)
    pen.polygon([to_px(3.85, SURFACE), to_px(3.85, well), to_px(4.95, well), to_px(4.95, SURFACE)],
                fill=PALETTE["bg"])
    line([(3.85, well), (4.95, well)], PALETTE["fixed"], 2)
    if base_bottom > 0.05:
        for x in (0.15, 5.35):
            rect(x - 0.18, x + 0.18, 0.0, base_bottom, PALETTE["fixed"], PALETTE["base"], 1)

    # 固定外罩（开顶、侧面玻璃观察窗）。
    rect(GX[0], GX[1], SURFACE, GZ, PALETTE["guard"], PALETTE["glass"], 2)
    line([(GX[0], GZ), (GX[0], GZ + 0.02)], PALETTE["guard"], 3)
    line([(GX[1], GZ), (GX[1], GZ + 0.02)], PALETTE["guard"], 3)

    # 活动内裙（随车身，紫色），只画侧视轮廓。
    sb = v["skirt_bottom"]
    pts = [body_pt(x, z, t, lift) for x in SX for z in (sb, SKIRT_TOP)]
    rect_pts = [body_pt(SX[0], sb, t, lift), body_pt(SX[1], sb, t, lift),
                body_pt(SX[1], SKIRT_TOP, t, lift), body_pt(SX[0], SKIRT_TOP, t, lift)]
    line(rect_pts + [rect_pts[0]], PALETTE["skirt"], 2)

    # 偏心盘、P、连杆、Q。
    disk = [to_px(O[0] + 0.29 * cos(a), O[2] + 0.29 * sin(a)) for a in [tau * i / 48 for i in range(48)]]
    pen.polygon(disk, fill=PALETTE["drive_light"], outline=PALETTE["drive"])
    o0 = to_px(O[0] - 0.035, O[2] + 0.035)
    o1 = to_px(O[0] + 0.035, O[2] - 0.035)
    pen.ellipse([o0[0], o0[1], o1[0], o1[1]], fill=PALETTE["pin"], outline=PALETTE["drive"])
    line([(p[0], p[1]), (q[0], q[1])], PALETTE["drive"], 6)
    for point, color in ((p, PALETTE["drive"]), (q, PALETTE["moving"])):
        px, py = to_px(*point)
        pen.ellipse([px - 5, py - 5, px + 5, py + 5], fill=PALETTE["pin"], outline=color, width=2)
    line([(q[0], q[1]), (q[0] + 0.0, q[1] + 0.28)], PALETTE["moving"], 4)
    # 前铰与车身平台。
    line([(A[0], SURFACE), (A[0], A[2])], PALETTE["fixed"], 9)
    platform_pts = [body_pt(-0.72, 0.68, t, lift), body_pt(5.70, 0.68, t, lift),
                    body_pt(5.70, 0.94, t, lift), body_pt(-0.72, 0.94, t, lift)]
    line(platform_pts + [platform_pts[0]], PALETTE["moving"], 2)
    pen.polygon([to_px(*pt) for pt in platform_pts], fill="#CFE5DD")
    # 前铰到平台的连接杆。
    line([(A[0], A[2]), body_pt(0.0, 0.68, t, lift)], PALETTE["moving"], 5)

    # 小鲸童：髋、座位、握点、脚踏随车身；躯干和头部滞后；肘膝 IK。
    hip = body_pt(*CHILD["hip"], t, lift)
    seat = body_pt(*CONTACTS["seat"], t, lift)
    grip = body_pt(*CONTACTS["grip"], t, lift)
    foot = body_pt(*CONTACTS["foot"], t, lift)
    wheel_base = body_pt(*CONTACTS["wheel_base"], t, lift)
    pt_lag = pitch_cont(v, sec - TORSO_LAG_S)
    ph_lag = pitch_cont(v, sec - HEAD_LAG_S)
    diff_t = t - pt_lag
    diff_h = t - ph_lag
    torso_scale = 1 + SPRING_GAIN * diff_t
    torso_angle = TORSO_ANGLE + t - TORSO_FOLLOW * diff_t
    head_angle = HEAD_ANGLE + t - HEAD_FOLLOW * diff_h
    chest = (hip[0] + TORSO_LEN * torso_scale * cos(torso_angle),
             hip[1] + TORSO_LEN * torso_scale * sin(torso_angle))
    head = (hip[0] + HEAD_LEN * torso_scale * cos(head_angle),
            hip[1] + HEAD_LEN * torso_scale * sin(head_angle))
    elbow = ik(chest, grip, UPPER_ARM, FOREARM, +1)
    knee = ik(hip, foot, THIGH, SHIN, -1)

    # 方向盘。
    wb = to_px(*wheel_base)
    gp = to_px(*grip)
    pen.line([wb, gp], fill=PALETTE["wheel"], width=4)
    r = 0.16 * scale
    pen.ellipse([gp[0] - r, gp[1] - r * 0.55, gp[0] + r, gp[1] + r * 0.55],
                outline=PALETTE["wheel"], width=3)
    # 身体。
    for a, b, width in ((hip, chest, 6), (hip, knee, 5), (knee, foot, 5),
                        (chest, elbow, 4), (elbow, grip, 4)):
        pen.line([to_px(*a), to_px(*b)], fill=PALETTE["child"], width=width)
    sx, sy = to_px(*seat)
    pen.line([to_px(*hip), (sx, sy)], fill=PALETTE["child"], width=3)
    hx, hy = to_px(*head)
    hr = 0.17 * scale
    pen.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=PALETTE["child_skin"],
                outline=PALETTE["child"], width=2)
    for point in (grip, foot, seat):
        px, py = to_px(*point)
        pen.ellipse([px - 4, py - 4, px + 4, py + 4], fill=PALETTE["child_skin"],
                    outline=PALETTE["child"], width=1)
    # A、O 标记和文字。
    ax, ay = to_px(A[0], A[2])
    pen.ellipse([ax - 3, ay - 3, ax + 3, ay + 3], fill="white", outline=PALETTE["ink"])
    ox, oy = to_px(O[0], O[2])
    pen.ellipse([ox - 3, oy - 3, ox + 3, oy + 3], fill="white", outline=PALETTE["ink"])
    pen.text((10, 8), f"{v['name']}  {degrees(t):+.2f}°", fill=PALETTE["ink"], font=font(17))
    pen.text((10, h - 22), f"R={R:.2f}  lift={lift:.2f}  Q {q[1]-A[2]:+.2f}",
             fill="#6F6152", font=font(12))
    return image


def still(v, phase, size=(420, 380)):
    """取某相位（0 中立、+1 最高、-1 最低）的静帧，按真实帧映射搜索。"""
    theta = radians(v["target_deg"])
    want = -theta if phase < 0 else (theta if phase > 0 else 0.0)
    best = None
    total = 3 * PERIOD * FPS
    for k in range(0, int(total * 20) + 1):
        frame = k / 20
        t = solve(crank(frame), v["eccentric_radius"], v["rod_length"])[2]
        score = abs(t - want)
        if best is None or score < best[0]:
            best = (score, frame)
    return draw_frame(v, best[1], size)


def write_variant(v, out):
    frames = [draw_frame(v, f) for f in range(round(3 * PERIOD * FPS) + 1)]
    prefix = out / f"ride-swing-r3-{v['target_deg']}"
    frames[0].save(prefix.with_suffix(".gif"), save_all=True, append_images=frames[1:],
                   duration=[HOLD_MS] + [1000 // FPS] * (len(frames) - 2) + [HOLD_MS],
                   loop=0, optimize=True)
    return frames


def compare_strip(variants, out):
    span = round(PERIOD * FPS)
    w, h = 420, 380
    gap = 10
    pad = 14
    width = pad * 2 + 3 * w + 2 * gap
    height = pad + 36 + 3 * (h + 30) + pad
    sheet = Image.new("RGB", (width, height), "#F3EADF")
    pen = ImageDraw.Draw(sheet)
    pen.text((pad, pad), "摇摇车 R3 摆幅对照：车身最低 / 中立 / 最高（稳定段）", fill="#28393D", font=font(26))
    y = pad + 36
    for phase, label in ((-1, "车尾最低"), (0, "中立"), (+1, "车尾最高")):
        for col, v in enumerate(variants):
            img = still(v, phase)
            x = pad + col * (w + gap)
            sheet.paste(img, (x, y + 26))
            pen.text((x + 6, y), f"{v['name']}  ±{v['target_deg']}°  {label}", fill="#4E5C5F", font=font(16))
        y += h + 30
    sheet.save(out / "ride-swing-r3-compare.png")

    # 稳定段三档并排循环 GIF。
    cw, ch = 420, 380
    cmp_frames = []
    for f in range(span + 1):
        frame = Image.new("RGB", (pad * 2 + 3 * cw + 2 * gap, ch + 46), "#F3EADF")
        d = ImageDraw.Draw(frame)
        for col, v in enumerate(variants):
            sub = draw_frame(v, f, (cw, ch))
            x = pad + col * (cw + gap)
            frame.paste(sub, (x, 36))
            d.text((x + 8, 8), f"{v['name']} ±{v['target_deg']}°", fill="#28393D", font=font(18))
        cmp_frames.append(frame)
    cmp_frames[0].save(out / "ride-swing-r3-compare.gif", save_all=True, append_images=cmp_frames[1:],
                       duration=1000 // FPS, loop=0, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "review")
    ap.add_argument("--json", type=Path, default=ROOT / "ride-swing-r3-params.json")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    variants = [make_variant(deg) for deg in (8, 10, 12)]
    r2 = {"name": "R2", "target_deg": 3.0, "A": A, "O": O, "lever": LEVER,
          "eccentric_radius": 0.23, "rod_length": 1.14, "body_lift": 0.0,
          "skirt_bottom": -0.52, "skirt_top": SKIRT_TOP,
          "guard": {"x": GX, "y": GY, "top": GZ, "floor": SURFACE},
          "inner_skirt": {"x": SX, "y": SY, "z": (-0.52, SKIRT_TOP)},
          "well_floor": SURFACE, "base_bottom": BASE_BOTTOM_0}
    report = {"source": "R2 geometry (A, O, lever, rod, guard, skirt) + R3 swing variants",
              "notes": "示意比例；仅检查指定几何，不是制造或安全认证。",
              "r2_reference": {"params": {k: val for k, val in r2.items() if k != "contact"},
                               "checks": checks(r2)},
              "variants": []}
    for v in variants:
        c = checks(v)
        report["variants"].append({"params": {k: val for k, val in v.items() if k != "contact"},
                                   "checks": c})
        print(f"\n{v['name']}: pitch {c['pitch_deg']}  trans {c['transmission_sin_min']} "
              f"({c['transmission_angle_min_deg']}°)  platform {c['platform_guard_clearance']} "
              f"overlap {c['skirt_guard_overlap']} topgap {c['skirt_top_guard_gap']} "
              f"well {c['well_clearance']} base_shell {c['base_shell_under_well']}")
        write_variant(v, args.out)
    compare_strip(variants, args.out)
    args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n写出 {args.json} 与 {args.out}")


if __name__ == "__main__":
    main()
