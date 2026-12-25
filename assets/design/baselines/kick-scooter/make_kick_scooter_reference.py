"""小鲸童玩滑板车：前双轮后单轮三轮脚蹬滑板车的比例与运动相位参考。

Pillow 生成：
  kick-scooter-scale-reference.png  侧视比例、部件与尺寸
  kick-scooter-motion-phases.png    蹬地—离地—收脚—滑行—减速—停车六相位
  kick-scooter-motion-params.json   尺寸、动作相位、车轮/地面/接触参数

示意参考不是最终美术；原画、关键姿势、分层与动态由 GPT 成员按 docs/KICK-SCOOTER.md 制作。
"""

import json
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

# 尺寸（厘米，侧视：x 向前，y 向上，地面 y=0）。
REAR_CENTER = (-27.0, 4.0)
REAR_RADIUS = 4.0
FRONT_CENTER = (28.0, 6.0)
FRONT_RADIUS = 6.0
DECK = (-18.0, 32.0, 8.0, 10.0)
HANDLE = (22.0, 84.0)
STEM_BOTTOM = (28.0, 10.0)
CHILD_HEIGHT = 140.0
LEG = (38.0, 38.0)
ARM = (17.0, 16.0)
DECK_HEIGHT = 10.0
DECK_LENGTH = 50.0
HANDLE_HEIGHT = 84.0
WHEELBASE = 55.0

PALETTE = {
    "paper": "#F7EFDF", "ink": "#263A40", "sub": "#6F6152",
    "frame": "#3F7FA6", "frame_dark": "#2C5F80", "teal": "#4E9A95",
    "deck": "#3F7F8C", "deck_dark": "#2A5E69", "glow": "#CFEFF1",
    "wheel": "#2E5F82", "wheel_hub": "#EFF3EF", "pad": "#4E8E9A",
    "skin": "#E8AE8F", "hair": "#26323A", "jacket": "#3D7FB5",
    "jacket_white": "#F3EFE7", "shorts": "#20365A", "sock": "#F4F1E9",
    "sock_band": "#2F5F96", "shoe": "#2F5F96", "shoe_white": "#F4F1E9",
    "helmet": "#3D7FB5", "shadow": "#E0D8CB",
}


def font(size):
    try:
        return ImageFont.truetype(FONT, size, index=2)
    except OSError:
        return ImageFont.load_default()


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def speed(t):
    """完整位移版本的参考速度（m/s）。原地循环另用 3.0 s / 452.4 cm 闭合。"""
    if t < 0.5:
        return 1.20 + 0.70 * smooth(t / 0.5)
    if t < 0.9:
        return 1.90 - 0.15 * smooth((t - 0.5) / 0.4)
    if t < 2.8:
        return 1.75 - 0.15 * smooth((t - 0.9) / 1.9)
    if t < 3.4:
        return 1.60 * (1 - smooth((t - 2.8) / 0.6))
    return 0.0


def distance(t):
    """从 0 到 t 的数值积分（cm）。"""
    steps = max(1, round(t * 200))
    total = 0.0
    for i in range(steps):
        tm = (i + 0.5) * t / steps
        total += speed(tm) * 100 * t / steps
    return total


def ik(root, target, lengths, bend):
    l1, l2 = lengths
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = min(hypot(dx, dy), l1 + l2 - 1e-6)
    d = max(d, abs(l1 - l2) + 1e-6)
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = sqrt(max(0.0, l1 * l1 - a * a))
    ux, uy = dx / d, dy / d
    return (root[0] + a * ux - bend * h * uy, root[1] + a * uy + bend * h * ux)


def wheel_angle(t, radius):
    return distance(t) / radius


