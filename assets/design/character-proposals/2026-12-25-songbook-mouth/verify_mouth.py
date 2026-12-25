#!/usr/bin/env python3
"""独立验证歌本候选的嘴型 half/closed 局部层、清单、校样与局部性。"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
DEFAULT_SOURCE = HERE.parent / "2026-12-25-seedream55-songbook-candidate-01.png"
DEFAULT_MANIFEST = HERE / "manifest.json"
DEFAULT_BLEND = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
ARTIFACTS = (
    "manifest.json",
    "rebuild_mouth.py",
    "verify_mouth.py",
    "README.md",
    "mouth-half.png",
    "mouth-closed.png",
    "review/mouth-preview.png",
    "review/verification.json",
)
EXPECTED_PREVIEW_SIZE = (1524, 656)
EXPECTED_LAYER_SIZE = (1664, 2496)
EXPECTED_SOURCE_SIZE = (1664, 2496)
EXPECTED_ALPHA_BBOX_ALLOWED = (588, 505, 768, 665)
EXPECTED_COVER_MIN_ALPHA = 250
DARK_RED_RULE = "R-G > 60 且 G < 110 且 B < 90"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ellipse_contains(center: tuple[int, int], radius: tuple[int, int], x: int, y: int) -> bool:
    dx = (x - center[0]) / radius[0]
    dy = (y - center[1]) / radius[1]
    return dx * dx + dy * dy <= 1.0


def composite(source: Image.Image, layer: Image.Image | None) -> Image.Image:
    if layer is None:
        return source.copy()
    return Image.alpha_composite(source.convert("RGBA"), layer).convert("RGB")


def dark_red_count(image: Image.Image, center: tuple[int, int], radius: tuple[int, int]) -> tuple[int, int]:
    count = 0
    total = 0
    for y in range(center[1] - radius[1], center[1] + radius[1] + 1):
        for x in range(center[0] - radius[0], center[0] + radius[0] + 1):
            if not ellipse_contains(center, radius, x, y):
                continue
            total += 1
            r, g, b = image.getpixel((x, y))[:3]
            if r - g > 60 and g < 110 and b < 90:
                count += 1
    return count, total


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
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

    manifest_exists = args.manifest.exists()
    manifest = (
        json.loads(args.manifest.read_text(encoding="utf-8"))
        if manifest_exists
        else {}
    )
    manifest_sha = sha256_file(args.manifest) if manifest_exists else "missing"
    source_exists = args.source.exists()
    source_sha = sha256_file(args.source) if source_exists else "missing"
    source = Image.open(args.source).convert("RGB") if source_exists else None

    check(
        "原画底稿存在且 SHA-256 与重建脚本、清单一致",
        source_exists
        and source_sha == manifest.get("source", {}).get("sha256")
        and source_sha
        == "21442f84c533bbc3d4ae492f07c5a1c4c4a1516198986b23a4ddf81746b7a0b7",
        f"文件 {args.source}，SHA-256 {source_sha}",
    )
    check(
        "原画尺寸为 1664×2496",
        source is not None and source.size == EXPECTED_SOURCE_SIZE,
        f"实际 {source.size if source is not None else '缺失'}",
    )
    check(
        "清单存在、schema 与来源尺寸完整",
        manifest_exists
        and manifest.get("schema") == "songbook-mouth/v1"
        and list(manifest.get("source", {}).get("size_wh", [])) == list(EXPECTED_SOURCE_SIZE),
        f"schema={manifest.get('schema')}，文件 {args.manifest}",
    )

    specs = manifest.get("states", {})
    layers: dict[str, Image.Image | None] = {"open": None}
    layer_hashes_ok = True
    layer_hash_details = []
    for state in ("half", "closed"):
        info = specs.get(state, {})
        path = HERE / info.get("file", "")
        if not path.exists():
            check(f"{state} 替换层存在且为全幅 RGBA", False, f"缺失：{path}")
            layer_hashes_ok = False
            layers[state] = None
            continue
        with Image.open(path) as image:
            mode = image.mode
            layer = image.convert("RGBA")
            size = layer.size
        expected_hash = info.get("sha256", "")
        actual_hash = sha256_file(path)
        hash_ok = actual_hash == expected_hash
        layer_hashes_ok = layer_hashes_ok and hash_ok
        layer_hash_details.append(f"{state}: {'相符' if hash_ok else '不符'}")
        check(
            f"{state} 替换层为 1664×2496 RGBA",
            size == EXPECTED_LAYER_SIZE and mode == "RGBA",
            f"{size[0]}×{size[1]} {mode}；{path.name}",
        )
        alpha_bbox = list(layer.getchannel("A").getbbox() or ())
        allowed = EXPECTED_ALPHA_BBOX_ALLOWED
        bbox_ok = (
            len(alpha_bbox) == 4
            and alpha_bbox[0] >= allowed[0]
            and alpha_bbox[1] >= allowed[1]
            and alpha_bbox[2] <= allowed[2]
            and alpha_bbox[3] <= allowed[3]
            and alpha_bbox == list(info.get("alpha_bbox_xyxy", []))
        )
        check(
            f"{state} 层 alpha 只在嘴部附近且 bbox 与清单一致",
            bbox_ok,
            f"alpha bbox={alpha_bbox}，清单={info.get('alpha_bbox_xyxy')}，允许范围={allowed}",
        )
        layers[state] = layer
    check(
        "half 与 closed 文件哈希与清单一致",
        layer_hashes_ok and layers.get("half") is not None and layers.get("closed") is not None,
        "；".join(layer_hash_details) or "没有可核对的层",
    )

    # 原图张口作为 open；原图与两张替换层都不改动的区域之外不应有差异。
    cover = manifest.get("mouth", {}).get("cover_ellipse", {})
    cover_center = tuple(cover.get("center_xy", [0, 0]))
    cover_radius = tuple(cover.get("radius_xy", [0, 0]))
    open_image = source.copy() if source is not None else None
    composites: dict[str, Image.Image | None] = {"open": open_image, "half": None, "closed": None}
    if source is not None:
        for state in ("half", "closed"):
            if layers.get(state) is not None:
                composites[state] = composite(source, layers[state])
    edit_bbox = tuple(manifest.get("edit", {}).get("bbox_xyxy", [0, 0, 0, 0]))
    diff_ok = True
    diff_details = []
    for state in ("half", "closed"):
        if composites.get(state) is None:
            diff_ok = False
            diff_details.append(f"{state}: 无合成图")
            continue
        difference = ImageChops.difference(source, composites[state])
        diff_box = difference.getbbox()
        inside = (
            state in ("half", "closed")
            and diff_box is not None
            and diff_box[0] >= edit_bbox[0]
            and diff_box[1] >= edit_bbox[1]
            and diff_box[2] <= edit_bbox[2]
            and diff_box[3] <= edit_bbox[3]
        )
        diff_ok = diff_ok and inside
        diff_details.append(f"{state}: 差异 bbox={diff_box}，编辑 bbox={edit_bbox}")
    check(
        "合成后只有嘴部编辑椭圆内的像素发生变化",
        diff_ok,
        "；".join(diff_details) or "没有可比较的合成图",
    )

    # 眼睛、头发、书页与背景不在编辑椭圆内，逐块核对保持原样。
    protected_boxes = {
        "眼睛与头发": (560, 240, 920, 535),
        "书页": (450, 900, 1300, 1500),
        "双脚与地面": (0, 1650, 1664, 2496),
    }
    protected_ok = True
    protected_details = []
    if source is not None:
        for state in ("half", "closed"):
            comp = composites.get(state)
            if comp is None:
                protected_ok = False
                continue
            for label, box in protected_boxes.items():
                if ImageChops.difference(source.crop(box), comp.crop(box)).getbbox() is not None:
                    protected_ok = False
                    protected_details.append(f"{state}: {label} 有变化")
    check(
        "眼、头发、书页、双脚与地面保持原样",
        protected_ok,
        "；".join(protected_details) or "均已保持",
    )

    cover_alpha_ok = True
    cover_alpha_details = []
    if source is not None:
        for state in ("half", "closed"):
            layer = layers.get(state)
            if layer is None:
                cover_alpha_ok = False
                cover_alpha_details.append(f"{state}: 缺失")
                continue
            alpha = layer.getchannel("A")
            minimum = 255
            for y in range(cover_center[1] - cover_radius[1], cover_center[1] + cover_radius[1] + 1):
                for x in range(cover_center[0] - cover_radius[0], cover_center[0] + cover_radius[0] + 1):
                    if ellipse_contains(cover_center, cover_radius, x, y):
                        minimum = min(minimum, alpha.getpixel((x, y)))
            cover_alpha_ok = cover_alpha_ok and minimum >= EXPECTED_COVER_MIN_ALPHA
            cover_alpha_details.append(f"{state}: 覆盖椭圆内最小 alpha={minimum}")
    check(
        "half/closed 层覆盖原张口区域（覆盖椭圆内 alpha ≥ 250）",
        cover_alpha_ok,
        "；".join(cover_alpha_details) or "没有可核对的层",
    )

    counts_ok = False
    counts_detail = "没有可比较的合成图"
    if source is not None and composites.get("half") is not None and composites.get("closed") is not None:
        open_count, total = dark_red_count(open_image, cover_center, cover_radius)
        half_count, _ = dark_red_count(composites["half"], cover_center, cover_radius)
        closed_count, _ = dark_red_count(composites["closed"], cover_center, cover_radius)
        counts_ok = open_count > half_count > closed_count and closed_count <= 5
        counts_detail = (
            f"覆盖椭圆内暗红像素（{DARK_RED_RULE}）："
            f"open {open_count}，half {half_count}，closed {closed_count}（共 {total} 像素）"
        )
    check(
        "嘴型开合递减：open 张口 > half 半闭 > closed 闭合",
        counts_ok,
        counts_detail,
    )

    preview_info = manifest.get("preview", {})
    preview_path = HERE / preview_info.get("file", "")
    preview_ok = False
    preview_detail = "缺失"
    if preview_path.exists():
        with Image.open(preview_path) as preview:
            preview_size = preview.size
            preview_mode = preview.mode
        preview_hash = sha256_file(preview_path)
        preview_ok = (
            preview_size == EXPECTED_PREVIEW_SIZE
            and preview_mode == "RGB"
            and preview_hash == preview_info.get("sha256")
            and list(preview_size) == list(preview_info.get("size_wh", []))
        )
        preview_detail = (
            f"{preview_size[0]}×{preview_size[1]} {preview_mode}，"
            f"哈希 {'相符' if preview_hash == preview_info.get('sha256') else '不符'}"
        )
    check(
        "开/半/闭校样为 1524×656 RGB 且哈希与清单一致",
        preview_ok,
        preview_detail,
    )

    readme = HERE / "README.md"
    readme_text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    check(
        "README 写清嘴型层、使用方式、验证与限制",
        readme.exists()
        and all(
            keyword in readme_text
            for keyword in (
                "歌本",
                "mouth-half.png",
                "mouth-closed.png",
                "tmnbs1",
                "t2ti40",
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
        "schema": "songbook-mouth-verification/v1",
        "source": {
            "file": str(args.source),
            "sha256": source_sha,
            "size_wh": list(source.size) if source is not None else None,
        },
        "manifest": {
            "file": str(args.manifest),
            "sha256": manifest_sha,
        },
        "states": {
            "open": {"kind": "source", "file": manifest.get("states", {}).get("open", {}).get("file")},
            "half": {
                "file": manifest.get("states", {}).get("half", {}).get("file"),
                "sha256": manifest.get("states", {}).get("half", {}).get("sha256"),
                "alpha_bbox_xyxy": manifest.get("states", {}).get("half", {}).get("alpha_bbox_xyxy"),
            },
            "closed": {
                "file": manifest.get("states", {}).get("closed", {}).get("file"),
                "sha256": manifest.get("states", {}).get("closed", {}).get("sha256"),
                "alpha_bbox_xyxy": manifest.get("states", {}).get("closed", {}).get("alpha_bbox_xyxy"),
            },
        },
        "edit": manifest.get("edit"),
        "preview": manifest.get("preview"),
        "checks": checks,
        "summary": summary,
        "limitations": [
            "本包只补歌本候选的嘴部局部，不是 Live2D 绑定、客户端或完整分层。",
            "half/closed 是本地重建的局部层；眼睛、头发、书页与背景未改，但绑定后的遮挡与表情联动仍需在 t2ti40 与正式模型里验证。",
            "tjtg75 精修歌本只改书页区域；精修图合入后需要用同一编辑区复核面部对位。",
            "未并入 master，未登记 manifest 或时间线。",
        ],
    }
    report_path = HERE / "review" / "verification.json"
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
