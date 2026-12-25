#!/usr/bin/env python3
"""最小 ADB 验收驱动：安装/启动 Android 验收器、按文字点按钮、截图、抓日志。

只依赖 Python 3 标准库和 adb，不联网、不包含业务逻辑。
默认要求设备 ABI 是 x86_64（Android AVD）；可用 --expect-abi 覆盖。

示例：
  python adb_acceptance.py --apk app-x86_64.apk \
    --package com.example.live2dverifier --activity .MainActivity \
    --out ./artifacts --plan plan.json \
    --adb '%LOCALAPPDATA%\\Android\\Sdk\\platform-tools\\adb.exe'

plan.json 步骤（按顺序执行）：
  {"tap_text":"待机"}              按 UI 文字精确/包含点击
  {"tap_desc":"..."}              按 accessibility 描述点击
  {"tap_xy":[540,1200]}           按设备像素坐标点击
  {"wait_text":"...", "timeout":10}
  {"sleep":1.0}
  {"screenshot":"01-idle"}        保存 <out>/screenshots/<name>.png
  {"dump":"after-idle"}           保存 UI XML
  {"key":"back"}                  back/home/enter/recents
说明：WebView 内容未必进入 Android UI 树；找不到文字时脚本会保存 UI dump 并以非零退出，
可用 tap_xy 步骤或人工操作。脚本不判断画面是否正确，只收集可复核的证据。
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone
from pathlib import Path


class Failure(RuntimeError):
    pass


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apk", required=True)
    ap.add_argument("--package", required=True)
    ap.add_argument("--activity", default="")
    ap.add_argument("--plan", required=True)
    ap.add_argument("--out", default="./avd-artifacts")
    ap.add_argument("--adb", default=shutil.which("adb") or "adb")
    ap.add_argument("--serial", default="")
    ap.add_argument("--expect-abi", default="x86_64")
    ap.add_argument("--timeout", type=float, default=60.0)
    args = ap.parse_args()

    out = Path(args.out)
    shots = out / "screenshots"
    shots.mkdir(parents=True, exist_ok=True)
    adb_cmd = [args.adb] + (["-s", args.serial] if args.serial else [])
    log: list[dict] = []
    started = datetime.now(timezone.utc).isoformat()

    def run(argv: list[str], *, check: bool = True, binary: bool = False, timeout: float = 60):
        cmd = adb_cmd + argv
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
        if check and p.returncode != 0:
            raise Failure(f"{' '.join(cmd)} -> {p.returncode}: {p.stderr.decode('utf-8', 'replace')[:800]}")
        return p.stdout if binary else p.stdout.decode("utf-8", "replace")

    def record(kind: str, **extra):
        item = {"at": datetime.now(timezone.utc).isoformat(), "kind": kind, **extra}
        log.append(item)
        return item

    def ui_xml() -> str | None:
        """uiautomator dump; returns XML or None when the UI has no accessible tree."""
        try:
            run(["shell", "uiautomator", "dump", "/sdcard/avd-ui.xml"], timeout=20)
            return run(["exec-out", "cat", "/sdcard/avd-ui.xml"], timeout=20)
        except Exception as exc:  # noqa: BLE001
            record("ui_dump_error", error=str(exc))
            return None

    def find_node(xml: str, needle: str, attr: str) -> tuple[int, int, str] | None:
        try:
            root = ET.fromstring(xml)
        except ET.ParseError:
            return None
        exact = []
        partial = []
        for node in root.iter("node"):
            value = node.attrib.get(attr) or ""
            if not value:
                continue
            if value == needle:
                exact.append((node, value))
            elif needle in value:
                partial.append((node, value))
        for node, value in exact + partial:
            m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", node.attrib.get("bounds", ""))
            if not m:
                continue
            x1, y1, x2, y2 = map(int, m.groups())
            return (x1 + x2) // 2, (y1 + y2) // 2, value
        return None

    def wait_text(needle: str, timeout: float) -> str:
        deadline = time.monotonic() + timeout
        last = None
        while time.monotonic() < deadline:
            last = ui_xml()
            if last:
                found = find_node(last, needle, "text") or find_node(last, needle, "content-desc")
                if found:
                    return last
            time.sleep(0.7)
        if last:
            (out / "ui-last.xml").write_text(last, encoding="utf-8")
        raise Failure(f"等待文字超时: {needle!r}")

    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    try:
        state = run(["get-state"]).strip()
        if state != "device":
            raise Failure(f"adb 设备状态不是 device: {state!r}")
        abi = run(["shell", "getprop", "ro.product.cpu.abi"]).strip()
        record("device", abi=abi, release=run(["shell", "getprop", "ro.build.version.release"]).strip(),
               sdk=run(["shell", "getprop", "ro.build.version.sdk"]).strip(),
               model=run(["shell", "getprop", "ro.product.model"]).strip())
        if args.expect_abi and abi != args.expect_abi:
            raise Failure(f"设备 ABI={abi!r}，期望 {args.expect_abi!r}；这不是目标 x86_64 AVD")
        webview = ""
        try:
            pkg = run(["shell", "dumpsys", "package", "com.google.android.webview"])
            m = re.search(r"versionName=([^\s]+)", pkg)
            webview = m.group(1) if m else ""
            if not webview:
                pkg = run(["shell", "dumpsys", "package", "com.android.webview"])
                m = re.search(r"versionName=([^\s]+)", pkg)
                webview = m.group(1) if m else ""
        except Exception:  # noqa: BLE001
            pass
        record("webview", version=webview)

        apk = Path(args.apk)
        libs = sorted({n.split("/")[1] for n in zipfile.ZipFile(apk).namelist() if n.startswith("lib/")})
        record("apk", path=str(apk.resolve()), bytes=apk.stat().st_size, abis=libs)
        if libs and not any(a in libs for a in ("x86_64", "x86")):
            raise Failure(f"APK 只含 {libs} 原生库，没有 x86_64/x86；不能在 x86_64 AVD 运行")
        inst = run(["install", "-r", str(apk)], timeout=120).strip()
        record("install", output=inst)
        run(["shell", "am", "force-stop", args.package], check=False)
        run(["logcat", "-c"], check=False)
        if args.activity:
            launch = run(["shell", "am", "start", "-W", "-n", f"{args.package}/{args.activity}"], timeout=60).strip()
        else:
            launch = run(["shell", "monkey", "-p", args.package, "-c", "android.intent.category.LAUNCHER", "1"], timeout=60).strip()
        record("launch", output=launch)
        time.sleep(2.0)

        for i, step in enumerate(plan.get("steps", [])):
            label = f"step-{i + 1}"
            try:
                if "wait_text" in step:
                    wait_text(step["wait_text"], float(step.get("timeout", args.timeout)))
                    record("wait_text", key=label, text=step["wait_text"])
                elif "tap_text" in step:
                    xml = wait_text(step["tap_text"], float(step.get("timeout", 10)))
                    node = find_node(xml, step["tap_text"], "text") or find_node(xml, step["tap_text"], "content-desc")
                    if not node:
                        raise Failure(f"未找到可点击文字: {step['tap_text']!r}")
                    x, y, value = node
                    run(["shell", "input", "tap", str(x), str(y)])
                    record("tap", key=label, by="text", value=value, x=x, y=y)
                elif "tap_desc" in step:
                    xml = wait_text(step["tap_desc"], float(step.get("timeout", 10)))
                    node = find_node(xml, step["tap_desc"], "content-desc")
                    if not node:
                        raise Failure(f"未找到描述: {step['tap_desc']!r}")
                    x, y, value = node
                    run(["shell", "input", "tap", str(x), str(y)])
                    record("tap", key=label, by="desc", value=value, x=x, y=y)
                elif "tap_xy" in step:
                    x, y = map(int, step["tap_xy"])
                    run(["shell", "input", "tap", str(x), str(y)])
                    record("tap", key=label, by="xy", x=x, y=y)
                elif "sleep" in step:
                    time.sleep(float(step["sleep"]))
                    record("sleep", key=label, seconds=float(step["sleep"]))
                elif "screenshot" in step:
                    png = run(["exec-out", "screencap", "-p"], binary=True, timeout=30)
                    path = shots / f"{step['screenshot']}.png"
                    path.write_bytes(png)
                    record("screenshot", key=label, file=str(path), bytes=len(png))
                elif "dump" in step:
                    xml = ui_xml()
                    path = out / f"ui-{step['dump']}.xml"
                    if xml is not None:
                        path.write_text(xml, encoding="utf-8")
                    record("dump", key=label, file=str(path), found=xml is not None)
                elif "key" in step:
                    keymap = {"back": "4", "home": "3", "enter": "66", "recents": "187"}
                    key = step["key"]
                    run(["shell", "input", "keyevent", keymap.get(key, key)])
                    record("key", key=label, value=key)
                else:
                    raise Failure(f"未知步骤: {step}")
                if "after" in step:
                    time.sleep(float(step["after"]))
            except Exception as exc:  # noqa: BLE001
                record("failure", key=label, step=step, error=str(exc))
                try:
                    png = run(["exec-out", "screencap", "-p"], binary=True, timeout=30)
                    (shots / f"FAIL_{label}.png").write_bytes(png)
                    xml = ui_xml()
                    if xml:
                        (out / f"FAIL_{label}.xml").write_text(xml, encoding="utf-8")
                except Exception:  # noqa: BLE001
                    pass
                raise
        record("done")
        return 0
    except Exception as exc:  # noqa: BLE001
        record("failure", error=str(exc))
        return 1
    finally:
        try:
            logcat = run(["logcat", "-d", "-v", "threadtime"], check=False, timeout=30)
            (out / "logcat.txt").write_text(logcat, encoding="utf-8")
            try:
                (out / "resumed-activity.txt").write_text(
                    run(["shell", "dumpsys", "activity", "activities"], check=False, timeout=30), encoding="utf-8")
            except Exception:  # noqa: BLE001
                pass
        except Exception:  # noqa: BLE001
            pass
        (out / "run.json").write_text(json.dumps({
            "startedAt": started, "finishedAt": datetime.now(timezone.utc).isoformat(),
            "apk": str(Path(args.apk).resolve()), "package": args.package,
            "activity": args.activity, "expectAbi": args.expect_abi, "log": log,
        }, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
