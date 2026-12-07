"""EXPERIMENT (not part of the pipeline): can a page be rebuilt from layout data + figure SVGs only?

    python3 pipeline/experiments/layout_rebuild.py 2024-MJ/42 [--pages 2-6] [--out out/layout_test]

For every page of the question paper and the mark scheme it stores
    layout.json   text spans (text, x, baseline, width, size, family, bold/italic, colour), vector lines/boxes
                  (as SVG path data), raster images (as files) and figure boxes
    figure SVGs   only the captioned / MCQ figure crops the bank already has (copied)
then rebuilds each page as SVG from those files alone, renders it with Chromium, and compares it with the
original page (missing / extra ink within 1.5 pt). Writes compare_<doc>_p<n>.png (original | rebuilt | diff).
"""
import glob, gzip, json, os, re, shutil, subprocess, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import pymupdf as fitz
import numpy as np
from PIL import Image
import paths
import subjects
from run import cleaned

FAMILY = [('symbol', 'DejaVu Sans'), ('cambriamath', 'DejaVu Sans'), ('times', 'Liberation Serif'), ('serif', 'Liberation Serif'),
          ('bookman', 'Liberation Serif'), ('cambria', 'Liberation Serif'), ('georgia', 'Liberation Serif'), ('garamond', 'Liberation Serif'),
          ('courier', 'Liberation Mono'), ('mono', 'Liberation Mono')]


SYMBOL = dict(zip(
    'ABGDEFHIJKLMNOPQRSTUVWXYZabgdefhijklmnopqrstuvwxyz',
    'ΑΒΓΔΕΦΗΙϑΚΛΜΝΟΠΘΡΣΤΥςΩΞΨΖαβγδεφηιϕκλμνοπθρστυϖωξψζ'))
SYMBOL.update({'G': 'Γ', 'C': 'Χ', 'c': 'χ', 'g': 'γ'})
SYMBOL_HI = {0xE6: '⎛', 0xE7: '⎜', 0xE8: '⎝', 0xF6: '⎞', 0xF7: '⎟', 0xF8: '⎠', 0xE9: '⎡', 0xEA: '⎢', 0xEB: '⎣', 0xF9: '⎤', 0xFA: '⎥',
             0xFB: '⎦', 0xEC: '⎧', 0xED: '⎨', 0xEE: '⎩', 0xEF: '⎪', 0xFC: '⎫', 0xFD: '⎬', 0xFE: '⎭',   # big-bracket pieces (2023 MJ 43 q1)
             0xB0: '°', 0xB1: '±', 0xB4: '×', 0xB8: '÷', 0xB9: '≠', 0xBA: '≡', 0xBB: '≈', 0xA3: '≤', 0xB3: '≥',
             0xAE: '→', 0xAC: '←', 0xAD: '↑', 0xAF: '↓', 0xAB: '↔', 0xD6: '√', 0xB5: '∝', 0xA5: '∞', 0x2D: '−',
             0xD7: '·', 0xA2: '′', 0xB2: '″', 0xE5: '∑', 0xF2: '∫', 0xB6: '∂', 0x27: '∋', 0x60: '‾', 0xBC: '…',
             0xB7: '•', 0xD0: '∠', 0xC5: '⊕', 0xC6: '∅', 0xA4: '⁄', 0xBE: '⎯', 0xD5: '∏', 0xD8: '¬', 0xD9: '∧', 0xDA: '∨',
             0xDE: '⇒', 0xDB: '⇔', 0xE0: '◊', 0xE1: '〈', 0xF1: '〉', 0xC0: 'ℵ', 0xC4: '⊗', 0xC7: '∩', 0xC8: '∪', 0xCE: '∈',
             0xCF: '∉', 0xD1: '∇', 0x22: '∀', 0x24: '∃', 0x40: '≅', 0x5E: '⊥', 0x5C: '∴', 0x7E: '∼', 0xA6: 'ƒ', 0xBD: '|',
             0xDC: '⇐', 0xDD: '⇑', 0xDF: '⇓', 0xA7: '♣', 0xA8: '♦', 0xA9: '♥', 0xAA: '♠'}


def unpua(ch):
    """Symbol-font characters arrive as private-use codes (U+F0xx): map them to real Unicode."""
    o = ord(ch)
    if 0xF020 <= o <= 0xF0FF:
        o -= 0xF000
        if o in SYMBOL_HI:
            return SYMBOL_HI[o]
        c = chr(o)
        return SYMBOL.get(c, c)
    return ch


