"""Raster pose studies using cutouts from the project's spring uniform painting."""
from dataclasses import dataclass
from functools import lru_cache
from math import atan2, cos, degrees, hypot, radians, sin
from pathlib import Path
import sys

import aggdraw
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

S = 2
W, H = 640, 632
ORIGIN = W / 2
FLOOR = 572
LEFT = 1
RIGHT = -1


@dataclass
class Arm:
    elbow: tuple
    wrist: tuple
    palm: str = "open"
    fingers: tuple | None = None
    in_front: bool = False


@dataclass
class Leg:
    knee: tuple
    ankle: tuple
    foot: str = "plant"


@dataclass
class Pose:
    arms: tuple
    legs: tuple
    shoulder: tuple = (0, 230)
    hips: tuple = (0, 369)
    yaw: float = 0
    gaze: str = "front"
    head_tilt: float = 0
    pose_view: str = "正视"
    grounded: bool = True


PAPER = (246, 239, 224)
BLUE = (113, 157, 187)
CREAM = (234, 226, 204)
CUFF = (60, 96, 130)
NAVY = (47, 64, 91)
STRIPE = (185, 195, 198)
SKIN = (235, 161, 117)
SHOE = (213, 206, 189)


def size(p):
    return tuple(round(x * S) for x in p)


def px(p):
    return size((p[0] + ORIGIN, p[1]))


def add(a, b):
    return a[0]+b[0], a[1]+b[1]


def sub(a, b):
    return a[0]-b[0], a[1]-b[1]


def scale(v, s):
    return v[0]*s, v[1]*s


def dot(a, b):
    return a[0]*b[0]+a[1]*b[1]


def unit(v):
    return scale(v, 1 / max(hypot(*v), 0.001))


def lerp(a, b, t):
    return add(a, scale(sub(b, a), t))


def normal(v):
    return -v[1], v[0]


def transform(pose):
    down = unit(sub(pose.hips, pose.shoulder))
    across = (down[1], -down[0])
    return across, down


def empty():
    return Image.new('RGBA', (W*S, H*S))


