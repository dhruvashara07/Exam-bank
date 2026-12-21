"""Page geometry helpers: content area, ink boxes, and label tokens.

All coordinates are PDF points with the origin at the top-left (PyMuPDF convention).
"""
import re
import pymupdf as fitz
import subjects

CONTENT_X0, CONTENT_X1 = 30.0, 570.0      # outside this: margin strips (corner marks are filtered by shape)
QNUM_X = (44.0, 58.0)                     # question numbers
LETTER_X = (64.0, 80.0)                   # (a) (b) ...
ROMAN_X = (84.0, 104.0)                   # (i) (ii) ...
ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x']
LETTERS = 'abcdefghijklmnop'           # (i) after (h) is a letter part; x position tells it from roman (i)

# Symbol-font characters that arrive as private-use code points
SYMBOL_MAP = {0xf0ae: '→', 0xf0ac: '←', 0xf0ad: '↑', 0xf0af: '↓', 0xf0b0: '°', 0xf0b1: '±', 0xf0b4: '×',
              0xf0b8: '÷', 0xf0a3: '≤', 0xf0b3: '≥', 0xf0bb: '≈', 0xf0b9: '≠', 0xf0d6: '√', 0xf0b5: '∝',
              0xf0a5: '∞', 0xf02d: '−', 0xf02b: '+', 0xf03d: '=', 0xf061: 'α', 0xf062: 'β', 0xf067: 'γ',
              0xf064: 'δ', 0xf065: 'ε', 0xf071: 'θ', 0xf06c: 'λ', 0xf06d: 'μ', 0xf070: 'π', 0xf072: 'ρ',
              0xf073: 'σ', 0xf077: 'ω', 0xf057: 'Ω', 0xf044: 'Δ', 0xf046: 'Φ', 0xf053: 'Σ', 0xf0d7: '·',
              0xf0a2: '′', 0xf0c5: '⊕', 0xf0de: '⇒', 0xf0db: '⇔'}


def norm(text):
    return ''.join(SYMBOL_MAP.get(ord(c), c) for c in text)


_BOUNDS = {}


def footer_ink_top(page, line):
    """Top of the printed glyphs of a footer line, measured on the rendered page (its text box starts
    higher than its ink, and the last answer line or a subscript can sit inside that box)."""
    import numpy as np
    sp = [s for s in line['spans'] if s['text'].strip()]
    base = max(s['origin'][1] for s in sp)
    clip = fitz.Rect(sp[0]['bbox'][0], line['bbox'][1] - 4, sp[-1]['bbox'][2], base)
    Z = 4.0
    pix = page.get_pixmap(matrix=fitz.Matrix(Z, Z), clip=clip, colorspace=fitz.csGRAY)
    a = (np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width) < 170).any(1)
    r = len(a) - 1
    while r > 0 and not a[r]:        # the baseline row itself can be blank
        r -= 1
    if not a[r]:
        return min(s['origin'][1] - 0.8 * s['size'] for s in sp)
    while r > 0 and a[r]:            # walk up from the baseline through the footer's own ink
        r -= 1
    top = clip.y0 + (r + 1) / Z
    if top < line['bbox'][1] - 0.5:  # ran into content touching the footer: estimate from the font size
        return max(line['bbox'][1] + 1.0, min(s['origin'][1] - 0.8 * s['size'] for s in sp) + 1.0)
    return top


def _maths_page(page):
    return subjects.is_maths(subjects.path_syl(page.parent.name) or '')


