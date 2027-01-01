import base64
from contextlib import contextmanager
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from zlib import crc32

ROOT = Path(__file__).resolve().parents[3]
EXE = Path(sys.argv[1]).resolve()
LEGACY_EXE = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aWZQAAAAASUVORK5CYII=")


def run(args, cwd, success=True, display=False, executable=EXE):
    done = subprocess.run([str(executable), *map(str, args)], cwd=cwd, capture_output=True, timeout=30)
    output = done.stdout.decode("utf-8", errors="strict")
    errors = done.stderr.decode("utf-8", errors="strict")
    assert (done.returncode == 0) == success, (args, done.returncode, output, errors)
    if display:
        print(output or errors, end="")
    return output + errors


def verify_age_stages(baseline, cwd, repo, portrait, props):
    expected = {
        "toddler": (90, "约 90", "约 90"),
        "preschool": (110, "约 110", "约 110"),
        "primary-lower": (125, "125～130", "约 120"),
        "primary-upper": (145, "145～150", "约 140"),
        "junior-high": (160, "160～165", "约 155"),
        "senior-high": (170, "170～175", "约 165"),
        "university": (175, "约 175", "约 175"),
        "adult": (175, "约 175", "约 175"),
    }
    for stage, (barefoot, ordinary, children) in expected.items():
        for scene, height in (("ordinary", ordinary), ("children", children)):
            defaults = [*baseline, "--print-prompt", *portrait, "--age-stage", stage, "--scene", scene]
            formal = stage in {"preschool", "primary-upper"}
            options = [] if formal else ["--creation", "character-design", "--reference", "design=pose.png"]
            text = run([*defaults, *options, "--activity", "study"], cwd)
            assert f"（{stage}）" in text and f"标准赤足身高 {barefoot} 厘米" in text
            gap = "" if height.startswith("约") else " "
            assert f"本画视觉身高倾向{gap}{height} 厘米" in text
            if stage != "primary-upper":
                assert "HEAD-ARK55-01" not in text and "四至五年级" not in text and "D17" not in text
                assert ("初始角色设计参考" in text) == (not formal)
            if stage == "preschool":
                assert "学龄前时期的唯一正式角色身份" in text
    base = [*baseline, "--print-prompt", *portrait, "--scene", "children"]
    assert "尚无正式身份参考" in run([*base, "--age-stage", "adult"], cwd, success=False)
    assert "未登记角色阶段" in run([*base, "--age-stage", "unknown"], cwd, success=False)
    assert "用于配置了阶段的角色任务" in run(
        [*baseline, "--print-prompt", *props, "--name", "age-assets-error", "--age-stage", "adult"], cwd, success=False)
    options = ["--age-stage", "adult", "--creation", "character-design", "--reference", "design=pose.png"]
    overridden = run([*base, *options, "--visual-height", 177], cwd)
    assert "标准赤足身高 175 厘米" in overridden and "视觉身高倾向约 177 厘米" in overridden
    for stage_name, context, expected in [
        ("senior-high", "campus", "35 名学生"),
        ("university", "dorm", "四人间上床下桌宿舍"),
    ]:
        draft = [*base, "--age-stage", stage_name, "--creation", "character-design", "--reference", "design=pose.png"]
        assert expected not in run(draft, cwd)
        assert expected in run([*draft, "--stage-context", context], cwd)
    junior = [*base, "--age-stage", "junior-high", "--creation", "character-design", "--reference", "design=pose.png"]
    assert "学习用具按初中课程" not in run(junior, cwd)
    assert "学习用具按初中课程" in run([*junior, "--activity", "study"], cwd)
    (cwd / "gymnastics-pose.png").write_bytes(PNG + b"gymnastics-pose")
    for stage_name, routine in [("preschool", "世界真美好"), ("primary-upper", "七彩阳光"),
                                ("junior-high", "放飞理想")]:
        gym_options = (["--creation", "character-design", "--reference", "design=pose.png"]
                       if stage_name == "junior-high" else [])
        preview = run([*base, "--age-stage", stage_name, *gym_options, "--activity", "gymnastics",
                       "--reference", "pose=gymnastics-pose.png"], cwd)
        assert routine in preview
        assert all(other not in preview for other in ("世界真美好", "七彩阳光", "放飞理想") if other != routine)
    template = repo / "tools/image-cli/prompts/age-stages/adult.txt"
    original = template.read_text(encoding="utf-8")
    template.write_text(original + "\n外部模板即时更新校验。", encoding="utf-8")
    assert "外部模板即时更新校验" in run([*base, *options], cwd)
    template.write_text(original, encoding="utf-8")
    config = repo / "tools/image-cli/project.json"
    initial = config.read_text(encoding="utf-8")
    data = json.loads(initial)
    fixture = PNG + b"adult-identity"
    (repo / "adult-test.png").write_bytes(fixture)
    formal = repo / "小乐的过去和未来/上幼儿园的日子/积木角的小桥.png"
    duplicate = cwd / "moved-edit-target.png"
    shutil.copyfile(formal, duplicate)
    for source in (formal, duplicate):
        assert not source.with_suffix(".json").exists()
        edit = [*baseline, "--print-prompt", "refine", "--scope", "character", "--scene", "ordinary",
                "--prompt", "task.txt", "--name", "known-stage-edit", "--provider", "first",
                "--model", "detail", "--reference", f"edit={source}"]
        assert "精修任务的角色阶段须与编辑底稿一致" in run(edit, cwd, success=False)
        assert "主体角色阶段：学龄前时期" in run([*edit, "--age-stage", "preschool"], cwd)
    formal_main = repo / "小乐的玩具箱/看它能转多久.png"
    assert not formal_main.with_suffix(".json").exists()
    primary_edit = [*baseline, "--print-prompt", "refine", "--scope", "character", "--scene", "ordinary",
                    "--prompt", "task.txt", "--name", "primary-stage-edit", "--provider", "first",
                    "--model", "detail", "--reference", f"edit={formal_main}"]
    assert "HEAD-ARK55-01" in run(primary_edit, cwd)
    assert "精修任务的角色阶段须与编辑底稿一致" in run(
        [*primary_edit, "--age-stage", "preschool"], cwd, success=False)
    data["age_stages"]["adult"]["identity"] = {
        "path": "adult-test.png", "sha256": sha256(fixture).hexdigest(), "asset_id": "TEST-ADULT", "accepted": False}
    config.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    assert "身份参考尚未验收" in run([*base, "--age-stage", "adult"], cwd, success=False)
    data["age_stages"]["adult"]["identity"]["accepted"] = True
    config.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    assert "身份参考未登记" in run([*base, "--age-stage", "adult"], cwd, success=False)
    manifest = repo / "美术资产清单.json"
    original_manifest = manifest.read_text(encoding="utf-8")
    registry = json.loads(original_manifest)
    registry["assets"].append({"path": "adult-test.png", "id": "TEST-ADULT", "sha256": sha256(fixture).hexdigest()})
    manifest.write_text(json.dumps(registry), encoding="utf-8")
    together = run([*base, "--co-age-stage", "adult"], cwd)
    assert "主体角色阶段：小学高年级" in together and "同框人物角色阶段：成年时期" in together
    assert "图 1：小学高年级" in together and "图 2：成年时期" in together
    binding = json.dumps({"age_stage": "adult", "placement": "画面右侧", "action": "翻阅相册", "visual_height": 176}, ensure_ascii=False)
    ensemble = run([*base, "--co-character", binding], cwd)
    assert "画面位置：画面右侧；动作：翻阅相册" in ensemble
    assert "视觉身高倾向约 176 厘米" in ensemble and "视觉身高倾向约 140 厘米" in ensemble
    tasks = cwd / "varied-stages.json"
    tasks.write_text(json.dumps([
        {"action": "generate", "scope": "character", "prompt": "task.txt", "name": "adult-batch",
         "age_stage": "adult", "scene": "children", "visual_height": 177},
        {"action": "generate", "scope": "character", "prompt": "task.txt", "name": "primary-batch",
         "scene": "ordinary"},
    ]), encoding="utf-8")
    both = run([*baseline, "--provider", "ark", "--print-prompt", "batch", tasks], cwd)
    advanced, established = both.split("=== 2 · primary-batch ===")
    assert "（adult）" in advanced and "约 177 厘米" in advanced and "HEAD-ARK55-01" not in advanced
    assert "HEAD-ARK55-01" in established and "145～150 厘米" in established and "177 厘米" not in established
    config.write_text(initial, encoding="utf-8")
    manifest.write_text(original_manifest, encoding="utf-8")


