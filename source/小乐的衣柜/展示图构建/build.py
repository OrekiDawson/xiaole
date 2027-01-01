"""Export the full-body display crops from the archived wardrobe originals."""

import argparse
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="保存 PNG 裁切图的输出目录。")
    output = parser.parse_args().output
    settings = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    width = settings["display_width_px"]
    destinations = {name: output / f"{name}.png" for name in settings["images"]}
    for destination in destinations.values():
        if destination.exists():
            parser.error(f"已有同名文件：{destination}")
    output.mkdir(parents=True, exist_ok=True)
    for name, record in settings["images"].items():
        original = REPO / record["source"]
        with Image.open(original) as source:
            left, top, right, bottom = record["crop_xyxy"]
            if not (0 <= left < right <= source.width and 0 <= top < bottom <= source.height):
                raise ValueError(f"Crop exceeds the source canvas: {name}")
            if width > right - left:
                raise ValueError(f"Display width would upscale the source crop: {name}")
            image = source.convert("RGB").crop((left, top, right, bottom))
        height = round(image.height * width / image.width)
        image = image.resize((width, height), Image.Resampling.LANCZOS)
        with destinations[name].open("xb") as destination:
            image.save(destination, format="PNG")


if __name__ == "__main__":
    main()
