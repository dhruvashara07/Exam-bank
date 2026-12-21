"""9702 2003 ON paper 4: its 7 figures are low-resolution pictures in the PDF (Dhruv round 84: 'redraw with high
precision'). Drawn again here as vector SVGs from measurements of the printed pictures (300 dpi), same size in pt,
same positions; store.save_figure uses <figure id>.svg from this folder in place of the picture.
    python3 pipeline/alevel_redraw/make_2003ON04.py      (writes the 7 SVGs next to this script)"""
import math
import os

D = os.path.dirname(os.path.abspath(__file__))
FONT = "font-family=\"'Liberation Sans', Arial, Helvetica, sans-serif\""
GREY = '#555555'


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>{body}</svg>')


def text(x, y, t, size=10.0, anchor='start', bold=False, italic=False, fill='#000000'):
    a = f' text-anchor="{anchor}"' if anchor != 'start' else ''
    b = ' font-weight="bold"' if bold else ''
    i = ' font-style="italic"' if italic else ''
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" {FONT}{a}{b}{i} fill="{fill}">{t}</text>'


def line(x0, y0, x1, y1, sw=0.75, col='#000000', dash=None, cap='butt'):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<path d="M{x0:.2f} {y0:.2f}L{x1:.2f} {y1:.2f}" stroke="{col}" stroke-width="{sw}" fill="none"'
            f' stroke-linecap="{cap}"{d}/>')


def path(d, sw=0.75, col='#000000', fill='none', dash=None, join='miter'):
    da = f' stroke-dasharray="{dash}"' if dash else ''
    st = f' stroke="{col}" stroke-width="{sw}"' if sw else ''
    return f'<path d="{d}"{st} fill="{fill}" stroke-linejoin="{join}"{da}/>'


def head(x1, y1, ang, L=7.0, half=2.4, col='#000000'):
    """A filled arrowhead with its tip at (x1, y1) pointing along ang (radians)."""
    c, s = math.cos(ang), math.sin(ang)
    bx, by = x1 - L * c, y1 - L * s
    return path(f'M{x1:.2f} {y1:.2f}L{bx - half * s:.2f} {by + half * c:.2f}L{bx + half * s:.2f} {by - half * c:.2f}Z',
                sw=0, fill=col)


def arrow(x0, y0, x1, y1, sw=0.75, L=7.0, half=2.4, both=False):
    a = math.atan2(y1 - y0, x1 - x0)
    o = line(x0, y0, x1 - 0.8 * L * math.cos(a), y1 - 0.8 * L * math.sin(a), sw) if not both else \
        line(x0 + 0.8 * L * math.cos(a), y0 + 0.8 * L * math.sin(a), x1 - 0.8 * L * math.cos(a), y1 - 0.8 * L * math.sin(a), sw)
    o += head(x1, y1, a, L, half)
    if both:
        o += head(x0, y0, a + math.pi, L, half)
    return o


def smooth(pts):
    """Catmull-Rom through the points -> cubic Bezier path data."""
    d = f'M{pts[0][0]:.2f} {pts[0][1]:.2f}'
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f'C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}'
    return d


# ------------------------------------------------------------------ Fig. 1.1: the Earth (a circle to draw on)
def fig1_1():
    w, h = 58.0, 129.31
    return svg(w, h, '<circle cx="28.56" cy="28.44" r="25.4" stroke="#000000" stroke-width="1.0" fill="none"/>')


