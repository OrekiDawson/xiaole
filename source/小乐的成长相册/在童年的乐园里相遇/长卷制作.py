"""《在童年的乐园里相遇》单幅专项。默认只在本地准备参考与画面提示。"""

import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit

from PIL import Image, ImageDraw, ImageFilter, ImageOps, PngImagePlugin

ROOT = Path(__file__).resolve().parents[3]
CHANNELS = Path.home() / ".dsh-go/agents/backends/codex/channels.json"
MODEL = "gpt-image-2"
AGES = (
    ("toddler", "幼儿，90 厘米，黄色上衣和蓝背带裤"),
    ("preschool", "学龄前，110 厘米，橘色卫衣"),
    ("primary-lower", "小学低年级，125 厘米，浅蓝夹克"),
    ("primary-upper", "小学高年级，145 厘米，主线 11 岁，蓝白外套"),
    ("junior-high", "初中，160 厘米，青绿夹克"),
    ("senior-high", "高中，170 厘米，酒红夹克"),
    ("university", "大学，175 厘米，深蓝外套"),
    ("adult", "成年，175 厘米，橄榄绿开衫"),
)
TITLE = "在童年的乐园里相遇"
PICTURE = """画一张约 2.6:1 的高清横向水粉绘本长卷《在童年的乐园里相遇》。
同一座适龄儿童乐园、同一午后、同一连续地面和透视。暖阳穿过树荫，低篱笆与弯曲小径贯穿，
草木、树影、纸纹和水粉笔触连成一个有前后景的空间。画面留有呼吸，颜色温润清亮。
画面从左至右出现恰好八个小乐：幼儿蹲着伸手拨木陀螺，学龄前小乐坐稳木马握住扶手；
小学低年级在小红摇摇车里握方向盘，十一岁的小乐刚从有护栏的低滑梯下来，回头笑；
初中小乐侧着身绕起悠悠球线，回望十一岁的自己；高中小乐沿同一条路走来，摊手示意；
大学小乐坐在长椅边低头翻一本旧绘本，成年小乐站在椅旁弯腰，小心接住他递来的乐园门票。
动作、表情、视线和接触自然，八人可分组互动，姿态有起伏，轮廓与五官仍容易分辨。
以同场地透视表现成长差别，小学生保留童稚面容，大学与成年同高并有相近但可辨的成熟体态。
延续各阶段发型、呆毛、眉眼、轮廓及代表衣色；十一岁上衣胸口用同色净布，左腕露出时戴正式深蓝儿童表。
大孩子和成人使用适合自己体型的地面空间、玩具或座椅。完成一张连贯长卷，
没有拼贴边框、分栏、序号、标签、标题字、额外人物、原画站姿陈列或重复人物。"""


def png_bytes(image, **options):
    buffer = BytesIO()
    image.save(buffer, format="PNG", **options)
    return buffer.getvalue()


def original_png(data):
    with Image.open(BytesIO(data)) as image:
        if image.format != "PNG":
            raise ValueError("输入和回图须使用完整 PNG。")
        image.load()
        return image.copy()