def draw_scene(t, size=(560, 520), labels=True, phase_name="", scale=None, floor=None, cx=2.0, show_child=True):
    width, height = size
    if scale is None:
        scale = min((width - 40) / 110.0, (height - 60) / 165.0)
    if floor is None:
        floor = height - 34
    image = Image.new("RGB", (width, height), PALETTE["paper"])
    pen = ImageDraw.Draw(image)

    def P(x, y):
        return (width / 2 + (x - cx) * scale, floor - y * scale)

    def ell(x, y, rx, ry, **kw):
        a = P(x - rx, y + ry)
        b = P(x + rx, y - ry)
        pen.ellipse([a[0], a[1], b[0], b[1]], **kw)

    def rr(x0, x1, y0, y1, r=2, **kw):
        a = P(x0, y1)
        b = P(x1, y0)
        pen.rounded_rectangle([a[0], a[1], b[0], b[1]], radius=r, **kw)

    def ln(pts, **kw):
        pen.line([P(x, y) for x, y in pts], **kw)

    # 地面软影与纸面地面线。
    ell(0, 1.5, 58, 7, fill=PALETTE["shadow"])
    ln([(-70, 0), (75, 0)], fill="#CFC5B6", width=2)
    # 速度线／地面运动提示。
    for x in range(-60, 70, 22):
        ln([(x, -3), (x - 8, -3)], fill="#D8CFC2", width=2)

    # 后轮（单轮，带柔光）与前双轮（侧视重叠）。
    for (cx, cy), r in ((REAR_CENTER, REAR_RADIUS), (FRONT_CENTER, FRONT_RADIUS)):
        ell(cx, cy, r + 1.6, r + 1.6, fill=PALETTE["glow"])
        ell(cx, cy, r, r, fill=PALETTE["wheel"], outline=PALETTE["frame_dark"], width=2)
        ell(cx, cy, r * 0.42, r * 0.42, fill=PALETTE["wheel_hub"])
        ang = wheel_angle(t, r)
        for k in range(4):
            a = ang + k * pi / 2
            ln([(cx + cos(a) * r * 0.38, cy + sin(a) * r * 0.38),
                (cx + cos(a) * r * 0.85, cy + sin(a) * r * 0.85)],
               fill=PALETTE["wheel_hub"], width=2)
    # 后轮刹车挡泥板。
    pen.pieslice([P(REAR_CENTER[0] - REAR_RADIUS - 4, REAR_CENTER[1] + REAR_RADIUS + 6)[0],
                  P(REAR_CENTER[0] + REAR_RADIUS + 4, REAR_CENTER[1] - REAR_RADIUS - 4)[1],
                  P(REAR_CENTER[0] + REAR_RADIUS + 4, REAR_CENTER[1] + REAR_RADIUS + 6)[0],
                  P(REAR_CENTER[0] - REAR_RADIUS - 4, REAR_CENTER[1] - REAR_RADIUS - 4)[1]],
                 180, 360, fill=PALETTE["frame"])
    # 踏板。
    rr(DECK[0], DECK[1], DECK[2], DECK[3], r=4, fill=PALETTE["deck"], outline=PALETTE["deck_dark"], width=2)
    rr(DECK[0] + 3, DECK[1] - 3, DECK[3] - 1.2, DECK[3] - 0.2, r=2, fill="#6FB0AE")
    # 踏板上的小鲸鱼图案。
    ell(9, 9, 5.2, 2.3, fill="#F3EFE7")
    ln([(13.5, 9), (17, 11)], fill="#F3EFE7", width=3)
    ln([(13.5, 9), (17, 7)], fill="#F3EFE7", width=3)
    ell(10.5, 9.4, 0.7, 0.7, fill=PALETTE["deck_dark"])
    # 转向立管与车把。
    ln([STEM_BOTTOM, HANDLE], fill=PALETTE["frame"], width=7)
    ln([STEM_BOTTOM, HANDLE], fill="#EAF2F2", width=2)
    rr(HANDLE[0] - 6, HANDLE[0] + 6, HANDLE[1] - 1.5, HANDLE[1] + 1.5, r=2,
       fill=PALETTE["frame_dark"])
    # 空车时画两个短握把端头；有人物时由角色的手覆盖握点。
    if not show_child:
        for hx in (-1.8, 1.8):
            ell(HANDLE[0] + hx, HANDLE[1], 2.2, 2.2, fill=PALETTE["deck_dark"],
                outline=PALETTE["ink"])
    # 后轮刹车处的可踩踏挡泥板提示
    ln([(-33, 10), (-31, 12)], fill=PALETTE["sub"], width=1)

    if show_child:
        draw_child(pen, P, t, scale)
    if labels:
        pen.text((14, 10), f"t = {t:.2f} s  ·  {phase_name}", fill=PALETTE["ink"], font=font(19))
        pen.text((14, 34), "动作与比例示意，非定稿美术", fill=PALETTE["sub"], font=font(12))
        pen.text((14, height - 22), "地面向左滚动，车轮按累计位移转动；蹬地脚在接触期固定在地面接触点。",
                 fill=PALETTE["sub"], font=font(12))
    return image


