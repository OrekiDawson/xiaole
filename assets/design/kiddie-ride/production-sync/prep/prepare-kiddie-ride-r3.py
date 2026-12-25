"""提取共用固定底座，并把 R3 候选轨迹投到已复核的水粉稿画幅。"""
import hashlib
import json
import math
import runpy
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
EXPERIMENTS = ROOT.parents[1] / 'experiments'
ART = EXPERIMENTS / '2026-12-25-kiddie-ride-gouache-upgrade'
R3 = EXPERIMENTS / '2026-12-25-ride-swing-r3'
IMAGE = ART / 'review/kiddie-ride-gouache-ride-01-full.png'
SUPERSAMPLE = 3

# 手描路径取自车底裁片。裁片坐标 (0, 0) 对应全幅 (100, 1450)，每单位为 1.5 px。
# 沿原画可见边缘保留底座、面板和脚垫。在机构盖住的部位按实际遮挡留空。
PLINTH = [(18, 438),
    (18, 422, 20, 404, 27, 394), (36, 369, 62, 290, 74, 272),
    (86, 255, 105, 252, 139, 242), (189, 231, 223, 225, 270, 217),
    (268, 222, 267, 229, 265, 234), (252, 232, 251, 237, 251, 240),
    (241, 241, 235, 246, 237, 256), (238, 262, 247, 264, 258, 266),
    (322, 279, 429, 298, 483, 306), (511, 306, 534, 298, 539, 289),
    (544, 274, 539, 267, 519, 262), (518, 257, 517, 251, 516, 246),
    (533, 247, 537, 223, 528, 219), (523, 215, 520, 215, 514, 213),
    (511, 204, 503, 198, 496, 196), (529, 190, 557, 186, 583, 181),
    (583, 201, 582, 231, 585, 245), (587, 252, 599, 254, 611, 256),
    (647, 266, 704, 284, 729, 289), (739, 294, 746, 291, 757, 289),
    (813, 275, 892, 258, 926, 248), (931, 247, 935, 245, 938, 241),
    (949, 247, 954, 263, 957, 280), (963, 303, 970, 332, 972, 353),
    (976, 372, 967, 377, 951, 385), (954, 391, 958, 399, 960, 406),
    (963, 419, 904, 428, 885, 419), (880, 417, 881, 412, 888, 405),
    (816, 429, 648, 493, 560, 512), (562, 519, 569, 532, 570, 539),
    (575, 552, 516, 564, 487, 553), (474, 551, 468, 547, 472, 535),
    (475, 525, 478, 516, 483, 512), (350, 506, 230, 496, 113, 481),
    (114, 486, 117, 490, 108, 495), (86, 503, 54, 498, 37, 490),
    (28, 487, 33, 478, 34, 471), (35, 466, 36, 460, 39, 456),
    (26, 453, 17, 449, 18, 438)]


def plinth_layer(source):
    size = tuple(d * SUPERSAMPLE for d in source.size)
    mask = Image.new('L', size)
    points = [PLINTH[0]]
    for x1, y1, x2, y2, x3, y3 in PLINTH[1:]:
        x0, y0 = points[-1]
        for step in range(1, 17):
            t = step / 16
            u = 1 - t
            x = u**3*x0 + 3*u*u*t*x1 + 3*u*t*t*x2 + t**3*x3
            y = u**3*y0 + 3*u*u*t*y1 + 3*u*t*t*y2 + t**3*y3
            points.append((x, y))
    polygon = [(round((100 + 1.5*x)*SUPERSAMPLE), round((1450 + 1.5*y)*SUPERSAMPLE))
               for x, y in points]
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    mask = mask.resize(source.size, Image.Resampling.LANCZOS)
    bounds = mask.getbbox()
    layer = source.crop(bounds)
    layer.putalpha(mask.crop(bounds))
    return layer, bounds


def rotate(point, angle):
    x, z = point
    c, s = math.cos(angle), math.sin(angle)
    return c*x - s*z, s*x + c*z


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def build_tracks(calibration, mechanics):
    origin = calibration['fixed']['front_pivot']
    # 标定表按行记录 X、Z 的像素方向向量。
    (m00, m10), (m01, m11) = calibration['fit_xz_to_image']
    det = m00*m11 - m01*m10
    ax, ay = origin
    z0 = mechanics['A'][2]

    def project(point):
        x, z = point
        return ax + m00*x + m01*(z-z0), ay + m10*x + m11*(z-z0)

    def locate(point):
        x, y = point[0]-ax, point[1]-ay
        return ((m11*x - m01*y)/det, (-m10*x + m00*y)/det)

    source_drive = read_json(ART / 'kiddie-ride-gouache-drive.json')
    old_p, old_q, _ = mechanics['solve'](math.radians(30), 0.23, mechanics['ROD_BASE'])
    old_o = mechanics['O'][0], mechanics['O'][2]
    source_pins = source_drive['extremes']['reference']
    registration = {name: math.dist(project(point), pixel) for name, point, pixel in (
        ('O', old_o, source_drive['O']), ('P', old_p, source_pins['P']),
        ('Q', old_q, source_pins['Q'])
    )}
    assert max(registration.values()) < 4.35, 'R2 基准帧的轴销投影偏离原画'

    reference = calibration['frames'][0]
    reference_pitch = math.radians(reference['pitch_deg'])
    local = {key: rotate(locate(point), -reference_pitch)
             for key, point in reference['contacts'].items()}
    fixed = {**calibration['fixed'], 'O_projected': project((mechanics['O'][0], mechanics['O'][2]))}
    variants = []
    for angle in (8, 10):
        variant = mechanics['make_variant'](angle)
        sweep = mechanics['checks'](variant)
        radius = variant['eccentric_radius']
        rod = variant['rod_length']
        lift = variant['body_lift']
        assert abs(sweep['amplitude_deg'] - angle) < 0.005
        assert min(sweep[k] for k in ('platform_guard_clearance', 'skirt_guard_overlap',
                                     'skirt_guard_x_margin', 'well_clearance')) > 0
        max_rod_error = 0
        frames = []
        for frame in range(73):
            phase = mechanics['crank'](frame)
            pin, fork, pitch = mechanics['solve'](phase, radius, rod)
            max_rod_error = max(max_rod_error, abs(math.dist(pin, fork) - rod))
            assert abs(math.dist((0, z0), fork) - variant['lever']) < 1e-12
            seat_mount = {name: project(mechanics['body_pt'](x, z, pitch, lift))
                          for name, (x, z) in local.items()}
            frames.append({'t_s': frame / mechanics['FPS'], 'phase_rad': phase,
                           'pitch_deg': math.degrees(pitch), 'P': project(pin), 'Q': project(fork),
                           'contact_anchors_px': seat_mount})
        assert max_rod_error < 1e-12
        for first, last in ((frames[0], frames[-1]), (frames[24], frames[48])):
            for key in ('P', 'Q'):
                assert math.dist(first[key], last[key]) < 1e-8
            for key, anchor in first['contact_anchors_px'].items():
                assert math.dist(anchor, last['contact_anchors_px'][key]) < 1e-8
        variants.append({'parameters': variant, 'sweep': sweep,
                         'max_sampled_rod_error': max_rod_error, 'frames': frames})
    return {'canvas': calibration['canvas'], 'source_sha256': calibration['source_sha256'],
            'reference_registration_error_px': registration, 'fixed_anchors_px': fixed, 'variants': variants}