# Maths papers (0607): equation-editor fonts re-encode symbols (MathType 'MM*' fonts 2014-2024, 'AllAndNone' 2025+).
# Read by eye from every glyph of the M0 pilot (2014 MJ, 2019 ON, 2021 FM, 2025 MJ): font base name -> {code: symbol}.
# Bracket pieces (MMVariable, AllAndNone '`') stay drawn shapes (DINGBAT / odd). ERROR_PATTERNS 64.
MATHS_GLYPHS = {
    'AllAndNone': {'!': '≠', '#': '×', "'": '÷'},
    'MMBinary': {'!': '±', '#': '×', "'": '÷', '+': '∩', ',': '∪', 'j': '∪', 'k': '∩'},   # j k: M1 2024 MJ 23
    'MMEtc': {'f': '…', 'l': '′', 'c': '°', 'g': '⋯', 'k': '…', 'h': '⋮', 'Q': '∅'},   # Q: M4 2015 MJ 23 'R ≠ ∅'          # c g: M1 2024 MJ 43 / 51; k: M2 2022 MJ 61; h: M3 2020 MJ 52
    'MMGreekItalic': {'i': 'θ', 'a': 'α'},                               # M3 2018 ON 23 'sin θ', 2020 ON 23 'α is acute'
    'MMaEtc-Regular': {'g': '⋯'},                                                   # M2 2023 ON 61 'F2 + F3 + ⋯ + Fn'
    'MathematicalPi-Six': {'N': 'ℕ', 'Z': 'ℤ', 'Q': 'ℚ', 'R': 'ℝ'},
    'MMaFermat-Regular': {'Q': 'ℚ', 'N': 'ℕ', 'Z': 'ℤ', 'R': 'ℝ'},               # M4 2017 MJ 32 'ℚ = { ... }' (pattern 325)               # M2 2021 ON 31 'natural number (ℕ)'
    'MMExtra': {'1': '<', '2': '>'},
    'MMGreek': {'r': 'π'}, 'MMaGreek-Regular': {'r': 'π'},
    'MMNegate': {'!': '≠', 'g': '∉'},
    'MMRelation': {'G': '≤', 'H': '≥', '1': '⊂', ';': '⩽'},       # 1 ;: M2 2023 MJ 11 'B ⊂ A', 2021 ON 43 '2 ⩽ x ⩽ 12'
    'MMTimesRoman': {'-': '−'},     # MathType's minus: a hyphen read as '-' left a gap after it ('5- 1/2x', 2024, round 32 check)
    'EuclidMathTwo': {'-': '≤', '\x84': '≤', '\x85': '≥'},
    'Calibri': {'\x84': '', '\x85': ''},          # Calibri F084: an INVISIBLE fallback copy (glyph 0) of a symbol that is
    #                                               drawn by another font: dropped (it doubled '≤≤', round 32, 2026 MJ 21 q10)   # x84/x85 (PUA F084/F085): M1 2024 MJ ms_22, ms_31                     # 2019 ON 41 MS '71... ≤ f(x)' (round 28 symbol sweep)
}


_NB = {}


def nameless_style(doc, font):
    """2014 maths: subset fonts named 'TT1F0C1o00' carry no weight or slant. Regular, bold, italic or bold italic Times,
    read from the printed widths of the font's letters against the four Times fonts (round 27: bold labels / 'M1' drawn
    regular; round 28: italic x, y drawn upright). Returns '', 'b', 'i' or 'bi'."""
    key = (doc.name, font)
    if key in _NB:
        return _NB[key]
    if (doc.name, None) not in _NB:
        import fitz
        F = {'': fitz.Font('tiro'), 'b': fitz.Font('tibo'), 'i': fitz.Font('tiit'), 'bi': fitz.Font('tibi')}
        acc = {}
        for page in doc:
            for b in page.get_text('rawdict')['blocks']:
                for l in b.get('lines', []):
                    if abs(l['dir'][1]) > 0.01:
                        continue
                    for sp in l['spans']:
                        fn = sp['font']
                        for c in sp['chars']:
                            ch = c['c']
                            if ch.isascii() and ch.isalpha() and sp['size'] > 4:
                                w = (c['bbox'][2] - c['bbox'][0]) / sp['size']
                                a = acc.setdefault(fn, {k: 0.0 for k in F} | {'n': 0})
                                for k, f in F.items():
                                    a[k] += abs(w - f.glyph_advance(ord(ch)))
                                a['n'] += 1
        for fn, a in acc.items():
            n = a.pop('n')
            best = min(a, key=a.get)
            _NB[(doc.name, fn)] = best if n >= 3 and a[best] < 0.6 * a[''] else ''
        _NB[(doc.name, None)] = True
    return _NB.get(key, '')


def nameless_bold(doc, font):
    return 'b' in nameless_style(doc, font)


def maths_doc(doc):
    """True for a maths paper (syllabus with maths_text): its cleaned PDF path holds /<syllabus>/<year>-<session>/."""
    return subjects.is_maths(subjects.path_syl(doc.name) or '')


# 2025 'AllAndNone' subsets reuse letter/digit codes for symbols: told apart by the glyph's width (em) - read by eye (M0).
MATHS_WIDE = {'AllAndNone': {'1': (0.75, '<'), '2': (0.75, '>'), 'j': (0.75, '∪'), 'r': (0.52, 'π')}}


def maths_glyph(font, text, chars=None, size=None):
    """Real symbols for a run printed in an equation-editor font (maths papers only)."""
    base = font.split('+')[-1]
    tab = MATHS_GLYPHS.get(base)
    wide = MATHS_WIDE.get(base)
    out = []
    for i, c in enumerate(text):
        if wide and c in wide and chars and size and i < len(chars):
            em = (chars[i]['bbox'][2] - chars[i]['bbox'][0]) / size
            if em >= wide[c][0]:
                out.append(wide[c][1]); continue
        out.append(tab.get(c, c) if tab else c)
    return ''.join(out)


