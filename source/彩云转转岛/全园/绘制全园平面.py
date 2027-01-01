from pathlib import Path
from argparse import ArgumentParser
from math import cos, sin, pi
from random import Random

from PIL import Image, ImageDraw, ImageFont

parser = ArgumentParser(description='绘制彩云转转岛全园平面 PNG')
parser.add_argument('--regular-font', type=Path, required=True, help='MiSans-Regular.ttf（400）')
parser.add_argument('--medium-font', '--bold-font', type=Path, required=True,
                    help='MiSans-Medium.ttf（500）')
parser.add_argument('--output', type=Path, default=Path(__file__).with_name('彩云转转岛全园平面.png'))
args = parser.parse_args()


def load_face(path, style):
    try:
        path = path.resolve(strict=True)
        face = ImageFont.truetype(str(path), 16)
    except OSError as error:
        parser.error(f'无法加载 MiSans {style} 字体 {path}（{error}）')
    if face.getname() != ('MiSans', style):
        parser.error(f'{path} 应为 MiSans {style}，实际为 {face.getname()}')
    print(f'MiSans {style}：{path}')
    return face


regular_face = load_face(args.regular_font, 'Regular')
medium_face = load_face(args.medium_font, 'Medium')

SCALE = 2
SIZE = (1440, 1010)
PAPER = '#fbf3e5'
INK = '#243a37'
MUTED = '#526860'
PATH = '#deded9'
PATH_EDGE = '#a9aeab'
PLAZA = '#fff2d7'
PLAZA_EDGE = '#c6ad83'
RAIL = '#5c626a'
WHITE = '#fff9ee'

image = Image.new('RGB', tuple(n * SCALE for n in SIZE), PAPER)
draw = ImageDraw.Draw(image)
fonts = {}

def points(items):
    return [(round(x * SCALE), round(y * SCALE)) for x, y in items]

def bounds(box):
    return tuple(round(n * SCALE) for n in box)

def text(x, y, label, size, color=INK, medium=False, anchor='la'):
    key = (size, medium)
    if key not in fonts:
        face = medium_face if medium else regular_face
        fonts[key] = face.font_variant(size=size * SCALE)
    draw.text((x * SCALE, y * SCALE), label, font=fonts[key], fill=color, anchor=anchor)

def box(b, fill, r=10, stroke=None, width=1):
    draw.rounded_rectangle(bounds(b), radius=r * SCALE, fill=fill, outline=stroke, width=width * SCALE)

def ellipse(b, fill, stroke=None, width=1):
    draw.ellipse(bounds(b), fill=fill, outline=stroke, width=width * SCALE)

def line(p, fill, width=2):
    draw.line(points(p), fill, width=width * SCALE, joint='curve')

def poly(p, fill):
    draw.polygon(points(p), fill=fill)

def route(p, half=7, fill=PATH, edge=PATH_EDGE):
    line(p, edge, half * 2 + 4)
    line(p, fill, half * 2)

def direction(x, y, dx, dy, color=PATH_EDGE):
    tip = (x + 5 * dx, y + 5 * dy)
    left = (x - 4 * dx + 3 * dy, y - 4 * dy - 3 * dx)
    right = (x - 4 * dx - 3 * dy, y - 4 * dy + 3 * dx)
    poly([tip, left, right], color)


def rotund(x, y, r, fill, outline):
    ellipse((x-r, y-r, x+r, y+r), fill, outline, 2)

def flower(x, y, petals, r=15):
    for j in range(6):
        a = j * pi / 3
        px, py = x + cos(a) * r * .65, y + sin(a) * r * .65
        rotund(px, py, r * .47, petals, '#fff3d9')
    rotund(x, y, r * .33, '#fbd471', '#c98b4f')

def tree(x, y, seed):
    rng = Random(seed)
    r = rng.randint(7, 13)
    rotund(x + 2, y + 3, r, '#92ab83', '#92ab83')
    rotund(x, y, r, rng.choice(['#74966e', '#83a477', '#94ab79', '#719782']), '#66876c')
    ellipse((x-r+3, y-r+4, x+1, y+1), '#b5c392')

