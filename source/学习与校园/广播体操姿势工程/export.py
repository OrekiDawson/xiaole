"""Export still paintings, transparent pose rasters and annotated comparison boards."""

import argparse
import json
from pathlib import Path

from paint import finished_plate, render, shadow
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin
from poses import sections

FONT_SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Medium.ttc"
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
).encode()


def font(path, size):
    return ImageFont.truetype(path, size, index=2)


def lines(text, max_chars):
    rows = []
    while len(text) > max_chars:
        end = max_chars
        if text[end] in "，。、；）":
            end += 1
        rows.append(text[:end])
        text = text[end:]
    return "\n".join(rows + [text])


def images(root, dest, sections, sans, serif):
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
            asset_name = f"{group}-{key.code}-{key.name}.webp"
            subject.save(
                dest / "广播体操关键姿势" / asset_name,
                lossless=True,
                method=4,
                exact=True,
                xmp=XMP,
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
                metadata = PngImagePlugin.PngInfo()
                metadata.add_itxt("Description", PROVENANCE)
                plate.save(
                    dest / f"广播体操-{group}-原画.png", optimize=True, pnginfo=metadata
                )
        board = make_board(section, plates, sans, serif)
        board.save(dest / f"广播体操-{group}-对照.webp", quality=92, method=5, xmp=XMP)
        catalog.append(
            {
                "id": reference_id,
                "label": section.name,
                "count": section.count,
                "figures": section.figures,
                "relationship": section.relationship,
                "art": f"广播体操-{group}-原画.png",
                "board": f"广播体操-{group}-对照.webp",
                "poses": assets,
            }
        )
        print(f"{section.name}: {len(assets)} 张", flush=True)
    return catalog


def make_board(section, plates, sans, serif):
    width = 1600
    gap = 24
    margin = 52
    card_w = (width - 2 * margin - 2 * gap) // 3
    card_h = 432
    columns = 3
    rows = (len(plates) + columns - 1) // columns
    top = 190
    height = top + rows * card_h + (rows - 1) * gap + 61
    img = Image.new("RGB", (width, height), PAPER)
    d = ImageDraw.Draw(img)
    d.text((margin, 32), "小乐学做广播体操 · 七彩阳光", font=font(sans, 24), fill=RUST)
    d.text((margin, 71), section.name, font=font(serif, 58), fill=INK)
    d.text(
        (width - margin, 85), section.count, font=font(sans, 26), fill=SOFT, anchor="ra"
    )
    d.text((margin, 150), section.relationship, font=font(sans, 23), fill=SOFT)
    d.line((margin, 179, width - margin, 179), fill=RULE, width=2)
    for n, (key, plate) in enumerate(zip(section.keys, plates)):
        x = margin + (n % columns) * (card_w + gap)
        y = top + (n // columns) * (card_h + gap)
        d.rounded_rectangle(
            (x, y, x + card_w, y + card_h), radius=12, fill=CARD, outline=RULE, width=1
        )
        # A fixed crop shared by every card preserves scale and the floor line.
        pic = plate.crop((140, 80, 1140, 1205))
        pic.thumbnail((card_w - 10, 317), Image.Resampling.LANCZOS)
        img.paste(pic, (x + (card_w - pic.width) // 2, y + 1), pic)
        d.line((x + 20, y + 318, x + card_w - 20, y + 318), fill=RULE, width=1)
        d.text((x + 20, y + 327), key.name, font=font(serif, 27), fill=INK)
        d.text(
            (x + card_w - 20, y + 331),
            key.count,
            font=font(sans, 20),
            fill=RUST,
            anchor="ra",
        )
        d.multiline_text(
            (x + 20, y + 365),
            lines(key.check, 23),
            font=font(sans, 19),
            fill=SOFT,
            spacing=6,
        )
    d.text(
        (margin, height - 38),
        "A–H 表示各节第一至第八组八拍 · 左右均为小乐自身方向",
        font=font(sans, 17),
        fill=SOFT,
    )
    d.text(
        (width - margin, height - 38),
        PROVENANCE,
        font=font(sans, 17),
        fill=SOFT,
        anchor="ra",
    )
    return img


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--section", type=int, choices=range(1, len(sections) + 1))
    parser.add_argument("--font-sans", default=FONT_SANS)
    parser.add_argument("--font-serif", default=FONT_SERIF)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "广播体操关键姿势").mkdir(exist_ok=True)
    stream = list(enumerate(sections, 1))
    if args.section:
        stream = [stream[args.section - 1]]
    catalog = images(args.root, args.out, stream, args.font_sans, args.font_serif)
    if not args.section:
        (args.out / "广播体操关键姿势" / "节拍索引.json").write_text(
            json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
