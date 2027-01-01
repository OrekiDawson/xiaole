"""Export still paintings, transparent pose rasters and annotated comparison boards."""

import argparse
import json
from functools import lru_cache
from io import BytesIO
from pathlib import Path

from paint import finished_plate, render, shadow
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin
from poses import sections

FONT_DIR = Path.home() / ".local" / "share" / "fonts" / "MiSans"
INK = "#273544"
SOFT = "#515d63"
RUST = "#934c34"
PAPER = "#f5ede0"
CARD = "#fcf8ef"
RULE = "#d9c8b5"
PROVENANCE = "含 AI 生成角色底图，动作经分块补绘与合成"
XMP = (
    '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
    '<rdf:Description xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:description><rdf:Alt>'
    f'<rdf:li xml:lang="zh">{PROVENANCE}</rdf:li>'
    "</rdf:Alt></dc:description></rdf:Description></rdf:RDF></x:xmpmeta>"
)


@lru_cache(maxsize=16)
def font(data, size):
    return ImageFont.truetype(BytesIO(data), size)


def load_font(path, weight, parser):
    try:
        path = path.expanduser().resolve(strict=True)
        data = path.read_bytes()
        face = font(data, 31)
    except OSError as error:
        parser.error(f"无法加载 MiSans {weight} 字体 {path}（{error}）")
    if face.getname() != ("MiSans", weight):
        parser.error(f"{path} 应为 MiSans {weight}，实际为 {face.getname()}")
    print(f"MiSans {weight}：{path}", flush=True)
    return data


def lines(text, max_chars):
    rows = []
    while len(text) > max_chars:
        end = max_chars
        if text[end] in "，。、；）":
            end += 1
        rows.append(text[:end])
        text = text[end:]
    return "\n".join(rows + [text])


def images(root, dest, sections, regular, medium):
    metadata = PngImagePlugin.PngInfo()
    metadata.add_itxt("XML:com.adobe.xmp", XMP)
    metadata.add_itxt("Description", PROVENANCE)
    catalog = []
    for i, section in sections:
        group = f"{i:02d}-{section.name}"
        reference_id = f"SCHOOL-EXERCISES-{i:02d}"
        plates = []
        assets = []
        for k, key in enumerate(section.keys):
            subject, contacts = render(str(root), key.pose)
            ground = shadow(key.pose, contacts)
            plate = finished_plate(subject, ground)
            board_layer = ground.copy()
            board_layer.alpha_composite(subject)
            plates.append(board_layer)
            asset_name = f"{group}-{key.code}-{key.name}.png"
            subject.save(
                dest / "广播体操关键姿势" / asset_name,
                pnginfo=metadata,
            )
            assets.append(
                {
                    "code": f"{reference_id}-{key.code}",
                    "label": key.name,
                    "count": key.count,
                    "view": key.pose.pose_view,
                    "note": key.check,
                    "path": f"广播体操关键姿势/{asset_name}",
                    "size": list(subject.size),
                }
            )
            if key.code == section.representative:
                plate.save(
                    dest / f"广播体操-{group}-原画.png", optimize=True, pnginfo=metadata
                )
        board = make_board(section, plates, regular, medium)
        board.save(dest / f"广播体操-{group}-对照.png", pnginfo=metadata)
        catalog.append(
            {
                "id": reference_id,
                "label": section.name,
                "count": section.count,
                "figures": section.figures,
                "relationship": section.relationship,
                "art": f"广播体操-{group}-原画.png",
                "board": f"广播体操-{group}-对照.png",
                "poses": assets,
            }
        )
        print(f"{section.name}: {len(assets)} 张", flush=True)
    return catalog


def make_board(section, plates, regular, medium):
    width = 1000
    gap = 20
    margin = 32
    columns = 2
    card_w = (width - 2 * margin - gap) // columns
    picture_height = 326
    notes = [lines(key.check, 12) for key in section.keys]
    note_font = font(regular, 31)
    heading_font = font(medium, 38)
    count_font = font(regular, 28)
    card_h = picture_height + 105 + max(note.count("\n") + 1 for note in notes) * 43
    rows = (len(plates) + columns - 1) // columns
    relationship = lines(section.relationship, 28)
    top = 186 + (relationship.count("\n") + 1) * 42
    height = top + rows * card_h + (rows - 1) * gap + 106
    img = Image.new("RGB", (width, height), PAPER)
    d = ImageDraw.Draw(img)
    d.text((margin, 25), "小乐学做广播体操 · 七彩阳光", font=font(regular, 36), fill=RUST)
    d.text((margin, 73), section.name, font=font(medium, 58), fill=INK)
    d.text(
        (width - margin, 94), section.count, font=font(regular, 34), fill=SOFT, anchor="ra"
    )
    d.multiline_text((margin, 154), relationship, font=note_font, fill=SOFT, spacing=7)
    d.line((margin, top - 16, width - margin, top - 16), fill=RULE, width=2)
    for n, (key, plate, note) in enumerate(zip(section.keys, plates, notes)):
        x = margin + (n % columns) * (card_w + gap)
        y = top + (n // columns) * (card_h + gap)
        d.rounded_rectangle(
            (x, y, x + card_w, y + card_h), radius=12, fill=CARD, outline=RULE, width=1
        )
        # A fixed crop shared by every card preserves scale and the floor line.
        pic = plate.crop((140, 80, 1140, 1205))
        pic.thumbnail((card_w - 12, picture_height - 7), Image.Resampling.LANCZOS)
        img.paste(pic, (x + (card_w - pic.width) // 2, y + 4), pic)
        divider = y + picture_height
        d.line((x + 18, divider, x + card_w - 18, divider), fill=RULE, width=1)
        d.text((x + 18, divider + 10), key.name, font=heading_font, fill=INK)
        d.text((x + 18, divider + 56), key.count, font=count_font, fill=RUST)
        d.multiline_text((x + 18, divider + 96), note, font=note_font, fill=SOFT, spacing=7)
    d.text(
        (margin, height - 82),
        "A–H 表示各节第一至第八组八拍 · 左右均为小乐自身方向",
        font=note_font,
        fill=SOFT,
    )
    d.text((margin, height - 43), PROVENANCE, font=note_font, fill=SOFT)
    return img


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--section", type=int, choices=range(1, len(sections) + 1))
    parser.add_argument("--regular-font", type=Path, default=FONT_DIR / "MiSans-Regular.ttf")
    parser.add_argument("--medium-font", type=Path, default=FONT_DIR / "MiSans-Medium.ttf")
    args = parser.parse_args()
    regular = load_font(args.regular_font, "Regular", parser)
    medium = load_font(args.medium_font, "Medium", parser)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "广播体操关键姿势").mkdir(exist_ok=True)
    stream = list(enumerate(sections, 1))
    if args.section:
        stream = [stream[args.section - 1]]
    catalog = images(args.root, args.out, stream, regular, medium)
    if not args.section:
        (args.out / "广播体操关键姿势" / "节拍索引.json").write_text(
            json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
