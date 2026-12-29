"""重建 W08 校服局部合成。输入为仓库中的原画、编辑回图和实际使用的蒙版。"""

import argparse
from pathlib import Path
import struct

from PIL import Image, PngImagePlugin


ROOT = Path(__file__).resolve().parents[3]
WARDROBE = ROOT / "source" / "衣柜" / "校园校服"
ARCHIVE = ROOT / "创作归档/衣柜/校服局部修正"


def align_spring(repair):
    width, height = repair.size
    xs = [0, 249, 328, 360, 440, 455, 700]
    pose = [
        (0,    [0, 0, 0, 0, 0, 0, 0]),
        (775,  [0, 0, 0, 0, 0, 0, 0]),
        (795,  [0, 8, 5, 4, 4, 3, 0]),
        (805,  [0, 6, 6, 5, 4, 4, 0]),
        (820,  [0, 0, 6, 4, 5, 6, 0]),
        (834,  [0, 0, 3, 2, 4, 5, 0]),
        (860,  [0, 0, 0, 0, 0, 0, 0]),
        (1050, [0, 0, 0, 0, 0, 0, 0]),
    ]
    px = [round(x*width/700) for x in xs]
    mesh = []
    for (y0, d0), (y1, d1) in zip(pose, pose[1:]):
        top, bottom = round(y0*height/1050), round(y1*height/1050)
        for i, (left, right) in enumerate(zip(px, px[1:])):
            ul, ur = left-d0[i]*width/700, right-d0[i+1]*width/700
            bl, br = left-d1[i]*width/700, right-d1[i+1]*width/700
            mesh.append(((left,top,right,bottom),(ul,top,bl,bottom,br,bottom,ur,top)))
    return repair.transform(repair.size, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)



def provenance(original, source):
    info = PngImagePlugin.PngInfo()
    for key, value in source.text.items():
        if isinstance(value, PngImagePlugin.iTXt):
            info.add_itxt(key, str(value), lang=value.lang, tkey=value.tkey)
        else:
            info.add_text(key, value)
    info.add_itxt("Description", "AI 生成图像的局部修订。原始图、局部回图及合成记录见校园衣柜 W08。")
    raw = original.read_bytes()
    position = 8
    while position < len(raw):
        length, kind = struct.unpack_from(">I4s", raw, position)
        if kind in (b"bKGD", b"cHRM"):
            info.add(kind, raw[position+8:position+8+length])
        position += 12 + length
    return info


def compose(season, prefix, draft, destination):
    original = WARDROBE / f"{prefix}-01.png"
    with Image.open(original) as source, Image.open(ARCHIVE / draft) as generated:
        base = source.convert("RGB")
        repair = generated.convert("RGB").resize(base.size, Image.Resampling.LANCZOS)
        if season == "spring":
            repair = align_spring(repair)
        with Image.open(ARCHIVE / f"{season}-mask.png") as mask:
            final = Image.composite(repair, base, mask)
        final.save(destination / f"{prefix}-02.png", pnginfo=provenance(original, source))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="合成校样输出目录")
    destination = parser.parse_args().output
    destination.mkdir(parents=True, exist_ok=True)
    compose("summer", "夏季校服正视", "school-summer-detail-w08.png", destination)
    compose("spring", "春秋校服正视", "school-spring-hem-w08.png", destination)


if __name__ == "__main__":
    main()
