#!/usr/bin/env python3
"""Build the editable, silent kick-scooter contact study."""

from bisect import bisect_right
import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
FPS = 20
LOOP_TIME = 2.10
LOOP_DISTANCE = 48 * math.pi
BASE_SPEED = 56
PUSH_END = 0.72
RECOVER_END = 1.18
GLIDE_END = 1.85
PEAK_SPEED = (LOOP_DISTANCE - BASE_SPEED * 0.945) / 1.155
LOOP_SPEED = [(0, BASE_SPEED), (PUSH_END, PEAK_SPEED), (RECOVER_END, PEAK_SPEED),
              (GLIDE_END, BASE_SPEED), (LOOP_TIME, BASE_SPEED)]
FULL_SPEED = [(0, 0), (0.40, 0), (1.32, BASE_SPEED), (2.35, BASE_SPEED),
              (3.07, PEAK_SPEED), (3.53, PEAK_SPEED), (4.20, BASE_SPEED),
              (5.25, 0), (6.10, 0)]
FULL_TIME = FULL_SPEED[-1][0]
DECK_Y = 10
DECK_X = (16, 66)
DECK_WIDTH = 13
DECK_FOOT_X = 43
HANDLE_X, HANDLE_Y = 65, 84
KICK_START_X = 52
GLIDE_FOOT_X = 30
GRIP_Z = 10
WHEELS = {
    "front_left": (67, 6, -10, 6),
    "front_right": (67, 6, 10, 6),
    "rear": (12, 4, 0, 4),
}
THIGH = 38
SHIN = 35
UPPER_ARM = 24
FOREARM = 23

PAPER = "#f1eee4"
INK = "#293d48"
TEAL = "#23786c"
PALE_TEAL = "#b0dbcb"
BLUE = "#365c81"
LIGHT = "#f5f2e7"
TERRACOTTA = "#a4543a"
SUBTLE = "#697d81"


def ease(t):
    return t * t * (3 - 2 * t)


def section(t, start, stop):
    return max(0, min(1, (t - start) / (stop - start)))


def interpolate(keys, t):
    i = min(max(1, bisect_right([key[0] for key in keys], t)), len(keys) - 1)
    a, va = keys[i - 1]
    b, vb = keys[i]
    u = ease(section(t, a, b))
    return tuple(x * (1-u) + y*u for x,y in zip(va,vb))


def motion(keys, t):
    distance = 0.0
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        u = section(t, a, b)
        distance += (b - a) * (va * u + (vb - va) * (u**3 - u**4 / 2))
        if t <= b:
            return distance, va + (vb - va) * ease(u)
    return distance, keys[-1][1]


def hermite(a, b, va, vb, u, duration):
    return ((2*u**3 - 3*u*u + 1)*a + (u**3 - 2*u*u + u)*duration*va
            + (-2*u**3 + 3*u*u)*b + (u**3 - u*u)*duration*vb)


def cycle_foot(t, travelled):
    if t <= PUSH_END:
        return KICK_START_X - travelled, 0.0, "ground"
    if t < RECOVER_END:
        u = section(t, PUSH_END, RECOVER_END)
        push_distance, end_speed = motion(LOOP_SPEED, PUSH_END)
        return (hermite(KICK_START_X-push_distance, GLIDE_FOOT_X, -end_speed, 0, u, RECOVER_END-PUSH_END),
                DECK_Y*ease(u) + 7*math.sin(math.pi*u)**2, "air")
    if t <= GLIDE_END:
        return float(GLIDE_FOOT_X), DECK_Y, "deck"
    u = section(t, GLIDE_END, LOOP_TIME)
    if t == LOOP_TIME:
        return float(KICK_START_X), 0.0, "ground"
    return (hermite(GLIDE_FOOT_X, KICK_START_X, 0, -BASE_SPEED, u, LOOP_TIME-GLIDE_END),
            DECK_Y*(1-ease(u)) + 5*math.sin(math.pi*u)**2, "air")


