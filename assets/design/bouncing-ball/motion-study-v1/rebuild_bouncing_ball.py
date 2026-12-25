#!/usr/bin/env python3
"""Render silent contact studies for the children's rubber ball."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
FPS = 25
RADIUS = 10.0
REST = 0.88
G = 981.0
BEAT = 0.9
RELEASE_Y, RELEASE_V = 62.0, -200.0
ARM_UPPER, ARM_LOWER = 27.0, 25.0
LEG_UPPER, LEG_LOWER = 37.0, 35.0
PAPER = "#f3edde"
INK = "#344753"
NAVY = "#365575"
BLUE = "#709cc0"
SKIN = "#d7a882"
ORANGE = "#ae5946"
DEPTH = 25.0


def clamp(x):
    return max(0.0, min(1.0, x))


def ease(x):
    u = clamp(x)
    return u*u*(3-2*u)


def percent(t,a,b):
    return clamp((t-a)/(b-a))


def curve(keys,t):
    for (a,v0),(b,v1) in zip(keys,keys[1:]):
        if t <= b:
            u = ease(percent(t,a,b))
            return v0+(v1-v0)*u
    return keys[-1][1]


def hermite(a,b,v0,v1,duration,u):
    return ((2*u**3-3*u*u+1)*a + (u**3-2*u*u+u)*duration*v0
            + (-2*u**3+3*u*u)*b + (u**3-u*u)*duration*v1)


def impact(y,vy):
    speed = math.sqrt(vy*vy+2*G*(y-RADIUS))
    return (vy+speed)/G,speed


def support_contact(incoming,compress):
    return 3*compress/incoming,3*compress/(incoming*REST)


def compression(t,incoming,amount):
    loading,unloading = support_contact(incoming,amount)
    if t < loading:
        return amount*(1-(1-clamp(t/loading))**3)
    return amount*(1-clamp((t-loading)/unloading)**3)


FALL, IMPACT_V = impact(RELEASE_Y,RELEASE_V)
LOAD, UNLOAD = support_contact(IMPACT_V,1.5)
LIFT = FALL+LOAD+UNLOAD
CATCH = LIFT+(IMPACT_V*REST-math.sqrt((IMPACT_V*REST)**2-2*G*(RELEASE_Y-RADIUS)))/G
CATCH_V = IMPACT_V*REST-G*(CATCH-LIFT)
DAMP = 0.052
PUSH = 0.08
HAND_TOP = 70.0


def dribble(t,start_x,end_x,in_hand):
    """Finger and ground contacts use the current deformed ball surface."""
    v_x = (end_x-start_x)/CATCH
    if t < FALL:
        outlet = "right" if start_x >= 0 else "left"
        return (start_x+v_x*t, RELEASE_Y+RELEASE_V*t-G*t*t/2, 0.0, "fall",
                (outlet,) if t <= 1e-9 else ())
    if t < LIFT:
        squash = compression(t-FALL,IMPACT_V,1.5)
        return start_x+v_x*t, RADIUS-squash, squash, "floor", ()
    if t < CATCH:
        elapsed = t-LIFT
        return start_x+v_x*t, RADIUS+IMPACT_V*REST*elapsed-G*elapsed*elapsed/2, 0.0, "rebound", ()
    u = percent(t,CATCH,BEAT)
    x = hermite(end_x,end_x,v_x,0,BEAT-CATCH,u)
    if t < CATCH+DAMP:
        q = t-CATCH
        y = RELEASE_Y+CATCH_V*q-CATCH_V*q*q/(2*DAMP)
        squash = 0.6*math.sin(math.pi*q/DAMP)**2
    elif t < BEAT-PUSH:
        q = percent(t,CATCH+DAMP,BEAT-PUSH)
        base = RELEASE_Y+CATCH_V*DAMP/2
        y = base+(HAND_TOP-base)*ease(q)
        squash = 0.0
    else:
        q = percent(t,BEAT-PUSH,BEAT)
        y = HAND_TOP-(HAND_TOP-RELEASE_Y)*q*q
        squash = 0.5*math.sin(math.pi*q)**2
    return x,y,squash,"palm",(in_hand,)


START = 0.8
BEAT_END = 7.1
GUIDE_END = 7.62
PICKUP = 10.04
LIFT_END = 10.82
FULL_TIME = 11.60
SIGNS = (1,1,1,-1,1,-1,1,-1)


def shoulder_base_x(t):
    return curve([(0,0),(6.2,0),(7.1,9),(7.62,10),(8.34,22),(9.05,42),
                  (9.78,55),(10.3,60),(11.6,60)],t)


def release_x(i):
    return shoulder_base_x(START+BEAT*i)+20*SIGNS[i]


MISS_X, MISS_Y, MISS_VX, MISS_VY = 14.0,19.0,34.0,-25.0
FLOOR_TIME, FLOOR_V = impact(MISS_Y,MISS_VY)


def little_bounces():
    bounces = []
    t, speed = FLOOR_TIME,FLOOR_V
    while True:
        if (speed*REST)**2/(2*G) < 1.45:
            break
        squash = min(1.3,1.5*speed/IMPACT_V)
        loading,unloading = support_contact(speed,squash)
        lift = t+loading+unloading
        end = lift+2*speed*REST/G
        bounces.append((t,lift,end,speed,squash))
        t,speed = end,speed*REST
    return bounces,t


MISSED_BOUNCES, ROLL_START_LOCAL = little_bounces()
ROLL_START = GUIDE_END+ROLL_START_LOCAL
ROLL_STOP = 9.82
ROLL_DURATION = ROLL_STOP-ROLL_START
ROLL_X = MISS_X+MISS_VX*ROLL_START_LOCAL
ROLL_END_X = ROLL_X+MISS_VX*ROLL_DURATION/2


def missed_ball(t):
    local = t-GUIDE_END
    if local < FLOOR_TIME:
        return (MISS_X+MISS_VX*local, MISS_Y+MISS_VY*local-G*local*local/2,0,"miss",())
    for start,lift,end,speed,squash in MISSED_BOUNCES:
        if local < lift:
            d = compression(local-start,speed,squash)
            return MISS_X+MISS_VX*local,RADIUS-d,d,"floor",()
        if local < end:
            t_up = local-lift
            return MISS_X+MISS_VX*local,RADIUS+speed*REST*t_up-G*t_up*t_up/2,0,"miss_rebound",()
    u = percent(t,ROLL_START,ROLL_STOP)
    x = ROLL_X+MISS_VX*ROLL_DURATION*(u-u*u/2)
    return x,RADIUS,0,"roll",()


def ball_state(t,loop):
    if loop:
        i = min(3,int(t/BEAT))
        p = t-i*BEAT
        side = 1 if i%2 == 0 else -1
        if abs(t-4*BEAT)<1e-9:
            return dribble(0.,20.,-20.,"right")
        return dribble(p,20*side,-20*side,"left" if side==1 else "right")
    if t < START:
        p = percent(t,START-PUSH,START)
        return 20*ease(percent(t,0.1,0.65)),HAND_TOP-(HAND_TOP-RELEASE_Y)*p*p,0,"ready",("left","right")
    if t < BEAT_END:
        i = min(6,int((t-START)/BEAT+1e-10))
        return dribble(t-(START+i*BEAT),release_x(i),release_x(i+1),"right" if SIGNS[i+1]>0 else "left")
    if t < GUIDE_END:
        length = GUIDE_END-BEAT_END
        u = percent(t,BEAT_END,GUIDE_END)
        x = hermite(release_x(7),MISS_X,0,MISS_VX,length,u)
        y = hermite(RELEASE_Y,MISS_Y,RELEASE_V,MISS_VY,length,u)
        return x,y,0,"low_reach",("left",)
    if t < PICKUP:
        return missed_ball(t)
    u = percent(t,PICKUP,LIFT_END)
    prep = ease(percent(t,11.12,FULL_TIME))
    return (ROLL_END_X+(60-ROLL_END_X)*ease(u),
            RADIUS+(69-RADIUS)*ease(u)-7*prep,
            0.0,"pickup" if u<1 else "ready",("left","right"))


STEPS = {
    "left": [(-15,None),(-6,(6.25,6.60)),(15,(7.95,8.28)),
             (37,(8.62,8.97)),(53,(9.32,9.69))],
    "right": [(15,None),(24,(6.66,7.0)),(34,(8.30,8.61)),
              (55,(8.99,9.31)),(76,(9.71,10.03))],
}


def foot(side,t,loop):
    start = STEPS[side][0][0]
    if loop:
        return start,0.0,True
    for stop,(a,b) in STEPS[side][1:]:
        if t < a:
            return start,0.0,True
        if t < b:
            u = ease(percent(t,a,b))
            return start+(stop-start)*u,6*math.sin(math.pi*u)**2,False
        start = stop
    return start,0.0,True


def joint(start,end,a,b,side):
    dx,dy,dz = (p-q for p,q in zip(end,start))
    d = math.sqrt(dx*dx+dy*dy+dz*dz)
    if not abs(a-b)<d<a+b:
        raise ValueError(f"Endpoint out of reach: {start}, {end}, {d}")
    s = (a*a-b*b+d*d)/(2*d)
    h = math.sqrt(a*a-s*s)
    flat = math.hypot(dx,dy)
    return (start[0]+s*dx/d-side*h*dy/flat,
            start[1]+s*dy/d+side*h*dx/flat,start[2]+s*dz/d)


def sample(t,loop):
    bx,by,squash,phase,touch = ball_state(t,loop)
    rx,ry = RADIUS**2/(RADIUS-squash),RADIUS-squash
    root = 0 if loop else shoulder_base_x(t)
    z = DEPTH
    crouch = 0 if loop else curve([(0,0),(7.02,0),(7.58,.85),(7.9,.24),
                                   (9.45,.18),(10.04,1),(10.22,1),(10.82,0)],t)
    bend = 0.0 if loop else curve([(0,0),(7.62,0),(7.85,5),(9.56,5),(9.8,0)],t)
    watch = clamp(abs(bx-root)/45)
    flex = 2.5*ease(clamp((72-by)/60))
    hip = (root,73-34*crouch-flex,0)
    shoulder = (root+max(-13,min(13,(bx-root)*(.18+.35*crouch)))+bend,
                hip[1]+34-14*crouch,2+6*crouch)
    head = (shoulder[0]+(bx-root)*.08,shoulder[1]+18-6*crouch,4)
    anchors = {}
    for side, sign in (("left",-1),("right",1)):
        fx,fy,planted = foot(side,t,loop)
        ankle = (fx,fy+5,sign*4)
        hip_socket = (hip[0]+sign*7,hip[1],0)
        knee = joint(hip_socket,ankle,LEG_UPPER,LEG_LOWER,sign)
        hand = (shoulder[0]+sign*(26+watch*2),shoulder[1]-26+watch*2,5)
        if side in touch:
            hand = ((bx+sign*rx,by,z) if len(touch)==2 else (bx,by+ry,z))
        joint_x = shoulder[0]+sign*13
        arm_root = (joint_x,shoulder[1],shoulder[2])
        elbow = joint(arm_root,hand,ARM_UPPER,ARM_LOWER,sign)
        anchors[side] = {"shoulder":arm_root,"elbow":elbow,"hip_socket":hip_socket,
                         "palm":hand,"foot":(fx,fy,sign*4),"ankle":ankle,"knee":knee,
                         "foot_planted":planted}
    count = None
    if loop:
        count = int((t+1e-8)/BEAT)%4+1
    elif 2.6 <= t < 6.2:
        count = min(4,int((t-2.6)/BEAT)+1)
    spin = (bx-ROLL_X)/RADIUS if not loop and ROLL_START <= t < PICKUP else 0
    return {"t":t,"ball":{"center":(bx,by,z),"radii":(rx,ry),"phase":phase,
                           "rotation_rad":spin,"palm_contacts":touch},
            "hip":hip,"head":head,"shoulder":shoulder,"limbs":anchors,
            "gaze":(bx,by,z),"count":count}


def verify(keys):
    planted = {}
    for row in keys:
        b = row["ball"]
        x,y,z = b["center"]
        rx,ry = b["radii"]
        assert y>=ry-1e-9, (y,ry,row["t"],b["phase"])
        if b["phase"] in {"floor","roll"}:
            assert abs(y-ry)<1e-8
        for side, anchors in row["limbs"].items():
            h = anchors["palm"]
            for start,k,end,r1,r2 in (("shoulder","elbow","palm",ARM_UPPER,ARM_LOWER),
                                ("hip_socket","knee","ankle",LEG_UPPER,LEG_LOWER)):
                assert abs(math.dist(anchors[start],anchors[k])-r1)<1e-8
                assert abs(math.dist(anchors[k],anchors[end])-r2)<1e-8
            if side in b["palm_contacts"]:
                assert abs(((h[0]-x)/rx)**2+((h[1]-y)/ry)**2-1)<1e-8 and h[2]==z
            else:
                assert math.dist(h,(x,y,z)) >= RADIUS
            if anchors["foot_planted"]:
                assert anchors["foot"]==planted.setdefault(side,anchors["foot"])
            else:
                planted.pop(side,None)
        if b["phase"]=="roll":
            assert abs(b["rotation_rad"]*RADIUS-(x-ROLL_X))<1e-8
    assert abs((RELEASE_Y + RELEASE_V*FALL - G*FALL**2/2) - RADIUS)<1e-8
    assert abs(RADIUS+IMPACT_V*REST*(CATCH-LIFT)-G*(CATCH-LIFT)**2/2-RELEASE_Y)<1e-8
    assert ROLL_START<ROLL_STOP<PICKUP


def ball_art():
    size = 192
    image = Image.new("RGBA",(size,size))
    draw = ImageDraw.Draw(image)
    box = (4,4,187,187)
    for a,b,color in ((0,90,"#f0c765"),(90,172,"#80a6d0"),(172,253,"#f5eee0"),(253,360,"#ed9a62")):
        draw.pieslice(box,a,b,fill=color)
    draw.ellipse(box,outline="#a5825d",width=4)
    draw.ellipse((54,74,107,103),fill="#4b759a")
    draw.polygon([(98,85),(111,86),(124,77),(123,88),(122,96),(111,93),(99,96)],fill="#4b759a")
    draw.ellipse((62,80,67,85),fill="#f4eee2")
    draw.arc((24,21,160,146),203,268,fill="#f8e8ba",width=4)
    return image


def shadow_art():
    alpha = Image.new("L",(128,56))
    ImageDraw.Draw(alpha).ellipse((10,16,118,41),fill=105)
    shadow = Image.new("RGBA",alpha.size,(76,83,93,255))
    shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(6)))
    return shadow


def render(row,loop,art,shadow):
    size,scale = ((330,385),2.15) if loop else ((440,335),1.80)
    image = Image.new("RGBA",size,PAPER)
    d = ImageDraw.Draw(image)
    ox,oy = (165 if loop else 145),size[1]-34

    def xy(p):
        return (ox+scale*(p[0]+p[2]*.14),oy-scale*(p[1]-p[2]*.16))

    def line(points,color,wide):
        d.line([xy(p) for p in points],fill=color,width=max(1,round(wide*scale)),joint="curve")

    def disk(p,r,color,edge=None):
        cx,cy = xy(p)
        r *= scale
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=color,outline=edge,width=max(1,round(scale/2)))

    step_shadow = shadow.resize((round(57*scale),round(11*scale)),Image.Resampling.LANCZOS)
    gx,gy = xy((row["hip"][0],0,0))
    image.alpha_composite(step_shadow,(round(gx-step_shadow.width/2),round(gy-step_shadow.height/2)))
    b = row["ball"]
    bx,by,bz = b["center"]
    rx,ry = b["radii"]
    sh = shadow.resize((round((2.3*RADIUS+by*.13)*scale),round(11*scale)),Image.Resampling.LANCZOS)
    sh.putalpha(sh.getchannel("A").point(lambda v: round(v*(1-clamp(by/175)))))
    sx,sy = xy((bx,0,bz))
    image.alpha_composite(sh,(round(sx-sh.width/2),round(sy-sh.height/2)))

    for side,data in row["limbs"].items():
        line((data["hip_socket"],data["knee"],data["ankle"]),NAVY if side=="right" else "#577897",6)
        disk(data["knee"],3.1,"#7da4be")
        x,y,z = data["foot"]
        line((data["ankle"],(x,y+2,z)),NAVY,3.8)
        line(((x-6,y+1.7,z),(x+6,y+1.7,z)),INK,3.3)
    line((row["hip"],row["shoulder"]),NAVY,19)
    disk(row["shoulder"],10,BLUE)
    disk(row["head"],9.8,SKIN,edge=INK)
    hx,hy,hz=row["head"]
    px,py=xy(row["head"])
    hr=10*scale
    d.arc((px-hr,py-hr,px+hr,py+hr),186,348,fill=INK,width=round(3*scale))
    look=max(-2.4,min(2.4,(bx-hx)/10))
    for sign in (-1,1):
        disk((hx+sign*3.3+look,hy-1,hz+2),.75,INK)
    d.arc((px-4*scale,py-1*scale,px+4*scale,py+6*scale),33,145,fill=ORANGE,width=2)

    # Far/idle arms go below the object; contact palms are painted against its edge.
    for side,data in row["limbs"].items():
        line((row["shoulder"],data["shoulder"],data["elbow"],data["palm"]),BLUE,5)
        if side not in b["palm_contacts"]:
            disk(data["palm"],2.2,SKIN)
    sprite = art.rotate(-math.degrees(b["rotation_rad"]),resample=Image.Resampling.BICUBIC)
    # Source art includes a small transparent border. Match the useful circle to the track radius.
    size_ball = round(2*rx*scale*192/184),round(2*ry*scale*192/184)
    sprite = sprite.resize(size_ball,Image.Resampling.LANCZOS)
    x,y = xy(b["center"])
    image.alpha_composite(sprite,(round(x-sprite.width/2),round(y-sprite.height/2)))
    for side in b["palm_contacts"]:
        disk(row["limbs"][side]["palm"],2.3,SKIN)
    if row["count"] is not None:
        d.rounded_rectangle((size[0]-51,16,size[0]-14,50),8,fill="#e0d0b5")
        d.text((size[0]-37,27),str(row["count"]),fill=INK)
    d.text((12,13),f"{row['t']:.2f} s",fill=INK)
    return image.convert("RGB")


def write_gif(path,frames,loop):
    palette = frames[0].quantize(colors=88)
    images = [f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    options = {"loop":0} if loop else {}
    images[0].save(path,save_all=True,append_images=images[1:],duration=1000//FPS,
                   optimize=False,disposal=1,**options)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def quantize(value):
    if isinstance(value,float):
        return round(value,6)
    if isinstance(value,(tuple,list)):
        return [quantize(x) for x in value]
    if isinstance(value,dict):
        return {k:quantize(v) for k,v in value.items()}
    return value


def rebuild(out):
    loop = [sample(i/FPS,True) for i in range(91)]
    full = [sample(i/FPS,False) for i in range(round(FULL_TIME*FPS)+1)]
    verify(loop)
    verify(full)
    assert math.dist(loop[0]["ball"]["center"],loop[-1]["ball"]["center"])<1e-8
    assert loop[0]["hip"]==loop[-1]["hip"]
    assert loop[0]["count"]==loop[-1]["count"]
    assert quantize(loop[0]["limbs"])==quantize(loop[-1]["limbs"])
    assert full[-1]["ball"]["palm_contacts"]==("left","right")
    assert abs(compression(LOAD,IMPACT_V,1.5)-1.5)<1e-10
    assert abs(missed_ball(ROLL_START)[0]-ROLL_X)<1e-8
    out.mkdir(parents=True,exist_ok=True)

    art,shadow = ball_art(),shadow_art()
    art.save(out/"bouncing-ball-prop.png",compress_level=9)
    shadow.save(out/"bouncing-ball-shadow.png",compress_level=9)
    write_gif(out/"bouncing-ball-in-place.gif",[render(f,True,art,shadow) for f in loop[:-1]],True)
    write_gif(out/"bouncing-ball-full-travel.gif",[render(f,False,art,shadow) for f in full[:-1]],False)
    frame_times = ((0.10,True),(FALL+LOAD,True),(CATCH,True),(BEAT+0.7,True),
                   (ROLL_START+.4,False),(PICKUP+.12,False))
    width,height = (330,330)
    sheet = Image.new("RGB",(width*2,height*3),PAPER)
    for i,(t,stationary) in enumerate(frame_times):
        cell = render(sample(t,stationary),stationary,art,shadow)
        cell.thumbnail((width,height),Image.Resampling.LANCZOS)
        sheet.paste(cell,((i%2)*width+(width-cell.width)//2,(i//2)*height+(height-cell.height)//2))
    sheet.save(out/"bouncing-ball-contact-keyposes.png",compress_level=9)

    summary = quantize({
        "baseline_commit":"d51df2e","unit":"cm, s, rad","fps":FPS,
        "axes":"x across the frame; y up; z toward the camera",
        "rider_reference_height_cm":140,"ball_diameter_cm":2*RADIUS,
        "restitution":REST,"gravity_cm_s2":G,"nominal_squash_cm":1.5,
        "beat_s":BEAT,"first_impact_s":FALL,"maximum_compression_s":FALL+LOAD,
        "first_rebound_s":LIFT,"catch_s":CATCH,
        "roll_start_s":ROLL_START,"roll_stop_s":ROLL_STOP,"pickup_s":PICKUP,
        "in_place_duration_s":4*BEAT,"full_duration_s":FULL_TIME,
        "artifacts":[{"file":p.name,"sha256":digest(p)} for p in sorted(out.iterdir()) if p.suffix in {".gif",".png"}],
    })
    with (out/"bouncing-ball-motion.json").open("w",encoding="utf-8",newline="\n") as stream:
        stream.write('{"parameters":'+json.dumps(summary,ensure_ascii=False,indent=2))
        for name,keys in (("in_place",loop),("travel",full)):
            stream.write(',\n"'+name+'":[\n')
            stream.write(',\n'.join(json.dumps(quantize(row),ensure_ascii=False) for row in keys))
            stream.write("\n]")
        stream.write("\n}\n")
    print(f"接触检查通过：原地 {len(loop)} 个采样，完整轨迹 {len(full)} 个采样。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=HERE)
    rebuild(parser.parse_args().out)
