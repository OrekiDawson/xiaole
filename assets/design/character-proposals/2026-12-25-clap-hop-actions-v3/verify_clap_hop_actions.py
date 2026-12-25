#!/usr/bin/env python3
"""独立验证拍手踏步与开心蹦跳的来源、对齐、时间线、接触与预演。"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
DEFAULT_PLAN = HERE / "action-plan.json"
ARTIFACTS = (
    "action-plan.json",
    "generate_clap_hop_actions.py",
    "verify_clap_hop_actions.py",
    "README.md",
    "review/clap-step.gif",
    "review/happy-hop.gif",
    "review/clap-check.png",
    "review/hop-check.png",
    "review/verification.json",
)
PREVIEW_SIZE = (520, 780)
EXPECTED_GIFS = {
    "clap_step": {"file": "clap-step.gif", "total_ms": 3000, "raw_frames": 30},
    "happy_hop": {"file": "happy-hop.gif", "total_ms": 2100, "raw_frames": 21},
}
EXPECTED_CHECK_SIZES = {"clap": (1712, 601), "hop": (1040, 541)}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def gif_metrics(path: Path) -> tuple[int, list[int], tuple[int, int], int | None]:
    with Image.open(path) as image:
        durations = []
        for index in range(image.n_frames):
            image.seek(index)
            durations.append(int(image.info.get("duration", 0)))
        return sum(durations), durations, image.size, image.info.get("loop")


def normalized_point(plan: dict, group: str, frame: str, point: list[float]) -> tuple[float, float]:
    transform = plan["normalization"][group]["frames"][frame]
    scale = float(transform["scale"])
    tx, ty = transform["translate"]
    return point[0] * scale + tx, point[1] * scale + ty


def distance(first: tuple[float, float], second: tuple[float, float]) -> float:
    return math.hypot(first[0] - second[0], first[1] - second[1])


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
    check(
        "计划存在，schema 与任务号正确",
        plan_exists and plan.get("schema") == "clap-hop-actions/v3" and plan.get("task") == "tha1ur",
        f"schema={plan.get('schema')}，task={plan.get('task')}",
    )

    source_ok = True
    source_details = []
    for name, spec in plan.get("source_frames", {}).items():
        path = (HERE / spec["file"]).resolve()
        if not path.exists():
            source_ok = False
            source_details.append(f"{name}: 缺失")
            continue
        digest = sha256_file(path)
        with Image.open(path) as image:
            size = list(image.size)
        if digest != spec["sha256"] or size != spec["size_wh"]:
            source_ok = False
            source_details.append(f"{name}: 哈希或尺寸不符")
    check(
        "六张来源帧存在，SHA-256 与尺寸与计划一致",
        source_ok,
        "；".join(source_details) or f"已核对 {len(plan.get('source_frames', {}))} 张",
    )

    heel = plan.get("heel_patch", {})
    heel_manifest_path = (HERE / heel.get("manifest", "")).resolve()
    heel_patch_path = (HERE / heel.get("patch", "")).resolve()
    heel_ok = False
    heel_detail = "ttdy42 落跟补片清单或补片缺失"
    if heel_manifest_path.exists() and heel_patch_path.exists():
        heel_manifest = load_json(heel_manifest_path)
        with Image.open(heel_patch_path) as heel_image:
            heel_mode = heel_image.mode
            heel_size = list(heel_image.size)
        heel_ok = (
            sha256_file(heel_manifest_path) == heel.get("manifest_sha256")
            and sha256_file(heel_patch_path) == heel.get("patch_sha256")
            and heel_manifest.get("source_sha256") == heel.get("source_sha256")
            and heel_manifest.get("patch_sha256") == heel.get("patch_sha256")
            and heel_size == [1248, 1664]
            and heel_mode == "RGBA"
        )
        heel_detail = (
            f"清单 {heel_manifest_path.name}，补片 {heel_size[0]}×{heel_size[1]} {heel_mode}，"
            f"源帧 {heel_manifest.get('source_sha256')}"
        )
    check(
        "ttdy42 落跟补片清单、来源帧与透明补片哈希和尺寸一致",
        heel_ok,
        heel_detail,
    )
    derived = plan.get("derived_frames", {}).get("clap_heel_down", {})
    derived_spec_ok = (
        derived.get("base") == "clap_recovery"
        and derived.get("overlay_sha256") == heel.get("patch_sha256")
        and derived.get("manifest_sha256") == heel.get("manifest_sha256")
        and derived.get("base_sha256") == heel.get("source_sha256")
    )
    check(
        "clap_heel_down 派生帧明确以 clap_recovery 与 ttdy42 补片叠加",
        derived_spec_ok,
        f"derived={derived.get('base')} + {derived.get('overlay', '')}",
    )
    # 补片只改回收帧的授权局部；与原帧合成后的差异应落在授权裁剪内。
    patch_local_ok = False
    patch_local_detail = "未运行"
    if heel_patch_path.exists():
        recovery_path = (HERE / plan["source_frames"]["clap_recovery"]["file"]).resolve()
        with Image.open(recovery_path) as recovery_image, Image.open(heel_patch_path) as patch_image:
            recovery = recovery_image.convert("RGB")
            patch = patch_image.convert("RGBA")
        composite = Image.alpha_composite(recovery.convert("RGBA"), patch).convert("RGB")
        from PIL import ImageChops

        difference_box = ImageChops.difference(recovery, composite).getbbox()
        authorized = list(heel.get("authorized_crop_xyxy", [])) if heel.get("authorized_crop_xyxy") else list(heel_manifest.get("authorized_crop_xyxy", []))
        patch_local_ok = (
            difference_box is not None
            and len(authorized) == 4
            and difference_box[0] >= authorized[0]
            and difference_box[1] >= authorized[1]
            and difference_box[2] <= authorized[2]
            and difference_box[3] <= authorized[3]
        )
        patch_local_detail = f"合成差异 bbox={difference_box}，授权裁剪={authorized}"
    check(
        "落跟补片只改动回收帧授权局部，区外无变化",
        patch_local_ok,
        patch_local_detail,
    )

    plant = plan.get("plant_patch", {})
    plant_manifest_path = (HERE / plant.get("manifest", "")).resolve()
    plant_patch_path = (HERE / plant.get("patch", "")).resolve()
    plant_manifest = {}
    plant_ok = False
    plant_detail = "tu7hkk 全掌承重补片清单或补片缺失"
    if plant_manifest_path.exists() and plant_patch_path.exists():
        plant_manifest = load_json(plant_manifest_path)
        with Image.open(plant_patch_path) as plant_image:
            plant_mode = plant_image.mode
            plant_size = list(plant_image.size)
        plant_ok = (
            sha256_file(plant_manifest_path) == plant.get("manifest_sha256")
            and sha256_file(plant_patch_path) == plant.get("patch_sha256")
            and plant_manifest.get("source", {}).get("sha256") == plant.get("source_sha256")
            and plant_manifest.get("replacement", {}).get("sha256") == plant.get("patch_sha256")
            and plant_size == [1248, 1664]
            and plant_mode == "RGBA"
        )
        plant_detail = (
            f"清单 {plant_manifest_path.name}，补片 {plant_size[0]}×{plant_size[1]} {plant_mode}，"
            f"源帧 {plant_manifest.get('source', {}).get('sha256')}"
        )
    check(
        "tu7hkk 全掌承重补片清单、来源帧与透明补片哈希和尺寸一致",
        plant_ok,
        plant_detail,
    )
    plant_derived = plan.get("derived_frames", {}).get("clap_plant", {})
    plant_derived_ok = (
        plant_derived.get("base") == "clap_recovery"
        and plant_derived.get("overlay_sha256") == plant.get("patch_sha256")
        and plant_derived.get("manifest_sha256") == plant.get("manifest_sha256")
        and plant_derived.get("base_sha256") == plant.get("source_sha256")
    )
    check(
        "clap_plant 派生帧明确以 clap_recovery 与 tu7hkk 全掌承重补片叠加",
        plant_derived_ok,
        f"derived={plant_derived.get('base')} + {plant_derived.get('overlay', '')}",
    )
    plant_local_ok = False
    plant_local_detail = "未运行"
    if plant_patch_path.exists():
        recovery_path = (HERE / plan["source_frames"]["clap_recovery"]["file"]).resolve()
        with Image.open(recovery_path) as recovery_image, Image.open(plant_patch_path) as patch_image:
            recovery = recovery_image.convert("RGB")
            patch = patch_image.convert("RGBA")
        composite = Image.alpha_composite(recovery.convert("RGBA"), patch).convert("RGB")
        difference_box = ImageChops.difference(recovery, composite).getbbox()
        authorized = list(plant.get("authorized_crop_xyxy", [])) if plant.get("authorized_crop_xyxy") else list(plant_manifest.get("authorized_patch_bbox_xyxy", []))
        forefoot = plant.get("screen_right_forefoot_xy", [0, 0])
        heel_xy = plant.get("screen_right_heel_xy", [0, 0])
        floor_y = float(plant.get("floor_y", 0))
        anchors = plant_manifest.get("anchors_xy", {}).get("screen_right", {})
        plant_local_ok = (
            difference_box is not None
            and len(authorized) == 4
            and difference_box[0] >= authorized[0]
            and difference_box[1] >= authorized[1]
            and difference_box[2] <= authorized[2]
            and difference_box[3] <= authorized[3]
            and abs(forefoot[1] - floor_y) <= 3
            and abs(heel_xy[1] - floor_y) <= 3
            and anchors.get("forefoot") == forefoot
            and anchors.get("heel") == heel_xy
        )
        plant_local_detail = (
            f"合成差异 bbox={difference_box}，授权裁剪={authorized}，"
            f"前掌 {forefoot}、后跟 {heel_xy}、地面行 {floor_y}"
        )
    check(
        "全掌承重补片只改回收帧授权局部；右鞋前掌与后跟同落在地面行附近，前掌/后跟锚点与 tu7hkk 清单一致",
        plant_local_ok,
        plant_local_detail,
    )

    clap = plan.get("normalization", {}).get("clap", {})
    hop = plan.get("normalization", {}).get("hop", {})
    sf = plan.get("source_frames", {})

    def landmark(frame: str, key: str) -> dict:
        return sf[frame]["landmarks"][key]

    # 拍手：双眼距离定缩放，支撑脚底定地面。
    clap_scale = float(clap["frames"]["clap_prepare"]["scale"])
    clap_ground = clap["ground_target_xy"]
    prep_support = normalized_point(plan, "clap", "clap_prepare", landmark("clap_prepare", "support_sole_xy"))
    contact_support = list(landmark("clap_contact", "support_sole_xy"))
    recovery_support = list(landmark("clap_recovery", "support_sole_xy"))
    clap_eye_prepare = float(landmark("clap_prepare", "eye_distance_px")) * clap_scale
    clap_eye_contact = float(landmark("clap_contact", "eye_distance_px"))
    check(
        "拍手准备帧按双眼距离缩放后与合掌帧头部尺度一致",
        abs(clap_eye_prepare - clap_eye_contact) <= 2.0,
        f"准备映射后眼距 {clap_eye_prepare:.2f}，合掌眼距 {clap_eye_contact:.2f}",
    )
    check(
        "拍手准备与合掌的支撑脚底落在地面参考线上",
        distance(prep_support, tuple(clap_ground)) <= 1.5
        and abs(contact_support[1] - clap_ground[1]) <= 5.0
        and abs(recovery_support[1] - clap_ground[1]) <= 6.0,
        f"准备映射 {prep_support}，目标 {clap_ground}，合掌 {contact_support}，回收 {recovery_support}",
    )
    prep_toe = normalized_point(plan, "clap", "clap_prepare", landmark("clap_prepare", "right_toe_xy"))
    contact_toe = landmark("clap_contact", "right_toe_xy")
    check(
        "拍手踏步有可见的右脚位移/重心转移，左支撑脚保持落地",
        distance(prep_toe, tuple(contact_toe)) >= 10.0,
        f"准备右脚尖映射 {tuple(round(v, 1) for v in prep_toe)}，合掌右脚尖 {contact_toe}，间距 {distance(prep_toe, tuple(contact_toe)):.1f} px",
    )
    check(
        "合掌帧记录掌心接触锚点（用于合掌保持阶段）",
        landmark("clap_contact", "palms_touch_xy") == [463, 577],
        f"接触锚点 {landmark('clap_contact', 'palms_touch_xy')}",
    )

    # 蹦跳：头部尺度、落影地面、落地双脚中心。
    hop_scale = float(hop["frames"]["hop_airborne"]["scale"])
    takeoff_shadow = landmark("hop_takeoff", "shadow_center_xy")
    airborne_shadow = normalized_point(plan, "hop", "hop_airborne", landmark("hop_airborne", "shadow_center_xy"))
    air_shadow_bottom = normalized_point(
        plan, "hop", "hop_airborne", [0.0, float(landmark("hop_airborne", "shadow_bottom_y"))]
    )[1]
    ground_shadow_bottom = float(hop["ground_shadow_bottom_y"])
    air_eye = float(landmark("hop_airborne", "eye_distance_px")) * hop_scale
    take_eye = float(landmark("hop_takeoff", "eye_distance_px"))
    check(
        "蹦跳腾空帧按双眼距离缩放后与起跳帧头部尺度一致",
        abs(air_eye - take_eye) <= 2.0,
        f"腾空映射后眼距 {air_eye:.2f}，起跳眼距 {take_eye:.2f}",
    )
    check(
        "蹦跳腾空帧的落影中心与底边对齐起跳帧地面参考",
        abs(airborne_shadow[0] - takeoff_shadow[0]) <= 2.0
        and abs(air_shadow_bottom - ground_shadow_bottom) <= 2.0,
        f"腾空落影映射 {tuple(round(v, 1) for v in airborne_shadow)}，底边 {air_shadow_bottom:.1f}；起跳落影 {takeoff_shadow}，地面 {ground_shadow_bottom}",
    )
    landing_tx = hop["frames"]["hop_landing"]["translate"][0]
    takeoff_foot_center = (
        (landmark("hop_takeoff", "left_forefoot_xy")[0] + landmark("hop_takeoff", "right_forefoot_xy")[0]) / 2,
        (landmark("hop_takeoff", "left_forefoot_xy")[1] + landmark("hop_takeoff", "right_forefoot_xy")[1]) / 2,
    )
    landing_foot_center = (
        (landmark("hop_landing", "left_sole_xy")[0] + landmark("hop_landing", "right_sole_xy")[0]) / 2 + landing_tx,
        (landmark("hop_landing", "left_sole_xy")[1] + landmark("hop_landing", "right_sole_xy")[1]) / 2,
    )
    check(
        "蹦跳落地与起跳的双脚中心水平对齐，落地双脚在地面参考上",
        abs(landing_foot_center[0] - takeoff_foot_center[0]) <= 1.5
        and abs(landing_foot_center[1] - takeoff_foot_center[1]) <= 8.0
        and abs(landmark("hop_landing", "shadow_bottom_y") - ground_shadow_bottom) <= 1.0,
        f"落地双脚中心 {tuple(round(v, 1) for v in landing_foot_center)}，起跳 {takeoff_foot_center}",
    )
    air_shoe_bottom = normalized_point(
        plan, "hop", "hop_airborne", [0.0, float(landmark("hop_airborne", "shoe_bottom_y"))]
    )[1]
    jump_height = ground_shadow_bottom - air_shoe_bottom
    check(
        "腾空帧鞋底高于地面参考，腾空高度可核对",
        50.0 <= jump_height <= 250.0,
        f"腾空鞋底映射 y={air_shoe_bottom:.1f}，地面参考 {ground_shadow_bottom:.1f}，高度 {jump_height:.1f} px",
    )

    # 相位与时间线。
    actions = plan.get("actions", [])
    action_map = {action["id"]: action for action in actions}
    timeline_ok = True
    timeline_details = []
    required_holds = {
        "clap_step": ["clap_plant", "clap_contact", "clap_recovery", "clap_heel_down"],
        "happy_hop": ["hop_airborne", "hop_landing"],
    }
    for action in actions:
        phases = action.get("phases", [])
        cursor = 0.0
        hold_images = []
        labels = []
        for phase in phases:
            if abs(phase["start"] - cursor) > 1e-6:
                timeline_ok = False
                timeline_details.append(f"{action['id']}: 相位不连续")
            if phase["kind"] == "hold":
                hold_images.append(phase.get("image"))
                labels.append(phase.get("label", ""))
            elif phase["kind"] == "blend":
                for end_name in ("from", "to"):
                    if phase.get(end_name) not in sf and phase.get(end_name) not in plan.get("derived_frames", {}):
                        timeline_ok = False
                        timeline_details.append(f"{action['id']}: blend 引用了未知帧")
            else:
                timeline_ok = False
                timeline_details.append(f"{action['id']}: 未知相位类型")
            cursor = phase["end"]
        if abs(cursor - action["duration_s"]) > 1e-6:
            timeline_ok = False
            timeline_details.append(f"{action['id']}: 相位未覆盖动作时长")
        for required in required_holds.get(action["id"], []):
            if required not in hold_images:
                timeline_ok = False
                timeline_details.append(f"{action['id']}: 缺少 {required} 保持相位")
        if phases and phases[0]["kind"] != "hold":
            timeline_ok = False
            timeline_details.append(f"{action['id']}: 开头不是保持")
        if phases and phases[-1]["kind"] != "hold":
            timeline_ok = False
            timeline_details.append(f"{action['id']}: 结尾不是保持")
        if phases and phases[-1].get("image") != action.get("start_image"):
            timeline_ok = False
            timeline_details.append(f"{action['id']}: 末帧未回到起始待机图")
        if action.get("start_image") != action.get("end_image"):
            timeline_ok = False
            timeline_details.append(f"{action['id']}: 起止图不同")
        timeline_details.append(f"{action['id']} 相位 {len(phases)} 段，末段 {phases[-1].get('label') if phases else '无'}")
    check(
        "相位时间线连续、保持转场合法，并包含合掌/回收/腾空/落地与回待机保持",
        timeline_ok,
        "；".join(timeline_details),
    )

    check(
        "拍手踏步为双脚平放待机首尾呼应的循环，开心蹦跳为回准备帧的单次",
        action_map.get("clap_step", {}).get("loop") is True
        and action_map.get("clap_step", {}).get("start_image") == "clap_plant"
        and action_map.get("clap_step", {}).get("end_image") == "clap_plant"
        and action_map.get("happy_hop", {}).get("loop") is False
        and action_map.get("happy_hop", {}).get("start_image") == "hop_takeoff"
        and action_map.get("happy_hop", {}).get("end_image") == "hop_takeoff",
        "；".join(
            f"{a['id']}: loop={a['loop']}, {a['start_image']}->{a['end_image']}"
            for a in actions
        ),
    )

    # 掌心/脚底/距离检查来自源锚点，时间线必须真正停在这些关键帧上。
    check(
        "拍手合掌与蹦跳腾空/落地各保留至少 0.2 秒可核对关键姿势",
        all(
            any(phase["kind"] == "hold" and phase.get("image") == image and phase["end"] - phase["start"] >= 0.2 for phase in action_map[aid]["phases"])
            for aid, images in (("clap_step", ["clap_contact"]), ("happy_hop", ["hop_airborne", "hop_landing"]))
            for image in images
        ),
        "；".join(
            f"{aid}: {[(p.get('image'), p['end'] - p['start']) for p in action_map[aid]['phases'] if p['kind'] == 'hold']}"
            for aid in ("clap_step", "happy_hop")
        ),
    )
    heel_hold_ok = any(
        phase["kind"] == "hold"
        and phase.get("image") == "clap_heel_down"
        and phase["end"] - phase["start"] >= 0.2
        for phase in action_map.get("clap_step", {}).get("phases", [])
    )
    check(
        "拍手回收后的落跟阶段保留可见保持，停顿后再接全掌承重",
        heel_hold_ok,
        "；".join(
            f"{phase.get('label')}: {phase['end'] - phase['start']:.1f}s"
            for phase in action_map.get("clap_step", {}).get("phases", [])
            if phase.get("image") == "clap_heel_down"
        ),
    )
    plant_hold_ok = any(
        phase["kind"] == "hold"
        and phase.get("image") == "clap_plant"
        and phase["end"] - phase["start"] >= 0.2
        for phase in action_map.get("clap_step", {}).get("phases", [])
    )
    check(
        "拍手在落跟后进入全掌承重，并以双脚平放保持作为待机收势",
        plant_hold_ok,
        "；".join(
            f"{phase.get('label')}: {phase['end'] - phase['start']:.1f}s"
            for phase in action_map.get("clap_step", {}).get("phases", [])
            if phase.get("image") == "clap_plant"
        ),
    )

    # GIF 指标与校对图。
    gif_metrics_report = {}
    gif_ok = True
    for action in actions:
        spec = EXPECTED_GIFS[action["id"]]
        path = args.plan.parent / "review" / spec["file"]
        if not path.exists():
            gif_ok = False
            gif_metrics_report[spec["file"]] = {"error": "文件不存在"}
            continue
        total_ms, durations, size, loop = gif_metrics(path)
        gif_metrics_report[spec["file"]] = {
            "frames": len(durations),
            "total_ms": total_ms,
            "frame_ms": sorted(set(durations)),
            "size": list(size),
            "loop": loop,
        }
        if not (
            size == PREVIEW_SIZE
            and loop == 0
            and abs(total_ms - spec["total_ms"]) <= 1
            and all(duration > 0 for duration in durations)
        ):
            gif_ok = False
    check(
        "拍手与蹦跳 GIF 的尺寸、总时长和循环符合预期",
        gif_ok,
        "；".join(f"{name}: {info}" for name, info in gif_metrics_report.items()),
    )
    check(
        "拍手与蹦跳的原始渲染帧数分别为 30 与 21（GIF 编码可合并相同帧）",
        round(action_map["clap_step"]["duration_s"] * action_map["clap_step"]["fps"]) == EXPECTED_GIFS["clap_step"]["raw_frames"]
        and round(action_map["happy_hop"]["duration_s"] * action_map["happy_hop"]["fps"]) + 1 == EXPECTED_GIFS["happy_hop"]["raw_frames"],
        f"clap 原始 {round(action_map['clap_step']['duration_s'] * action_map['clap_step']['fps'])}，hop 原始 {round(action_map['happy_hop']['duration_s'] * action_map['happy_hop']['fps']) + 1}",
    )
    for group, filename in (("clap", "clap-check.png"), ("hop", "hop-check.png")):
        path = args.plan.parent / "review" / filename
        if path.exists():
            with Image.open(path) as image:
                check(
                    f"{filename} 为 {EXPECTED_CHECK_SIZES[group][0]}×{EXPECTED_CHECK_SIZES[group][1]} RGB PNG",
                    image.size == EXPECTED_CHECK_SIZES[group] and image.mode == "RGB",
                    f"{image.size[0]}×{image.size[1]} {image.mode}",
                )
        else:
            check(f"{filename} 存在", False, "文件不存在")

    # Live2D 状态、图层/参数映射与无声。
    mapping = plan.get("mapping", {})
    live2d = plan.get("live2d", {})
    mapping_ok = (
        live2d.get("status") == "not_connected"
        and set(mapping) == {"clap_step", "happy_hop"}
        and all("frame_layers" in mapping[action_id] and "proposed_parameters" in mapping[action_id] and "missing" in mapping[action_id] for action_id in ("clap_step", "happy_hop"))
    )
    check(
        "Live2D 实际接入状态为未接入，并附两条动作的图层/参数映射与缺失项",
        mapping_ok,
        f"status={live2d.get('status')}；mapping={list(mapping)}",
    )
    audio_extensions = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}
    audio_files = [str(path.relative_to(HERE)) for path in HERE.rglob("*") if path.suffix.lower() in audio_extensions]
    check(
        "本包没有音频文件，保持无声预演",
        not audio_files,
        f"音频文件 {audio_files or '无'}",
    )

    readme = HERE / "README.md"
    readme_text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    check(
        "README 写清拍手、蹦跳、已知缺口、映射和 Live2D 未接入",
        readme.exists()
        and all(
            keyword in readme_text
            for keyword in (
                "拍手踏步",
                "开心蹦跳",
                "右跟下落",
                "落跟",
                "全掌承重",
                "双脚平放",
                "ttdy42",
                "tu7hkk",
                "不是 Live2D",
                "未接入",
                "tha1ur",
                "无声",
            )
        ),
        f"README {'存在' if readme.exists() else '缺失'}",
    )

    summary = {
        "pass": sum(1 for item in checks if item["status"] == "PASS"),
        "fail": sum(1 for item in checks if item["status"] == "FAIL"),
    }
    report = {
        "schema": "clap-hop-actions-verification/v2",
        "task": "tha1ur",
        "provenance": plan.get("provenance"),
        "plant_patch": plant,
        "plant_derived": plant_derived,
        "derived_frames": plan.get("derived_frames"),
        "normalization": plan.get("normalization"),
        "source_frames": {
            name: {"file": spec["file"], "sha256": spec["sha256"], "size_wh": spec["size_wh"]}
            for name, spec in sf.items()
        },
        "alignment_checks": {
            "clap_prepare_eye_distance_mapped": clap_eye_prepare,
            "clap_contact_eye_distance": clap_eye_contact,
            "clap_prepare_support_mapped": list(prep_support),
            "clap_ground_target": clap_ground,
            "clap_right_toe_distance_px": distance(prep_toe, tuple(contact_toe)),
            "hop_airborne_eye_distance_mapped": air_eye,
            "hop_takeoff_eye_distance": take_eye,
            "hop_airborne_shadow_mapped": list(airborne_shadow),
            "hop_airborne_shadow_bottom_mapped": air_shadow_bottom,
            "hop_ground_shadow_bottom": ground_shadow_bottom,
            "hop_jump_height_px": jump_height,
            "hop_landing_foot_center": list(landing_foot_center),
            "hop_takeoff_foot_center": list(takeoff_foot_center),
        },
        "actions": {
            action["id"]: {
                "duration_s": action["duration_s"],
                "loop": action["loop"],
                "start_image": action["start_image"],
                "end_image": action["end_image"],
                "preview_file": action["preview_file"],
                "phases": action["phases"],
            }
            for action in actions
        },
        "gifs": gif_metrics_report,
        "mapping": mapping,
        "live2d": live2d,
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
    (HERE / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"已写入 {HERE / 'SHA256SUMS'}")
    if summary["fail"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
