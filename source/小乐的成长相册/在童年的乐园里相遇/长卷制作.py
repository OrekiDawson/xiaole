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
FACE_BOXES = ((445, 90, 1145, 790), (454, 55, 1154, 755),
              (440, 45, 1140, 745), (448, 40, 1148, 740))
VENUE = Path("source/小乐常去的室内游乐中心")
LOW_AGE_ROOM = VENUE / "一楼的电玩世界/一楼低龄摇摇车区取景.png"
FLOORS = (VENUE / "游乐中心的全貌/一楼电玩世界平面图.png",
          VENUE / "游乐中心的全貌/二楼快乐天地平面图.png")
WATCH = Path("source/儿童手表/儿童手表独立道具原画.png")
CLASSIC_RIDE = Path("source/摇摇车/汽车款生成记录/汽车摇摇车空座-03.png")
IMAGE_FILES = ("venue-and-watch.png", "eight-identity-portraits.png", "four-older-faces.png", "two-floor-layout.png")
SETTINGS = {"model": MODEL, "size": "auto", "quality": "high", "output_format": "png", "n": 1}
PICTURE = """画一张尽量接近 2.45:1 的高清横向室内绘本长卷《在童年的乐园里相遇》。八个小乐是同一个人不同时期的模样，八个阶段各有一次出场，各自真心在玩。用相同的黑色短发、微翘发梢和眉眼延续身份，用面颊、肩颈、四肢和体态区分年龄。初中、高中、大学、成年四人仍有各自原画里柔和的童颜，笑容自然，动作随体态成长。十一岁小乐在画幅中部稍前，表情明亮，清楚看得见他怎样握绳、迈步，是全幅焦点。

在小乐常去的双层综合室内游乐中心，从中央挑空西北侧的二楼护栏附近斜向东南看。画幅把相连的两层室内空间收进同一幅水粉画：楼下是电玩城南前厅的摇摇车，楼上是有围护的网桥、软包攀爬和摇摆体验。近处网桥和相邻通道的视线清楚，透过挑空看见楼下邻近区位，真实保留栏杆、楼板、出入口和遮挡，画成连续透视。正南公共扶梯及入口、跨层筒滑梯的独立落地区维持实际落位。取景只裁入与动作相关的设施。两层通过栏杆线、灯光和目光呼应，人物大小依透视和距离。

楼下南前厅东侧，幼儿小乐稳坐低龄小黄鸭摇摇车，双手扶住把手，笑着感觉车身轻轻前后摇。空着的红色小火车在小鸭东侧，两个车座都朝南，沿同一面暖色软装墙。前厅西侧普通儿童款区，学龄前小乐坐进适合他身量的经典小红汽车摇摇车，握着方向盘，期待地向前看。保留正式款的造型、配色、固定底座与上下车位置，画清踏位、座位和扶握。幼儿款的低踏步与小座舱只给适体型的幼儿。

二楼挑空东侧围护内，十一岁小乐在低段网桥迈步，右手握绳，转头露出自然的大笑。小学低年级的自己在网桥起段抓住另一个绳结，脚踩稳，抬头回笑。西北攀爬区的初中小乐攀在较低的软包攀爬面上，高中小乐踩住相邻的较高脚点、侧身沿固定绳网向上，两人边爬边交流。北侧摇摆区的大学小乐与成年小乐同玩适合成人尺度的双人低摇摆平台，各站稳一侧的防滑踏面并握独立把手，屈膝互相配合重心，一人专注地笑，一人正开心地回应。设施旁留活动余量和通行区，各小组由动作和目光构成连续故事。

依次参照儿童乐园里 90、110、120、140、155、165、175、175 厘米的同场站立视觉尺度。坐蹲、楼层高差、攀爬点和取景远近改变画面中的表观高度。服装颜色沿各阶段原画取辨识特征，动作和随身物品由本场故事决定。十一岁蓝白运动上衣胸口保持净色，左腕自然可见时戴正式深蓝儿童表；其他阶段沿各自原画。透过温暖室内灯光画出软包地垫、磨砂塑料、绳网与半透护围，水粉色块与柔软纸纹贯穿两层。交一幅完整的故事插画，画里不加标题、说明字、图板网格或分栏线。"""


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


def read_image(path):
    data = (ROOT / path).read_bytes()
    return data, {"path": str(path.as_posix()), "sha256": sha256(data).hexdigest()}


