#!/usr/bin/env python3
"""独立验证挥手遮挡补层、右袖拆分与极位合成。"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
IDLE_DIR = HERE.parent
LAYERS_DIR = IDLE_DIR / "layers-v1"
SOURCE_PATH = IDLE_DIR / "xiaojingtong-plush-whale-idle-01.png"
PETTING_UNDERLAY = IDLE_DIR / "petting-underlay-v1" / "hand-screen-right-underlay.png"
PETTING_MANIFEST = IDLE_DIR / "petting-underlay-v1" / "manifest.json"
ACTION_PLAN = IDLE_DIR / "actions-v4" / "action-plan.json"
DEFAULT_MANIFEST = HERE / "manifest.json"
SOURCE_SHA256 = "827b3f0936769278b99e503b782d2d51dca849721e10ec3c1f0751032b69088f"
LAYERS_MANIFEST_SHA256 = "51b9ced1f235e64bb060411ee466bd37320af5d2e493b53383cf9f3d92580ee9"
ACTION_PLAN_SHA256 = "da223bff24e15cafaf049654d4574b82887cc2ec46d3a4788e8961daef6960a7"
TASK = "t1f9na"
EXPECTED_LAYERS = {
    "sleeve-screen-right-upper.png": (992, 778, 1360, 1204),
    "sleeve-screen-right-forearm.png": (1046, 1111, 1367, 1424),
    "wave-sleeve-underlay.png": (992, 778, 1367, 1424),
    "wave-whale-underlay.png": (841, 1231, 1097, 1453),
}
CHECK_SIZES = {
    "review/old-new-compare.png": (1980, 890),
    "review/layer-cards.png": (990, 920),
    "review/extreme-whole-42.png": (660, 860),
    "review/extreme-bent.png": (660, 860),
}
CROP = (760, 700, 1420, 1560)
SHOULDER = (1110, 830)
ELBOW = (1215, 1154)
WRIST = (1020, 1300)
ARTIFACTS = (
    "manifest.json",
    "rebuild_wave_layers.py",
    "verify_wave_layers.py",
    "README.md",
    "sleeve-screen-right-upper.png",
    "sleeve-screen-right-forearm.png",
    "wave-sleeve-underlay.png",
    "wave-whale-underlay.png",
    "review/old-new-compare.png",
    "review/layer-cards.png",
    "review/extreme-whole-42.png",
    "review/extreme-bent.png",
    "review/verification.json",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()

    checks: list[dict] = []

    def check(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "status": "PASS" if ok else "FAIL", "detail": detail})

    manifest_exists = args.manifest.exists()
    manifest = load_json(args.manifest) if manifest_exists else {}
    check(
        "manifest 存在，schema 与任务号正确",
        manifest_exists
        and manifest.get("schema") == "plush-whale-wave-layers/v1"
        and manifest.get("task") == TASK,
        f"schema={manifest.get('schema')}，task={manifest.get('task')}",
    )

    source_info = manifest.get("source", {})
    source_sha = sha256_file(SOURCE_PATH) if SOURCE_PATH.exists() else "missing"
    layers_manifest_path = LAYERS_DIR / "manifest.json"
    layers_manifest_sha = sha256_file(layers_manifest_path) if layers_manifest_path.exists() else "missing"
    petting_manifest_sha = sha256_file(PETTING_MANIFEST) if PETTING_MANIFEST.exists() else "missing"
    petting_underlay_sha = sha256_file(PETTING_UNDERLAY) if PETTING_UNDERLAY.exists() else "missing"
    action_plan_sha = sha256_file(ACTION_PLAN) if ACTION_PLAN.exists() else "missing"
    check(
        "源图、layers-v1、petting-underlay、actions-v4 的哈希与 manifest 记录一致",
        source_sha == source_info.get("sha256") == SOURCE_SHA256
        and layers_manifest_sha == source_info.get("layers_manifest_sha256") == LAYERS_MANIFEST_SHA256
        and petting_manifest_sha == source_info.get("petting_underlay_manifest_sha256")
        and petting_underlay_sha == source_info.get("petting_underlay_sha256")
        and action_plan_sha == source_info.get("action_plan_sha256") == ACTION_PLAN_SHA256,
        f"art={source_sha[:12]} layers={layers_manifest_sha[:12]} petting={petting_underlay_sha[:12]} action={action_plan_sha[:12]}",
    )

    source = Image.open(SOURCE_PATH).convert("RGBA") if SOURCE_PATH.exists() else None
    layers_manifest = load_json(layers_manifest_path) if layers_manifest_path.exists() else {}
    source_layers = {
        record["id"]: Image.open(LAYERS_DIR / record["file"]).convert("RGBA")
        for record in layers_manifest.get("layers", [])
    }
    old_layer_failures = []
    for record in layers_manifest.get("layers", []):
        path = LAYERS_DIR / record["file"]
        if not path.exists() or sha256_file(path) != record["sha256"]:
            old_layer_failures.append(record["id"])
    check(
        "layers-v1 的 19 张旧层文件保持原样，未被覆盖",
        not old_layer_failures and len(source_layers) == 19,
        f"层数 {len(source_layers)}" + ("；异常 " + "、".join(old_layer_failures) if old_layer_failures else ""),
    )

    # new layers
    new_images: dict[str, Image.Image] = {}
    layer_failures = []
    layer_records = {record["file"]: record for record in manifest.get("layers", [])}
    for filename, expected_bbox in EXPECTED_LAYERS.items():
        path = HERE / filename
        record = layer_records.get(filename)
        if not path.exists() or record is None:
            layer_failures.append(f"{filename}: 缺失")
            continue
        image = Image.open(path).convert("RGBA")
        new_images[filename] = image
        bbox = image.getchannel("A").getbbox()
        if not (
            image.mode == "RGBA"
            and image.size == (1664, 2496)
            and sha256_file(path) == record.get("sha256")
            and list(bbox) == list(expected_bbox)
            and record.get("bbox_xyxy") == list(expected_bbox)
            and record.get("size_wh") == [1664, 2496]
            and record.get("origin_xy") == [0, 0]
        ):
            layer_failures.append(f"{filename}: 属性不符")
    check(
        "四张新层均为 1664×2496 RGBA，哈希、滚动原点与 bbox 正确",
        len(new_images) == 4 and not layer_failures,
        "；".join(layer_failures) or "；".join(f"{name}: {EXPECTED_LAYERS[name]}" for name in EXPECTED_LAYERS),
    )

    # source layer positions and split reconstruction
    original_sleeve = source_layers.get("sleeve-screen-right")
    upper = new_images.get("sleeve-screen-right-upper.png")
    forearm = new_images.get("sleeve-screen-right-forearm.png")
    split_ok = False
    split_detail = "缺失拆分袖或原袖"
    if original_sleeve is not None and upper is not None and forearm is not None:
        rebuilt = Image.alpha_composite(upper, forearm)
        rgb_diff = ImageChops.difference(rebuilt.convert("RGB"), original_sleeve.convert("RGB"))
        alpha_diff = ImageChops.difference(rebuilt.getchannel("A"), original_sleeve.getchannel("A"))
        split_ok = rgb_diff.getbbox() is None and alpha_diff.getbbox() is None
        split_detail = f"上臂+前臂复组 RGB/alpha 差异 bbox={rgb_diff.getbbox()}/{alpha_diff.getbbox()}"
    check("右袖上臂层与前臂层按静止顺序叠合后逐像素等于旧 sleeve 层", split_ok, split_detail)

    split = manifest.get("split", {})
    pivot = manifest.get("source", {}).get("source_pivots", {})
    anchors_ok = (
        split.get("shoulder_pivot_xy") == list(SHOULDER)
        and split.get("elbow_pivot_xy") == list(ELBOW)
        and split.get("wrist_pivot_xy") == list(WRIST)
        and pivot.get("shoulder_screen_right") == list(SHOULDER)
        and pivot.get("wrist_screen_right") == list(WRIST)
        and split.get("overlap_px") == 22
        and split.get("replaces_layer") == "sleeve-screen-right"
        and split.get("suggested_parents", {}).get("hand-screen-right", {}).get("parent") == "sleeve-screen-right-forearm"
        and split.get("suggested_parents", {}).get("sleeve-screen-right-forearm", {}).get("parent") == "sleeve-screen-right-upper"
    )
    elbow_covered = False
    if upper is not None and forearm is not None:
        ex, ey = ELBOW
        elbow_covered = (
            upper.getchannel("A").getpixel((ex, ey)) > 0
            and forearm.getchannel("A").getpixel((ex, ey)) > 0
            and original_sleeve is not None
            and original_sleeve.getchannel("A").getpixel((ex, ey)) > 0
        )
    check(
        "肩/肘/腕锚点、22 px 重叠与上臂→前臂→手的父级建议记录完整",
        anchors_ok and elbow_covered,
        f"anchors={split.get('shoulder_pivot_xy')}/{split.get('elbow_pivot_xy')}/{split.get('wrist_pivot_xy')}，elbow covered={elbow_covered}",
    )

    # coverage: new underlays over original holes
    sleeve_underlay = new_images.get("wave-sleeve-underlay.png")
    whale_underlay = new_images.get("wave-whale-underlay.png")
    petting_underlay = Image.open(PETTING_UNDERLAY).convert("RGBA") if PETTING_UNDERLAY.exists() else None
    coverage_ok = False
    coverage_detail = "补层缺失"
    if original_sleeve is not None and sleeve_underlay is not None and whale_underlay is not None:
        sleeve_alpha = original_sleeve.getchannel("A").tobytes()
        under_alpha = sleeve_underlay.getchannel("A").tobytes()
        hand_alpha = source_layers["hand-screen-right"].getchannel("A").tobytes()
        whale_alpha = source_layers["plush-whale"].getchannel("A").tobytes()
        w_alpha = whale_underlay.getchannel("A").tobytes()
        sleeve_missing = sum(1 for a, u in zip(sleeve_alpha, under_alpha) if a > 0 and u < 255)
        hand_uncovered = sum(1 for a, w in zip(hand_alpha, w_alpha) if a > 0 and w == 0)
        petting_missing = 0
        if petting_underlay is not None:
            pa = petting_underlay.getchannel("A").tobytes()
            petting_missing = sum(1 for a, w in zip(pa, w_alpha) if a > 0 and w == 0)
        coverage_ok = sleeve_missing == 0 and hand_uncovered == 0 and petting_missing == 0
        coverage_detail = f"sleeve footprint missing={sleeve_missing}, hand footprint uncovered={hand_uncovered}, petting mask uncovered={petting_missing}"
    check(
        "袖下补层完整覆盖旧袖轮廓；鲸背补层完整覆盖手部轮廓与原手部补层范围",
        coverage_ok,
        coverage_detail,
    )

    # compose rest and extremes using the manifest's source layers and suggested order.
    needed = ["jacket", "plush-whale", "hand-screen-right", "sleeve-screen-left"]
    order = manifest.get("insertion", {}).get("layer_order_suggested", [])
    missing_parts = [name for name in needed if name not in source_layers]
    if missing_parts or not order:
        check("源层与建议插入顺序完整", False, f"missing={missing_parts}")
    else:
        def compose(transforms: dict, show_whale: bool):
            canvas = Image.new("RGBA", source.size, (0, 0, 0, 0))
            for name in order:
                if name == "wave-whale-underlay.png" and not show_whale:
                    continue
                if name == "sleeve-screen-right-upper.png":
                    image = upper
                    matrix = transforms.get("sleeve-screen-right-upper")
                elif name == "sleeve-screen-right-forearm.png":
                    image = forearm
                    matrix = transforms.get("sleeve-screen-right-forearm")
                elif name == "wave-sleeve-underlay.png":
                    image = sleeve_underlay
                    matrix = None
                elif name == "wave-whale-underlay.png":
                    image = whale_underlay
                    matrix = None
                else:
                    image = source_layers.get(name)
                    matrix = transforms.get(name)
                if image is None:
                    return None
                if matrix is not None:
                    image = apply_affine(image, matrix)
                canvas = Image.alpha_composite(canvas, image)
            return canvas

        rest = compose({}, False)
        rest_ok = (
            rest is not None
            and ImageChops.difference(rest.convert("RGB"), source.convert("RGB")).getbbox() is None
            and ImageChops.difference(rest.getchannel("A"), source.getchannel("A")).getbbox() is None
        )
        check(
            "新层按建议顺序叠合，静止画面逐像素还原待机原图（鲸背补层隐藏）",
            rest_ok,
            "静止 RGB/alpha 差异均为无" if rest_ok else "静止合成不同于原图",
        )

        upper_whole = mat_about(SHOULDER, -42)
        whole = {
            "sleeve-screen-right-upper": upper_whole,
            "sleeve-screen-right-forearm": upper_whole,
            "hand-screen-right": mat_mul(upper_whole, mat_about(WRIST, 10)),
        }
        bent_upper = mat_about(SHOULDER, -10)
        bent_fore = mat_mul(bent_upper, mat_about(ELBOW, -50))
        bent = {
            "sleeve-screen-right-upper": bent_upper,
            "sleeve-screen-right-forearm": bent_fore,
            "hand-screen-right": mat_mul(bent_fore, mat_about(WRIST, 10)),
        }
        whole_img = compose(whole, True)
        bent_img = compose(bent, True)
        extremes_ok = (
            whole_img is not None
            and bent_img is not None
            and whole_img.getchannel("A").getextrema() == (255, 255)
            and bent_img.getchannel("A").getextrema() == (255, 255)
        )
        check(
            "整袖 -42° + 手 +10° 与弯肘 -10°/-50° + 手 +10° 极位均无透明洞",
            extremes_ok,
            f"whole alpha={whole_img.getchannel('A').getextrema() if whole_img else None}，bent alpha={bent_img.getchannel('A').getextrema() if bent_img else None}",
        )
        check(
            "wave-whale-underlay 在静止时隐藏，极位时才显示；wave-sleeve-underlay 静止时被新袖遮住",
            "隐藏" in manifest.get("insertion", {}).get("whale_underlay_show", "")
            and "覆盖" in manifest.get("insertion", {}).get("sleeve_underlay_show", ""),
            manifest.get("insertion", {}).get("whale_underlay_show", "") + "；" + manifest.get("insertion", {}).get("sleeve_underlay_show", ""),
        )

    # check images
    check_metrics = []
    check_ok = True
    manifest_checks = manifest.get("checks", {})
    for filename, expected_size in CHECK_SIZES.items():
        path = HERE / filename
        if not path.exists():
            check_ok = False
            check_metrics.append(f"{filename}: 缺失")
            continue
        with Image.open(path) as image:
            size = image.size
        expected_hash = manifest_checks.get(filename, {}).get("sha256")
        actual_hash = sha256_file(path)
        check_metrics.append(f"{filename}: {size[0]}×{size[1]}")
        if size != expected_size or expected_hash != actual_hash:
            check_ok = False
    check(
        "四张核对图尺寸与 manifest 中的哈希一致",
        check_ok,
        "；".join(check_metrics),
    )

    readme = HERE / "README.md"
    readme_text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    check(
        "README 写清挥手补层、右袖上臂/前臂拆分、鲸背补层、极位验证与未接入 Live2D",
        readme.exists()
        and all(
            keyword in readme_text
            for keyword in (
                "挥手",
                "外套",
                "右袖",
                "上臂",
                "前臂",
                "鲸背",
                "整袖",
                "弯肘",
                "隐藏",
                "t1f9na",
                "未接入 Live2D",
            )
        ),
        "存在" if readme.exists() else "缺失",
    )

    summary = {"pass": sum(1 for item in checks if item["status"] == "PASS"), "fail": sum(1 for item in checks if item["status"] == "FAIL")}
    report = {
        "schema": "plush-whale-wave-layers-verification/v1",
        "task": TASK,
        "source": source_info,
        "layers": manifest.get("layers", []),
        "split": manifest.get("split", {}),
        "insertion": manifest.get("insertion", {}),
        "coverage": manifest.get("coverage", {}),
        "test_poses": manifest.get("test_poses", {}),
        "checks": checks,
        "summary": summary,
        "limitations": manifest.get("limitations", []),
    }
    report_path = HERE / "review" / "verification.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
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
