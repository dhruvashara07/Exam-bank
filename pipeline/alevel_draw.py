"""9702 mark schemes: a SCANNED answer picture drawn again on the question's own (vector) figure (Dhruv round 68,
2022 FM 42 4(b)(iii): 'you know the question image, draw the answer on it').

Specs are data read from the scan by eye, like chem_structs.json / ms_graphs.SPECS, in pipeline/alevel_ms_draws.json,
keyed '<session>/p<NN>:<picture file>' (the picture of the mark-scheme unit). A spec:
    'onfig':  the question figure id (its SVG in the store's figures/ is copied unchanged)
    'scale':  size of the drawing against the figure (default 1.0)
    'lines':  [[x0, y0, x1, y1, 'dash' | 'solid'], ...]  construction lines, grey, in the figure's own pt
    'arrows': [[x0, y0, x1, y1], ...]                      the answer, black, arrowhead at (x1, y1)
    'pad':    [left, top, right, bottom] extra room around the figure (pt, default 0)
ms_layout._chem_redraw puts the drawing in place of the picture (the same code as the chemistry redraws).
"""
import math
import os
import re

GREY = '#7f7f7f'


def _inner(svg):
    """The figure's drawing without its outer <svg> tag (defs, clip paths and fonts kept)."""
    a = svg.index('>', svg.index('<svg')) + 1
    b = svg.rindex('</svg>')
    body = svg[a:b]
    return re.sub(r'<title>.*?</title>|<desc>.*?</desc>', '', body, flags=re.S)


def _size(svg):
    m = re.search(r'viewBox="([\d.\s-]+)"', svg)
    v = [float(x) for x in m.group(1).split()]
    return v[2], v[3]


def _arrow(x0, y0, x1, y1, sw=1.2, head=6.0):
    a = math.atan2(y1 - y0, x1 - x0)
    hx = [x1 - head * math.cos(a - s * 0.38) for s in (1, -1)]
    hy = [y1 - head * math.sin(a - s * 0.38) for s in (1, -1)]
    bx, by = x1 - head * 0.8 * math.cos(a), y1 - head * 0.8 * math.sin(a)
    return (f'<path d="M{x0:.2f} {y0:.2f}L{bx:.2f} {by:.2f}" stroke="#000000" stroke-width="{sw}" fill="none"/>'
            f'<path d="M{x1:.2f} {y1:.2f}L{hx[0]:.2f} {hy[0]:.2f}L{hx[1]:.2f} {hy[1]:.2f}Z" fill="#000000"/>')


def draw(sp, store):
    """-> (svg, w, h) in pt."""
    fid = sp['onfig']
    src = open(os.path.join(store, 'figures', fid + '.svg')).read()
    fw, fh = _size(src)
    pl, pt, pr, pb = sp.get('pad', [0, 0, 0, 0])
    k = sp.get('scale', 1.0)
    W, H = (fw + pl + pr) * k, (fh + pt + pb) * k
    over = []
    for x0, y0, x1, y1, st in sp.get('lines', []):
        dash = ' stroke-dasharray="3 2"' if st == 'dash' else ''
        over.append(f'<path d="M{x0:.2f} {y0:.2f}L{x1:.2f} {y1:.2f}" stroke="{GREY}" stroke-width="0.6" fill="none"{dash}/>')
    for x0, y0, x1, y1 in sp.get('arrows', []):
        over.append(_arrow(x0, y0, x1, y1))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" version="1.1" '
           f'width="{W:.2f}" height="{H:.2f}" viewBox="{-pl:.2f} {-pt:.2f} {fw + pl + pr:.2f} {fh + pt + pb:.2f}">'
           f'<g>{_inner(src)}</g><g>{"".join(over)}</g></svg>')
    return svg, W, H