def draw_child(pen, P, t, scale):
    # 按相位取姿：完整位移版本 4.2 s。
    if t < 0.5:
        # 蹬地：支撑脚在踏板，蹬地脚在地面，髋部略低，身体前倾。
        hip = (3.0 - 2.0 * smooth(t / 0.5), 74.0)
        support_foot = (6.0, 10.0)
        push_foot = (-12.0 - 10.0 * smooth(t / 0.5), 0.0)
        lean = 10.0
        expr = "focus"
        push_contact = True
    elif t < 0.9:
        # 收脚：蹬地脚离地并向前上方收回。
        u = smooth((t - 0.5) / 0.4)
        hip = (2.0 + 2.0 * u, 75.0 + 8.0 * u)
        support_foot = (6.0, 10.0)
        push_foot = (-22.0 + 20.0 * u, 2.0 + 7.0 * u)
        lean = 8.0 - 4.0 * u
        expr = "focus"
        push_contact = False
    elif t < 2.8:
        # 滑行：双脚在踏板上，膝微屈，身体略前倾。
        hip = (3.0, 84.0)
        support_foot = (6.0, 10.0)
        push_foot = (-4.0, 10.0)
        lean = 3.0
        expr = "happy"
        push_contact = False
    elif t < 3.4:
        # 减速：低速，重心略后，双膝弯曲；可选择用后脚轻踩后挡泥板。
        u = smooth((t - 2.8) / 0.6)
        hip = (1.0 - 1.0 * u, 80.0 - 4.0 * u)
        support_foot = (6.0, 10.0)
        push_foot = (-4.0 - 18.0 * u, 10.0 + 2.5 * u)
        lean = -4.0 * u
        expr = "relaxed"
        push_contact = False
    else:
        # 停车：双脚落地，跨站在车两侧，双手仍扶把。
        u = smooth((t - 3.4) / 0.8)
        hip = (4.0, 70.0)
        support_foot = (2.0, 0.0)
        push_foot = (10.0, 0.0)
        lean = 0.0
        expr = "relaxed"
        push_contact = False

    # 腿：2 段 IK，膝盖朝前；脚底在脚位。
    hipx, hipy = hip
    knee_support = ik((hipx, hipy), support_foot, LEG, +1)
    knee_push = ik((hipx, hipy), push_foot, LEG, +1)
    # 身体与头。
    a = radians(lean)
    shoulder = (hipx + 36.0 * sin(a), hipy + 36.0 * cos(a))
    head = (shoulder[0] + 4.0 * sin(a) + 3.0, shoulder[1] + 4.0 * cos(a) + 14.0)
    # 地面接触阴影。
    if push_contact:
        pen.ellipse([P(push_foot[0] - 8, push_foot[1] + 2)[0], P(push_foot[0] - 8, push_foot[1] + 2)[1],
                     P(push_foot[0] + 8, push_foot[1] - 2)[0], P(push_foot[0] + 8, push_foot[1] - 2)[1]],
                    fill=PALETTE["shadow"])

    # 腿（后蹬腿先画，避免盖住前腿）。
    for foot, knee, near in ((push_foot, knee_push, False), (support_foot, knee_support, True)):
        # 大腿（短裤上段 + 皮肤）
        pen.line([P(*hip), P(*knee)], fill=PALETTE["shorts"], width=11)
        pen.line([P(hipx + 0.55 * (knee[0] - hipx), hipy + 0.55 * (knee[1] - hipy)), P(*knee)],
                 fill=PALETTE["skin"], width=8)
        # 小腿（袜、条纹、鞋）
        sock_top = (knee[0] + 0.35 * (foot[0] - knee[0]), knee[1] + 0.35 * (foot[1] - knee[1]))
        pen.line([P(*knee), P(*sock_top)], fill=PALETTE["skin"], width=7)
        pen.line([P(*sock_top), P(foot[0], foot[1] + 7)], fill=PALETTE["sock"], width=7)
        for f in (0.35, 0.55):
            p = (sock_top[0] + (foot[0] - sock_top[0]) * f, sock_top[1] + (foot[1] + 7 - sock_top[1]) * f)
            pen.line([P(p[0] - 2.8, p[1]), P(p[0] + 2.8, p[1])], fill=PALETTE["sock_band"], width=4)
        # 鞋（脚尖朝前）
        toe = (foot[0] + 7, foot[1] + 3.2)
        heel = (foot[0] - 6, foot[1] - 1)
        pen.ellipse([P(heel[0], foot[1] + 6)[0], P(heel[0], foot[1] + 6)[1],
                     P(toe[0], foot[1])[0], P(toe[0], foot[1])[1]],
                    fill=PALETTE["shoe_white"], outline=PALETTE["shoe"])
        pen.arc([P(heel[0], foot[1] + 6)[0], P(heel[0], foot[1] + 6)[1],
                 P(toe[0], foot[1])[0], P(toe[0], foot[1])[1]], 180, 360, fill=PALETTE["shoe"], width=3)
        # 护膝
        if near:
            ell = (knee[0], knee[1])
            pen.ellipse([P(ell[0] - 4.5, ell[1] + 4.5)[0], P(ell[0] - 4.5, ell[1] + 4.5)[1],
                         P(ell[0] + 4.5, ell[1] - 4.5)[0], P(ell[0] + 4.5, ell[1] - 4.5)[1]],
                        fill=PALETTE["pad"], outline=PALETTE["frame_dark"])

    # 躯干：上衣（蓝白）+ 下摆。
    torso_top = (shoulder[0], shoulder[1])
    torso_bottom = (hipx, hipy + 2)
    # 短裤
    pen.polygon([P(hipx - 12, hipy + 6), P(hipx + 12, hipy + 6),
                 P(hipx + 10, hipy - 10), P(hipx - 10, hipy - 10)],
                fill=PALETTE["shorts"], outline=PALETTE["shorts"])
    # 夹克
    pen.polygon([P(torso_bottom[0] - 15, torso_bottom[1]),
                 P(torso_bottom[0] + 15, torso_bottom[1]),
                 P(torso_top[0] + 15, torso_top[1]),
                 P(torso_top[0] - 15, torso_top[1])],
                fill=PALETTE["jacket"], outline=PALETTE["jacket"])
    pen.polygon([P(torso_top[0] - 15, torso_top[1]),
                 P(torso_top[0] + 15, torso_top[1]),
                 P(torso_top[0] + 13, torso_top[1] - 12),
                 P(torso_top[0] - 13, torso_top[1] - 12)],
                fill=PALETTE["jacket_white"], outline=PALETTE["jacket_white"])
    # 拉链与胸章
    pen.line([P(torso_bottom[0], torso_bottom[1]), P(torso_top[0], torso_top[1])],
             fill=PALETTE["jacket_white"], width=2)
    bx = torso_bottom[0] + 7.5
    by = torso_bottom[1] + 24
    pen.ellipse([P(bx - 4, by + 2.5)[0], P(bx - 4, by + 2.5)[1],
                 P(bx + 4, by - 2.5)[0], P(bx + 4, by - 2.5)[1]], fill="#F3EFE7")
    pen.ellipse([P(bx - 2.5, by + 1.8)[0], P(bx - 2.5, by + 1.8)[1],
                 P(bx + 2.2, by - 1.8)[0], P(bx + 2.2, by - 1.8)[1]], fill=PALETTE["jacket"])

    # 手臂：手指向车把握点，肘部略弯；先画远侧后画近侧会增加厚度，这里画一条清晰主臂。
    target = (HANDLE[0] - 1.5, HANDLE[1] + 1.0)
    elbow = ik(shoulder, target, ARM, -1)
    pen.line([P(*shoulder), P(*elbow)], fill=PALETTE["jacket"], width=9)
    pen.line([P(*elbow), P(*target)], fill=PALETTE["jacket"], width=8)
    pen.line([P(elbow[0] + 2, elbow[1] - 1), P(target[0] - 2, target[1] + 0.8)],
             fill=PALETTE["sock"], width=3)
    pen.ellipse([P(target[0] - 4, target[1] + 4)[0], P(target[0] - 4, target[1] + 4)[1],
                 P(target[0] + 4, target[1] - 4)[0], P(target[0] + 4, target[1] - 4)[1]],
                fill=PALETTE["skin"], outline=PALETTE["ink"])
    # 肘护具
    pen.ellipse([P(elbow[0] - 4, elbow[1] + 4)[0], P(elbow[0] - 4, elbow[1] + 4)[1],
                 P(elbow[0] + 4, elbow[1] - 4)[0], P(elbow[0] + 4, elbow[1] - 4)[1]],
                fill=PALETTE["pad"], outline=PALETTE["frame_dark"])

    # 脖子与头。
    pen.line([P(torso_top[0], torso_top[1]), P(head[0], head[1] - 10)], fill=PALETTE["skin"], width=7)
    hx, hy = head
    pen.ellipse([P(hx - 14, hy + 14)[0], P(hx - 14, hy + 14)[1],
                 P(hx + 14, hy - 14)[0], P(hx + 14, hy - 14)[1]],
                fill=PALETTE["skin"], outline=PALETTE["skin"])
    # 后脑头发与额前刘海。
    pen.pieslice([P(hx - 15, hy + 15)[0], P(hx - 15, hy + 15)[1],
                  P(hx + 15, hy - 15)[0], P(hx + 15, hy - 15)[1]], 190, 350, fill=PALETTE["hair"])
    pen.polygon([P(hx + 2, hy + 13), P(hx + 13, hy + 9), P(hx + 12, hy + 4), P(hx + 4, hy + 7)],
                fill=PALETTE["hair"])
    # 头盔：蓝色半球 + 白条 + 鲸鱼贴纸；保留脸和刘海。
    pen.pieslice([P(hx - 16, hy + 17)[0], P(hx - 16, hy + 17)[1],
                  P(hx + 16, hy - 17)[0], P(hx + 16, hy - 17)[1]], 180, 360,
                 fill=PALETTE["helmet"], outline=PALETTE["frame_dark"], width=2)
    pen.arc([P(hx - 16, hy + 17)[0], P(hx - 16, hy + 17)[1],
             P(hx + 16, hy - 17)[0], P(hx + 16, hy - 17)[1]], 200, 340,
            fill=PALETTE["jacket_white"], width=3)
    # 头盔鲸鱼小标
    pen.ellipse([P(hx + 3, hy + 14)[0], P(hx + 3, hy + 14)[1],
                 P(hx + 9, hy + 11)[0], P(hx + 9, hy + 11)[1]], fill="#F3EFE7")
    # 下巴带
    pen.line([P(hx - 10, hy + 2), P(hx - 5, hy - 12), P(hx + 2, hy - 14)], fill=PALETTE["frame_dark"], width=2)
    # 五官（侧脸）。
    ex, ey = hx + 7.5, hy + 1.0
    pen.ellipse([P(ex - 1.6, ey + 2)[0], P(ex - 1.6, ey + 2)[1],
                 P(ex + 1.6, ey - 2)[0], P(ex + 1.6, ey - 2)[1]], fill=PALETTE["ink"])
    pen.arc([P(hx + 1, hy - 1)[0], P(hx + 1, hy - 1)[1],
             P(hx + 13, hy - 11)[0], P(hx + 13, hy - 11)[1]], 10, 150, fill=PALETTE["ink"], width=2)
    if expr == "happy":
        pen.ellipse([P(hx + 7, hy - 4)[0], P(hx + 7, hy - 4)[1],
                     P(hx + 12, hy - 9)[0], P(hx + 12, hy - 9)[1]], fill="#9B4B45")
        pen.arc([P(hx + 6.5, hy - 4.5)[0], P(hx + 6.5, hy - 4.5)[1],
                 P(hx + 12.5, hy - 9.5)[0], P(hx + 12.5, hy - 9.5)[1]], 0, 160, fill=PALETTE["ink"], width=2)
    elif expr == "focus":
        pen.line([P(hx + 6, hy - 5), P(hx + 12, hy - 6)], fill=PALETTE["ink"], width=2)
    else:
        pen.arc([P(hx + 4, hy - 3)[0], P(hx + 4, hy - 3)[1],
                 P(hx + 12, hy - 9)[0], P(hx + 12, hy - 9)[1]], 20, 150, fill=PALETTE["ink"], width=2)
    # 腮红
    pen.ellipse([P(hx + 2, hy - 2)[0], P(hx + 2, hy - 2)[1],
                 P(hx + 6, hy - 4.5)[0], P(hx + 6, hy - 4.5)[1]], fill="#E9967F")


