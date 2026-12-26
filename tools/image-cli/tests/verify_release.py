import base64
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[3]
EXE = Path(sys.argv[1]).resolve()
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aWZQAAAAASUVORK5CYII=")


def run(args, cwd, success=True, display=False):
    done = subprocess.run([str(EXE), *map(str, args)], cwd=cwd, capture_output=True, timeout=30)
    output = done.stdout.decode("utf-8", errors="strict")
    errors = done.stderr.decode("utf-8", errors="strict")
    assert (done.returncode == 0) == success, (args, done.returncode, output, errors)
    if display:
        print(output or errors, end="")
    return output + errors


@contextmanager
def server():
    requests = []
    ready = threading.Event()
    release = threading.Event()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            return

        def reply(self, payload, status=200):
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def do_POST(self):
            raw = self.rfile.read(int(self.headers["Content-Length"]))
            requests.append((self.path, self.headers["Content-Type"], raw))
            assert self.headers["Authorization"] == "Bearer local-test-credential"
            if "计量失败".encode() in raw:
                self.reply(b"{}", 503)
                return
            if "并行占用".encode() in raw and b"download-v3" not in raw:
                ready.set()
                assert release.wait(10)
            if b'"model":"download-v3"' in raw:
                origin = f"http://127.0.0.1:{self.server.server_port}"
                self.reply(json.dumps({"data": [{"url": f"{origin}/image.png"}]}).encode())
            else:
                self.reply(json.dumps({"data": [{"b64_json": base64.b64encode(PNG).decode()}]}).encode())

        def do_GET(self):
            assert self.path == "/image.png" and "Authorization" not in self.headers
            requests.append((self.path, "", b""))
            self.reply(PNG)

    http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=http.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{http.server_port}", requests, ready, release
    finally:
        release.set()
        http.shutdown()
        http.server_close()
        thread.join()


def main():
    with tempfile.TemporaryDirectory(prefix="xiaole-offline-") as location, server() as (origin, sent, ready, release):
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
                       "qualities": ["low", "high"], "default_quality": "low"},
            "download": {"id": "download-v3", "generate": True, "response_format": "url"},
        }
        config = cwd / "providers.json"
        config.write_text(json.dumps({"default_provider": "first", "default_model": "paint", "providers": {
            name: {"base_url": f"{origin}/{name}/v1", "key_env": "XIAOLE_OFFLINE_KEY", "network": "direct",
                   "default_model": "paint", "models": models} for name in ["first", "second"]}}), encoding="utf-8")
        # 用可修改的临时工作区验证规范、模板与素材变化；原仓库只读。
        repo = cwd / "repo"
        for file in ["任务书.md", "docs/制作规范.md", "docs/角色设定.md", "docs/美术规范.md", "docs/学习与校园.md",
                     "docs/广播体操.md", "docs/数字娱乐.md", "衣柜/README.md", "衣柜/校园衣柜.md", "美术资产清单.json",
                     "tools/image-cli/prompts/constraints.txt", "tools/image-cli/wardrobe.json",
                     "技术资料/结构参考/衣柜/校园校服款式-02.png", "角色原画/小乐全身正式原画.png", "衣柜/松针绿冬装-04.png"]:
            target = repo / file
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / file, target)
        prompt = cwd / "task.txt"
        prompt.write_text("改动：夏末在校园练习伸展运动第一拍。\n保留：参考中已确认的身份与衣着。\n", encoding="utf-8")
        (cwd / "pose.png").write_bytes(PNG)
        baseline = ["--repo", repo, "--output", cwd / "out", "--cache-dir", cwd / "cache", "--config", config]
        portrait = ["generate", "--scope", "character", "--prompt", prompt, "--name", "preview", "--provider", "ark"]
        ordinary = run([*baseline, "--print-prompt", *portrait, "--scene", "ordinary", "--activity", "gymnastics",
                        "--reference", "pose=pose.png", "--wardrobe-id", "WARDROBE-SCHOOL-SPRING-AUTUMN-01",
                        "--season", "autumn", "--time-of-day", "morning", "--cast", "mixed", "--fixed-character", "同学甲",
                        "--shot", "full-body", "--location", "校园操场", "--background", "environment"], cwd, display=True)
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
        invalid.write_bytes(bytes([255, 254]))
        assert "文件内容或编码无效" in run([*baseline, "generate", "--scope", "assets", "--prompt", invalid, "--name", "encoding"], cwd, success=False)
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
        assert "=== plate ===" in batch and "=== repair ===" in batch and "仅修改任务" in batch and "只以图 2" in batch
        plate_prompt, repair_prompt = batch.split("=== repair ===", 1)
        assert paper_rule not in plate_prompt and repair_prompt.count(paper_rule) == 1
        assert "不能同时使用" in run([*baseline, "--execute", *portrait, "--print-prompt"], cwd, success=False)
        assert "须同时指定" in run([*baseline, *portrait, "--no-cache"], cwd, success=False)
        assert not sent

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
        print("通过：中文帮助、角色与独立素材、模型能力、直接连接、缓存命中和失效、并发及待核实保护。")


if __name__ == "__main__":
    main()
