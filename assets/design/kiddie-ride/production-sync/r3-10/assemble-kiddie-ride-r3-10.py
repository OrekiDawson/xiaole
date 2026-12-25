"""鲸鱼摇摇车 R3-10 画面装配校样，以水粉稿的原始像素为参照。"""
import json
import math
import runpy
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
PREP = HERE.parent / 'prep'
SRC = HERE.parents[1] / 'experiments/2026-12-25-kiddie-ride-gouache-upgrade'
SOURCE = SRC / 'review/kiddie-ride-gouache-ride-01-full.png'
R3 = SRC.parent / '2026-12-25-ride-swing-r3/ride-swing-r3.py'
SIZE = (1664, 2496)
STAGE = (490, 670)
SCALE = 0.247
OFFSET = (38, 22)
GUIDE_SCALE = SIZE[0] / 567

# 原图缩略图上手描的可见剪影。孔洞是方向盘与手臂之间露出的纸面。
SHELL_RIDER = [(256,118),(267,112),(279,98),(305,90),(322,91),(316,84),(328,91),
    (341,90),(333,96),(354,100),(369,114),(374,127),(369,124),(371,137),(369,152),
    (360,170),(353,177),(344,179),(343,183),(355,184),(362,191),(372,199),
    (391,208),(406,225),(416,251),(421,274),(435,274),(449,279),(463,286),
    (453,268),(443,251),(437,232),(436,220),(441,211),(451,206),(462,207),
    (473,214),(486,226),(506,215),(520,213),(534,214),(542,220),(542,225),
    (538,242),(529,254),(510,270),(499,281),(493,310),(494,335),(496,362),
    (492,393),(482,426),(473,448),(463,466),(450,473),(437,475),(435,489),
    (408,493),(401,496),(387,504),(375,508),(353,512),(301,516),(271,522),
    (238,529),(211,533),(163,543),(151,552),(125,554),(87,552),(62,546),
    (48,537),(44,532),(46,524),(37,516),(31,506),(32,491),(36,482),
    (44,475),(52,471),(44,457),(39,442),(36,420),(36,394),(40,372),(49,355),
    (60,339),(77,322),(96,308),(111,301),(122,299),(124,285),(128,270),
    (137,261),(149,257),(158,258),(167,264),(172,273),(173,287),(177,290),
    (187,292),(202,296),(218,303),(209,290),(207,283),(201,282),(199,275),
    (200,267),(205,259),(213,252),(222,249),(232,251),(246,246),(258,246),
    (260,239),(267,230),(277,222),(290,216),(304,205),(308,200),
    (296,197),(289,191),(283,182),(278,169),(274,157),(267,152),
    (260,140),(258,131),(260,120)]
WHEEL_GAPS = [[(224,282),(232,284),(229,297),(223,289)],
              [(253,279),(268,282),(273,287),(263,292),(257,288)],
              [(269,313),(280,307),(283,306),(281,316),(275,321),(263,318)]]


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def contour_layer(source, points, holes):
    n = 2
    mask = Image.new('L', (SIZE[0]*n, SIZE[1]*n))
    draw = ImageDraw.Draw(mask)

    def coordinates(path):
        return [(round(x*GUIDE_SCALE*n), round(y*GUIDE_SCALE*n)) for x, y in path]

    draw.polygon(coordinates(points), fill=255)
    for hole in holes:
        draw.polygon(coordinates(hole), fill=0)
    mask = mask.resize(SIZE, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(0.65))
    surface = source.copy()
    surface.putalpha(mask)
    return surface


def place(canvas, image, bounds):
    x, y = bounds[:2]
    size = (max(1, round(image.width*SCALE)), max(1, round(image.height*SCALE)))
    canvas.alpha_composite(image.resize(size, Image.Resampling.LANCZOS),
                           (round(OFFSET[0]+x*SCALE), round(OFFSET[1]+y*SCALE)))


def at(point):
    return tuple(round(origin + SCALE*value, 2) for origin, value in zip(OFFSET, point))


def paper_plate(source):
    crop = source.crop((0, 35, 535, 235)).resize(STAGE, Image.Resampling.BICUBIC)
    shadow = Image.new('RGBA', STAGE)
    ImageDraw.Draw(shadow).ellipse((65, 552, 448, 590), fill=(65, 79, 97, 77))
    crop.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(9)))
    return crop


def body_mapping(matrix, pitch, rest_pitch, pivot, lift):
    angle = pitch - rest_pitch
    c, s = math.cos(angle), math.sin(angle)
    forward = matrix @ np.array([[c, -s], [s, c]]) @ np.linalg.inv(matrix)
    shift = matrix @ np.array([-math.sin(pitch)*lift, math.cos(pitch)*lift])
    offset = np.asarray(pivot) - forward @ np.asarray(pivot) + shift
    return forward, offset


