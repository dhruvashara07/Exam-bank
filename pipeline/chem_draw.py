"""Chemistry: draw a displayed formula from a hand-checked GRID SPEC (pipeline/chem_structs.json) in OUR mark-scheme font and
size - Dhruv round 55: 'our font and size', 'use colour when they use it', 'check angle and alignment and proportion'
(docs/CHEM_PLAN.md section 14). Like the maths SPECS: the spec is data written from the print and checked side by side.

SPEC  {"grid": ["H  C  C  H", ...], "dx": 22, "dy": 20, "bonds": ["0,1=0,2", "1,1/0,2", "0,1 x 0,2"], "colour": {...}, ...}
- grid: one string per row, cells separated by spaces, '.' = empty. Atom labels as printed ('C', 'H', 'Cl', 'CH3', 'COOH',
  'CH2OH', 'H2N'; digits after a letter are subscripts, a trailing '+' / '-' a charge). '~' = a free bond end (polymer
  '-C-C-' continuation bonds), 'BOX' / 'BOXg' / 'BOXk' / 'BOXh' = the repeat-unit box (white / grey / black / hatched).
- bonds made automatically between ORTHOGONAL neighbours unless both ends are end groups (H, Cl, OH, CH3, ...): the usual
  'H above / below C' layout. 'bonds' adds or changes: 'r,c-r,c' single, 'r,c=r,c' double, 'r,c#r,c' triple (also for
  diagonal neighbours), 'r,c x r,c' removes an automatic bond.
- at: {'r,c': [col, row]} fractional cell position (an atom at the print's angle).
- dx / dy: column / row spacing in pt (the print's proportions; diagonal bond angle = atan(dy/dx)); 'colour': '#c00000' for all,
  or {"r,c": "#c00000"} per atom (as printed); 'align': 'left' (default) - the picture starts at the cell's text margin (367).

- auto: false = no automatic bonds (free layouts: every atom placed by 'at', every bond listed); '*' = a bond junction
  without a letter (skeletal chain crossings, 2021 MJ 41); shapes: [{'rrect': [x0, y0, x1, y1, radius], 'sw': w},
  {'ellipse': [cx, cy, rx, ry]}, {'text': 'n' / 'OR', 'at': [x, y], 'bold': 1}] in grid units (frames, oval brackets, 'n').
- type 'dotcross': dot-and-cross diagram of ions (draw_dotcross); {'drop': true}: a junk crop removed (ms_layout).

    svg, w, h = chem_draw.draw(spec)
"""
import math
import re

from PIL import ImageFont

FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
FAMILY = 'Liberation Sans, Arial, Helvetica, sans-serif'
SIZE = 11.0                    # the mark-scheme text size
SUBS = 0.7                     # subscript / charge size factor
CAP = 0.729 * SIZE             # cap height of Liberation Sans
BOND_W = 0.8
GAP = 1.6                      # white space between a bond end and its letter
DBL = 1.4                      # half distance of the two lines of a double bond
END = {'H', 'Cl', 'Br', 'F', 'I', 'OH', 'HO', 'CH3', 'H3C', 'CH2OH', 'COOH', 'R', 'C6H5', 'NH2', 'H2N', 'CN', 'NO2', 'Na', 'K'}
_F = None


def tw(t, s):
    global _F
    if _F is None:
        _F = ImageFont.truetype(FONT, 1000)
    return _F.getlength(t) * s / 1000.0


def runs(label):
    """'CH3' -> [('C',0),('H',0),('3',1)]: digits after a letter are subscripts, a trailing +/- a superscript charge."""
    out = []
    for i, ch in enumerate(label):
        if ch.isdigit() and i > 0 and (label[i - 1].isalpha() or label[i - 1].isdigit()):
            out.append((ch, 1))
        elif ch in '+-−' and i == len(label) - 1 and i > 0:
            out.append(('−' if ch != '+' else '+', 2))
        else:
            out.append((ch, 0))
    return out


def width(label):
    return sum(tw(t, SIZE * (SUBS if k else 1)) for t, k in runs(label))


def cell(s):
    r, c = s.split(',')
    return int(r), int(c)


def _shape_pts(sh, dx, dy):
    """Extent of a free shape (coordinates in grid units: x * dx, y * dy pt; radius / stroke / size in pt)."""
    if 'rrect' in sh:
        x0, y0, x1, y1 = sh['rrect'][:4]
        w = sh.get('sw', BOND_W) / 2
        return [(x0 * dx - w, y0 * dy - w), (x1 * dx + w, y1 * dy + w)]
    if 'ellipse' in sh:
        cx, cy, rx, ry = sh['ellipse']
        return [(cx * dx - rx - 1, cy * dy - ry - 1), (cx * dx + rx + 1, cy * dy + ry + 1)]
    if 'line' in sh:                                  # a plain rule (2014 ON 33 7(a)(i): the line that splits the marks, C5)
        x0, y0, x1, y1 = sh['line']
        return [(x0 * dx, y0 * dy), (x1 * dx, y1 * dy)]
    if 'text' in sh:
        x, y = sh['at']; sz = sh.get('size', SIZE)
        return [(x * dx, y * dy - 0.75 * sz), (x * dx + tw(sh['text'], sz) * (1.06 if sh.get('bold') else 1), y * dy + 0.25 * sz)]
    return []