def page_bounds(page):
    """Return (top, bottom) of the question content area on a page."""
    key = (page.parent.name, page.number)
    if key in _BOUNDS:
        return _BOUNDS[key]
    top, bottom = 50.0, page.rect.height - 40
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            t = ''.join(s['text'] for s in l['spans']).strip()
            y0, y1 = l['bbox'][1], l['bbox'][3]
            if y0 > 700 and ('©' in t or 'UCLES' in t or 'Turn over' in t or re.search(r'\d{4}/\d{1,2}/[A-Z]/[A-Z]/\d\d', t)
                             or (re.fullmatch(r'0620/0?\d\s*(?:Nov|Jun|O/N|M/J)\s*/?\s*0?\d{1,4}|0620/0?\d/[A-Z]/?[A-Z]?/?\d\d', t)
                                 and _chem_pre05(page))):   # (C8 round 63) '0620/2 Nov02' at the foot: the strip above it
                #                                             was ink down to the page end - an empty band under the last part
                bottom = min(bottom, footer_ink_top(page, l) - 1.0)
            if t == '.' and y0 > page.rect.height - 70 and l['bbox'][0] < 60 and _chem_pre05(page):
                bottom = min(bottom, y0 - 1.0)          # (C8 round 63) the stray '.' over the 2004 ON 03 footer
            if y0 > 560 and re.match(r'(Permission to reproduce|To avoid the issue of disclosure|Copyright Acknowledgements)', t):
                rules = [d['rect'].y0 for d in page.get_drawings()
                         if d['rect'].width > 300 and d['rect'].height < 2 and y0 - 30 < d['rect'].y0 < y0]
                bottom = min(bottom, min(rules) - 3.0 if rules else y0 - 6.0)   # copyright notice (and its rule) on the last page
            if y0 > 100 and 150 < l['bbox'][0] < 330 and re.fullmatch(
                    r'(Turn over( for (the next )?([Qq]uestion|[Pp]age) ?\d*)?|Question \d+ (is|continues|begins|starts) on '
                    r'(the next (page|side)|the back page|page \d+)|Question continued on (the )?(next|following) (page|side))\.?', ' '.join(t.split())):
                bottom = min(bottom, y0 - 3.0)          # centred notice: 'Turn over', 'Question 10 is on the back page.'
            if y0 > 100 and 150 < l['bbox'][0] < 330 and re.fullmatch(r'Questions? \d+(\([a-z]+\)|\([ivx]+\))*( and \([a-z0-9ivx]+\))* (is|are) printed on (the next page|the back page|page \d+)\.?',
                                                                       ' '.join(t.split())) and _maths_page(page):
                tight_ = [l2['bbox'][3] for b2 in page.get_text('dict')['blocks'] if b2['type'] == 0 for l2 in b2['lines']
                          if y0 - 3.0 < l2['bbox'][3] <= y0 + 3.0 and l2['bbox'][1] < y0 - 5]
                bottom = min(bottom, max([y0 - 3.0] + [v_ + 0.3 for v_ in tight_]))   # maths 2024+: 'Question 11 / 4(b) /
                #   10(c)(i) and (ii) is printed on the next page.' (round 32, M1 check); an answer line '..... [3]' printed
                #   right above it stays in (2021 ON 61 q11: its [3] was cut off - marks 57 of 60, M2 reasons)
            if y0 > 55 and 150 < l['bbox'][0] < 330 and re.fullmatch(r'The (modelling|investigation)( task)? starts on the next page\.?',
                                                                       ' '.join(t.split())) and _maths_page(page):
                bottom = min(bottom, y0 - 3.0)          # maths paper 6 notice before part B
            x0 = l['bbox'][0]
            if y0 < 95 and (150 < x0 < 330 or 90 < x0 < 330 and subjects.is_alevel(subjects.path_syl(page.parent.name) or '')) and ((re.fullmatch(r'(Answer all (the )?questions|Answer both parts A and B|Calculators must not '
                                                       r'be used in this paper)\.?', ' '.join(t.split())) and _maths_page(page)) or (
                    re.fullmatch(r'(Answer all (of )?the questions in the spaces provided|You may not need to use all of the materials '
                                 r'provided|It is recommended that you spend about \d+ minutes on this question)\.?', ' '.join(t.split()))
                    and subjects.is_alevel(subjects.path_syl(page.parent.name) or ''))):   # 9702 rubric line on the first
                #   question page (coverage on every 9702 paper, ALEVEL A0)
                q1_ = [w[1] for w in page.get_text('words') if w[0] < 62 and re.fullmatch(r'\d{1,2}', w[4]) and y0 + 5 < w[1] < y1 + 3]
                top = max(top, min([y1 + 3] + [w_ - 0.5 for w_ in q1_]))   # maths: the instruction line at the top of the
                #   first question page ('Question 1' printed only 13 pt under it: its label was cut off and the paper
                #   had NO questions, 2023 MJ 33, M2 reasons)
            if y0 < 58 and y1 < 72 and re.fullmatch(r'\d{1,2}', t) and 240 < x0 < 360:   # page number (lower when a barcode sits above it)
                top = max(top, y1 + 4)
    if subjects.is_alevel(subjects.path_syl(page.parent.name) or '') and re.search(r'[/\\]200[2-6]-[A-Z]{2}[/\\]qp_0?6\b', page.parent.name or ''):
        ls_ = sorted([l for b in page.get_text('dict')['blocks'] if b['type'] == 0 for l in b['lines']
                      if ''.join(s['text'] for s in l['spans']).strip() and top - 2 <= l['bbox'][1] < bottom
                      and l['bbox'][0] < 500], key=lambda l: l['bbox'][1])        # ('For Examiner's Use' in the margin)
        if ls_ and re.fullmatch(r'Option [A-Z]', ''.join(s['text'] for s in ls_[0]['spans']).strip()) \
                and 150 < ls_[0]['bbox'][0] < 330 and all(s['flags'] & 16 for s in ls_[0]['spans'] if s['text'].strip()):
            hy_ = ls_[0]['bbox'][3]               # (A7, 9702 2002-06 paper 6) 'Option M / Medical Physics' at the top of the
            for l in ls_[1:]:                     # option's first page: a heading, no question's (it was the end of the
                if l['bbox'][1] - hy_ < 30 and 120 < l['bbox'][0] < 330 and all(   # previous option's last question)
                        s['flags'] & 16 for s in l['spans'] if s['text'].strip()):
                    hy_ = l['bbox'][3]
                else:
                    break
            top = max(top, hy_ + 3)
    if len(_BOUNDS) > 4000:
        _BOUNDS.clear()
    _BOUNDS[key] = (top, bottom)
    return top, bottom