# ------------------------------------------------------------------ Fig. 1.2: the Earth, axis, equator
def fig1_2():
    """Drawn in 3D and projected (Dhruv round 86: 'redraw using math, not traced'): a sphere of radius R whose axis n
    is tilted towards the viewer as printed (the equator's ellipse 50.1 x 28.5 pt -> n_z = 0.568, the axis on screen
    along (0.4355, -0.9002)); the equator is the great circle at right angles to n (far half dashed), the rotation
    arrows are circles of latitude round the axis beyond the poles, both turning west to east, arrowheads along the
    circle's tangent."""
    w, h = 245.5, 186.31
    C, R = (136.26, 83.31), 50.0
    nz = 0.568
    ux, uy = 0.4355, -0.9002                               # the axis on screen (towards the North pole)
    s_ = math.sqrt(1 - nz * nz)
    n = (s_ * ux, s_ * uy, nz)                             # unit axis in 3D (x right, y down, z to the viewer)
    a = (-uy, ux, 0.0)                                     # in the equator plane, across the screen
    b = (n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0])   # n x a

    def pt(hh, rr, t):                                     # a point of the circle of latitude: height hh, radius rr
        v = [hh * n[k] + rr * (math.cos(t) * a[k] + math.sin(t) * b[k]) for k in range(3)]
        return C[0] + v[0], C[1] + v[1], v[2]

    def arc(hh, rr, t0, t1, N=90):
        return [pt(hh, rr, t0 + (t1 - t0) * i / N) for i in range(N + 1)]

    def pd(ps):
        return 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y, *_ in ps)

    o = []
    # equator: front (z > 0) solid, back dashed
    eq = arc(0, R, 0, 2 * math.pi, 360)
    front, back, cur, fr = [], [], [], None
    for p_ in eq:
        f_ = p_[2] >= 0
        if fr is None or f_ == fr:
            cur.append(p_)
        else:
            (front if fr else back).append(cur); cur = [cur[-1], p_]
        fr = f_
    (front if fr else back).append(cur)
    for seg in back:
        o.append(path(pd(seg), sw=0.6, col='#000000', dash='2.4 1.8'))
    for seg in front:
        o.append(path(pd(seg), sw=0.8, col='#000000'))
    # the axis: solid outside the sphere, dashed inside
    def ax(t):
        return C[0] + t * ux, C[1] + t * uy
    L1, L2 = 92.0, 87.0                                    # ends beyond the poles (as printed: 176.5 3.0 / 98.8 158.7)
    rin = R
    o.append(line(*ax(rin), *ax(L1), sw=0.7))
    o.append(line(*ax(-rin), *ax(-L2), sw=0.7))
    o.append(line(*ax(-rin), *ax(rin), sw=0.6, dash='2.4 1.8'))
    # the sphere and its centre
    o.append(f'<circle cx="{C[0]}" cy="{C[1]}" r="{R}" stroke="#000000" stroke-width="1.2" fill="none"/>')
    o.append(f'<circle cx="{C[0]}" cy="{C[1]}" r="1.9" fill="#000000"/>')
    # rotation arrows: circles of latitude round the axis beyond each pole, from the back-left round the front to the
    # right-hand side, the head along the tangent (west to east: the near side moves to the right)
    tf = max((math.radians(d) for d in range(360)), key=lambda t: pt(0, 1, t)[2])   # the circle's front-most point
    d_ = 1 if pt(0, 1, tf + 0.01)[0] > pt(0, 1, tf)[0] else -1                        # the way that runs to the right there
    for hh in (76.0, -86.0):
        rr = 10.5
        t0, t1 = tf - d_ * math.radians(115), tf + d_ * math.radians(100)
        ps = arc(hh, rr, t0, t1)
        o.append(path(pd([q for q in ps[:-4] if q[2] > 0]), sw=2.6, col='#ffffff'))   # (the axis passes behind the arc)
        o.append(path(pd(ps[:-4]), sw=0.8))
        (x1, y1, _), (x0, y0, _) = ps[-1], ps[-6]
        o.append(head(x1, y1, math.atan2(y1 - y0, x1 - x0), L=7.0, half=2.6))
    # labels and their leader lines
    ex, ey, _ = min((pt(0, R, math.radians(d)) for d in range(360)), key=lambda q: (q[0] - 175.0) ** 2 + (q[1] - 116.5) ** 2)
    #   (the equator's front point nearest the printed leader's end)
    o.append(line(61.0, 112.0, C[0] - 1.5, C[1] + 0.6, sw=0.55))
    o.append(line(ex + 1.0, ey + 0.8, 199.5, 131.0, sw=0.55))
    o.append(text(3.0, 113.8, 'mass', 11.0))
    o.append(text(3.0, 125.8, '5.98 x 10<tspan font-size="7.5" dy="-4.2">24</tspan><tspan dy="4.2"> kg</tspan>', 11.0))
    o.append(text(203.0, 135.6, 'Equator', 11.0))
    return svg(w, h, ''.join(o))


