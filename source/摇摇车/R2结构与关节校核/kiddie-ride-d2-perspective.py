"""从同一 R2 几何导出 D2 透视补绘图和极位对照。依赖 Pillow。"""

import argparse
import json
import runpy
from math import cos, degrees, hypot, pi, radians, sin, tau
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

DIR = Path(__file__).resolve().parent
R2 = runpy.run_path(str(DIR / 'kiddie-ride-d2-r2-geometry.py'))
A, O = R2['A'], R2['O']
GX, GY, GZ = (R2[k] for k in ('GX', 'GY', 'GZ'))
SX, SY, SZ = (R2[k] for k in ('SX', 'SY', 'SZ'))
FLOOR = R2['FLOOR']
BODY = '#188375'
FIXED = '#667f90'
SKIRT = '#9b58b4'
GUARD = '#3563a2'
INK = '#163343'
BG = '#f6faf9'
WALL = .045


def rgb(color):
    return ImageColor.getrgb(color)


def shade(color, scale):
    return tuple(round(channel * scale) for channel in rgb(color))


class Mesh:
    def __init__(self):
        self.opaque = []
        self.glass = []

    def face(self, vertices, color, alpha=1):
        target = self.opaque if alpha == 1 else self.glass
        for i in range(1, len(vertices) - 1):
            target.append(((vertices[0], vertices[i], vertices[i + 1]), color, alpha))

    def box(self, x, y, z, color, transform=None, alpha=1):
        x0, x1 = x
        y0, y1 = y
        z0, z1 = z
        vertices = [(a, b, c) for c in z for b in y for a in x]
        if transform:
            vertices = [transform(*v) for v in vertices]
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
                 (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        for indices, light in zip(faces, (.68, 1, .82, .76, .93, .72)):
            self.face([vertices[i] for i in indices], shade(color, light), alpha)

    def cylinder_y(self, center, span, radius, color, bore=0):
        x, _, z = center
        count = 28
        ring = lambda h, r: [(x + r * cos(tau * i / count), h,
                              z + r * sin(tau * i / count)) for i in range(count)]
        near, far = (ring(y, radius) for y in span)
        inside = [ring(y, bore) for y in span] if bore else None
        if not inside:
            self.face(near, shade(color, .92))
            self.face(far, shade(color, .78))
        for i in range(count):
            j = (i + 1) % count
            light = .82 + .18 * sin(tau * (i + .5) / count)
            self.face([near[i], near[j], far[j], far[i]], shade(color, light))
            if inside:
                in_near, in_far = inside
                self.face([near[i], near[j], in_near[j], in_near[i]], shade(color, .92))
                self.face([far[i], far[j], in_far[j], in_far[i]], shade(color, .78))
                self.face([in_near[i], in_near[j], in_far[j], in_far[i]], shade(color, .64))


def rim(mesh, x, y, z, color, transform=None):
    for edge in x:
        mesh.box((edge - .023, edge + .023), y, z, color, transform)
    for edge in y:
        mesh.box(x, (edge - .023, edge + .023), z, color, transform)


def make_scene(pose, mode):
    p, q, angle = pose
    at = lambda x, y, z: R2['body'](x, y, z, angle)
    m = Mesh()
    plan = mode == 'top'
    cut = mode == 'side'
    for x in (-.52, 5.2):
        for y in (1.24, -1.24):
            m.box((x - .18, x + .18), (y - .16, y + .16), (0, .15), FIXED)
    m.box((-.85, 5.90), (-1.50, 1.50), (.15, FLOOR), '#b5c5cb')
    for middle in (-1.04, 1.04):
        band = (middle - .14, middle + .14)
        m.box((-.2, .2), band, (FLOOR, 2.105), FIXED)
        m.cylinder_y(A, band, .14, FIXED, bore=.075)
    m.cylinder_y(A, (-1.23, 1.23), .071, '#324b59')
    for middle in (-.72, .72):
        band = (middle - .12, middle + .12)
        m.cylinder_y(A, band, .115, BODY, bore=.075)
        m.box((-.11, .11), band, (.08, .69), BODY, at)
    if not plan:
        m.box((-.72, 5.70), (-1., 1.), (.68, .94), BODY, at)
    m.box((4.26, 4.54), (-.23, .23), (.22, .68), BODY, at)
    for middle in (-.17, .17):
        m.box((4.28, 4.52), (middle - .045, middle + .045), (-.12, .23), BODY, at)
    m.box((4.14, 4.70), (.40, .75), (FLOOR, .994), FIXED)
    m.cylinder_y(O, (.40, .75), .12, FIXED, bore=.046)
    m.box((4.11, 4.72), (.74, 1.02), (FLOOR, 1.30), '#7e8d98')
    m.box((4.13, 4.70), (1.02, 1.39), (.73, 1.35), '#a2b4bc')
    m.cylinder_y(O, (-.085, .86), .042, '#263d4a')
    m.cylinder_y(O, (.035, .095), .29, '#edab50')
    m.cylinder_y(O, (.004, .035), .052, '#6c5549')
    dx, dz = q[0] - p[0], q[2] - p[2]
    nx, nz = .055 * dz / R2['ROD'], -.055 * dx / R2['ROD']
    profile = [(p[0] + nx, p[2] + nz), (q[0] + nx, q[2] + nz),
               (q[0] - nx, q[2] - nz), (p[0] - nx, p[2] - nz)]
    rod_faces = [[(x, y, z) for x, z in profile] for y in (-.026, .026)]
    for quad in rod_faces:
        m.face(quad, rgb('#cc7425'))
    for i in range(4):
        j = (i + 1) % 4
        m.face([rod_faces[0][i], rod_faces[0][j], rod_faces[1][j], rod_faces[1][i]],
               rgb('#ec9a42'))
    for center in (p, q):
        m.cylinder_y(center, (-.035, .035), .048, '#dc8734')
    m.cylinder_y(p, (-.045, .083), .031, '#f6d99e')
    m.cylinder_y(q, (-.224, .224), .034, '#e2e9e7')

    # 远侧驱动箱沿横轴伸出主窗。固定侧壁下方为同一底座上的驱动侧舱接口。
    if not cut:
        near_window = [(x,-GY,z) for x,z in [(GX[0],FLOOR),(GX[1],FLOOR),
                       (GX[1],GZ),(GX[0],GZ)]]
        m.face(near_window, rgb('#7aabda'), alpha=.18)
        for x in ((GX[0], 3.99), (4.84, GX[1])):
            m.box(x, (GY, GY + WALL), (FLOOR, GZ), GUARD, alpha=.20)
        m.box((3.99, 4.84), (GY, GY + WALL), (1.49, GZ), GUARD, alpha=.20)
        for edge in (GX[0]-WALL, GX[1]):
            m.box((edge, edge+WALL), (-GY, GY), (FLOOR, GZ), GUARD, alpha=.22)
        for edge in (-SY, SY):
            panel = [at(x,edge,z) for x,z in [(SX[0],SZ[0]),(SX[1],SZ[0]),
                     (SX[1],SZ[1]),(SX[0],SZ[1])]]
            m.face(panel,rgb(SKIRT),alpha=.28)
    rim(m, GX, (-GY, GY), (GZ-.04, GZ), GUARD)
    rim(m, GX, (-GY, GY), (FLOOR, FLOOR+.04), GUARD)
    rim(m, SX, (-SY, SY), (SZ[0], SZ[0]+.038), SKIRT, at)
    rim(m, SX, (-SY, SY), (SZ[1]-.04, SZ[1]), SKIRT, at)
    for x in GX:
        for y in (-GY, GY):
            m.box((x-.023, x+.023), (y-.023, y+.023), (FLOOR, GZ), GUARD)
    return m


def project(point, size, mode):
    width, height = size
    x, y, z = point
    if mode == 'perspective':
        x -= 2.50
        z -= 1.49
        yaw, tilt = radians(19), radians(12)
        cross = x * cos(yaw) - y * sin(yaw)
        far = x * sin(yaw) + y * cos(yaw)
        vertical = z * cos(tilt) + far * sin(tilt)
        depth = 15 + far * cos(tilt) - z * sin(tilt)
        factor = width * 1.35 / depth
        return width/2 + cross*factor, height/2 - vertical*factor, 1/depth
    scale = min(width/7.4, height/3.7)
    if mode == 'front':
        return width/2-y*scale, height/2-(z-1.56)*scale, 15-x
    if mode == 'top':
        return width/2+(x-2.5)*scale, height/2-y*scale, 15+z
    return width/2+(x-2.5)*scale, height/2-(z-1.56)*scale, 15-y


def raster(mesh, size, mode):
    width, height = size
    pixels = [rgb(BG)] * (width * height)
    depths = [0.] * len(pixels)

    def screen_faces(faces):
        return [(tuple(project(v, size, mode) for v in vertices), color, alpha)
                for vertices, color, alpha in faces]

    def draw(triangle, color, alpha):
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = triangle
        denominator = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(denominator) < .001:
            return
        xmin = max(0, int(min(x0, x1, x2)))
        xmax = min(width-1, int(max(x0, x1, x2)))
        ymin = max(0, int(min(y0, y1, y2)))
        ymax = min(height-1, int(max(y0, y1, y2)))
        for y in range(ymin, ymax+1):
            v0 = (x2-x1)*(y+.5-y2)
            v1 = (x0-x2)*(y+.5-y2)
            for x in range(xmin, xmax+1):
                a = ((y1-y2)*(x+.5-x2)+v0)/denominator
                b = ((y2-y0)*(x+.5-x2)+v1)/denominator
                if min(a, b, 1-a-b) < 0:
                    continue
                depth = a*z0+b*z1+(1-a-b)*z2
                index = y*width+x
                if depth <= depths[index]:
                    continue
                if alpha == 1:
                    depths[index] = depth
                    pixels[index] = color
                else:
                    pixels[index] = tuple(round(old*(1-alpha)+new*alpha)
                                          for old, new in zip(pixels[index], color))

    for vertices, color, alpha in screen_faces(mesh.opaque):
        draw(vertices, color, alpha)
    glass = screen_faces(mesh.glass)
    for vertices, color, alpha in sorted(glass, key=lambda face: sum(v[2] for v in face[0])):
        draw(vertices, color, alpha)
    image = Image.new('RGB', size)
    image.putdata(pixels)
    return image


def validate():
    low, high = R2['verify']()
    samples = [R2['solve'](tau*i/3600) for i in range(3600)]
    cover_gap = []
    skirt_rod_gap = []
    support_gap = []
    for p,q,t in samples:
        assert abs(hypot(q[0]-p[0],q[2]-p[2])-R2['ROD']) < 1e-10
        assert abs(hypot(p[0]-O[0],p[2]-O[2])-R2['R']) < 1e-10
        assert abs(hypot(q[0]-A[0],q[2]-A[2])-R2['LEVER']) < 1e-10
        assert p[1] == q[1] == 0
        cover_gap.append(min(R2['body'](x,0,.68,t)[2]-GZ for x in GX))
        p_x = p[0]*cos(t)+(p[2]-A[2])*sin(t)
        skirt_rod_gap.append(min(min(p_x,4.4)-SX[0], SX[1]-max(p_x,4.4))-.065-WALL)
        support_gap.append(min(R2['body'](x,0,.68,t)[2]-2.32 for x in (-.20,.20)))
    assert low[1][2] < GZ < high[1][2]
    assert GY+WALL < 1.02 < 1.39 < 1.50
    assert 3.99 < 4.11 < 4.72 < 4.84 and 1.35 < 1.49
    checks = {
        '活动平台到固定罩顶最小净距': min(cover_gap),
        '活动平台到前轴承座最小净距': min(support_gap),
        '连杆包络到有厚度的内裙前后壁最小净距': min(skirt_rod_gap),
        '左右固定轴承座和活动套筒的横向净距': (.9-.84),
        '连杆包络到双叉耳内侧最小横向净距': (.125-.065),
        '偏心销外缘到盘外缘的最小净距': (.29-R2['R']-.031),
    }
    assert all(v > 0 for v in checks.values())
    return low, high, {
        '示意单位': 'R2 比例单位', '曲柄整圈采样数': len(samples),
        '车尾俯仰范围（度）': [round(degrees(low[2]),4), round(degrees(high[2]),4)],
        'Q 销中心极位与固定罩上沿高度差': [round(low[1][2]-GZ,4), round(high[1][2]-GZ,4)],
        'R2 恒定长度': {'P–Q': R2['ROD'], 'O–P': R2['R'], 'A–Q': R2['LEVER']},
        '补充净距': {k: round(v,4) for k,v in checks.items()},
    }


def make_board(views, font_path, font_index):
    board = Image.new('RGB', (1016, 870), '#e7efee')
    draw = ImageDraw.Draw(board)

    def title(x,y,s,size=20):
        draw.text((x,y),s,fill=INK,font=ImageFont.truetype(font_path,size,index=font_index))

    title(20,13,'D2 摇摇车车底｜透视与运动几何对照',29)
    title(20,53,'绿：活动车架与双叉耳    灰：固定件    橙：传动    蓝：固定外罩    紫：活动内裙',17)
    panels = [
        (20,89,'近似候选 02 机位｜代表姿态',views['nominal']),
        (518,89,'车头正视｜一根横轴、两处固定支承',views['front']),
        (20,345,'纵向剖示｜A、O、P、Q 轴均横向',views['side']),
        (518,345,'俯视开口｜隐去上平台，保留内裙',views['top']),
        (20,601,'同机位车尾最低｜Q 在罩沿下方',views['low']),
        (518,601,'同机位车尾最高｜Q 在罩沿上方',views['high']),
    ]
    for x,y,label,im in panels:
        draw.rounded_rectangle((x,y,x+478,y+238),radius=12,fill=BG)
        title(x+12,y+8,label,18)
        board.paste(im,(x+5,y+37))
    return board


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font',required=True,help='支持简体中文的字体路径')
    parser.add_argument('--font-index',type=int,default=0)
    args=parser.parse_args()
    low,high,checks=validate()
    nominal=R2['solve'](pi/6)
    poses={'nominal':(nominal,'perspective'),'front':(nominal,'front'),
           'side':(nominal,'side'),'top':(nominal,'top'),
           'low':(low,'perspective'),'high':(high,'perspective')}
    views={name:raster(make_scene(pose,mode),(468,200),mode)
           for name,(pose,mode) in poses.items()}
    def point_label(view, mode, label, point, offset):
        x,y=project(point,views[view].size,mode)[:2]
        ox,oy=offset
        d=ImageDraw.Draw(views[view])
        d.line((x,y,x+ox*.75,y+oy*.75),fill=INK,width=1)
        d.text((x+ox,y+oy),label,fill=INK,font_size=15,stroke_width=1,stroke_fill=BG)

    for label,point,offset in [('A',A,(-15,-25)),('O',O,(-20,5)),
                               ('P',nominal[0],(10,3)),('Q',nominal[1],(9,-17))]:
        point_label('side','side',label,point,offset)
    for view,pose in [('low',low),('high',high)]:
        q=pose[1]
        point_label(view,'perspective','Q',(q[0],-.224,q[2]),(16,-16))
    point_label('top','top','Q',nominal[1],(14,8))
    make_board(views,args.font,args.font_index).save(DIR/'kiddie-ride-d2-perspective-review.png',optimize=True)
    raster(make_scene(nominal,'perspective'),(850,370),'perspective').save(
        DIR/'kiddie-ride-d2-perspective-reference.png',optimize=True)
    (DIR/'kiddie-ride-d2-perspective-checks.json').write_text(
        json.dumps(checks, ensure_ascii=False, indent=2)+chr(10), encoding='utf-8')


if __name__ == '__main__':
    main()
