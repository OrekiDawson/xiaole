"""《在童年的乐园里相遇》单幅专项。默认只在本地准备参考与画面提示。"""

import argparse
import base64
from hashlib import sha256
from io import BytesIO
import importlib.util
import json
import os
from pathlib import Path
import selectors
import shutil
import subprocess
import sys
import time

from PIL import Image, ImageDraw, ImageFilter, ImageOps, PngImagePlugin

PROGRAM_DIR = Path(__file__).resolve().parent
APP_SERVER = os.environ.get("XIAOLE_CODEX_CLI") or shutil.which("codex") or "codex"
PROVIDER = "kimiarena"
ENDPOINT = "/images/edits"
DEFAULT_MODEL = "gpt-image-2"
SUNBURST_MODEL = "gpt-image-2.6-sunburst"
COMPLEXITIES = ("none", "low", "medium", "high")
ADAPTER = Path("tools/seedream/ark_image.py")
AGES = (
    ("toddler", "幼儿。圆脸、短肢和幼儿体态，参考 1～3 岁男童穿搭，黄色上衣、蓝色背带裤。"),
    ("preschool", "学龄前。脸颊圆润，肩窄，身体比幼儿修长，参考 3～5 岁男童穿搭，穿橙色圆领卫衣。"),
    ("primary-lower", "小学低年级。童颜，躯干和腿比学龄前稍长，参考 4～6 岁男童穿搭，穿浅蓝夹克与深蓝裤。"),
    ("primary-upper", "小学高年级，11 岁。保留约 7～8 岁的童稚眉眼及 11 岁体态，在黄色滑道穿正式 W25 薄荷短袖和墨绿恐龙贴袋背带短裤，保留左腕儿童手表。"),
    ("junior-high", "初中。肩颈和腿开始拉长，脸颊仍圆润。日常衣着参考 6～8 岁男童的童装审美。"),
    ("senior-high", "高中。肩颈进一步长开，腿部修长，脸仍柔和。日常衣着参考 7～9 岁男童的童装审美。"),
    ("university", "大学。成年身量，清秀童颜。日常衣着参考 7～10 岁男童的童装审美，使用成人尺码。"),
    ("adult", "成年。与大学阶段同高，肩颈骨架更成熟，眉眼柔和。沿用作者定稿的黄色积木图案 T 恤、撞色短裤和对应鞋袜，使用成人尺码，衣服上无鲸鱼图案。"),
)
TITLE = "在童年的乐园里相遇"
FACE_BOXES = ((445, 90, 1145, 790), (454, 55, 1154, 755),
              (440, 45, 1140, 745), (448, 40, 1148, 740))
VENUE = Path("source/小乐常去的室内游乐中心")
FIXED_SCENE = VENUE / "固定场景/IC01室内儿童乐园固定场景.png"
PLAY_STRUCTURE = VENUE / "固定场景/快乐天地综合淘气堡固定场景.png"
FLOOR_PLAN = VENUE / "游乐中心的全貌/室内游乐中心单层平面图.png"
STYLE_REFERENCE = Path("到户外去玩/先把脚踩稳.png")
LAYOUT_VERSION = "ic01-3f-single-floor"
BODY_BOARD = "eight-identity-portraits.png"
FACE_BOARD = "four-older-faces.png"
COMBINED_IDENTITY_BOARD = "eight-identity-and-faces.png"
IMAGE_SETTINGS = {"size": "auto", "quality": "high", "output_format": "png", "n": 1}
COMPOSITIONS = {
    "A-入口斜览": "从南侧公共走廊略带斜角向北看入，横向展开场馆。通过机位让不同纵深的座位及游戏动作露出来，保持通道连续，适度把视线引向画面中央附近的十一岁小乐。",
    "B-馆内横览": "从开放门厅内侧略高处向北横览，两区共用同一地平视线。保留电玩设备之间的前、中、后景以及北侧设备，右边露出网桥、滑道和踏桩；十一岁小乐在画面中央附近的黄色滑梯上。",
    "C-高位全景": "从南侧公共走廊作略高的斜视广角，保留共享柜台及闸后换鞋前厅。用透视和通道串起左侧不同纵深的设备岛，右侧软垫、防护网、平台和独立落地区清楚。",
}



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


def read_image(root, path):
    data = (root / path).read_bytes()
    return data, {"path": str(path.as_posix()), "sha256": sha256(data).hexdigest()}