# ------------------------------------------------------------------ Fig. 2.1: trolley between two springs
def spring(xw0, xc0, xc1, xw1, ys=51.6, yb=55.6, top=47.0, n=9, a=2.3):
    """A spring seen from the side: the wire from xw0, a row of n loops standing on the line yb from xc0 to xc1
    (a looped cycloid), the wire on to xw1."""
    R = (yb - top) / 2
    p = (xc1 - xc0 - 2 * a) / n
    pts = [(xw0, ys), (xc0 - 1.2, ys), (xc0, yb - 1.0)]
    N = n * 40
    for i in range(N + 1):
        t = 2 * math.pi * n * i / N
        pts.append((xc0 + a + p * t / (2 * math.pi) - a * math.sin(t), yb - R * (1 - math.cos(t))))
    pts += [(xc1 + 1.2, ys), (xw1, ys)]
    return 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in pts)


def fig2_1():
    w, h = 372.5, 90.73
    o = []
    yg = 64.8                                     # the ground
    o.append(line(3.0, yg, 338.5, yg, sw=0.9))
    for x in range(5, 338, 8):                    # hatching under it
        o.append(line(x + 4.0, yg, x, yg + 4.6, sw=0.5, col=GREY))
    for x0, x1 in ((16.8, 47.7), (298.8, 327.8)):  # the fixed points: hatched blocks
        o.append(f'<clipPath id="b{int(x0)}"><rect x="{x0}" y="21.9" width="{x1 - x0:.2f}" height="{yg - 21.9:.2f}"/></clipPath>')
        hat = ''.join(line(x0 + d, yg, x0 + d + 50, yg - 50, sw=0.45, col=GREY) for d in range(-44, 31, 6))
        o.append(f'<g clip-path="url(#b{int(x0)})">{hat}</g>')
        o.append(path(f'M{x0} {yg}L{x0} 21.9L{x1} 21.9L{x1} {yg}', sw=1.0))
    o.append(path(spring(47.7, 64.6, 113.8, 131.5), sw=0.7, join='round'))
    o.append(path(spring(215.3, 232.2, 281.4, 298.8), sw=0.7, join='round'))
    # trolley: body and wheels
    o.append(path('M131.5 42.0L215.3 42.0L215.3 58.0L131.5 58.0Z', sw=0.9, fill='#ffffff'))
    for xw in (145.3, 200.9):
        o.append(f'<circle cx="{xw}" cy="{yg - 5.3:.2f}" r="5.1" stroke="#000000" stroke-width="0.9" fill="#ffffff"/>')
    # labels and leaders
    o.append(text(58.3, 13.4, 'spring', 10.5))
    o.append(line(76.3, 16.5, 84.0, 47.0, sw=0.5, col=GREY))
    o.append(text(197.3, 14.6, 'trolley', 10.5))
    o.append(line(200.5, 19.5, 184.0, 46.5, sw=0.5, col=GREY))
    o.append(text(345.4, 24.4, 'fixed', 10.5))
    o.append(text(345.4, 36.4, 'point', 10.5))
    o.append(line(345.0, 28.0, 324.0, 37.5, sw=0.5, col=GREY))
    return svg(w, h, ''.join(o))


