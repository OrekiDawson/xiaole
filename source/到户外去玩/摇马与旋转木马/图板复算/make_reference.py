"""摇马与旋转木马的结构/比例示意（非定稿美术）。Pillow。"""
import json
import sys
from math import cos, pi, sin
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[3] / "tools"))
from technical_fonts import misans as font
C = {"paper": "#F7EFDF", "ink": "#263A40", "sub": "#6F6152", "wood": "#C99766", "wood_d": "#8A5F3C",
     "saddle": "#3F7FA6", "teal": "#4E9A95", "gold": "#D7A94B", "horse": "#F1E3CD", "horse2": "#BFD9D7",
     "blue": "#3D7FB5", "red": "#C8705A", "shadow": "#E0D8CB", "canopy": "#E8D6B8"}

W, H = 1280, 810
img = Image.new("RGB", (W, H), C["paper"]); d = ImageDraw.Draw(img)

# 左：摇马，比例 2.2 px/cm，地面 y=640，原点 x=330
s = 2.2; gx = 330; gy = 640
def P(x, y): return (gx + x * s, gy - y * s)
def E(x, y, rx, ry, **kw): d.ellipse([P(x-rx, y+ry)[0], P(x-rx, y+ry)[1], P(x+rx, y-ry)[0], P(x+rx, y-ry)[1]], **kw)
def L(pts, **kw): d.line([P(x, y) for x, y in pts], **kw)
# 摇板
R = 120
L([(x, x*x/(2*R)) for x in range(-65, 66, 3)], fill=C["wood_d"], width=9, joint="curve")
L([(x, x*x/(2*R)) for x in range(-65, 66, 3)], fill=C["wood"], width=5, joint="curve")
# 地面与接触
L([(-82, 0), (82, 0)], fill="#CBBFAE", width=2)
for x in (-40, 0, 40):
    E(x, 0.5, 4, 1.6, fill=C["shadow"])
# 马腿、身体、头颈、尾
L([(-24, 48), (-30, 12)], fill=C["wood_d"], width=14); L([(24, 48), (30, 12)], fill=C["wood_d"], width=14)
E(0, 48, 40, 17, fill=C["wood"], outline=C["wood_d"], width=2)
poly = [P(32, 58), P(48, 88), P(38, 98), P(58, 104), P(54, 92), P(45, 84), P(38, 60)]
d.polygon(poly, fill=C["wood"], outline=C["wood_d"])
E(53, 92, 7, 4, fill=C["wood"], outline=C["wood_d"]); L([(49, 103), (52, 112)], fill=C["wood_d"], width=4)
L([(-40, 54), (-58, 72), (-55, 80)], fill=C["wood_d"], width=8)
for x in (-22, 22):
    L([(x, 52), (x, 12)], fill=C["wood"], width=8)
# 马鞍、扶手、脚踏
E(0, 64, 18, 6, fill=C["saddle"]); L([(28, 84), (34, 88)], fill=C["gold"], width=5)
L([(14, 26), (14, 35)], fill=C["gold"], width=3); E(14, 24, 7, 4, fill=C["gold"])
L([(-14, 26), (-14, 35)], fill=C["gold"], width=3); E(-14, 24, 7, 4, fill=C["gold"])
# 摇动箭头
d.arc([P(-55, 100)[0], P(-55, 100)[1], P(55, 20)[0], P(55, 20)[1]], 200, 240, fill=C["sub"], width=2)
# 右：旋转木马，比例 1.25 px/cm，中心 x=900，地面 y=650
s2 = 1.25; cx = 920; gy2 = 650
def Q(x, y): return (cx + x * s2, gy2 - y * s2)
def E2(x, y, rx, ry, **kw): d.ellipse([Q(x-rx, y+ry)[0], Q(x-rx, y+ry)[1], Q(x+rx, y-ry)[0], Q(x+rx, y-ry)[1]], **kw)
def L2(pts, **kw): d.line([Q(x, y) for x, y in pts], **kw)
# 底座、平台、轴、顶棚
E2(0, 4, 175, 10, fill=C["shadow"])
E2(0, 40, 165, 14, fill=C["wood"], outline=C["wood_d"], width=2)
E2(0, 36, 150, 10, fill=C["wood_d"])
L2([(0, 40), (0, 280)], fill=C["sub"], width=3)
E2(0, 280, 165, 16, fill=C["canopy"], outline=C["wood_d"], width=2)
E2(0, 262, 165, 15, outline=C["gold"], width=3)
# 顶棚条纹
for k in range(-3, 4):
    x = k * 45
    L2([(x, 280), (x * 0.7, 262)], fill=C["gold"], width=2)