def sequence_foot(t, travelled):
    if t <= 1.32:
        return KICK_START_X - travelled, 0.0, "ground"
    if t <= 1.80:
        u = section(t, 1.32, 1.80)
        last, _ = motion(FULL_SPEED, 1.32)
        return (hermite(KICK_START_X-last, GLIDE_FOOT_X, -BASE_SPEED, 0, u, 0.48),
                DECK_Y*ease(u) + 7*math.sin(math.pi*u)**2, "air")
    if t < 2.35:
        u = section(t, 1.80, 2.35)
        return (hermite(GLIDE_FOOT_X, KICK_START_X, 0, -BASE_SPEED, u, 0.55),
                DECK_Y*(1-ease(u)) + 5*math.sin(math.pi*u)**2, "air")
    if t <= 4.20:
        start, _ = motion(FULL_SPEED, 2.35)
        return cycle_foot(min(GLIDE_END, t-2.35), travelled-start)
    if t <= 5.25:
        return float(GLIDE_FOOT_X), DECK_Y, "deck"
    u = section(t, 5.25, 5.60)
    return GLIDE_FOOT_X+20*ease(u), DECK_Y*(1-ease(u))+4*math.sin(math.pi*u)**2, "ground" if u == 1 else "air"


def lateral_kick(t, looping):
    if looping:
        pickup = ease(section(t,PUSH_END,RECOVER_END))
        extension = ease(section(t,GLIDE_END,LOOP_TIME))
        return 14 - 11*pickup + 11*extension
    if t <= 2.35:
        pickup = ease(section(t,1.32,1.80))
        extension = ease(section(t,1.80,2.35))
        return 14 - 11*pickup + 11*extension
    if t <= 4.20:
        return lateral_kick(min(GLIDE_END,t-2.35),True)
    return 3 + 11*ease(section(t,5.25,5.60))


LOOP_HIP = [(0,(37,75)), (0.36,(38,70)), (0.72,(35,68)), (1.18,(36,76)),
            (1.85,(37,75)), (2.10,(37,75))]
FULL_HIP = [(0,(37,75)), (0.4,(37,75)), (0.88,(37,72)), (1.32,(36,69)),
            (1.80,(36,75)), (2.35,(37,75)), (2.71,(38,70)), (3.07,(35,68)),
            (3.53,(36,76)), (4.20,(37,75)), (4.82,(34,73)), (5.25,(36,74)),
            (5.65,(37,75)), (6.10,(36,76))]


def solve_joint(start, end, proximal, distal, bend):
    dx, dy, dz = (b-a for a,b in zip(start,end))
    distance = math.sqrt(dx*dx + dy*dy + dz*dz)
    if not abs(proximal-distal) < distance < proximal+distal:
        raise ValueError(f"Unreachable pose: {start}, {end}, distance={distance:.3f}")
    along = (proximal**2 - distal**2 + distance**2)/(2*distance)
    height = math.sqrt(proximal**2 - along**2)
    planar = math.hypot(dx,dy)
    return (start[0]+along*dx/distance-bend*height*dy/planar,
            start[1]+along*dy/distance+bend*height*dx/planar,
            start[2]+along*dz/distance)


