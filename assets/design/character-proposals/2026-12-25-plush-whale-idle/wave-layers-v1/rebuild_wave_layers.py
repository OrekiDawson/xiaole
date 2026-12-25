#!/usr/bin/env python3
"""补拍手袖抬起时露出的外套/背景，并拆出右袖上臂与前臂层。

来源是 layers-v1 的首版分层、待机全幅、petting-underlay-v1 的右手补层与
actions-v4 的 wave 轨道。只新增透明补层和右袖拆分层，不覆盖旧层。
补层的隐藏面由原图周边的颜色、纸纹与分层遮罩推补；这是用于后续挥手
预演的分层素材，不是新的完整动画或最终角色重绘。
"""

from __future__ import annotations

import hashlib
import json
import math
from collections import deque
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
IDLE_DIR = HERE.parent
REPO_ROOT = HERE.parents[4]
LAYERS_DIR = IDLE_DIR / "layers-v1"
UNDERLAY_DIR = IDLE_DIR / "petting-underlay-v1"
SOURCE_PATH = IDLE_DIR / "xiaojingtong-plush-whale-idle-01.png"
SOURCE_SHA256 = "827b3f0936769278b99e503b782d2d51dca849721e10ec3c1f0751032b69088f"
LAYERS_MANIFEST = LAYERS_DIR / "manifest.json"
LAYERS_MANIFEST_SHA256 = "51b9ced1f235e64bb060411ee466bd37320af5d2e493b53383cf9f3d92580ee9"
PETTING_UNDERLAY = UNDERLAY_DIR / "hand-screen-right-underlay.png"
PETTING_MANIFEST = UNDERLAY_DIR / "manifest.json"
ACTION_PLAN = IDLE_DIR / "actions-v4" / "action-plan.json"
ACTION_PLAN_SHA256 = "da223bff24e15cafaf049654d4574b82887cc2ec46d3a4788e8961daef6960a7"
TASK = "t1f9na"
TITLE = "小鲸童抱鲸鱼 · 挥手遮挡补层与右袖分节"

UPPER_FILE = "sleeve-screen-right-upper.png"
FOREARM_FILE = "sleeve-screen-right-forearm.png"
SLEEVE_UNDERLAY_FILE = "wave-sleeve-underlay.png"
WHALE_UNDERLAY_FILE = "wave-whale-underlay.png"
CHECK_FILES = {
    "old-new": "review/old-new-compare.png",
    "layer-cards": "review/layer-cards.png",
    "extreme-whole": "review/extreme-whole-42.png",
    "extreme-bent": "review/extreme-bent.png",
}

CROP = (760, 700, 1420, 1560)
CHECKER_CELL = 80
SHOULDER = (1110, 830)
ELBOW = (1215, 1154)
WRIST = (1020, 1300)
SPLIT_SLOPE = 0.20
SPLIT_OVERLAP = 22
CONTACT_CENTER = (678, 585)  # 仅用于说明本卡不改嘴部；实际不参与本图层

FONT_REGULAR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REGULAR, size, index=2)


