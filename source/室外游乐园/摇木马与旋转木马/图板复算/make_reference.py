"""摇木马与旋转木马的结构/比例示意（非定稿美术）。Pillow。"""
import json
from math import cos, pi, sin
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
C = {"paper": "#F7EFDF", "ink": "#263A40", "sub": "#6F6152", "wood": "#C99766", "wood_d": "#8A5F3C",
     "saddle": "#3F7FA6", "teal": "#4E9A95", "gold": "#D7A94B", "horse": "#F1E3CD", "horse2": "#BFD9D7",
     "blue": "#3D7FB5", "red": "#C8705A", "shadow": "#E0D8CB", "canopy": "#E8D6B8"}

def font(n):
    try:
        return ImageFont.truetype(FONT, n, index=2)
    except OSError:
        return ImageFont.load_default()

W, H = 1280, 810
img = Image.new("RGB", (W, H), C["paper"]); d = ImageDraw.Draw(img)
d.text((30, 18), "小鲸童 · 摇木马与旋转木马 结构/比例示意（非定稿美术）", fill=C["ink"], font=font(30))
d.text((30, 60), "左：传统摇木马 rocking-horse（人力重心摇摆）；右：旋转木马 carousel（平台旋转 + 立杆/木马上下）。二者都不是投币摇摇车。", fill=C["sub"], font=font(17))

# 左：摇木马，比例 2.2 px/cm，地面 y=640，原点 x=330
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
d.text((80, 300), "摆角 ±8°～±12°", fill=C["ink"], font=font(17)); d.text((80, 326), "周期约 1.8～2.2 s", fill=C["ink"], font=font(17))
d.text((80, 352), "摇板贴地滚动，接触点连续", fill=C["ink"], font=font(17))
# 尺寸标注
def dimv(x, y0, y1, label, tx, ty):
    d.line([P(x, y0), P(x, y1)], fill=C["sub"], width=1)
    d.text((tx, ty), label, fill=C["ink"], font=font(15))
dimv(-72, 0, 105, "总高 105", 56, 392); dimv(60, 0, 58, "座高 58", 410, 492)
dimv(78, 0, 88, "扶手 88", 470, 430)
d.line([P(-60, -12), P(60, -12)], fill=C["sub"], width=1); d.text((210, 665), "马体长约 120（摇板弧长约 130、半径约 120）", fill=C["ink"], font=font(15))
d.text((56, 90), "暖实木、彩色马鞍、圆润小马", fill=C["ink"], font=font(16))
d.text((56, 114), "孩子跨坐，握扶手、脚在脚踏", fill=C["ink"], font=font(16))
d.text((56, 138), "身体重心前后转移驱动摇摆", fill=C["ink"], font=font(16))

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
d.text((600, 560), "木马上下 ±12", fill=C["red"], font=font(15))
d.arc([Q(-120, 60)[0], Q(-120, 60)[1], Q(120, -20)[0], Q(120, -20)[1]], 0, 60, fill=C["blue"], width=3)
d.text((Q(80, 0)[0] - 60, Q(80, 0)[1] - 8), "平台绕中心轴旋转", fill=C["blue"], font=font(15))
# 尺寸与说明
d.text((700, 700), "平台 Ø330、台面高 40、立杆约 180、总高约 280；6 匹马", fill=C["ink"], font=font(15))
d.text((700, 726), "转速约 3～5 rpm（约 12～20 s 一圈）；木马上下 ±12、每圈一个周期", fill=C["ink"], font=font(15))
d.text((700, 752), "平台与顶棚绕中心轴旋转；顶棚曲柄/凸轮驱动木马和立杆上下", fill=C["ink"], font=font(15))
d.text((700, 100), "彩绘小马、金色立杆、圆形转盘、中心轴", fill=C["ink"], font=font(16))
d.text((700, 124), "奶油白/青绿/暖金，柔和常亮灯带，不高频闪烁", fill=C["ink"], font=font(16))
img.save(ROOT / "rocking-horse-carousel-reference.png")

params = {
    "rocking-horse": {"saddle_height_cm": 58, "handle_height_cm": 88, "overall_height_cm": 105,
                      "body_length_cm": 120, "width_cm": 36, "rocker_arc_length_cm": 130,
                      "rocker_radius_cm": 120, "rock_angle_deg": [-8, 12], "cycle_s": [1.8, 2.2],
                      "drive": "孩子重心前后转移", "floor_contact": "摇板弧段与地面连续滚动"},
    "carousel": {"platform_diameter_cm": 330, "platform_height_cm": 40, "total_height_cm": 280,
                 "pole_height_cm": 180, "seat_above_platform_cm": 85, "horses": 6,
                 "rise_cm": 12, "rotation_rpm": [3, 5], "revolution_s": [12, 20],
                 "bob_per_revolution": 1, "drive": "电机经中心轴带动平台；顶棚曲柄/凸轮驱动木马和立杆上下"},
    "distinction": "摇木马无电机/投币/旋转；旋转木马平台绕中心轴旋转且木马上下；投币摇摇车为固定底座、单车身俯仰、曲柄连杆，不旋转平台。",
}
(ROOT / "params.json").write_text(json.dumps(params, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
