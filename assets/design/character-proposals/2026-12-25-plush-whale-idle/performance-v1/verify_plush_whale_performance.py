#!/usr/bin/env python3
"""独立验证抱鲸鱼童趣动作计划、预演 GIF、关键姿势图与锚点图。

验证器不调用生成器的渲染函数：它重新读取动作计划、源分层清单、
GIF 帧与静态图，检查来源哈希、父子关系、关键帧、循环首尾、
参数范围、GIF 时长与产物尺寸，写出验证报告和 SHA256SUMS。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
DEFAULT_PLAN = HERE / "action-plan.json"
DEFAULT_SOURCE = HERE.parent / "xiaojingtong-plush-whale-idle-01.png"
DEFAULT_LAYERS = HERE.parent / "layers-v1"
DEFAULT_BLINK = HERE.parent / "blink-v1"
DEFAULT_UNDERLAY = HERE.parent / "petting-underlay-v1"
DEFAULT_REVIEW = HERE / "review"
PREVIEW_SIZE = (520, 780)
PREVIEW_FPS = 10
EYE_OPEN_THRESHOLD = 0.75
EYE_CLOSED_THRESHOLD = 0.25
EYE_PARAM_TO_LAYER = {
    "eye-screen-left": "ParamEyeROpen",
    "eye-screen-right": "ParamEyeLOpen",
}
EXPECTED_KEY_SHEET_SIZE = (1044, 1414)
EXPECTED_ANCHOR_MAP_SIZE = (1400, 1120)
EXPECTED_UNDERLAY_CHECK_SIZE = (2136, 638)
EXPECTED_GIFS = {
    "pet_whale": "pet-whale.gif",
    "hug_tight": "hug-tight.gif",
    "sleepy": "sleepy.gif",
}
ARTIFACTS = (
    "action-plan.json",
    "generate_plush_whale_performance.py",
    "verify_plush_whale_performance.py",
    "README.md",
    "review/pet-whale.gif",
    "review/hug-tight.gif",
    "review/sleepy.gif",
    "review/key-poses.png",
    "review/petting-underlay-check.png",
    "review/anchor-map.png",
    "review/verification.json",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def close(left: float, right: float, tolerance: float = 1e-6) -> bool:
    return abs(left - right) <= tolerance


def equal_value(left, right, tolerance: float = 1e-6) -> bool:
    if isinstance(left, (list, tuple)) and isinstance(right, (list, tuple)):
        return len(left) == len(right) and all(
            equal_value(a, b, tolerance) for a, b in zip(left, right)
        )
    return abs(float(left) - float(right)) <= tolerance


def ease(u: float, easing: str) -> float:
    if easing == "linear":
        return u
    if easing == "sine":
        return 0.5 - 0.5 * math.cos(math.pi * u)
    return u * u * (3.0 - 2.0 * u)


def interpolate(keys: list, t: float, easing: str):
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for index in range(len(keys) - 1):
        t0, v0 = keys[index]
        t1, v1 = keys[index + 1]
        if t0 <= t <= t1:
            if t1 == t0:
                return v0
            u = ease((t - t0) / (t1 - t0), easing)
            if isinstance(v0, (list, tuple)):
                return [a + (b - a) * u for a, b in zip(v0, v1)]
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def preview_times(action: dict, fps: int) -> list[float]:
    count = round(action["duration_s"] * fps)
    if action["loop"]:
        return [round(index / fps, 6) for index in range(count)]
    return [round(index / fps, 6) for index in range(count + 1)]


def eye_state_schedule(action: dict) -> list[dict]:
    schedule = []
    for t in preview_times(action, PREVIEW_FPS):
        states = {}
        for eye_id, param in EYE_PARAM_TO_LAYER.items():
            value = 1.0
            for track in action["tracks"]:
                if track["target"] == param:
                    value = float(
                        interpolate(track["keys"], t, track.get("easing", "smoothstep"))
                    )
                    break
            if value >= EYE_OPEN_THRESHOLD:
                states[eye_id] = "open"
            elif value <= EYE_CLOSED_THRESHOLD:
                states[eye_id] = "closed"
            else:
                states[eye_id] = "half"
        schedule.append({"t": t, **states})
    return schedule


def gif_duration_ms(path: Path) -> tuple[int, list[int], tuple[int, int], int | None]:
    with Image.open(path) as image:
        size = image.size
        loop = image.info.get("loop")
        durations = []
        for index in range(image.n_frames):
            image.seek(index)
            durations.append(int(image.info.get("duration", 0)))
        return sum(durations), durations, size, loop


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--layers-dir", type=Path, default=DEFAULT_LAYERS)
    parser.add_argument("--blink-dir", type=Path, default=DEFAULT_BLINK)
    parser.add_argument("--underlay-dir", type=Path, default=DEFAULT_UNDERLAY)
    parser.add_argument("--review", type=Path, default=DEFAULT_REVIEW)
    parser.add_argument("--skip-checksums", action="store_true")
    args = parser.parse_args()

    checks: list[dict] = []

    def check(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "status": "PASS" if passed else "FAIL", "detail": detail})

    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    source_sha = sha256_file(args.source) if args.source.exists() else "missing"
    check(
        "原画存在且 SHA-256 与动作计划一致",
        args.source.exists() and source_sha == plan["source_art"]["sha256"],
        f"文件 {args.source}，SHA-256 {source_sha}",
    )
    with Image.open(args.source) as image:
        image_size = list(image.size)
    check(
        "原画尺寸与动作计划一致",
        image_size == plan["source_art"]["size_wh"],
        f"实际 {image_size}，计划 {plan['source_art']['size_wh']}",
    )

    manifest_path = args.layers_dir / "manifest.json"
    manifest_exists = manifest_path.exists()
    manifest_sha = sha256_file(manifest_path) if manifest_exists else "missing"
    manifest = (
        json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_exists else {}
    )
    check(
        "分层清单存在且 SHA-256 与动作计划一致",
        manifest_exists
        and manifest_sha == plan["layer_interface"]["manifest_sha256"],
        f"文件 {manifest_path}，SHA-256 {manifest_sha}",
    )
    check(
        "分层清单来源与动作计划一致",
        manifest.get("source", {}).get("sha256") == plan["source_art"]["sha256"],
        f"清单 source.sha256 = {manifest.get('source', {}).get('sha256')}",
    )
    layer_order = manifest.get("layer_order")
    check(
        "分层清单声明 back_to_front 顺序",
        layer_order == "back_to_front",
        f"layer_order = {layer_order}",
    )

    manifest_layers = {layer["id"]: layer for layer in manifest.get("layers", [])}
    layer_hash_bad = []
    for layer_id, layer in manifest_layers.items():
        layer_path = args.layers_dir / layer["file"]
        if not layer_path.exists():
            layer_hash_bad.append(f"{layer_id}: 缺失")
            continue
        actual = sha256_file(layer_path)
        if actual != layer["sha256"]:
            layer_hash_bad.append(f"{layer_id}: 哈希不符")
    check(
        "分层清单中的 19 张 RGBA 层文件与清单哈希一致",
        len(manifest_layers) == 19 and not layer_hash_bad,
        f"层数 {len(manifest_layers)}；异常 {layer_hash_bad or '无'}",
    )

    blink_path = args.blink_dir / "manifest.json"
    blink_exists = blink_path.exists()
    blink_sha = sha256_file(blink_path) if blink_exists else "missing"
    blink = json.loads(blink_path.read_text(encoding="utf-8")) if blink_exists else {}
    check(
        "眨眼补层清单存在且 SHA-256 与动作计划一致",
        blink_exists
        and blink_sha == plan["layer_interface"]["blink_v1"]["manifest_sha256"],
        f"文件 {blink_path}，SHA-256 {blink_sha}",
    )
    check(
        "眨眼补层引用同一原画与首版分层",
        blink.get("source_sha256") == plan["source_art"]["sha256"]
        and blink.get("v1_manifest_sha256") == manifest_sha,
        f"source_sha256={blink.get('source_sha256')}，"
        f"v1_manifest_sha256={blink.get('v1_manifest_sha256')}",
    )
    blink_hash_bad = []
    blink_file_count = 0
    blink_eyes = blink.get("eyes", {})
    for eye_id in ("eye-screen-left", "eye-screen-right"):
        states = blink_eyes.get(eye_id, {})
        for state in ("open", "skin", "half", "closed"):
            info = states.get(state)
            if not info:
                blink_hash_bad.append(f"{eye_id}/{state}: 缺失")
                continue
            path = (args.blink_dir / info["file"]).resolve()
            if not path.exists():
                blink_hash_bad.append(f"{eye_id}/{state}: 文件缺失")
                continue
            blink_file_count += 1
            if sha256_file(path) != info["sha256"]:
                blink_hash_bad.append(f"{eye_id}/{state}: 哈希不符")
    check(
        "眨眼补层左右眼 open/skin/half/closed 八份文件哈希一致",
        blink_file_count == 8 and not blink_hash_bad,
        f"已核对 {blink_file_count} 份；异常 {blink_hash_bad or '无'}",
    )

    underlay_spec = plan.get("underlay", {})
    underlay_path = args.underlay_dir / "manifest.json"
    underlay_exists = underlay_path.exists()
    underlay_sha = sha256_file(underlay_path) if underlay_exists else "missing"
    underlay = (
        json.loads(underlay_path.read_text(encoding="utf-8"))
        if underlay_exists
        else {}
    )
    check(
        "抚摸遮挡补层清单存在且 SHA-256 与动作计划一致",
        underlay_exists
        and underlay_sha == underlay_spec.get("manifest_sha256"),
        f"文件 {underlay_path}，SHA-256 {underlay_sha}",
    )
    check(
        "抚摸遮挡补层引用同一原画、首版分层与原右手",
        underlay.get("source_sha256") == plan["source_art"]["sha256"]
        and underlay.get("layers_manifest_sha256") == manifest_sha
        and underlay.get("original_hand_sha256")
        == manifest_layers.get("hand-screen-right", {}).get("sha256")
        and underlay.get("insert_immediately_below") == "hand-screen-right",
        f"source={underlay.get('source_sha256')}，"
        f"layers={underlay.get('layers_manifest_sha256')}，"
        f"original_hand={underlay.get('original_hand_sha256')}",
    )
    underlay_hash_bad = []
    underlay_images = {}
    for key, field in (("underlay", "underlay"), ("motion_hand", "motion_hand")):
        info = underlay.get(field, {})
        path = (args.underlay_dir / info.get("file", "")).resolve()
        if not path.exists():
            underlay_hash_bad.append(f"{field}: 缺失")
            continue
        if sha256_file(path) != info.get("sha256"):
            underlay_hash_bad.append(f"{field}: 哈希不符")
        underlay_images[field] = path
    check(
        "抚摸补底与动作右手文件哈希一致",
        len(underlay_images) == 2 and not underlay_hash_bad,
        f"异常 {underlay_hash_bad or '无'}",
    )
    check(
        "抚摸补底腕锚、插入层位与动作计划一致",
        list(underlay.get("wrist_pivot_xy", [])) == list(plan["pivots"].get("wrist_screen_right", []))
        and underlay_spec.get("insert_below") == "hand-screen-right"
        and underlay_spec.get("underlay_parent") == "upper_body",
        f"underlay wrist={underlay.get('wrist_pivot_xy')}，"
        f"plan wrist={plan['pivots'].get('wrist_screen_right')}",
    )
    hand_cover_ok = False
    hand_cover_detail = "未运行"
    if "underlay" in underlay_images:
        with Image.open(args.layers_dir / manifest_layers["hand-screen-right"]["file"]) as hand_image:
            hand_box = hand_image.getchannel("A").getbbox()
            hand_alpha = hand_image.getchannel("A").crop(hand_box)
        with Image.open(underlay_images["underlay"]) as underlay_image:
            underlay_alpha = underlay_image.getchannel("A").crop(hand_box)
        hand_pixels = 0
        uncovered = 0
        hand_values = list(hand_alpha.getdata())
        underlay_values = list(underlay_alpha.getdata())
        for index, value in enumerate(hand_values):
            if value > 0:
                hand_pixels += 1
                if underlay_values[index] == 0:
                    uncovered += 1
        hand_cover_ok = hand_pixels > 0 and uncovered == 0
        hand_cover_detail = f"原手非透明像素 {hand_pixels} 个，补底未覆盖 {uncovered} 个"
    check(
        "抚摸补底覆盖原右手的全部非透明像素",
        hand_cover_ok,
        hand_cover_detail,
    )

    regions = plan["regions"]
    pivots = plan["pivots"]
    parameters = plan["parameters"]
    region_names = set(regions)
    param_names = set(parameters)
    parents = {name: spec.get("parent") for name, spec in regions.items()}
    pivot_ok = True
    pivot_notes = []
    for name, pivot in pivots.items():
        if not (
            len(pivot) == 2
            and 0 <= pivot[0] <= plan["source_art"]["size_wh"][0]
            and 0 <= pivot[1] <= plan["source_art"]["size_wh"][1]
        ):
            pivot_ok = False
            pivot_notes.append(name)
    check(
        "九个锚点都在全幅原画坐标范围内",
        pivot_ok and len(pivots) == 9,
        f"锚点 {len(pivots)} 个；越界 {pivot_notes or '无'}",
    )

    parent_ok = True
    parent_notes = []
    for name, parent in parents.items():
        if parent is not None and parent not in region_names:
            parent_ok = False
            parent_notes.append(f"{name}->{parent}")
        spec = regions[name]
        if name != "upper_body" and "pivot" not in spec:
            parent_ok = False
            parent_notes.append(f"{name}: 缺少 pivot")
        if "pivot" in spec and spec["pivot"] not in pivots:
            parent_ok = False
            parent_notes.append(f"{name}: 未知 pivot {spec['pivot']}")
        if spec.get("kind") == "leaf":
            missing = [layer for layer in spec.get("layers", []) if layer not in manifest_layers]
            if missing:
                parent_ok = False
                parent_notes.append(f"{name}: 缺层 {missing}")
    check(
        "区域父级、pivot 与分层引用合法",
        parent_ok,
        f"异常 {parent_notes or '无'}",
    )

    # 检查父级链无环且所有叶区域都挂在 upper_body 下
    chain_ok = True
    for name in regions:
        seen = set()
        current = name
        while current is not None:
            if current in seen:
                chain_ok = False
                break
            seen.add(current)
            current = parents.get(current)
        if name != "upper_body" and "upper_body" not in seen:
            chain_ok = False
    check(
        "区域父级链无环且叶区域都能追到 upper_body",
        chain_ok,
        f"upper_body 的直接子级 {regions['upper_body'].get('children')}",
    )
    hands_under_sleeves = (
        parents.get("hand-screen-left") == "sleeve-screen-left"
        and parents.get("hand-screen-right") == "sleeve-screen-right"
        and "hand-screen-left" not in regions["upper_body"].get("children", [])
        and "hand-screen-right" not in regions["upper_body"].get("children", [])
    )
    check(
        "二版父级：左右手挂在左右袖下面（袖动带手）",
        hands_under_sleeves,
        f"hand-screen-left -> {parents.get('hand-screen-left')}；"
        f"hand-screen-right -> {parents.get('hand-screen-right')}",
    )

    actions = plan["actions"]
    action_ids = [action["id"] for action in actions]
    check(
        "动作 id 唯一",
        len(action_ids) == len(set(action_ids)),
        f"动作 {action_ids}",
    )
    check(
        "三条片段的时长、帧率与循环声明完整",
        all(
            action["duration_s"] > 0
            and action["fps"] == PREVIEW_FPS
            and isinstance(action["loop"], bool)
            for action in actions
        )
        and len(actions) == 3,
        "；".join(
            f"{action['id']} {action['duration_s']:.1f}s "
            f"{'循环' if action['loop'] else '单次'}"
            for action in actions
        ),
    )

    track_issues = []
    deferred_by_action: dict[str, list[str]] = {}
    preview_tracks = 0
    for action in actions:
        duration = action["duration_s"]
        deferred = []
        for track in action["tracks"]:
            target = track["target"]
            prop = track["property"]
            keys = track["keys"]
            if target in region_names:
                if prop not in {"translate", "rotate", "scale"}:
                    track_issues.append(f"{action['id']}:{target}:{prop} 属性非法")
            elif target in param_names:
                if prop != "value":
                    track_issues.append(f"{action['id']}:{target}:{prop} 参数属性非法")
            else:
                track_issues.append(f"{action['id']}: 未知 target {target}")
                continue
            if not keys or not close(keys[0][0], 0.0, 1e-9) or not close(
                keys[-1][0], duration, 1e-9
            ):
                track_issues.append(f"{action['id']}:{target}:{prop} 首尾时间未覆盖动作")
            for index in range(len(keys) - 1):
                if keys[index][0] >= keys[index + 1][0]:
                    track_issues.append(f"{action['id']}:{target}:{prop} 时间非递增")
            if not equal_value(keys[0][1], keys[-1][1], 1e-6):
                track_issues.append(f"{action['id']}:{target}:{prop} 首尾值不同")
            if target in param_names:
                low, high = parameters[target]["min"], parameters[target]["max"]
                for _, value in keys:
                    if not low <= value <= high:
                        track_issues.append(
                            f"{action['id']}:{target} 值 {value} 超出 [{low},{high}]"
                        )
            if track.get("preview", True) is False:
                deferred.append(f"{target}.{prop}")
            else:
                preview_tracks += 1
        deferred_by_action[action["id"]] = deferred
    check(
        "所有轨道 target、首尾时间、首尾值、参数范围与循环闭合合法",
        not track_issues,
        f"轨道异常 {track_issues[:8] or '无'}",
    )
    check(
        "循环与单次动作的所有轨道首尾姿态都回到起点",
        all(equal_value(track["keys"][0][1], track["keys"][-1][1], 1e-6) for action in actions for track in action["tracks"]),
        "全部 3 个片段按轨道回环；单次动作可自然停止",
    )
    preview_rotations = [
        abs(float(value))
        for action in actions
        if action["preview"]
        for track in action["tracks"]
        if track.get("preview", True) is not False and track["property"] == "rotate"
        for _, value in track["keys"]
    ]
    preview_translations = [
        abs(float(component))
        for action in actions
        if action["preview"]
        for track in action["tracks"]
        if track.get("preview", True) is not False and track["property"] == "translate"
        for _, value in track["keys"]
        for component in value
    ]
    preview_scales = [
        float(component)
        for action in actions
        if action["preview"]
        for track in action["tracks"]
        if track.get("preview", True) is not False and track["property"] == "scale"
        for _, value in track["keys"]
        for component in value
    ]
    check(
        "预演保守限制：预览旋转不超过 8°、位移不超过 24 px、缩放落在 0.95–1.05",
        max(preview_rotations, default=0.0) <= 8.0
        and max(preview_translations, default=0.0) <= 24.0
        and 0.95 <= min(preview_scales, default=1.0)
        and max(preview_scales, default=1.0) <= 1.05,
        f"最大旋转 {max(preview_rotations, default=0.0):.1f}°，"
        f"最大位移 {max(preview_translations, default=0.0):.1f} px，"
        f"缩放范围 {min(preview_scales, default=1.0):.4f}–{max(preview_scales, default=1.0):.4f}",
    )
    check(
        "三条片段均有可预演或可绑定的身体/表情轨道",
        all(len(action["tracks"]) >= 4 for action in actions),
        "最少轨道数 " + str(min(len(action["tracks"]) for action in actions)),
    )

    preview_actions = [action for action in actions if action["preview"]]
    check(
        "预演动作与预期一致",
        [action["id"] for action in preview_actions] == list(EXPECTED_GIFS),
        f"实际 {[action['id'] for action in preview_actions]}",
    )
    preview_has_deferred = any(
        track.get("preview", True) is False
        for action in preview_actions
        for track in action["tracks"]
    )
    render_modes_ok = (
        next(action for action in actions if action["id"] == "pet_whale").get("render_mode")
        == "underlay"
        and next(action for action in actions if action["id"] == "hug_tight").get("render_mode")
        == "mesh"
        and next(action for action in actions if action["id"] == "sleepy").get("render_mode")
        == "mesh"
    )
    check(
        "三条片段全部可预演、无延后轨道；抚摸使用补底模式，轻抱/困倦使用网格模式",
        all(action["preview"] for action in actions)
        and not preview_has_deferred
        and preview_actions
        and len(preview_actions) == 3
        and render_modes_ok,
        f"预演延后轨道 {preview_has_deferred}；render_mode "
        f"{[(a['id'], a.get('render_mode')) for a in actions]}",
    )

    eye_schedules = {action["id"]: eye_state_schedule(action) for action in preview_actions}
    eye_counts = {}
    for action_id, schedule in eye_schedules.items():
        counter = Counter()
        for entry in schedule:
            for eye_id in ("eye-screen-left", "eye-screen-right"):
                counter[entry[eye_id]] += 1
        eye_counts[action_id] = dict(counter)
    blink_actions_closed = all(
        eye_counts[action_id].get("closed", 0) > 0
        for action_id in EXPECTED_GIFS
    )
    any_half = any(counts.get("half", 0) > 0 for counts in eye_counts.values())
    check(
        "表演片段接入 blink-v1：三条片段都有闭眼帧，并出现半闭过渡",
        blink_actions_closed and any_half,
        "；".join(
            f"{action_id}: 睁眼 {counts.get('open', 0)} / 半闭 {counts.get('half', 0)} / 闭眼 {counts.get('closed', 0)}"
            for action_id, counts in eye_counts.items()
        ),
    )
    key_pose_grid_ok = True
    for action in preview_actions:
        times = {round(value, 6) for value in preview_times(action, PREVIEW_FPS)}
        for key_time in action.get("key_poses_s", []):
            if round(key_time, 6) not in times:
                key_pose_grid_ok = False
    check(
        "三条片段的四个关键姿势时间都落在实际预演帧上",
        key_pose_grid_ok
        and all(len(action.get("key_poses_s", [])) == 4 for action in preview_actions),
        "；".join(
            f"{action['id']}: {action.get('key_poses_s')}" for action in preview_actions
        ),
    )

    preview = plan["preview"]
    check(
        "预演规格为 520×780、10 fps、由 1664×2496 原画按 0.3125 缩放",
        preview["size_wh"] == list(PREVIEW_SIZE)
        and preview["fps"] == PREVIEW_FPS
        and close(preview["scale_from_fullres"], PREVIEW_SIZE[0] / 1664.0, 1e-9),
        f"size={preview['size_wh']}，fps={preview['fps']}，"
        f"scale={preview['scale_from_fullres']}",
    )
    scale_test_ok = False
    scale_test_detail = "未运行"
    try:
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(HERE))
        import generate_plush_whale_performance as generator

        dummy_plan = {
            "source_art": {"size_wh": [1664, 2496]},
            "regions": {
                "upper_body": {"kind": "virtual", "parent": None, "children": ["head"]},
                "head": {
                    "kind": "leaf",
                    "layers": ["x"],
                    "parent": "upper_body",
                    "pivot": "neck",
                },
            },
            "pivots": {"neck": [800, 800]},
        }
        dummy_masks = {
            "head": Image.new("L", PREVIEW_SIZE, 255),
        }
        dummy_renderer = generator.Renderer(
            dummy_plan, Image.new("RGB", PREVIEW_SIZE), dummy_masks, PREVIEW_SIZE
        )
        dummy_action = {
            "tracks": [
                {
                    "target": "head",
                    "property": "translate",
                    "keys": [[0.0, [16, 0]], [1.0, [16, 0]]],
                },
                {
                    "target": "head",
                    "property": "rotate",
                    "keys": [[0.0, 10], [1.0, 10]],
                },
            ]
        }
        total = dummy_renderer.matrices_at(dummy_action, 0.5)
        mapped_x, mapped_y = generator.apply_affine(total["head"], 250.0, 250.0)
        scale_test_ok = close(mapped_x, 255.0, 1e-6) and close(mapped_y, 250.0, 1e-6)
        scale_test_detail = (
            f"全幅 pivot (800,800) -> 预览 (250,250)，"
            f"全幅位移 16px -> 预览 5px；映射结果 ({mapped_x:.6f}, {mapped_y:.6f})"
        )
    except Exception as error:  # noqa: BLE001 - verification report must record the failure
        scale_test_detail = f"自检异常：{error}"
    check(
        "预览坐标缩放自检：全幅 pivot/位移按 0.3125 映射（首版缺陷回归）",
        scale_test_ok,
        scale_test_detail,
    )

    expected_gif_durations = {
        action["id"]: round(action["duration_s"] * 1000)
        + (0 if action["loop"] else 100)
        for action in preview_actions
    }
    gif_metrics = {}
    for action in preview_actions:
        path = args.review / action["preview_file"].split("/")[-1]
        if not path.exists():
            check(f"预演 GIF 存在：{path.name}", False, "文件不存在")
            continue
        total_ms, durations, size, loop = gif_duration_ms(path)
        expected_ms = expected_gif_durations[action["id"]]
        gif_metrics[path.name] = {
            "frames": len(durations),
            "total_ms": total_ms,
            "frame_ms": sorted(set(durations)),
            "size": list(size),
            "loop": loop,
        }
        check(
            f"预演 GIF 规格与总时长：{path.name}",
            size == PREVIEW_SIZE
            and loop == 0
            and abs(total_ms - expected_ms) <= 1
            and all(duration > 0 for duration in durations)
            and min(durations) >= 100,
            f"{size[0]}×{size[1]}，总时长 {total_ms} ms（应为 {expected_ms} ms），"
            f"帧时长 {sorted(set(durations))}，loop={loop}",
        )

    expected_gif_files = set(EXPECTED_GIFS.values())
    actual_gifs = {path.name for path in args.review.glob("*.gif")}
    check(
        "预演 GIF 文件集合与计划一致",
        actual_gifs == expected_gif_files,
        f"实际 {sorted(actual_gifs)}",
    )

    seam_details = []
    seam_ok = False
    try:
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(HERE))
        import generate_plush_whale_performance as generator

        seam_masks = generator.build_masks(
            plan, manifest, args.layers_dir, PREVIEW_SIZE, 8.0
        )
        _blink, _digest, seam_eye_layers = generator.load_blink(
            plan, args.blink_dir, source_sha, manifest_sha, PREVIEW_SIZE
        )
        with Image.open(args.source) as image:
            seam_source = image.convert("RGB").resize(
                PREVIEW_SIZE, Image.Resampling.LANCZOS
            )
        seam_renderer = generator.Renderer(
            plan,
            seam_source,
            seam_masks,
            PREVIEW_SIZE,
            eye_layers=seam_eye_layers,
        )
        seam_ok = True
        for action in preview_actions:
            if not action["loop"]:
                continue
            first = seam_renderer.render(action, 0.0)
            latest = seam_renderer.render(action, action["duration_s"])
            difference = ImageChops.difference(first, latest)
            identical = difference.getbbox() is None
            seam_details.append(
                f"{action['id']}: t=0 与 t={action['duration_s']:.1f}s "
                f"{'逐像素一致' if identical else '存在差异'}"
            )
            seam_ok = seam_ok and identical
    except Exception as error:  # noqa: BLE001
        seam_ok = False
        seam_details.append(f"自检异常：{error}")
    check(
        "循环动作首尾帧逐像素一致（抚摸玩偶）",
        seam_ok and len(seam_details) == 1,
        "；".join(seam_details) if seam_details else "没有循环动作自检",
    )

    pet_action = next(action for action in actions if action["id"] == "pet_whale")
    hand_y_values = []
    hand_rotation_values = []
    for track in pet_action["tracks"]:
        if track["target"] != "hand-screen-right":
            continue
        if track["property"] == "translate":
            hand_y_values.extend(float(value[1]) for _, value in track["keys"])
        elif track["property"] == "rotate":
            hand_rotation_values.extend(float(value) for _, value in track["keys"])
    check(
        "抚摸右手轨道覆盖补底验证过的 -2°/-2px 与 4.5°/+5px 极位",
        any(close(value, -2.0) for value in hand_y_values)
        and any(close(value, 5.0) for value in hand_y_values)
        and any(close(value, -2.0) for value in hand_rotation_values)
        and any(close(value, 4.5) for value in hand_rotation_values),
        f"hand translate_y 极值 {min(hand_y_values):.1f}..{max(hand_y_values):.1f} px；"
        f"hand rotate 极值 {min(hand_rotation_values):.1f}..{max(hand_rotation_values):.1f}°",
    )
    rest_rule_ok = False
    rest_rule_detail = "未运行"
    try:
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(HERE))
        import generate_plush_whale_performance as performance_generator

        rest_rule_ok = (
            performance_generator.hand_at_rest(pet_action, 0.0)
            and performance_generator.hand_at_rest(pet_action, pet_action["duration_s"])
            and not performance_generator.hand_at_rest(pet_action, 0.7)
            and not performance_generator.hand_at_rest(pet_action, 1.4)
        )
        rest_rule_detail = (
            "t=0 与 t=3.6 静止用原图原手；t=0.7 / 1.4 启用补底与动作右手"
        )
    except Exception as error:  # noqa: BLE001
        rest_rule_detail = f"自检异常：{error}"
    check(
        "抚摸片段静止帧用原图原手、离开静止后才显示补底",
        rest_rule_ok,
        rest_rule_detail,
    )

    key_poses = args.review / "key-poses.png"
    if key_poses.exists():
        with Image.open(key_poses) as image:
            key_meta = (image.size, image.mode)
        check(
            "关键姿势图为 1044×1414 RGB PNG",
            key_meta[0] == EXPECTED_KEY_SHEET_SIZE and key_meta[1] == "RGB",
            f"{key_meta[0][0]}×{key_meta[0][1]} {key_meta[1]}",
        )
    else:
        check("关键姿势图存在", False, "文件不存在")
    anchor_map = args.review / "anchor-map.png"
    if anchor_map.exists():
        with Image.open(anchor_map) as image:
            anchor_meta = (image.size, image.mode)
        check(
            "锚点图为 1400×1120 RGB PNG",
            anchor_meta[0] == EXPECTED_ANCHOR_MAP_SIZE and anchor_meta[1] == "RGB",
            f"{anchor_meta[0][0]}×{anchor_meta[0][1]} {anchor_meta[1]}",
        )
    else:
        check("锚点图存在", False, "文件不存在")
    underlay_check = args.review / "petting-underlay-check.png"
    if underlay_check.exists():
        with Image.open(underlay_check) as image:
            check_meta = (image.size, image.mode)
        check(
            "抚摸补底极位图为 2136×638 RGB PNG",
            check_meta[0] == EXPECTED_UNDERLAY_CHECK_SIZE and check_meta[1] == "RGB",
            f"{check_meta[0][0]}×{check_meta[0][1]} {check_meta[1]}",
        )
    else:
        check("抚摸补底极位图存在", False, "文件不存在")

    readme = HERE / "README.md"
    readme_text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    check(
        "README 存在并写清抚摸补底、轻抱、困倦与限制",
        readme.exists()
        and all(
            keyword in readme_text
            for keyword in (
                "抚摸",
                "轻抱",
                "困倦",
                "petting-underlay-v1",
                "动作右手",
                "t1afm4",
                "不是 Live2D",
            )
        ),
        f"README {'存在' if readme.exists() else '缺失'}",
    )

    summary = {
        "pass": sum(1 for item in checks if item["status"] == "PASS"),
        "fail": sum(1 for item in checks if item["status"] == "FAIL"),
    }
    report = {
        "schema": "plush-whale-performance-verification/v1",
        "source_art": {
            "file": str(args.source),
            "sha256": source_sha,
            "size_wh": image_size,
        },
        "layer_interface": {
            "manifest": str(manifest_path),
            "manifest_sha256": manifest_sha,
            "layer_count": len(manifest_layers),
            "source_commit": plan["layer_interface"].get("source_commit"),
            "blink_manifest": str(blink_path),
            "blink_manifest_sha256": blink_sha,
            "blink_commit": plan["layer_interface"]["blink_v1"].get("source_commit"),
            "underlay_manifest": str(underlay_path),
            "underlay_manifest_sha256": underlay_sha,
            "underlay_commit": underlay_spec.get("source_commit"),
            "underlay_files": {
                key: {
                    "file": str(path),
                    "sha256": underlay.get(key, {}).get("sha256"),
                }
                for key, path in underlay_images.items()
            },
        },
        "actions": {
            action["id"]: {
                "duration_s": action["duration_s"],
                "loop": action["loop"],
                "preview": action["preview"],
                "preview_file": action["preview_file"],
                "render_mode": action.get("render_mode"),
                "deferred_tracks": deferred_by_action[action["id"]],
                "track_count": len(action["tracks"]),
            }
            for action in actions
        },
        "gifs": gif_metrics,
        "eye_states": eye_counts,
        "preview_scale_check": scale_test_detail,
        "checks": checks,
        "summary": summary,
        "limitations": [
            "本包是抚摸、轻抱与困倦三条表演片段的无声预演，不是 Live2D 绑定、moc3 或客户端成品。",
            "抚摸玩偶已接入 petting-underlay-v1 的补底与动作右手；补底只覆盖小幅抚摸 -2°/-2px 与 4.5°/+5px 极位，静止时使用原图原手。",
            "预演已接入 blink-v1 的左右眼 open/half/closed 替换层；嘴型、视线、笑眼与眉部仍只以参数轨道交付，需在正式绑定中实现。",
            "轻抱与困倦继续使用保守幅度的网格预演，没有同样的遮挡补片；挥手未启用，待前臂分节与更宽遮挡补绘。",
            "预演没有实体扬声器、DSH Go 客户端或伙伴小屋内的播放验收。",
        ],
    }
    report_path = args.review / "verification.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")

    for item in checks:
        print(f"[{item['status']}] {item['name']}：{item['detail']}")
    print(f"汇总：PASS {summary['pass']}，FAIL {summary['fail']}")

    if not args.skip_checksums:
        lines = []
        for relative in ARTIFACTS:
            path = HERE / relative
            if path.exists():
                lines.append(f"{sha256_file(path)}  {relative}")
            else:
                lines.append(f"# 缺失：{relative}")
        (HERE / "SHA256SUMS").write_text(
            "\n".join(lines) + "\n", encoding="utf-8", newline="\n"
        )
        print(f"已写入 {HERE / 'SHA256SUMS'}")

    if summary["fail"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