def identity_boards(root):
    project = json.loads((root / "tools/image-cli/project.json").read_text(encoding="utf-8"))
    portraits, references = [], []
    for stage, description in AGES:
        config = project["age_stages"][stage]
        identity = config["identity"]
        data, reference = read_image(root, Path(identity["path"]))
        if not identity["accepted"] or reference["sha256"] != identity["sha256"]:
            raise ValueError(f"阶段 {stage} 须使用与正式登记一致的原画。")
        portraits.append(original_png(data).convert("RGB"))
        references.append({**reference, "stage": stage, "description": description,
                           "barefoot_height": config["barefoot_height"],
                           "ordinary_height": config["ordinary_height"],
                           "children_height": config["children_height"]})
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
    for index, (portrait, reference_box) in enumerate(zip(portraits[4:], FACE_BOXES, strict=True)):
        scale_x, scale_y = portrait.width / 1664, portrait.height / 2496
        box = tuple(round(value * (scale_x if axis % 2 == 0 else scale_y))
                    for axis, value in enumerate(reference_box))
        if portrait.width < box[2] or portrait.height < box[3]:
            raise ValueError("面部裁切超出已确认原画。")
        crop = portrait.crop(box).resize((700, 700), Image.Resampling.LANCZOS)
        faces.paste(crop, (10 + (index % 2) * 720, 10 + (index // 2) * 720))
        crops.append((f"{AGES[index + 4][0]}-face.png", png_bytes(crop), list(box)))
    return png_bytes(bodies), png_bytes(faces), references, crops


def codex_rpc(process, selector, request_id, method, params, notifications):
    payload = json.dumps({"id": request_id, "method": method, "params": params}, ensure_ascii=False)
    process.stdin.write((payload + "\n").encode("utf-8"))
    process.stdin.flush()
    deadline = time.monotonic() + 180.0
    while time.monotonic() < deadline:
        if not selector.select(1.0):
            if process.poll() is not None:
                raise ValueError(f"Codex app-server 在 {method} 回执前退出。")
            continue
        line = process.stdout.readline()
        if not line:
            raise ValueError(f"Codex app-server 在 {method} 回执前关闭连接。")
        message = json.loads(line.decode("utf-8"))
        if message.get("id") == request_id:
            if "error" in message:
                raise ValueError(f"Codex app-server {method} 失败：{message['error'].get('message', '协议错误')}")
            return message.get("result", {})
        if message.get("method"):
            notifications.append(message)
    raise TimeoutError(f"Codex app-server {method} 请求超时。")


def write_receipt(path, receipt):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def session_cleanup(process, selector, thread_id, archive_first):
    notifications = []
    codex_rpc(process, selector, 1, "initialize", {
        "clientInfo": {"name": "xiaole-longscroll", "title": "小乐长卷 Python 专项清理", "version": "1"},
        "capabilities": {}
    }, notifications)
    process.stdin.write(b'{"method":"initialized","params":{}}\n')
    process.stdin.flush()
    if archive_first:
        try:
            codex_rpc(process, selector, 2, "thread/archive", {"threadId": thread_id}, notifications)
            return None, None, "archived"
        except Exception as archive_exc:
            archive_error = f"{type(archive_exc).__name__}: {archive_exc}"
            try:
                codex_rpc(process, selector, 3, "thread/delete", {"threadId": thread_id}, notifications)
                return archive_error, None, "deleted"
            except Exception as delete_exc:
                return archive_error, f"{type(delete_exc).__name__}: {delete_exc}", "cleanup_pending"
    try:
        codex_rpc(process, selector, 2, "thread/delete", {"threadId": thread_id}, notifications)
        return None, None, "deleted"
    except Exception as delete_exc:
        return None, f"{type(delete_exc).__name__}: {delete_exc}", "cleanup_pending"


def recover_pending_sessions(parent):
    if not parent.is_dir():
        return
    for receipt_path in parent.rglob("制作回执.json"):
        try:
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if receipt.get("session_owner") != "xiaole-longscroll" or receipt.get("session_status") not in ("running", "cleanup_pending"):
            continue
        thread_id = receipt.get("session_thread_id")
        if not isinstance(thread_id, str) or not thread_id:
            continue
        process = subprocess.Popen([APP_SERVER, "app-server", "--stdio"], stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0)
        selector = selectors.DefaultSelector()
        selector.register(process.stdout, selectors.EVENT_READ)
        try:
            archive_error, delete_error, status = session_cleanup(
                process, selector, thread_id, receipt.get("session_status") == "running")
            receipt["session_status"] = status + ("_on_startup" if status != "cleanup_pending" else "")
            receipt["session_archive_error"] = archive_error or receipt.get("session_archive_error")
            receipt["session_delete_error"] = delete_error
            write_receipt(receipt_path, receipt)
            stage = receipt_path.parent / ".codex-stage.png"
            if status != "cleanup_pending" and stage.is_file():
                stage.unlink()
        except Exception as exc:
            receipt["session_delete_error"] = f"{type(exc).__name__}: {exc}"
            write_receipt(receipt_path, receipt)
            print(f"无法清理本专项登记的 Codex 会话 {thread_id}：{exc}", file=sys.stderr)
        finally:
            selector.close()
            process.kill()
            process.wait(timeout=5)


def request_png(repo, parameters, inputs):
    adapter_spec = importlib.util.spec_from_file_location("xiaole_image_adapter", repo / ADAPTER)
    adapter = importlib.util.module_from_spec(adapter_spec)
    adapter_spec.loader.exec_module(adapter)
    key = os.environ.get("KIMIARENA_API_KEY", "").strip()
    if not key:
        raise ValueError("请在本机设置 KIMIARENA_API_KEY。")
    payload = {**parameters, "image": [
        "data:image/png;base64," + base64.b64encode(data).decode("ascii") for _, data in inputs
    ]}
    try:
        endpoint = adapter.kimiarena_endpoint(Path.home() / adapter.KIMIARENA_CHANNELS)
        return adapter.kimiarena_edit(payload, [{"filename": name} for name, _ in inputs], endpoint, key)
    except adapter.SafeError as exc:
        raise ValueError(str(exc)) from None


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


def script_sha(path):
    return sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def program_sha():
    return script_sha(Path(__file__))


def write_json(path, record):
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def identity_uploads(model, bodies, faces):
    if model != SUNBURST_MODEL:
        return ([(BODY_BOARD, bodies), (FACE_BOARD, faces)],
                "图 2 是八阶段全身原画，先上后下、每排从左向右按年龄递增。图 3 是后四阶段脸部。", 4)
    portraits = original_png(bodies).convert("RGB")
    closeups = original_png(faces).convert("RGB")
    divider = 24
    board = Image.new("RGB", (portraits.width + divider + closeups.width, max(portraits.height, closeups.height)), "#f4ecdf")
    board.paste(portraits, (0, 0))
    board.paste(closeups, (portraits.width + divider, 0))
    return ([(COMBINED_IDENTITY_BOARD, png_bytes(board))],
            "图 2 左半是八阶段全身原画，先上后下、每排从左向右按年龄递增；右半是后四阶段脸部。", 3)


def prepare(args):
    bodies, faces, refs, crops = identity_boards(args.repo)
    contexts, context_refs = venue_references(args.repo)
    source_data = args.source.read_bytes()
    source = original_png(source_data)
    left, top, right, bottom = args.region
    if not (0 <= left < right <= source.width and 0 <= top < bottom <= source.height
            and right - left >= 128 and bottom - top >= 128):
        raise ValueError("局修框须在整幅长卷内，宽高各至少 128 像素。")
    layout, rides = [original_png(data).convert("RGB") for _, data in contexts]
    board = Image.new("RGB", (max(layout.width, rides.width), layout.height + rides.height), "#f4ecdf")
    board.paste(layout, (0, 0))
    board.paste(rides, (0, layout.height))
    portraits, identity_note, equipment_figure = identity_uploads(args.model, bodies, faces)
    images = [("existing-scene-crop.png", png_bytes(source.crop(args.region))),
              *portraits, ("ic01-and-rockers.png", png_bytes(board))]
    prompt = ("图 1 是长卷的局部。保留原裁切边界、视角、画法、人物和分辨率。只修：" + args.note
              + f"\n{identity_note}图 {equipment_figure} 是 IC01 商场 3F 同层场馆和相关设备。")
    name = "已审长卷原件.png"
    write_plan(args, prompt, refs, context_refs, images, crops,
               refinement={"region": args.region, "source": name, "sha256": sha256(source_data).hexdigest()})
    (args.output_dir / name).write_bytes(source_data)


def request_settings(model, complexity):
    if not isinstance(model, str) or not model or any(c.isspace() for c in model):
        raise ValueError("模型 ID 须为不含空白的非空字符串。")
    if complexity not in COMPLEXITIES:
        raise ValueError("构图复杂度须为 " + "、".join(COMPLEXITIES) + "。")
    if model == DEFAULT_MODEL and complexity != "none":
        raise ValueError(f"{DEFAULT_MODEL} 保留已验证的设置，请省略构图复杂度。")
    settings = {"model": model, **IMAGE_SETTINGS}
    if complexity != "none":
        settings["complexity"] = complexity
    return settings


def write_plan(args, prompt, refs, context_refs, images, crops, **extra):
    settings = request_settings(args.model, args.complexity)
    out = args.output_dir
    out.mkdir(exist_ok=False)
    for name, data in images:
        (out / name).write_bytes(data)
    for name, data, _ in crops:
        (out / name).write_bytes(data)
    plan = {
        "title": TITLE, "provider": PROVIDER, "endpoint": ENDPOINT,
        "program_sha256": program_sha(), "adapter_sha256": script_sha(args.repo / ADAPTER),
        "request": {**settings, "prompt": prompt},
        "references": refs, "context_references": context_refs,
        "face_crops": [{"file": name, "box": box, "sha256": sha256(data).hexdigest()} for name, data, box in crops],
        "uploads": [{"file": name, "sha256": sha256(data).hexdigest()} for name, data in images],
        **extra,
    }
    write_json(out / "同版请求.json", plan)
    (out / "完整提示词.txt").write_text(prompt + "\n", encoding="utf-8")


def prepare_panorama(args):
    bodies, faces, references, crops = identity_boards(args.repo)
    context_uploads, context_references = venue_references(args.repo)
    portraits, identity_note, equipment_figure = identity_uploads(args.model, bodies, faces)
    uploads = [context_uploads[0], *portraits, context_uploads[1]]
    instructions = (
        "绘制《在童年的乐园里相遇》，约 2.45:1 横向现代儿童绘本。以有覆盖力的水粉色块建立人物和设备形体，叠少量自然水彩过渡和细纸纹，轮廓用相邻色块和必要的结构细线，保留蓝、橙、黄、绿的鲜明配色。"
        "图 1 左上是 IC01 正式整体场景，左下是快乐天地综合淘气堡，右上是同版单层平面与设备路线，右下是正式画页《先把脚踩稳》。右下只参考有层次的色块、设备材质、光影和动作画法，场馆位置与模型由同版平面和两张室内场景决定。"
        f"{identity_note}"
        f"图 {equipment_figure} 是画面用到的五款正式车型、W38 袜具及 W25 童趣常服参照。W25 只用于滑梯上的 11 岁小乐，按薄荷短袖和墨绿恐龙贴袋背带短裤绘制，脱下渔夫帽和凉鞋，穿 W38 宝蓝防滑袜。11 岁原画用于容貌和体型。设备本体、配色和位置以图 1 的两张同版正式场景和单层平面为准。"
        "恰好画入八个阶段的小乐，每个阶段只出现一次且都在主动游玩。通过统一机位和设备间距保持八个年龄可辨，头、手和脚留在画框内；身体允许被所乘设备自然遮挡。"
        "沿同一消失点、连续地面和各自设备承重面比较尺度，按后文赤足实高还原每人的站姿身量后再画坐姿、屈膝和踏步。坐姿较低与远处透视缩小分别处理。高中、大学和成年保留原画童颜、童装和神采，肩宽、腿长和躯干依各自正式原画。175厘米的大学、成年呈成人身体比例，体态与体量保持自然。"
        "在商场 3F 同一营业楼面横向展开左侧电玩世界与右侧快乐天地。电玩世界面向 3F 公共走廊开放，"
        "复用两区入口之间的统一服务台。快乐天地用三条平行机身分出两路，正对公共走廊，通行处玻璃实际断开。先检票入闸，再在闸后侧边换鞋穿防滑袜。鞋柜、换鞋座及能看见活动区的家长座沿新版位置，避开通路。"
        "把入口区域作为一个完整空间连贯绘制，包括右侧玻璃围栏、闸后鞋柜、换鞋位和它们周围从走廊延续到馆内的地面。玻璃从开口边沿连续转接到原围栏，鞋柜贴换鞋区侧边并面向使用者。统一消失点、地砖尺度、玻璃透色、接触阴影、轮廓边缘和水粉纸纹。各色设备保留网绳、软包、木、塑料及金属的不同小高光和笔触，耐磨地面用自然微光与接地影。"
        "馆内为无柱营业空间，北侧连续实墙，省去普通小窗和楼层标识，保留电玩世界与快乐天地的经营标识。"
        "电玩耐磨地面与快乐天地软垫的分界沿正式场景。画出淘气堡连续网围、攀爬和钻爬支路、滚筒和障碍、网桥与错层平台。T08 黄色双道到西侧球池并从西口退出，T10 珊瑚橙波浪滑梯到东侧缓冲垫并从东口绕过蹦床。两出口连南侧回路。独立圆形蹦床若入画，黄色软包踏步正对新版蓝网门敞开的通行孔，保持其余护网和门前地面连贯。"
        "五人各在原点位乘摇摇车：幼儿乘南向 R10 小黄鸭，学龄前乘南向 R11 迷你火车，小学低年级乘南向 R01 经典小汽车，大学阶段乘东向 R07 全龄双座飞机，成年乘西向 R06 全龄宽座红车。"
        "保持 R01–R12 与各种互动机台随正式布局混排。按平面实有纵深安排五辆有人乘的车，低龄两车同垫，其余人物借机位从不同设备间自然露出；留出设备通行间距，保持中景设备有实际用途。"
        "不同车型底座各自接地；每位乘坐者坐在本车型座椅内、臀背有承托，膝、脚与舱内踏面符合身量，手握原有方向盘或安全把手。R07 一人坐驾驶席，另一张蓝座可辨。"
        "三人玩无动力设施。11 岁小乐坐在 T08 黄色双道中的一条上，沿坡自然下滑，臀腿接滑面、双脚朝前。初中小乐走 T06 绳网桥，脚落实网面，双手握绳，绳网随重心轻微下垂。高中小乐侧向走过外围踏桩，一脚踩实，一脚往下一桩迈，膝踝自然弯曲，手臂随平衡动作展开。"
        "三人都脱鞋穿图中 W38 同款宝蓝色针织防滑袜，防滑点仅见于露出的袜底。"
        "所有小乐各有不同表情与自然姿态，11 岁是视觉中心；成年沿用黄色积木 T 恤正式原画。去掉全身原画里的书包和手持书，双手随设备动作。"
        "统一现场主光与八人面、颈、手臂、手、腿的受光。八人的脸明亮自然红润，眉眼清楚，皮肤过渡通透并保留柔和立体阴影。暖光集中在真实受光处，离开灯下颜色自然偏冷；人物各自的面、耳颈与手脚受光协调。各阶段的脸型、五官、直发纹理和发型按对应正式原画。所有人物服饰、鞋袜、穿戴配饰保持各款既定图案，省去鲸鱼图案和鲸鱼徽章。"
        "保留出入口、各设备的固定位置、配色与方向，画出连贯地面、自然接触影和明快室内灯光。画面只保留两区实际招牌，略去图纸编号和图例。"
    )
    stage_details = "\n".join(
        f"{reference['description']} 标准赤足身高 {reference['barefoot_height']} 厘米。"
        for reference in references
    )
    prompt = "\n\n".join((instructions, COMPOSITIONS[args.candidate], stage_details))
    write_plan(args, prompt, references, context_references, uploads, crops,
               panorama={"layout": LAYOUT_VERSION, "candidate": args.candidate})


def venue_references(root):
    def load(path):
        official = subprocess.run(
            ["git", "-C", str(root), "show", f"main:{path.as_posix()}"],
            capture_output=True, check=False,
        )
        if official.returncode != 0:
            raise ValueError(f"等待素材双审入 main：{path}")
        data, ref = read_image(root, path)
        if data != official.stdout:
            raise ValueError(f"参考与 main 中同版原件不一致：{path}")
        return original_png(data).convert("RGB"), ref

    assets = (
        ("R10 小黄鸭", Path("source/摇摇车/摇呀摇的小鸭子/摇呀摇的小鸭子.png")),
        ("R11 迷你火车", Path("source/摇摇车/宝宝的小火车/宝宝的小火车.png")),
        ("R01 经典小汽车", Path("source/摇摇车/汽车款生成记录/汽车摇摇车空座-03.png")),
        ("R06 全龄红车", Path("source/摇摇车/全年龄段款/永远开不够的小红车.png")),
        ("R07 全龄双座飞机", Path("source/摇摇车/全年龄段款/飞向童年的小飞机.png")),
        ("W38 宝蓝袜色与织纹", VENUE / "快乐天地袜具局修/W38.png"),
        ("W25 薄荷恐龙背带装", Path("source/小乐的衣柜/恐龙背带裤/穿着恐龙背带裤去玩.png")),
    )

    def fit(canvas, image, box):
        x, y, width, height = box
        tile = ImageOps.contain(image, (width, height), Image.Resampling.LANCZOS)
        canvas.paste(tile, (x + (width - tile.width) // 2, y + (height - tile.height) // 2))

    fixed, fixed_ref = load(FIXED_SCENE)
    structure, structure_ref = load(PLAY_STRUCTURE)
    floor, floor_ref = load(FLOOR_PLAN)
    style, style_ref = load(STYLE_REFERENCE)
    layout = Image.new("RGB", (2520, 1580), "#f4ecdf")
    fit(layout, fixed, (0, 0, 1320, 780))
    fit(layout, structure, (0, 800, 1320, 780))
    fit(layout, floor, (1340, 0, 1180, 880))
    fit(layout, style, (1340, 920, 1180, 660))
    layout_data = png_bytes(layout)

    asset_images = [(label, *load(path)) for label, path in assets]
    board = Image.new("RGB", (2240, 1120), "#f4ecdf")
    for index, (_, image, _) in enumerate(asset_images):
        x, y = (index % 4) * 560, (index // 4) * 560
        fit(board, image, (x, y, 560, 560))
    asset_data = png_bytes(board)
    asset_sources = [{"label": label, **ref} for label, _, ref in asset_images]
    uploads = [("ic01-layout-and-scene.png", layout_data), ("ic01-play-equipment.png", asset_data)]
    contexts = [
        {"file": uploads[0][0], "purpose": "IC01 3F 单层总平面、整体与淘气堡固定原画",
         "sources": [fixed_ref, structure_ref, floor_ref, {**style_ref, "label": "只参考水粉画法"}]},
        {"file": uploads[1][0], "purpose": "五款正式摇摇车、W38 防滑袜与 W25 薄荷恐龙背带装", "sources": asset_sources},
    ]
    return uploads, contexts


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
        raise ValueError("本地请求与同版审查的请求摘要不一致。")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    parameters = plan["request"]
    voted_settings = request_settings(parameters.get("model"), parameters.get("complexity", "none"))
    if ({key: value for key, value in parameters.items() if key != "prompt"} != voted_settings
            or plan["provider"] != PROVIDER or plan["endpoint"] != ENDPOINT
            or plan["program_sha256"] != program_sha()
            or plan["adapter_sha256"] != script_sha(args.repo / ADAPTER)):
        raise ValueError("请求配置、现有渠道或程序与同版审查记录不一致。")
    _, _, current_references, _ = identity_boards(args.repo)
    if plan.get("references") != current_references:
        raise ValueError("同版请求中的阶段原画与当前正式身份参考不一致；请从现行模板重新准备并复审。")
    _, current_context = venue_references(args.repo)
    if plan.get("context_references") != current_context:
        raise ValueError("场馆或摇摇车参考已变更；请从现行素材重新准备并复审。")
    directory = plan_path.parent
    inputs = [checked_file(directory, item) for item in plan["uploads"]]
    refinement = plan.get("refinement")
    identities = ((COMBINED_IDENTITY_BOARD,) if parameters["model"] == SUNBURST_MODEL
                  else (BODY_BOARD, FACE_BOARD))
    if refinement:
        expected = ("existing-scene-crop.png", *identities, "ic01-and-rockers.png")
    else:
        panorama = plan.get("panorama", {})
        if panorama.get("layout") != LAYOUT_VERSION or panorama.get("candidate") not in COMPOSITIONS:
            raise ValueError("正式候选须使用商场 3F 单层构图请求。")
        expected = ("ic01-layout-and-scene.png", *identities, "ic01-play-equipment.png")
    if tuple(name for name, _ in inputs) != expected:
        raise ValueError("实际上传参考的数量、名称或次序与专项配置不同。")
    source = None if refinement is None else original_png(checked_file(directory, refinement, key="source")[1])

    out = args.output_dir
    out.mkdir(exist_ok=False)
    receipt = {"reviewed_plan_sha256": args.approved_sha256, "provider": PROVIDER, "endpoint": ENDPOINT,
               "model": parameters["model"],
               "requested_complexity": parameters.get("complexity"),
               "status": "submitted"}
    receipt_path = out / "制作回执.json"
    write_receipt(receipt_path, receipt)
    try:
        data = request_png(args.repo, parameters, inputs)
        raw = original_png(data)
    except BaseException as exc:
        receipt.update(status="failed", error=str(exc) if isinstance(exc, ValueError) else type(exc).__name__)
        write_receipt(receipt_path, receipt)
        raise
    name = "局部回图.png" if source else TITLE + ".png"
    (out / name).write_bytes(data)
    receipt.update(status="returned", width=raw.width, height=raw.height,
                   aspect_ratio=round(raw.width / raw.height, 3), output=name, output_sha256=sha256(data).hexdigest())
    write_receipt(receipt_path, receipt)
    if source:
        result = integrate_region(source, refinement["region"], raw)
        (out / (TITLE + ".png")).write_bytes(result)
        receipt["composite_sha256"] = sha256(result).hexdigest()
        write_receipt(receipt_path, receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path, help="新建的专项暂存目录")
    roots = (PROGRAM_DIR, *PROGRAM_DIR.parents)
    default_repo = next((root for root in roots if (root / "tools/image-cli/project.json").is_file()), None)
    parser.add_argument("--repo", type=Path, default=default_repo, help="含正式 main 与现行素材的小乐绘本仓库")
    parser.add_argument("--render", action="store_true", help="读取同版请求，调用一次 KimiArena")
    parser.add_argument("--reviewed-plan", type=Path, help="带完整提示词和参考图摘要的同版审查记录")
    parser.add_argument("--approved-sha256", help="两机同版审查的请求文件摘要")
    parser.add_argument("--source", type=Path, help="局部精修时使用的完整长卷 PNG")
    parser.add_argument("--region", nargs=4, type=int, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    parser.add_argument("--note", help="指明局部需要修改的画面细节")
    parser.add_argument("--candidate", choices=COMPOSITIONS, help="离线准备 3F 同层横向全景的构图")
    parser.add_argument("--model", help=f"准备请求时覆盖模型，默认 {DEFAULT_MODEL}，可从 XIAOLE_LONGSCROLL_MODEL 配置")
    parser.add_argument("--complexity", choices=COMPLEXITIES,
                        help="准备请求时设置构图复杂度。Sunburst 默认 high，其他模型默认省略；可用 XIAOLE_LONGSCROLL_COMPLEXITY 配置")
    args = parser.parse_args()
    recover_pending_sessions(args.output_dir.parent)
    if args.repo is None:
        parser.error("准备送审材料需要小乐绘本项目配置，请指定 --repo。")
    if args.render and not (args.reviewed_plan and args.approved_sha256):
        parser.error("正式生图须传入同版双审的 --reviewed-plan 和 --approved-sha256。")
    if args.render and any((args.source, args.region, args.note, args.model, args.complexity)):
        parser.error("正式调用只读取同版请求。请在准备阶段设置模型、构图复杂度及局修参数。")
    if not args.render:
        args.model = args.model or os.environ.get("XIAOLE_LONGSCROLL_MODEL", DEFAULT_MODEL)
        model_complexity = "high" if args.model == SUNBURST_MODEL else "none"
        args.complexity = args.complexity or os.environ.get("XIAOLE_LONGSCROLL_COMPLEXITY", model_complexity)
    if args.candidate and (args.render or args.source):
        parser.error("--candidate 用于离线准备全景构图。")
    if any((args.source, args.region, args.note)) and not all((args.source, args.region, args.note)):
        parser.error("局部精修须同时指定 --source、--region 和 --note。")
    try:
        if args.render:
            render(args)
        elif args.candidate:
            prepare_panorama(args)
        elif args.source:
            prepare(args)
        else:
            parser.error("准备全景候选请指定 --candidate；局部精修请指定 --source。")
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"制作未完成：{exc}\n")
    except Exception as exc:
        parser.exit(1, f"制作未完成（{type(exc).__name__}）。请查看暂存记录及渠道回执。\n")


if __name__ == "__main__":
    main()
