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
    ("toddler", "幼儿。圆脸、短肢和幼儿体态，黄色上衣、蓝色背带裤。"),
    ("preschool", "学龄前。脸颊圆润，肩窄，身体比幼儿修长，穿橙色圆领卫衣。"),
    ("primary-lower", "小学低年级。童颜，躯干和腿比学龄前稍长，穿浅蓝夹克与深蓝裤。"),
    ("primary-upper", "小学高年级，11 岁。保留约 7～8 岁的童稚眉眼及 11 岁体态，穿蓝白运动上衣。"),
    ("junior-high", "初中。肩颈和腿开始拉长，脸颊仍圆润，穿青绿色夹克。"),
    ("senior-high", "高中。肩颈进一步长开，腿部修长，脸仍柔和，穿酒红夹克。"),
    ("university", "大学。成年身量，清秀童颜，穿深蓝外套与灰色内搭。"),
    ("adult", "成年。与大学阶段同高，肩颈骨架更成熟，眉眼柔和，穿橄榄绿开衫。"),
)
TITLE = "在童年的乐园里相遇"
PICTURE = """画一张约 2.6:1 的高清横向绘本长卷《在童年的乐园里相遇》。八个小乐是同一个人不同时期的模样，每个阶段出现一次。用相同的黑色短发、微翘的发梢和眉眼延续身份，用骨架、四肢、面容与衣着区分年龄。参考原画中的衣色方便辨认，动作和随身物品由下文的故事决定。

取同一座儿童乐园的宽视野。低篱笆从树荫里伸出来，一条弯曲的小径从左边木马旁经过，绕过低滑梯，再通向右边树下的小草坪。八个小乐沿路从幼儿到成年依序展开，聚散随场景，不同年龄的自己可以回头、弯腰或彼此对视。草木、地面接触和午后光影沿同一空间延伸，远近据同一视点。参考儿童乐园中的视觉尺度，站直并处在同一景深时从幼儿约 90 厘米逐渐长高至大学和成年约 175 厘米。学龄前约 110、小学低年级约 120、11 岁主线约 140、初中约 155、高中约 165 厘米。坐姿、蹲姿、鞋底、台阶和远近自然影响画面中的高度，身量和肢体发育仍按各阶段。

左边的幼儿蹲在木马旁，专注地把一只大木陀螺拨转。学龄前小乐稳坐在木马上，双手握木柄、脚踩踏位，前后摇摆时低头咧嘴一笑。低年级小乐在小红摇摇车里转动方向盘，高兴地向滑梯那边望。十一岁的小乐刚滑到低滑道末端，脚跟轻轻碰地，抬眼冲初中的自己笑。初中小乐站在避开滑道落地区的空地上，给高中小乐转一只指尖陀螺看。高中小乐侧身屈肘，把悠悠球沿左侧空处放下，微微歪头认真看绳线。小径右端草坪上，大学小乐侧身踏出一步，把一只柔软的彩球抛给更右边的成年小乐。成年小乐两膝微屈，迎着飞来的同一只球抬手接，两人对视着笑。草坪球路远离木马、摇摇车和滑梯的活动范围。木马、摇摇车和滑梯按适龄使用画清支撑与接触。十一岁小乐的蓝白上衣胸口保持净色，左腕在自然可见时戴深蓝儿童表。

用不透明水粉色块、柔软边缘和可见纸纹画出暖阳与树影。让手势、表情和目光把相邻的游玩连起来。左端最小的小乐专注盯着小木陀螺，右端长大的两个小乐用一颗彩球接续这份玩心。各人轮廓和神情清楚，树荫和路径留出空间。交一幅连续完整的插画，画面不加文字、标题、分格线或拼贴边框。"""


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
    first_board = 2 if args.source else 1
    guide = "身份参考来自两张图板，每张均从左到右排列：" + " ".join(
        f"输入图 {first_board + index // 4} 第 {index % 4 + 1} 格：{description}"
        for index, (_, description) in enumerate(AGES)
    ) + " 图板用于辨认各年龄身份和水粉风格，人物在乐园里的相对高度按同场比例。"
    source = None
    if args.source:
        source = original_png(args.source.read_bytes())
        left, top, right, bottom = args.region
        if not (0 <= left < right <= source.width and 0 <= top < bottom <= source.height
                and right - left >= 128 and bottom - top >= 128):
            raise ValueError("局修框须在原画内部且宽高各至少 128 像素。")
        inputs.insert(0, ("existing-scene-crop.png", png_bytes(source.crop(args.region))))
        prompt = ("第一张是长卷现有局部，按原画裁切比例和视角返回这块画面，保持四周构图、"
                  "光线、色彩和接缝。输入图 2、3 是年龄阶段参考板。" + guide + "具体只修：" + args.note)
    else:
        prompt = guide + "\n\n" + PICTURE

    evidence = {
        "title": TITLE, "model": MODEL, "provider": "kimiarena", "prompt": prompt,
        "size": "auto", "quality": "high", "output_format": "png", "n": 1, "key_env": args.key_env,
        "references": references, "inputs": {name: sha256(data).hexdigest() for name, data in inputs},
        "program_sha256": sha256(Path(__file__).read_text(encoding="utf-8").encode("utf-8")).hexdigest(),
        "status": "prepared",
    }
    if source:
        evidence["region"] = args.region
        evidence["source_sha256"] = sha256(args.source.read_bytes()).hexdigest()
    if args.render:
        reviewed = json.loads(args.reviewed_plan.read_text(encoding="utf-8"))
        if reviewed != evidence:
            raise ValueError("程序、完整提示词或参考图与同版审查记录不一致。")

    out = args.output_dir
    out.mkdir(exist_ok=False)
    for name, data in inputs:
        (out / name).write_bytes(data)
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
    parser.add_argument("--reviewed-plan", type=Path, help="带完整提示词和参考图摘要的同版审查记录")
    parser.add_argument("--source", type=Path, help="局部精修时使用的完整长卷 PNG")
    parser.add_argument("--region", nargs=4, type=int, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    parser.add_argument("--note", help="指明局部需要修改的画面细节")
    args = parser.parse_args()
    if args.render and not args.reviewed_plan:
        parser.error("正式生图须传入已完成双审的 --reviewed-plan。")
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
