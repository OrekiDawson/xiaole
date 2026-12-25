"""以 R2 机构位置绘制 D2 后罩，输出与前一版裁片对齐的 SVG。"""

import argparse
from math import cos, radians, sin, tau
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
R2 = runpy.run_path(str(HERE.parent / "2026-12-25-d2-geometry" / "kiddie-ride-d2-r2-geometry.py"))
O, A = R2["O"], R2["A"]

# 画幅为已归档第二轮车底特写。横向轴取两座端面的连线方向。
def project(point):
    x, y, z = point
    return 390 + 147 * x - 143 * y, 393 - 19 * x - 27 * y - 120 * (z - A[2])


def xy(point):
    return ",".join(f"{n:.2f}" for n in project(point))


def poly(points, fill, width=3, stroke="#264b54"):
    path = " ".join(map(xy, points))
    return f'<polygon points="{path}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def line(start, stop, color, width):
    x1, y1 = project(start)
    x2, y2 = project(stop)
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{width}"/>')


def disc(center, y, radius, fill, stroke, width):
    x, _, z = center
    points = [(x + radius * cos(tau * i / 64), y, z + radius * sin(tau * i / 64))
              for i in range(64)]
    return poly(points, fill, width, stroke)


def box(x, y, z, colors, transform=lambda *p: p):
    a, b, c, d, e, f, g, h = [transform(i, j, k) for k in z for j in y for i in x]
    return [poly((c, d, h, g), colors[0]), poly((a, c, g, e), colors[1]),
            poly((e, g, h, f), colors[2]), poly((a, e, f, b), colors[3])]


def rounded_window(x0, x1, y, z0, z1):
    r = .12
    path = (f"M{xy((x0 + r, y, z0))} L{xy((x1 - r, y, z0))} "
            f"Q{xy((x1, y, z0))} {xy((x1, y, z0 + r))} "
            f"L{xy((x1, y, z1 - r))} Q{xy((x1, y, z1))} {xy((x1 - r, y, z1))} "
            f"L{xy((x0 + r, y, z1))} Q{xy((x0, y, z1))} {xy((x0, y, z1 - r))} "
            f"L{xy((x0, y, z0 + r))} Q{xy((x0, y, z0))} {xy((x0 + r, y, z0))} Z")
    return f'<path d="{path}" fill="url(#pane)" stroke="#244f58" stroke-width="14"/>\n' + (
        f'<path d="{path}" fill="none" stroke="#9ebeb9" stroke-width="5"/>')


def draw_open_bay(O, x0, x1, far, floor, gz):
    art = box((4.11, 4.72), (.74, 1.02), (floor, 1.30),
              ("#506d76", "#6c8891", "#a4b7b5", "#75929a"))
    art += box((4.13, 4.70), (1.02, 1.39), (.73, 1.35),
               ("#45616c", "#607f87", "#839fa7", "#7f9298"))
    art.append(poly(((x0, far, floor), (3.99, far, floor), (3.99, far, gz),
                     (x0, far, gz)), "url(#shadow)"))
    art.append(poly(((4.84, far, floor), (x1, far, floor), (x1, far, gz),
                     (4.84, far, gz)), "url(#shadow)"))
    art.append(poly(((3.99, far, 1.49), (4.84, far, 1.49), (4.84, far, gz),
                     (3.99, far, gz)), "#40646c"))
    art += box((3.99, 4.84), (.66, .80), (floor, 1.49),
               ("#375762", "#54757d", "#759399", "#4e747b"))
    for x in (4.045, 4.785):
        for z in (.69, 1.36):
            art.append(disc((x, .651, z), .651, .022, "#9bb2ae", "#395a61", 1.5))
    art.append(disc(O, .653, .135, "url(#steel)", "#254753", 3))
    art.append(disc(O, .648, .079, "#304c56", "#c1cfca", 2))
    art.append(line((O[0], .647, O[2]), (O[0], .055, O[2]), "#33535a", 15))
    art.append(line((O[0], .637, O[2]), (O[0], .055, O[2]), "#b5c2ba", 8))
    return art


def draw_rear(phase, closed_bay=False):
    P, Q, angle = R2["solve"](phase)

    def body(*point):
        return R2["body"](*point, angle)

    art = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1432" height="580" viewBox="0 0 1432 580">
