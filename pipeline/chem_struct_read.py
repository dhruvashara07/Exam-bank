"""Chemistry: read a printed displayed formula (a mark-scheme picture: raster img_ms*.png or vector msfml*.svg) into a SPEC
- atoms (label, centre in pt, colour) and bonds (atom / free end, order) - so pipeline/chem_draw.py can redraw it in our font
(Dhruv round 55, docs/CHEM_PLAN.md section 14). LOCAL TOOL: its output goes to pipeline/chem_structs.json, which is checked by
eye (side-by-side sheets) and corrected by hand there; the Action only renders the stored specs.

    python3 pipeline/chem_struct_read.py read <picture file> <w_pt> <h_pt>      -> spec JSON on stdout
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTS = ['/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
         '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
         '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf']
CHARS = 'CHONSRBrlFIPKnaei23456'      # atom letters, the 'r' of Br, 'l' of Cl, subscripts, 'n'
PX_PER_PT = 4.0                         # working resolution


def load(path, w_pt, h_pt):
    """RGB float array on white, scaled to PX_PER_PT."""
    if path.endswith('.svg'):
        from playwright.sync_api import sync_playwright
        W, H = int(round(w_pt * PX_PER_PT)), int(round(h_pt * PX_PER_PT))
        html = (f'<html><body style="margin:0;background:#fff"><img src="file://{os.path.abspath(path)}" '
                f'style="width:{W}px;height:{H}px;display:block"></body></html>')
        open('/tmp/_csr.html', 'w').write(html)
        with sync_playwright() as p:
            b = p.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': H})
            pg.goto('file:///tmp/_csr.html'); pg.wait_for_timeout(200); pg.screenshot(path='/tmp/_csr.png'); b.close()
        im = Image.open('/tmp/_csr.png').convert('RGB')
    else:
        im0 = Image.open(path).convert('RGBA')
        bg = Image.new('RGBA', im0.size, 'white'); bg.alpha_composite(im0)
        W, H = int(round(w_pt * PX_PER_PT)), int(round(h_pt * PX_PER_PT))
        im = bg.convert('RGB').resize((W, H), Image.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255.0


_TPL = {}
from functools import lru_cache


def templates(size=32):
    """Binary glyph templates (fixed box size, glyph centred, aspect kept) for every char in every font."""
    if _TPL:
        return _TPL
    for fp in FONTS:
        f = ImageFont.truetype(fp, 120)
        for ch in CHARS:
            im = Image.new('L', (200, 200), 0); d = ImageDraw.Draw(im); d.text((40, 20), ch, font=f, fill=255)
            a = np.asarray(im) > 128
            ys, xs = np.nonzero(a)
            g = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            _TPL.setdefault(ch, []).append((norm(g, size), g.shape[1] / g.shape[0]))
    return _TPL


def norm(g, size=32):
    h, w = g.shape
    s = size / max(h, w)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((max(1, round(w * s)), max(1, round(h * s))), Image.BILINEAR)
    out = np.zeros((size, size), np.float32)
    a = np.asarray(im) / 255.0
    y0, x0 = (size - a.shape[0]) // 2, (size - a.shape[1]) // 2
    out[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
    return out


def classify(g, allowed=None):
    """Best char for a binary glyph crop: correlation with the templates + aspect ratio."""
    n = norm(g.astype(np.float32))
    asp = g.shape[1] / g.shape[0]
    best = (-9, '?')
    for ch, ts in templates().items():
        if allowed and ch not in allowed:
            continue
        for t, ta in ts:
            a, b = n - n.mean(), t - t.mean()
            c = float((a * b).sum() / (math.sqrt((a * a).sum() * (b * b).sum()) + 1e-6))
            c -= 0.25 * abs(math.log((asp + 0.05) / (ta + 0.05)))
            best = max(best, (c, ch))
    return best[1], best[0]


def components(mask):
    import cv2
    n, lab, st, cen = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        out.append({'i': i, 'x0': x, 'y0': y, 'x1': x + w, 'y1': y + h, 'w': w, 'h': h, 'a': a})
    return lab, out


def segments(mask, min_len):
    """Straight line segments of a mask (bonds): probabilistic Hough on the skeleton, collinear pieces merged."""
    from skimage.morphology import skeletonize
    from skimage.transform import probabilistic_hough_line
    sk = skeletonize(mask)
    ls = probabilistic_hough_line(sk, threshold=8, line_length=int(min_len), line_gap=int(max(2, min_len * 0.35)), rng=1)
    segs = [((float(a[0]), float(a[1])), (float(b[0]), float(b[1]))) for a, b in ls]
    return merge_segments(segs)


def merge_segments(segs, ang_tol=6.0, dist_tol=3.0):
    def ang(s):
        (x0, y0), (x1, y1) = s
        return math.degrees(math.atan2(y1 - y0, x1 - x0)) % 180
    def dist_pt_line(p, s):
        (x0, y0), (x1, y1) = s
        L = math.hypot(x1 - x0, y1 - y0) or 1
        return abs((x1 - x0) * (y0 - p[1]) - (x0 - p[0]) * (y1 - y0)) / L
    out = []
    for s in sorted(segs, key=lambda s: -math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1])):
        for k, o in enumerate(out):
            da = abs(ang(s) - ang(o)); da = min(da, 180 - da)
            if da < ang_tol and dist_pt_line(s[0], o) < dist_tol and dist_pt_line(s[1], o) < dist_tol:
                # same line: extend o over s if they overlap / touch along the line
                (ox0, oy0), (ox1, oy1) = o
                dx, dy = ox1 - ox0, oy1 - oy0; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
                ts = [0, L] + [((p[0] - ox0) * ux + (p[1] - oy0) * uy) for p in s]
                if min(ts[2:]) <= L + dist_tol * 2 and max(ts[2:]) >= -dist_tol * 2:
                    t0, t1 = min(ts), max(ts)
                    out[k] = ((ox0 + ux * t0, oy0 + uy * t0), (ox0 + ux * t1, oy0 + uy * t1))
                    break
        else:
            out.append(s)
    return out


UPPER = 'CHONRBS'
LOWER = {'C': 'l', 'B': 'r', 'N': 'a'}          # second letters of element symbols seen in the papers


@lru_cache(maxsize=4096)
def glyph_tpl(ch, cap_px, fp):
    """Darkness template of one char, scaled so a capital is cap_px tall."""
    f = ImageFont.truetype(fp, 200)
    capb = f.getbbox('H')
    s = cap_px / (capb[3] - capb[1])
    f = ImageFont.truetype(fp, max(6, int(round(200 * s))))
    im = Image.new('L', (int(cap_px * 3) + 20, int(cap_px * 3) + 20), 0)
    ImageDraw.Draw(im).text((10, 10), ch, font=f, fill=255)
    a = np.asarray(im).astype(np.float32) / 255
    ys, xs = np.nonzero(a > 0.3)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def find_letters(dark, H):
    """Template matching of every atom letter at cap height H px -> [(score, ch, x0, y0, x1, y1)] after non-max suppression."""
    import cv2
    hits = []
    for fp in FONTS:
        for ch in UPPER + '2356':
            capn = H * (0.68 if ch in '23456' else 1.0)
            t = glyph_tpl(ch, round(capn, 1), fp)
            if t.shape[0] < 4 or t.shape[0] >= dark.shape[0] or t.shape[1] >= dark.shape[1]:
                continue
            r = cv2.matchTemplate(dark, t, cv2.TM_CCOEFF_NORMED)
            peak = (r == cv2.dilate(r, np.ones((5, 5), np.uint8))) & (r > 0.55)     # local maxima only
            ys, xs = np.nonzero(peak)
            for y, x in zip(ys, xs):
                hits.append((float(r[y, x]), ch, int(x), int(y), int(x + t.shape[1]), int(y + t.shape[0])))
    hits.sort(key=lambda h: -h[0])
    keep = []
    for h in hits:
        bx = (h[2], h[3], h[4], h[5])
        ok = True
        for k in keep:
            ix = max(0, min(bx[2], k[4]) - max(bx[0], k[2])); iy = max(0, min(bx[3], k[5]) - max(bx[1], k[3]))
            if ix * iy > 0.2 * min((bx[2] - bx[0]) * (bx[3] - bx[1]), (k[4] - k[2]) * (k[5] - k[3])):
                ok = False; break
        if ok:
            keep.append(h)
    return keep


def read(path, w_pt, h_pt):
    import cv2
    rgb = load(path, w_pt, h_pt)
    gray = rgb.mean(axis=2)
    dark = np.clip(1.0 - gray, 0, 1).astype(np.float32)
    ink = gray < 0.80
    lab, comps = components(ink)
    S = PX_PER_PT
    hs = sorted(c['h'] for c in comps if 0.4 < c['w'] / max(c['h'], 1) < 1.4 and 2.5 * S <= c['h'] <= 25 * S and c['a'] > 0.15 * c['w'] * c['h'])
    if not hs:
        return None
    H0 = float(np.median(hs[len(hs) // 3:]))
    best = None                         # the cap height that explains the letters best
    for f in (0.88, 1.0, 1.12):
        ks = find_letters(dark, H0 * f)
        sc = sum(h[0] for h in ks if h[1] in UPPER and h[0] > 0.7)
        if best is None or sc > best[0]:
            best = (sc, H0 * f, ks)
    _, H, ks = best
    import cv2
    for k in [k for k in ks if k[1] in LOWER and k[0] > 0.72]:      # 'l' of Cl / 'r' of Br: only right after its capital
        ch2 = LOWER[k[1]]
        x0w, x1w = k[4], int(k[4] + 0.9 * H); y0w, y1w = int(k[3] - 0.15 * H), int(k[5] + 0.15 * H)
        win = dark[max(0, y0w):y1w, x0w:min(dark.shape[1], x1w)]
        bestl = None
        for fp in FONTS:
            t = glyph_tpl(ch2, round(H, 1), fp)
            if t.shape[0] > win.shape[0] or t.shape[1] > win.shape[1]:
                continue
            r = cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED)
            y, x = np.unravel_index(int(r.argmax()), r.shape)
            if bestl is None or r[y, x] > bestl[0]:
                bestl = (float(r[y, x]), ch2, x0w + int(x), max(0, y0w) + int(y), x0w + int(x) + t.shape[1], max(0, y0w) + int(y) + t.shape[0])
        if bestl and bestl[0] > 0.6 and bestl[2] - k[4] < 0.35 * H:
            ks.append(bestl)
    letters = []
    for sc_, ch, x0, y0, x1, y1 in ks:
        hh = y1 - y0
        if ch in '23456':
            if sc_ < 0.7:
                continue
            sub = True
        else:
            sub = False
            if sc_ < (0.72 if ch in 'CHO' else 0.8) or (ch in 'lr' and sc_ < 0.6):
                continue
        g = dark[y0:y1, x0:x1] > 0.3
        px = rgb[y0:y1, x0:x1][g]
        col = px.mean(axis=0) if len(px) else np.array([0, 0, 0])
        letters.append({'ch': ch, 'conf': sc_, 'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 'sub': sub, 'rgb': col})
    # lower-case letters only after their capital (Cl, Br, Na); digits only as subscripts after a letter
    letters.sort(key=lambda c: c['x0'])
    keep = []
    for c in letters:
        cy = (c['y0'] + c['y1']) / 2
        prev = [k for k in keep if 0 <= c['x0'] - k['x1'] < 0.45 * H and abs((k['y0'] + k['y1']) / 2 - cy) < 0.6 * H]
        if c['ch'] in 'lr':
            if not prev or LOWER.get(prev[-1]['ch']) != c['ch'] or abs((prev[-1]['y1']) - c['y1']) > 0.25 * H:
                continue
        if c['sub'] and not prev:
            continue
        keep.append(c)
    letters = keep
    # group letters into labels (same line, small gaps); subscripts / lower-case join the label before them
    letters.sort(key=lambda c: (round((c['y0'] + c['y1']) / 2 / (0.6 * H)), c['x0']))
    labels = []
    for c in sorted(letters, key=lambda c: c['x0']):
        cy = (c['y0'] + c['y1']) / 2
        joined = False
        for L in labels:
            ly = (L['y0'] + L['y1']) / 2
            if 0 <= c['x0'] - L['x1'] < 0.3 * H and (abs(cy - ly) < 0.3 * H or (c.get('sub') and L['y0'] < cy < L['y1'] + 0.3 * H)):
                L['parts'].append(c); L['x1'] = max(L['x1'], c['x1'])
                L['y0'] = min(L['y0'], c['y0']) if not c.get('sub') else L['y0']; L['y1'] = max(L['y1'], c['y1']) if not c.get('sub') else L['y1']
                joined = True
                break
        if not joined:
            labels.append({'parts': [c], 'x0': c['x0'], 'y0': c['y0'], 'x1': c['x1'], 'y1': c['y1']})
    atoms = []
    for L in labels:
        txt = ''
        for c in L['parts']:
            txt += ('_' + c['ch']) if c.get('sub') else c['ch']
        mains = [c for c in L['parts'] if not c.get('sub')]
        cols = np.array([c['rgb'] for c in L['parts']]).mean(axis=0)
        sat = float(cols.max() - cols.min())
        colour = '#%02x%02x%02x' % tuple(int(v * 255) for v in cols) if sat > 0.18 else '#000000'
        f = mains[0] if mains else L['parts'][0]
        atoms.append({'t': txt, 'x': (f['x0'] + f['x1']) / 2 / S, 'y': (f['y0'] + f['y1']) / 2 / S,
                      'box': [L['x0'] / S, L['y0'] / S, L['x1'] / S, L['y1'] / S], 'colour': colour,
                      'conf': round(min(c['conf'] for c in L['parts']), 2)})
    # bonds: line segments of everything that is not a letter
    m2 = ink.copy()
    for c in letters:
        pad = int(0.08 * H)
        m2[max(0, c['y0'] - pad):c['y1'] + pad, max(0, c['x0'] - pad):c['x1'] + pad] = False
    segs = segments(m2, max(4, 0.3 * H))
    bonds = []
    def near_atom(p):
        best = (1e9, None)
        for k, a in enumerate(atoms):
            x0, y0, x1, y1 = [v * S for v in a['box']]
            dx = max(x0 - p[0], 0, p[0] - x1); dy = max(y0 - p[1], 0, p[1] - y1)
            d = math.hypot(dx, dy)
            best = min(best, (d, k))
        return best[1] if best[0] < 0.75 * H else None
    for (p, q) in segs:
        a, b = near_atom(p), near_atom(q)
        if a is not None and a == b:
            continue                                   # a stroke inside / along one label
        bonds.append({'a': a, 'b': b, 'p': [p[0] / S, p[1] / S], 'q': [q[0] / S, q[1] / S]})
    # order: parallel segments joining the same two ends
    merged = []
    for bd in bonds:
        key = tuple(sorted([str(bd['a']), str(bd['b'])])) if bd['a'] is not None and bd['b'] is not None else None
        hit = [m for m in merged if key and m['key'] == key]
        if hit:
            hit[0]['order'] += 1
        else:
            merged.append({**bd, 'key': key, 'order': 1})
    for m in merged:
        m.pop('key')
    return {'w': w_pt, 'h': h_pt, 'H': H / S, 'atoms': atoms, 'bonds': merged}


if __name__ == '__main__':
    if sys.argv[1] == 'read':
        print(json.dumps(read(sys.argv[2], float(sys.argv[3]), float(sys.argv[4])), indent=1))
