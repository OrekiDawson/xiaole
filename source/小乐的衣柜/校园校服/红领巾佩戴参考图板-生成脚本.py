#!/usr/bin/env python3
"""绘制小乐少先队校服红领巾佩戴技术参考图。

本图为自绘技术示意，不复制官方图片、不使用真实学校校徽或校服品牌。
官方依据见同目录的《红领巾佩戴参考》。
"""

from __future__ import annotations

import math
import os
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "红领巾佩戴参考-复算校样.png"

WIDTH, HEIGHT = 1800, 1320
SCALE = 2

PAPER = (247, 241, 229)
PANEL = (253, 249, 242)
PANEL_LINE = (214, 203, 186)
MUTED = (108, 121, 132)
INK = (43, 57, 68)
SHIRT = (235, 243, 248)
SHIRT_SHADOW = (208, 224, 234)
SHIRT_LINE = (150, 174, 190)
SKIN = (244, 205, 174)
SKIN_SHADOW = (218, 169, 138)
RED = (199, 42, 35)
RED_DARK = (147, 25, 24)
RED_LIGHT = (231, 78, 60)
WRONG_X = (172, 45, 43)

FONT_DIR = Path(os.environ.get("XIAOLE_MISANS_DIR", Path.home() / ".local/share/fonts/MiSans"))


@lru_cache(maxsize=None)
def font(size: float, medium: bool = False) -> ImageFont.FreeTypeFont:
    weight = "Medium" if medium else "Regular"
    path = FONT_DIR / f"MiSans-{weight}.ttf"
    try:
        with path.open("rb") as font_file:
            face = ImageFont.truetype(font_file, max(1, round(size * SCALE)))
    except OSError as error:
        raise SystemExit(f"无法加载 MiSans {weight}：{path}") from error
    if face.getname() != ("MiSans", weight):
        raise SystemExit(f"{path} 实际字体为 {face.getname()}，需要 MiSans {weight}")
    return face


def sc(value: float) -> int:
    return round(value * SCALE)


def points(items) -> list[tuple[int, int]]:
    return [(sc(x), sc(y)) for x, y in items]


image = Image.new("RGB", (WIDTH * SCALE, HEIGHT * SCALE), PAPER)
draw = ImageDraw.Draw(image)


def rounded(x0, y0, x1, y1, radius, fill, outline=None, width=2):
    draw.rounded_rectangle(
        (sc(x0), sc(y0), sc(x1), sc(y1)),
        radius=sc(radius),
        fill=fill,
        outline=outline,
        width=sc(width) if outline else 0,
    )


def polygon(items, fill, outline=None, width=2):
    draw.polygon(points(items), fill=fill)
    if outline:
        draw.line(points(list(items) + [items[0]]), fill=outline, width=sc(width), joint="curve")


def line(items, fill, width=2):
    draw.line(points(items), fill=fill, width=sc(width), joint="curve")


def ellipse(x0, y0, x1, y1, fill, outline=None, width=2):
    draw.ellipse(
        (sc(x0), sc(y0), sc(x1), sc(y1)),
        fill=fill,
        outline=outline,
        width=sc(width) if outline else 0,
    )


def text(x, y, value, size=20, medium=False, fill=INK, anchor="la"):
    draw.text((sc(x), sc(y)), value, font=font(size, medium), fill=fill, anchor=anchor)


