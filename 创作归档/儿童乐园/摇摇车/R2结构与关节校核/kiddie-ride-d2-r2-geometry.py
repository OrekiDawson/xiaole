"""同一三维几何的侧视、正视、斜视和运动极位。单位为示意比例。"""

from html import escape
from math import atan2, cos, degrees, hypot, pi, sin, sqrt
from pathlib import Path

A, O = (0., 0., 2.18), (4.4, 0., 1.04)
R, LEVER, ROD, FLOOR = .23, 4.4, 1.14, .56
GX, GY, GZ = (3.25, 5.55), .76, 2.30
SX, SY, SZ = (3.55, 5.20), .55, (-.52, .68)
F, M, D, G, I = '#647e90', '#168875', '#ce7722', '#68a8bf', '#183649'
EDGE, SKIRT = '#2752a0', '#9b58b4'


def solve(phi):
    """以曲柄销 P 为圆心求 Q，取与初始装配一致的正高度分支。"""
    p = (O[0]+R*cos(phi), 0., O[2]+R*sin(phi))
    dx, dz = p[0]-A[0], p[2]-A[2]
    d = hypot(dx,dz)
    assert abs(LEVER-ROD) < d < LEVER+ROD
    u = (LEVER**2-ROD**2+d*d)/(2*d)
    h = sqrt(LEVER**2-u*u)
    q = ((u*dx-h*dz)/d, 0., A[2]+(u*dz+h*dx)/d)
    return p, q, atan2(q[2]-A[2],q[0])


def body(x,y,z,t):
    return (x*cos(t)-z*sin(t), y, A[2]+x*sin(t)+z*cos(t))


def verify():
    samples = [solve(i*2*pi/3600) for i in range(3600)]
    metrics = []
    for p,q,t in samples:
        err = abs(hypot(q[0]-p[0],q[2]-p[2])-ROD)
        assert err < 1e-10
        # 传动连杆半径包络 0.065，曲柄盘半径 0.29；分别检查示意范围。
        corners = [body(x,0,z,t) for x in SX for z in SZ]
        px = p[0]*cos(t)+(p[2]-A[2])*sin(t)
        qx=[body(x,0,z,t)[0] for x in (4.26,4.54) for z in (-.12,.68)]
        metrics.append((
            min(min(v[0] for v in corners)-GX[0], GX[1]-max(v[0] for v in corners)),
            GZ-max(body(x,0,SZ[0],t)[2] for x in SX),
            min(body(x,0,SZ[1],t)[2] for x in SX)-GZ,
            min(O[2]-.29,p[2]-.065,q[2]-.065)-FLOOR,
            min(min(px,LEVER)-SX[0], SX[1]-max(px,LEVER))-.065,
            abs(cos(t)*(q[2]-p[2])-sin(t)*(q[0]-p[0]))/ROD,
            min(min(p[0],q[0])-GX[0],GX[1]-max(p[0],q[0]))-.065,
            min(min(qx)-GX[0],GX[1]-max(qx)),
        ))
    assert GY > SY > .18
    print(f'内裙、Q 叉耳、连杆至固定罩内侧壁最小净距：{GY-SY:.3f}、{GY-.23:.3f}、{GY-.065:.3f}')
    for name, ticks in zip(('罩壳前后净距','罩壳垂直重叠','上盖至外罩距离','传动至底板距离',
                            '连杆至内裙前后壁距离','传动角正弦','连杆至固定罩开口前后边距离',
                            'Q 叉耳至固定罩开口前后边距离'),zip(*metrics)):
        assert min(ticks)>0, name
        print(f'{name}最小值：{min(ticks):.4f}')
    return min(samples,key=lambda t:t[2]), max(samples,key=lambda t:t[2])


def label(x,y,s,size=15):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{I}">{escape(s)}</text>'


