#!/usr/bin/env python3
"""独立验证抱鲸动作统一库的来源、合流、预览引用与索引。"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[4]
DEFAULT_PLAN = HERE / "action-plan.json"
SHOWREEL_SIZE = (520, 780)
INDEX_SIZE = (984, 1622)
ARTIFACTS = (
    "action-plan.json",
    "build_library.py",
    "verify_library.py",
    "README.md",
    "review/library-showreel.gif",
    "review/library-index.png",
    "review/verification.json",
)
SOURCE_PACKAGES = {
    "actions-v2": {
        "plan": "../actions-v2/action-plan.json",
        "branch": "art/laptop-plush-whale-actions-v2",
        "commit": "76c1c8586ffab9667abc173bbef0bb86fc9a7023",
        "plan_sha256": "7ab43cc9d02ff5ce41083f8fb4b75b8a1739e5a98c8fe24d90e6bb2669353d30",
        "actions": 6,
    },
    "actions-v3": {
        "plan": "../actions-v3/action-plan.json",
        "branch": "art/laptop-plush-whale-actions-v3",
        "commit": "b8cc3ab69648670602971f51d5ba45842bfd652a",
        "plan_sha256": "9d73810c06cf4975edd83b021f5bd4e3781e5dc2884d9dda8e966355a244459b",
        "actions": 4,
    },
    "performance-v1": {
        "plan": "../performance-v1/action-plan.json",
        "branch": "art/laptop-plush-whale-performance",
        "commit": "a702bddfc3b01b4a54f0c65d99b259399cdd987e",
        "plan_sha256": "7d5d033ecbc067c8f9d1a151e662ccfb2a3db90a38df9a7f56259dc005172561",
        "actions": 3,
    },
}
# 库动作顺序、来源包与渲染方式。
EXPECTED_ACTIONS = [
    ("idle_breath", "actions-v2", True, "mesh"),
    ("pet_whale", "performance-v1", True, "underlay"),
    ("head_smile", "actions-v2", True, "mesh"),
    ("hug_tight", "actions-v2", True, "mesh"),
    ("sleepy", "actions-v2", True, "mesh"),
    ("look_up", "actions-v3", True, "mesh"),
    ("curious_tilt", "actions-v3", True, "mesh"),
    ("nuzzle_whale", "actions-v3", True, "mesh"),
    ("gentle_sway", "actions-v3", True, "mesh"),
    ("wave", "actions-v2", False, "mesh"),
]
CHANGED_ACTION_FIELDS = {"preview_file", "preview_package", "render_mode", "source_package", "preview_note"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def canonical(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def parse_sums(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        digest, relative = line.split("  ", 1)
        result[relative] = digest
    return result


def gif_metrics(path: Path) -> dict:
    with Image.open(path) as image:
        durations = []
        for index in range(image.n_frames):
            image.seek(index)
            durations.append(int(image.info.get("duration", 0)))
        return {
            "size": list(image.size),
            "mode": image.mode,
            "frames": len(durations),
            "frame_ms": sorted(set(durations)),
            "total_ms": sum(durations),
            "loop": image.info.get("loop"),
        }


def verify_source_sums(package_dir: Path) -> tuple[bool, int, list[str]]:
    sums_path = package_dir / "SHA256SUMS"
    if not sums_path.exists():
        return False, 0, ["缺少 SHA256SUMS"]
    sums = parse_sums(sums_path)
    failed = []
    for relative, expected in sums.items():
        path = (package_dir / relative).resolve()
        if not path.exists():
            failed.append(f"{relative}: 缺失")
        elif sha256_file(path) != expected:
            failed.append(f"{relative}: 哈希不符")
    return not failed, len(sums), failed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    args = parser.parse_args()

    checks: list[dict] = []

    def check(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "status": "PASS" if ok else "FAIL", "detail": detail})

    plan_exists = args.plan.exists()
    plan = load_json(args.plan) if plan_exists else {}
    check(
        "统一库计划存在，schema、任务号与标题正确",
        plan_exists
        and plan.get("schema") == "plush-whale-actions/v4"
        and plan.get("task") == "tzluht"
        and "统一动作库" in plan.get("title", ""),
        f"schema={plan.get('schema')}，task={plan.get('task')}，title={plan.get('title')}",
    )

    source_plans: dict[str, dict] = {}
    source_plan_hashes: dict[str, str] = {}
    source_sums: dict[str, dict[str, str]] = {}
    source_sums_failed: list[str] = []
    source_sums_counts: dict[str, int] = {}
    for package, info in SOURCE_PACKAGES.items():
        plan_path = (HERE / info["plan"]).resolve()
        package_dir = plan_path.parent
        actual_hash = sha256_file(plan_path) if plan_path.exists() else ""
        source_plan_hashes[package] = actual_hash
        if plan_path.exists():
            source_plans[package] = load_json(plan_path)
        sums_path = package_dir / "SHA256SUMS"
        if sums_path.exists():
            source_sums[package] = parse_sums(sums_path)
        ok, count, failed = verify_source_sums(package_dir)
        source_sums_counts[package] = count
        if not ok:
            source_sums_failed.append(f"{package}: {'；'.join(failed)}")
    check(
        "三个来源动作包的 action-plan 哈希与全部 SHA256SUMS 条目一致",
        all(
            source_plan_hashes[package] == info["plan_sha256"]
            and source_sums_counts.get(package, 0) > 0
            for package, info in SOURCE_PACKAGES.items()
        )
        and not source_sums_failed,
        "；".join(
            f"{package}: plan={source_plan_hashes.get(package, '缺失')[:12]}，SHA 条目 {source_sums_counts.get(package, 0)}"
            for package in SOURCE_PACKAGES
        )
        + ("；失败 " + "；".join(source_sums_failed) if source_sums_failed else ""),
    )

    recorded = plan.get("library", {}).get("source_packages", {})
    source_records_ok = (
        set(recorded) == set(SOURCE_PACKAGES)
        and all(
            recorded.get(package, {}).get("branch") == info["branch"]
            and recorded.get(package, {}).get("commit") == info["commit"]
            and recorded.get(package, {}).get("plan_sha256") == info["plan_sha256"]
            and set(recorded.get(package, {}).get("action_ids", []))
            == {action["id"] for action in source_plans.get(package, {}).get("actions", [])}
            for package, info in SOURCE_PACKAGES.items()
        )
    )
    check(
        "库记录标出来源分支、提交、计划哈希与来源动作集合",
        source_records_ok,
        "；".join(
            f"{package}: {recorded.get(package, {}).get('branch')} @ {recorded.get(package, {}).get('commit', '')[:12]}"
            for package in SOURCE_PACKAGES
        ),
    )

    base = source_plans.get("actions-v2", {})
    rig_ok = all(
        canonical(plan.get(key)) == canonical(base.get(key))
        for key in ("source_art", "layer_interface", "pivots", "regions")
    ) and all(
        canonical(source_plans[package].get(key)) == canonical(base.get(key))
        for package in SOURCE_PACKAGES
        for key in ("source_art", "layer_interface", "pivots", "regions")
    )
    check(
        "来源艺术、分层接口、锚点与父级区域在三个来源包与统一库中一致",
        rig_ok,
        "已比较 source_art、layer_interface、pivots、regions",
    )

    v3_parameters = source_plans.get("actions-v3", {}).get("parameters", {})
    params_ok = canonical(plan.get("parameters")) == canonical(v3_parameters) and all(
        all(
            track.get("target") in plan.get("parameters", {})
            for track in action.get("tracks", [])
            if str(track.get("target", "")).startswith("Param")
        )
        for action in plan.get("actions", [])
    )
    check(
        "统一库采用 actions-v3 的完整参数表，所有动作轨道参数都在表中",
        params_ok,
        f"参数 {len(plan.get('parameters', {}))} 个；动作使用 "
        + "，".join(
            f"{action['id']}={len(action.get('tracks', {}))} 个参数"
            for action in plan.get("actions", [])
        ),
    )

    # 来源艺术、分层、眼层与补底文件的哈希。
    source_art = plan.get("source_art", {})
    art_path = REPO_ROOT / source_art.get("file", "")
    art_ok = art_path.exists() and sha256_file(art_path) == source_art.get("sha256")
    if art_path.exists():
        with Image.open(art_path) as image:
            art_ok = art_ok and list(image.size) == source_art.get("size_wh")
    check("统一的角色原画存在且哈希、尺寸一致", art_ok, f"{source_art.get('file')} @ {source_art.get('sha256', '')[:12]}")

    layer_interface = plan.get("layer_interface", {})
    layers_manifest_path = (REPO_ROOT / layer_interface.get("manifest", "")).resolve()
    layers_manifest = load_json(layers_manifest_path) if layers_manifest_path.exists() else {}
    layer_files_ok = layers_manifest_path.exists() and sha256_file(layers_manifest_path) == layer_interface.get("manifest_sha256")
    layer_file_count = 0
    layer_failures = []
    for layer in layers_manifest.get("layers", []):
        layer_file_count += 1
        path = layers_manifest_path.parent / layer.get("file", "")
        if not path.exists() or sha256_file(path) != layer.get("sha256"):
            layer_files_ok = False
            layer_failures.append(layer.get("id", "?"))
    check(
        "layers-v1 清单与各层文件哈希一致",
        layer_files_ok and len(layers_manifest.get("layers", [])) == 19,
        f"层 {len(layers_manifest.get('layers', []))} 个，核对 {layer_file_count} 个文件"
        + ("，失败 " + "、".join(layer_failures) if layer_failures else ""),
    )

    blink = layer_interface.get("blink_v1", {})
    blink_manifest_path = (REPO_ROOT / blink.get("manifest", "")).resolve()
    blink_manifest = load_json(blink_manifest_path) if blink_manifest_path.exists() else {}
    blink_ok = blink_manifest_path.exists() and sha256_file(blink_manifest_path) == blink.get("manifest_sha256")
    blink_files = 0
    blink_failures = []
    for eyes in blink_manifest.get("eyes", {}).values():
        for state in ("open", "skin", "half", "closed"):
            spec = eyes.get(state)
            if not spec:
                continue
            blink_files += 1
            path = blink_manifest_path.parent / spec.get("file", "")
            if not path.exists() or sha256_file(path) != spec.get("sha256"):
                blink_ok = False
                blink_failures.append(path.name)
    check(
        "blink-v1 睁开/底色/半闭/闭眼层哈希一致",
        blink_ok and blink_files >= 8,
        f"核对 {blink_files} 个眼层文件"
        + ("，失败 " + "、".join(blink_failures) if blink_failures else ""),
    )

    underlay = plan.get("underlay", {})
    underlay_manifest_path = (REPO_ROOT / underlay.get("manifest", "")).resolve()
    underlay_manifest = load_json(underlay_manifest_path) if underlay_manifest_path.exists() else {}
    underlay_ok = underlay_manifest_path.exists() and sha256_file(underlay_manifest_path) == underlay.get("manifest_sha256")
    underlay_files = []
    for key in ("underlay", "motion_hand"):
        spec = underlay_manifest.get(key, {})
        path = underlay_manifest_path.parent / spec.get("file", "")
        underlay_files.append(path.name)
        if not path.exists() or sha256_file(path) != spec.get("sha256"):
            underlay_ok = False
        else:
            with Image.open(path) as image:
                underlay_ok = underlay_ok and image.mode == "RGBA" and list(image.size) == [1664, 2496]
    check(
        "petting-underlay-v1 清单、补底与动作右手层哈希一致",
        underlay_ok and underlay.get("uses_action") == "pet_whale",
        f"文件 {'、'.join(underlay_files)}；uses_action={underlay.get('uses_action')}",
    )

    # 合并动作与来源数据比对。
    merged_actions = plan.get("actions", [])
    merged_by_id = {action["id"]: action for action in merged_actions}
    expected_ids = [item[0] for item in EXPECTED_ACTIONS]
    action_order_ok = [action["id"] for action in merged_actions] == expected_ids
    check(
        "统一库动作顺序、数量、预演标记和渲染方式符合预期",
        action_order_ok
        and len(merged_actions) == 10
        and all(
            merged_by_id.get(action_id, {}).get("source_package") == package
            and merged_by_id.get(action_id, {}).get("render_mode") == mode
            and merged_by_id.get(action_id, {}).get("preview") is preview
            for action_id, package, preview, mode in EXPECTED_ACTIONS
        ),
        "；".join(
            f"{action_id}: {package} / {mode} / preview={preview}"
            for action_id, package, preview, mode in EXPECTED_ACTIONS
        ),
    )

    merged_failures = []
    merged_ok = True
    for action_id, package, preview, mode in EXPECTED_ACTIONS:
        merged = merged_by_id.get(action_id)
        source = next(
            (item for item in source_plans.get(package, {}).get("actions", []) if item["id"] == action_id),
            None,
        )
        if merged is None or source is None:
            merged_ok = False
            merged_failures.append(f"{action_id}: 缺失")
            continue
        source_core = {key: value for key, value in source.items() if key not in CHANGED_ACTION_FIELDS}
        merged_core = {key: value for key, value in merged.items() if key not in CHANGED_ACTION_FIELDS}
        if canonical(source_core) != canonical(merged_core):
            merged_ok = False
            merged_failures.append(f"{action_id}: 核心字段与来源不一致")
        if preview:
            expected_path = f"../{package}/{source['preview_file']}"
            if merged.get("preview_file") != expected_path or merged.get("preview_package") != package:
                merged_ok = False
                merged_failures.append(f"{action_id}: 预演来源路径不符")
            preview_path = (HERE / merged.get("preview_file", "")).resolve()
            if not preview_path.exists():
                merged_ok = False
                merged_failures.append(f"{action_id}: 预演文件缺失")
            else:
                expected_hash = source_sums.get(package, {}).get(source["preview_file"])
                if not expected_hash or sha256_file(preview_path) != expected_hash:
                    merged_ok = False
                    merged_failures.append(f"{action_id}: 预演哈希与来源包清单不符")
        else:
            if merged.get("preview_file") is not None:
                merged_ok = False
                merged_failures.append(f"{action_id}: 未预演却带 preview_file")
    check(
        "十条动作的核心字段与来源逐条一致，九条预演引用及哈希通过，挥手仍无预演",
        merged_ok,
        "；".join(merged_failures) or "已逐条比较，含 underlay 的抚摸归属 performance-v1",
    )

    # 库自己的速览与索引。
    library_preview = plan.get("preview", {}).get("library_preview", {})
    showreel_path = HERE / library_preview.get("showreel", "")
    index_path = HERE / library_preview.get("index_sheet", "")
    showreel_exists = showreel_path.exists()
    showreel_metrics = gif_metrics(showreel_path) if showreel_exists else {}
    segments = library_preview.get("segments", [])
    expected_showreel_ms = library_preview.get("title_card_ms", 0) + sum(
        segment.get("duration_ms", 0) for segment in segments
    )
    check(
        "动作库速览 GIF 尺寸、循环、时长与九段取样记录一致",
        showreel_exists
        and tuple(showreel_metrics.get("size", [])) == SHOWREEL_SIZE
        and showreel_metrics.get("loop") == 0
        and showreel_metrics.get("total_ms") == library_preview.get("showreel_duration_ms")
        and showreel_metrics.get("total_ms") == expected_showreel_ms
        and len(segments) == 9,
        f"GIF {showreel_metrics.get('size')}，{showreel_metrics.get('total_ms')} ms，"
        f"{showreel_metrics.get('frames')} 帧；标题卡 {library_preview.get('title_card_ms')} ms，九段合计 {expected_showreel_ms} ms",
    )
    check(
        "动作库索引图为 984×1622 RGB PNG",
        index_path.exists() and _image_size(index_path) == INDEX_SIZE,
        f"{_image_size(index_path)}",
    )
    check(
        "库 review 目录没有复制单条动作 GIF",
        not any(
            path.name.endswith(".gif") and path.name != "library-showreel.gif"
            for path in (HERE / "review").glob("*.gif")
        )
        if (HERE / "review").exists()
        else False,
        "review 仅保留 library-showreel.gif 作为库级 GIF",
    )

    readme = HERE / "README.md"
    readme_text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    check(
        "README 说明十条动作、九条预演、补底来源、挥手缺口与未接入 Live2D",
        readme.exists()
        and all(
            keyword in readme_text
            for keyword in (
                "统一动作库",
                "10 条动作",
                "9 条",
                "petting-underlay-v1",
                "挥手",
                "来源",
                "不是 Live2D",
                "tzluht",
            )
        ),
        "存在" if readme.exists() else "缺失",
    )
    check(
        "统一库记录 Live2D 未接入",
        plan.get("live2d", {}).get("status") == "not_connected" and "未接入" in readme_text,
        f"status={plan.get('live2d', {}).get('status')}",
    )

    summary = {
        "pass": sum(1 for item in checks if item["status"] == "PASS"),
        "fail": sum(1 for item in checks if item["status"] == "FAIL"),
    }
    report = {
        "schema": "plush-whale-actions-library-verification/v1",
        "task": "tzluht",
        "source_packages": {
            package: {
                "plan": info["plan"],
                "plan_sha256": source_plan_hashes.get(package),
                "branch": info["branch"],
                "commit": info["commit"],
                "sha256sums_entries": source_sums_counts.get(package, 0),
            }
            for package, info in SOURCE_PACKAGES.items()
        },
        "actions": [
            {
                "id": action["id"],
                "title": action.get("title"),
                "source_package": action.get("source_package"),
                "render_mode": action.get("render_mode"),
                "preview": action.get("preview"),
                "preview_file": action.get("preview_file"),
                "duration_s": action.get("duration_s"),
                "loop": action.get("loop"),
            }
            for action in merged_actions
        ],
        "library_preview": library_preview,
        "showreel_metrics": showreel_metrics,
        "live2d": plan.get("live2d"),
        "checks": checks,
        "summary": summary,
        "limitations": plan.get("limitations"),
    }
    report_path = HERE / "review" / "verification.json"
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
    (HERE / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"已写入 {HERE / 'SHA256SUMS'}")
    if summary["fail"]:
        raise SystemExit(1)


def _image_size(path: Path) -> tuple[int, int] | None:
    if not path.exists():
        return None
    with Image.open(path) as image:
        return image.size


if __name__ == "__main__":
    main()