def pose(t, looping):
    travelled, speed = motion(LOOP_SPEED if looping else FULL_SPEED,t)
    x, y = interpolate(LOOP_HIP if looping else FULL_HIP,t)
    kick_x, kick_y, contact = cycle_foot(t,travelled) if looping else sequence_foot(t,travelled)
    support = section(t,5.58,5.94) if not looping else 0
    support_x = DECK_FOOT_X - 12*ease(support)
    support_y = DECK_Y*(1-ease(support)) + 3*math.sin(math.pi*support)**2
    support_contact = "ground" if support == 1 else "deck" if support == 0 else "air"
    support_z = -3 - 9*ease(support)
    kick_z = lateral_kick(t,looping)

    shoulder_x = x + 12 + (75-y)*0.22
    shoulder_y = y + 34 - (75-y)*0.10
    head = (shoulder_x+4,shoulder_y+17,0)
    points = {"pelvis": (x,y,0),"shoulders":(shoulder_x,shoulder_y,0),"head":head}

    for side, z, sole_x, sole_y in (
        ("support",support_z,support_x,support_y),("kick",kick_z,kick_x,kick_y)
    ):
        hip = (x,y,9 if side == "kick" else -7)
        ankle = (sole_x-3,sole_y+6,z)
        points[f"{side}_hip"] = hip
        points[f"{side}_knee"] = solve_joint(hip,ankle,THIGH,SHIN,1)
        points[f"{side}_ankle"] = ankle
        points[f"{side}_sole"] = (sole_x,sole_y,z)
    for side, z in (("left",-GRIP_Z),("right",GRIP_Z)):
        shoulder = (shoulder_x,shoulder_y,z*0.68)
        grip = (HANDLE_X,HANDLE_Y,z)
        points[f"{side}_shoulder"] = shoulder
        points[f"{side}_elbow"] = solve_joint(shoulder,grip,UPPER_ARM,FOREARM,-1)
        points[f"{side}_grip"] = grip

    wheels = {name:{"center":(cx,r,z),"rotation_deg":math.degrees(travelled/r)}
              for name,(cx,r,z,_) in WHEELS.items()}
    return {
        "time_s": t, "world_x_cm": travelled, "speed_cm_s": speed,
        "ground_scroll_cm": -travelled, "local_points_xyz_cm":points,
        "feet":{"support":support_contact,"kick": contact}, "wheels":wheels,
    }


def validate(loop,full):
    for frames in (loop,full):
        ground_start = {}
        for frame in frames:
            p = frame["local_points_xyz_cm"]
            for leg in ("support","kick"):
                sole = p[f"{leg}_sole"]
                state = frame["feet"][leg]
                if state == "ground":
                    x = frame["world_x_cm"] + sole[0]
                    anchor = ground_start.setdefault(leg,(x,sole[2]))
                    assert abs(x-anchor[0])<1e-8 and abs(sole[1])<1e-8 and sole[2]==anchor[1], (leg,frame)
                else:
                    ground_start.pop(leg,None)
                    if state == "deck":
                        assert DECK_X[0]<sole[0]<DECK_X[1] and abs(sole[1]-DECK_Y)<1e-8, (leg,frame)
                        assert abs(sole[2])<DECK_WIDTH/2, (leg,frame)
                    else:
                        assert sole[1]>0, (leg,frame)
                assert abs(math.dist(p[f"{leg}_hip"],p[f"{leg}_knee"])-THIGH)<1e-8
                assert abs(math.dist(p[f"{leg}_knee"],p[f"{leg}_ankle"])-SHIN)<1e-8
            for side, z in (("left",-GRIP_Z),("right",GRIP_Z)):
                assert p[f"{side}_grip"] == (HANDLE_X,HANDLE_Y,z)
                assert abs(math.dist(p[f"{side}_shoulder"],p[f"{side}_elbow"])-UPPER_ARM)<1e-8
                assert abs(math.dist(p[f"{side}_elbow"],p[f"{side}_grip"])-FOREARM)<1e-8
            for name, wheel in frame["wheels"].items():
                radius = WHEELS[name][1]
                assert abs(math.radians(wheel["rotation_deg"])*radius-frame["world_x_cm"])<1e-8
                assert wheel["center"][1] == radius
    assert math.isclose(loop[-1]["world_x_cm"],LOOP_DISTANCE,abs_tol=1e-8)
    assert loop[0]["speed_cm_s"] == loop[-1]["speed_cm_s"]
    assert loop[0]["local_points_xyz_cm"] == loop[-1]["local_points_xyz_cm"]
    for name, (_,_,_,markers) in WHEELS.items():
        repeats = loop[-1]["wheels"][name]["rotation_deg"]*markers/360
        assert abs(repeats-round(repeats))<1e-8
    assert full[-1]["speed_cm_s"] == 0
    assert full[-1]["feet"] == {"support":"ground","kick":"ground"}


