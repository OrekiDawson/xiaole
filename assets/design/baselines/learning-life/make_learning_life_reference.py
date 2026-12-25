#!/usr/bin/env python3
"""生成小鲸童学习与校园生活基准示意图（非定稿美术）。

运行：python3 make_learning_life_reference.py
默认使用 NotoSansCJK-Regular.ttc 的简体中文字面（索引 2）；
缺少中文字体时回退 Pillow 默认字体，图形与尺寸不变，字形会不同。
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent

PAPER = (247, 241, 231)
PAPER_2 = (251, 247, 239)
INK = (52, 73, 90)
MUTED = (120, 134, 142)
BLUE = (111, 168, 201)
DEEP_BLUE = (62, 111, 150)
TEAL = (78, 154, 149)
MINT = (156, 206, 190)
CORAL = (233, 154, 122)
YELLOW = (242, 201, 109)
PINK = (242, 184, 198)
CREAM = (255, 247, 234)
WOOD = (232, 196, 150)
WOOD_DARK = (196, 156, 113)
CHILD = (176, 194, 207)
CHILD_LINE = (96, 118, 136)
SOFT_BORDER = (226, 216, 203)

FONT_PATH = "/system/fonts/NotoSansCJK-Regular.ttc"
FONT_INDEX = 2
_fonts: dict[int, ImageFont.FreeTypeFont] = {}


def font(size: int) -> ImageFont.FreeTypeFont:
    if size not in _fonts:
        try:
            _fonts[size] = ImageFont.truetype(FONT_PATH, size, index=FONT_INDEX)
        except OSError:
            _fonts[size] = ImageFont.load_default()
    return _fonts[size]


def text(d, xy, s, size=22, fill=INK, anchor="la", bold=False):
    f = font(size)
    d.text(xy, s, font=f, fill=fill, anchor=anchor,
           stroke_width=1 if bold else 0, stroke_fill=fill)


def label_box(d, xy, s, size=18, fill=INK, bg=PAPER_2, anchor="la"):
    f = font(size)
    bbox = d.textbbox(xy, s, font=f, anchor=anchor, stroke_width=1)
    d.rounded_rectangle([bbox[0] - 6, bbox[1] - 4, bbox[2] + 6, bbox[3] + 4],
                        radius=8, fill=bg)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=1, stroke_fill=fill)


def panel(d, box, radius=22):
    d.rounded_rectangle(box, radius=radius, fill=PAPER_2,
                        outline=SOFT_BORDER, width=2)


def card(d, box, radius=14):
    d.rounded_rectangle(box, radius=radius, fill=CREAM,
                        outline=SOFT_BORDER, width=2)


def hdim(d, y, x1, x2, s, size=17, color=MUTED):
    d.line([(x1, y), (x2, y)], fill=color, width=2)
    for x in (x1, x2):
        d.line([(x, y - 5), (x, y + 5)], fill=color, width=2)
    label_box(d, ((x1 + x2) / 2, y - 14), s, size=size, fill=color, anchor="mb")


def vdim(d, x, y1, y2, s, size=17, color=MUTED, side="right"):
    d.line([(x, y1), (x, y2)], fill=color, width=2)
    for y in (y1, y2):
        d.line([(x - 5, y), (x + 5, y)], fill=color, width=2)
    if side == "left":
        label_box(d, (x - 10, (y1 + y2) / 2), s, size=size, fill=color, anchor="rm")
    else:
        label_box(d, (x + 10, (y1 + y2) / 2), s, size=size, fill=color, anchor="lm")


def seated_pose(d, hip_x, hip_y, scale, arm_to=None, floor_y=None):
    """面向右的简化坐姿示意；返回（眼睛位置，头中心）。人物非角色设计。"""
    shoulder = (hip_x + 6 * scale, hip_y - 40 * scale)
    head_center = (shoulder[0] + 3 * scale, shoulder[1] - 14 * scale)
    head_r = 9.5 * scale
    knee = (hip_x + 27 * scale, hip_y + 1 * scale)
    foot_y = (floor_y - 2 * scale) if floor_y is not None else hip_y + 35 * scale
    foot = (hip_x + 33 * scale, foot_y)
    lw = max(6, int(7 * scale))
    d.line([(hip_x, hip_y), knee], fill=CHILD, width=lw, joint="curve")
    d.line([knee, foot], fill=CHILD, width=lw, joint="curve")
    d.ellipse([foot[0] - 5 * scale, foot[1] - 3.5 * scale,
               foot[0] + 5 * scale, foot[1] + 3.5 * scale],
              fill=CHILD, outline=CHILD_LINE, width=2)
    d.line([(hip_x, hip_y), shoulder], fill=CHILD, width=max(8, int(14 * scale)))
    d.line([shoulder, (head_center[0], head_center[1] + head_r * 0.8)],
           fill=CHILD, width=max(5, int(6 * scale)))
    d.ellipse([head_center[0] - head_r, head_center[1] - head_r,
               head_center[0] + head_r, head_center[1] + head_r],
              fill=CHILD, outline=CHILD_LINE, width=3)
    if arm_to is None:
        arm_to = (shoulder[0] + 15 * scale, shoulder[1] + 38 * scale)
    arm_dx = arm_to[0] - shoulder[0]
    arm_dy = arm_to[1] - shoulder[1]
    elbow = (shoulder[0] + arm_dx * 0.45, shoulder[1] + arm_dy * 0.45 + 16 * scale)
    d.line([shoulder, elbow], fill=CHILD, width=max(4, int(5.5 * scale)),
           joint="curve")
    d.line([elbow, arm_to], fill=CHILD, width=max(4, int(5.5 * scale)),
           joint="curve")
    d.ellipse([arm_to[0] - 3.2 * scale, arm_to[1] - 3.2 * scale,
               arm_to[0] + 3.2 * scale, arm_to[1] + 3.2 * scale],
              fill=CHILD, outline=CHILD_LINE, width=2)
    eye = (head_center[0] + 4 * scale, head_center[1] - 1.5 * scale)
    return eye, head_center


def draw_lamp(d, x, base_y, h_px, with_glow=True):
    """简洁儿童护眼台灯（底座在桌面）。"""
    top_y = base_y - h_px
    if with_glow:
        d.ellipse([x - 90, top_y - 20, x + 90, top_y + 120], fill=(252, 241, 215))
    d.rounded_rectangle([x - 26, base_y - 8, x + 26, base_y], radius=4, fill=BLUE)
    d.line([(x, base_y - 8), (x, top_y + 26)], fill=BLUE, width=6)
    d.line([(x, top_y + 26), (x - 32, top_y)], fill=BLUE, width=6)
    d.rounded_rectangle([x - 60, top_y - 6, x - 20, top_y + 18],
                        radius=8, fill=YELLOW, outline=INK, width=2)
    if with_glow:
        d.ellipse([x - 52, top_y + 16, x - 28, top_y + 24], fill=CREAM)


def draw_cat(d, x, y, w, h, color, stripe_color, curled=True):
    """通用简化猫咪轮廓，只表示陪在旁边的位置，不是最终猫咪设计。"""
    if curled:
        d.ellipse([x, y, x + w, y + h], fill=color, outline=INK, width=2)
        d.ellipse([x + w * 0.62, y - h * 0.10, x + w * 1.02, y + h * 0.55],
                  fill=color, outline=INK, width=2)
        d.polygon([(x + w * 0.70, y + h * 0.05), (x + w * 0.74, y - h * 0.22),
                   (x + w * 0.84, y + h * 0.02)], fill=color, outline=INK)
        d.polygon([(x + w * 0.90, y + h * 0.02), (x + w * 0.98, y - h * 0.20),
                   (x + w * 1.00, y + h * 0.12)], fill=color, outline=INK)
        for i in range(3):
            d.arc([x + w * (0.16 + 0.14 * i), y + h * 0.20,
                   x + w * (0.34 + 0.14 * i), y + h * 0.45],
                  210, 330, fill=stripe_color, width=3)
        d.arc([x + w * 0.18, y + h * 0.52, x + w * 0.55, y + h * 0.90],
              200, 320, fill=INK, width=2)


def draw_notebook(d, x, y, w, h):
    """桌面上的打开练习本（侧视简化）。"""
    d.polygon([(x, y), (x + w * 0.50, y - 8), (x + w, y)], fill=CREAM,
              outline=SOFT_BORDER)
    d.polygon([(x, y), (x + w * 0.50, y + 4), (x + w, y)], fill=(244, 236, 221),
              outline=SOFT_BORDER)
    d.line([(x + 6, y - 2), (x + w * 0.46, y - 8)], fill=MUTED, width=1)
    d.line([(x + w * 0.54, y - 8), (x + w - 6, y - 2)], fill=MUTED, width=1)


def draw_book_stack(d, x, y, w, h):
    for i, c in enumerate([TEAL, CORAL, BLUE]):
        yy = y - i * 15
        d.rounded_rectangle([x, yy, x + w, yy + h], radius=3, fill=c,
                            outline=INK, width=1)
        d.line([(x + 8, yy + h * 0.5), (x + w - 8, yy + h * 0.5)],
               fill=CREAM, width=1)


def icon_homework(d, cx, cy, s):
    # 小书桌 + 台灯 + 练习本 + 铅笔
    d.rounded_rectangle([cx - s * 0.78, cy + s * 0.18, cx + s * 0.78, cy + s * 0.28],
                        radius=4, fill=WOOD, outline=WOOD_DARK, width=2)
    d.line([(cx - s * 0.62, cy + s * 0.28), (cx - s * 0.62, cy + s * 0.62)],
           fill=WOOD_DARK, width=4)
    d.line([(cx + s * 0.62, cy + s * 0.28), (cx + s * 0.62, cy + s * 0.62)],
           fill=WOOD_DARK, width=4)
    d.line([(cx - s * 0.48, cy + s * 0.18), (cx - s * 0.48, cy - s * 0.30)],
           fill=BLUE, width=4)
    d.line([(cx - s * 0.48, cy - s * 0.30), (cx - s * 0.24, cy - s * 0.36)],
           fill=BLUE, width=4)
    d.rounded_rectangle([cx - s * 0.32, cy - s * 0.48, cx - s * 0.08, cy - s * 0.30],
                        radius=5, fill=YELLOW, outline=INK, width=2)
    d.polygon([(cx - s * 0.22, cy + s * 0.18), (cx + s * 0.04, cy + s * 0.04),
               (cx + s * 0.22, cy + s * 0.18)], fill=CREAM, outline=SOFT_BORDER)
    d.line([(cx + s * 0.30, cy - s * 0.04), (cx + s * 0.52, cy + s * 0.10)],
           fill=CORAL, width=5)
    d.polygon([(cx + s * 0.52, cy + s * 0.10), (cx + s * 0.46, cy + s * 0.16),
               (cx + s * 0.56, cy + s * 0.16)], fill=INK)


def icon_reading(d, cx, cy, s):
    # 打开的书
    d.polygon([(cx - s * 0.80, cy - s * 0.18), (cx - s * 0.05, cy + s * 0.02),
               (cx - s * 0.05, cy + s * 0.56), (cx - s * 0.80, cy + s * 0.36)],
              fill=TEAL, outline=INK)
    d.polygon([(cx + s * 0.80, cy - s * 0.18), (cx + s * 0.05, cy + s * 0.02),
               (cx + s * 0.05, cy + s * 0.56), (cx + s * 0.80, cy + s * 0.36)],
              fill=BLUE, outline=INK)
    d.polygon([(cx - s * 0.72, cy - s * 0.10), (cx - s * 0.08, cy + s * 0.12),
               (cx - s * 0.08, cy + s * 0.48), (cx - s * 0.72, cy + s * 0.30)],
              fill=CREAM)
    d.polygon([(cx + s * 0.72, cy - s * 0.10), (cx + s * 0.08, cy + s * 0.12),
               (cx + s * 0.08, cy + s * 0.48), (cx + s * 0.72, cy + s * 0.30)],
              fill=CREAM)
    for i in range(3):
        yy = cy + s * (0.10 + i * 0.12)
        d.line([(cx - s * 0.62, yy), (cx - s * 0.17, yy + s * 0.06)],
               fill=MUTED, width=2)
        d.line([(cx + s * 0.17, yy + s * 0.06), (cx + s * 0.62, yy)],
               fill=MUTED, width=2)
    d.arc([cx - s * 0.16, cy + s * 0.12, cx + s * 0.16, cy + s * 0.48],
          200, 340, fill=INK, width=2)


def icon_math(d, cx, cy, s):
    d.rounded_rectangle([cx - s * 0.78, cy - s * 0.20, cx + s * 0.40, cy + s * 0.55],
                        radius=8, fill=CREAM, outline=SOFT_BORDER, width=2)
    text(d, (cx - s * 0.19, cy - s * 0.02), "12 × 3 = ?", size=max(12, int(s * 0.16)),
         fill=INK, anchor="mm")
    for i in range(2):
        d.line([(cx - s * 0.60, cy + s * (0.20 + 0.13 * i)),
                (cx + s * 0.24, cy + s * (0.20 + 0.13 * i))], fill=MUTED, width=2)
    d.rounded_rectangle([cx + s * 0.52, cy - s * 0.30, cx + s * 0.72, cy + s * 0.46],
                        radius=3, fill=YELLOW, outline=INK, width=2)
    d.line([(cx - s * 0.70, cy + s * 0.64), (cx + s * 0.70, cy + s * 0.64)],
           fill=BLUE, width=6)
    d.line([(cx + s * 0.18, cy - s * 0.36), (cx + s * 0.48, cy + s * 0.10)],
           fill=CORAL, width=5)
    d.polygon([(cx + s * 0.48, cy + s * 0.10), (cx + s * 0.42, cy + s * 0.16),
               (cx + s * 0.52, cy + s * 0.16)], fill=INK)


def icon_science(d, cx, cy, s):
    # 放大镜看叶片
    d.ellipse([cx - s * 0.68, cy - s * 0.50, cx - s * 0.12, cy + s * 0.06],
              fill=(225, 239, 235), outline=INK, width=4)
    d.line([(cx - s * 0.20, cy + s * 0.02), (cx + s * 0.08, cy + s * 0.30)],
           fill=INK, width=6)
    d.ellipse([cx - s * 0.48, cy - s * 0.32, cx - s * 0.14, cy - s * 0.06],
              fill=TEAL, outline=DEEP_BLUE, width=2)
    d.line([(cx - s * 0.46, cy - s * 0.18), (cx - s * 0.16, cy - s * 0.20)],
           fill=DEEP_BLUE, width=2)
    d.ellipse([cx + s * 0.30, cy - s * 0.02, cx + s * 0.84, cy + s * 0.38],
              fill=MINT, outline=DEEP_BLUE, width=2)
    d.line([(cx + s * 0.50, cy - s * 0.10), (cx + s * 0.48, cy + s * 0.40)],
           fill=WOOD_DARK, width=4)
    d.rounded_rectangle([cx + s * 0.42, cy - s * 0.50, cx + s * 0.55, cy - s * 0.06],
                        radius=3, fill=BLUE, outline=INK, width=2)
    d.line([(cx + s * 0.28, cy + s * 0.48), (cx + s * 0.86, cy + s * 0.48)],
           fill=INK, width=4)


def icon_music(d, cx, cy, s):
    # 乐谱 + 小键盘
    d.rounded_rectangle([cx - s * 0.68, cy - s * 0.48, cx + s * 0.18, cy + s * 0.08],
                        radius=6, fill=CREAM, outline=SOFT_BORDER, width=2)
    for i in range(4):
        yy = cy - s * 0.36 + i * s * 0.10
        d.line([(cx - s * 0.58, yy), (cx + s * 0.08, yy)], fill=MUTED, width=1)
    for i, fx in enumerate([-0.44, -0.20, 0.02]):
        xx = cx + s * fx
        yy = cy - s * 0.28 + (i % 2) * s * 0.12
        d.ellipse([xx - s * 0.045, yy - s * 0.035, xx + s * 0.045, yy + s * 0.035],
                  fill=INK)
        d.line([(xx + s * 0.04, yy), (xx + s * 0.04, yy - s * 0.20)], fill=INK, width=2)
    d.rounded_rectangle([cx - s * 0.74, cy + s * 0.20, cx + s * 0.78, cy + s * 0.56],
                        radius=5, fill=CREAM, outline=INK, width=3)
    for i in range(8):
        xx = cx - s * 0.68 + i * s * 0.19
        d.line([(xx, cy + s * 0.22), (xx, cy + s * 0.54)], fill=INK, width=1)
    for i in [0, 1, 3, 4, 5, 6]:
        xx = cx - s * 0.59 + i * s * 0.19
        d.rounded_rectangle([xx, cy + s * 0.22, xx + s * 0.08, cy + s * 0.40],
                            radius=2, fill=INK)


def draw_prop_book(d, cx, cy, scale=3):
    w, h = 26 * scale, 18.5 * scale
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                        radius=6, fill=TEAL, outline=INK, width=2)
    d.rounded_rectangle([cx - w / 2 + 8, cy - h / 2 + 8, cx + w / 2 - 8,
                         cy + h / 2 - 8], radius=3, fill=CREAM)
    text(d, (cx, cy), "课本", size=16, fill=INK, anchor="mm")


def draw_prop_bag(d, cx, cy, scale=3):
    w, h = 28 * scale, 38 * scale
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                        radius=18, fill=BLUE, outline=INK, width=3)
    d.arc([cx - w * 0.30, cy - h / 2 - 15, cx + w * 0.30, cy - h / 2 + 28],
          200, 340, fill=INK, width=4)
    d.rounded_rectangle([cx - w * 0.32, cy + h * 0.08, cx + w * 0.32, cy + h * 0.34],
                        radius=10, fill=MINT, outline=INK, width=2)
    for xx in (-0.22, 0.22):
        d.line([(cx + w * xx, cy - h * 0.30), (cx + w * xx, cy + h * 0.02)],
               fill=CREAM, width=4)


def draw_prop_globe(d, cx, cy, scale=3):
    r = 28 * scale / 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(210, 232, 236),
              outline=INK, width=3)
    d.ellipse([cx - r * 0.62, cy - r * 0.52, cx + r * 0.10, cy + r * 0.02],
              fill=MINT)
    d.ellipse([cx - r * 0.20, cy - r * 0.10, cx + r * 0.58, cy + r * 0.42],
              fill=TEAL)
    d.ellipse([cx - r * 0.50, cy - r * 0.75, cx + r * 0.30, cy - r * 0.66],
              fill=CREAM)
    d.arc([cx - r - 12, cy - r - 12, cx + r + 12, cy + r + 22],
          200, 340, fill=INK, width=4)
    d.line([(cx, cy + r), (cx, cy + r + 24)], fill=INK, width=5)
    d.line([(cx - 30, cy + r + 24), (cx + 30, cy + r + 24)], fill=INK, width=6)


def draw_prop_microscope(d, cx, cy, scale=3):
    h = 30 * scale
    d.rounded_rectangle([cx - 36, cy + h / 2 - 12, cx + 40, cy + h / 2],
                        radius=8, fill=BLUE, outline=INK, width=2)
    d.arc([cx - 10, cy - h / 2 + 20, cx + 58, cy + h / 2 - 6], 280, 80,
          fill=INK, width=8)
    d.rounded_rectangle([cx - 14, cy - h / 2, cx + 8, cy - h / 2 + 52],
                        radius=5, fill=CREAM, outline=INK, width=2)
    d.rounded_rectangle([cx - 10, cy - h / 2 - 8, cx + 4, cy - h / 2 + 6],
                        radius=3, fill=INK)
    d.rectangle([cx - 12, cy - h / 2 + 56, cx + 16, cy - h / 2 + 64],
                fill=WOOD, outline=WOOD_DARK)
    d.line([(cx - 12, cy - h / 2 + 54), (cx - 12, cy + h / 2 - 44)],
           fill=INK, width=3)
    d.rounded_rectangle([cx - 8, cy - h / 2 + 76, cx + 18, cy - h / 2 + 84],
                        radius=2, fill=CORAL)
    d.line([(cx + 8, cy + h / 2 - 30), (cx + 8, cy + h / 2 - 12)], fill=INK, width=4)


def draw_prop_art(d, cx, cy, scale=3):
    d.rounded_rectangle([cx - 62, cy - 24, cx + 62, cy + 30], radius=8,
                        fill=CREAM, outline=SOFT_BORDER, width=2)
    for i, c in enumerate([TEAL, CORAL, YELLOW, BLUE, PINK, MINT]):
        d.ellipse([cx - 52 + i * 18, cy - 12, cx - 38 + i * 18, cy + 2],
                  fill=c, outline=INK, width=1)
    d.line([(cx - 4, cy + 26), (cx + 40, cy - 44)], fill=CORAL, width=6)
    d.polygon([(cx + 40, cy - 44), (cx + 32, cy - 38), (cx + 48, cy - 40)],
              fill=INK)
    d.line([(cx - 50, cy + 20), (cx - 20, cy - 44)], fill=BLUE, width=5)


def draw_prop_notes(d, cx, cy, scale=3):
    d.rounded_rectangle([cx - 64, cy - 46, cx + 64, cy + 14], radius=6,
                        fill=CREAM, outline=SOFT_BORDER, width=2)
    for i in range(4):
        yy = cy - 32 + i * 11
        d.line([(cx - 54, yy), (cx + 54, yy)], fill=MUTED, width=1)
    for i, xx in enumerate([-34, 0, 28]):
        d.ellipse([cx + xx - 8, cy - 22 + (i % 2) * 12,
                   cx + xx + 8, cy - 8 + (i % 2) * 12], fill=INK)
        d.line([(cx + xx + 8, cy - 15 + (i % 2) * 12),
                (cx + xx + 8, cy - 40 + (i % 2) * 12)], fill=INK, width=2)
    d.rounded_rectangle([cx - 60, cy + 26, cx + 60, cy + 40], radius=4,
                        fill=WOOD, outline=WOOD_DARK, width=1)
    for i in range(7):
        d.line([(cx - 54 + i * 18, cy + 28), (cx - 54 + i * 18, cy + 39)],
               fill=CREAM, width=2)


def make_reference() -> Path:
    W, H = 1800, 1250
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    text(d, (50, 28), "小鲸童学习与校园生活基准示意", size=50, bold=True)
    text(d, (52, 92),
         "约11岁小学生｜140 cm 角色｜基准示意，非定稿美术、非教材或课程标准；不固定学校、年级、教材版本",
         size=24, fill=MUTED)

    # ---------- 左：家庭学习角侧视 ----------
    x0, y0, x1, y1 = 40, 140, 840, 1210
    panel(d, (x0, y0, x1, y1))
    text(d, (x0 + 22, y0 + 14), "家庭学习角｜桌椅与坐姿（侧视）", size=27, bold=True)
    text(d, (x0 + 22, y0 + 52), "人物为比例示意；椅面 38、桌面 60～64、双脚落地；学习用品原创或授权",
         size=19, fill=MUTED)
    d.rounded_rectangle([x0 + 30, 250, x1 - 30, 600], radius=18,
                        fill=CREAM, outline=SOFT_BORDER, width=2)
    text(d, (x0 + 50, 268), "本页要点", size=24, bold=True)
    notes = [
        "桌椅：桌面 60～64 cm、椅面 38 cm、桌下净空 50～55 cm（电脑/学习桌变体）",
        "坐姿：双脚落地、膝部不顶桌板、眼距纸面约 30～35 cm；不趴桌、不耸肩",
        "台灯：放在非握笔手一侧，灯头距桌面约 30～40 cm，暖白柔和光，避免直射眼睛",
        "教材/屏幕：约 11 岁小学生的适龄内容；封面、内页和界面原创或授权，不固定教材版本",
        "猫咪：布丁/曲奇可在书桌旁软垫安静陪伴，不趴键盘、不啃纸、不拨倒文具",
    ]
    for i, line in enumerate(notes):
        text(d, (x0 + 52, 320 + i * 52), line, size=19, fill=INK)
    scale = 3.0
    floor_y = 1120
    d.line([(x0 + 22, floor_y), (x1 - 22, floor_y)], fill=(208, 198, 185), width=2)
    hip_x = 220
    seat_y = floor_y - 38 * scale
    desk_top = floor_y - 62 * scale
    # 椅子
    d.rectangle([hip_x - 36, seat_y, hip_x + 36, seat_y + 9], fill=WOOD)
    d.rectangle([hip_x - 36, seat_y - 42 * scale, hip_x - 30, seat_y], fill=WOOD)
    d.rectangle([hip_x - 36, seat_y - 42 * scale, hip_x - 4, seat_y - 40 * scale],
                fill=WOOD)
    for leg_x in (hip_x - 28, hip_x + 26):
        d.rectangle([leg_x, seat_y + 9, leg_x + 7, floor_y], fill=WOOD)
    # 书桌（桌面 62 cm，深约 60 cm）
    desk_x0 = x0 + 280
    desk_w = 180
    d.rectangle([desk_x0, desk_top, desk_x0 + desk_w, desk_top + 9], fill=WOOD)
    d.rectangle([desk_x0, desk_top + 9, desk_x0 + desk_w, desk_top + 15], fill=WOOD_DARK)
    for leg_x in (desk_x0 + 14, desk_x0 + desk_w - 24):
        d.rectangle([leg_x, desk_top + 15, leg_x + 10, floor_y], fill=WOOD)
    # 桌面物品
    draw_notebook(d, desk_x0 + 18, desk_top, 78, 12)
    draw_book_stack(d, desk_x0 + 102, desk_top, 38, 9)
    draw_lamp(d, desk_x0 + 145, desk_top, 38 * scale)
    # 铅笔
    d.line([(desk_x0 + 74, desk_top - 10), (desk_x0 + 100, desk_top - 16)],
           fill=CORAL, width=5)
    # 人物
    eye, head = seated_pose(d, hip_x, seat_y, scale,
                            arm_to=(desk_x0 + 36, desk_top - 6), floor_y=floor_y)
    # 视线与尺寸
    d.line([eye, (desk_x0 + 42, desk_top - 10)], fill=(160, 175, 184), width=2)
    hdim(d, eye[1] - 24 * scale, eye[0], desk_x0 + 42, "视距 30～35 cm", size=17)
    vdim(d, desk_x0 + desk_w + 34, desk_top, floor_y, "桌高 60～64", size=17)
    vdim(d, desk_x0 + desk_w + 180, desk_top + 18, floor_y, "净空 50～55", size=17)
    label_box(d, (desk_x0 + 145, desk_top - 38 * scale - 22),
              "灯头距桌面 30～40 cm", size=16, anchor="mb")
    # 猫咪软垫
    d.rounded_rectangle([x0 + 30, floor_y - 24, x0 + 172, floor_y], radius=12,
                        fill=(236, 218, 204), outline=SOFT_BORDER, width=2)
    draw_cat(d, x0 + 38, floor_y - 44, 54, 28, (236, 182, 124), (196, 132, 82))
    draw_cat(d, x0 + 96, floor_y - 44, 54, 28, (150, 140, 124), (90, 80, 70))
    text(d, (x0 + 30, floor_y - 78), "布丁 / 曲奇可在软垫陪伴", size=15, fill=MUTED)
    text(d, (x0 + 22, y1 - 42),
         "坐姿自然、双脚落地、膝部不顶桌板；台灯在非握笔手一侧，光线避开眼睛；人物与家具为比例示意。",
         size=18, fill=INK)
    # ---------- 右上：首批五景 ----------
    px0, py0, px1, py1 = 880, 140, 1760, 690
    panel(d, (px0, py0, px1, py1))
    text(d, (px0 + 22, py0 + 14), "首批五景｜写作业 · 阅读 · 数学计算 · 科学观察 · 音乐学习",
         size=26, bold=True)
    text(d, (px0 + 22, py0 + 52), "用户 2026-12-25 优先方向；卡片只给道具与场景方向，人物由正式原画完成",
         size=18, fill=MUTED)
    cards = [
        ("写作业", "台灯 / 练习本 / 铅笔", icon_homework),
        ("阅读", "纸书或电子教材 / 翻页", icon_reading),
        ("数学计算", "草稿纸 / 直尺 / 橡皮", icon_math),
        ("科学观察", "放大镜 / 叶片 / 儿童显微镜", icon_science),
        ("音乐学习", "原创乐谱 / 视唱 / 电子琴", icon_music),
    ]
    # 第一行 3 张；第二行 2 张居中
    positions = [
        (px0 + 24, py0 + 88),
        (px0 + 304, py0 + 88),
        (px0 + 584, py0 + 88),
        (px0 + 164, py0 + 300),
        (px0 + 444, py0 + 300),
    ]
    for i, ((title, sub, icon), (cx, cy)) in enumerate(zip(cards, positions)):
        cw, ch = 252, 198
        card(d, (cx, cy, cx + cw, cy + ch))
        icon(d, cx + 126, cy + 86, 82)
        text(d, (cx + 16, cy + 14), f"首批 {i + 1}", size=16, fill=MUTED)
        text(d, (cx + cw / 2, cy + 164), title, size=23, fill=INK, anchor="mm")
        text(d, (cx + cw / 2, cy + 184), sub, size=14, fill=MUTED, anchor="mm")
    text(d, (px0 + 24, py1 - 38),
         "写作业/阅读/数学先服务家庭学习角；科学观察含放大镜与显微镜变体；音乐学习含读谱、视唱与键盘。",
         size=16, fill=INK)

    # ---------- 右下：学习用品尺度 ----------
    px0, py0, px1, py1 = 880, 720, 1760, 1210
    panel(d, (px0, py0, px1, py1))
    text(d, (px0 + 22, py0 + 14), "学习用品尺度（示意）", size=27, bold=True)
    text(d, (px0 + 22, py0 + 52), "通用儿童用品，不出现真实教材/学校/品牌；单位 cm；尺寸只作比例参考",
         size=18, fill=MUTED)
    cells = [
        ("课本/练习册 约 26×18.5", draw_prop_book),
        ("书包 约 38×28", draw_prop_bag),
        ("地球仪 Ø25～30", draw_prop_globe),
        ("台灯 灯头距桌面 30～40", None),
        ("铅笔 17～19 / 直尺 20～30", None),
        ("儿童显微镜 约 25～35", draw_prop_microscope),
        ("水彩/蜡笔/画纸", draw_prop_art),
        ("乐谱 / 儿童键盘", draw_prop_notes),
    ]
    cell_w, cell_h = 200, 178
    for i, (label, fn) in enumerate(cells):
        col, row = i % 4, i // 4
        cx = px0 + 30 + col * cell_w + cell_w / 2
        cy = py0 + 100 + row * cell_h + 68
        d.rounded_rectangle([cx - 88, cy - 64, cx + 88, cy + 66], radius=12,
                            fill=CREAM, outline=SOFT_BORDER, width=1)
        if i == 0:
            fn(d, cx, cy, 3)
        elif i == 1:
            fn(d, cx, cy - 4, 3)
        elif i == 2:
            fn(d, cx, cy, 3)
        elif i == 3:
            # 台灯
            d.rounded_rectangle([cx - 26, cy + 46, cx + 26, cy + 56], radius=4, fill=BLUE)
            d.line([(cx, cy + 46), (cx, cy - 44)], fill=BLUE, width=6)
            d.line([(cx, cy - 44), (cx - 28, cy - 58)], fill=BLUE, width=6)
            d.rounded_rectangle([cx - 52, cy - 66, cx - 16, cy - 46], radius=6,
                                fill=YELLOW, outline=INK, width=2)
        elif i == 4:
            d.line([(cx - 64, cy + 12), (cx + 26, cy - 6)], fill=CORAL, width=9)
            d.polygon([(cx + 26, cy - 6), (cx + 42, cy - 12), (cx + 46, cy + 2)],
                      fill=INK)
            d.line([(cx - 56, cy + 34), (cx + 64, cy + 34)], fill=BLUE, width=8)
            for xx in range(-48, 60, 12):
                d.line([(cx + xx, cy + 28), (cx + xx, cy + 40)], fill=CREAM, width=2)
        else:
            fn(d, cx, cy, 3)
        text(d, (cx, cy + 88), label, size=13, fill=MUTED, anchor="mm")
    text(d, (50, 1216),
         "基准示意，非定稿美术；人物仅作比例示意；学习能力/认知按约11岁小学生、娱乐兴趣按5岁左右儿童兴趣独立设定；教材、屏幕、乐谱与猫咪均须原创或授权。",
         size=16, fill=MUTED)

    out = OUT / "learning-life-reference.png"
    img.save(out)
    return out


if __name__ == "__main__":
    print(make_reference())