def scene(project, pose, mode):
    a = []
    p,q,t = pose
    move = lambda x,y,z:body(x,y,z,t)
    fixed = lambda x,y,z:(x,y,z)

    def poly(pts,fill,line=I,w=1.05):
        points=' '.join(f'{x:.1f},{y:.1f}' for x,y in map(project,pts))
        a.append(f'<polygon points="{points}" fill="{fill}" stroke="{line}" stroke-width="{w}" stroke-linejoin="round"/>')

    def seg(v,w,color,width=2,dash=None):
        x,y=project(v); X,Y=project(w)
        dash=f' stroke-dasharray="{dash}"' if dash else ''
        a.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{X:.1f}" y2="{Y:.1f}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{dash}/>')

    def box(xr,yr,zr,c,xf=fixed):
        x,X=xr; y,Y=yr; z,Z=zr
        for face in (((x,Y,z),(X,Y,z),(X,Y,Z),(x,Y,Z)),
                     ((x,y,z),(x,Y,z),(x,Y,Z),(x,y,Z)),
                     ((x,y,Z),(x,Y,Z),(X,Y,Z),(X,y,Z))):
            poly([xf(*v) for v in face],c)

    for x in (-.52,5.2):
        for y in (1.24,-1.24): box((x-.18,x+.18),(y-.16,y+.16),(0,.15),F)
    box((-.85,5.9),(-1.5,1.5),(.15,FLOOR),'#acbec7')
    for y in (1.04,-1.04): box((-.20,.20),(y-.14,y+.14),(FLOOR,2.32),F)
    seg((0,-1.23,A[2]),(0,1.23,A[2]),I,7)
    seg((0,-1.52,A[2]),(0,1.52,A[2]),'#ffcc75',1.3,'5 3')
    for y in (-.72,.72): box((-.11,.11),(y-.12,y+.12),(-.06,.69),M,move)
    box((-.72,5.70),(-1.,1.),(.68,.94),M,move)
    if mode != 'front':
        box((4.26,4.54),(-.23,.23),(.22,.68),M,move)
        for y in (-.17,.17): box((4.28,4.52),(y-.045,y+.045),(-.12,.23),M,move)

    # 正视从车头沿 X 轴看，后部传动由支承遮挡；轴线用实线示意。
    if mode != 'front':
        box((4.14,4.70),(.40,.75),(FLOOR,1.24),F)
        box((4.11,4.72),(.74,1.02),(FLOOR,1.30),'#697d89')
        box((4.13,4.70),(1.02,1.39),(.73,1.35),'#93a5ab')
        seg((O[0],-.19,O[2]),(O[0],1.42,O[2]),'#99480e',1.6,'4 2')
        poly([(O[0]+.29*cos(i*pi/16),0,O[2]+.29*sin(i*pi/16)) for i in range(32)],'#edab50')
        seg(p,q,D,6)
        for v in (p,q):seg((v[0],-.22,v[2]),(v[0],.22,v[2]),I,1.8)
        # 罩壳画成线框，线框不是开口或承力件。活动内裙随车身转动。
        for xr,hy,lz,hz,c,xf in ((GX,GY,FLOOR,GZ,EDGE,fixed),(SX,SY,*SZ,SKIRT,move)):
            x,X=xr
            if mode=='side':
                # 纵剖看穿侧壁，不把开口画成跨过叉耳的封顶线。
                for e in xr:
                    seg(xf(e,0,lz),xf(e,0,hz),c,2)
                    seg(xf(e-.035,0,hz),xf(e+.035,0,hz),c,3)
            else:
                for y in (-hy,hy):poly([xf(x,y,lz),xf(X,y,lz),xf(X,y,hz),xf(x,y,hz)],'none',c,1.25)
                for e in xr:seg(xf(e,-hy,hz),xf(e,hy,hz),c,1.5,'4 3')

    tags = [(A,'A',-23,-10)] if mode!='front' else [((0,-.71,A[2]),'A',-13,-7)]
    if mode != 'front':tags += [(O,'O',-19,15),(p,'P',11,13),(q,'Q',11,-6)]
    for v,name,dx,dy in tags:
        x,y=project(v)
        a.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.7" fill="white" stroke="{I}"/>')
        a.append(label(x+dx,y+dy,name,13))
    if mode == 'front':
        for y,offset in ((-1.04,-48),(1.04,12)):
            x,y0=project((0,y,1.42)); a.append(label(x+offset,y0,'轴承座',13))
    return a


