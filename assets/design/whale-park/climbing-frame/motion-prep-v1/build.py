"""Export climbing cutouts and contact keys from the reviewed full-resolution painting."""

import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SOURCE = (
    HERE.parent / "static-local-01/repair/final/whale-park-climbing-refined-1584x2816.png"
)
ANCHORS = json.loads((HERE / "anchors.json").read_text())
TRACING = json.loads((HERE / "trace.json").read_text())


def transparent_copy(source, alpha):
    copy = Image.new("RGBA", source.size)
    copy.paste(source, mask=alpha.point(lambda value: 255 if value else 0))
    copy.putalpha(alpha)
    return copy


def export_layers(source, destination):
    def polygon(points):
        scale = 3
        enlarged = Image.new("L", (source.width * scale, source.height * scale))
        ImageDraw.Draw(enlarged).polygon(
            [(round(x * 8), round(y * 8)) for x, y in points], fill=255
        )
        return enlarged.resize(source.size, Image.Resampling.LANCZOS)

    silhouette = polygon(TRACING["character_outline"])
    figure = transparent_copy(source, silhouette)
    figure.save(destination / "xiaole-visible.png")

    # Assign each visible pixel to one part. Hidden overlaps require overpainting
    # before moving the parts independently.
    remaining = Image.new("L", source.size, 255)
    parts = {}
    for name, coordinates in TRACING["ownership"].items():
        owned = polygon(coordinates).point(lambda value: 255 if value >= 128 else 0)
        parts[name] = ImageChops.multiply(remaining, owned)
        remaining = ImageChops.subtract(remaining, parts[name])
    parts["jacket-and-arms"] = remaining

    recomposed = Image.new("RGBA", source.size)
    for name, owned in parts.items():
        part = transparent_copy(source, ImageChops.multiply(silhouette, owned))
        part.save(destination / f"{name}.png")
        recomposed = Image.alpha_composite(recomposed, part)
    assert not ImageChops.difference(
        recomposed.getchannel("A"), silhouette
    ).getbbox()

    # Use only the observed portion of the painted net/scene. The alpha hole
    # identifies the area for a clean plate when preparing a moving rendition.
    observed_alpha = ImageChops.invert(silhouette.point(
        lambda value: 255 if value == 255 else 0
    ))
    observed = transparent_copy(source, observed_alpha)
    observed.save(destination / "scene-visible.png")
    exact = Image.alpha_composite(observed, recomposed)
    difference = ImageChops.difference(exact, source)
    assert all(not channel.getbbox() for channel in difference.split())


def export_pose_sheet(source, destination):
    preview = source.resize(tuple(ANCHORS["tracing_canvas_px"]), Image.Resampling.LANCZOS)
    frame = (325, 420)
    rect = (112, 220, 482, 830)
    sheet = Image.new("RGB", (frame[0] * 3, frame[1] * 3), "#ede7db")
    font = ImageFont.load_default(size=15)
    colors = {
        "left_hand": "#f4e09a",
        "right_hand": "#a4e3e5",
        "left_foot": "#f4e09a",
        "right_foot": "#a4e3e5",
    }
    for index, phase in enumerate(ANCHORS["phases"]):
        target = (frame[0] * (index % 3), frame[1] * (index // 3))
        crop = preview.crop(rect).convert("RGBA")
        if index:
            # Dim the source body in planning keys, since it is a single pose.
            muted = Image.new("RGBA", crop.size, (35, 46, 61, 158))
            crop = Image.alpha_composite(crop, muted)
        draw = ImageDraw.Draw(crop)
        joints = {
            "left_hand": (-40, -86, -91, -46),
            "right_hand": (28, -132, 56, -165),
            "left_foot": (-21, 7, -76, -15),
            "right_foot": (19, 23, 33, 68),
        }
        hip_x, hip_y = phase["pelvis"]
        def local(point):
            return (round(point[0] - rect[0]), round(point[1] - rect[1]))
        if index:
            draw.line([local(phase["pelvis"]), local(phase["head"])], fill="#e4edff", width=5)
            x, y = local(phase["head"])
            draw.ellipse((x - 13, y - 13, x + 13, y + 13), outline="#e4edff", width=4)
        for name, rope in ANCHORS["contacts"].items():
            point = rope["higher_hold"] if name in phase["raised"] else rope["hold"]
            lifted = phase["lift"] == name
            if lifted:
                start, end = rope["hold"], rope["higher_hold"]
                point = ((start[0] + end[0]) / 2 + 15, (start[1] + end[1]) / 2)
            x, y = local(point)
            color = colors[name]
            if index:
                sx, sy, ex, ey = joints[name]
                draw.line([
                    local((hip_x + sx, hip_y + sy)),
                    local((hip_x + ex, hip_y + ey)),
                    (x, y),
                ], width=5, fill=color)
            draw.ellipse((x - 8, y - 8, x + 8, y + 8), outline="#17283a", width=7)
            draw.ellipse((x - 8, y - 8, x + 8, y + 8), outline=color, width=3)
            if not lifted:
                draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=color)
        crop.thumbnail((frame[0] - 8, frame[1] - 23), Image.Resampling.LANCZOS)
        sheet.paste(crop.convert("RGB"), (target[0] + (frame[0] - crop.width) // 2, target[1]))
        ImageDraw.Draw(sheet).text(
            (target[0] + 44, target[1] + frame[1] - 21),
            f"{index + 1:02d}   {phase['t']:.2f} s",
            fill="#283c4b",
            font=font,
        )
    sheet.save(destination / "climbing-contact-keys.webp", quality=90)


def main():
    output = HERE / "exports"
    output.mkdir(exist_ok=True)
    source = Image.open(SOURCE).convert("RGBA")
    assert source.size == tuple(ANCHORS["canvas_px"])
    phases = ANCHORS["phases"]
    assert phases[0]["t"] == 0 and phases[0]["lift"] is None
    for before, after in zip(phases, phases[1:]):
        assert before["t"] < after["t"]
        changed = set(after["raised"]) - set(before["raised"])
        assert set(before["raised"]).issubset(after["raised"])
        assert changed == ({before["lift"]} if before["lift"] else set())
        assert len(ANCHORS["contacts"]) - bool(after["lift"]) >= 3
    assert phases[-1]["lift"] is None and set(phases[-1]["raised"]) == set(ANCHORS["contacts"])
    export_layers(source, output)
    export_pose_sheet(source, output)


if __name__ == "__main__":
    main()
