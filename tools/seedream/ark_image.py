"""使用用户配置的方舟凭据，每次最多生成一张静态审阅稿。"""

import argparse
import base64
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import struct
import sys
from urllib.parse import urlsplit

MODEL = "doubao-seedream-5-5-261028"
KIMIARENA_MODEL = "gpt-image-2"
KIMIARENA_CHANNELS = Path(".dsh-go/agents/backends/codex/channels.json")
HOST = "ark.cn-beijing.volces.com"
BASE = f"https://{HOST}/api/v3"
BASELINE_ID = "HEAD-ARK55-01"
BASELINE_PATH = Path("assets/design/baselines/HEAD-ARK55-01/seedream55-xiaojingtong-proof.png")
BASELINE_SHA256 = "1c9c83eef06ef14d4778a8e1a569cda77b7f15465be7ba46ea50dc51e97fbeeb"
ROLE_LABELS = {"edit": "局部编辑目标", "prop": "道具结构参考", "device": "真实设备参考", "pose": "姿态与构图参考"}
MAX_REFERENCES = 4  # 项目执行上限；包含正式身份基准。


class SafeError(Exception):
    pass


def configured_key():
    # 旧会话不一定继承用户刚设置的变量；直接读取本用户这一项，不重启任何成员。
    key = None
    if os.name == "nt":
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as env:
                key, _ = winreg.QueryValueEx(env, "ARK_API_KEY")
        except FileNotFoundError:
            pass
    if key is None:
        key = os.environ.get("ARK_API_KEY")
    if key is None:
        raise SafeError("未找到 ARK_API_KEY；请在本机设置，不要在对话中粘贴密钥。")
    if not isinstance(key, str) or not re.fullmatch(r"[!-~]{8,512}", key):
        raise SafeError("ARK_API_KEY 的格式无效，不尝试其他凭据。")
    return key