DINGBAT = ('sorts', 'dingbat', 'wingding', 'webding', 'mmvariable')   # MMVariable: big brackets of an equation editor, drawn in pieces


ODD_MATHS = {('MMNegate', 'Y')}    # MathType's negation SLASH laid over a separate '=' ('x =Y 0' = x ≠ 0, M3 2018 MJ 42): drawn


CHEM = [False]     # set by store.build: chemistry papers (C2b 357)


def odd(ch, font):
    """A character we cannot write as text: control codes, unmapped private-use codes, dingbat fonts.
    Chemistry: a control code (BEL before every line of 2021-2022 papers) is an invisible SPACE, never a glyph picture - its
    4 pt crop held the next letter's ink and, cached per font, laid that letter over every line start ('Ƭomplete', C2b 357)."""
    o = ord(ch[0])
    if CHEM[0] and o < 32 and not (any(k in font.lower() for k in DINGBAT) or re.match(r'TT[0-9A-F]+o00$', font.split('+')[-1])
                                   or 'symbol' in font.lower()):   # (SymbolMT codes are drawn: the ° of '/°C', arrows - 409;
                                                                   #  ArialMT codes are invisible: drawn they mark the next letter)
        return False                       # (a control code of a TEXT font - BEL, TAB - is a space; in a symbol font it is the
                                           #  printed tick / cross - MonotypeSorts 22 / 26, 2015 nameless 0x13 / 0x17: 357 had
                                           #  emptied every MCQ tick table rebuilt since 2026-11-28, ERROR_PATTERNS 397)
    return (font.split('+')[-1], ch) in ODD_MATHS or o < 32 or any(k in font.lower() for k in DINGBAT) or (0xE000 <= o <= 0xF8FF and unpua(ch) == ch)


def family(font):
    f = font.lower()
    for k, v in FAMILY:
        if k in f:
            return v
    return 'Liberation Sans'          # Arial, Helvetica, Verdana, Calibri, AllAndNone (Cambridge's hidden subset)


def hexcol(c):
    if c is None:
        return None
    if isinstance(c, int):
        return '#%06x' % c
    return '#%02x%02x%02x' % tuple(int(round(v * 255)) for v in c[:3])


def inside(r, boxes, tol=1.5):
    return any(r.x0 >= b.x0 - tol and r.y0 >= b.y0 - tol and r.x1 <= b.x1 + tol and r.y1 <= b.y1 + tol for b in boxes)


def path_d(items):
    d = []
    cur = None
    for it in items:
        k = it[0]
        if k == 'l':
            a, b = it[1], it[2]
            if cur is None or abs(cur.x - a.x) > .01 or abs(cur.y - a.y) > .01:
                d.append(f'M{a.x:.2f} {a.y:.2f}')
            d.append(f'L{b.x:.2f} {b.y:.2f}'); cur = b
        elif k == 'c':
            a, c1, c2, b = it[1:5]
            if cur is None or abs(cur.x - a.x) > .01 or abs(cur.y - a.y) > .01:
                d.append(f'M{a.x:.2f} {a.y:.2f}')
            d.append(f'C{c1.x:.2f} {c1.y:.2f} {c2.x:.2f} {c2.y:.2f} {b.x:.2f} {b.y:.2f}'); cur = b
        elif k == 're':
            r = it[1]
            d.append(f'M{r.x0:.2f} {r.y0:.2f}H{r.x1:.2f}V{r.y1:.2f}H{r.x0:.2f}Z'); cur = None
        elif k == 'qu':
            q = it[1]
            d.append(f'M{q.ul.x:.2f} {q.ul.y:.2f}L{q.ur.x:.2f} {q.ur.y:.2f}L{q.lr.x:.2f} {q.lr.y:.2f}L{q.ll.x:.2f} {q.ll.y:.2f}Z'); cur = None
    return ''.join(d)


def span_len(chars, d):
    """Length of the text along its writing direction (horizontal or rotated lines)."""
    ox, oy = chars[0]['origin']
    ends = []
    for c in (chars[0], chars[-1]):
        x0, y0, x1, y1 = c['bbox']
        ends += [(x - ox) * d[0] + (y - oy) * d[1] for x in (x0, x1) for y in (y0, y1)]
    return max(ends)