def render(frame, camera_follows, scale, size, offset, index=None):
    im = Image.new("RGB",size,PAPER)
    draw = ImageDraw.Draw(im)
    world_x = frame["world_x_cm"]
    camera = world_x if camera_follows else 0
    origin_y = size[1]-55

    def project(p):
        x,y,z = p
        return (offset+(x+world_x-camera+z*.45)*scale, origin_y-(y-z*.24)*scale)

    def line(points,color,width):
        draw.line([project(p) for p in points],fill=color,width=max(1,round(width*scale)),joint="curve")

    def disk(center,radius,color,outline=None):
        x,y = project(center)
        r = radius*scale
        draw.ellipse((x-r,y-r,x+r,y+r),fill=color,outline=outline,width=max(1,round(scale)))

    spacing = LOOP_DISTANCE/6
    for z in (-10,10):
        ground_y = project((0,0,z))[1]
        draw.line((0,ground_y,size[0],ground_y),fill="#b6bab1",width=1)
        for i in range(-16,55):
            if i % 2 == 0:
                line(((i*spacing-world_x,0,z),(i*spacing-world_x+6,0,z)),SUBTLE,1.3)

    def wheel(name):
        cx,r,z,markers = WHEELS[name]
        center = (cx,r,z)
        shade = "#4d6670" if z<0 else INK
        disk(center,r,shade)
        disk(center,r*.66,TEAL,outline=LIGHT)
        phase = math.radians(frame["wheels"][name]["rotation_deg"])%(2*math.pi/markers)
        for i in range(markers):
            angle = 2*math.pi*i/markers-phase
            dot = (cx+r*.43*math.cos(angle),r+r*.43*math.sin(angle),z)
            disk(dot,r*.10,"#8cf0c6")
        disk(center,r*.15,LIGHT)

    p=frame["local_points_xyz_cm"]

    def foot(name,color):
        sole = p[f"{name}_sole"]
        sx,sy,sz = sole
        line((p[f"{name}_hip"],p[f"{name}_knee"],p[f"{name}_ankle"]),color,6)
        disk(p[f"{name}_knee"],3.1,"#b9d3d4",outline=INK)
        draw.polygon([project(point) for point in (
            (sx-8,sy,sz),(sx+9,sy,sz),(sx+8,sy+3,sz),(sx-5,sy+5,sz)
        )],fill=color,outline=INK)
        if frame["feet"][name] != "air":
            line(((sx-4,sy,sz),(sx+5,sy,sz)),TERRACOTTA,1.2)

    wheel("front_left")
    foot("support","#73869a")
    line(((12,6,0),(DECK_X[0],DECK_Y,0),(DECK_X[1],DECK_Y,0),(67,16,0),(67,24,0),(HANDLE_X,HANDLE_Y,0)),TEAL,3.7)
    draw.polygon([project((x,DECK_Y,z)) for x,z in (
        (DECK_X[0],-DECK_WIDTH/2),(DECK_X[1],-DECK_WIDTH/2),
        (DECK_X[1],DECK_WIDTH/2),(DECK_X[0],DECK_WIDTH/2),
    )],fill=TEAL)
    line(((67,19,0),(67,6,10)),TEAL,2.6)
    line(((67,19,0),(67,6,-10)),TEAL,2.6)
    line(((HANDLE_X,HANDLE_Y,-GRIP_Z),(HANDLE_X,HANDLE_Y,GRIP_Z)),INK,2.4)
    wheel("rear")
    wheel("front_right")
    foot("kick",BLUE)

    line((p["left_shoulder"],p["left_elbow"],p["left_grip"]),"#738b9b",4.1)
    line((p["pelvis"],p["shoulders"]),BLUE,11)
    line((p["right_shoulder"],p["right_elbow"],p["right_grip"]),BLUE,5)
    disk(p["left_grip"],2.0,LIGHT,outline=INK)
    disk(p["right_grip"],2.4,LIGHT,outline=INK)
    hx, hy, hz = p["head"]
    line((p["shoulders"],(hx,hy-6,hz)),"#d4bd9d",4.1)
    disk(p["head"],8.5,"#d4bd9d",outline=INK)
    x,y = project(p["head"])
    r = 9.7*scale
    draw.pieslice((x-r,y-r-2,x+r,y+r-2),175,360,fill=PALE_TEAL,outline=INK,width=max(1,round(scale)))
    for name in ("kick","support"):
        disk(p[f"{name}_knee"],2.6,"#b8d7dd",outline=INK)
    disk(p["right_elbow"],2.3,"#b8d7dd",outline=INK)

    draw.rectangle((0,0,size[0],36),fill=INK)
    stage_label = f"{index}    " if index is not None else ""
    draw.text((15,12),f"{stage_label}{frame['time_s']:04.2f} s    {frame['speed_cm_s']:04.1f} cm/s",fill=LIGHT)
    return im