def _shape_svg(sh, dx, dy, mx, my):
    sw = sh.get('sw', BOND_W)
    if 'rrect' in sh:
        x0, y0, x1, y1, rad = sh['rrect']
        return (f'<rect x="{x0 * dx - mx:.2f}" y="{y0 * dy - my:.2f}" width="{(x1 - x0) * dx:.2f}" height="{(y1 - y0) * dy:.2f}" '
                f'rx="{rad}" ry="{rad}" fill="none" stroke="#000" stroke-width="{sw}"/>')
    if 'line' in sh:
        x0, y0, x1, y1 = sh['line']
        return f'<line x1="{x0 * dx - mx:.2f}" y1="{y0 * dy - my:.2f}" x2="{x1 * dx - mx:.2f}" y2="{y1 * dy - my:.2f}" stroke="#000" stroke-width="{sw}"/>'
    if 'ellipse' in sh:
        cx, cy, rx, ry = sh['ellipse']
        return f'<ellipse cx="{cx * dx - mx:.2f}" cy="{cy * dy - my:.2f}" rx="{rx}" ry="{ry}" fill="none" stroke="#000" stroke-width="{sw}"/>'
    if 'text' in sh:
        x, y = sh['at']
        b = ' font-weight="bold"' if sh.get('bold') else ''
        st = ' font-style="italic"' if sh.get('italic') else ''
        return (f'<text x="{x * dx - mx:.2f}" y="{y * dy - my:.2f}" font-family="{FAMILY}" font-size="{sh.get("size", SIZE)}"{b}{st} '
                f'fill="{sh.get("colour", "#000000")}">{sh["text"]}</text>')
    return ''


def draw_dotcross(spec):
    """Dot-and-cross diagram of ions (Dhruv 2026-12-01: 'redraw them, layout as printed'), coordinates in pt as printed:
    ions [{c: [x, y], r: [shell radii], label, e: [[shell, angle (0 top, clockwise), 'x' | 'o' | pair 'xx' / 'oo' / 'xo' / 'ox']]}],
    brackets [[x_line, y0, y1, serif (+ right / - left)]], charges [{t: '+' | '-', c: [x, y], s: half size}], dotlines
    [[x0, x1, y]], dot (radius), cross (half size), pair (half distance of a pair), sw (line width).
    Covalent diagrams (2017 ON 41 4(c)(ii), C4a): an electron item may carry a 4th value = its distance from the centre in pt
    (a shared pair in the overlap of two shells, not on a shell line); 'open': true draws 'o' as an open circle (as printed).
    texts [[t, x, baseline y, size]]: printed charges with a number ('2+', '2\u2212'; 2015 ON 32 6(h), C4b); r: [] = no shell
    circles (every electron then carries its distance)."""
    dot, crs, pr, sw = spec.get('dot', 4.0), spec.get('cross', 2.8), spec.get('pair', 5.2), spec.get('sw', 0.75)
    W, H = spec['w'], spec['h']
    y_off = spec.get('top', 0.0)                           # room above the printed box (a charge printed above it)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.2f}" height="{H + y_off:.2f}" viewBox="0 {-y_off:.2f} {W:.2f} {H + y_off:.2f}">']
    for x, y0, y1, sf in spec.get('brackets', []):
        o.append(f'<polyline points="{x + sf:.2f},{y0:.2f} {x:.2f},{y0:.2f} {x:.2f},{y1:.2f} {x + sf:.2f},{y1:.2f}" fill="none" stroke="#000" stroke-width="{sw}"/>')
    for x0, x1, y in spec.get('dotlines', []):
        n = int((x1 - x0) / 2.9) + 1
        for k in range(n):
            o.append(f'<circle cx="{x0 + k * 2.9:.2f}" cy="{y:.2f}" r="0.55" fill="#000"/>')
    for ch in spec.get('charges', []):
        (x, y), s_ = ch['c'], ch.get('s', 4.6)
        o.append(f'<line x1="{x - s_:.2f}" y1="{y:.2f}" x2="{x + s_:.2f}" y2="{y:.2f}" stroke="#000" stroke-width="1.1"/>')
        if ch['t'] == '+':
            o.append(f'<line x1="{x:.2f}" y1="{y - s_:.2f}" x2="{x:.2f}" y2="{y + s_:.2f}" stroke="#000" stroke-width="1.1"/>')
    for t_, x_, y_, s_ in spec.get('texts', []):
        o.append(f'<text x="{x_:.2f}" y="{y_:.2f}" font-family="{FAMILY}" font-size="{s_}" fill="#000">{t_}</text>')
    for ion in spec['ions']:
        cx, cy = ion['c']
        for r in ion['r']:
            o.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="#000" stroke-width="{sw}"/>')
        lab = ion['label']
        size = spec.get('size', 10.0)
        if lab == 'Cl':                                    # Cambridge prints chlorine with an italic l (as in our MS text)
            t = 'C<tspan font-style="italic">l</tspan>'; w_ = tw('Cl', size)
        else:
            t = lab; w_ = tw(lab, size)
        o.append(f'<text x="{cx - w_ / 2:.2f}" y="{cy + 0.36 * size:.2f}" font-family="{FAMILY}" font-size="{size}" fill="#000">{t}</text>')
        for item in ion['e']:
            sh, ang, kind = item[:3]
            r = item[3] if len(item) > 3 else ion['r'][sh]
            a = math.radians(ang)
            px, py = cx + r * math.sin(a), cy - r * math.cos(a)
            tx, ty = math.cos(a), math.sin(a)
            pts = [(px, py, kind)] if len(kind) == 1 else [(px - pr * tx, py - pr * ty, kind[0]), (px + pr * tx, py + pr * ty, kind[1])]
            for x, y, k in pts:
                if k == 'o' and spec.get('open'):
                    o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{dot}" fill="none" stroke="#000" stroke-width="{sw}"/>')
                elif k == 'o':
                    o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{dot}" fill="#000"/>')
                else:
                    o.append(f'<path d="M{x - crs:.2f},{y - crs:.2f}L{x + crs:.2f},{y + crs:.2f}M{x - crs:.2f},{y + crs:.2f}L{x + crs:.2f},{y - crs:.2f}" '
                             f'stroke="#000" stroke-width="{sw}" fill="none"/>')
    o.append('</svg>')
    return '\n'.join(o), W, H + y_off


