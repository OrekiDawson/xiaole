# -*- coding: utf-8 -*-
"""小鲸童的道具：笔记本电脑、平板、积木塔、扫帚、书本、耳机。全部原创像素绘制。"""
import math

from petart import (W, H, C, rgba, new_layer, _d, ell, rect, rrect, poly, line, arc, capsule,
                    add_part, glyph, star, heart, note, drop, bubble, dot, OUTLINE)


def _outlined(layer):
    out = new_layer()
    add_part(out, layer)
    return out


def laptop(i):
    layer = new_layer()
    d = _d(layer)
    # 屏幕外壳
    d.rounded_rectangle((27, 56, 53, 70), radius=3, fill=C['SLATE'], outline=C['OUT'], width=1)
    d.rounded_rectangle((29, 58, 51, 68), radius=1, fill=rgba('#d6f5ff'))
    # 屏幕内：代码行（逐帧打字）
    prog = i % 8
    lengths = [4 + (prog * 2) % 14, 8 + (i // 2) % 8, 3 + (prog * 3) % 10]
    widths = [min(12, x) for x in lengths]
    for k, w in enumerate(widths):
        y = 60 + k * 2
        d.rectangle((31, y, 31 + w, y), fill=rgba('#2f66ad'))
        if k == 0:
            d.rectangle((31, y, 33, y), fill=C['CORAL'])
    # 光标
    if i % 2 == 0:
        d.point((31 + widths[2] + 1, 64), fill=C['PURPLE'])
    # 小鲸鱼任务栏图标
    d.rectangle((29, 58, 51, 59), fill=rgba('#4b9be8'))
    d.point((48, 58), fill=C['MINT'])
    # 键盘底座
    d.rounded_rectangle((25, 69, 55, 73), radius=2, fill=rgba('#e6f0fc'), outline=C['OUT'], width=1)
    for kx in range(28, 53, 3):
        d.point((kx, 71), fill=C['SLATE'])
    d.rectangle((37, 72, 43, 72), fill=C['GREY'])
    return layer


def tablet(i):
    layer = new_layer()
    d = _d(layer)
    # 平板外壳
    d.rounded_rectangle((22, 51, 46, 67), radius=3, fill=C['SLATE'], outline=C['OUT'], width=1)
    d.rounded_rectangle((24, 53, 44, 65), radius=1, fill=rgba('#163f6b'))
    # 顶部信号条
    d.line([(26, 54), (42, 54)], fill=C['WHALE_DK'])
    # 指挥网络：中心小鲸童 → 3 个 agent 节点
    nodes = [(29, 60), (38, 57), (40, 62), (34, 64)]
    edges = [(0, 1), (0, 2), (0, 3), (1, 2)]
    for a, b in edges:
        d.line([nodes[a], nodes[b]], fill=rgba('#3aa0e8'))
    cols = [C['WHALE'], C['CORAL'], C['YELLOW'], C['MINT']]
    for k, (nx, ny) in enumerate(nodes):
        d.ellipse((nx - 2, ny - 2, nx + 2, ny + 2), fill=cols[k])
        d.ellipse((nx - 1, ny - 1, nx + 1, ny + 1), fill=rgba('#ffffff'))
        d.point((nx, ny), fill=cols[k])
    # 脉冲：沿第一条边移动的亮点
    t = (i % 5) / 4.0
    px = int(nodes[0][0] + (nodes[1][0] - nodes[0][0]) * t)
    py = int(nodes[0][1] + (nodes[1][1] - nodes[0][1]) * t)
    d.point((px, py), fill=C['YELLOW'])
    # 屏幕底部指令条
    d.rectangle((27, 66, 27 + (i * 2) % 12, 66), fill=C['WHALE'])
    return layer


BLOCK_COLORS = [C['CORAL'], C['YELLOW'], C['MINT'], C['PURPLE']]


def blocks(n):
    """积木塔：自下而上 n 块（0..4）。"""
    layer = new_layer()
    d = _d(layer)
    specs = [
        (53, 70, 61, 78, 0),   # 左下
        (62, 70, 70, 78, 1),   # 右下
        (58, 62, 66, 70, 2),   # 第二层
        (58, 54, 66, 62, 3),   # 顶层
    ]
    for k, (x0, y0, x1, y1, ci) in enumerate(specs[:n]):
        col = BLOCK_COLORS[ci]
        d.rounded_rectangle((x0, y0, x1, y1), radius=1, fill=col, outline=C['OUT'], width=1)
        # 高光
        d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=rgba('#ffffff', 150))
        # 小徽记：不同形状，代表不同 agent
        mx, my = (x0 + x1) // 2, (y0 + y1) // 2
        if ci == 0:
            d.rectangle((mx - 2, my - 1, mx + 2, my + 1), fill=C['CREAM'])
        elif ci == 1:
            d.polygon([(mx, my - 3), (mx + 3, my), (mx, my + 3), (mx - 3, my)], fill=C['CREAM'])
        elif ci == 2:
            d.ellipse((mx - 3, my - 3, mx + 3, my + 3), fill=C['CREAM'])
            d.ellipse((mx - 1, my - 1, mx + 1, my + 1), fill=col)
        else:
            star(layer, mx, my, color=C['CREAM'], px=1, small=False)
    return layer


def broom(swx=0.0):
    layer = new_layer()
    d = _d(layer)
    anchor = (32, 56)
    end = (55 + swx, 73)
    # 木柄
    capsule(layer, anchor, end, 1.3, rgba('#d9a066'))
    # 金属箍
    d.polygon([(end[0] - 4, end[1] - 2), (end[0] + 3, end[1] - 1), (end[0] + 4, end[1] + 2), (end[0] - 4, end[1] + 1)],
              fill=C['BLUE_HI'])
    # 扫帚毛
    bx, by = end[0], end[1] + 1
    d.polygon([(bx - 4, by + 1), (bx + 4, by + 2), (bx + 8 + swx * 0.4, by + 9), (bx - 6 + swx * 0.4, by + 9)],
              fill=rgba('#f4d27c'))
    for k in range(-4, 5, 2):
        d.line([(bx + k, by + 3), (bx + k + swx * 0.4 - 1, by + 8)], fill=rgba('#c79a48'))
    return _outlined(layer)


def books(wob=0):
    layer = new_layer()
    d = _d(layer)
    ox = int(wob)
    # 底层：珊瑚色
    d.rounded_rectangle((29, 57, 51, 63), radius=1, fill=C['CORAL'], outline=C['OUT'], width=1)
    d.rectangle((47, 58, 50, 62), fill=C['CREAM'])
    d.line([(32, 60), (43, 60)], fill=C['CREAM'])
    # 中层：薄荷色
    d.rounded_rectangle((31, 53, 49, 59), radius=1, fill=C['MINT'], outline=C['OUT'], width=1)
    d.rectangle((45, 54, 48, 58), fill=C['CREAM'])
    d.line([(34, 56), (42, 56)], fill=C['CREAM'])
    # 顶层：紫色（轻轻晃动）
    d.rounded_rectangle((33 + ox, 49, 47 + ox, 55), radius=1, fill=C['PURPLE'], outline=C['OUT'], width=1)
    d.rectangle((44 + ox, 50, 46 + ox, 54), fill=C['CREAM'])
    star(layer, 37 + ox, 52, color=C['YELLOW'], px=1, small=False)
    return layer


def headphones():
    layer = new_layer()
    d = _d(layer)
    # 头梁：一串圆点连成弧
    pts = []
    for t in range(21):
        a = math.pi * (0.08 + 0.84 * t / 20)
        pts.append((40 - 18 * math.cos(a), 36 - 22 * math.sin(a)))
    for px, py in pts:
        d.ellipse((px - 1.8, py - 1.8, px + 1.8, py + 1.8), fill=C['PINK_DK'])
    # 粉色头梁内侧高光
    for px, py in pts[4:-4]:
        d.point((px, py - 1), fill=C['PINK'])
    for cx in (24, 56):
        d.ellipse((cx - 5, 31, cx + 5, 42), fill=C['PINK_DK'])
        d.ellipse((cx - 3, 33, cx + 3, 40), fill=rgba('#ffd0dc'))
        d.point((cx - 1, 35), fill=C['WHITE'])
        d.rectangle((cx - 4, 39, cx + 4, 41), fill=C['PINK'])
    return _outlined(layer)