def visible_lines(page, top, bottom):
    """Horizontal text lines inside the content area, as dicts."""
    out = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            if abs(l['dir'][1]) > 0.1:
                continue
            spans = [s for s in l['spans'] if s['text'].strip() and s['size'] > 6]
            if any(s['color'] == 0xFFFFFF and re.fullmatch(r'\[\d+\]', s['text'].strip()) for s in spans) and _maths_page(page):
                spans = [s for s in spans if not (s['color'] == 0xFFFFFF and re.fullmatch(r'\[\d+\]', s['text'].strip()))]
                #   maths: a WHITE '[2]' on the first line of a two-line answer prints nothing (2018 ON 31: marks 105 of
                #   96 - the mark was counted twice; M3 reasons, pattern 241)
            if not spans:
                continue
            x0, y0, x1, y1 = l['bbox']
            base = min(s['origin'][1] for s in spans)          # main baseline (subscripts sit lower)
            mark_ = (x0 > 440 and y0 < bottom and re.fullmatch(r'\[\d{1,2}\]', ''.join(s['text'] for s in spans).strip())
                     and subjects.is_alevel(subjects.path_syl(page.parent.name) or ''))
            if (y0 < top - 2 or (y1 > bottom + 2 and base > bottom + 0.5) or x1 < CONTENT_X0 or x0 > CONTENT_X1) and not mark_:
                continue      # (A7, 2003 ON 06 q6) a '[4]' printed level with the footer, right of it, is the part's mark
            if y0 > 760 and re.fullmatch(r'9702/\d{1,2}/[A-Z]/[A-Z]{1,2}\d\d', ''.join(s['text'] for s in spans).strip()):
                continue      # (A7 r84) the footer '9702/4/O/N03' (2003) 2 pt inside the content bottom: it was in 2003 ON 04
                #               4(b)(i) - the bottom stays where it was (a footer bottom cut the pages' last answer spaces)
            if ''.join(s['text'] for s in spans).strip() == '.' and y0 > page.rect.height - 70 and _chem_pre05(page):
                continue          # (C8) a stray '.' at the foot of 2004 ON 03 pages: the next part's text began '. (b) (i)'
            if _chem_pre05(page) and any(s['text'].strip() and set(s['text'].strip()) <= set('\x01\x02\x03\x04') for s in spans):
                runs_, cur_ = [], []      # (C8) an arrow set in a symbol font ('methane ---> hydrogen', 2002 ON 02 q1): the
                for s in spans:           # words either side are separate labels of the scheme, the arrow is no text
                    if s['text'].strip() and set(s['text'].strip()) <= set('\x01\x02\x03\x04'):
                        if cur_:
                            runs_.append(cur_); cur_ = []
                    else:
                        cur_.append(s)
                if cur_:
                    runs_.append(cur_)
                for r_ in runs_:
                    t_ = norm(''.join(s['text'] for s in r_)).strip()
                    if not t_:
                        continue
                    bx_ = fitz.Rect(r_[0]['bbox'])
                    for s in r_[1:]:
                        bx_ |= fitz.Rect(s['bbox'])
                    out.append({'x0': bx_.x0, 'y0': bx_.y0, 'x1': bx_.x1, 'y1': bx_.y1, 'text': t_,
                                'bold': any('Bold' in s['font'] or s['flags'] & 16 for s in r_)})
                continue
            out.append({'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1,
                        'text': norm(''.join(s['text'] for s in spans)).strip(),
                        'bold': any('Bold' in s['font'] or s['flags'] & 16 for s in spans)})
    out.sort(key=lambda d: (round(d['y0']), d['x0']))
    return out


