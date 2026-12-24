# -*- coding: utf-8 -*-
"""小鲸童 Deepy Boy · 原创像素绘制引擎

全部图形由本文件中的几何图元程序化绘制，不使用任何第三方角色或素材。
画布 80×80 逻辑像素，EXPORT=3 倍最近邻导出（pack.json: scale=3）。
"""
import math

from PIL import Image, ImageDraw, ImageFilter

W = 80
H = 90
EXPORT = 3


def rgba(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


C = dict(
    OUT='#1b2342',
    SKIN='#ffd9be', SKIN_SH='#f3b797', SKIN_DK='#e39a7c',
    BLUSH='#ff96a6', BLUSH_SOFT='#ffb3bd',
    HAIR='#273565', HAIR_DK='#182247', HAIR_HI='#4169bd', HAIR_HI2='#6d9cf0', HAIR_LINE='#1a2648',
    EYE_W='#ffffff', EYE_DK='#17294f', IRIS_TOP='#1c4da6', IRIS_MAIN='#2f7be0', IRIS_LOW='#72c0ff',
    PUPIL='#0e1c3b', MOUTH='#7c3547', TONGUE='#ff8b9c', NOSE='#e7a284', TEETH='#ffffff',
    BLUE='#2d78e2', BLUE_DK='#1e57b3', BLUE_HI='#66b2ff', SLEEVE='#3b8af0', SLEEVE_SH='#2a6fd0',
    CREAM='#f7fbff', CREAM_SH='#c8dcf4', STRING='#e9f3ff',
    NAVY='#2c4c88', NAVY_DK='#1a2d52', NAVY_HI='#4270b8', STRIPE='#f2f8ff',
    SOCK='#ffffff', SOCK_SH='#cfdcf0',
    SHOE='#2e70de', SHOE_HI='#6ab0ff', SHOE_DK='#1e51ad', SOLE='#f8fbff',
    WHALE='#59ccff', WHALE_DK='#289be6', WHALE_BELLY='#e6faff', BADGE='#f9fdff', BADGE_SH='#cfe6fb',
    YELLOW='#ffd166', GOLD='#f5a623', PINK='#ff7e9d', PINK_DK='#e6537c', MINT='#7be3c4',
    CORAL='#ff8a7a', PURPLE='#a78bfa', ORANGE='#ffab5e', RED='#ff6b6b', SLATE='#3a4b6b',
    SCREEN='#9fe8ff', SCREEN_DK='#58b8e8', GREY='#b8c7df', WHITE='#ffffff', SHADOW='#1b2342',
)
C = {k: rgba(v) if isinstance(v, str) else v for k, v in C.items()}
OUTLINE = C['OUT']


# ----------------------------------------------------------------- primitives
def new_layer():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def _d(layer):
    return ImageDraw.Draw(layer)


def ell(layer, box, fill):
    ImageDraw.Draw(layer).ellipse(box, fill=fill)


def rect(layer, box, fill):
    ImageDraw.Draw(layer).rectangle(box, fill=fill)


def rrect(layer, box, radius, fill):
    ImageDraw.Draw(layer).rounded_rectangle(box, radius=radius, fill=fill)


def poly(layer, pts, fill):
    ImageDraw.Draw(layer).polygon(pts, fill=fill)


def line(layer, pts, fill, width=1):
    ImageDraw.Draw(layer).line(pts, fill=fill, width=width)


def arc(layer, box, start, end, fill, width=2):
    ImageDraw.Draw(layer).arc(box, start, end, fill=fill, width=width)


def pie(layer, box, start, end, fill):
    ImageDraw.Draw(layer).pieslice(box, start, end, fill=fill)


def capsule(layer, p0, p1, r, fill):
    """圆头粗线段（由一串实心圆组成）。"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = max(abs(dx), abs(dy))
    steps = max(1, int(length * 2.5))
    d = _d(layer)
    for i in range(steps + 1):
        t = i / steps
        x = p0[0] + dx * t
        y = p0[1] + dy * t
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def add_part(canvas, layer, t=1, outline=OUTLINE):
    """把独立部件连同 1px 深色描边合成到画布上。"""
    if t:
        a = layer.getchannel('A').point(lambda v: 255 if v >= 128 else 0)
        dil = a.filter(ImageFilter.MaxFilter(2 * t + 1))
        ol = Image.new('RGBA', (W, H), outline)
        ol.putalpha(dil)
        canvas.alpha_composite(ol)
    canvas.alpha_composite(layer)


def blit(canvas, layer, dx=0, dy=0):
    dx, dy = int(round(dx)), int(round(dy))
    if dx == 0 and dy == 0:
        canvas.alpha_composite(layer)
        return
    tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    tmp.paste(layer, (dx, dy))
    canvas.alpha_composite(tmp)


# ------------------------------------------------------------------- face bits
def draw_open_eye(layer, cx, cy, gaze=(0, 0), wide=False, closed_happy=False):
    """明亮的大眼睛：深色眼线 + 眼白 + 蓝色渐变虹膜 + 双高光。"""
    d = _d(layer)
    gx, gy = gaze
    if wide:
        d.ellipse((cx - 5, cy - 6, cx + 5, cy + 5), fill=C['EYE_DK'])
        d.ellipse((cx - 4, cy - 5, cx + 4, cy + 4), fill=C['EYE_W'])
        d.ellipse((cx - 2 + gx, cy - 2 + gy, cx + 2 + gx, cy + 3 + gy), fill=C['IRIS_MAIN'])
        d.ellipse((cx - 1 + gx, cy - 1 + gy, cx + 1 + gx, cy + 1 + gy), fill=C['PUPIL'])
        d.ellipse((cx - 3 + gx, cy - 4 + gy, cx - 2 + gx, cy - 2 + gy), fill=C['WHITE'])
        d.point((cx + 2 + gx, cy + 2 + gy), fill=C['WHITE'])
        return
    # 眼线
    d.ellipse((cx - 4, cy - 5, cx + 4, cy + 4), fill=C['EYE_DK'])
    # 眼白
    d.ellipse((cx - 3, cy - 4, cx + 3, cy + 3), fill=C['EYE_W'])
    # 虹膜：上深下亮
    d.ellipse((cx - 2 + gx, cy - 3 + gy, cx + 2 + gx, cy + 3 + gy), fill=C['IRIS_MAIN'])
    d.ellipse((cx - 2 + gx, cy - 3 + gy, cx + 2 + gx, cy - 1 + gy), fill=C['IRIS_TOP'])
    d.ellipse((cx - 1 + gx, cy + 1 + gy, cx + 1 + gx, cy + 2 + gy), fill=C['IRIS_LOW'])
    # 瞳孔
    d.ellipse((cx - 1 + gx, cy - 1 + gy, cx + 1 + gx, cy + 1 + gy), fill=C['PUPIL'])
    # 高光
    d.rectangle((cx - 2 + gx, cy - 3 + gy, cx - 1 + gx, cy - 2 + gy), fill=C['WHITE'])
    d.point((cx + 1 + gx, cy + 1 + gy), fill=C['WHITE'])


def draw_blink_eye(layer, cx, cy, thick=2):
    arc(layer, (cx - 4, cy - 1, cx + 4, cy + 3), 20, 160, C['EYE_DK'], thick)


def draw_happy_eye(layer, cx, cy, thick=2):
    arc(layer, (cx - 4, cy - 4, cx + 4, cy + 3), 200, 340, C['EYE_DK'], thick)


def draw_squeeze_eye(layer, cx, cy, side):
    """> < 眯眼笑。side: -1 左眼, +1 右眼。"""
    d = _d(layer)
    if side < 0:
        d.line([(cx - 4, cy - 3), (cx + 3, cy), (cx - 4, cy + 3)], fill=C['EYE_DK'], width=2)
    else:
        d.line([(cx + 4, cy - 3), (cx - 3, cy), (cx + 4, cy + 3)], fill=C['EYE_DK'], width=2)


def draw_mouth(layer, cx, cy, kind='smile'):
    d = _d(layer)
    if kind == 'smile':
        # 温柔的微笑弧线
        for (x, y) in [(-4, -1), (-3, 0), (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1), (3, 0), (4, -1)]:
            d.point((cx + x, cy + y), fill=C['MOUTH'])
            d.point((cx + x, cy + y + 1), fill=C['MOUTH'])
    elif kind == 'grin':
        # 露齿大笑
        d.ellipse((cx - 4, cy - 1, cx + 4, cy + 4), fill=C['MOUTH'])
        d.rectangle((cx - 3, cy, cx + 3, cy), fill=C['TEETH'])
        d.ellipse((cx - 2, cy + 2, cx + 2, cy + 5), fill=C['TONGUE'])
        d.rectangle((cx - 4, cy - 1, cx + 4, cy + 4), outline=C['MOUTH'])
    elif kind == 'open':
        d.ellipse((cx - 3, cy - 1, cx + 3, cy + 4), fill=C['MOUTH'])
        d.ellipse((cx - 2, cy + 2, cx + 2, cy + 4), fill=C['TONGUE'])
    elif kind == 'big':
        d.ellipse((cx - 3, cy - 1, cx + 3, cy + 4), fill=C['MOUTH'])
        d.rectangle((cx - 2, cy, cx + 2, cy), fill=C['TEETH'])
        d.ellipse((cx - 2, cy + 2, cx + 2, cy + 4), fill=C['TONGUE'])
    elif kind == 'o':
        d.ellipse((cx - 2, cy - 1, cx + 2, cy + 3), fill=C['MOUTH'])
        d.ellipse((cx - 1, cy + 1, cx + 1, cy + 3), fill=C['TONGUE'])
    elif kind == 'yawn':
        d.ellipse((cx - 3, cy - 3, cx + 3, cy + 5), fill=C['MOUTH'])
        d.ellipse((cx - 2, cy + 2, cx + 2, cy + 5), fill=C['TONGUE'])
    elif kind == 'flat':
        d.rectangle((cx - 2, cy + 1, cx + 2, cy + 2), fill=C['MOUTH'])
    elif kind == 'wavy':
        for i, (x, y) in enumerate([(-3, 0), (-2, 1), (-1, 0), (0, 0), (1, 0), (2, -1), (3, 0)]):
            d.rectangle((cx + x, cy + y, cx + x, cy + y + 1), fill=C['MOUTH'])
    elif kind == 'smirk':
        d.line([(cx - 3, cy + 1), (cx + 1, cy + 2), (cx + 4, cy)], fill=C['MOUTH'], width=2)
    elif kind == 'pout':
        d.rectangle((cx - 2, cy, cx + 2, cy + 1), fill=C['MOUTH'])
        d.point((cx, cy + 1), fill=C['MOUTH'])


def make_head(pose):
    """头部：后发、圆脸、耳朵、刘海、呆毛、眼睛、眉、鼻、嘴、腮红。"""
    layer = new_layer()
    d = _d(layer)
    eyes = pose.get('eyes', 'open')
    gaze = pose.get('gaze', (0, 0))
    mouth = pose.get('mouth', 'smile')
    blush = pose.get('blush', 1)
    brows = pose.get('brows', 'neutral')

    # 耳朵
    d.ellipse((23, 34, 29, 42), fill=C['SKIN'])
    d.ellipse((51, 34, 57, 42), fill=C['SKIN'])
    d.ellipse((25, 37, 27, 40), fill=C['SKIN_DK'])
    d.ellipse((53, 37, 55, 40), fill=C['SKIN_DK'])

    # 后发
    d.ellipse((22, 16, 58, 46), fill=C['HAIR'])
    # 脸颊两侧的小发束
    d.polygon([(24, 34), (23, 42), (26, 40), (27, 35)], fill=C['HAIR'])
    d.polygon([(56, 34), (57, 42), (54, 40), (53, 35)], fill=C['HAIR'])

    # 圆脸
    d.ellipse((26, 24, 54, 50), fill=C['SKIN'])
    # 下巴柔光 / 脸侧阴影
    d.arc((26, 24, 54, 50), 30, 150, fill=rgba('#ffe4cf'), width=1)

    # 前发：顶部发盖 + 分束刘海
    d.pieslice((23, 16, 57, 40), 180, 360, fill=C['HAIR'])
    bangs = [
        [(24, 28), (25, 23), (30, 21), (34, 23), (34, 28), (31, 31), (28, 32), (26, 30)],
        [(32, 23), (39, 21), (41, 26), (40, 30), (37, 33), (35, 31), (35, 27)],
        [(38, 21), (46, 22), (47, 27), (45, 31), (42, 30), (41, 25)],
        [(45, 22), (55, 24), (56, 30), (53, 32), (50, 30), (49, 27), (46, 27)],
    ]
    for pts in bangs:
        d.polygon(pts, fill=C['HAIR'])
    # 刘海边缘的深色勾线
    d.line([(25, 29), (28, 32), (31, 31)], fill=C['HAIR_LINE'])
    d.line([(36, 32), (39, 31), (41, 27)], fill=C['HAIR_LINE'])
    d.line([(43, 30), (46, 29), (50, 31), (54, 31)], fill=C['HAIR_LINE'])
    # 发丝高光
    d.polygon([(28, 23), (31, 20), (37, 19), (40, 19), (36, 21), (31, 23), (29, 26)], fill=C['HAIR_HI'])
    d.polygon([(29, 24), (32, 21), (35, 20), (33, 22), (30, 25)], fill=C['HAIR_HI2'])
    d.polygon([(44, 20), (48, 20), (52, 22), (49, 22), (46, 22)], fill=C['HAIR_HI'])
    d.polygon([(52, 25), (54, 26), (55, 28), (53, 27)], fill=C['HAIR_HI'])
    # 呆毛
    d.polygon([(37, 18), (38, 13), (41, 10), (44, 9), (42, 12), (41, 15), (43, 17)], fill=C['HAIR'])
    d.line([(39, 13), (41, 11)], fill=C['HAIR_HI2'])

    # 眉毛
    if brows == 'neutral':
        d.line([(30, 30), (35, 29)], fill=C['HAIR'], width=2)
        d.line([(45, 29), (50, 30)], fill=C['HAIR'], width=2)
    elif brows == 'up':
        d.line([(30, 28), (35, 27)], fill=C['HAIR'], width=2)
        d.line([(45, 27), (50, 28)], fill=C['HAIR'], width=2)
    elif brows == 'worry':
        d.line([(30, 31), (35, 28)], fill=C['HAIR'], width=2)
        d.line([(45, 28), (50, 31)], fill=C['HAIR'], width=2)
    elif brows == 'confused':
        d.line([(30, 29), (35, 28)], fill=C['HAIR'], width=2)
        d.line([(45, 27), (50, 30)], fill=C['HAIR'], width=2)
    elif brows == 'down':
        d.line([(30, 28), (35, 30)], fill=C['HAIR'], width=2)
        d.line([(45, 30), (50, 28)], fill=C['HAIR'], width=2)

    # 眼睛
    lc, rc, cy = 33, 47, 37
    if eyes == 'open':
        draw_open_eye(layer, lc, cy, gaze)
        draw_open_eye(layer, rc, cy, gaze)
    elif eyes == 'wide':
        draw_open_eye(layer, lc, cy, gaze, wide=True)
        draw_open_eye(layer, rc, cy, gaze, wide=True)
    elif eyes == 'blink':
        draw_blink_eye(layer, lc, cy + 1)
        draw_blink_eye(layer, rc, cy + 1)
    elif eyes == 'closed':
        draw_blink_eye(layer, lc, cy + 2)
        draw_blink_eye(layer, rc, cy + 2)
    elif eyes == 'happy':
        draw_happy_eye(layer, lc, cy)
        draw_happy_eye(layer, rc, cy)
    elif eyes == 'wink_l':
        draw_happy_eye(layer, lc, cy)
        draw_open_eye(layer, rc, cy, gaze)
    elif eyes == 'wink_r':
        draw_open_eye(layer, lc, cy, gaze)
        draw_happy_eye(layer, rc, cy)
    elif eyes == 'squeeze':
        draw_squeeze_eye(layer, lc, cy, -1)
        draw_squeeze_eye(layer, rc, cy, 1)
    elif eyes == 'squeeze_laugh':
        # 一边眯眼一边弯眼，笑到流泪
        draw_happy_eye(layer, lc, cy)
        draw_squeeze_eye(layer, rc, cy, 1)
    elif eyes == 'look':
        draw_open_eye(layer, lc, cy, gaze)
        draw_open_eye(layer, rc, cy, gaze)

    # 腮红
    if blush >= 1:
        col = C['BLUSH_SOFT'] if blush == 1 else C['BLUSH']
        d.ellipse((27, 41, 33, 44), fill=col)
        d.ellipse((47, 41, 53, 44), fill=col)
        if blush >= 2:
            for bx in (28, 30, 32, 48, 50, 52):
                d.point((bx, 42), fill=C['PINK_DK'])

    # 鼻子
    d.point((39, 42), fill=C['NOSE'])
    d.point((40, 42), fill=C['NOSE'])

    # 嘴巴
    draw_mouth(layer, 40, 44, mouth)

    # 汗滴 / 泪珠属于头部表情的一部分时由 effects 画
    return layer


# ---------------------------------------------------------------------- body
def make_torso(pose):
    layer = new_layer()
    d = _d(layer)
    # 脖子
    d.rectangle((37, 46, 43, 53), fill=C['SKIN_SH'])
    # 手掌/手臂在身后不画
    # 连帽衫主体
    d.rounded_rectangle((28, 49, 52, 65), radius=6, fill=C['BLUE'])
    # 下摆罗纹
    d.rounded_rectangle((29, 61, 51, 65), radius=3, fill=C['BLUE'])
    d.line([(30, 64), (50, 64)], fill=C['BLUE_DK'])
    # 肩侧暗部
    d.arc((28, 49, 52, 66), 70, 110, fill=C['BLUE_DK'], width=1)
    # 帽兜白色内衬（在脖子后翻出来的一圈）
    d.ellipse((30, 45, 50, 56), fill=C['CREAM'])
    d.ellipse((30, 45, 50, 55), outline=C['CREAM_SH'], width=1)
    # 脖子从帽兜中露出
    d.rectangle((36, 46, 44, 53), fill=C['SKIN_SH'])
    d.rounded_rectangle((36, 47, 44, 53), radius=3, fill=C['SKIN_SH'])
    # 帽兜左右小耳朵（连帽衫的帽子边）
    d.ellipse((27, 48, 35, 54), fill=C['BLUE_DK'])
    d.ellipse((45, 48, 53, 54), fill=C['BLUE_DK'])
    d.ellipse((29, 49, 34, 53), fill=C['CREAM'])
    d.ellipse((46, 49, 51, 53), fill=C['CREAM'])

    # 抽绳
    for sx, sy in ((36, 52), (44, 52)):
        d.line([(sx, sy), (sx - (1 if sx < 40 else -1), sy + 6)], fill=C['STRING'])
        d.rectangle((sx - (1 if sx < 40 else -1) - 1, sy + 6, sx - (1 if sx < 40 else -1) + 1, sy + 8), fill=C['CREAM'])

    # 前袋：白色弧形袋口线
    d.arc((31, 57, 49, 67), 200, 340, fill=C['BLUE_HI'], width=1)
    d.line([(33, 61), (37, 63)], fill=C['BLUE_HI'])
    d.line([(47, 61), (43, 63)], fill=C['BLUE_HI'])

    # 胸前原创小鲸鱼徽章（白底圆章 + 浅蓝小鲸鱼）
    d.ellipse((32, 53, 48, 63), fill=C['BADGE'])
    d.arc((32, 53, 48, 63), 20, 160, fill=C['BADGE_SH'], width=1)
    # 小鲸鱼身体
    d.ellipse((35, 56, 43, 61), fill=C['WHALE'])
    d.ellipse((36, 59, 42, 61), fill=C['WHALE_BELLY'])
    # 小尾巴
    d.polygon([(42, 57), (45, 55), (46, 56), (44, 58), (46, 60), (44, 60)], fill=C['WHALE_DK'])
    # 小眼睛
    d.point((37, 58), fill=C['NAVY_DK'])
    # 喷水小水珠
    d.point((38, 54), fill=C['WHALE_DK'])
    d.point((39, 54), fill=C['WHALE'])
    d.point((40, 55), fill=C['WHALE_DK'])
    d.point((38, 55), fill=C['WHALE'])
    # 小鳍
    d.point((39, 59), fill=C['WHALE_DK'])
    return layer


def make_shorts(pose):
    layer = new_layer()
    d = _d(layer)
    d.rounded_rectangle((30, 62, 50, 72), radius=4, fill=C['NAVY'])
    # 白边运动条纹
    d.rectangle((30, 65, 31, 71), fill=C['STRIPE'])
    d.rectangle((49, 65, 50, 71), fill=C['STRIPE'])
    # 中间裤缝
    d.line([(40, 67), (40, 72)], fill=C['NAVY_DK'])
    d.line([(32, 71), (38, 71)], fill=C['NAVY_DK'])
    d.line([(42, 71), (48, 71)], fill=C['NAVY_DK'])
    # 裤腰暗边
    d.line([(34, 62), (46, 62)], fill=C['NAVY_HI'])
    return layer


def make_legs(pose):
    """两条腿（皮肤+白袜+运动鞋）。leg_off: [(dx,dy),(dx,dy)] 左右脚偏移。"""
    layer = new_layer()
    d = _d(layer)
    offs = pose.get('legs', [(0, 0), (0, 0)])
    for i, (ox, oy) in enumerate(offs):
        ox, oy = int(ox), int(oy)
        if i == 0:
            lx0, lx1, sx0, sx1 = 34, 38, 31, 39
        else:
            lx0, lx1, sx0, sx1 = 42, 46, 41, 49
        # 小腿（皮肤）
        d.rounded_rectangle((lx0 + ox, 69 + oy, lx1 + ox, 74 + oy), radius=2, fill=C['SKIN'])
        d.rectangle((lx0 + ox, 69 + oy, lx0 + ox, 71 + oy), fill=C['SKIN_SH'])
        # 白袜
        d.rounded_rectangle((lx0 - 1 + ox, 72 + oy, lx1 + 1 + ox, 75 + oy), radius=2, fill=C['SOCK'])
        d.line([(lx0 + ox, 73 + oy), (lx1 + ox, 73 + oy)], fill=C['SOCK_SH'])
        # 运动鞋
        d.rounded_rectangle((sx0 + ox, 74 + oy, sx1 + ox, 78 + oy), radius=2, fill=C['SHOE'])
        d.rectangle((sx0 + ox + 1, 75 + oy, sx1 + ox - 3, 75 + oy), fill=C['SHOE_HI'])
        # 白色鞋头与鞋底
        d.rounded_rectangle((sx1 + ox - 3, 75 + oy, sx1 + ox, 78 + oy), radius=1, fill=C['SOLE'])
        d.line([(sx0 + ox + 1, 78 + oy), (sx1 + ox, 78 + oy)], fill=C['SOLE'])
        # 鞋带
        d.point((sx0 + ox + 3, 75 + oy), fill=C['CREAM'])
        d.point((sx0 + ox + 5, 76 + oy), fill=C['CREAM'])
    return layer


# ----------------------------------------------------------------------- arms
def mirror_pt(p):
    return (W - p[0], p[1])


ARM_POSES = {
    # 名称: (左臂 (肩→肘→手), 右臂是否镜像)
    'down': ((31, 52), (27.5, 57), (27.5, 62)),
    'down_in': ((31, 52), (29, 57), (30.5, 62)),
    'down_wave': ((31, 52), (26.5, 57), (25.5, 62)),
    'out': ((31, 52), (26, 56), (22, 60)),
    'up': ((31, 52), (25, 48), (24, 36)),
    'up_wide': ((31, 52), (23, 51), (19, 40)),
    'cheer': ((31, 52), (23, 50), (19, 35)),
    'cheek': ((31, 52), (26, 58), (30.5, 45)),
    'chin': ((31, 52), (29, 58), (38, 46)),
    'scratch': ((31, 52), (23, 45), (33, 27)),
    'type': ((31, 52), (28, 59), (35, 64)),
    'tablet': ((31, 52), (27, 58), (32.5, 60)),
    'point': ((49, 52), (55, 53), (61, 50)),
    'wave': ((49, 52), (55, 48), (57, 39)),
    'drag': ((31, 52), (23, 48), (18, 42)),
    'flail': ((31, 52), (24, 55), (19, 50)),
    'carry': ((31, 52), (27, 57), (30, 59)),
    'hold_side': ((31, 52), (26, 56), (28, 59)),
    'sweep_l': ((31, 52), (29, 58), (33, 61)),
    'sweep_r': ((49, 52), (48, 56), (42, 59)),
    'music_l': ((31, 52), (26, 56), (28, 48)),
    'music_r': ((49, 52), (54, 56), (52, 48)),
    'sleep_l': ((31, 52), (29, 58), (31, 63)),
    'sleep_r': ((49, 52), (51, 58), (49, 63)),
    'hips_l': ((31, 52), (25, 57), (29, 61)),
    'hips_r': ((49, 52), (55, 57), (51, 61)),
    'think_l': ((31, 52), (28, 58), (36, 47)),
    'think_r': ((49, 52), (52, 58), (44, 47)),
}

# 这些名称的坐标本来就写在右臂一侧，右侧使用时不再镜像。
RIGHT_NATIVE_ARMS = {'point', 'wave'}


def make_arm(pose):
    """绘制手臂层：返回 (back_layer, front_layer)。

    pose['arm_l'/'arm_r'] 为 ARM_POSES 名称或自定义 (肩,肘,手) 三元组。
    pose['front_arms'] 为 True 时，整层在头部之后绘制（手搭脸、敲键盘等）。
    pose['back_arm'] 可选 'l'/'r'，该侧手臂放在身体后面。
    pose['hand_l'/'hand_r']：'open' | 'point' | 'fist' | 'none'
    """
    back = new_layer()
    front = new_layer()
    front_flag = pose.get('front_arms', False)
    specs = {}
    for side in ('l', 'r'):
        name = pose.get('arm_' + side, 'down')
        if isinstance(name, str):
            pts = ARM_POSES.get(name, ARM_POSES['down'])
            if side == 'r' and name not in RIGHT_NATIVE_ARMS and not name.endswith('_r'):
                pts = tuple(mirror_pt(p) for p in pts)
        else:
            pts = name
        specs[side] = pts
    for side in ('l', 'r'):
        pts = specs[side]
        if front_flag is True or front_flag == 'both':
            is_front = True
        elif front_flag in ('l', 'r'):
            is_front = (front_flag == side)
        else:
            is_front = False
        dest = front if is_front else back
        layer = new_layer()
        shoulder, elbow, wrist = pts
        # 袖管
        capsule(layer, shoulder, elbow, 2.7, C['SLEEVE'])
        capsule(layer, elbow, wrist, 2.4, C['SLEEVE'])
        # 袖子下缘暗部
        capsule(layer, (elbow[0] + 0.6, elbow[1] + 1.4), (wrist[0] + 0.4, wrist[1] + 1.0), 1.0, C['SLEEVE_SH'])
        # 白色袖口
        dxw, dyw = wrist[0] - elbow[0], wrist[1] - elbow[1]
        ln = math.hypot(dxw, dyw) or 1
        cuff = (wrist[0] - dxw / ln * 1.2, wrist[1] - dyw / ln * 1.2)
        d = _d(layer)
        d.ellipse((cuff[0] - 2.7, cuff[1] - 2.7, cuff[0] + 2.7, cuff[1] + 2.7), fill=C['CREAM'])
        # 手
        hand = pose.get('hand_' + side, 'open')
        if hand != 'none':
            hx, hy = wrist[0] + dxw / ln * 1.6, wrist[1] + dyw / ln * 1.6
            d.ellipse((hx - 2.4, hy - 2.4, hx + 2.4, hy + 2.4), fill=C['SKIN'])
            d.ellipse((hx - 1.1, hy + 0.6, hx + 1.5, hy + 2.2), fill=C['SKIN_SH'])
            if hand == 'point':
                # 伸出一根食指
                tx, ty = dxw / ln, dyw / ln
                tip = (hx + tx * 5.5, hy + ty * 5.5)
                capsule(layer, (hx, hy), tip, 1.15, C['SKIN'])
        if dest is not None:
            add_part(dest, layer)
    return back, front


# -------------------------------------------------------------------- compose
def render_char(pose):
    """渲染角色（不含道具和特效）。"""
    canvas = new_layer()
    legs = make_legs(pose)
    add_part(canvas, legs)
    shorts = make_shorts(pose)
    add_part(canvas, shorts)
    torso = make_torso(pose)
    add_part(canvas, torso)

    arms_back, arms_front = make_arm(pose)
    add_part(canvas, arms_back)
    head = make_head(pose)
    blit(canvas, head, pose.get('head_dx', 0), pose.get('head_dy', 0))
    return canvas, arms_front


def render(pose, props=None, effects=None):
    """完整一帧：角色 + 前置道具 + 前置手臂 + 特效。坐标均按 80×80 逻辑像素。"""
    canvas = new_layer()
    dx, dy = pose.get('dx', 0), pose.get('dy', 0)
    char, arms_front = render_char(pose)
    tmp = new_layer()
    blit(tmp, char, dx, dy)
    canvas.alpha_composite(tmp)
    if props:
        pl = props(pose)
        if pl is not None:
            blit(canvas, pl, dx, dy)
    if arms_front is not None:
        blit(canvas, arms_front, dx, dy)
    if effects:
        effects(canvas, pose)
    return canvas


def base_pose(**kw):
    p = dict(eyes='open', mouth='smile', blush=1, brows='neutral', gaze=(0, 0),
             arm_l='down', arm_r='down', hand_l='open', hand_r='open',
             legs=[(0, 0), (0, 0)], front_arms=False, dx=0, dy=0, head_dx=0, head_dy=0)
    p.update(kw)
    return p


# --------------------------------------------------------------- tiny glyphs
GLYPH = {
    '?': ["01110", "10001", "00001", "00010", "00100", "00000", "00100"],
    '!': ["00100", "00100", "00100", "00100", "00000", "00100", "00100"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    'z': ["00000", "00000", "11110", "00010", "00100", "01000", "11110"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'a': ["00000", "00000", "01110", "00001", "01111", "10001", "01111"],
    'h': ["10000", "10000", "10110", "11001", "10001", "10001", "10001"],
    '!': ["00100", "00100", "00100", "00100", "00000", "00100", "00100"],
    '♪': None,  # 用 draw_note
}

HEART = [".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."]
HEART_S = [".#.#.", "#####", "#####", ".###.", "..#.."]
STAR = ["...#...", "...#...", "..###..", "#######", "..###..", "...#...", "...#..."]
NOTE = ["....##", "....##", "...#.#", "...#..", "...#..", "...#..", "...#..", ".###..", "#####.", ".###.."]
NOTE_D = ["..#########", "..#.......#", "..#.......#", "..#.......#", "..#.......#", "..#.......#",
          "..#.......#", "###.....###", "####...####", ".##.....##."]
DROP = ["..#..", "..#..", ".###.", "#####", "#####", ".###."]
SPARK = ["..#..", "..#..", "#####", "..#..", "..#.."]


def stamp_pattern(canvas, rows, x, y, color, px=1, flip=False):
    d = _d(canvas)
    w = len(rows[0])
    for ry, row in enumerate(rows):
        for rx, c in enumerate(row):
            if c in '#1':
                xx = (w - 1 - rx) if flip else rx
                d.rectangle((x + xx * px, y + ry * px, x + xx * px + px - 1, y + ry * px + px - 1), fill=color)


def glyph(canvas, ch, x, y, color, px=1):
    stamp_pattern(canvas, GLYPH[ch], x, y, color, px)


def heart(canvas, cx, cy, color=None, small=False, px=1):
    color = color or C['PINK']
    pat = HEART_S if small else HEART
    stamp_pattern(canvas, pat, int(cx - len(pat[0]) * px / 2), int(cy - len(pat) * px / 2), color, px)


def star(canvas, cx, cy, color=None, px=1, small=False):
    color = color or C['YELLOW']
    pat = SPARK if small else STAR
    stamp_pattern(canvas, pat, int(cx - len(pat[0]) * px / 2), int(cy - len(pat) * px / 2), color, px)


def note(canvas, cx, cy, color=None, px=1, double=False, flip=False):
    color = color or C['PURPLE']
    pat = NOTE_D if double else NOTE
    stamp_pattern(canvas, pat, int(cx - len(pat[0]) * px / 2), int(cy - len(pat) * px / 2), color, px, flip=flip)


def drop(canvas, cx, cy, color=None, px=1):
    color = color or C['WHALE']
    stamp_pattern(canvas, DROP, int(cx - len(DROP[0]) * px / 2), int(cy - len(DROP) * px / 2), color, px)


def bubble(canvas, cx, cy, r, fill=None, edge=None, edge_w=1):
    d = _d(canvas)
    fill = fill or C['CREAM']
    edge = edge or C['BLUE_HI']
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=edge, width=edge_w)


def dot(canvas, x, y, color=None):
    color = color or C['OUT']
    _d(canvas).rectangle((x, y, x, y), fill=color)