# 6 根立杆（近似），前后层颜色区分
for i, x in enumerate((-110, -55, 0, 55, 110)):
    L2([(x, 40), (x, 280)], fill=C["gold"], width=3)
# 木马：前中两匹，上/下极位
for x, y, col in ((-110, 125, C["horse"]), (0, 125, C["horse"]), (110, 125, C["horse"]),
                  (-55, 110, C["horse2"]), (55, 110, C["horse2"])):
    E2(x, y, 20, 6, fill=col, outline=C["wood_d"])
    L2([(x + 15, y + 5), (x + 24, y + 18)], fill=C["wood_d"], width=4)
    L2([(x + 24, y + 18), (x + 32, y + 14)], fill=C["wood_d"], width=4)
    L2([(x - 15, y + 4), (x - 24, y + 12)], fill=C["wood_d"], width=3)
    d.ellipse([Q(x - 5, y + 3)[0], Q(x - 5, y + 3)[1], Q(x + 5, y - 5)[0], Q(x + 5, y - 5)[1]], fill=C["saddle"])
# 上下箭头、旋转箭头
d.line([Q(-150, 120), Q(-150, 150)], fill=C["red"], width=2)
d.arc([Q(-120, 60)[0], Q(-120, 60)[1], Q(120, -20)[0], Q(120, -20)[1]], 0, 60, fill=C["blue"], width=3)
# 尺寸与说明

board = Image.new("RGB", (840, 1580), C["paper"])
pen = ImageDraw.Draw(board)
pen.text((42, 42), '摇马与旋转木马', fill=C["ink"], font=font(57, title=True), anchor="lt")
pen.line((42, 135, 798, 135), fill="#d9c8ad", width=2)
y = 176
for crop, heading, captions in [
    ((150, 405, 506, 660), '摇马', ['座高 58 cm，扶手高 88 cm。', '马体长约 120 cm，摇板弧长约 130 cm。', '身体重心前后移动，摇板贴地滚动。']),
    ((693, 265, 1154, 684), '旋转木马', ['平台直径约 330 cm，台面高约 40 cm。', '转盘绕中心轴转动，马随立杆上下。', '一圈约 12～20 秒，上下约 ±12 cm。']),
]:
    pen.text((42, y), heading, fill=C["ink"], font=font(43, title=True), anchor="lt")
    art = img.crop(crop)
    art = art.resize((round(art.width * 1.18), round(art.height * 1.18)), Image.Resampling.LANCZOS)
    board.paste(art, ((board.width - art.width) // 2, y + 62))
    y += 62 + art.height + 24
    for label in captions:
        body = font(35)
        if pen.textlength(label, font=body) > 756:
            raise ValueError(f"图板文字超出排版宽度：{label}")
        pen.text((42, y), label, fill=C["ink"], font=body, anchor="lt")
        y += 54
    y += 34
board.crop((0, 0, 840, y + 12)).save(ROOT.parent / '摇马与旋转木马结构.png')

params = {
    "rocking-horse": {"saddle_height_cm": 58, "handle_height_cm": 88, "overall_height_cm": 105,
                      "body_length_cm": 120, "width_cm": 36, "rocker_arc_length_cm": 130,
                      "rocker_radius_cm": 120, "rock_angle_deg": [-8, 12], "cycle_s": [1.8, 2.2],
                      "drive": "孩子重心前后转移", "floor_contact": "摇板弧段与地面连续滚动"},
    "carousel": {"platform_diameter_cm": 330, "platform_height_cm": 40, "total_height_cm": 280,
                 "pole_height_cm": 180, "seat_above_platform_cm": 85, "horses": 6,
                 "rise_cm": 12, "rotation_rpm": [3, 5], "revolution_s": [12, 20],
                 "bob_per_revolution": 1, "drive": "电机经中心轴带动平台；顶棚曲柄/凸轮驱动木马和立杆上下"},
    "distinction": "摇马无电机/投币/旋转；旋转木马平台绕中心轴旋转且木马上下；投币摇摇车为固定底座、单车身俯仰、曲柄连杆，不旋转平台。",
}
(ROOT / "params.json").write_text(json.dumps(params, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
