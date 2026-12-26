#!/usr/bin/env python3
"""独立验证抱鲸鱼分层动作预演二版的来源、轨道、预演 GIF 与校对图。

验证器不调用生成器的渲染函数：它重新读取动作计划、分层/眨眼/补底清单、
GIF 帧和静态图，核对哈希、轨道闭合、眼睑与右手状态计数、GIF 元数据和
rest 画面的逐层重建结果，最后写出 review/verification.json 与 SHA256SUMS。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
PLUSH = HERE.parent
DEFAULT_PLAN = HERE / "action-plan.json"
DEFAULT_SOURCE = PLUSH.parents[2] / "玩具/毛绒玩具/xiaojingtong-plush-whale-idle-01.png"
DEFAULT_LAYERS = PLUSH / "layers-v1"
DEFAULT_BLINK = PLUSH / "blink-v1"
DEFAULT_UNDERLAY = PLUSH / "petting-underlay-v1"
DEFAULT_REVIEW = HERE / "review"
PREVIEW_SIZE = (520, 780)
EXPECTED_ACTIONS = ("pet_whale", "sleepy")
SHEET_SIZES = {
    "key-poses-v2.png": (1124, 1072),
    "hand-detail-v2.png": (1344, 1242),
    "eye-detail-v2.png": (1344, 1242),
}
ARTIFACTS = (
    "action-plan.json",
    "generate_plush_whale_actions_v2.py",
    "verify_plush_whale_actions_v2.py",
    "README.md",
    "review/pet-whale-v2.gif",
    "review/sleepy-v2.gif",
    "review/key-poses-v2.png",
    "review/hand-detail-v2.png",
    "review/eye-detail-v2.png",
    "review/render-report.json",
    "review/verification.json",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def close(a: float, b: float, tolerance: float = 1e-6) -> bool:
    return abs(float(a) - float(b)) <= tolerance


def equal_value(left, right, tolerance: float = 1e-6) -> bool:
    if isinstance(left, (list, tuple)) and isinstance(right, (list, tuple)):
        return len(left) == len(right) and all(
            equal_value(a, b, tolerance) for a, b in zip(left, right)
        )
    return close(left, right, tolerance)


def smoothstep(u: float) -> float:
    return u * u * (3.0 - 2.0 * u)


def interpolate(keys: list, t: float, easing: str = "smoothstep"):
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
            u = (t - t0) / (t1 - t0)
            if easing == "linear":
                factor = u
            elif easing == "sine":
                factor = 0.5 - 0.5 * math.cos(math.pi * u)
            else:
                factor = smoothstep(u)
            if isinstance(v0, (list, tuple)):
                return [a + (b - a) * factor for a, b in zip(v0, v1)]
            return v0 + (v1 - v0) * factor
    return keys[-1][1]


def track_value(action: dict, target: str, prop: str, t: float, default=0.0):
    for track in action["tracks"]:
        if track["target"] == target and track["property"] == prop:
            return interpolate(track["keys"], t, track.get("easing", "smoothstep"))
    return default


def preview_times(action: dict) -> list[float]:
    fps = int(action["fps"])
    count = round(action["duration_s"] * fps)
    if action["loop"]:
        return [round(index / fps, 6) for index in range(count)]
    return [round(index / fps, 6) for index in range(count + 1)]


def gif_stats(path: Path) -> dict:
    with Image.open(path) as image:
        size = image.size
        loop = image.info.get("loop")
        frames = image.n_frames
        durations = []
        frame_bytes = []
        first = None
        last = None
        for index in range(frames):
            image.seek(index)
            durations.append(int(image.info.get("duration", 0)))
            frame = image.convert("RGB")
            frame_bytes.append(hashlib.sha256(frame.tobytes()).hexdigest())
            if index == 0:
                first = frame.copy()
            last = frame.copy()
        identical_ends = None
        if first is not None and last is not None:
            identical_ends = ImageChops.difference(first, last).getbbox() is None
        return {
            "size": size,
            "loop": loop,
            "frames": frames,
            "durations": durations,
            "duration_ms": sum(durations),
            "unique_frames": len(set(frame_bytes)),
            "identical_ends": identical_ends,
        }


def expected_eye_counts(action: dict, thresholds: dict) -> dict:
    counts = {"open": 0, "half": 0, "closed": 0}
    for t in preview_times(action):
        for param in ("ParamEyeLOpen", "ParamEyeROpen"):
            value = float(track_value(action, param, "value", t, 1.0))
            if value >= thresholds["open_min"]:
                state = "open"
            elif value >= thresholds["closed_below"]:
                state = "half"
            else:
                state = "closed"
            counts[state] += 1
    return {key: value for key, value in counts.items() if value}


def expected_hand_counts(action: dict, hand: dict) -> dict:
    counts: dict[str, int] = {}
    for t in preview_times(action):
        if action["id"] != hand["action"]:
            mode = "original"
        else:
            translate = track_value(action, "hand-screen-right", "translate", t, [0.0, 0.0])
            rotate = float(track_value(action, "hand-screen-right", "rotate", t, 0.0))
            if abs(float(translate[0])) > 1e-6:
                mode = "bad-x-translate"
            elif max(abs(rotate), abs(float(translate[1]))) <= float(hand["rest_epsilon"]):
                mode = "original"
            else:
                mode = "underlay"
        counts[mode] = counts.get(mode, 0) + 1
    return counts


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

    def finish() -> None:
        failed = [entry for entry in checks if entry["status"] != "PASS"]
        report = {
            "verifier": "verify_plush_whale_actions_v2.py",
            "verdict": "PASS" if not failed else "FAIL",
            "summary": {
                "checks": len(checks),
                "passed": sum(1 for entry in checks if entry["status"] == "PASS"),
                "failed": len(failed),
            },
            "checks": checks,
        }
        args.review.mkdir(parents=True, exist_ok=True)
        verification_path = args.review / "verification.json"
        verification_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
        if not args.skip_checksums:
            lines = []
            for relative in ARTIFACTS:
                path = HERE / relative
                if not path.exists():
                    report["verdict"] = "FAIL"
                    failed.append({"name": "校验清单文件存在", "status": "FAIL", "detail": str(path)})
                    continue
                lines.append(f"{sha256_file(path)}  {relative}")
            (HERE / "SHA256SUMS").write_text(
                "\n".join(lines) + "\n", encoding="utf-8", newline="\n"
            )
        print(json.dumps(report["summary"], ensure_ascii=False))
        if report["verdict"] != "PASS":
            for entry in failed:
                print(f"FAIL  {entry['name']}: {entry['detail']}")
            raise SystemExit(1)

    plan = load_json(args.plan)
    source_sha = sha256_file(args.source) if args.source.exists() else "missing"
    check(
        "原画存在且 SHA-256 与动作计划一致",
        args.source.exists() and source_sha == plan["source_art"]["sha256"],
        f"文件 {args.source.name}，SHA-256 {source_sha}",
    )
    with Image.open(args.source) as image:
        source = image.convert("RGB")
        source_size = list(image.size)
    check(
        "原画尺寸与动作计划一致",
        source_size == plan["source_art"]["size_wh"],
        f"实际 {source_size}，计划 {plan['source_art']['size_wh']}",
    )

    layers_manifest_path = args.layers_dir / "manifest.json"
    layers_manifest_sha = sha256_file(layers_manifest_path) if layers_manifest_path.exists() else "missing"
    layers_manifest = load_json(layers_manifest_path) if layers_manifest_path.exists() else {}
    check(
        "layers-v1 清单存在且 SHA-256 与动作计划一致",
        layers_manifest_path.exists()
        and layers_manifest_sha == plan["layer_interface"]["manifest_sha256"]
        and layers_manifest_sha == plan["layer_preview"]["layers_manifest_sha256"],
        f"文件 layers-v1/{layers_manifest_path.name}，SHA-256 {layers_manifest_sha}",
    )
    check(
        "分层清单声明 back_to_front 且来源原画一致",
        layers_manifest.get("layer_order") == "back_to_front"
        and layers_manifest.get("source", {}).get("sha256") == plan["source_art"]["sha256"],
        f"layer_order={layers_manifest.get('layer_order')}，source={layers_manifest.get('source', {}).get('sha256')}",
    )
    layer_records = {layer["id"]: layer for layer in layers_manifest.get("layers", [])}
    layer_hash_bad = []
    for layer_id, layer in layer_records.items():
        layer_path = args.layers_dir / layer["file"]
        if not layer_path.exists() or sha256_file(layer_path) != layer["sha256"]:
            layer_hash_bad.append(layer_id)
    check(
        "19 张分层文件全部存在且 SHA-256 与清单一致",
        len(layer_records) == 19 and not layer_hash_bad,
        f"层数={len(layer_records)}，异常={layer_hash_bad}",
    )

    blink_manifest_path = args.blink_dir / "manifest.json"
    blink_manifest_sha = sha256_file(blink_manifest_path) if blink_manifest_path.exists() else "missing"
    blink_manifest = load_json(blink_manifest_path) if blink_manifest_path.exists() else {}
    check(
        "blink-v1 清单存在且 SHA-256 与动作计划一致",
        blink_manifest_path.exists()
        and blink_manifest_sha == plan["layer_preview"]["blink_manifest_sha256"],
        f"文件 blink-v1/{blink_manifest_path.name}，SHA-256 {blink_manifest_sha}",
    )
    check(
        "blink-v1 继承同一原画与 layers-v1 清单",
        blink_manifest.get("source_sha256") == plan["source_art"]["sha256"]
        and blink_manifest.get("v1_manifest_sha256") == layers_manifest_sha,
        f"source={blink_manifest.get('source_sha256')}，v1_manifest={blink_manifest.get('v1_manifest_sha256')}",
    )
    blink_bad = []
    for eye_id, states in blink_manifest.get("eyes", {}).items():
        for state, entry in states.items():
            if not isinstance(entry, dict) or "file" not in entry:
                continue
            path = args.blink_dir / entry["file"]
            if not path.exists() or sha256_file(path) != entry.get("sha256"):
                blink_bad.append(f"{eye_id}/{state}")
    check(
        "双眼睁/半闭/闭眼补层文件与哈希一致",
        not blink_bad and set(blink_manifest.get("eyes", {})) == {"eye-screen-right", "eye-screen-left"},
        f"眼={sorted(blink_manifest.get('eyes', {}))}，异常={blink_bad}",
    )

    underlay_manifest_path = args.underlay_dir / "manifest.json"
    underlay_manifest_sha = (
        sha256_file(underlay_manifest_path) if underlay_manifest_path.exists() else "missing"
    )
    underlay_manifest = load_json(underlay_manifest_path) if underlay_manifest_path.exists() else {}
    check(
        "petting-underlay-v1 清单存在且 SHA-256 与动作计划一致",
        underlay_manifest_path.exists()
        and underlay_manifest_sha == plan["layer_preview"]["underlay_manifest_sha256"],
        f"文件 petting-underlay-v1/{underlay_manifest_path.name}，SHA-256 {underlay_manifest_sha}",
    )
    underlay_bad = []
    for key in ("underlay", "motion_hand"):
        entry = underlay_manifest.get(key, {})
        path = args.underlay_dir / entry.get("file", "")
        if not path.exists() or sha256_file(path) != entry.get("sha256"):
            underlay_bad.append(key)
    check(
        "抚摸补底与动作右手文件哈希一致",
        underlay_manifest.get("source_sha256") == plan["source_art"]["sha256"]
        and underlay_manifest.get("layers_manifest_sha256") == layers_manifest_sha
        and underlay_manifest.get("original_hand_sha256")
        == layer_records.get("hand-screen-right", {}).get("sha256")
        and not underlay_bad,
        f"source={underlay_manifest.get('source_sha256')}，异常={underlay_bad}",
    )
    hand_config = plan["layer_preview"]["hand_underlay"]
    plan_underlay = (args.plan.parent / hand_config["underlay"]).resolve()
    plan_motion = (args.plan.parent / hand_config["motion_hand"]).resolve()
    check(
        "动作计划内的补底文件路径存在",
        plan_underlay.exists() and plan_motion.exists(),
        f"underlay={plan_underlay.exists()}，motion_hand={plan_motion.exists()}",
    )

    check(
        "动作计划只有 pet_whale 与 sleepy 两个预演",
        [action["id"] for action in plan["actions"]] == list(EXPECTED_ACTIONS),
        f"动作={[action['id'] for action in plan['actions']]}",
    )
    check(
        "upper_body 旋转枢轴明确为 seat",
        plan["regions"].get("upper_body", {}).get("pivot") == "seat",
        f"pivot={plan['regions'].get('upper_body', {}).get('pivot')}",
    )

    known_layers = set(layer_records)
    known_pivots = set(plan.get("pivots", {}))
    regions = plan.get("regions", {})
    for region, spec in regions.items():
        if spec.get("kind") != "leaf":
            continue
        missing = [layer for layer in spec.get("layers", []) if layer not in known_layers]
        if missing:
            check(f"区域 {region} 引用已有图层", False, f"缺失={missing}")
            continue
        if spec.get("pivot") and spec["pivot"] not in known_pivots:
            check(f"区域 {region} 引用已有枢轴", False, f"pivot={spec['pivot']}")

    # 父子链无环、非 Param 目标指向已声明区域。
    cycles = []
    for region in regions:
        seen = set()
        current = region
        while current and current not in seen:
            seen.add(current)
            current = regions.get(current, {}).get("parent")
        if current:
            cycles.append(region)
    check("区域父子链无环", not cycles, f"成环区域={cycles}")

    track_issues = []
    hand_issues = []
    for action in plan["actions"]:
        duration = float(action["duration_s"])
        for track in action["tracks"]:
            target = track["target"]
            prop = track["property"]
            keys = track.get("keys", [])
            if not target.startswith("Param") and target not in regions:
                track_issues.append(f"{action['id']}:{target}:未知目标")
            if not keys:
                track_issues.append(f"{action['id']}:{target}:{prop}:空关键帧")
                continue
            if not close(keys[0][0], 0.0) or not close(keys[-1][0], duration):
                track_issues.append(f"{action['id']}:{target}:{prop}:首尾时间 {keys[0][0]}/{keys[-1][0]}")
            for (t0, _), (t1, _) in zip(keys, keys[1:]):
                if t1 <= t0:
                    track_issues.append(f"{action['id']}:{target}:{prop}:时间非递增")
            if not equal_value(keys[0][1], keys[-1][1]):
                track_issues.append(f"{action['id']}:{target}:{prop}:首尾值不一致")
            if prop == "translate":
                for _, value in keys:
                    if len(value) != 2 or max(abs(float(v)) for v in value) > 35:
                        track_issues.append(f"{action['id']}:{target}:{prop}:位移超范围 {value}")
            elif prop == "rotate":
                for _, value in keys:
                    if abs(float(value)) > 15:
                        track_issues.append(f"{action['id']}:{target}:{prop}:旋转超范围 {value}")
            elif prop == "scale":
                for _, value in keys:
                    if len(value) != 2 or any(not (0.95 <= float(v) <= 1.05) for v in value):
                        track_issues.append(f"{action['id']}:{target}:{prop}:缩放超范围 {value}")
        if action["id"] == "pet_whale":
            targets = {track["target"] for track in action["tracks"]}
            props = {(track["target"], track["property"]) for track in action["tracks"]}
            if ("hand-screen-right", "translate") not in props or (
                "hand-screen-right",
                "rotate",
            ) not in props:
                hand_issues.append("缺 hand-screen-right translate/rotate")
            for deferred in ("sleeve-screen-right", "hand-screen-left"):
                if deferred in targets:
                    hand_issues.append(f"未处理的轨道仍在 {deferred}")
        else:
            if any(track["target"] == "hand-screen-right" for track in action["tracks"]):
                hand_issues.append(f"{action['id']} 不应含右手轨道")
    check("所有轨道首尾时间、递增、回待机与合理幅度通过", not track_issues, "; ".join(track_issues[:8]))
    check("pet_whale 右手轨道明确、未支持轨道不混入", not hand_issues, "; ".join(hand_issues))

    report_path = args.review / "render-report.json"
    report = load_json(report_path) if report_path.exists() else {}
    check("存在生成报告 render-report.json", report_path.exists(), f"文件 {report_path.name}")
    if report:
        check(
            "生成报告记录的计划/原画/清单哈希与当前一致",
            report.get("plan_sha256") == sha256_file(args.plan)
            and report.get("source_sha256") == source_sha
            and report.get("layers_manifest_sha256") == layers_manifest_sha
            and report.get("blink_manifest_sha256") == blink_manifest_sha
            and report.get("underlay_manifest_sha256") == underlay_manifest_sha,
            f"plan={report.get('plan_sha256')}",
        )
        rest_checks = report.get("rest_checks", [])
        rest_ok = len(rest_checks) == 2 and all(
            entry.get("identical") is True and entry.get("diff_bbox") is None
            for entry in rest_checks
        )
        check(
            "rest 画面逐像素还原原画（pet t=0、sleepy t=6.0）",
            rest_ok,
            json.dumps(rest_checks, ensure_ascii=False),
        )
    report_actions = {entry["id"]: entry for entry in report.get("actions", [])}
    thresholds = plan["layer_preview"]["eye_state_thresholds"]
    summary_checks = []
    for action in plan["actions"]:
        expected_times = preview_times(action)
        summary = report_actions.get(action["id"], {})
        if not summary:
            summary_checks.append(f"{action['id']}:报告中缺失")
            continue
        expected_eye = expected_eye_counts(action, thresholds)
        expected_hand = expected_hand_counts(action, hand_config)
        if summary.get("rendered_frames") != len(expected_times):
            summary_checks.append(
                f"{action['id']}:rendered_frames={summary.get('rendered_frames')}/{len(expected_times)}"
            )
        if summary.get("eye_states") != expected_eye:
            summary_checks.append(
                f"{action['id']}:eye_states={summary.get('eye_states')}/{expected_eye}"
            )
        if summary.get("hand_modes") != expected_hand:
            summary_checks.append(
                f"{action['id']}:hand_modes={summary.get('hand_modes')}/{expected_hand}"
            )
        gif_path = HERE / action["preview_file"]
        if not gif_path.exists():
            summary_checks.append(f"{action['id']}:GIF 缺失")
            continue
        stats = gif_stats(gif_path)
        if list(stats["size"]) != list(PREVIEW_SIZE):
            summary_checks.append(f"{action['id']}:尺寸={stats['size']}")
        expected_gif_loop = 0 if action["loop"] else None
        if stats["loop"] != expected_gif_loop:
            summary_checks.append(
                f"{action['id']}:loop={stats['loop']}/{expected_gif_loop}"
            )
        expected_duration = round(len(expected_times) * 1000 / int(action["fps"]))
        if stats["duration_ms"] != expected_duration:
            summary_checks.append(
                f"{action['id']}:duration={stats['duration_ms']}/{expected_duration}"
            )
        if summary.get("gif_frames") != stats["frames"]:
            summary_checks.append(
                f"{action['id']}:gif_frames={summary.get('gif_frames')}/{stats['frames']}"
            )
        if stats["frames"] < 2 or stats["unique_frames"] < 2:
            summary_checks.append(f"{action['id']}:GIF 没有可见运动")
        expected_loop = {"pet_whale": True, "sleepy": False}[action["id"]]
        if action["loop"] != expected_loop:
            summary_checks.append(f"{action['id']}:loop={action['loop']}")
        if action["id"] == "sleepy" and stats["identical_ends"] is not True:
            summary_checks.append("sleepy:首尾帧不完全一致")
        if action["id"] == "pet_whale" and stats["identical_ends"] is True:
            summary_checks.append("pet_whale:首尾帧不应完全相同")
    check(
        "GIF 尺寸、播放方式、时长、帧数与报告中的眼睑/右手计数一致",
        not summary_checks,
        "; ".join(summary_checks[:10]),
    )

    # 独立检查分层静止合成：19 张 RGBA 层顺序叠加应还原原画。
    try:
        rest_canvas = Image.new("RGBA", source.size, (0, 0, 0, 0))
        for layer in layers_manifest["layers"]:
            with Image.open(args.layers_dir / layer["file"]) as image:
                rest_canvas.alpha_composite(image.convert("RGBA"))
        transparent = rest_canvas.getchannel("A").getextrema() != (255, 255)
        diff = ImageChops.difference(rest_canvas.convert("RGB"), source)
        check(
            "19 张分层静止顺序合成逐像素还原原画且无透明洞",
            not transparent and diff.getbbox() is None,
            f"alpha={rest_canvas.getchannel('A').getextrema()}，diff_bbox={diff.getbbox()}",
        )
    except Exception as error:
        check("19 张分层静止顺序合成逐像素还原原画且无透明洞", False, repr(error))

    sheet_bad = []
    for name, size in SHEET_SIZES.items():
        path = args.review / name
        if not path.exists():
            sheet_bad.append(f"{name}:缺失")
            continue
        with Image.open(path) as image:
            if image.size != size or image.mode != "RGB":
                sheet_bad.append(f"{name}:{image.size}/{image.mode}")
    check(
        "关键姿势、右手补底与眼睑局部校对图尺寸通过",
        not sheet_bad,
        "; ".join(sheet_bad),
    )

    readme_path = HERE / "README.md"
    check(
        "README 已写入",
        readme_path.exists() and readme_path.stat().st_size > 500,
        f"文件 {readme_path.name}，字节数 {readme_path.stat().st_size if readme_path.exists() else 0}",
    )

    for action in plan["actions"]:
        gif_path = HERE / action["preview_file"]
        if gif_path.exists():
            stats = gif_stats(gif_path)
            print(
                f"{action['id']}: {stats['frames']} 帧 / {stats['duration_ms']} ms / "
                f"独立帧 {stats['unique_frames']} / 首尾相同 {stats['identical_ends']}"
            )
    finish()


if __name__ == "__main__":
    main()