def draw(spec):
    if spec.get('type') == 'dotcross':
        return draw_dotcross(spec)
    dx, dy = float(spec.get('dx', 22)), float(spec.get('dy', 20))
    rows = [r.split() for r in spec['grid']]
    atoms = {}
    for r, row in enumerate(rows):
        for c, t in enumerate(row):
            if t != '.':
                atoms[(r, c)] = t
    col = spec.get('colour')
    def colour(rc):
        if isinstance(col, str):
            return col
        if isinstance(col, dict):
            return col.get(f'{rc[0]},{rc[1]}', '#000000')
        return '#000000'
    at = {cell(k): v for k, v in spec.get('at', {}).items()}     # 'r,c': [col, row] fractional: an atom at the print's angle
    def pos(rc):
        if rc in at:
            return at[rc][0] * dx, at[rc][1] * dy
        return rc[1] * dx, rc[0] * dy
    def is_atom(t):
        return t not in ('~', '*') and not t.startswith('BOX')
    # bonds
    B = {}
    for (r, c), t in (atoms.items() if spec.get('auto', True) else ()):
        for rr, cc in ((r, c + 1), (r + 1, c)):
            u = atoms.get((rr, cc))
            if u is None:
                continue
            if (t in END or t == '~') and (u in END or u == '~'):
                continue
            B[frozenset({(r, c), (rr, cc)})] = 1
    for b in spec.get('bonds', []):
        m = re.fullmatch(r'\s*(\d+,\d+)\s*([-=#x/])\s*(\d+,\d+)\s*', b)
        a_, op, b_ = cell(m.group(1)), m.group(2), cell(m.group(3))
        k = frozenset({a_, b_})
        if op == 'x':
            B.pop(k, None)
        else:
            B[k] = {'-': 1, '/': 1, '=': 2, '#': 3}[op]
    # letter boxes (first letter centred on the cell; the rest of the label runs to the right, or to the left for 'H3C', 'HO')
    box = {}
    for rc, t in atoms.items():
        x, y = pos(rc)
        if not is_atom(t):
            continue
        w = width(t)
        main = t[-1] if t in ('HO', 'H3C', 'H2N') else t[0]     # the bonding atom letter: O of HO, C of H3C, N of H2N
        wm = tw(main, SIZE)
        lx0 = x - w + wm / 2 if t in ('HO', 'H3C', 'H2N') else x - wm / 2
        box[rc] = (lx0, lx0 + w, x - wm / 2, x + wm / 2)
    def clip(rc, ux, uy):
        if rc not in box:
            return 0.0
        x, y = pos(rc)
        lx0, lx1, mx0, mx1 = box[rc]
        x0, x1 = (mx0, mx1) if abs(uy) > 0.3 else (lx0, lx1)
        hx0, hx1 = x - x0 + GAP, x1 - x + GAP
        hy = CAP / 2 + GAP
        ts = []
        if ux > 1e-6: ts.append(hx1 / ux)
        if ux < -1e-6: ts.append(hx0 / -ux)
        if abs(uy) > 1e-6: ts.append(hy / abs(uy))
        return min(ts) if ts else 0.0
    out_lines = []
    for k, n in B.items():
        a_, b_ = sorted(k)
        (x0, y0), (x1, y1) = pos(a_), pos(b_)
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
        boxa = atoms[a_].startswith('BOX'); boxb = atoms[b_].startswith('BOX')
        t0 = (spec.get('box_w', 18) / 2 if boxa else clip(a_, ux, uy)) if atoms[a_] not in ('~', '*') else 0
        t1 = L - ((spec.get('box_w', 18) / 2 if boxb else clip(b_, -ux, -uy)) if atoms[b_] not in ('~', '*') else 0)
        if atoms[a_] == '~': t0 = L * 0.15
        if atoms[b_] == '~': t1 = L * 0.85
        ca, cb = colour(a_), colour(b_)
        c_ = ca if ca == cb else '#000000'
        offs = [0.0] if n == 1 else ([-DBL, DBL] if n == 2 else [-2 * DBL, 0.0, 2 * DBL])
        for o in offs:
            out_lines.append((x0 + ux * t0 - uy * o, y0 + uy * t0 + ux * o, x0 + ux * t1 - uy * o, y0 + uy * t1 + ux * o, c_))
    # extent
    xs, ys = [], []
    for rc, t in atoms.items():
        x, y = pos(rc)
        if rc in box:
            xs += [box[rc][0], box[rc][1]]; ys += [y - CAP / 2 - 1.5, y + CAP / 2 + 3.5]
        elif t.startswith('BOX'):
            bw, bh = spec.get('box_w', 18), spec.get('box_h', 8)
            xs += [x - bw / 2, x + bw / 2]; ys += [y - bh / 2, y + bh / 2]
    for l in out_lines:
        xs += [l[0], l[2]]; ys += [l[1], l[3]]
    shp = spec.get('shapes', [])
    for sh in shp:
        for x_, y_ in _shape_pts(sh, dx, dy):
            xs.append(x_); ys.append(y_)
    mx, my = min(xs) - 1.0, min(ys) - 1.0
    W, H = max(xs) - mx + 1.0, max(ys) - my + 1.0
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.2f}" height="{H:.2f}" viewBox="0 0 {W:.2f} {H:.2f}">']
    for rc, t in atoms.items():
        if t.startswith('BOX'):
            x, y = pos(rc); bw, bh = spec.get('box_w', 18), spec.get('box_h', 8)
            fill = {'BOX': '#ffffff', 'BOXg': '#999999', 'BOXk': '#000000', 'BOXh': 'url(#hatch)'}.get(t, '#ffffff')
            if t == 'BOXh':
                svg.append('<defs><pattern id="hatch" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                           '<line x1="0" y1="0" x2="0" y2="3" stroke="#000" stroke-width="0.6"/></pattern></defs>')
            svg.append(f'<rect x="{x - bw / 2 - mx:.2f}" y="{y - bh / 2 - my:.2f}" width="{bw}" height="{bh}" fill="{fill}" '
                       f'stroke="#000" stroke-width="{BOND_W}"/>')
    for sh in shp:
        svg.append(_shape_svg(sh, dx, dy, mx, my))
    for x0, y0, x1, y1, c_ in out_lines:
        svg.append(f'<line x1="{x0 - mx:.2f}" y1="{y0 - my:.2f}" x2="{x1 - mx:.2f}" y2="{y1 - my:.2f}" stroke="{c_}" stroke-width="{BOND_W}"/>')
    for rc, t in atoms.items():
        if rc not in box:
            continue
        x, y = pos(rc)
        base = y + CAP / 2 - my
        spans, cur = [], 0.0
        for ch, k in runs(t):
            want = 2.4 if k == 1 else (-4.0 if k == 2 else 0.0)
            fs = f' font-size="{SIZE * SUBS:.1f}"' if k else ''
            spans.append(f'<tspan dy="{want - cur:.1f}"{fs}>{ch}</tspan>'); cur = want
        svg.append(f'<text x="{box[rc][0] - mx:.2f}" y="{base:.2f}" font-family="{FAMILY}" font-size="{SIZE}" fill="{colour(rc)}">{"".join(spans)}</text>')
    svg.append('</svg>')
    return '\n'.join(svg), W, H
