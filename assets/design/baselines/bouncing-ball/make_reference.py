"""小鲸童拍皮球：球、手/地接触与弹性相位示意（非定稿美术）。Pillow。"""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
C = {"paper": "#F7EFDF", "ink": "#263A40", "sub": "#6F6152", "blue": "#3D7FB5", "white": "#F3EFE7",
     "teal": "#4E9A95", "dark": "#2C5F80", "skin": "#E8AE8F", "hair": "#26323A", "shorts": "#20365A",
     "sock": "#F4F1E9", "band": "#2F5F96", "shoe": "#2F5F96", "skin2": "#F4F1E9", "shadow": "#E0D8CB",
     "yellow": "#E8C15A", "orange": "#E39A55", "red": "#C8705A"}

def font(n):
    try: return ImageFont.truetype(FONT, n, index=2)
    except OSError: return ImageFont.load_default()

W, H = 1360, 1200
img = Image.new("RGB", (W, H), C["paper"]); d = ImageDraw.Draw(img)
d.text((30, 18), "小鲸童拍皮球 · 弹性与接触相位示意（非定稿美术）", fill=C["ink"], font=font(30))
d.text((30, 60), "球 Ø20 cm（18～22）、软橡胶 e≈0.88；手触球中心约 62 cm（55～75）；球心贴地约 10；触地压缩 1.2～1.8 cm；单次约 0.9 s；3.6 s 四拍循环；猫可旁观但不被球砸。", fill=C["sub"], font=font(15))

CELL_W, CELL_H = 660, 360
OX0, OY0 = 20, 100

def wrap(text, n=40):
    return [text[i:i+n] for i in range(0, len(text), n)]

