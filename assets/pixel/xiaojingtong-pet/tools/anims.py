# -*- coding: utf-8 -*-
"""小鲸童的 22 段像素动画：状态动画 + 分级动画 + 小剧场 + 互动反应。

每个函数返回 (frames, loop)，frames 为 [(RGBA 80×84 逻辑图像, 毫秒), ...]。
"""
import math

import petart as A
import props as PR
from petart import C, rgba, heart, star, note, drop, bubble, glyph, ell, rect, poly, line, bubble, dot

R = A.render
mir = A.mirror_pt


def rmir(pts):
    return tuple(mir(p) for p in pts)


def outlined_glyph(canvas, ch, x, y, color, px=1):
    glyph(canvas, ch, x + 1, y + 1, C['OUT'], px)
    glyph(canvas, ch, x, y, color, px)


def bot(canvas, x, y, color):
    """多 Agent 协作时的小机器人光点。"""
    d = A._d(canvas)
    d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=C['OUT'])
    d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=color)
    d.point((x - 1, y), fill=C['WHITE'])
    d.point((x + 1, y), fill=C['WHITE'])
    d.point((x, y + 1), fill=C['OUT'])
    # 小天线
    d.point((x, y - 5), fill=C['OUT'])
    d.point((x, y - 6), fill=color)


# ------------------------------------------------------------------ 1. idle
def anim_idle():
    frames = []
    n = 12
    dxs = [0, 0, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0]
    dys = [0, 0, 0, 0, -1, -1, -1, -1, 0, 0, 0, 0]
    eyes = ['open'] * 12
    eyes[9] = 'blink'
    eyes[10] = 'blink'
    for i in range(n):
        p = A.base_pose(dx=dxs[i], dy=dys[i], eyes=eyes[i], mouth='smile', blush=1,
                        arm_l='down' if i % 2 == 0 else 'down_wave',
                        arm_r='down' if i % 2 == 0 else 'down_wave',
                        head_dy=0)
        def fx(canvas, pose, i=i):
            if i in (4, 5, 6):
                star(canvas, 48, 54, color=C['WHALE'], small=True)
        frames.append((R(p, effects=fx), 140))
    return frames, True


# -------------------------------------------------------------- 2. idle-look
def anim_idle_look():
    frames = []
    n = 14
    gazes = [(0, 0), (0, 0), (-1, 0), (-1, 0), (-1, -1), (-1, -1), (0, -1), (0, -1),
             (1, -1), (1, -1), (1, 0), (1, 0), (1, 0), (0, 0)]
    for i in range(n):
        gx, gy = gazes[i]
        eyes = 'open'
        if i == 5:
            eyes = 'blink'
        if i == 13:
            eyes = 'blink'
        p = A.base_pose(eyes=eyes, gaze=(gx, gy), mouth=('o' if i in (6, 7) else 'smile'),
                        brows=('up' if i in (4, 5, 6, 7, 8) else 'neutral'),
                        dx=(1 if gx > 0 else (-1 if gx < 0 else 0)),
                        dy=(-1 if i in (2, 3, 4, 8, 9, 10) else 0),
                        head_dx=0)
        frames.append((R(p), 110))
    return frames, True


# ------------------------------------------------------------- 3. idle-spout
def anim_idle_spout():
    frames = []
    n = 14
    for i in range(n):
        eyes = 'open'
        if i in (3, 4):
            eyes = 'wink_r'
        elif i in (9, 10):
            eyes = 'happy'
        mouth = 'o' if i in (2, 3) else ('grin' if i in (9, 10) else 'smile')
        dy = -1 if i in (9, 10) else 0
        p = A.base_pose(eyes=eyes, mouth=mouth, blush=2 if i >= 7 else 1, dy=dy, brows='up')

        def fx(canvas, pose, i=i):
            for k in range(5):
                phase = ((i / n) + k / 5.0) % 1.0
                direction = -1 if k % 2 == 0 else 1
                bx = 40 + direction * (2.5 + phase * 20 + math.sin(phase * math.pi) * 5)
                by = 54 - phase * 36 - math.sin(phase * math.pi) * 2
                if phase > 0.93:
                    # 水泡破了
                    star(canvas, bx, by, color=C['WHALE'], small=True)
                    continue
                r = 1 if phase < 0.35 else (2 if phase < 0.8 else 3)
                d = A._d(canvas)
                d.ellipse((bx - r, by - r, bx + r, by + r), fill=rgba('#eaffff', 225), outline=C['WHALE_DK'])
                if r >= 2:
                    d.point((bx - 1, by - 1), fill=C['WHITE'])
        frames.append((R(p, effects=fx), 105))
    return frames, True