def save_gif(path,frames,loop):
    with_palette = [frame.quantize(colors=72,method=Image.Quantize.MEDIANCUT) for frame in frames]
    options = {"loop":0} if loop else {}
    with_palette[0].save(path,save_all=True,append_images=with_palette[1:],
                         duration=1000//FPS,disposal=1,optimize=False,**options)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rounded(value):
    if isinstance(value,float):
        return round(value,6)
    if isinstance(value,(tuple,list)):
        return [rounded(x) for x in value]
    if isinstance(value,dict):
        return {k:rounded(v) for k,v in value.items()}
    return value


def rebuild(out):
    loop = [pose(i/FPS,True) for i in range(round(LOOP_TIME*FPS)+1)]
    full = [pose(i/FPS,False) for i in range(round(FULL_TIME*FPS)+1)]
    validate(loop,full)
    out.mkdir(parents=True,exist_ok=True)
    stage = out/"kick-scooter-in-place.gif"
    travelling = out/"kick-scooter-travel.gif"
    save_gif(stage,[render(frame,True,2.25,(420,490),80) for frame in loop[:-1]],True)
    save_gif(travelling,[render(frame,False,1.32,(690,285),55) for frame in full[:-1]],False)
    key_sheet = out/"kick-scooter-contact-poses.png"
    card_size = (420,370)
    sheet = Image.new("RGB",(card_size[0]*2,card_size[1]*2),PAPER)
    for i,t in enumerate((2.35,3.05,4.50,5.95)):
        tile = render(full[round(t*FPS)],True,1.85,card_size,86,i+1)
        sheet.paste(tile,((i%2)*card_size[0],(i//2)*card_size[1]))
    sheet.save(key_sheet,compress_level=9)

    info = {
        "study_id":"kick-scooter-motion-study-v1","units":"cm, s, degrees",
        "rider_reference_height_cm":140,
        "space":"x forward, y up, z toward viewer; local root plus world_x_cm",
        "handedness":"support foot stays on the far half; the near kick foot shifts out from the deck before ground contact",
        "fps":FPS,"deck":{"x":DECK_X,"surface_y":DECK_Y,"width_cm":DECK_WIDTH},
        "grips":{"x":HANDLE_X,"y":HANDLE_Y,"z":[-GRIP_Z,GRIP_Z]},
        "structure_reference_commit":"c783640",
        "wheels":{name:{"local_center":(x,r,z),"radius_cm":r,"periodic_markers":markers}
                  for name,(x,r,z,markers) in WHEELS.items()},
        "stage_loop":{"seconds":LOOP_TIME,"world_distance_cm":LOOP_DISTANCE,"keys":loop},
        "full_travel":{"seconds":FULL_TIME,"keys":full},
        "proof_images":[{"file":p.name,"sha256":digest(p)} for p in (stage,travelling,key_sheet)],
        "verified":{
            "zero_world_sliding_during_kick_contact":True,
            "rolling_distance_matches_world_translation":True,
            "deck_contact_in_bounds":True,
            "grip_and_limb_lengths_fixed":True,
            "loop_pose_velocity_and_wheel_marker_phase_match":True,
            "finish_is_stationary_both_feet_down":True,
        },
    }
    (out/"kick-scooter-motion.json").write_text(
        json.dumps(rounded(info),ensure_ascii=False,indent=2)+"\n",encoding="utf-8"
    )
    print(f"Validated {len(loop)} loop samples and {len(full)} travel samples.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=HERE)
    rebuild(parser.parse_args().out)
