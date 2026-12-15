"""9702 (Dhruv r67, 2022 ON 13 q06): a short printed formula (an MCQ option such as 1/sqrt(6), sqrt(gx sin(theta)/2),
T = 2 pi (k/m)) read from the page into LaTeX, so the option is text instead of a picture.

    region_tex(page, rect) -> (tex, plain) or None

Understood: words (italic / upright, Symbol-font Greek), sub/superscripts (smaller and raised / lowered), stacked
fractions (numerator over denominator, with or without a drawn bar), root signs (tick + diagonal + overline drawn as
lines), big brackets printed as Symbol pieces. Anything else (a drawing we do not recognise, a nested shape we cannot
place) returns None and the option stays a picture - never a wrong formula.
"""
import re

SYMBOL = {'q': r'\theta', 'p': r'\pi', 'w': r'\omega', 'l': r'\lambda', 'm': r'\mu', 'r': r'\rho', 's': r'\sigma',
          'D': r'\Delta', 'a': r'\alpha', 'b': r'\beta', 'g': r'\gamma', 'e': r'\varepsilon', 'f': r'\phi', 'W': r'\Omega',
          'F': r'\Phi', 't': r'\tau', 'h': r'\eta', 'n': r'\nu', '\xb4': r'\times', '\xb8': r'\div', '\xb1': r'\pm',
          '-': '-', '+': '+', '=': '=', '(': '(', ')': ')', '\xb3': r'\geq', '\xa3': r'\leq', '\xbb': r'\approx',
          '\xb5': r'\propto', '\xd6': r'\surd', '\xa2': "'", '\xb0': r'^{\circ}'}
PIECE = {'\xe6': 'L', '\xe7': 'L', '\xe8': 'L', '\xf6': 'R', '\xf7': 'R', '\xf8': 'R'}      # ⎛⎜⎝ ⎞⎟⎠ (Symbol)
UNI = {'⎛': 'L', '⎜': 'L', '⎝': 'L', '⎞': 'R', '⎟': 'R', '⎠': 'R',
       '\uf8eb': 'L', '\uf8ec': 'L', '\uf8ed': 'L', '\uf8f6': 'R', '\uf8f7': 'R', '\uf8f8': 'R'}   # (Adobe Symbol PUA pieces, A3 512)
TXT = {'×': r'\times', '÷': r'\div', '−': '-', '–': '-', 'π': r'\pi', 'θ': r'\theta', 'λ': r'\lambda', 'ω': r'\omega',
       'ρ': r'\rho', 'μ': r'\mu', 'Δ': r'\Delta', '∝': r'\propto', '±': r'\pm', '≈': r'\approx', '°': r'^{\circ}',
       '%': r'\%', '√': r'\surd'}
FUNCS = {'sin', 'cos', 'tan', 'ln', 'lg', 'log', 'exp'}
GREEK = {'α': r'\alpha', 'β': r'\beta', 'γ': r'\gamma', 'δ': r'\delta', 'ε': r'\varepsilon', 'φ': r'\phi', 'σ': r'\sigma',
         'τ': r'\tau', 'η': r'\eta', 'ν': r'\nu', 'Ω': r'\Omega', 'Φ': r'\Phi', '∆': r'\Delta', 'µ': r'\mu'}
#   (A4, 520: 2017 ON 12 q17 'mg sin α' - a Symbol span already holding the Unicode letter; only read in Symbol spans)


class Unsure(Exception):
    pass