def identity_boards():
    project = json.loads((ROOT / "tools/image-cli/project.json").read_text(encoding="utf-8"))
    portraits, references = [], []
    for stage, description in AGES:
        identity = project["age_stages"][stage]["identity"]
        data, reference = read_image(Path(identity["path"]))
        if not identity["accepted"] or reference["sha256"] != identity["sha256"]:
            raise ValueError(f"阶段 {stage} 须使用与正式登记一致的原画。")
        portraits.append(original_png(data).convert("RGB"))
        references.append({**reference, "stage": stage, "description": description})
    if len({row["sha256"] for row in references}) != 8:
        raise ValueError("八阶段须各用一张不同的正式原画。")

    bodies = Image.new("RGB", (1856, 1408), "#f4ecdf")
    for index, portrait in enumerate(portraits):
        tile = ImageOps.contain(portrait, (448, 672), Image.Resampling.LANCZOS)
        x = (index % 4) * 464 + (464 - tile.width) // 2
        y = (index // 4) * 704 + (704 - tile.height) // 2
        bodies.paste(tile, (x, y))

    faces = Image.new("RGB", (1440, 1440), "#f4ecdf")
    crops = []
    for index, (portrait, box) in enumerate(zip(portraits[4:], FACE_BOXES, strict=True)):
        if portrait.width < box[2] or portrait.height < box[3]:
            raise ValueError("面部裁切超出已确认原画。")
        crop = portrait.crop(box)
        faces.paste(crop, (10 + (index % 2) * 720, 10 + (index // 2) * 720))
        crops.append((f"{AGES[index + 4][0]}-face.png", png_bytes(crop), list(box)))
    return png_bytes(bodies), png_bytes(faces), references, crops


def scene_inputs():
    room, room_ref = read_image(LOW_AGE_ROOM)
    watch, watch_ref = read_image(WATCH)
    car, car_ref = read_image(CLASSIC_RIDE)
    board = Image.new("RGB", (1968, 800), "#f4ecdf")
    for data, x, y, width, height in ((room, 0, 0, 1472, 800), (car, 1472, 0, 496, 400),
                                      (watch, 1472, 400, 496, 400)):
        tile = ImageOps.contain(original_png(data).convert("RGB"), (width - 16, height - 16), Image.Resampling.LANCZOS)
        board.paste(tile, (x + (width - tile.width) // 2, y + (height - tile.height) // 2))
    plans = []
    sources = [room_ref, car_ref, watch_ref]
    for path in FLOORS:
        data, reference = read_image(path)
        plans.append(original_png(data).convert("RGB"))
        sources.append(reference)
    plan_board = Image.new("RGB", (sum(im.width for im in plans) + 16, max(im.height for im in plans)), "#f4ecdf")
    plan_board.paste(plans[0], (0, 0))
    plan_board.paste(plans[1], (plans[0].width + 16, 0))
    return png_bytes(board), png_bytes(plan_board), sources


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


def request_png(base_url, key, inputs, parameters):
    from openai import DefaultHttpxClient, OpenAI

    files = [(name, data, "image/png") for name, data in inputs]
    with OpenAI(base_url=base_url, api_key=key, max_retries=0, timeout=175.0,
                http_client=DefaultHttpxClient(follow_redirects=False)) as client:
        response = client.images.edit(image=files, **parameters)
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


def file_sha(path):
    return sha256(path.read_bytes()).hexdigest()


def program_sha():
    return sha256(Path(__file__).read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def write_json(path, record):
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prepare(args):
    bodies, faces, refs, crops = identity_boards()
    venue, floor, venue_refs = scene_inputs()
    originals = None
    offset = 0
    if args.source:
        originals = args.source.read_bytes()
        source = original_png(originals)
        left, top, right, bottom = args.region
        if not (0 <= left < right <= source.width and 0 <= top < bottom <= source.height
                and right - left >= 128 and bottom - top >= 128):
            raise ValueError("局修框须在整幅长卷内，宽高各至少 128 像素。")
        offset = 1
        images = [("existing-scene-crop.png", png_bytes(source.crop(args.region))),
                  (IMAGE_FILES[1], bodies), (IMAGE_FILES[2], faces), (IMAGE_FILES[0], venue)]
    else:
        images = list(zip(IMAGE_FILES, (venue, bodies, faces, floor), strict=True))

    roster = " ".join(f"第 {index // 4 + 1} 行第 {index % 4 + 1} 格：{description}"
                      for index, (_, description) in enumerate(AGES))
    guide = (f"输入图 {2 + offset} 是八阶段全身图板，按两行从左到右读。{roster} "
             f"输入图 {3 + offset} 是原画高分辨率面部裁切，上排初中、高中，下排大学、成年。"
             "全身和面部图板仅供身份、年龄与服装参考，人物的动作、地点和布局按故事绘制。")
    if originals:
        prompt = ("输入图 1 是现有长卷的局部。沿原画裁切宽高比与视角返回同一块画面，"
                  "保持边缘、光照、颜料质感及其余人物。当前只修：" + args.note + "\n\n" + guide)
    else:
        prompt = ("输入图 1 左为同场一楼低龄区的水粉取景与两台固定小车，右上为经典红车结构，右下为儿童手表。"
                  "输入图 4 是两层共用坐标的固定平面，左一楼、右二楼。" + guide + "\n\n" + PICTURE)

    out = args.output_dir
    out.mkdir(exist_ok=False)
    for name, data in images:
        (out / name).write_bytes(data)
    for name, data, _ in crops:
        (out / name).write_bytes(data)
    plan = {
        "title": TITLE, "provider": "kimiarena", "base_url": channel(), "key_env": args.key_env,
        "program_sha256": program_sha(), "request": {**SETTINGS, "prompt": prompt},
        "references": refs, "venue_references": venue_refs,
        "face_crops": [{"file": name, "box": box, "sha256": sha256(data).hexdigest()} for name, data, box in crops],
        "uploads": [{"file": name, "sha256": sha256(data).hexdigest()} for name, data in images],
    }
    if originals:
        name = "已审长卷原件.png"
        (out / name).write_bytes(originals)
        plan["refinement"] = {"region": args.region, "source": name, "sha256": sha256(originals).hexdigest()}
    write_json(out / "同版请求.json", plan)
    (out / "完整提示词.txt").write_text(prompt + "\n", encoding="utf-8")


def checked_file(directory, item, *, key="file"):
    name = item[key]
    if Path(name).name != name:
        raise ValueError("送审文件必须与请求同目录。")
    data = (directory / name).read_bytes()
    if sha256(data).hexdigest() != item["sha256"]:
        raise ValueError(f"送审文件 {name} 的摘要不一致。")
    return name, data


def render(args):
    plan_path = args.reviewed_plan
    if file_sha(plan_path) != args.approved_sha256:
        raise ValueError("本地请求与作者确认的请求摘要不一致。")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    parameters = plan["request"]
    if ({key: value for key, value in parameters.items() if key != "prompt"} != SETTINGS
            or plan["provider"] != "kimiarena" or plan["base_url"] != channel()
            or plan["program_sha256"] != program_sha()):
        raise ValueError("请求配置、现有渠道或程序与同版审查记录不一致。")
    if plan["key_env"] not in ("DSH_TUI_CODEX_CHANNEL_TOKEN", "KIMIARENA_API_KEY"):
        raise ValueError("确认请求须使用现有渠道凭据环境变量。")
    key = os.getenv(plan["key_env"])
    if not key:
        raise ValueError(f"当前进程未载入 {plan['key_env']}。")
    directory = plan_path.parent
    inputs = [checked_file(directory, item) for item in plan["uploads"]]
    refinement = plan.get("refinement")
    expected = ("existing-scene-crop.png", IMAGE_FILES[1], IMAGE_FILES[2], IMAGE_FILES[0]) if refinement else IMAGE_FILES
    if tuple(name for name, _ in inputs) != expected:
        raise ValueError("实际上传参考的数量、名称或次序与专项配置不同。")
    source = None if refinement is None else original_png(checked_file(directory, refinement, key="source")[1])

    out = args.output_dir
    out.mkdir(exist_ok=False)
    receipt = {"reviewed_plan_sha256": args.approved_sha256, "status": "submitted"}
    receipt_path = out / "制作回执.json"
    write_json(receipt_path, receipt)
    data, request_id = request_png(plan["base_url"], key, inputs, parameters)
    raw = original_png(data)
    name = "局部回图.png" if source else TITLE + ".png"
    (out / name).write_bytes(data)
    receipt.update(status="returned", request_id=request_id, width=raw.width, height=raw.height,
                   aspect_ratio=round(raw.width / raw.height, 3), output=name, output_sha256=sha256(data).hexdigest())
    write_json(receipt_path, receipt)
    if source:
        result = integrate_region(source, refinement["region"], raw)
        (out / (TITLE + ".png")).write_bytes(result)
        receipt["composite_sha256"] = sha256(result).hexdigest()
        write_json(receipt_path, receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path, help="新建的专项暂存目录")
    parser.add_argument("--render", action="store_true", help="程序同版双审通过后，实际调用一次 GPT Image")
    parser.add_argument("--key-env", choices=("DSH_TUI_CODEX_CHANNEL_TOKEN", "KIMIARENA_API_KEY"),
                        default="DSH_TUI_CODEX_CHANNEL_TOKEN", help="现有渠道的凭据环境变量名")
    parser.add_argument("--reviewed-plan", type=Path, help="带完整提示词和参考图摘要的同版审查记录")
    parser.add_argument("--approved-sha256", help="两机同版审查并由作者确认的请求文件摘要")
    parser.add_argument("--source", type=Path, help="局部精修时使用的完整长卷 PNG")
    parser.add_argument("--region", nargs=4, type=int, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    parser.add_argument("--note", help="指明局部需要修改的画面细节")
    args = parser.parse_args()
    if args.render and not (args.reviewed_plan and args.approved_sha256):
        parser.error("正式生图须传入作者确认的 --reviewed-plan 和 --approved-sha256。")
    if args.render and any((args.source, args.region, args.note)):
        parser.error("正式调用只读取固定请求；局修参数须在准备阶段写入请求。")
    if any((args.source, args.region, args.note)) and not all((args.source, args.region, args.note)):
        parser.error("局部精修须同时指定 --source、--region 和 --note。")
    try:
        (render if args.render else prepare)(args)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"制作未完成：{exc}\n")
    except Exception as exc:
        parser.exit(1, f"制作未完成（{type(exc).__name__}）。请查看暂存记录及渠道回执。\n")


if __name__ == "__main__":
    main()