def draw_standing_child(pen, P, scale):
    """140 cm 站姿参考（侧视），用于与滑板车并排比较高度。"""
    foot_a = (-7.0, 0.0)
    foot_b = (7.0, 0.0)
    hip = (0.0, 72.0)
    shoulder = (1.0, 108.0)
    head = (2.0, 126.0)
    knee_a = ik(hip, foot_a, LEG, +1)
    knee_b = ik(hip, foot_b, LEG, +1)
    for (foot, knee) in ((foot_a, knee_a), (foot_b, knee_b)):
        pen.line([P(hip[0], hip[1] - 4), P(*knee)], fill=PALETTE["shorts"], width=11)
        sock_top = (knee[0] + 0.35 * (foot[0] - knee[0]), knee[1] + 0.35 * (foot[1] - knee[1]))
        pen.line([P(*knee), P(*sock_top)], fill=PALETTE["skin"], width=7)
        pen.line([P(*sock_top), P(foot[0], foot[1] + 7)], fill=PALETTE["sock"], width=7)
        for f in (0.35, 0.55):
            p = (sock_top[0] + (foot[0] - sock_top[0]) * f, sock_top[1] + (foot[1] + 7 - sock_top[1]) * f)
            pen.line([P(p[0] - 2.8, p[1]), P(p[0] + 2.8, p[1])], fill=PALETTE["sock_band"], width=4)
        pen.ellipse([P(foot[0] - 6, 6)[0], P(foot[0] - 6, 6)[1],
                     P(foot[0] + 8, 0)[0], P(foot[0] + 8, 0)[1]],
                    fill=PALETTE["shoe_white"], outline=PALETTE["shoe"])
        pen.arc([P(foot[0] - 6, 6)[0], P(foot[0] - 6, 6)[1],
                 P(foot[0] + 8, 0)[0], P(foot[0] + 8, 0)[1]], 180, 360, fill=PALETTE["shoe"], width=3)
        pen.ellipse([P(knee[0] - 4.5, knee[1] + 4.5)[0], P(knee[0] - 4.5, knee[1] + 4.5)[1],
                     P(knee[0] + 4.5, knee[1] - 4.5)[0], P(knee[0] + 4.5, knee[1] - 4.5)[1]],
                    fill=PALETTE["pad"], outline=PALETTE["frame_dark"])
    pen.polygon([P(-12, 78), P(12, 78), P(10, 60), P(-10, 60)], fill=PALETTE["shorts"])
    pen.polygon([P(-15, 74), P(15, 74), P(16, 108), P(-14, 108)], fill=PALETTE["jacket"],
                outline=PALETTE["jacket"])
    pen.polygon([P(-14, 108), P(16, 108), P(14, 96), P(-12, 96)], fill=PALETTE["jacket_white"])
    pen.line([P(0, 74), P(1, 108)], fill=PALETTE["jacket_white"], width=2)
    pen.ellipse([P(4, 100)[0], P(4, 100)[1], P(11, 94)[0], P(11, 94)[1]], fill="#F3EFE7")
    # 手臂自然下垂
    for side in (-1, 1):
        sh = (side * 15, 102)
        hand = (side * 19 + 2, 68)
        el = ik(sh, hand, ARM, -1)
        pen.line([P(*sh), P(*el)], fill=PALETTE["jacket"], width=9)
        pen.line([P(*el), P(*hand)], fill=PALETTE["jacket"], width=8)
        pen.ellipse([P(hand[0] - 3.5, hand[1] + 3.5)[0], P(hand[0] - 3.5, hand[1] + 3.5)[1],
                     P(hand[0] + 3.5, hand[1] - 3.5)[0], P(hand[0] + 3.5, hand[1] - 3.5)[1]],
                    fill=PALETTE["skin"])
    pen.line([P(1, 108), P(2, 116)], fill=PALETTE["skin"], width=7)
    hx, hy = head
    pen.ellipse([P(hx - 14, hy + 14)[0], P(hx - 14, hy + 14)[1],
                 P(hx + 14, hy - 14)[0], P(hx + 14, hy - 14)[1]], fill=PALETTE["skin"])
    pen.pieslice([P(hx - 15, hy + 15)[0], P(hx - 15, hy + 15)[1],
                  P(hx + 15, hy - 15)[0], P(hx + 15, hy - 15)[1]], 190, 350, fill=PALETTE["hair"])
    pen.polygon([P(hx + 2, hy + 13), P(hx + 13, hy + 9), P(hx + 12, hy + 4), P(hx + 4, hy + 7)],
                fill=PALETTE["hair"])
    pen.pieslice([P(hx - 16, hy + 17)[0], P(hx - 16, hy + 17)[1],
                  P(hx + 16, hy - 17)[0], P(hx + 16, hy - 17)[1]], 180, 360,
                 fill=PALETTE["helmet"], outline=PALETTE["frame_dark"], width=2)
    pen.arc([P(hx - 16, hy + 17)[0], P(hx - 16, hy + 17)[1],
             P(hx + 16, hy - 17)[0], P(hx + 16, hy - 17)[1]], 200, 340,
            fill=PALETTE["jacket_white"], width=3)
    pen.ellipse([P(hx + 3, hy + 14)[0], P(hx + 3, hy + 14)[1],
                 P(hx + 9, hy + 11)[0], P(hx + 9, hy + 11)[1]], fill="#F3EFE7")
    pen.line([P(hx - 10, hy + 2), P(hx - 5, hy - 12), P(hx + 2, hy - 14)],
             fill=PALETTE["frame_dark"], width=2)
    ex, ey = hx + 7.5, hy + 1.0
    pen.ellipse([P(ex - 1.6, ey + 2)[0], P(ex - 1.6, ey + 2)[1],
                 P(ex + 1.6, ey - 2)[0], P(ex + 1.6, ey - 2)[1]], fill=PALETTE["ink"])
    pen.arc([P(hx + 4, hy - 3)[0], P(hx + 4, hy - 3)[1],
             P(hx + 12, hy - 9)[0], P(hx + 12, hy - 9)[1]], 20, 150, fill=PALETTE["ink"], width=2)