<defs>
 <linearGradient id="sky" x1="0" y1="0" x2=".95" y2=".9"><stop stop-color="#a9d3d4"/><stop offset=".56" stop-color="#b9dddd"/><stop offset="1" stop-color="#abd3d3"/></linearGradient>
 <linearGradient id="deck" x1="0" y1="0" x2=".22" y2="1"><stop stop-color="#1b535d"/><stop offset=".66" stop-color="#367c7d"/><stop offset="1" stop-color="#4d9188"/></linearGradient>
 <linearGradient id="shadow" x2=".15" y2="1"><stop stop-color="#284d58"/><stop offset="1" stop-color="#325d65"/></linearGradient>
 <linearGradient id="steel" x2=".75" y2="1"><stop stop-color="#dce1d8"/><stop offset=".41" stop-color="#a1afac"/><stop offset="1" stop-color="#58747c"/></linearGradient>
 <linearGradient id="gold" x2=".55" y2="1"><stop stop-color="#ffdd75"/><stop offset=".43" stop-color="#ebaa48"/><stop offset="1" stop-color="#bd773a"/></linearGradient>
 <linearGradient id="green" x2=".85" y2=".9"><stop stop-color="#96b277"/><stop offset="1" stop-color="#43714b"/></linearGradient>
 <linearGradient id="purple" x2=".9" y2=".6"><stop stop-color="#b197b4"/><stop offset="1" stop-color="#764f84"/></linearGradient>
 <linearGradient id="pane" x2=".74" y2="1"><stop stop-color="#d3f3ed" stop-opacity=".28"/><stop offset=".67" stop-color="#7bb7bd" stop-opacity=".07"/><stop offset="1" stop-color="#b9dfda" stop-opacity=".30"/></linearGradient>
