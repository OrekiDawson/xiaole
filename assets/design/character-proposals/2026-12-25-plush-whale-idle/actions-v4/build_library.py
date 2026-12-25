#!/usr/bin/env python3
"""把小鲸童抱鲸动作的三个来源包合流成统一动作库，并生成索引与速览。

来源动作数据：
- actions-v2：6 条基础动作（挥手仍只有参数轨道）；
- actions-v3：4 条安静陪伴动作；
- performance-v1：抚摸动作的补底表演数据。

本脚本不重绘角色、不生成新的动作美术；每个动作的完整预演仍留在来源包。
它合并动作数据，给每条动作标注 render_mode、来源包和来源预览路径，并
生成一条按动作顺序排列的关键段速览 GIF 与一张九宫格索引图。
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
IDLE_DIR = HERE.parent
REPO_ROOT = HERE.parents[4]
PLAN_PATH = HERE / "action-plan.json"
REVIEW_DIR = HERE / "review"
SHOWREEL_PATH = REVIEW_DIR / "library-showreel.gif"
INDEX_PATH = REVIEW_DIR / "library-index.png"

SHOWREEL_SIZE = (520, 780)
TITLE_CARD_MS = 1200
SEGMENT_MS = 1200
SHOWREEL_FPS = 10
SHOWREEL_SCALE = 0.3125
INDEX_COLUMNS = 3
INDEX_MARGIN = 24
INDEX_GAP = 18
INDEX_PANEL_W = 300
INDEX_PANEL_H = 450
INDEX_CAPTION_H = 36
INDEX_ROW_GAP = 14
INDEX_HEADER_H = 96
INDEX_FOOTER_H = 40
INDEX_SIZE = (984, 1622)

FONT_REGULAR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

PAPER = (248, 244, 236)
INK = (29, 37, 49)
MUTED = (105, 102, 95)

SOURCES = {
    "actions-v2": {
        "plan": "../actions-v2/action-plan.json",
        "branch": "art/laptop-plush-whale-actions-v2",
        "commit": "76c1c8586ffab9667abc173bbef0bb86fc9a7023",
        "plan_sha256": "7ab43cc9d02ff5ce41083f8fb4b75b8a1739e5a98c8fe24d90e6bb2669353d30",
    },
    "actions-v3": {
        "plan": "../actions-v3/action-plan.json",
        "branch": "art/laptop-plush-whale-actions-v3",
        "commit": "b8cc3ab69648670602971f51d5ba45842bfd652a",
        "plan_sha256": "9d73810c06cf4975edd83b021f5bd4e3781e5dc2884d9dda8e966355a244459b",
    },
    "performance-v1": {
        "plan": "../performance-v1/action-plan.json",
        "branch": "art/laptop-plush-whale-performance",
        "commit": "a702bddfc3b01b4a54f0c65d99b259399cdd987e",
        "plan_sha256": "7d5d033ecbc067c8f9d1a151e662ccfb2a3db90a38df9a7f56259dc005172561",
    },
}

# 统一动作库的动作顺序。抚摸使用 performance-v1 的补底版本；挥手放在最后，
# 保留它的参数轨道但继续不生成预演。
ACTION_SPECS = [
    ("idle_breath", "actions-v2"),
    ("pet_whale", "performance-v1"),
    ("head_smile", "actions-v2"),
    ("hug_tight", "actions-v2"),
    ("sleepy", "actions-v2"),
    ("look_up", "actions-v3"),
    ("curious_tilt", "actions-v3"),
    ("nuzzle_whale", "actions-v3"),
    ("gentle_sway", "actions-v3"),
    ("wave", "actions-v2"),
]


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


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REGULAR, size, index=2)


def validate_plans(plans: dict[str, dict]) -> None:
    base = plans["actions-v2"]
    for package, plan in plans.items():
        for key in ("source_art", "layer_interface", "pivots", "regions"):
            if canonical(plan[key]) != canonical(base[key]):
                raise SystemExit(f"{package} 的 {key} 与 actions-v2 不一致")
    base_parameters = plans["actions-v3"]["parameters"]
    for package, plan in plans.items():
        for key, value in plan["parameters"].items():
            if canonical(value) != canonical(base_parameters.get(key)):
                raise SystemExit(f"{package} 的参数 {key} 与 actions-v3 的统一参数不一致")
    if set(base_parameters) - set(plans["actions-v2"]["parameters"]) != {"ParamEyeBallX"}:
        raise SystemExit("参数扩展与预期不符；请核对 actions-v3 的新增参数")
    if set(plans["actions-v2"]["parameters"]) - set(base_parameters):
        raise SystemExit("actions-v3 的参数缺少 actions-v2 的已有项")


def action_sources(plans: dict[str, dict]) -> dict[str, dict[str, dict]]:
    return {
        package: {action["id"]: action for action in plan["actions"]}
        for package, plan in plans.items()
    }


def merge_actions(plans: dict[str, dict]) -> list[dict]:
    sources = action_sources(plans)
    merged = []
    for action_id, package in ACTION_SPECS:
        if action_id not in sources[package]:
            raise SystemExit(f"{package} 中缺少动作 {action_id}")
        action = json.loads(json.dumps(sources[package][action_id], ensure_ascii=False))
        action["source_package"] = package
        if action_id == "pet_whale":
            if action.get("render_mode") != "underlay":
                raise SystemExit("抚摸动作未使用 performance-v1 的补底版本")
        else:
            action["render_mode"] = "mesh"
        if action.get("preview"):
            if not action.get("preview_file"):
                raise SystemExit(f"{action_id} 标为可预演但没有 preview_file")
            action["preview_file"] = f"../{package}/{action['preview_file']}"
            action["preview_package"] = package
        else:
            if action.get("preview_file") is not None:
                raise SystemExit(f"{action_id} 未预演但带有 preview_file")
            action["preview_package"] = package
            action["preview_note"] = "整段动作只交付参数轨道；挥手需要更大的遮挡补绘与右袖分节，暂不生成预演。"
        merged.append(action)
    if len({action["id"] for action in merged}) != len(merged):
        raise SystemExit("合并后的动作 ID 发生重复")
    return merged


def read_gif(path: Path) -> tuple[list[Image.Image], list[int], tuple[int, int]]:
    frames: list[Image.Image] = []
    durations: list[int] = []
    with Image.open(path) as image:
        size = image.size
        for index in range(image.n_frames):
            image.seek(index)
            frames.append(image.convert("RGB").copy())
            durations.append(int(image.info.get("duration", 0)))
    return frames, durations, size


def frame_at_time(frames: list[Image.Image], durations: list[int], time_ms: int) -> Image.Image:
    elapsed = 0
    chosen = frames[-1]
    for frame, duration in zip(frames, durations):
        elapsed += duration
        if time_ms < elapsed:
            return frame
        chosen = frame
    return chosen


def segment_frames(
    frames: list[Image.Image], durations: list[int], center_ms: int, segment_ms: int
) -> list[tuple[Image.Image, int]]:
    total = sum(durations)
    use_ms = min(segment_ms, total)
    low = max(0, min(center_ms - use_ms // 2, total - use_ms))
    high = low + use_ms
    result: list[tuple[Image.Image, int]] = []
    elapsed = 0
    for frame, duration in zip(frames, durations):
        start, end = elapsed, elapsed + duration
        overlap_start = max(low, start)
        overlap_end = min(high, end)
        if overlap_end > overlap_start:
            result.append((frame, overlap_end - overlap_start))
        elapsed = end
        if elapsed >= high:
            break
    return result


def title_card(plan: dict) -> Image.Image:
    with Image.open(REPO_ROOT / plan["source_art"]["file"]) as source:
        base = source.convert("RGB").resize(SHOWREEL_SIZE, Image.Resampling.LANCZOS)
    overlay = Image.new("RGBA", SHOWREEL_SIZE, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle((0, 536, SHOWREEL_SIZE[0], SHOWREEL_SIZE[1]), fill=(17, 27, 42, 196))
    draw.text((28, 558), "小鲸童抱鲸鱼", font=load_font(38, bold=True), fill=(250, 246, 236))
    draw.text((30, 608), "统一动作库", font=load_font(26, bold=True), fill=(250, 246, 236))
    draw.text((30, 652), "10 条动作 · 9 条预演 · 挥手暂待补层", font=load_font(17), fill=(235, 229, 215))
    draw.text((30, 684), "来源 actions-v2 · actions-v3 · performance-v1", font=load_font(13), fill=(214, 207, 192))
    draw.text((30, 710), "抚摸使用 petting-underlay-v1 补底", font=load_font(13), fill=(214, 207, 192))
    return Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")


def quantized_palette(frames: list[Image.Image]) -> Image.Image:
    mosaic_width = 520
    mosaic_height = 120
    mosaic = Image.new("RGB", (mosaic_width, mosaic_height), PAPER)
    cell_w = mosaic_width // 4
    cell_h = mosaic_height // 3
    for index, frame in enumerate(frames[:12]):
        thumb = frame.resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        mosaic.paste(thumb, ((index % 4) * cell_w, (index // 4) * cell_h))
    return mosaic.quantize(colors=256, method=Image.Quantize.MEDIANCUT)


def build_showreel(
    plan: dict, merged_actions: list[dict], previews: dict[str, dict]
) -> dict:
    frames: list[Image.Image] = [title_card(plan)]
    durations: list[int] = [TITLE_CARD_MS]
    palette_samples: list[Image.Image] = [frames[0]]
    segments: list[dict] = []
    for action in merged_actions:
        if not action.get("preview"):
            continue
        preview = previews[action["id"]]
        key_times = action.get("key_poses_s") or [0.0]
        center_s = float(key_times[-2]) if len(key_times) >= 2 else float(key_times[0])
        center_ms = round(center_s * 1000)
        part = segment_frames(preview["frames"], preview["durations"], center_ms, SEGMENT_MS)
        if not part:
            raise SystemExit(f"{action['id']} 无法截取预演片段")
        palette_samples.append(part[len(part) // 2][0])
        frames.extend(frame for frame, _ in part)
        durations.extend(duration for _, duration in part)
        segments.append(
            {
                "id": action["id"],
                "source_package": action["preview_package"],
                "center_s": center_s,
                "duration_ms": sum(duration for _, duration in part),
            }
        )
    palette = quantized_palette(palette_samples)
    quantized = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    quantized[0].save(
        SHOWREEL_PATH,
        format="GIF",
        save_all=True,
        append_images=quantized[1:],
        duration=durations,
        loop=0,
        optimize=True,
        disposal=0,
    )
    with Image.open(SHOWREEL_PATH) as image:
        total_ms = 0
        frame_count = image.n_frames
        for index in range(frame_count):
            image.seek(index)
            total_ms += int(image.info.get("duration", 0))
        size = list(image.size)
    return {
        "showreel": "review/library-showreel.gif",
        "showreel_size_wh": size,
        "showreel_duration_ms": total_ms,
        "showreel_frame_count": frame_count,
        "title_card_ms": TITLE_CARD_MS,
        "segment_ms": SEGMENT_MS,
        "segments": segments,
        "note": "速览按动作库顺序截取每条动作关键段落的 1.2 秒；完整时长和完整预演仍在来源包。",
    }


def build_index_sheet(
    merged_actions: list[dict], previews: dict[str, dict], selected: dict[str, Image.Image]
) -> tuple[int, int]:
    preview_count = sum(1 for action in merged_actions if action.get("preview"))
    rows = (preview_count - 1) // INDEX_COLUMNS + 1
    width = INDEX_MARGIN * 2 + INDEX_PANEL_W * INDEX_COLUMNS + INDEX_GAP * (INDEX_COLUMNS - 1)
    height = (
        INDEX_HEADER_H
        + rows * (INDEX_PANEL_H + INDEX_CAPTION_H + INDEX_ROW_GAP)
        - INDEX_ROW_GAP
        + INDEX_FOOTER_H
    )
    if (width, height) != INDEX_SIZE:
        raise SystemExit(f"索引图尺寸计算为 {(width, height)}，与预期 {INDEX_SIZE} 不符")
    sheet = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(sheet)
    draw.text((INDEX_MARGIN, 16), "小鲸童抱鲸鱼 · 统一动作库", font=load_font(30, bold=True), fill=INK)
    draw.text(
        (INDEX_MARGIN, 58),
        "10 条动作 / 9 条可预演；抚摸使用 petting-underlay-v1 补底；完整预演见来源包。",
        font=load_font(15),
        fill=MUTED,
    )
    title_font = load_font(14, bold=True)
    for index, action in enumerate(merged_actions):
        if action.get("preview"):
            row, column = divmod(index, INDEX_COLUMNS)
            x = INDEX_MARGIN + column * (INDEX_PANEL_W + INDEX_GAP)
            y = INDEX_HEADER_H + row * (INDEX_PANEL_H + INDEX_CAPTION_H + INDEX_ROW_GAP)
            frame = selected[action["id"]].resize((INDEX_PANEL_W, INDEX_PANEL_H), Image.Resampling.LANCZOS)
            sheet.paste(frame, (x, y))
            draw.rectangle((x, y, x + INDEX_PANEL_W - 1, y + INDEX_PANEL_H - 1), outline=(203, 197, 185), width=1)
            draw.text(
                (x + 2, y + INDEX_PANEL_H + 7),
                f"{action['title']} · {action['id']} · {action['source_package']}",
                font=title_font,
                fill=INK,
            )
    draw.text(
        (INDEX_MARGIN, height - 28),
        "挥手待遮挡补绘与右袖分节；本库只复用来源预演，不是 Live2D 成品。",
        font=load_font(14),
        fill=MUTED,
    )
    sheet.save(INDEX_PATH, optimize=True)
    return width, height


def main() -> None:
    plans: dict[str, dict] = {}
    for package, info in SOURCES.items():
        path = (HERE / info["plan"]).resolve()
        if not path.exists():
            raise SystemExit(f"找不到来源动作计划：{path}")
        digest = sha256_file(path)
        if digest != info["plan_sha256"]:
            raise SystemExit(f"{package} 的 action-plan.json 哈希不符：{digest}")
        plans[package] = load_json(path)
    validate_plans(plans)
    merged_actions = merge_actions(plans)

    previews: dict[str, dict] = {}
    selected: dict[str, Image.Image] = {}
    for action in merged_actions:
        if not action.get("preview"):
            continue
        preview_path = (HERE / action["preview_file"]).resolve()
        if not preview_path.exists():
            raise SystemExit(f"找不到预演：{preview_path}")
        frames, durations, size = read_gif(preview_path)
        key_times = action.get("key_poses_s") or [0.0]
        center_s = float(key_times[-2]) if len(key_times) >= 2 else float(key_times[0])
        center_ms = round(center_s * 1000)
        previews[action["id"]] = {
            "frames": frames,
            "durations": durations,
            "size": size,
            "center_s": center_s,
        }
        selected[action["id"]] = frame_at_time(frames, durations, center_ms)

    library_preview = build_showreel(plans["actions-v2"], merged_actions, previews)
    index_size = build_index_sheet(merged_actions, previews, selected)
    library_preview["index_sheet"] = "review/library-index.png"
    library_preview["index_sheet_size_wh"] = list(index_size)

    base = json.loads(json.dumps(plans["actions-v2"], ensure_ascii=False))
    base["schema"] = "plush-whale-actions/v4"
    base["task"] = "tzluht"
    base["title"] = "小鲸童抱鲸鱼 · 统一动作库（10 条）"
    base["description"] = (
        "把 actions-v2 的 6 条动作、actions-v3 的 4 条安静陪伴动作与 performance-v1 的抚摸补底表演"
        "合流为统一动作库；抚摸使用 petting-underlay-v1，其余动作保持 2.5D 网格预演。"
        "本库不重绘角色、不新增动作美术；每个动作的完整预演仍留在来源包，本目录提供合并计划、速览与索引。"
    )
    base["revision"] = {
        "version": 4,
        "based_on": ["actions-v2/v2", "actions-v3/v3", "performance-v1/v1"],
        "changes": [
            "合并 10 条动作，统一动作顺序和 render_mode",
            "把 actions-v2 的 6 条、actions-v3 的 4 条与 performance-v1 的抚摸补底放到同一动作计划",
            "保留挥手参数轨道与 preview=false，放到库末",
            "新增统一库速览 GIF 与九宫格索引图，不改写来源预演",
        ],
    }
    base["parameters"] = json.loads(json.dumps(plans["actions-v3"]["parameters"], ensure_ascii=False))
    base["actions"] = merged_actions
    base["underlay"] = json.loads(json.dumps(plans["performance-v1"]["underlay"], ensure_ascii=False))
    base["preview"] = {
        "size_wh": list(SHOWREEL_SIZE),
        "scale_from_fullres": SHOWREEL_SCALE,
        "fps": SHOWREEL_FPS,
        "frame_duration_ms": 100,
        "method": "各来源包既有的 2.5D 网格/补底预演；本库只复用并制作速览与索引，不重新渲染单条动作。",
        "label": "来源预览保留各自标签；库速览首帧为动作库标题卡",
        "library_preview": library_preview,
        "notes": [
            "per-action preview_file 指向来源包；preview_package 记录归属。来源预览的尺寸、时长和字节未改动。",
            "抚摸的动作数据取 performance-v1，使用 petting-underlay-v1 补底与动作右手；其余动作保持网格预演。",
            "挥手仍 preview=false，只交参数轨道；需要更大的遮挡补绘与右袖分节后再预演。",
            "动作库速览为每条动作关键段落的 1.2 秒取样，不是完整动作播放；完整预演见来源包。",
            "本库不是 Live2D 绑定、客户端播放或最终审美确认。",
        ],
    }
    base["rig_handoff"] = {
        "status": "统一动作库；10 条动作，9 条可预演；抚摸使用补底；挥手仍待遮挡补绘与右袖分节。",
        "preview_deferred": {
            "wave": ["整段动作（preview=false）"],
            "reason": "单层袖子与大角度抬臂会露出鲸背/鲸头与外套遮挡空洞；需先补绘并把右袖做成可弯曲、可分段的前臂/手腕。",
        },
        "facial": plans["actions-v2"]["rig_handoff"]["facial"],
        "body": plans["actions-v2"]["rig_handoff"]["body"],
        "hidden_areas": plans["actions-v2"]["rig_handoff"]["hidden_areas"],
        "z_order": plans["actions-v2"]["rig_handoff"]["z_order"],
        "first_actions": [action["id"] for action in merged_actions if action.get("preview")],
        "deferred_actions": ["wave"],
        "underlay": plans["performance-v1"]["rig_handoff"].get("underlay", ""),
        "related_actions": "来源：actions-v2（6 条）、actions-v3（安静陪伴 4 条）、performance-v1（抚摸补底表演）；来源目录均保留。",
    }
    base["limitations"] = [
        "本库是 actions-v2、actions-v3 与 performance-v1 的动作数据合流索引，不是新的动画或美术；单条预演仍在来源包。",
        "统一库覆盖 10 条动作，其中 9 条有来源预演；挥手仍只交参数轨，未生成预演。",
        "预演为单张原图与 layers-v1 分层软遮罩的 2.5D 网格/补底预演，不是 Live2D 模型、moc3 或客户端成品。",
        "预演已接入 blink-v1 的半闭/闭眼替换层；嘴型、视线、笑眼与眉部仍只以参数轨道交付。",
        "抚摸使用 petting-underlay-v1，只覆盖小幅抚摸的 -2°/-2px 与 4.5°/+5px 极位；轻抱、挥手和更大手臂动作不在补底范围。",
        "未在实体扬声器、DSH Go 客户端或伙伴小屋中验证；本库没有修改模型绑定。",
    ]
    base["library"] = {
        "version": 4,
        "action_count": len(merged_actions),
        "preview_action_count": sum(1 for action in merged_actions if action.get("preview")),
        "source_packages": {
            package: {
                "plan": info["plan"],
                "plan_sha256": info["plan_sha256"],
                "branch": info["branch"],
                "commit": info["commit"],
                "action_ids": [action["id"] for action in plans[package]["actions"]],
            }
            for package, info in SOURCES.items()
        },
        "dependencies": {
            "layers-v1": {
                "manifest": base["layer_interface"]["manifest"],
                "manifest_sha256": base["layer_interface"]["manifest_sha256"],
                "source_branch": base["layer_interface"]["source_branch"],
                "source_commit": base["layer_interface"]["source_commit"],
            },
            "blink-v1": {
                "manifest": base["layer_interface"]["blink_v1"]["manifest"],
                "manifest_sha256": base["layer_interface"]["blink_v1"]["manifest_sha256"],
                "source_branch": base["layer_interface"]["blink_v1"]["source_branch"],
                "source_commit": base["layer_interface"]["blink_v1"]["source_commit"],
            },
            "petting-underlay-v1": {
                "manifest": base["underlay"]["manifest"],
                "manifest_sha256": base["underlay"]["manifest_sha256"],
                "source_branch": base["underlay"]["source_branch"],
                "source_commit": base["underlay"]["source_commit"],
            },
        },
        "branch": "art/laptop-plush-whale-actions-v4",
        "note": "本分支已合流 actions-v2、actions-v3、performance-v1、layers-v1、blink-v1 与 petting-underlay-v1。",
    }
    base["live2d"] = {
        "status": "not_connected",
        "note": "本库只整理动作数据与预演引用，没有修改 Live2D 模型、参数绑定或 moc3。",
    }
    PLAN_PATH.write_text(json.dumps(base, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"已写入 {PLAN_PATH}")
    print(f"动作 {len(merged_actions)} 条，可预演 {sum(1 for action in merged_actions if action.get('preview'))} 条")
    print(f"速览 {SHOWREEL_PATH}，{library_preview['showreel_duration_ms']} ms，{library_preview['showreel_frame_count']} 帧")
    print(f"索引 {INDEX_PATH}，{index_size[0]}×{index_size[1]}")


if __name__ == "__main__":
    main()
