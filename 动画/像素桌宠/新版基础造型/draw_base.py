"""Draw Xiaole's standing pixel-art base and a 1x/2x/3x review sheet."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def standing():
    sprite = Image.new('RGBA', (80, 90))
    ink = ImageDraw.Draw(sprite)
    outline = '#34313a'
    hair = '#29252a'
    hair_light = '#41373a'
    skin = '#f0ba90'
    skin_light = '#f9cea7'
    skin_shadow = '#d98a69'
    porcelain = '#f6eddd'
    cloth_shadow = '#c5ccd0'
    blue = '#49779a'
    blue_dark = '#355576'
    navy = '#36465f'
    navy_dark = '#273348'

    # Shins, sock cuffs and sneakers share a single sole baseline.
    for x in (31, 42):
        ink.polygon([(x, 61), (x+7, 61), (x+6, 73), (x+6, 76), (x, 76), (x-1, 72)], fill=skin_shadow)
        ink.polygon([(x+1, 63), (x+6, 64), (x+5, 72), (x+4, 76), (x+1, 75)], fill=skin)
        ink.rectangle((x, 74, x+6, 78), fill=porcelain)
        ink.line([(x, 74), (x+6, 74)], fill=blue_dark)
        ink.line([(x, 76), (x+6, 76)], fill=blue)

    ink.polygon([(31, 77), (37, 77), (39, 81), (38, 83), (25, 83), (24, 81), (27, 78)], fill=navy_dark)
    ink.polygon([(42, 77), (48, 77), (52, 79), (54, 81), (53, 83), (41, 83), (40, 81)], fill=navy_dark)
    ink.polygon([(27, 80), (31, 78), (36, 78), (37, 81), (26, 81)], fill=blue)
    ink.polygon([(42, 78), (47, 78), (52, 80), (51, 81), (42, 81)], fill=blue)
    ink.line([(25, 82), (38, 82)], fill=porcelain)
    ink.line([(41, 82), (53, 82)], fill=porcelain)
    ink.line([(29, 79), (32, 80)], fill=porcelain)
    ink.line([(46, 80), (49, 79)], fill=porcelain)

    # Shorts remain distinct from the jacket hem at the intended display size.
    ink.polygon([(29, 51), (50, 51), (52, 64), (41, 66), (39, 62), (37, 66), (28, 65)], fill=navy_dark)
    ink.polygon([(31, 54), (47, 54), (50, 63), (42, 64), (40, 59), (38, 59), (36, 64), (30, 63)], fill=navy)
    ink.line([(30, 56), (29, 62)], fill=cloth_shadow)
    ink.line([(48, 55), (50, 62)], fill=cloth_shadow)

    # Jacket and relaxed arms. The white shoulder panels and zipper carry the silhouette.
    ink.polygon([(34, 34), (45, 34), (53, 38), (56, 45), (58, 53), (55, 56), (51, 54),
                 (50, 56), (30, 56), (28, 53), (27, 56), (22, 55), (21, 51), (23, 42), (26, 37)], fill=blue_dark)
    ink.polygon([(28, 37), (33, 35), (39, 38), (46, 35), (51, 38), (52, 46), (49, 46),
                 (48, 53), (31, 53), (30, 45), (26, 45)], fill=blue)
    ink.polygon([(27, 38), (33, 36), (36, 37), (30, 41), (28, 46), (23, 48), (24, 43)], fill=porcelain)
    ink.polygon([(45, 36), (51, 38), (53, 42), (55, 47), (51, 47), (48, 42), (43, 39)], fill=porcelain)
    ink.line([(26, 41), (24, 46), (24, 50)], fill=cloth_shadow)
    ink.line([(52, 42), (54, 47), (55, 51)], fill=cloth_shadow)
    ink.line([(31, 49), (34, 47)], fill=blue_dark)
    ink.line([(48, 49), (45, 47)], fill=blue_dark)
    ink.line([(39, 39), (39, 54)], fill=porcelain)
    ink.point((40, 41), fill='#d8b98f')
    ink.line([(32, 54), (47, 54)], fill='#6286a0')
    ink.polygon([(22, 54), (27, 54), (27, 58), (25, 60), (22, 59), (21, 57)], fill=skin_shadow)
    ink.polygon([(23, 55), (26, 55), (25, 58), (23, 58)], fill=skin)
    ink.polygon([(52, 54), (57, 53), (58, 57), (56, 60), (53, 59), (52, 57)], fill=skin_shadow)
    ink.polygon([(53, 55), (56, 54), (57, 57), (55, 58), (53, 57)], fill=skin)
    ink.line([(22, 54), (26, 54)], fill=navy_dark)
    ink.line([(53, 54), (57, 53)], fill=navy_dark)

    # Collar, ears and cheeks. The separated collar remains visible beneath the chin.
    ink.polygon([(36, 31), (43, 31), (44, 37), (40, 40), (36, 38), (35, 35)], fill=skin_shadow)
    ink.polygon([(35, 34), (38, 37), (39, 39), (34, 37), (33, 35)], fill=blue_dark)
    ink.polygon([(44, 34), (46, 35), (45, 37), (40, 39), (41, 37)], fill=blue_dark)
    ink.polygon([(26, 19), (27, 14), (31, 10), (37, 8), (43, 9), (49, 12), (52, 17), (52, 25),
                 (50, 29), (46, 33), (42, 35), (36, 35), (32, 33), (29, 30), (27, 26)], fill=skin_shadow)
    ink.polygon([(28, 21), (31, 15), (36, 12), (44, 12), (49, 16), (50, 22), (49, 28),
                 (46, 31), (42, 34), (37, 34), (33, 32), (30, 29)], fill=skin)
    ink.polygon([(31, 21), (37, 17), (45, 17), (48, 21), (48, 26), (45, 30), (41, 32),
                 (36, 32), (32, 29), (31, 26)], fill=skin_light)
    ink.ellipse((25, 23, 30, 28), fill=skin_shadow)
    ink.ellipse((49, 23, 54, 28), fill=skin_shadow)
    ink.line([(26, 24), (27, 26)], fill=skin)
    ink.line([(52, 24), (52, 26)], fill=skin)

    # Black short hair, directional fringe and a short off-centre tuft from HEAD-ARK55-01.
    ink.polygon([(25, 19), (27, 15), (24, 16), (27, 12), (30, 10), (27, 10), (32, 7), (36, 7),
                 (33, 6), (39, 6), (42, 7), (44, 5), (46, 5), (44, 8), (48, 8), (53, 12),
                 (51, 12), (54, 16), (53, 21), (52, 25), (49, 22), (48, 18), (47, 17), (42, 20),
                 (44, 15), (39, 19), (36, 22), (38, 17), (33, 21), (31, 23), (31, 19), (29, 23),
                 (27, 24), (27, 20), (25, 22)], fill=hair)
    ink.polygon([(29, 12), (32, 9), (38, 8), (41, 9), (37, 10), (32, 13), (31, 16), (31, 13)], fill=hair_light)
    ink.polygon([(43, 9), (47, 9), (51, 12), (51, 15), (48, 12), (46, 11)], fill=hair_light)
    ink.line([(29, 15), (27, 18), (27, 20)], fill='#352e32')
    ink.line([(35, 10), (33, 12)], fill='#554645')

    # Soft brown eyes with a warm catchlight. Keep the brow and cheek shapes compact.
    ink.line([(32, 22), (34, 21), (36, 22)], fill='#735146')
    ink.line([(43, 22), (45, 21), (47, 22)], fill='#735146')
    ink.polygon([(32, 24), (33, 23), (35, 23), (37, 24), (36, 26), (33, 26)], fill=porcelain)
    ink.polygon([(42, 24), (44, 23), (46, 23), (47, 24), (46, 26), (43, 26)], fill=porcelain)
    ink.ellipse((33, 23, 35, 26), fill='#51352d')
    ink.ellipse((44, 23, 46, 26), fill='#51352d')
    ink.point((34, 24), fill=porcelain)
    ink.point((45, 24), fill=porcelain)
    ink.line([(32, 27), (34, 27)], fill='#e99b81')
    ink.line([(46, 27), (48, 27)], fill='#e99b81')
    ink.point((39, 27), fill=skin_shadow)
    ink.line([(37, 29), (38, 30), (41, 30), (42, 29)], fill='#a96050')
    ink.line([(38, 32), (41, 32)], fill=skin)
    ink.point((39, 31), fill=skin_light)
    ink.point((25, 81), fill=outline)
    return sprite


def review_sheet(sprite):
    sheet = Image.new('RGB', (632, 324), '#f4ecde')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=13)
    for scale, left, width, background in (
        (1, 16, 112, '#fff9ee'),
        (2, 140, 188, '#e8ded1'),
        (3, 340, 276, '#353943'),
    ):
        draw.rectangle((left, 36, left+width-1, 310), fill=background)
        draw.text((left, 13), f'{scale}x  /  {80*scale} x {90*scale}', font=font, fill='#393238')
        sample = sprite.resize((80*scale, 90*scale), Image.Resampling.NEAREST)
        sheet.paste(sample, (left+(width-sample.width)//2, 48+(270-sample.height)//2), sample)
    return sheet


if __name__ == '__main__':
    output = Path(__file__).resolve().parent
    sprite = standing()
    sprite.save(output / 'standing-base.png')
    review_sheet(sprite).save(output / 'standing-preview.png')