def ink_boxes(page, top, bottom):
    """Bounding boxes of everything visible in the content area (text + vector drawings + images)."""
    boxes = [fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1']) for l in visible_lines(page, top, bottom)]
    for d in page.get_drawings():
        r = d['rect']
        if r.y1 < top - 1 or r.y0 > bottom + 1 or r.x1 < CONTENT_X0 + 1 or r.x0 > CONTENT_X1 - 1:
            continue
        if r.width > 0.95 * page.rect.width and r.height > 0.95 * page.rect.height:
            continue                         # full-page clip/background
        if (r.width < 1.5 or r.height < 1.5) and (r.x0 < 40 or r.x1 > 556) and (r.y0 > bottom - 30 or r.y1 < top + 30):
            continue                         # crop/corner marks
        if d.get('fill') in ((1.0, 1.0, 1.0), (1, 1, 1)) and not d.get('color'):
            continue                         # white masks: invisible on paper
        parts = [r]
        if len(d['items']) > 1 and r.height > 30:      # one path object can hold lines from several questions
            parts = []
            for it in d['items']:
                pts = [x for x in it[1:] if isinstance(x, fitz.Point)]
                if it[0] == 're':
                    parts.append(fitz.Rect(it[1]))
                elif it[0] == 'qu':
                    parts.append(it[1].rect)
                elif pts:
                    xs = [p.x for p in pts]; ys = [p.y for p in pts]
                    parts.append(fitz.Rect(min(xs), min(ys), max(xs), max(ys)))
        for q in parts:
            if q.y1 < top - 1 or q.y0 > bottom + 1:
                continue
            boxes.append(fitz.Rect(max(q.x0, CONTENT_X0), max(q.y0, top), min(q.x1, CONTENT_X1), min(q.y1, bottom)))
    imgs_ = page.get_image_info()
    if _chem_pre05(page):    # (C8) 2002-2003 answer lines are rows of tiny dot images (4 x 1 pt): no drawing
        ys_ = {}                 # (a short row is an arrow of the scheme, 2002 ON 02 q1: kept)
        for img in imgs_:
            r = fitz.Rect(img['bbox'])
            if r.width < 8 and r.height < 4:
                ys_.setdefault(round(r.y0), []).append(r)
        dots_ = {k for k, v in ys_.items() if len(v) >= 10 and max(r.x1 for r in v) - min(r.x0 for r in v) > 150}
        imgs_ = [img for img in imgs_ if not (fitz.Rect(img['bbox']).width < 8 and fitz.Rect(img['bbox']).height < 4
                                               and round(fitz.Rect(img['bbox']).y0) in dots_)]
    for img in imgs_:
        r = fitz.Rect(img['bbox'])
        if r.y1 > top and r.y0 < bottom:
            boxes.append(r & fitz.Rect(CONTENT_X0, top, CONTENT_X1, bottom))
    return [b for b in boxes if not b.is_empty or b.width > 0 or b.height > 0]


def _maths_page(page):
    import subjects
    return subjects.is_maths(subjects.path_syl(page.parent.name or '') or '')


def _alev_page(page):
    import subjects
    return subjects.is_alevel(subjects.path_syl(page.parent.name or '') or '')


def _chem_page(page):
    import subjects
    return subjects.subject(subjects.path_syl(page.parent.name or '') or '').get('chem', False)


def _chem_old_tests(page):
    """Chemistry practical papers 5 / 6 before 2009 (labels inside the tests table, C7 457)."""
    if not _chem_page(page):
        return False
    m = re.search(r'/((?:19|20)\d\d)-[A-Z]{2}/(?:qp_)?0?([56])\b', page.parent.name or '') or \
        re.search(r'/((?:19|20)\d\d)-[A-Z]{2}/.*?qp_0?([56])\.pdf', page.parent.name or '')
    return bool(m) and int(m.group(1)) < 2009


def _chem_pre05(page):
    """Chemistry papers before 2005 (C8 rules: never move an approved paper)."""
    if not _chem_page(page):
        return False
    m = re.search(r'/((?:19|20)\d\d)-[A-Z]{2}/', (page.parent.name or '').replace('\\', '/'))
    return bool(m) and int(m.group(1)) < 2005


_SHIFT = {}


def page_shift(page, top=None, bottom=None):
    """Chemistry before 2005: a page printed ~15 pt left of the others (2002 ON 02 p13: question number at x 35, letters
    at 56) -> the pt to add to its x (0 for a normal page)."""
    k = (page.parent.name, page.number)
    if k in _SHIFT:
        return _SHIFT[k]
    sh_ = 0.0
    if _chem_pre05(page):
        if top is None:
            top, bottom = page_bounds(page)
        words = page.get_text('words')
        lx_ = sorted(w_[0] for w_ in words if re.fullmatch(r'\([a-h]\)', w_[4]) and top <= w_[1] <= bottom)
        rx_ = sorted(w_[0] for w_ in words if re.fullmatch(r'\((?:i|ii|iii|iv|v)\)', w_[4]) and top <= w_[1] <= bottom)
        if lx_ and 50 <= lx_[len(lx_) // 2] <= 60 and not any(LETTER_X[0] <= v <= LETTER_X[1] for v in lx_) and (any(
                28 <= w_[0] < QNUM_X[0] and re.fullmatch(r'\d{1,2}', w_[4]) and top <= w_[1] <= bottom and any(
                    abs(v_[1] - w_[1]) < 3 and w_[2] < v_[0] < w_[2] + 30 and re.match(r'[A-Z]', v_[4]) for v_ in words) for w_ in words)
                or (len(rx_) >= 2 and 74 <= rx_[len(rx_) // 2] <= 82)) and not any(
                QNUM_X[0] <= w_[0] <= QNUM_X[1] and re.fullmatch(r'\d{1,2}', w_[4]) and top <= w_[1] <= bottom and any(
                    abs(v_[1] - w_[1]) < 3 and w_[2] < v_[0] < w_[2] + 30 and re.match(r'[A-Z]', v_[4]) for v_ in words) for w_ in words):
            #   (romans 14 pt left too: 2002 ON 02 p15, round 63; never a page whose question number is in its place)
            sh_ = 71.0 - lx_[len(lx_) // 2]
    _SHIFT[k] = sh_
    return sh_


def _own_font(page, x0, y0, w):
    """A question number is set in its own (bold) font; a numbered step ('3 Investigate ...', 2010 MJ 62) is not."""
    spans = [s_ for b_ in page.get_text('dict')['blocks'] for l_ in b_.get('lines', []) for s_ in l_['spans'] if s_['text'].strip()]
    num = [s_ for s_ in spans if s_['text'].strip() == w and abs(s_['bbox'][0] - x0) < 1.5 and abs(s_['bbox'][1] - y0) < 3]
    nxt = [s_ for s_ in spans if abs(s_['bbox'][1] - y0) < 3 and s_['bbox'][0] > x0 + 3 and re.match(r'[A-Z]', s_['text'].strip())]
    return bool(num and nxt) and num[0]['font'] != min(nxt, key=lambda s_: s_['bbox'][0])['font']


def label_tokens(page, top, bottom):
    """Candidate structural labels on a page: ('q', n) / ('l', 'a') / ('r', 'ii'), with y and x."""
    toks = []
    words = page.get_text('words')
    sh_ = page_shift(page, top, bottom)
    if sh_:                   # (C8) a page printed 15 pt left (2002 ON 02 p13: '6' at x 35, letters at 56): shift it back
        words = [(w_[0] + sh_, w_[1], w_[2] + sh_) + tuple(w_[3:]) for w_ in words]
    for x0, y0, x1, y1, w, *_ in words:
        if y0 < top - 2 or y1 > bottom + 2:
            continue
        if w == 'Question' and QNUM_X[0] <= x0 <= QNUM_X[1]:     # 'Question 1' heading (Nov 2002 practical test)
            nxt = [v for v in words if abs(v[1] - y0) < 3 and x1 < v[0] < x1 + 25 and re.fullmatch(r'\d{1,2}', v[4])]
            if nxt:
                toks.append({'kind': 'q', 'val': int(nxt[0][4]), 'x0': x0, 'y0': y0, 'y1': y1})
        if (QNUM_X[0] <= x0 <= QNUM_X[1] or (40.0 <= x0 < QNUM_X[0] and re.fullmatch(r'\d{2}', w) and x1 > QNUM_X[0] + 6
                                              and _alev_page(page) and re.search(r'/200[7-9]-', page.parent.name or ''))) \
                and re.fullmatch(r'\d{1,2}', w):
            #   (A6 651, 9702 2007 MJ 01: '27' printed at x 43.5 - questions 27-40 all went into question 26)
            toks.append({'kind': 'q', 'val': int(w), 'x0': x0, 'y0': y0, 'y1': y1})
        elif QNUM_X[1] < x0 <= 72 and re.fullmatch(r'\d{1,2}', w) and _chem_page(page) and any(
                abs(v[1] - y0) < 3 and x1 < v[0] < x1 + 25 and re.match(r'[A-Z]', v[4]) for v in words) and _own_font(page, x0, y0, w) \
                and not any(v[4] != w and re.fullmatch(r'\d{1,2}', v[4]) and abs(v[0] - x0) < 2 and 0 < abs(v[1] - y0) < 80 for v in words):
            #   (a numbered list '1 ... 5' at x 71 inside question 3 is no question number: 2004 ON 02 took '4', '5', C8)
            # chemistry 2009 MJ 11: question 7 alone printed at x 68 (the rest at 50) - numbering stopped at 6 (C6);
            # boundaries() takes it only as the NEXT question number
            toks.append({'kind': 'q', 'val': int(w), 'x0': x0, 'y0': y0, 'y1': y1})
        if re.fullmatch(r'\(I[iv]{1,3}\)', w) and _chem_pre05(page):
            w = w.lower()                                  # (C8) '(Ii)' for '(ii)' (2004 ON 03 q6(b))
        m = re.fullmatch(r'[a-z]?\(([a-z]{1,4})\)', w)   # some PDFs carry a stray hidden char: 'i(i)'
        if m:
            v = m.group(1)
            if LETTER_X[0] <= x0 <= LETTER_X[1] and v in LETTERS and not (v == 'i' and _chem_pre05(page) and any(
                    QNUM_X[0] <= o[0] <= QNUM_X[1] and abs(o[1] - y0) < 2.5 and re.fullmatch(r'\([a-h]\)', o[4]) for o in words)):
                toks.append({'kind': 'l', 'val': v, 'x0': x0, 'y0': y0, 'y1': y1})
            elif LETTER_X[0] <= x0 <= LETTER_X[1] and v in ROMAN and w.startswith('(') and _chem_pre05(page) and (len(v) > 1 or any(
                    QNUM_X[0] <= o[0] <= QNUM_X[1] and abs(o[1] - y0) < 2.5 and re.fullmatch(r'\([a-h]\)', o[4]) for o in words)):
                # (C8) 2004 ON 03 q6: '(b) (i)' printed one column left, its '(ii)', '(iii)' in the letter column
                toks.append({'kind': 'r', 'val': v, 'x0': x0, 'y0': y0, 'y1': y1})
            elif QNUM_X[0] <= x0 <= QNUM_X[1] and v in LETTERS and w.startswith('(') and (v not in ROMAN or (
                    len(v) == 1 and _chem_page(page))):
                # chemistry 2015 ON 63 q5: letters (a)-(k) all in the number column, so '(i)' after '(h)' was dropped and
                # (i)-(k) went into (h) (ERROR_PATTERNS 421); boundaries() takes a letter only as the NEXT letter
                # a part label printed in the number column (a page that opens with '(e)' beside a figure);
                # boundaries() only takes it when it is the next letter of the current question
                toks.append({'kind': 'l', 'val': v, 'x0': x0, 'y0': y0, 'y1': y1, 'wide': True})
            elif ROMAN_X[0] <= x0 <= ROMAN_X[1] and v in ROMAN:
                toks.append({'kind': 'r', 'val': v, 'x0': x0, 'y0': y0, 'y1': y1})
            elif QNUM_X[1] < x0 < LETTER_X[0] and v in LETTERS and w.startswith('(') and _alev_page(page):
                # 9702 (A3, 510): a letter printed 5-8 pt left of its column (2019 ON 23 4(b) at x 60.8, 2020 MJ 21 5(b) at
                # 63.8): (b) and every later part went into (a)(iii). boundaries() takes it only as the NEXT letter
                toks.append({'kind': 'l', 'val': v, 'x0': x0, 'y0': y0, 'y1': y1, 'wide': True})
            elif (LETTER_X[1] < x0 <= 100 and v in LETTERS and v not in ('i', 'v', 'x') and w.startswith('(') and _maths_page(page)
                  and any(abs(o[1] - y0) < 3 and QNUM_X[0] <= o[0] <= QNUM_X[1] + 30 for o in words) is False):
                # maths: letters indented under a one-line stem ('6 Solve.' / '(a) 9x = 54' at x 93, 2025 ON 33 q6;
                # pattern 370) - boundaries() only takes the NEXT letter of the current question
                toks.append({'kind': 'l', 'val': v, 'x0': x0, 'y0': y0, 'y1': y1, 'wide': True})
            elif 76.0 <= x0 < ROMAN_X[0] and v in ROMAN and len(v) > 1 and w.startswith('(') and _chem_page(page):
                # chemistry 2019-2021: romans RIGHT-aligned, the wide ones start left of 84 ('(iii)' at x 81.6, '(viii)' at 79.6,
                # 2019 ON 31 q1; C3a): one-letter ones stay out (a letter (i) / (v) / (x))
                toks.append({'kind': 'r', 'val': v, 'x0': x0, 'y0': y0, 'y1': y1})
            elif ROMAN_X[1] < x0 <= 110 and v in ROMAN and w.startswith('(') and _chem_page(page):
                # chemistry 2016 MJ 31-33: romans at x 106.3 (~100 of them) were no labels - 4(c)(i)-(iv) one part
                # (ERROR_PATTERNS 422); boundaries() takes a roman only as the next one under a letter
                toks.append({'kind': 'r', 'val': v, 'x0': x0, 'y0': y0, 'y1': y1})
            elif _chem_old_tests(page) and 105 <= x0 <= 125 and v in LETTERS and w.startswith('('):
                # chemistry 2005-2008 practical (C7, 457): the tests table prints its letters at x 111-120 and romans at
                # x 130-140 inside the 'tests' column - question 2 had no parts at all; boundaries() takes only the NEXT label
                toks.append({'kind': 'l', 'val': v, 'x0': x0, 'y0': y0, 'y1': y1, 'wide': True})
            elif _chem_old_tests(page) and 125 < x0 <= 145 and v in ROMAN and w.startswith('('):
                toks.append({'kind': 'r', 'val': v, 'x0': x0, 'y0': y0, 'y1': y1})
            elif ROMAN_X[1] < x0 <= 122 and v in ROMAN and w.startswith('(') and _maths_page(page):
                # maths 2015: romans indented under a diagram (2015 MJ 42/43 9(a)(i)-(iii) at x 112-119; M4, pattern 332)
                toks.append({'kind': 'r', 'val': v, 'x0': x0, 'y0': y0, 'y1': y1})
    toks.sort(key=lambda t: (round(t['y0']), t['x0']))
    if _maths_page(page):         # number and letter on ONE row, the letter's glyph a hair higher ('3 (a) 41, 37, ...' at y 65.9 /
        for k in range(len(toks) - 1):    # 64.7, 2014 MJ 31/33 q3: (a) went to question 2, q3 lost all its parts; pattern 370)
            a, b = toks[k], toks[k + 1]
            if a['kind'] in ('l', 'r') and b['kind'] == 'q' and abs(a['y0'] - b['y0']) < 2.5 and b['x0'] < a['x0']:
                toks[k], toks[k + 1] = b, a
    return toks


# --- what is actually printed: the rendered page -------------------------------------------------
ZOOM = 2.0                                 # 144 dpi: 0.5 pt per pixel row
_RASTER = {}


def dark_mask(page):
    """Boolean array (rows x cols) of printed ink at 144 dpi for the content columns, cached per page.
    Invisible geometry (pattern cells, white masks, clip paths) is not ink, by construction."""
    import numpy as np
    key = (page.parent.name, page.number)
    if key not in _RASTER:
        if len(_RASTER) > 64:
            _RASTER.clear()
        pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), colorspace=fitz.csGRAY)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
        mask = img < 200
        x0, x1 = int(CONTENT_X0 * ZOOM), int(CONTENT_X1 * ZOOM)
        mask[:, :x0] = False
        mask[:, x1:] = False
        _RASTER[key] = mask
    return _RASTER[key]


def tight_ink(page, r, exclude=()):
    """Smallest rect (pt) around the printed ink inside r, ignoring the rects in `exclude` (text), or None.
    A drawing object's own box can be much bigger than what it prints (clip paths, invisible frames,
    curve control points), so figures are built from what is printed."""
    import numpy as np
    m = dark_mask(page)
    H, W = m.shape
    x0, y0 = max(int(r.x0 * ZOOM) - 1, 0), max(int(r.y0 * ZOOM) - 1, 0)
    x1, y1 = min(int(r.x1 * ZOOM) + 2, W), min(int(r.y1 * ZOOM) + 2, H)
    if x1 <= x0 or y1 <= y0:
        return None
    sub = m[y0:y1, x0:x1].copy()
    for t in exclude:
        tx0, ty0 = int(t.x0 * ZOOM) - x0, int(t.y0 * ZOOM) - y0
        tx1, ty1 = int(t.x1 * ZOOM) + 1 - x0, int(t.y1 * ZOOM) + 1 - y0
        if tx1 > 0 and ty1 > 0:
            sub[max(ty0, 0):max(ty1, 0), max(tx0, 0):max(tx1, 0)] = False
    ys, xs = np.nonzero(sub)
    if len(ys) == 0:
        return None
    return fitz.Rect((x0 + xs.min()) / ZOOM, (y0 + ys.min()) / ZOOM, (x0 + xs.max() + 1) / ZOOM, (y0 + ys.max() + 1) / ZOOM)


def grow_to_ink(page, r, limit, step=1.0, max_grow=80, exclude=()):
    """Grow r while printed ink runs across one of its edges (a line, curve or label that continues
    outside), staying inside `limit`. Fixes crops that end in the middle of a wire or an axis.
    Ink inside `exclude` (the question's sentences) never pulls the crop in."""
    m = dark_mask(page); H, W = m.shape; Z = ZOOM
    if exclude:
        m = m.copy()
        for e in exclude:
            m[max(0, int((e.y0 - 1) * Z)):max(0, int((e.y1 + 1) * Z) + 1), max(0, int((e.x0 - 1) * Z)):max(0, int((e.x1 + 1) * Z) + 1)] = False
    r = fitz.Rect(r)
    def crosses(edge):
        y0, y1 = max(0, int(r.y0 * Z)), min(H, int(r.y1 * Z) + 1)
        x0, x1 = max(0, int(r.x0 * Z)), min(W, int(r.x1 * Z) + 1)
        if edge == 'l':
            a, b = int((r.x0 - 1) * Z), int(r.x0 * Z)
            return 0 <= a < W and (m[y0:y1, a] & m[y0:y1, b]).any()
        if edge == 'r':
            a, b = int((r.x1 + 1) * Z), int(r.x1 * Z)
            return a < W and (m[y0:y1, a] & m[y0:y1, min(b, W - 1)]).any()
        if edge == 't':
            a, b = int((r.y0 - 1) * Z), int(r.y0 * Z)
            return 0 <= a < H and (m[a, x0:x1] & m[b, x0:x1]).any()
        a, b = int((r.y1 + 1) * Z), int(r.y1 * Z)
        return a < H and (m[a, x0:x1] & m[min(b, H - 1), x0:x1]).any()
    grown = 0
    changed = True
    while changed and grown < max_grow:
        changed = False
        if r.x0 - step >= limit.x0 and crosses('l'):
            r.x0 -= step; changed = True
        if r.x1 + step <= limit.x1 and crosses('r'):
            r.x1 += step; changed = True
        if r.y0 - step >= limit.y0 and crosses('t'):
            r.y0 -= step; changed = True
        if r.y1 + step <= limit.y1 and crosses('b'):
            r.y1 += step; changed = True
        grown += step
    return r


def row_ink(page):
    """Dark pixels per pixel row (index = y_pt * ZOOM)."""
    return dark_mask(page).sum(axis=1)


def ink_extent(page, y0, y1):
    """(top, bottom) in pt of printed ink between y0 and y1, or None if the strip is empty."""
    import numpy as np
    rows = row_ink(page)
    a, b = max(0, int(y0 * ZOOM)), min(len(rows), int(y1 * ZOOM) + 1)
    hit = np.nonzero(rows[a:b] > 0)[0]
    if not len(hit):
        return None
    return (a + hit[0]) / ZOOM, (a + hit[-1] + 1) / ZOOM


def split_prose_rows(lines, prose_ids, pairs=True, ends=True):
    """A sentence with an inline fraction comes out of the PDF in pieces: 'one tenth (10' + '1) of the input
    voltage.' (neither long enough to count as prose on its own), or a long line with the denominator 'VA'
    and a full stop hanging just below/after it. These pieces are prose too: never part of a figure.
    pairs / ends switch the two kinds on and off (ends also caught option rows like '√(F1 + F2)').
    Adds their ids to prose_ids; returns the rectangles of the joined rows (their fraction bars lie inside)."""
    def vov(a, b):
        return min(a['y1'], b['y1']) - max(a['y0'], b['y0'])
    rows = []
    rest = [l for l in lines if id(l) not in prose_ids] if pairs else []
    for i, a in enumerate(rest):
        for b in rest[i + 1:] + [l for l in lines if id(l) in prose_ids]:
            if vov(a, b) > 0.4 * min(a['y1'] - a['y0'], b['y1'] - b['y0']) and \
                    abs(max(a['x0'], b['x0']) - min(a['x1'], b['x1'])) < 8:     # side by side, not stacked copies
                t = ' '.join(l['text'] for l in sorted((a, b), key=lambda l: l['x0']))
                if len(t) >= 25 and len(re.findall(r'[A-Za-z]{2,}', t)) >= 4:
                    prose_ids.update((id(a), id(b)))
                    rows.append(fitz.Rect(min(a['x0'], b['x0']), min(a['y0'], b['y0']), max(a['x1'], b['x1']), max(a['y1'], b['y1'])))
    for l in (lines if ends else []):   # short pieces at the end of a prose row: a denominator, a full stop
        if id(l) in prose_ids or len(l['text'].replace(' ', '')) > 4:
            continue
        for p in lines:
            if id(p) in prose_ids and p is not l and vov(l, p) > 0.15 * (l['y1'] - l['y0']) and \
                    p['x0'] <= l['x0'] <= p['x1'] + 8 and p['x1'] - 15 <= l['x1'] <= p['x1'] + 20:
                prose_ids.add(id(l))
                rows.append(fitz.Rect(p['x0'], min(l['y0'], p['y0']), max(l['x1'], p['x1']), max(l['y1'], p['y1'])))
                break
    return rows