def export_projection_preview(source, tracks):
    """原画灰显用于标定，彩线是 R3 轴销和连杆投影。"""
    box = (440, 1375, 1560, 2250)
    width = 384
    scale = width / (box[2] - box[0])
    height = round((box[3] - box[1]) * scale)
    top = 32
    crop = source.crop(box).convert('RGB').resize((width, height), Image.Resampling.LANCZOS)
    crop = Image.blend(ImageOps.grayscale(crop).convert('RGB'), Image.new('RGB', crop.size, '#f7f1e7'), 0.61)
    palette = {'A': '#254f65', 'O': '#254f65', 'P': '#ad4b14', 'Q': '#2c6746'}
    font = ImageFont.load_default(size=14)
    a = tracks['fixed_anchors_px']['front_pivot']
    o = tracks['fixed_anchors_px']['O_projected']
    frames = []

    for i in range(73):
        frame = Image.new('RGB', (width*2 + 1, height + top), '#faf6ee')
        draw = ImageDraw.Draw(frame)
        for offset, data in zip((0, width+1), tracks['variants']):
            frame.paste(crop, (offset, top))

            def screen(point):
                return ((point[0] - box[0])*scale + offset, (point[1] - box[1])*scale + top)

            values = data['frames'][i]
            points = {name: screen(point) for name, point in
                      {'A': a, 'O': o, 'P': values['P'], 'Q': values['Q']}.items()}
            draw.line([screen(sample['P']) for sample in data['frames'][24:49]],
                      fill='#bd9e7d', width=1)
            draw.line((points['A'], points['Q']), fill='#527668', width=2)
            draw.line((points['O'], points['P']), fill='#436678', width=2)
            draw.line((points['P'], points['Q']), fill='#ad4b14', width=3)
            for name, (x, y) in points.items():
                draw.ellipse((x-3, y-3, x+3, y+3), fill=palette[name], outline='#fff9ed')
                label_side = -18 if name in ('A', 'O') else 5
                draw.text((x+label_side, y-13), name, font=font, fill=palette[name],
                          stroke_width=2, stroke_fill='#f9f5ed')
            name = data['parameters']['name']
            draw.text((offset+10, 8), f"{name}  |  {values['t_s']:.1f} s  |  {values['pitch_deg']:+.2f} deg",
                      font=font, fill='#254156')
        frames.append(frame)

    delay = [100] * len(frames)
    delay[0] = delay[-1] = 750
    frames[0].save(ROOT / 'kiddie-ride-r3-projection-preview.gif', save_all=True,
                   append_images=frames[1:], duration=delay, loop=0, optimize=True)


def main():
    calibration = read_json(ART / 'kiddie-ride-gouache-contacts.json')
    digest = hashlib.sha256(IMAGE.read_bytes()).hexdigest()
    assert digest == calibration['source_sha256'], '水粉原画与接触表版本不一致'
    source = Image.open(IMAGE).convert('RGBA')
    assert list(source.size) == calibration['canvas']
    layer, bounds = plinth_layer(source)
    rgb_diff = ImageChops.difference(layer.convert('RGB'), source.crop(bounds).convert('RGB'))
    assert rgb_diff.getbbox() is None
    layer.save(ROOT / 'kiddie-ride-fixed-plinth-visible.png')
    dump(ROOT / 'kiddie-ride-fixed-plinth-visible.json', {
        'source_sha256': digest, 'canvas': list(source.size), 'bounds_px': bounds,
        'parent': 'fixed_base', 'coverage': 'visible_plinth_only',
        'includes': ['controls', 'lamps', 'speaker', 'feet'],
        'excludes': ['ground_shadow', 'front_hinge', 'guard_and_drive'],
    })
    tracks = build_tracks(calibration, runpy.run_path(str(R3 / 'ride-swing-r3.py')))
    dump(ROOT / 'kiddie-ride-r3-projected-candidates.json', tracks)
    export_projection_preview(source, tracks)
    print(f'底座裁片 {bounds}。两档各 73 帧与 1440 相位复核通过。')


if __name__ == '__main__':
    main()