PHASES = [
    (0.20, "蹬地推进：蹬地脚固定在地面接触点，前双轮和后轮同步滚动"),
    (0.50, "蹬地末：脚尖离地前，身体略前倾，支撑腿屈膝"),
    (0.85, "收脚：蹬地脚离地收回踏板，重心移到踏板支撑脚"),
    (1.80, "滑行：双脚在踏板，膝微屈，身体直立略前倾，表情开心"),
    (3.10, "减速：重心略后、双膝弯曲，后脚轻靠后挡泥板"),
    (3.80, "停车：双脚稳定落地，跨站持把，表情轻松"),
]


def make_phases():
    cell_w, cell_h = 380, 360
    cols, rows = 3, 2
    sheet = Image.new("RGB", (cols * cell_w + 20, rows * (cell_h + 34) + 54), "#F3EADF")
    pen = ImageDraw.Draw(sheet)
    pen.text((20, 12), "小鲸童玩滑板车 · 蹬地—收脚—滑行—减速—停车六相位（示意）",
             fill=PALETTE["ink"], font=font(25))
    for i, (t, name) in enumerate(PHASES):
        col, row = i % cols, i // cols
        img = draw_scene(t, (cell_w - 20, cell_h - 20), labels=False, phase_name=name)
        x = 20 + col * cell_w
        y = 58 + row * (cell_h + 34)
        sheet.paste(img, (x, y + 26))
        pen.text((x + 6, y), f"{t:.2f} s  {name.split('：')[0]}", fill=PALETTE["sub"], font=font(18))
    sheet.save(ROOT / "kick-scooter-motion-phases.png")