def _tokens(page, rect):
    out = []
    d = page.get_text('rawdict', clip=rect)
    for b in d['blocks']:
        for l in b.get('lines', []):
            word = []
            for s in l['spans']:
                sym = 'symbol' in s['font'].lower()
                ital = bool(s['flags'] & 2) or 'italic' in s['font'].lower() or 'oblique' in s['font'].lower()
                bold = bool(s['flags'] & 16) or 'bold' in s['font'].lower()
                for c in s['chars']:
                    ch = c['c']
                    x0, y0, x1, y1 = c['bbox']
                    if not rect.contains(((x0 + x1) / 2, (y0 + y1) / 2)):
                        continue
                    if ch.isspace():
                        if word:
                            out.append(word); word = []
                        continue
                    o = ord(ch)
                    kind, t = 'c', ch
                    if sym or 0xF000 <= o <= 0xF0FF:
                        base = chr(o - 0xF000) if 0xF000 <= o <= 0xF0FF else ch
                        if base in PIECE:
                            kind, t = 'piece', PIECE[base]
                        elif base in SYMBOL:
                            kind, t = 'tex', SYMBOL[base]
                        elif base in TXT:           # a real Unicode sign in a Symbol span ('−' U+2212, 2020 MJ 11 q36; A3 512)
                            kind, t = 'tex', TXT[base]
                        elif base in UNI:
                            kind, t = 'piece', UNI[base]
                        elif base in GREEK:
                            kind, t = 'tex', GREEK[base]
                        else:
                            raise Unsure(f'symbol {o:x}')
                    elif ch in UNI:
                        kind, t = 'piece', UNI[ch]
                    elif ch in TXT:
                        kind, t = 'tex', TXT[ch]
                    tok = {'t': t, 'kind': kind, 'x0': x0, 'x1': x1, 'y0': y0, 'y1': y1, 'base': c['origin'][1],
                           'size': s['size'], 'ital': ital, 'bold': bold}
                    if kind != 'c':                 # a symbol / piece is a token of its own
                        if word:
                            out.append(word); word = []
                        out.append([tok])
                    else:
                        if word and (x0 - word[-1]['x1'] > 1.2 or abs(tok['base'] - word[-1]['base']) > 1 or
                                     tok['ital'] != word[-1]['ital'] or abs(tok['size'] - word[-1]['size']) > 0.5):
                            out.append(word); word = []
                        word.append(tok)
            if word:                         # (A3) a word printed as two spans ('gravitatio' + 'nal', 0.5 pt apart) stays one
                out.append(word); word = []
    toks = []
    for w in out:
        t = ''.join(c['t'] for c in w) if w[0]['kind'] == 'c' else w[0]['t']
        toks.append({'t': t, 'kind': w[0]['kind'], 'x0': min(c['x0'] for c in w), 'x1': max(c['x1'] for c in w),
                     'y0': min(c['y0'] for c in w), 'y1': max(c['y1'] for c in w), 'base': w[0]['base'],
                     'size': w[0]['size'], 'ital': w[0]['ital'], 'bold': w[0]['bold']})
    return toks


def _segments(page, rect):
    """straight line pieces (x0, y0, x1, y1, width) inside the rect (zero-height bars included)."""
    segs = []
    for dr in page.get_drawings():
        for it in dr['items']:
            if it[0] == 'l':
                a, b = it[1], it[2]
                if rect.contains(((a.x + b.x) / 2, (a.y + b.y) / 2)):
                    segs.append((a.x, a.y, b.x, b.y, dr.get('width') or 0.5))
            elif it[0] == 're':
                r = it[1]
                if rect.contains(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)):
                    if r.height < 1.6:
                        segs.append((r.x0, (r.y0 + r.y1) / 2, r.x1, (r.y0 + r.y1) / 2, r.height))
                    else:
                        raise Unsure('box')
            else:
                pts = [p for p in it[1:] if hasattr(p, 'x')]
                if pts and rect.contains((sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts))):
                    raise Unsure('curve')
    return segs