def draw_cell(col, row, title, note, ball, squash, hand_mode, child_mode):
    ox = OX0 + col * CELL_W; oy = OY0 + row * CELL_H
    s = 1.5; ground = oy + 280; cx = ox + CELL_W / 2
    def P(x, y): return (cx + x * s, ground - y * s)
    def E(x, y, rx, ry, **kw): d.ellipse([P(x-rx, y+ry)[0], P(x-rx, y+ry)[1], P(x+rx, y-ry)[0], P(x+rx, y-ry)[1]], **kw)
    def L(pts, **kw): d.line([P(x, y) for x, y in pts], **kw)
    d.rectangle([ox, oy, ox + CELL_W - 8, oy + 28], fill="#EDE4D5")
    d.text((ox + 8, oy + 3), title, fill=C["ink"], font=font(17))
    # 地面与球影
    L([(ox - 220, 0), (ox + 220, 0)], fill="#CBBFAE", width=2)
    by = ball[1]
    shadow_scale = max(0.25, 1 - (by - 10) / 160)
    E(ball[0], 0.9, 13 * shadow_scale, 3.2 * shadow_scale, fill=C["shadow"])
    # 儿童（正面；膝微屈、身体前倾以动作说明为主）
    hip_y = 68 if child_mode != "start" else 72
    if child_mode == "miss":
        hip_y = 62
    # 腿
    for side in (-1, 1):
        hx = side * 7; fx = side * 9
        knee_x = side * (11 if hip_y < 72 else 8)
        L([(hx, hip_y - 3), (knee_x, hip_y * 0.5)], fill=C["shorts"], width=10)
        L([(knee_x, hip_y * 0.5), (fx, 6)], fill=C["skin"], width=7)
        L([(fx, 6), (fx, 9)], fill=C["sock"], width=7)
        for zz in (10, 12):
            L([(fx - 2.8, zz), (fx + 2.8, zz)], fill=C["band"], width=3)
        E(fx, 3.5, 6.5, 3.5, fill=C["shoe"])
        E(fx, 2.6, 6.5, 2.2, fill=C["white"])
    # 短裤/躯干
    d.rounded_rectangle([P(-15, hip_y + 5)[0], P(-15, hip_y + 5)[1], P(15, hip_y - 9)[0], P(15, hip_y - 9)[1]], radius=8, fill=C["shorts"])
    top = hip_y + 36
    d.rounded_rectangle([P(-16, top)[0], P(-16, top)[1], P(16, hip_y + 2)[0], P(16, hip_y + 2)[1]], radius=10, fill=C["blue"])
    d.rounded_rectangle([P(-16, top)[0], P(-16, top)[1], P(-2, top - 14)[0], P(-2, top - 14)[1]], radius=8, fill=C["white"])
    d.rounded_rectangle([P(2, top)[0], P(2, top)[1], P(16, top - 14)[0], P(16, top - 14)[1]], radius=8, fill=C["white"])
    L([(0, hip_y + 2), (0, top)], fill=C["white"], width=2)
    E(9, hip_y + 26, 3.5, 2.5, fill=C["white"]); L([(12, hip_y + 27), (14, hip_y + 29)], fill=C["white"], width=2)
    # 头
    head_y = top + 25
    E(0, head_y, 14, 14, fill=C["skin"])
    hx, hy = P(0, head_y); r = 14 * s
    d.pieslice([hx-r, hy-r, hx+r, hy+r], 180, 360, fill=C["hair"])
    L([(0, head_y + 13), (-2, head_y + 20), (2, head_y + 24)], fill=C["hair"], width=4)
    # 眼睛看球
    dx = max(-2.4, min(2.4, (ball[0] - 0) * 0.10)); dy = max(-2.4, min(1.5, (by - 62) * 0.04))
    for ex in (-5, 5):
        px, py = P(ex + dx, head_y + 1 + dy)
        d.ellipse([px-1.8, py-2.2, px+1.8, py+2.2], fill=C["ink"])
    for ex in (-9, 9): E(ex, head_y - 4, 2.6, 1.6, fill="#E9967F")
    if child_mode == "miss":
        d.arc([P(-4, head_y - 5)[0], P(-4, head_y - 5)[1], P(5, head_y - 11)[0], P(5, head_y - 11)[1]], 190, 350, fill=C["ink"], width=2)
    elif child_mode == "start":
        L([(-5, head_y - 6), (-2, head_y - 8.5), (2, head_y - 8.5), (5, head_y - 6)], fill=C["ink"], width=2)
    else:
        d.arc([P(-5, head_y - 4)[0], P(-5, head_y - 4)[1], P(5, head_y - 10)[0], P(5, head_y - 10)[1]], 20, 160, fill=C["ink"], width=2)
    # 手臂：按模式
    ball_r = 10.0; ball_x, ball_y = ball; sq = squash
    s_rx, s_ry = ball_r * sq[0], ball_r * sq[1]
    if hand_mode == "hold":
        targets = [(-s_rx - 2, ball_y), (s_rx + 2, ball_y)]
    elif hand_mode == "right":
        targets = [(-17, 86), (0, ball_y + s_ry + 1.0)]
    elif hand_mode == "left":
        targets = [(0, ball_y + s_ry + 1.0), (17, 86)]
    elif hand_mode == "floor":
        targets = [(-17, 92), (0, 72)]
    else:  # reach
        targets = [(-17, 70), (ball_x - 4, ball_y + 12)]
    for side, target in zip((-1, 1), targets):
        sh = (side * 15, top - 7)
        # 简化手臂两段：肘部自然弯曲
        ex = (sh[0] + target[0]) * 0.5 + side * 2
        ey = (sh[1] + target[1]) * 0.5 - 6
        L([sh, (ex, ey)], fill=C["blue"], width=8)
        L([(ex, ey), target], fill=C["blue"], width=7)
        d.ellipse([P(target[0] - 4, target[1] + 4)[0], P(target[0] - 4, target[1] + 4)[1], P(target[0] + 4, target[1] - 4)[0], P(target[0] + 4, target[1] - 4)[1]], fill=C["skin"], outline=C["ink"])
    # 皮球
    bx, by_ = P(ball_x, ball_y)
    # 球体：蓝白黄橙拼色 + 鲸鱼
    d.ellipse([bx-s_rx*s, by_-s_ry*s, bx+s_rx*s, by_+s_ry*s], fill=C["white"], outline=C["dark"], width=2)
    d.pieslice([bx-s_rx*s, by_-s_ry*s, bx+s_rx*s, by_+s_ry*s], 195, 250, fill=C["blue"])
    d.pieslice([bx-s_rx*s, by_-s_ry*s, bx+s_rx*s, by_+s_ry*s], 250, 300, fill=C["yellow"])
    d.pieslice([bx-s_rx*s, by_-s_ry*s, bx+s_rx*s, by_+s_ry*s], 300, 345, fill=C["orange"])
    d.arc([bx-s_rx*s*0.78, by_-s_ry*s*0.78, bx+s_rx*s*0.78, by_+s_ry*s*0.78], 200, 340, fill=C["teal"], width=2)
    # 小鲸鱼简笔
    wx, wy = P(ball_x - 1, ball_y - 2)
    d.ellipse([wx-3.8*s, wy-2.4*s, wx+3.2*s, wy+2.4*s], fill=C["white"], outline=C["teal"])
    d.ellipse([wx-2.2*s, wy-1.2*s, wx-1.2*s, wy-0.2*s], fill=C["blue"])
    # 接触标记
    if hand_mode in ("right", "left"):
        hx2, hy2 = P(ball_x, ball_y + s_ry)
        d.ellipse([hx2-3, hy2-3, hx2+3, hy2+3], fill=C["red"])
    if hand_mode == "floor":
        fx2, fy2 = P(ball_x, 0)
        d.ellipse([fx2-3, fy2-3, fx2+3, fy2+3], fill=C["red"])
    for j, line in enumerate(wrap(note, 42)[:2]):
        d.text((ox + 8, oy + 296 + j * 21), line, fill=C["sub"], font=font(14))

