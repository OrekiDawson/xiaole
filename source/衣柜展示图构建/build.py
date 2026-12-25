"""Export the full-body display crops from the archived wardrobe originals."""

import argparse
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DESIGN = REPO / "美术资源"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DESIGN / "衣柜")
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    settings = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    width = settings["display_width_px"]
    for name, record in settings["images"].items():
        with Image.open(REPO / record["source"]) as source:
            left, top, right, bottom = record["crop_xyxy"]
            if not (0 <= left < right <= source.width and 0 <= top < bottom <= source.height):
                raise ValueError(f"Crop exceeds the source canvas: {name}")
            if width > right - left:
                raise ValueError(f"Display width would upscale the source crop: {name}")
            image = source.convert("RGB").crop((left, top, right, bottom))
        height = round(image.height * width / image.width)
        image.resize((width, height), Image.Resampling.LANCZOS).save(
            output / f"{name}.webp", quality=88, method=6,
        )


if __name__ == "__main__":
    main()