def _shapes(segs):
    """-> roots [{x0, xr, x1, y, ybot}], bars [(x0, x1, y)]"""
    horiz = [s for s in segs if abs(s[3] - s[1]) < 0.6 and abs(s[2] - s[0]) >= 3]
    diag = [s for s in segs if abs(s[3] - s[1]) >= 0.6]
    roots, used = [], set()
    for d in diag:                                   # the long stroke of a root sign: from bottom-left up to the overline
        (xa, ya, xb, yb) = d[:4]
        if xb < xa:
            xa, ya, xb, yb = xb, yb, xa, ya
        if ya - yb < 6:
            continue                                 # (the small tick or the short down-stroke)
        top = [h for h in horiz if abs(min(h[1], h[3]) - yb) < 0.8 and abs(min(h[0], h[2]) - xb) < 1.2]
        if not top:
            continue
        h = top[0]
        used.add(id(h))
        x0 = xa - 5
        for e in diag:                               # the tick and the down-stroke left of it
            if e is not d and max(e[0], e[2]) <= xa + 0.8 and min(e[0], e[2]) >= xa - 7:
                x0 = min(x0, min(e[0], e[2]))
        roots.append({'x0': x0, 'xr': xb, 'x1': max(h[0], h[2]), 'y': yb, 'ybot': ya})
    for d in diag:                                   # every slanted stroke must belong to a root
        (xa, ya, xb, yb) = d[:4]
        if not any(r['x0'] - 1 <= min(xa, xb) and max(xa, xb) <= r['xr'] + 1 for r in roots):
            raise Unsure('slanted stroke')
    bars = [(min(h[0], h[2]), max(h[0], h[2]), h[1]) for h in horiz if id(h) not in used]
    # (A3, 512: 2020 MJ 11 q36) a root sign printed as a thin stroke AND a filled outline: 2-3 copies of one root, the
    # outline's lower edge a second 'overline'. One root per sign; bars lying on a root's overline belong to it.
    one = []
    for r in sorted(roots, key=lambda r: r['ybot'], reverse=True):
        if not any(abs(r['x0'] - o['x0']) < 2 and abs(r['x1'] - o['x1']) < 1.5 and abs(r['y'] - o['y']) < 1.2 for o in one):
            one.append(r)
    if len(one) < len(roots):
        roots = one
        bars = [b for b in bars if not any(abs(b[2] - r['y']) < 1.2 and r['xr'] - 1.5 <= b[0] and b[1] <= r['x1'] + 1 for r in roots)]
    return roots, bars


def _word_tex(t):
    if t['kind'] == 'tex':
        return t['t'] + ' '
    w = t['t']
    if w in FUNCS and not t['ital']:
        return '\\' + w + ' '
    if not t['ital'] and re.search(r'[A-Za-z]{2,}', w):
        return r'\text{' + w.replace('%', r'\%') + '}'
    if not t['ital'] and re.fullmatch(r'[A-Za-z]', w):
        return r'\mathrm{' + w + '}'
    return w.replace('%', r'\%')


