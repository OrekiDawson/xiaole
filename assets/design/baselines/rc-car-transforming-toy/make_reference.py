"""遥控车与变形玩具的结构/比例示意（非定稿美术）。Pillow。"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
C = {"paper": "#F7EFDF", "ink": "#263A40", "sub": "#6F6152", "blue": "#3D7FB5", "white": "#F3EFE7",
     "teal": "#4E9A95", "dark": "#2C5F80", "wheel": "#26323A", "wheel2": "#44525A", "shadow": "#E0D8CB",
     "orange": "#D89A4A", "gold": "#D7A94B", "red": "#C8705A", "robot": "#4E8E9A"}

def font(n):
    try:
        return ImageFont.truetype(FONT, n, index=2)
    except OSError:
        return ImageFont.load_default()

W, H = 1280, 780
img = Image.new("RGB", (W, H), C["paper"]); d = ImageDraw.Draw(img)
d.text((30, 18), "小鲸童 · 遥控车与变形玩具 结构/比例示意（非定稿美术）", fill=C["ink"], font=font(30))
d.text((30, 60), "左：原创遥控车 rc-car（车约 32×18×16、轮 Ø9、遥控器 14×9×4）；右：原创变形玩具 transforming-toy（同一批部件在车/火车/鲸鱼机器人间转换）。", fill=C["sub"], font=font(16))

# 左：遥控车，比例 7 px/cm，原点 (270, 600)
s = 7; ox = 270; gy = 600
def P(x, y): return (ox + x * s, gy - y * s)
def rr(x0, x1, y0, y1, r=2, **kw):
    d.rounded_rectangle([P(x0, y1)[0], P(x0, y1)[1], P(x1, y0)[0], P(x1, y0)[1]], radius=r, **kw)
def E(x, y, rx, ry, **kw): d.ellipse([P(x-rx, y+ry)[0], P(x-rx, y+ry)[1], P(x+rx, y-ry)[0], P(x+rx, y-ry)[1]], **kw)
def L(pts, **kw): d.line([P(x, y) for x, y in pts], **kw)
# 地面
L([(-28, 0), (34, 0)], fill="#CBBFAE", width=2)
E(0, 0.6, 22, 3, fill=C["shadow"])
# 车轮
for x in (-11, 11):
    E(x, 4.5, 4.5, 4.5, fill=C["wheel"], outline=C["wheel2"], width=2)
    E(x, 4.5, 2.2, 2.2, fill=C["white"]); E(x, 4.5, 1.0, 1.0, fill=C["wheel2"])
# 车身
rr(-16, 16, 4, 12, r=3, fill=C["blue"], outline=C["dark"], width=2)
rr(-16, 16, 8, 10, r=1, fill=C["white"])
rr(-8, 6, 12, 16, r=2, fill=C["teal"], outline=C["dark"], width=2)
L([(8, 16), (10, 22)], fill=C["dark"], width=2); E(10, 22, 1.2, 1.2, fill=C["red"])
# 鲸鱼图案
E(1, 9, 4, 2, fill=C["white"]); L([(5, 9), (8, 11)], fill=C["white"], width=3); L([(5, 9), (8, 7)], fill=C["white"], width=3)
# 尺寸标注
def dim(x0, y0, x1, y1, label, pos):
    d.line([P(x0, y0), P(x1, y1)], fill=C["sub"], width=1); d.text(pos, label, fill=C["ink"], font=font(15))
dim(-16, -8, 16, -8, "车长 32", (200, 665))
dim(-21, 0, -21, 16, "车高 16", (56, 500))
dim(-18, 0, -18, 4.5, "轮 Ø9", (80, 585))
# 遥控器（俯视）
rrx = 440; rry = 430
d.rounded_rectangle([rrx, rry, rrx + 112, rry + 72], radius=18, fill=C["white"], outline=C["blue"], width=3)
d.ellipse([rrx + 16, rry + 18, rrx + 40, rry + 42], fill=C["blue"], outline=C["dark"], width=2)
d.ellipse([rrx + 72, rry + 18, rrx + 96, rry + 42], fill=C["blue"], outline=C["dark"], width=2)
d.ellipse([rrx + 48, rry + 46, rrx + 64, rry + 62], fill=C["gold"])
d.text((rrx - 15, rry + 82), "遥控器 14×9×4（双手握持）", fill=C["ink"], font=font(15))
d.text((72, 300), "孩子可坐地垫、蹲地或站立操控", fill=C["ink"], font=font(16))
d.text((72, 326), "双手握遥控器，拇指操作摇杆/按钮", fill=C["ink"], font=font(16))
d.text((72, 352), "视线跟随小车，头和上身前倾/转动", fill=C["ink"], font=font(16))
d.text((72, 378), "车轮转角 = 位移 / 半径；前轮转向与弧线一致", fill=C["ink"], font=font(16))
d.text((72, 404), "动作：启动→前进→转弯→绕积木→停稳（约 5～7 s）", fill=C["ink"], font=font(16))
# 面板 B 标签
d.text((650, 100), "变形玩具：同一批部件，三种形态", fill=C["ink"], font=font(19))
d.text((650, 128), "中心躯干 + 4 轮组 + 头/顶板 + 前胸/车头板 + 尾鳍 + 侧板/手臂 + 卡扣", fill=C["sub"], font=font(14))

def icon_center(cx, cy): return (cx, cy)
def icon_car(cx, cy):
    d.rounded_rectangle([cx-70, cy-62, cx+70, cy+4], radius=12, fill=C["blue"], outline=C["dark"], width=2)
    d.rounded_rectangle([cx-45, cy-88, cx+20, cy-60], radius=8, fill=C["teal"], outline=C["dark"], width=2)
    for x in (-48, 48):
        d.ellipse([cx+x-20, cy-12, cx+x+20, cy+28], fill=C["wheel"], outline=C["wheel2"], width=2)
        d.ellipse([cx+x-8, cy, cx+x+8, cy+16], fill=C["white"])
    d.ellipse([cx+35, cy-40, cx+55, cy-26], fill=C["white"])
def icon_train(cx, cy):
    d.rounded_rectangle([cx-75, cy-58, cx+50, cy+6], radius=10, fill=C["blue"], outline=C["dark"], width=2)
    d.rectangle([cx+50, cy-30, cx+72, cy-8], fill=C["blue"])
    d.rounded_rectangle([cx-25, cy-96, cx-5, cy-58], radius=4, fill=C["teal"], outline=C["dark"], width=2)
    d.rectangle([cx-15, cy-112, cx-13, cy-96], fill=C["dark"])
    for x in (-42, 24):
        d.ellipse([cx+x-22, cy-10, cx+x+22, cy+24], fill=C["wheel"], outline=C["wheel2"], width=2)
        d.ellipse([cx+x-8, cy+4, cx+x+8, cy+16], fill=C["white"])
    d.polygon([(cx+70, cy-4), (cx+94, cy+14), (cx+70, cy+20)], fill=C["gold"])
def icon_robot(cx, cy):
    # 鲸鱼机器人：直立躯干 + 轮组折叠成脚/肩 + 尾鳍 + 头
    d.rounded_rectangle([cx-42, cy-120, cx+42, cy+8], radius=16, fill=C["robot"], outline=C["dark"], width=2)
    d.rounded_rectangle([cx-26, cy-168, cx+26, cy-118], radius=12, fill=C["teal"], outline=C["dark"], width=2)
    for ex in (-11, 11):
        d.ellipse([cx+ex-5, cy-150, cx+ex+5, cy-140], fill=C["ink"])
    d.arc([cx-19, cy-146, cx+19, cy-120], 20, 160, fill=C["ink"], width=2)
    # 尾鳍
    d.polygon([(cx-40, cy-70), (cx-80, cy-100), (cx-68, cy-58), (cx-80, cy-30)], fill=C["blue"], outline=C["dark"])
    # 手臂/轮组
    for side in (-1, 1):
        d.ellipse([cx+side*66-20, cy-92, cx+side*66+20, cy-52], fill=C["wheel"], outline=C["white"], width=3)
        d.line([cx+side*44, cy-60, cx+side*58, cy-64], fill=C["dark"], width=8)
    # 脚/轮组
    for side in (-1, 1):
        d.ellipse([cx+side*28-22, cy+2, cx+side*28+22, cy+40], fill=C["wheel"], outline=C["white"], width=3)
    d.rectangle([cx-18, cy-78, cx+18, cy-40], fill=C["white"], outline=C["blue"], width=2)
    d.ellipse([cx-4, cy-67, cx+4, cy-59], fill=C["orange"])

icon_car(770, 540); icon_train(980, 540); icon_robot(1180, 570)
for cx, name in ((770, "小汽车"), (980, "小火车"), (1180, "鲸鱼机器人")):
    d.text((cx - 38, 660), name, fill=C["ink"], font=font(17))
# 箭头与步骤
for x in (850, 1040, 1080):
    d.line([(x, 430), (x + 30, 430)], fill=C["sub"], width=2)
    d.polygon([(x + 30, 430), (x + 22, 425), (x + 22, 435)], fill=C["sub"])
d.text((846, 395), "翻头板/烟囱", fill=C["sub"], font=font(13))
d.text((1010, 395), "展开轮组/尾鳍", fill=C["sub"], font=font(13))
d.text((655, 700), "顺序示意：小汽车 → 小火车 → 鲸鱼机器人（可逆）；中间态以转轴/折叠/卡扣连接。", fill=C["ink"], font=font(15))
d.text((655, 726), "不得部件凭空出现/消失或用整体渐变；车长约 20、机器人高约 20～22。", fill=C["ink"], font=font(15))
d.text((655, 752), "孩子坐木桌前或地垫上，双手操作；结构细节见 docs/RC-CAR-TRANSFORMING-TOY.md。", fill=C["ink"], font=font(15))
img.save(ROOT / "rc-car-transforming-toy-reference.png")

params = {
    "rc-car": {"body_length_cm": 32, "body_width_cm": 18, "body_height_cm": 16, "wheel_diameter_cm": 9,
               "wheelbase_cm": 22, "controller_cm": [14, 9, 4], "story_s": [5, 7],
               "motion": "启动→前进→转弯→绕积木障碍→停稳", "wheel_rule": "车轮转角=累计位移/半径；前轮转角与转向弧线一致",
               "child_posture": "可坐地垫、蹲地或站立；双手握遥控器、拇指操作、视线随车"},
    "transforming-toy": {"modes": ["小汽车", "小火车", "鲸鱼机器人"], "car_size_cm": [20, 10, 12], "robot_height_cm": [20, 22],
                          "wheel_diameter_cm": 4.5, "parts": "中心躯干、头/顶板、前/后板、4 轮组、尾鳍、侧板/手臂、卡扣",
                          "sequence": ["翻头板/烟囱", "转车头/车尾", "展开轮组与侧板", "翻起尾鳍", "卡扣拼合", "完成并逆放"],
                          "constraints": "同一批部件守恒；转轴/折叠/卡扣可解释；不用整体渐变或部件凭空出现/消失"},
}
(ROOT / "params.json").write_text(json.dumps(params, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