# --------------------------------------------------------------- 4. thinking
def anim_thinking():
    frames = []
    n = 12
    counts = [1, 2, 3, 3, 3, 2, 1, 1, 2, 3, 3, 3]
    for i in range(n):
        eyes = 'open'
        if i in (7,):
            eyes = 'blink'
        p = A.base_pose(eyes=eyes, gaze=(1, -1), mouth=('o' if i == 5 else 'flat'),
                        brows='up' if i % 4 < 2 else 'confused', blush=1,
                        arm_r='chin', front_arms='r', hand_r='fist',
                        head_dx=-2 + (1 if i in (4, 5, 6) else 0), head_dy=-1,
                        dy=(-1 if i in (3, 4, 8, 9) else 0))
        cnt = counts[i]

        def fx(canvas, pose, i=i, cnt=cnt):
            bob = int(round(math.sin(i / n * 2 * math.pi) * 1.2))
            # 思考气泡
            bubble(canvas, 63, 17 + bob, 8, fill=C['CREAM'], edge=C['BLUE_HI'], edge_w=1)
            d = A._d(canvas)
            for k in range(cnt):
                d.rectangle((58 + k * 4, 16 + bob, 60 + k * 4, 18 + bob), fill=C['BLUE'])
            # 小圆点尾巴
            for (cx, cy, r) in ((52, 27, 2), (48, 32, 1)):
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=C['CREAM'], outline=C['BLUE_HI'])
        frames.append((R(p, effects=fx), 170))
    return frames, True


# ---------------------------------------------------------------- 5. typing
def anim_typing():
    frames = []
    n = 10
    for i in range(n):
        eyes = 'blink' if i == 6 else 'open'
        p = A.base_pose(eyes=eyes, gaze=(0, 1), mouth='flat' if i % 3 else 'smile', brows='neutral',
                        arm_l=((31, 52), (25, 62), (32, 69 + (i % 2))),
                        arm_r=((49, 52), (55, 62), (48, 69 + ((i + 1) % 2))),
                        front_arms='both', dy=(-1 if i in (1, 2, 5, 6) else 0),
                        head_dy=(-1 if i in (1, 2, 5, 6) else 0))
        frames.append((R(p, props=lambda pose, i=i: PR.laptop(i)), 100))
    return frames, True


# -------------------------------------------------------------- 6. building
def anim_building():
    frames = []
    n = 12
    counts = [1, 1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4]
    targets = [(56, 65), (56, 68), (60, 68), (57, 64), (57, 66), (60, 64), (57, 60), (58, 63),
               (58, 61), (61, 58), (58, 54), (56, 56)]
    for i in range(n):
        eyes = 'blink' if i == 7 else 'open'
        p = A.base_pose(eyes=eyes, gaze=(1, 0), mouth=('open' if i >= 9 else 'smile'),
                        brows='neutral', blush=1, arm_r=((49, 52), (55, 57), targets[i]),
                        front_arms='r', hand_r='open', dx=1,
                        dy=(-1 if i in (2, 3, 5, 6, 9, 10) else 0), head_dx=1)
        cnt = counts[i]

        def fx(canvas, pose, i=i):
            if i == 2:
                for (x, y) in ((66, 68), (71, 70), (68, 64)):
                    star(canvas, x, y, color=C['YELLOW'], small=True)
            if i == 5:
                for (x, y) in ((62, 60), (67, 58), (58, 55)):
                    star(canvas, x, y, color=C['MINT'], small=True)
            if i == 9:
                for (x, y) in ((62, 52), (67, 48), (56, 50), (70, 54)):
                    star(canvas, x, y, color=C['YELLOW'])
            if i == 10:
                heart(canvas, 69, 47, color=C['PINK'], small=True)
            if i == 11:
                star(canvas, 53, 48, color=C['WHITE'], small=True)
        frames.append((R(p, props=lambda pose, cnt=cnt: PR.blocks(cnt), effects=fx), 140))
    return frames, True