# ------------------------------------------------------------------ Fig. 4.1: rectified output across R
def fig4_1():
    w, h = 239.0, 108.77
    o = []
    o.append(path('M49.0 34.6L49.0 3.6L219.4 3.6L219.4 15.5', sw=0.75))
    o.append(path('M49.0 58.4L49.0 85.3L219.4 85.3L219.4 71.5', sw=0.75))
    for y in (36.6, 56.4):
        o.append(f'<circle cx="49.0" cy="{y}" r="1.9" stroke="#000000" stroke-width="0.75" fill="#ffffff"/>')
    o.append(path('M215.3 15.5L223.5 15.5L223.5 71.5L215.3 71.5Z', sw=1.0))
    o.append(text(22.0, 45.2, 'rectified', 10.5, 'middle'))
    o.append(text(22.0, 55.6, 'output', 10.5, 'middle'))
    o.append(text(210.0, 49.6, '1.5 kΩ', 10.5, 'end'))
    o.append(text(228.5, 49.6, 'R', 10.5, bold=True))
    return svg(w, h, ''.join(o))


# ------------------------------------------------------------------ Figs 4.2 / 4.3: V against t on a grid
X0, SX = 60.33, 5683.0                            # t = 0 at x 60.33 pt, 5683 pt per second (0.01 s = 56.83 pt)
Y0, SY = 120.6, 14.16                             # V = 0 at y 120.6 pt, 14.16 pt per volt


def X(t):
    return X0 + SX * t


def Y(v):
    return Y0 - SY * v