def checkerboard(size: tuple[int, int], cell: int = CHECKER_CELL) -> Image.Image:
    sheet = Image.new("RGBA", size, (240, 240, 240, 255))
    draw = ImageDraw.Draw(sheet)
    for y in range(0, size[1], cell):
        for x in range(0, size[0], cell):
            if (x // cell + y // cell) % 2:
                draw.rectangle((x, y, x + cell - 1, y + cell - 1), fill=(207, 207, 207, 255))
    return sheet


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mat_translate(x: float, y: float):
    return [[1, 0, x], [0, 1, y], [0, 0, 1]]


def mat_rotate(deg: float):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def mat_about(pivot: tuple[float, float], deg: float):
    px, py = pivot
    return mat_mul(mat_translate(px, py), mat_mul(mat_rotate(deg), mat_translate(-px, -py)))


def apply_affine(layer: Image.Image, matrix) -> Image.Image:
    a, b, c = matrix[0]
    d, e, f = matrix[1]
    det = a * e - b * d
    ia, ib = e / det, -b / det
    id_, ie = -d / det, a / det
    ic = -(ia * c + ib * f)
    if_ = -(id_ * c + ie * f)
    return layer.transform(
        layer.size,
        Image.Transform.AFFINE,
        (ia, ib, ic, id_, ie, if_),
        resample=Image.Resampling.BICUBIC,
    )


def save_rgba(path: Path, image: Image.Image) -> dict:
    image.save(path, compress_level=9)
    return {
        "file": path.name,
        "mode": image.mode,
        "size_wh": list(image.size),
        "origin_xy": [0, 0],
        "bbox_xyxy": list(image.getchannel("A").getbbox()) if image.mode == "RGBA" else None,
        "sha256": sha256_file(path),
    }


def should_show_at_rest() -> bool:
    return False


def build_sleeve_split(sleeve: Image.Image) -> tuple[Image.Image, Image.Image]:
    """Split the sleeve into upper arm and forearm with a soft alpha overlap."""
    width, height = sleeve.size
    sa = sleeve.getchannel("A")
    rgb = sleeve.convert("RGB").tobytes()
    a_src = sa.tobytes()
    upper = Image.new("RGBA", sleeve.size, (0, 0, 0, 0))
    forearm = Image.new("RGBA", sleeve.size, (0, 0, 0, 0))
    up = upper.load()
    fp = forearm.load()
    for y in range(height):
        base = y * width
        for x in range(width):
            alpha = a_src[base + x]
            if not alpha:
                continue
            cut = 1150.0 + SPLIT_SLOPE * (x - 1200.0)
            in_upper = y <= cut + SPLIT_OVERLAP
            in_forearm = y >= cut - SPLIT_OVERLAP
            if not in_upper and not in_forearm:
                continue
            if in_upper and in_forearm:
                # 两层以同一颜色重叠时，各取 a'，使 1-(1-a')^2 = a。
                value = 1.0 - math.sqrt(1.0 - alpha / 255.0)
                value = max(0.0, min(1.0, value))
                shared = int(round(value * 255.0))
                ua, fa = shared, shared
            elif in_upper:
                ua, fa = alpha, 0
            else:
                ua, fa = 0, alpha
            color = (rgb[(base + x) * 3], rgb[(base + x) * 3 + 1], rgb[(base + x) * 3 + 2])
            if ua:
                up[x, y] = color + (ua,)
            if fa:
                fp[x, y] = color + (fa,)
    return upper, forearm


def build_sleeve_underlay(source: Image.Image, layers: dict[str, Image.Image]) -> tuple[Image.Image, dict]:
    """Fill the right sleeve footprint with jacket/background/shorts materials."""
    sleeve = layers["sleeve-screen-right"]
    sa = sleeve.getchannel("A")
    sb = sa.getbbox()
    margin = 8
    x0 = max(0, sb[0] - margin)
    y0 = max(0, sb[1] - margin)
    x1 = min(source.width, sb[2] + margin)
    y1 = min(source.height, sb[3] + margin)
    w, h = x1 - x0, y1 - y0
    src_rgb = source.convert("RGB")
    src_rgb_bytes = src_rgb.tobytes()

    # clean paper sample, clean blue jacket sample, dark shorts sample
    paper_guide = src_rgb.crop((1380, 850, 1500, 1050))
    blue_guide = src_rgb.crop((870, 900, 970, 1000))
    shorts_guide = src_rgb.crop((1020, 1470, 1100, 1550))
    paper_detail = ImageChops.subtract(
        paper_guide, paper_guide.filter(ImageFilter.GaussianBlur(5)), scale=1.0, offset=128
    ).tobytes()
    blue_detail = ImageChops.subtract(
        blue_guide, blue_guide.filter(ImageFilter.GaussianBlur(4)), scale=1.0, offset=128
    ).tobytes()
    shorts_detail = ImageChops.subtract(
        shorts_guide, shorts_guide.filter(ImageFilter.GaussianBlur(4)), scale=1.0, offset=128
    ).tobytes()
    pg_w, pg_h = paper_guide.size
    bg_w, bg_h = blue_guide.size
    sg_w, sg_h = shorts_guide.size
    shorts_mean = shorts_guide.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))

    # torso silhouette: a conservative jacket side, curving to the visible lower hem.
    edge_points = [
        (740, 1000), (760, 1040), (800, 1075), (850, 1105), (900, 1125),
        (950, 1135), (1000, 1145), (1050, 1150), (1100, 1160), (1150, 1175),
        (1200, 1195), (1250, 1215), (1300, 1235), (1350, 1255), (1400, 1275),
        (1450, 1287), (1500, 1270), (1530, 1250),
    ]

    def edge_x(y: float) -> float:
        if y <= edge_points[0][0]:
            return edge_points[0][1]
        if y >= edge_points[-1][0]:
            return edge_points[-1][1]
        for (ya, xa), (yb, xb) in zip(edge_points, edge_points[1:]):
            if ya <= y <= yb:
                return xa + (xb - xa) * (y - ya) / (yb - ya) if yb != ya else xa
        return edge_points[-1][1]

    torso = Image.new("L", source.size, 0)
    ImageDraw.Draw(torso).polygon(
        [(edge_x(y), y) for y in range(730, 1540, 2)] + [(0, 1540), (0, 730)], fill=255
    )
    torso = torso.filter(ImageFilter.GaussianBlur(4.0))
    # 袖下最底缘与现有短裤的交界在极位下会形成明显的深色横条；这一版只用
    # 外套蓝与纸背景填袖下，短裤留给旧 shorts 层在原位置继续显示。
    shorts_mask = Image.new("L", source.size, 0)

    # source-derived colors: the jacket profile is sampled at the visible right edge.
    jacket_alpha = layers["jacket"].getchannel("A").tobytes()
    blue_samples = []
    for y in range(730, 1540):
        row_start = y * source.width
        xr = -1
        for x in range(source.width - 1, -1, -1):
            if jacket_alpha[row_start + x] > 200:
                xr = x
                break
        if xr < 0:
            continue
        x0s = max(0, xr - 22)
        x1s = max(x0s + 1, xr - 6)
        y0s = max(0, y - 5)
        y1s = min(source.height, y + 6)
        r = g = b = n = 0
        for yy in range(y0s, y1s):
            base = yy * source.width * 3
            for xx in range(x0s, x1s):
                idx = base + xx * 3
                r += src_rgb_bytes[idx]
                g += src_rgb_bytes[idx + 1]
                b += src_rgb_bytes[idx + 2]
                n += 1
        if n:
            blue_samples.append((y, (round(r / n), round(g / n), round(b / n))))

    def interpolate_colors(samples, y0: int, y1: int, default):
        out = {}
        if not samples:
            for y in range(y0, y1):
                out[y] = default
            return out
        for y in range(y0, y1):
            if y <= samples[0][0]:
                out[y] = samples[0][1]
            elif y >= samples[-1][0]:
                out[y] = samples[-1][1]
            else:
                for (ya, ca), (yb, cb) in zip(samples, samples[1:]):
                    if ya <= y <= yb:
                        t = (y - ya) / (yb - ya) if yb != ya else 0
                        out[y] = tuple(round(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))
                        break
        return out

    blue_by_y = interpolate_colors(blue_samples, 730, 1540, (90, 125, 160))

    # paper profile: sample just outside the sleeve's right edge on each row.
    paper_samples = []
    sa_data = sa.tobytes()
    for y in range(730, 1540):
        row = y * source.width
        xr = source.width - 1
        while xr >= 0 and sa_data[row + xr] < 128:
            xr -= 1
        if xr < 0 or xr > source.width - 2:
            continue
        xs = min(1630, xr + 8)
        xe = min(source.width, xs + 20)
        r = g = b = n = 0
        for yy in range(max(0, y - 4), min(source.height, y + 5)):
            base = yy * source.width * 3
            for xx in range(xs, xe):
                idx = base + xx * 3
                r += src_rgb_bytes[idx]
                g += src_rgb_bytes[idx + 1]
                b += src_rgb_bytes[idx + 2]
                n += 1
        if n:
            paper_samples.append((y, (round(r / n), round(g / n), round(b / n))))
    paper_by_y = interpolate_colors(paper_samples, 730, 1540, (237, 223, 205))

    sa_crop = sa.crop((x0, y0, x1, y1)).tobytes()
    src_crop = src_rgb.crop((x0, y0, x1, y1)).tobytes()
    torso_crop = torso.crop((x0, y0, x1, y1)).tobytes()
    shorts_crop = shorts_mask.crop((x0, y0, x1, y1)).tobytes()
    xmod_p = [xx % pg_w for xx in range(w)]
    xmod_b = [xx % bg_w for xx in range(w)]
    xmod_s = [xx % sg_w for xx in range(w)]
    rgb = bytearray(w * h * 3)
    alpha = bytearray(w * h)
    for yy in range(h):
        Y = y0 + yy
        pc = paper_by_y.get(Y, (237, 223, 205))
        bc0 = blue_by_y.get(Y, (90, 125, 160))
        p_row = (yy % pg_h) * pg_w
        b_row = (yy % bg_h) * bg_w
        s_row = (yy % sg_h) * sg_w
        row_base = yy * w
        for xx in range(w):
            i = row_base + xx
            a = sa_crop[i]
            if not a:
                continue
            tw = torso_crop[i] / 255.0
            sw = shorts_crop[i] / 255.0
            jw = max(0.0, tw - sw)
            pw = max(0.0, 1.0 - tw)
            shade_t = max(0.0, min(1.0, (x0 + xx - 1050) / 240.0))
            fac = 1.0 - 0.16 * shade_t
            bc = (bc0[0] * fac, bc0[1] * fac, bc0[2] * fac)
            pdi = (xmod_p[xx] + p_row) * 3
            bdi = (xmod_b[xx] + b_row) * 3
            sdi = (xmod_s[xx] + s_row) * 3
            paper_c = tuple(
                max(0, min(255, pc[c] + (paper_detail[pdi + c] - 128) * 0.8)) for c in range(3)
            )
            blue_c = tuple(
                max(0, min(255, bc[c] + (blue_detail[bdi + c] - 128) * 0.9)) for c in range(3)
            )
            shorts_c = tuple(
                max(0, min(255, shorts_mean[c] + (shorts_detail[sdi + c] - 128) * 0.9)) for c in range(3)
            )
            if a < 250:
                # edge pixels retain source color, preserving rest-frame antialiasing.
                out = (src_crop[i * 3], src_crop[i * 3 + 1], src_crop[i * 3 + 2])
            else:
                out = tuple(
                    round(paper_c[c] * pw + blue_c[c] * jw + shorts_c[c] * sw) for c in range(3)
                )
            rgb[i * 3 : i * 3 + 3] = bytes(out)
            alpha[i] = 255
    image = Image.frombytes("RGB", (w, h), bytes(rgb)).convert("RGBA")
    image.putalpha(Image.frombytes("L", (w, h), bytes(alpha)))
    layer = Image.new("RGBA", source.size, (0, 0, 0, 0))
    layer.paste(image, (x0, y0))
    return layer, {"crop_xyxy": [x0, y0, x1, y1], "bbox_xyxy": list(layer.getbbox())}