def extract_page(page, fig_boxes, img_dir, tag):
    W, H = page.mediabox.width, page.mediabox.height          # content coordinates (unrotated)
    out = {'w': round(page.rect.width, 2), 'h': round(page.rect.height, 2), 'text': [], 'paths': [], 'images': [], 'figures': []}
    if page.rotation:
        m = page.rotation_matrix
        out['rot'] = [round(v, 3) for v in (m.a, m.b, m.c, m.d, m.e, m.f)]
    # text: one record per span, trimmed to its first/last printed character
    for b in page.get_text('rawdict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            if abs(l['dir'][1]) > 0.01:
                vert = True
            else:
                vert = False
            for s in l['spans']:
                runs, cur = [], []
                for c in s['chars']:
                    if c['c'].strip() and not (CHEM[0] and ord(c['c'][0]) < 32):
                        cur.append(c)
                    elif cur:
                        runs.append(cur); cur = []
                if cur:
                    runs.append(cur)
                font = s['font']
                bold = bool(s['flags'] & 16) or 'bold' in font.lower()
                italic = bool(s['flags'] & 2) or 'italic' in font.lower() or 'oblique' in font.lower()
                col = hexcol(s['color'])
                if any(odd(c['c'], font) for c in s['chars']):     # dingbats / unmapped symbols: keep the drawn glyph
                    for c in s['chars']:
                        if not c['c'].strip() and ord(c['c'][0]) >= 32:
                            continue
                        r = fitz.Rect(c['bbox'])
                        if inside(r, fig_boxes) or r.is_empty:
                            continue
                        key = f"g_{re.sub('[^A-Za-z0-9]', '', font)[:20]}_{ord(c['c']):x}_{round(s['size'] * 10)}.svg"
                        gp = os.path.join(img_dir, key)
                        if not os.path.exists(gp):
                            from render import region_svg
                            open(gp, 'w').write(region_svg(page.parent, page.number, [r.x0 - .5, r.y0 - .5, r.x1 + .5, r.y1 + .5]))
                        out['images'].append({'file': key, 'bbox': [round(r.x0 - .5, 2), round(r.y0 - .5, 2), round(r.x1 + .5, 2), round(r.y1 + .5, 2)]})
                    continue
                for chars in runs:                 # one record per word: spacing between words stays exact
                    r = fitz.Rect(chars[0]['bbox'][0], s['bbox'][1], chars[-1]['bbox'][2], s['bbox'][3])
                    if vert:
                        r = fitz.Rect(s['bbox'])
                    if inside(r, fig_boxes) or r.y1 < 0 or r.y0 > H or r.x1 < 0 or r.x0 > W:
                        continue
                    rec = {'t': ''.join(unpua(c['c']) for c in chars), 'x': round(chars[0]['origin'][0], 2),
                           'y': round(chars[0]['origin'][1], 2), 'w': round(span_len(chars, l['dir']), 2),
                           's': round(s['size'], 2), 'f': family(font)}
                    if bold: rec['b'] = 1
                    if italic: rec['i'] = 1
                    if col != '#000000': rec['c'] = col
                    if vert: rec['dir'] = [round(v, 3) for v in l['dir']]
                    out['text'].append(rec)
    # vector drawings outside the figures
    for dr in page.get_drawings():
        r = dr['rect']
        if inside(r, fig_boxes):
            continue
        fill, stroke = hexcol(dr.get('fill')), hexcol(dr.get('color'))
        if dr.get('fill_opacity') == 0: fill = None
        if dr.get('stroke_opacity') == 0: stroke = None
        if fill is None and stroke is None:
            continue
        rec = {'d': path_d(dr['items'])}
        if not rec['d']:
            continue
        if fill: rec['fill'] = fill
        if dr.get('even_odd'): rec['eo'] = 1
        if stroke and dr['type'] in ('s', 'fs'):
            rec['stroke'] = stroke; rec['sw'] = round(dr.get('width') or 1, 2)
            if dr.get('dashes') and dr['dashes'] not in ('[] 0', '[ ] 0'):
                m = re.match(r'\[([^\]]*)\]', dr['dashes'])
                if m and m.group(1).strip():
                    rec['dash'] = m.group(1).strip()
            if dr.get('lineCap'): rec['cap'] = max(dr['lineCap']) if isinstance(dr['lineCap'], (list, tuple)) else dr['lineCap']
        if dr['type'] == 'f':
            rec.pop('stroke', None)
        out['paths'].append(rec)
    # raster images (logos etc.)
    for k, info in enumerate(page.get_image_info(xrefs=True)):
        r = fitz.Rect(info['bbox'])
        if inside(r, fig_boxes) or any((r & b).get_area() > 0.3 * min(r.get_area(), b.get_area()) for b in fig_boxes) or not info.get('xref'):
            continue                      # an image behind a figure is part of that figure's SVG
        pix = fitz.Pixmap(page.parent, info['xref'])
        if pix.n - pix.alpha > 3:
            pix = fitz.Pixmap(fitz.csRGB, pix)
        name = f'{tag}_img{k}.png'
        pix.save(os.path.join(img_dir, name))
        out['images'].append({'file': name, 'bbox': [round(v, 2) for v in r]})
    return out


def page_svg(lay, fig_dir_rel):
    W, H = lay['w'], lay['h']
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>']
    if lay.get('rot'):
        o.append('<g transform="matrix(%s)">' % ' '.join(map(str, lay['rot'])))
    for p in lay['paths']:
        a = [f'd="{p["d"]}"', f'fill="{p.get("fill", "none")}"']
        if p.get('eo'): a.append('fill-rule="evenodd"')
        if p.get('stroke'):
            a += [f'stroke="{p["stroke"]}"', f'stroke-width="{p["sw"]}"']
            if p.get('dash'): a.append(f'stroke-dasharray="{p["dash"]}"')
            cap = {1: 'round', 2: 'square'}.get(p.get('cap'))
            if cap: a.append(f'stroke-linecap="{cap}"')
        o.append(f'<path {" ".join(a)}/>')
    for im in lay['images']:
        x0, y0, x1, y1 = im['bbox']
        o.append(f'<image href="{im["file"]}" x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" preserveAspectRatio="none"/>')
    for f in lay['figures']:
        x0, y0, x1, y1 = f['bbox']
        o.append(f'<image href="{fig_dir_rel}/{f["file"]}" x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/>')
    for t in lay['text']:
        esc = t['t'].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        a = [f'x="{t["x"]}"', f'y="{t["y"]}"', f'font-family="{t["f"]}"', f'font-size="{t["s"]}"']
        if t.get('b'): a.append('font-weight="bold"')
        if t.get('i'): a.append('font-style="italic"')
        if t.get('c'): a.append(f'fill="{t["c"]}"')
        if len(t['t']) > 1 and t['w'] > 0:
            a.append(f'textLength="{t["w"]}" lengthAdjust="spacingAndGlyphs"')
        if t.get('dir'):
            import math
            ang = math.degrees(math.atan2(t['dir'][1], t['dir'][0]))
            a.append(f'transform="rotate({ang:.1f} {t["x"]} {t["y"]})"')
        o.append(f'<text {" ".join(a)} xml:space="preserve">{esc}</text>')
    if lay.get('rot'):
        o.append('</g>')
    o.append('</svg>')
    return '\n'.join(o)


def ink(a):
    return a < 160


def compare(orig_png, rebuilt_png, out_png):
    a = np.asarray(Image.open(orig_png).convert('L'), dtype=np.int16)
    b = np.asarray(Image.open(rebuilt_png).convert('L').resize((a.shape[1], a.shape[0])), dtype=np.int16)
    A, B = ink(a), ink(b)
    def dil(m, r=3):
        out = m.copy()
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                out |= np.roll(np.roll(m, dy, 0), dx, 1)
        return out
    missing = A & ~dil(B)
    extra = B & ~dil(A)
    vis = np.full(a.shape + (3,), 255, np.uint8)
    vis[A] = (170, 170, 170)
    vis[missing] = (220, 0, 0)
    vis[extra] = (0, 90, 220)
    trio = np.concatenate([np.stack([a] * 3, -1).astype(np.uint8), np.stack([b] * 3, -1).astype(np.uint8), vis], 1)
    Image.fromarray(trio).save(out_png, optimize=True)
    return int(A.sum()), int(missing.sum()), int(extra.sum())


SHOT = r"""
const { chromium } = require('playwright');
(async () => {
  const jobs = JSON.parse(require('fs').readFileSync(process.argv[2]));
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 2 });
  for (const [svg, png, w, h] of jobs) {
    await p.setViewportSize({ width: Math.ceil(w), height: Math.ceil(h) });
    await p.goto('file://' + svg); await p.waitForTimeout(150);
    await p.screenshot({ path: png, clip: { x: 0, y: 0, width: w, height: h } });
  }
  await b.close();
})();
"""


def flat(src):
    """Bake page rotation in (mark schemes are rotated landscape pages), so all coordinates agree."""
    if not any(p.rotation for p in src):
        return src
    out = fitz.open()
    for i, p in enumerate(src):
        np_ = out.new_page(width=p.rect.width, height=p.rect.height)
        np_.show_pdf_page(np_.rect, src, i, rotate=-p.rotation)
    return out


def main():
    a = sys.argv[1:]
    sel = a[0]                                 # e.g. 2024-MJ/42
    out = 'out/layout_test'
    if '--out' in a:
        out = a[a.index('--out') + 1]
    syl = '0625'
    if sel.count('/') == 2:
        syl, sel = sel.split('/', 1)
    sess, pv = sel.split('/')
    out = os.path.join(paths.ROOT, out, sel.replace('/', '_'))
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, 'figures')); os.makedirs(os.path.join(out, 'render'))
    qp = os.path.join(paths.ROOT, 'raw', syl, sess, f'qp_{pv}.pdf')
    ms = os.path.join(paths.ROOT, 'raw', syl, sess, f'ms_{pv}.pdf')
    pdir = glob.glob(os.path.join(paths.ROOT, 'bank', '*', f'{syl}-*', sess, f'p{pv}'))[0]
    figs = {}
    for qf in glob.glob(os.path.join(pdir, 'q*', '*.json')):
        q = json.load(open(qf))
        for f in q.get('figures', []):
            src = os.path.join(paths.ROOT, f['svg']['file'])
            shutil.copy(src, os.path.join(out, 'figures'))
            figs.setdefault(f['page'], []).append({'file': os.path.basename(src), 'bbox': f['bbox']})
    layout, jobs, sizes = {}, [], {'layout_json': 0, 'images': 0}
    for kind, path in (('qp', cleaned(qp)), ('ms', ms)):
        doc = fitz.open(path)
        for i in range(1, len(doc)):                      # page 1 = cover
            fb = figs.get(i + 1, []) if kind == 'qp' else []
            lay = extract_page(doc[i], [fitz.Rect(f['bbox']) for f in fb], out, f'{kind}{i + 1}')
            lay['figures'] = fb
            layout[f'{kind}_p{i + 1}'] = lay
            svg = os.path.join(out, f'{kind}_p{i + 1}.svg')
            open(svg, 'w').write(page_svg(lay, 'figures'))
            orig = os.path.join(out, 'render', f'{kind}_p{i + 1}_orig.png')
            doc[i].get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csGRAY).save(orig)
            jobs.append([svg, os.path.join(out, 'render', f'{kind}_p{i + 1}_rebuilt.png'), lay['w'], lay['h']])
    js = json.dumps(layout, ensure_ascii=False, separators=(',', ':'))
    open(os.path.join(out, 'layout.json'), 'w').write(js)
    sizes['layout_json'] = len(js.encode()); sizes['layout_json_gz'] = len(gzip.compress(js.encode()))
    sizes['images'] = sum(os.path.getsize(f) for f in glob.glob(os.path.join(out, '*.png')) + glob.glob(os.path.join(out, 'g_*.svg')))
    sizes['figures'] = sum(os.path.getsize(f) for f in glob.glob(os.path.join(out, 'figures', '*.svg')))
    sizes['figures_gz'] = sum(len(gzip.compress(open(f, 'rb').read())) for f in glob.glob(os.path.join(out, 'figures', '*.svg')))
    cur = [f for f in glob.glob(os.path.join(pdir, 'q*', '*', '*.svg'))]
    sizes['current_svgs'] = sum(os.path.getsize(f) for f in cur); sizes['current_svg_files'] = len(cur)
    sizes['current_svgs_gz'] = sum(len(gzip.compress(open(f, 'rb').read())) for f in cur)
    jf = os.path.join(out, 'jobs.json'); json.dump(jobs, open(jf, 'w'))
    sf = os.path.join(out, 'shot.js'); open(sf, 'w').write(SHOT)
    subprocess.run(['node', sf, jf], check=True, cwd=paths.ROOT)
    report = []
    for svg, png, w, h in jobs:
        key = os.path.basename(svg)[:-4]
        orig = os.path.join(out, 'render', f'{key}_orig.png')
        inkpx, miss, extra = compare(orig, png, os.path.join(out, f'compare_{key}.png'))
        report.append({'page': key, 'ink_px': inkpx, 'missing_px': miss, 'extra_px': extra,
                       'missing_pct': round(100 * miss / max(inkpx, 1), 2), 'extra_pct': round(100 * extra / max(inkpx, 1), 2)})
    json.dump({'sizes': sizes, 'pages': report}, open(os.path.join(out, 'report.json'), 'w'), indent=1)
    print(json.dumps(sizes))
    for r in report:
        print(f"{r['page']:8s} ink {r['ink_px']:7d}  missing {r['missing_pct']:5.2f}%  extra {r['extra_pct']:5.2f}%")


