"""EXPERIMENT v2: the proposed question store (one JSON per question), duplicates, homework sheets, checks.

    python3 pipeline/store.py build <paper ids...>       # -> store/.../<session>/p<pv>/qNN.json, figures/, glyphs/
    python3 pipeline/store.py dupes <session>             # e.g. 2016-MJ: mark identical questions across variants
    python3 pipeline/store.py verify <paper ids...>       # every unit redrawn vs. the original page region
    python3 pipeline/store.py sheet out.pdf <selections>  # homework PDF + mark scheme
        selection = <question id>[:<part>[,<part>]]   e.g. 0625_2024MJ_42_q02:b-ii

Question JSON (schema 4, see SCHEMA below): print layout per part ("layout" units) + mark scheme per part
("ms" rows, each with its own layout unit) + figures with true-size labels. Ruled tables are layout text, not
figures. Multiple choice: `options` A-D (text, table cells, or one figure per option). Later phases (topics,
keywords, solutions) add their own fields; `schema` says which version a document follows.
"""
import glob, gzip, hashlib, json, math, os, re, shutil, subprocess, sys, collections

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.dirname(__file__))
import pymupdf as fitz
import numpy as np
from PIL import Image
import paths
from run import cleaned
from store_text import family, unpua, hexcol, span_len, odd, symbol_family, maths_doc, maths_glyph, nameless_bold, nameless_style, maths_symbol_family, symbol_subset
import store_text as _stx_
from store_units import glyph_styles, char_styles, tp, drawing_d, nodes, scale_note
import store_options as OPT
import subjects as _sj_c_
import store_v5 as V5
import ms_layout as ML

OUT = os.path.join(paths.ROOT, 'out', 'store')          # scratch: verify renders, print helpers
PT2MM = 25.4 / 72
TICKS = {('wingdings', 0xFC): '✓', ('wingdings', 0xF0FC): '✓', ('wingdings', 0x2713): '✓', ('wingdings', 0x2714): '✓',
         ('zapf', 0x33): '✓', ('zapf', 0x34): '✓', ('zapf', 0x2713): '✓', ('zapf', 0x2714): '✓',
         ('wingdings', 0xFB): '✗', ('wingdings', 0xF0FB): '✗', ('wingdings', 0x2717): '✗', ('wingdings', 0x2718): '✗',
         ('zapf', 0x37): '✗', ('zapf', 0x38): '✗', ('zapf', 0x2717): '✗', ('zapf', 0x2718): '✗'}


_TRACE = {}



def _old_doc(doc):
    """A paper from before 2013 (fixes for the old layouts are kept there, so final years never move)."""
    m = re.search(r'/((?:19|20)\d\d)-', getattr(doc, 'name', '') or '')
    return bool(m) and int(m.group(1)) < 2013

def dingbat_family(font):
    f = font.lower()
    return 'wingdings' if 'wingding' in f else 'zapf' if ('zapf' in f or 'dingbat' in f) else None


def symbol_width(t, sz):
    from store_text import _width
    return _width('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', t, sz) or sz * 0.8


FAM = {'Liberation Sans': 'sans', 'Liberation Serif': 'serif', 'Liberation Mono': 'mono', 'DejaVu Sans': 'symbol'}
CSS_FAM = {'sans': 'Liberation Sans, Arial, Helvetica, sans-serif', 'serif': 'Liberation Serif, Times New Roman, serif',
           'mono': 'Liberation Mono, Courier New, monospace', 'symbol': 'DejaVu Sans, sans-serif'}

SCHEMA = {
    'question': 'schema, id, paper{syllabus,session,code,paper,variant}, number, type, marks, answer, same_as, '
                'parts[], figures[], options[] (mcq), option_columns[] (mcq options in a table)',
    'option': 'label A-D, text, cells[] (table row), figure (id of its own drawing)',
    'ms_scan': 'only when the mark scheme is a scan without text: its pages as pictures',
    'part': 'path "2(b)(i)", label "(i)", parent "2(b)", marks, text (plain, for search), layout[unit], ms[row]',
    'ms row': 'label "2(b)(i)", marks, codes ["B1",...], text, layout[unit]',
    'unit': 'src{doc qp|ms, page, box[x0,y0,x1,y1] pt}, w, h, text[word], lines[path], figs[{id,x,y}], glyphs[{file,x,y,w,h}], '
            'exact (rare: the piece kept as the exact page picture glyphs/<file>, its words still listed for search)',
    'word': 't text, x, y (baseline), w (width), s (size), f (sans|serif|mono|symbol), b/i (1 = bold/italic), '
            'c (colour if not black), dir (writing direction if rotated), hide (1: dots of an answer line, hidden in the '
            'question-bank view), role (qnum|total|mslabel|caption|figref|partlabel|partref; see store_v5.py) with ref {kind,q,n[,other]} / path',
    'unit.answer': 'bands [{y0,y1,kind dots|work}] removed in the question-bank view (working space, full dotted answer lines)',
    'table': 'id, caption, ref, page, box, rows[[cell text]]  (the table itself is text + rules in the layout)',
    'figure': 'id, file, kind (vector|raster), caption, size_pt[w,h], size_mm[w,h], measure (bool), scale_note, '
              'source{page, box}, caption_masked/caption_box (caption blanked in the file, drawn as layout text)',
}


# ---------------------------------------------------------------- one exact piece of a page
def _st(span):
    return ''.join(c['c'] for c in span['chars']).strip()


_GNAMES = {}


def glyph_name_mark(doc, page, font, code):
    """Chemistry (C5, ERROR_PATTERNS 435): a nameless 'TT...o00' subset can hold ticks ('checkbld' / 'xmarkbld', 2014 MJ
    ms_31) at the codes other such fonts use for an arrow (code 1): the glyph NAME decides. None when the font has no names."""
    k_ = (doc.name, page.number, font)
    if k_ not in _GNAMES:
        names = None
        try:
            import io
            from fontTools.cffLib import CFFFontSet
            xr = next(x[0] for x in page.get_fonts() if x[3].split('+')[-1] == font.split('+')[-1])
            buf = doc.extract_font(xr)[3]
            c = CFFFontSet(); c.decompile(io.BytesIO(buf), None)
            names = list(c.topDictIndex[0].charset)
        except Exception:
            names = None
        _GNAMES[k_] = names
    names = _GNAMES[k_]
    if not names or code >= len(names):
        return None
    n = names[code].lower()
    return '✓' if 'check' in n else '✗' if ('xmark' in n or 'cross' in n) else '→' if 'arrow' in n else None