def rock_art(surface, matrix, pivot, lift, pitch, rest_pitch, lag_pitch):
    # 橡胶布网格只在头与颈周边释放少量惯性；衣袖和两手及脚踏附近保持零位移。
    lag = pitch - lag_pitch
    if abs(lag) > 1e-7:
        row = 42
        mesh = []

        def warp(x, y):
            g = math.exp(-((x-930)/180)**2-((y-429)/181)**2)
            g *= max(0, min(1, (720-y)/150))
            return x + 440*lag*g, y - 110*lag*g

        for y in range(0, 720, row):
            y2 = min(y+row, 720)
            for x in range(700, 1135, row):
                x2 = min(x+row, 1135)
                quad = warp(x,y) + warp(x,y2) + warp(x2,y2) + warp(x2,y)
                mesh.append(((x,y,x2,y2), quad))
        spread = surface.transform(SIZE, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)
        surface = surface.copy()
        surface.paste(spread.crop((700, 0, 1135, 720)), (700, 0))
    forward, shift = body_mapping(matrix, pitch, rest_pitch, pivot, lift)
    inverse = np.linalg.inv(forward) / SCALE
    origin = -inverse @ np.asarray(OFFSET) - np.linalg.inv(forward) @ shift
    a, b, c, d = inverse.flatten()
    return surface.transform(STAGE, Image.Transform.AFFINE,
                             (a,b,origin[0],c,d,origin[1]), Image.Resampling.BICUBIC)


def attach_drive(draw, mech, fixed, frame, variant, matrix, carriage_mounts):
    pivot = np.asarray(fixed['front_pivot'])
    z0 = mech['A'][2]
    lift = variant['body_lift']
    pitch = math.radians(frame['pitch_deg'])

    def world(x, y, z):
        return at(pivot + matrix @ np.array([x, z-z0]) + np.array([y*95, y*28]))

    def body(x, y, z):
        wx, wz = mech['body_pt'](x, z, pitch, lift)
        return world(wx, y, wz)

    gx0, gx1 = variant['guard']['x']
    gy = variant['guard']['y']
    gz = variant['guard']['top']
    floor = variant['guard']['floor']
    skirt_top = variant['skirt_top']
    skirt_end = variant['skirt_bottom']
    radius = variant['eccentric_radius']
    sx0, sx1 = variant['inner_skirt']['x']
    sy = variant['inner_skirt']['y']

    rear = [world(gx0, -gy, floor), world(gx1, -gy, floor),
            world(gx1, -gy, gz), world(gx0, -gy, gz)]
    draw.polygon(rear, fill='#3f555a', outline='#42666a', width=1)
    hub = tuple(fixed['O_projected'])
    p, q = frame['P'], frame['Q']
    radius += 0.075
    disc = [world(mech['O'][0]+radius*math.cos(t/50*math.tau), 0,
                  mech['O'][2]+radius*math.sin(t/50*math.tau)) for t in range(50)]
    draw.polygon(disc, fill='#ca8b42', outline='#644e31', width=1)
    draw.line((at(hub), at(p)), fill='#a05c32', width=2)
    draw.line((at(p), at(q)), fill='#674729', width=5)
    draw.line((at(p), at(q)), fill='#eda954', width=3)
    for point in (at(hub), at(p), at(q)):
        x, y = point
        draw.ellipse((x-2.5,y-2.5,x+2.5,y+2.5), fill='#edd4a5', outline='#755b45')
    rear_mount, *front_mounts = carriage_mounts
    tail_anchor = at(rear_mount)
    fork = at(q)
    draw.line((tail_anchor, fork), fill='#4a5d38', width=15)
    draw.line((tail_anchor, fork), fill='#7f9d56', width=10)
    draw.line(((tail_anchor[0]-2,tail_anchor[1]), (fork[0]-2,fork[1])), fill='#9fb175', width=2)
    # 两个前套筒沿同一固定轴转动；各自的上端位于车身底部。
    for upper, lower in zip(front_mounts, ((612,1748),(740,1773))):
        x, y = at(lower)
        mount = at(upper)
        draw.line((mount,(x,y)), fill='#4a5d38', width=10)
        draw.line((mount,(x,y)), fill='#749253', width=7)
        draw.ellipse((x-5,y-4,x+5,y+4), fill='#91a270', outline='#4a5d38', width=1)
        draw.line(((x-3,y-1),(x+2,y)), fill='#c0c2ac', width=2)
    near_skirt = [body(sx0, sy, skirt_end), body(sx1, sy, skirt_end),
                  body(sx1, sy, skirt_top), body(sx0, sy, skirt_top)]
    draw.polygon(near_skirt, fill=(136, 102, 145, 205), outline='#665371', width=1)
    # 非零搭接处用车身下端的小支板及内裙上缘共同遮挡。
    bridge = [near_skirt[2], near_skirt[3], (tail_anchor[0]-9, tail_anchor[1]+8),
              (tail_anchor[0]+9, tail_anchor[1]+8)]
    draw.polygon(bridge, fill='#826990', outline='#645170', width=1)
    near = [world(gx0, gy, floor), world(gx1, gy, floor),
            world(gx1, gy, gz), world(gx0, gy, gz)]
    draw.polygon(near, fill=None, outline='#719a94', width=2)
    draw.line((near[2], rear[2]), fill='#9fbbb1', width=2)
    draw.line((near[3], rear[3]), fill='#9fbbb1', width=2)