def build_whale_underlay(source: Image.Image, layers: dict[str, Image.Image], hand_underlay: Image.Image) -> tuple[Image.Image, dict]:
    """Fill the hand-shaped whale hole and its skin-rim shadow from clean whale pixels."""
    hand_alpha = hand_underlay.getchannel("A")
    whale_alpha = layers["plush-whale"].getchannel("A")
    whale_rgb_full = layers["plush-whale"].convert("RGB")
    hand_box = hand_alpha.getbbox()
    margin = 44
    bx0 = max(0, hand_box[0] - margin)
    by0 = max(0, hand_box[1] - margin)
    bx1 = min(source.width, hand_box[2] + margin)
    by1 = min(source.height, hand_box[3] + margin)
    core_crop = hand_alpha.crop((bx0, by0, bx1, by1)).tobytes()
    whale_crop = whale_alpha.crop((bx0, by0, bx1, by1)).tobytes()
    whale_rgb = whale_rgb_full.crop((bx0, by0, bx1, by1)).tobytes()
    w, h = bx1 - bx0, by1 - by0
    core_img = Image.frombytes("L", (w, h), core_crop)
    closed = core_img.filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.MinFilter(31)).tobytes()
    near = core_img.filter(ImageFilter.MaxFilter(57)).tobytes()  # radius 28
    target = bytearray(w * h)
    for i in range(w * h):
        if core_crop[i] or closed[i] or (near[i] and whale_crop[i]):
            target[i] = 255
    clean = bytearray(1 if (whale_crop[i] > 0 and not target[i]) else 0 for i in range(w * h))
    sr = sg = sb = n = 0
    for i in range(w * h):
        if clean[i]:
            sr += whale_rgb[i * 3]
            sg += whale_rgb[i * 3 + 1]
            sb += whale_rgb[i * 3 + 2]
            n += 1
    init = (round(sr / n), round(sg / n), round(sb / n)) if n else (92, 157, 154)
    channels = [[0] * (w * h) for _ in range(3)]
    for i in range(w * h):
        if target[i]:
            channels[0][i], channels[1][i], channels[2][i] = init
        elif clean[i]:
            channels[0][i] = whale_rgb[i * 3]
            channels[1][i] = whale_rgb[i * 3 + 1]
            channels[2][i] = whale_rgb[i * 3 + 2]
        else:
            channels[0][i] = channels[1][i] = channels[2][i] = -1
    valid = [i for i in range(w * h) if target[i]]
    for _ in range(90):
        for i in valid:
            x = i % w
            y = i // w
            neighbors = []
            if x > 0 and (target[i - 1] or clean[i - 1]):
                neighbors.append(i - 1)
            if x < w - 1 and (target[i + 1] or clean[i + 1]):
                neighbors.append(i + 1)
            if y > 0 and (target[i - w] or clean[i - w]):
                neighbors.append(i - w)
            if y < h - 1 and (target[i + w] or clean[i + w]):
                neighbors.append(i + w)
            if neighbors:
                channels[0][i] = round(sum(channels[0][j] for j in neighbors) / len(neighbors))
                channels[1][i] = round(sum(channels[1][j] for j in neighbors) / len(neighbors))
                channels[2][i] = round(sum(channels[2][j] for j in neighbors) / len(neighbors))
    whale_guide = whale_rgb_full.crop((700, 1160, 800, 1260))
    whale_detail = ImageChops.subtract(
        whale_guide, whale_guide.filter(ImageFilter.GaussianBlur(4)), scale=1.0, offset=128
    ).tobytes()
    wg_w, wg_h = whale_guide.size
    rgb = bytearray(w * h * 3)
    alpha = bytearray(w * h)
    for i in range(w * h):
        if not target[i]:
            continue
        x = i % w
        y = i // w
        di = ((y % wg_h) * wg_w + (x % wg_w)) * 3
        fill = tuple(
            round(max(0, min(255, channels[c][i] + (whale_detail[di + c] - 128) * 0.55)))
            for c in range(3)
        )
        rgb[i * 3 : i * 3 + 3] = bytes(fill)
        alpha[i] = 255
    image = Image.frombytes("RGB", (w, h), bytes(rgb)).convert("RGBA")
    image.putalpha(Image.frombytes("L", (w, h), bytes(alpha)))
    layer = Image.new("RGBA", source.size, (0, 0, 0, 0))
    layer.paste(image, (bx0, by0))
    return layer, {"crop_xyxy": [bx0, by0, bx1, by1], "bbox_xyxy": list(layer.getbbox())}


