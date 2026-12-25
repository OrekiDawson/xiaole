#!/usr/bin/env python3
"""小鲸童搭积木桥：拱块放稳前／放稳后的手与积木接触校样。

只使用既有积木桥静态候选做局部图层合成，不重新生成整图：
1. 放稳后：原图逐字节保留，作为拱块已落座的基准。
2. 放稳前：把「拱块＋左手＋左袖口圈」整体上移 30 px，右手留在右桥墩外侧；
   被移开的下缘用相邻背景或桥墩顶面补底，空隙处可看到背景。
并从原图裁出拱块、左手、左袖口、右手等 RGBA 透明层，供后续玩具互动动作复用。

运行环境：python3 + numpy + scipy + Pillow。
运行方式：在本文件所在目录执行 `python3 compose_wooden_blocks_contact.py`。
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
PROPOSALS = HERE.parent
SOURCE = PROPOSALS / "2026-12-25-wooden-blocks" / "xiaojingtong-wooden-blocks-01.png"
SOURCE_EXPECTED_SHA256 = "1524eb0653e465fbabf1889f8042f6c1214eee21195cd63299dbe1bbb8f0e104"
LAYERS = HERE / "layers"
REVIEW = HERE / "review"
SHIFT = 30  # 放稳前相对原图的整体上移像素

BEFORE_PNG = HERE / "xiaojingtong-wooden-blocks-contact-before.png"
AFTER_PNG = HERE / "xiaojingtong-wooden-blocks-contact-after.png"
AUDIT_JSON = HERE / "wooden-blocks-contact-audit.json"
CONTACTS_JSON = HERE / "contact-points.json"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def font(size: int, bold: bool = True):
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)
    except OSError:
        return ImageFont.load_default()


def build_masks(a: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """返回 arch, left_hand, left_cuff, right_hand 四个布尔掩膜。"""
    R, G, B = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)

    # 拱块：珊瑚红；与皮肤用 G-B 区分（皮肤偏橙，G-B 更大）。
    arch = (R > 120) & (R - G > 52) & (G - B < 30) & (B < 210)
    region = np.zeros_like(arch)
    region[730:945, 840:1310] = True
    arch &= region
    arch = ndi.binary_closing(arch, iterations=2)
    arch = ndi.binary_fill_holes(arch)
    lab, n = ndi.label(arch)
    sizes = ndi.sum(arch, lab, range(1, n + 1))
    arch = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 1000])

    # 左手：肤色；取包含 (900,760) 的连通块，闭合并补洞。
    skin = (R > 150) & (R - G > 40) & (G - B >= 30) & (G - B < 95) & (B < 190)
    hand_region = np.zeros_like(skin)
    hand_region[670:860, 800:1035] = True
    hand = skin & hand_region
    hand = ndi.binary_closing(hand, iterations=3)
    hand = ndi.binary_fill_holes(hand)
    lab, n = ndi.label(hand)
    hand = lab == lab[760, 900]
    hand = ndi.binary_dilation(hand, iterations=2)

    # 左袖口圈：在人工椭圆范围内取蓝色/深色/手部像素，闭合补洞成完整袖口。
    cuff = Image.new("L", (a.shape[1], a.shape[0]), 0)
    ImageDraw.Draw(cuff).polygon(
        [(905, 608), (940, 640), (955, 700), (945, 780), (920, 840),
         (880, 875), (840, 890), (795, 882), (760, 850), (742, 800),
         (742, 740), (760, 680), (800, 635), (850, 612)],
        fill=255,
    )
    poly = np.array(cuff) > 0
    blue = (B > R + 8) & (B > 75)
    dark = (R + G + B) < 360
    cuff_core = poly & (blue | dark | hand)
    cuff_core = ndi.binary_closing(cuff_core, iterations=3)
    cuff_core = ndi.binary_fill_holes(cuff_core)
    cuff_core = ndi.binary_dilation(cuff_core, iterations=1)

    # 右手：肤色连通块（主手背/手指）。
    rh_region = np.zeros_like(skin)
    rh_region[840:1070, 1170:1400] = True
    rh = skin & rh_region
    rh = ndi.binary_closing(rh, iterations=3)
    rh = ndi.binary_fill_holes(rh)
    lab, n = ndi.label(rh)
    seed = lab[930, 1300] or lab[970, 1330]
    rh = lab == seed
    rh = ndi.binary_dilation(rh, iterations=2)

    return arch, hand, cuff_core, rh


def highpass(patch: np.ndarray, sigma: float = 2.5) -> np.ndarray:
    blur = np.stack([ndi.gaussian_filter(patch[..., c], sigma) for c in range(3)], axis=-1)
    return patch - blur


def build_before(a8: np.ndarray, arch: np.ndarray, hand: np.ndarray,
                 cuff: np.ndarray, rh: np.ndarray):
    """在既有画面上生成放稳前帧，返回 (RGB uint8 图, 各中间掩膜/数据)。"""
    a = a8.astype(float)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    H, W = arch.shape
    group = arch | hand | cuff
    shifted = np.zeros_like(group)
    shifted[: H - SHIFT] = group[SHIFT:]
    src = np.zeros_like(a8)
    src[: H - SHIFT] = a8[SHIFT:]
    reveal = group & ~shifted

    ys, xs = np.where(group)
    ybot = np.full(W, -1)
    np.maximum.at(ybot, xs, ys)

    cream_color = a[855:895, 790:850].reshape(-1, 3).mean(axis=0)
    blue_color = a[805:900, 1295:1340].reshape(-1, 3).mean(axis=0)
    cream_hp = highpass(a[850:900, 780:860])
    blue_hp = highpass(a[800:900, 1290:1340])

    probe = np.zeros((W, 3))
    for x in range(W):
        if ybot[x] >= 0:
            probe[x] = a[min(ybot[x] + 2, H - 1), x]
    probe_s = ndi.gaussian_filter1d(probe, sigma=1.6, axis=0)

    def below_teal(x: int) -> bool:
        yy = min(ybot[x] + 6, H - 1)
        r, g, b = a[yy, x]
        return (g > r + 10) and (g - b) > -18 and g > 65

    fill = a.copy()
    fill_mask = np.zeros_like(group)
    for x in range(W):
        if ybot[x] < 0:
            continue
        yb = ybot[x]
        left_foot = 860 <= x <= 1020 and below_teal(x)
        right_foot = 1135 <= x <= 1285 and below_teal(x)
        for y in range(max(0, yb - SHIFT + 1), yb + 1):
            if not reveal[y, x]:
                continue
            fill_mask[y, x] = True
            if left_foot:
                hp = cream_hp[(y - 880) % cream_hp.shape[0], x % cream_hp.shape[1]]
                fill[y, x] = cream_color + hp * 0.7
            elif right_foot:
                hp = blue_hp[(y - 880) % blue_hp.shape[0], x % blue_hp.shape[1]]
                fill[y, x] = blue_color + hp * 0.7
            elif x < 860:
                # 袖口底边原本压在纸面上：从下方 30 px 处取真实纸面纹理。
                fill[y, x] = a[min(y + SHIFT, H - 1), x]
            else:
                # 桥洞内沿：把紧邻的可见背景向上延伸。
                fill[y, x] = probe_s[x]

    fm = fill_mask.astype(float)
    num = np.stack([ndi.gaussian_filter(fill[..., c] * fm, 1.1) for c in range(3)], axis=-1)
    den = ndi.gaussian_filter(fm, 1.1)
    sm = num / np.maximum(den[..., None], 1e-6)
    base = a.copy()
    base[fill_mask] = sm[fill_mask]

    # 清理旧轮廓的抗锯齿残边（只处理拱红色像素，不碰右手肤色）。
    group_d = ndi.binary_dilation(group, iterations=3)
    shifted_d = np.zeros_like(group_d)
    shifted_d[: H - SHIFT] = group_d[SHIFT:]
    reveal_d = group_d & ~shifted_d
    archish = (R - G > 35) & (G - B < 30) & (R > 100)
    extra = reveal_d & ~fill_mask & ~shifted & archish
    if fill_mask.any():
        ind = ndi.distance_transform_edt(~fill_mask, return_distances=False, return_indices=True)
        ny, nx = ind[0][extra], ind[1][extra]
        base[extra] = base[ny, nx]

    alpha = ndi.gaussian_filter(shifted.astype(float), 0.6)
    out = base * (1 - alpha[..., None]) + src.astype(float) * alpha[..., None]
    out = np.clip(out, 0, 255).astype(np.uint8)

    # 清理旧拱脚附近可能残留的红色轮廓像素。
    R2, G2, B2 = out[..., 0].astype(int), out[..., 1].astype(int), out[..., 2].astype(int)
    redrem = (R2 - G2 > 40) & (G2 - B2 < 35) & (R2 > 120) & ~ndi.binary_dilation(shifted, iterations=1)
    nearold = ndi.binary_dilation(group, iterations=5) & ~group
    yy = np.arange(H)[:, None]
    mask_clean = redrem & nearold & (yy >= 845) & (yy <= 945)
    if mask_clean.any():
        bgmask = (~group) & (~hand) & (~shifted) & ~redrem
        ind = ndi.distance_transform_edt(~bgmask, return_distances=False, return_indices=True)
        out[mask_clean] = out[ind[0][mask_clean], ind[1][mask_clean]]

    meta = {
        "group": group,
        "shifted": shifted,
        "reveal": reveal,
        "fill_mask": fill_mask,
        "extra": extra,
        "base": np.clip(base, 0, 255).astype(np.uint8),
        "gap_mask": fill_mask | extra,
    }
    return out, meta


def save_rgba(path: Path, rgb: np.ndarray, mask: np.ndarray) -> None:
    arr = np.dstack([rgb, (mask.astype(np.uint8) * 255)])
    Image.fromarray(arr, mode="RGBA").save(path, optimize=True)


def shift_mask_up(mask: np.ndarray, dy: int) -> np.ndarray:
    out = np.zeros_like(mask)
    out[: mask.shape[0] - dy] = mask[dy:]
    return out


def shift_rgb_up(rgb: np.ndarray, dy: int) -> np.ndarray:
    out = np.zeros_like(rgb)
    out[: rgb.shape[0] - dy] = rgb[dy:]
    return out


def contact_line_samples(arch: np.ndarray, pillars: np.ndarray, min_length: int = 40):
    """拱足底边与桥墩顶面间距不超过 8 px 的接触线段；返回各线段采样。"""
    H, W = arch.shape
    segments = []
    cur = None
    for x in range(W):
        ya = np.where(arch[:, x])[0]
        yp = np.where(pillars[:, x])[0]
        if len(ya) == 0 or len(yp) == 0:
            continue
        ab = ya.max()
        below = yp[yp >= ab - 6]
        if len(below) and 0 <= below.min() - ab <= 8:
            if cur is None:
                cur = [x, x]
            else:
                cur[1] = x
        else:
            if cur:
                segments.append(tuple(cur))
                cur = None
    if cur:
        segments.append(tuple(cur))
    segments = [s for s in segments if s[1] - s[0] >= min_length]
    out = []
    for x0, x1 in segments:
        xs = [int(round(x0 + (x1 - x0) * k / 4)) for k in range(5)]
        samples = []
        for x in xs:
            ab = int(np.where(arch[:, x])[0].max())
            yp = np.where(pillars[:, x])[0]
            below = yp[yp >= ab - 6]
            pt = int(below.min())
            samples.append([x, round((ab + pt) / 2, 1), ab, pt])
        out.append({"x_range": [int(x0), int(x1)], "samples": samples})
    return out


def hand_contact_points(hand: np.ndarray, arch: np.ndarray, xs: list[int]):
    """左手接触边界：取各采样列上最靠下的手—拱接触边界点（指腹）。"""
    contact = hand & ndi.binary_dilation(arch, iterations=2)
    pts = []
    for x in xs:
        yy = np.where(contact[:, x])[0]
        if len(yy) == 0:
            raise RuntimeError(f"接触边界在 x={x} 没有像素")
        pts.append([x, int(yy.max())])
    return pts


def hand_pillar_points(rhand: np.ndarray, pillars: np.ndarray):
    comp = ndi.binary_dilation(rhand, iterations=4) & pillars
    lab, n = ndi.label(comp)
    pts = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(ys) > 50:
            pts.append([round(float(xs.mean()), 1), round(float(ys.mean()), 1)])
    return sorted(pts, key=lambda p: p[1])


def pillar_base_anchors(pillars: np.ndarray):
    lab, n = ndi.label(pillars)
    anchors = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(ys) < 5000:
            continue
        x0, x1 = int(xs.min()), int(xs.max())
        pts = []
        for x in [x0 + 5, (x0 + x1) // 2, x1 - 5]:
            yy = np.where(lab[:, x] == i)[0]
            if len(yy):
                pts.append([x, int(yy.max())])
        anchors.append(pts)
    return anchors


def min_mask_distance(a_mask: np.ndarray, b_mask: np.ndarray) -> float:
    if not a_mask.any() or not b_mask.any():
        return float("nan")
    dist = ndi.distance_transform_edt(~b_mask)
    return float(dist[a_mask].min())


def annotate(img: Image.Image, points: list[dict], out_path: Path,
             crop=(700, 550, 1380, 1200), title: str = ""):
    c = img.crop(crop)
    d = ImageDraw.Draw(c)
    f = font(17, bold=True)
    ft = font(20, bold=True)
    for item in points:
        color = tuple(item["color"])
        show_labels = item.get("labels", True)
        for idx, (x, y) in enumerate(item["points"], start=1):
            X, Y = x - crop[0], y - crop[1]
            if not (0 <= X < c.width and 0 <= Y < c.height):
                continue
            r = 6
            d.ellipse((X - r, Y - r, X + r, Y + r), fill=color, outline=(255, 255, 255), width=2)
            if show_labels:
                label = item["id"] if len(item["points"]) == 1 else f"{item['id']}{idx}"
                d.text((X + 8, Y - 10), label, fill=color, font=f,
                       stroke_width=2, stroke_fill=(255, 255, 255))
        if not show_labels:
            lx, ly = item.get("label_pos", item["points"][len(item["points"]) // 2])
            lx, ly = lx - crop[0], ly - crop[1]
            d.text((lx + 9, ly - 24), item["id"], fill=color, font=f,
                   stroke_width=2, stroke_fill=(255, 255, 255))
        if item.get("gap_line"):
            (x1, y1), (x2, y2) = item["gap_line"]
            X1, Y1, X2, Y2 = x1 - crop[0], y1 - crop[1], x2 - crop[0], y2 - crop[1]
            d.line((X1, Y1, X2, Y2), fill=color, width=3)
            d.ellipse((X1 - 5, Y1 - 5, X1 + 5, Y1 + 5), fill=color, outline=(255, 255, 255), width=2)
            d.ellipse((X2 - 5, Y2 - 5, X2 + 5, Y2 + 5), fill=color, outline=(255, 255, 255), width=2)
            d.text(((X1 + X2) / 2 + 12, (Y1 + Y2) / 2 - 10), item.get("label_text", item["id"]),
                   fill=color, font=f, stroke_width=2, stroke_fill=(255, 255, 255))
    if title:
        d.rectangle((0, 0, 380, 30), fill=(255, 255, 255))
        d.text((8, 5), title, fill=(20, 20, 20), font=ft)
    c.save(out_path)


def main():
    if sha256(SOURCE) != SOURCE_EXPECTED_SHA256:
        raise SystemExit("源图 SHA-256 不符，停止。")
    if BEFORE_PNG.exists() or AFTER_PNG.exists():
        # 允许重新生成（脚本可复算），覆盖本目录自己的产物。
        pass
    LAYERS.mkdir(exist_ok=True)
    REVIEW.mkdir(exist_ok=True)

    src_img = Image.open(SOURCE).convert("RGB")
    a8 = np.array(src_img)
    H, W = a8.shape[:2]
    arch, hand, cuff, rhand = build_masks(a8)
    group = arch | hand | cuff

    before_arr, meta = build_before(a8, arch, hand, cuff, rhand)
    before_img = Image.fromarray(before_arr)
    before_img.save(BEFORE_PNG, optimize=True)
    shutil.copy2(SOURCE, AFTER_PNG)

    # 透明层
    save_rgba(LAYERS / "grip-group-rgba.png", a8, group)
    save_rgba(LAYERS / "grip-group-lifted30-rgba.png",
              shift_rgb_up(a8, SHIFT), shift_mask_up(group, SHIFT))
    save_rgba(LAYERS / "arch-block-rgba.png", a8, arch)
    save_rgba(LAYERS / "left-hand-rgba.png", a8, hand)
    save_rgba(LAYERS / "left-cuff-rgba.png", a8, cuff)
    save_rgba(LAYERS / "right-hand-rgba.png", a8, rhand)
    save_rgba(LAYERS / "lift-gap-underlay-rgba.png", meta["base"], meta["gap_mask"])

    # 接触点
    # 桥墩掩膜（仅用于接触点计算）
    R, G, B = a8[..., 0].astype(int), a8[..., 1].astype(int), a8[..., 2].astype(int)
    teal = (G > R + 18) & (B > R + 8) & (G > B - 25) & (G > 75)
    reg = np.zeros_like(teal)
    reg[880:1220, 780:1360] = True
    teal &= reg
    teal = ndi.binary_closing(teal, iterations=2)
    teal = ndi.binary_fill_holes(teal)
    lab, n = ndi.label(teal)
    sizes = ndi.sum(teal, lab, range(1, n + 1))
    pillars = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 5000])

    lh_pts = hand_contact_points(hand, arch, [865, 900, 930, 955, 985])
    rh_pts = hand_pillar_points(rhand, pillars)
    foot_segments = contact_line_samples(arch, pillars)
    base_anchors = pillar_base_anchors(pillars)

    # 放稳前：左手、拱块整体上移 SHIFT；右手与桥墩不动。
    lh_before = hand_contact_points(shift_mask_up(hand, SHIFT), shift_mask_up(arch, SHIFT),
                                    [865, 900, 930, 955, 985])
    arch_before = shift_mask_up(arch, SHIFT)
    foot_segments_before = contact_line_samples(arch_before, pillars)
    if foot_segments_before:
        raise RuntimeError("放稳前仍检出拱块—桥墩接触，间隙未形成。")

    after_foot_points = []
    for seg in foot_segments:
        for s in seg["samples"]:
            after_foot_points.append(s[0:2])
    before_gaps = []
    for seg in foot_segments:
        for s in seg["samples"]:
            x, ym = s[0], s[1]
            before_gaps.append({"arch_point": [x, round(ym - SHIFT, 1)],
                                "pillar_point": [x, ym], "gap_px": SHIFT})

    after_contacts = {
        "left_hand_arch": {
            "id": "L",
            "pair": "左手—拱块顶面",
            "kind": "手指指腹—木块面接触",
            "points": lh_pts,
            "note": "沿左手与拱块的接触边界取 5 个指腹接触点；原图两只手都未离手。",
        },
        "right_hand_pillar": {
            "id": "R",
            "pair": "右手—右桥墩外侧",
            "kind": "手指指腹—青绿方墩面接触",
            "points": rh_pts,
            "note": "右手四指指腹与右桥墩外侧的 4 个接触块中心。",
        },
        "arch_left_pillar": {
            "id": "FL",
            "pair": "拱块左脚—左桥墩顶面",
            "kind": "木块—木块面接触",
            "points": [p for p in after_foot_points[:5]],
            "x_range": foot_segments[0]["x_range"] if foot_segments else None,
            "note": "拱足底边与桥墩顶面间距 ≤ 8 px 的接触段；坐标取两者中点。",
        },
        "arch_right_pillar": {
            "id": "FR",
            "pair": "拱块右脚—右桥墩顶面",
            "kind": "木块—木块面接触",
            "points": [p for p in after_foot_points[5:10]],
            "x_range": foot_segments[1]["x_range"] if len(foot_segments) > 1 else None,
            "note": "拱足底边与桥墩顶面间距 ≤ 8 px 的接触段；坐标取两者中点。",
        },
        "block_table": {
            "id": "T",
            "pair": "桥墩—桌面",
            "kind": "木块底面—桌面接触",
            "left_pillar": base_anchors[0] if len(base_anchors) > 0 else [],
            "right_pillar": base_anchors[1] if len(base_anchors) > 1 else [],
            "note": "桥墩底座外轮廓取样点，作为桌面接触锚。",
        },
    }
    before_contacts = {
        "left_hand_arch": {
            "id": "L",
            "pair": "左手—拱块顶面",
            "kind": "手指指腹—木块面接触",
            "points": lh_before,
            "note": "与放稳后同一手—块相对接触，随拱块整体上移 30 px。",
        },
        "right_hand_pillar": {
            "id": "R",
            "pair": "右手—右桥墩外侧",
            "kind": "手指指腹—青绿方墩面接触",
            "points": rh_pts,
            "note": "右手未动，仍扶住右桥墩外侧。",
        },
        "gaps": [
            {"id": "GL", "pair": "拱块左脚—左桥墩顶面", "gap_px": SHIFT,
             "samples": before_gaps[:5]},
            {"id": "GR", "pair": "拱块右脚—右桥墩顶面", "gap_px": SHIFT,
             "samples": before_gaps[5:10]},
        ],
        "block_table": {
            "id": "T",
            "pair": "桥墩—桌面",
            "kind": "木块底面—桌面接触",
            "left_pillar": base_anchors[0] if len(base_anchors) > 0 else [],
            "right_pillar": base_anchors[1] if len(base_anchors) > 1 else [],
            "note": "桥墩未动，底座锚点与放稳后相同。",
        },
    }

    # 复核：放稳后拱块—桥墩恰好 2 段接触；放稳前 0 段；右手始终不碰拱块。
    if len(foot_segments) != 2:
        raise RuntimeError(f"放稳后应检出 2 段拱足接触，实际 {len(foot_segments)}。")
    rh_arch_dist = min_mask_distance(rhand, arch)
    lh_pillar_dist = min_mask_distance(hand, pillars)
    lh_pillar_before_dist = min_mask_distance(shift_mask_up(hand, SHIFT), pillars)
    rh_arch_before_dist = min_mask_distance(rhand, shift_mask_up(arch, SHIFT))
    if rh_arch_dist < 6 or rh_arch_before_dist < 6:
        raise RuntimeError("右手—拱块距离过近，接触状态需要复核。")

    contacts = {
        "schema": 1,
        "asset": "CH-PROP-WOODEN-BLOCKS-CONTACT",
        "title": "小鲸童搭积木桥：拱块放稳前／放稳后手与积木接触点",
        "source": {
            "name": SOURCE.name,
            "path": str(SOURCE.relative_to(PROPOSALS.parent.parent.parent)),
            "sha256": sha256(SOURCE),
            "width": W,
            "height": H,
        },
        "coordinate_system": "像素坐标；原点在左上角，x 向右、y 向下。",
        "generated_by": "compose_wooden_blocks_contact.py（图层合成，非整图重生成）",
        "group_shift": {"dy": -SHIFT, "description": "放稳前把拱块、左手和左袖口圈一起上移 30 px。"},
        "states": {
            "before": {
                "image": BEFORE_PNG.name,
                "description": "拱块两只脚都悬在桥墩顶面上方 30 px；左手仍按住拱块，右手仍扶右桥墩。",
                "contacts": before_contacts,
                "non_contact": {
                    "right_hand_arch": {"mask_min_distance_px": round(rh_arch_before_dist, 1),
                                         "note": "右手未接触拱块；掩膜间最小像素间距，含描边/阴影。"},
                    "left_hand_pillar": {"mask_min_distance_px": round(lh_pillar_before_dist, 1)},
                },
            },
            "after": {
                "image": AFTER_PNG.name,
                "description": "拱块两端落在左右桥墩顶面；左手仍压住拱块，右手仍扶右桥墩。原图逐字节保留。",
                "contacts": after_contacts,
                "non_contact": {
                    "right_hand_arch": {"mask_min_distance_px": round(rh_arch_dist, 1),
                                         "note": "右手未接触拱块。"},
                    "left_hand_pillar": {"mask_min_distance_px": round(lh_pillar_dist, 1)},
                },
            },
        },
    }
    CONTACTS_JSON.write_text(json.dumps(contacts, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")

    # 审计
    diff = np.any(before_arr != a8, axis=2)
    ys, xs = np.where(diff)
    change_bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None
    outside = diff.copy()
    outside[560:1120, 700:1360] = False
    audit = {
        "schema": 1,
        "source_sha256": sha256(SOURCE),
        "before_sha256": sha256(BEFORE_PNG),
        "after_sha256": sha256(AFTER_PNG),
        "after_equals_source_bytes": sha256(AFTER_PNG) == sha256(SOURCE),
        "shift_px": SHIFT,
        "change_bbox": change_bbox,
        "changed_pixels": int(diff.sum()),
        "changed_pixel_ratio": round(float(diff.mean()), 6),
        "outside_region_changed_pixels": int(outside.sum()),
        "mask_pixels": {
            "arch": int(arch.sum()),
            "left_hand": int(hand.sum()),
            "left_cuff": int(cuff.sum()),
            "right_hand": int(rhand.sum()),
            "gap_underlay": int(meta["gap_mask"].sum()),
        },
        "contact_segments_after": len(foot_segments),
        "contact_segments_before": len(foot_segments_before),
        "min_mask_distances_px": {
            "right_hand_arch_after": round(rh_arch_dist, 1),
            "right_hand_arch_before": round(rh_arch_before_dist, 1),
            "left_hand_pillar_after": round(lh_pillar_dist, 1),
            "left_hand_pillar_before": round(lh_pillar_before_dist, 1),
        },
        "layer_sha256": {
            p.name: sha256(p) for p in sorted(LAYERS.glob("*.png"))
        },
        "method": "以原图颜色掩膜分离拱块、左手、左袖口和右手；放稳前帧把拱块+左手+左袖口整体上移 30 px，"
                  "露出区域按相邻纸面/蓝衣/桥洞背景与桥墩顶面补底；未生成整图。",
    }
    AUDIT_JSON.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")

    # 审阅图
    preview_after = src_img.copy()
    preview_before = before_img.copy()
    for name, im in [("wooden-blocks-contact-before-full.webp", preview_before),
                     ("wooden-blocks-contact-after-full.webp", preview_after)]:
        im.resize((1184, 888), Image.LANCZOS).save(REVIEW / name, quality=88)

    crop = (700, 550, 1380, 1200)
    before_img.crop(crop).save(REVIEW / "wooden-blocks-contact-before-closeup.png")
    src_img.crop(crop).save(REVIEW / "wooden-blocks-contact-after-closeup.png")

    # 并排对比
    gap = 24
    sheet = Image.new("RGB", (crop[2] - crop[0], (crop[3] - crop[1]) * 2 + gap), "white")
    sheet.paste(before_img.crop(crop), (0, 0))
    sheet.paste(src_img.crop(crop), (0, crop[3] - crop[1] + gap))
    sheet.save(REVIEW / "wooden-blocks-contact-before-after.png")
    sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(
        REVIEW / "wooden-blocks-contact-before-after.webp", quality=88)

    # 标注
    ann_after = [
        {"id": "L", "color": (190, 30, 30), "points": lh_pts},
        {"id": "R", "color": (110, 40, 180), "points": rh_pts},
        {"id": "FL", "color": (20, 80, 210), "points": [p for p in after_foot_points[:5]],
         "labels": False, "label_pos": after_foot_points[2]},
        {"id": "FR", "color": (20, 80, 210), "points": [p for p in after_foot_points[5:10]],
         "labels": False, "label_pos": after_foot_points[7]},
        {"id": "TL", "color": (140, 90, 40), "points": base_anchors[0]},
        {"id": "TR", "color": (140, 90, 40), "points": base_anchors[1]},
    ]
    ann_before = [
        {"id": "L", "color": (190, 30, 30), "points": lh_before},
        {"id": "R", "color": (110, 40, 180), "points": rh_pts},
        {"id": "GL", "color": (230, 120, 0), "labels": False,
         "points": [before_gaps[2]["arch_point"], before_gaps[2]["pillar_point"]],
         "gap_line": (before_gaps[2]["arch_point"], before_gaps[2]["pillar_point"]),
         "label_text": "GL +30px"},
        {"id": "GR", "color": (230, 120, 0), "labels": False,
         "points": [before_gaps[7]["arch_point"], before_gaps[7]["pillar_point"]],
         "gap_line": (before_gaps[7]["arch_point"], before_gaps[7]["pillar_point"]),
         "label_text": "GR +30px"},
        {"id": "TL", "color": (140, 90, 40), "points": base_anchors[0]},
        {"id": "TR", "color": (140, 90, 40), "points": base_anchors[1]},
    ]
    annotate(before_img, ann_before, REVIEW / "wooden-blocks-contact-before-annotated.png",
             crop=crop, title="BEFORE: arch lifted 30 px")
    annotate(src_img, ann_after, REVIEW / "wooden-blocks-contact-after-annotated.png",
             crop=crop, title="AFTER: arch seated")

    # 空隙特写（两帧上下并排）
    gap_crop = (820, 830, 1320, 1000)
    gw, gh = gap_crop[2] - gap_crop[0], gap_crop[3] - gap_crop[1]
    gap_sheet = Image.new("RGB", (gw * 2, gh * 4 + 16), "white")
    gap_sheet.paste(before_img.crop(gap_crop).resize((gw * 2, gh * 2), Image.LANCZOS), (0, 0))
    gap_sheet.paste(src_img.crop(gap_crop).resize((gw * 2, gh * 2), Image.LANCZOS), (0, gh * 2 + 16))
    gap_sheet.save(REVIEW / "wooden-blocks-contact-gap-closeup.png")

    print("完成：")
    print("  before:", BEFORE_PNG)
    print("  after :", AFTER_PNG)
    print("  audit :", AUDIT_JSON)
    print("  contacts:", CONTACTS_JSON)
    print("  changed pixels:", audit["changed_pixels"], "bbox:", change_bbox,
          "outside:", audit["outside_region_changed_pixels"])


if __name__ == "__main__":
    main()