def _render(toks, roots, bars, S):
    """LaTeX of a set of items laid out left to right around one main baseline."""
    if not toks and not roots and not bars:
        return ''
    big = [t for t in toks if t['size'] >= 0.85 * S and t['kind'] != 'piece']
    if not big and not roots and not bars:
        raise Unsure('only small text')
    # outermost shapes: a root holds what is under its overline, a bar what is right above / below it
    items = []
    inner = set()
    shapes = [('root', r, r['x0'], r['x1']) for r in roots] + [('bar', b, b[0], b[1]) for b in bars]
    def inside(s, o):                                # is shape s inside shape o's content?
        if s is o:
            return False
        if o[0] == 'root':
            return o[1]['xr'] - 0.5 <= s[2] and s[3] <= o[1]['x1'] + 0.5 and _ys(s) > o[1]['y']
        return o[2] - 0.5 <= s[2] and s[3] <= o[3] + 0.5 and (s[3] - s[2]) < (o[3] - o[2])
    def _ys(s):
        return s[1]['y'] + 1 if s[0] == 'root' else s[1][2]
    outer = [s for s in shapes if not any(inside(s, o) for o in shapes)]
    for s in outer:
        inner.add(id(s[1]))
    taken = set()
    for s in sorted(outer, key=lambda s: s[2]):
        if s[0] == 'root':
            r = s[1]
            ct = [t for t in toks if id(t) not in taken and r['xr'] - 0.5 <= (t['x0'] + t['x1']) / 2 <= r['x1'] + 0.5
                  and t['y0'] >= r['y'] - 2 and t['y1'] <= r['ybot'] + 3]
            for t in ct:
                taken.add(id(t))
            sub_r = [o[1] for o in shapes if o[0] == 'root' and inside(o, s)]
            sub_b = [o[1] for o in shapes if o[0] == 'bar' and inside(o, s)]
            body = _render(ct, sub_r, sub_b, S)
            if not body:
                raise Unsure('empty root')
            items.append((r['x0'], r'\sqrt{' + body + '}'))
        else:
            b = s[1]
            num = [t for t in toks if id(t) not in taken and b[0] - 1 <= (t['x0'] + t['x1']) / 2 <= b[1] + 1 and t['y1'] <= b[2] + 2.5 and t['y1'] >= b[2] - 2.5 * S]
            den = [t for t in toks if id(t) not in taken and b[0] - 1 <= (t['x0'] + t['x1']) / 2 <= b[1] + 1 and t['y0'] >= b[2] - 2.5 and t['y0'] <= b[2] + 2.0 * S]
            if not num or not den:
                raise Unsure('bar without numerator / denominator')
            for t in num + den:
                taken.add(id(t))
            sr_n = [o[1] for o in shapes if o[0] == 'root' and inside(o, s) and _ys(o) < b[2]]
            sr_d = [o[1] for o in shapes if o[0] == 'root' and inside(o, s) and _ys(o) >= b[2]]
            sb_n = [o[1] for o in shapes if o[0] == 'bar' and inside(o, s) and o[1][2] < b[2]]
            sb_d = [o[1] for o in shapes if o[0] == 'bar' and inside(o, s) and o[1][2] >= b[2]]
            items.append((b[0], r'\frac{' + _render(num, sr_n, sb_n, S) + '}{' + _render(den, sr_d, sb_d, S) + '}'))
    rest = [t for t in toks if id(t) not in taken]
    # stacked numbers without a drawn bar (1 over 6 printed with the bar lost, or drawn with the root): a fraction
    mains = [t for t in rest if t['size'] >= 0.85 * S and t['kind'] != 'piece']
    if mains:
        bases = sorted(t['base'] for t in mains)
        main = max(set(round(b) for b in bases), key=lambda v: sum(1 for b in bases if abs(b - v) < 1.2))
    else:
        main = None
    if main is not None:
        hi = [t for t in rest if t['kind'] != 'piece' and t['size'] >= 0.85 * S and t['base'] < main - 3]
        lo = [t for t in rest if t['kind'] != 'piece' and t['size'] >= 0.85 * S and t['base'] > main + 3]
        for a in sorted(hi, key=lambda t: t['x0']):
            if id(a) in taken:
                continue
            col = [t for t in lo if id(t) not in taken and min(a['x1'], t['x1']) - max(a['x0'], t['x0']) > -2]
            if not col:
                raise Unsure('raised word with nothing under it')
            n_ = [t for t in hi if id(t) not in taken and min(t['x1'], max(c['x1'] for c in col)) - max(t['x0'], min(c['x0'] for c in col)) > -2]
            for t in n_ + col:
                taken.add(id(t))
            items.append((min(t['x0'] for t in n_ + col), r'\frac{' + _line(n_, S) + '}{' + _line(col, S) + '}'))
        if any(id(t) not in taken for t in lo):
            raise Unsure('lowered word with nothing over it')
    rest = [t for t in toks if id(t) not in taken]
    # big brackets of pieces: one ( or ) each column
    pieces = sorted((t for t in rest if t['kind'] == 'piece'), key=lambda t: t['x0'])
    cols = []
    for p in pieces:
        if cols and abs(p['x0'] - cols[-1][0]['x0']) < 1.5 and p['t'] == cols[-1][0]['t']:
            cols[-1].append(p)
        else:
            cols.append([p])
    for c in cols:
        items.append((c[0]['x0'], r'\left(' if c[0]['t'] == 'L' else r'\right)'))
        for p in c:
            taken.add(id(p))
    rest = [t for t in toks if id(t) not in taken]
    items.append((None, _line(rest, S, keep_x=True)))
    # merge: _line(keep_x) returns [(x, tex)] pieces
    flat = []
    for x, tx in items:
        if x is None:
            flat += tx
        else:
            flat.append((x, tx))
    flat.sort(key=lambda p: p[0])
    out = ''
    for x, tx in flat:                               # a phrase in \text{} is followed by a space before what comes next
        if out.endswith('}') and re.search(r'\\text\{[^{}]*\}$', out) and not re.match(r'\s*[?.,;:)]', tx):
            out += r'\ '
        out += tx
    if out.count(r'\left(') != out.count(r'\right)'):
        raise Unsure('unpaired big bracket')
    return out.strip()


