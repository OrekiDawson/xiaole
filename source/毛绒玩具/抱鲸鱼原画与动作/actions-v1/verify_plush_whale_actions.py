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
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
DEFAULT_PLAN = HERE / "action-plan.json"
DEFAULT_SOURCE = HERE.parents[3] / "玩具/毛绒玩具/xiaojingtong-plush-whale-idle-01.png"
DEFAULT_LAYERS = HERE.parent / "layers-v1"
DEFAULT_REVIEW = HERE / "review"
PREVIEW_SIZE = (520, 780)
PREVIEW_FPS = 10
EXPECTED_KEY_SHEET_SIZE = (1044, 2226)
EXPECTED_ANCHOR_MAP_SIZE = (1400, 1120)
EXPECTED_GIFS = {
    "idle_breath": "idle-breath.gif",
    "pet_whale": "pet-whale.gif",
    "head_smile": "head-smile.gif",
    "hug_tight": "hug-tight.gif",
    "sleepy": "sleepy.gif",
}
ARTIFACTS = (
    "action-plan.json",
    "generate_plush_whale_actions.py",
    "verify_plush_whale_actions.py",
    "README.md",
    "review/idle-breath.gif",
    "review/pet-whale.gif",
    "review/head-smile.gif",
    "review/hug-tight.gif",
    "review/sleepy.gif",
    "review/key-poses.png",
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

    actions = plan["actions"]
    action_ids = [action["id"] for action in actions]
    check(
        "动作 id 唯一",
        len(action_ids) == len(set(action_ids)),
        f"动作 {action_ids}",
    )
    check(
        "六个动作的时长、帧率与循环声明完整",
        all(
            action["duration_s"] > 0
            and action["fps"] == PREVIEW_FPS
            and isinstance(action["loop"], bool)
            for action in actions
        )
        and len(actions) == 6,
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
        "全部 6 个动作按轨道回环；单次动作可自然停止",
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
        "需要遮挡补绘的手/袖相对轨道已标记 preview=false",
        all(
            deferred_by_action.get(action_id)
            for action_id in ("pet_whale", "hug_tight")
        )
        and any("hand-screen-right" in item for item in deferred_by_action["pet_whale"])
        and any("hand-screen-right" in item for item in deferred_by_action["hug_tight"]),
        f"pet_whale 延后 {len(deferred_by_action['pet_whale'])} 条；"
        f"hug_tight 延后 {len(deferred_by_action['hug_tight'])} 条",
    )
    check(
        "六个动作均有可预演或可绑定的身体/表情轨道",
        all(len(action["tracks"]) >= 4 for action in actions),
        "最少轨道数 " + str(min(len(action["tracks"]) for action in actions)),
    )

    preview_actions = [action for action in actions if action["preview"]]
    check(
        "预演动作与预期一致",
        [action["id"] for action in preview_actions] == list(EXPECTED_GIFS),
        f"实际 {[action['id'] for action in preview_actions]}",
    )
    wave = next(action for action in actions if action["id"] == "wave")
    check(
        "挥手动作只交参数轨道，不声称有 GIF",
        wave["preview"] is False and wave.get("preview_file") is None,
        f"preview={wave['preview']}，preview_file={wave.get('preview_file')}",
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

    expected_gif_durations = {
        "idle_breath": round(4.8 * 1000),
        "pet_whale": round(3.6 * 1000),
        "head_smile": round(2.8 * 1000) + 100,
        "hug_tight": round(2.8 * 1000) + 100,
        "sleepy": round(6.0 * 1000) + 100,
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

    key_poses = args.review / "key-poses.png"
    if key_poses.exists():
        with Image.open(key_poses) as image:
            key_meta = (image.size, image.mode)
        check(
            "关键姿势图为 1044×2226 RGB PNG",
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

    readme = HERE / "README.md"
    readme_text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    check(
        "README 存在并写清动作、延迟预演与限制",
        readme.exists()
        and all(
            keyword in readme_text
            for keyword in ("抚摸玩偶", "挥手", "遮挡补绘", "tqzn49", "不是 Live2D")
        ),
        f"README {'存在' if readme.exists() else '缺失'}",
    )

    summary = {
        "pass": sum(1 for item in checks if item["status"] == "PASS"),
        "fail": sum(1 for item in checks if item["status"] == "FAIL"),
    }
    report = {
        "schema": "plush-whale-actions-verification/v1",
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
        },
        "actions": {
            action["id"]: {
                "duration_s": action["duration_s"],
                "loop": action["loop"],
                "preview": action["preview"],
                "preview_file": action["preview_file"],
                "deferred_tracks": deferred_by_action[action["id"]],
                "track_count": len(action["tracks"]),
            }
            for action in actions
        },
        "gifs": gif_metrics,
        "checks": checks,
        "summary": summary,
        "limitations": [
            "预演是单张原画加分层软遮罩的 2.5D 网格研究，不是 Live2D 绑定、moc3 或客户端成品。",
            "预演不含眨眼、嘴型与视线变化；这些以参数轨道交付，需在正式绑定中实现。",
            "抚摸玩偶与轻轻抱紧的手/袖相对位移、以及挥手的大角度抬臂，因遮挡补绘和手臂分节未完成，未进入风格化预演 GIF。",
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
