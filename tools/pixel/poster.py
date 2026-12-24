# -*- coding: utf-8 -*-
"""生成预览海报 preview/xiaojingtong_overview.png 与动态预览 GIF。"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "pixel", "xiaojingtong-pet")
sys.path.insert(0, HERE)
import anims  # noqa: E402
import petart as A  # noqa: E402

PREVIEW = os.path.join(ROOT, 'preview')
FONT_BOLD = r'C:\Windows\Fonts\msyhbd.ttc'
FONT_REG = r'C:\Windows\Fonts\msyh.ttc'

CARDS = [
    ('idle', 0, '待机 · 眨眼轻摇'),
    ('idle-look', 8, '小剧场 · 左顾右盼'),
    ('idle-spout', 9, '小剧场 · 徽章吐泡泡'),
    ('thinking', 4, '思考 · 托腮歪头'),
    ('typing', 1, '工作① · 认真敲电脑'),
    ('building', 10, '工作③ · 搭积木塔'),
    ('music', 2, '工作②/协作① · 戴耳机'),
    ('conducting', 5, '协作② · 平板指挥'),
    ('error', 2, '困难 · 挠头问号'),
    ('happy', 2, '完成 · 举双手欢呼'),
    ('smile-hearts', 3, '彩蛋 · 捧脸冒爱心'),
    ('thumbs-up', 1, '彩蛋 · 眨眼点赞'),
    ('notification', 0, '通知 · 挥手感叹号'),
    ('compacting', 2, '整理 · 扫帚扫地'),
    ('carrying', 1, '搬运 · 抱一摞书'),
    ('sleeping', 2, '打盹 · Zzz'),
    ('waking', 4, '醒来 · 伸懒腰'),
    ('roam', 1, '游走 · 蹦蹦跳'),
    ('poke-left', 3, '互动 · 戳左捂手'),
    ('poke-right', 4, '互动 · 戳右眨眼'),
    ('tickle', 3, '互动 · 挠痒大笑'),
    ('drag', 1, '互动 · 拎起手忙脚乱'),
]


def build_frames():
    out = {}
    for name, fn, title, role in anims.ANIMS:
        frames, loop = fn()
        out[name] = ([im for im, _ in frames], [ms for _, ms in frames], loop)
    return out


def poster(all_frames):
    Z = 2
    cw, ch = 165, 208
    gap = 10
    cols = 6
    rows = (len(CARDS) + cols - 1) // cols
    margin = 26
    top = 86
    W = margin * 2 + cols * cw + (cols - 1) * gap
    H = top + rows * ch + (rows - 1) * gap + margin + 18
    img = Image.new('RGBA', (W, H), (232, 243, 255, 255))
    d = ImageDraw.Draw(img)
    # 顶部柔光装饰
    for i in range(10):
        d.ellipse((-80 + i * 60, -110, 320 + i * 60, 80), fill=(232, 243, 255, 255), outline=None)
    f_title = ImageFont.truetype(FONT_BOLD, 34)
    f_sub = ImageFont.truetype(FONT_REG, 14)
    f_card = ImageFont.truetype(FONT_BOLD, 14)
    f_key = ImageFont.truetype(FONT_REG, 10)
    d.text((margin, 18), '小鲸童 Deepy Boy', font=f_title, fill=(27, 35, 66, 255))
    d.text((margin + 318, 34), '原创像素桌宠 · DSH Go 宠物包', font=f_sub, fill=(45, 90, 165, 255))
    d.text((margin, 60), '11 个状态动画 + 2 个待机小剧场 + 2 个彩蛋 + 4 个互动反应 + 分级工作/协作动画 · 共 22 段 226 帧',
           font=f_sub, fill=(60, 82, 120, 255))
    # 鲸鱼小图标装饰在右上
    d.text((W - margin - 190, 24), '小蜂巢指挥员 · 听雨（dsh-2）制', font=ImageFont.truetype(FONT_REG, 12), fill=(90, 115, 160, 255))
    for i, (name, idx, label) in enumerate(CARDS):
        frames = all_frames[name][0]
        im = frames[idx % len(frames)]
        r, c = divmod(i, cols)
        x = margin + c * (cw + gap)
        y = top + r * (ch + gap)
        d.rounded_rectangle((x, y, x + cw, y + ch), radius=14, fill=(250, 253, 255, 255), outline=(180, 210, 242, 255), width=1)
        big = im.resize((A.W * Z, A.H * Z), Image.NEAREST)
        # 居中裁剪到卡片宽度
        img.alpha_composite(big, (x + (cw - A.W * Z) // 2, y + 2))
        tw = d.textlength(label, font=f_card)
        d.text((x + (cw - tw) / 2, y + 180), label, font=f_card, fill=(27, 35, 66, 255))
    out = os.path.join(PREVIEW, 'xiaojingtong_overview.png')
    img.convert('RGB').save(out, optimize=True)
    print('poster saved', out, img.size)


def gif(all_frames):
    # 演示顺序：待机 → 思考 → 敲电脑 → 欢呼 → 困惑 → 听歌 → 平板指挥 → 打盹 → 醒来 → 挠痒 → 待机
    order = [('idle', 1), ('thinking', 1), ('typing', 1), ('happy', 2), ('error', 1), ('music', 1),
             ('conducting', 1), ('sleeping', 2), ('waking', 1), ('tickle', 1), ('idle', 1)]
    Z = 2
    bg = (232, 243, 255, 255)
    frames_out, durs = [], []
    for name, loops in order:
        imgs, durs_ms, _ = all_frames[name]
        # waking 是单次动画；其他循环 1~2 遍
        if not all_frames[name][2]:
            loops = 1
        for _ in range(loops):
            for im, ms in zip(imgs, durs_ms):
                frames_out.append(im.resize((A.W * Z, A.H * Z), Image.NEAREST))
                durs.append(max(30, int(ms)))
    base = Image.new('RGBA', (A.W * Z, A.H * Z), bg)
    flat = []
    for im in frames_out:
        f = base.copy()
        f.alpha_composite(im)
        flat.append(f.convert('RGB'))
    # 统一调色板，避免闪烁
    pal = flat[0].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    quant = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in flat]
    out = os.path.join(PREVIEW, 'xiaojingtong_demo.gif')
    quant[0].save(out, save_all=True, append_images=quant[1:], duration=durs, loop=0, optimize=False, disposal=2)
    print('gif saved', out, os.path.getsize(out), 'bytes', len(flat), 'frames')


if __name__ == '__main__':
    all_frames = build_frames()
    poster(all_frames)
    gif(all_frames)