def verify_pioneer_scarf(baseline, cwd, repo, portrait, props):
    base = [*baseline, "--print-prompt", *portrait, "--scene", "ordinary"]
    marker = "本人物在此活动佩戴"
    small = marker + "小号红领巾"
    large = marker + "大号红领巾"

    def preview(stage, grade=None, status=None, activity=None, *extra):
        options = ["--age-stage", stage]
        if stage not in {"preschool", "primary-upper"}:
            options += ["--creation", "character-design", "--reference", "design=pose.png"]
        for key, value in [("school-grade", grade), ("pioneer-status", status), ("activity", activity)]:
            if value is not None:
                options += [f"--{key}", value]
        return run([*base, *options, *extra], cwd)

    for stage, grade, status, activity, expected in [
        ("preschool", None, None, None, None),
        ("primary-lower", 2, "not-joined", "pioneer-activity", None),
        ("primary-lower", 2, "member", "pioneer-activity", small),
        ("primary-upper", 5, "member", "pioneer-activity", large),
        ("primary-upper", None, "member", "pioneer-activity", None),
        ("primary-upper", 5, None, "pioneer-activity", None),
        ("primary-upper", 5, "member", "study", None),
        ("junior-high", 7, "member", "pioneer-activity", large),
        ("junior-high", 8, "member", "pioneer-activity", large),
        ("junior-high", 7, "member", "pioneer-leaving-ceremony", None),
        ("junior-high", 8, "member", "pioneer-leaving-ceremony", large),
        ("junior-high", 8, "left", "pioneer-leaving-ceremony", None),
        ("junior-high", 8, "left", None, None),
        ("junior-high", 9, "member", "pioneer-activity", None),
        ("senior-high", 10, "left", "pioneer-activity", None),
    ]:
        text = preview(stage, grade, status, activity)
        if expected is None:
            assert marker not in text, (stage, grade, status, activity)
        else:
            assert text.count(marker) == 1 and expected in text, (stage, grade, status, activity)

    legacy = run([*base, "--accessory", "red-scarf"], cwd)
    assert "显式红领巾与当前" in run(
        [*base, "--age-stage", "preschool", "--accessory", "red-scarf"], cwd, success=False)
    assert "红领巾按现行校园款式参考" in legacy and marker not in legacy
    campus_study = preview("primary-upper", 5, "not-joined", "study", "--stage-context", "campus")
    assert "升旗台" in campus_study and "广播站" in campus_study
    assert all(cue not in campus_study for cue in (marker, "戴红领巾", "规范红领巾"))
    assert "不适用 7 年级" in run([*base, "--school-grade", "7"], cwd, success=False)
    assert "显式红领巾与当前" in run(
        [*base, "--school-grade", "5", "--pioneer-status", "not-joined", "--accessory", "red-scarf"],
        cwd, success=False)
    assert "用于配置了阶段的角色任务" in run(
        [*baseline, "--print-prompt", *props, "--name", "scarf-assets-error", "--school-grade", "5"],
        cwd, success=False)

    manifest = cwd / "pioneer-batch.json"
    manifest.write_text(json.dumps({
        "defaults": {"action": "generate", "scope": "character", "prompt": "task.txt", "scene": "ordinary",
                     "school_grade": 5, "activities": ["pioneer-activity"]},
        "tasks": [{"name": "pioneer-member", "pioneer_status": "member"},
                  {"name": "pioneer-left", "pioneer_status": "left"}],
    }), encoding="utf-8")
    result = run([*baseline, "--provider", "ark", "--print-prompt", "batch", manifest], cwd)
    member, left = result.split("=== 2 · pioneer-left ===")
    assert large in member and marker not in left

    config = repo / "tools/image-cli/project.json"
    registry = repo / "美术资产清单.json"
    original_config = config.read_text(encoding="utf-8")
    original_registry = registry.read_text(encoding="utf-8")
    data = json.loads(original_config)
    assets = json.loads(original_registry)
    identity = PNG + b"junior-scarf-test"
    (repo / "junior-scarf-test.png").write_bytes(identity)
    sample = {"path": "junior-scarf-test.png", "sha256": sha256(identity).hexdigest()}
    data["age_stages"]["junior-high"]["identity"] = {**sample, "asset_id": "JUNIOR-TEST", "accepted": True}
    assets["assets"].append({**sample, "id": "JUNIOR-TEST"})
    config.write_text(json.dumps(data), encoding="utf-8")
    registry.write_text(json.dumps(assets), encoding="utf-8")
    actor = json.dumps({
        "age_stage": "junior-high", "placement": "画面右侧", "action": "参加集中离队仪式",
        "school_grade": 8, "pioneer_status": "member", "activities": ["pioneer-leaving-ceremony"],
    }, ensure_ascii=False)
    both = run([*base, "--school-grade", "5", "--pioneer-status", "left", "--co-character", actor], cwd)
    principal, secondary = both.split("同框人物角色阶段：初中时期")
    assert marker not in principal and secondary.count(large) == 1
    config.write_text(original_config, encoding="utf-8")
    registry.write_text(original_registry, encoding="utf-8")