def _line(toks, S, keep_x=False):
    """words of one line with their sub/superscripts -> LaTeX ([(x, tex)] with keep_x)."""
    toks = sorted(toks, key=lambda t: t['x0'])
    mains = [t for t in toks if t['size'] >= 0.85 * S]
    main_base = None
    if mains:
        bs = [t['base'] for t in mains]
        main_base = max(set(round(b) for b in bs), key=lambda v: sum(1 for b in bs if abs(b - v) < 1.2))
    out = []
    prev = None
    for t in toks:
        tx = _word_tex(t)
        if prev is not None and t['size'] >= 0.85 * S and prev['size'] >= 0.85 * S and t['x0'] - prev['x1'] > 0.18 * S \
                and t['kind'] != 'tex' and not out[-1][1].rstrip().endswith(('=', '+', '-', r'\times')) \
                and tx.strip() not in ('=', '+', '-', r'\times'):
            if out[-1][1].startswith(r'\text{') and tx.startswith(r'\text{'):
                out[-1] = (out[-1][0], out[-1][1][:-1] + ' ' + tx[6:])          # words of one phrase: one \text{...}
                prev = t
                continue
            tx = r'\ ' + tx                          # a printed space between two things ('0.75 N m')
        prev = t
        if t['size'] < 0.85 * S and main_base is not None and out:
            if t['base'] < main_base - 1:
                tx = '^{' + tx.strip() + '}'
            elif t['base'] > main_base + 0.5:
                tx = '_{' + tx.strip() + '}'
        elif t['size'] < 0.85 * S and not out:
            raise Unsure('small text first')
        out.append((t['x0'], tx))
    if keep_x:
        return out
    return ''.join(tx for x, tx in out).strip()


def region_tex(page, rect):
    """(tex, plain) of the formula in rect, or None."""
    try:
        toks = [t for t in _tokens(page, rect) if not (t['bold'] and re.fullmatch(r'[A-D]', t['t']))]
        if not toks:
            return None
        S = max(t['size'] for t in toks if t['kind'] != 'piece')
        roots, bars = _shapes(_segments(page, rect))
        tex = _render(toks, roots, bars, S)
    except (Unsure, ValueError):
        return None
    tex = re.sub(r'\s+', ' ', tex).strip()
    tex = re.sub(r' (?=[}^_])', '', tex)
    if not tex:
        return None
    return tex, plain_of(tex)


def plain_of(tex):
    """a readable plain-text form (search, fallback): sqrt -> √(..), frac -> (a)/(b), Greek letters as letters."""
    p = tex
    for _ in range(4):
        p = re.sub(r'\\(?:text|mathrm)\{([^{}]*)\}', r'\1', p)
        p = re.sub(r'([_^])\{([^{}]*)\}', r'\1\2', p)
        p = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', lambda m: (m.group(1) if re.fullmatch(r'\w+', m.group(1)) else '(' + m.group(1) + ')')
                   + '/' + (m.group(2) if re.fullmatch(r'\w+', m.group(2)) else '(' + m.group(2) + ')'), p)
        p = re.sub(r'\\sqrt\{([^{}]*)\}', lambda m: '√' + (m.group(1) if re.fullmatch(r'\d+|\w', m.group(1)) else '(' + m.group(1) + ')'), p)
        p = re.sub(r'\\(?:text|mathrm)\{([^{}]*)\}', r'\1', p)
    rep = {r'\theta': 'θ', r'\pi': 'π', r'\omega': 'ω', r'\lambda': 'λ', r'\mu': 'μ', r'\rho': 'ρ', r'\sigma': 'σ',
           r'\Delta': 'Δ', r'\times': '×', r'\div': '÷', r'\left(': '(', r'\right)': ')', r'\sin': ' sin', r'\cos': ' cos',
           r'\tan': ' tan', r'\ln': ' ln', r'\lg': ' lg', r'\log': ' log', r'\ ': ' ', r'\,': ' ', r'\propto': '∝',
           r'\alpha': 'α', r'\beta': 'β', r'\gamma': 'γ', r'\varepsilon': 'ε', r'\phi': 'φ', r'\Omega': 'Ω'}
    for k, v in rep.items():
        p = p.replace(k, v)
    p = re.sub(r'\^\{([^{}]*)\}', r'^\1', p)
    p = re.sub(r'_\{([^{}]*)\}', r'_\1', p)
    return re.sub(r'\s+', ' ', p).strip()