def main():
    mech = runpy.run_path(str(R3))
    data = read_json(PREP / 'kiddie-ride-r3-projected-candidates.json')
    trial = next(x for x in data['variants'] if x['parameters']['name'] == 'R3-10')
    variant = trial['parameters']
    fixed = data['fixed_anchors_px']
    cal = read_json(SRC / 'kiddie-ride-gouache-contacts.json')
    matrix = np.array(cal['fit_xz_to_image'], dtype=float).T
    pivot = fixed['front_pivot']
    rest_pitch = math.radians(cal['frames'][0]['pitch_deg'])
    painting = Image.open(SOURCE).convert('RGBA')
    painted = contour_layer(painting, SHELL_RIDER, WHEEL_GAPS)
    trim = painted.getbbox()
    painted.crop(trim).save(HERE / 'kiddie-ride-carriage-and-rider-guide.png')
    (HERE / 'kiddie-ride-carriage-and-rider-guide.json').write_text(
        json.dumps({'canvas': SIZE, 'bounds_px': trim, 'source_sha256': data['source_sha256']}, indent=2) + '\n',
        encoding='utf-8', newline='\n')
    plate = paper_plate(painting)
    plinth = Image.open(PREP / 'kiddie-ride-fixed-plinth-visible.png').convert('RGBA')
    bounds = read_json(PREP / 'kiddie-ride-fixed-plinth-visible.json')['bounds_px']
    # 以原画底座叠在试验加厚的底板上。轴承座与固定罩占住露空部位。
    bed = Image.new('RGBA', STAGE)
    d = ImageDraw.Draw(bed)
    d.polygon([at(pt) for pt in [(210,1870),(1320,1700),(1515,1832),(1420,1920),
                                (870,2010),(270,1950)]], fill='#39716f')
    d.line([at(pt) for pt in [(153,2131),(155,2142),(333,2184),(783,2216),(919,2210),(1514,2054)]],
           fill='#285050', width=round((0.15-variant['base_bottom'])*110*SCALE)+2)
    place(bed, plinth, bounds)
    d.line((at((510,1827)),at((891,1879))), fill='#354e52', width=13)
    d.line((at((482,1735)),at((902,1794))), fill='#435d61', width=9)
    d.line((at((482,1732)),at((902,1791))), fill='#a5aba4', width=4)
    for x,y in [(564,1750),(836,1785)]:
        d.polygon([at(pt) for pt in [(x-35,y+104),(x-17,y-5),(x+15,y-3),(x+37,y+109)]],
                  fill='#617e80', outline='#304c52', width=2)
    frames = []
    for frame in trial['frames']:
        pitch = math.radians(frame['pitch_deg'])
        lag = mech['pitch_cont'](variant, frame['t_s']-0.16)
        frame_image = plate.copy()
        frame_image.alpha_composite(bed)
        drive = Image.new('RGBA', STAGE)
        forward, offset = body_mapping(matrix, pitch, rest_pitch, pivot, variant['body_lift'])
        original_mounts = np.asarray([(413,487),(213,534),(254,531)]) * GUIDE_SCALE
        carriage_mounts = original_mounts @ forward.T + offset
        attach_drive(ImageDraw.Draw(drive), mech, fixed, frame, variant, matrix, carriage_mounts)
        frame_image.alpha_composite(drive)
        art = rock_art(painted, matrix, pivot, variant['body_lift'], pitch, rest_pitch, lag)
        frame_image.alpha_composite(art)
        frames.append(frame_image.convert('RGB'))
    hold = [100] * len(frames)
    hold[0] = hold[-1] = 750
    frames[0].save(HERE / 'kiddie-ride-r3-10-assembly.gif', save_all=True,
                   append_images=frames[1:], duration=hold, loop=0, optimize=True)
    for label, i in [('start', 0), ('low', 28), ('high', 40)]:
        frames[i].save(HERE / f'kiddie-ride-r3-10-{label}.png')


if __name__ == '__main__':
    main()
