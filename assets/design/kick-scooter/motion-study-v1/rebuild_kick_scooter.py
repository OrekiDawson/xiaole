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
LOOP_TIME = 3.0
LOOP_DISTANCE = 144 * math.pi
BASE_SPEED = 129.5
PUSH_END = 0.5
RECOVER_END = 0.9
GLIDE_END = 2.4
# Each eased speed segment integrates to the mean of its two endpoints.
PEAK_SPEED = (LOOP_DISTANCE - BASE_SPEED * 1.6) / 1.4
LOOP_SPEED = [(0, BASE_SPEED), (PUSH_END, PEAK_SPEED), (RECOVER_END, PEAK_SPEED),
              (GLIDE_END, BASE_SPEED), (LOOP_TIME, BASE_SPEED)]
FULL_SPEED = [(0, 0), (PUSH_END, 135), (RECOVER_END, 135), (2.8, 123),
              (3.4, 0), (4.2, 0)]
FULL_TIME = FULL_SPEED[-1][0]
DECK_Y = 10
DECK_X = (16, 66)
DECK_WIDTH = 13
DECK_FOOT_X = 50
HANDLE_X, HANDLE_Y = 65, 84
KICK_START_X = 43
GLIDE_FOOT_X = 30
FRONT_HALF_TRACK = 6.5
SOLE_HALF_WIDTH = 3.5
GRIP_Z = 15
WHEELS = {
    "front_left": (67, 6, -FRONT_HALF_TRACK, 6),
    "front_right": (67, 6, FRONT_HALF_TRACK, 6),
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


def kick_foot(t, travelled, looping):
    keys = LOOP_SPEED if looping else FULL_SPEED
    if t <= PUSH_END:
        rise = 48*ease(section(t, 0.16, PUSH_END))
        return KICK_START_X - travelled, 0.0, 14.0, rise, "ground"
    if t < RECOVER_END:
        u = section(t, PUSH_END, RECOVER_END)
        push_distance, end_speed = motion(keys, PUSH_END)
        x = hermite(KICK_START_X-push_distance, GLIDE_FOOT_X,
                    -end_speed, 0, u, RECOVER_END-PUSH_END)
        y = DECK_Y*ease(u) + 10*math.sin(math.pi*u)**2
        # Lift the sole above the deck before crossing its near edge.
        z = 14-11*ease(section(u, 0.35, 1))
        return x, y, z, 48*(1-ease(u)), "air"
    if not looping:
        if t <= 3.4:
            return GLIDE_FOOT_X, DECK_Y, 3.0, 0.0, "deck"
        u = section(t, 3.4, 3.72)
        return GLIDE_FOOT_X+12*ease(u), DECK_Y*(1-ease(u))+8*math.sin(math.pi*u)**2, 3+11*ease(section(u, 0, .60)), 0.0, "ground" if u == 1 else "air"
    if t <= GLIDE_END:
        return GLIDE_FOOT_X, DECK_Y, 3.0, 0.0, "deck"
    if t == LOOP_TIME:
        return KICK_START_X, 0.0, 14.0, 0.0, "ground"
    u = section(t, GLIDE_END, LOOP_TIME)
    x = hermite(GLIDE_FOOT_X, KICK_START_X, 0, -BASE_SPEED, u, LOOP_TIME-GLIDE_END)
    z = 3+11*ease(section(u, 0, .60))
    return x, DECK_Y*(1-ease(u))+8*math.sin(math.pi*u)**2, z, 0.0, "air"


LOOP_HIP = [(0,(37,72,10)), (.20,(36,66,14)), (.5,(21,55,17)),
            (.60,(21,56,16)), (.72,(35,68,9)), (.9,(38,75,4)), (2.4,(38,75,3)), (3,(37,72,10))]
FULL_HIP = [(0,(37,72,10)), (.25,(36,68,13)), (.5,(32,65,15)),
            (.9,(38,75,4)), (2.8,(38,75,3)), (3.18,(34,70,-4)),
            (3.4,(34,72,-3)), (3.72,(37,72,0)), (4.08,(39,74,0)), (4.2,(39,74,0))]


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
    x, y, lean = interpolate(LOOP_HIP if looping else FULL_HIP,t)
    kick_x, kick_y, kick_z, heel_angle, contact = kick_foot(t,travelled,looping)
    support = section(t,3.74,4.08) if not looping else 0
    support_x = DECK_FOOT_X - 5*ease(support)
    support_y = DECK_Y*(1-ease(support)) + 8*math.sin(math.pi*support)**2
    support_contact = "ground" if support == 1 else "deck" if support == 0 else "air"
    support_z = -2.5 - 11.5*ease(section(support, 0, .60))

    shoulder_x = x + 34*math.sin(math.radians(lean))
    shoulder_y = y + 34*math.cos(math.radians(lean))
    head = (shoulder_x+4,shoulder_y+17,0)
    points = {"pelvis": (x,y,0),"shoulders":(shoulder_x,shoulder_y,0),"head":head}

    for side, z, sole_x, sole_y in (
        ("support",support_z,support_x,support_y),("kick",kick_z,kick_x,kick_y)
    ):
        hip = (x,y,9 if side == "kick" else -7)
        angle = math.radians(heel_angle) if side == "kick" else 0
        # Rotate about the forward contact point, preserving the planted toe.
        ankle = (sole_x+8-11*math.cos(angle)+6*math.sin(angle),
                 sole_y+11*math.sin(angle)+6*math.cos(angle),z)
        points[f"{side}_toe"] = (sole_x+8,sole_y,z)
        points[f"{side}_heel"] = (sole_x+8-16*math.cos(angle),sole_y+16*math.sin(angle),z)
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

    speed_lag = (motion(LOOP_SPEED, (t-.10)%LOOP_TIME)[1] if looping
                 else motion(FULL_SPEED, max(0,t-.10))[1])
    lag = max(-1,min(1,(speed-speed_lag)/14))
    points["hair_tip"] = (head[0]-6-3*lag,head[1]+3,1)
    points["hem_tip"] = (x-6-2*lag,y-5,2)

    wheels = {name:{"center":(cx,r,z),"rotation_deg":math.degrees(travelled/r)}
              for name,(cx,r,z,_) in WHEELS.items()}
    return {
        "time_s": t, "world_x_cm": travelled, "speed_cm_s": speed,
        "ground_scroll_cm": -travelled, "local_points_xyz_cm":points,
        "feet":{"support":support_contact,"kick": contact}, "wheels":wheels,
        "torso_lean_deg":lean, "expression": "focused" if t <= PUSH_END else
                  "relaxed" if not looping and t >= 2.8 else "happy",
    }


def validate(loop,full):
    for frames in (loop,full):
        ground_start = {}
        for frame in frames:
            p = frame["local_points_xyz_cm"]
            for leg in ("support","kick"):
                sole = p[f"{leg}_sole"]
                state = frame["feet"][leg]
                heel, toe = p[f"{leg}_heel"], p[f"{leg}_toe"]
                if (heel[0] < DECK_X[1] and toe[0] > DECK_X[0]
                        and abs(sole[2]) < DECK_WIDTH/2 + SOLE_HALF_WIDTH):
                    assert min(heel[1], toe[1]) >= DECK_Y-1e-8, (leg,frame)
                if state == "ground":
                    # Maintain lateral clearance from the near wheel centers.
                    assert abs(sole[2])-SOLE_HALF_WIDTH > FRONT_HALF_TRACK
                if state == "ground":
                    x = frame["world_x_cm"] + sole[0]
                    anchor = ground_start.setdefault(leg,(x,sole[2]))
                    assert abs(x-anchor[0])<1e-8 and abs(sole[1])<1e-8 and sole[2]==anchor[1], (leg,frame)
                else:
                    ground_start.pop(leg,None)
                    if state == "deck":
                        assert DECK_X[0]<=p[f"{leg}_heel"][0] and p[f"{leg}_toe"][0]<=DECK_X[1]
                        assert abs(sole[1]-DECK_Y)<1e-8, (leg,frame)
                        assert abs(sole[2])+SOLE_HALF_WIDTH<=DECK_WIDTH/2, (leg,frame)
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
    assert abs(loop[-1]["wheels"]["front_left"]["rotation_deg"]/360-12)<1e-8
    assert abs(loop[-1]["wheels"]["rear"]["rotation_deg"]/360-18)<1e-8
    assert WHEELS["front_right"][2]-WHEELS["front_left"][2]==13
    assert full[-2]["feet"] == {"support":"ground","kick":"ground"}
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
        sz = p[f"{name}_sole"][2]
        line((p[f"{name}_hip"],p[f"{name}_knee"],p[f"{name}_ankle"]),color,6)
        disk(p[f"{name}_knee"],3.1,"#b9d3d4",outline=INK)
        heel, toe = p[f"{name}_heel"], p[f"{name}_toe"]
        draw.polygon([project(point) for point in (
            heel,toe,(toe[0]-1,toe[1]+3,sz),(heel[0]+2,heel[1]+5,sz)
        )],fill=color,outline=INK)
        if frame["feet"][name] == "ground":
            disk(toe,1.1,TERRACOTTA)
        elif frame["feet"][name] == "deck":
            line((heel,toe),TERRACOTTA,.8)

    wheel("front_left")
    foot("support","#73869a")
    line(((12,6,0),(DECK_X[0],DECK_Y,0),(DECK_X[1],DECK_Y,0),(67,16,0),(67,24,0),(HANDLE_X,HANDLE_Y,0)),TEAL,3.7)
    draw.polygon([project((x,DECK_Y,z)) for x,z in (
        (DECK_X[0],-DECK_WIDTH/2),(DECK_X[1],-DECK_WIDTH/2),
        (DECK_X[1],DECK_WIDTH/2),(DECK_X[0],DECK_WIDTH/2),
    )],fill=TEAL)
    line(((67,19,0),(67,6,FRONT_HALF_TRACK)),TEAL,2.6)
    line(((67,19,0),(67,6,-FRONT_HALF_TRACK)),TEAL,2.6)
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
    line(((hx-5,hy+4,hz),p["hair_tip"]),INK,1.5)
    line(((p["pelvis"][0]-2,p["pelvis"][1],1),p["hem_tip"]),BLUE,2.0)
    if frame["expression"] == "happy":
        draw.arc((x+2*scale,y,x+7*scale,y+4*scale),16,138,fill=INK,width=max(1,round(scale/2)))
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
    # Check between display frames as well as at the exported 20 fps samples.
    validate([pose(i/200,True) for i in range(round(LOOP_TIME*200)+1)],
             [pose(i/200,False) for i in range(round(FULL_TIME*200)+1)])
    out.mkdir(parents=True,exist_ok=True)
    stage = out/"kick-scooter-in-place.gif"
    travelling = out/"kick-scooter-travel.gif"
    save_gif(stage,[render(frame,True,2.25,(420,490),80) for frame in loop[:-1]],True)
    save_gif(travelling,[render(frame,False,1.12,(790,265),42) for frame in full[:-1]],False)
    key_sheet = out/"kick-scooter-contact-poses.png"
    card_size = (420,370)
    sheet = Image.new("RGB",(card_size[0]*2,card_size[1]*2),PAPER)
    for i,t in enumerate((0,.45,2.10,4.10)):
        tile = render(full[round(t*FPS)],True,1.85,card_size,86,i+1)
        sheet.paste(tile,((i%2)*card_size[0],(i//2)*card_size[1]))
    sheet.save(key_sheet,compress_level=9)

    info = {
        "study_id":"kick-scooter-motion-study-v2","units":"cm, s, degrees",
        "rider_reference_height_cm":140,
        "space":"x forward, y up, z toward viewer; local root plus world_x_cm",
        "handedness":"support foot stays on the far half; the near kick foot shifts out from the deck before ground contact",
        "fps":FPS,"deck":{"x":DECK_X,"surface_y":DECK_Y,"width_cm":DECK_WIDTH,"sole_width_cm":2*SOLE_HALF_WIDTH},
        "grips":{"x":HANDLE_X,"y":HANDLE_Y,"z":[-GRIP_Z,GRIP_Z]},
        "structure_reference_commit":"c783640",
        "front_axle_track_cm":2*FRONT_HALF_TRACK,
        "phase_seconds":{"push_end":PUSH_END,"recover_end":RECOVER_END,
                         "loop_glide_end":GLIDE_END,"travel_brake":[2.8,3.4],
                         "travel_feet_down":[3.72,4.08]},
        "wheels":{name:{"local_center":(x,r,z),"radius_cm":r,"periodic_markers":markers}
                  for name,(x,r,z,markers) in WHEELS.items()},
        "stage_loop":{"seconds":LOOP_TIME,"world_distance_cm":LOOP_DISTANCE,"keys":loop},
        "full_travel":{"seconds":FULL_TIME,"keys":full},
        "proof_images":[{"file":p.name,"sha256":digest(p)} for p in (stage,travelling,key_sheet)],
        "verified":{
            "zero_world_sliding_during_kick_contact":True,
            "rolling_distance_matches_world_translation":True,
            "deck_contact_in_bounds":True,
            "sole_clears_deck_during_pickup_and_placement":True,
            "contact_checked_at_hz":200,
            "grip_and_limb_lengths_fixed":True,
            "loop_pose_velocity_and_wheel_marker_phase_match":True,
            "finish_is_stationary_both_feet_down":True,
        },
    }
    (out/"kick-scooter-motion.json").write_text(
        json.dumps(rounded(info),ensure_ascii=False,indent=2)+"\n",encoding="utf-8"
    )
    print(f"运动检查通过：{len(loop)} 个循环采样、{len(full)} 个完整位移采样；接触按 200 Hz 核对。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=HERE)
    rebuild(parser.parse_args().out)