def arrow(start, end, fill=MUTED, width=2, head=9):
    line([start, end], fill, width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    left = (end[0] - head * math.cos(angle - 0.45), end[1] - head * math.sin(angle - 0.45))
    right = (end[0] - head * math.cos(angle + 0.45), end[1] - head * math.sin(angle + 0.45))
    polygon([end, left, right], fill)


def panel(x0, y0, x1, y1, title, subtitle):
    rounded(x0, y0, x1, y1, 18, PANEL, PANEL_LINE, 2)
    text(x0 + 24, y0 + 14, title, 30, True, INK)
    text(x0 + 24, y0 + 58, subtitle, 18, False, MUTED)


def torso_base(cx: float, top: float = 334, bottom: float = 710) -> None:
    """白色校服衬衫的肩颈与躯干示意，不含头部。"""
    rounded(cx - 44, 242, cx + 44, 405, 26, SKIN, SKIN_SHADOW, 2)
    body = [
        (cx - 52, top),
        (cx - 172, top + 30),
        (cx - 198, top + 104),
        (cx - 198, bottom),
        (cx + 198, bottom),
        (cx + 198, top + 104),
        (cx + 172, top + 30),
        (cx + 52, top),
    ]
    polygon(body, SHIRT, SHIRT_LINE, 2.2)
    polygon([(cx - 196, top + 112), (cx - 158, top + 98), (cx - 150, bottom - 4), (cx - 196, bottom - 4)], SHIRT_SHADOW)
    polygon([(cx + 196, top + 112), (cx + 158, top + 98), (cx + 150, bottom - 4), (cx + 196, bottom - 4)], SHIRT_SHADOW)
    line([(cx - 160, top + 100), (cx - 150, bottom - 8)], SHIRT_LINE, 1.4)
    line([(cx + 160, top + 100), (cx + 150, bottom - 8)], SHIRT_LINE, 1.4)


def front_view(x0, y0):
    cx = x0 + 270
    panel(x0, y0, x0 + 540, y0 + 570, "前视", "平结在胸口上方居中，两条尖角自然下垂")
    torso_base(cx)

    # 红领巾环绕肩颈的巾边：从肩头绕到胸前开口。
    band = [
        (cx - 148, 330),
        (cx - 96, 312),
        (cx - 48, 306),
        (cx + 48, 306),
        (cx + 96, 312),
        (cx + 148, 330),
        (cx + 138, 356),
        (cx + 92, 342),
        (cx + 48, 344),
        (cx + 24, 360),
        (cx, 378),
        (cx - 24, 360),
        (cx - 48, 344),
        (cx - 92, 342),
        (cx - 138, 356),
    ]
    polygon(band, RED, RED_DARK, 1.6)
    line([(cx - 142, 336), (cx - 92, 324)], RED_DARK, 1.2)
    line([(cx + 142, 336), (cx + 92, 324)], RED_DARK, 1.2)

    # 白色衬衫领压在巾边上，保留肩头红边和领口 V 形红巾。
    left_collar = [(cx - 52, 324), (cx - 114, 358), (cx - 76, 422), (cx - 16, 368)]
    right_collar = [(cx + 52, 324), (cx + 114, 358), (cx + 76, 422), (cx + 16, 368)]
    for collar in (left_collar, right_collar):
        polygon(collar, (244, 249, 252), SHIRT_LINE, 2.2)
    line([(cx - 52, 338), (cx - 22, 374)], SHIRT_LINE, 1.2)
    line([(cx + 52, 338), (cx + 22, 374)], SHIRT_LINE, 1.2)

    # 两条尖角：一条长、一条略短，均从平结下方自然垂落。
    shorter = [(cx + 4, 420), (cx + 18, 472), (cx + 34, 520), (cx + 30, 544), (cx + 14, 532), (cx + 2, 438)]
    polygon(shorter, RED, RED_DARK, 1.6)
    line([(cx + 12, 438), (cx + 26, 512)], RED_DARK, 1.3)
    longer = [(cx - 18, 414), (cx - 28, 462), (cx - 44, 532), (cx - 36, 578), (cx - 18, 560), (cx - 5, 434)]
    polygon(longer, RED, RED_DARK, 1.6)
    line([(cx - 17, 430), (cx - 33, 530)], RED_DARK, 1.3)
    line([(cx - 28, 468), (cx - 39, 520)], RED_LIGHT, 1.0)

    # 平结：一个小而紧的布结，不画成左右两个环的蝴蝶结。
    knot = [(cx - 17, 388), (cx + 5, 383), (cx + 22, 398), (cx + 14, 425), (cx - 10, 426), (cx - 23, 406)]
    polygon(knot, RED, RED_DARK, 2.1)
    line([(cx - 12, 394), (cx + 13, 415)], RED_DARK, 1.4)
    line([(cx + 11, 390), (cx - 7, 416)], RED_LIGHT, 1.0)

    arrow((cx + 164, 440), (cx + 24, 414), MUTED, 2, 8)
    text(cx + 166, 428, "平结", 17, False, MUTED)
    text(cx + 166, 452, "非蝴蝶结", 16, False, MUTED)
    arrow((cx - 160, 560), (cx - 38, 548), MUTED, 2, 8)
    text(cx - 194, 548, "两条尖角", 17, False, MUTED)


def back_view(x0, y0):
    cx = x0 + 270
    panel(x0, y0, x0 + 540, y0 + 570, "后视", "宽而浅的红色三角面，钝角对准脊柱")
    torso_base(cx)

    # 后领口
    rounded(cx - 64, 314, cx + 64, 350, 16, (244, 249, 252), SHIRT_LINE, 2)
    line([(cx - 52, 332), (cx + 52, 332)], SHIRT_LINE, 1.2)
    line([(cx, 350), (cx, 704)], SHIRT_LINE, 1.3)

    # 背面三角面：长边横过肩颈，钝角向下贴在脊柱上。
    triangle = [(cx - 154, 352), (cx + 154, 352), (cx, 466)]
    polygon(triangle, RED, RED_DARK, 1.8)
    line([(cx, 360), (cx, 450)], RED_DARK, 1.3)
    line([(cx - 120, 362), (cx - 32, 394)], RED_LIGHT, 1.0)
    line([(cx + 120, 362), (cx + 32, 394)], RED_LIGHT, 1.0)
    # 肩头被衣领压住的巾边只留窄窄一条红边。
    line([(cx - 150, 352), (cx - 66, 352)], RED_DARK, 1.2)
    line([(cx + 150, 352), (cx + 66, 352)], RED_DARK, 1.2)

    # 钝角角度提示：宽 V 形，不是尖锐的三角尖角。
    arrow((cx + 110, 520), (cx + 12, 456), MUTED, 2, 8)
    text(cx + 112, 506, "钝角在脊柱", 17, False, MUTED)
    text(cx + 112, 530, "不被衣领遮住", 16, False, MUTED)
    text(cx - 144, 500, "宽而浅的", 17, False, MUTED)
    text(cx - 144, 524, "红色三角面", 17, False, MUTED)


def side_view(x0, y0):
    cx = x0 + 270
    panel(x0, y0, x0 + 540, y0 + 570, "侧视", "胸前平结与背后三角面同时可见")
    # 略微偏侧的肩颈；正面朝画面左侧，背面朝画面右侧。
    rounded(cx - 20, 242, cx + 48, 405, 24, SKIN, SKIN_SHADOW, 2)
    body = [
        (cx - 44, 334),
        (cx - 128, 366),
        (cx - 144, 438),
        (cx - 136, 710),
        (cx + 112, 710),
        (cx + 138, 438),
        (cx + 126, 366),
        (cx + 50, 334),
    ]
    polygon(body, SHIRT, SHIRT_LINE, 2.2)
    polygon([(cx - 140, 446), (cx - 104, 432), (cx - 96, 706), (cx - 134, 706)], SHIRT_SHADOW)
    line([(cx + 96, 392), (cx + 122, 470), (cx + 114, 704)], SHIRT_LINE, 1.4)
    line([(cx - 84, 620), (cx - 86, 704)], SHIRT_LINE, 1.2)

    # 红领巾绕颈巾边、前结与垂角。
    band = [(cx - 46, 314), (cx + 66, 310), (cx + 76, 342), (cx + 10, 352), (cx - 52, 350)]
    polygon(band, RED, RED_DARK, 1.5)
    tail = [(cx - 65, 392), (cx - 81, 470), (cx - 92, 548), (cx - 82, 580), (cx - 64, 558), (cx - 52, 420)]
    polygon(tail, RED, RED_DARK, 1.6)
    line([(cx - 64, 420), (cx - 80, 530)], RED_DARK, 1.2)
    collar = [(cx - 40, 326), (cx - 100, 356), (cx - 66, 418), (cx - 6, 366)]
    polygon(collar, (244, 249, 252), SHIRT_LINE, 2.1)
    knot = [(cx - 44, 388), (cx - 24, 384), (cx - 10, 398), (cx - 18, 422), (cx - 40, 424), (cx - 52, 405)]
    polygon(knot, RED, RED_DARK, 2.0)
    line([(cx - 42, 396), (cx - 22, 414)], RED_DARK, 1.2)

    # 背面三角面：从侧后方看到窄一些的红色三角面与向下钝角。
    back_triangle = [(cx + 18, 334), (cx + 122, 366), (cx + 108, 470)]
    polygon(back_triangle, RED, RED_DARK, 1.8)
    line([(cx + 66, 376), (cx + 104, 454)], RED_DARK, 1.2)

    arrow((cx - 136, 476), (cx - 52, 404), MUTED, 2, 8)
    text(cx - 184, 468, "前结", 17, False, MUTED)
    arrow((cx + 132, 470), (cx + 58, 420), MUTED, 2, 8)
    text(cx + 102, 470, "后三角面", 17, False, MUTED)


def wrong_icon(kind: str, x0: float, y0: float, x1: float, y1: float):
    rounded(x0, y0, x1, y1, 14, (252, 247, 238), PANEL_LINE, 1.5)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 8
    # 简单衬衫领口
    polygon([(cx - 58, cy - 38), (cx - 22, cy - 14), (cx, cy - 28), (cx + 22, cy - 14), (cx + 58, cy - 38), (cx + 46, cy - 64), (cx - 46, cy - 64)], SHIRT, SHIRT_LINE, 1.4)
    if kind == "tie":
        polygon([(cx - 13, cy - 34), (cx + 13, cy - 34), (cx + 16, cy + 48), (cx, cy + 70), (cx - 16, cy + 48)], RED, RED_DARK, 1.5)
        polygon([(cx - 19, cy - 44), (cx + 19, cy - 44), (cx + 24, cy - 22), (cx, cy - 10), (cx - 24, cy - 22)], RED_DARK, RED_DARK, 1.2)
    elif kind == "bow":
        polygon([(cx - 58, cy - 22), (cx - 8, cy - 42), (cx - 8, cy + 2), (cx - 58, cy + 18), (cx - 66, cy - 2)], RED, RED_DARK, 1.5)
        polygon([(cx + 58, cy - 22), (cx + 8, cy - 42), (cx + 8, cy + 2), (cx + 58, cy + 18), (cx + 66, cy - 2)], RED, RED_DARK, 1.5)
        polygon([(cx - 12, cy - 34), (cx + 12, cy - 34), (cx + 16, cy - 8), (cx, cy + 4), (cx - 16, cy - 8)], RED_DARK, RED_DARK, 1.2)
    else:
        # 普通长围巾：细长绕颈 + 两条长带。
        line([(cx - 74, cy - 20), (cx - 38, cy - 36), (cx + 38, cy - 36), (cx + 74, cy - 20)], RED, 18)
        line([(cx - 74, cy - 8), (cx - 38, cy - 22), (cx + 38, cy - 22), (cx + 74, cy - 8)], RED, 14)
        polygon([(cx - 50, cy - 18), (cx - 66, cy + 58), (cx - 42, cy + 72), (cx - 30, cy - 10)], RED, RED_DARK, 1.4)
        polygon([(cx + 18, cy - 18), (cx + 12, cy + 56), (cx + 34, cy + 68), (cx + 46, cy - 12)], RED, RED_DARK, 1.4)
    # 红色叉号，用于明确“错误画法”；白色描边让叉号压住红布也清晰。
    for start, end in (((x0 + 24, y0 + 24), (x1 - 24, y1 - 24)), ((x1 - 24, y0 + 24), (x0 + 24, y1 - 24))):
        line([start, end], (255, 255, 255), 10)
        line([start, end], WRONG_X, 5.5)


def bottom_boxes():
    # 规格与佩戴
    rounded(60, 760, 900, 1220, 18, PANEL, PANEL_LINE, 2)
    text(84, 774, "官方规格与佩戴要点", 25, True, INK)
    specs = [
        "小号：底边 100 cm，腰边 60 cm（小学低、中年级常用）",
        "大号：底边 120 cm，腰边 72 cm（小学高年级、初中常用）",
        "小乐约 10～11 岁：参考大号；按身材与服装可适当折叠。",
        "披在肩上，钝角对准脊椎骨；右角压在左角下面，两角交叉。",
        "右角经左右两角交叉的空隙中拉出，抽紧，并整理到胸口上方居中。",
        "红领巾环绕颈周，钝角贴合后背；一般置于衣领之下，但不被衣领遮挡。",
    ]
    for index, entry in enumerate(specs):
        text(84, 826 + index * 36, entry, 20, False, INK)
    text(84, 1052, "要点：前结、后三角；背面是宽而浅的三角面。", 22, False, RED)
    text(84, 1092, "不是领带、蝴蝶结或细长围巾。", 22, False, RED)
    text(84, 1138, "在校期间一般佩戴；体育、炎热不便等场合可取下；", 17, False, MUTED)
    text(84, 1164, "睡觉、洗漱、居家娱乐等场景不必佩戴。", 17, False, MUTED)

    # 错例与审阅点
    rounded(930, 760, 1740, 1220, 18, PANEL, PANEL_LINE, 2)
    text(954, 774, "不要画成", 25, True, INK)
    card_w, gap = 238, 24
    labels = {"tie": "领带形", "bow": "蝴蝶结", "scarf": "长围巾"}
    for index, kind in enumerate(("tie", "bow", "scarf")):
        left = 954 + index * (card_w + gap)
        wrong_icon(kind, left, 818, left + card_w, 988)
        text(left + card_w / 2, 994, labels[kind], 19, False, WRONG_X, anchor="ma")
    text(954, 1034, "成图核对", 24, True, INK)
    checks = [
        "前视：小平结在胸口上方居中，两条尖角自然下垂。",
        "后视：宽而浅的红色三角面，钝角贴在脊柱，不被衣领遮住。",
        "材质：红布有厚度、叠压和褶皱，不画成贴纸或塑料。",
        "校园：不出现真实学校名、校徽或品牌；不系成领带或蝴蝶结。",
    ]
    for index, entry in enumerate(checks):
        text(954, 1074 + index * 32, "• " + entry, 17, False, INK)


def header_footer():
    text(60, 30, "小乐少先队校服 · 红领巾佩戴形态参考", 44, True, INK)
    text(60, 92, "前视是平结与两条尖角，后视是宽而浅的三角面与脊柱钝角；不是领带、蝴蝶结或围巾。", 21, False, MUTED)
    rounded(1460, 44, 1740, 92, 16, (239, 228, 210), PANEL_LINE, 1.5)
    text(1600, 56, "技术示意 · 非角色成稿", 20, False, INK, anchor="ma")
    line([(60, 1238), (1740, 1238)], PANEL_LINE, 1.5)
    text(
        60,
        1250,
        "依据：共青团中央办公厅、全国少工委办公室《中国少年先锋队红领巾佩戴规定》（2024-11-01 发布，2025-01-01 施行）。",
        16,
        False,
        MUTED,
    )
    text(
        60,
        1278,
        "本图只作小乐少先队校园服装设计参考；自绘示意，未复制官方图片，不使用真实学校校徽或校服品牌。",
        16,
        False,
        MUTED,
    )


def main():
    font(16)
    font(16, medium=True)
    header_footer()
    front_view(60, 160)
    side_view(630, 160)
    back_view(1200, 160)
    bottom_boxes()
    image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS).save(OUTPUT, optimize=True)
    print(f"saved {OUTPUT}")


if __name__ == "__main__":
    main()