def dim(pen, P, x0, y0, x1, y1, label, offset=(0, 0)):
    a, b = P(x0, y0), P(x1, y1)
    pen.line([a, b], fill=PALETTE["sub"], width=2)
    for x, y in ((x0, y0), (x1, y1)):
        pen.line([P(x - 3, y), P(x + 3, y)], fill=PALETTE["sub"], width=2)
    pen.text((min(a[0], b[0]) + offset[0], min(a[1], b[1]) + offset[1] - 4),
             label, fill=PALETTE["ink"], font=font(17))


def make_scale():
    width, height = 1400, 900
    scale, floor, cx = 4.2, 840, 30.0

    def P(x, y):
        return (width / 2 + (x - cx) * scale, floor - y * scale)

    # 左：滑板车空车；右：140 cm 站姿角色。
    image = draw_scene(1.8, (width, height), labels=False, scale=scale, floor=floor, cx=cx, show_child=False)
    pen = ImageDraw.Draw(image)
    draw_standing_child(pen, lambda x, y: P(x + 85.0, y), scale)

    def dim(x0, y0, x1, y1, label, offset=(0, 0)):
        a, b = P(x0, y0), P(x1, y1)
        pen.line([a, b], fill=PALETTE["sub"], width=2)
        for x, y in ((x0, y0), (x1, y1)):
            pen.line([P(x - 2.5, y), P(x + 2.5, y)], fill=PALETTE["sub"], width=2)
        pen.text((min(a[0], b[0]) + offset[0], min(a[1], b[1]) + offset[1] - 4),
                 label, fill=PALETTE["ink"], font=font(17))

    pen.text((30, 22), "小鲸童三轮脚蹬滑板车 · 比例与部件参考（示意，单位 cm）",
             fill=PALETTE["ink"], font=font(30))
    pen.text((30, 64), "前双轮、后单轮；左为空车，右为 140 cm 站姿角色；蓝白/青绿、鲸鱼图案与柔光轮；示意不是最终美术。",
             fill=PALETTE["sub"], font=font(18))
    # 滑板车尺寸
    dim(-45, 0, -45, HANDLE_HEIGHT, "车把高 84", (-100, 0))
    dim(-38, 0, -38, DECK_HEIGHT, "踏板高 10", (-90, 0))
    dim(-27, -14, FRONT_CENTER[0], -14, "轴距 55", (0, 16))
    dim(DECK[0], -25, DECK[1], -25, "踏板长 50 / 宽 13", (0, 16))
    dim(-34, -36, 46, -36, "车长约 82", (0, 16))
    pen.text((P(-34, 0)[0] - 40, P(-34, 0)[1] + 80),
             "前轮 Ø12×2 / 后轮 Ø8×1", fill=PALETTE["ink"], font=font(17))
    pen.text((P(38, 0)[0] + 10, P(38, 0)[1] - 40),
             "车把宽 30", fill=PALETTE["ink"], font=font(17))
    # 角色高度
    dim(115, 0, 115, CHILD_HEIGHT, "小鲸童 140", (10, 0))
    # 标签
    labels = [
        ("前双轮（侧视重叠）", (36, 6), (58, 128)),
        ("趣味发光轮（柔光）", (30, 12), (62, 168)),
        ("后单轮 + 后挡泥板刹车", (-27, 4), (-108, 104)),
        ("车把与双手握点", HANDLE, (-112, 150)),
        ("踏板与小鲸鱼图案", (10, 9), (-108, 40)),
        ("转向立管", (25, 50), (46, 96)),
        ("童趣头盔、护肘、护膝与护腕", (92, 126), (128, 178)),
        ("蓝白运动服、条纹袜与运动鞋", (92, 70), (128, 96)),
    ]
    for text, (x, y), (tx, ty) in labels:
        p0 = P(x, y)
        p1 = P(tx, ty)
        pen.line([p0, p1], fill=PALETTE["sub"], width=1)
        pen.ellipse([p0[0] - 4, p0[1] - 4, p0[0] + 4, p0[1] + 4], fill=PALETTE["sub"])
        pen.text((p1[0] - (len(text) * 9 if tx > 2 else 0), p1[1] - 22), text,
                 fill=PALETTE["ink"], font=font(17))
    pen.text((30, height - 38),
             "公开产品参考：前轮约 120 mm、后轮约 80 mm、踏板 33～58 cm、车把 67～94 cm 可调；本场景按 140 cm 角色取车把 84 cm、踏板 50 cm、轴距 55 cm。",
             fill=PALETTE["sub"], font=font(15))
    image.save(ROOT / "kick-scooter-scale-reference.png")