def bank_options(doc, q):
    """9702 MCQ (Dhruv r67): options printed as fractions / roots in one row: the bank record gets them as text with
    LaTeX (q['options'] and an 'options' block of the editable content, \\( ... \\) for KaTeX) instead of a picture.
    The question's figure is dropped from the content when it held only the question line and the options."""
    import pymupdf as fitz
    import store_options as OPT
    for f in list(q.get('figures') or []):
        pg = doc[f['page'] - 1]
        B = fitz.Rect(f['bbox'])
        band = OPT.alevel_option_band(pg, B)
        if band is None:          # (A3, 512: 2020 MJ 11 q09) a crop that is ONLY the row of four formula options
            lab = OPT.labels(pg, B)
            if sorted(lab) == list(OPT.LETTERS) and all(len(v) == 1 for v in lab.values()) and B.height < 70 and \
                    max(v[0].y0 for v in lab.values()) - min(v[0].y0 for v in lab.values()) < 3:
                band = fitz.Rect(min(v[0].x0 for v in lab.values()) - 2, B.y0, B.x1, B.y1)
        got =OPT.diagram_options(pg, band, with_labels=True, strict=True) if band is not None else None
        if not got or not OPT._pieces(pg, band):
            continue
        tx = {k: region_tex(pg, fitz.Rect(r)) for k, r in got[0].items()}
        if len(tx) != 4 or not all(tx.values()):
            continue
        q['options'] = [{'label': k, 'text': tx[k][1], 'tex': tx[k][0]} for k in OPT.LETTERS]
        up = fitz.Rect(B.x0, B.y0, B.x1, min(B.y1, band.y0 - 0.5))
        keep_fig = up.height > 8 and any(not (r.height < 1.6 and r.width > 8) for r in OPT._pieces(pg, up))
        blocks = []
        for b in q.get('content') or []:
            if b.get('type') == 'options':
                continue
            if b.get('type') == 'text' and re.match(r'\s*<b>[A-D]</b>', b.get('html') or ''):
                continue                              # option text read from the picture's row
            if b.get('type') == 'figure' and b.get('id') == f['id'] and not keep_fig:
                continue
            blocks.append(b)
        dr = [r for r in OPT._pieces(pg, up) if not (r.height < 1.6 and r.width > 8)] if keep_fig else []
        if keep_fig:                                  # (r70, 2017 ON 12 q17) the same drawing found twice: a second figure lying
            dup_ = [g for g in q.get('figures') or [] if g is not f and g['page'] == f['page'] and   # mostly on this one's
                    (lambda G: G.get_area() > 0 and (G & up).get_area() >= 0.5 * G.get_area())(fitz.Rect(g['bbox']))]
            if dup_:                                  # drawing part goes (it showed the drawing twice)
                ids_ = {g['id'] for g in dup_}
                blocks = [b for b in blocks if not (b.get('type') == 'figure' and b.get('id') in ids_)]
                q['figures'] = [g for g in q['figures'] if g['id'] not in ids_]
        srect = fitz.Rect(B.x0, (max(r.y1 for r in dr) + 1) if dr else B.y0, max(B.x1, band.x1), band.y0 - 0.5)
        if srect.height > 6:                          # the question line that was inside the crop ('What is the ratio T_E/T_M ?')
            words = [w for w in pg.get_text('words', clip=srect) if srect.contains(fitz.Rect(w[:4]))]
            have = ' '.join(b.get('text') or '' for b in blocks)
            if words and not all(w[4] in have for w in words if len(w[4]) > 3):
                st = region_tex(pg, srect)
                if st:
                    blocks.append({'type': 'text', 'html': '\\(' + st[0] + '\\)', 'text': st[1]})
                else:
                    blocks.append({'type': 'text', 'html': ' '.join(w[4] for w in words), 'text': ' '.join(w[4] for w in words)})
        blocks.append({'type': 'options', 'options': [{'label': k, 'html': '\\(' + tx[k][0] + '\\)', 'text': tx[k][1]}
                                                      for k in OPT.LETTERS]})
        q['content'] = blocks
        if not keep_fig:
            q['figures'] = [g for g in q['figures'] if g is not f]
        rs = q.get('review', {}).get('reasons', [])
        q.get('review', {})['reasons'] = [r for r in rs if not r.startswith('options not found')]
        return True
    return False
