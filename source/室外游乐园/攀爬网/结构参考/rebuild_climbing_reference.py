#!/usr/bin/env python3
"""Build a three-quarter contact reference for the padded climbing net."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
HEIGHT = 184
WIDTH = 140
CELL = 28
SETBACK = 0.25
HEAD_HEIGHT = 19
INK = "#334b57"
PAPER = "#f6eddb"
TEAL = "#5c9b90"
BLUE = "#608db5"
DARK_BLUE = "#315771"
CREAM = "#f7e5ac"
ORANGE = "#d39874"
SKIN = "#d9a681"

# Local x is left to right across the net; y is vertical; z faces the child.
POSES = (
    {
        "id": "entry", "hip": (-5, 68, 15), "shoulders": (-5, 104, 10),
        "hands": ((-28,112),(28,112)), "feet": ((-25,0,34),(20,0,35)),
    },
    {
        "id": "weight_shift", "hip": (6, 72, 8), "shoulders": (3, 108, -3),
        "hands": ((-28,140),(28,112)), "feet": ((-20,0,23),(28,28,-7)),
    },
    {
        "id": "climb", "hip": (-4, 89, 1), "shoulders": (-2, 133, -12),
        "hands": ((-28,140),(28,168)), "feet": ((-28,56,-14),(28,28,-7)),
    },
    {
        "id": "step_down", "hip": (4, 74, 10), "shoulders": (5, 110, -4),
        "hands": ((-28,112),(28,140)), "feet": ((-28,28,-7),(19,0,23)),
    },
)


def net(x, y):
    return x, y, -SETBACK * y


def add(point, offset):
    return tuple(a + b for a, b in zip(point, offset))


def joint(start, end, proximal, distal, bias):
    direction = tuple(b-a for a,b in zip(start,end))
    distance = math.sqrt(sum(x*x for x in direction))
    if not abs(proximal-distal) < distance < proximal+distal:
        raise ValueError(f"Unreachable contact {start} to {end}: {distance:.2f} cm")
    axis = tuple(x/distance for x in direction)
    toward = sum(a*b for a,b in zip(bias,axis))
    plane = tuple(a-toward*b for a,b in zip(bias,axis))
    norm = math.sqrt(sum(x*x for x in plane))
    reach = (proximal**2-distal**2+distance**2)/(2*distance)
    height = math.sqrt(proximal**2-reach**2)
    return tuple(a + b*reach + c*height/norm for a,b,c in zip(start,axis,plane))


def make_pose(spec):
    head = add(spec["shoulders"], (1,18,-2))
    result = {"id": spec["id"], "hip": spec["hip"], "shoulders": spec["shoulders"], "head": head}
    for side, sign, grip, sole in zip(("left","right"),(-1,1),spec["hands"],spec["feet"]):
        hand = net(*grip)
        shoulder = add(spec["shoulders"], (sign*12,0,0))
        hip = add(spec["hip"], (sign*8,0,0))
        ankle = add(sole, (0,6,7 if sole[1] else 0))
        elbow = joint(shoulder,hand,26,24,(sign,0,1))
        knee = joint(hip,ankle,36,35,(sign*.3,0,-1))
        assert abs(math.dist(shoulder,elbow)-26) < 1e-8
        assert abs(math.dist(elbow,hand)-24) < 1e-8
        assert abs(math.dist(hip,knee)-36) < 1e-8
        assert abs(math.dist(knee,ankle)-35) < 1e-8
        assert all(v % CELL == 0 for v in grip) and grip[1] < HEIGHT
        assert sole[1] == 0 or (sole == net(sole[0],sole[1]) and sole[1] % CELL == 0)
        result[side] = {"shoulder":shoulder,"elbow":elbow,"hand":hand,
                        "hip":hip,"knee":knee,"ankle":ankle,"sole":sole,
                        "foot_contact":"net" if sole[1] else "pad"}
    return result


def layer(pose=None, transparent=False, scale=2.53):
    size = (640, 650)
    image = Image.new("RGBA",size,(0,0,0,0) if transparent else PAPER)
    draw = ImageDraw.Draw(image)
    def px(point):
        x,y,z = point
        return (310+scale*(x+.47*z), 566-scale*(y+.22*x-.19*z))
    def line(points, color, width):
        draw.line([px(p) for p in points],fill=color,width=round(width*scale),joint="curve")
    def polygon(points, color):
        draw.polygon([px(p) for p in points],fill=color)
    def dot(point,radius,fill,outline=None):
        x,y = px(point)
        r = radius*scale
        draw.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=max(1,round(scale)))
    def bar(points, color, size):
        line(points, INK, size+1.4)
        line(points, color, size)
        for point in points:
            dot(point, size/2,color)

    polygon(((-79,-5,-60),(79,-5,-60),(79,-5,57),(-79,-5,57)),"#7dabae")
    polygon(((-79,-5,57),(79,-5,57),(79,0,57),(-79,0,57)), "#779fa5")
    polygon(((-79,0,-60),(79,0,-60),(79,0,57),(-79,0,57)),"#c5d8c6")
    for x in (-68,68):
        bar((net(x,HEIGHT),(x,0,-53)),BLUE,6)
        bar(((x,0,-53),(x,0,0)),BLUE,6)
    for x in range(-56,57,CELL):
        bar((net(x,0),net(x,HEIGHT)),"#e3cf9a",2.4)
    for y in range(0,HEIGHT,CELL):
        bar((net(-68,y),net(68,y)),CREAM,2.7)
        for x in range(-56,57,CELL):
            dot(net(x,y),1.6,TEAL)
    for x in (-68,68):
        bar((net(x,0),net(x,HEIGHT)),TEAL,7)
    bar((net(-68,HEIGHT),net(68,HEIGHT)),BLUE,8)
    for x,color in ((-54,CREAM),(49,ORANGE),(57,CREAM)):
        dot(add(net(x,HEIGHT),(0,-1,3)),4,color)

    if pose is None:
        return image
    joints = []
    for side, color in (("left","#557991"),("right",DARK_BLUE)):
        part = pose[side]
        line((part["hip"],part["knee"],part["ankle"]),color,7.2)
        x,y,z = part["sole"]
        polygon(((x-7,y,z),(x+7,y,z),(x+6,y+5,z+3),(x-5,y+5,z+5)),color)
        joints.extend(((part["knee"],3.8,BLUE),(part["sole"],2.7,CREAM)))
    bar((pose["hip"],pose["shoulders"]),DARK_BLUE,22)
    line((pose["shoulders"],add(pose["head"],(0,-5,0))),SKIN,7)
    dot(pose["head"],HEAD_HEIGHT/2,SKIN,INK)
    draw.arc(tuple(k+l for k,l in zip((*px(pose["head"]),)*2,(-25,-25,25,25))),180,343,fill=INK,width=8)
    for side, color in (("left","#7a9eb7"),("right",BLUE)):
        part=pose[side]
        line((part["shoulder"],part["elbow"],part["hand"]),color,6.2)
        joints.extend(((part["elbow"],2.8,CREAM),(part["hand"],3.3,SKIN)))
    for point, r, color in joints:
        dot(point,r,color,INK)
    return image


def rebuild(out):
    out.mkdir(parents=True,exist_ok=True)
    prop = out / "whale-park-climbing-frame-prop.png"
    layer(transparent=True).save(prop)
    poses = [make_pose(spec) for spec in POSES]
    hero = out / "whale-park-climbing-frame-pose.png"
    layer(poses[2]).save(hero,compress_level=9)
    collage = Image.new("RGB",(1040,1140),PAPER)
    for i, pose in enumerate(poses):
        tile = layer(pose).convert("RGB")
        tile.thumbnail((490,530), Image.Resampling.LANCZOS)
        x,y = (i%2)*520+15, (i//2)*570+28
        collage.paste(tile,(x,y))
        ImageDraw.Draw(collage).text((x+8,y+8),str(i+1),fill=INK)
    sheet = out / "whale-park-climbing-frame-contact.png"
    collage.save(sheet,compress_level=9)
    shapes = {"kind":"低位倾斜攀爬网，附软垫与固定支架", "height_cm":HEIGHT,
              "width_cm":WIDTH,"net_grid_cm":CELL,"net_setback_per_height":SETBACK,
              "rider_reference_height_cm":140}
    data = {"units":"cm","axes":"x 横向，y 自软垫面向上，z 朝孩子",
            "structure":shapes, "poses":poses,
            "images":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (prop,hero,sheet)}}
    (out/"whale-park-climbing-frame-anchors.json").write_text(
        json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"
    )
    print("四个姿势的手脚触点以及前臂、小腿的不伸缩约束已校验。")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,default=HERE)
    rebuild(cli.parse_args().out)
