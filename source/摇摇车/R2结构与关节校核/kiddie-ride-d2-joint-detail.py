"""按 R2 及透视参考的同一比例输出 Q、远侧罩壁接口的局部剖示。"""

import argparse
import runpy
from math import pi
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DIR = Path(__file__).resolve().parent
MODEL = runpy.run_path(str(DIR / 'kiddie-ride-d2-perspective.py'))
R2 = MODEL['R2']


def main(font_path, font_index):
    board = Image.new('RGB', (1100, 650), '#e7efee')
    draw = ImageDraw.Draw(board)
    ink = '#173645'
    green = '#188375'
    orange = '#c36b21'
    blue = '#3563a2'
    bg = '#f6faf9'
    gray = '#758d9a'

    def label(x, y, text, size=21):
        draw.text((x, y), text, font=ImageFont.truetype(font_path, size, index=font_index), fill=ink)

    def rectangle(project, left, right, bottom, top, fill, outline=None):
        points = (project(left, top), project(right, bottom))
        draw.rectangle(points, fill=fill, outline=outline, width=2)

    label(24, 12, 'D2 车底局部剖示｜Q 双叉耳与远侧驱动舱',30)
    label(25, 56, '沿用 R2 几何。横向指左右，纵向指车头到车尾。所有尺寸均为示意比例。',19)
    draw.rounded_rectangle((24, 97, 534, 609), radius=14, fill=bg)
    draw.rounded_rectangle((548, 97, 1076, 609), radius=14, fill=bg)
    label(43, 111, 'Q 局部正视｜从车头看向车尾',23)
    label(567, 111, '远侧壁纵剖｜沿横向看向固定驱动舱',23)

    # 正交投影只截取 Q 处一带，省略固定前铰和窗框以看清中间的杆端。
    _, q, theta = R2['solve'](pi / 6)
    def fork_view(y, z):
        return 279+y*470, 442-(z-q[2])*331

    stem_lo = R2['body'](4.40, 0, .22, theta)[2]
    stem_hi = R2['body'](4.40, 0, .68, theta)[2]
    ear_lo = R2['body'](4.40, 0, -.12, theta)[2]
    ear_hi = R2['body'](4.40, 0, .23, theta)[2]
    rectangle(fork_view, -.27, .27, stem_hi, stem_hi+.07, green, ink)
    rectangle(fork_view, -.23, .23, stem_lo, stem_hi, '#297b71', ink)
    for center in (-.17, .17):
        rectangle(fork_view, center-.045, center+.045, ear_lo, ear_hi, green, ink)
    rectangle(fork_view, -.026, .026, q[2]-.20, q[2]+.048, orange, ink)
    rectangle(fork_view, -.224, .224, q[2]-.020, q[2]+.020, '#e6efed', ink)
    label(47, 358, '左耳',18)
    label(455, 358, '右耳',18)
    label(48, 448, 'Q 横销',18)
    label(315, 489, '连杆上端',18)
    draw.line((96,370,*fork_view(-.17,q[2]+.10)),fill=ink,width=2)
    draw.line((449,370,*fork_view(.17,q[2]+.10)),fill=ink,width=2)
    draw.line((107,463,*fork_view(-.217,q[2])),fill=ink,width=2)
    draw.line((320,492,*fork_view(.02,q[2]-.135)),fill=ink,width=2)
    label(47, 548, '两侧耳板夹住连杆上端，横销贯穿三者。',19)
    label(47, 577, '双叉耳从活动车架下伸，整组随车身俯仰。',18)

    def wall_view(x, z):
        return 608+(x-3.25)*176, 482-(z-.56)*171

    rectangle(wall_view,3.25,3.99,.56,2.30,'#c8daed',blue)
    rectangle(wall_view,4.84,5.55,.56,2.30,'#c8daed',blue)
    rectangle(wall_view,3.99,4.84,1.49,2.30,'#c8daed',blue)
    rectangle(wall_view,3.15,5.65,.46,.56,'#a0b2b7',ink)
    # 远侧壁平面 y=.76 与减速箱相交，因此这里画箱体剖面和轴的端视圆。
    rectangle(wall_view,4.11,4.72,.56,1.30,gray,ink)
    x,y = wall_view(R2['O'][0],R2['O'][2])
    draw.ellipse((x-7,y-7,x+7,y+7),fill=ink,outline='#e6efed',width=2)
    label(878, 394, 'O 横向输出轴',18)
    draw.line((874,413,x+8,y),fill=ink,width=2)
    label(883, 451, '固定减速箱',18)
    draw.line((878,462,*wall_view(4.71,.80)),fill=ink,width=2)
    label(609, 151, '固定罩上沿，罩顶保持开口',18)
    draw.line((742,177,*wall_view(4.17,2.30)),fill=ink,width=2)
    label(609, 307, '侧壁低位接口',17)
    draw.line((709,323,*wall_view(4.01,1.43)),fill=ink,width=2)
    label(568, 548, '低位接口容纳固定箱体，罩壁从箱体外侧绕开。',18)
    label(568, 577, '箱体与底座相连。罩顶仍保留独立净开口。',18)
    board.save(DIR/'kiddie-ride-d2-joint-detail.png',optimize=True)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font', required=True)
    parser.add_argument('--font-index',type=int,default=0)
    args=parser.parse_args()
    main(args.font,args.font_index)