def board(low,high):
    pose=solve(pi/6)
    a=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="1085" viewBox="0 0 1040 1085" role="img">',
       '<title>D2 摇摇车三维结构校样</title>','<rect width="1040" height="1085" fill="#edf2f1"/>',
       '<g font-family="Noto Sans CJK SC, Noto Sans CJK, Microsoft YaHei, sans-serif">',
       label(24,38,'D2 摇摇车 · 同一套结构的投影与局部放大',27),
       label(25,65,'结构草图，不含制造尺寸。蓝线为开顶固定外罩，紫线为随车身运动的内裙罩。',15)]

    def panel(x,y,w,h,title,caption,project,case,mode):
        a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="white"/>')
        a.append(label(x+15,y+26,title,18))
        a.extend(scene(project,case,mode))
        a.append(label(x+15,y+h-15,caption,13))

    panel(16,82,494,264,'① 纵向剖视｜车头朝左','A 前铰轴，O 偏心盘轴，P 偏心销，Q 车身叉耳销。',
          lambda p:(88+65*p[0],303-49*p[2]),pose,'side')
    panel(526,82,498,264,'② 正视｜从车头看','横轴贯穿两个固定轴承座，绿色套筒连接活动舱架。',
          lambda p:(765+111*p[1],303-49*p[2]),pose,'front')
    panel(16,361,1008,255,'③ 三分之四视角｜线框显示罩内连接','Q 处双叉耳随舱架运动；电机与减速箱位于横向轴线旁，由机箱支承。',
          lambda p:(300+77*p[0]+43*p[1],560-36*p[2]-6*p[0]+18*p[1]),pose,'iso')
    for x,case,title in ((16,low,'④ 车尾最低'),(526,high,'⑤ 车尾最高')):
        panel(x,632,494,154,f'{title} · {degrees(case[2]):+.1f}°','固定底座和 A、O 两条轴线始终不动。',
              lambda p,x=x:(x+62+61*p[0],752-25*p[2]),case,'side')
    a.append('<rect x="16" y="800" width="1008" height="246" rx="14" fill="white"/>')
    a.append(label(31,832,'⑥ 连接部位放大｜俯视剖示，上盖隐去',18))

    def rect(x,y,w,h,color,line=I):
        a.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{color}" stroke="{line}" stroke-width="2"/>')

    ay=lambda y:162+82*y
    a.append(label(34,864,'A · 横轴与两只活动套筒',15))
    a.append(f'<line x1="{ay(-1.25)}" y1="920" x2="{ay(1.25)}" y2="920" stroke="{I}" stroke-width="8"/>')
    for y in (-1.04,1.04): rect(ay(y-.14),893,82*.28,54,F)
    for y in (-.72,.72): rect(ay(y-.12),899,82*.24,42,M)
    a.append(label(34,988,'灰色座支承横轴，绿色套筒连舱架。',13))

    a.append(label(341,864,'Q · 固定罩的矩形净开口',15))
    xt=lambda x:338+(x-GX[0])*110
    yt=lambda y:940+y*63
    _,q,t=pose
    rect(xt(GX[0]),yt(-GY),110*(GX[1]-GX[0]),126*GY,'#eaf3fd',EDGE)
    x0,x1=sorted(body(x,0,SZ[0],t)[0] for x in SX)
    rect(xt(x0),yt(-SY),110*(x1-x0),126*SY,'none',SKIRT)
    rect(xt(q[0]-.13),yt(-.23),28.6,29,M)
    a.append(label(xt(q[0])+21,945,'Q',16))
    a.append(label(343,1017,'蓝框以内无固定盖板，紫框随车身。',13))

    a.append(label(644,864,'O · 盘面垂直于横向输出轴',15))
    oy=lambda y:669+y*213
    rect(oy(.74),892,213*.28,56,F)
    rect(oy(1.02),896,213*.37,48,'#93a5ab')
    a.append(f'<line x1="{oy(-.09):.1f}" y1="920" x2="{oy(1.42):.1f}" y2="920" stroke="{D}" stroke-width="3" stroke-dasharray="6 3"/>')
    rect(oy(-.045),887,213*.09,66,'#edab50')
    a.extend([label(646,977,'偏心盘',13),label(819,977,'减速箱',13),label(900,977,'电机',13),
              label(643,1017,'输出轴穿固定支承孔，箱体接底座。',13),
              label(24,1070,'蓝灰：固定件　绿色：活动件　橙色：传动件　蓝线：固定外罩　紫线：活动内裙',15),'</g></svg>'])
    return '\n'.join(a)+'\n'


def rasterize(svg,path):
    """仅转换本脚本输出的简单图元，给不支持 SVG 的手机预览使用。"""
    from xml.etree.ElementTree import fromstring
    from PIL import Image, ImageDraw, ImageFont

    tree=fromstring(svg)
    image=Image.new('RGB',(int(tree.get('width')),int(tree.get('height'))),'white')
    draw=ImageDraw.Draw(image)
    font_path='/system/fonts/NotoSansCJK-Regular.ttc'
    if not Path(font_path).exists():
        return
    for el in tree.iter():
        tag=el.tag.rsplit('}',1)[-1]
        v=lambda key,default=0:float(el.get(key,default))
        fill=el.get('fill')
        if fill=='none': fill=None
        color=el.get('stroke')
        width=max(1,round(v('stroke-width',1)))
        if tag=='rect':
            x,y=v('x'),v('y')
            draw.rounded_rectangle((x,y,x+v('width')-1,y+v('height')-1),radius=v('rx'),fill=fill,outline=color,width=width)
        elif tag=='polygon':
            pts=[tuple(map(float,p.split(','))) for p in el.get('points').split()]
            draw.polygon(pts,fill=fill,outline=color,width=width)
        elif tag=='circle':
            x,y,r=v('cx'),v('cy'),v('r')
            draw.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=color,width=width)
        elif tag=='line':
            x,y,X,Y=v('x1'),v('y1'),v('x2'),v('y2')
            dash=el.get('stroke-dasharray')
            distance=hypot(X-x,Y-y)
            if dash and distance:
                on,off=map(float,dash.split())
                start=0.
                while start<distance:
                    u,w=start/distance,min(start+on,distance)/distance
                    draw.line((x+u*(X-x),y+u*(Y-y),x+w*(X-x),y+w*(Y-y)),fill=color,width=width)
                    start+=on+off
            else:
                draw.line((x,y,X,Y),fill=color,width=width)
        elif tag=='text':
            font=ImageFont.truetype(font_path,round(v('font-size')),index=2)
            draw.text((v('x'),v('y')),el.text,font=font,fill=fill,anchor='ls')
    image.save(path)


if __name__ == '__main__':
    low,high=verify()
    print(f'检查一整圈 3600 个采样位，俯仰：{degrees(low[2]):+.3f}° 至 {degrees(high[2]):+.3f}°')
    svg=board(low,high)
    Path(__file__).with_name('d2-structure-views-r2.svg').write_text(svg,encoding='utf-8')
    rasterize(svg,Path(__file__).with_name('d2-structure-views-r2.png'))
