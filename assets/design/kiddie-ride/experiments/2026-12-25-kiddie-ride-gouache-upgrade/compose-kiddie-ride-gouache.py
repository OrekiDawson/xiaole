"""套准一次 GPT Image 局部回图，保留新版角色和前铰。"""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
CROP = (900, 1375, 1540, 1900)
FACE = (720, 240, 1120, 615)
CHASSIS = (445, 1360, 1550, 1920)
OUTLINE = (
    (1, 146), (53, 136), (117, 125), (173, 117), (202, 109), (224, 94),
    (247, 75), (269, 62), (287, 52), (311, 43), (354, 34), (401, 25), (431, 21), (451, 18),
    (475, 63), (605, 88), (639, 96), (639, 463), (624, 497), (562, 517),
    (382, 524), (293, 522), (71, 481), (14, 459), (10, 415), (2, 320), (2, 194),
)


def main():
    with Image.open(HERE / "kiddie-ride-gouache-ride-01.png") as source:
        original = source.convert("RGBA")
        profile = source.info.get("icc_profile")
    underlying = original.crop(CROP)
    with Image.open(HERE / "kiddie-ride-gouache-rear-target.png") as source:
        assert source.convert("RGBA").tobytes() == underlying.tobytes()
    with Image.open(HERE / "kiddie-ride-gouache-rear-finish-01.png") as source:
        paint = source.convert("RGBA").resize(underlying.size, Image.Resampling.LANCZOS)
    envelope = Image.new("L", underlying.size)
    ImageDraw.Draw(envelope).polygon(OUTLINE, fill=255)
    feather = envelope.filter(ImageFilter.MinFilter(11)).filter(ImageFilter.GaussianBlur(5))
    # 紧贴车壳下缘和旧罩的细暗边，底座与场景交界仍以较宽软边收接。
    rim = Image.new("L", underlying.size)
    ImageDraw.Draw(rim).polygon(((0, 102), (380, 26), (382, 115), (205, 185),
                                 (30, 208), (20, 265), (0, 270)), fill=255)
    near_shell = envelope.filter(ImageFilter.GaussianBlur(1.2))
    alpha = ImageChops.multiply(envelope, Image.composite(near_shell, feather,
                                                          rim.filter(ImageFilter.GaussianBlur(4))))
    merged = Image.composite(paint, underlying, alpha)
    protected = ImageChops.invert(envelope)
    assert all(ImageChops.multiply(ImageChops.difference(before, after), protected).getbbox() is None
               for before, after in zip(underlying.split(), merged.split(), strict=True))
    full = original.copy()
    full.paste(merged, CROP[:2])
    assert full.getchannel("A").getextrema() == (255, 255)
    assert original.crop(FACE).tobytes() == full.crop(FACE).tobytes()
    small = full.copy()
    small.thumbnail((90, 90), Image.Resampling.LANCZOS)
    icon = Image.new("RGBA", (90, 90))
    icon.paste(small, ((90-small.width)//2, (90-small.height)//2))
    output = HERE / "review"
    output.mkdir(exist_ok=True)
    outputs = {"full": full, "face": full.crop(FACE), "chassis": full.crop(CHASSIS),
               "90dp-1x": icon, "rear-envelope": envelope}
    for name, image in outputs.items():
        image.save(output / f"kiddie-ride-gouache-ride-01-{name}.png",
                   icc_profile=profile if image.mode == "RGBA" else None)


if __name__ == "__main__":
    main()
