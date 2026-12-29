"""Raster pose studies using cutouts from the project's spring uniform painting."""

from dataclasses import dataclass
from functools import lru_cache
from math import atan2, cos, degrees, hypot, radians
from pathlib import Path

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
    in_front: bool = False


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
    return a[0] + b[0], a[1] + b[1]


def sub(a, b):
    return a[0] - b[0], a[1] - b[1]


def scale(v, s):
    return v[0] * s, v[1] * s


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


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
    return Image.new("RGBA", (W * S, H * S))


@lru_cache
def texture(w, h):
    rng = np.random.default_rng(w * 391 + h)
    xs = np.linspace(-1, 1, w)[None, :]
    ys = np.linspace(-1, 1, h)[:, None]
    layers = np.zeros((h, w), np.float32)
    for divisor, amount in [(3, 1.7), (10, 3.4), (29, 3.7), (97, 1.8)]:
        noise = rng.integers(
            0, 255, (max(h // divisor, 2), max(w // divisor, 2)), dtype=np.uint8
        )
        layer = Image.fromarray(noise).resize((w, h), Image.Resampling.BICUBIC)
        layers += (np.asarray(layer, dtype=np.float32) - 127) * (amount / 64)
    layers += rng.normal(0, 1, (h, w))
    return layers + 7 * np.sin(xs * 2.8 - ys * 0.9) - 5 * xs * ys


def patch(canvas, points, color, amount=1, roundness=0.26):
    margin = 2
    screen = [px(p) for p in points]
    x = max(0, min(p[0] for p in screen) - margin)
    y = max(0, min(p[1] for p in screen) - margin)
    r = min(W * S, max(p[0] for p in screen) + margin)
    b = min(H * S, max(p[1] for p in screen) + margin)
    if r <= x or b <= y:
        return
    local = [(a - x, v - y) for a, v in screen]
    m = Image.new("L", (r - x, b - y))
    spline = aggdraw.Path()
    spline.moveto(*lerp(local[-1], local[0], 1 - roundness))
    for k, p in enumerate(local):
        exit_at = lerp(p, local[(k + 1) % len(local)], roundness)
        entry_at = lerp(p, local[k - 1], roundness)
        spline.lineto(*entry_at)
        spline.curveto(*lerp(entry_at, p, 2 / 3), *lerp(exit_at, p, 2 / 3), *exit_at)
    spline.close()
    dc = aggdraw.Draw(m)
    dc.path(spline, aggdraw.Brush(255))
    dc.flush()
    fibers = texture(r - x, b - y)
    data = np.clip(np.array(color)[None, None, :] + fibers[:, :, None] * amount, 0, 255)
    layer = Image.fromarray(data.astype("uint8")).convert("RGBA")
    layer.putalpha(m)
    canvas.alpha_composite(layer, (x, y))


def ink(canvas, points, color, width=1.25):
    draw = ImageDraw.Draw(canvas)
    draw.line(
        [px(p) for p in points],
        fill=color,
        width=max(1, round(width * S)),
        joint="curve",
    )


def ribbon(canvas, points, widths, color, amount=1):
    normals = []
    for k, point in enumerate(points):
        before = unit(sub(point, points[max(0, k - 1)]))
        after = unit(sub(points[min(len(points) - 1, k + 1)], point))
        along = unit(add(before, after))
        if hypot(*along) < 0.05:
            along = after if k != len(points) - 1 else before
        normals.append(normal(along))
    a = [add(p, scale(n, w)) for p, n, w in zip(points, normals, widths)]
    b = [add(p, scale(n, -w)) for p, n, w in zip(points, normals, widths)]
    patch(canvas, a + b[::-1], color, amount)
    return a, b


def sampled(source, points):
    # The tracing coordinates refer to a 500 × 750 inspection copy.
    spline = aggdraw.Path()
    factor = source.width / 500
    spline.moveto(*scale(lerp(points[-1], points[0], 0.72), factor))
    for k, p in enumerate(points):
        start = lerp(p, points[k - 1], 0.25)
        end = lerp(p, points[(k + 1) % len(points)], 0.25)
        spline.lineto(*scale(start, factor))
        spline.curveto(
            *scale(lerp(start, p, 2 / 3), factor),
            *scale(lerp(end, p, 2 / 3), factor),
            *scale(end, factor),
        )
    spline.close()
    mask = Image.new("L", source.size)
    dc = aggdraw.Draw(mask)
    dc.path(spline, aggdraw.Brush(255))
    dc.flush()
    image = source.copy()
    image.putalpha(mask)
    return image


@lru_cache
def uniform_parts(root):
    source = Image.open(Path(root) / "source/小乐的衣柜/校园校服/春秋校服正视-01.png").convert("RGBA")
    head = sampled(
        source,
        [
            (168, 110),
            (173, 83),
            (191, 65),
            (211, 53),
            (226, 48),
            (241, 52),
            (257, 47),
            (265, 60),
            (280, 67),
            (292, 86),
            (297, 106),
            (289, 119),
            (290, 126),
            (290, 137),
            (282, 148),
            (269, 152),
            (260, 163),
            (251, 175),
            (251, 189),
            (228, 201),
            (214, 190),
            (215, 173),
            (201, 165),
            (192, 154),
            (183, 148),
            (182, 136),
            (186, 130),
            (174, 123),
        ],
    )
    torso = sampled(
        source,
        [
            (229, 182),
            (246, 173),
            (262, 174),
            (277, 182),
            (292, 193),
            (312, 209),
            (303, 233),
            (291, 260),
            (302, 313),
            (314, 362),
            (307, 389),
            (294, 409),
            (270, 414),
            (224, 412),
            (190, 409),
            (169, 400),
            (171, 377),
            (173, 323),
            (176, 278),
            (173, 247),
            (177, 221),
            (191, 208),
            (200, 195),
            (214, 187),
        ],
    )
    foot_front = sampled(
        source,
        [
            (282, 638),
            (286, 632),
            (313, 638),
            (321, 645),
            (327, 649),
            (330, 660),
            (333, 678),
            (337, 694),
            (340, 709),
            (334, 720),
            (312, 723),
            (284, 716),
            (278, 705),
            (283, 690),
            (282, 677),
            (280, 663),
        ],
    )
    foot_angle = sampled(
        source,
        [
            (202, 628),
            (228, 630),
            (238, 644),
            (241, 654),
            (240, 661),
            (243, 672),
            (246, 687),
            (237, 698),
            (213, 700),
            (195, 699),
            (170, 704),
            (147, 701),
            (140, 695),
            (142, 682),
            (151, 670),
            (171, 662),
            (186, 648),
            (199, 644),
        ],
    )
    side_source = Image.open(Path(root) / "source/小乐的衣柜/校园校服/夏季校服侧背-03.png").convert("RGBA")
    side_head = sampled(
        side_source,
        [
            (176, 113),
            (191, 99),
            (214, 87),
            (234, 83),
            (248, 79),
            (263, 83),
            (273, 78),
            (290, 92),
            (299, 108),
            (302, 129),
            (293, 150),
            (283, 167),
            (272, 183),
            (263, 188),
            (262, 194),
            (255, 198),
            (231, 207),
            (218, 215),
            (213, 197),
            (201, 193),
            (188, 185),
            (185, 177),
            (181, 169),
            (184, 158),
            (187, 150),
            (184, 142),
            (176, 133),
        ],
    )
    return head, torso, foot_front, foot_angle, side_head


def paste_cutout(
    canvas, source, src_pin, dst_pin, sx, sy, angle=0, mirror=False, yaw=0
):
    box = source.getbbox()
    cut = source.crop(box)
    factor = source.width / 500
    ax = src_pin[0] * factor - box[0]
    ay = src_pin[1] * factor - box[1]
    if mirror:
        cut = ImageOps.mirror(cut)
        ax = cut.width - ax
    rw, rh = round(cut.width / factor * sx * S), round(cut.height / factor * sy * S)
    if yaw:
        # The jacket's front moves toward the farther contour when the chest turns.
        original_seam = round(cut.width * (0.42 if not mirror else 0.58))
        exposed_seam = round(rw * (0.44 + yaw / 195))
        exposed_seam = max(4, min(rw - 4, exposed_seam))
        resized = Image.new("RGBA", (rw, rh))
        pieces = [
            ((0, 0, original_seam, cut.height), exposed_seam, 0),
            (
                (original_seam, 0, cut.width, cut.height),
                rw - exposed_seam,
                exposed_seam,
            ),
        ]
        for box, width, x in pieces:
            band = cut.crop(box).resize((width, rh), Image.Resampling.LANCZOS)
            resized.paste(band, (x, 0))
    else:
        resized = cut.resize((rw, rh), Image.Resampling.LANCZOS)
    ax *= rw / cut.width
    ay *= rh / cut.height
    extent = int(max(rw, rh) * 2.7 + 4)
    start = extent // 2
    around = Image.new("RGBA", (extent, extent))
    around.paste(resized, (round(start - ax), round(start - ay)))
    if angle:
        around = around.rotate(
            angle, resample=Image.Resampling.BICUBIC, center=(start, start)
        )
    x, y = px(dst_pin)
    canvas.alpha_composite(around, (x - start, y - start))


def hand(canvas, arm, side):
    wrist = arm.wrist
    forward = unit(arm.fingers or sub(wrist, arm.elbow))
    across = scale(normal(forward), side)

    def p(x, y):
        return add(wrist, add(scale(forward, y), scale(across, x)))

    if arm.palm == "fist":
        patch(
            canvas,
            [p(-7, -2), p(-9, 7), p(-6, 14), p(1, 16), p(7, 15), p(9, 9), p(7, 0)],
            SKIN,
            0.9,
        )
        ink(canvas, [p(7, 7), p(4, 5), p(0, 6), p(-1, 10)], (165, 95, 69, 170), 0.8)
        return
    width = {"edge": 0.72, "spread": 1.33}.get(arm.palm, 1)

    def q(x, y):
        return p(x * width, y)

    patch(
        canvas,
        [
            q(-5, -3),
            q(-8, 7),
            q(-8, 14),
            q(-6, 20),
            q(-4, 20),
            q(-4, 25),
            q(-1, 26),
            q(1, 23),
            q(3, 23),
            q(4, 20),
            q(5, 16),
            q(8, 15),
            q(10, 11),
            q(9, 9),
            q(6, 10),
            q(5, 4),
            q(5, -2),
        ],
        SKIN,
        0.85,
        0.19,
    )
    if arm.palm in ("palm", "spread"):
        ink(canvas, [q(-4, 9), q(-2, 8), q(2, 10), q(3, 13)], (165, 95, 69, 162), 0.75)
    ink(canvas, [q(-3, 20), q(-3, 15)], (158, 92, 68, 152), 0.64)
    ink(canvas, [q(0, 22), q(0, 16)], (158, 92, 68, 156), 0.64)


def sleeve(canvas, shoulder, arm, side, far=False):
    elbow, wrist = arm.elbow, arm.wrist
    shoulder = sub(shoulder, scale(unit(sub(elbow, shoulder)), 11))
    junction = lerp(shoulder, elbow, 0.58)
    bend = lerp(elbow, wrist, 0.32)
    finished = lerp(elbow, wrist, 0.89)
    shadow = tuple(c - (11 if far else 2) for c in BLUE)
    a, b = ribbon(
        canvas,
        [shoulder, junction, elbow, bend, finished, wrist],
        [17.5, 17.7, 15.5, 14, 11.5, 9.3],
        shadow,
        1.38,
    )
    outside, inside = (a, b) if dot(sub(a[1], b[1]), (side, 0)) > 0 else (b, a)
    patch(
        canvas,
        [
            outside[0],
            outside[1],
            outside[2],
            lerp(elbow, inside[2], 0.2),
            lerp(junction, inside[1], 0.65),
            lerp(shoulder, inside[0], 0.95),
        ],
        CREAM if not far else (216, 212, 197),
        0.85,
    )
    patch(
        canvas,
        [
            inside[1],
            inside[2],
            inside[3],
            inside[4],
            lerp(finished, outside[4], 0.22),
            lerp(bend, inside[3], 0.3),
            lerp(elbow, inside[2], 0.3),
        ],
        tuple(c - 23 for c in shadow),
        0.91,
    )
    ink(
        canvas,
        [
            lerp(elbow, bend, 0.35),
            lerp(inside[3], bend, 0.42),
            lerp(bend, inside[3], 0.3),
        ],
        (68, 108, 140, 125),
        1.15,
    )
    cuff_axis = unit(sub(wrist, elbow))
    cuff_normal = normal(cuff_axis)
    ribbon(canvas, [sub(wrist, scale(cuff_axis, 13)), wrist], [11.7, 9.5], CUFF, 0.97)
    for i in [-7, -3, 1, 5]:
        ink(
            canvas,
            [
                add(sub(wrist, scale(cuff_axis, 11)), scale(cuff_normal, i)),
                add(sub(wrist, scale(cuff_axis, 2)), scale(cuff_normal, i * 0.83)),
            ],
            (103, 133, 155, 113),
            0.65,
        )
    hand(canvas, arm, side)


def paint_foot(canvas, leg, side, front, side_shoe, grounded, yaw):
    shoe = front if leg.foot == "front" else side_shoe
    pin = (301, 647) if shoe is front else (218, 642)
    mirror = side == RIGHT if shoe is front else side == LEFT
    angle = {
        "point": 36,
        "rise": 27,
        "toe": 31,
        "heel": -22,
        "air": 8,
        "back": -72,
        "kick": -24,
    }.get(leg.foot, 0)
    if leg.foot == "kick":
        direction = sub(leg.ankle, leg.knee)
        mirror = direction[0] > 0
        angle += degrees(atan2(direction[1], abs(direction[0])))
    elif leg.foot in ("turn", "rise", "lead", "rear"):
        mirror = yaw > 0
    if mirror:
        angle = -angle
    foot = empty()
    paste_cutout(foot, shoe, pin, leg.ankle, 0.66, 0.65, angle, mirror)
    bounds = foot.getbbox()
    if not bounds:
        return leg, None
    x0, y0, x1, y1 = bounds
    adjustable = leg.foot in ("toe", "point", "heel", "rise") and leg.ankle[1] >= 490
    planted = (
        leg.foot in ("plant", "front", "turn", "lead", "rear") and leg.ankle[1] >= 515
    )
    dy = 0
    contact = None
    if grounded and (adjustable or planted):
        target = FLOOR - 9 if leg.foot == "rear" else FLOOR
        dy = round(target * S - y1)
        sole = foot.getchannel("A").crop((x0, y1 - 5, x1, y1)).getbbox()
        contact = (((x0 + (sole[0] + sole[2]) / 2) / S - ORIGIN), target)
    canvas.alpha_composite(foot.crop(bounds), (x0, y0 + dy))
    return Leg(leg.knee, add(leg.ankle, (0, dy / S)), leg.foot), contact


def pants(canvas, hip, leg, side, far=False):
    ankle = leg.ankle
    distal = lerp(leg.knee, ankle, 0.9)
    knee = leg.knee
    thigh = lerp(hip, knee, 0.46)
    shin = lerp(knee, distal, 0.45)
    rgb = tuple(v - 6 if far else v for v in NAVY)
    a, b = ribbon(
        canvas, [hip, thigh, knee, shin, distal], [22, 22, 17, 15.5, 12], rgb, 1.35
    )
    outside, inside = (a, b) if dot(sub(a[1], b[1]), (side, 0)) > 0 else (b, a)
    patch(
        canvas,
        [
            inside[0],
            inside[1],
            inside[2],
            inside[3],
            inside[4],
            lerp(distal, outside[4], 0.2),
            lerp(shin, inside[3], 0.45),
            lerp(knee, inside[2], 0.56),
            lerp(thigh, inside[1], 0.15),
        ],
        (37, 51, 75),
        1.2,
    )
    stripe = [
        lerp(p, center, 0.22)
        for p, center in zip(outside, [hip, thigh, knee, shin, distal])
    ]
    ribbon(canvas, stripe, [2.2, 2.5, 2, 1.9, 1.5], STRIPE, 0.82)
    along = unit(sub(distal, shin))
    ribbon(
        canvas,
        [sub(distal, scale(along, 8)), add(distal, scale(along, 3))],
        [12.4, 11.2],
        (49, 71, 97),
        1,
    )
    ink(
        canvas,
        [lerp(knee, shin, 0.27), lerp(inside[2], knee, 0.77), lerp(thigh, knee, 0.85)],
        (89, 106, 131, 111),
        1.25,
    )


def render(root, pose):
    head, torso, front_foot, side_foot, side_head = uniform_parts(root)
    canvas = empty()
    contacts = []
    across, down = transform(pose)
    far_side = LEFT if pose.yaw > 0 else RIGHT
    width = cos(radians(abs(pose.yaw))) * 0.38 + 0.62
    side_order = (far_side, -far_side)

    def is_near_leg(side):
        return pose.legs[0 if side == RIGHT else 1].in_front

    for side in sorted(side_order, key=is_near_leg):
        n = 0 if side == RIGHT else 1
        hip = add(pose.hips, scale(across, side * 21 * width))
        leg, contact = paint_foot(
            canvas, pose.legs[n], side, front_foot, side_foot, pose.grounded, pose.yaw
        )
        pants(canvas, hip, leg, side, side == far_side and pose.yaw != 0)
        if contact:
            contacts.append(contact)
    for side in side_order:
        arm = pose.arms[0 if side == RIGHT else 1]
        if not arm.in_front:
            shoulder = add(pose.shoulder, scale(across, side * 46 * width))
            sleeve(canvas, shoulder, arm, side, side == far_side and pose.yaw != 0)
    angle = degrees(atan2(down[0], down[1]))
    torso_height = hypot(*sub(pose.hips, pose.shoulder))
    paste_cutout(
        canvas,
        torso,
        (233, 218),
        pose.shoulder,
        0.78 * width,
        torso_height / 185,
        angle,
        pose.yaw < 0,
        pose.yaw,
    )
    head_pin = add(pose.shoulder, scale(down, -25))
    if pose.gaze == "down":
        head_pin = add(head_pin, scale(down, 15))
    head_sx = 0.78 if pose.gaze in ("front", "up", "down") else 0.75
    head_sy = 0.61 if pose.gaze == "down" else 0.76
    if pose.gaze.startswith("profile"):
        paste_cutout(
            canvas,
            side_head,
            (238, 198),
            head_pin,
            head_sx,
            head_sy,
            angle + pose.head_tilt,
            pose.gaze == "profile-left",
        )
    else:
        paste_cutout(
            canvas,
            head,
            (232, 184),
            head_pin,
            head_sx,
            head_sy,
            angle + pose.head_tilt,
            pose.gaze == "right",
        )
    for side in side_order:
        arm = pose.arms[0 if side == RIGHT else 1]
        if arm.in_front:
            shoulder = add(pose.shoulder, scale(across, side * 46 * width))
            sleeve(canvas, shoulder, arm, side, side == far_side and pose.yaw != 0)
    return canvas, contacts


def shadow(pose, contacts):
    im = empty()
    d = ImageDraw.Draw(im)
    points = contacts if pose.grounded else [(leg.ankle[0], FLOOR) for leg in pose.legs]
    wide, narrow = (27, 5) if pose.grounded else (28, 4)
    for x, y in points:
        d.ellipse(
            (*px((x - wide, y - narrow)), *px((x + wide, y + narrow))),
            fill=(104, 122, 139, 102 if pose.grounded else 49),
        )
    return im.filter(ImageFilter.GaussianBlur(5 * S))


@lru_cache
def paper():
    grain = texture(W * S, H * S)
    data = np.clip(np.array(PAPER)[None, None, :] + grain[:, :, None] * 0.20, 0, 255)
    return Image.fromarray(data.astype("uint8")).convert("RGBA")


def finished_plate(subject, ground):
    art = paper().copy()
    art.alpha_composite(ground)
    art.alpha_composite(subject)
    return art.convert("RGB")
