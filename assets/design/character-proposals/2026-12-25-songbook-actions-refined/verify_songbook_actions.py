#!/usr/bin/env python3
"""独立验证歌本读谱、抬眼与无声哼唱的轨道、嘴型层、预演与对照。"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
DEFAULT_PLAN = HERE / "action-plan.json"
REPO_ROOT = HERE.parents[3]
LIVE2D_PARAMS = REPO_ROOT / "source/live2d/mochi-project-1.2/deepy-boy.mochi/parameters.json"
LIVE2D_COMMANDS = REPO_ROOT / "source/live2d/rig/motion-pack-01-commands.json"
ARTIFACTS = (
    "action-plan.json",
    "generate_songbook_actions.py",
    "verify_songbook_actions.py",
    "README.md",
    "review/reading.gif",
    "review/look-up.gif",
    "review/singing.gif",
    "review/read-look-sing.gif",
    "review/key-poses.png",
    "review/mouth-check.png",
    "review/verification.json",
)
EXPECTED_GIFS = {
    "reading": ("reading.gif", 3700),
    "look_up": ("look-up.gif", 2900),
    "singing": ("singing.gif", 4800),
}
EXPECTED_SEQUENCE = ("read-look-sing.gif", 11200, 112)
EXPECTED_ACTION_IDS = ["reading", "look_up", "singing"]
EXPECTED_KEY_SHEET_SIZE = (1044, 1414)
ORIGINAL_SOURCE_FILE = "../2026-12-25-seedream55-songbook-candidate-01.png"
ORIGINAL_SOURCE_SHA256 = "21442f84c533bbc3d4ae492f07c5a1c4c4a1516198986b23a4ddf81746b7a0b7"
BOOK_CHANGED_BOX = (278, 976, 784, 1150)
EXPECTED_MOUTH_CHECK_SIZE = (1776, 652)
PREVIEW_SIZE = (520, 780)
PREVIEW_FPS = 10


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def ease(u: float, easing: str) -> float:
    if easing == "linear":
        return u
    if easing == "sine":
        return 0.5 - 0.5 * math.cos(math.pi * u)
    return u * u * (3.0 - 2.0 * u)


def interpolate(keys: list, t: float, easing: str = "smoothstep"):
    if not keys:
        raise ValueError("空关键帧")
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


def track_value(action: dict, target: str, prop: str, t: float, default=None):
    for track in action["tracks"]:
        if track["target"] == target and track["property"] == prop:
            return interpolate(track["keys"], t, track.get("easing", "smoothstep"))
    return default


def pose_matches(plan: dict, action: dict, t: float, pose_name: str, tolerance: float = 1e-5) -> tuple[bool, list[str]]:
    pose = plan["poses"][pose_name]
    problems = []
    for target, expected in pose.items():
        if target in plan["regions"]:
            for prop in ("translate", "rotate", "scale"):
                default = {"translate": [0.0, 0.0], "rotate": 0.0, "scale": [1.0, 1.0]}[prop]
                actual = track_value(action, target, prop, t, default)
                want = expected.get(prop, default)
                if isinstance(want, list):
                    ok = all(abs(float(a) - float(b)) <= tolerance for a, b in zip(actual, want))
                else:
                    ok = abs(float(actual) - float(want)) <= tolerance
                if not ok:
                    problems.append(f"{target}.{prop}: {actual} != {want}")
        else:
            actual = track_value(action, target, "value", t, None)
            if actual is None or abs(float(actual) - float(expected)) > tolerance:
                problems.append(f"{target}: {actual} != {expected}")
    return not problems, problems


def preview_times(action: dict, fps: int) -> list[float]:
    count = round(action["duration_s"] * fps)
    if action["loop"]:
        return [round(index / fps, 6) for index in range(count)]
    return [round(index / fps, 6) for index in range(count + 1)]


def mouth_state(value: float, open_min: float, half_min: float) -> str:
    if value >= open_min:
        return "open"
    if value >= half_min:
        return "half"
    return "closed"


def gif_metrics(path: Path) -> tuple[int, list[int], tuple[int, int], int | None]:
    with Image.open(path) as image:
        durations = []
        for index in range(image.n_frames):
            image.seek(index)
            durations.append(int(image.info.get("duration", 0)))
        return sum(durations), durations, image.size, image.info.get("loop")


def ellipse_contains(center: tuple[float, float], radius: tuple[float, float], x: float, y: float) -> bool:
    dx = (x - center[0]) / radius[0]
    dy = (y - center[1]) / radius[1]
    return dx * dx + dy * dy <= 1.0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    args = parser.parse_args()

    checks: list[dict] = []

    def check(name: str, ok: bool, detail: str) -> None:
        checks.append(
            {
                "name": name,
                "status": "PASS" if ok else "FAIL",
                "detail": detail,
            }
        )

    plan_exists = args.plan.exists()
    plan = load_json(args.plan) if plan_exists else {}
    source_path = (HERE / plan.get("source", {}).get("file", "")).resolve()
    source_exists = source_path.exists()
    source_sha = sha256_file(source_path) if source_exists else "missing"
    source = Image.open(source_path).convert("RGB") if source_exists else None

    check(
        "计划存在、schema 与任务号正确",
        plan_exists and plan.get("schema") == "songbook-actions/v2" and plan.get("task") == "tqlm1h",
        f"schema={plan.get('schema')}，task={plan.get('task')}",
    )
    check(
        "歌本底稿存在且 SHA-256/尺寸与计划一致",
        source_exists
        and source_sha == plan.get("source", {}).get("sha256")
        and source is not None
        and list(source.size) == list(plan.get("source", {}).get("size_wh", [])),
        f"文件 {source_path}，SHA-256 {source_sha}",
    )

    mouth_spec = plan.get("mouth_layers", {})
    mouth_manifest_path = (HERE / mouth_spec.get("manifest", "")).resolve()
    mouth_manifest_exists = mouth_manifest_path.exists()
    mouth_manifest_sha = sha256_file(mouth_manifest_path) if mouth_manifest_exists else "missing"
    mouth_manifest = load_json(mouth_manifest_path) if mouth_manifest_exists else {}
    mouth_layers: dict[str, Image.Image] = {}
    mouth_files_ok = True
    mouth_file_details = []
    if mouth_manifest_exists:
        for state in ("half", "closed"):
            info = mouth_manifest.get("states", {}).get(state, {})
            path = (mouth_manifest_path.parent / info.get("file", "")).resolve()
            expected = info.get("sha256")
            actual = sha256_file(path) if path.exists() else "missing"
            if expected != mouth_spec.get(f"{state}_sha256") or actual != expected:
                mouth_files_ok = False
            if path.exists():
                with Image.open(path) as image:
                    mouth_layers[state] = image.convert("RGBA").resize(PREVIEW_SIZE, Image.Resampling.LANCZOS)
                mouth_file_details.append(f"{state}: {'相符' if actual == expected else '不符'}")
            else:
                mouth_files_ok = False
                mouth_file_details.append(f"{state}: 缺失")
    else:
        mouth_files_ok = False
    check(
        "嘴型清单存在、哈希一致；口型层建立在原候选面部，精修差异只在书页",
        mouth_manifest_exists
        and mouth_manifest_sha == mouth_spec.get("manifest_sha256")
        and mouth_manifest.get("source", {}).get("sha256") == ORIGINAL_SOURCE_SHA256
        and mouth_manifest.get("task") == mouth_spec.get("task")
        and mouth_manifest.get("for_task") == "t2ti40",
        f"清单 {mouth_manifest_path}，SHA-256 {mouth_manifest_sha}，task={mouth_manifest.get('task')}",
    )

    refined_spec = plan.get("refined_page", {})
    original_path = (HERE / refined_spec.get("original_file", ORIGINAL_SOURCE_FILE)).resolve()
    original_source = None
    if original_path.exists():
        with Image.open(original_path) as image:
            original_source = image.convert("RGB")
    diff_bbox = None
    if source is not None and original_source is not None:
        diff_bbox = ImageChops.difference(original_source, source).getbbox()
    mouth_edit_box = tuple(mouth_manifest.get("edit", {}).get("bbox_xyxy", []))
    no_mouth_overlap = bool(mouth_edit_box) and diff_bbox is not None and not (
        diff_bbox[0] < mouth_edit_box[2]
        and diff_bbox[2] > mouth_edit_box[0]
        and diff_bbox[1] < mouth_edit_box[3]
        and diff_bbox[3] > mouth_edit_box[1]
    )
    check(
        "精修歌本页只改书页 (278,976)–(784,1150)，与 tmnbs1 嘴部编辑区不相交，脸、手、袖、胸章与背景像素不变",
        original_source is not None
        and sha256_file(original_path) == ORIGINAL_SOURCE_SHA256
        and list(original_source.size) == list(source.size)
        and diff_bbox == BOOK_CHANGED_BOX
        and no_mouth_overlap,
        f"原候选 {original_path.name}，差异 bbox={diff_bbox}，嘴部编辑 bbox={mouth_edit_box}",
    )
    check(
        "嘴型 half/closed 文件哈希与计划和嘴型清单一致",
        mouth_files_ok and set(mouth_layers) == {"half", "closed"},
        "；".join(mouth_file_details) or "没有核对到层",
    )

    # Live2D v1.2.0-rc.1 核心参数与目标资源。
    live2d_spec = plan.get("live2d_core", {})
    live2d_params_ok = False
    live2d_params_detail = "Live2D 参数清单缺失"
    if LIVE2D_PARAMS.exists():
        model_params = {
            item["exportId"]: {"min": item["min"], "max": item["max"], "default": item["default"]}
            for item in load_json(LIVE2D_PARAMS).get("parameters", [])
        }
        plan_params = plan.get("parameters", {})
        live2d_params_ok = all(
            name in model_params
            and plan_params.get(name, {}).get("min") == model_params[name]["min"]
            and plan_params.get(name, {}).get("max") == model_params[name]["max"]
            and plan_params.get(name, {}).get("default") == model_params[name]["default"]
            for name in model_params
        ) and len(plan_params) == len(model_params)
        live2d_params_detail = f"模型参数 {len(model_params)} 个，计划参数 {len(plan_params)} 个"
    check(
        "Live2D 核心参数名称、范围与 v1.2.0-rc.1 模型一致",
        live2d_params_ok,
        live2d_params_detail,
    )
    live2d_resources_ok = False
    live2d_resources_detail = "Live2D 动作命令缺失"
    if LIVE2D_COMMANDS.exists():
        commands = load_json(LIVE2D_COMMANDS)
        motion_names = {
            command.get("args", {}).get("name")
            for command in commands
            if command.get("name") == "motion.create"
        }
        expression_names = {
            command.get("args", {}).get("name")
            for command in commands
            if command.get("name") == "expression.create"
        }
        live2d_resources_ok = (
            set(live2d_spec.get("target_actions", [])) <= motion_names
            and set(live2d_spec.get("target_expressions", [])) <= expression_names
        )
        live2d_resources_detail = (
            f"动作 {sorted(live2d_spec.get('target_actions', []))}，"
            f"表情 {sorted(live2d_spec.get('target_expressions', []))}"
        )
    check(
        "计划引用的 Live2D 哼唱/微笑动作与表情在 v1.2.0-rc.1 中存在",
        live2d_resources_ok,
        live2d_resources_detail,
    )

    # 区域、遮罩和锚点。
    regions = plan.get("regions", {})
    pivots = plan.get("pivots", {})
    masks = plan.get("masks", {})
    parents = {name: spec.get("parent") for name, spec in regions.items()}
    region_ok = True
    region_bad = []
    for name, spec in regions.items():
        if spec.get("mask") not in masks:
            region_ok = False
            region_bad.append(f"{name}: mask 缺失")
        if spec.get("pivot") is not None and spec.get("pivot") not in pivots:
            region_ok = False
            region_bad.append(f"{name}: pivot 缺失")
    for name, spec in masks.items():
        if spec.get("kind") != "ellipse":
            region_ok = False
            region_bad.append(f"{name}: 非椭圆遮罩")
            continue
        cx, cy = spec.get("center_xy", [0, 0])
        rx, ry = spec.get("radius_xy", [0, 0])
        width, height = plan.get("source", {}).get("size_wh", [0, 0])
        if cx - rx < 0 or cy - ry < 0 or cx + rx > width or cy + ry > height:
            region_ok = False
            region_bad.append(f"{name}: 遮罩越过全幅")
    check(
        "区域、遮罩、pivot 引用完整且遮罩未越过全幅",
        region_ok,
        "；".join(region_bad) or "无异常",
    )
    parents_ok = True
    for name in regions:
        seen = []
        current = name
        while current is not None:
            if current in seen:
                parents_ok = False
                break
            seen.append(current)
            current = parents.get(current)
    check(
        "区域父级链无环",
        parents_ok,
        "；".join(f"{name}->{parents.get(name)}" for name in regions),
    )

    actions = plan.get("actions", [])
    action_map = {action["id"]: action for action in actions}
    preview_actions = [action for action in actions if action.get("preview")]
    check(
        "三条动作与预览文件集合正确",
        [action["id"] for action in actions] == EXPECTED_ACTION_IDS
        and [action["id"] for action in preview_actions] == EXPECTED_ACTION_IDS
        and all(action.get("preview_file") == f"review/{EXPECTED_GIFS[action['id']][0]}" for action in actions),
        "；".join(f"{action['id']} -> {action.get('preview_file')}" for action in actions),
    )

    track_errors = []
    parameter_ranges = plan.get("parameters", {})
    for action in actions:
        seen_targets = set()
        for track in action["tracks"]:
            target, prop = track["target"], track["property"]
            seen_targets.add((target, prop))
            keys = track["keys"]
            if not keys:
                track_errors.append(f"{action['id']}: {target}.{prop} 空")
                continue
            if keys[0][0] != 0 or keys[-1][0] != action["duration_s"]:
                track_errors.append(f"{action['id']}: {target}.{prop} 首尾时间")
            times = [key[0] for key in keys]
            if any(b < a for a, b in zip(times, times[1:])):
                track_errors.append(f"{action['id']}: {target}.{prop} 时间倒退")
            if target in regions and prop in ("translate", "scale") and any(len(v) != 2 for _, v in keys):
                track_errors.append(f"{action['id']}: {target}.{prop} 维度错误")
            if target in regions and prop == "rotate" and any(isinstance(v, (list, tuple)) for _, v in keys):
                track_errors.append(f"{action['id']}: {target}.{prop} 值错误")
            if target in parameter_ranges:
                info = parameter_ranges[target]
                for _, value in keys:
                    if not (info["min"] - 1e-9 <= float(value) <= info["max"] + 1e-9):
                        track_errors.append(f"{action['id']}: {target}={value} 越界")
                        break
            if target not in regions and target not in parameter_ranges:
                track_errors.append(f"{action['id']}: 未知 target {target}")
        if action["loop"]:
            for track in action["tracks"]:
                first, last = track["keys"][0][1], track["keys"][-1][1]
                if isinstance(first, (list, tuple)):
                    equal = all(abs(float(a) - float(b)) < 1e-9 for a, b in zip(first, last))
                else:
                    equal = abs(float(first) - float(last)) < 1e-9
                if not equal:
                    track_errors.append(f"{action['id']}: {track['target']}.{track['property']} 循环未闭合")
    check(
        "动作轨道时间、目标、参数范围与循环闭合合法",
        not track_errors,
        "；".join(track_errors[:8]) or "无异常",
    )

    pose_ok = True
    pose_details = []
    for label, action_id, t, pose_name in (
        ("reading 起点", "reading", 0.0, "base"),
        ("reading 终点", "reading", 3.6, "reading_pose"),
        ("look_up 起点", "look_up", 0.0, "reading_pose"),
        ("look_up 终点", "look_up", 2.8, "base"),
        ("singing 起点", "singing", 0.0, "base"),
        ("singing 回环", "singing", 4.8, "base"),
    ):
        ok, problems = pose_matches(plan, action_map[action_id], t, pose_name)
        pose_ok = pose_ok and ok
        pose_details.append(f"{label}={'相符' if ok else problems[:2]}")
    check(
        "读谱、抬眼、哼唱的起点/终点/回环与共享姿态一致，可自然衔接",
        pose_ok,
        "；".join(pose_details),
    )
    check(
        "读谱动作收束到 reading_pose、抬眼动作从 reading_pose 回到 base",
        action_map["reading"].get("start_pose") == "base"
        and action_map["reading"].get("end_pose") == "reading_pose"
        and action_map["look_up"].get("start_pose") == "reading_pose"
        and action_map["look_up"].get("end_pose") == "base"
        and action_map["singing"].get("start_pose") == "base"
        and action_map["singing"].get("end_pose") == "base",
        "；".join(f"{a['id']}: {a.get('start_pose')} -> {a.get('end_pose')}" for a in actions),
    )

    reading = action_map["reading"]
    look_up = action_map["look_up"]
    singing = action_map["singing"]
    direction_ok = (
        float(track_value(reading, "head", "rotate", reading["duration_s"])) > 0
        and float(track_value(reading, "ParamAngleY", "value", reading["duration_s"])) < 0
        and float(track_value(reading, "ParamEyeBallY", "value", reading["duration_s"])) < 0
        and float(track_value(look_up, "head", "rotate", look_up["duration_s"])) < float(track_value(look_up, "head", "rotate", 0.0))
        and float(track_value(look_up, "ParamAngleY", "value", look_up["duration_s"])) > float(track_value(look_up, "ParamAngleY", "value", 0.0))
        and float(track_value(look_up, "ParamEyeBallY", "value", look_up["duration_s"])) > float(track_value(look_up, "ParamEyeBallY", "value", 0.0))
        and float(track_value(look_up, "ParamEyeBallY", "value", 1.4)) > float(track_value(look_up, "ParamEyeBallY", "value", 0.0))
    )
    reading_head_rot = track_value(reading, "head", "rotate", reading["duration_s"])
    reading_angle_y = track_value(reading, "ParamAngleY", "value", reading["duration_s"])
    reading_eye_y = track_value(reading, "ParamEyeBallY", "value", reading["duration_s"])
    look_start_angle_y = track_value(look_up, "ParamAngleY", "value", 0.0)
    look_end_angle_y = track_value(look_up, "ParamAngleY", "value", look_up["duration_s"])
    look_start_eye_y = track_value(look_up, "ParamEyeBallY", "value", 0.0)
    look_end_eye_y = track_value(look_up, "ParamEyeBallY", "value", look_up["duration_s"])
    check(
        "读谱时头与视线向下、抬眼时头与视线向上",
        direction_ok,
        "reading 终点 head.rotate="
        f"{reading_head_rot}，ParamAngleY={reading_angle_y}，ParamEyeBallY={reading_eye_y}；"
        f"look_up ParamAngleY {look_start_angle_y}->{look_end_angle_y}，"
        f"ParamEyeBallY {look_start_eye_y}->{look_end_eye_y}",
    )

    mouth_states_detail = []
    mouth_states_all: dict[str, dict[str, int]] = {}
    mouth_ok = True
    mouth_open_min = mouth_spec.get("preview_thresholds", {}).get("open_min", 0.5)
    mouth_half_min = mouth_spec.get("preview_thresholds", {}).get("half_min", 0.2)
    for action in actions:
        sequence = [
            mouth_state(float(track_value(action, "ParamMouthOpenY", "value", t)), mouth_open_min, mouth_half_min)
            for t in preview_times(action, PREVIEW_FPS)
        ]
        counts = {state: sequence.count(state) for state in ("open", "half", "closed")}
        mouth_states_all[action["id"]] = counts
        mouth_states_detail.append(f"{action['id']}: {counts}")
        if counts["open"] == 0 or counts["half"] == 0 or counts["closed"] == 0:
            mouth_ok = False
    reading_last_state = mouth_state(
        float(track_value(reading, "ParamMouthOpenY", "value", reading["duration_s"])), mouth_open_min, mouth_half_min
    )
    look_first_state = mouth_state(
        float(track_value(look_up, "ParamMouthOpenY", "value", 0.0)), mouth_open_min, mouth_half_min
    )
    look_last_state = mouth_state(
        float(track_value(look_up, "ParamMouthOpenY", "value", look_up["duration_s"])), mouth_open_min, mouth_half_min
    )
    check(
        "三条动作都出现张口、半闭与闭合，读谱收口、抬眼开口",
        mouth_ok and reading_last_state == "closed" and look_first_state == "closed" and look_last_state == "open",
        "；".join(mouth_states_detail)
        + f"；reading 终点={reading_last_state}，look_up 起点={look_first_state}、终点={look_last_state}",
    )

    sequence = plan.get("sequence", {})
    sequence_ok = (
        sequence.get("actions") == EXPECTED_ACTION_IDS
        and sequence.get("fps") == PREVIEW_FPS
        and sequence.get("loop") is False
        and abs(float(sequence.get("duration_s", 0)) - 11.2) < 1e-6
    )
    check(
        "连续表演序列按 reading → look_up → singing，共 11.2 秒",
        sequence_ok,
        f"actions={sequence.get('actions')}，duration={sequence.get('duration_s')}，fps={sequence.get('fps')}",
    )

    # 渲染层自检：循环接缝、过渡同姿态、嘴型层确实进入成片。
    generator = None
    import_error = None
    renderer = None
    try:
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(HERE))
        import generate_songbook_actions as generator

        source_preview = generator.load_source(plan, HERE, PREVIEW_SIZE)
        loaded_mouth = generator.load_mouth(plan, HERE, PREVIEW_SIZE)
        masks = generator.build_masks(plan, PREVIEW_SIZE)
        renderer = generator.Renderer(plan, source_preview, masks, PREVIEW_SIZE, loaded_mouth)
    except Exception as error:  # noqa: BLE001
        import_error = str(error)

    seam_details = []
    seam_ok = False
    if renderer is not None:
        first = renderer.render(reading, reading["duration_s"])
        second = renderer.render(look_up, 0.0)
        transition_one = ImageChops.difference(first, second).getbbox() is None
        third = renderer.render(look_up, look_up["duration_s"])
        fourth = renderer.render(singing, 0.0)
        transition_two = ImageChops.difference(third, fourth).getbbox() is None
        loop_first = renderer.render(singing, 0.0)
        loop_last = renderer.render(singing, singing["duration_s"])
        loop_seam = ImageChops.difference(loop_first, loop_last).getbbox() is None
        seam_ok = transition_one and transition_two and loop_seam
        seam_details = [
            f"reading 终点 vs look_up 起点: {'一致' if transition_one else '不一致'}",
            f"look_up 终点 vs singing 起点: {'一致' if transition_two else '不一致'}",
            f"singing t=0 vs t=4.8: {'一致' if loop_seam else '不一致'}",
        ]
    check(
        "读谱→抬眼、抬眼→哼唱同姿态；哼唱循环首尾逐像素一致",
        seam_ok,
        "；".join(seam_details) or f"渲染自检失败：{import_error}",
    )

    mouth_layer_used_ok = False
    mouth_layer_used_detail = "未运行"
    if renderer is not None and generator is not None:
        try:
            source_preview = generator.load_source(plan, HERE, PREVIEW_SIZE)
            masks = generator.build_masks(plan, PREVIEW_SIZE)
            bare_renderer = generator.Renderer(plan, source_preview, masks, PREVIEW_SIZE, {})
            closed_with = renderer.render(reading, reading["duration_s"])
            closed_without = bare_renderer.render(reading, reading["duration_s"])
            open_with = renderer.render(reading, 0.0)
            open_without = bare_renderer.render(reading, 0.0)
            closed_diff = ImageChops.difference(closed_with, closed_without).getbbox()
            open_diff = ImageChops.difference(open_with, open_without).getbbox()
            mouth_layer_used_ok = closed_diff is not None and open_diff is None
            mouth_layer_used_detail = (
                f"闭合帧与无嘴型层渲染的差异 bbox={closed_diff}；"
                f"张口帧差异 bbox={open_diff}"
            )
        except Exception as error:  # noqa: BLE001
            mouth_layer_used_detail = f"自检异常：{error}"
    check(
        "闭合嘴型层实际进入成片，张口时使用原图不叠层",
        mouth_layer_used_ok,
        mouth_layer_used_detail,
    )

    key_poses = args.plan.parent / "review" / "key-poses.png"
    if key_poses.exists():
        with Image.open(key_poses) as image:
            check(
                "关键姿势图为 1044×1414 RGB PNG",
                image.size == EXPECTED_KEY_SHEET_SIZE and image.mode == "RGB",
                f"{image.size[0]}×{image.size[1]} {image.mode}",
            )
    else:
        check("关键姿势图存在", False, "文件不存在")
    mouth_check = args.plan.parent / "review" / "mouth-check.png"
    if mouth_check.exists():
        with Image.open(mouth_check) as image:
            check(
                "嘴型与头部校样为 1776×652 RGB PNG",
                image.size == EXPECTED_MOUTH_CHECK_SIZE and image.mode == "RGB",
                f"{image.size[0]}×{image.size[1]} {image.mode}",
            )
    else:
        check("嘴型与头部校样存在", False, "文件不存在")

    gif_metrics_report = {}
    gif_ok = True
    for action in preview_actions:
        filename, expected_ms = EXPECTED_GIFS[action["id"]]
        path = args.plan.parent / "review" / filename
        if not path.exists():
            gif_ok = False
            gif_metrics_report[filename] = {"error": "文件不存在"}
            continue
        total_ms, durations, size, loop = gif_metrics(path)
        gif_metrics_report[filename] = {
            "frames": len(durations),
            "total_ms": total_ms,
            "frame_ms": sorted(set(durations)),
            "size": list(size),
            "loop": loop,
        }
        if not (
            size == PREVIEW_SIZE
            and loop == 0
            and abs(total_ms - expected_ms) <= 1
            and all(duration > 0 for duration in durations)
            and min(durations) >= 100
        ):
            gif_ok = False
    check(
        "三条动作 GIF 的尺寸、时长、循环与帧时长正确",
        gif_ok,
        "；".join(f"{name}: {info}" for name, info in gif_metrics_report.items()),
    )

    seq_name, seq_ms, seq_raw_frames = EXPECTED_SEQUENCE
    raw_sequence_frames = 0
    for index, action_id in enumerate(sequence.get("actions", [])):
        times = preview_times(action_map[action_id], PREVIEW_FPS)
        raw_sequence_frames += len(times) - (1 if index < len(sequence.get("actions", [])) - 1 else 0)
    check(
        "连续表演序列按计划渲染 112 帧（GIF 编码会合并相同帧）",
        raw_sequence_frames == seq_raw_frames,
        f"原始渲染帧 {raw_sequence_frames}，目标 {seq_raw_frames}",
    )
    seq_path = args.plan.parent / "review" / seq_name
    seq_detail = "缺失"
    seq_gif_ok = False
    seq_gif_frames = None
    if seq_path.exists():
        total_ms, durations, size, loop = gif_metrics(seq_path)
        seq_gif_frames = len(durations)
        seq_detail = (
            f"{len(durations)} 帧，总时长 {total_ms} ms，{size[0]}×{size[1]}，loop={loop}"
        )
        seq_gif_ok = (
            abs(total_ms - seq_ms) <= 1
            and size == PREVIEW_SIZE
            and loop == 0
            and all(duration > 0 for duration in durations)
        )
    check(
        "连续表演 GIF 总时长 11.2 秒、520×780、loop=0",
        seq_gif_ok,
        seq_detail,
    )

    audio_extensions = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}
    audio_files = [str(path.relative_to(HERE)) for path in HERE.rglob("*") if path.suffix.lower() in audio_extensions]
    check(
        "本包没有音乐或歌词文件，保持无声预演",
        not audio_files,
        f"音频文件 {audio_files or '无'}",
    )

    readme = HERE / "README.md"
    readme_text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    check(
        "README 写清读谱、抬眼、哼唱、嘴型层、接入与限制",
        readme.exists()
        and all(
            keyword in readme_text
            for keyword in (
                "读谱",
                "抬眼",
                "哼唱",
                "无声",
                "tmnbs1",
                "t2ti40",
                "b9ecb8c",
                "tqlm1h",
                "精修",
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
        "schema": "songbook-actions-verification/v2",
        "task": "tqlm1h",
        "source": {
            "file": str(source_path),
            "sha256": source_sha,
            "size_wh": list(source.size) if source is not None else None,
        },
        "refined_page": {
            **refined_spec,
            "original_sha256_actual": sha256_file(original_path) if original_path.exists() else None,
            "diff_bbox": list(diff_bbox) if diff_bbox is not None else None,
        },
        "mouth_layers": {
            "manifest": str(mouth_manifest_path),
            "manifest_sha256": mouth_manifest_sha,
            "task": mouth_manifest.get("task"),
            "half": mouth_manifest.get("states", {}).get("half", {}).get("sha256"),
            "closed": mouth_manifest.get("states", {}).get("closed", {}).get("sha256"),
        },
        "live2d_core": live2d_spec,
        "actions": {
            action["id"]: {
                "duration_s": action["duration_s"],
                "loop": action["loop"],
                "fps": action["fps"],
                "preview_file": action["preview_file"],
                "start_pose": action.get("start_pose"),
                "end_pose": action.get("end_pose"),
                "mouth_states": mouth_states_all.get(action["id"]),
            }
            for action in actions
        },
        "sequence": sequence,
        "gifs": gif_metrics_report,
        "sequence_gif": {
            "file": seq_name,
            "raw_render_frames": seq_raw_frames,
            "gif_frames": seq_gif_frames,
            "total_ms": seq_ms,
        },
        "checks": checks,
        "summary": summary,
        "limitations": plan.get("limitations", []),
    }
    report_path = args.plan.parent / "review" / "verification.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    for item in checks:
        print(f"[{item['status']}] {item['name']}：{item['detail']}")
    print(f"汇总：PASS {summary['pass']}，FAIL {summary['fail']}")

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