def main():
    make_phases()
    make_scale()
    params = {
        "units": "cm",
        "naming": "kick-scooter",
        "scooter": {
            "type": "三轮脚蹬儿童滑板车（前双轮、后单轮）",
            "handlebar_height_cm": HANDLE_HEIGHT,
            "handlebar_width_cm": 30,
            "handlebar_adjust_range_cm": [67, 94],
            "deck_top_height_cm": DECK_HEIGHT,
            "deck_length_cm": DECK_LENGTH,
            "deck_width_cm": 13,
            "front_wheel_diameter_cm": 12,
            "front_wheel_count": 2,
            "rear_wheel_diameter_cm": 8,
            "rear_wheel_count": 1,
            "wheelbase_cm": WHEELBASE,
            "overall_length_cm": 82,
            "rear_brake": "后挡泥板式刹车",
            "light_up_wheels": "柔和青白光环，随速度变亮，不快速闪烁",
        },
        "child": {"height_cm": CHILD_HEIGHT, "outfit": "蓝白运动服、深蓝短裤、条纹袜、蓝白运动鞋",
                  "gear": "蓝白/青绿童趣头盔（保留脸和刘海）、护肘、护膝、护腕"},
        "motion_full": {
            "duration_s": 4.2,
            "phases": [
                {"t": 0.0, "name": "双手握把，一脚在踏板，一脚落地准备"},
                {"t": 0.5, "name": "蹬地结束，蹬地脚开始离地"},
                {"t": 0.9, "name": "蹬地脚收回踏板，开始滑行"},
                {"t": 2.8, "name": "滑行末，准备减速"},
                {"t": 3.4, "name": "减速至低速，膝弯、重心略后"},
                {"t": 4.2, "name": "双脚落地停车，跨站持把"},
            ],
            "wheel_rule": "车轮转角 = 累计位移 / 车轮半径；地面位移与车轮弧长一致，不打滑",
            "push_foot": "接触期固定在地面接触点；相对车身后移量与地面滚过距离相同",
        },
        "motion_in_place_loop": {
            "duration_s": 3.0,
            "phases": [
                {"t": 0.0, "name": "蹬地接触开始"},
                {"t": 0.5, "name": "蹬地脚离地"},
                {"t": 0.9, "name": "收回踏板，滑行"},
                {"t": 2.4, "name": "滑行结束，准备下一次蹬地"},
                {"t": 3.0, "name": "蹬地脚回到身后地面接触点，循环"},
            ],
            "ground_travel_cm": 452.4,
            "front_wheel_turns": 12,
            "rear_wheel_turns": 18,
            "average_speed_m_s": 1.508,
            "speed_variation_m_s": 0.25,
            "note": "车体保持在舞台中心；地面纹理或视差层随位移滚动，车轮按累计位移转动；宿主不能移动地面时用可接受的简化并保持轮转、蹬地与重心一致。",
        },
        "body": {
            "lean_deg": {"push": 10, "recover": 6, "glide": 3, "brake": -4, "stop": 0},
            "knee": "蹬地支撑腿明显屈膝，滑行微屈，减速和停车再屈膝",
            "hair_hem_lag_cm": [3, 2],
            "expressions": {"push": "专注", "glide": "开心", "brake": "轻松", "stop": "放松微笑"},
        },
        "notes": "示意参数，不是最终美术或制造/安全认证；全位移与原地循环同源，正式动画由 GPT 成员实现并经 DeepSeek 实看复核。",
    }
    (ROOT / "kick-scooter-motion-params.json").write_text(
        json.dumps(params, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote kick-scooter reference files")


if __name__ == "__main__":
    main()