phases = [
    ("1 抱球准备", "双手在球两侧抱球；双脚分开约 30～35 cm；膝盖微屈、上体略前倾；眼睛看球。", (0, 82), (1, 1), "hold", "start"),
    ("2 单手拍球（球离手）", "单手在球顶下压，球带向下初速离手；另一手抬起准备；手离球后自由下落。", (0, 62), (1, 1), "right", "play"),
    ("3 触地压缩", "球底贴地、球心约 r；竖直压扁 1.2～1.8 cm；手已抬离；地面形成接触影。", (0, 8.8), (1.16, 0.86), "floor", "play"),
    ("4 回弹至掌（另一手）", "球回弹到约 62 cm 球心；另一手在球顶接应下压；手腕/肘/膝缓冲；视线跟随。", (0, 62), (0.98, 0.98), "left", "play"),
    ("5 交替拍球 + 缓慢前移", "左右手交替；小步向前约 20～30 cm；重心随球移动；数数用嘴型/数字气泡。", (4, 60), (1, 1), "right", "play"),
    ("6 没接住 → 追球 → 捡起", "回弹偏低/偏侧；球滚动转角=距离/半径；孩子小步追上、弯腰双手捧起；球不撞猫。", (36, 10), (1, 1), "reach", "miss"),
]
for i, (title, note, ball, squash, hand, mode) in enumerate(phases):
    draw_cell(i % 2, i // 2, title, note, ball, squash, hand, mode)
img.save(ROOT / "bouncing-ball-phases.png")

params = {
    "ball": {"diameter_cm": 20, "diameter_range_cm": [18, 22], "radius_cm": 10, "material": "软橡胶弹力皮球",
             "colors": ["蓝", "黄", "橙", "白"], "motif": "原创小鲸鱼/水泡", "not": "专业篮球"},
    "physics": {"restitution": 0.88, "restitution_range": [0.85, 0.9], "hand_contact_center_cm": 62,
                "hand_contact_range_cm": [55, 75], "floor_center_cm": 10, "push_speed_m_s": 1.7,
                "push_speed_range_m_s": [1.5, 2.0], "floor_compression_cm": [1.2, 1.8], "hand_compression_cm": [0.4, 0.8],
                "floor_contact_s": [0.04, 0.07], "hand_contact_s": [0.05, 0.08], "bounce_cycle_s": [0.75, 1.0],
                "trajectory": "手离球后自由落体+落地压缩+回弹；回弹最高点为下一次手触球位置；空中不得凭空转向",
                "roll_rule": "滚动转角=滚动距离/半径；滚动减速自然"},
    "loop": {"seconds": 3.6, "bounces": 4, "hands": ["右", "左", "右", "左"], "ball_center_cm": 62, "walking": False},
    "full_timeline": {"seconds": [10, 12], "phases": [
        {"t": [0.0, 1.0], "name": "双手抱球准备"}, {"t": [1.0, 4.6], "name": "连续单手拍球并换手、数数"},
        {"t": [4.6, 7.0], "name": "左右手交替 + 缓慢前移"}, {"t": [7.0, 7.5], "name": "回弹偏低/偏侧，没接住"},
        {"t": [7.5, 9.0], "name": "小步追滚动球并弯腰捡起"}, {"t": [9.0, 10.0], "name": "抱球站稳、笑、重新开始"}]},
    "child": {"height_cm": 140, "stance_cm": [30, 35], "knees": "微屈随节奏", "gaze": "头/眼跟随球，落地和顶点滞后 1～2 帧",
              "count": "无声嘴型/数字气泡；不虚构声音；仅宿主支持且原创/授权时可播放"},
    "cats": {"allowed": "旁观、追缓慢滚动球、轻拨", "forbidden": "球直接撞击猫；强迫猫配合；猫直立/穿衣/说话",
             "names": ["布丁/Pudding (pudding)", "曲奇/Cookie (cookie)"], "no_cat_variant": True},
    "naming": {"ball_activity": "bouncing-ball", "cat_assets": ["pudding", "cookie"]},
    "delivery": {"separate_ball": True, "character_layers": True, "key_poses": True, "source_animation": True,
                 "live2d": "竖屏原地拍球循环；完整位移另存", "pixel": "6～8 帧简化循环，球 2～3 px 压缩"},
}
(ROOT / "params.json").write_text(json.dumps(params, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("wrote bouncing-ball reference")