def reference(path, role, repo_root):
    limit = 10 * 1024 * 1024
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise SafeError("参考图超过 10 MiB。")
    if data.startswith(bytes.fromhex("89504e470d0a1a0a")):
        mime = "png"
    elif data.startswith(bytes.fromhex("ffd8ff")):
        mime = "jpeg"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        mime = "webp"
    else:
        raise SafeError("参考图必须是 PNG、JPEG 或 WebP。")
    resolved = path.resolve()
    locator = {"filename": resolved.name}
    if resolved.is_relative_to(repo_root):
        locator["repo_path"] = resolved.relative_to(repo_root).as_posix()
    record = {"role": role, **locator, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
    return f"data:image/{mime};base64," + base64.b64encode(data).decode("ascii"), record


def project_root():
    # 同时支持当前桌面工作区，以及正式归档到 tools/seedream 后的路径。
    root = Path(__file__).resolve().parents[2]
    return root / "deepy-boy-companion" if (root / "deepy-boy-companion").is_dir() else root


def output_dir(repo_root):
    script_root = Path(__file__).resolve().parents[2]
    if script_root == repo_root:
        return repo_root / "tmp" / "seedream"
    return Path(__file__).resolve().parent.parent / "concepts" / "ark"


def parse_reference(spec):
    role, separator, raw_path = spec.partition("=")
    if not separator or role not in ROLE_LABELS or not raw_path:
        raise argparse.ArgumentTypeError("参考图格式：edit=文件、prop=文件、device=文件或 pose=文件。")
    return role, Path(raw_path)


def prepare(scope, prompt, refs, repo_root, provider="ark", quality="low"):
    has_character = scope == "character"
    if not prompt:
        raise SafeError("提示词不能为空。")
    if len(refs) + int(has_character) > MAX_REFERENCES:
        raise SafeError("每次最多四张参考图，角色请求的上限含正式原画。")
    if sum(role == "edit" for role, _ in refs) > 1:
        raise SafeError("每次只允许指定一张局部编辑目标。")
    if has_character and not all(re.search(rf"(?m)^[ \t]*{label}[ \t]*[：:][ \t]*\S", prompt) for label in ("改动", "保留")):
        raise SafeError("角色提示词请分别写明‘改动：…’和‘保留：…’。")

    refs = list(refs)
    kimi = provider == "kimiarena"
    if kimi and not any(role == "edit" for role, _ in refs):
        raise SafeError("KimiArena 精修必须指定一张 edit= 编辑目标。")
    if kimi and has_character and not any(role == "prop" for role, _ in refs):
        raise SafeError("角色精修必须同时提交 prop= 道具设计参考。")
    if has_character:
        baseline = repo_root / BASELINE_PATH
        if not baseline.is_file():
            raise SafeError("缺少正式高清原画 HEAD-ARK55-01；不回退为纯文生图。")
        refs.insert(0, ("identity", baseline))
    if kimi:
        refs.sort(key=lambda item: item[0] != "edit")
    data_urls, records = [], []
    seen = set()
    for role, path in refs:
        data_url, record = reference(path, role, repo_root)
        digest = record["sha256"]
        if role == "identity":
            if digest != BASELINE_SHA256:
                raise SafeError("正式高清原画校验值不符；停止生成。")
            record["asset_id"] = "CH-PROP-ARK-55-01"
            record["baseline_id"] = BASELINE_ID
        elif digest == BASELINE_SHA256:
            raise SafeError("正式角色原画由角色模式自动添加；独立素材模式不得引用正式角色原画。")
        if digest in seen:
            raise SafeError("参考图内容重复；移除重复图后再提交。")
        seen.add(digest)
        data_urls.append(data_url)
        records.append(record)

    guide = []
    for i, item in enumerate(records, 1):
        role = item["role"]
        label = "唯一正式角色身份与绘本画风基准" if role == "identity" else ROLE_LABELS[role]
        guide.append(f"图 {i}：{label}。")
    if has_character:
        identity_index = next(i for i, item in enumerate(records, 1) if item["role"] == "identity")
        guide.append(f"小鲸童的容貌、头部与身体比例及绘本式童稚感只以图 {identity_index} 为准；其他图不得改变角色身份。"
                     "角色实际约 10～11 岁，赤足 145 cm；身体接近 10 岁中国男孩，面部观感约 7～8 岁，"
                     "服饰约 5～7 岁童趣审美并按 145 cm 体型合身。这些设定解释原画，不要求重新定龄或重画。")
    else:
        guide.append("只制作独立道具、背景或其他原创素材；画面中不出现小鲸童，不设计小鲸童容貌。")
    payload = dict(model=MODEL, prompt="\n".join(guide) + "\n\n" + prompt, size="2K",
                   response_format="b64_json", output_format="png")
    if kimi:
        payload.update(model=KIMIARENA_MODEL, size="auto", quality=quality, n=1)
        del payload["response_format"]
    if data_urls:
        payload["image"] = data_urls[0] if len(data_urls) == 1 else data_urls
    return payload, records


def png_dimensions(data):
    if (len(data) < 33 or data[:16] != bytes.fromhex("89504e470d0a1a0a0000000d49484452")
            or data[-12:] != bytes.fromhex("0000000049454e44ae426082")):
        raise SafeError("返回的图片不是完整 PNG；没有保存。")
    w, h = struct.unpack_from(">II", data, 16)
    if not (1 <= w <= 8192 and 1 <= h <= 8192):
        raise SafeError("返回的 PNG 尺寸无效；没有保存。")
    return w, h


def generate(payload, key):
    from arkruntime import Ark
    import httpx

    # 只向指定的官方主机发请求；关闭重定向和计量请求重试。
    with httpx.Client(trust_env=False, follow_redirects=False, timeout=120) as transport:
        with Ark(base_url=BASE, api_key=key, max_retries=0, http_client=transport) as client:
            result = client.images.generate(**payload)
    if len(result.data or []) != 1 or not getattr(result.data[0], "b64_json", None):
        raise SafeError("方舟未返回恰好一张内嵌图片；没有保存，不重发。")
    return base64.b64decode(result.data[0].b64_json, validate=True)


def kimiarena_endpoint(config):
    try:
        rows = json.loads(config.read_text("utf-8-sig"))["channels"]
        matches = [item for item in rows if item["id"] == "kimiarena"]
        if len(matches) != 1:
            raise ValueError
        base = urlsplit(matches[0]["baseUrl"])
        if (base.scheme != "https" or base.netloc != "kimiarena.com" or base.query or base.fragment
                or not re.fullmatch(r"/v[0-9]+/?", base.path)):
            raise ValueError
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        raise SafeError("找不到唯一的现有 KimiArena 渠道，或渠道地址校验失败；不会发送凭据。") from None
    return base.geturl().rstrip("/") + "/images/edits"


def kimiarena_edit(payload, references, endpoint, key, transport=None):
    import httpx

    images = payload["image"]
    if isinstance(images, str):
        images = [images]
    parts = []
    for data_url, ref in zip(images, references, strict=True):
        prefix, encoded = data_url.split(",", 1)
        mime = prefix.removeprefix("data:").removesuffix(";base64")
        parts.append(("image[]", (ref["filename"], base64.b64decode(encoded, validate=True), mime)))
    fields = {k: str(v) for k, v in payload.items() if k != "image"}
    with httpx.Client(transport=transport, trust_env=False, follow_redirects=False, timeout=175) as client:
        response = client.post(endpoint, headers={"Authorization": "Bearer " + key}, data=fields, files=parts)
        if not response.is_success:
            raise SafeError(f"KimiArena 编辑返回 HTTP {response.status_code}。未保存图片，不重试。")
        try:
            data = response.json()["data"]
            if len(data) != 1 or not data[0]["b64_json"]:
                raise ValueError
            return base64.b64decode(data[0]["b64_json"], validate=True)
        except (ValueError, TypeError, KeyError, IndexError):
            raise SafeError("KimiArena 未返回恰好一张内嵌图片；不重试。") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", type=Path, required=True, help="UTF-8 提示词文件")
    parser.add_argument("--name", required=True, help="新文件名，不含路径或扩展名")
    parser.add_argument("--scope", choices=("character", "assets"), required=True,
                        help="character 自动锁定正式原画；assets 只用于不含小鲸童的独立素材")
    parser.add_argument("--reference", type=parse_reference, action="append", default=[],
                        metavar="用途=路径", help="经授权的本地图，可重复：edit、prop、device、pose")
    parser.add_argument("--execute", action="store_true", help="在现有授权额度内提交一次真实请求")
    parser.add_argument("--provider", choices=("ark", "kimiarena"), default="ark")
    parser.add_argument("--quality", choices=("low", "medium", "high"), default="low", help="仅 KimiArena 编辑使用")
    kimi_credentials = parser.add_mutually_exclusive_group()
    kimi_credentials.add_argument("--use-active-kimiarena-channel", action="store_true",
                        help="确认本进程由 KimiArena 渠道启动，并复用该进程注入的渠道凭据")
    kimi_credentials.add_argument("--use-kimiarena-env", action="store_true",
                        help="使用用户配置的 KIMIARENA_API_KEY，沿用现有 KimiArena 渠道地址")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", args.name):
        raise SafeError("输出名只允许字母、数字、短横线和下划线。")
    repo_root = project_root()
    output = output_dir(repo_root)
    out = output / f"{args.name}.png"
    receipt = out.with_suffix(".json")
    attempt = out.with_suffix(".attempt")
    if out.exists() or receipt.exists() or attempt.exists():
        raise SafeError("同名图片或记录已存在；不会覆盖或重复生成。")
    prompt = args.prompt.read_text("utf-8-sig").strip()
    payload, references = prepare(args.scope, prompt, args.reference, repo_root, args.provider, args.quality)
    if not args.execute:
        print(f"离线检查通过：{payload['model']}；模式 {args.scope}；参考图 {len(references)} 张。未提交。")
        return
    output.mkdir(parents=True, exist_ok=True)
    lock = output / ".生成占用"
    try:
        lock.mkdir()
    except FileExistsError:
        raise SafeError("已有生成任务或上次中断尚未确认，不会重复提交。") from None
    try:
        if out.exists() or receipt.exists() or attempt.exists():
            raise SafeError("同名文件已存在；不会重复生成。")
        if args.provider == "kimiarena":
            if not (args.use_active_kimiarena_channel or args.use_kimiarena_env):
                raise SafeError("请明确指定现有渠道注入的凭据或用户配置的 KIMIARENA_API_KEY。")
            endpoint = kimiarena_endpoint(Path.home() / KIMIARENA_CHANNELS)
            key_name = "KIMIARENA_API_KEY" if args.use_kimiarena_env else "DSH_TUI_CODEX_CHANNEL_TOKEN"
            key = os.environ.get(key_name, "")
            if not re.fullmatch(r"[!-~]{8,512}", key):
                raise SafeError("当前进程缺少有效渠道凭据；不会尝试其他凭据。")
            sdk = {"name": "httpx", "version": version("httpx")}
            with attempt.open("x", encoding="utf-8") as marker:
                marker.write("KimiArena 编辑已准备发送；请先核对回执再决定是否重试。\n")
            data = kimiarena_edit(payload, references, endpoint, key)
        else:
            sdk = {"name": "arkruntime", "version": version("arkruntime")}
            data = generate(payload, configured_key())
        w, h = png_dimensions(data)
        tmp = lock / "image.png"
        tmp_receipt = lock / "record.json"
        try:
            with tmp.open("xb") as stream:
                stream.write(data)
            record = {"schema": 1, "created_at_utc": datetime.now(timezone.utc).isoformat(),
                      "scope": args.scope, "sdk": sdk,
                      "request": {k: v for k, v in payload.items() if k != "image"},
                      "references": references,
                      "output": {"filename": out.name, "bytes": len(data), "width": w, "height": h,
                                 "sha256": hashlib.sha256(data).hexdigest()}}
            if args.provider == "kimiarena":
                record.update(provider="KimiArena", endpoint="/images/edits")
            tmp_receipt.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n",
                                   encoding="utf-8", newline="\n")
            # 先落记录；若写图片失败，保留记录阻止同名重发。
            os.link(tmp_receipt, receipt)
            os.link(tmp, out)
            if args.provider == "kimiarena":
                attempt.unlink()
        finally:
            tmp.unlink(missing_ok=True)
            tmp_receipt.unlink(missing_ok=True)
        print(f"已保存 {w}×{h} PNG：{out}；生成记录：{receipt}")
    finally:
        lock.rmdir()


if __name__ == "__main__":
    try:
        main()
    except SafeError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from None
    except Exception as exc:
        status = getattr(exc, "status_code", None)
        body = getattr(exc, "body", None)
        error = body.get("error", body) if isinstance(body, dict) else {}
        code = error.get("code") if isinstance(error, dict) else None
        if not isinstance(code, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.-]{0,63}", code):
            code = "未提供"
        param = error.get("param") if isinstance(error, dict) else None
        allowed = {"model", "prompt", "size", "response_format", "output_format", "image",
                   "stream", "sequential_image_generation", "background"}
        field = param if isinstance(param, str) and param in allowed else "未提供"
        print(f"未完成：{type(exc).__name__}；HTTP={status or '无'}；错误码={code}；参数={field}。不会自动重试。", file=sys.stderr)
        raise SystemExit(1) from None