# ----------------------------------------------------------------- 7. music
def anim_music():
    frames = []
    n = 10
    dxs = [0, 1, 1, 1, 0, -1, -1, -1, 0, 0]
    dys = [0, -1, -1, 0, 0, -1, -1, 0, 0, 0]
    mouths = ['open', 'smile', 'open', 'smile', 'smile', 'open', 'smile', 'open', 'smile', 'open']
    for i in range(n):
        eyes = 'happy' if i not in (4, 9) else 'wink_r'
        arms_l = ((31, 52), (26, 56), (28, 48)) if i % 2 == 0 else ((31, 52), (26, 55), (29, 50))
        arms_r = rmir(((31, 52), (26, 56), (28, 48)) if i % 2 else ((31, 52), (26, 55), (29, 50)))
        p = A.base_pose(eyes=eyes, mouth=mouths[i], blush=2, brows='up', dx=dxs[i], dy=dys[i],
                        arm_l=arms_l, arm_r=arms_r, front_arms=False, hand_l='fist', hand_r='fist')
        def fx(canvas, pose, i=i):
            specs = [(16, 30, C['PURPLE'], False), (20, 14, C['YELLOW'], False),
                     (65, 26, C['PINK'], True), (62, 11, C['MINT'], False),
                     (12, 46, C['WHALE'], True), (71, 38, C['CORAL'], False)]
            for k, (x, y, col, dbl) in enumerate(specs):
                off = int(round(2.5 * math.sin(i / n * 2 * math.pi + k * 1.3)))
                note(canvas, x + (off // 2 if k % 2 else 0), y + off, color=col, double=dbl)
            # 闪烁小星
            for k, (sx, sy) in enumerate(((28, 8), (52, 6), (7, 24), (74, 22))):
                if (i + k) % 3 == 0:
                    star(canvas, sx, sy, color=C['WHITE'], small=True)
        frames.append((R(p, props=lambda pose: PR.headphones(), effects=fx), 120))
    return frames, True


# ------------------------------------------------------------ 8. conducting
def anim_conducting():
    frames = []
    n = 12
    hand_pts = [(60, 48), (62, 49), (62, 47), (60, 46), (61, 45), (63, 46),
                (62, 48), (61, 50), (59, 51), (58, 50), (59, 48), (60, 47)]
    dxs = [0, 0, 1, 1, 0, 0, -1, -1, 0, 0, 0, 0]
    dys = [0, -1, -1, 0, 0, -1, -1, 0, 0, 0, 0, 0]
    mouths = ['smile', 'open', 'smile', 'smile', 'open', 'smile', 'smile', 'open', 'smile', 'smile', 'open', 'smile']
    for i in range(n):
        hx, hy = hand_pts[i]
        p = A.base_pose(eyes='open' if i != 8 else 'wink_r', gaze=(1, 0), mouth=mouths[i],
                        brows='up' if i % 3 == 0 else 'neutral', blush=2 if i in (3, 4, 9) else 1,
                        arm_l=((30, 52), (26, 58), (28, 64)),
                        arm_r=((49, 52), (55, 52), (hx, hy)),
                        front_arms='both', hand_l='open', hand_r='point',
                        dx=dxs[i], dy=dys[i])
        def fx(canvas, pose, i=i, hx=hx, hy=hy):
            bots = [(16, 26, C['CORAL']), (40, 11, C['YELLOW']), (64, 25, C['MINT'])]
            for k, (bx, by, col) in enumerate(bots):
                a = 2 * math.pi * i / n + k * 2.1
                x = int(round(bx + 2.4 * math.cos(a)))
                y = int(round(by + 2.0 * math.sin(a)))
                bot(canvas, x, y, col)
            # 指令光标
            d = A._d(canvas)
            if i % 3 == 0:
                star(canvas, hx + 4, hy - 3, color=C['YELLOW'], small=True)
            # 平板信号脉冲
            dot(canvas, 18 + (i % 4) , 50 - (i % 4), C['WHALE'])
        frames.append((R(p, props=lambda pose, i=i: PR.tablet(i), effects=fx), 120))
    return frames, True


# ------------------------------------------------------------------ 9. error
def anim_error():
    frames = []
    n = 10
    hand_cycle = [(47, 26), (48, 25), (49, 26), (48, 27), (47, 27),
                  (48, 26), (49, 25), (48, 26), (47, 27), (48, 26)]
    for i in range(n):
        hx, hy = hand_cycle[i]
        eyes = 'wide' if i in (1, 2) else 'open'
        p = A.base_pose(eyes=eyes, gaze=(-1, -1), mouth=('o' if i in (4, 5) else 'wavy'),
                        brows='worry' if i % 3 else 'confused', blush=1,
                        arm_r=((49, 52), (57, 44), (hx, hy)), front_arms='r',
                        head_dx=(-1 if i % 4 < 2 else 0), head_dy=0,
                        dy=(-1 if i in (1, 2, 6, 7) else 0))
        def fx(canvas, pose, i=i):
            # 大问号
            qx = 12 + (1 if i % 4 == 1 else (-1 if i % 4 == 3 else 0))
            outlined_glyph(canvas, '?', qx, 15, C['YELLOW'] if i % 2 == 0 else C['ORANGE'], px=2)
            # 汗滴沿左额滑下
            drop(canvas, 24, 29 + (i % 5), color=C['WHALE'], px=1)
            # 挠头的小动线
            d = A._d(canvas)
            if i % 2 == 0:
                d.line([(43, 21), (45, 20)], fill=C['GREY'])
                d.line([(50, 20), (52, 21)], fill=C['GREY'])
        frames.append((R(p, effects=fx), 150))
    return frames, True


# ------------------------------------------------------------------ 10. happy
def anim_happy():
    frames = []
    n = 10
    dys = [0, -2, -3, -2, 0, -2, -3, -2, -1, 0]
    for i in range(n):
        eyes = 'happy' if i not in (4, 5) else 'wink_r'
        p = A.base_pose(eyes=eyes, mouth=('grin' if i in (1, 2, 5, 6) else 'big'),
                        blush=2, brows='up', arm_l='cheer', arm_r='cheer',
                        front_arms='both', dy=dys[i],
                        legs=[((0, -1), (0, -1)) if i in (2, 6) else ((0, 0), (0, 0))][0],
                        hand_l='fist', hand_r='fist')
        def fx(canvas, pose, i=i):
            conf = [(12, 28, C['YELLOW'], 'star'), (67, 22, C['PINK'], 'star'),
                    (19, 47, C['MINT'], 'heart'), (61, 47, C['WHALE'], 'heart'),
                    (8, 13, C['CORAL'], 'star'), (72, 12, C['PURPLE'], 'star'),
                    (28, 9, C['PINK'], 'heart'), (53, 8, C['YELLOW'], 'star')]
            for k, (x, y, col, kind) in enumerate(conf):
                if (i + k) % 4 == 3:
                    continue
                off = int(round(2 * math.sin(i / n * 2 * math.pi + k * 1.1)))
                if kind == 'star':
                    star(canvas, x, y + off, color=col, small=((i + k) % 2 == 0))
                else:
                    heart(canvas, x, y + off, color=col, small=True)
        frames.append((R(p, effects=fx), 112))
    return frames, True


# ------------------------------------------------------------- 11. smile-hearts
def anim_smile_hearts():
    frames = []
    n = 12
    dxs = [0, 1, 1, 0, 0, -1, -1, 0, 1, 1, 0, 0]
    for i in range(n):
        p = A.base_pose(eyes='happy' if i % 5 else 'wink_r', mouth='smile', blush=2, brows='up',
                        arm_l='cheek', arm_r='cheek', front_arms='both', hand_l='open', hand_r='open',
                        dx=dxs[i], dy=(-1 if i in (1, 2, 5, 6, 9, 10) else 0))
        def fx(canvas, pose, i=i):
            for k in range(6):
                phase = (i / n + k / 6.0) % 1.0
                base_x = [13, 67, 21, 60, 7, 73][k]
                base_y = [44, 40, 30, 30, 34, 32][k]
                x = int(round(base_x + math.sin(i / n * 2 * math.pi + k) * 2.5))
                y = int(round(base_y - phase * 13))
                col = [C['PINK'], C['PINK'], C['CORAL'], C['PINK'], C['YELLOW'], C['CORAL']][k]
                heart(canvas, x, y, color=col, small=(k % 2 == 0))
            for k, (sx, sy) in enumerate(((26, 14), (54, 12), (8, 18), (73, 40))):
                if (i + k) % 3 == 0:
                    star(canvas, sx, sy, color=C['WHITE'], small=True)
        frames.append((R(p, effects=fx), 125))
    return frames, True


# -------------------------------------------------------------- 12. thumbs-up
def anim_thumbs_up():
    frames = []
    n = 10
    for i in range(n):
        p = A.base_pose(eyes='wink_r', mouth='grin' if i % 2 == 0 else 'smile', blush=2, brows='up',
                        arm_r=((49, 52), (57, 56), (63, 47)), arm_l='hips_l',
                        front_arms='r', hand_r='point', dy=(-1 if i in (1, 2, 5, 6) else 0),
                        head_dy=(-1 if i in (1, 2, 5, 6) else 0))
        def fx(canvas, pose, i=i):
            pulse = i % 4
            if pulse in (0, 1):
                star(canvas, 69, 41 - pulse, color=C['YELLOW'], px=1, small=(pulse == 1))
            if pulse == 0:
                star(canvas, 74, 32, color=C['WHITE'], small=True)
                star(canvas, 67, 30, color=C['GOLD'], small=True)
            if i in (3, 4, 8):
                heart(canvas, 71, 35, color=C['PINK'], small=True)
        frames.append((R(p, effects=fx), 120))
    return frames, True


# ------------------------------------------------------------ 13. notification
def anim_notification():
    frames = []
    n = 8
    hands = [(60, 39), (62, 36), (64, 38), (63, 41), (61, 39), (62, 36), (64, 38), (61, 40)]
    for i in range(n):
        hx, hy = hands[i]
        p = A.base_pose(eyes='open' if i not in (3, 4) else 'wide', mouth=('open' if i % 2 == 0 else 'smile'),
                        brows='up', blush=1,
                        arm_r=((49, 52), (55, 48), (hx, hy)), front_arms='r', hand_r='open',
                        dy=(-1 if i in (1, 2, 5, 6) else 0))
        def fx(canvas, pose, i=i):
            r = 8 if i % 2 == 0 else 7
            col = C['YELLOW'] if i % 2 == 0 else C['ORANGE']
            d = A._d(canvas)
            # 气泡尾巴
            d.polygon([(13, 29), (20, 31), (16, 36)], fill=C['CREAM'], outline=C['BLUE_HI'])
            bubble(canvas, 19, 23, r, fill=C['CREAM'], edge=col, edge_w=2)
            glyph(canvas, '!', 17, 20, C['BLUE'] if i % 2 else C['CORAL'], px=1)
            # 提示光芒
            for (x, y) in ((7, 15), (29, 12), (31, 21), (10, 33)):
                if i % 2 == 0:
                    dot(canvas, x, y, col)
        frames.append((R(p, effects=fx), 120))
    return frames, True


# -------------------------------------------------------------- 14. compacting
def anim_compacting():
    frames = []
    n = 10
    swx = [3, 5, 6, 6, 4, 1, -2, -4, -2, 1]
    for i in range(n):
        s = swx[i]
        p = A.base_pose(eyes='open' if i != 4 else 'blink', gaze=(1, 1), mouth='smile' if i % 3 else 'open',
                        brows='neutral', blush=1,
                        arm_l=((31, 52), (29, 58), (36, 60)),
                        arm_r=((49, 52), (50, 58), (45, 64)),
                        front_arms='both', dx=(1 if i in (1, 2, 3) else (-1 if i in (6, 7) else 0)),
                        dy=(-1 if i in (2, 3, 7) else 0))
        def fx(canvas, pose, i=i, s=s):
            # 扫地的小尘团
            for k in range(4):
                px = 60 + ((i * 3 + k * 4) % 14)
                py = 77 - ((i + k) % 3) * 2
                if (i + k) % 3 != 0:
                    continue
                d = A._d(canvas)
                d.ellipse((px - 1, py - 1, px + 1, py + 1), fill=rgba('#e3eefc'))
            if s >= 5 or s <= -3:
                star(canvas, 68, 70, color=C['WHITE'], small=True)
            # 亮晶晶
            for k, (x, y) in enumerate(((12, 24), (68, 34), (18, 52))):
                if (i + k) % 4 == 0:
                    star(canvas, x, y, color=C['WHALE'], small=True)
        frames.append((R(p, props=lambda pose, s=s: PR.broom(s), effects=fx), 140))
    return frames, True


# --------------------------------------------------------------- 15. carrying
def anim_carrying():
    frames = []
    n = 8
    dys = [0, -1, -1, 0, 0, -1, -1, 0]
    wob = [0, 0, 1, 1, 0, 0, -1, -1]
    legs_sched = [
        [(0, 0), (0, 0)],
        [(1, -1), (-1, 0)],
        [(1, 0), (-1, 0)],
        [(0, 0), (0, 0)],
        [(-1, 0), (1, -1)],
        [(-1, 0), (1, 0)],
        [(0, 0), (0, 0)],
        [(1, 0), (-1, 0)],
    ]
    for i in range(n):
        p = A.base_pose(eyes='open' if i not in (2, 6) else 'blink', gaze=(1, 0), mouth='smile',
                        brows='neutral', blush=1,
                        arm_l=((31, 52), (27, 57), (30, 59)),
                        arm_r=((49, 52), (53, 57), (50, 59)),
                        front_arms='both', dy=dys[i], legs=legs_sched[i],
                        head_dx=(-1 if i in (4, 5, 6) else (1 if i in (1, 2) else 0)))
        def fx(canvas, pose, i=i):
            if i in (1, 2, 5, 6):
                star(canvas, 50, 46, color=C['YELLOW'], small=True)
            for k in range(1):
                d = A._d(canvas)
                if i in (2, 3, 6, 7):
                    d.ellipse((22 - (i % 2) * 2, 78, 25 - (i % 2) * 2, 80), fill=rgba('#e3eefc'))
        frames.append((R(p, props=lambda pose, w=wob[i]: PR.books(w), effects=fx), 135))
    return frames, True


# --------------------------------------------------------------- 16. sleeping
def anim_sleeping():
    frames = []
    n = 8
    dxs = [0, 0, 1, 1, 1, 0, 0, 0]
    dys = [0, 0, 1, 1, 1, 0, 0, 0]
    for i in range(n):
        p = A.base_pose(eyes='closed', mouth='o' if i % 4 in (0, 1) else 'smile', blush=1, brows='neutral',
                        dx=dxs[i], dy=dys[i], head_dx=(-1 if i % 2 else 0), head_dy=1)
        def fx(canvas, pose, i=i):
            for k in range(3):
                phase = (i / n + k / 3.0) % 1.0
                x = int(round(47 + phase * 15))
                y = int(round(30 - phase * 23))
                if phase < 0.34:
                    glyph(canvas, 'z', x, y, C['BLUE_HI'], px=1)
                elif phase < 0.68:
                    glyph(canvas, 'Z', x, y, C['WHALE_DK'], px=1)
                else:
                    glyph(canvas, 'Z', x - 3, y, C['PURPLE'], px=2)
            # 轻轻呼吸的小泡泡
            d = A._d(canvas)
            r = 1 + (i % 3 == 1)
            d.ellipse((46 - r, 46 - r, 46 + r, 46 + r), fill=rgba('#eaffff', 210), outline=C['WHALE_DK'])
        frames.append((R(p, effects=fx), 200))
    return frames, True


# ----------------------------------------------------------------- 17. waking
def anim_waking():
    frames = []
    n = 10
    eyes = ['closed', 'closed', 'closed', 'blink', 'blink', 'open', 'open', 'wink_r', 'open', 'open']
    mouths = ['o', 'yawn', 'yawn', 'yawn', 'open', 'smile', 'smile', 'smile', 'grin', 'smile']
    arms = ['down', 'down', 'out', 'up', 'cheer', 'cheer', 'up', 'down_wave', 'down', 'down']
    dys = [1, 0, 0, -1, -1, -1, -1, 0, 0, 0]
    for i in range(n):
        p = A.base_pose(eyes=eyes[i], mouth=mouths[i], blush=1, brows='up' if i < 6 else 'neutral',
                        arm_l=arms[i], arm_r=arms[i], front_arms='both', dy=dys[i],
                        legs=[((0, -1), (0, -1)) if i in (3, 4, 5) else ((0, 0), (0, 0))][0])
        def fx(canvas, pose, i=i):
            if i >= 5:
                for k, (x, y) in enumerate(((14, 30), (67, 26), (20, 12), (63, 46))):
                    if (i + k) % 3 != 0:
                        star(canvas, x, y, color=[C['YELLOW'], C['WHALE'], C['PINK'], C['MINT']][k], small=True)
            if i in (1, 2, 3):
                # 打哈欠的小气泡
                bubble(canvas, 24, 26, 3 + (i % 2), fill=rgba('#f2fbff'), edge=C['BLUE_HI'])
        frames.append((R(p, effects=fx), 115))
    return frames, False


# ------------------------------------------------------------------- 18. roam
def anim_roam():
    frames = []
    n = 8
    dys = [0, -1, -1, 0, 0, -1, -1, 0]
    dxs = [0, 1, 1, 0, 0, -1, -1, 0]
    legs_sched = [
        [(0, 0), (0, 0)],
        [(1, -1), (-1, 0)],
        [(1, 0), (-1, 0)],
        [(0, 0), (0, 0)],
        [(0, 0), (0, 0)],
        [(-1, 0), (1, -1)],
        [(-1, 0), (1, 0)],
        [(0, 0), (0, 0)],
    ]
    la = ['down_wave', 'out', 'out', 'down', 'down', 'out', 'out', 'down_wave']
    ra = ['down', 'out', 'out', 'down_wave', 'down', 'out', 'out', 'down']
    mouths = ['smile', 'open', 'smile', 'smile', 'smile', 'open', 'smile', 'smile']
    for i in range(n):
        p = A.base_pose(eyes='open' if i not in (3, 7) else 'happy', mouth=mouths[i], blush=1,
                        brows='up' if i % 2 else 'neutral', arm_l=la[i], arm_r=ra[i],
                        dx=dxs[i], dy=dys[i], legs=legs_sched[i],
                        head_dx=(-1 if i in (1, 2, 3) else (1 if i in (5, 6, 7) else 0)))
        def fx(canvas, pose, i=i):
            d = A._d(canvas)
            for k in range(2):
                px = 24 - ((i + k) % 3) * 2
                py = 77 - ((i + k) % 2)
                d.ellipse((px - 1, py - 1, px + 1, py + 1), fill=rgba('#dde9fa'))
            if i in (1, 5):
                star(canvas, 13, 36, color=C['WHITE'], small=True)
            if i in (2, 6):
                star(canvas, 68, 34, color=C['YELLOW'], small=True)
        frames.append((R(p, effects=fx), 102))
    return frames, True


# --------------------------------------------------------------- 19. poke-left
def anim_poke_left():
    frames = []
    n = 8
    eyes = ['wide', 'wide', 'open', 'happy', 'happy', 'open', 'happy', 'open']
    mouths = ['o', 'o', 'smile', 'grin', 'grin', 'smile', 'smile', 'smile']
    arms = ['out', 'up', 'up', 'up', 'down_wave', 'down', 'down', 'down']
    dys = [0, -1, -1, 0, 0, 0, 0, 0]
    dxs = [0, 1, 1, 1, 0, 0, 0, 0]
    blush = [1, 2, 2, 2, 2, 2, 1, 1]
    for i in range(n):
        p = A.base_pose(eyes=eyes[i], gaze=(-1, 0), mouth=mouths[i], brows='up' if i < 4 else 'neutral',
                        blush=blush[i], arm_l=arms[i], arm_r='down', front_arms='l',
                        dy=dys[i], dx=dxs[i], hand_l='fist' if arms[i] == 'up' else 'open')
        def fx(canvas, pose, i=i):
            if i < 2:
                # 被戳到的小惊叹线
                d = A._d(canvas)
                for (x0, y0, x1, y1) in ((12, 22, 15, 24), (17, 16, 19, 20), (7, 30, 11, 31)):
                    d.line([(x0, y0), (x1, y1)], fill=C['YELLOW'])
            if i in (3, 4, 5):
                heart(canvas, 15, 29 - (i - 3) * 3, color=C['PINK'], small=True)
            if i in (6, 7):
                star(canvas, 17, 27 - (i - 6) * 2, color=C['YELLOW'], small=True)
        frames.append((R(p, effects=fx), 105))
    return frames, False


# -------------------------------------------------------------- 20. poke-right
def anim_poke_right():
    frames = []
    n = 8
    eyes = ['wide', 'wide', 'open', 'happy', 'wink_r', 'open', 'happy', 'open']
    mouths = ['o', 'o', 'smile', 'open', 'grin', 'smile', 'smile', 'smile']
    arms = ['out', 'up', 'up', 'up', 'down_wave', 'down', 'down', 'down']
    dys = [0, -1, -1, 0, 0, 0, 0, 0]
    dxs = [0, -1, -1, -1, 0, 0, 0, 0]
    blush = [1, 2, 2, 2, 2, 2, 1, 1]
    for i in range(n):
        p = A.base_pose(eyes=eyes[i], gaze=(1, 0), mouth=mouths[i], brows='up' if i < 4 else 'neutral',
                        blush=blush[i], arm_r=arms[i], arm_l='down', front_arms='r',
                        dy=dys[i], dx=dxs[i], hand_r='fist' if arms[i] == 'up' else 'open')
        def fx(canvas, pose, i=i):
            if i < 2:
                d = A._d(canvas)
                for (x0, y0, x1, y1) in ((68, 22, 65, 24), (63, 16, 61, 20), (73, 30, 69, 31)):
                    d.line([(x0, y0), (x1, y1)], fill=C['YELLOW'])
            if i in (3, 4, 5):
                heart(canvas, 65, 29 - (i - 3) * 3, color=C['PINK'], small=True)
            if i in (6, 7):
                star(canvas, 63, 27 - (i - 6) * 2, color=C['YELLOW'], small=True)
        frames.append((R(p, effects=fx), 105))
    return frames, False


# ------------------------------------------------------------------ 21. tickle
def anim_tickle():
    frames = []
    n = 12
    eyes = ['squeeze_laugh', 'squeeze', 'happy', 'squeeze_laugh', 'squeeze', 'squeeze_laugh',
            'happy', 'squeeze', 'squeeze_laugh', 'happy', 'squeeze', 'squeeze_laugh']
    mouths = ['grin', 'big', 'grin', 'big', 'grin', 'big', 'grin', 'big', 'grin', 'big', 'grin', 'big']
    la = ['flail', 'up', 'out', 'up', 'flail', 'out', 'up', 'out', 'flail', 'up', 'out', 'up']
    ra = ['out', 'flail', 'up', 'out', 'flail', 'up', 'out', 'up', 'out', 'flail', 'out', 'up']
    dxs = [0, 1, 0, -1, 0, 1, 0, -1, 0, 1, 0, -1]
    dys = [0, -1, 0, -1, -1, 0, -1, 0, -1, -1, 0, -1]
    for i in range(n):
        p = A.base_pose(eyes=eyes[i], mouth=mouths[i], blush=2, brows='up',
                        arm_l=la[i], arm_r=ra[i], front_arms='both', dx=dxs[i], dy=dys[i],
                        legs=[((0, 0), (0, 0)), ((1, 0), (-1, 0)), ((0, 0), (0, 0)), ((-1, 0), (1, 0))][i % 4])
        def fx(canvas, pose, i=i):
            # 哈哈
            outlined_glyph(canvas, 'H', 54, 15 + (i % 2), C['PINK'], px=2)
            outlined_glyph(canvas, 'a', 65, 19 + (i % 2), C['PINK'], px=2)
            outlined_glyph(canvas, 'H', 5, 22 - (i % 2), C['YELLOW'], px=1)
            outlined_glyph(canvas, 'a', 11, 25 - (i % 2), C['YELLOW'], px=1)
            # 笑出的泪花
            if i % 2 == 0:
                drop(canvas, 23, 41, color=C['WHALE'], px=1)
            else:
                drop(canvas, 57, 41, color=C['WHALE'], px=1)
            for k, (x, y) in enumerate(((28, 9), (42, 7), (70, 42), (9, 40))):
                if (i + k) % 3 == 0:
                    star(canvas, x, y, color=C['YELLOW'], small=True)
        frames.append((R(p, effects=fx), 92))
    return frames, False


# -------------------------------------------------------------------- 22. drag
def anim_drag():
    frames = []
    n = 8
    dys = [-2, -3, -2, -2, -2, -3, -2, -2]
    dxs = [-1, 0, 1, 1, 0, -1, -1, 0]
    legs_sched = [
        [(0, 1), (-1, 0)],
        [(1, 0), (-1, 1)],
        [(0, 1), (-1, 0)],
        [(1, 0), (-1, 1)],
        [(0, 1), (-1, 0)],
        [(1, 0), (-1, 1)],
        [(0, 1), (-1, 0)],
        [(1, 0), (-1, 1)],
    ]
    mouths = ['o', 'open', 'o', 'o', 'open', 'o', 'o', 'open']
    for i in range(n):
        p = A.base_pose(eyes='wide', gaze=(0, 0), mouth=mouths[i], brows='up', blush=2,
                        arm_l='flail', arm_r='flail', front_arms='both', dy=dys[i], dx=dxs[i],
                        legs=legs_sched[i], hand_l='open', hand_r='open', head_dy=0)
        def fx(canvas, pose, i=i):
            drop(canvas, 59, 27 + (i % 3), color=C['WHALE'], px=1)
            d = A._d(canvas)
            # 晃动的速度线
            for k, (x, y) in enumerate(((8, 38), (10, 46), (72, 36), (69, 44))):
                if (i + k) % 2 == 0:
                    d.line([(x, y), (x - 2 if x < 40 else x + 2, y + 2)], fill=C['BLUE_HI'])
            star(canvas, 13 + (i % 3) * 2, 26, color=C['YELLOW'], small=True)
        frames.append((R(p, effects=fx), 100))
    return frames, True


# name -> (builder, Chinese title, role)
ANIMS = [
    ('idle', anim_idle, '待机·眨眼轻摇', 'idle'),
    ('idle-look', anim_idle_look, '待机·左顾右盼', 'idlePool'),
    ('idle-spout', anim_idle_spout, '待机·徽章鲸鱼吐泡泡', 'idlePool'),
    ('thinking', anim_thinking, '思考·歪头托下巴', 'thinking'),
    ('typing', anim_typing, '工作·认真敲电脑', 'working/tier1'),
    ('building', anim_building, '工作·搭积木塔', 'working/tier3'),
    ('music', anim_music, '工作/空闲·戴耳机听歌', 'working/tier2,juggling/tier1'),
    ('conducting', anim_conducting, '协作·拿平板指挥 Agent', 'juggling/tier2'),
    ('error', anim_error, '遇困难·挠头问号', 'error'),
    ('happy', anim_happy, '完成·举双手欢呼', 'attention'),
    ('smile-hearts', anim_smile_hearts, '彩蛋·捧脸冒爱心', 'bonus'),
    ('thumbs-up', anim_thumbs_up, '彩蛋·眨眼竖大拇指', 'bonus'),
    ('notification', anim_notification, '提醒·挥手感叹号', 'notification'),
    ('compacting', anim_compacting, '整理·拿扫帚扫地', 'sweeping'),
    ('carrying', anim_carrying, '搬运·抱一摞书', 'carrying'),
    ('sleeping', anim_sleeping, '打盹·Zzz', 'sleeping'),
    ('waking', anim_waking, '醒来·伸懒腰', 'waking'),
    ('roam', anim_roam, '散步·晃悠', 'roam'),
    ('poke-left', anim_poke_left, '戳左·惊讶捂手', 'reaction/tapLeft'),
    ('poke-right', anim_poke_right, '戳右·眨眼回应', 'reaction/tapRight'),
    ('tickle', anim_tickle, '挠痒·笑到眯眼', 'reaction/tickle'),
    ('drag', anim_drag, '拖拽·手忙脚乱', 'reaction/drag'),
]