def verify_watch(baseline, cwd, repo, assets):
    manifest = repo / "美术资产清单.json"
    task = cwd / "watch-task.txt"
    character = ["--scope", "character", "--prompt", task, "--name", "watch-preview"]
    wearable = "小乐默认长期佩戴同一款儿童手表"
    reference = "小乐固定款儿童手表正式佩戴参考 D17"
    no_watch = "本轮情境摘下儿童手表"

    def preview(body, *options, scene="ordinary", action="generate", provider="ark", success=True):
        task.write_text(f"改动：{body}\n保留：角色身份和画面原有布置。\n", encoding="utf-8")
        return run([*baseline, "--print-prompt", action, *character, "--scene", scene,
                    "--provider", provider, *options], cwd, success=success)

    pending = preview("小乐在窗前看天。")
    assert "待正式参考验收" in pending and reference not in pending
    assert "须先完成 D16、D17" in preview("小乐抬腕。", "--accessory", "watch-worn", success=False)

    rows = [
        ("D16-WATCH-01", "正式手表道具（已制作验收）"),
        ("D17-WATCH-01", "正式手表佩戴参考（已制作验收）"),
    ]
    originals = {row["id"]: row for row in assets if row["id"] in dict(rows)}
    clean_assets = [row for row in assets if row["id"] not in dict(rows)]
    accepted = []
    for asset_id, status in rows:
        if asset_id in originals:
            asset = originals[asset_id]
            assert asset["status"] == status
            data = (ROOT / asset["path"]).read_bytes()
        else:
            data = PNG + asset_id.encode()
            asset = {"id": asset_id, "status": status, "path": f"{asset_id}.png",
                     "sha256": sha256(data).hexdigest(), "note": "石墨蓝灰方壳，湖蓝表带，佩戴在左腕。"}
        assert sha256(data).hexdigest() == asset["sha256"]
        target = repo / asset["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        accepted.append(asset)
    manifest.write_text(json.dumps({"assets": [*clean_assets, *accepted[:1]]}), encoding="utf-8")
    assert "待正式参考验收" in preview("小乐在窗前看天。")
    manifest.write_text(json.dumps({"assets": [*clean_assets, *accepted]}), encoding="utf-8")

    watch = accepted[-1]
    for body, scene, options in [
        ("小乐吃早饭。", "ordinary", []),
        ("小乐穿春秋校服进校园。", "ordinary", ["--wardrobe-id", "WARDROBE-SCHOOL-SPRING-AUTUMN-01"]),
        ("小乐穿童趣常服玩玩具。", "children", ["--activity", "toy-play"]),
        ("小乐玩摇摇车。", "children", ["--reference", "prop=pose.png"]),
        ("小乐在儿童乐园排队。", "children", []),
    ]:
        text = preview(body, *options, scene=scene)
        assert wearable in text and reference in text and body in text
        assert ("本画视觉身高倾向约 140 厘米。" in text) == (scene == "children")
        assert ("本画视觉身高倾向 145～150 厘米。" in text) == (scene == "ordinary")
    for context, body in [("sleep", "在床上睡觉。"), ("bathing", "洗澡场景。"),
                          ("unsuitable-sport", "戴护腕练习需要摘表的运动。")]:
        text = preview(body, "--watch-context", context)
        assert no_watch in text and reference not in text and wearable not in text
    assert "不能与佩戴" in preview("小乐睡觉。", "--watch-context", "sleep",
                                    "--accessory", "watch-worn", success=False)
    assert "须指定 --scene children" in preview("小乐打电话。", "--activity", "watch-call", success=False)
    assert reference in preview("小乐用手表通话。", "--activity", "watch-call", scene="children")

    repair = ["--reference", "edit=pose.png", "--model", "detail"]
    text = preview("仅修正鞋尖。", *repair, action="refine", provider="first")
    assert "保持原画中小乐的手表佩戴状态" in text and reference not in text and no_watch not in text
    text = preview("调整左腕的固定款手表。", *repair, "--accessory", "watch-worn",
                   action="refine", provider="first")
    assert reference in text and "图 1：局部编辑目标" in text
    text = preview("整图调整并沿用随身配饰。", *repair, "--edit-mode", "global-adjustment",
                   action="edit", provider="first")
    assert reference in text and wearable in text
    text = preview("局部露出固定款手表。", *repair[:2], "--model", "limited", "--accessory", "watch-worn",
                   action="refine", provider="first")
    assert wearable in text and watch["note"] in text and reference not in text
    (cwd / "structure.png").write_bytes(PNG + b"structure")
    text = preview("小乐穿校服玩摇摇车。", "--wardrobe-id", "WARDROBE-SCHOOL-SPRING-AUTUMN-01",
                   "--reference", "prop=structure.png", "--reference", "pose=pose.png", scene="children")
    assert "图 4：服装款式与配色参考" in text and "图 5：" not in text
    assert wearable in text and watch["note"] in text and reference not in text

    for index, body in enumerate(["空座摇摇车。", "校服独立平铺。", "独立玩具。", "独立书桌。", "单独一位配角。"]):
        task.write_text(body, encoding="utf-8")
        text = run([*baseline, "--print-prompt", "generate", "--scope", "assets", "--prompt", task,
                    "--name", f"watch-isolation-{index}"], cwd)
        assert body in text and all(word not in text for word in (wearable, reference, no_watch, "待正式参考验收"))

    batch = cwd / "watch-batch.json"
    batch.write_text(json.dumps([{"action": "generate", "scope": "character", "scene": "ordinary",
                                  "prompt": "watch-task.txt", "name": "watch-batch", "provider": "ark",
                                  "watch_context": "sleep"}]), encoding="utf-8")
    task.write_text("改动：小乐在床上熟睡。\n保留：枕头与床头柜。", encoding="utf-8")
    assert no_watch in run([*baseline, "--print-prompt", "batch", batch], cwd)
    (repo / watch["path"]).write_bytes(PNG + b"changed")
    assert "与资产清单校验值不符" in preview("小乐吃早饭。", success=False)
    assert "与资产清单校验值不符" in preview("调整手表。", *repair[:2], "--model", "limited",
                                          "--accessory", "watch-worn", action="refine", provider="first", success=False)
    manifest.write_text(json.dumps({"assets": clean_assets}), encoding="utf-8")
    print("儿童手表实际提示词、参考图校验、场景例外和模型限额检查通过。")


@contextmanager
def server():
    requests = []
    ready = threading.Event()
    release = threading.Event()
    batch_lock = threading.Lock()
    first_round = threading.Barrier(5)
    batch_trace = []
    rejected_once = threading.Event()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            return

        def reply(self, payload, status=200, retry_after=None):
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            if retry_after is not None:
                self.send_header("Retry-After", str(retry_after))
            self.end_headers()
            self.wfile.write(payload)

        def do_POST(self):
            raw = self.rfile.read(int(self.headers["Content-Length"]))
            requests.append((self.path, self.headers["Content-Type"], raw))
            assert self.headers["Authorization"] == "Bearer local-test-credential"
            async_job = next((name for name in ("async-retry", "async-same", "async-other",
                                                "async-extra", "async-last", "async-next")
                              if name.encode() in raw), None)
            if async_job is not None:
                with batch_lock:
                    first = ("start", async_job) not in batch_trace
                    batch_trace.append(("start", async_job))
                time.sleep(0.08)
                if async_job == "async-retry" and first:
                    payload, status, delay = b"{}", 429, 1
                else:
                    payload = json.dumps({"data": [{"b64_json": base64.b64encode(PNG).decode()}]}).encode()
                    status, delay = 200, None
                with batch_lock:
                    batch_trace.append(("end", async_job))
                self.reply(payload, status, retry_after=delay)
                return
            batch_item = next((i for i in range(20) if f"分轮验证-{i:02}".encode() in raw), None)
            if batch_item is not None:
                with batch_lock:
                    batch_trace.append(("start", batch_item))
                if batch_item < 5:
                    first_round.wait(10)
                if batch_item == 0 or batch_item >= 10:
                    time.sleep(0.15)
                with batch_lock:
                    batch_trace.append(("end", batch_item))
                self.reply(json.dumps({"data": [{"b64_json": base64.b64encode(PNG).decode()}]}).encode())
                return
            if "首次限流".encode() in raw and not rejected_once.is_set():
                rejected_once.set()
                self.reply(b"{}", 429)
                return
            if b"always-throttled" in raw:
                self.reply(b"{}", 429, retry_after=0)
                return
            if b"quota-exhausted" in raw:
                self.reply(b'{"error":{"code":"insufficient_quota"}}', 429)
                return
            if b"slow-submission" in raw:
                time.sleep(2)
                return
            if "计量失败".encode() in raw:
                self.reply(b"{}", 503)
                return
            if "并行占用".encode() in raw and b"download-v3" not in raw:
                ready.set()
                assert release.wait(10)
            if b'"model":"download-v3"' in raw:
                origin = f"http://127.0.0.1:{self.server.server_port}"
                path = "/retry-image.png" if b"unstable-download" in raw else "/image.png"
                self.reply(json.dumps({"data": [{"url": origin + path}]}).encode())
            else:
                self.reply(json.dumps({"data": [{"b64_json": base64.b64encode(PNG).decode()}]}).encode())

        def do_GET(self):
            assert self.path in ("/image.png", "/retry-image.png") and "Authorization" not in self.headers
            requests.append((self.path, "", b""))
            if self.path == "/retry-image.png" and sum(path == self.path for path, _, _ in requests) <= 2:
                self.reply(b"{}", 503, retry_after=0)
                return
            self.reply(PNG)

    http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=http.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{http.server_port}", requests, ready, release, batch_trace
    finally:
        release.set()
        http.shutdown()
        http.server_close()
        thread.join()


def verify_batch(cwd, baseline, config, sent, trace, repo):
    limits = json.loads(config.read_text(encoding="utf-8"))
    limits["batch_limits"] = {"first": {"total": 7, "reserved_for_other_devices": 2}}
    config.write_text(json.dumps(limits), encoding="utf-8")
    jobs = []
    for index in range(20):
        prompt = f"round-{index:02}.txt"
        (cwd / prompt).write_text(f"分轮验证-{index:02}", encoding="utf-8")
        jobs.append({"action": "generate", "scope": "assets", "provider": "first",
                     "name": f"round-{index:02}", "prompt": prompt, "output": "逐项输出"})
    manifest = cwd / "parallel.json"
    manifest.write_text(json.dumps(jobs[:10]), encoding="utf-8")
    count = len(sent)
    run([*baseline, "--execute", "batch", manifest], cwd)
    assert len(sent) == count + 10
    assert set(trace[:5]) == {("start", index) for index in range(5)}, trace
    assert max(trace.index(("end", i)) for i in range(5)) < min(trace.index(("start", i)) for i in range(5, 10)), trace
    assert (cwd / "逐项输出/round-09.png").read_bytes() == PNG
    report = json.loads((cwd / "parallel.json.results.json").read_text(encoding="utf-8"))
    assert [row["round"] for row in report] == [1] * 5 + [2] * 5
    assert all(row["status"] == "succeeded" for row in report)
    run([*baseline, "--execute", "batch", manifest], cwd)
    assert len(sent) == count + 10, "成功画稿不得再次请求"

    for option in ("--round-size", "--max-concurrency"):
        assert "最大为 5" in run([*baseline, "--execute", "batch", manifest, option, 6], cwd, success=False)
    assert len(sent) == count + 10

    limits["batch_limits"]["first"]["reserved_for_other_devices"] = 5
    limits["providers"]["alias"] = limits["providers"]["first"]
    limits["batch_limits"]["alias"] = {"total": 7, "reserved_for_other_devices": 0}
    for index in (11, 13, 15, 17, 19):
        jobs[index]["provider"] = "alias"
    config.write_text(json.dumps(limits), encoding="utf-8")
    for size in (3, 5, 8, 13, 20):
        manifest.write_text(json.dumps(jobs[:size]), encoding="utf-8")
        run([*baseline, "--execute", "batch", manifest], cwd)
        report = json.loads((cwd / "parallel.json.results.json").read_text(encoding="utf-8"))
        assert [row["round"] for row in report] == [i // 5 + 1 for i in range(size)]
        assert all(row["status"] == "succeeded" for row in report)
    assert len(sent) == count + 20
    active = set()
    peak = 0
    for phase, item in trace[20:]:
        if phase == "start":
            active.add(item)
            peak = max(peak, len(active))
        else:
            active.remove(item)
    assert peak == 2 and not active, trace
    assert max(trace.index(("end", i)) for i in range(10, 15)) < min(trace.index(("start", i)) for i in range(15, 20)), trace

    failed = dict(jobs[0], name="retry-failed", prompt="absent-batch.txt")
    (cwd / "retry-good.txt").write_text("独立且有效的批次提示词", encoding="utf-8")
    good = dict(jobs[1], name="retry-good", prompt="retry-good.txt")
    retry = cwd / "retry.json"
    retry.write_text(json.dumps([failed, good]), encoding="utf-8")
    run([*baseline, "--execute", "batch", retry, "--round-size", 1, "--max-concurrency", 1], cwd, success=False)
    assert (cwd / "逐项输出/retry-good.png").is_file()
    (cwd / "absent-batch.txt").write_text("已补齐的批次提示词", encoding="utf-8")
    retry_report = cwd / "retry.json.results.json"
    resume = [*baseline, "--execute", "batch", retry, "--retry-failed"]
    if os.name == "nt":
        rows = json.loads(retry_report.read_bytes())
        rows[1]["retries"] = [{"step": "request", "reason": "茅", "wait_ms": 0}]
        legacy = json.dumps(rows).replace(r"\u8305", "茅").encode("gbk")
        assert b"\xc3\xa9" in legacy and json.loads(legacy)[1]["retries"][0]["reason"] == "é"
        retry_report.write_bytes(legacy)
        run([*resume, "--report-encoding", "GBK"], cwd)
        report = retry_report.read_bytes().decode("gbk")
        assert json.loads(report)[1]["retries"][0]["reason"] == "茅" and "已核对" in report
        retry_report.write_bytes(report.encode("utf-8"))
    else:
        run(resume, cwd)
    assert len(sent) == count + 22
    assert (cwd / "逐项输出/retry-failed.png").is_file()

    # 与实机一致，交付后同步任务书，实际提示词及请求参数保持原样。
    policy = repo / "任务书.md"
    original_policy = policy.read_bytes()
    previous = json.loads(retry_report.read_text(encoding="utf-8"))
    try:
        policy.write_bytes(original_policy + "\n批次优先十张，可按依赖调整。\n".encode())
        run([*baseline, "--execute", "batch", retry, "--retry-failed"], cwd)
        resumed = json.loads(retry_report.read_text(encoding="utf-8"))
        assert [row["completed"] for row in resumed] == [row["completed"] for row in previous]
        assert all(row["status"] == "succeeded" for row in resumed)
        assert len(sent) == count + 22
        (cwd / "retry-good.txt").write_text("已改变的真实生图提示词", encoding="utf-8")
        result = run([*baseline, "--execute", "batch", retry, "--retry-failed"], cwd, success=False)
        assert "与上次报告不一致" in result and len(sent) == count + 22
    finally:
        policy.write_bytes(original_policy)

    (cwd / "rate-limit.txt").write_text("首次限流", encoding="utf-8")
    (cwd / "after-limit.txt").write_text("限流后下一轮独立画稿", encoding="utf-8")
    limited = dict(jobs[0], name="limited", prompt="rate-limit.txt")
    after = dict(jobs[0], name="after-limit", prompt="after-limit.txt")
    retry.write_text(json.dumps([limited, after]), encoding="utf-8")
    assert "HTTP 429" in run([*baseline, "--execute", "--retries", 0, "batch", retry, "--round-size", 1], cwd, success=False)
    assert (cwd / "逐项输出/after-limit.png").is_file()
    assert not (cwd / "逐项输出/limited.attempt").exists()
    # 模拟落盘后、轮次报告刷新前中断，利用成图记录恢复该项。
    retry_report = cwd / "retry.json.results.json"
    report = json.loads(retry_report.read_text(encoding="utf-8"))
    report[1]["status"] = "pending"
    report[1]["completed"] = None
    retry_report.write_text(json.dumps(report), encoding="utf-8")
    run([*baseline, "--execute", "batch", retry, "--retry-failed"], cwd)
    assert len(sent) == count + 25
    assert (cwd / "逐项输出/limited.png").is_file()
    (cwd / "逐项输出/after-limit.png").write_bytes(b"damaged")
    for _ in range(2):
        assert "与上次报告不一致" in run([*baseline, "--execute", "batch", retry, "--retry-failed"], cwd, success=False)
    assert len(sent) == count + 25
    print("通过：任意清单长度、五项硬上限、轮间屏障、共享 Provider 额度、失败隔离、限流和中断恢复。")


def verify_standalone(cwd, config, sent):
    standalone = cwd / "通用生图"
    standalone.mkdir()
    (standalone / "提示词.txt").write_text("一座花园里的陶罐", encoding="utf-8")
    (standalone / "模板.txt").write_text("自然光，保留柔和阴影。", encoding="utf-8")
    (standalone / "参考图.png").write_bytes(PNG)
    assert not (standalone / ".git").exists() and not (standalone / "docs").exists()
    args = ["--config", config, "--cache-dir", "缓存", "--output", "输出"]
    prompt = ["--scope", "assets", "--prompt", "提示词.txt"]
    generate = ["generate", *prompt, "--name", "garden"]
    preview = run([*args, "--print-prompt", *generate], standalone)
    assert preview.strip() == "一座花园里的陶罐"
    before = len(sent)
    run([*args, "--execute", *generate], standalone)
    assert json.loads(sent[-1][2])["prompt"] == "一座花园里的陶罐"
    run([*args, "--repo", standalone, "--template", "模板.txt", "--execute",
         "refine", *prompt, "--name", "edit", "--model", "detail", "--reference", "edit=参考图.png"], standalone)
    assert sent[-1][0] == "/first/v1/images/edits"
    assert "自然光，保留柔和阴影。".encode() in sent[-1][2]
    (standalone / "批次.json").write_text(json.dumps([
        {"action": "generate", "scope": "assets", "name": "batch", "prompt": "提示词.txt", "output": "批量画稿"}
    ]), encoding="utf-8")
    run([*args, "--template", "模板.txt", "--execute", "batch", "批次.json"], standalone)
    assert len(sent) == before + 3
    assert json.loads(sent[-1][2])["prompt"] == "自然光，保留柔和阴影。\n\n一座花园里的陶罐"
    assert (standalone / "输出/garden.png").read_bytes() == PNG
    assert (standalone / "输出/edit.png").read_bytes() == PNG
    assert (standalone / "批量画稿/batch.png").read_bytes() == PNG

    # 用同一二进制换模板。改前复用已有缓存，改后必须提交更新后的请求。
    template = ["--template", "模板.txt"]
    command = [*args, *template, "--execute", "generate", *prompt, "--name"]
    cached = run([*command, "before-change"], standalone)
    assert "缓存命中" in cached and len(sent) == before + 3
    old_record = json.loads((standalone / "输出/before-change.json").read_text(encoding="utf-8"))
    (standalone / "模板.txt").write_text("阴雨天，保留地面积水。", encoding="utf-8")
    run([*command, "after-change"], standalone)
    new_record = json.loads((standalone / "输出/after-change.json").read_text(encoding="utf-8"))
    assert json.loads(sent[-1][2])["prompt"] == "阴雨天，保留地面积水。\n\n一座花园里的陶罐"
    assert old_record["cache"]["key"] != new_record["cache"]["key"] and not new_record["cache"]["hit"]
    assert "缓存命中" in run([*command, "after-change-copy"], standalone)
    changed = run([*args, *template, "--execute", "batch", "批次.json", "--retry-failed"], standalone, success=False)
    assert "与上次报告不一致" in changed and len(sent) == before + 4

    (standalone / "编码错误.txt").write_bytes(b"\xff\xfe")
    for name in ["缺失模板.txt", "编码错误.txt"]:
        error = run([*args, "--template", name, "--execute", "generate", *prompt,
                     "--name", "template-error"], standalone, success=False)
        assert "无法读取 UTF-8 通用提示词模板" in error and name in error
    assert len(sent) == before + 4
    (standalone / "构图复杂度.json").write_text(json.dumps([
        {"action": "edit", "scope": "assets", "name": "effort", "prompt": "提示词.txt",
         "model": "detail", "references": ["edit=参考图.png"], "complexity": "low"}
    ]), encoding="utf-8")
    run([*args, "--execute", "--complexity", "high", "batch", "构图复杂度.json"], standalone)
    assert b'name="complexity"\r\n\r\nhigh\r\n' in sent[-1][2]
    run([*args, "--execute", "--complexity", "high", "batch", "--", "--task",
         "edit", *prompt, "--name", "group-effort", "--model", "detail",
         "--reference", "edit=参考图.png", "--complexity", "low"], standalone)
    assert b'name="complexity"\r\n\r\nlow\r\n' in sent[-1][2]
    print("通过：独立目录生成、精修及批处理，外部模板即时更新和缓存匹配。")


def verify_heterogeneous(cwd, config, sent):
    folder = cwd / "混合清单"
    folder.mkdir()
    settings = json.loads(config.read_text(encoding="utf-8"))
    settings["providers"]["second"]["models"]["detail"]["sizes"] = ["1536x1024"]
    (folder / "渠道.json").write_text(json.dumps(settings), encoding="utf-8")
    (folder / "画题.txt").write_text("紫色陶罐", encoding="utf-8")
    (folder / "修订.txt").write_text("仅调整光影", encoding="utf-8")
    (folder / "水粉.txt").write_text("甲模板", encoding="utf-8")
    (folder / "柔光.txt").write_text("乙模板", encoding="utf-8")
    (folder / "edit-target.png").write_bytes(PNG)
    def value(value):
        return json.dumps(value, ensure_ascii=False)

    def grouped(tasks):
        args = ["--"]
        for task in tasks:
            args.extend(["--task", task["action"]])
            for key, item in task.items():
                if key == "action":
                    continue
                flag = "--reference" if key == "references" else "--" + key.replace("_", "-")
                if isinstance(item, bool):
                    args.append(f"{flag}={value(item)}")
                elif isinstance(item, list):
                    for ref in item:
                        args.extend([flag, ref])
                else:
                    args.extend([flag, str(item)])
        return args

    for mode in ("json", "yaml", "toml", "cli"):
        a = {"action": "generate", "scope": "assets", "name": "mixed", "provider": "first",
             "model": "paint", "size": "1024x1024", "prompt": "画题.txt", "template": "水粉.txt",
             "output": f"{mode}-生成", "config": "渠道.json", "no_cache": True, "retries": 0}
        b = {"action": "refine", "scope": "assets", "name": "mixed", "provider": "second",
             "model": "detail", "size": "1536x1024", "quality": "high", "prompt": "修订.txt",
             "template": "柔光.txt", "output": f"{mode}-精修", "references": ["edit=edit-target.png"],
             "no_cache": True, "network": "direct"}
        tasks = [a, b]
        arguments = ["--execute", "--config", folder / "渠道.json", "--cache-dir", "缓存",
                     "batch"]
        if mode == "cli":
            arguments = ["--provider", "first", "--model", "paint", *arguments,
                         "--report", "命令行.results.json", *grouped(tasks)]
        else:
            manifest_file = f"任务.{mode}"
            defaults = {"scope": "assets", "template": "不存在的默认前缀.txt", "retries": 3}
            tasks = [{key: item for key, item in task.items() if key != "scope"} for task in tasks]
            if mode == "json":
                manifest = value({"defaults": defaults, "tasks": tasks})
            elif mode == "yaml":
                manifest = "defaults:\n" + "\n".join(f"  {key}: {value(item)}" for key, item in defaults.items())
                manifest += "\ntasks:\n" + "\n".join(
                    "  - " + "\n    ".join(f"{key}: {value(item)}" for key, item in task.items())
                    for task in tasks
                )
            else:
                manifest = "[defaults]\n" + "\n".join(f"{key} = {value(item)}" for key, item in defaults.items())
                manifest += "\n" + "\n".join(
                    "[[tasks]]\n" + "\n".join(f"{key} = {value(item)}" for key, item in task.items())
                    for task in tasks
                )
            (folder / manifest_file).write_text(manifest, encoding="utf-8")
            arguments.append(manifest_file)
        before = len(sent)
        run(arguments, folder)
        requests = {path: raw for path, _, raw in sent[before:]}
        assert len(sent) == before + 2
        generation = json.loads(requests["/first/v1/images/generations"])
        assert generation == {"model": "picture-v1", "prompt": "甲模板\n\n紫色陶罐",
                              "size": "1024x1024", "n": 1}
        edit = requests["/second/v1/images/edits"]
        for expected in ("乙模板", "仅调整光影", "detail-v2", "1536x1024", "high", "edit-target.png"):
            assert expected.encode() in edit, expected
        assert "甲模板".encode() not in edit
        assert (folder / a["output"] / "mixed.png").read_bytes() == PNG
        assert (folder / b["output"] / "mixed.png").read_bytes() == PNG
    override = dict(a, provider="second", model="detail", network="proxy", output="显式覆盖")
    (folder / "override.json").write_text(value([override]), encoding="utf-8")
    run(["--execute", "--provider", "first", "--model", "paint", "--network", "direct",
         "--cache-dir", "缓存", "batch", "override.json"], folder)
    assert sent[-1][0] == "/first/v1/images/generations"
    assert json.loads(sent[-1][2])["model"] == "picture-v1"
    override.update(config="缺失配置.json", template="缺失模板.txt", output="复用原图")
    (folder / "override.json").write_text(value([override]), encoding="utf-8")
    before = len(sent)
    run(["--execute", "--config", "渠道.json", "--template", "水粉.txt", "--no-cache=false",
         "--provider", "first", "--model", "paint", "--network", "direct", "--cache-dir", "缓存",
         "batch", "override.json"], folder)
    result = json.loads((folder / "复用原图/mixed.json").read_text(encoding="utf-8"))
    assert result["cache"]["hit"] and len(sent) == before
    print("通过：四种输入方式均可混合不同渠道、模型、模板、参考图与输出路径。")


def verify_async_retry(cwd, baseline, config, sent, trace):
    settings = json.loads(config.read_text(encoding="utf-8"))
    settings["batch_limits"] = {"first": {"total": 1}, "second": {"total": 1}}
    config.write_text(json.dumps(settings), encoding="utf-8")
    names = ["async-retry", "async-same", "async-other", "async-extra", "async-last", "async-next"]
    tasks = []
    for index, name in enumerate(names):
        prompt = cwd / f"{name}.txt"
        prompt.write_text(name, encoding="utf-8")
        tasks.append({"action": "generate", "scope": "assets", "name": name, "prompt": prompt.name,
                      "provider": "first" if index < 2 else "second"})
    manifest = cwd / "async.json"
    manifest.write_text(json.dumps(tasks), encoding="utf-8")
    before = len(sent)
    start = len(trace)
    run([*baseline, "--execute", "batch", manifest, "--max-concurrency", 2], cwd)
    tail = trace[start:]
    retry_starts = [index for index, event in enumerate(tail) if event == ("start", "async-retry")]
    assert len(retry_starts) == 2 and len(sent) == before + 7
    assert tail.index(("end", "async-retry")) < tail.index(("end", "async-same")) < retry_starts[1], tail
    assert tail.index(("end", "async-other")) < retry_starts[1], tail
    assert tail[-2:] == [("start", "async-next"), ("end", "async-next")], tail
    active = set()
    peak = 0
    for phase, name in tail:
        if phase == "start":
            active.add(name)
            assert len(active & set(names[:2])) <= 1 and len(active & set(names[2:])) <= 1, tail
            peak = max(peak, len(active))
        else:
            active.remove(name)
    assert peak == 2 and not active, tail
    report = json.loads((cwd / "async.json.results.json").read_text(encoding="utf-8"))
    assert all(row["status"] == "succeeded" for row in report)
    assert report[0]["retries"][0]["wait_ms"] == 1000
    assert all(not row["retries"] for row in report[1:])
    print("通过：单项退避期间同端点健康任务仍能完成，峰值及轮间屏障正确。")


def verify_interrupted_queue(cwd, baseline, sent):
    names = ["interrupt-active", "interrupt-queued", "interrupt-tail"]
    tasks = []
    for index, name in enumerate(names):
        prompt = cwd / f"{name}.txt"
        prompt.write_text("slow-submission interrupt queue" if index == 0 else name, encoding="utf-8")
        tasks.append({"action": "generate", "scope": "assets", "name": name, "prompt": prompt.name,
                      "provider": "first"})
    manifest = cwd / "interrupt.json"
    manifest.write_text(json.dumps(tasks), encoding="utf-8")
    args = [*baseline, "--execute", "batch", manifest, "--max-concurrency", 1]
    before = len(sent)
    process = subprocess.Popen([str(EXE), *map(str, args)], cwd=cwd, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE)
    try:
        deadline = time.monotonic() + 5
        while len(sent) == before and time.monotonic() < deadline:
            time.sleep(0.02)
        assert len(sent) == before + 1
        time.sleep(0.1)
    finally:
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=5)
    assert (cwd / "out/interrupt-active.attempt").is_file()
    assert not any((cwd / f"out/{name}.attempt").exists() for name in names[1:])
    assert "待核实" in run([*args, "--retry-failed"], cwd, success=False)
    assert len(sent) == before + 3
    assert all((cwd / f"out/{name}.png").read_bytes() == PNG for name in names[1:])
    print("通过：中断时未获得并发许可的任务可续跑，已提交的未知计费任务仍受保护。")


def verify_local_preview(cwd, config, sent):
    folder = cwd / "只读预览"
    folder.mkdir()
    (folder / "正向.txt").write_text("夏日窗台", encoding="utf-8")
    (folder / "负向.txt").write_text("强烈反光", encoding="utf-8")
    (folder / "精修.txt").write_text("保留构图，柔化竹篮阴影", encoding="utf-8")
    (folder / "画风.txt").write_text("第一次画风", encoding="utf-8")
    (folder / "底图.png").write_bytes(PNG)
    settings = json.loads(config.read_text(encoding="utf-8"))
    settings["providers"]["first"]["models"]["paint"]["negative_prompt"] = True
    (folder / "渠道.yaml").write_text(json.dumps(settings, ensure_ascii=False), encoding="utf-8")
    first_url = json.dumps(settings["providers"]["first"]["base_url"])
    (folder / "渠道.toml").write_text(
        f'default_provider = "first"\n[providers.first]\nbase_url = {first_url}\n'
        'key_env = "XIAOLE_OFFLINE_KEY"\nnetwork = "direct"\ndefault_model = "paint"\n'
        '[providers.first.models.paint]\nid = "picture-v1"\ngenerate = true\nnegative_prompt = true\n',
        encoding="utf-8",
    )
    (folder / "预览.yaml").write_text(
        '- action: generate\n  name: first\n  scope: assets\n  prompt: 正向.txt\n'
        '  negative_prompt: 负向.txt\n  template: 画风.txt\n  config: 渠道.toml\n'
        '- action: refine\n  name: second\n  scope: assets\n  prompt: 精修.txt\n'
        '  provider: second\n  model: detail\n  config: 渠道.yaml\n  references: ["edit=底图.png"]\n',
        encoding="utf-8",
    )
    env = dict(os.environ)
    env.pop("XIAOLE_OFFLINE_KEY", None)
    common = ["--config", "渠道.yaml", "--cache-dir", "缓存", "--output", "输出"]
    single = ["generate", "--scope", "assets", "--name", "first", "--prompt", "正向.txt",
              "--negative-prompt", "负向.txt", "--template", "画风.txt"]

    def preview(*args, success=True):
        options = common[2:] if args[0] == "batch" else common
        done = subprocess.run([str(EXE), *options, "--print-prompt", *args], cwd=folder, env=env,
                              capture_output=True, timeout=10)
        assert (done.returncode == 0) == success, (done.stdout, done.stderr)
        assert bool(done.stderr) != success, (done.stdout, done.stderr)
        assert b"local-test-credential" not in done.stdout + done.stderr
        return done.stdout.decode("utf-8")

    before = len(sent)
    initial_files = {file.name for file in folder.iterdir()}
    assert preview(*single).strip() == "正向提示词\n第一次画风\n\n夏日窗台\n\n负向提示词\n强烈反光"
    (folder / "画风.txt").write_text("更新的画风", encoding="utf-8")
    output = preview("batch", "预览.yaml")
    assert output.strip() == ("=== 1 · first ===\n正向提示词\n更新的画风\n\n夏日窗台"
                              "\n\n负向提示词\n强烈反光\n\n=== 2 · second ===\n保留构图，柔化竹篮阴影")
    assert not preview(*single[:-1], "missing.txt", success=False)
    assert len(sent) == before and {file.name for file in folder.iterdir()} == initial_files
    run([*common, "--execute", *single], folder)
    fields = json.loads(sent[-1][2])
    assert len(sent) == before + 1
    assert fields["prompt"] == "更新的画风\n\n夏日窗台" and fields["negative_prompt"] == "强烈反光"
    print("通过：无密钥的只读预览，按输入顺序展示实际正负向请求，无网络或状态写入。")


def verify_legacy_receipt(baseline, cwd, repo, sent):
    project = json.loads((repo / "tools/image-cli/project.json").read_text(encoding="utf-8"))
    legacy_template = repo / project["template"]
    project.pop("stage_template")
    project.pop("age_stages")
    project.pop("default_age_stage")
    legacy_project = cwd / "legacy-project.json"
    legacy_project.write_text(json.dumps(project), encoding="utf-8")
    prompt = cwd / "legacy-prompt.txt"
    prompt.write_text("改动：整理窗台上的画册。\n保留：正式角色。\n", encoding="utf-8", newline="\n")
    task = ["generate", "--scope", "character", "--scene", "ordinary", "--prompt", prompt,
            "--provider", "first", "--model", "portrait-fixture", "--name", "old-character"]
    old = [*baseline, "--project", legacy_project, "--template", legacy_template]
    old_executable = LEGACY_EXE or EXE
    old_prompt = run([*old, "--print-prompt", *task], cwd, executable=old_executable)
    # Captured from the official 152790d2 Linux binary with this exact fixture.
    pinned_prompt = "51854260f7a0c87e1f3856db86717673233b3103c16a7d8f7dcb73fec5fde619"
    assert sha256(old_prompt.rstrip("\r\n").encode()).hexdigest() == pinned_prompt
    assert old_prompt == run([*baseline, "--print-prompt", *task], cwd)
    run([*old, "--execute", *task], cwd, executable=old_executable)
    receipt = cwd / "out/old-character.json"
    record = json.loads(receipt.read_text(encoding="utf-8"))
    assert "age_stages" not in record
    key = record["cache"]["key"]
    batch_tasks = cwd / "legacy-batch.json"
    batch_tasks.write_text(json.dumps([{"action": "generate", "scope": "character", "scene": "ordinary",
        "prompt": prompt.name, "name": "old-character", "provider": "first", "model": "portrait-fixture"}]), encoding="utf-8")
    before = len(sent)
    run([*baseline, "--execute", "batch", batch_tasks], cwd)
    report = json.loads(batch_tasks.with_suffix(".json.results.json").read_text(encoding="utf-8"))
    assert report[0]["status"] == "succeeded" and "同版成图和生成记录齐全" in report[0]["detail"]
    edit = ["refine", "--scope", "character", "--scene", "ordinary", "--prompt", prompt,
            "--provider", "first", "--model", "detail", "--name", "legacy-edit",
            "--reference", f"edit={receipt.with_suffix('.png')}"]
    assert "精修任务的角色阶段须与编辑底稿一致" in run(
        [*baseline, "--print-prompt", *edit, "--age-stage", "preschool"], cwd, success=False)
    assert len(sent) == before
    attempt = receipt.with_suffix(".attempt")
    attempt.write_text(key, encoding="utf-8")
    cache = cwd / "cache"
    for folder in ("pending", "paid"):
        (cache / folder).mkdir(exist_ok=True)
    (cache / "pending" / key).write_text(json.dumps(str(attempt)), encoding="utf-8")
    (cache / "paid" / key).write_bytes(sha256(PNG).hexdigest().encode() + PNG)
    receipt.with_suffix(".png").unlink()
    receipt.unlink()
    run([*baseline, "--execute", *task], cwd)
    assert len(sent) == before and receipt.with_suffix(".png").read_bytes() == PNG
    assert json.loads(receipt.read_text(encoding="utf-8"))["cache"]["key"] == key
    assert not attempt.exists() and not (cache / "pending" / key).exists()
    print("通过：启用阶段配置后，旧主线成品可跳过，旧已付费请求可离线恢复。")


def verify_reliability(cwd, baseline, config, sent):
    options = json.loads(config.read_text(encoding="utf-8"))
    options["reliability"] = {"first": {"breaker_failures": 1, "breaker_cooldown_seconds": 30,
                                         "connect_timeout_seconds": 2, "request_timeout_seconds": 4,
                                         "io_timeout_seconds": 3, "task_timeout_seconds": 1}}
    prompt = cwd / "reliability.txt"
    prompt.write_text("always-throttled", encoding="utf-8")
    (cwd / "healthy.txt").write_text("healthy-provider", encoding="utf-8")
    jobs = [{"action": "generate", "scope": "assets", "name": name, "prompt": filename, "provider": provider}
            for name, filename, provider in [("fault", prompt.name, "first"), ("circuit-open", prompt.name, "first"),
                                             ("healthy", "healthy.txt", "second")]]
    manifest = cwd / "reliability.json"
    manifest.write_text(json.dumps(jobs), encoding="utf-8")
    config.write_text(json.dumps(options), encoding="utf-8")
    before = len(sent)
    run([*baseline, "--execute", "batch", manifest, "--round-size", 1], cwd, success=False)
    assert len(sent) == before + 2, sent[before:]
    report = json.loads(manifest.with_suffix(".json.results.json").read_text(encoding="utf-8"))
    assert [row["status"] for row in report] == ["failed", "failed", "succeeded"]
    assert "熔断" in report[1]["detail"]

    def single(name, *extra):
        return [*baseline, "--execute", *extra, "generate", "--scope", "assets", "--prompt", prompt, "--name", name]

    prompt.write_text("slow-submission", encoding="utf-8")
    before = len(sent)
    assert "待核实" in run(single("timeout"), cwd, success=False)
    assert len(sent) == before + 1
    assert (cwd / "out/timeout.attempt").is_file()
    assert "待核实" in run(single("timeout-other-name"), cwd, success=False)
    assert len(sent) == before + 1

    options["reliability"] = {}
    config.write_text(json.dumps(options), encoding="utf-8")
    prompt.write_text("always-throttled single", encoding="utf-8")
    before = len(sent)
    run(single("defaults"), cwd, success=False)
    assert len(sent) == before + 4
    assert not (cwd / "out/defaults.attempt").exists()

    prompt.write_text("quota-exhausted", encoding="utf-8")
    before = len(sent)
    run(single("quota"), cwd, success=False)
    assert len(sent) == before + 1

    prompt.write_text("unstable-download", encoding="utf-8")
    before = len(sent)
    run(single("download-resume", "--model", "download", "--retries", 0), cwd, success=False)
    run(single("download-resume", "--model", "download"), cwd)
    assert len(sent) == before + 4
    assert [path for path, _, _ in sent[before:] if path == "/retry-image.png"] == ["/retry-image.png"] * 3
    report = json.loads((cwd / "out/download-resume.json").read_text(encoding="utf-8"))
    assert len(report["retries"]) == 1 and report["retries"][0]["wait_ms"] == 0
    for index, lost in enumerate((("png",), ("json",), ("png", "json"))):
        name = f"paid-recovery-{index}"
        prompt.write_text(name, encoding="utf-8")
        args = single(name, "--no-cache")
        run(args, cwd)
        picture = cwd / f"out/{name}.png"
        receipt = picture.with_suffix(".json")
        attempt = picture.with_suffix(".attempt")
        key = json.loads(receipt.read_text(encoding="utf-8"))["cache"]["key"]
        cache = cwd / "cache"
        paid = cache / "paid" / key
        paid.write_bytes(sha256(PNG).hexdigest().encode() + PNG)
        (cache / "pending" / key).write_text(json.dumps(str(attempt)), encoding="utf-8")
        attempt.write_text(key, encoding="utf-8")
        chunk = b"tEXtcomment\0previous paid generation"
        stale = PNG[:-12] + (len(chunk) - 4).to_bytes(4, "big") + chunk + crc32(chunk).to_bytes(4, "big") + PNG[-12:]
        (cache / "result" / key).write_bytes(sha256(stale).hexdigest().encode() + stale)
        for suffix in lost:
            picture.with_suffix(f".{suffix}").unlink()
        before = len(sent)
        run(args, cwd)
        assert len(sent) == before and picture.read_bytes() == PNG and receipt.is_file()
        assert not (paid.exists() or attempt.exists() or (cache / "pending" / key).exists())
    print("通过：默认重试、余额错误直报、总超时、防重复提交、续下载与渠道熔断隔离。")


def main():
    with tempfile.TemporaryDirectory(prefix="xiaole-offline-") as location, server() as (origin, sent, ready, release, batch_trace):
        cwd = Path(location)
        import os
        os.environ["XIAOLE_OFFLINE_KEY"] = "local-test-credential"
        help_text = run(["--help"], cwd, display=True)
        assert run([], cwd) == run(["-h"], cwd) == help_text
        if sys.platform == "win32":
            assert run(["/h"], cwd) == help_text
        for command in [["generate"], ["edit"], ["refine"], ["batch"], ["cache"], *[["cache", x] for x in ("list", "status", "clean")]]:
            result = run([*command, "--help"], cwd, display=True)
            assert "缓存" in result or "提示词" in result or "清单" in result or "预检" in result
        assert "子命令无效" in run(["undefined"], cwd, success=False)
        assert "工具" in help_text and "--visual-height" in help_text and "--no-cache" in help_text

        models = {
            "paint": {"id": "picture-v1", "generate": True, "sizes": ["1024x1024"], "default_size": "1024x1024"},
            "detail": {"id": "detail-v2", "edit": True, "max_references": 4, "image_field": "array",
                       "qualities": ["low", "high"], "default_quality": "low",
                       "complexities": ["low", "high"]},
            "limited": {"id": "detail-limited", "edit": True, "max_references": 2, "image_field": "array"},
            "portrait-fixture": {"id": "portrait-v1", "generate": True, "max_references": 2,
                                 "generate_reference_field": "image"},
            "download": {"id": "download-v3", "generate": True, "response_format": "url"},
        }
        config = cwd / "providers.json"
        config.write_text(json.dumps({"default_provider": "first", "default_model": "paint", "providers": {
            name: {"base_url": f"{origin}/{name}/v1", "key_env": "XIAOLE_OFFLINE_KEY", "network": "direct",
                   "default_model": "paint", "models": models} for name in ["first", "second"]}}), encoding="utf-8")
        # 用可修改的临时工作区验证规范、模板与素材变化；原仓库只读。
        repo = cwd / "repo"
        for file in ["任务书.md", "docs/制作规范.md", "docs/认识小乐.md", "docs/美术规范.md", "docs/小乐的小书桌.md",
                     "docs/小乐学做广播体操.md", "docs/屏幕里的小天地.md", "小乐的衣柜/README.md", "docs/小乐的校园衣柜.md", "美术资产清单.json",
                     "tools/image-cli/project.json", "tools/image-cli/wardrobe.json",
                     "source/小乐的成长相册/学龄前/上幼儿园的小乐.png",
                     "小乐的过去和未来/上幼儿园的日子/积木角的小桥.png", "小乐的玩具箱/看它能转多久.png",
                     "source/小乐的衣柜/校园校服/校园校服款式-02.png", "source/认识小乐/小乐全身正式原画.png", "source/小乐的衣柜/墨绿色冬装/墨绿色冬装-04.png"]:
            target = repo / file
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / file, target)
        shutil.copytree(ROOT / "tools/image-cli/prompts", repo / "tools/image-cli/prompts")
        # The fixture exercises design mode for stages without accepted portraits.
        # Keep those cases stable as the real project adds completed portraits.
        fixture_config = repo / "tools/image-cli/project.json"
        project = json.loads(fixture_config.read_text(encoding="utf-8"))
        for stage, settings in project["age_stages"].items():
            if stage not in {"preschool", "primary-upper"}:
                settings.pop("identity", None)
        fixture_config.write_text(json.dumps(project, ensure_ascii=False), encoding="utf-8")
        asset_manifest = repo / "美术资产清单.json"
        assets = json.loads(asset_manifest.read_text(encoding="utf-8"))["assets"]
        asset_manifest.write_text(json.dumps({"assets": [row for row in assets
                                                        if row["id"] not in {"D16-WATCH-01", "D17-WATCH-01"}]}), encoding="utf-8")
        prompt = cwd / "task.txt"
        prompt.write_text("改动：夏末在校园练习伸展运动第一拍。\n保留：参考中已确认的身份与衣着。\n", encoding="utf-8")
        (cwd / "pose.png").write_bytes(PNG)
        baseline = ["--repo", repo, "--output", cwd / "out", "--cache-dir", cwd / "cache", "--config", config]
        portrait = ["generate", "--scope", "character", "--prompt", prompt, "--name", "preview", "--provider", "ark"]
        ordinary = run([*baseline, "--print-prompt", *portrait, "--scene", "ordinary", "--activity", "gymnastics",
                        "--reference", "pose=pose.png", "--wardrobe-id", "WARDROBE-SCHOOL-SPRING-AUTUMN-01",
                        "--season", "autumn", "--time-of-day", "morning", "--cast", "mixed", "--fixed-character", "同学甲",
                        "--shot", "full-body", "--location", "校园操场", "--background", "environment"], cwd, display=True)
        assert "主体角色阶段" not in ordinary and "只以图 1 中的 HEAD-ARK55-01 为准" in ordinary
        for expected in ["145～150 厘米", "图 1", "图 2", "春秋运动校服", "WARDROBE-SCHOOL", "同学甲", "秋季", "校园操场", "不得改变角色身份", "不要求重新定龄", "标准赤足身高 145 厘米"]:
            assert expected in ordinary, expected
        children = run([*baseline, "--print-prompt", *portrait, "--scene", "children", "--activity", "toy-play"], cwd, display=True)
        assert "本画视觉身高倾向约 140 厘米。" in children
        assert "本画视觉身高倾向 145～150 厘米。" not in children
        assert "春秋运动校服" not in children
        winter = run([*baseline, "--print-prompt", *portrait, "--scene", "ordinary", "--wardrobe-id", "WARDROBE-WINTER-PINE-01",
                      "--season", "winter"], cwd, display=True)
        assert "WARDROBE-WINTER-PINE-01" in winter and "服装款式与配色参考" in winter
        failed_wardrobe = run([*baseline, *portrait, "--scene", "ordinary", "--wardrobe-id", "R07-EXP-01"], cwd, success=False)
        assert "尚未通过" in failed_wardrobe
        override = run([*baseline, "--print-prompt", *portrait, "--scene", "children", "--visual-height", 143], cwd, display=True)
        assert "约 143 厘米" in override and "约 140 厘米" not in override
        assert "须明确指定" in run([*baseline, *portrait], cwd, success=False, display=True)
        assert "正式军训不能" in run([*baseline, *portrait, "--scene", "ordinary", "--activity", "military-training", "--expression", "joyful"], cwd, success=False, display=True)
        props = ["generate", "--scope", "assets", "--prompt", prompt]
        asset = run([*baseline, "--print-prompt", *props, "--name", "asset", "--creation", "prop-sheet"], cwd, display=True)
        assert "不设计小乐的容貌" in asset and "145 厘米" not in asset and "科学计算器" in asset
        generic = run([*baseline, "--print-prompt", *props, "--name", "generic-asset", "--creation", "asset"], cwd, display=True)
        assert "一幅可独立使用的素材" in generic and "不设计小乐的容貌" in generic
        assert "文件或目录不存在" in run([*baseline, "generate", "--scope", "assets", "--prompt", "missing.txt", "--name", "missing"], cwd, success=False)
        assert "指定路径是目录" in run([*baseline, "generate", "--scope", "assets", "--prompt", cwd, "--name", "directory"], cwd, success=False)
        invalid = cwd / "invalid.txt"
        invalid.write_bytes(b"\xff\xfe\x00\xd8")
        assert "无法解码" in run([*baseline, "generate", "--scope", "assets", "--prompt", invalid, "--name", "encoding"], cwd, success=False)
        ensemble = run([*baseline, "--print-prompt", *props, "--name", "ensemble", "--activity", "toy-play",
                        "--activity", "study", "--expression", "curious", "--cast", "fixed", "--fixed-character", "小乐同学甲"], cwd, display=True)
        assert "参与人物的手脚或座面接触" in ensemble
        assert "固定配角按其独立正式参考" in ensemble and "小乐同学甲" in ensemble
        assert "娱乐兴趣取当代中国约 5 岁" not in ensemble and "HEAD-ARK55-01" not in ensemble
        assert "娱乐兴趣取当代中国约 5 岁儿童" in children
        paper_rule = "纸面内容按画中实际阅读者的方向呈现"
        assert paper_rule not in children and paper_rule not in ensemble
        paper = cwd / "paper.txt"
        paper.write_text(
            "改动：小乐用橡皮订正作业本上的算式，保留红色批改勾。\n"
            "保留：参考中的角色身份、衣着与桌椅。\n",
            encoding="utf-8",
        )
        paper_task = ["generate", "--scope", "character", "--scene", "ordinary",
                      "--prompt", paper, "--name", "paper", "--provider", "ark"]
        for options in ([], ["--activity", "study", "--activity", "paper-reading", "--activity", "paper-reading"]):
            preview = run([*baseline, "--print-prompt", *paper_task, *options], cwd, display=True)
            assert preview.count(paper_rule) == 1 and "与原有作业内容同向" in preview
        explicit_paper = run([*baseline, "--print-prompt", *props, "--name", "paper-prop",
                              "--activity", "paper-reading"], cwd, display=True)
        assert explicit_paper.count(paper_rule) == 1
        manifest = cwd / "tasks.json"
        manifest.write_text(json.dumps([{"action": "generate", "scope": "assets", "prompt": "task.txt", "name": "plate", "creation": "background-plate"},
            {"action": "refine", "scope": "character", "scene": "ordinary", "prompt": "task.txt", "name": "repair",
             "model": "detail", "references": ["edit=pose.png"],
             "activities": ["paper-reading"]}]), encoding="utf-8")
        batch = run([*baseline, "--print-prompt", "batch", manifest], cwd, display=True)
        assert "=== 1 · plate ===" in batch and "=== 2 · repair ===" in batch and "仅修改任务" in batch and "只以图 2" in batch
        plate_prompt, repair_prompt = batch.split("=== 2 · repair ===", 1)
        assert paper_rule not in plate_prompt and repair_prompt.count(paper_rule) == 1
        verify_age_stages(baseline, cwd, repo, portrait, props)
        verify_pioneer_scarf(baseline, cwd, repo, portrait, props)
        verify_watch(baseline, cwd, repo, assets)
        assert "不能同时使用" in run([*baseline, "--execute", *portrait, "--print-prompt"], cwd, success=False)
        assert "须同时指定" in run([*baseline, *portrait, "--no-cache"], cwd, success=False)
        assert not sent
        verify_legacy_receipt(baseline, cwd, repo, sent)
        sent.clear()

        def execute(name, *extra, success=True):
            return run([*baseline, "--execute", *props, "--name", name, *extra], cwd, success, True)

        execute("first")
        first = json.loads((cwd / "out/first.json").read_text(encoding="utf-8"))
        assert "缓存命中" in execute("second") and len(sent) == 1
        assert "已保存" in execute("third", "--no-cache") and len(sent) == 2
        assert "未登记" in execute("bad-model", "--model", "missing", success=False)
        assert "不支持" in execute("bad-mode", "--model", "detail", success=False)
        assert "不支持" in execute("bad-size", "--size", "4096x4096", success=False)
        execute("other-provider", "--provider", "second")
        assert sent[-1][0] == "/second/v1/images/generations" and len(sent) == 3
        execute("url-result", "--model", "download")
        assert sent[-1][0] == "/image.png" and len(sent) == 5
        run([*baseline, "--execute", "refine", "--scope", "assets", "--prompt", prompt, "--name", "actual-edit",
             "--reference", "edit=pose.png", "--model", "detail", "--quality", "high"], cwd, display=True)
        assert sent[-1][0] == "/first/v1/images/edits" and b'name="image[]"' in sent[-1][2] and b"detail-v2" in sent[-1][2]
        assert b"local-test-credential" not in (cwd / "out/first.json").read_bytes()
        template = repo / "tools/image-cli/prompts/constraints.txt"
        with template.open("a", encoding="utf-8") as file:
            file.write("\n[ci-proof]\n模板变化。\n")
        execute("changed-template")
        changed = json.loads((cwd / "out/changed-template.json").read_text(encoding="utf-8"))
        assert first["cache"]["key"] != changed["cache"]["key"]
        (repo / "docs/美术规范.md").write_text("测试文件变化\n", encoding="utf-8")
        execute("changed-policy")
        assert len(sent) == 8
        # 改变普通参考内容或有序位置，均产生不同请求键。
        (cwd / "prop.png").write_bytes(PNG + b"prop-v1")
        common = [*baseline, "--execute", "refine", "--scope", "assets", "--prompt", prompt, "--model", "detail", "--reference", "edit=pose.png"]
        (cwd / "device.png").write_bytes(PNG + b"device-v1")
        for name, refs in [("ordered", ["prop=prop.png", "device=device.png"]), ("swapped", ["device=device.png", "prop=prop.png"])]:
            run([*common, "--name", name, *sum((["--reference", ref] for ref in refs), [])], cwd, display=True)
        (cwd / "prop.png").write_bytes(PNG + b"prop-v2")
        run([*common, "--name", "bytes-changed", "--reference", "prop=prop.png", "--reference", "device=device.png"], cwd, display=True)
        assert len(sent) == 11

        prompt.write_text("并行占用", encoding="utf-8")
        first_parallel = subprocess.Popen([str(EXE), *map(str, baseline), "--execute", *map(str, props), "--name", "inflight"],
                                          cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            assert ready.wait(10)
            assert "相同请求正在执行" in execute("same-inflight", "--no-cache", success=False)
            execute("independent", "--model", "download", "--background", "paper")
        finally:
            release.set()
            stdout, stderr = first_parallel.communicate(timeout=20)
        assert first_parallel.returncode == 0, (stdout, stderr)
        prompt.write_text("计量失败", encoding="utf-8")
        assert "503" in execute("pending", success=False)
        assert "待核实" in execute("pending-retry", "--no-cache", success=False)
        run([*baseline, "cache", "status"], cwd, display=True)
        run([*baseline, "cache", "list"], cwd, display=True)
        run([*baseline, "cache", "clean"], cwd, display=True)
        assert "待核实" in execute("still-pending", "--no-cache", success=False)
        assert (cwd / "out/first.png").read_bytes() == PNG and (cwd / "out/first.json").is_file()
        verify_batch(baseline=baseline, cwd=cwd, config=config, sent=sent, trace=batch_trace, repo=repo)
        verify_reliability(baseline=baseline, cwd=cwd, config=config, sent=sent)
        verify_standalone(cwd, config, sent)
        verify_heterogeneous(cwd, config, sent)
        verify_async_retry(cwd, baseline, config, sent, batch_trace)
        verify_interrupted_queue(cwd, baseline, sent)
        verify_local_preview(cwd, config, sent)
        print("通过：中文帮助、角色与独立素材、模型能力、直接连接、缓存命中和失效、并发及待核实保护。")


if __name__ == "__main__":
    main()
