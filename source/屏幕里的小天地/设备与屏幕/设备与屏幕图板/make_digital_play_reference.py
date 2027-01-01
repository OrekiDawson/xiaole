#!/usr/bin/env python3
"""生成小乐数字娱乐基准示意 PNG（非定稿美术）。

运行：python3 make_digital_play_reference.py
说明使用 MiSans Regular，标题使用 MiSans Medium，直接加载已安装的字体文件。
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve()
sys.path.insert(0, str(ROOT.parents[4]))

from tools.technical_fonts import misans

OUT = ROOT.parents[1]
PARAMS = json.loads(ROOT.with_name("digital-play-params.json").read_text(encoding="utf-8"))
HEIGHT_CM = PARAMS["character"]["height_cm"]
COMPUTER = PARAMS["furniture"]["computer_variant_proposal"]

PAPER = (247, 241, 231)
PAPER_2 = (251, 247, 239)
INK = (52, 73, 90)
MUTED = (120, 134, 142)
BLUE = (111, 168, 201)
DEEP_BLUE = (62, 111, 150)
TEAL = (78, 154, 149)
CORAL = (233, 154, 122)
YELLOW = (242, 201, 109)
PINK = (242, 184, 198)
CREAM = (255, 247, 234)
SCREEN = (250, 247, 239)
BEZEL = (67, 85, 98)
CHILD = (176, 194, 207)
CHILD_LINE = (96, 118, 136)
WOOD = (232, 196, 150)
WOOD_DARK = (196, 156, 113)
SHADOW = (214, 221, 224)
SOFT_BORDER = (226, 216, 203)

def text(d: ImageDraw.ImageDraw, xy, s: str, size: int = 22, fill=INK,
         anchor: str = "la", title: bool = False):
    d.text(xy, s, font=misans(size, title=title), fill=fill, anchor=anchor)


def label_box(d: ImageDraw.ImageDraw, xy, s: str, size: int = 19,
              fill=INK, bg=PAPER_2, anchor: str = "la"):
    f = misans(size)
    bbox = d.textbbox(xy, s, font=f, anchor=anchor)
    d.rounded_rectangle([bbox[0] - 6, bbox[1] - 4, bbox[2] + 6, bbox[3] + 4],
                        radius=8, fill=bg)
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def panel(d: ImageDraw.ImageDraw, box, radius: int = 24):
    d.rounded_rectangle(box, radius=radius, fill=PAPER_2,
                        outline=SOFT_BORDER, width=2)


def whale_icon(d: ImageDraw.ImageDraw, x: float, y: float, w: float, h: float,
               fill=TEAL, outline=DEEP_BLUE, eye=INK, line_width: int = 2):
    """通用化原创小鲸鱼图标：椭圆身体 + 尾鳍 + 眼睛 + 喷水。"""
    body = [x, y + h * 0.30, x + w * 0.72, y + h * 0.88]
    d.ellipse(body, fill=fill, outline=outline, width=line_width)
    tail = [(x + w * 0.66, y + h * 0.55), (x + w * 0.86, y + h * 0.28),
            (x + w * 0.90, y + h * 0.52), (x + w * 1.00, y + h * 0.30),
            (x + w * 0.97, y + h * 0.64), (x + w * 0.72, y + h * 0.72)]
    d.polygon(tail, fill=fill, outline=outline)
    er = max(1.5, h * 0.035)
    ex, ey = x + w * 0.20, y + h * 0.55
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=eye)
    # 原创喷水
    sw = max(1, int(h * 0.03))
    d.arc([x + w * 0.22, y + h * 0.03, x + w * 0.44, y + h * 0.33],
          200, 340, fill=outline, width=sw)
    d.line([(x + w * 0.33, y + h * 0.18), (x + w * 0.33, y + h * 0.30)],
           fill=outline, width=sw)


def draw_phone(d: ImageDraw.ImageDraw, x, y, w, h, content: str = "bubbles"):
    d.rounded_rectangle([x, y, x + w, y + h], radius=max(8, int(w * 0.16)),
                        fill=BEZEL, outline=INK, width=3)
    m = max(3, int(w * 0.07))
    sx0, sy0, sx1, sy1 = x + m, y + m, x + w - m, y + h - m
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=max(5, int(w * 0.10)),
                        fill=SCREEN)
    if content == "bubbles":
        sw = sx1 - sx0
        sh = sy1 - sy0
        d.rounded_rectangle([sx0 + sw * 0.12, sy0 + sh * 0.045,
                             sx0 + sw * 0.88, sy0 + sh * 0.075],
                            radius=3, fill=INK)
        d.rounded_rectangle([sx0 + sw * 0.08, sy0 + sh * 0.12,
                             sx0 + sw * 0.92, sy0 + sh * 0.22],
                            radius=max(4, int(sw * 0.10)), fill=BLUE)
        text(d, (sx0 + sw * 0.50, sy0 + sh * 0.17), "鲸鱼泡泡", size=max(9, int(sw * 0.17)),
             fill=CREAM, anchor="mm")
        # 泡泡
        colors = [PINK, YELLOW, TEAL, BLUE, CORAL, PINK, TEAL, YELLOW]
        for i in range(8):
            cx = sx0 + sw * (0.28 + 0.44 * (i % 2))
            cy = sy0 + sh * (0.36 + 0.13 * (i // 2))
            r = max(4, sw * 0.11)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colors[i],
                      outline=DEEP_BLUE, width=1)
            d.ellipse([cx - r * 0.45, cy - r * 0.50, cx - r * 0.15, cy - r * 0.20],
                      fill=CREAM)
        whale_icon(d, sx0 + sw * 0.22, sy0 + sh * 0.78, sw * 0.30, sh * 0.12,
                   fill=TEAL, outline=DEEP_BLUE, line_width=1)
        d.rounded_rectangle([sx0 + sw * 0.55, sy0 + sh * 0.80,
                             sx0 + sw * 0.88, sy0 + sh * 0.88],
                            radius=max(3, int(sw * 0.06)), fill=CORAL)
        text(d, (sx0 + sw * 0.715, sy0 + sh * 0.84), "再来一局",
             size=max(6, int(sw * 0.085)), fill=CREAM, anchor="mm")
    return sx0, sy0, sx1, sy1


def draw_tablet(d: ImageDraw.ImageDraw, x, y, w, h, content: str = "doodle"):
    d.rounded_rectangle([x, y, x + w, y + h], radius=max(8, int(min(w, h) * 0.08)),
                        fill=BEZEL, outline=INK, width=3)
    m = max(4, int(min(w, h) * 0.05))
    sx0, sy0, sx1, sy1 = x + m, y + m, x + w - m, y + h - m
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=max(5, int(min(w, h) * 0.04)),
                        fill=SCREEN)
    sw = sx1 - sx0
    sh = sy1 - sy0
    if content == "doodle":
        # 顶部工具条
        d.rounded_rectangle([sx0 + sw * 0.04, sy0 + sh * 0.06,
                             sx0 + sw * 0.96, sy0 + sh * 0.17],
                            radius=max(4, int(sh * 0.05)), fill=BLUE)
        text(d, (sx0 + sw * 0.30, sy0 + sh * 0.115), "小鲸鱼画板",
             size=max(10, int(sh * 0.10)), fill=CREAM, anchor="mm")
        text(d, (sx0 + sw * 0.80, sy0 + sh * 0.115), "撤销",
             size=max(8, int(sh * 0.075)), fill=CREAM, anchor="mm")
        # 左侧色点
        palette = [TEAL, BLUE, CORAL, YELLOW, PINK, DEEP_BLUE]
        for i, c in enumerate(palette):
            cx = sx0 + sw * 0.09
            cy = sy0 + sh * (0.30 + 0.10 * i)
            r = max(4, sh * 0.045)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c, outline=CREAM, width=2)
        # 线稿小鲸鱼
        wx, wy, ww, wh = sx0 + sw * 0.28, sy0 + sh * 0.34, sw * 0.52, sh * 0.34
        d.ellipse([wx, wy + wh * 0.26, wx + ww * 0.70, wy + wh * 0.88],
                  fill=CREAM, outline=DEEP_BLUE, width=3)
        tail = [(wx + ww * 0.64, wy + wh * 0.52), (wx + ww * 0.86, wy + wh * 0.22),
                (wx + ww * 0.90, wy + wh * 0.50), (wx + ww, wy + wh * 0.25),
                (wx + ww * 0.96, wy + wh * 0.64), (wx + ww * 0.70, wy + wh * 0.74)]
        d.line(tail + [tail[0]], fill=DEEP_BLUE, width=3, joint="curve")
        er = max(2, wh * 0.05)
        d.ellipse([wx + ww * 0.20 - er, wy + wh * 0.52 - er,
                   wx + ww * 0.20 + er, wy + wh * 0.52 + er], fill=INK)
        d.arc([wx + ww * 0.18, wy + wh * 0.18, wx + ww * 0.42, wy + wh * 0.48],
              200, 340, fill=DEEP_BLUE, width=2)
        # 彩色涂鸦笔触
        for i, c in enumerate([TEAL, CORAL, YELLOW, BLUE, PINK]):
            yy = sy0 + sh * (0.76 + 0.035 * (i % 2))
            d.arc([sx0 + sw * (0.18 + 0.11 * i), yy,
                   sx0 + sw * (0.27 + 0.11 * i), yy + sh * 0.08],
                  200, 330, fill=c, width=max(2, int(sh * 0.025)))
        text(d, (sx0 + sw * 0.55, sy0 + sh * 0.91), "今天画了一只小鲸鱼",
             size=max(8, int(sh * 0.065)), fill=MUTED, anchor="mm")
    return sx0, sy0, sx1, sy1


def draw_monitor(d: ImageDraw.ImageDraw, x, y, w, h, content: str = "blocks"):
    # 底座
    d.rounded_rectangle([x + w * 0.34, y + h, x + w * 0.66, y + h + h * 0.08],
                        radius=max(4, int(h * 0.04)), fill=BEZEL)
    d.rounded_rectangle([x + w * 0.24, y + h + h * 0.08, x + w * 0.76, y + h + h * 0.14],
                        radius=max(4, int(h * 0.04)), fill=BEZEL)
    d.rounded_rectangle([x, y, x + w, y + h], radius=max(8, int(h * 0.07)),
                        fill=BEZEL, outline=INK, width=3)
    m = max(4, int(min(w, h) * 0.035))
    sx0, sy0, sx1, sy1 = x + m, y + m, x + w - m, y + h - m
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=max(4, int(h * 0.04)),
                        fill=(211, 229, 234))
    sw = sx1 - sx0
    sh = sy1 - sy0
    if content == "blocks":
        # 地面
        d.rectangle([sx0, sy0 + sh * 0.72, sx1, sy1], fill=(238, 221, 190))
        d.rectangle([sx0, sy0 + sh * 0.71, sx1, sy0 + sh * 0.73], fill=WOOD_DARK)
        # 顶部条
        d.rounded_rectangle([sx0 + sw * 0.03, sy0 + sh * 0.05,
                             sx0 + sw * 0.48, sy0 + sh * 0.17],
                            radius=max(4, int(sh * 0.06)), fill=TEAL)
        text(d, (sx0 + sw * 0.255, sy0 + sh * 0.11), "积木小屋",
             size=max(9, int(sh * 0.10)), fill=CREAM, anchor="mm")
        # 图纸卡片
        d.rounded_rectangle([sx0 + sw * 0.04, sy0 + sh * 0.24,
                             sx0 + sw * 0.20, sy0 + sh * 0.56],
                            radius=max(4, int(sh * 0.04)), fill=CREAM,
                            outline=SOFT_BORDER, width=2)
        text(d, (sx0 + sw * 0.12, sy0 + sh * 0.30), "图纸",
             size=max(7, int(sh * 0.065)), fill=MUTED, anchor="mm")
        for i in range(2):
            d.rectangle([sx0 + sw * (0.07 + 0.06 * i), sy0 + sh * 0.40,
                         sx0 + sw * (0.11 + 0.06 * i), sy0 + sh * 0.46],
                        fill=WOOD)
        # 积木塔
        bx = sx0 + sw * 0.62
        by = sy0 + sh * 0.72
        blocks = [(0.20, 0.10, 0.0), (0.14, 0.10, 0.10), (0.17, 0.10, 0.20)]
        for bw, bh, up in blocks:
            d.rounded_rectangle([bx - sw * bw / 2, by - sh * (up + bh),
                                 bx + sw * bw / 2, by - sh * up],
                                radius=max(2, int(sh * 0.015)), fill=WOOD,
                                outline=WOOD_DARK, width=2)
        # 屋顶
        d.polygon([(bx - sw * 0.13, by - sh * 0.30), (bx, by - sh * 0.42),
                   (bx + sw * 0.13, by - sh * 0.30)],
                  fill=CORAL, outline=WOOD_DARK)
        # 小鲸鱼伙伴
        whale_icon(d, sx0 + sw * 0.27, sy0 + sh * 0.66, sw * 0.15, sh * 0.16,
                   fill=TEAL, outline=DEEP_BLUE, line_width=2)
        # 底部按钮
        for i, c in enumerate([BLUE, CREAM, CORAL]):
            d.rounded_rectangle([sx0 + sw * (0.36 + 0.14 * i), sy0 + sh * 0.82,
                                 sx0 + sw * (0.46 + 0.14 * i), sy0 + sh * 0.92],
                                radius=max(3, int(sh * 0.04)), fill=c)
    return sx0, sy0, sx1, sy1


def draw_tv(d: ImageDraw.ImageDraw, x, y, w, h, content: str = "rhythm"):
    d.rounded_rectangle([x, y, x + w, y + h], radius=max(10, int(h * 0.05)),
                        fill=BEZEL, outline=INK, width=4)
    # 底座
    d.rounded_rectangle([x + w * 0.36, y + h, x + w * 0.64, y + h + h * 0.08],
                        radius=max(4, int(h * 0.03)), fill=BEZEL)
    d.rounded_rectangle([x + w * 0.24, y + h + h * 0.08, x + w * 0.76, y + h + h * 0.13],
                        radius=max(4, int(h * 0.03)), fill=BEZEL)
    m = max(5, int(min(w, h) * 0.028))
    sx0, sy0, sx1, sy1 = x + m, y + m, x + w - m, y + h - m
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=max(6, int(h * 0.03)),
                        fill=(246, 240, 229))
    sw = sx1 - sx0
    sh = sy1 - sy0
    if content == "rhythm":
        # 彩带轨道
        lanes = [(0.28, TEAL), (0.50, CORAL), (0.72, BLUE)]
        for fx, c in lanes:
            cx = sx0 + sw * fx
            d.line([(cx - sw * 0.10, sy1), (cx + sw * 0.03, sy0 + sh * 0.18)],
                   fill=c, width=max(8, int(sw * 0.05)))
        # 音符
        notes = [(0.31, 0.30, YELLOW), (0.48, 0.46, CREAM), (0.68, 0.62, PINK),
                 (0.38, 0.66, CREAM), (0.60, 0.80, YELLOW)]
        for fx, fy, c in notes:
            cx, cy = sx0 + sw * fx, sy0 + sh * fy
            r = max(5, sh * 0.055)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c,
                      outline=INK, width=2)
        # 顶部条
        d.rounded_rectangle([sx0 + sw * 0.04, sy0 + sh * 0.05,
                             sx0 + sw * 0.40, sy0 + sh * 0.16],
                            radius=max(4, int(sh * 0.05)), fill=WOOD)
        text(d, (sx0 + sw * 0.22, sy0 + sh * 0.105), "彩带节拍",
             size=max(10, int(sh * 0.10)), fill=INK, anchor="mm")
        # 底部节拍按钮
        for i, c in enumerate([TEAL, CORAL, BLUE]):
            cx = sx0 + sw * (0.36 + 0.14 * i)
            d.ellipse([cx - sh * 0.055, sy1 - sh * 0.17,
                       cx + sh * 0.055, sy1 - sh * 0.06],
                      fill=c, outline=CREAM, width=2)
        whale_icon(d, sx0 + sw * 0.78, sy0 + sh * 0.68, sw * 0.15, sh * 0.18,
                   fill=TEAL, outline=DEEP_BLUE, line_width=2)
    return sx0, sy0, sx1, sy1


def draw_keyboard(d: ImageDraw.ImageDraw, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=max(4, int(h * 0.12)),
                        fill=(238, 231, 220), outline=INK, width=3)
    cols, rows = 14, 4
    pad_x = w * 0.04
    pad_y = h * 0.14
    gap = max(1, int(w * 0.008))
    kw = (w - 2 * pad_x - gap * (cols - 1)) / cols
    kh = (h - 2 * pad_y - gap * (rows - 1)) / rows
    for r in range(rows):
        for c in range(cols):
            kx = x + pad_x + c * (kw + gap)
            ky = y + pad_y + r * (kh + gap)
            d.rounded_rectangle([kx, ky, kx + kw, ky + kh],
                                radius=max(1, int(kw * 0.18)),
                                fill=(250, 246, 238),
                                outline=(190, 184, 174), width=1)


def draw_mouse(d: ImageDraw.ImageDraw, x, y, w, h):
    d.ellipse([x, y, x + w, y + h], fill=(247, 242, 233), outline=INK, width=3)
    d.line([(x + w * 0.50, y + h * 0.06), (x + w * 0.50, y + h * 0.44)],
           fill=INK, width=2)
    d.line([(x + w * 0.06, y + h * 0.46), (x + w * 0.94, y + h * 0.46)],
           fill=INK, width=2)


def draw_gamepad(d: ImageDraw.ImageDraw, x, y, w, h):
    d.rounded_rectangle([x, y + h * 0.10, x + w, y + h * 0.66],
                        radius=max(10, int(h * 0.35)), fill=BLUE, outline=INK, width=3)
    d.ellipse([x - w * 0.02, y + h * 0.34, x + w * 0.30, y + h * 1.02],
              fill=BLUE, outline=INK, width=3)
    d.ellipse([x + w * 0.70, y + h * 0.34, x + w * 1.02, y + h * 1.02],
              fill=BLUE, outline=INK, width=3)
    # 摇杆和按键
    d.ellipse([x + w * 0.18, y + h * 0.30, x + w * 0.34, y + h * 0.64],
              fill=(238, 231, 220), outline=INK, width=2)
    d.ellipse([x + w * 0.66, y + h * 0.30, x + w * 0.82, y + h * 0.64],
              fill=(238, 231, 220), outline=INK, width=2)
    d.line([(x + w * 0.44, y + h * 0.26), (x + w * 0.44, y + h * 0.48)],
           fill=INK, width=3)
    d.line([(x + w * 0.37, y + h * 0.37), (x + w * 0.51, y + h * 0.37)],
           fill=INK, width=3)
    for i, c in enumerate([CORAL, YELLOW, TEAL, PINK]):
        cx = x + w * (0.63 + 0.09 * (i % 2))
        cy = y + h * (0.44 + 0.14 * (i // 2))
        d.ellipse([cx - w * 0.03, cy - h * 0.055, cx + w * 0.03, cy + h * 0.055],
                  fill=c)


def draw_headphones(d: ImageDraw.ImageDraw, x, y, w, h):
    d.arc([x, y, x + w, y + h * 0.95], 195, 345, fill=BLUE,
          width=max(5, int(w * 0.12)))
    for ex in (x - w * 0.02, x + w * 0.70):
        d.rounded_rectangle([ex, y + h * 0.46, ex + w * 0.32, y + h * 0.92],
                            radius=max(6, int(w * 0.13)), fill=TEAL,
                            outline=INK, width=2)


def draw_stylus(d: ImageDraw.ImageDraw, x, y, w, h):
    d.rounded_rectangle([x, y, x + w * 0.86, y + h],
                        radius=max(1, h // 2), fill=BLUE, outline=INK, width=1)
    d.polygon([(x + w * 0.86, y), (x + w, y + h / 2), (x + w * 0.86, y + h)],
              fill=CREAM, outline=INK)
    d.rounded_rectangle([x + w * 0.08, y, x + w * 0.18, y + h],
                        radius=max(1, h // 2), fill=CORAL)


def draw_standing_child(d: ImageDraw.ImageDraw, cx: float, ground_y: float,
                        px_per_cm: float, height_cm: int):
    top = ground_y - height_cm * px_per_cm
    head_r = 9.5 * px_per_cm
    # 头
    d.ellipse([cx - head_r, top, cx + head_r, top + 2 * head_r],
              fill=CHILD, outline=CHILD_LINE, width=3)
    # 躯干
    torso_top = top + 22 * px_per_cm
    torso_bottom = top + 72 * px_per_cm
    d.rounded_rectangle([cx - 11 * px_per_cm, torso_top,
                         cx + 11 * px_per_cm, torso_bottom],
                        radius=int(6 * px_per_cm), fill=CHILD,
                        outline=CHILD_LINE, width=3)
    # 手臂
    for side in (-1, 1):
        ax = cx + side * 14.5 * px_per_cm
        d.rounded_rectangle([ax - 3.2 * px_per_cm, torso_top + 3 * px_per_cm,
                             ax + 3.2 * px_per_cm, torso_bottom - 2 * px_per_cm],
                            radius=int(3 * px_per_cm), fill=CHILD,
                            outline=CHILD_LINE, width=3)
        hy = torso_bottom + 2 * px_per_cm
        d.ellipse([ax - 3.5 * px_per_cm, hy - 3.5 * px_per_cm,
                   ax + 3.5 * px_per_cm, hy + 3.5 * px_per_cm],
                  fill=CHILD, outline=CHILD_LINE, width=3)
    # 腿
    for side in (-1, 1):
        lx = cx + side * 5 * px_per_cm
        d.rounded_rectangle([lx - 3.2 * px_per_cm, torso_bottom - 1 * px_per_cm,
                             lx + 3.2 * px_per_cm, ground_y - 4 * px_per_cm],
                            radius=int(3 * px_per_cm), fill=CHILD,
                            outline=CHILD_LINE, width=3)
        d.ellipse([lx - 5 * px_per_cm, ground_y - 6 * px_per_cm,
                   lx + 5 * px_per_cm, ground_y],
                  fill=CHILD, outline=CHILD_LINE, width=3)


def make_device_scale() -> Path:
    W, H = 1800, 1250
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    text(d, (70, 30), "小乐数字娱乐设备尺度示意", size=54, title=True)
    text(d, (72, 90), f"{HEIGHT_CM} cm 角色｜同一尺度（1 cm = 7 px）｜基准示意，非定稿美术、非角色设计",
         size=26, fill=MUTED)

    scale = 7.0
    ground_y = 1140
    # 身高标尺
    d.line([(84, ground_y - HEIGHT_CM * scale), (84, ground_y)], fill=MUTED, width=3)
    ticks = range(0, HEIGHT_CM - 5, 20)
    for cm in (*ticks, HEIGHT_CM):
        y = ground_y - cm * scale
        d.line([(76, y), (92, y)], fill=MUTED, width=2)
        text(d, (70, y), str(cm), size=19, fill=MUTED, anchor="rm")
    draw_standing_child(d, 200, ground_y, px_per_cm=scale, height_cm=HEIGHT_CM)
    text(d, (272, 900), f"小乐 {HEIGHT_CM} cm", size=23, fill=INK)
    text(d, (272, 930), "身高标尺（比例示意，非角色设计）", size=18, fill=MUTED)

    # 显示器 24 英寸：53 × 30 cm
    mw, mh = 53 * scale, 30 * scale
    mx, my = 380, 190
    draw_monitor(d, mx, my, mw, mh, content="blocks")
    text(d, (mx, my + mh + 54), "显示器 24 英寸", size=19, fill=INK)
    text(d, (mx, my + mh + 78), "画面约 53 × 30 cm", size=18, fill=MUTED)

    # 电视 50 英寸：110 × 62 cm
    tw, th = 110 * scale, 62 * scale
    tx, ty = 980, 150
    draw_tv(d, tx, ty, tw, th, content="rhythm")
    text(d, (tx, ty + th + 62), "电视 50 英寸", size=19, fill=INK)
    text(d, (tx, ty + th + 86), "机身约 110 × 62 cm", size=18, fill=MUTED)

    # 平板 25 × 17 cm
    pw, ph = 25 * scale, 17 * scale
    px, py = 390, 500
    draw_tablet(d, px, py, pw, ph, content="doodle")
    text(d, (px, py + ph + 8), "平板 10～11 英寸", size=18, fill=INK)
    text(d, (px, py + ph + 31), "约 25 × 17 cm", size=17, fill=MUTED)

    # 手机 7.6 × 16 cm
    fw, fh = 7.6 * scale, 16 * scale
    fx, fy = 610, 500
    draw_phone(d, fx, fy, fw, fh, content="bubbles")
    text(d, (fx - 10, fy + fh + 8), "手机 6.1～6.7 英寸", size=18, fill=INK)
    text(d, (fx - 10, fy + fh + 31), "约 7.6 × 16 cm", size=17, fill=MUTED)

    # 掌机 24 × 10.2 cm
    hw_, hh = 24 * scale, 10.2 * scale
    hx, hy = 735, 500
    d.rounded_rectangle([hx, hy, hx + hw_, hy + hh], radius=18,
                        fill=BEZEL, outline=INK, width=3)
    d.rounded_rectangle([hx + hw_ * 0.22, hy + hh * 0.10,
                         hx + hw_ * 0.78, hy + hh * 0.90], radius=8,
                        fill=(211, 229, 234))
    for side in (0, 1):
        cx = hx + hw_ * (0.11 + 0.78 * side)
        cy = hy + hh * 0.46
        r = hh * 0.14
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(238, 231, 220),
                  outline=INK, width=2)
        for i in range(2):
            bx = cx + (1 if side == 0 else -1) * hw_ * 0.055
            by = hy + hh * (0.72 + 0.12 * i)
            br = hh * 0.055
            d.ellipse([bx - br, by - br, bx + br, by + br], fill=CORAL)
    text(d, (hx, hy + hh + 12), "掌机约 24 × 10 cm", size=18, fill=INK)

    # 手柄 16 × 10.5 cm
    gw, gh = 16 * scale, 10.5 * scale
    gx, gy = 1180, 710
    draw_gamepad(d, gx, gy, gw, gh)
    text(d, (gx, gy + gh + 8), "手柄 16 × 10 cm", size=18, fill=INK)

    # 键盘 38 × 13 cm
    kw, kh = 38 * scale, 13 * scale
    kx, ky = 390, 690
    draw_keyboard(d, kx, ky, kw, kh)
    text(d, (kx, ky + kh + 14), "键盘约 38 × 13 cm", size=18, fill=INK)

    # 鼠标 10.5 × 6.3 cm
    mwx, mwy = 10.5 * scale, 6.3 * scale
    mx2, my2 = 700, 740
    draw_mouse(d, mx2, my2, mwx, mwy)
    text(d, (mx2 - 10, my2 + mwy + 12), "鼠标约 10.5 × 6.3 cm", size=18, fill=INK)

    # 耳机
    hwx, hwy = 105, 112
    hx2, hy2 = 860, 700
    draw_headphones(d, hx2, hy2, hwx, hwy)
    text(d, (hx2, hy2 + hwy + 14), "耳机头梁宽 14～16 cm", size=18, fill=INK)

    # 触控笔
    stx, sty = 16.5 * scale, 0.9 * scale
    sx, sy = 1000, 780
    draw_stylus(d, sx, sy, stx, sty)
    text(d, (sx, sy + sty + 16), "触控笔 16.5 × 0.9 cm", size=18, fill=INK)

    # 比例尺 20 cm
    bar_x, bar_y = 1420, 1110
    d.line([(bar_x, bar_y), (bar_x + 20 * scale, bar_y)], fill=INK, width=4)
    d.line([(bar_x, bar_y - 8), (bar_x, bar_y + 8)], fill=INK, width=3)
    d.line([(bar_x + 20 * scale, bar_y - 8), (bar_x + 20 * scale, bar_y + 8)],
           fill=INK, width=3)
    text(d, (bar_x + 10 * scale, bar_y - 28), "20 cm", size=19, fill=INK, anchor="mm")
    text(d, (70, 1185),
         "设备为通用化示意，不含品牌标志、具体型号或真实游戏画面；尺寸为公开产品常见范围与绘本示意值，非产品/安全认证。",
         size=20, fill=MUTED)

    out = OUT / "数字娱乐设备比例.png"
    img.save(out)
    return out


# ---------- 场景布置侧视示意 ----------

def seated_pose(d: ImageDraw.ImageDraw, hip_x: float, hip_y: float, scale: float,
                arm_to=None, chair: str = "chair", floor_y: float | None = None, eye_height_cm: float | None = None):
    """简单侧视坐姿示意（面向右）。返回 eye 位置。"""
    shoulder = (hip_x + 6 * scale, hip_y - 40 * scale)
    head_center = (shoulder[0] + 3 * scale, shoulder[1] - 14 * scale)
    head_r = 9.5 * scale
    if eye_height_cm is not None and floor_y is not None:
        eye_y = floor_y - eye_height_cm * scale
        head_center = (head_center[0], eye_y + 1.5 * scale)
        shoulder = (shoulder[0], head_center[1] + 14 * scale)
    # 腿
    if chair in ("chair", "stool"):
        knee = (hip_x + 27 * scale, hip_y + 1 * scale)
        foot_y = (floor_y - 3.5 * scale) if floor_y is not None else hip_y + 35 * scale
        foot = (hip_x + 33 * scale, foot_y)
    else:
        # 地面坐垫：小腿向前下方
        knee = (hip_x + 26 * scale, hip_y - 10 * scale)
        foot_y = (floor_y - 3 * scale) if floor_y is not None else hip_y - 2 * scale
        foot = (hip_x + 42 * scale, foot_y)
    lw = max(6, int(7 * scale))
    # 远侧腿
    d.line([(hip_x, hip_y), knee], fill=CHILD, width=lw, joint="curve")
    d.line([knee, foot], fill=CHILD, width=lw, joint="curve")
    d.ellipse([foot[0] - 5 * scale, foot[1] - 3.5 * scale,
               foot[0] + 5 * scale, foot[1] + 3.5 * scale],
              fill=CHILD, outline=CHILD_LINE, width=2)
    # 躯干
    d.line([(hip_x, hip_y), shoulder], fill=CHILD, width=max(8, int(14 * scale)))
    # 头颈
    d.line([shoulder, (head_center[0], head_center[1] + head_r * 0.8)],
           fill=CHILD, width=max(5, int(6 * scale)))
    d.ellipse([head_center[0] - head_r, head_center[1] - head_r,
               head_center[0] + head_r, head_center[1] + head_r],
              fill=CHILD, outline=CHILD_LINE, width=3)
    if arm_to is None:
        arm_to = (shoulder[0] + 15 * scale, shoulder[1] + 38 * scale)
    # 手臂：先向肘部下垂，再伸向目标；侧视示意不追求真实关节解算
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


def hdim(d: ImageDraw.ImageDraw, y: float, x1: float, x2: float, s: str,
         size: int = 17, color=MUTED):
    d.line([(x1, y), (x2, y)], fill=color, width=2)
    for x in (x1, x2):
        d.line([(x, y - 5), (x, y + 5)], fill=color, width=2)
    label_box(d, ((x1 + x2) / 2, y - 14), s, size=size, fill=color,
              anchor="mb")


def vdim(d: ImageDraw.ImageDraw, x: float, y1: float, y2: float, s: str,
         size: int = 17, color=MUTED, side: str = "right"):
    d.line([(x, y1), (x, y2)], fill=color, width=2)
    for y in (y1, y2):
        d.line([(x - 5, y), (x + 5, y)], fill=color, width=2)
    if side == "left":
        label_box(d, (x - 10, (y1 + y2) / 2), s, size=size, fill=color, anchor="rm")
    else:
        label_box(d, (x + 10, (y1 + y2) / 2), s, size=size, fill=color, anchor="lm")


def make_setup_reference() -> Path:
    W, H = 1800, 1250
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    text(d, (50, 34), "小乐数字娱乐布置尺度示意（侧视）", size=50, title=True)
    text(d, (52, 98), "单位：cm｜基准示意，非最终构图、非定稿美术；人物为简化比例示意",
         size=25, fill=MUTED)

    scale = 3.0
    boxes = [(50, 140, 880, 640), (920, 140, 1750, 640),
             (50, 690, 880, 1190), (920, 690, 1750, 1190)]
    for box in boxes:
        panel(d, box, radius=22)

    # --- 面板 1：手机 ---
    x0, y0, x1, y1 = boxes[0]
    text(d, (x0 + 22, y0 + 14), "手机｜竖持休闲小游戏", size=28, title=True)
    text(d, (x0 + 22, y0 + 52), "地面坐垫；屏幕距眼约 25～35 cm；双手托住机身",
         size=20, fill=MUTED)
    gy = y1 - 58
    d.line([(x0 + 22, gy), (x1 - 22, gy)], fill=(208, 198, 185), width=2)
    hip_x = x0 + 150
    # 坐垫
    d.rounded_rectangle([hip_x - 44, gy - 12 * scale, hip_x + 50, gy],
                        radius=12, fill=(236, 218, 204), outline=SOFT_BORDER, width=2)
    hip_y = gy - 12 * scale
    eye, head = seated_pose(d, hip_x, hip_y, scale,
                            arm_to=(hip_x + 124, hip_y - 146),
                            chair="floor", floor_y=gy)
    # 手机
    phone_x, phone_y = eye[0] + 30 * scale, eye[1] - 2 * scale
    draw_phone(d, phone_x, phone_y, 7.6 * scale, 16 * scale)
    d.line([eye, (phone_x + 3.8 * scale, phone_y + 8 * scale)],
           fill=(160, 175, 184), width=2)
    hdim(d, eye[1] - 24 * scale, eye[0], phone_x + 3.8 * scale,
         "屏幕距眼 25～35 cm", size=18)
    # 尺寸提示
    text(d, (x0 + 300, y0 + 104), "坐垫约 12 cm 厚；掌根和小指托住机身下沿",
         size=19, fill=MUTED)
    text(d, (x0 + 22, y1 - 44),
         "竖持：双拇指在屏幕下半部点按；手机不遮住嘴，屏幕不贴脸。",
         size=20, fill=INK)

    # --- 面板 2：平板支架 ---
    x0, y0, x1, y1 = boxes[1]
    text(d, (x0 + 22, y0 + 14), "平板｜桌面支架与触控笔", size=28, title=True)
    text(d, (x0 + 22, y0 + 52), "现有矮玩桌 55 cm，配 30 cm 矮凳（也可按电脑桌变体重排）",
         size=20, fill=MUTED)
    gy = y1 - 58
    d.line([(x0 + 22, gy), (x1 - 22, gy)], fill=(208, 198, 185), width=2)
    # 桌子
    table_top_y = gy - 55 * scale
    table_x0 = x0 + 330
    d.rectangle([table_x0, table_top_y, table_x0 + 260, table_top_y + 3 * scale],
                fill=WOOD)
    d.rectangle([table_x0, table_top_y + 3 * scale, table_x0 + 260,
                 table_top_y + 3 * scale + 3], fill=WOOD_DARK)
    for leg_x in (table_x0 + 14, table_x0 + 236):
        d.rectangle([leg_x, table_top_y + 3 * scale, leg_x + 3 * scale, gy],
                    fill=WOOD)
    # 矮凳
    hip_x = x0 + 200
    seat_y = gy - 30 * scale
    d.rectangle([hip_x - 28, seat_y, hip_x + 32, seat_y + 3 * scale], fill=WOOD)
    for leg_x in (hip_x - 24, hip_x + 22):
        d.rectangle([leg_x, seat_y + 3 * scale, leg_x + 2.5 * scale, gy], fill=WOOD)
    hip_y = seat_y
    # 平板与支架（侧面）
    tab_x, tab_base = table_x0 + 55, table_top_y
    angle = math.radians(62)
    tab_len = 17 * scale
    top_x = tab_x + math.cos(angle) * tab_len
    top_y = tab_base - math.sin(angle) * tab_len
    d.line([(tab_x, tab_base), (top_x, top_y)], fill=BEZEL,
           width=max(6, int(1.2 * scale)))
    # 支架
    d.line([(tab_x - 5, tab_base), (tab_x - 35, tab_base)], fill=WOOD_DARK, width=5)
    d.line([(tab_x - 20, tab_base), (tab_x + 12, tab_base - 22)], fill=WOOD_DARK, width=4)
    eye, head = seated_pose(d, hip_x, hip_y, scale,
                            arm_to=(tab_x - 8, table_top_y - 20), chair="stool",
                            floor_y=gy)
    # 视线与被操作区域
    d.line([eye, (tab_x + 10, tab_base - 24)], fill=(160, 175, 184), width=2)
    hdim(d, eye[1] - 22 * scale, eye[0], tab_x,
         "视距 35～50 cm", size=18)
    # 桌高/座高
    vdim(d, x0 + 58, table_top_y, gy, "55 cm", size=18)
    vdim(d, x0 + 96, seat_y, gy, "30 cm", size=18)
    text(d, (x0 + 22, y1 - 44),
         "平板面与桌面约 55～75°；支架底座落在桌面；手从支架前方进入，不穿过屏幕。",
         size=20, fill=INK)

    # --- 面板 3：电脑桌椅 ---
    x0, y0, x1, y1 = boxes[2]
    text(d, (x0 + 22, y0 + 14), f"电脑｜小乐 {HEIGHT_CM} cm 与配套桌椅", size=28, title=True)
    seat_height = COMPUTER["seat_height_cm"]
    desk_height = COMPUTER["desk_height_recommended_cm"]
    desk_min, desk_max = COMPUTER["desk_height_cm"]
    clear_min, clear_max = COMPUTER["under_desk_clearance_cm"]
    seat_depth = sum(COMPUTER["seat_depth_cm"]) / 2
    eye_min, eye_max = PARAMS["character"]["sitting_eye_height_cm"]
    eye_height = (eye_min + eye_max) / 2
    text(d, (x0 + 22, y0 + 52),
         f"椅面 {seat_height} cm、桌面 {desk_min}～{desk_max} cm；双脚落地，屏幕中心接近坐姿眼高",
         size=20, fill=MUTED)
    gy = y1 - 58
    d.line([(x0 + 22, gy), (x1 - 22, gy)], fill=(208, 198, 185), width=2)
    hip_x = x0 + 150
    seat_y = gy - seat_height * scale
    desk_x0 = x0 + 270
    desk_top = gy - desk_height * scale
    # 椅子
    seat_left = hip_x - 34
    seat_right = seat_left + seat_depth * scale
    d.rectangle([seat_left, seat_y, seat_right, seat_y + 3 * scale], fill=WOOD)
    d.rectangle([hip_x - 34, seat_y - 44 * scale, hip_x - 30, seat_y],
                fill=WOOD)
    d.rectangle([hip_x - 34, seat_y - 44 * scale, hip_x + 4, seat_y - 40 * scale],
                fill=WOOD)
    for leg_x in (seat_left + 4, seat_right - 4 * scale):
        d.rectangle([leg_x, seat_y + 3 * scale, leg_x + 2.5 * scale, gy], fill=WOOD)
    # 桌子
    desk_w = 180
    d.rectangle([desk_x0, desk_top, desk_x0 + desk_w, desk_top + 3 * scale], fill=WOOD)
    d.rectangle([desk_x0, desk_top + 3 * scale, desk_x0 + desk_w, gy - clear_max * scale],
                fill=WOOD_DARK)
    for leg_x in (desk_x0 + 16, desk_x0 + desk_w - 30):
        d.rectangle([leg_x, desk_top + 3 * scale, leg_x + 3 * scale, gy], fill=WOOD)
    # 显示器侧面
    mon_center_y = gy - eye_height * scale
    mon_x = desk_x0 + 125
    d.rectangle([mon_x, mon_center_y - 15 * scale, mon_x + 10, mon_center_y + 15 * scale],
                fill=BEZEL)
    d.line([(mon_x + 5, mon_center_y + 15 * scale), (mon_x + 5, desk_top)],
           fill=BEZEL, width=6)
    d.rectangle([mon_x - 16, desk_top - 4, mon_x + 26, desk_top], fill=BEZEL)
    text(d, (mon_x + 26, mon_center_y + 16), "显示器（侧视）",
         size=16, fill=MUTED)
    # 键盘和鼠标
    d.rounded_rectangle([desk_x0 + 20, desk_top - 4, desk_x0 + 90, desk_top],
                        radius=2, fill=(238, 231, 220), outline=INK, width=1)
    d.ellipse([desk_x0 + 108, desk_top - 6, desk_x0 + 124, desk_top],
              fill=(247, 242, 233), outline=INK, width=1)
    eye, head = seated_pose(d, hip_x, seat_y, scale,
                            arm_to=(desk_x0 + 50, desk_top - 6), chair="chair",
                            floor_y=gy, eye_height_cm=eye_height)
    # 视线
    d.line([eye, (mon_x, mon_center_y)], fill=(160, 175, 184), width=2)
    vdim(d, x0 + 58, seat_y, gy, f"{seat_height} cm", size=18)
    vdim(d, desk_x0 + desk_w + 28, desk_top, gy, f"{desk_height} cm", size=18)
    hdim(d, gy - 10, eye[0], mon_x, "视距 50～70 cm", size=18)
    label_box(d, (mon_x + 26, mon_center_y - 12), f"屏幕中心 ≈ {eye_min}～{eye_max} cm", size=17,
              anchor="lm")
    label_box(d, (eye[0] + 20, eye[1] - 14), "坐姿眼高", size=16, anchor="lm")
    text(d, (x0 + 22, y1 - 44),
         f"肘部约 90～110°；键盘距桌沿约 8～12 cm；桌下净空 {clear_min}～{clear_max} cm。",
         size=20, fill=INK)

    # --- 面板 4：电视主机 ---
    x0, y0, x1, y1 = boxes[3]
    text(d, (x0 + 22, y0 + 14), "游戏主机｜电视与无线手柄", size=28, title=True)
    text(d, (x0 + 22, y0 + 52), "电视 43～50 英寸；视距约 1.5～2.0 m；可坐软垫或矮凳",
         size=20, fill=MUTED)
    gy = y1 - 58
    d.line([(x0 + 22, gy), (x1 - 22, gy)], fill=(208, 198, 185), width=2)
    hip_x = x0 + 130
    # 坐垫
    d.rounded_rectangle([hip_x - 44, gy - 12 * scale, hip_x + 50, gy],
                        radius=12, fill=(236, 218, 204), outline=SOFT_BORDER, width=2)
    hip_y = gy - 12 * scale
    # 电视柜
    tv_x0 = x0 + 560
    cab_top = gy - 40 * scale
    d.rectangle([tv_x0 - 22, cab_top, tv_x0 + 240, cab_top + 5 * scale], fill=WOOD)
    d.rectangle([tv_x0 + 10, cab_top + 5 * scale, tv_x0 + 17, gy], fill=WOOD)
    d.rectangle([tv_x0 + 200, cab_top + 5 * scale, tv_x0 + 207, gy], fill=WOOD)
    # 电视侧面
    tv_center = gy - 95 * scale
    tv_h = 62 * scale
    d.rectangle([tv_x0 + 95, tv_center - tv_h / 2, tv_x0 + 113,
                 tv_center + tv_h / 2], fill=BEZEL)
    d.line([(tv_x0 + 104, tv_center + tv_h / 2), (tv_x0 + 104, cab_top)],
           fill=BEZEL, width=7)
    d.rectangle([tv_x0 + 70, cab_top - 4, tv_x0 + 140, cab_top + 4], fill=BEZEL)
    text(d, (tv_x0 + 120, tv_center + 30), "电视（侧视）",
         size=16, fill=MUTED)
    eye, head = seated_pose(d, hip_x, hip_y, scale,
                            arm_to=(hip_x + 62, hip_y - 30), chair="floor",
                            floor_y=gy)
    # 手柄
    d.rounded_rectangle([hip_x + 50, hip_y - 40, hip_x + 82, hip_y - 27],
                        radius=8, fill=BLUE, outline=INK, width=2)
    d.line([eye, (tv_x0 + 104, tv_center)], fill=(160, 175, 184), width=2)
    hdim(d, gy - 14, eye[0], tv_x0 + 104, "视距约 1.5～2.0 m", size=18)
    vdim(d, x0 + 58, tv_center, gy, "90～105 cm", size=18)
    label_box(d, (hip_x + 70, hip_y - 62), "双手握手柄，肘部放松", size=17,
              anchor="lm")
    text(d, (x0 + 22, y1 - 44),
         "小乐侧身朝向电视，双手握手柄。看清视线、屏幕和坐姿。",
         size=20, fill=INK)

    out = OUT / "数字娱乐桌椅与屏幕布置.png"
    img.save(out)
    return out


# ---------- 原创屏幕界面 ----------

def make_screen_ui_sheet() -> Path:
    W, H = 1800, 1250
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    text(d, (50, 34), "小乐数字娱乐｜原创屏幕界面方向示意", size=50, title=True)
    text(d, (52, 98), "仅作屏幕内容与色彩参考，非最终画风、非可发布素材；不使用真实游戏画面、角色、UI 或品牌",
         size=25, fill=MUTED)

    boxes = [(50, 140, 880, 660), (920, 140, 1750, 660),
             (50, 700, 880, 1210), (920, 700, 1750, 1210)]
    for box in boxes:
        panel(d, box, radius=22)

    # 面板 1：手机游戏
    x0, y0, x1, y1 = boxes[0]
    text(d, (x0 + 22, y0 + 14), "手机｜鲸鱼泡泡（休闲小游戏）", size=28, title=True)
    text(d, (x0 + 22, y0 + 54), "竖持双拇指 · 泡泡配对 · 圆润原创图标", size=20, fill=MUTED)
    phone_w, phone_h = 230, 380
    phone_x, phone_y = (x0 + x1 - phone_w) // 2, y0 + 100
    sx0, sy0, sx1, sy1 = draw_phone(d, phone_x, phone_y, phone_w, phone_h, content="bubbles")
    # 在屏幕内放大原创界面，覆盖默认的小界面
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=20, fill=CREAM)
    sw, sh = sx1 - sx0, sy1 - sy0
    d.rounded_rectangle([sx0 + 14, sy0 + 10, sx1 - 14, sy0 + 20], radius=5, fill=INK)
    d.rounded_rectangle([sx0 + 20, sy0 + 42, sx1 - 20, sy0 + 92], radius=14, fill=BLUE)
    text(d, (sx0 + sw / 2, sy0 + 67), "鲸鱼泡泡", size=25, fill=CREAM, anchor="mm")
    # 顶部分数
    for i in range(3):
        cx = sx0 + 36 + i * 28
        cy = sy0 + 112
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=CORAL)
    text(d, (sx1 - 28, sy0 + 112), "12", size=22, fill=INK, anchor="rm")
    # 泡泡
    bubbles = [(PINK, 0.34, 0.45, 0.12), (YELLOW, 0.66, 0.45, 0.11),
               (TEAL, 0.28, 0.61, 0.11), (BLUE, 0.72, 0.61, 0.12),
               (CORAL, 0.50, 0.76, 0.11)]
    for c, fx, fy, fr in bubbles:
        cx, cy, r = sx0 + sw * fx, sy0 + sh * fy, sw * fr
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c,
                  outline=DEEP_BLUE, width=2)
        d.ellipse([cx - r * 0.45, cy - r * 0.50, cx - r * 0.15, cy - r * 0.20],
                  fill=CREAM)
    # 小鲸鱼
    whale_icon(d, sx0 + 22, sy0 + sh * 0.83, sw * 0.30, sh * 0.10,
               fill=TEAL, outline=DEEP_BLUE, line_width=2)
    d.rounded_rectangle([sx0 + sw * 0.50, sy0 + sh * 0.85, sx1 - 22,
                         sy0 + sh * 0.92], radius=12, fill=CORAL)
    text(d, (sx0 + sw * 0.70, sy0 + sh * 0.885), "再来一局", size=17,
         fill=CREAM, anchor="mm")
    text(d, (x0 + 22, y1 - 36), "原创泡泡、鲸尾、星星与心形计分；不照搬真实消除游戏。",
         size=18, fill=MUTED)

    # 面板 2：平板画板
    x0, y0, x1, y1 = boxes[1]
    text(d, (x0 + 22, y0 + 14), "平板｜小鲸鱼画板（触控笔涂鸦）", size=28, title=True)
    text(d, (x0 + 22, y0 + 54), "桌面支架 · 三指握笔 · 小鲸鱼线稿与彩色笔触", size=20, fill=MUTED)
    pw, ph = 560, 380
    px, py = x0 + 135, y0 + 100
    draw_tablet(d, px, py, pw, ph, content="doodle")
    # 放大重绘
    d.rounded_rectangle([px + 18, py + 14, px + pw - 18, py + ph - 14],
                        radius=16, fill=SCREEN)
    sx0, sy0, sx1, sy1 = px + 18, py + 14, px + pw - 18, py + ph - 14
    sw, sh = sx1 - sx0, sy1 - sy0
    d.rounded_rectangle([sx0 + 12, sy0 + 12, sx1 - 12, sy0 + 62], radius=14, fill=BLUE)
    text(d, (sx0 + sw * 0.32, sy0 + 37), "小鲸鱼画板", size=23, fill=CREAM, anchor="mm")
    text(d, (sx0 + sw * 0.80, sy0 + 37), "撤销", size=19, fill=CREAM, anchor="mm")
    # 色点
    for i, c in enumerate([TEAL, BLUE, CORAL, YELLOW, PINK, DEEP_BLUE]):
        cx, cy = sx0 + 38, sy0 + 95 + i * 34
        r = 13
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c, outline=CREAM, width=3)
    # 鲸鱼线稿
    wx, wy, ww, wh = sx0 + 130, sy0 + 100, sw * 0.52, sh * 0.36
    d.ellipse([wx, wy + wh * 0.22, wx + ww * 0.72, wy + wh * 0.86],
              fill=CREAM, outline=DEEP_BLUE, width=5)
    tail = [(wx + ww * 0.66, wy + wh * 0.52), (wx + ww * 0.88, wy + wh * 0.20),
            (wx + ww * 0.91, wy + wh * 0.48), (wx + ww * 1.00, wy + wh * 0.24),
            (wx + ww * 0.96, wy + wh * 0.66), (wx + ww * 0.72, wy + wh * 0.76)]
    d.line(tail + [tail[0]], fill=DEEP_BLUE, width=5, joint="curve")
    d.ellipse([wx + ww * 0.20 - 7, wy + wh * 0.52 - 7,
               wx + ww * 0.20 + 7, wy + wh * 0.52 + 7], fill=INK)
    d.arc([wx + ww * 0.16, wy + wh * 0.12, wx + ww * 0.40, wy + wh * 0.46],
          200, 340, fill=DEEP_BLUE, width=4)
    # 彩色笔触
    for i, c in enumerate([TEAL, CORAL, YELLOW, BLUE, PINK]):
        yy = sy0 + sh * (0.68 + 0.04 * (i % 2))
        d.arc([sx0 + sw * (0.24 + 0.10 * i), yy,
               sx0 + sw * (0.34 + 0.10 * i), yy + sh * 0.10],
              200, 330, fill=c, width=8)
    text(d, (sx0 + sw * 0.56, sy0 + sh * 0.92), "今天画了一只小鲸鱼",
         size=19, fill=MUTED, anchor="mm")
    text(d, (x0 + 22, y1 - 36), "平板在支架上、非握笔手扶边；界面元素与鲸鱼线稿均为原创。",
         size=18, fill=MUTED)

    # 面板 3：电脑积木建造
    x0, y0, x1, y1 = boxes[2]
    text(d, (x0 + 22, y0 + 14), "电脑｜积木小屋（键鼠建造）", size=28, title=True)
    text(d, (x0 + 22, y0 + 54), f"小乐 {HEIGHT_CM} cm · 左手键盘右手鼠标 · 木积木与图纸", size=20, fill=MUTED)
    mw, mh = 560, 320
    mx, my = x0 + 130, y0 + 104
    draw_monitor(d, mx, my, mw, mh, content="blocks")
    # 重新绘制屏幕
    sx0, sy0, sx1, sy1 = mx + 20, my + 12, mx + mw - 20, my + mh - 12
    sw, sh = sx1 - sx0, sy1 - sy0
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=10, fill=(211, 229, 234))
    d.rectangle([sx0, sy0 + sh * 0.72, sx1, sy1], fill=(238, 221, 190))
    d.rectangle([sx0, sy0 + sh * 0.71, sx1, sy0 + sh * 0.73], fill=WOOD_DARK)
    d.rounded_rectangle([sx0 + 18, sy0 + 16, sx0 + 220, sy0 + 58], radius=14, fill=TEAL)
    text(d, (sx0 + 119, sy0 + 37), "积木小屋", size=24, fill=CREAM, anchor="mm")
    # 图纸
    d.rounded_rectangle([sx0 + 26, sy0 + 92, sx0 + 135, sy0 + 210],
                        radius=12, fill=CREAM, outline=SOFT_BORDER, width=2)
    text(d, (sx0 + 80, sy0 + 115), "图纸", size=18, fill=MUTED, anchor="mm")
    for i in range(2):
        d.rectangle([sx0 + 52 + i * 38, sy0 + 150 + i * 14,
                     sx0 + 82 + i * 38, sy0 + 174 + i * 14], fill=WOOD)
    # 积木小屋：三层积木与屋顶均留在屏幕上半部以内
    bx = sx0 + sw * 0.62
    by = sy0 + sh * 0.72
    tower = [(sw * 0.20, sh * 0.10, 0), (sw * 0.14, sh * 0.10, sh * 0.10),
             (sw * 0.17, sh * 0.10, sh * 0.20)]
    for w, h, top in tower:
        d.rounded_rectangle([bx - w / 2, by - top - h, bx + w / 2, by - top],
                            radius=4, fill=WOOD, outline=WOOD_DARK, width=2)
    roof_base = by - sh * 0.30
    d.polygon([(bx - sw * 0.13, roof_base), (bx, roof_base - sh * 0.13),
               (bx + sw * 0.13, roof_base)],
              fill=CORAL, outline=WOOD_DARK)
    # 鲸鱼伙伴
    whale_icon(d, sx0 + sw * 0.22, sy0 + sh * 0.63, sw * 0.17, sh * 0.18,
               fill=TEAL, outline=DEEP_BLUE, line_width=2)
    # 底部按钮
    for i, c in enumerate([BLUE, CREAM, CORAL]):
        d.rounded_rectangle([sx0 + sw * (0.40 + 0.14 * i), sy0 + sh * 0.82,
                             sx0 + sw * (0.50 + 0.14 * i), sy0 + sh * 0.93],
                            radius=8, fill=c, outline=SOFT_BORDER, width=1)
    text(d, (sx0 + sw * 0.45, sy0 + sh * 0.875), "搭建", size=16, fill=CREAM, anchor="mm")
    text(d, (sx0 + sw * 0.59, sy0 + sh * 0.875), "旋转", size=16, fill=INK, anchor="mm")
    text(d, (sx0 + sw * 0.73, sy0 + sh * 0.875), "保存", size=16, fill=CREAM, anchor="mm")
    text(d, (x0 + 22, y1 - 36), "木色积木、蓝图卡片与小鲸鱼伙伴；不使用知名沙盒游戏的像素方块。",
         size=18, fill=MUTED)

    # 面板 4：主机音乐节奏
    x0, y0, x1, y1 = boxes[3]
    text(d, (x0 + 22, y0 + 14), "游戏主机｜彩带节拍（音乐节奏）", size=28, title=True)
    text(d, (x0 + 22, y0 + 54), "无线手柄或掌机 · 三条柔和彩带轨道 · 原创节奏音符", size=20, fill=MUTED)
    tw_, th_ = 560, 315
    tx, ty = x0 + 135, y0 + 88
    draw_tv(d, tx, ty, tw_, th_, content="rhythm")
    # 重绘屏幕
    sx0, sy0, sx1, sy1 = tx + 18, ty + 10, tx + tw_ - 18, ty + th_ - 10
    sw, sh = sx1 - sx0, sy1 - sy0
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=10, fill=(246, 240, 229))
    lanes = [(0.26, TEAL), (0.50, CORAL), (0.74, BLUE)]
    for fx, c in lanes:
        cx = sx0 + sw * fx
        d.line([(cx - sw * 0.11, sy1), (cx + sw * 0.03, sy0 + sh * 0.18)],
               fill=c, width=22)
    notes = [(0.28, 0.30, YELLOW), (0.46, 0.45, CREAM), (0.67, 0.61, PINK),
             (0.37, 0.65, CREAM), (0.59, 0.80, YELLOW), (0.49, 0.22, PINK)]
    for fx, fy, c in notes:
        cx, cy = sx0 + sw * fx, sy0 + sh * fy
        r = 16
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c, outline=INK, width=2)
    d.rounded_rectangle([sx0 + 18, sy0 + 14, sx0 + 240, sy0 + 58], radius=14, fill=WOOD)
    text(d, (sx0 + 129, sy0 + 36), "彩带节拍", size=24, fill=INK, anchor="mm")
    # 底部按钮
    for i, c in enumerate([TEAL, CORAL, BLUE]):
        cx = sx0 + sw * (0.36 + 0.14 * i)
        d.ellipse([cx - 26, sy1 - 62, cx + 26, sy1 - 10], fill=c, outline=CREAM, width=4)
        text(d, (cx, sy1 - 36), str(i + 1), size=20, fill=CREAM, anchor="mm")
    whale_icon(d, sx0 + sw * 0.80, sy0 + sh * 0.66, sw * 0.15, sh * 0.20,
               fill=TEAL, outline=DEEP_BLUE, line_width=2)
    text(d, (x0 + 22, y1 - 36), "彩带、圆形音符与原创节拍按钮；音乐仅使用原创或合法授权素材。",
         size=18, fill=MUTED)

    text(d, (50, 1218),
         "以上为原创界面概念草图；正式屏幕内容须按 docs/屏幕里的小天地.md 第五节重绘为暖色水粉绘本质感，不得加入真实品牌、真实游戏或真实歌曲。",
         size=18, fill=MUTED)

    out = OUT / "原创游戏界面参考.png"
    img.save(out)
    return out


def main():
    for out in (make_device_scale(), make_setup_reference(), make_screen_ui_sheet()):
        print(out)


if __name__ == "__main__":
    main()