def grid(w, h, neg=True, ts_y=21.4):
    """neg: the V axis and its '−2.0' run below 0 (Fig. 4.2; Fig. 4.3 stops the axis at 0)."""
    o = []
    t0, t1, v0, v1 = -0.01, 0.065, -2.0, 8.0
    for i in range(int(round((t1 - t0) / 0.001)) + 1):     # small squares 0.001 s x 0.4 V, darker every 5, darkest every 10
        t = t0 + i * 0.001
        k = 1.0 if i % 10 == 0 else (0.5 if i % 5 == 0 else 0)
        o.append(line(X(t), Y(v1), X(t), Y(v0), sw=0.55 if k == 1 else (0.4 if k else 0.25),
                      col='#7a7a7a' if k == 1 else ('#a6a6a6' if k else '#c8c8c8')))
    for j in range(int(round((v1 - v0) / 0.4)) + 1):
        v = v0 + j * 0.4
        k = 1.0 if j % 10 == 5 or j % 10 == 0 and False else 0
        jj = round((v - 0.0) / 0.4)
        k = 1.0 if jj % 10 == 0 else (0.5 if jj % 5 == 0 else 0)
        o.append(line(X(t0), Y(v), X(t1), Y(v), sw=0.55 if k == 1 else (0.4 if k else 0.25),
                      col='#7a7a7a' if k == 1 else ('#a6a6a6' if k else '#c8c8c8')))
    o.append(line(X(0), Y(v1), X(0), Y(v0 if neg else 0), sw=0.9))   # the axes
    o.append(line(X(t0), Y(0), X(t1), Y(0), sw=0.9))
    def ko(x0, y0, x1, y1):                                       # white behind a label, as printed (the grid stops round it)
        o.append(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{x1 - x0:.2f}" height="{y1 - y0:.2f}" fill="#ffffff"/>')
    for v in (8.0, 6.0, 4.0, 2.0, 0.0) + ((-2.0,) if neg else ()):
        lab = ('−2.0' if v < 0 else ('0' if v == 0 else f'{v:.1f}'))
        ko(X(0) - 3.4 - 5.6 * len(lab), Y(v) - 4.2, X(0) - 1.6, Y(v) + 4.6)
    for t in (0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06):
        lab = '0' if t == 0 else f'{t:.2f}'
        ko(X(t) - 2.9 * len(lab) - 1.2, Y(0) + 4.2, X(t) + 2.9 * len(lab) + 1.2, Y(0) + 13.8)
    ko(11.0, 13.4, 32.0, 23.6)
    ko(X(0.06) - 7.0, Y(0) + ts_y - 8.0, X(0.06) + 16.0, Y(0) + ts_y + 2.4)
    for v in (8.0, 6.0, 4.0, 2.0, 0.0) + ((-2.0,) if neg else ()):  # labels
        lab = ('−2.0' if v < 0 else ('0' if v == 0 else f'{v:.1f}'))
        o.append(text(X(0) - 3.2, Y(v) + 3.4, lab, 10.0, 'end'))
    for i, t in enumerate((0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06)):
        o.append(text(X(t), Y(0) + 12.2, '0' if t == 0 else f'{t:.2f}', 10.0, 'middle'))
    o.append(text(12.3, 21.4, '<tspan font-style="italic">V</tspan> / V', 10.0))
    o.append(text(X(0.06) + 4.5, Y(0) + ts_y, '<tspan font-style="italic">t</tspan> / s', 10.0, 'middle'))
    return o


def fig4_2():
    w, h = 432.5, 170.19
    o = grid(w, h)
    pts, d = [], ''
    def V(t):
        return max(0.0, 6.0 * math.cos(2 * math.pi * t / 0.03))
    ts = [i * 0.00005 for i in range(0, int(0.0639 / 0.00005) + 1)]
    d = 'M' + 'L'.join(f'{X(t):.2f} {Y(V(t)):.2f}' for t in ts)
    o.append(path(d, sw=1.1, join='round'))
    return svg(w, h, ''.join(o))


# the decay printed in Fig. 4.3 (read off the picture: V at t, s) - not a pure exponential, kept as printed
DECAY = [(0.0, 6.0), (0.0017, 5.915), (0.0031, 5.79), (0.0045, 5.69), (0.0059, 5.615), (0.0073, 5.53), (0.0087, 5.44),
         (0.0101, 5.36), (0.0116, 5.30), (0.013, 5.25), (0.0144, 5.195), (0.0158, 5.145), (0.0172, 5.10), (0.0186, 5.05),
         (0.02, 5.01), (0.0214, 4.97), (0.0228, 4.93), (0.0242, 4.89), (0.0256, 4.86), (0.0268, 4.84)]


def fig4_3():
    w, h = 433.0, 170.27
    o = grid(w, h, neg=False, ts_y=25.0)
    def rise(t0, t1):
        return [(t, 6.0 * math.cos(2 * math.pi * (t - t1) / 0.03)) for t in [t0 + (t1 - t0) * i / 20 for i in range(21)]]
    seg = DECAY + rise(0.0268, 0.03)[1:] + [(t + 0.03, v) for t, v in DECAY[1:]] + [(t + 0.03, v) for t, v in rise(0.0268, 0.03)[1:]] \
        + [(t + 0.06, v) for t, v in DECAY[1:] if t + 0.06 <= 0.0646]
    o.append(path(smooth([(X(t), Y(v)) for t, v in seg]), sw=1.1, join='round'))
    return svg(w, h, ''.join(o))


# ------------------------------------------------------------------ Fig. 5.1: the aluminium frame in the field
def fig5_1():
    w, h = 220.5, 194.27
    o = []
    # outer corners of the front face (B top-left, C top-right, D bottom-right, A bottom-left) and the window
    B, C, Dd, A = (106.0, 10.8), (170.0, 46.0), (170.0, 161.0), (106.0, 126.0)
    Bi, Ci, Di, Ai = (114.6, 24.6), (161.4, 50.4), (161.4, 145.0), (114.6, 119.4)
    dep = (2.6, 0.0)                                   # the frame's thickness, seen on its right and bottom
    def P(*pts):
        return 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + 'Z'
    o.append(path(P(C, (C[0] + dep[0], C[1] + 1.4), (Dd[0] + dep[0], Dd[1] + 1.4), Dd), sw=0.6, fill='#9a9a9a'))
    o.append(path(P(A, Dd, (Dd[0] + dep[0], Dd[1] + 1.4), (A[0] + dep[0], A[1] + 1.4)), sw=0.6, fill='#9a9a9a'))
    o.append(f'<path d="{P(B, C, Dd, A)}{P(Ai, Di, Ci, Bi)}" fill="#d9d9d9" fill-rule="evenodd" stroke="#000000" stroke-width="0.9"/>')
    o.append(path(P((Bi[0] - 2.4, Bi[1] - 1.3), Bi, Ai, (Ai[0] - 2.4, Ai[1] - 1.3)), sw=0.4, fill='#bdbdbd'))   # inner side faces
    o.append(path(P(Ai, Di, (Di[0], Di[1] - 2.6), (Ai[0], Ai[1] - 2.6)), sw=0.4, fill='#bdbdbd'))
    o.append(line(137.0, 45.5, 150.5, 83.0, sw=0.45, col=GREY))       # the plane of the frame (reflection lines)
    o.append(line(143.5, 54.0, 152.5, 74.0, sw=0.45, col=GREY))
    # field lines with arrowheads
    o.append(arrow(75.5, 88.0, 130.5, 73.8, sw=0.6, L=8.0, half=2.6))
    o.append(arrow(86.0, 123.5, 140.5, 108.2, sw=0.6, L=8.0, half=2.6))
    # dimensions: 60 cm along BC, 85 cm along CD, with dashed extension lines
    o.append(line(110.0, 8.5, 134.5, 1.8, sw=0.45, col=GREY, dash='2 1.5'))
    o.append(line(174.0, 44.0, 194.0, 39.5, sw=0.45, col=GREY, dash='2 1.5'))
    o.append(line(174.0, 160.0, 194.0, 154.5, sw=0.45, col=GREY, dash='2 1.5'))
    o.append(arrow(123.0, 6.4, 184.0, 42.2, sw=0.6, L=7.5, half=2.4, both=True))
    o.append(arrow(183.5, 47.5, 183.5, 159.0, sw=0.6, L=7.5, half=2.4, both=True))
    o.append(text(150.0, 20.4, '60 cm', 11.0))
    o.append(text(190.0, 109.2, '85 cm', 10.5))
    for (x, y, t) in ((98.6, 12.2, 'B'), (174.3, 55.6, 'C'), (98.4, 130.6, 'A'), (173.6, 170.8, 'D')):
        o.append(text(x, y, t, 11.0))
    o.append(text(36.0, 24.0, 'aluminium', 11.0))
    o.append(text(36.0, 35.0, 'frame', 11.0))
    o.append(line(73.0, 29.8, 110.0, 36.0, sw=0.5, col=GREY))
    o.append(text(3.0, 94.0, 'magnetic field', 11.0))
    o.append(text(3.0, 106.6, 'flux density', 11.0))
    o.append(text(4.0, 119.6, '1.8 x 10<tspan font-size="7.5" dy="-4.2">−4</tspan><tspan dy="4.2"> T</tspan>', 11.0))
    return svg(w, h, ''.join(o))


# Fig. 1.2 (the Earth) stays the printed picture: Dhruv round 87, 'replace ours with the original for this image'
# (fig1_2 kept above for reference, not written)
FIGS = {'9702_2003ON_04_q01ai_fig1-1': fig1_1, '9702_2003ON_04_q02b_fig2-1': fig2_1,
        '9702_2003ON_04_q04_fig4-1': fig4_1, '9702_2003ON_04_q04_fig4-2': fig4_2, '9702_2003ON_04_q04b_fig4-3': fig4_3,
        '9702_2003ON_04_q05b_fig5-1': fig5_1}

if __name__ == '__main__':
    for k, f in FIGS.items():
        open(os.path.join(D, k + '.svg'), 'w').write(f())
        print(k)