def identity_boards():
    project = json.loads((ROOT / "tools/image-cli/project.json").read_text(encoding="utf-8"))
    stages = project["age_stages"]
    portraits, references = [], []
    for stage, description in AGES:
        identity = stages[stage]["identity"]
        file = ROOT / identity["path"]
        data = file.read_bytes()
        digest = sha256(data).hexdigest()
        if not identity["accepted"] or digest != identity["sha256"]:
            raise ValueError(f"阶段 {stage} 须使用与正式登记一致的原画。")
        portraits.append(original_png(data).convert("RGB"))
        references.append({"stage": stage, "description": description, "path": identity["path"], "sha256": digest})
    if len({row["sha256"] for row in references}) != 8:
        raise ValueError("八阶段须各用一张不同的正式原画。")

    boards = []
    for offset in (0, 4):
        board = Image.new("RGB", (4 * 464, 704), "#f4ecdf")
        for index, portrait in enumerate(portraits[offset:offset + 4]):
            tile = ImageOps.contain(portrait, (448, 672), Image.Resampling.LANCZOS)
            board.paste(tile, (index * 464 + (464 - tile.width) // 2, (704 - tile.height) // 2))
        boards.append(png_bytes(board))
    return boards, references


def channel():
    rows = json.loads(CHANNELS.read_text(encoding="utf-8-sig"))["channels"]
    matches = [item["baseUrl"] for item in rows if item["id"] == "kimiarena"]
    if len(matches) != 1:
        raise ValueError("现有 KimiArena 渠道配置须唯一。")
    base = urlsplit(matches[0])
    if (base.scheme != "https" or base.netloc != "kimiarena.com" or base.query or base.fragment
            or not re.fullmatch(r"/v[0-9]+/?", base.path)):
        raise ValueError("现有 KimiArena 渠道地址不符合项目配置。")
    return base.geturl().rstrip("/")


def request_png(base_url, key, inputs, prompt):
    from openai import DefaultHttpxClient, OpenAI

    files = [(name, data, "image/png") for name, data in inputs]
    with OpenAI(base_url=base_url, api_key=key, max_retries=0, timeout=175.0,
                http_client=DefaultHttpxClient(follow_redirects=False)) as client:
        response = client.images.edit(model=MODEL, image=files, prompt=prompt, size="auto",
                                      quality="high", output_format="png", n=1)
    if len(response.data or []) != 1 or not response.data[0].b64_json:
        raise ValueError("渠道没有返回一张内嵌 PNG。")
    return base64.b64decode(response.data[0].b64_json, validate=True), response._request_id


def box_mask(size):
    width, height = size
    edge = max(4, round(min(size) * 0.045))
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).rectangle((edge, edge, width - edge - 1, height - edge - 1), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(edge / 3))
    # The very edge of the crop is always inherited from the source painting.
    ImageDraw.Draw(mask).rectangle((0, 0, width - 1, height - 1), outline=0)
    return mask


def integrate_region(base, box, edited):
    crop = base.crop(box).convert("RGB")
    if abs(edited.width / edited.height / (crop.width / crop.height) - 1) > 0.03:
        raise ValueError("局部回图的宽高比与送审裁切不符，已保留原始回图供判断。")
    replacement = edited.convert("RGB").resize(crop.size, Image.Resampling.LANCZOS)
    result = base.convert("RGB")
    result.paste(Image.composite(replacement, crop, box_mask(crop.size)), box[:2])
    text = PngImagePlugin.PngInfo()
    for im in (base, edited):
        for name, value in im.info.items():
            if isinstance(value, str):
                text.add_itxt(name, value)
    options = {name: base.info[name] for name in ("icc_profile", "dpi", "exif") if name in base.info}
    return png_bytes(result, pnginfo=text, **options)


def run(args):
    boards, references = identity_boards()
    inputs = [("childhood-anchors.png", boards[0]), ("later-anchors.png", boards[1])]
    guide = "两张身份参考板都按从左到右排列。" + "；".join(
        f"第{index // 4 + 1}板第{index % 4 + 1}格：{description}"
        for index, (_, description) in enumerate(AGES)
    ) + "。参考板仅作人物身份和画风依据。"
    source = None
    if args.source:
        source = original_png(args.source.read_bytes())
        left, top, right, bottom = args.region
        if not (0 <= left < right <= source.width and 0 <= top < bottom <= source.height
                and right - left >= 128 and bottom - top >= 128):
            raise ValueError("局修框须在原画内部且宽高各至少 128 像素。")
        inputs.insert(0, ("existing-scene-crop.png", png_bytes(source.crop(args.region))))
        prompt = ("第一张是长卷现有局部，按原画裁切比例和视角返回这块画面，保持四周构图、"
                  "光线、色彩和接缝。第二、三张分别是下面说的第一、二张身份参考板。" + guide + "具体只修：" + args.note)
    else:
        prompt = guide + "\n\n" + PICTURE

    out = args.output_dir
    out.mkdir(exist_ok=False)
    for name, data in inputs:
        (out / name).write_bytes(data)
    evidence = {
        "title": TITLE, "model": MODEL, "provider": "kimiarena", "prompt": prompt,
        "size": "auto", "quality": "high", "references": references,
        "inputs": {name: sha256(data).hexdigest() for name, data in inputs},
    }
    if source:
        evidence["region"] = args.region
        evidence["source_sha256"] = sha256(args.source.read_bytes()).hexdigest()
    evidence["status"] = "prepared"
    receipt = out / "制作记录.json"

    def record():
        receipt.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    record()
    if not args.render:
        return
    endpoint = channel()
    key = os.getenv(args.key_env)
    if not key:
        raise ValueError(f"当前进程未载入 {args.key_env}。")
    evidence["status"] = "submitted"
    record()
    data, request_id = request_png(endpoint, key, inputs, prompt)
    raw = original_png(data)
    name = "局部回图.png" if source else TITLE + ".png"
    (out / name).write_bytes(data)
    evidence.update(status="returned", request_id=request_id, width=raw.width, height=raw.height,
                    aspect_ratio=round(raw.width / raw.height, 3), output=name, output_sha256=sha256(data).hexdigest())
    record()
    if source:
        finished = integrate_region(source, args.region, raw)
        (out / (TITLE + ".png")).write_bytes(finished)
        evidence["composite_sha256"] = sha256(finished).hexdigest()
        record()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path, help="新建的专项暂存目录")
    parser.add_argument("--render", action="store_true", help="程序同版双审通过后，实际调用一次 GPT Image")
    parser.add_argument("--key-env", choices=("DSH_TUI_CODEX_CHANNEL_TOKEN", "KIMIARENA_API_KEY"),
                        default="DSH_TUI_CODEX_CHANNEL_TOKEN", help="现有渠道的凭据环境变量名")
    parser.add_argument("--source", type=Path, help="局部精修时使用的完整长卷 PNG")
    parser.add_argument("--region", nargs=4, type=int, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    parser.add_argument("--note", help="指明局部需要修改的画面细节")
    args = parser.parse_args()
    if any((args.source, args.region, args.note)) and not all((args.source, args.region, args.note)):
        parser.error("局部精修须同时指定 --source、--region 和 --note。")
    try:
        run(args)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"制作未完成：{exc}\n")
    except Exception as exc:
        parser.exit(1, f"制作未完成（{type(exc).__name__}）。请查看暂存记录及渠道回执。\n")


if __name__ == "__main__":
    main()