if __name__ == '__main__':
    main()


_FONTS = {}


def _font(path):
    if path not in _FONTS:
        from fontTools.ttLib import TTFont
        f = TTFont(path)
        _FONTS[path] = (f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm)
    return _FONTS[path]


def _width(path, text, size):
    cmap, hmtx, upm = _font(path)
    if not all(ord(c) in cmap for c in text):
        return None
    return sum(hmtx[cmap[ord(c)]][0] for c in text) / upm * size


def symbol_family(text, size, w):
    """A symbol-font character (×, ±, °, •, γ ...) drawn in DejaVu Sans is a third wider than in the printed paper, so it
    runs into the next word ('±1°' 2016 ON 62 q5). Liberation Sans (= Arial metrics) has most of them at the printed width."""
    try:
        lib = _width('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', text, size)
        dej = _width('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', text, size)
    except Exception:
        return 'symbol', size
    fam, nat = ('sans', lib) if lib is not None and (dej is None or abs(lib - w) < abs(dej - w)) else ('symbol', dej)
    if nat and nat > w + 0.5 and w > 0:               # still wider than printed ('Δθ OR', 2024 ON 43 q3): a little smaller
        size = round(size * max(0.8, w / nat), 2)
    return fam, size


_REMAP = {}
_CANDS = '=°×±−÷→←≤≥′″≈∝'