def plot(x, y, label, color, kind, w=135, icon=37):
    box((x-w/2, y-58, x+w/2, y+23), WHITE, 12, color)
    if kind in ('round', 'plane', 'cups', 'ships', 'wheel'):
        rotund(x, y-25, icon*.52, '#fff1cf', color)
        rotund(x, y-25, 5, color, color)
        for i in range(6 if kind != 'ships' else 4):
            a = i * 2*pi / (6 if kind != 'ships' else 4)
            xe, ye = x + cos(a)*13, y-25+sin(a)*13
            line([(x,y-25),(xe,ye)],color,1)
            rotund(xe, ye, 3.5, color, color)
        if kind == 'round':
            ellipse((x-22,y-47,x+22,y-3),None,color,2)
    elif kind == 'coaster':
        line([(x-29,y-18),(x-13,y-37),(x+4,y-20),(x+13,y-40),(x+28,y-18)], color, 5)
        line([(x-23,y-24),(x-23,y-12),(x+23,y-12),(x+23,y-26)], color, 2)
    elif kind == 'water':
        line([(x-29,y-26),(x-17,y-37),(x+1,y-19),(x+15,y-32),(x+29,y-20)], '#68abc3', 13)
        line([(x-29,y-26),(x-17,y-37),(x+1,y-19),(x+15,y-32),(x+29,y-20)], '#d9f2ea', 3)
    elif kind == 'tower':
        line([(x,y-44),(x,y-12)],color,5)
        line([(x-13,y-12),(x+13,y-12)],color,3)
        box((x-9,y-32,x+9,y-22), '#f8d37e', 3, color)
    elif kind == 'swing':
        line([(x-17,y-12),(x,y-39),(x+17,y-12)],color,3)
        line([(x,y-39),(x+8,y-23)],color,2)
        box((x-10,y-24,x+17,y-15),color,4)
    else:
        for dx, dy in [(-21,-32),(5,-29),(-6,-16)]:
            box((x+dx,y+dy,x+dx+19,y+dy+12),color,5)
            line([(x+dx+5,y+dy+3),(x+dx+13,y+dy+3)],'#fff2cf',2)
    text(x, y+2, label, 14, anchor='mm')

# Header and outer landscape.
text(50, 35, '彩云转转岛', 49, medium=True)
text(54, 106, '从彩虹门出发，沿着一圈路走回这里', 19, MUTED)
text(1379, 61, '全园平面', 23, MUTED, medium=True, anchor='ra')
line([(51,143),(1391,143)], '#cbbd9f', 2)
box((51, 164, 1093, 948), '#dce6c8', 60, '#9eac88', 2)
box((1124, 164, 1391, 948), '#fff9ed', 24, '#dacbb3', 2)

# Two rails share one continuous loop, with sleepers placed across the track.
track_left, track_top, track_right, track_bottom, curve = 95, 202, 1048, 852, 50
rail_offset = 3
box((track_left-7, track_top-7, track_right+7, track_bottom+7), None, curve+7, '#e9d9bc', 14)
for x in range(track_left+curve, track_right-curve+1, 13):
    for y in (track_top, track_bottom):
        line([(x,y-6),(x,y+6)], RAIL, 1)
for y in range(track_top+curve, track_bottom-curve+1, 13):
    for x in (track_left, track_right):
        line([(x-6,y),(x+6,y)], RAIL, 1)
for cx, cy, begin in [(track_right-curve,track_bottom-curve,0),
                      (track_left+curve,track_bottom-curve,90),
                      (track_left+curve,track_top+curve,180),
                      (track_right-curve,track_top+curve,270)]:
    for step in range(1,6):
        angle=(begin+step*15)*pi/180
        line([(cx+(curve-6)*cos(angle),cy+(curve-6)*sin(angle)),
              (cx+(curve+6)*cos(angle),cy+(curve+6)*sin(angle))],RAIL,1)
for offset in (-rail_offset, rail_offset):
    box((track_left-offset,track_top-offset,track_right+offset,track_bottom+offset), None, curve+offset, RAIL, 2)
box((138,245,1003,797), None, 46, PATH_EDGE, 24)
box((140,247,1001,795), None, 45, PATH, 17)

