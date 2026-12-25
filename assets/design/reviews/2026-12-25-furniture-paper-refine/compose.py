import argparse
import hashlib
import subprocess
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
SOURCES = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
TARGET = (241, 232, 220)
PAPER = {
    "blocks": (240, 236, 228), "train": (243, 239, 234), "songbook": (246, 244, 239),
    "curious": (241, 238, 233), "rattle": (242, 238, 232),
}
# 保护轮廓按 1:4 看图标定，合成在原始画布进行。
PROTECTED = {
    "blocks": (
        ((72,282),(164,251),(197,251),(198,220),(183,200),(185,175),(206,154),(271,142),
         (241,112),(241,81),(262,44),(295,29),(329,22),(353,35),(377,75),(378,105),(366,140),
         (407,160),(438,194),(443,224),(438,267),(505,272),(505,303),(489,321),(489,350),
         (544,357),(551,374),(519,404),(476,416),(394,427),(326,414),(252,403),(85,391),
         (91,312),(74,308)),
    ),
    "train": (
        ((0,442),(0,432),(80,414),(113,392),(99,386),(99,312),(108,298),(129,293),
         (115,268),(122,238),(152,179),(184,152),(217,130),(197,101),(200,73),(211,41),
         (246,18),(282,15),(315,25),(340,55),(346,84),(335,118),(314,154),(325,170),
         (367,183),(396,204),(426,202),(456,219),(592,237),(592,444)),
    ),
    "songbook": (
        ((126,145),(118,126),(109,112),(108,99),(117,78),(137,60),(162,49),(190,49),
         (196,46),(203,56),(224,77),(229,104),(225,130),(209,147),(217,174),(235,183),
         (249,197),(270,241),(277,263),(275,285),(264,307),(245,320),(234,360),(245,426),
         (224,437),(247,526),(262,543),(279,591),(268,602),(239,602),(220,593),(208,577),
         (205,534),(196,506),(180,476),(165,437),(157,436),(167,516),(176,540),(182,564),
         (163,575),(135,578),(108,585),(93,581),(88,570),(100,553),(120,538),(117,507),
         (110,466),(119,434),(97,431),(95,418),(104,357),(95,347),(94,324),(99,307),
         (82,304),(71,291),(69,272),(80,257),(66,244),(88,236),(103,217),(117,197),
         (143,174),(144,158)),
    ),
    "curious": (
        ((178,138),(184,108),(195,90),(217,75),(241,67),(265,68),(283,76),(310,104),
         (315,128),(303,153),(285,183),(266,198),(246,219),(244,246),(235,271),(233,316),
         (219,342),(219,361),(207,378),(199,380),(204,407),(201,433),(196,469),(196,496),
         (204,509),(231,515),(246,532),(246,545),(236,553),(204,555),(170,548),(150,536),
         (132,530),(154,553),(157,566),(145,575),(117,577),(98,570),(86,559),(86,526),
         (96,505),(91,478),(87,430),(87,410),(72,406),(68,394),(73,321),(68,305),
         (75,283),(61,272),(50,253),(49,225),(62,200),(82,187),(119,165),(148,159),(177,153)),
        ((276,542),(303,537),(328,550),(328,570),(302,577),(275,571)),
    ),
    "rattle": (
        ((185,118),(191,91),(213,70),(240,61),(267,55),(288,63),(310,85),(321,119),
         (315,143),(302,168),(278,180),(280,192),(306,204),(324,230),(343,289),(342,331),
         (321,352),(320,379),(306,399),(300,408),(313,432),(298,432),(304,514),(317,543),
         (315,566),(307,582),(277,589),(254,584),(253,565),(260,539),(250,507),(231,447),
         (215,447),(213,475),(226,516),(242,534),(244,552),(232,568),(196,575),(169,570),
         (166,557),(178,542),(193,520),(196,481),(186,430),(170,424),(171,369),(177,344),
         (170,315),(172,291),(150,301),(130,293),(115,276),(110,238),(111,221),(105,200),
         (87,195),(76,197),(77,213),(64,216),(64,194),(70,174),(68,153),(79,136),(91,124),
         (119,121),(139,131),(152,154),(162,172),(166,184),(154,187),(144,176),(135,185),
         (127,194),(130,211),(152,214),(165,231),(177,232),(187,212),(211,189),(216,173),
         (193,162),(183,145)),
        ((0,411),(34,411),(47,399),(77,398),(105,407),(143,414),(170,429),(181,450),
         (178,473),(148,485),(155,515),(158,555),(137,563),(122,559),(115,532),(113,489),
         (65,492),(62,543),(51,572),(29,576),(22,564),(27,492),(0,489)),
    ),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def binary_mask(size, shapes):
    result = Image.new("L", size)
    pen = ImageDraw.Draw(result)
    for shape in shapes:
        pen.polygon([(4 * x, 4 * y) for x, y in shape], fill=255)
    return result


def inside(mask, radius):
    return ImageChops.multiply(mask, mask.filter(ImageFilter.GaussianBlur(radius)))


def watermark_mask(size):
    w, h = size
    mark = Image.new("L", size)
    ImageDraw.Draw(mark).rounded_rectangle((w - 350, h - 184, w - 58, h - 63), radius=18, fill=255)
    return mark


def warm_paper(name, original, protected):
    paper = ImageChops.invert(protected)
    paper = ImageChops.subtract(paper, watermark_mask(original.size))
    rgb = np.asarray(original.convert("RGB"), dtype=np.float32)
    delta = np.array(TARGET, dtype=np.float32) - PAPER[name]
    adjusted = rgb + delta
    if name == "songbook":
        luma = original.convert("L")
        lum = np.asarray(luma, dtype=np.float32)
        smooth = np.asarray(luma.filter(ImageFilter.GaussianBlur(2.5)), dtype=np.float32)
        saturation = rgb.max(axis=2) - rgb.min(axis=2)
        strength = Image.fromarray(np.uint8(255 * np.clip((saturation - 10) / 19, 0, 1)))
        small = strength.resize(tuple(n // 4 for n in original.size), Image.Resampling.BOX)
        strength = small.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(3))
        strength = np.asarray(strength.resize(original.size, Image.Resampling.BILINEAR), dtype=np.float32) / 255
        reserve = np.asarray(binary_mask(original.size, (
            ((0,541),(64,542),(100,554),(177,557),(216,565),(266,586),(277,598),
             (216,601),(181,590),(132,582),(62,581),(0,579)),
        )), dtype=np.float32) / 255
        color_blocks = binary_mask(original.size, (
            ((0,121),(82,133),(159,173),(161,214),(0,251)),
            ((262,114),(416,35),(416,301),(317,310),(317,506),(0,508),(0,458),(278,444)),
        )).filter(ImageFilter.GaussianBlur(24))
        strength = np.maximum(strength, np.asarray(color_blocks, dtype=np.float32) / 255 * .91)
        upper_background = np.clip((2270 - np.arange(original.height)) / 60, 0, 1)
        strength = np.maximum(strength, upper_background[:, None] * .99)
        strength *= 1 - reserve
        texture = np.clip((lum - smooth) * 1.45, -8, 8)
        base = np.array(TARGET, dtype=np.float32) + texture[..., None]
        adjusted = adjusted * (1 - strength[..., None]) + base * strength[..., None]
    elif name in {"curious", "rattle"}:
        blue_shadow = (rgb[:, :, 2] - rgb[:, :, 0] > 3) & (rgb.mean(axis=2) < 222)
        values = np.array(paper)
        values[blue_shadow] = 0
        paper = Image.fromarray(values)

    adjusted = Image.fromarray(np.uint8(np.clip(np.rint(adjusted), 0, 255))).convert("RGBA")
    return Image.composite(adjusted, original, inside(paper, 22)), paper


def edit_furniture(name, original, warmed):
    mask = Image.open(HERE / f"{name}-furniture-mask.png").convert("L").point(lambda n: 255 if n else 0)
    editor = HERE / f"{name}-provider-original.png"
    with Image.open(editor) as image:
        assert abs(image.width / image.height - original.width / original.height) < .007
        paint = image.convert("RGBA").resize(original.size, Image.Resampling.LANCZOS)
    rgb = np.asarray(paint.convert("RGB"), dtype=np.float32)
    peak = rgb.max(axis=2)
    warm = np.clip((rgb[:, :, 0] - rgb[:, :, 2] - 12) / 24, 0, 1)
    midtone = np.clip((234 - peak) / 28, 0, 1)
    saturation_trim = warm * (0.13 if name == "train" else 0.17 * midtone)
    rgb += (peak[..., None] - rgb) * saturation_trim[..., None]
    if name == "blocks":
        rgb -= (warm * np.clip((peak - 225) / 20, 0, 1) * 7)[..., None]
    else:
        rgb[:, :, 1] += warm * midtone * 4
    paint = Image.fromarray(np.uint8(np.clip(np.rint(rgb), 0, 255))).convert("RGBA")
    mask = mask.filter(ImageFilter.MinFilter(5))
    mask = ImageChops.subtract(mask, watermark_mask(original.size))
    return Image.composite(paint, warmed, inside(mask, 9)), mask


def main():
    parser = argparse.ArgumentParser(description="?????????????")
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    report = {}
    for name in PAPER:
        item = SOURCES[name]
        source = output / f"{name}.png"
        blob = f"{item['commit']}:{item['source']}"
        with source.open("wb") as stream:
            subprocess.run(["git", "show", blob], cwd=HERE, stdout=stream, check=True)
        assert sha(source) == item["source_sha256"], source
        with Image.open(source) as im:
            base = im.convert("RGBA")
            icc = im.info.get("icc_profile")
        protected = binary_mask(base.size, PROTECTED[name])
        result, paper = warm_paper(name, base, protected)
        allowed = paper
        if name in {"blocks", "train"}:
            result, wood = edit_furniture(name, base, result)
            allowed = ImageChops.lighter(paper, wood)
            wood.save(output / f"{name}-wood-allowed.png")
        keep = np.asarray(allowed) == 0
        changed = np.any(np.asarray(base) != np.asarray(result), axis=2)
        assert not np.any(changed & keep)
        assert base.getchannel("A").tobytes() == result.getchannel("A").tobytes()
        path = output / f"{name}-final.png"
        result.save(path, icc_profile=icc)
        paper.save(output / f"{name}-paper-allowed.png")
        allowed.save(output / f"{name}-allowed.png")
        report[name] = {"source_sha256": sha(source), "output_sha256": sha(path),
                        "protected_pixels": int(keep.sum()), "changed_protected_pixels": int((changed & keep).sum()),
                        "changed_pixels": int(changed.sum()), "canvas": base.size}
    (output / "pixel-verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