def _clean_scan(im):
    """9702 (Dhruv r67, 2022 FM 42 4(b)(iii)): a scanned picture in a mark scheme (grey paper, shadows). The paper's
    brightness is measured around every pixel (max filter, blurred) and divided out: the paper becomes white, the
    strokes keep their colour and get darker. A clean picture (white paper already) is returned as it was."""
    import numpy as np
    from PIL import Image as _I, ImageFilter as _F
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    L = a.mean(axis=2)
    grey = ((L > 150) & (L < 243)).mean()
    if grey < 0.35:                               # mostly white paper (or a dark photo): not a scan
        return None
    g = _I.fromarray(L.astype(np.uint8))
    sm = g.resize((max(1, g.width // 4), max(1, g.height // 4)))
    bg = sm.filter(_F.MaxFilter(9)).filter(_F.GaussianBlur(3)).resize(g.size)
    bg = np.maximum(np.asarray(bg).astype(np.float32), 60.0)
    out = np.clip(a * (255.0 / bg)[..., None], 0, 255)
    Ln = out.mean(axis=2)
    paper = Ln > 226
    out = 255.0 * (out / 255.0) ** 2.2                # strokes darker (thin grey lines of the scan stay visible)
    out[paper] = 255.0                             # the paper: white
    ink = (~paper).any(axis=1)                     # a strip of ink cut by the top / bottom edge (the next sentence of the
    H = len(ink)                                   # page, 2022 FM 42 Fig. 4.2): whitened when a blank band separates it
    for rows in (range(H - 1, -1, -1), range(H)):
        rows = list(rows)
        k = 0
        while k < len(rows) and ink[rows[k]]:
            k += 1
        b = k
        while b < len(rows) and not ink[rows[b]]:
            b += 1
        if 0 < k <= 0.07 * H and b - k >= 0.02 * H and b < len(rows):
            for r_ in rows[:k]:
                out[r_] = 255.0
    return _I.fromarray(out.astype(np.uint8), 'RGB')


def _is_chem_doc(doc):
    import subjects
    return subjects.is_chem(subjects.path_syl(doc.name) or '')


def _chem_structures(doc, pno, clip, store):
    """Chemistry mark schemes (2026 MJ ...) draw displayed formulae as vector paths: the atom letters are filled glyph
    outlines (~5 x 7 pt, ~22 pt apart) joined by bonds (thin lines, or not drawn as paths at all). Laid out piece by piece they
    fell apart (ERROR_PATTERNS 286). Each cluster (>= 4 glyph shapes, pieces <= 18 pt apart) inside the row is cut as ONE vector
    picture (figures/msfml_*.svg).
    Returns [(box in page coordinates, file name)]."""
    from render import region_svg
    page = doc[pno]
    m = page.rotation_matrix
    items = []
    longr = [(d['rect'].quad * m).rect for d in page.get_drawings()]
    longr = [r for r in longr if min(r.width, r.height) < 1.6 and max(r.width, r.height) > 40]
    def rule_piece(r):                 # a short piece of a table rule, in line with a long rule it touches (2025 ON 43 6(e)(i):
        return any((abs(r.x0 - q.x0) < 0.5 and abs(r.x1 - q.x1) < 0.5 and r.y1 >= q.y0 - 0.5 and r.y0 <= q.y1 + 0.5) or
                   (abs(r.y0 - q.y0) < 0.5 and abs(r.y1 - q.y1) < 0.5 and r.x1 >= q.x0 - 0.5 and r.x0 <= q.x1 + 0.5)
                   for q in longr)     # the 6 pt stub of the Answer column rule became a 'bond': ERROR_PATTERNS 318)
    for d in page.get_drawings():
        r = (d['rect'].quad * m).rect
        if min(r.width, r.height) < 1.6 and rule_piece(r):
            continue
        r = fitz.Rect(r.x0 - 0.3, r.y0 - 0.3, r.x1 + 0.3, r.y1 + 0.3)   # straight lines have EMPTY boxes (pattern 96)
        if not r.intersects(clip) or not clip.contains(fitz.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)):
            continue
        w, h = r.width, r.height
        if 2.5 <= w <= 11 and 3.5 <= h <= 11 and d.get('fill') is not None:
            items.append(('g', r))                                    # a letter drawn as an outline
        elif (min(w, h) < 1.6 and 2.5 <= max(w, h) <= 40) or (d['type'] == 's' and 2.5 <= max(w, h) <= 40 and min(w, h) >= 1.6):
            items.append(('b', r))                                    # a bond (straight, double, slanted)
        elif d['type'] == 's' and len(d['items']) > 1 and all(it[0] == 'l' for it in d['items']):
            for it in d['items']:      # (2019 ON 43 MS, pattern 375) all the C-C / C=C bonds of a chain drawn as ONE path:
                q_ = (fitz.Rect(it[1], it[2]).normalize().quad * m).rect   # its box (63 pt) is no bond - each line is
                if 2.5 <= max(q_.width, q_.height) <= 40 and min(q_.width, q_.height) < 1.6 and clip.contains(q_.tl) and clip.contains(q_.br):
                    items.append(('b', q_ + (-0.3, -0.3, 0.3, 0.3)))
    def _ink(r):                       # chemistry (C2b 353): a letter image is ~6 x 42 pt, the letter only ~6 x 8 of it - its
        try:                           # box reached into the next text line ('nvoneerepeatunit(1)', 2021 MJ 41): use the ink
            pr_ = fitz.Rect(r) * ~m if page.rotation else fitz.Rect(r)
            px = page.get_pixmap(clip=pr_, dpi=144, colorspace=fitz.csGRAY, alpha=False)
            sx, sy = px.width / max(pr_.width, 1e-6), px.height / max(pr_.height, 1e-6)
            sm = px.samples; xs, ys = [], []
            for yy in range(px.height):
                row = sm[yy * px.stride: yy * px.stride + px.width]
                for xx, v in enumerate(row):
                    if v < 128:
                        xs.append(xx); ys.append(yy)
            if not xs:
                return None
            ib = fitz.Rect(pr_.x0 + min(xs) / sx, pr_.y0 + min(ys) / sy, pr_.x0 + (max(xs) + 1) / sx, pr_.y0 + (max(ys) + 1) / sy)
            return (ib.quad * m).rect if page.rotation else ib
        except Exception:
            return r
    def _own_ink(i_):                  # (pattern 375) the letter's ink from the IMAGE's own pixels: rendering the
        try:                           # page area also caught the bonds / the next line ('but-2-ene') -> box > 50 pt, letter lost
            pix = fitz.Pixmap(doc, i_['xref']); sm, w_, h_, st_ = pix.samples, pix.width, pix.height, pix.stride
            on = (lambda v: v > 0) if pix.alpha else (lambda v: v < 128)
            ys = [yy for yy in range(h_) if any(on(sm[yy * st_ + xx * pix.n]) for xx in range(w_))]
            xs = [xx for xx in range(w_) if any(on(sm[yy * st_ + xx * pix.n]) for yy in ys)]
            if not xs:
                return None
            u = fitz.Rect(min(xs) / w_, min(ys) / h_, (max(xs) + 1) / w_, (max(ys) + 1) / h_)
            return (u.quad * fitz.Matrix(i_['transform']) * m).rect
        except Exception:
            return False
    for i_ in page.get_image_info(xrefs=True):     # 2024 MS: atom letters pasted as tiny images (~6 x 40 pt boxes, pattern 258)
        r = (fitz.Rect(i_['bbox']).quad * m).rect
        if r.intersects(clip) and max(r.width, r.height) > 3 * min(r.width, r.height) and max(r.width, r.height) <= 60:
            r0_, r = r, _ink(r)
            if (r is None or max(r.width, r.height) > 50) and i_.get('xref'):   # the page ink reached the next line / bonds:
                o_ = _own_ink(i_)                                             # the image's own pixels (pattern 375)
                r = o_ if o_ is not False else r
            if r is None:
                continue
        if r.intersects(clip) and (clip.contains(fitz.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)) or
                                   (r & clip).height >= 4 and clip.x0 <= (r.x0 + r.x1) / 2 <= clip.x1) \
                and 2.5 <= min(r.width, r.height) <= 11 and max(r.width, r.height) <= 50:
            items.append(('g', r))           # (a letter image reaching below the row - its centre is outside: 2021 FM 42, 352)
    bonds_ = [r for k, r in items if k == 'b']
    if bonds_:                         # (2020 MJ 42 6(d)(i), pattern 376) atom letters printed as TEXT ('C', 'COOH', 'CH2OH') with
        for w_ in page.get_text('words'):              # stroked bonds: a symbol touching a bond end is part of the structure
            wr = (fitz.Rect(w_[:4]).quad * m).rect
            if (re.fullmatch(r'(?:[A-Z][a-z]?\d*)+', w_[4]) and len(w_[4]) <= 6 and clip.contains(wr)
                    and any((wr + (-3, -3, 3, 3)).intersects(b_) for b_ in bonds_)):
                items.append(('g', wr))
    groups = []
    for k, r in items:
        rr = r + (-17, -17, 17, 17)           # atom letters ~22 pt apart (gaps ~16 pt); the bonds are often no drawing at all
        hit = [g for g in groups if any(rr.intersects(x) for _, x in g)]
        merged = [(k, r)] + [it for g in hit for it in g]
        groups = [g for g in groups if g not in hit] + [merged]
    out = []
    for g in groups:
        ng_ = sum(1 for k, _ in g if k == 'g')
        if ng_ >= 4 or (ng_ >= 2 and len(g) >= 5):      # (a repeat unit '—C—C—' has 2 letters and long bonds)
            b = fitz.Rect(g[0][1])
            for _, x in g:
                b |= x
            for d_ in page.get_drawings():            # (2020 ON 43 6(b)(i), pattern 377) a frame drawn round the structure (the
                fr_ = (d_['rect'].quad * m).rect       # rounded repeat-unit box, 100 x 50 pt) belongs to the picture: cut, its
                if (d_['type'] == 's' and any(it[0] == 'c' for it in d_['items']) and fr_.intersects(b)   # rest was laid out
                        and fr_.contains(fitz.Point((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2)) and max(fr_.width, fr_.height) <= 160
                        and clip.contains(fr_)):      # beside it, out of place
                    b |= fr_
            b = (b + (-1.5, -1.5, 1.5, 1.5)) & clip
            for w_ in page.get_text('words'):         # chemistry (353): a text line the picture only partly covers stays text -
                wr = (fitz.Rect(w_[:4]).quad * m).rect   # the picture stops above / starts below it
                if wr.intersects(b) and not (b + (-0.5, -0.5, 0.5, 0.5)).contains(wr) and len(w_[4]) > 2:
                    if (wr.y0 + wr.y1) / 2 > (b.y0 + b.y1) / 2:
                        b.y1 = min(b.y1, wr.y0 - 0.3)
                    else:
                        b.y0 = max(b.y0, wr.y1 + 0.3)
            if b.width < 15 or b.height < 12:
                continue
            name = f'msfml_{pno + 1}_{round(b.x0)}_{round(b.y0)}.svg'
            os.makedirs(os.path.join(store, 'figures'), exist_ok=True)
            pr = fitz.Rect(b) * ~m if page.rotation else b               # region_svg cuts in unrotated page coordinates
            open(os.path.join(store, 'figures', name), 'w').write(region_svg(doc, pno, [pr.x0, pr.y0, pr.x1, pr.y1]))
            out.append((b, name))
    return out


def _chem_drawn_text(doc, pno, clip):
    """pipeline/chem_drawn_text.json: text printed as letter outlines (2026 MJ 12 q3 table header '... one atom of 7/3 Li'),
    read by eye: the entries of this paper and page that lie inside clip."""
    import subjects
    m_ = re.search(r'/(\d{4})/(\d{4})-([A-Z]{2})/qp_(\d{2})', (doc.name or '').replace('\\', '/'))
    if not m_:
        return []
    pid = f'{m_.group(1)}_{m_.group(2)}{m_.group(3)}_{m_.group(4)}'
    fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chem_drawn_text.json')
    data = json.load(open(fp)) if os.path.exists(fp) else {}
    return [e for e in data.get(pid, []) if e['page'] == pno + 1 and clip.contains(fitz.Rect(e['box']))]


def _chem_cell_pictures(doc, pno, clip, store):
    """Chemistry question tables with a drawing in a cell (2024 MJ 61 Table 2.1: a thermometer scale per row): each drawing
    is ONE picture placed in its cell, the table text stays text (Dhruv round 41, ERROR_PATTERNS 290). A drawing = pieces
    (not thin rules longer than 40 pt; <= 70 pt) <= 3 pt apart with >= 6 strokes in all, >= 8 x 20 pt, closed in by table rules on all four sides; the numbers printed on
    its scale (<= 4 pt beside it) go into the picture."""
    from render import region_svg
    page = doc[pno]
    m = page.rotation_matrix
    short, rules = [], []
    for d in page.get_drawings():
        r = (d['rect'].quad * m).rect
        r = fitz.Rect(r.x0 - 0.3, r.y0 - 0.3, r.x1 + 0.3, r.y1 + 0.3)      # straight lines have EMPTY boxes (pattern 96)
        if not r.intersects(clip):
            continue
        if max(r.width, r.height) > 40 and min(r.width, r.height) < 2.5:
            rules.append(r)                                              # a table rule (or a long tube wall: below)
        if max(r.width, r.height) <= 90 and not (d.get('fill') is not None and d['type'] == 'f' and r.width <= 9 and r.height <= 10
                                                  and min(r.width, r.height) >= 1.2):
            short.append((r, len(d['items'])))     # a piece of a drawing (a scale path counts its strokes); not a letter drawn
            #   as an outline (curved, filled, letter-sized: 2026 MJ 12 q3 header 'one atom of 7/3 Li', Dhruv round 42)
    groups = []
    for r, k in short:
        rr = r + (-3, -3, 3, 3)
        hit = [g for g in groups if any(rr.intersects(x) for x, _ in g)]
        groups = [g for g in groups if g not in hit] + [[(r, k)] + [x for g in hit for x in g]]
    words = [fitz.Rect(w[:4]) * m for w in page.get_text('words')]
    out = []
    for g in groups:
        if sum(k for _, k in g) < 6:
            continue
        b = fitz.Rect(g[0][0])
        for x, _ in g:
            b |= x
        if b.width < 8 or b.height < 20:
            continue
        hz = [r for r in rules if r.height < 2 and r.x0 <= b.x0 and r.x1 >= b.x1]
        vt = [r for r in rules if r.width < 2 and r.y0 <= b.y0 and r.y1 >= b.y1]
        if not (any(r.y1 <= b.y0 + 1 for r in hz) and any(r.y0 >= b.y1 - 1 for r in hz)
                and any(r.x1 <= b.x0 + 1 for r in vt) and any(r.x0 >= b.x1 - 1 for r in vt)):
            continue                                                     # not inside a table cell
        grew = True
        while grew:                                                      # the scale numbers beside it ('−' and '10' are
            grew = False                                                 #  two words: repeat until nothing more joins)
            for w in words:
                if not b.contains(w) and w.y0 <= b.y1 + 1 and w.y1 >= b.y0 - 1 and w.width < 20 \
                        and w.x0 <= b.x1 + 4 and w.x1 >= b.x0 - 4:
                    b |= w; grew = True
        b = (b + (-1, -1, 1, 1)) & clip
        name = f'cellpic_{pno + 1}_{round(b.x0)}_{round(b.y0)}.svg'
        os.makedirs(os.path.join(store, 'figures'), exist_ok=True)
        pr = fitz.Rect(b) * ~m if page.rotation else b
        open(os.path.join(store, 'figures', name), 'w').write(region_svg(doc, pno, [pr.x0, pr.y0, pr.x1, pr.y1]))
        out.append((b, name))
    return out


_BLANK_CC = {}


def _blank_cc(page, font, c):
    """(A6 r76, 2007 ON 31 MS 1(e)) 9702 2007-09: a control code of a text font that prints nothing (TT800o00 0x02 after
    'm=', TT803o00 0x05 in 'A (V  -1)') made its whole line a row of glyph pictures (Times, letter-spaced). No ink: a space."""
    a06_ = bool(re.search(r'[/\\]9702[/\\]200[2-6]-', str(page.parent.name or '')))
    if not (OPT.ALEV_OLD or a06_) or not c['c'] or ord(c['c'][0]) >= 32:
        return False
    if a06_ and c['bbox'][2] - c['bbox'][0] < 0.1 and font.split('+')[-1] == 'Helvetica':
        return True                       # (A7 r84, 2003 ON 04 q4 '1.5 k\x00, as shown in Fig.'): a code 0 of no width is no
        #                                   picture - the line was kept as glyph pictures (its words were no text)
    k = (page.parent.name, page.number, tuple(round(v, 1) for v in c['bbox']))   # per place: one code can be ink here, blank there
    if k not in _BLANK_CC:
        r = fitz.Rect(c['bbox'])
        if r.width < 2:                   # a fraction part ('1' '2' of HelveticaFraction, 1 pt wide) inks outside its box
            _BLANK_CC[k] = False
        else:
            pm = page.get_pixmap(dpi=150, clip=r, colorspace=fitz.csGRAY)
            _BLANK_CC[k] = not any(v < 128 for v in pm.samples)
    return _BLANK_CC[k]


def unit(doc, pno, clip, figs, cstyle, store, docname, ctx=None):
    _old_alev_ = bool(re.search(r'[/\\]9702[/\\](?:19|20)(?:0\d)-', str(doc.name or '')))   # 9702 to 2009 (round 65)
    _alev_run_ = False   # (round 65 try: splitting words by glyph style showed the classifier's noise - 'r', 'f' - reverted)
    _i_alev_ = bool(re.search(r'[/\\]9702[/\\](?:200[7-9]|201[0-7])-', str(doc.name or '')))   # 9702 2010-2017 (r72: Verdana 'I')
    _sfw_ = docname == 'qp' and bool(re.search(r'[/\\]9702[/\\]20(?:0\d|1[0-6])-', str(doc.name or '')))   # (598)
    _cst_ = lambda c_: cstyle.get((round(c_['origin'][0], 1), round(c_['origin'][1], 1)), 'r')
    page = doc[pno]
    import layout as _lay_t
    _pre05_t = _lay_t._chem_pre05(page)
    _t3_ = {f_[3] for f_ in page.get_fonts() if f_[2] == 'Type3'} if _pre05_t else set()
    m = page.rotation_matrix
    MATHS = maths_doc(doc)
    ox, oy = clip.x0, clip.y0
    if _pre05_t and docname == 'qp':
        ox -= _lay_t.page_shift(page)     # (C8 round 63) a page printed 15 pt left is drawn where the others are
    boxes = [fitz.Rect(f['source']['box']) for f in figs]
    chem_pics = (_chem_structures(doc, pno, clip, store) if docname == 'ms' else _chem_cell_pictures(doc, pno, clip, store)) \
        if _is_chem_doc(doc) else []
    boxes += [b_ for b_, _ in chem_pics]          # (their letters / bonds are not laid out one by one)
    drawn_txt = _chem_drawn_text(doc, pno, clip) if docname != 'ms' and _is_chem_doc(doc) else []
    boxes += [fitz.Rect(e['box']) for e in drawn_txt]     # text printed as letter outlines: replaced by its words (303)
    capboxes = [fitz.Rect(f['caption_box']) for f in figs if f.get('caption_box') and f['source']['page'] == pno + 1]
    def in_fig(r):
        return any(r.x0 >= b.x0 - 1.5 and r.y0 >= b.y0 - 1.5 and r.x1 <= b.x1 + 1.5 and r.y1 <= b.y1 + 1.5 for b in boxes)
    def in_fig_c(r):                       # text: its centre inside a figure = printed in the figure
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if any(c.x0 - 1 <= cx <= c.x1 + 1 and c.y0 - 1 <= cy <= c.y1 + 1 for c in capboxes):
            return False                    # the caption of a figure whose crop has it blanked: layout text
        return any(b.x0 - 1 <= cx <= b.x1 + 1 and b.y0 - 1 <= cy <= b.y1 + 1 for b in boxes)
    def inside(r):
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        return clip.x0 <= cx <= clip.x1 and clip.y0 <= cy <= clip.y1
    u = {'src': {'doc': docname, 'page': pno + 1, 'box': [round(v, 2) for v in clip]},
         'w': round(clip.width, 2), 'h': round(clip.height, 2), 'text': [], 'lines': [], 'figs': [], 'glyphs': []}
    hide = []                              # words painted out by clean.py (old F/C column): <pdf>.hide.json
    if os.path.exists((doc.name or '') + '.hide.json'):
        hide = [fitz.Rect(r) for p_, r in json.load(open(doc.name + '.hide.json')) if p_ == pno]
    for b in page.get_text('rawdict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            if hide:
                l = dict(l, spans=[s_ for s_ in l['spans'] if not any(h.contains(fitz.Point((s_['bbox'][0] + s_['bbox'][2]) / 2,
                                                                                             (s_['bbox'][1] + s_['bbox'][3]) / 2)) for h in hide)])
            dx, dy = l['dir'][0] * m.a + l['dir'][1] * m.c, l['dir'][0] * m.b + l['dir'][1] * m.d
            if _sfw_ and l['bbox'][0] < 70 and re.fullmatch(r'Space for working\.?', ''.join(c_['c'] for s_ in l['spans'] for c_ in s_['chars']).strip()):
                continue                       # (A5a 598) 9702 MCQ 2009-2014: 'Space for working' under every question is
                #                                page furniture, not question text (it was in 362 questions)
            for s in l['spans']:
                font = s['font']
                ctl_ = ''.join(c_['c'] for c_ in s['chars']).strip()
                if ctl_ and _pre05_t and (set(ctl_) <= set('\x01\x02\x03\x04') or (
                        any(ord(c_) < 32 for c_ in ctl_) and font in _t3_)):
                    #   (also a label in a Type 3 font with no text map, 'amoun o  o on' for 'amount of corrosion', 2002 ON 02 5(f))
                    # (C8 round 63) an arrow set in a symbol font ('\x01\x02' = shaft + head, 2002 ON 02 q1(g)(ii)): the
                    # shaft came out as one arrow and the head as another ('→→') -> the whole arrow as drawn
                    r = (fitz.Rect(s['bbox']).quad * m).rect
                    if inside(r) and not in_fig_c(r):
                        name = f"txt_{docname}{pno + 1}_{int(r.x0)}_{int(r.y0)}.svg"
                        from render import region_svg
                        open(os.path.join(store, 'glyphs', name), 'w').write(region_svg(doc, pno, [r.x0 - .5, r.y0 - .5, r.x1 + .5, r.y1 + .5]))
                        u['glyphs'].append({'file': name, 'x': round(r.x0 - .5 - ox, 2), 'y': round(r.y0 - .5 - oy, 2),
                                            'w': round(r.width + 1, 2), 'h': round(r.height + 1, 2)})
                    continue
                wide_cc = _is_chem_doc(doc) and any(c['c'] and ord(c['c'][0]) < 32 and ord(c['c'][0]) not in (7, 8, 9, 10, 13)
                                                    and c['bbox'][2] - c['bbox'][0] >= 6 and 'allandnone' not in font.lower()
                                                    for c in s['chars'])   # (a WIDE control code of a text font is a printed
                #   symbol - the '…' of '……1……', 2026 MJ 12 q37; narrow ones are invisible and stay spaces, 410)
                if wide_cc or any(odd(c['c'], font) and not _blank_cc(page, font, c) for c in s['chars']) or (MATHS and re.search(r'mt\s*extra', font.lower())
                                                                    and any(c['c'].strip() for c in s['chars'])) \
                        or (MATHS and font.split('+')[-1] == 'MMEtc' and any(c['c'] == 'o' for c in s['chars'])) \
                        or (MATHS and any(cstyle.get((round(c['origin'][0], 1), round(c['origin'][1], 1))) == 'sym' for c in s['chars'])) \
                        or (MATHS and re.match(r'TT[0-9A-F]+oI?00$', font.split('+')[-1]) and len(_st(s)) == 1
                            and symbol_subset(doc, font)):
                    # (2014 maths: a one-letter span of a symbol subset that does not look like its letter - '<' printed
                    # as <=, '.' as >, 'Y' as <= - is kept as drawn, round 28)
                    # (maths: MT Extra draws vector arrows 'JJG' and recurring dots (code 5, 'i'); MMEtc 'o' is the
                    # recurring dot too - written as a letter 'o' it drew a blob, round 28: kept as drawn glyphs)
                    # (maths: MT Extra draws vector arrows from letter codes 'JJG' - kept as drawn glyphs, round 27)
                    # a symbol we cannot write as a character (dingbat ✓ ✗, unknown code): keep its drawn shape
                    for c in s['chars']:
                        if not c['c'].strip() and ord(c['c'][0]) >= 32:
                            continue
                        if wide_cc and ord(c['c'][0]) < 32 and not odd(c['c'], font) and \
                                (ord(c['c'][0]) in (7, 8, 9, 10, 13) or c['bbox'][2] - c['bbox'][0] < 6):
                            continue               # (BEL / narrow invisible codes beside it stay spaces, 410)
                        q = fitz.Rect(c['bbox']).quad * m
                        r = q.rect
                        if r.is_empty or not inside(r) or in_fig(r):
                            continue
                        mark = TICKS.get((dingbat_family(font), ord(c['c'][0])))
                        if not mark and _is_chem_doc(doc) and ord(c['c'][0]) < 32:   # chemistry: the control-code symbols of
                            fn_ = font.split('+')[-1]                                     # old fonts are TEXT (Dhruv r57: '2a font
                            if 'sorts' in fn_.lower():                                    # size different' - a glyph picture stopped
                                mark = {22: '✓', 26: '✗'}.get(ord(c['c'][0]))           # the re-wrap; 398)
                            elif re.match(r'TT[0-9A-F]+o00$', fn_):
                                mark = glyph_name_mark(doc, page, font, ord(c['c'][0])) or {19: '✓', 23: '✗'}.get(ord(c['c'][0])) or \
                                    ('→' if ord(c['c'][0]) == 1 else None)
                        if mark:                      # Dhruv, rounds 19-20: a tick/cross is drawn as a real ✓ / ✗, centred where it was
                            sz = round(s['size'], 2)
                            tw_ = symbol_width(mark, sz)
                            u['text'].append({'t': mark, 'x': round((r.x0 + r.x1) / 2 - tw_ / 2 - ox, 2),
                                              'y': round((r.y0 + r.y1) / 2 + 0.36 * sz - oy, 2), 'w': round(tw_, 2), 's': sz,
                                              'f': 'symbol', **({'c': hexcol(s['color'])} if hexcol(s['color']) != '#000000' else {})})
                            continue
                        key = f"g_{re.sub('[^A-Za-z0-9]', '', font)[:24]}_{ord(c['c'][0]):x}_{round(s['size'] * 10)}_{page.rotation}"
                        if MATHS:                      # maths: one cut per place - a character box holds the ink under it too
                            key += f"_{docname}{pno + 1}_{int(r.x0)}_{int(r.y0)}"   # (a recurring dot cut over '0' was reused
                            #                            over '3' and read as theta, round 28 2019 ON 61 q3)
                        gfile = os.path.join(store, 'glyphs', key + '.svg')
                        if not os.path.exists(gfile):
                            from render import region_svg
                            open(gfile, 'w').write(region_svg(doc, pno, [r.x0 - .5, r.y0 - .5, r.x1 + .5, r.y1 + .5]))
                        u['glyphs'].append({'file': key + '.svg', 'x': round(r.x0 - .5 - ox, 2), 'y': round(r.y0 - .5 - oy, 2),
                                            'w': round(r.width + 1, 2), 'h': round(r.height + 1, 2)})
                    continue
                runs, cur = [], []
                for c in s['chars']:
                    if c['c'].strip() and not (_stx_.CHEM[0] and ord(c['c'][0]) < 32):     # (chemistry BEL = a space, 357)
                        # a jump of the baseline inside one run is a new word (')' + denominator '1.8' of the fraction
                        # below, 2026 MJ 41 q7(b)(iii): one PDF run over two lines)
                        if cur and abs(c['origin'][1] - cur[-1]['origin'][1]) > 2.5 and abs(dy) < 0.01:
                            runs.append(cur); cur = []
                        elif MATHS and cur and abs(dy) < 0.01 and c['bbox'][0] - cur[-1]['bbox'][2] > 1.5:
                            runs.append(cur); cur = []   # equation editors put '−' '×' of a formula in one run, far apart
                        elif _alev_run_ and cur and abs(dy) < 0.01 and c['c'].isalnum() and _cst_(c) != _cst_(
                                next((o for o in reversed(cur) if o['c'].isalnum()), c)):
                            runs.append(cur); cur = []   # 9702 (round 65): 'y-axis' with an italic y - one style per word piece
                        cur.append(c)
                    elif cur:
                        runs.append(cur); cur = []
                if cur:
                    runs.append(cur)
                bold = bool(s['flags'] & 16) or 'bold' in font.lower()
                italic = bool(s['flags'] & 2) or 'italic' in font.lower() or 'oblique' in font.lower()
                col = hexcol(s['color'])
                if len(s['chars']) > 1 and abs(dy) < 0.01 and any(
                        b2['origin'][0] < a2['origin'][0] - 0.1 for a2, b2 in zip(s['chars'], s['chars'][1:]) if a2['c'].strip() and b2['c'].strip()):
                    # letters placed right-to-left: mirrored / reversed lettering in a diagram -> keep as drawn
                    r = (fitz.Rect(s['bbox']).quad * m).rect
                    if inside(r) and not in_fig_c(r):
                        name = f"txt_{docname}{pno + 1}_{int(r.x0)}_{int(r.y0)}.svg"
                        from render import region_svg
                        open(os.path.join(store, 'glyphs', name), 'w').write(region_svg(doc, pno, [r.x0 - .5, r.y0 - .5, r.x1 + .5, r.y1 + .5]))
                        u['glyphs'].append({'file': name, 'x': round(r.x0 - .5 - ox, 2), 'y': round(r.y0 - .5 - oy, 2),
                                            'w': round(r.width + 1, 2), 'h': round(r.height + 1, 2)})
                    continue
                for chars in runs:
                    corners = [tp(m, x, y) for c in (chars[0], chars[-1]) for x in (c['bbox'][0], c['bbox'][2]) for y in (c['bbox'][1], c['bbox'][3])]
                    r = fitz.Rect(min(p[0] for p in corners), min(p[1] for p in corners), max(p[0] for p in corners), max(p[1] for p in corners))
                    c0 = fitz.Rect(chars[0]['bbox']).quad * m        # a word belongs where it starts: 'B1' whose '1'
                    if not inside(c0.rect) or in_fig_c(r):              # crosses the piece's right edge stays
                        continue
                    x, y = tp(m, *chars[0]['origin'])
                    w = {'t': ''.join(unpua(c['c']) for c in chars), 'x': round(x - ox, 2), 'y': round(y - oy, 2),
                         'w': round(span_len(chars, l['dir']), 2), 's': round(s['size'], 2), 'f': FAM[family(font)]}
                    if '\ufffd\ufffd\ufffd' in w['t'] and _is_chem_doc(doc):
                        w['t'] = re.sub('\x08?\ufffd+', lambda m_: '.' * m_.group().count('\ufffd'), w['t'])   # chemistry: answer-line dots in an unmapped font (2019-2024: a
                        # backspace + U+FFFD per dot) are dots on the page - S3, CHEM_PLAN 14 (each glyph is one dot wide)
                    if _i_alev_ and w['t'] == 'I' and w['f'] == 'sans' and ('verdana' in font.lower() or (
                            re.search(r'TT[0-9A-F]+o00$', font) and 0.40 <= w['w'] / max(w['s'], 1.0) <= 0.45)):
                        w['gi'] = 1                    # (9702 r72) the variable I is printed in Verdana, whose I has serifs:
                        #                                in our sans it was a bare stroke ('1/I' unreadable, 2015 ON 51 q2):
                        #                                drawn in serif (a key of its own: label / Total templates copy 'f')
                    if MATHS and w['f'] == 'sans' and re.match(r'TT[0-9A-F]+o00$', font.split('+')[-1]) and (s['flags'] & 4):
                        w['f'] = 'serif'           # 2014 maths: nameless subset fonts are Times (the font's serif flag)
                    if MATHS and w['f'] == 'sans' and font.split('+')[-1].startswith('AllAndNone') and (s['flags'] & 4):
                        w['f'] = 'serif'           # 2025 maths: 'AllAndNone' draws Times (round 28: we showed it in sans)
                    if MATHS and re.match(r'TT[0-9A-F]+o00$', font.split('+')[-1]):
                        st_ = nameless_style(doc, font)    # ... and bold / italic / regular by their letter widths
                        bold = bold or 'b' in st_
                        italic = italic or 'i' in st_
                    if len(w['t']) == 1 and (w['t'].isalpha() or (w['t'] in '[]{}<>\\^_|~`@#' and _old_doc(doc))) and (
                            re.search(r'TT[0-9A-F]+o00$', font) or (_i_alev_ and re.search(r'TT[0-9A-F]+oI00$', font))):
                        # (A5a 597, 2014 MJ 42 'near x R 0') the italic twin subset re-encodes too: 'R' draws '='
                        # (a bracket too: '[' draws '≥' in 2011 ON 51's symbol subset, round 26)
                        from store_text import glyph_remap   # a re-encoded symbol ('R' drawn as '=', 2014 MJ 63)
                        g_ = glyph_remap(page, font, w['t'], chars[0]['bbox'], s['size'])
                        if _i_alev_ and g_ in ('Y', '[') and 0.80 <= w['w'] / max(w['s'], 1.0) <= 0.87:
                            g_ = {'Y': '≤', '[': '≥'}[g_]   # (A5a 574) 2012-14 practical MS: the codes 'Y' / '[' of a symbol
                            #                            subset draw '⩽' / '⩾' (0.83 em, no Y / [ is that wide; an italic twin
                            #                            fooled the shape test). The same codes in 2011 ON 51 (round 26)
                        if g_ != w['t']:
                            w['t'] = g_; w['f'] = 'symbol'
                    if _i_alev_ and w['t'] in ('Y', '[') and re.search(r'TT[0-9A-F]+oI?00$', font) and 0.80 <= w['w'] / max(w['s'], 1.0) <= 0.87:
                        from store_text import _tiny_font
                        if _tiny_font(page, font):     # (A5a 574) its italic twin 'TT488AoI00' and a '[' (not read above)
                            w['t'] = {'Y': '≤', '[': '≥'}[w['t']]; w['f'] = 'symbol'
                    if MATHS:                         # equation-editor symbol codes ('#' printed as ×, maths only)
                        g_ = maths_glyph(font, w['t'], [c_ for c_ in chars], s['size'])
                        if g_ != w['t']:
                            w['t'] = g_; w['f'] = 'symbol'
                    if w['f'] == 'symbol':
                        w['f'], w['s'] = (maths_symbol_family if MATHS else symbol_family)(w['t'], w['s'], w['w'])
                    st = collections.Counter(cstyle.get((round(c['origin'][0], 1), round(c['origin'][1], 1)), 'r')
                                             for c in chars if c['c'].isalnum()) or collections.Counter('r')
                    st = st.most_common(1)[0][0]
                    if bold or 'b' in st: w['b'] = 1
                    if italic or 'i' in st: w['i'] = 1
                    if col != '#000000': w['c'] = col
                    if abs(dy) > 0.01: w['dir'] = [round(dx, 3), round(dy, 3)]
                    if _old_alev_ and abs(dy) < 0.01 and re.fullmatch(r'[–—-]{3,}', w['t']):
                        yb_ = round(w['y'] - 0.3 * w['s'], 2)   # 9702 to 2009 (round 65, 2005 ON 05 1(f)): a fraction bar typed as
                        u['lines'].append({'d': f"M{w['x']:.2f} {yb_:.2f}L{w['x'] + w['w']:.2f} {yb_:.2f}",   # dashes '–––––':
                                           'stroke': '#000000', 'sw': 0.6, '_late': 1})                       # drawn as a line
                        continue
                    if _old_alev_ and abs(dy) < 0.01 and len(w['t']) == 1 and w['t'] in '⎛⎝⎞⎠⎜⎟':
                        bx0, by0 = tp(m, *chars[0]['bbox'][:2]); bx1, by1 = tp(m, *chars[0]['bbox'][2:])
                        bx0, bx1, by0, by1 = bx0 - ox, bx1 - ox, by0 - oy, by1 - oy   # (round 65, 2009 ON 31 (e)): the pieces of a
                        if w['t'] in '⎞⎠⎟':
                            bx0, bx1 = bx0 + 1.5, bx1 + 1.5   # (our '1' / letters run a little wider than the print's)
                        hw_, hh_ = bx1 - bx0, by1 - by0                                # tall bracket drawn as one smooth curve
                        xi_, xo_ = (bx0 + 0.4 * hw_, bx1 - 0.4) if w['t'] in '⎛⎝⎜' else (bx1 - 0.4 * hw_, bx0 + 0.4)
                        d_ = {'⎛': f"M{xo_:.2f} {by0:.2f}Q{xi_:.2f} {by0 + 0.3 * hh_:.2f} {xi_:.2f} {by1:.2f}",
                              '⎞': f"M{xo_:.2f} {by0:.2f}Q{xi_:.2f} {by0 + 0.3 * hh_:.2f} {xi_:.2f} {by1:.2f}",
                              '⎝': f"M{xi_:.2f} {by0:.2f}Q{xi_:.2f} {by0 + 0.7 * hh_:.2f} {xo_:.2f} {by1:.2f}",
                              '⎠': f"M{xi_:.2f} {by0:.2f}Q{xi_:.2f} {by0 + 0.7 * hh_:.2f} {xo_:.2f} {by1:.2f}",
                              '⎜': f"M{xi_:.2f} {by0:.2f}L{xi_:.2f} {by1:.2f}", '⎟': f"M{xi_:.2f} {by0:.2f}L{xi_:.2f} {by1:.2f}"}[w['t']]
                        u['lines'].append({'d': d_, 'stroke': '#000000', 'sw': 0.75, '_late': 1})
                        continue
                    if _old_alev_ and abs(dy) < 0.01 and w['t'] == '√' and w['s'] >= 14:
                        bx0, by0, bx1, by1 = (tp(m, *chars[0]['bbox'][:2])[0] - ox, tp(m, *chars[0]['bbox'][:2])[1] - oy,
                                              tp(m, *chars[0]['bbox'][2:])[0] - ox, tp(m, *chars[0]['bbox'][2:])[1] - oy)
                        hw_, hh_ = bx1 - bx0, by1 - by0   # a big Symbol-font root (20 pt): our symbol font draws it small and
                        u['lines'].append({'d': f"M{bx0:.2f} {by0 + 0.62 * hh_:.2f}L{bx0 + 0.28 * hw_:.2f} {by0 + 0.55 * hh_:.2f}"   # low -
                                                f"L{bx0 + 0.55 * hw_:.2f} {by1:.2f}L{bx1 - 0.6:.2f} {by0 - 0.11 * hh_:.2f}",          # drawn
                                           'stroke': '#000000', 'sw': 0.7, '_late': 1})   # as the printed sign, up to its overline
                        continue
                    u['text'].append(w)
    stack = []
    import layout as _lay
    _pre05_ = _lay._chem_pre05(page)
    import subjects as _sj_
    _alev_ = _sj_.is_alevel(_sj_.path_syl(page.parent.name) or "")
    for dr in page.get_drawings(extended=True):
        lvl = dr.get('level', 0)
        while stack and stack[-1][0] >= lvl:
            stack.pop()
        if dr['type'] == 'clip':
            sc = dr.get('scissor')
            if sc is not None:
                stack.append((lvl, (fitz.Rect(sc).quad * m).rect))
            continue
        if dr['type'] == 'group':
            continue
        scissor = None
        for _, sc in stack:
            scissor = sc if scissor is None else scissor & sc
        r = (dr['rect'].quad * m).rect
        if scissor is not None:
            if (r & scissor).is_empty and r.width > .01 and r.height > .01:
                continue
        tol = 2.0 if docname == 'ms' else 1.2         # mark-scheme rows end up to 1.5 pt above their table rule
        cl = clip + (-tol, -tol, tol, tol)
        if not (r.intersects(cl) or (r.width < .01 and clip.x0 <= r.x0 <= clip.x1 and r.y1 > clip.y0 and r.y0 < clip.y1)
                or (r.height < .01 and clip.y0 <= r.y0 <= clip.y1 and r.x1 > clip.x0 and r.x0 < clip.x1)):
            continue
        if in_fig(r):
            continue
        fill, stroke = hexcol(dr.get('fill')), hexcol(dr.get('color'))
        # faint background watermark (2026 mark schemes tile a 5 % logo pattern over every page): not content
        if (dr.get('fill_opacity') if dr.get('fill_opacity') is not None else 1) < 0.3: fill = None
        if (dr.get('stroke_opacity') if dr.get('stroke_opacity') is not None else 1) < 0.3: stroke = None
        if dr['type'] == 'f': stroke = None
        if dr['type'] == 's': fill = None
        if fill is None and stroke is None:
            continue
        if _pre05_ and any(it[0] == 'l' and abs(it[1].x - it[2].x) < 3 and min(it[1].x, it[2].x) > 480
                           and abs(it[1].y - it[2].y) > 0.6 * page.rect.height for it in dr['items']):
            its_ = [it for it in dr['items'] if not (it[0] == 'l' and abs(it[1].x - it[2].x) < 3 and min(it[1].x, it[2].x) > 480
                                                      and abs(it[1].y - it[2].y) > 0.6 * page.rect.height)]
            if not its_:                  # (C8) the examiner rule sharing a path with a scheme's arrow (2002 ON 02 q1): not
                continue                  # content - the arrow stays
            dr = dict(dr, items=its_)
        if docname == 'qp' and OPT.ALEV_OLD and any(it[0] == 'l' and min(it[1].x, it[2].x) > 527 for it in dr['items']):
            # (A6 r76 653, 2007 ON 05) mark boxes drawn in the same path as a table (clean.strip_examiner_boxes cannot take
            # them without the table): their short lines right of the examiner rule (x 530) are not content
            its_ = [it for it in dr['items'] if not (it[0] == 'l' and min(it[1].x, it[2].x) > 527
                                                      and max(abs(it[1].x - it[2].x), abs(it[1].y - it[2].y)) < 33)]
            if not its_:
                continue
            dr = dict(dr, items=its_)
        cbox = clip + (-tol, -tol, tol, tol)
        if scissor is not None:
            cbox = cbox & (scissor + (-.5, -.5, .5, .5))
            if cbox.is_empty:
                continue
        d = drawing_d(dr, m, cbox, ox, oy, maths=MATHS, open_cut=_pre05_ and dr['type'] == 's')   # table rules on the piece's edge belong to it; clipped like the PDF
        if not d:
            continue
        rec = {'d': d}
        if fill: rec['fill'] = fill
        if dr.get('even_odd'): rec['eo'] = 1
        if stroke:
            rec['stroke'] = stroke; rec['sw'] = round(dr.get('width') or 1, 2)
            if _pre05_ and rec['sw'] < 0.4:
                rec['sw'] = 0.5           # (C8 round 63) hairlines (width 0.03: the equilibrium arrows) printed as thin lines
            mm = re.match(r'\[([^\]]*)\]', dr.get('dashes') or '')
            if mm and mm.group(1).strip():
                rec['dash'] = mm.group(1).strip()
            if _alev_ and dr.get('lineCap') and max(dr['lineCap'] if isinstance(dr['lineCap'], (list, tuple)) else [dr['lineCap']]) == 1:
                rec['cap'] = 1            # 9702 (Dhruv r64): dotted graph grids ('[.05 .5]' + round caps) were near invisible
        u['lines'].append(rec)
    if _old_alev_:                                  # (drawn over the formula's white box, not under it)
        u['lines'] = [l for l in u['lines'] if not l.get('_late')] + [{k: v for k, v in l.items() if k != '_late'}
                                                                       for l in u['lines'] if l.get('_late')]
    # pictures that are not part of a figure crop (a photo or sketch inside a mark-scheme cell): 300 dpi PNG
    rects_ = []
    for k, info in enumerate(page.get_image_info()):
        r = (fitz.Rect(info['bbox']).quad * m).rect & clip
        if r.is_empty or r.width < (4 if MATHS and r.height >= 20 else 8) or r.height < 8 or not inside(r) or in_fig(r):
            #   (maths: a Venn letter pasted as a narrow image, 5-7 pt wide: 2020 ON 33 q8(b) lost R I O A T F C N, round 37)
            continue
        if (OPT.ALEV_OLD or re.search(r'[/\\]9702[/\\]200[2-6]-', str(doc.name or ''))) and docname == 'qp' and any(
                ((fitz.Rect(i2['bbox']).quad * m).rect & b_).get_area() > 4 for b_ in boxes for i2 in page.get_image_info()
                if abs(i2['bbox'][0] - info['bbox'][0]) < 0.6 and abs(i2['bbox'][2] - info['bbox'][2]) < 0.6):
            continue                          # (A7 r84, 2003 ON 04) a figure's picture is printed as a column of tiles that run
            #                                   past its crop (clipped away): every tile of that column is the figure's, drawn
            #                                   there - not a picture of the text it lies under
        if MATHS and info.get('width', 99) * info.get('height', 99) <= 16:
            continue                          # a 2x2 px mask stretched under a formula line (2022 ON 43 q5(c), M2 reasons):
            #                                   no picture - it made the cell a picture and broke the formula
        rects_.append(r)
    merged_ = True                                # pictures that touch side by side are ONE picture (Dhruv, round 20: 2026 MJ 31 q7(a)(ii))
    while merged_:
        merged_ = False
        for i_ in range(len(rects_)):
            for j_ in range(i_ + 1, len(rects_)):
                a_, b_ = rects_[i_], rects_[j_]
                if min(a_.width, b_.width) >= 50 and min(a_.height, b_.height) >= 40 and \
                        min(a_.y1, b_.y1) - max(a_.y0, b_.y0) > 0.6 * min(a_.height, b_.height) and \
                        max(a_.x0, b_.x0) - min(a_.x1, b_.x1) < 4:   # (not the small pieces of one drawing, 2025 ON 43 q7)
                    rects_[i_] = a_ | b_; del rects_[j_]; merged_ = True; break
            if merged_:
                break
    for r in rects_:
        if docname == 'ms':                   # a picture filling its table cell: keep it off the cell's rules (2016 MJ 41 q10)
            r = fitz.Rect(r.x0, r.y0 + (1.5 if r.y0 <= clip.y0 + 1 else 0), r.x1, r.y1 - (1.5 if r.y1 >= clip.y1 - 1 else 0))
        name = f"img_{docname}{pno + 1}_{int(r.x0)}_{int(r.y0)}.png"
        pix = (_notext(doc, pno) if MATHS else page).get_pixmap(clip=r, dpi=300)
        # (maths: the picture is rendered WITHOUT the page's text - a clipped image's box covers words we keep as text,
        #  and they were drawn twice = looked bold, 2025 ON 61 q4 / 51 q4, M1 round 32)
        if docname == 'ms':                   # white paper is transparent, so our lines stay visible around the picture
            from PIL import Image as _I
            im_ = _I.frombytes('RGB', (pix.width, pix.height), pix.samples)
            import subjects as _sj_s
            if _sj_s.is_alevel(_sj_s.path_syl(doc.name) or ''):
                im_ = _clean_scan(im_) or im_          # (r67) a scanned picture: white paper, no shadows
            im_ = im_.convert('RGBA')
            px = [(rr, gg, bb, 0 if rr > 245 and gg > 245 and bb > 245 else 255) for rr, gg, bb, aa in im_.getdata()]
            im_.putdata(px); im_.save(os.path.join(store, 'figures', name))
        else:
            pix.save(os.path.join(store, 'figures', name))
        if _is_chem_doc(doc):                     # chemistry: a faint pasted picture drawn again by hand (Dhruv round 41:
            rd_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chem_redraw',   # 'redraw properly', pattern 297)
                               f"{'_'.join(os.path.normpath(store).split(os.sep)[-2:]).replace('-', '').replace('_p', '_')}_{name[:-4]}.svg")
            rd_ = rd_.replace(os.sep + os.path.basename(rd_), os.sep + '0620_' + os.path.basename(rd_))
            if os.path.exists(rd_):
                import shutil
                name = name[:-4] + '.svg'
                shutil.copy(rd_, os.path.join(store, 'figures', name))
        u.setdefault('images', []).append({'file': name, 'x': round(r.x0 - ox, 2), 'y': round(r.y0 - oy, 2),
                                            'w': round(r.width, 2), 'h': round(r.height, 2)})
    if MATHS or _is_chem_doc(doc):                # 2014 maths: dotted answer lines are rows of tiny pictures: dots as text
        #   (chemistry 2005 too: 3 x 1 pt pictures, Dhruv round 41 'dots are missing', ERROR_PATTERNS 291)
        tiny = sorted(((fitz.Rect(i['bbox']).quad * m).rect for i in page.get_image_info()
                       if i['bbox'][2] - i['bbox'][0] < 5 and i['bbox'][3] - i['bbox'][1] < 3), key=lambda r: (round(r.y1), r.x0))
        runs_ = []
        for r in tiny:
            if not inside(r) or in_fig(r):
                continue
            if runs_ and abs(runs_[-1][-1].y1 - r.y1) < 0.6 and r.x0 - runs_[-1][-1].x1 < 2:
                runs_[-1].append(r)
            else:
                runs_.append([r])
        for rn in runs_:
            if len(rn) < 5:
                continue
            x0_, x1_, yb = rn[0].x0, rn[-1].x1, max(r.y1 for r in rn)
            n_ = max(1, int((x1_ - x0_) / 2.75))
            u['text'].append({'t': '.' * n_, 'x': round(x0_ - ox, 2), 'y': round(yb - oy, 2), 'w': round(x1_ - x0_, 2),
                              's': 11.0, 'f': 'serif'})
    if MATHS and docname == 'ms':                 # dotted table rules printed as runs of 1 pt wide pictures (2024 MJ 53 q4(a),
        thin = sorted(((fitz.Rect(i['bbox']).quad * m).rect for i in page.get_image_info()    # M1): a dotted line of ours
                       if (i['bbox'][2] - i['bbox'][0] < 1.6 and i['bbox'][3] - i['bbox'][1] >= 3)
                       or (i['bbox'][3] - i['bbox'][1] < 1.6 and i['bbox'][2] - i['bbox'][0] >= 3)), key=lambda r: (r.x0, r.y0))
        vr_ = {}
        for r in thin:
            if r.is_empty or not inside(r) or in_fig(r) or not r.intersects(clip):
                continue
            vert = r.width < r.height
            key = (vert, round(r.x0 if vert else r.y0))
            lst = vr_.setdefault(key, [])
            if lst and (r.y0 - lst[-1][0].y1 < 1.5 if vert else r.x0 - lst[-1][0].x1 < 1.5):
                lst[-1] = (lst[-1][0] | r, lst[-1][1] + 1)
            else:
                lst.append((fitz.Rect(r), 1))
        for (vert, _), lst in vr_.items():
            for r, n_pc in lst:
                if max(r.width, r.height) < 4 or n_pc < 2:      # (one long thin picture is a solid rule, 2014 MJ 31)
                    continue
                cx, cy = (r.x0 + r.x1) / 2 - ox, (r.y0 + r.y1) / 2 - oy
                d_ = (f'M{cx:.2f} {r.y0 - oy:.2f}L{cx:.2f} {r.y1 - oy:.2f}' if vert else f'M{r.x0 - ox:.2f} {cy:.2f}L{r.x1 - ox:.2f} {cy:.2f}')
                u['lines'].append({'d': d_, 'stroke': '#000000', 'sw': 0.75, 'dash': '1 1.5'})
    # shapes filled with a tiled picture (hatched circles = protons, 2019 ON 41 q9): the tiles cannot be placed, so each such
    # small filled shape is kept as a picture of itself (ring + hatching), drawn over its outline
    if any(i['bbox'][2] - i['bbox'][0] < 8 and i['bbox'][3] - i['bbox'][1] < 8 for i in page.get_image_info()):
        for dr in page.get_drawings():
            r = (fitz.Rect(dr['rect']).quad * m).rect
            if dr.get('type') in ('f', 'fs') and len(dr.get('items') or []) >= 40 and 5 < r.width < 40 and 5 < r.height < 40 \
                    and not (r & clip).is_empty and inside(r) and not in_fig(r):
                r = r + (-0.6, -0.6, 0.6, 0.6)
                name = f"img_{docname}{pno + 1}_{int(r.x0)}_{int(r.y0)}.png"
                page.get_pixmap(clip=r, dpi=300).save(os.path.join(store, 'figures', name))
                u.setdefault('images', []).append({'file': name, 'x': round(r.x0 - ox, 2), 'y': round(r.y0 - oy, 2),
                                                    'w': round(r.width, 2), 'h': round(r.height, 2)})
    # glyphs the text layer cannot read (colour-emoji ticks, 2025 FM 42 q6(a)(iv): Segoe UI Emoji maps them to a space,
    # so they were lost): every drawn glyph whose character reads as a space is kept as a picture of itself
    seen_ = set()
    # (only on pages that use an emoji font, read once per page: reading every glyph of every page took 3 GB, 2013 MJ 11)
    key_ = (id(doc), pno)
    if key_ not in _TRACE:
        _TRACE[key_] = page.get_texttrace() if any('emoji' in f[3].lower() for f in page.get_fonts()) else []
    for tr in _TRACE[key_]:
        if not any(ch[0] == 32 and ch[1] > 3 for ch in tr['chars']) or 'emoji' not in tr['font'].lower():
            continue
        r = (fitz.Rect(tr['bbox']).quad * m).rect
        if r.width < 3 or r.height < 3 or (r & clip).is_empty or not inside(r) or in_fig(r):
            continue
        k_ = (round(r.x0), round(r.y0))
        if k_ in seen_:
            continue
        seen_.add(k_)
        r = r + (-0.5, -0.5, 0.5, 0.5)
        name = f"emo_{docname}{pno + 1}_{int(r.x0)}_{int(r.y0)}.png"
        pix = page.get_pixmap(clip=r, dpi=300)
        from PIL import Image as _I
        im_ = _I.frombytes('RGB', (pix.width, pix.height), pix.samples).convert('RGBA')
        ink_ = [(rr, gg, bb) for rr, gg, bb, aa in im_.getdata() if not (rr > 200 and gg > 200 and bb > 200)]
        if ink_:
            ar, ag, ab = (sum(p_[i] for p_ in ink_) / len(ink_) for i in range(3))
            if ag > ar + 40 and ag > ab + 40:        # a green tick emoji (2025 FM 42 q6): drawn as a real ✓ in its colour (round 20)
                sz = round(min(r.height, 14.0), 2)
                tw_ = symbol_width('✔', sz)
                u['text'].append({'t': '✔', 'x': round((r.x0 + r.x1) / 2 - tw_ / 2 - ox, 2), 'y': round((r.y0 + r.y1) / 2 + 0.36 * sz - oy, 2),
                                  'w': round(tw_, 2), 's': sz, 'f': 'symbol', 'b': 1, 'c': '#%02x%02x%02x' % (int(ar), int(ag), int(ab))})
                continue
        im_.putdata([(rr, gg, bb, 0 if rr > 245 and gg > 245 and bb > 245 else 255) for rr, gg, bb, aa in im_.getdata()])
        im_.save(os.path.join(store, 'figures', name))
        u.setdefault('images', []).append({'file': name, 'x': round(r.x0 - ox, 2), 'y': round(r.y0 - oy, 2),
                                            'w': round(r.width, 2), 'h': round(r.height, 2)})
    for f in figs:
        b = fitz.Rect(f['source']['box'])
        if inside(b):
            u['figs'].append({'id': f['id'], 'x': round(b.x0 - ox, 2), 'y': round(b.y0 - oy, 2)})
    for e in drawn_txt:
        for t_ in e['tokens']:
            u['text'].append(dict(t_, x=round(t_['x'] - ox, 2), y=round(t_['y'] - oy, 2)))
    for b_, name_ in chem_pics:                   # chemistry: a displayed formula drawn in a mark-scheme cell = ONE picture (vector)
        u.setdefault('images', []).append({'file': name_, 'x': round(b_.x0 - ox, 2), 'y': round(b_.y0 - oy, 2),
                                           'w': round(b_.width, 2), 'h': round(b_.height, 2), 'structure': 1})
    # roles the sheet builder uses
    for i, t in enumerate(u['text']):
        if docname == 'qp' and re.fullmatch(r'\d{1,2}', t['t']) and t['x'] + ox < 60 and t.get('b'):
            t['role'] = 'qnum'
        if t['t'].startswith('[Total') or (i and u['text'][i - 1].get('role') == 'total' and re.fullmatch(r'\d+\]', t['t'])):
            t['role'] = 'total'
        if docname == 'ms' and t['x'] < 70 and re.match(r'^\d{1,2}(\(|$)', t['t']):
            t['role'] = 'mslabel'
    yr0_ = re.search(r'/(\d{4})-[A-Z]{2}/', doc.name or '')
    if _is_chem_doc(doc) and yr0_ and int(yr0_.group(1)) < 2016:   # an ion's charge printed as a small en dash ('SO3–'): a
        for t in u['text']:               # real minus, raised to the superscript line (Dhruv r60, 2013 ON 33 4(b): it read as a
            #                               hyphen). Old layouts only: in the 2016+ MS table it moved words (2026 MJ 43 q3)
            if t['t'] in ('–', '-') and t.get('s', 11) < 8 and any(
                    o is not t and o.get('s', 11) >= 9.5 and 0 < o['y'] - t['y'] < 6 and 0 <= t['x'] - (o['x'] + o['w']) <= 12
                    and re.search(r'[A-Z]', o['t']) for o in u['text']):
                t['t'] = '−'; t['y'] = round(t['y'] - 1.0, 2)
    if docname == 'qp' and re.search(r'[/\\]9702[/\\]200[2-6]-', str(doc.name or '')):
        for t in u['text']:               # (A7 r82, 2003 ON 03 'T' + 'o') a 1-2 letter word printed 9 pt, 2-4.5 pt under the
            if 8.5 <= t.get('s', 11) <= 9.6 and len(t['t']) <= 2 and any(   # word it touches, is its subscript: our script size
                    o is not t and o.get('s', 11) >= 10.5 and -0.5 <= t['x'] - (o['x'] + o['w']) <= 2.0
                    and 1.5 <= t['y'] - o['y'] <= 4.5 for o in u['text']):   # (it showed as a big misplaced letter)
                t['s'] = 7.7; t['w'] = round(t['w'] * 7.7 / 9.0, 2)
        for t in u['text']:               # (A7 r82, 2003 MJ 05 q2 'gamma looks different') a Greek letter on a text line in the
            if len(t['t']) == 1 and '\u0391' <= t['t'] <= '\u03c9':   # Symbol font: the line's size and our font, like alpha
                ln_ = [o for o in u['text'] if o is not t and abs(o['y'] - t['y']) < 0.8 and o.get('s', 11) >= 10]
                if ln_ and t.get('s', 11) < 10 and t.get('s', 11) >= 8.5:
                    s0_ = max(o['s'] for o in ln_)
                    t['w'] = round(t['w'] * s0_ / t['s'], 2); t['s'] = s0_
                if t.get('f') == 'symbol':
                    t['f'] = 'sans'
    if not u['glyphs']:
        del u['glyphs']
    ctx = ctx or {}
    caps = [c for c in ctx.get('captions', []) if c['page'] == pno + 1]
    V5.tag_unit(u, ox, oy, ctx.get('qnum', 0), caps, ctx.get('path', ''), docname, ctx.get('first', False), ctx.get('ms_label'))
    if docname == 'qp':
        bands = V5.answer_bands(u, {f['id']: f['size_pt'] for f in figs})
        if bands:
            u['answer'] = bands
    if OPT.ALEV_OLD or re.search(r'[/\\]9702[/\\]200[2-6]-', str(doc.name or '')):   # (A7 r84, 2003 ON 04 q4 '1.5 k\x00'): code 0 after a unit
        for t in u['text']:                # prefix is the ohm sign (the PDF's font has no glyph for it: printed 'k,')
            if '\x00' in t['t'] and re.search(r'(?:^|[\d\s])[kM]\x00', t['t']):
                t['t'] = re.sub(r'(?<=[kM])\x00', 'Ω', t['t'])
            elif t['t'].startswith('\x00'):
                pv_ = [o for o in u['text'] if o is not t and abs(o['y'] - t['y']) < 1 and -0.5 <= t['x'] - (o['x'] + o['w']) <= 6.5
                       and o['t'] in ('k', 'M')]
                if pv_:                    # (the words after it move right by the sign's width)
                    dw_ = round(0.77 * t.get('s', 11), 2)
                    for o in u['text']:
                        if abs(o['y'] - t['y']) < 1 and o['x'] > t['x'] + 0.5:
                            o['x'] = round(o['x'] + dw_, 2)
                    pv_[0]['t'] += 'Ω' + t['t'][1:]; pv_[0]['w'] = round(t['x'] + t['w'] - pv_[0]['x'] + dw_, 2); t['t'] = ''
        u['text'] = [t for t in u['text'] if t['t']]
    if (OPT.ALEV_OLD or re.search(r'[/\\]9702[/\\]200[2-6]-', str(doc.name or ''))) and any(re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', t['t']) for t in u['text']):
        u['text'] = [dict(t, t=re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', t['t'])) for t in u['text']]   # (blank codes, _blank_cc)
        u['text'] = [t for t in u['text'] if t['t']]
    right = max([t['x'] + t['w'] for t in u['text'] if not t.get('dir')] + [u['w']])
    if right > u['w']:                     # text running past the cut's edge: widen the piece to hold it
        u['w'] = round(right + 1, 2)
    if docname == 'qp' and re.search(r'[/\\]9702[/\\]200[2-6]-', str(doc.name or '')):
        u['text'] = [t for t in u['text'] if not (re.fullmatch(r'9702/\d{1,2}/[A-Z]/[A-Z]{1,2}\d\d', t['t']) and t.get('s', 11) < 8)]
        #   (A7 r84) the page footer '9702/4/O/N03' (6 pt, 2003) inside the piece's box: it was printed after 4(b)(i)'s [4]
    low_ = max([t['y'] + 0.3 * t.get('s', 11) for t in u['text'] if re.fullmatch(r'\[\d{1,2}\]', t['t'])] + [0])
    if docname == 'qp' and _sj_c_.is_alevel(_sj_c_.path_syl(doc.name) or '') and low_ > u['h']:
        u['h'] = round(low_ + 1, 2)        # (A7 r84, 2003 ON 06 q6) a '[4]' level with the footer: the piece holds it
        u['src']['box'][3] = round(u['src']['box'][1] + u['h'], 2)
    return u


# ---------------------------------------------------------------- figures
FOREIGN = []                                   # words of a neighbouring figure inside the last fit_crop box
SIBLINGS = []                                  # the other figures' boxes on the page (same question), set by build


_NOTEXT = {}


def _notext(doc, pno):
    """The page with its text removed (cached): pictures in a unit are rendered from it, so words we keep as text are
    never baked into a picture as well (M1 round 32)."""
    key = (id(doc), pno)
    if key not in _NOTEXT:
        if len(_NOTEXT) > 4:
            _NOTEXT.clear()
        nd = fitz.open()
        nd.insert_pdf(doc, from_page=pno, to_page=pno)
        pg = nd[0]
        for b_ in pg.get_text('rawdict')['blocks']:
            for l_ in b_.get('lines', []):
                for s_ in l_['spans']:
                    pg.add_redact_annot(fitz.Rect(s_['bbox']))
        try:
            pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                                text=fitz.PDF_REDACT_TEXT_REMOVE)
        except Exception:                 # (M4) a page of ~30 000 image tiles: MuPDF 'Cannot create unique resource name'
            nd = fitz.open()              # and the whole paper's store build failed (2015 ON 23, 2016 MJ 42, 2017 ON 21):
            nd.insert_pdf(doc, from_page=pno, to_page=pno)    # the text objects cut out of the page's content instead
            pg = nd[0]
            for x_ in pg.get_contents():
                nd.update_stream(x_, re.sub(rb'(?s)(?<![A-Za-z])BT(?![A-Za-z]).*?(?<![A-Za-z])ET(?![A-Za-z])', b'',
                                            nd.xref_stream(x_)))
        _NOTEXT[key] = (nd, pg)
    return _NOTEXT[key][1]


FIT_SLANT = True      # maths: a slanted stroke crossing the crop's edge is taken in (pattern 237)
FIT_HEAD = True       # maths: column headings above a tree / table-like diagram are part of it (pattern 238)


def _bond_end(pg, l, b):
    """Chemistry: ink runs from the atom letter l towards the crop b at the letter's mid-height (a bond; pixels, because
    some bonds are not reported by get_drawings - 2025 ON 23 q37). An option letter 'C' beside a chain has a gap."""
    ym = (l.y0 + l.y1) / 2
    x0, x1 = (l.x1 + 0.5, l.x1 + 6) if l.x1 <= b.x0 else (l.x0 - 6, l.x0 - 0.5)
    pix = pg.get_pixmap(dpi=288, clip=fitz.Rect(x0, ym - 6, x1, ym + 6), colorspace=fitz.csGRAY)
    cols = [min(pix.samples[r * pix.stride + c] for r in range(pix.height)) for c in range(pix.width)]
    return bool(cols) and sum(1 for v in cols if v < 128) >= 0.5 * len(cols)


FIT_CUTLINE = True   # maths: trim a sentence the crop edge cuts through (pattern 363)
FIT_M4 = {'dots', 'num'}   # M4 rules (pattern 324): tree answer slots, number labels - a flag so fig_blast can toggle it
FIT_AXIS = True     # chemistry: axis titles with a unit under a grid are labels (423) - a flag so fig_blast can toggle it


def fit_crop(pg, b, max_grow=50.0, maths=False, chem=False):
    """Mend a figure crop that cuts through ink or a label (review rounds: 80% of 'crop cut' flags were real).
    1. a drawing crossing an edge is taken in (at most max_grow pt per side);
    2. short label lines half inside or just outside (axis label 'day of the month', a row of axis numbers,
       'liquid density = 3.1 g/cm3', 'diagram 1') are taken in, never a caption 'Fig. 1.1', a part '(a) ...' or a question line;
    3. last word: a question sentence half inside, or fully inside above/below the drawing, is cut off."""
    from checks import cut_edges
    from layout import page_bounds, visible_lines, tight_ink
    from extract import split_captions
    from extract import clipped_drawings
    _cd = clipped_drawings(pg) if maths else None
    GD_ = (lambda: _cd) if maths else pg.get_drawings   # maths: boxes cut to their clip path (hatching, pattern 248)
    t, bt = page_bounds(pg)
    lines = [x for x in (tight_ink(pg, fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1'])) for l in split_captions(pg, visible_lines(pg, t, bt))) if x]
    ws = pg.get_text('words')
    words_of = lambda l: [w for w in ws if l.contains(fitz.Point((w[0] + w[2]) / 2, (w[1] + w[3]) / 2))]
    NUM_ = re.compile(r'[\d.,\u2212-]+')
    def numeric(lw):
        return bool(lw) and sum(1 for w in lw if NUM_.fullmatch(w[4])) >= 0.7 * len(lw)
    body_x0 = min([l.x0 for l in lines] + [pg.rect.width])
    REALW = re.compile(r"[A-Za-z][A-Za-z'\u2019-]{2,}[.,:;?]?")
    def sentence(lw, l=None):
        # a line of the question's text: real words, and it starts at the text column's left margin (2017 ON 33 q7:
        # 'direction of travel of the water wave' is a label inside the drawing; 'R O Y _ B _ V' is no sentence at all)
        real = [w for w in lw if REALW.fullmatch(w[4])]
        if maths and lw and (re.fullmatch(r'\(([a-z]|[ivx]{1,4})\)', lw[0][4]) and len(real) >= 1
                             or len(real) >= 3 and lw[-1][4][-1:] in '.?:'):
            return True           # maths: part lines are indented under their label ('(ii) Sketch the model ...', round 28)
        real = [w for w in lw if REALW.fullmatch(w[4])]
        if chem and lw and (lw[0][4] in ('●', '•') or (lw[0][4] == 'Experiment' and len(lw) <= 3)
                            or FIT_MARK_LINE and (re.match(r'\[(?:Total:|\d)', lw[0][4]) or re.fullmatch(r'\d+\]', lw[-1][4]))
                            or (FIT_SENT_DOT and chem == 'dia' and len(lw) >= 3 and lw[-1][4][-1:] in '.?:' and lw[0][4][:1].isupper())):   # 'Name ester X.' / 'On the diagram:' (2020 MJ 32 q7d, 380)
            return True           # chemistry practical: '● Use a 25 cm3 ...' and its 'Experiment 1' heading (C2b 355)
        long_ = len(real) >= 5 or (len(real) >= 3 and lw and lw[-1][4][-1:] in '.?:')
        at_margin = l is None or l.x0 <= body_x0 + 25
        if chem and len(real) >= 6 and lw and lw[-1][4][-1:] in '.?':
            return True           # (C5 r60 check, 2013 MJ 21 q7a) a sentence of the question indented under its '(a)': text
        return (not numeric(lw) and long_ and at_margin) or (l is not None and (continues(l) or bulleted(l)))
    def bulleted(l):
        # a bullet-list item of the question ('•  metre ruler.', 2023 ON 51 q4): text, however short
        return any(w[4] in ('•', '\u2022') and abs((w[1] + w[3]) / 2 - (l.y0 + l.y1) / 2) < 4 and 0 < l.x0 - w[2] < 40
                   for w in pg.get_text('words'))
    def continues(l):
        # the last line of a wrapped question sentence ('pattern.', 'provided.': 2019 MJ 31 q11, 2019 ON 41 q9):
        # directly under a long text line that starts at or left of it
        for o in lines:
            if o is not l and o.y0 < l.y0 - 3 and l.y0 - o.y1 < 5 and o.x0 <= l.x0 + 3 and o.x1 > l.x0 + 20:
                ow = [w for w in words_of(o) if REALW.fullmatch(w[4])]
                if len(ow) >= 5 and not numeric(words_of(o)):
                    return True
        return False
    def bad_label(lw, l=None):
        txt = ' '.join(w[4] for w in lw)
        return (not lw or sentence(lw, None) or (l is not None and continues(l)) or re.match(r'(Fig|Table)\.?\s', txt + ' ') or re.search(r'\b(Fig|Table)\.', txt)
                or re.match(r'^\(?([a-h]|[ivx]{1,4})\)|^[•\u2022]', txt) or re.fullmatch(r'\[\d+\]|\d{1,2}', txt.strip())
                or re.search(r'\.{4,}|…|\[\d+\]', txt))             # an answer line '..........[1]'
    caps = [l for l in lines if re.match(r'(Fig|Table)\.?\s*\d', ' '.join(w[4] for w in words_of(l)))]
    def _centred_under(l, b_):                         # (436) an x title sits centred under the graph's own ink
        ink_ = [d_['rect'] for d_ in GD_() if b_.contains(d_['rect']) and d_['rect'].width < 0.9 * pg.rect.width]
        if not ink_:
            return False
        x0_, x1_ = min(r_.x0 for r_ in ink_), max(r_.x1 for r_ in ink_)
        return abs((l.x0 + l.x1) / 2 - (x0_ + x1_) / 2) < 0.15 * (x1_ - x0_)
    b0 = fitz.Rect(b)
    drw = [d_['rect'] for d_ in GD_()]
    vr_ = []                                           # chemistry: vertical rules (path pieces too) outside the original crop
    if chem:
        for d_ in pg.get_drawings():
            for it_ in d_['items']:
                if it_[0] == 'l' and abs(it_[1].x - it_[2].x) < 0.6 and 8 < abs(it_[1].y - it_[2].y) < 300:   # (not the examiner column)
                    R_ = fitz.Rect(it_[1].x - 0.3, min(it_[1].y, it_[2].y), it_[1].x + 0.3, max(it_[1].y, it_[2].y))
                    if not R_.intersects(b0):
                        vr_.append(R_)
    def in_rules_(l):                                  # a text line in a cell: a rule left and right of it at its height
        my_ = (l.y0 + l.y1) / 2
        if sum(1 for r_ in vr_ if r_.y0 <= my_ <= r_.y1 and l.x0 + 2 < r_.x0 < l.x1 - 2) >= 2:
            return True                                # (a row of cells read as one line: 'time/minutes 0 1 2 ...', 2012 MJ 21 q5)
        if len({round(r_.x0) for r_ in vr_ if r_.y0 <= my_ <= r_.y1}) < 3:
            return False                               # (a table has >= 3 column rules; a box / a balance has 2: 2013 ON 31 q4)
        return any(r_.y0 <= my_ <= r_.y1 and r_.x1 <= l.x0 + 1 for r_ in vr_) and any(r_.y0 <= my_ <= r_.y1 and r_.x0 >= l.x1 - 1 for r_ in vr_)
    half_in_ = lambda l: (l & b0).get_area() > 0.15 * max(l.get_area(), 1)
    D = None
    if maths:                                          # the drawing's own ink (lines have empty boxes: widened)
        for r_ in drw:
            r_ = fitz.Rect(r_.x0 - 0.3, r_.y0 - 0.3, r_.x1 + 0.3, r_.y1 + 0.3)
            if b0.intersects(r_) and r_.width < 0.9 * pg.rect.width:
                D = fitz.Rect(r_) if D is None else D | r_
    def ok(nb):
        if nb.width - b0.width > 2 * max_grow or nb.height - b0.height > 2 * max_grow:
            return False
        return not any(c.y0 >= (b0.y0 + b0.y1) / 2 and nb.y1 > max(b0.y1, c.y1 + 1) and c.x0 < nb.x1 and c.x1 > nb.x0
                       and not any(r.y0 < c.y0 and r.y1 > c.y1 + 3 and (r.x1 < c.x0 - 2 or r.x0 > c.x1 + 2) and r.intersects(nb)
                                   and r.width < 0.9 * pg.rect.width for r in drw)
                       for c in caps)                    # never grow past the figure's caption (unless the drawing itself goes
                                                         # on beside and below it: 2021 ON 63 q1 magnified scale)
    flow_keep = set()
    for _ in range(3):
        changed = False
        if maths and cut_edges(pg, b):                 # maths: a pasted picture crossing an edge is taken in whole (the
            for i_ in pg.get_image_info():             # rider's head above the scooter, 2024 FM 62 q8, M1)
                r = fitz.Rect(i_['bbox'])
                if r.intersects(b) and not b.contains(r) and r.width < 0.6 * pg.rect.width and r.height < 250 \
                        and (r & b).get_area() > 0.3 * r.get_area():
                    nb = b | r
                    if ok(nb):
                        b = nb; changed = True
        slant_ = maths and FIT_SLANT and any(                     # (the pixel test misses a SLANTED stroke: its ink above and
            d_['rect'].intersects(b) and not b.contains(d_['rect']) and d_['rect'].width < 0.9 * pg.rect.width        # below the edge
            and d_['rect'].width > 12 and d_['rect'].height > 12 and d_['rect'].height < 120 and d_['type'] == 's'   # sits at other x:
            and (d_['rect'].y0 < b.y0 - 1 < d_['rect'].y1 or d_['rect'].y0 < b.y1 + 1 < d_['rect'].y1)               # a tree's branch,
            for d_ in GD_())                            # 2022 FM 42 q10, round 34)
        if cut_edges(pg, b) or slant_:
            for d in GD_():
                r = d['rect']
                if chem and r.width < 0.5 and 4 <= r.height <= 60 and r.y0 < b0.y1 - 1 < r.y1 and b0.x0 < r.x0 < b0.x1:   # a straight line has an EMPTY box: intersects() is never true
                    r = fitz.Rect(r.x0 - 0.3, r.y0 - 0.3, r.x1 + 0.3, r.y1 + 0.3)   # (short box sides under the crop, 2019 FM 32 q7(d), 391;
                    #   never long table rules: 2005 MJ 05 tables grew)
                if r.width > 0.9 * pg.rect.width or not r.intersects(b) or b.contains(r):
                    continue
                if maths and not (r + (-0.5, -0.5, 0.5, 0.5)).intersects(b0) and (r.width < 1.5 or r.height < 1.5):
                    continue          # maths: only drawings crossing the ORIGINAL edge - no chain into a table (2019 ON 62 q3)
                nb = b | r
                if chem and any(nb.contains(l) and not b.intersects(l) and in_rules_(l) for l in lines):
                    continue  # (C5 r60 blast) never grow over a row of a ruled table (a grid of big clipped squares
                    #           reached up into the results table, 2012 MJ 21 q5)
                if ok(nb):
                    b = nb; changed = True
        for l in lines:
            if b.contains(l):
                continue
            lw = words_of(l)
            ov = (l & b).get_area() / max(l.get_area(), 1)
            gap = max(l.y0 - b.y1, b.y0 - l.y1, l.x0 - b.x1, b.x0 - l.x1)
            near = ov > 0.15 or (ov == 0 and 0 <= gap < 14 and l.x0 >= b.x0 - 10 and l.x1 <= b.x1 + 10) or \
                ((maths or chem) and ov <= 0.15 and -3 <= gap < 14 and l.x0 >= b.x0 - 10 and l.x1 <= b.x1 + 10)   # (just touching, M1;
            #   chemistry: the end atom 'H' of a displayed formula overlapping the crop by <= 15 %, ERROR_PATTERNS 285)
            if chem and not near and ov == 0 and 0 <= gap < 22 and l.y0 >= b.y0 - 2 and l.y1 <= b.y1 + 2 and \
                    re.fullmatch(r'(H|O|OH|HO|C|N|Cl|Br|I|F|S)', ' '.join(w[4] for w in lw).strip()) and \
                    _bond_end(pg, l, b):
                near = True   # (a bond must reach the atom: an option letter 'C' beside a chain is no atom, 2024 ON 23 q37)   # chemistry: a lone end atom beside a displayed formula, level with it (2025 ON 23 q37 'H—C',
                #               2025 FM 12 q10 'O—H': the atom became question text far from its bond, ERROR_PATTERNS 315)
            if chem and FIT_AXIS and not near and ov == 0 and lw:
                lt0_ = ' '.join(w[4] for w in lw)
                if re.search(r'\s/\s*\S{1,8}$', lt0_) and 0 <= l.y0 - b.y1 < 34 and l.x0 >= b.x0 - 10 and l.x1 <= b.x1 + 10 \
                        and len(lw) <= 9 and _centred_under(l, b) and not (any(r_.width < 1.6 and r_.y0 - 1 <= (l.y0 + l.y1) / 2 <= r_.y1 + 1 and
                                                      r_.x0 <= l.x0 + 1 and l.x0 - r_.x0 < 80 for r_ in drw) and
                                                  any(r_.width < 1.6 and r_.y0 - 1 <= (l.y0 + l.y1) / 2 <= r_.y1 + 1 and
                                                      r_.x0 >= l.x1 - 1 for r_ in drw)):   # (never a table header cell, 2011 ON 62)
                    near = True   # an x-axis title under a grid printed without numbers (2014 MJ 52 q1; 436)
            if chem and near and not half_in_(l) and in_rules_(l):
                near = False  # (C5 r60 blast, 2012 ON 21 q3) a row of a ruled TABLE above / below the picture is no label:
                #               the crop climbed the table row by row
            half = ov > 0.15
            label_ok = (not sentence(lw, l)) if half else not bad_label(lw, l)
            flow_ = False
            if chem and not label_ok and not half and 0 <= b.y0 - l.y1 < 6 and l.x0 >= b.x0 and l.x1 <= b.x1 \
                    and l.x0 > body_x0 + 60 and abs((l.x0 + l.x1) / 2 - (b.x0 + b.x1) / 2) < 0.15 * b.width \
                    and lw and lw[-1][4].endswith('?') and re.search(r'/(?:19|20)\d\d-', '/' + (pg.parent.name or '').split('/')[-2] + '-') \
                    and int(re.search(r'((?:19|20)\d\d)-', pg.parent.name or '2099-').group(1)) < 2009:
                label_ok = flow_ = True   # (C7 r62, 2007 MJ 01 q27) the first question box of a flowchart, centred on the chart
                flow_keep.add(tuple(round(v_, 1) for v_ in l))
                #                       just above it, away from the text margin: part of the picture
            if maths and re.fullmatch(r'\d{1,2}', ' '.join(w[4] for w in lw).strip()) and l.x0 < 62:
                label_ok = False      # maths: the question number at the margin is never in a diagram (round 29)
            lt_ = ' '.join(w[4] for w in lw)
            if maths and label_ok and D is not None and not b0.contains(l):
                for o in lines:                       # a piece of a stacked formula whose '=' line is outside the drawing
                    ot = ' '.join(w[4] for w in words_of(o))      # ('3x + 2' over '(x + 2)(x - 3)' beside 'f(x) =')
                    if '=' in ot and abs((o.y0 + o.y1) - (l.y0 + l.y1)) < 28 and o.x0 - 60 < l.x1 and l.x0 < o.x1 + 60 \
                            and (o.y0 >= D.y1 - 2 or o.y1 <= D.y0 + 2):
                        label_ok = False
                        break
            if maths and label_ok and not b0.contains(l):
                ym_ = (l.y0 + l.y1) / 2               # a line in a ruled table cell (rules left and right of it) is table
                vr_ = [r_ for r_ in drw if r_.width < 1.6 and r_.y0 - 1 <= ym_ <= r_.y1 + 1]   # text, never a label
                if any(r_.x0 <= l.x0 + 1 for r_ in vr_) and any(r_.x0 >= l.x1 - 1 for r_ in vr_) and \
                        any(l.x0 - r_.x0 < 80 for r_ in vr_ if r_.x0 <= l.x0 + 1):
                    label_ok = False                  # (2019 ON 62 q3: the table header under a diagram was taken in)
            if maths and label_ok and D is not None and (l.y1 <= D.y0 + 2 or l.y0 >= D.y1 - 2) and \
                    ((l.x1 < D.x0 - 14 or l.x0 > D.x1 + 14) or ('=' in lt_ and len(lt_) > 6)) and not re.search(r'NOT|SCALE', lt_):
                label_ok = False      # maths: a line above / below the drawing and off to its side is question text
            if maths and FIT_M4 and not label_ok and near and not half and D is not None:
                dots_ = lambda r_: re.fullmatch(r'[.\u2026 ]{6,}', ' '.join(w[4] for w in ws if fitz.Rect(w[:4]).intersects(r_)))
                if 'dots' in FIT_M4 and dots_(l) and l.x0 >= D.x0 - 10 and l.x1 <= D.x1 + 30 and any(
                        b.contains(o) and dots_(o) for o in lines if o is not l):   # (a dots line's ink box is thinner than its word box)
                    label_ok = True   # an answer slot under the last branch of a tree (the crop holds the other slots):
                    #                   2015 ON 31 q10, 2015 ON 43 q10, 2016 ON 31 q8 lost it (M4, pattern 324)
                elif ('num' in FIT_M4 and re.fullmatch(r'\d{1,2}', lt_.strip()) and l.x0 >= 62 and l.y0 > 60
                      and D.y0 - 14 <= l.y0 and l.y1 <= D.y1 + 2 and l.x0 >= D.x0 - 20 and l.x1 <= D.x1 + 20
                      and not (any(r_.width < 1.6 and r_.y0 - 1 <= (l.y0 + l.y1) / 2 <= r_.y1 + 1 and r_.x0 <= l.x0 + 1 for r_ in drw)
                               and any(r_.width < 1.6 and r_.y0 - 1 <= (l.y0 + l.y1) / 2 <= r_.y1 + 1 and r_.x0 >= l.x1 - 1
                                       for r_ in drw))):          # (never a number in a ruled table cell)
                    label_ok = True   # a number label of the drawing ('1' over a circle of points, '4' beside a box): not
                    #                   the question number, which sits at the margin (2017 MJ 63 q3, 2016 MJ 51 q2; pattern 324)
            if half and re.match(r'(Fig|Table)\.?\s*\d', ' '.join(w[4] for w in lw)):
                label_ok = False
            axis_ = chem and FIT_AXIS and re.search(r'\s/\s*\S{1,8}$', lt_) and not half and (
                len(lw) <= 9 or sum(1 for w in lw if NUM_.fullmatch(w[4])) >= 3)
            # chemistry: an axis title with its unit under a grid ('total volume of water / cm3', 2015 FM 62 q4) or a second axis
            # row '0 10 ... 50 volume of D / cm3' (2015 ON 63 q3) was cut off: > 4 words (ERROR_PATTERNS 423)
            if near and label_ok and (len(lw) <= (7 if maths else 4) or numeric(lw) or half or axis_ or flow_):   # (maths: axis titles
                #                                   'Distance on busy roads (km)' were left out, 2024 FM 62 q8, M1)
                nb = b | l
                if ok(nb):
                    b = nb; changed = True
        if not changed:
            break
    if chem and FIT_AXIS:       # a ROTATED y-axis title just left of a graph ('maximum temperature of solution / °C', 2012 ON 53
        rot_ = sorted(((fitz.Rect(w[:4]), w[4]) for w in ws if (w[3] - w[1]) > 1.8 * (w[2] - w[0]) and len(w[4]) > 1   # q1, 2013 ON
                       or ((w[3] - w[1]) > (w[2] - w[0]) and w[4] in ('/', '°C', 'of'))), key=lambda r_: r_[0].y0)  # 61 q2; C5, 436):
        grp_ = []                                       # rotated words are in no text line (visible_lines)
        for r_, t_ in rot_:
            if grp_ and abs(r_.x0 - grp_[-1][0].x0) < 3 and r_.y0 - grp_[-1][0].y1 < 8:
                grp_[-1] = (grp_[-1][0] | r_, grp_[-1][1] + [t_])
            else:
                grp_.append((fitz.Rect(r_), [t_]))
        for R, tw_ in grp_:                             # (an axis title carries its unit '/ °C'; the 'DO NOT WRITE IN THIS MARGIN'
            if not any(t_.upper() in ('MARGIN', 'WRITE') for t_ in tw_) and R.x0 > 18 and R.height > 30 and 0 <= b.x0 - R.x1 < 24 and R.y0 >= b.y0 - 5 \
                    and R.y1 <= b.y1 + 5 and ok(b | R):   # strip of 2026 papers has none, 2026 MJ 63)
                b = b | R
    if maths and FIT_HEAD:      # two column headings on one baseline just above the drawing ('Wears a sweatshirt' / 'Goes for a
        #                         walk' over a tree diagram) are part of it (2022 FM 42 q10, round 34, pattern 238)
        heads = [l for l in lines if not b.contains(l) and l.y1 <= b.y0 + 1 and b.y0 - l.y1 <= 34 and l.x0 >= b.x0 - 10 and l.x1 <= b.x1 + 10
                 and words_of(l) and len(words_of(l)) <= 6 and not bad_label(words_of(l), l) and not numeric(words_of(l))
                 and not any(r_.x1 >= l.x0 - 30 and r_.x0 <= l.x1 + 30 and r_.y1 >= l.y0 - 2 and r_.y0 <= l.y1 + 2
                             and r_.width < 0.9 * pg.rect.width for r_ in drw)]       # (rules are empty rects: no .intersects)
        #   (a label with a line running out of it is a label of ANOTHER drawing - the points 'B' 'B' on the lines of a diagram
        #    above: 2019 ON 62 q3(a); the headings of a tree and the 'w = 1' over a shape stand clear of ink)
        if heads:
            ymax_ = max(l.y1 for l in heads)
            row_ = [l for l in heads if abs(l.y1 - ymax_) < 3]
            xs_ = sorted(row_, key=lambda l: l.x0)
            if len(row_) >= 2 and all(b2.x0 - a2.x1 >= 40 for a2, b2 in zip(xs_, xs_[1:])):
                gap_ = fitz.Rect(min(l.x0 for l in row_), ymax_ + 0.5, max(l.x1 for l in row_), b.y0 - 0.5)
                if not any(o not in row_ and o.intersects(gap_) for o in lines) and not any(
                        r_.intersects(gap_) and r_.width < 0.9 * pg.rect.width for r_ in drw):
                    nb = b
                    for l in row_:
                        nb = nb | l
                    if ok(nb):
                        b = nb
    def text_bar(r):                                   # a fraction bar inside a text row ('f = uv / (u + v)'): text, not drawing
        return r.height < 1.2 and any(l.y0 - 3 <= r.y0 <= l.y1 + 3 and r.x0 < l.x1 and r.x1 > l.x0 for l in lines)
    ink = [d['rect'] for d in GD_() if d['rect'].intersects(b) and d['rect'].width < 0.9 * pg.rect.width and not text_bar(d['rect'])]
    top, bot = (min(r.y0 for r in ink), max(r.y1 for r in ink)) if ink else (b.y0, b.y1)
    def beside(l):              # maths: printed ink at the line's height, inside the crop, on one side of it with a gap
        from layout import dark_mask, ZOOM as Z_    # (pixels: hatching tiles and clipped images have useless boxes)
        m_ = dark_mask(pg); H_, W_ = m_.shape
        ya, yb = max(0, int((l.y0 + 1) * Z_)), min(H_, int((l.y1 - 1) * Z_))
        if yb <= ya:
            return None
        band_ = m_[ya:yb].copy()
        for w_ in ws:                 # words are no drawing: the line's own '[1]' or symbols at its right end made a question
            if w_[3] > l.y0 and w_[1] < l.y1:   # line 'beside' the drawing (2020 ON 11 q8; M3 reasons, pattern 246)
                band_[:, max(0, int(w_[0] * Z_) - 1):min(W_, int(w_[2] * Z_) + 1)] = False
        def any_ink(xa, xb):
            xa, xb = max(0, int(xa * Z_)), min(W_, int(xb * Z_))
            return xb > xa and band_[:, xa:xb].sum() >= 6
        if any_ink(b.x0, l.x0 - 8) and not any_ink(l.x0 - 6, l.x0 - 1) and l.x0 > b.x0 + 40:
            return 'r'
        if any_ink(l.x1 + 8, b.x1) and not any_ink(l.x1 + 1, l.x1 + 6) and l.x1 < b.x1 - 40:
            return 'l'
        return None
    for c in caps:                                     # nothing under the figure's caption ('Method 1' heading, 2020 MJ 53 q3)
        if c.y0 >= (b.y0 + b.y1) / 2 and c.x0 < b.x1 and c.x1 > b.x0 and c.y1 <= b.y1 + 1 and not any(
                r.y1 > c.y1 + 3 and r.intersects(b) and r.width < 0.9 * pg.rect.width for r in (d_['rect'] for d_ in GD_())):
            # (only when no drawing goes on under the caption: 2021 ON 63 q1 has the magnified scale below 'Fig. 1.1')
            for l in lines:
                if l is not c and l.y0 >= c.y1 - 1 and l.intersects(b):
                    b.y1 = min(b.y1, max(c.y1 + 0.5, l.y0 - 0.5))
    for l in lines:                                    # the rest of a text row whose start lies outside the crop (2019 MJ 62 q4:
        if (l & b).get_area() < 0.15 * max(l.get_area(), 1):   # 'The equation is:' outside, 'f = uv/(u+v)' inside) is text too
            continue
        if not (l.y1 <= top + 1 or l.y0 >= bot - 1):
            continue
        row = any(not o.intersects(b) and min(o.y1, l.y1) - max(o.y0, l.y0) > 0.4 * min(o.height, l.height) and 0 <= b.x0 - o.x1 < 40
                  and len([w for w in words_of(o) if REALW.fullmatch(w[4])]) >= 2 for o in lines)
        if row:
            if (l.y0 + l.y1) / 2 < (top + bot) / 2:
                b.y0 = max(b.y0, l.y1 + 0.5)
            else:
                b.y1 = min(b.y1, l.y0 - 0.5)
    if maths and FIT_CUTLINE and ink:     # a question sentence the crop's edge CUTS THROUGH (most of it outside): its stub
        left_, right_ = min(r.x0 for r in ink), max(r.x1 for r in ink)    # is no label - 'gle is sqrt(3^2+4^2)...'
        for l in lines:                   # under the triangle (2014 ON 63 q2), 'r.' beside a star (2015 ON 62 q2; 363)
            if not l.intersects(b) or b.contains(l) or not (l.x0 < b.x0 - 15 or l.x1 > b.x1 + 15) \
                    or (l & b).get_area() > 0.15 * max(l.get_area(), 1):
                continue                  # (a line more inside is the sentence pass's below)
            if len([w for w in words_of(l) if REALW.fullmatch(w[4])]) < 2:
                continue
            row_ = [o for o in lines if abs(o.y0 - l.y0) < 4 or abs(o.y1 - l.y1) < 4]     # the sentence's row (its formula pieces)
            ry0_, ry1_ = min(o.y0 for o in row_) - 3, max(o.y1 for o in row_) + 3
            only_row = lambda rs: all(ry0_ <= r.y0 and r.y1 <= ry1_ for r in rs)   # (its radical signs are drawings)
            if l.y0 >= bot - 1 or (l.y0 > (top + bot) / 2 and only_row([r for r in ink if r.y1 > l.y0 + 1])):
                nb_ = fitz.Rect(b.x0, b.y0, b.x1, min([b.y1, l.y0 - 0.5] + [r.y0 - 0.5 for r in ink if r.y1 > l.y0 + 1 and r.y0 > top + 2]))
                if not any(o.intersects(nb_) and o.y1 > bot + 1 for o in lines):   # (text left between: a stacked formula
                    b = nb_                                                         # row, the sentence pass's job)
            elif l.y1 <= top + 1 or (l.y1 < (top + bot) / 2 and only_row([r for r in ink if r.y0 < l.y1 - 1])):
                nb_ = fitz.Rect(b.x0, max([b.y0, l.y1 + 0.5] + [r.y1 + 0.5 for r in ink if r.y0 < l.y1 - 1 and r.y1 < bot - 2]), b.x1, b.y1)
                if not any(o.intersects(nb_) and o.y0 < top - 1 for o in lines):    # (2015 MJ 41 q15: the denominator)
                    b = nb_
            elif l.x1 <= left_ + 1:
                b.x0 = max(b.x0, l.x1 + 0.5)
            elif l.x0 >= right_ - 1:
                b.x1 = min(b.x1, l.x0 - 0.5)
    for l in sorted(lines, key=lambda l: l.y0):
        ov = (l & b).get_area() / max(l.get_area(), 1)
        if ov <= 0.15 or not sentence(words_of(l), l) or tuple(round(v_, 1) for v_ in l) in flow_keep:
            continue
        lw_ = sorted(words_of(l), key=lambda w: w[0])
        side_ = beside(l) if maths and ov < 0.85 and not (lw_ and re.fullmatch(r'\((?:[a-h]|[ivx]+)\)', lw_[0][4])) else None
        #   maths: a part's question line ('(iv) On the Venn diagram below, shade the region G'∩B') is never BESIDE the
        #   drawing - its own drawn symbols on the right looked like drawing ink and the crop lost its left half
        #   (2020 MJ 31 q11, 2018 MJ 63 q8; M3 reasons, pattern 246)
        if side_:                                      # (ink of the drawing at the same height, on the other side)
            if side_ == 'r':                     # maths: a sentence BESIDE the drawing (inside its height) is cut off
                b.x1 = min(b.x1, l.x0 - 0.5)           # at the side, never by moving the top or bottom through the drawing
            else:                                      # (2025 ON 51 q4: half the grid was lost, M1)
                b.x0 = max(b.x0, l.x1 + 0.5)
            continue
        if ov < 0.85 or l.y1 <= top + 1 or l.y0 >= bot - 1:
            if (l.y0 + l.y1) / 2 < (top + bot) / 2:
                b.y0 = max(b.y0, l.y1 + 0.5)
            else:
                b.y1 = min(b.y1, l.y0 - 0.5)
    if maths:                   # maths: a question line above / below all of the drawing's ink is never in its picture -
        def rowext(l):          # width of all text pieces on l's baseline (words of a formula come as separate pieces)
            yc = (l.y0 + l.y1) / 2
            row = [o for o in lines if abs((o.y0 + o.y1) / 2 - yc) < 2.5]
            return max(o.x1 for o in row) - min(o.x0 for o in row)
        ink2 = [r for r in ink if not any((r & (l + (-2, -3, 2, 3))).get_area() >= 0.8 * max(r.get_area(), 0.01) or
                                          (r.width < 1.5 or r.height < 1.5) and (l + (-2, -3, 2, 3)).contains(r) or
                                          (r.height < 1.5 and r.width < 160 and any(abs(w[1] - r.y0) < 9 and w[0] < r.x1 + 3 and w[2] > r.x0 - 3
                                                                                   for w in ws) and any(abs(w[3] - r.y0) < 9 and w[0] < r.x1 + 3 and w[2] > r.x0 - 3 for w in ws)
                                           and abs((l.y0 + l.y1) / 2 - r.y0) < 10) or
                                          (rowext(l) > 25 and r.height < 20 and r.width < 20 and min(r.y1, l.y1) - max(r.y0, l.y0) > 0.5 * max(r.height, 0.5)
                                           and max(l.x0 - r.x1, r.x0 - l.x1) < 12) for l in lines)]
        #   (small strokes on a text line - '|...|' bars, roots, fraction bars - belong to that line, not the drawing)
        top2, bot2 = (min(r.y0 for r in ink2), max(r.y1 for r in ink2)) if ink2 else (top, bot)
        #   (root signs and fraction bars of the text line itself are not the drawing: '... shape is 7√3/4.', 2022 ON 63)
        for l in sorted(lines, key=lambda l: l.y0):   # the tail of 'On the Venn diagram, shade A∪B.', a part line '(a) A'∪B'',
            if (l & b).get_area() <= 0.15 * max(l.get_area(), 1) or not (l.y1 <= top2 + 1 or l.y0 >= bot2 - 1):
                continue        # '11 (a) On the ...', the question number, 'f(x) = ... for ...' under a graph (M2 reasons)
            yc_ = (l.y0 + l.y1) / 2
            same_ = sorted((w for w in ws if abs((w[1] + w[3]) / 2 - yc_) < 3), key=lambda w: w[0])
            txt_ = ' '.join(w[4] for w in same_).strip()
            if not txt_ or re.search(r'NOT|SCALE', txt_):
                continue
            run_ = [w for w in same_ if w[0] < l.x1 + 1 and w[2] > l.x0 - 1]   # only the line's OWN words, chained by
            for w in same_:                                              # word gaps (< 12 pt): an axis title and the
                if w not in run_ and any(abs(w[0] - v[2]) < 12 or abs(v[0] - w[2]) < 12 for v in run_):   # mark '[2]',
                    run_.append(w)                                       # or two tree labels, are no running sentence
            for w in reversed(same_):                                    # (2022 MJ 32 q10 lost its x axis, 2023 MJ 32
                if w not in run_ and any(abs(w[0] - v[2]) < 12 or abs(v[0] - w[2]) < 12 for v in run_):   # q11, M2 p3)
                    run_.append(w)
            run_ = [w for w in run_ if not re.fullmatch(r'\[\d+\]', w[4])]
            outside_ = any(w[2] < b.x0 - 1 or w[0] > b.x1 + 1 for w in run_) and len(' '.join(w[4] for w in run_)) > 8
            q_ = (re.match(r'^\(?([a-z]|[ivx]{1,4})\)\s', txt_ + ' ') or (re.match(r'^\d{1,2}(\s+\(|\s*$)', txt_) and same_[0][0] < 62)
                  or ('=' in txt_ and re.search(r'\bfor\b', txt_)) or re.match(r'^[a-z]\s*\(\s*x\s*\)', txt_) or outside_
                  or re.match(r'^[a-z]\s*\(\s*x?\s*\)\s*x?\s*=', txt_)          # 'f ( )x = ...' (italic pieces, 2020 MJ 43 q4)
                  or (len(re.findall(r'\b[a-z]{2,}\b', txt_)) >= 6 and re.search(r'\.\s*(\[\d+\])?\s*$', txt_)))
            #   (... and a full sentence ending in '.': 'On the grid, translate the triangle by the vector (4, -2).' under
            #   the grid, 2020 ON 12 q15; M3 reasons, pattern 249)
            if q_:              # the cut passes the line's OWN strokes too (|..| bars, roots, numerators reach out of
                row_ = [r for r in ink if r not in ink2 and min(r.y1, l.y1 + 6) - max(r.y0, l.y0 - 6) > 0]   # its box)
                ys_ = [o for o in (fitz.Rect(w[:4]) for w in ws) if l.y0 - 14 < (o.y0 + o.y1) / 2 < l.y1 + 14 and o.width < 30
                       and not any(abs((w[1] + w[3]) / 2 - (o.y0 + o.y1) / 2) < 0.5 and w[0] == o.x0 for w in same_)
                       and min(o.x1, max(w[2] for w in same_) + 120) - max(o.x0, min(w[0] for w in same_)) > -4
                       and not (o.y1 <= top2 + 1 and yc_ > (top2 + bot2) / 2) and not (o.y0 >= bot2 - 1 and yc_ < (top2 + bot2) / 2)]
                row_ += ys_     # (the numerator / denominator of the line's fraction is a text piece just above / under it:
                #                  'f(x) = 1/(...)' left its '1' in the crop, 2023 ON 41 q2 / 2024 ON 41 q9, M2 pass 2)
                if yc_ < (top2 + bot2) / 2:
                    b.y0 = max(b.y0, max([l.y1] + [r.y1 for r in row_]) + 0.5)
                else:
                    b.y1 = min(b.y1, min([l.y0] + [r.y0 for r in row_]) - 0.5)
    # side-by-side figures (2022 FM 62 Fig. 2.2 | 2.3, 2022 ON 31 Fig. 7.1 | 7.2): when the crop reaches over the neighbour's
    # drawing, keep only the ink that belongs to OUR caption (ink grouped by touching pieces, each group to the nearest caption)
    below = [c for c in caps if b.y1 - 40 <= c.y0 <= b.y1 + 45 and c.x1 > b.x0 - 150 and c.x0 < b.x1 + 150]
    below = sorted(below, key=lambda c: c.x0)
    side = [o for o in SIBLINGS if (o & b0).get_area() > 0 and min(o.y1, b0.y1) - max(o.y0, b0.y0) > 0.5 * min(o.height, b0.height)
            and abs((o.x0 + o.x1) / 2 - (b0.x0 + b0.x1) / 2) > 60]    # a neighbour figure BESIDE ours whose box overlaps ours
    if side and len(below) >= 2 and any(abs((c2.x0 + c2.x1) / 2 - (c1.x0 + c1.x1) / 2) > 80 for c1, c2 in zip(below, below[1:])):
        own = min(below, key=lambda c: abs((c.x0 + c.x1) / 2 - (b.x0 + b.x1) / 2))
        items = [fitz.Rect(d_['rect']) for d_ in GD_() if d_['rect'].intersects(b) and d_['rect'].width < 0.9 * pg.rect.width]
        items = [r for r in items if (r & b).get_area() > 0 or r.width < 1 or r.height < 1]
        n_draw = len(items)
        items += [fitz.Rect(w[:4]) for w in pg.get_text('words') if fitz.Rect(w[:4]).intersects(b)
                  and not any(fitz.Rect(w[:4]).intersects(c) for c in below)]
        par = list(range(len(items)))
        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]; a = par[a]
            return a
        for a_ in range(len(items)):
            ga = fitz.Rect(items[a_].x0 - 5, items[a_].y0 - 3, items[a_].x1 + 5, items[a_].y1 + 3)   # words of one label stay together
            for c_ in range(a_ + 1, len(items)):
                if ga.intersects(items[c_]):
                    par[find(a_)] = find(c_)
        groups = {}
        for k, r in enumerate(items):
            groups.setdefault(find(k), fitz.Rect(r)).include_rect(r)
        mine_roots = {k for k, g in groups.items() if min(below, key=lambda c: abs((c.x0 + c.x1) / 2 - (g.x0 + g.x1) / 2)) is own}
        mine = [groups[k] for k in mine_roots]
        others = [g for g in groups.values() if g not in mine]
        if mine and others:
            u = fitz.Rect(mine[0])
            for g in mine[1:]:
                u.include_rect(g)
            nb = fitz.Rect(max(b.x0, u.x0 - 2), b.y0, min(b.x1, u.x1 + 2), b.y1)
            if not any((g & nb).get_area() > 0.5 * max(g.get_area(), 1) for g in others) and nb.width > 0.3 * b.width:
                b = nb
                # the neighbour's label words that still reach into our crop ('beaker A with lid' over Fig. 2.2): blanked
                FOREIGN.extend(r for k, r in enumerate(items) if find(k) not in mine_roots and r.intersects(b)
                               and (k >= n_draw or (r & b).get_area() > 4 or (r.width < 1 or r.height < 1)))
    if chem and FIT_EDGE_WORDS:   # chemistry (C2a, ERROR_PATTERNS 345): a word crossing the LEFT / RIGHT edge, level with the
        for w in ws:              # crop, is taken in - end atoms 'H' of displayed formulae cut in half, 'paracetamo|l' of a key
            r = fitz.Rect(w[:4])  # (sideways only: growing down / up pulled the next option row in, 299)
            if b.y0 < (r.y0 + r.y1) / 2 < b.y1 and r.width < 80 and (r.x0 < b.x0 - 0.3 or r.x1 > b.x1 + 0.3) and (r & b).width >= 1.0:
                nb = fitz.Rect(min(b.x0, r.x0 - 0.5), b.y0, max(b.x1, r.x1 + 0.5), b.y1)
                if nb.width - b.width < 20:
                    b = nb
    if chem and FIT_BOND_ENDS:    # chemistry (C2b, ERROR_PATTERNS 354): a vertical bond starting at the TOP / BOTTOM edge is
        segs = []                 # followed to its end, with the atom letter there ('H' under the right carbon, 2022 MJ 21 q35).
        for d_ in pg.get_drawings():  # Line ITEMS, not the drawing's rect: that rect missed the lower line of the same path
            for it in d_['items']:
                if it[0] == 'l' and abs(it[1].x - it[2].x) < 1.6:
                    segs.append(fitz.Rect(min(it[1].x, it[2].x), min(it[1].y, it[2].y), max(it[1].x, it[2].x), max(it[1].y, it[2].y)))
        AT = r'(?:[A-Z][a-z]?\d*){1,3}'
        for r in segs:
            if not (4 <= r.height <= 20) or not (b.x0 < (r.x0 + r.x1) / 2 < b.x1):
                continue
            if b.y1 - 20 < r.y0 < b.y1 + 3 and r.y1 > b.y1 + 1:
                nb = fitz.Rect(b.x0, b.y0, b.x1, r.y1 + 0.5)
                for w in ws:
                    wr = fitz.Rect(w[:4])
                    if re.fullmatch(AT, w[4]) and wr.x0 < r.x1 + 1 and wr.x1 > r.x0 - 1 and -1 <= wr.y0 - r.y1 <= 4:
                        nb.y1 = max(nb.y1, wr.y1 + 0.5)
                if nb.y1 - b.y1 < 30:
                    b = nb
            elif b.y0 - 3 < r.y1 < b.y0 + 20 and r.y0 < b.y0 - 1:
                nb = fitz.Rect(b.x0, r.y0 - 0.5, b.x1, b.y1)
                for w in ws:
                    wr = fitz.Rect(w[:4])
                    if re.fullmatch(AT, w[4]) and wr.x0 < r.x1 + 1 and wr.x1 > r.x0 - 1 and -1 <= r.y0 - wr.y1 <= 4:
                        nb.y0 = min(nb.y0, wr.y0 - 0.5)
                if b.y0 - nb.y0 < 30:
                    b = nb
    return b


FIT_BOND_ENDS = True              # toggle for the blast harness (C2b 354)
FIT_MARK_LINE = True     # chemistry: a '[2]' / '[Total: 8]' mark line is never taken into a picture (C2b 355)
FIT_SENT_DOT = True      # chemistry: a short line ending in '.' under a drawing is question text ('Name ester X.', C2b 356)
FIT_EDGE_WORDS = True             # toggle for the blast harness (C2a 345)
OPT_EDGE_WORDS = True             # the same growth before the MCQ option split (C2a round 47, 349)


def edge_atoms(pg, b):
    """(2020 FM 22 q39 / 2020 MJ 13 q36, pattern 379) b grown over an end atom 'H' WHOLLY outside the box, level with an atom
    just inside it (the bond between them is neither a drawing nor text). Used only as a retry of the MCQ option split."""
    b = fitz.Rect(b)
    ATOM_ = r'(?:[A-Z][a-z]?\d*){1,3}'
    ws_ = [fitz.Rect(w[:4]) for w in pg.get_text('words') if re.fullmatch(ATOM_, w[4])]
    for wr in ws_:
        if not (b.y0 < (wr.y0 + wr.y1) / 2 < b.y1):
            continue
        for ir in ws_:
            if abs((ir.y0 + ir.y1) / 2 - (wr.y0 + wr.y1) / 2) < 2 and b.contains(ir):
                if 0 < b.x0 - wr.x1 <= 18 and 0 <= ir.x0 - b.x0 <= 6 and ir.x0 - wr.x1 <= 25:
                    b = fitz.Rect(wr.x0 - 0.5, b.y0, b.x1, b.y1)
                elif 0 < wr.x0 - b.x1 <= 18 and 0 <= b.x1 - ir.x1 <= 6 and wr.x0 - ir.x1 <= 25:
                    b = fitz.Rect(b.x0, b.y0, wr.x1 + 0.5, b.y1)
    return b


def edge_words(pg, b, atoms_only=False):
    """b grown sideways over words crossing its left / right edge (>= 1 pt inside, centre level with b) - chemistry 345/349.
    atoms_only: only atom symbols / groups ('H', 'OH', 'Cl', 'CH3') - the bank figure box (run.py), where a '?' or a question
    number at the edge belongs to the text."""
    b = fitz.Rect(b)
    for w in pg.get_text('words'):
        if atoms_only and not re.fullmatch(r'(?:[A-Z][a-z]?\d*){1,3}', w[4]):
            continue
        r = fitz.Rect(w[:4])
        if b.y0 < (r.y0 + r.y1) / 2 < b.y1 and r.width < 80 and (r.x0 < b.x0 - 0.3 or r.x1 > b.x1 + 0.3) and (r & b).width >= 1.0:
            nb = fitz.Rect(min(b.x0, r.x0 - 0.5), b.y0, max(b.x1, r.x1 + 0.5), b.y1)
            if nb.width - b.width < 20:
                b = nb
    return b


def merge_contained(figs, qid, store, resave=None):
    """Two captioned figures printed side by side whose crops overlap (one inside the other, 2018 MJ 53 q1 Fig. 1.2 / 1.3),
    or that cannot be cut apart without the other's ink (2022 FM 62 Fig. 2.2 / 2.3, 'clash'):
    keep ONE picture (the larger crop) named after both, e.g. id ..._fig1-2+1-3, caption 'Fig. 1.2 and Fig. 1.3'."""
    out = list(figs)
    for big in sorted(figs, key=lambda f: -f['size_pt'][0] * f['size_pt'][1]):
        if big not in out or not big.get('caption'):
            continue
        B = fitz.Rect(big['source']['box'])
        inner = [f for f in out if f is not big and f.get('caption') and f['source']['page'] == big['source']['page']
                 and ((fitz.Rect(f['source']['box']) & B).get_area() > 0.8 * fitz.Rect(f['source']['box']).get_area()
                      or ((big.get('clash') or f.get('clash')) and (fitz.Rect(f['source']['box']) & B).get_area() > 0))]
        if not inner:
            continue
        group = sorted(inner + [big], key=lambda f: f['id'])
        nums = [g['id'].split('_fig')[-1] for g in group]
        new_id = f"{qid}_fig" + '+'.join(nums)
        ext = os.path.splitext(big['file'])[1]
        os.replace(os.path.join(store, 'figures', big['file']), os.path.join(store, 'figures', new_id + ext))
        for g in inner:
            try:
                os.remove(os.path.join(store, 'figures', g['file']))
            except OSError:
                pass
            out.remove(g)
        U = fitz.Rect(B)
        for g in inner:
            U |= fitz.Rect(g['source']['box'])
        cap = ' and '.join(g['caption'] for g in group)
        if resave and (U.x0 < B.x0 - 0.5 or U.y0 < B.y0 - 0.5 or U.x1 > B.x1 + 0.5 or U.y1 > B.y1 + 0.5):
            os.remove(os.path.join(store, 'figures', new_id + ext))   # one picture over both crops (labels of both)
            lab = resave({'id': new_id, 'page': big['source']['page'], 'bbox': list(U), 'caption': None})
            for k in ('kind', 'size_pt', 'size_mm', 'source', 'file', 'scale_note'):
                if k in lab:
                    big[k] = lab[k]
        big['merged'] = [g['id'] for g in group]
        big.pop('clash', None)
        big['id'] = new_id
        big['file'] = big['file'] if big['file'].startswith(new_id) else new_id + ext
        big['caption'] = cap
    return out


def _chem_trim_prose(pg, b):
    """Chemistry: a figure box that starts with sentences (the MCQ question line '... of 7/3 Li ?' 2026 MJ 12 q3; numbered
    statements '2 Water condenses on a cold surface.' 2015 MJ 11 q1) above its first drawn ink starts below them."""
    m = pg.rotation_matrix
    ink = []
    for d in pg.get_drawings():
        r = (d['rect'].quad * m).rect
        r = fitz.Rect(r.x0 - 0.3, r.y0 - 0.3, r.x1 + 0.3, r.y1 + 0.3)
        letter = d.get('fill') is not None and d['type'] == 'f' and r.width <= 11 and r.height <= 12 and \
            min(r.width, r.height) >= 1.2                      # a letter drawn as an outline ('7/3 Li' in the question line)
        if r.intersects(b) and max(r.width, r.height) > 8 and not letter:
            ink.append(r.y0)
    if not ink:
        return b
    top = min(ink)
    lines = {}
    for w in pg.get_text('words'):
        r = fitz.Rect(w[:4]) * m
        if b.contains(fitz.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)):
            lines.setdefault((w[5], w[6]), []).append((r, w[4]))
    cut, num_ = None, False
    for ws in sorted(lines.values(), key=lambda v: v[0][0].y0):
        y0, y1 = min(r.y0 for r, _ in ws), max(r.y1 for r, _ in ws)
        if y1 > top - 1:
            break
        if all(re.fullmatch(r'\d', t) for _, t in ws):
            num_ = True
            continue                              # the statement NUMBER is its own text line ('1' | 'In Group I, ...', 2018 FM 12 q20)
        if sum(1 for _, t in ws if re.fullmatch(r'[a-z]{2,}[.,;:?]?', t)) >= (2 if num_ else 3):
            cut = y1 + 1                          # (a numbered statement: 2 words do, the rest of it lies outside the box;
            num_ = False                          #  never the '1' '2' numbers over drawn structures)
        elif cut is None:
            break                                 # a label above the drawing (not a sentence): keep the box as it is
    if cut is not None and cut < top:
        return fitz.Rect(b.x0, cut, b.x1, b.y1)
    return b


def save_figure(f, q, meta, qdoc, store):
    b = fitz.Rect(f['bbox'])
    pg = qdoc[f['page'] - 1]
    cap, cap_in, masked, clash = None, False, False, False
    if not f.get('mask'):
        FOREIGN.clear()
        import subjects
        mx_ = subjects.subject(meta['syllabus'])['maths_text']
        if subjects.is_chem(meta['syllabus']) and '_opt' not in f['id']:
            b_ = _chem_trim_prose(pg, b)          # question sentences above the drawn table are text, not picture (300)
            if b_ != b:                           # (the layout reads the figure's own box: keep it in step, round 42)
                b = b_; f = dict(f, bbox=list(b), svg=None)
        if (subjects.is_chem(meta['syllabus']) and ('_opt' in f['id'] or f.get('cell'))) \
                or (subjects.is_alevel(meta['syllabus']) and '_opt' in f['id']):   # (+ a structure cut to its table cell; 9702 486)
            nb = fitz.Rect(b)     # chemistry MCQ option pictures: diagram_options cut them exactly; growing pulled the NEXT
        else:                     # option's atoms in, row after row (2026 MJ 23 q36, ERROR_PATTERNS 299)
            nb = fit_crop(pg, b, maths=mx_, chem=subjects.is_chem(meta['syllabus']) and ('dia' if '_diagram' in f['id'] else True))
        if mx_:                 # maths: a crop never grows into a sibling figure of the same page (the lower 'Step 2' grid
            for g_ in q.get('figures', []):        # took the upper grid's x axis, 2023 MJ 63 q3, M2 round 34)
                G = fitz.Rect(g_['bbox'])
                if g_ is f or g_.get('id') == f.get('id') or g_['page'] != f['page'] or G.intersects(b):
                    continue
                if G.y1 <= b.y0 + 1 and nb.y0 < G.y1:
                    nb.y0 = min(b.y0, G.y1 + 1)
                if G.y0 >= b.y1 - 1 and nb.y1 > G.y0:
                    nb.y1 = max(b.y1, G.y0 - 1)
        if f.get('clamp_y1') is not None and nb.y1 > f['clamp_y1']:
            nb.y1 = max(b.y1, f['clamp_y1'])     # 9702 (486c): the drawing above an option row never grows into it
        if nb != b:
            f = dict(f, bbox=list(nb), svg=None); b = nb
        clash = bool(FOREIGN)                     # Dhruv, round 17: no clean cut without the neighbour's ink -> nothing is
                                                  # blanked; the two figures become ONE picture named after both (merge_contained)
    if f.get('mask'):                         # a printed option letter inside the drawing's box: blank it
        pg = V5.without_caption(pg, fitz.Rect(f['mask']))
        qdoc = pg.parent
        f = dict(f, svg=None)
        masked = True
    if f.get('caption'):                      # v5: the figure file holds the drawing only; the caption is layout text
        cap = V5.caption_rects(pg, b, f['caption'])
        if cap is not None:
            nb, ok = V5.drawing_box(pg, b, cap)
            if ok:
                f = dict(f, bbox=list(nb), svg=None)      # a fresh crop: the stored one still holds the caption
                b = nb
            else:                                        # drawing ink shares the caption's row: keep the box, blank only the
                pg = V5.without_caption(pg, cap)         # caption words (temporary copy of the page; graphics untouched)
                qdoc = pg.parent
                f = dict(f, svg=None)
                masked = True
    # raster figure (photo, shaded drawing): any image under it -> 300 dpi PNG of the region (an SVG of a
    # soft-masked image loses parts of its shading in browsers)
    imgs = [fitz.Rect(i['bbox']) for i in pg.get_image_info() if (fitz.Rect(i['bbox']) & b).get_area() > 0.2 * b.get_area()]
    text_all = ' '.join(n.get('text', '') for n in nodes(q))
    fignum = re.search(r'(?:Fig\.?|Table)\s*[\d.]+', f.get('caption') or '')
    measure = bool(fignum and re.search(r'(measure|ruler|protractor)[^.]{0,80}' + re.escape(fignum.group(0)) + r'|'
                                        + re.escape(fignum.group(0)) + r'[^.]{0,40}measure', text_all, re.I))
    pc = V5.caption_prefix(f.get('caption'))
    label = {'id': f['id'], 'kind': 'raster' if imgs else 'vector', 'caption': f.get('caption'),
             'size_pt': [round(b.width, 2), round(b.height, 2)], 'size_mm': [round(b.width * PT2MM, 2), round(b.height * PT2MM, 2)],
             'measure': measure, 'scale_note': scale_note(pg, b),
             'source': {'paper': meta['paper_code'], 'session': f"{meta['session']} {meta['year']}", 'page': f['page'], 'box': [round(v, 2) for v in b]}}
    rd_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alevel_redraw', f['id'] + '.svg')
    if imgs and os.path.exists(rd_):            # (A7 r84, Dhruv: 'redraw the figure with high precision') a blurry printed
        name = f['id'] + '.svg'                 # picture drawn again by hand as a vector figure of the same size
        label['kind'] = 'vector'; label['redrawn'] = True
        svg = open(rd_).read()
        attrs = (f' data-id="{f["id"]}" data-width-mm="{label["size_mm"][0]}" data-height-mm="{label["size_mm"][1]}"'
                 f' data-measure="{str(measure).lower()}" data-source="{label["source"]["paper"]} {label["source"]["session"]} p{f["page"]}"')
        svg = re.sub(r'<svg ', '<svg' + attrs + ' ', svg, count=1)
        svg = re.sub(r'(<svg[^>]*>)', r'\1' + f'<title>{f["id"]}</title><desc>{json.dumps(label)}</desc>', svg, count=1)
        open(os.path.join(store, 'figures', name), 'w').write(svg)
    elif imgs:
        name = f['id'] + '.png'
        pg.get_pixmap(clip=b, dpi=300).save(os.path.join(store, 'figures', name))
    else:
        name = f['id'] + '.svg'
        if f.get('svg'):
            svg = open(os.path.join(paths.ROOT, f['svg']['file'])).read()
        else:                                   # an option drawing cut out of a multiple-choice figure
            from render import region_svg
            svg = region_svg(qdoc, (0 if masked else f['page'] - 1), list(b))
        attrs = (f' data-id="{f["id"]}" data-width-mm="{label["size_mm"][0]}" data-height-mm="{label["size_mm"][1]}"'
                 f' data-measure="{str(measure).lower()}" data-source="{label["source"]["paper"]} {label["source"]["session"]} p{f["page"]}"')
        svg = re.sub(r'<svg ', '<svg' + attrs + ' ', svg, count=1)
        svg = re.sub(r'(<svg[^>]*>)', r'\1' + f'<title>{f["id"]}</title><desc>{json.dumps(label)}</desc>', svg, count=1)
        if re.match(r'9702_200[2-6]', f['id']) and re.search(r'_grid\d*$', f['id']):
            svg = re.sub(r' stroke-dasharray="[.\d]+,[.\d]+"', '', svg)   # (A7 r82, 2004 ON 05 'grid looks faint, redraw it like
            #   the others'): 2004-05 grids are printed in dots - solid lines at the print's widths, as every other grid
        open(os.path.join(store, 'figures', name), 'w').write(svg)
    label['file'] = name
    if clash:
        label['clash'] = True
    if pc:
        label['ref'] = {'kind': pc[0], 'q': pc[1], 'n': pc[2]}
    if (f.get('caption') or '').startswith('Table'):
        label['table_as_picture'] = OPT.table_picture_reason(pg, b) or 'table not recognised as text'
    if masked and cap is not None:
        label['caption_masked'] = True
        label['caption_box'] = [round(v, 2) for v in cap]
    if f.get('mask'):
        label['letter_masked'] = True             # option figure: the printed letter A-D was blanked
    if cap is not None:
        label['_cap'] = [round(v, 2) for v in cap]
    return label


# ---------------------------------------------------------------- build a paper
def row_marks(codes):
    """Marks of a mark-scheme row: its B1/M1/A1/C1 codes; a bare number (the part's total printed in the
    old marks column, or a 2017+ 'Marks' cell) only when there are no codes."""
    coded = [int(m.group(1)) for c in codes for m in [re.fullmatch(r'\(?[ABCM](\d)\)?', c.strip())] if m]
    if coded:
        return sum(coded)
    return sum(int(x) for c in codes for x in re.findall(r'\d+', c)[-1:])
def _grid_drawn_x(svg_path):
    """(A5b r75, 627, 2010 ON 3x 'empty grid should be centre'): the x extent of what a pure grid figure (no words) draws;
    its cut box can hold blank page on one side (2010 ON: 16 pt right of the grid). None when unknown / it has words."""
    try:
        s = open(svg_path).read()
    except OSError:
        return None
    if re.search(r'<text|<use|<image', s):
        return None
    s = re.sub(r'<(clipPath|defs|mask)\b.*?</\1>', '', s, flags=re.S)
    xs = []
    for m in re.finditer(r'<path([^>]*)>', s):
        a = m.group(1)
        d = re.search(r'\bd="([^"]*)"', a)
        if not d or (re.search(r'fill="none"', a) and not re.search(r'stroke="(?!none)', a)):
            continue
        tm = re.search(r'transform="matrix\(([^)]*)\)"', a)
        mt = [float(v) for v in re.split(r'[ ,]+', tm.group(1).strip())] if tm else [1, 0, 0, 1, 0, 0]
        if abs(mt[1]) > 1e-6 or abs(mt[2]) > 1e-6:
            return None
        cmd, nums = None, []
        for t in re.findall(r'[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?', d.group(1)) + ['Z']:
            if t.isalpha():
                if cmd in ('M', 'L', 'C'):
                    xs += [mt[0] * nums[i] + mt[4] for i in range(0, len(nums) - 1, 2)]
                elif cmd == 'H':
                    xs += [mt[0] * x + mt[4] for x in nums]
                elif cmd and cmd not in 'VZ':
                    return None                       # relative / other commands: not a plain grid
                cmd, nums = t, []
            else:
                nums.append(float(t))
    return (min(xs), max(xs)) if xs else None


def _grid_centre(rec, store=None):
    """9702 (Dhruv r66 'make every grid centre'): a graph grid alone in its unit (no words) moves sideways so that it sits in
    the middle of the question's width (the widest unit); its background box moves with it and the unit widens to hold it."""
    from ms_maths import _shift, _bbox
    grids = {f['id']: f for f in rec.get('figures', []) if f.get('kind') == 'graph_grid' or '_grid' in f['id']}
    us = [u for p in rec['parts'] for u in p['layout']]
    if not grids or not us:
        return
    W = max(u['w'] for u in us)
    for u in us:
        gs = [g for g in u.get('figs', []) if g['id'] in grids]
        if len(gs) != 1 or u.get('text'):
            continue
        g = gs[0]
        b = grids[g['id']]['source']['box']
        fw = b[2] - b[0]
        dx = round((W - fw) / 2 - g['x'], 2)
        ext_ = _grid_drawn_x(os.path.join(store, 'figures', g['id'] + '.svg')) if store else None
        if ext_ and ext_[0] > -1 and ext_[1] < fw + 1 and abs((fw - ext_[1]) - ext_[0]) > 6:
            dx = round((W - (ext_[1] - ext_[0])) / 2 - (g['x'] + ext_[0]), 2)   # (627) centre what is drawn, not the cut box
        if fw >= W or abs(dx) < 0.5:
            continue
        keep, moved = [], []
        for i, l in enumerate(u.get('lines', [])):
            bb = _bbox(l['d'])
            if bb and bb[0] >= g['x'] - 6 and bb[2] <= g['x'] + fw + 6:
                l = dict(l, d=_shift(l['d'], dx, 0.0)); moved.append(i)
            keep.append(l)
        u['lines'] = keep
        g['x'] = round(g['x'] + dx, 2)
        u['grid_dx'] = [dx, u['w'], moved]                # verify compares the page with the grid at its printed place
        u['w'] = min(W, max(u['w'], round(g['x'] + fw + 1, 1)))


def _ungrid(u):
    """The unit as printed (a centred graph grid moved back): what verify compares with the page."""
    if not u.get('grid_dx'):
        return u
    from ms_maths import _shift
    dx, w0, moved = u['grid_dx']
    v = dict(u, w=w0, figs=[dict(g, x=round(g['x'] - dx, 2)) for g in u.get('figs', [])],
             lines=[dict(l, d=_shift(l['d'], -dx, 0.0)) if i in moved else l for i, l in enumerate(u.get('lines', []))])
    v.pop('grid_dx')
    return v


def plain(units):
    return ' '.join(w['t'] for u in units for w in u['text'] if w.get('role') not in ('qnum', 'total'))


def build(pid):
    pj = paths.paper_json(pid)      # (race-tolerant: parallel builds rewrite other papers' paper.json, 408)
    meta = json.load(open(pj))
    raw = os.path.join(paths.ROOT, 'raw', meta['syllabus'], f"{meta['year']}-{meta['session']}")
    pv = meta['paper_code'].split('/')[1]
    qdoc = fitz.open(cleaned(os.path.join(raw, f'qp_{pv}.pdf')))
    msp = os.path.join(raw, f'ms_{pv}.pdf')
    mdoc = fitz.open(cleaned(msp)) if os.path.exists(msp) else fitz.open()   # same cleaned copy the cut used
    store = paths.store_dir(pid)
    import subjects
    MATHS_TEXT = subjects.subject(meta['syllabus'])['maths_text']
    import store_text as _stx; _stx.CHEM[0] = subjects.is_chem(meta['syllabus'])     # (control codes are spaces, 357)
    OPT.CHEM_LETTERS = subjects.is_chem(meta['syllabus'])        # (store_options: outlined letters are text, 303)
    OPT.ALEV_OLD = subjects.is_alevel(meta['syllabus']) and 2007 <= int(meta['year']) <= 2009
    OPT.ALEV = subjects.is_alevel(meta['syllabus'])
    V5.MATHS[0] = bool(MATHS_TEXT)
    shutil.rmtree(store, ignore_errors=True)
    for d in ('figures', 'glyphs'):
        os.makedirs(os.path.join(store, d))
    if MATHS_TEXT:                                           # maths: Times bold / italic read from letter widths too
        from store_text import maths_styles
        qstyle, mstyle = maths_styles(qdoc, range(1, len(qdoc))), maths_styles(mdoc, range(1, len(mdoc)))
    else:
        qstyle, mstyle = glyph_styles(qdoc, range(1, len(qdoc))), glyph_styles(mdoc, range(1, len(mdoc)))
    scan = []
    if len(mdoc) and sum(len(pg.get_text().strip()) for pg in mdoc) < 50 * len(mdoc):
        os.makedirs(os.path.join(store, 'ms_pages'))         # no text layer: keep the pages as pictures
        for i, pg in enumerate(mdoc):
            pg.get_pixmap(dpi=150, colorspace=fitz.csGRAY).save(os.path.join(store, 'ms_pages', f'p{i + 1}.png'))
            scan.append(f'ms_pages/p{i + 1}.png')
    cst = {}
    def styles(doc, name, pno, gs):
        if (name, pno) not in cst:
            cst[(name, pno)] = char_styles(doc, pno, gs)
        return cst[(name, pno)]
    for qf in sorted(glob.glob(os.path.join(os.path.dirname(pj), 'q*', '*.json'))):
        q = json.load(open(qf))
        figs, opts, cols = [], None, None
        captions, tables = [], []                   # v5: caption lines (layout words) and the tables' cells
        for f in q.get('figures', []):
            pg, b = qdoc[f['page'] - 1], fitz.Rect(f['bbox'])
            SIBLINGS[:] = [fitz.Rect(o['bbox']) for o in q.get('figures', []) if o is not f and o['page'] == f['page']]
            is_tab = (f.get('caption') or '').startswith('Table')
            if subjects.is_chem(meta['syllabus']):  # question sentences above a drawn table are text: trim BEFORE the
                b_ = _chem_trim_prose(pg, b)         # table test, so the table itself can be text + rules (303)
                if b_ != b:
                    b = b_; f = dict(f, bbox=list(b), svg=None)
            g = OPT.grid(pg, b, table=is_tab)
            tt = None
            if not g and is_tab:                    # no closed grid: a borderless table is text too; a caption-only crop is no figure
                cr0 = V5.caption_rects(pg, b, f['caption'])
                tt = OPT.text_table(pg, b, cr0)
            if tt and not g:
                pc = V5.caption_prefix(f.get('caption'))
                if cr0 is not None and pc:
                    captions.append({'rect': cr0, 'kind': pc[0], 'q': pc[1], 'n': pc[2], 'page': f['page']})
                if tt == 'text' and pc:
                    tables.append({'id': f['id'], 'caption': f['caption'], 'ref': {'kind': pc[0], 'q': pc[1], 'n': pc[2]},
                                   'page': f['page'], 'box': [round(v, 2) for v in b], 'rows': None})
                continue
            if g:                                   # a ruled table: stays text + rules in the layout
                pc = V5.caption_prefix(f.get('caption'))
                if pc:
                    cr = V5.caption_rects(pg, b, f['caption'])
                    if cr is not None:
                        captions.append({'rect': cr, 'kind': pc[0], 'q': pc[1], 'n': pc[2], 'page': f['page']})
                    tables.append({'id': f['id'], 'caption': f['caption'], 'ref': {'kind': pc[0], 'q': pc[1], 'n': pc[2]},
                                   'page': f['page'], 'box': [round(v, 2) for v in g['rect']],
                                   'rows': [[c for c in r] for r in OPT.table_rows(pg, g)]})
                if meta.get('is_mcq') and opts is None:
                    t = OPT.table_options(OPT.table_rows(pg, g)) or OPT.table_options(OPT._row_lines(pg, g, None) or [])
                    if t:
                        cols, opts = t
                continue
            if meta.get('is_mcq') and opts is None:
                ti = OPT.table_inside(pg, b)
                if ti:                              # options table printed inside the drawing's crop
                    t = OPT.table_options(OPT.table_rows(pg, ti[0])) or OPT.table_options(OPT._row_lines(pg, ti[0], None) or [])
                    if t:
                        cols, opts = t
                        f = dict(f, bbox=list(ti[1]), svg=None)
                        figs.append(save_figure(f, q, meta, qdoc, store))
                        continue
            if meta.get('is_mcq') and opts is None and subjects.is_chem(meta['syllabus']) and OPT_EDGE_WORDS:
                b = edge_words(pg, b)               # end atoms sticking out of the crop kept the four options as ONE picture
            got = OPT.diagram_options(pg, b, with_labels=True) if meta.get('is_mcq') and opts is None else None   # (Dhruv r47, 349)
            if not got and meta.get('is_mcq') and opts is None and subjects.is_chem(meta['syllabus']) and OPT_EDGE_WORDS:
                b_ = edge_atoms(pg, b)              # (379) an end atom wholly outside: retry the split; keep the wider box only if it works
                got_ = OPT.diagram_options(pg, b_, with_labels=True) if b_ != b else None
                if got_:
                    got, b = got_, b_
            if not got and meta.get('is_mcq') and opts is None and _sj_c_.is_alevel(meta['syllabus']):
                b_ = OPT.alevel_option_band(pg, b)  # (486) a question fraction above one row of fraction options in the same
                got_ = OPT.diagram_options(pg, b_, with_labels=True, strict=True) if b_ is not None else None   # crop (2024 MJ 12 q19)
                if got_:
                    up_ = fitz.Rect(b.x0, b.y0, b.x1, min(b.y1, b_.y0 - 0.5))   # (486c) the drawing above the option row
                    dr_ = [r for r in OPT._pieces(pg, up_) if not (r.height < 1.6 and r.width > 8)]
                    if dr_:                         # (r67, 2023 MJ 11 q24) not the question sentence under the drawing
                        lo_ = max(r.y1 for r in dr_)
                        ln_ = {}
                        for w in OPT.words(pg):
                            if up_.contains(fitz.Rect(w[:4])) and w[1] > lo_ + 1:
                                ln_.setdefault(round((w[1] + w[3]) / 2), []).append(w)
                        st_ = [k for k, v in ln_.items() if len(v) >= 3 or any(w[4].endswith('?') for w in v)]
                        if st_:
                            up_.y1 = min(min(w[1] for w in ln_[k]) for k in st_) - 1
                    if up_.height > 8 and any(not (r.height < 1.6 and r.width > 8) for r in OPT._pieces(pg, up_)):
                        figs.append(save_figure(dict(f, bbox=list(up_), svg=None, clamp_y1=up_.y1), q, meta, qdoc, store))   # stays a figure
                    if not OPT._pieces(pg, b_):     # plain options ('12 N', '0.75'): editable text, no pictures
                        continue
                    import alevel_tex as _AT        # (Dhruv r67, 2022 ON 13 q06) fractions / roots read as LaTeX: the options
                    tx_ = {k_: _AT.region_tex(pg, fitz.Rect(r_)) for k_, r_ in got_[0].items()}   # are text, not pictures
                    if len(tx_) == 4 and all(tx_.values()):
                        opts = [{'label': k_, 'text': tx_[k_][1], 'tex': tx_[k_][0]} for k_ in OPT.LETTERS]
                        continue
                    got, b = got_, b_
            regions, letters = got if got else (None, {})
            if regions:                             # four option drawings: one figure each, WITHOUT the printed letter A-D
                opts = []                           # (the site shows the letter; Dhruv 2026-11-05)
                for L, r in regions.items():
                    sub = {'id': f"{q['id']}_opt{L}", 'page': f['page'], 'bbox': list(r), 'caption': None,
                           'mask': list(letters[L]) if L in letters and (fitz.Rect(letters[L]) & r).get_area() > 0 else None}
                    figs.append(save_figure(sub, q, meta, qdoc, store))
                    opts.append({'label': L, 'figure': sub['id'], 'text': ''})
                continue
            figs.append(save_figure(f, q, meta, qdoc, store))
        SIBLINGS[:] = []
        figs = merge_contained(figs, q['id'], store, lambda f: save_figure(f, q, meta, qdoc, store))   # Fig. 1.2 printed inside Fig. 1.3's crop: one picture, both names (Dhruv)
        if subjects.is_chem(meta['syllabus']):     # two crops of ONE drawing (extract cut it at a box, fit_crop grew both back: 2018 FM
            drop_ = set()                           # 42 5(d), 2018 ON 43 q6 struct4 / struct5): the one inside the other goes (402)
            for x_ in figs:
                for y_ in figs:
                    if x_ is y_ or id(x_) in drop_ or id(y_) in drop_ or x_.get('caption') or y_.get('caption') \
                            or '_opt' in x_['id'] or '_opt' in y_['id'] or x_['source']['page'] != y_['source']['page']:
                        continue
                    X, Y = fitz.Rect(x_['source']['box']), fitz.Rect(y_['source']['box'])
                    if (X & Y).get_area() >= 0.9 * Y.get_area() and (X.get_area() > Y.get_area() or figs.index(x_) < figs.index(y_)):
                        drop_.add(id(y_))
            grow_ = {}
            for x_ in figs:                         # the kept crop takes the other's ink too (E's CH3 under D+E, 2018 ON 43 q6)
                for y_ in figs:
                    if id(y_) in drop_ and id(x_) not in drop_ and x_ is not y_ and x_['source']['page'] == y_['source']['page'] \
                            and (fitz.Rect(x_['source']['box']) & fitz.Rect(y_['source']['box'])).get_area() >= 0.9 * fitz.Rect(y_['source']['box']).get_area():
                        U = fitz.Rect(grow_.get(id(x_), x_['source']['box'])) | fitz.Rect(y_['source']['box'])
                        grow_[id(x_)] = U
            for k_, x_ in enumerate(figs):
                if id(x_) in grow_ and grow_[id(x_)] != fitz.Rect(x_['source']['box']):
                    figs[k_] = save_figure({'id': x_['id'], 'page': x_['source']['page'], 'bbox': list(grow_[id(x_)]), 'caption': None},
                                           q, meta, qdoc, store)
            for y_ in [f_ for f_ in figs if id(f_) in drop_]:
                try:
                    os.remove(os.path.join(store, 'figures', y_['file']))
                except Exception:
                    pass
            figs = [f_ for f_ in figs if id(f_) not in drop_]
        for lab in figs:                            # the caption line of each figure: layout words, tagged for renumbering
            cr = lab.pop('_cap', None)
            if cr is not None and lab.get('ref'):
                captions.append({'rect': fitz.Rect(cr), 'kind': lab['ref']['kind'], 'q': lab['ref']['q'], 'n': lab['ref']['n'],
                                 'page': lab['source']['page']})
        rec = {'schema': 5, 'id': q['id'],
               'paper': {'syllabus': meta['syllabus'], 'session': f"{meta['year']}-{meta['session']}", 'code': meta['paper_code'],
                         'paper': meta['paper'], 'variant': meta['variant']},
               'number': q['number'], 'type': 'mcq' if meta.get('is_mcq') else 'structured', 'marks': q['marks'],
               'answer': q.get('answer'), 'same_as': [], 'parts': [], 'figures': figs}
        if q.get('option'):                        # 9702 paper 6 (2002-2006): the option this question belongs to (D2)
            rec['option'] = q['option']
        for n in nodes(q):
            path = n.get('path') or str(q['number'])
            lay = []
            for k, s in enumerate(n.get('segments', [])):
                pno = s['page'] - 1
                lay.append(unit(qdoc, pno, fitz.Rect(s['bbox']), [f for f in figs if f['source']['page'] == s['page']],
                                styles(qdoc, 'qp', pno, qstyle), store, 'qp',
                                {'captions': captions, 'qnum': q['number'], 'path': path, 'first': k == 0}))
            ms = []
            for r in n.get('mark_scheme', []):
                ms.append({'label': r['label'], 'codes': r.get('codes', []),
                           'marks': row_marks(r.get('codes', [])),
                           'text': r.get('text', ''),
                           'layout': [unit(mdoc, s['page'] - 1, fitz.Rect(s['bbox']), [], styles(mdoc, 'ms', s['page'] - 1, mstyle), store, 'ms',
                                           {'qnum': q['number'], 'ms_label': r['label']})
                                      for s in r['segments']]})
            parent = re.sub(r'\([^()]*\)$', '', path) if '(' in path else None
            rec['parts'].append({'path': path, 'label': n.get('label'), 'parent': parent, 'marks': n['marks'],
                                 'text': plain(lay), 'layout': lay, 'ms': ms})
        if _sj_c_.is_alevel(meta['syllabus']) and not meta.get('is_mcq'):   # 9702 (Dhruv r66): every graph grid centred
            _grid_centre(rec, store)               # in the question's width (old papers kept the examiner-column gap)
        if meta.get('is_mcq'):
            if opts is None:
                opts = OPT.text_options([u for p in rec['parts'] for u in p['layout']])
            if opts:
                rec['options'] = opts
                if cols:
                    rec['option_columns'] = cols
            else:                                    # letters printed on one drawing (points A-D on a diagram)
                rec['options'] = [{'label': L, 'text': ''} for L in OPT.LETTERS]
                rec['options_on_figure'] = True
                print(f"  {q['id']}: options A-D are marks on a figure", file=sys.stderr)
        if tables:
            rec['tables'] = tables
        if scan:
            rec['ms_scan'] = scan                 # the mark scheme exists only as scanned pages (Nov 2002)
        if not meta.get('is_mcq') and not scan:
            try:                                  # portrait mark scheme in our own frame (docs/MS_TABLE_RULES.md)
                mp = ML.build(rec, store)
                if mp:
                    rec['ms_p'] = {'w': mp['w'], 'h': mp['h'], 'rows': mp['rows'], 'modes': mp['modes'], 'info': mp['info'], 'has_header': mp['has_header'], 'printed_total': mp.get('printed_total'),
                                   'problems': [list(x) for x in mp['problems']]}
            except Exception as e:
                print(f"  {q['id']}: portrait mark scheme failed: {e}", file=sys.stderr)
        if MATHS_TEXT:                            # maths: LaTeX content per part (+ check), the section intro it needs
            import maths_tex
            for p_ in rec.get('parts', []):       # 2014: the full-width rule printed between questions is no content
                for u_ in p_.get('layout', []):   # (round 29: 'no need for horizontal line at the end of que')
                    keep = []
                    for l_ in u_.get('lines', []):
                        from ms_maths import _bbox
                        bb_ = _bbox(l_['d'])
                        if bb_ and bb_[3] - bb_[1] < 1.6 and bb_[2] - bb_[0] > 0.85 * u_['w'] and bb_[1] > u_['h'] - 10:
                            continue
                        keep.append(l_)
                    u_['lines'] = keep
            maths_tex.build_record(rec)
            sec = [k for k, it in enumerate(meta.get('intros', [])) if it['before'] <= q['number']]
            if sec:
                rec['intro'] = sec[-1]
        json.dump(rec, open(os.path.join(store, f"q{q['number']:02d}.json"), 'w'), ensure_ascii=False, separators=(',', ':'))
    if MATHS_TEXT:
        paper_record(meta, qdoc, mdoc, store, styles, qstyle, mstyle)
        import tasks                              # paper 5/6: each task as ONE record (Dhruv round 32)
        tasks.build_paper(store)
    if meta.get('data_sheet'):                    # chemistry: periodic table / qualitative-analysis notes, ONCE per paper
        from render import region_svg             # (CHEM_PLAN D3: never inside a question; the practice-sheet tool may add it)
        import hashlib                            # one file per DIFFERENT sheet (~1 MB each, the same in most papers of an
        ds, shared = [], os.path.join(os.path.dirname(os.path.dirname(store)), 'data_sheets')   # era): keyed by its text
        os.makedirs(shared, exist_ok=True)
        for d_ in meta['data_sheet']:
            txt = ' '.join(qdoc[d_['page'] - 1].get_textbox(fitz.Rect(d_['bbox'])).split())
            txt = re.sub(r'(© UCLES|©\s*Cambridge University Press & Assessment)\s*\d{4}|\d{4}/\d{2}/[A-Z/]+/\d{2}|\d\d_\d{4}_\d\d_\d{4}_[\d.]+', '', txt)
            name = f"{d_['kind']}_{hashlib.sha1(txt.encode()).hexdigest()[:10]}.svg"
            fp = os.path.join(shared, name)
            if not os.path.exists(fp):
                open(fp, 'w').write(region_svg(qdoc, d_['page'] - 1, d_['bbox']))
            ds.append(dict(d_, file='data_sheets/' + name))
        json.dump({'schema': 5, 'id': paths.paper_id(meta), 'paper_type': meta['paper_type'], 'total_marks': meta['total_marks'],
                   'data_sheet': ds}, open(os.path.join(store, 'paper.json'), 'w'), ensure_ascii=False, indent=1)
    # the mark-scheme table header row (Question | Answer | Marks), stored once per paper
    for pno in range(1, len(mdoc)):
        rm = mdoc[pno].rotation_matrix                 # mark-scheme pages are rotated: words in visible coordinates
        words = [tuple(fitz.Rect(w[:4]).quad.__mul__(rm).rect) + (w[4],) for w in mdoc[pno].get_text('words')]
        hw = [w for w in words if w[4] in ('Answer', 'Question')]
        rows = [fitz.Rect(s['bbox']) for qf in glob.glob(os.path.join(os.path.dirname(pj), 'q*', '*.json'))
                for n in nodes(json.load(open(qf))) for r in n.get('mark_scheme', []) for s in r['segments'] if s['page'] == pno + 1]
        if len(hw) >= 2 and rows:
            first = min(rows, key=lambda r: r.y0)
            top = min(w[1] for w in hw) - 5
            if top < first.y0:
                hdr = unit(mdoc, pno, fitz.Rect(first.x0, top, first.x1, first.y0), [], styles(mdoc, 'ms', pno, mstyle), store, 'ms')
                json.dump(hdr, open(os.path.join(store, 'ms_header.json'), 'w'), separators=(',', ':'))
                break
    for qf in glob.glob(os.path.join(store, 'q*.json')):         # the header file exists only now: add the header row
        rec = json.load(open(qf))
        if rec.get('ms_p') and os.path.exists(os.path.join(store, 'ms_header.json')):
            try:                                  # built again now that the header is known: its column count decides
                mp = ML.build(rec, store)         # which rows are inner tables (2021 FM 32 q11)
                if mp:
                    rec['ms_p'] = {'w': mp['w'], 'h': mp['h'], 'rows': mp['rows'], 'modes': mp['modes'], 'info': mp['info'], 'has_header': mp['has_header'], 'printed_total': mp.get('printed_total'),
                                   'problems': [list(x) for x in mp['problems']]}
                    json.dump(rec, open(qf, 'w'), ensure_ascii=False, separators=(',', ':'))
                    continue
            except Exception as e:
                print(f"  {rec['id']}: portrait mark scheme failed: {e}", file=sys.stderr)
        if ML.attach_header(rec, store):
            json.dump(rec, open(qf, 'w'), ensure_ascii=False, separators=(',', ':'))
    size = lambda pat: sum(os.path.getsize(f) for f in glob.glob(os.path.join(store, pat)))
    js = b''.join(open(f, 'rb').read() for f in glob.glob(os.path.join(store, 'q*.json')))
    print(f'{pid}: {len(glob.glob(os.path.join(store, "q*.json")))} question files {size("q*.json") // 1024} KB '
          f'({len(gzip.compress(js)) // 1024} KB gz), figures {len(os.listdir(os.path.join(store, "figures")))} '
          f'{size("figures/*") // 1024} KB, glyphs {len(os.listdir(os.path.join(store, "glyphs")))}')


# ---------------------------------------------------------------- duplicates (same question in two variants)
def paper_record(meta, qdoc, mdoc, store, styles, qstyle, mstyle):
    """Maths: what belongs to the paper, not to a question (ERROR_PATTERNS 65-67) -> store/<paper>/paper.json:
    formula_list (print layout + LaTeX list), intros (investigation / modelling text before its questions: layout + LaTeX),
    communication marks (investigation papers)."""
    import maths_tex
    rec = {'schema': 5, 'id': paths.paper_id(meta), 'paper_type': meta['paper_type'], 'total_marks': meta['total_marks']}
    fl = meta.get('formula_list')
    if fl:
        pno = fl['page'] - 1
        items = maths_tex.formula_list(qdoc[pno].get_text())
        rec['formula_list'] = {'layout': [unit(qdoc, pno, fitz.Rect(fl['bbox']), [], styles(qdoc, 'qp', pno, qstyle), store, 'qp')],
                               'items': items, 'tex_check': 'ok' if items else 'picture: formula line not known'}
    intros = []
    for k_, it in enumerate(meta.get('intros', [])):
        ifigs = []                           # its pictures (extract: intro 'figures'), saved like a question's diagrams
        if it.get('figures'):
            sec_ = it.get('section') or str(k_ + 1)
            iq = {'id': f"{rec['id'].replace('/', '_')}_t{sec_}", 'figures': [], 'parts': [], 'text': ''}
            for n_, f in enumerate(it['figures'], 1):
                f_ = dict(f, id=f"{iq['id']}_diagram{n_}")
                iq['figures'].append(f_)
            for f_ in iq['figures']:
                ifigs.append(save_figure(f_, iq, meta, qdoc, store))
        lay = [unit(qdoc, s['page'] - 1, fitz.Rect(s['bbox']), [f for f in ifigs if f['source']['page'] == s['page']],
                    styles(qdoc, 'qp', s['page'] - 1, qstyle), store, 'qp')
               for s in it['segments']]
        if lay and it['segments']:           # a picture of the intro running on beside the first question (the scooter of
            s = it['segments'][-1]           # 2024 FM 62 B, Dhruv round 33 'cut'): its lower part joins the intro
            pg = qdoc[s['page'] - 1]; b_ = fitz.Rect(s['bbox'])
            dr = [fitz.Rect(d['rect']) for d in pg.get_drawings() if d.get('rect')]
            cl = [r for r in dr if r.y0 < b_.y1 - 1 and r.y1 > b_.y1 + 1 and r.x0 >= b_.x0 - 2 and r.x1 <= b_.x1 + 2]
            if cl:
                box = fitz.Rect(cl[0])
                for r in cl[1:]:
                    box |= r
                for _ in range(4):           # the whole drawing: everything touching it under the edge
                    for r in dr:
                        if r.y0 >= b_.y1 - 2 and r.intersects(fitz.Rect(box.x0 - 2, box.y0, box.x1 + 2, box.y1 + 2)) and r.height < 120:
                            box |= r
                ext = fitz.Rect(box.x0 - 1, b_.y1, box.x1 + 1, box.y1 + 1)
                if 2 < ext.height < 80:
                    u2 = unit(qdoc, s['page'] - 1, ext, [], styles(qdoc, 'qp', s['page'] - 1, qstyle), store, 'qp')
                    u0 = lay[-1]; dx_, dy_ = ext.x0 - b_.x0, ext.y0 - b_.y0
                    import ms_layout
                    for l_ in u2.get('lines', []):
                        u0['lines'].append(dict(l_, d=ms_layout._map_path(l_['d'], lambda x: x + dx_, lambda y: y + dy_)))
                    for t_ in u2.get('text', []):
                        u0['text'].append(dict(t_, x=round(t_['x'] + dx_, 2), y=round(t_['y'] + dy_, 2)))
                    u0['h'] = round(max(u0['h'], dy_ + u2['h']), 2)
        part = {'path': 'intro', 'layout': lay}
        r_ = {'parts': [part]}
        maths_tex.build_record(r_)
        intros.append({'section': it['section'], 'before': it['before'], 'layout': lay, **({'figures': ifigs} if ifigs else {}),
                       **({'content': part['content']} if part.get('content') else {}), 'tex_check': part.get('tex_check')})
    if intros:
        rec['intros'] = intros
    if meta.get('communication'):
        rec['communication'] = [{'marks': c['marks'], 'criteria': c['criteria'], 'text': c['text'],
                                 'layout': [unit(mdoc, s['page'] - 1, fitz.Rect(s['bbox']), [], styles(mdoc, 'ms', s['page'] - 1, mstyle),
                                                 store, 'ms') for s in c['segments']]} for c in meta['communication']]
    json.dump(rec, open(os.path.join(store, 'paper.json'), 'w'), ensure_ascii=False, separators=(',', ':'))


def signature(q):
    words = re.sub(r'\s+', ' ', ' '.join(p['text'] for p in q['parts'])).strip().lower()
    figs = sorted(tuple(round(v) for v in f['size_pt']) for f in q['figures'])
    ms = re.sub(r'\s+', ' ', ' '.join(r['text'] for p in q['parts'] for r in p['ms'])).strip().lower()
    return hashlib.sha1(json.dumps([words, figs, q['marks'], q.get('answer')]).encode()).hexdigest()[:16], \
        hashlib.sha1(ms.encode()).hexdigest()[:16]


def dupes(session, syl='*'):
    """Cambridge prints the same question in several variants of one session (e.g. 2016 May/June 32 = 33).
    Same words, same figure sizes, same marks and same mark-scheme text = the same question: the first
    (lowest id) keeps the content, the others become stubs that point to it (store once, list everywhere).
    When only the question matches but the mark scheme differs, both keep their content and say so."""
    files = sorted(glob.glob(os.path.join(paths.STORE, '*', f'{syl}-*' if syl != '*' else '*', session, 'p*', 'q*.json')))
    by = collections.defaultdict(list)
    for f in files:
        q = json.load(open(f))
        own = q['id']
        if q.get('stub'):                        # already a stub: compare with the copy it points to
            if not q.get('same_as'):
                continue
            q, _ = load(q['same_as'][0])
        sig, ms = signature(q)
        by[sig].append((own, ms, f))
    groups = [v for v in by.values() if len(v) > 1]
    for g in groups:
        g.sort()
        canon = g[0][0]
        same_ms = len({x[1] for x in g}) == 1
        for qid, msig, f in g:
            q = json.load(open(f))
            if q.get('stub'):
                if qid != canon:
                    q['same_as'] = [canon]
                    json.dump(q, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
                    continue
                sys.exit(f'{qid}: canonical copy is a stub, rebuild the session')
            q['same_as'] = [i for i, _, _ in g if i != qid]
            if qid != canon and msig == g[0][1]:
                stub = {k: q[k] for k in ('schema', 'id', 'paper', 'number', 'type', 'marks', 'answer')}
                stub.update({'stub': True, 'same_as': [canon]})
                json.dump(stub, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
                for fg in q.get('figures', []):          # its figures live with the canonical copy
                    fp = os.path.join(os.path.dirname(f), 'figures', fg['file'])
                    if os.path.exists(fp):
                        os.remove(fp)
            else:
                json.dump(q, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
        print('same question:', ' = '.join(x[0] for x in g), '(stored once)' if same_ms else '(mark schemes differ: both kept)')
    import tasks                                 # maths paper 5/6 tasks again, now that duplicates are stubs (a task built
    for d_ in sorted({os.path.dirname(f) for f in files}):   # before held figures that were just removed, M4)
        tasks.build_paper(d_)
    print(f'{session}: {len(files)} questions, {len(groups)} duplicate groups')


# ---------------------------------------------------------------- drawing units
def bands_of(u, view):
    """Answer bands removed in the question-bank view (none in the print view)."""
    return sorted(u.get('answer', []), key=lambda b: b['y0']) if view == 'bank' and not u.get('exact') else []


def _mark_w(txt, t):
    import renumber as RN
    return RN.text_w(txt, t)


def view_height(u, view='print'):
    return round(u['h'] - sum(b['y1'] - b['y0'] for b in bands_of(u, view)), 2)


def unit_svg(u, base, dx=0, dy=0, renumber=None, drop_total=False, figs=None, view='print', plan=None, doc='qp', meta=None):
    """One unit as SVG. view='bank': answer bands removed and the gaps closed (working space, full dotted lines).
    plan: a renumber.make_plan() result (new question number, Fig/Table numbers, part labels)."""
    if u.get('exact'):                     # kept as the exact picture of the printed piece
        return (f'<g transform="translate({dx:.2f} {dy:.2f})"><image href="{base}/glyphs/{u["exact"]}" x="0" y="0" '
                f'width="{u["src"]["box"][2] - u["src"]["box"][0]:.2f}" height="{u["h"]}" preserveAspectRatio="none"/></g>')
    if plan:
        import renumber as RN
        u = RN.apply_plan(u, plan, doc, meta)
    bands = bands_of(u, view)
    def shift(y):                          # how far content at y moves up: the bands above it
        return sum(b['y1'] - b['y0'] for b in bands if b['y1'] <= y + 0.01)
    def hidden(y0, y1=None):
        y1 = y0 if y1 is None else y1
        return any(b['y0'] - 0.01 <= y0 and y1 <= b['y1'] + 0.01 and b['y1'] > b['y0'] for b in bands)
    o = [f'<g transform="translate({dx:.2f} {dy:.2f})">']
    for p in u['lines']:
        bb = V5.path_bbox(p['d']) if bands else None
        if bb and hidden(bb[1], bb[3]):
            continue
        a = [f'd="{p["d"]}"', f'fill="{p.get("fill", "none")}"']
        if p.get('eo'): a.append('fill-rule="evenodd"')
        if p.get('stroke'):
            a += [f'stroke="{p["stroke"]}"', f'stroke-width="{p["sw"]}"']
            if p.get('dash'): a.append(f'stroke-dasharray="{p["dash"]}"')
            if p.get('cap') == 1: a.append('stroke-linecap="round"')     # 9702 only (rec 'cap')
        sh = shift(bb[1]) if bb else 0
        tr = f' transform="translate(0 {-sh:.2f})"' if sh else ''
        o.append(f'<path {" ".join(a)}{tr}/>')
    for im in u.get('images', []):
        o.append(f'<image href="{base}/figures/{im["file"]}" x="{im["x"]}" y="{im["y"] - shift(im["y"]):.2f}" width="{im["w"]}" height="{im["h"]}" preserveAspectRatio="none"/>')
    for g in u.get('glyphs', []):
        o.append(f'<image href="{base}/glyphs/{g["file"]}" x="{g["x"]}" y="{g["y"] - shift(g["y"]):.2f}" width="{g["w"]}" height="{g["h"]}" preserveAspectRatio="none"/>')
    for f in u['figs']:
        fl = figs[f['id']]
        o.append(f'<image href="{base}/figures/{fl["file"]}" x="{f["x"]}" y="{f["y"] - shift(f["y"]):.2f}" width="{fl["size_pt"][0] * f.get("k", 1):.2f}" '
                 f'height="{fl["size_pt"][1] * f.get("k", 1):.2f}" preserveAspectRatio="none"/>')
    for t in u['text']:
        if drop_total and t.get('role') == 'total':
            continue
        txt = t['t']
        if view == 'bank' and t.get('hide'):
            mk = re.search(r'\[\s*\d+\s*\]$', txt)
            if not mk:
                continue
            txt, t = mk.group(0), dict(t, x=round(t['x'] + t['w'] - _mark_w(mk.group(0), t), 2), w=0)   # keep only the mark
        elif view == 'bank' and hidden(t['y'] - t['s'] * 0.8, t['y'] + t['s'] * 0.2):
            continue
        if renumber and t.get('role') == 'qnum':
            txt = renumber
        if renumber and t.get('role') == 'mslabel':
            txt = re.sub(r'^\d+', renumber, t['t'])
        esc = txt.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        y = t['y'] - shift(t['y'])
        fam_ = CSS_FAM[t['f']]
        if t.get('gi') and txt[:1] == 'I' and t['f'] == 'sans':   # (9702 r72) Verdana's serif I ('1/I', 'IR' glued)
            if txt == 'I':
                fam_ = CSS_FAM['serif']
            else:
                esc = f'<tspan font-family="{CSS_FAM["serif"]}">I</tspan>' + esc[1:]
        a = [f'x="{t["x"]}"', f'y="{y:.2f}"', f'font-family="{fam_}"', f'font-size="{t["s"]}"']
        if t.get('b'): a.append('font-weight="bold"')
        if t.get('i'): a.append('font-style="italic"')
        if t.get('c'): a.append(f'fill="{t["c"]}"')
        if len(txt) > 1 and t['w'] > 0 and txt == t['t']:
            a.append(f'textLength="{t["w"]}" lengthAdjust="spacingAndGlyphs"')
        if t.get('dir'):
            a.append(f'transform="rotate({math.degrees(math.atan2(t["dir"][1], t["dir"][0])):.1f} {t["x"]} {y:.2f})"')
        o.append(f'<text {" ".join(a)}>{esc}</text>')
    o.append('</g>')
    return '\n'.join(o)


def load(qid):
    pid = '_'.join(qid.split('_')[:3])
    if re.match(r'^t[A-Z0-9]+$', qid.split('_')[-1]):      # maths paper 5/6: a whole task (tasks.py)
        return json.load(open(os.path.join(paths.store_dir(pid), f"task_{qid.split('_')[-1][1:]}.json"))), paths.store_dir(pid)
    f = os.path.join(paths.store_dir(pid), f"q{int(qid.split('_q')[1]):02d}.json")
    if not os.path.exists(f):
        build(pid)
    return json.load(open(f)), paths.store_dir(pid)


def chosen(q, sel):
    """Selected parts, plus the lead text of their question and parent parts, in print order."""
    if not sel:
        return q['parts']
    want = [f"{q['number']}" + ''.join(f'({x})' for x in s.split('-')) for s in sel]
    keep = [p for p in q['parts'] if any(p['path'] == w or w.startswith(p['path'] + '(') or p['path'].startswith(w + '(') for w in want)]
    return keep


SHOT = """const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + process.argv[2]); await p.waitForTimeout(600);
  await p.pdf({ path: process.argv[3], preferCSSPageSize: true, printBackground: true }); await b.close(); })();"""


def sheet(out_pdf, selections, title='Homework'):
    """Questions in exam layout: every piece at its original position across the page (Cambridge margins)
    and original size, stacked down the page with page breaks only between pieces; original question numbers
    (numbering is a later feature); then the mark-scheme rows of exactly those parts, as printed."""
    W, H = 595.28, 841.89
    TOP, BOT = 52, 790                    # Cambridge pages: content from ~57 pt to ~790 pt
    qpages, cur, y = [], [], TOP + 26     # first page leaves room for the title
    mpages, mcur, my = [], [], 50
    total = 0
    last_hdr = [None]
    out_dir = os.path.dirname(os.path.abspath(out_pdf))
    def flush_q():
        nonlocal cur, y
        qpages.append(cur); cur = []; y = TOP
    for n, sel in enumerate(selections, 1):
        qid, _, ps = sel.partition(':')
        q, store = load(qid)
        if q.get('stub'):                     # a duplicate stored once: use the canonical copy
            q, store = load(q['same_as'][0])
        base = os.path.relpath(store, out_dir)
        figs = {f['id']: f for f in q['figures']}
        parts = chosen(q, [s for s in ps.split(',') if s])
        leaves = [p for p in parts if not any(o['path'].startswith(p['path'] + '(') for o in parts)]
        marks = q['marks'] if not ps else sum(p['marks'] for p in leaves)
        total += marks
        import renumber as RN
        plan = RN.make_plan(q, parts, n, relabel_parts=True)       # v5: questions 1..n, parts relabelled in print order
        has_num = any(t.get('role') == 'qnum' for p in parts for u in p['layout'] for t in u['text'])
        first = True
        src = f"{q['paper']['code']} {q['paper']['session']} Q{q['number']}" + (f" {ps}" if ps else '')
        for p in parts:
            for ui, u in enumerate(p['layout']):
                if y + u['h'] > BOT:
                    flush_q()
                ox = u['src']['box'][0]
                cur.append(unit_svg(u, base, ox, y, drop_total=bool(ps), figs=figs, plan=plan, meta={'path': p['path'], 'first': ui == 0}))
                if first:
                    if not has_num and u['text']:   # stem not selected: print the question's own number where Cambridge does
                        t0 = min(u['text'], key=lambda t: (round(t['y']), t['x']))
                        cur.append(f'<text x="49.6" y="{y + t0["y"]:.2f}" font-family="{CSS_FAM["sans"]}" font-size="{t0["s"]}" font-weight="bold">{n}</text>')
                    cur.append(f'<text x="570" y="{y - 2:.1f}" font-family="{CSS_FAM["sans"]}" font-size="6" fill="#999" text-anchor="end">{src}</text>')
                first = False
                y += u['h']
        if ps and marks > 0:
            if y + 16 > BOT:
                flush_q()
            cur.append(f'<text x="546" y="{y + 11:.1f}" font-family="{CSS_FAM["sans"]}" font-size="11" text-anchor="end">[Total: {marks}]</text>')
            y += 16
        y += 14
        # mark scheme: the rows as printed (original labels), header row at the top of each page
        if q.get('answer'):
            if my + 20 > 560:
                mpages.append(mcur); mcur = []; my = 50
            mcur.append(f'<text x="58" y="{my + 14:.1f}" font-family="{CSS_FAM["sans"]}" font-size="11">{q["paper"]["code"]} {q["paper"]["session"]} '
                        f'Question {n}:  <tspan font-weight="bold">{q["answer"]}</tspan></text>')
            my += 20
            continue
        hpath = os.path.join(store, 'ms_header.json')
        hdr = json.load(open(hpath)) if os.path.exists(hpath) else None
        done_rows = set()
        for p in parts:
            for r in p['ms']:
                for u in r['layout']:
                    key = (u['src']['page'], tuple(u['src']['box']))
                    if key in done_rows:               # one mark-scheme row can belong to several parts: print it once
                        continue
                    done_rows.add(key)
                    if my + u['h'] + (hdr['h'] + 8 if hdr and last_hdr[0] != store else 0) > 560:
                        mpages.append(mcur); mcur = []; my = 50
                    if hdr and (not mcur or last_hdr[0] != store):   # each paper's rows under its own header row
                        if mcur:
                            my += 8
                        mcur.append(unit_svg(hdr, base, hdr['src']['box'][0], my)); my += hdr['h']; last_hdr[0] = store
                    mcur.append(unit_svg(u, base, u['src']['box'][0], my, plan=plan, doc='ms'))
                    my += u['h']
    qpages.append(cur)
    if mcur:
        mpages.append(mcur)
    css = ('@page{size:A4;margin:0}@page land{size:A4 landscape;margin:0}body{margin:0}'
           '.p{width:210mm;height:297mm;break-after:page;overflow:hidden}.l{page:land;width:297mm;height:210mm;break-after:page;overflow:hidden}'
           '.p:last-child,.l:last-child{break-after:auto}')
    html = [f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>']
    np_ = len(qpages)
    for i, pg in enumerate(qpages, 1):
        head = (f'<text x="297.6" y="{TOP + 8}" font-family="{CSS_FAM["sans"]}" font-size="13" font-weight="bold" text-anchor="middle">{title}</text>'
                if i == 1 else '')
        html.append(f'<div class="p"><svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 {W} {H}">{head}'
                    + '\n'.join(pg) + f'<text x="297.6" y="815" font-family="{CSS_FAM["sans"]}" font-size="9" text-anchor="middle">{i}</text></svg></div>')
    for i, pg in enumerate(mpages, 1):
        html.append(f'<div class="l"><svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 {H} {W}">'
                    f'<text x="421" y="32" font-family="{CSS_FAM["sans"]}" font-size="12" font-weight="bold" text-anchor="middle">{title}: mark scheme   (total {total} marks)</text>'
                    + '\n'.join(pg) + f'<text x="421" y="580" font-family="{CSS_FAM["sans"]}" font-size="9" text-anchor="middle">{np_ + i}</text></svg></div>')
    html.append('</body></html>')
    hp = out_pdf[:-4] + '.html'
    open(hp, 'w').write('\n'.join(html))
    os.makedirs(OUT, exist_ok=True)
    js = os.path.join(OUT, '_print.js')
    open(js, 'w').write(SHOT)
    subprocess.run(['node', js, os.path.abspath(hp), os.path.abspath(out_pdf)], check=True, cwd=paths.ROOT)
    print(f'{out_pdf}: {len(qpages)} question pages + {len(mpages)} mark-scheme pages, {total} marks')


# ---------------------------------------------------------------- verification: every unit vs. the original
VSHOT = r"""const { chromium } = require('playwright');
(async () => { const jobs = JSON.parse(require('fs').readFileSync(process.argv[2]));
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 3 });
  for (const [svg, png, w, h] of jobs) { await p.setViewportSize({ width: Math.ceil(w), height: Math.ceil(h) });
    await p.goto('file://' + svg); await p.waitForTimeout(60); await p.screenshot({ path: png, clip: { x: 0, y: 0, width: w, height: h } }); }
  await b.close(); })();"""


_PW = {}


def shoot(jobs):
    """Render SVG files with Chromium at 3x (216 dpi): [svg, png, width, height]."""
    if 'page' not in _PW:
        from playwright.sync_api import sync_playwright
        _PW['pw'] = sync_playwright().start()
        _PW['b'] = _PW['pw'].chromium.launch()
        _PW['page'] = _PW['b'].new_page(device_scale_factor=3)
    pg = _PW['page']
    for svg, png, w, h in jobs:
        pg.set_viewport_size({'width': max(1, math.ceil(w)), 'height': max(1, math.ceil(h))})
        pg.goto('file://' + svg)
        pg.wait_for_timeout(30)
        pg.screenshot(path=png, clip={'x': 0, 'y': 0, 'width': w, 'height': h})


def patch(u, M, docs, store, key):
    """Self-repair: printed ink the layout data does not draw (pattern fills, shadings, unusual PDF
    constructs) is cut out of the page as small exact SVG patches placed over the piece. M = missing-ink
    mask in the verify frame (3 px per pt, origin 1 pt left/above the piece)."""
    import scipy.ndimage as ndi
    from render import region_svg
    lab, n = ndi.label(ndi.binary_dilation(M, iterations=6))
    box = fitz.Rect(u['src']['box'])
    doc = docs[u['src']['doc']]
    added = 0
    for i, sl in enumerate(ndi.find_objects(lab)):
        if sl is None or M[sl].sum() < 30:
            continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        r = fitz.Rect(box.x0 - 1 + x0 / 3 - 1, box.y0 - 1 + y0 / 3 - 1, box.x0 - 1 + x1 / 3 + 1, box.y0 - 1 + y1 / 3 + 1) & box
        if r.is_empty or r.width < 2 or r.height < 2:
            continue
        name = f'patch_{key}_{i}.svg'
        open(os.path.join(store, 'glyphs', name), 'w').write(region_svg(doc, u['src']['page'] - 1, list(r)))
        u.setdefault('glyphs', []).append({'file': name, 'x': round(r.x0 - box.x0, 2), 'y': round(r.y0 - box.y0, 2),
                                           'w': round(r.width, 2), 'h': round(r.height, 2), 'patch': 1})
        added += 1
    return added


def verify(pids, show=12, repair=True):
    """Redraw every unit on its own (Chromium) and compare with the same region of the original page
    (MuPDF, 216 dpi): 'missing' = printed ink with nothing drawn within 1 pt, 'extra' the reverse."""
    rows = []
    for pid in pids:
        store = paths.store_dir(pid)
        if not os.path.isdir(store):
            build(pid)
        pj = paths.paper_json(pid)
        meta = json.load(open(pj))
        raw = os.path.join(paths.ROOT, 'raw', meta['syllabus'], f"{meta['year']}-{meta['session']}")
        pv = meta['paper_code'].split('/')[1]
        docs = {'qp': fitz.open(cleaned(os.path.join(raw, f'qp_{pv}.pdf'))), 'ms': fitz.open(cleaned(os.path.join(raw, f'ms_{pv}.pdf'))) if os.path.exists(os.path.join(raw, f'ms_{pv}.pdf')) else None}
        vdir = os.path.join(OUT, '_verify', pid); shutil.rmtree(vdir, ignore_errors=True); os.makedirs(vdir)
        jobs, meta_rows = [], []
        qdocs = {}
        for qf in sorted(glob.glob(os.path.join(store, 'q*.json'))):
            q = json.load(open(qf))
            if q.get('stub'):
                continue
            qdocs[q['id']] = (qf, q)
            figs = {f['id']: f for f in q['figures']}
            us = [(p['path'], u) for p in q['parts'] for u in p['layout']] + [(r['label'] + ' ms', u) for p in q['parts'] for r in p['ms'] for u in r['layout']]
            for k, (name, u) in enumerate(us):
                key = f"{q['id']}_{k}"
                svg = os.path.join(vdir, key + '.svg')
                M = 3                              # margin, so rules on the piece's edge are inside both renders
                uv = _ungrid(u)                    # (9702: a centred grid is compared at its printed place)
                open(svg, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{uv["w"] + 2 * M}" height="{uv["h"] + 2 * M}" viewBox="{-M} {-M} {uv["w"] + 2 * M} {uv["h"] + 2 * M}">'
                                     f'<rect width="100%" height="100%" fill="#fff"/>' + unit_svg(uv, 'file://' + store, figs=figs) + '</svg>')
                jobs.append([svg, svg[:-4] + '.png', uv['w'] + 2 * M, uv['h'] + 2 * M])
                meta_rows.append((pid, q['id'], name, u, svg[:-4] + '.png', key))
        shoot(jobs)
        patched = set()
        for pid_, qid, name, u, png, key in meta_rows:
            doc = docs[u['src']['doc']]
            page = doc[u['src']['page'] - 1]
            clip = fitz.Rect(u['src']['box']) + (-3, -3, 3, 3)
            pix = page.get_pixmap(matrix=fitz.Matrix(3, 3), clip=clip, colorspace=fitz.csGRAY)   # clip in visible coords
            a = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w)
            b = np.asarray(Image.open(png).convert('L'))          # same scale and origin: pad/crop, never resize
            bb = np.full((pix.h, pix.w), 255, np.uint8)
            hh, ww = min(pix.h, b.shape[0]), min(pix.w, b.shape[1])
            bb[:hh, :ww] = b[:hh, :ww]
            b = bb
            k = 2 * 3                                  # keep the piece plus 1 pt around it (3 pt margin rendered, 3x zoom)
            a, b = a[k:-k or None, k:-k or None], b[k:-k or None, k:-k or None]
            A, B = a < 140, b < 140
            def dil(mk, r=3):
                o = mk.copy()
                for dy_ in range(-r, r + 1):
                    for dx_ in range(-r, r + 1):
                        o |= np.roll(np.roll(mk, dy_, 0), dx_, 1)
                return o
            # the two renderers round sizes differently (up to ~1 px): align the rebuild by the best small shift
            best = None
            for sy in range(-4, 5):
                for sx in range(-4, 5):
                    Bs = np.roll(np.roll(B, sy, 0), sx, 1)
                    sc = int((A ^ Bs).sum())
                    if best is None or sc < best[0]:
                        best = (sc, sy, sx)
            B = np.roll(np.roll(B, best[1], 0), best[2], 1); b = np.roll(np.roll(b, best[1], 0), best[2], 1)
            ink = int(A.sum())
            def opening(mk):                   # drops differences thinner than 3 px (= 1 pt): hairline rules
                er = mk.copy()                 # rendered on different pixel grids, not missing content
                for dy_ in (-1, 0, 1):
                    for dx_ in (-1, 0, 1):
                        er &= np.roll(np.roll(mk, dy_, 0), dx_, 1)
                return dil(er, 1)
            Mmask = opening(A & ~dil(B))
            Mmask[:9] = False; Mmask[-9:] = False     # 1 pt either side of the cut line: neighbouring rows' ascenders
            ink_edge = 0
            Emask = opening(B & ~dil(A)); Emask[:9] = False; Emask[-9:] = False
            miss, extra = int(Mmask.sum()), int(Emask.sum())
            if repair and extra > 0.03 * max(ink, 1) and not u.get('exact'):
                # the layout draws something the page does not show (a clip path it cannot follow): this
                # piece is kept as the exact picture of the page instead; its words stay for search
                from render import region_svg
                name = f'exact_{key}.svg'
                open(os.path.join(store, 'glyphs', name), 'w').write(region_svg(docs[u['src']['doc']], u['src']['page'] - 1, u['src']['box']))
                u['exact'] = name
                patched.add(qid)
            elif repair and miss > 0.01 * max(ink, 1) and not any(g.get('patch') for g in u.get('glyphs', [])):
                if patch(u, Mmask, docs, store, key):     # A (the page) was never shifted: page frame
                    patched.add(qid)
            rows.append({'paper': pid_, 'q': qid, 'unit': name, 'ink': ink, 'missing': round(100 * miss / max(ink, 1), 2),
                         'extra': round(100 * extra / max(ink, 1), 2), 'png': png,
                         'shift': best[1:]})
            if rows[-1]['missing'] + rows[-1]['extra'] > 0.3:     # keep pictures only of the ones worth showing
                rows[-1]['orig'] = (a, b, A, B)
        if patched:                        # save the repaired questions and check this paper again
            for qid in patched:
                qf, q = qdocs[qid]
                json.dump(q, open(qf, 'w'), ensure_ascii=False, separators=(',', ':'))
            rows[:] = [r for r in rows if r['paper'] != pid]
            rows += verify([pid], show=0, repair=False)
            continue
        os.makedirs(paths.STORE_CHECKS, exist_ok=True)
        mine = [r for r in rows if r['paper'] == pid]
        json.dump({'paper': pid, 'units': len(mine),
                   'differ': [{k: r[k] for k in ('q', 'unit', 'missing', 'extra')} for r in mine if r['missing'] > 1 or r['extra'] > 1],
                   'slight': sum(1 for r in mine if .3 < max(r['missing'], r['extra']) <= 1)},
                  open(os.path.join(paths.STORE_CHECKS, pid + '.json'), 'w'), indent=1)
        shutil.rmtree(vdir, ignore_errors=True)
    bad = sorted(rows, key=lambda r: -(r['missing'] + r['extra']))
    print(f'{len(rows)} units checked; worse than 1%: {sum(1 for r in rows if r["missing"] > 1 or r["extra"] > 1)}; '
          f'worse than 0.3%: {sum(1 for r in rows if r["missing"] > .3 or r["extra"] > .3)}')
    for r in bad[:show]:
        print(f"  {r['q']:22s} {r['unit']:14s} ink {r['ink']:6d}  missing {r['missing']:5.2f}%  extra {r['extra']:5.2f}%")
    # side-by-side images of the worst ones
    for i, r in enumerate([r for r in bad if 'orig' in r][:show]):
        a, b, A, B = r['orig']
        vis = np.full(a.shape + (3,), 255, np.uint8); vis[A] = (180, 180, 180)
        def dil(mk, rr=3):
            o = mk.copy()
            for dy_ in range(-rr, rr + 1):
                for dx_ in range(-rr, rr + 1):
                    o |= np.roll(np.roll(mk, dy_, 0), dx_, 1)
            return o
        vis[A & ~dil(B)] = (220, 0, 0); vis[B & ~dil(A)] = (0, 90, 220)
        trio = np.concatenate([np.stack([a] * 3, -1), np.stack([b] * 3, -1), vis], 1).astype(np.uint8)
        Image.fromarray(trio).save(os.path.join(OUT, f'_worst_{i:02d}.png'))
    json.dump([{k: v for k, v in r.items() if k not in ('orig',)} for r in rows], open(os.path.join(OUT, '_verify.json'), 'w'), indent=0)
    return rows


def ids(args):
    """Paper ids from '0625_2024MJ_12', '0625/2024-MJ/12', '2024-MJ/12', or 'ALL'."""
    allp = sorted(paths.paper_id(json.load(open(p))) for p in paths.paper_files())
    out = []
    for x in args:
        if x == 'ALL':
            return allp
        m = re.fullmatch(r'(?:(\d{4})/)?(\d{4})-(\w\w)/(\w+)', x)
        out.append(f"{m.group(1) or '0625'}_{m.group(2)}{m.group(3)}_{m.group(4)}" if m else x)
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] in ('build', 'verify'):
        a = [a[0]] + ids(a[1:])
    if a[0] == 'build':
        for pid in a[1:]:
            build(pid)
    elif a[0] == 'dupes':                # 'dupes 2021-MJ' (every syllabus) or 'dupes 0607/2021-MJ'
        dupes(*reversed(a[1].split('/'))) if '/' in a[1] else dupes(a[1])
    elif a[0] == 'verify':
        verify(a[1:])
    elif a[0] == 'sheet':
        sheet(a[1], a[2:])


# ---------------------------------------------------------------- pictures for the review page
def stacked_svg(units, store, figs, path, gap=6):
    """Write one SVG with the units under each other (each at its own width), as stored = as students get it."""
    y, body = 0, []
    W = max([u['w'] for u in units] + [1])
    prev = None
    for u in units:
        if prev is not None:                  # two pieces printed edge to edge (a table running across parts (a), (b) ...):
            pb, ub = prev['src'], u['src']    # no gap - the table's rules stay whole (round 48, 2015 MJ 51 q2)
            y += 0 if (pb['page'] == ub['page'] and abs(pb['box'][3] - ub['box'][1]) < 0.6) else gap
        body.append(unit_svg(u, 'file://' + store, 0, y, figs=figs)); y += u['h']
        prev = u
    H = max(y, 1)
    open(path, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.2f}" height="{H:.2f}" viewBox="0 0 {W:.2f} {H:.2f}">'
                          f'<rect width="100%" height="100%" fill="#fff"/>' + '\n'.join(body) + '</svg>')
    return path


def review_svgs(qid, tmp):
    """{'q': svg of the question, 'ms': svg of its mark-scheme rows, 'figs': [figure files]} from the store."""
    q, store = load(qid)
    if q.get('stub'):
        q, store = load(q['same_as'][0])
    figs = {f['id']: f for f in q['figures']}
    os.makedirs(tmp, exist_ok=True)
    out = {'q': stacked_svg([u for p in q['parts'] for u in p['layout']], store, figs, os.path.join(tmp, qid + '_q.svg'))}
    ms = q['ms_p']['rows'] if q.get('ms_p') else [u for p in q['parts'] for r in p['ms'] for u in r['layout']]
    if ms:
        out['ms'] = stacked_svg(ms, store, figs, os.path.join(tmp, qid + '_ms.svg'), gap=0 if q.get('ms_p') else 6)
    out['figs'] = [os.path.join(store, 'figures', f['file']) for f in q['figures']]
    out['fig_recs'] = q['figures']
    out['fig_ids'] = [{'id': f['id'], 'caption': f.get('caption')} for f in q['figures']]   # what is stored (the review legend)
    out['options'] = q.get('options', [])
    return out