zones = [
    ((180,282,533,509), '#f7dfb7', '#a85e46', '童话欢乐区'),
    ((605,282,960,509), '#e3dff1', '#70648e', '云端探险区'),
    ((180,554,533,756), '#cfe9e8', '#387d89', '水花探险区'),
    ((605,554,960,756), '#e1ebba', '#5e794e', '摩天轮花园'),
]
for b,fill,accent,name in zones:
    box(b, fill, 27, accent)
    text(b[0]+19,b[1]+5,name,20,accent,True)

route([(569,255),(569,780)],10)
route([(155,533),(990,533)],10)
route([(182,394),(160,394),(160,533)],6)
route([(958,392),(981,392),(981,533)],6)
route([(182,627),(159,627),(159,533)],6)
route([(958,652),(981,652),(981,533)],6)
route([(355,506),(355,533),(355,557)],6)
route([(784,506),(784,533),(784,555)],6)
for cx, cy, rx, ry in [(569,533,10,9),(355,533,6,9),(784,533,6,9),(159,533,6,8),(981,533,6,8),(569,784,10,10),(569,256,10,8)]:
    draw.rectangle(bounds((cx-rx,cy-ry,cx+rx,cy+ry)), fill=PATH)

# The four lanes of the park have different footprints and colour accents.
for x,y,label,color,kind in [
    (249,374,'自控飞机','#698eac','plane'),(357,374,'双层旋转木马','#bc624d','round'),(465,374,'儿童过山车','#b3774a','coaster'),
    (249,466,'旋转杯','#bd765d','cups'),(357,466,'碰碰车','#707cb0','cars'),(465,466,'摇摇车','#9d6e68','cars'),
    (720,375,'大型过山车','#7969a4','coaster'),(894,375,'跳楼机','#776aa2','tower'),
    (670,466,'海盗船','#b47652','swing'),(783,466,'大摆锤','#ae7154','swing'),(896,466,'飞椅','#686fa3','ships'),
    (250,640,'峡谷漂流','#418c9f','water'),(357,640,'激流勇进','#418c9f','water'),(465,677,'水上碰碰船','#4c8e9b','ships'),
    (880,661,'大型摩天轮','#587b64','wheel'),
]:
    plot(x,y,label,color,kind,w=190 if (x,y) == (720,375) else 100)

# Internal connections leave queuing and exit space on the spurs.
for xx in (195,517,620,945):
    color = '#c3ab87' if xx < 590 else '#b7a8cd'
    line([(xx,404),(xx,429)],color,2)
for a,b in [(211,496),(633,932)]:
    line([(a,404),(b,404)], PATH_EDGE, 2)
for x,y in [(650,627),(709,624),(764,617),(651,680),(705,684),(761,682)]:
    flower(x,y, ['#f8a47d','#e8a6bb','#b9c6ec'][(x+y)%3])
text(744,722,'花坛 · 草坪 · 休息座',15, '#536e49',anchor='mm')
text(356,716,'激流勇进：提升、滑降、缓冲、回航',13,'#39666b',anchor='mm')
text(356,738,'船只登乘区接岸边步道',12,'#39666b',anchor='mm')

# Each platform stays inside the railway and opens towards the pedestrian loop.
for px,py,nm,side in [(260,852,'彩虹门站','south'),(1048,396,'云端站','east'),(95,340,'水花站','west')]:
    if side=='south':
        route([(px,786),(px,801)],7)
        route([(px,801),(px-20,808),(px-20,826)],5)
        route([(px,801),(px+20,808),(px+20,826)],5)
        direction(px-20,814,0,1,'#8e7456')
        direction(px+20,814,0,-1,'#8e7456')
        box((px-47,py-28,px+47,py-8),'#d4b691',3,'#8d765f')
        line([(px-42,py-11),(px+42,py-11)],'#fff2ce',2)
        box((px-38,py-32,px+38,py-14),'#617b67',5)
        text(px,py-23,nm,12,WHITE,anchor='mm')
    else:
        inner=-1 if side=='east' else 1
        route([(px+inner*64,py),(px+inner*51,py)],7)
        route([(px+inner*51,py),(px+inner*38,py-16),(px+inner*24,py-16)],5)
        route([(px+inner*51,py),(px+inner*38,py+16),(px+inner*24,py+16)],5)
        direction(px+inner*32,py-16,-inner,0,'#8e7456')
        direction(px+inner*32,py+16,inner,0,'#8e7456')
        left,right=sorted((px+inner*8,px+inner*25))
        box((left,py-37,right,py+37),'#d4b691',3,'#8d765f')
        line([(px+inner*11,py-32),(px+inner*11,py+32)],'#fff2ce',2)
        label_left,label_right=sorted((px+inner*13,px+inner*58))
        box((label_left,py-11,label_right,py+11),'#617b67',5)
        text(px+inner*36,py,nm,12,WHITE,anchor='mm')

