"""遥控车与变形玩具的结构/比例示意（非定稿美术）。Pillow。"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[3] / "tools"))
from technical_fonts import misans as font
C = {"paper": "#F7EFDF", "ink": "#263A40", "sub": "#6F6152", "blue": "#3D7FB5", "white": "#F3EFE7",
     "teal": "#4E9A95", "dark": "#2C5F80", "wheel": "#26323A", "wheel2": "#44525A", "shadow": "#E0D8CB",
     "orange": "#D89A4A", "gold": "#D7A94B", "red": "#C8705A", "robot": "#4E8E9A"}

W, H = 1280, 780
img = Image.new("RGB", (W, H), C["paper"]); d = ImageDraw.Draw(img)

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
# 遥控器（俯视）
rrx = 440; rry = 430
d.rounded_rectangle([rrx, rry, rrx + 112, rry + 72], radius=18, fill=C["white"], outline=C["blue"], width=3)
d.ellipse([rrx + 16, rry + 18, rrx + 40, rry + 42], fill=C["blue"], outline=C["dark"], width=2)
d.ellipse([rrx + 72, rry + 18, rrx + 96, rry + 42], fill=C["blue"], outline=C["dark"], width=2)
d.ellipse([rrx + 48, rry + 46, rrx + 64, rry + 62], fill=C["gold"])
# 面板 B 标签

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
# 箭头与步骤
for x in (850, 1040, 1080):
    d.line([(x, 430), (x + 30, 430)], fill=C["sub"], width=2)
    d.polygon([(x + 30, 430), (x + 22, 425), (x + 22, 435)], fill=C["sub"])

board = Image.new("RGB", (840, 1580), C["paper"])
pen = ImageDraw.Draw(board)
pen.text((42, 42), '遥控车与变形玩具', fill=C["ink"], font=font(57, title=True), anchor="lt")
pen.line((42, 135, 798, 135), fill="#d9c8ad", width=2)
y = 176
for crop, heading, captions in [
    ((120, 421, 563, 641), '遥控车和遥控器', ['小车约 32 × 18 × 16 cm，轮径约 9 cm。', '遥控器约 14 × 9 × 4 cm。', '双手握住遥控器，眼睛跟着小车走。']),
    ((675, 365, 1276, 620), '一组部件的三种形态', ['小汽车、小火车和鲸鱼机器人。', '轮组、顶板和尾鳍通过转轴和卡扣转换。', '车长约 20 cm，机器人高约 20～22 cm。']),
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
board.crop((0, 0, 840, y + 12)).save(ROOT.parent / '遥控车与变形玩具结构.png')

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