def glyph_remap(page, font, ch, bbox, size):
    """Old mark schemes (2013-2015, Word export) draw symbols with small re-encoded fonts ('TT2A5CCo00': the code for 'R'
    draws '=', 'U' draws '°', 2014 MJ 63). The text says 'R'; the page shows '='. Compare the drawn glyph with the letter and
    with common symbols; return the symbol it looks like (or the letter)."""
    k = (font, ch)
    if k in _REMAP:
        return _REMAP[k]
    if not _tiny_font(page, font):                  # only a symbol-only subset (a handful of glyphs) is re-encoded
        _REMAP[k] = ch
        return ch
    try:
        from PIL import Image, ImageDraw, ImageFont, ImageChops
        import pymupdf as fitz
        r = fitz.Rect(bbox)
        pix = page.get_pixmap(clip=r, dpi=600, colorspace=fitz.csGRAY)
        im = Image.frombytes('L', (pix.width, pix.height), pix.samples)
        box = ImageChops.invert(im).getbbox()
        if not box:
            _REMAP[k] = ch; return ch
        g = im.crop(box).resize((24, 24))
        F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 80)
        fonts_ch = [F] + [ImageFont.truetype(f_, 80) for f_ in (
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
            '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf')
            if __import__('os').path.exists(f_)]
        best, bd, d_self = ch, None, None
        cands_ = _CANDS
        if CHEM[0] and re.search(r'/(?:200[0-8])-', page.parent.name or ''):
            cands_ = _CANDS + '⇌'       # (C7 457) 2005 ON ms_03: the 'º' glyph draws an equilibrium arrow, read as '←'
        for c, F_ in [(ch, f_) for f_ in fonts_ch] + [(c_, F) for c_ in cands_]:
            ref = Image.new('L', (120, 120), 255); ImageDraw.Draw(ref).text((10, 0), c, font=F_, fill=0)
            b2 = ImageChops.invert(ref).getbbox()
            if not b2:
                continue
            ref = ref.crop(b2).resize((24, 24))
            # aspect ratio matters ('=' is wide and flat, 'R' tall)
            ar = abs((box[2] - box[0]) / max(box[3] - box[1], 1) - (b2[2] - b2[0]) / max(b2[3] - b2[1], 1))
            dsum = sum(abs(a - b) for a, b in zip(g.getdata(), ref.getdata())) / (24 * 24 * 255) + 0.3 * min(ar, 2)
            if c == ch:
                d_self = dsum if d_self is None else min(d_self, dsum)
            if bd is None or dsum < bd:
                best, bd = c, dsum
        if best != ch and d_self is not None and d_self - bd < 0.12:
            best = ch                                   # not clearly a different symbol (an italic 'I' stays 'I', 2016 FM 32)
        _REMAP[k] = best
        return best
    except Exception:
        return ch