</defs>
<g stroke-linejoin="round" stroke-linecap="round">
<path fill="url(#sky)" d="M0 0H1432V580H0Z"/>
<path fill="#214d56" d="M0 433 Q298 401 571 439 C675 431 789 399 938 373 Q1220 365 1276 455 L1351 523 Q1301 554 702 583H0Z"/>
<path fill="url(#deck)" d="M0 440 Q298 407 571 446 C675 438 789 406 938 380 Q1219 372 1272 461 L1347 523 Q1300 550 702 580H0Z"/>
''']
    if closed_bay:
        # 依据遮罩边缘附近的底图颜色微调重绘区的天空和底座。
        art[0] = (art[0].replace("#a9d3d4", "#a8d7d9").replace("#b9dddd", "#b1dede")
                  .replace("#abd3d3", "#b6d8db").replace("#367c7d", "#327b7e")
                  .replace("#4d9188", "#328b8b"))
    gx, gy, gz = R2["GX"], R2["GY"], R2["GZ"]
    floor = R2["FLOOR"]
    x0, x1 = gx
    near, far = -gy, gy

    art.append(poly(((x0, near, floor), (x1, near, floor), (x1, far, floor),
                     (x0, far, floor)), "#426a70"))
    if closed_bay:
        # 不透明远壁从底板立起。壁厚向舱外增加，轴穿过低位法兰。
        wall_x = (x0, 4.84, x1)
        rim_outer = far + .07
        for left, right, color in zip(wall_x, wall_x[1:], ("#416770", "#3c6169")):
            art.append(poly(((left, far, floor), (right, far, floor),
                             (right, far, gz), (left, far, gz)), color, 0))
            art.append(poly(((left, far, gz), (right, far, gz),
                             (right, rim_outer, gz), (left, rim_outer, gz)),
                            "#769891", 1.5, "#456a6c"))
        art.append(line((x0, far, floor), (x1, far, floor), "#30565e", 3))
        art.append(line((x0, far, gz), (x1, far, gz), "#365d64", 3))
        art.append(line((4.84, far, floor), (4.84, far, gz), "#385e65", 2))
        art.append(disc(O, far - .006, .165, "#638582", "#345962", 2.5))
        art.append(disc(O, far - .026, .119, "url(#steel)", "#486969", 2))
        art.append(disc(O, far - .032, .075, "#3b5961", "#a3b9b1", 2))
        art.append(line((O[0], far - .034, O[2]), (O[0], .055, O[2]), "#395a5f", 14))
        art.append(line((O[0], far - .039, O[2]), (O[0], .055, O[2]), "#b5c2ba", 7))
    else:
        art += draw_open_bay(O, x0, x1, far, floor, gz)

    sx, sy, sz = R2["SX"], R2["SY"], R2["SZ"]
    # 只画随车架的裙板，保留中央开口与侧向空隙。
    tabs = ((sy, 1.14), (-sy, 1.14)) if closed_bay else ((sy, 1.28), (-sy, 1.57))
    for side, tab_top in tabs:
        middle = (sx[0] + sx[1]) / 2
        if closed_bay:
            if side < 0:
                # 横梁从中央活动车架伸向左右裙板，近侧裙板盖住梁端。
                art += box((middle + .035, middle + .22), (-sy, sy), (.88, 1.10),
                           ("#668766", "#77976d", "#92a981", "#688c66"), body)
            # 同一片折板连续向上接车架，避开中央叉耳和连杆。
            profile = ((sx[0], sz[0]), (sx[1], sz[0]), (sx[1], sz[1]),
                       (middle + .25, sz[1]), (middle + .25, tab_top),
                       (middle + .02, tab_top), (middle - .04, sz[1]), (sx[0], sz[1]))
            inner = side - .034 if side > 0 else side + .034
            art.append(poly((body(sx[0], side, sz[0]), body(sx[1], side, sz[0]),
                             body(sx[1], inner, sz[0]), body(sx[0], inner, sz[0])),
                            "#715879", 1.6, "#67526d"))
            art.append(poly([body(x, side, z) for x, z in profile],
                            "url(#purple)", 2.4, "#685471"))
            art.append(line(body(middle - .04, side, sz[1]), body(middle + .25, side, sz[1]),
                            "#b298b2", 2))
            for x in (middle + .065, middle + .17):
                center = body(x, side, tab_top - .1)
                art.append(disc(center, side, .025, "#c5b5b9", "#705d75", 1.5))
        else:
            points = [body(x, side, z) for x, z in ((sx[0], sz[0]), (sx[1], sz[0]),
                      (sx[1], sz[1]), (sx[0], sz[1]))]
            art.append(poly(points, "url(#purple)", 3, "#594567"))
            art.append(poly([body(x, side, z) for x, z in ((4.20, .58), (4.40, .58),
                            (4.40, tab_top), (4.20, tab_top))],
                            "url(#purple)", 2.5, "#675071"))
    # 暂保留同一车架挂接点，上端延伸到已保留的车壳下缘。
    art += box((4.26, 4.54), (-.23, .23), (.19, 1.38),
               ("#4a704b", "#68935b", "#91af71", "#789e65"), body)
    art += box((4.28, 4.52), (.125, .215), (-.12, .23),
               ("#436743", "#72965b", "#99b279", "#8aaa67"), body)
    art.append(disc(O, .095, .29, "#9d672e", "#5b5141", 3))
    art.append(disc(O, .035, .29, "url(#gold)", "#705036", 3))
    art.append(disc(O, .030, .049, "url(#steel)", "#4e5150", 2.5))
    art.append(line((Q[0], 0., Q[2]), (P[0], 0., P[2]), "#6e4a3c", 16))
    art.append(line((Q[0], 0., Q[2]), (P[0], 0., P[2]), "#d18a46", 11))
    art.append(disc(P, -.048, .048, "url(#steel)", "#685444", 3))
    art.append(line((Q[0], .226, Q[2]), (Q[0], -.226, Q[2]), "#3e5a54", 12))
    art.append(line((Q[0], .226, Q[2]), (Q[0], -.226, Q[2]), "#a9bab0", 8))
    art += box((4.28, 4.52), (-.215, -.125), (-.12, .23),
               ("#557d4e", "url(#green)", "#9bb17c", "#91a875"), body)
    art.append(disc(Q, -.227, .036, "url(#steel)", "#35504a", 2.5))

    art.append(poly(((x1, near, floor), (x1, far, floor),
                     (x1, far, gz), (x1, near, gz)), "#395d67"))
    if closed_bay:
        end_thickness = .065
        art.append(poly(((x1, near, gz), (x1 + end_thickness, near, gz),
                         (x1 + end_thickness, rim_outer, gz), (x1, rim_outer, gz)),
                        "#6d938e", 1.5, "#456a6c"))
    else:
        art.append(line((x0, far, gz), (x1, far, gz), "#244e59", 8))
        art.append(line((x0, far, gz + .016), (x1, far, gz + .016), "#7faaa7", 2.5))
    art.append(line((x1, far, gz), (x1, near, gz), "#244e59", 8))
    art.append(line((x1, far, gz + .016), (x1, near, gz + .016), "#7faaa7", 2.5))
    # 前端透明封板与近侧观察窗合拢，四边上沿围成无盖开口。
    art.append(poly(((x0, far, floor), (x0, near, floor),
                     (x0, near, gz), (x0, far, gz)), "#608b943c", 5))
    art.append(line((x0, far, gz + .016), (x0, near, gz + .016), "#8aaea9", 2.5))
    # 观察窗固定在近侧，边框最后绘制。
    art.append(rounded_window(x0, x1, near, floor, gz))
    art.append(poly(((3.33, near - .005, floor + .05), (3.52, near - .005, floor + .05),
                     (4.46, near - .005, gz - .06), (4.22, near - .005, gz - .06)),
                    "#e2f4e927" if closed_bay else "#e2f4e93e", 0, "none"))
    for x in (x0 + .075, x1 - .075):
        for z in (floor + .08, gz - .08):
            art.append(disc((x, near - .013, z), near - .013, .025,
                            "#b3c5bc", "#416872", 2))
    art.append("</g></svg>")
    return chr(10).join(art) + chr(10)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", type=float, default=30, help="曲柄相位，单位为度")
    parser.add_argument("--output", type=Path, default=HERE / "kiddie-ride-d2-rear-paint.svg")
    parser.add_argument("--closed-bay", action="store_true")
    args = parser.parse_args()
    args.output.write_text(draw_rear(radians(args.phase), args.closed_bay), encoding="utf-8", newline=chr(10))


if __name__ == "__main__":
    main()
