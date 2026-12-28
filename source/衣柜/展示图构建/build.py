"""Export the full-body display crops from the archived wardrobe originals."""

import argparse
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write all crops to this directory instead of beside their originals.")
    output = parser.parse_args().output
    settings = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    width = settings["display_width_px"]
    for name, record in settings["images"].items():
        original = REPO / record["source"]
        destination = output if output is not None else original.parent
        destination.mkdir(parents=True, exist_ok=True)
        with Image.open(original) as source:
            left, top, right, bottom = record["crop_xyxy"]
            if not (0 <= left < right <= source.width and 0 <= top < bottom <= source.height):
                raise ValueError(f"Crop exceeds the source canvas: {name}")
            if width > right - left:
                raise ValueError(f"Display width would upscale the source crop: {name}")
            image = source.convert("RGB").crop((left, top, right, bottom))
        height = round(image.height * width / image.width)
        image.resize((width, height), Image.Resampling.LANCZOS).save(
            destination / f"{name}.webp", quality=88, method=6,
        )


if __name__ == "__main__":
    main()