def load_scene():
    if sha256_file(SOURCE_PATH) != SOURCE_SHA256:
        raise SystemExit("待机全幅 SHA-256 不符")
    if sha256_file(LAYERS_MANIFEST) != LAYERS_MANIFEST_SHA256:
        raise SystemExit("layers-v1 清单哈希不符")
    manifest = load_json(LAYERS_MANIFEST)
    layers = {
        record["id"]: Image.open(LAYERS_DIR / record["file"]).convert("RGBA")
        for record in manifest["layers"]
    }
    source = Image.open(SOURCE_PATH).convert("RGBA")
    action_plan = load_json(ACTION_PLAN)
    if sha256_file(ACTION_PLAN) != ACTION_PLAN_SHA256:
        raise SystemExit("actions-v4 action-plan 哈希不符")
    return source, manifest, layers, action_plan


def extremes():
    whole = {"sleeve-screen-right-upper": mat_about(SHOULDER, -42)}
    hand_whole = mat_mul(whole["sleeve-screen-right-upper"], mat_about(WRIST, 10))
    whole["sleeve-screen-right-forearm"] = whole["sleeve-screen-right-upper"]
    whole["sleeve-screen-right"] = whole["sleeve-screen-right-upper"]
    whole["hand-screen-right"] = hand_whole
    upper = mat_about(SHOULDER, -10)
    forearm = mat_mul(upper, mat_about(ELBOW, -50))
    hand = mat_mul(forearm, mat_about(WRIST, 10))
    bent = {
        "sleeve-screen-right-upper": upper,
        "sleeve-screen-right-forearm": forearm,
        "hand-screen-right": hand,
    }
    return whole, bent