_TINY = {}


def _tiny_font(page, font):
    if font in _TINY:
        return _TINY[font]
    n = None
    import io
    from fontTools.cffLib import CFFFontSet     # imported outside the try: a missing module must fail (ERROR_PATTERNS 209)
    from fontTools.ttLib import TTFont
    try:
        for f in page.get_fonts():
            if f[3].split('+')[-1] == font.split('+')[-1]:
                name, ext, typ, buf = page.parent.extract_font(f[0])
                if ext == 'cff':
                    from fontTools.cffLib import CFFFontSet
                    c = CFFFontSet(); c.decompile(io.BytesIO(buf), None)
                    n = len(c[c.fontNames[0]].charset)
                elif buf:
                    from fontTools.ttLib import TTFont
                    n = len(TTFont(io.BytesIO(buf)).getGlyphOrder())
                break
    except Exception:
        n = None
    _TINY[font] = n is not None and n <= 6
    return _TINY[font]


def maths_styles(doc, pages):
    """Maths: glyph_styles (stroke weight) misses Times bold - Times bold strokes are close to regular ones, the classifier
    was tuned on the sans font of physics 2025 (round 28: '(a)' labels of 2025 maths drawn regular). A letter's printed
    width tells regular from bold / italic for most letters (Times 'a': 0.444 em regular, 0.5 em bold or italic); the
    measured slant then tells bold from italic."""
    import collections
    import fitz
    import numpy as np
    from store_units import glyph_styles, anonymous
    feats = {}
    st = glyph_styles(doc, pages, feats_out=feats)
    count = feats.pop('__count', collections.Counter())
    F = {v: fitz.Font(n) for v, n in (('r', 'tiro'), ('b', 'tibo'), ('i', 'tiit'), ('bi', 'tibi'))}
    wid = collections.defaultdict(list)
    count2 = collections.Counter()
    for p in pages:
        if not any(anonymous(f[3].split('+')[-1]) for f in doc[p].get_fonts()):
            continue
        for sp in doc[p].get_texttrace():
            if not anonymous(sp['font']) or sp['size'] < 5:
                continue
            for c in sp['chars']:
                ch = chr(c[0])
                if ch.isascii() and ch.strip():
                    count2[(sp['font'], c[1], ch)] += 1
                if ch.isascii() and ch.strip() and len(wid[(sp['font'], c[1])]) < 8:
                    wid[(sp['font'], c[1])].append(((c[3][2] - c[3][0]) / sp['size'], ch))
    upright = {}
    for key, v in feats.items():
        ch, w, sl = v
        n = count[(key[0], key[1], ch)]
        if (key[0], ch) not in upright or n > upright[(key[0], ch)][0]:
            upright[(key[0], ch)] = (n, sl)
    usual = {}                                       # the most used glyph of each character = the real character
    for (fnt, gid, ch), n in count2.items():
        if (fnt, ch) not in usual or n > usual[(fnt, ch)][1]:
            usual[(fnt, ch)] = (gid, n)
    for key, lst in wid.items():
        ch = lst[0][1]
        r = float(np.median([x[0] for x in lst]))
        if not ch.isdigit() and ch not in '.,' and usual.get((key[0], ch), (key[1],))[0] != key[1] and min(abs(r - f.glyph_advance(ord(ch))) for f in F.values()) > 0.02:
            st[key] = 'sym'                          # a symbol in a letter's code ('+' printed as the cap sign, 'l' as a
            continue                                 # prime: 2025 MJ 43 q16 'P + Ql' for P∩Q′, round 28): kept drawn
        if not ch.isalpha():
            continue
        cand = sorted((abs(r - f.glyph_advance(ord(ch))), v) for v, f in F.items() if abs(r - f.glyph_advance(ord(ch))) < 0.012)
        cand = [v for _, v in cand]
        if not cand or st.get(key, 'r') in cand:
            continue
        f_ = feats.get(key)
        slanted = bool(f_ and (key[0], ch) in upright and f_[2] - upright[(key[0], ch)][1] > 0.12)
        pick = [v for v in cand if ('i' in v) == slanted] or cand
        st[key] = pick[0]
    return st