# Dry access across the rail is a pedestrian bridge, with ground-level routes on both sides.
route([(569,779),(569,825)],14)
route([(569,825),(569,930)],14,PLAZA,PLAZA_EDGE)
box((550,825,588,880),'#efc384',7,'#896a55',2)
line([(554,831),(554,876)],'#a47d58',2)
line([(584,831),(584,876)],'#a47d58',2)
direction(569,811,0,-1,'#896a55')
direction(569,852,0,-1,'#896a55')
direction(569,888,0,-1,'#896a55')
box((489,896,649,926),'#bd6852',11,'#8d5648',2)
text(569,910,'彩虹门 · 检票闸机',16,WHITE,anchor='mm')

for b, label in [((465,802,526,829),'主题店'),((612,802,674,829),'餐饮'),((684,802,749,829),'卫生间'),((459,890,511,916),'售票处'),((638,890,692,916),'游客服务')]:
    if label=='售票处':
        b=(423,894,486,923)
    if label=='游客服务':
        b=(652,894,725,923)
    box(b,'#efd19e',6,'#ad8863',1)
    text((b[0]+b[2])/2,(b[1]+b[3])/2,label,12,anchor='mm')
text(569,944,'入园广场',12,MUTED,anchor='mm')

for i,(x,y) in enumerate([(119,284),(116,390),(118,482),(111,504),(122,734),(121,757),(166,222),(197,220),(246,218),(277,221),(500,220),(527,221),(624,223),(655,220),(736,219),(925,220),(951,222),(1027,272),(1031,300),(1028,494),(1025,557),(1027,708),(1028,736),(181,825),(211,819),(810,820),(841,817),(912,826),(943,824),(1007,893),(980,881),(163,889),(194,909),(226,895),(870,888),(900,902),(942,891)]):
    tree(x,y,i+37)

# Legend, sightline and route notes.
text(1150,190,'沿着哪条路走',23,medium=True)
line([(1151,249),(1190,249)],PATH_EDGE,13)
line([(1151,249),(1190,249)],PATH,9)
text(1208,238,'园路 · 浅灰沥青',16)
line([(1151,285),(1190,285)],RAIL,7)
line([(1151,285),(1190,285)],'#f3e4c6',3)
text(1208,274,'环园观光铁路',16)
box((1150,309,1190,329),'#617b67',4)
text(1208,307,'观光车站',16)
box((1150,342,1190,362),'#efc384',4,'#896a55')
text(1208,339,'跨轨步行桥',16)
line([(1150,392),(1363,392)], '#d7c7ac', 1)
for i, (b, fill, accent, name) in enumerate(zones):
    y = 423 + i*65
    box((1150,y+6,1169,y+25),fill,4,accent)
    text(1183,y,name,17,accent,True)
    text(1183,y+27,('木马和游园设施','高处的轨道与摆臂','坐着看水花','转一圈看花园')[i],13,MUTED)
line([(1150,697),(1363,697)], '#d7c7ac', 1)
text(1150,722,'由南向北看全园',19,medium=True)
for i, msg in enumerate(['彩虹门检票后沿南坡上桥。','桥下行车，北坡接园内主路。','左前是水花，右前是摩天轮。','左后是木马，右后是大过山车。']):
    text(1150,757+i*26,msg,13,MUTED)
poly([(1170,913),(1170,870),(1163,882),(1170,865),(1177,882)],MUTED)
line([(1170,869),(1170,911)],MUTED,2)
text(1170,920,'北',12,MUTED,anchor='mm')
text(1212,881,'三站上下客均接内侧步道',13,MUTED)
text(1212,905,'本平面无步道平交',12,MUTED)

image.save(args.output, optimize=True)
print(args.output)