def compose(
    order: list[str],
    layers: dict[str, Image.Image],
    upper: Image.Image,
    forearm: Image.Image,
    sleeve_underlay: Image.Image,
    whale_underlay: Image.Image,
    transforms: dict,
    show_whale_underlay: bool,
    old_sleeve_only: bool = False,
) -> Image.Image:
    canvas = Image.new("RGBA", (1664, 2496), (0, 0, 0, 0))
    for name in order:
        if name == "sleeve-screen-right":
            if old_sleeve_only:
                im = layers[name]
                matrix = transforms.get(name)
                if matrix is not None:
                    im = apply_affine(im, matrix)
                canvas = Image.alpha_composite(canvas, im)
                continue
            canvas = Image.alpha_composite(canvas, sleeve_underlay)
            for part, matrix_key in (
                (upper, "sleeve-screen-right-upper"),
                (forearm, "sleeve-screen-right-forearm"),
            ):
                matrix = transforms.get(matrix_key)
                im = apply_affine(part, matrix) if matrix is not None else part
                canvas = Image.alpha_composite(canvas, im)
            continue
        if name == "hand-screen-right" and show_whale_underlay:
            canvas = Image.alpha_composite(canvas, whale_underlay)
        image = layers[name]
        matrix = transforms.get(name)
        if matrix is not None:
            image = apply_affine(image, matrix)
        canvas = Image.alpha_composite(canvas, image)
    return canvas


