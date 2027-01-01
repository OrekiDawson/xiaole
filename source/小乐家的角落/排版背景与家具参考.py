"""从现行正式原画排版背景与家具图板。"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from technical_fonts import misans

WIDTH = 840
MARGIN = 46
BODY_WIDTH = WIDTH - MARGIN * 2
PAPER = '#f9f1e5'
INK = '#34382f'
SUB = '#514842'
RULE = '#d9c8ad'


class Board:
    def __init__(self, title, subtitle):
        self.image = Image.new('RGB', (WIDTH, 2400), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.y = 44
        self.label(title, 59, title=True)
        self.label(subtitle, 35, color=SUB)
        self.y += 15
        self.draw.line((MARGIN, self.y, WIDTH - MARGIN, self.y), fill=RULE, width=2)
        self.y += 34

    def label(self, text, size=34, *, title=False, color=INK):
        font = misans(size, title=title)
        for line in text.splitlines():
            if self.draw.textlength(line, font=font) > BODY_WIDTH:
                raise ValueError(f'图板文字超出排版宽度：{line}')
            self.draw.text((MARGIN, self.y), line, fill=color, font=font, anchor='lt')
            self.y += size + 16

    def artwork(self, paths, caption):
        gutter = 16
        width = (BODY_WIDTH - gutter * (len(paths) - 1)) // len(paths)
        for index, path in enumerate(paths):
            with Image.open(ROOT / path) as original:
                art = original.convert('RGB')
            art.thumbnail((width, 560), Image.Resampling.LANCZOS)
            left = MARGIN + index * (width + gutter) + (width - art.width) // 2
            self.image.paste(art, (left, self.y))
        self.y += art.height + 22
        self.label(caption, color=SUB)
        self.y += 18

    def palette(self, pairs):
        swatch_width = 92
        step = 78
        font = misans(33)
        for index, (name, color) in enumerate(pairs):
            x = MARGIN + index % 2 * (BODY_WIDTH // 2)
            y = self.y + index // 2 * step
            self.draw.rounded_rectangle((x, y, x + swatch_width, y + 54), 8, fill=color, outline=RULE)
            self.draw.text((x + swatch_width + 15, y + 27), name, fill=INK, font=font, anchor='lm')
        self.y += ((len(pairs) + 1) // 2) * step + 5

    def save(self, filename):
        self.image.crop((0, 0, WIDTH, self.y + 18)).save(HERE / filename, lossless=True, method=6)


def background():
    board = Board('暖纸与背景参考', '人物原画与完整场景')
    board.label('人物原画 · 暖米白纸面', 40, title=True)
    board.artwork([
        'source/小乐的成长相册/初中/升上初中的小乐.png',
        'source/小乐的成长相册/成年/长大后的小乐.png',
    ], '保留淡赭晕染、纸纹和脚下的柔影。')
    board.palette([('纸色参考 #F1E8DC', '#F1E8DC')])
    board.y += 17
    board.label('完整场景 · 让光落进画里', 40, title=True)
    board.artwork([
        'source/小乐常去的公园/儿童无动力游乐区/从网下望向公园游乐区.png',
    ], '树荫跟随设施和地面，前后层次分明。')
    board.artwork(['小乐的日常生活/关灯前钻进被窝.png'], '窗外留冷色，台灯照亮床和桌面。')
    board.save('暖纸与背景参考.webp')


def furniture():
    board = Board('木色与家具参考', '通用暖木桌椅与玩具架')
    board.label('木色与落地影', 40, title=True)
    board.palette([
        ('亮面木色', '#E8C496'), ('受光侧面', '#D4A677'),
        ('背光侧面', '#B48561'), ('桌下阴影', '#967056'),
        ('受光暖色', '#F8E1BC'), ('冷灰投影', '#A8B5C0'),
    ])
    board.label('木纹宜疏，圆角和明暗随光线变化。', color=SUB)
    board.y += 16
    board.label('玩具角的矮桌椅', 40, title=True)
    board.artwork(['source/小乐家的角落/玩具角/玩具角的小木桌.png'],
                  '桌腿用直方腿。椅凳用微撇腿与横撑。\n矮桌面约 55 cm，椅凳座面约 30 cm。')
    board.label('书桌边的高桌椅', 40, title=True)
    board.artwork(['source/小乐家的角落/书桌边/书桌边的小木椅.png'],
                  '桌面高约 60～64 cm，座面高约 38 cm。\n桌下留双膝的净空，双脚能平放落地。')
    board.save('木色与家具参考.webp')


if __name__ == '__main__':
    background()
    furniture()