@lru_cache
def texture(w, h):
    rng = np.random.default_rng(w * 391 + h)
    xs = np.linspace(-1, 1, w)[None, :]
    ys = np.linspace(-1, 1, h)[:, None]
    layers = np.zeros((h, w), np.float32)
    for divisor, amount in [(3, 1.7), (10, 3.4), (29, 3.7), (97, 1.8)]:
        noise = rng.integers(0, 255, (max(h // divisor, 2), max(w // divisor, 2)), dtype=np.uint8)
        layer = Image.fromarray(noise).resize((w, h), Image.Resampling.BICUBIC)
        layers += (np.asarray(layer, dtype=np.float32) - 127) * (amount / 64)
    layers += rng.normal(0, 1, (h, w))
    return layers + 7 * np.sin(xs * 2.8 - ys * .9) - 5 * xs * ys


def patch(canvas, points, color, amount=1, roundness=.26):
    margin = 2
    screen = [px(p) for p in points]
    x = max(0, min(p[0] for p in screen) - margin)
    y = max(0, min(p[1] for p in screen) - margin)
    r = min(W*S, max(p[0] for p in screen) + margin)
    b = min(H*S, max(p[1] for p in screen) + margin)
    if r <= x or b <= y:
        return
    local = [(a-x, v-y) for a, v in screen]
    m = Image.new('L', (r-x, b-y))
    spline = aggdraw.Path()
    spline.moveto(*lerp(local[-1], local[0], 1 - roundness))
    for k, p in enumerate(local):
        exit_at = lerp(p, local[(k+1)%len(local)], roundness)
        entry_at = lerp(p, local[k-1], roundness)
        spline.lineto(*entry_at)
        spline.curveto(*lerp(entry_at, p, 2/3), *lerp(exit_at, p, 2/3), *exit_at)
    spline.close()
    dc = aggdraw.Draw(m)
    dc.path(spline, aggdraw.Brush(255))
    dc.flush()
    fibers = texture(r-x, b-y)
    data = np.clip(np.array(color)[None,None,:] + fibers[:,:,None] * amount, 0, 255)
    layer = Image.fromarray(data.astype('uint8')).convert('RGBA')
    layer.putalpha(m)
    canvas.alpha_composite(layer, (x, y))


def ink(canvas, points, color, width=1.25):
    draw = ImageDraw.Draw(canvas)
    draw.line([px(p) for p in points], fill=color, width=max(1, round(width*S)), joint='curve')


def ribbon(canvas, points, widths, color, amount=1):
    normals = []
    for k, point in enumerate(points):
        before = unit(sub(point, points[max(0, k-1)]))
        after = unit(sub(points[min(len(points)-1, k+1)], point))
        along = unit(add(before, after))
        if hypot(*along) < .05:
            along = after if k != len(points)-1 else before
        normals.append(normal(along))
    a = [add(p, scale(n, w)) for p,n,w in zip(points, normals, widths)]
    b = [add(p, scale(n,-w)) for p,n,w in zip(points, normals, widths)]
    patch(canvas,a+b[::-1],color,amount)
    return a,b


def sampled(source, points):
    # The tracing coordinates refer to a 500 × 750 inspection copy.
    spline = aggdraw.Path()
    factor = source.width / 500
    spline.moveto(*scale(lerp(points[-1], points[0], .72),factor))
    for k,p in enumerate(points):
        start = lerp(p, points[k-1], .25)
        end = lerp(p, points[(k+1)%len(points)], .25)
        spline.lineto(*scale(start,factor))
        spline.curveto(*scale(lerp(start,p,2/3),factor),*scale(lerp(end,p,2/3),factor),*scale(end,factor))
    spline.close()
    mask = Image.new('L', source.size)
    dc=aggdraw.Draw(mask)
    dc.path(spline,aggdraw.Brush(255))
    dc.flush()
    image=source.copy()
    image.putalpha(mask)
    return image


@lru_cache
def uniform_parts(root):
    source=Image.open(Path(root)/'衣柜/春秋校服正视-01.png').convert('RGBA')
    head = sampled(source,[(168,110),(173,83),(191,65),(211,53),(226,48),(241,52),(257,47),(265,60),(280,67),(292,86),(297,106),(289,119),(290,126),(290,137),(282,148),(269,152),(260,163),(251,175),(251,189),(228,201),(214,190),(215,173),(201,165),(192,154),(183,148),(182,136),(186,130),(174,123)])
    torso=sampled(source,[(229,182),(246,173),(262,174),(277,182),(292,193),(312,209),(303,233),(291,260),(302,313),(314,362),(307,389),(294,409),(270,414),(224,412),(190,409),(169,400),(171,377),(173,323),(176,278),(173,247),(177,221),(191,208),(200,195),(214,187)])
    foot_front=sampled(source,[(282,638),(286,632),(313,638),(321,645),(327,649),(330,660),(333,678),(337,694),(340,709),(334,720),(312,723),(284,716),(278,705),(283,690),(282,677),(280,663)])
    foot_angle=sampled(source,[(202,628),(228,630),(238,644),(241,654),(240,661),(243,672),(246,687),(237,698),(213,700),(195,699),(170,704),(147,701),(140,695),(142,682),(151,670),(171,662),(186,648),(199,644)])
    side_source=Image.open(Path(root)/'衣柜/夏季校服侧背-03.png').convert('RGBA')
    side_head=sampled(side_source,[(176,113),(191,99),(214,87),(234,83),(248,79),(263,83),(273,78),(290,92),(299,108),(302,129),(293,150),(283,167),(272,183),(263,188),(262,194),(255,198),(231,207),(218,215),(213,197),(201,193),(188,185),(185,177),(181,169),(184,158),(187,150),(184,142),(176,133)])
    return head,torso,foot_front,foot_angle,side_head


def paste_cutout(canvas, source, src_pin, dst_pin, sx, sy, angle=0, mirror=False):
    box=source.getbbox()
    cut=source.crop(box)
    factor=source.width/500
    ax=src_pin[0]*factor-box[0]
    ay=src_pin[1]*factor-box[1]
    if mirror:
        cut=ImageOps.mirror(cut)
        ax=cut.width-ax
    rw,rh=round(cut.width/factor*sx*S),round(cut.height/factor*sy*S)
    resized=cut.resize((rw,rh),Image.Resampling.LANCZOS)
    ax*=rw/cut.width
    ay*=rh/cut.height
    extent=int(max(rw,rh)*2.7+4)
    start=extent//2
    around=Image.new('RGBA',(extent,extent))
    around.paste(resized,(round(start-ax),round(start-ay)))
    if angle:
        around=around.rotate(angle,resample=Image.Resampling.BICUBIC,center=(start,start))
    x,y=px(dst_pin)
    canvas.alpha_composite(around,(x-start,y-start))


def hand(canvas, arm, side):
    wrist=arm.wrist
    forward=unit(arm.fingers or sub(wrist,arm.elbow))
    across=scale(normal(forward),side)
    def p(x,y):
        return add(wrist,add(scale(forward,y),scale(across,x)))
    if arm.palm=="fist":
        patch(canvas,[p(-7,-2),p(-9,7),p(-6,14),p(1,16),p(7,15),p(9,9),p(7,0)],SKIN,.9)
        ink(canvas,[p(7,7),p(4,5),p(0,6),p(-1,10)],(165,95,69,170),.8)
        return
    width={'edge':.72,'spread':1.33}.get(arm.palm,1)
    def q(x,y):
        return p(x*width,y)
    patch(canvas,[q(-5,-3),q(-8,7),q(-8,14),q(-6,20),q(-4,20),q(-4,25),q(-1,26),q(1,23),q(3,23),q(4,20),q(5,16),q(8,15),q(10,11),q(9,9),q(6,10),q(5,4),q(5,-2)],SKIN,.85,.19)
    if arm.palm in ('palm','spread'):
        ink(canvas,[q(-4,9),q(-2,8),q(2,10),q(3,13)],(165,95,69,162),.75)
    ink(canvas,[q(-3,20),q(-3,15)],(158,92,68,152),.64)
    ink(canvas,[q(0,22),q(0,16)],(158,92,68,156),.64)


def sleeve(canvas, shoulder, arm, side, far=False):
    elbow,wrist=arm.elbow,arm.wrist
    shoulder=sub(shoulder,scale(unit(sub(elbow,shoulder)),11))
    junction=lerp(shoulder,elbow,.58)
    bend=lerp(elbow,wrist,.32)
    finished=lerp(elbow,wrist,.89)
    shadow=tuple(c-(11 if far else 2) for c in BLUE)
    a,b=ribbon(canvas,[shoulder,junction,elbow,bend,finished,wrist],[17.5,17.7,15.5,14,11.5,9.3],shadow,1.38)
    outside,inside=(a,b) if dot(sub(a[1],b[1]),(side,0))>0 else (b,a)
    patch(canvas,[outside[0],outside[1],outside[2],lerp(elbow,inside[2],.2),lerp(junction,inside[1],.65),lerp(shoulder,inside[0],.95)],CREAM if not far else (216,212,197),.85)
    patch(canvas,[inside[1],inside[2],inside[3],inside[4],lerp(finished,outside[4],.22),lerp(bend,inside[3],.3),lerp(elbow,inside[2],.3)],tuple(c-23 for c in shadow),.91)
    ink(canvas,[lerp(elbow,bend,.35),lerp(inside[3],bend,.42),lerp(bend,inside[3],.3)],(68,108,140,125),1.15)
    cuff_axis=unit(sub(wrist,elbow))
    cuff_normal=normal(cuff_axis)
    ribbon(canvas,[sub(wrist,scale(cuff_axis,13)),wrist],[11.7,9.5],CUFF,.97)
    for i in [-7,-3,1,5]:
        ink(canvas,[add(sub(wrist,scale(cuff_axis,11)),scale(cuff_normal,i)),add(sub(wrist,scale(cuff_axis,2)),scale(cuff_normal,i*.83))],(103,133,155,113),.65)
    hand(canvas,arm,side)


def paint_foot(canvas, leg, side, front, side_shoe, grounded, yaw):
    shoe=side_shoe if leg.foot != 'front' else front
    pin=(218,642) if shoe is side_shoe else (301,647)
    mirror=side==LEFT and shoe is side_shoe
    if shoe is front:
        mirror=side==RIGHT
    if leg.foot == 'kick':
        mirror = leg.ankle[0] > leg.knee[0]
    angle={'point':36,'toe':31,'heel':-22,'air':8,'back':-72,'kick':-24}.get(leg.foot,0)
    if mirror:
        angle=-angle
    foot=empty()
    paste_cutout(foot,shoe,pin,leg.ankle,.66,.65,angle,mirror)
    bbox=foot.getbbox()
    if not bbox:
        return leg
    x0,y0,x1,y1 = bbox
    adjustable = leg.foot in ('toe','point','heel') and leg.ankle[1]>=490
    planted = leg.foot in ('plant','front') and leg.ankle[1]>=521
    dy = 0
    if grounded and (adjustable or planted):
        target=FLOOR - (7 if abs(yaw)>24 and leg.foot=='point' else 0)
        dy=round(target*S-y1)
    canvas.alpha_composite(foot.crop(bbox),(x0,y0+dy))
    return Leg(leg.knee,add(leg.ankle,(0,dy/S)),leg.foot)


def pants(canvas, hip, leg, side, far=False):
    ankle=leg.ankle
    distal=lerp(leg.knee,ankle,.9)
    knee=leg.knee
    thigh=lerp(hip,knee,.46)
    shin=lerp(knee,distal,.45)
    rgb=tuple(v-6 if far else v for v in NAVY)
    a,b=ribbon(canvas,[hip,thigh,knee,shin,distal],[22,22,17,15.5,12],rgb,1.35)
    outside,inside=(a,b) if dot(sub(a[1],b[1]),(side,0))>0 else (b,a)
    patch(canvas,[inside[0],inside[1],inside[2],inside[3],inside[4],lerp(distal,outside[4],.2),lerp(shin,inside[3],.45),lerp(knee,inside[2],.56),lerp(thigh,inside[1],.15)],(37,51,75),1.2)
    stripe=[lerp(p,center,.22) for p,center in zip(outside,[hip,thigh,knee,shin,distal])]
    ribbon(canvas,stripe,[2.2,2.5,2,1.9,1.5],STRIPE,.82)
    along=unit(sub(distal,shin))
    ribbon(canvas,[sub(distal,scale(along,8)),add(distal,scale(along,3))],[12.4,11.2],(49,71,97),1)
    ink(canvas,[lerp(knee,shin,.27),lerp(inside[2],knee,.77),lerp(thigh,knee,.85)],(89,106,131,111),1.25)


def render(root, pose):
    head,torso,front_foot,side_foot,side_head=uniform_parts(root)
    canvas=empty()
    across,down = transform(pose)
    far_side = RIGHT if pose.yaw >= 0 else LEFT
    width = cos(radians(abs(pose.yaw)))*.38+.62
    for side in (far_side,-far_side):
        n = 0 if side==RIGHT else 1
        hip = add(pose.hips,scale(across,side*21*width))
        leg = paint_foot(canvas,pose.legs[n],side,front_foot,side_foot,pose.grounded,pose.yaw)
        pants(canvas,hip,leg,side,side==far_side and pose.yaw!=0)
    for side in (far_side,-far_side):
        arm = pose.arms[0 if side==RIGHT else 1]
        if not arm.in_front:
            shoulder = add(pose.shoulder,scale(across,side*46*width))
            sleeve(canvas,shoulder,arm,side,side==far_side and pose.yaw!=0)
    angle=degrees(atan2(down[0],down[1]))
    torso_height=hypot(*sub(pose.hips,pose.shoulder))
    paste_cutout(canvas,torso,(233,218),pose.shoulder,.78*width,torso_height/185,angle,pose.yaw<0)
    head_pin=add(pose.shoulder,scale(down,-25))
    if pose.gaze == 'down':
        head_pin=add(head_pin,scale(down,15))
    head_sx=.78 if pose.gaze in ('front','up','down') else .75
    head_sy=.72 if pose.gaze == 'down' else .76
    if pose.gaze.startswith('profile'):
        paste_cutout(canvas,side_head,(238,198),head_pin,head_sx,head_sy,angle+pose.head_tilt,pose.gaze=='profile-left')
    else:
        paste_cutout(canvas,head,(232,184),head_pin,head_sx,head_sy,angle+pose.head_tilt,pose.gaze=='right')
    for side in (far_side,-far_side):
        arm = pose.arms[0 if side==RIGHT else 1]
        if arm.in_front:
            shoulder = add(pose.shoulder,scale(across,side*46*width))
            sleeve(canvas,shoulder,arm,side,side==far_side and pose.yaw!=0)
    return canvas


def shadow(pose):
    im=empty()
    d=ImageDraw.Draw(im)
    for leg in pose.legs:
        x,y=leg.ankle
        if pose.grounded and y < 490:
            continue
        wide,narrow=(29,5) if pose.grounded else (35,4)
        side = -1 if leg is pose.legs[0] else 1
        offset = side * (17 if leg.foot in ('toe','point') else 5)
        center=(x+offset,FLOOR+1)
        d.ellipse((*px((center[0]-wide,center[1]-narrow)),*px((center[0]+wide,center[1]+narrow))), fill=(112,129,143,82 if pose.grounded else 40))
    return im.filter(ImageFilter.GaussianBlur(5*S))


@lru_cache
def paper():
    grain = texture(W*S,H*S)
    data=np.clip(np.array(PAPER)[None,None,:]+grain[:,:,None]*.20,0,255)
    return Image.fromarray(data.astype('uint8')).convert('RGBA')


def finished_plate(pose, subject):
    art=paper().copy()
    art.alpha_composite(shadow(pose))
    art.alpha_composite(subject)
    return art.convert('RGB')


if __name__ == '__main__':
    neutral=(Leg((-21,458),(-22,529)),Leg((21,458),(22,529),'front'))
    stand=Pose((Arm((-58,301),(-58,365),'edge'),Arm((58,301),(58,365),'edge')),neutral)
    up=Pose((Arm((-92,178),(-134,126),'palm'),Arm((92,178),(134,126),'palm')),neutral,gaze='up')
    side=Pose((Arm((-94,259),(-151,258),'edge'),Arm((46,180),(49,125),'edge')),
              (Leg((-26,474),(-26,529)),Leg((25,474),(25,529),'front')),
              shoulder=(0,255),hips=(0,391),gaze='left')
    for i,pose in enumerate([stand,up,side]):
        image=finished_plate(pose,render(sys.argv[1],pose))
        image.thumbnail((550,550))
        image.save(f'/tmp/xiaole-gym-drawing/test-{i}.jpg',quality=94)