def label_panel(image: Image.Image, label: str) -> Image.Image:
    result = Image.new("RGB", (image.width, image.height + 30), (255, 255, 255))
    result.paste(image, (0, 30))
    ImageDraw.Draw(result).text((4, 4), label, font=load_font(18), fill=(20, 20, 20))
    return result


def main() -> None:
    source, layer_manifest, layers, action_plan = load_scene()
    order = [record["id"] for record in layer_manifest["layers"]]
    if "sleeve-screen-right" not in layers or "hand-screen-right" not in layers:
        raise SystemExit("缺少右袖或右手源层")
    hand_underlay = Image.open(PETTING_UNDERLAY).convert("RGBA")
    if not PETTING_MANIFEST.exists():
        raise SystemExit("缺少 petting-underlay-v1 清单")

    upper, forearm = build_sleeve_split(layers["sleeve-screen-right"])
    sleeve_underlay, sleeve_meta = build_sleeve_underlay(source, layers)
    whale_underlay, whale_meta = build_whale_underlay(source, layers, hand_underlay)
    whole, bent = extremes()

    # rest check with split sleeve and jacket/background underlay; wave hand layer hidden.
    rest = compose(order, layers, upper, forearm, sleeve_underlay, whale_underlay, {}, False)
    rest_diff = ImageChops.difference(rest.convert("RGB"), source.convert("RGB"))
    rest_alpha_diff = ImageChops.difference(rest.getchannel("A"), source.getchannel("A"))
    rest_ok = rest_diff.getbbox() is None and rest_alpha_diff.getbbox() is None
    if not rest_ok:
        raise SystemExit("静止合成未逐像素还原原图")
    whole_new = compose(order, layers, upper, forearm, sleeve_underlay, whale_underlay, whole, True)
    bent_new = compose(order, layers, upper, forearm, sleeve_underlay, whale_underlay, bent, True)
    if whole_new.getchannel("A").getextrema() != (255, 255) or bent_new.getchannel("A").getextrema() != (255, 255):
        raise SystemExit("极位合成出现透明洞")

    # old affine hole check for comparison
    magenta = Image.new("RGBA", source.size, (255, 0, 255, 255))
    old = compose(order, layers, upper, forearm, sleeve_underlay, whale_underlay, whole, False, old_sleeve_only=True)
    old_over_magenta = Image.alpha_composite(magenta, old).convert("RGB").crop(CROP)
    whole_crop = whole_new.convert("RGB").crop(CROP)
    bent_crop = bent_new.convert("RGB").crop(CROP)
    compare = Image.new("RGB", (3 * CROP[2] - 3 * CROP[0], (CROP[3] - CROP[1]) + 30), (255, 255, 255))
    panels = [("旧层，整袖 -42°（洋红=露底）", old_over_magenta), ("新层，整袖 -42°", whole_crop), ("新层，弯肘 -10°/-50°", bent_crop)]
    for index, (label, panel) in enumerate(panels):
        compare.paste(label_panel(panel, label), (index * panel.width, 0))
    (HERE / CHECK_FILES["old-new"]).parent.mkdir(parents=True, exist_ok=True)
    compare.save(HERE / CHECK_FILES["old-new"], compress_level=9)

    # individual extreme crops
    whole_new.convert("RGB").crop(CROP).save(HERE / CHECK_FILES["extreme-whole"], compress_level=9)
    bent_new.convert("RGB").crop(CROP).save(HERE / CHECK_FILES["extreme-bent"], compress_level=9)

    # layer cards
    card_items = [
        ("原 sleeve-screen-right", layers["sleeve-screen-right"]),
        ("upper", upper),
        ("forearm", forearm),
        ("sleeve underlay", sleeve_underlay),
        ("whale underlay", whale_underlay),
        ("new whole -42", whole_new),
    ]
    card_w, card_h = 330, 430
    card_images = []
    for label, image in card_items:
        if label.startswith("new whole"):
            background = Image.new("RGBA", source.size, (250, 247, 240, 255))
            comp = Image.alpha_composite(background, image)
        else:
            comp = Image.alpha_composite(checkerboard(source.size), image)
        card_images.append(label_panel(comp.convert("RGB").crop(CROP).resize((card_w, card_h), Image.Resampling.LANCZOS), label))
    cards = Image.new("RGB", (3 * card_w, 2 * (card_h + 30)), (255, 255, 255))
    for index, panel in enumerate(card_images):
        cards.paste(panel, ((index % 3) * card_w, (index // 3) * (card_h + 30)))
    cards.save(HERE / CHECK_FILES["layer-cards"], compress_level=9)

    # write layers
    outputs = {
        UPPER_FILE: upper,
        FOREARM_FILE: forearm,
        SLEEVE_UNDERLAY_FILE: sleeve_underlay,
        WHALE_UNDERLAY_FILE: whale_underlay,
    }
    layer_records = []
    descriptions = {
        UPPER_FILE: "右袖上臂/肩段，肩部为肩锚；alpha 在肘部与前臂重叠。",
        FOREARM_FILE: "右袖前臂/袖口段，肘部为肘锚，手腕仍接原手层。",
        SLEEVE_UNDERLAY_FILE: "右袖旧位置的遮挡补层：补外套侧与纸背景；在右袖原位置下、画面右袖拆分层的下方显示，静止时被右袖完整盖住。",
        WHALE_UNDERLAY_FILE: "画面右手的鲸背补层：填鲸身/手洞与手边皮肤阴影，显示时位于 plush-whale 之上、hand-screen-right 之下；静止时隐藏。",
    }
    for filename, image in outputs.items():
        record = save_rgba(HERE / filename, image)
        record["role"] = descriptions[filename]
        layer_records.append(record)

    action = next(item for item in action_plan["actions"] if item["id"] == "wave")
    pivots = action_plan.get("pivots", {})
    split_meta = {
        "replaces_layer": "sleeve-screen-right",
        "upper": UPPER_FILE,
        "forearm": FOREARM_FILE,
        "shoulder_pivot_xy": list(SHOULDER),
        "elbow_pivot_xy": list(ELBOW),
        "wrist_pivot_xy": list(WRIST),
        "split_line": "y = 1150 + 0.20 * (x - 1200)",
        "overlap_px": SPLIT_OVERLAP,
        "alpha_rule": "重叠区两层各取 1 - sqrt(1 - a/255)，因此 1-(1-a1)(1-a2)=a，静止合成与原 sleeve 完全一致。",
        "suggested_parents": {
            "sleeve-screen-right-upper": {"parent": "upper_body", "pivot": "shoulder_screen_right"},
            "sleeve-screen-right-forearm": {"parent": "sleeve-screen-right-upper", "pivot": "elbow_screen_right"},
            "hand-screen-right": {"parent": "sleeve-screen-right-forearm", "pivot": "wrist_screen_right"},
        },
    }
    insertion = {
        "layer_order_suggested": [
            "background", "stool", "shorts", "jacket", SLEEVE_UNDERLAY_FILE,
            UPPER_FILE, FOREARM_FILE, "sleeve-screen-left", "sock-screen-right",
            "sock-screen-left", "leg-screen-right", "leg-screen-left",
            "shoe-screen-right", "shoe-screen-left", "plush-whale",
            WHALE_UNDERLAY_FILE, "hand-screen-right", "hand-screen-left",
            "head", "hair", "eye-screen-right", "eye-screen-left",
        ],
        "remove_or_replace": "sleeve-screen-right 由 upper + forearm 取代；原 sleeve 文件保留在 layers-v1，不修改。",
        "sleeve_underlay_show": "静止和挥手时可显示；静止时被右袖完整覆盖，合成逐像素还原原图。",
        "whale_underlay_show": "仅当画面右手离开鲸背时显示；静止时隐藏，以原手层盖住手洞并保持原图逐像素一致。",
    }
    coverage = {
        "sleeve_footprint_px": sum(1 for v in layers["sleeve-screen-right"].getchannel("A").tobytes() if v > 0),
        "hand_footprint_px": sum(1 for v in layers["hand-screen-right"].getchannel("A").tobytes() if v > 0),
        "rest_rgb_diff_bbox": None,
        "rest_alpha_diff_bbox": None,
        "whole_extreme_alpha_extrema": list(whole_new.getchannel("A").getextrema()),
        "bent_extreme_alpha_extrema": list(bent_new.getchannel("A").getextrema()),
        "sleeve_underlay_crop_xyxy": sleeve_meta["crop_xyxy"],
        "whale_underlay_crop_xyxy": whale_meta["crop_xyxy"],
    }
    manifest = {
        "schema": "plush-whale-wave-layers/v1",
        "task": TASK,
        "title": TITLE,
        "source": {
            "art_id": "CH-PROP-ARK-55-03",
            "image": "xiaojingtong-plush-whale-idle-01.png",
            "sha256": SOURCE_SHA256,
            "layers_manifest_sha256": LAYERS_MANIFEST_SHA256,
            "petting_underlay_manifest_sha256": sha256_file(PETTING_MANIFEST),
            "petting_underlay_sha256": sha256_file(PETTING_UNDERLAY),
            "action_plan": "../actions-v4/action-plan.json",
            "action_plan_sha256": ACTION_PLAN_SHA256,
            "action": "wave",
            "wave_action": {
                "duration_s": action["duration_s"],
                "sleeve_rotate_keys": next(
                    (t["keys"] for t in action["tracks"] if t["target"] == "sleeve-screen-right" and t["property"] == "rotate"),
                    [],
                ),
                "hand_rotate_keys": next(
                    (t["keys"] for t in action["tracks"] if t["target"] == "hand-screen-right" and t["property"] == "rotate"),
                    [],
                ),
                "param_wave_arm_keys": next(
                    (t["keys"] for t in action["tracks"] if t["target"] == "ParamWaveArm" and t["property"] == "value"),
                    [],
                ),
            },
            "source_pivots": {
                "shoulder_screen_right": pivots.get("shoulder_screen_right"),
                "wrist_screen_right": pivots.get("wrist_screen_right"),
            },
        },
        "layers": layer_records,
        "split": split_meta,
        "insertion": insertion,
        "test_poses": {
            "whole_sleeve_extreme": {"upper_rotate_deg": -42, "forearm_rotate_deg": -42, "hand_rotate_deg": 10},
            "bent_extreme": {"upper_rotate_deg": -10, "forearm_rotate_deg": -50, "hand_rotate_deg": 10},
        },
        "coverage": coverage,
        "checks": {
            filename: {"file": filename, "sha256": sha256_file(HERE / filename)}
            for filename in CHECK_FILES.values()
        },
        "limitations": [
            "补层只解决画面右袖与画面右手的遮挡；左袖、左手与其它部位未改。",
            "右袖上臂/前臂拆分只在本题的仿射极位中验证；现有 actions-v2/v4 的 wave 仍使用原整袖层，正式动作需把 sleeve 轨道拆到 upper/forearm 后再复跑。",
            "外套侧、背景与鲸背的被遮挡面由邻近可见颜色/纹理推补；大幅整袖抬起下，补绘形状与笔触仍有推补痕迹，不能当最终美术。",
            "鲸背补层是手离开时显示的动作补层；静止时隐藏。若在静止时强制显示，会盖住原鲸背纹理，不应这样集成。",
            "没有新生成挥手 GIF；没有接 Live2D 绑定或客户端验收。",
        ],
        "generated_by": "rebuild_wave_layers.py",
    }
    (HERE / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"已写入 {len(layer_records)} 个图层与 manifest.json")
    print("sleeve footprint", coverage["sleeve_footprint_px"], "hand footprint", coverage["hand_footprint_px"])
    print("rest diff", coverage["rest_rgb_diff_bbox"], coverage["rest_alpha_diff_bbox"])
    print("extremes", coverage["whole_extreme_alpha_extrema"], coverage["bent_extreme_alpha_extrema"])
    print("checks:", ", ".join(CHECK_FILES.values()))


if __name__ == "__main__":
    main()
