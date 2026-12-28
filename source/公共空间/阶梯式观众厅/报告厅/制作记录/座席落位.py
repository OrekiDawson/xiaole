from collections import defaultdict
from pathlib import Path
from random import Random
from xml.etree import ElementTree as ET
import argparse

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter


def read_plan(file_path):
    rows = defaultdict(list)
    bays = []
    for element in ET.parse(file_path).iter():
        kind = element.get('class')
        if kind not in {'seat', 'reserve'}:
            continue
        x, y, width, depth = (float(element.get(key)) for key in ('x', 'y', 'width', 'height'))
        if kind == 'seat':
            rows[y].append((x + width / 2, width))
        else:
            bays.append((x, y, width, depth))
    blocks = [sorted(row) for _, row in sorted(rows.items())]
    assert len(blocks) == 18 and len(bays) == 4
    for row in blocks:
        starts = [0] + [i for i in range(1, len(row)) if row[i][0] - row[i - 1][0] > 15]
        assert [b - a for a, b in zip(starts, starts[1:] + [len(row)])] == [6, 10, 6]
    return blocks


def make_sprite(source):
    crop = (294, 850, 337, 899)
    chair = source.crop(crop).convert('RGBA')
    border = [(298,865),(302,858),(309,855),(326,854),(331,858),(333,869),(333,882),
              (331,888),(333,893),(333,897),(328,898),(326,894),(326,889),(305,889),
              (305,893),(303,898),(298,898),(297,896),(300,890),(296,886),(295,874)]
    mask = Image.new('L', chair.size)
    pen = ImageDraw.Draw(mask)
    pen.polygon([(x - crop[0], y - crop[1]) for x, y in border], fill=255)
    chair.putalpha(mask.filter(ImageFilter.GaussianBlur(.58)))
    return chair.crop(mask.getbbox())


def rebuild_view(source, all_rows):
    width, height = source.size
    ratio = width / 1093
    assert abs(height / ratio - 820) < 1
    rgb = source.convert('RGB')
    floor = Image.new('RGB', rgb.size)
    pen = ImageDraw.Draw(floor)
    cover = Image.new('L', rgb.size)
    matte = ImageDraw.Draw(cover)
    rng = Random(3030)

    def scaled(x, y):
        return round(x * ratio), round(y * ratio)

    def polygon(layer, vertices, fill):
        layer.polygon([scaled(x, y) for x, y in vertices], fill=fill)

    def half_width(y):
        return 358 + (y - 274) * .345

    def project_x(x, y):
        center = 567 + (y - 274) * .033
        return center + (x - 270) / 185 * half_width(y)

    def floor_band(top, bottom, left_top, right_top, left_bottom, right_bottom, tone):
        perimeter = [(left_top,top),(right_top,top),(right_bottom,bottom),(left_bottom,bottom)]
        polygon(matte,perimeter,255)
        polygon(pen,perimeter,tone)

    floor_band(248,415,243,849,201,891,(230,196,157))
    floor_band(460,681,195,894,145,948,(227,190,154))
    front_y = [274,290,307,323,340,357,374,392,410]
    rear_y = [486,508,531,554,577,600,624,648,673]
    cuts = front_y + rear_y
    for section, band in enumerate((front_y,rear_y)):
        for i,y in enumerate(band):
            shade = rng.randrange(-2, 3)
            riser = 4.1 + section*1.2 + i*.1
            old_y = band[i-1] if i else (248 if section==0 else 460)
            bounds = (98.5,441.5)
            out_left = project_x(bounds[0], y)
            out_right = project_x(bounds[1], y)
            top_tone = (233+shade,201+shade,164+shade)
            under_tone = (184+shade,146+shade,113+shade)
            edge_tone = (255,228+shade,198+shade)
            polygon(pen,[(out_left,old_y),(out_right,old_y),(out_right,y-riser),(out_left,y-riser)],top_tone)
            polygon(pen,[(out_left,y-riser),(out_right,y-riser),(out_right,y),(out_left,y)],under_tone)
            polygon(pen,[(out_left,y-riser-1.6),(out_right,y-riser-1.6),(out_right,y-riser),(out_left,y-riser)],edge_tone)
            if i:
                # The two longitudinal aisles split the seat-riser into two treads.
                inset = (old_y+y)/2
                for start, stop in ((186,202),(319,335)):
                    a,b = project_x(start,inset),project_x(stop,inset)
                    polygon(pen,[(a,inset),(b,inset),(b,inset+2.8),(a,inset+2.8)],(196+shade,161+shade,129+shade))
                    polygon(pen,[(a,inset-.9),(b,inset-.9),(b,inset),(a,inset)],(248,217+shade,187+shade))
    # A seeded fine-grain field and broad wash soften the reconstructed wood tones.
    small = Image.new('L',(92,70))
    small.putdata([rng.randrange(104,153) for _ in range(92*70)])
    wash = small.resize(rgb.size,Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(2))
    grain = Image.new('L',rgb.size)
    grain.putdata([rng.randrange(0,25) for _ in range(width*height)])
    blend = Image.new('RGB', rgb.size)
    channels = iter(floor.tobytes())
    pixels = zip(channels, channels, channels)
    blend.putdata([tuple(max(0,min(255,c + (w-128)//4 + (g-12)//3)) for c in p)
                  for p,w,g in zip(pixels, wash.tobytes(), grain.tobytes())])
    rgb = Image.composite(blend,rgb,cover.filter(ImageFilter.GaussianBlur(1.45)))
    sprite = make_sprite(source)
    for y,seats in zip(cuts,all_rows,strict=True):
        shadows = Image.new('RGBA',rgb.size)
        sp = ImageDraw.Draw(shadows)
        placements = []
        for x, seat_w in seats:
            px,py = scaled(project_x(x,y),y-.5)
            sw = round(seat_w * (half_width(y)/185) * ratio * 1.30)
            h = round((23+.019*(y-274)) * ratio)
            sp.ellipse((px-sw*.48,py-h*.29,px+sw*.64,py+h*.13),fill=(72,52,30,92))
            placements.append((px,py,sw,h))
        rgb = Image.alpha_composite(rgb.convert('RGBA'),shadows.filter(ImageFilter.GaussianBlur(1.5)))
        for px,py,sw,h in placements:
            c = ImageEnhance.Brightness(sprite).enhance(0.98 + rng.random()*.10)
            c = c.resize((sw,h),Image.Resampling.LANCZOS)
            rgb.alpha_composite(c,(px-sw//2,py-h))
    return rgb.convert('RGB')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('plan',type=Path)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    with Image.open(args.source) as original:
        proof = rebuild_view(original,read_plan(args.plan))
        info = {}
        if 'icc_profile' in original.info:
            info['icc_profile'] = original.info['icc_profile']
        if 'exif' in original.info:
            info['exif'] = original.info['exif']
        proof.save(args.output,**info)


if __name__ == '__main__':
    main()
