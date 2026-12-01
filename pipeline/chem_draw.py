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


def draw(spec):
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
        return t not in ('~',) and not t.startswith('BOX')
    # bonds
    B = {}
    for (r, c), t in atoms.items():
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
        t0 = (spec.get('box_w', 18) / 2 if boxa else clip(a_, ux, uy)) if atoms[a_] != '~' else 0
        t1 = L - ((spec.get('box_w', 18) / 2 if boxb else clip(b_, -ux, -uy)) if atoms[b_] != '~' else 0)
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