def maths_symbol_family(text, size, w):
    """Maths: symbols in the paper's own serif font when Liberation Serif (= Times metrics) draws them (one font for
    question and mark scheme, round 28: x and <= were drawn in sans); otherwise as symbol_family."""
    try:
        ser = _width('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf', text, size)
    except Exception:
        ser = None
    if ser is not None:
        if ser > w + 0.5 and w > 0:
            size = round(size * max(0.8, w / ser), 2)
        return 'serif', size
    return symbol_family(text, size, w)



_SYMF = {}


def symbol_subset(doc, font):
    """Maths 2014: a nameless subset font that re-uses letter codes for symbols ('<' printed as <=, '.' as >, 'Y' as <=).
    Its characters are far off every Times width somewhere (a '.' as wide as a '>'): then the whole font is symbols and
    its characters are kept as drawn (round 28; glyph names lie - the '<=' glyph is named 'less')."""
    key = (doc.name, font)
    if key in _SYMF:
        return _SYMF[key]
    import fitz
    F = [fitz.Font(n) for n in ('tiro', 'tibo', 'tiit', 'tibi')]
    bad = False
    for page in doc:
        if bad:
            break
        if not any(f_[3] == font or f_[3].split('+')[-1] == font.split('+')[-1] for f_ in page.get_fonts()):
            continue
        for b in page.get_text('rawdict')['blocks']:
            for l in b.get('lines', []):
                for sp in l['spans']:
                    if sp['font'] != font or sp['size'] < 4:
                        continue
                    for c in sp['chars']:
                        ch = c['c']
                        if not ch.strip() or not ch.isascii():
                            continue
                        w = (c['bbox'][2] - c['bbox'][0]) / sp['size']
                        if min(abs(w - f.glyph_advance(ord(ch))) for f in F) > 0.12:
                            bad = True
    _SYMF[key] = bad
    return bad


_SHAPE = {}


def shape_ok(page, font, ch, bbox, size, italic=False, bold=False):
    """Maths 2014: does a one-letter span of a nameless subset font look like that letter in Times? Symbol subsets
    re-use letter codes ('<' printed as <=, '.' as >, 'Y' as <=; round 28). Printed ink vs the Times letter, overlap of
    the two shapes scaled to the same box; False -> keep the drawn glyph (exact)."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    import fitz
    key = (page.parent.name, font, ch)
    if key in _SHAPE:
        return _SHAPE[key]
    Z = 400 / 72
    pix = page.get_pixmap(matrix=fitz.Matrix(Z, Z), clip=fitz.Rect(bbox), colorspace=fitz.csGRAY)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w) < 128
    ys, xs = np.nonzero(a)
    if len(xs) < 4:
        _SHAPE[key] = True
        return True
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    var = ('BoldItalic' if bold and italic else 'Bold' if bold else 'Italic' if italic else 'Regular')
    f = ImageFont.truetype(f'/usr/share/fonts/truetype/liberation/LiberationSerif-{var}.ttf', int(size * Z))
    im = Image.new('L', (int(size * Z * 3), int(size * Z * 3)), 255)
    ImageDraw.Draw(im).text((int(size * Z), int(size * Z)), ch, font=f, fill=0)
    r = np.asarray(im) < 128
    ys, xs = np.nonzero(r)
    if len(xs) < 4:
        _SHAPE[key] = True
        return True
    r = r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    # same size of box? (a '.' printed as '>' is far bigger than a period)
    if not (0.6 < a.shape[0] / r.shape[0] < 1.6 and 0.6 < a.shape[1] / r.shape[1] < 1.6):
        _SHAPE[key] = False
        return False
    r2 = np.asarray(Image.fromarray(r.astype(np.uint8) * 255).resize((a.shape[1], a.shape[0]))) > 127
    iou = (a & r2).sum() / max(1, (a | r2).sum())
    _SHAPE[key] = bool(iou > 0.5)
    return _SHAPE[key]
