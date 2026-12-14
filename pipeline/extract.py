"""Split a cleaned Cambridge question paper into questions, parts and printable segments.

A *segment* is a horizontal strip of one page that belongs to exactly one label path,
for example question 4's stem, 4(a)'s stem, or 4(a)(ii). Printing the segments of a
question (or of a chosen part plus its parent stems) in order reproduces the original
layout, answer space included.
"""
import collections, math, os, re
import subjects
import pymupdf as fitz
from layout import _maths_page, page_bounds, visible_lines, ink_boxes, label_tokens, ROMAN, LETTERS, CONTENT_X0, CONTENT_X1, row_ink, ink_extent, ZOOM, tight_ink, grow_to_ink

PAD_TOP, PAD_BOTTOM = 4.0, 5.0
TOTAL_SLIPS = {'0625_2007MJ_03_q11'}   # the paper prints [Total: 12] for q10 + q11 together (Dhruv, round 23)
CAPTION = re.compile(r'^(Fig\.?|Figure|Table)\s*\d+(\.\d+)?[a-d]?(\s*\(.*\))?$')   # 'Fig. 2.1a' (2006 ON 03 q2)   # 'Fig 4.1' (no full stop) too
MARK = re.compile(r'\[\s*(\d{1,2})\s*\]')
TOTAL = re.compile(r'\[\s*Total\s*:\s*(\d{1,3})\s*\]')
DOTS = re.compile(r'\.{12,}')

SESSION_NAMES = {'FM': 'February-March', 'MJ': 'May-June', 'ON': 'October-November'}
PAPER_TYPES = {1: 'mcq_core', 2: 'mcq_extended', 3: 'theory_core', 4: 'theory_extended',
               5: 'practical_test', 6: 'alternative_to_practical'}
# Before 2009 (0625/01 ... 0625/06, no variant) the cover prints only 'Paper 2': 1 = multiple choice (everyone),
# 2 = core theory, 3 = extended theory, 5 = practical test, 6 = alternative to practical.
OLD_PAPER_TYPES = {1: 'mcq', 2: 'theory_core', 3: 'theory_extended', 5: 'practical_test', 6: 'alternative_to_practical'}


# Standard totals, used when the cover does not print one (covers before 2020).
STANDARD_TOTAL = {'mcq_core': 40, 'mcq_extended': 40, 'mcq': 40, 'theory_core': 80, 'theory_extended': 80,
                  'practical_test': 40, 'alternative_to_practical': 40}


def paper_type_from_cover(cover, paper, old=False):
    """Read the paper type from the cover ('Paper 2 Core' in 2015 is theory, 'Paper 2 Multiple Choice
    (Extended)' from 2016 is MCQ); fall back to the current numbering."""
    m = re.search(r'Paper\s+\d\s+([^\n]+)', cover)
    title = (m.group(1) if m else '').lower()
    if 'multiple choice' in title:
        return 'mcq_extended' if 'extended' in title else ('mcq_core' if 'core' in title else 'mcq')
    if 'alternative to practical' in title:
        return 'alternative_to_practical'
    if 'practical' in title:
        return 'practical_test'
    if 'extended' in title:
        return 'theory_extended'
    if 'core' in title or 'theory' in title:
        return 'theory_core'
    return (OLD_PAPER_TYPES if old else PAPER_TYPES)[paper]


def paper_meta(doc, syllabus, year, session, pv):
    cover = doc[0].get_text()
    total = subjects.total_from_cover(cover, syllabus)
    dur = re.search(r'\n\s*(\d+ hours?(?: \d+ minutes)?|\d+ minutes)\s*\n', cover)
    old = pv[0] == '0'                     # before 2009 one paper per component: 0625/03 (no variant)
    paper, variant = (int(pv[1]), 0) if old else (int(pv[0]), int(pv[1]))
    if subjects.is_alevel(syllabus):              # 9702: its own types (subjects.ALEVEL_TYPES)
        ptype = subjects.alevel_paper_type(cover, paper, year, old)
    elif not subjects.is_maths(syllabus):         # physics and chemistry: same numbering and cover wording
        # chemistry 2009-2015 covers print only 'Paper 2' (no 'Core'): the old numbering (2 = core theory) until 2016
        ptype = paper_type_from_cover(cover, paper, old or (subjects.is_chem(syllabus) and int(year) < 2016))
    else:
        ptype = subjects.maths_paper_type(cover, paper)
    meta = {
        'syllabus': syllabus, 'subject': subjects.subject(syllabus)['subject'], 'board': 'CAIE', 'exam': subjects.exam(syllabus),
        'year': year, 'session': session, 'season': SESSION_NAMES[session],
        'paper': paper, 'variant': variant, 'paper_code': f'{syllabus}/{pv}',
        'paper_type': ptype, 'is_mcq': ptype.startswith('mcq'),
        'total_marks': total if total else (subjects.ALEVEL_TOTAL if subjects.is_alevel(syllabus) else STANDARD_TOTAL).get(ptype),
        'total_marks_source': 'cover' if total else ('standard' if ptype in (subjects.ALEVEL_TOTAL if subjects.is_alevel(syllabus)
                                                                            else STANDARD_TOTAL) or ptype == 'practical_test' else 'sum'),
        'duration': dur.group(1) if dur else None,
        'pages': len(doc),
        'erratum': [{'page': i + 1, 'text': doc[i].get_text().strip()} for i in range(len(doc)) if is_erratum_page(doc[i])],
    }
    if subjects.is_alevel(syllabus):              # 9702: AS (papers 1-3) / A Level (4-6) - D1 decides how the site shows it
        meta['level'] = subjects.alevel_level(paper)
    return meta


def is_erratum_page(page):
    """An erratum notice Cambridge inserted into the paper (it is not a question page)."""
    return 'ERRATUM NOTICE' in page.get_text().upper()


def is_blank_page(page):
    t = page.get_text()
    if not re.search(r'BLANK\s+PAGE', t):
        return False
    top, bottom = page_bounds(page)
    rest = [l for l in visible_lines(page, top, bottom) if not re.search(r'BLANK\s+PAGE', l['text'])
            and not re.match(r'(Every reasonable effort|infringed\.|University of Cambridge|Permission to reproduce)', l['text'])]   # copyright note at the foot of a blank page
    if rest and '/0620/' in (page.parent.name or '').replace('\\', '/'):   # chemistry 2016 MJ 33 p9: 'BLANK PAGE / TURN OVER TO
        rest = [l for l in rest if not re.fullmatch(r'TURN OVER TO CONTINUE', l['text'].strip())]   # CONTINUE' went into 3(e) (428)
    if rest and subjects.is_alevel(subjects.path_syl(page.parent.name) or ''):   # 9702 2009: 'BLANK PAGE / Please turn over
        rest = [l for l in rest if not re.fullmatch(r'Please turn over for (Question \d+|Section [AB])\.?', l['text'].strip())]   # for Question 2.'
    return len(rest) == 0


def maths_doc(doc):
    """A maths paper (syllabus with maths text, 0607): its cleaned PDF path holds /<syllabus>/<year>-<session>/."""
    m = re.search(r'/(\d{4})/\d{4}-[A-Z]{2}/', (doc.name or '').replace('\\', '/'))
    return bool(m) and m.group(1) in subjects.SUBJECTS and subjects.SUBJECTS[m.group(1)]['maths_text']


FORMULA_TITLE = re.compile(r'^(Formula List|List of formulas|Formula list|FORMULA LIST)\s*$')


def is_formula_page(page):
    """Maths: page 2 'Formula List' / 'List of formulas' is no question; kept once per paper as paper.formula_list."""
    if page.number > 3 or not maths_doc(page.parent):
        return False
    top = [l for l in page.get_text().split('\n') if l.strip()][:8]
    return any(FORMULA_TITLE.match(l.strip()) for l in top)


ELEMENTS = set('''hydrogen helium lithium beryllium boron carbon nitrogen oxygen fluorine neon sodium magnesium aluminium silicon
    phosphorus sulfur sulphur chlorine argon potassium calcium scandium titanium vanadium chromium manganese iron cobalt nickel copper
    zinc gallium germanium arsenic selenium bromine krypton rubidium strontium yttrium zirconium niobium molybdenum technetium
    ruthenium rhodium palladium silver cadmium indium tin antimony tellurium iodine xenon caesium barium lanthanum cerium
    praseodymium neodymium promethium samarium europium gadolinium terbium dysprosium holmium erbium thulium ytterbium lutetium
    hafnium tantalum tungsten rhenium osmium iridium platinum gold mercury thallium lead bismuth polonium astatine radon francium
    radium actinium thorium protactinium uranium'''.split())
QA_HEADS = ('qualitative analysis', 'tests for anions', 'tests for aqueous cations', 'tests for gases', 'flame tests',
            'test for anions', 'test for aqueous cations', 'test for gases')      # (singular before 2016, round 48)


def chem_doc(doc):
    return subjects.is_chem(subjects.path_syl(doc.name) or '')


def data_page_kind(page):
    """Chemistry 0620 (CHEM_PLAN D3): 'periodic_table' (the Periodic Table, last page of MCQ / theory papers: 92 element
    names) or 'qa_notes' ('Notes for use in qualitative analysis', practical papers) - no question; kept once per paper as
    paper.data_sheet. None otherwise (and always None outside chemistry)."""
    if page.number == 0:
        return None
    if subjects.is_alevel(subjects.path_syl(page.parent.name) or ''):   # 9702 papers 1 / 2 / 4 (old 6): 'Data' page 2 and
        if page.number > 3:                                            # 'Formulae' page 3 (one page 'Data' + 'Formulae' from 2023)
            return None
        top = [l.strip() for l in page.get_text().split('\n') if l.strip()][:6]
        flat = ' '.join(page.get_text().split()).lower()
        data = any(l in ('Data', 'Data:') for l in top) and 'speed of light' in flat
        form = any(l in ('Formulae', 'Formulae:') for l in top) or ('formulae' in flat and 'uniformly accelerated motion' in flat)
        if not (data or form) and page.number >= 2 and sum(k in flat for k in (
                'simple harmonic motion', 'capacitors in series', 'gravitational potential', 'radioactive decay',
                'hall voltage', 'doppler effect', 'electric potential', 'resistors in parallel')) >= 4 \
                and data_page_kind(page.parent[page.number - 1]):
            form = True                        # 2026 paper 4: the formulae run on to page 3 with no title (ALEVEL A0)
        return 'data_formulae' if (data and form) else ('data' if data else ('formulae' if form else None))
    if not chem_doc(page.parent):
        return None
    t = page.get_text()
    if len(ELEMENTS & set(re.findall(r'[a-z]+', t.lower()))) >= 60:
        return 'periodic_table'
    flat = ' '.join(t.split()).lower()
    top = ' '.join(' '.join(l.split()) for l in t.split('\n')[:6]).lower()
    if sum(h in flat for h in QA_HEADS) >= 2 or 'notes for use in qualitative analysis' in top:
        return 'qa_notes'
    return None


def skipped_page(page):
    return is_blank_page(page) or is_erratum_page(page) or is_formula_page(page) or bool(data_page_kind(page))


def boundaries(doc):
    """Walk pages in order and accept labels that continue the numbering sequence."""
    out, q, letter, roman = [], 0, None, None
    maths, pq, bhead = maths_doc(doc), None, False
    m_ = re.search(r'/(\d{4})-[A-Z]{2}/qp_0?(\d)', (doc.name or '').replace('\\', '/'))
    old_rom = chem_doc(doc) and bool(m_) and int(m_.group(1)) < 2009 and m_.group(2) != '1'   # (C7 457) romans right under
    #   the question number, no letter ('2 ... (i) ... (vi)', 2006 ON 03 q1/q2): parts 2(i)-2(vi)
    for pno in range(1, len(doc)):
        page = doc[pno]
        if skipped_page(page):
            continue
        top, bottom = page_bounds(page)
        # 2014 maths paper 6: part B numbers its questions from 1 again ('B  MODELLING', then '1'): they continue ours
        heads = [l['y0'] for l in visible_lines(page, top - 30, bottom) if maths and q
                 and re.match(r'^(B\s+)?MODELLING\b', l['text'].strip())]
        if maths and bhead and not heads and q:   # the heading on a page of its own before part B's '1' (2015-2016 paper 6:
            heads = [-1.0]                        # part B lost; M4, pattern 323)
        bhead = False
        for t in label_tokens(page, top, bottom):
            if t['kind'] == 'q' and t['val'] == 1 and heads and t['y0'] > min(heads) and q >= 1:
                q, letter, roman, pq = q + 1, None, None, 1
                heads = []
                out.append({'page': pno, 'y': t['y0'], 'path': (q,)})
                continue
            if t['kind'] == 'q' and heads:
                heads = [h_ for h_ in heads if h_ > t['y0']]
            if t['kind'] == 'q' and pq is not None and t['val'] == pq + 1:
                q, letter, roman, pq = q + 1, None, None, t['val']
                out.append({'page': pno, 'y': t['y0'], 'path': (q,)})
                continue
            if t['kind'] == 'q' and t['val'] == q + 1:
                q, letter, roman = q + 1, None, None
                out.append({'page': pno, 'y': t['y0'], 'path': (q,)})
            elif t['kind'] == 'l' and q and t['val'] == (LETTERS[LETTERS.index(letter) + 1] if letter else 'a'):
                letter, roman = t['val'], None
                out.append({'page': pno, 'y': t['y0'], 'path': (q, letter)})
            elif t['kind'] == 'r' and old_rom and q and not letter and t['val'] == (ROMAN[ROMAN.index(roman) + 1] if roman else 'i'):
                roman = t['val']
                out.append({'page': pno, 'y': t['y0'], 'path': (q, roman), 'qrom': True})
            elif t['kind'] == 'r' and letter and t['val'] == (ROMAN[ROMAN.index(roman) + 1] if roman else 'i'):
                roman = t['val']
                out.append({'page': pno, 'y': t['y0'], 'path': (q, letter, roman)})
        bhead = bool(heads) and maths and pq is None
    if old_rom:                   # one lone '(i)' before the letters is no list of parts (2007 ON 05 q2, 2008 MJ 05 q1)
        n_ = collections.Counter(b_['path'][0] for b_ in out if b_.get('qrom'))
        out = [b_ for b_ in out if not (b_.get('qrom') and n_[b_['path'][0]] < 2)]
    return out


def end_of_paper(page, top, bottom):
    """Stop above the copyright/permissions box on the last page."""
    for l in visible_lines(page, top, bottom):
        if l['text'].startswith('Permission to reproduce') or 'Cambridge Assessment International Education is part of' in l['text']:
            return l['y0'] - 8
    return bottom


def best_cut(page, y, floor):
    """A cut line near y that crosses as little printed ink as possible (rendered pixels, so line
    spacing, tall glyphs and invisible geometry are all handled exactly). Candidates run from just
    above the label (y + PAD_TOP) up to 14 pt above the default cut; ties go to the one nearest y."""
    rows = row_ink(page)
    cands = [y + PAD_TOP - 0.5 - k * 0.5 for k in range(0, 29 + int(2 * PAD_TOP))]
    cands = [c for c in cands if c > floor] or [y]
    def cost(c):
        i = int(round(c * ZOOM))
        return int(rows[max(0, i - 1):i + 2].sum())
    c = min(cands, key=lambda c: (cost(c), abs(c - y)))
    return lift_over_thin_ink(page, c, floor)


def lift_over_thin_ink(page, c, floor):
    """A fraction's numerator and bar ('R = V/I', '1/u') are drawn ABOVE the text top of their own line
    and touch it, so the cleanest cut runs through them and leaves that ink in no piece at all
    (2011 MJ 51 p8, 2012 ON 63 p13). Move the cut up to the first white row above it, so a line keeps
    the ink that hangs over it; a white gap is never crossed, so the part above keeps its own ink.
    Pre-2013 only, so approved years keep their cuts."""
    if int((re.search(r'/((?:19|20)\d\d)-', page.parent.name or '') or [0, '9999'])[1]) >= 2013:
        return c
    rows = row_ink(page)
    i = int(round(c * ZOOM))
    if i <= 0 or i >= len(rows) or not rows[i - 1:i + 1].any():
        return c                                   # the cut is already in white: nothing hangs over
    j = i
    while j > 0 and rows[j - 1] and i - j < int(12 * ZOOM):
        j -= 1
    if rows[j - 1] if j > 0 else True:             # ink all the way up: not a hanging glyph, leave it
        return c
    up = (j - 0.5) / ZOOM
    return up if up > floor else c


def raw_segments(doc, bnds):
    """Strips of pages between consecutive boundaries, continuing across page breaks."""
    segs = []
    pages = [p for p in range(1, len(doc)) if not skipped_page(doc[p])]
    bounds = {p: page_bounds(doc[p]) for p in pages}
    cuts = []
    for i, b in enumerate(bnds):
        p = b['page']
        prev = [x['y'] for x in bnds[:i] if x['page'] == p]
        floor = (max(prev) + 2) if prev else bounds[p][0] - 6
        # a figure/table caption just above a label belongs to the figure above it: never cut above it
        caps = [l for l in visible_lines(doc[p], *bounds[p])
                if CAPTION.match(l['text']) and b['y'] - 24 < l['y0'] < b['y'] - 4 and l['x0'] > 100]
        if caps:                  # cut in the white row between the caption and the label line
            rows = row_ink(doc[p])
            lo, hi = max(c['y0'] for c in caps) + 6, b['y'] + 6
            cands = [lo + 0.5 * k for k in range(int((hi - lo) * 2) + 1)]
            cost = lambda c: int(rows[max(0, int(round(c * ZOOM)) - 1):int(round(c * ZOOM)) + 2].sum())
            cuts.append(min(cands, key=lambda c: (cost(c), -c)) if cands else best_cut(doc[p], b['y'] - PAD_TOP, floor))
            continue
        # a lone mark '[1]' of the part above printed level with the top of this label: cut below it
        mk = [l for l in visible_lines(doc[p], *bounds[p]) if (MARK.fullmatch(l['text'].strip()) and l['x0'] > 400
              or ((_maths_page(doc[p]) or chem_doc(doc)) and l['x0'] > 300 and re.search(r'\[\s*\d{1,2}\s*\]$', l['text'].strip())))
              and b['y'] - 20 < l['y0'] < b['y'] - 1 and l['y1'] > b['y'] - 6]
        #   maths: a whole answer line 'B ( ...... , ...... ) [2]' printed level with the next label's top (2018 MJ 32/33:
        #   its mark went to the part below; M3 reasons, pattern 245; chemistry '...... mol [2]' over '(ii)', 2018 MJ 43 6(a), 394)
        if mk:
            from layout import dark_mask
            m = dark_mask(doc[p]); Z = ZOOM
            a0, a1 = int((min(l['x0'] for l in mk) - 2) * Z), int((max(l['x1'] for l in mk) + 2) * Z)
            col = m[:, a0:a1].any(axis=1)
            other = m[:, :a0].any(axis=1) | m[:, a1:].any(axis=1)
            i = int(max(l['y0'] for l in mk) * Z)
            while i < len(col) and not col[i]:
                i += 1                        # top of the mark's ink
            while i < len(col) and col[i]:
                i += 1                        # first row below the mark's ink
            top_i = int((b['y'] - 2) * Z)
            if i < len(col) and i / Z < b['y'] + 10 and not other[min(top_i, i):i].any():
                cuts.append(i / Z)
            else:
                cuts.append(best_cut(doc[p], b['y'] - PAD_TOP, floor))
            continue
        cuts.append(best_cut(doc[p], b['y'] - PAD_TOP, floor))
    for i in range(1, len(bnds)):
        # '(b) (i)' on one line: one cut. A tall glyph on that line (a fraction 'h/x') can push the two
        # cuts apart and leave a sliver piece for '(b)' (a gap of 3 pt or less is dropped anyway)
        if bnds[i - 1]['page'] == bnds[i]['page'] and abs(bnds[i - 1]['y'] - bnds[i]['y']) < 1 \
                and (cuts[i] - cuts[i - 1] > 3 or
                     (cuts[i] > cuts[i - 1] and subjects.is_alevel(subjects.path_syl(doc.name) or '')) or   # 9702 (A1 484):
                     #  a 3 pt sliver held the fraction bar of '(c) (i) Plot a graph of 1/V ...' (2024 ON 33, 2025 ON 33)
                     (cuts[i] > cuts[i - 1] and
                      int((re.search(r'/((?:19|20)\d\d)-', doc.name or '') or [0, '9999'])[1]) < 2013)):
            cuts[i] = cuts[i - 1]        # same line: one cut, the higher one (a 3 pt sliver would be
                                         # dropped and its ink lost - 2012 ON 63 p13 '(d) (i) ... 1/u')
    for i, b in enumerate(bnds):
        nxt = bnds[i + 1] if i + 1 < len(bnds) else None
        start_page = b['page']
        end_page = nxt['page'] if nxt else pages[-1]
        for p in [x for x in pages if start_page <= x <= end_page]:
            top, bottom = bounds[p]
            if not nxt:
                bottom = end_of_paper(doc[p], top, bottom)
            y0 = cuts[i] if p == start_page else top
            y1 = cuts[i + 1] if (nxt and p == end_page) else bottom
            if y1 - y0 > 3:
                segs.append({'path': b['path'], 'page': p, 'y0': y0, 'y1': y1,
                             'continued': p != start_page})
    return segs


def trim(doc, seg):
    """Shrink a strip to the ink it contains; drop strips with no ink."""
    page = doc[seg['page']]
    ext = ink_extent(page, seg['y0'], seg['y1'])        # printed ink only
    if not ext:
        return None
    ink_top, ink_bottom = ext
    if subjects.is_maths(subjects.path_syl(doc.name or '') or ''):   # light grey DOT PAPER is ink too (printed at grey 0.78 it
        dots = [d_['rect'] for d_ in page.get_drawings()             # fell under the dark mask: 2022 ON 51 5(a)'s working grid
                if d_.get('fill') and d_['rect'].width < 6 and d_['rect'].height < 6        # under the answer line was lost;
                and seg['y0'] <= d_['rect'].y0 and d_['rect'].y1 <= seg['y1']]              # pattern 371)
        if len(dots) >= 20 and max(r_.y1 for r_ in dots) > ink_bottom + 2:     # (only a grid the dark mask MISSED: a
            ink_bottom = max(r_.y1 for r_ in dots)                                # dot paper it saw is no change)
    if chem_doc(doc) and re.search(r'/(?:200[0-4])-', (doc.name or '').replace('\\', '/')):
        hr_ = [d_['rect'].y0 for d_ in page.get_drawings() if d_['rect'].height < 1.5 and d_['rect'].width > 100
               and ink_bottom < d_['rect'].y0 <= min(ink_bottom + 9, seg['y1'])]
        if hr_:                   # (C8 round 63) the table's row rule just under the part's last line is the part's: it was
            ink_bottom = max(hr_) + 0.5   # in no piece once table frames stopped drawing a line at every cut (2003 MJ 05 q2)
    seg = dict(seg)
    if seg['continued']:
        seg['y0'] = max(seg['y0'], ink_top - PAD_TOP)
    seg['y1'] = min(seg['y1'], ink_bottom + PAD_BOTTOM)
    seg['bbox'] = [CONTENT_X0, round(seg['y0'], 1), CONTENT_X1, round(seg['y1'], 1)]
    return seg


MULTI_CAPTION = re.compile(r'(?:Fig\.?|Figure|Table)\s*\d+(?:\.\d+)?')


def split_captions(page, lines):
    """Captions of side-by-side figures printed as ONE text line ('Fig. 1.1      Fig. 1.2'): one line per
    caption, each at its own place, so every caption closes its own figure."""
    out = []
    for l in lines:
        caps = MULTI_CAPTION.findall(l['text'])
        if len(caps) < 2 or MULTI_CAPTION.sub('', l['text']).strip():
            out.append(l); continue
        clip = fitz.Rect(l['x0'] - 1, l['y0'] - 1, l['x1'] + 1, l['y1'] + 1)
        parts, used = [], []
        for c in caps:
            hits = [r for r in page.search_for(c, clip=clip) if not any(abs(r.x0 - u.x0) < 1 for u in used)]
            if not hits:
                break
            r = min(hits, key=lambda r: r.x0); used.append(r)
            parts.append(dict(l, x0=r.x0, x1=r.x1, text=c, split=True))
        out += parts if len(parts) == len(caps) else [l]
    return out


def segment_text(doc, seg):
    page = doc[seg['page']]
    top, bottom = page_bounds(page)
    return split_captions(page, [l for l in visible_lines(page, top, bottom) if seg['y0'] - 1 <= (l['y0'] + l['y1']) / 2 <= seg['y1'] + 1])


def strip_label(text, path):
    """Remove leading '4', '(a)', '(ii)' labels from a line."""
    return re.sub(r'^(\d{1,2}\s+)?(\([a-z]{1,4}\)\s*){0,2}', '', text).strip()


def answer_space(lines, seg):
    dotted = [l for l in lines if DOTS.search(l['text'])]
    prompt = [l for l in lines if not DOTS.search(l['text']) and not MARK.fullmatch(l['text'])]
    gaps, prev = [], seg['y0']
    for l in sorted(lines, key=lambda d: d['y0']):
        gaps.append(l['y0'] - prev); prev = max(prev, l['y1'])
    answer_line = next((l['text'] for l in dotted if '=' in l['text']), None)
    kind = 'none'
    if answer_line:
        kind = 'answer_line'
    elif dotted:
        kind = 'lines'
    return {
        'kind': kind,
        'dotted_lines': len(dotted),
        'answer_line': re.sub(DOTS, '……', answer_line) if answer_line else None,
        'working_gap_pt': round(max(gaps), 1) if gaps else 0,
        'height_pt': round(seg['y1'] - seg['y0'], 1),
    }


def _beside_part(l, x0, x1, rules):
    """A text line that runs THROUGH a figure printed beside the question ('basket of' + '(b) Which form of energy ...'
    read as one line, 2012 MJ 22 q4, round 26): only its part right of the figure is question text, the left part is a
    label of the figure and must not be kept out of the crop."""
    if l['x0'] < x1 - 2 and l['x1'] > x1 + 20 and any(r.y0 < l['y1'] and l['y0'] < r.y1 and r.x0 >= x0 - 1 and r.x1 <= x1 + 1
                                                     for r in rules):
        return fitz.Rect(x1 + 2, l['y0'], l['x1'], l['y1'])
    return fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1'])



def _label_like(t, tb, box, text):
    """A text line that is part of a diagram: short, or a longer label touching the drawing ('gets up before 7 am');
    never a piece of a sentence printed on the same baseline, an answer line, a mark or a part label."""
    s = t['text'].strip()
    if DOTS.search(t['text']) or MARK.fullmatch(s) or re.match(r'^\(?[a-z]\)|^\([ivx]+\)', s):
        return False
    if re.fullmatch(r'NOT\s+TO|SCALE|NOT TO SCALE', s):
        return True
    if re.fullmatch(r'\d{1,2}', s) and tb.x0 < 62:
        return False                                 # the question number at the margin (2014 MJ 11 q12, round 29)
    if _sentence(t, text, box):
        return False                                 # a piece of a sentence ('Sketch the model for', round 27)
    if not (len(s) <= 22 or (len(s) <= 40 and not s.endswith('.') and tb.intersects(box + (-4, -2, 4, 2)))
            or re.fullmatch(r'(Diagram|Pattern|Shape|Figure)\s*\d+(\s+(Diagram|Pattern|Shape|Figure)\s*\d+)*', s)):
        return False
    return True


_CHEM_LBL = [False]


def _sentence(t, text, box=None):
    """True when the words on t's baseline read as a sentence (all pieces of that baseline together > 26 characters
    with at least 4 words, or ending with a full stop after a word), not as labels."""
    same = [o for o in text if abs(o['y0'] - t['y0']) < 2]
    if _CHEM_LBL[0] and box is not None and not box.contains(fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1'])):   # chemistry: labels LEFT and RIGHT of a drawing on one baseline ('dilute nitric acid' ...
        same.sort(key=lambda o: o['x0'])                     # 'lumps of magnesium carbonate', 2018 ON 61 q2) are two labels,
        i_ = next(k for k, o in enumerate(same) if o is t) if any(o is t for o in same) else None   # not a sentence (391):
        if i_ is not None:                                   # only the run of pieces around t with gaps < 40 pt
            lo, hi = i_, i_
            while lo > 0 and same[lo]['x0'] - same[lo - 1]['x1'] < 40:
                lo -= 1
            while hi < len(same) - 1 and same[hi + 1]['x0'] - same[hi]['x1'] < 40:
                hi += 1
            same = same[lo:hi + 1]
    whole = ' '.join(o['text'].strip() for o in sorted(same, key=lambda o: o['x0']))
    words = re.findall(r'[A-Za-z]{2,}', whole)
    if re.fullmatch(r'((Diagram|Pattern|Shape|Figure|Row|Column)\s*\d+\W*\s*)+', whole.strip()):
        return False
    if re.match(r'^\(?[a-z]\)|^\((i|ii|iii|iv|v|vi)\)|^\d{1,2}\s+\(?[a-z]\)', whole.strip()):
        return True                                  # the line of a part label: question text
    if _CHEM_LBL[0] and box is not None and not box.contains(fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1'])):
        # chemistry: a label sticking out of an apparatus drawing ('lumps of magnesium carbonate', 2018 ON 61 q2) is a sentence
        # only with 6+ words or a full stop (407)
        return len(words) >= 6 or bool(re.search(r'\S{2,}[.?]\s*$', whole.strip()))
    return (len(whole) > 26 and len(words) >= 4) or bool(re.search(r'\S{2,}[.?]\s*$', whole.strip())) and len(whole) > 6


def _grow_light(page, r, limit, exclude, Z=2.0):
    """Grow a crop while any non-white ink (light grey grid lines and dot grids too, which the dark mask ignores)
    crosses its edges; sentences never pull it."""
    import numpy as np
    pix = page.get_pixmap(matrix=fitz.Matrix(Z, Z), colorspace=fitz.csGRAY)
    m = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width) < 253
    m = m.copy()
    for e in exclude:
        m[max(0, int((e.y0 - 1) * Z)):int((e.y1 + 1) * Z) + 1, max(0, int((e.x0 - 1) * Z)):int((e.x1 + 1) * Z) + 1] = False
    H, W = m.shape
    r = fitz.Rect(r)
    for _ in range(300):
        x0, y0, x1, y1 = int(r.x0 * Z), int(r.y0 * Z), int(r.x1 * Z), int(r.y1 * Z)
        moved = False
        if r.x0 - 1 > limit.x0 and x0 - 2 >= 0 and m[y0:y1, x0 - 2].any():
            r.x0 -= 1; moved = True
        if r.x1 + 1 < limit.x1 and x1 + 2 < W and m[y0:y1, x1 + 2].any():
            r.x1 += 1; moved = True
        if r.y0 - 1 > limit.y0 and y0 - 2 >= 0 and m[y0 - 2, x0:x1].any():
            r.y0 -= 1; moved = True
        if r.y1 + 1 < limit.y1 and y1 + 2 < H and m[y1 + 2, x0:x1].any():
            r.y1 += 1; moved = True
        if not moved:
            break
    return r


def clipped_drawings(page):
    """page.get_drawings() with each box cut to its clip path: hatching is drawn as long diagonals clipped by the bar, and
    their whole boxes reached 80 pt into the next part (2020 ON 11 q8: a text-only 'diagram'; M3 reasons, pattern 248)."""
    out, stack = [], []
    for dr in page.get_drawings(extended=True):
        lvl = dr.get('level', 0)
        while stack and stack[-1][0] >= lvl:
            stack.pop()
        if dr['type'] == 'clip':
            if dr.get('scissor') is not None:
                stack.append((lvl, fitz.Rect(dr['scissor'])))
            continue
        if dr['type'] == 'group':
            continue
        sc = None
        for _, r_ in stack:
            sc = r_ if sc is None else sc & r_
        r = fitz.Rect(dr['rect'])
        if sc is not None and r.width > 0.6 and r.height > 0.6 and not sc.contains(r):
            if (r & sc).is_empty:
                continue
            dr = dict(dr, rect=r & sc, clipped=True)
        out.append(dr)
    return out


_NOCAP = {}


def _chem_nocap(doc, syllabus):
    """Chemistry paper that prints no 'Fig.' / 'Table' caption anywhere (2021-2022 and older): its diagrams are found
    like maths ones (C2b, ERROR_PATTERNS 355)."""
    if not subjects.is_chem(syllabus):
        return False
    k = (doc.name, len(doc))                        # (not id(doc): a freed document's id is reused by the next paper of the
    if k not in _NOCAP:                             # same process - a 2023 paper was taken for a caption-less one)
        _NOCAP[k] = not any(re.search(r'\b(?:Fig\.|Figure|Table)\s*\d', p.get_text()) for p in doc)
    return _NOCAP[k]


_ATOM_W = re.compile(r'^\(?(?:(?:H|C|O|N|S|P|F|Cl|Br|I|R)\d*)+\)?(?:\d*[+–−-])?$|^(?:n|\d{1,2}[+–−-])$')
_FORMULA_W = re.compile(r'^(?:\d{0,2}(?:[A-Z][a-z]?\d*)+(?:\d*[+–−-])?|[+→➔⟶⇌\d]+|\((?:g|l|s|aq)\)|n)$')


def _chem_named_set(doc, s, q):
    """(Dhruv r61, 2011 MJ 21 q1 'A B C D E whole as one image') Structures printed as a NAMED SET - single capitals
    standing free in rows over the drawings ('A  B  C' / 'D  E') - are one picture: the uncaptioned pictures of one part
    under those names, plus a structure under a name that was no picture (A = 'N H H H' text with drawn bonds), from the
    top name row to the last drawing. Never when other words (prose) would fall inside."""
    pg = doc[s['page']]
    pw = [w for w in pg.get_text('words') if s['y0'] - 2 <= w[1] and w[3] <= s['y1'] + 2]
    for part in {g.get('part') for g in q['figures'] if not g.get('caption') and g.get('page') == s['page'] + 1}:
        ds = [g for g in q['figures'] if not g.get('caption') and g.get('page') == s['page'] + 1
              and g.get('kind') == 'diagram' and g.get('part') == part]
        if not ds:
            continue
        U = fitz.Rect(ds[0]['bbox'])
        for g in ds[1:]:
            U |= fitz.Rect(g['bbox'])
        dr = []                                      # every segment on its own (bonds + boxes of a chain are ONE path, 2016 FM 42)
        for x in clipped_drawings(pg):
            for it in x['items']:
                if it[0] == 'l':
                    r_ = fitz.Rect(min(it[1].x, it[2].x), min(it[1].y, it[2].y), max(it[1].x, it[2].x), max(it[1].y, it[2].y))
                elif it[0] in ('re', 'qu'):
                    r_ = fitz.Rect(it[1].rect if it[0] == 'qu' else it[1])
                else:
                    r_ = fitz.Rect(x['rect'])
                if r_.width < 200 and r_.height < 200:
                    dr.append(r_)
        near = lambda d, r, t: not (d.x1 < r.x0 - t or d.x0 > r.x1 + t or d.y1 < r.y0 - t or d.y0 > r.y1 + t)
        inbox = lambda d, R: R.x0 - 0.5 <= d.x0 and d.x1 <= R.x1 + 0.5 and R.y0 - 0.5 <= d.y0 and d.y1 <= R.y1 + 0.5
        def free(w):     # (a bond line's rect has zero height: fitz intersects() never sees it, 2016 FM 42 'C-[]-C')
            r = fitz.Rect(w[:4])
            return not any(o is not w and abs(o[1] - w[1]) < 3 and (0 <= o[0] - w[2] < 14 or 0 <= w[0] - o[2] < 14) for o in pw) \
                and not any(near(d, r, 3) for d in dr)
        names = [w for w in pw if re.fullmatch(r'[A-Z]', w[4]) and U.y0 - 25 <= w[1] <= U.y1 and U.x0 - 160 <= w[0] <= U.x1 + 160 and free(w)]
        rows = []
        for w in sorted(names, key=lambda w: w[1]):
            if rows and abs(rows[-1][0][1] - w[1]) < 3:
                rows[-1].append(w)
            else:
                rows.append([w])
        rows = [r for r in rows if len(r) >= 2 and all(b[0] - a[2] >= 50 for a, b in zip(sorted(r), sorted(r)[1:]))]
        names = [w for r in rows for w in r]          # (a lone free 'H' / 'N' is an atom of a structure, not a name row)
        if len(names) < 3:
            continue
        B = fitz.Rect(U)
        for k, r in enumerate(rows):
            nxt = rows[k + 1][0][1] if k + 1 < len(rows) else max(U.y1, r[0][3] + 80)
            for w in r:
                B |= fitz.Rect(w[:4])
                band = fitz.Rect((w[0] + w[2]) / 2 - 50, w[3], (w[0] + w[2]) / 2 + 50, nxt - 1)
                for d in dr:
                    if inbox(d, band):
                        B |= d
                for o in pw:
                    if band.contains(fitz.Rect(o[:4])) and (_ATOM_W.match(o[4]) or _FORMULA_W.match(o[4])):
                        B |= fitz.Rect(o[:4])
        for _ in range(10):                          # a drawing that runs over the edge is taken whole (2015 FM 22 D, 2015 MJ 21 F)
            grown = False
            for d in dr:
                if near(d, B, 2) and not inbox(d, B) and s['y0'] <= d.y0 and d.y1 <= s['y1']:
                    B |= d; grown = True
            for o in pw:
                r = fitz.Rect(o[:4])
                if B.intersects(r + (-2, -2, 2, 2)) and not B.contains(r) and (_ATOM_W.match(o[4]) or _FORMULA_W.match(o[4])):
                    B |= r; grown = True
            if not grown:
                break
        inside = [o for o in pw if B.intersects(fitz.Rect(o[:4]) + (1, 1, -1, -1))]
        if any(not (o in names or _ATOM_W.match(o[4]) or _FORMULA_W.match(o[4]) or re.fullmatch(r'[a-z]{1,2}|[A-Z][a-z]?\d*[+–−-]?|\d?[+–−-]|[=≡]', o[4]))
               for o in inside) or B == U and len(ds) == 1:
            continue
        keep = ds[0]
        keep['bbox'] = [round(v, 1) for v in B]
        for g in ds[1:]:
            q['figures'].remove(g)


def chem_structures(doc, seg, taken):
    """Chemistry (CHEM_PLAN 14 S2, Dhruv 2026-12-01 'exact cuts of the print'): a structure printed as TEXT letters joined by
    drawn bond lines (2019 ON 43 7(b) polymer, 2022 MJ 42 q6 '-C-O-[box]-', 2024 MJ 32 7(d)) is no figure for the other rules
    (bonds inside a text line look like fraction bars), so its letters fell into the editable text ('CH3 H CH3 H ... C C C')
    and the drawing was lost. -> clusters of short straight lines (bonds, any angle) and small boxes (repeat units) whose ends
    touch atom words ('H', 'CH3', 'Cl', 'O', 'n', ...) become uncaptioned diagram crops. Returns [{'caption': None, 'page',
    'bbox'}] (page index 0-based) not overlapping `taken` figures."""
    page = doc[seg['page']]
    top, bottom = page_bounds(page)
    y0s, y1s = max(seg['y0'], top), min(seg['y1'], bottom)
    words = []
    for w in page.get_text('words'):
        r = fitz.Rect(w[:4])
        if y0s - 2 <= r.y0 and r.y1 <= y1s + 2:
            words.append((r, w[4]))
    atoms = [r for r, t in words if _ATOM_W.match(t)]
    others = [(r, t) for r, t in words if not _ATOM_W.match(t)]
    bonds, boxes, longs, bigs = [], [], [], []
    for d in clipped_drawings(page):
        r = fitz.Rect(d['rect'])
        if r.y1 < y0s - 1 or r.y0 > y1s + 1:
            continue
        its = d['items']
        if (r.width > 60 or r.height > 60) and any(it[0] == 'c' or (it[0] in ('re', 'qu') and max(fitz.Rect(it[1].rect if it[0] == 'qu' else it[1]).width,
                                                                                                    fitz.Rect(it[1].rect if it[0] == 'qu' else it[1]).height) > 60) for it in its):
            bigs.append(r)                                 # a vessel / frame / curve: a bigger diagram, not a structure
        def _closed4(its):                             # four lines that ARE a rectangle (not 'O=C-' drawn as 4 lines)
            if len(its) != 4 or any(it[0] != 'l' for it in its):
                return False
            hs = [it for it in its if abs(it[1].y - it[2].y) < 0.6 and abs(abs(it[1].x - it[2].x) - r.width) < 1.5]
            vs = [it for it in its if abs(it[1].x - it[2].x) < 0.6 and abs(abs(it[1].y - it[2].y) - r.height) < 1.5]
            return len(hs) == 2 and len(vs) == 2
        if 8 <= r.width <= 60 and 4 <= r.height <= 24 and (len(its) == 1 and its[0][0] in ('re', 'qu') or _closed4(its)):
            boxes.append(r)                                # a repeat-unit box (white / grey / black)
        elif all(it[0] in ('l', 're', 'qu') for it in its) and len(its) <= 40 and not d.get('fill'):
            for it in its:                          # (lines and boxes of a chain can be ONE path: 2020 ON 43 6(b))
                if it[0] != 'l':
                    q_ = fitz.Rect(it[1].rect if it[0] == 'qu' else it[1])
                    if 8 <= q_.width <= 60 and 4 <= q_.height <= 24:
                        boxes.append(q_)
                    continue
                a, b = it[1], it[2]
                L = math.hypot(b.x - a.x, b.y - a.y)
                if 4 <= L <= 40:
                    bonds.append((a, b))
                elif 40 < L <= 500 and (abs(a.x - b.x) < 0.6 or abs(a.y - b.y) < 0.6):
                    longs.append((a, b))            # a chain drawn as ONE line behind its letters (2019 ON 43 7(b))
        elif d.get('fill') is not None and not d.get('color') and len(its) <= 4 and all(it[0] in ('l', 're') for it in its) \
                and (r.width < 1.6 or r.height < 1.6) and 4 <= max(r.width, r.height) <= 500:
            # a bond drawn as a thin FILLED rectangle (Cambridge's 2019+ structures)
            if r.width < r.height:
                ab = (fitz.Point((r.x0 + r.x1) / 2, r.y0), fitz.Point((r.x0 + r.x1) / 2, r.y1))
            else:
                ab = (fitz.Point(r.x0, (r.y0 + r.y1) / 2), fitz.Point(r.x1, (r.y0 + r.y1) / 2))
            (bonds if max(r.width, r.height) <= 40 else longs).append(ab)
    for a, b in longs:                                  # a long line counts as a bond only where it runs through 2+ atoms / boxes
        lr = fitz.Rect(min(a.x, b.x), min(a.y, b.y), max(a.x, b.x), max(a.y, b.y)) + (-0.8, -0.8, 0.8, 0.8)
        if sum(1 for r in atoms + boxes if lr.intersects(r + (1.2, 1.2, -1.2, -1.2))) >= 2:     # THROUGH them (a table rule
            bonds.append((a, b))                                                                  # only grazes them)
    if len(bonds) < 2 or len(atoms) < 2:
        return []
    def near(pt, r, d=4.0):
        return r.x0 - d <= pt.x <= r.x1 + d and r.y0 - d <= pt.y <= r.y1 + d
    n = len(bonds)
    par = list(range(n + len(atoms) + len(boxes)))
    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    def union(i, j):
        par[find(i)] = find(j)
    touch = [0] * n
    for i, (a, b) in enumerate(bonds):
        lr = fitz.Rect(min(a.x, b.x), min(a.y, b.y), max(a.x, b.x), max(a.y, b.y)) + (-0.8, -0.8, 0.8, 0.8)
        lng = math.hypot(b.x - a.x, b.y - a.y) > 40
        for j, r in enumerate(atoms):
            if near(a, r) or near(b, r) or (lng and lr.intersects(r)):
                union(i, n + j); touch[i] += 1
        for j, r in enumerate(boxes):
            if near(a, r, 2.5) or near(b, r, 2.5) or (lng and lr.intersects(r)):
                union(i, n + len(atoms) + j); touch[i] += 1
        for k in range(i):
            c, e = bonds[k]
            if min(math.hypot(p.x - q.x, p.y - q.y) for p in (a, b) for q in (c, e)) < 1.5:
                union(i, k)
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    vrules = []                                       # table column rules (a whole table may be one path of many lines)
    for d in clipped_drawings(page):
        if d.get('color') is None and d.get('fill') is not None and min(d['fill'][:3]) > 0.98:
            continue                                  # (an invisible white box is no rule: 2018 MJ 41 6(g), 403)
        for it in d['items']:
            if it[0] == 'l' and abs(it[1].x - it[2].x) < 0.6 and abs(it[1].y - it[2].y) > 20:
                vrules.append(fitz.Rect(it[1].x - 0.3, min(it[1].y, it[2].y), it[1].x + 0.3, max(it[1].y, it[2].y)))
            elif it[0] == 're' and it[1].height > 20 and not (it[1].width <= 60 and it[1].height <= 24):   # (a 22 pt repeat-unit
                vrules += [fitz.Rect(it[1].x0, it[1].y0, it[1].x0 + 0.5, it[1].y1), fitz.Rect(it[1].x1 - 0.5, it[1].y0, it[1].x1, it[1].y1)]
        if d['rect'].width < 1.6 and d['rect'].height > 20:
            vrules.append(fitz.Rect(d['rect']))
    hrules = [fitz.Rect(it[1].x0, it[1].y0, it[1].x1, it[1].y1 + 0.1) for d in clipped_drawings(page) for it in
              [(None, fitz.Rect(i[1].x, i[1].y, i[2].x, i[2].y + 0.1).normalize()) for i in d['items'] if i[0] == 'l']
              if it[1].height < 0.8 and it[1].width > 40]
    for d in clipped_drawings(page):                  # (rules drawn as thin filled rectangles / rectangle edges too)
        if d['rect'].height < 1.6 and d['rect'].width > 40:
            hrules.append(fitz.Rect(d['rect']))
        for it in d['items']:
            if it[0] == 're' and it[1].width > 40:
                hrules += [fitz.Rect(it[1].x0, it[1].y0, it[1].x1, it[1].y0 + 0.1), fitz.Rect(it[1].x0, it[1].y1 - 0.1, it[1].x1, it[1].y1)]

    def ruled(a, b):                                  # a table rule between two drawings: cells, never one picture
        lo, hi = min(a.x1, b.x1), max(a.x0, b.x0)
        if any(lo - 1 <= v.x0 <= hi + 1 and v.y0 < max(a.y1, b.y1) and v.y1 > min(a.y0, b.y0) for v in vrules):
            return True
        lo, hi = min(a.y1, b.y1), max(a.y0, b.y0)
        return any(lo - 1 <= h.y0 <= hi + 1 and h.x0 < max(a.x1, b.x1) and h.x1 > min(a.x0, b.x0) for h in hrules)
    eqw = _FORMULA_W                                  # what may stand between / beside drawings of one equation row
    cand = []
    for g in groups.values():
        root = find(g[0])
        ats = [atoms[j] for j in range(len(atoms)) if find(n + j) == root]
        bxs = [boxes[j] for j in range(len(boxes)) if find(n + len(atoms) + j) == root]
        if len(ats) < 2 or len(g) < 2 or sum(1 for i in g if touch[i]) < 0.6 * len(g):
            continue
        r = fitz.Rect(ats[0])
        for x in ats + bxs:
            r |= x
        for i in g:
            for p in bonds[i]:
                r |= fitz.Rect(p.x - 0.4, p.y - 0.4, p.x + 0.4, p.y + 0.4)
        cand.append(r)
    merged = True                                     # one row of an equation / one structure broken at a gap: ONE picture
    while merged:                                     # when only atoms, '+', '->', numbers or state symbols lie between
        merged = False
        for a in cand:
            for b in cand:
                if a is b or ruled(a, b):
                    continue
                ov = min(a.y1, b.y1) - max(a.y0, b.y0)
                L_, R_ = (a, b) if a.x0 <= b.x0 else (b, a)
                gap = R_.x0 - L_.x1
                if ov > 0.5 * min(a.height, b.height) and gap <= 45:
                    mid = fitz.Rect(L_.x1 - 1, max(a.y0, b.y0), R_.x0 + 1, min(a.y1, b.y1))
                    if all(eqw.match(t) for o, t in words if mid.intersects(o)):
                        cand[cand.index(a)] = a | b; cand.remove(b); merged = True    # (Rect |= makes a NEW rect)
                        break
                xo = min(a.x1, b.x1) - max(a.x0, b.x0)    # stacked molecules (a column of 'F-F' / 'H-F')
                if xo > 0.5 * min(a.width, b.width) and -2 <= max(a.y0, b.y0) - min(a.y1, b.y1) <= 6:
                    cand[cand.index(a)] = a | b; cand.remove(b); merged = True
                    break
            if merged:
                break
    for k, r in enumerate(cand):                      # an equation row of displayed formulae ('4 H-N-H + 5 O=O -> ...'):
        row = [(o, t) for o, t in words if r.y0 - 1 <= (o.y0 + o.y1) / 2 <= r.y1 + 1]     # the whole row, one picture
        if r.height < 40 and len(row) > 1 and all(eqw.match(t) for o, t in row) and any(re.fullmatch(r'[+\u2192]', t) for o, t in row):
            for o, t in row:
                r = r | o
        for o, t in words:                            # one-letter names right above each drawing ('P', 'Q', ...: 2021 ON 33 5(c))
            if re.fullmatch(r'[A-Z]', t) and 0 <= r.y0 - o.y1 <= 12 and r.x0 <= o.x0 and o.x1 <= r.x1 and \
                    not any(o2 is not o and abs(o2.y0 - o.y0) < 3 and (abs(o2.x0 - o.x0) < 40 or 0 <= o.x0 - o2.x1 < 12 or 0 <= o2.x0 - o.x1 < 12)
                            for o2, t2 in words):   # (nor the 'A' of a label 'hydrocarbon A' / 'compound P': 2019 MJ 43 q6, round 57, 401)
                r = r | o                             # (alone on its line: never the bold 'X' of 'polymer X is shown')
        cand[k] = r
    again = True                                      # drawings of one row side by side: ONE picture (as the C2b rule)
    while again:
        again = False
        for a in cand:
            for b in cand:
                if a is not b and not ruled(a, b) and min(a.y1, b.y1) - max(a.y0, b.y0) > 0.8 * min(a.height, b.height) and \
                        not any(re.search(r'[a-z]{3,}', t) for o, t in others
                                if o.y0 >= min(a.y0, b.y0) and o.y1 <= max(a.y1, b.y1) and min(a.x1, b.x1) <= o.x0 and o.x1 <= max(a.x0, b.x0)):
                    cand[cand.index(a)] = a | b; cand.remove(b); again = True
                    break
            if again:
                break
    out = []
    for r in cand:
        for o, t in words:                            # its '+' / '->' / numbers and atoms touching it on its row join it
            if eqw.match(t) and o.y0 >= r.y0 - 2 and o.y1 <= r.y1 + 2 and (0 <= o.x0 - r.x1 < 6 or 0 <= r.x0 - o.x1 < 6):
                r |= o
        if r.width < 15 or r.height > 260:
            continue
        # a structure is drawn: never a sentence inside it or on its row (a condensed formula inside a sentence stays text)
        band = fitz.Rect(CONTENT_X0, r.y0 + 0.3 * r.height, CONTENT_X1, r.y1 - 0.3 * r.height)
        if r.height < 20 and any(band.intersects(o) and not r.intersects(o) and re.search(r'[a-z]{3,}', t) for o, t in others):
            continue
        if sum(1 for o, t in others if r.intersects(o) and (o & r).get_area() > 0.5 * o.get_area() and re.search(r'[a-z]{3,}', t)) >= 1:
            continue
        # inside a ruled table (structures in its cells): the table stays a table (known: editable cells keep the letters)
        def cover(vs):                                # how much of the drawing's height these rules cover
            segs, tot, end = sorted((max(v.y0, r.y0), min(v.y1, r.y1)) for v in vs if v.y1 > r.y0 and v.y0 < r.y1), 0.0, r.y0
            for a_, b_ in segs:
                if b_ > end:
                    tot += b_ - max(a_, end); end = b_
            return tot
        in_cell = cover([v for v in vrules if 0 <= r.x0 - v.x0 < 120]) > 0.7 * r.height and \
            cover([v for v in vrules if 0 <= v.x0 - r.x1 < 120]) > 0.7 * r.height
        # (inside a ruled table cell: a picture of its own, placed in the editable table's cell - Dhruv round 56),
        # cut to its cell: never the header text or the rules around it
        if in_cell:
            cy_, cx_ = (r.y0 + r.y1) / 2, (r.x0 + r.x1) / 2
            # (C4a 2016 ON 43 6(b)(ii): the bonds of TWO answer boxes 'C-[box]-C', 'N-[box]-N' are ONE path 286 pt wide, read as
            #  a cell rule through the letters: the crop cut the letters in half) - a line through the middle of an atom is a bond
            hr_ = [h for h in hrules if not any(r.contains(o) and o.y0 + 2 < h.y0 < o.y1 - 2 and h.x0 - 20 < (o.x0 + o.x1) / 2 < h.x1 + 20
                                                for o in atoms)]
            ups = [h.y0 for h in hr_ if h.y0 < cy_ and h.x0 < cx_ < h.x1 and h.width > r.width]     # (rules span the cell;
            dns = [h.y0 for h in hr_ if h.y0 > cy_ and h.x0 < cx_ < h.x1 and h.width > r.width]     # a C-H-H bond line
            lfs = [v.x0 for v in vrules if v.x0 < cx_ and v.y0 <= r.y0 + 1 and v.y1 >= r.y1 - 1]       # does not)
            rts = [v.x0 for v in vrules if v.x0 > cx_ and v.y0 <= r.y0 + 1 and v.y1 >= r.y1 - 1]
            cell_ = fitz.Rect(max(lfs) if lfs else r.x0 - 3, max(ups) if ups else r.y0 - 3,
                              min(rts) if rts else r.x1 + 3, min(dns) if dns else r.y1 + 3) + (3, 2.5, -3, -2.5)
            r = r & cell_
            if r.is_empty or r.width < 15:
                continue
        if not in_cell and any((r + (-6, -6, 6, 6)).intersects(b) and not (r + (-3, -3, 3, 3)).contains(b) for b in bigs):
            continue                                  # (molecules drawn inside a vessel: the vessel's diagram)
        r = r + (-2, -2, 2, 2)
        if any((r & fitz.Rect(f['bbox'])).get_area() > 0.3 * r.get_area() for f in taken if f.get('page') in (seg['page'], None)):
            continue
        row = [k for k, f in enumerate(taken) if f.get('page') == seg['page'] and not f.get('caption')
               and min(r.y1, f['bbox'][3]) - max(r.y0, f['bbox'][1]) > 0.5 * min(r.height, f['bbox'][3] - f['bbox'][1])
               and (0 <= r.x0 - f['bbox'][2] < 150 or 0 <= f['bbox'][0] - r.x1 < 150)]
        # beside an uncaptioned diagram on its row ('F' four methane molecules beside lattice 'E', 2020 FM 32 q8): joins it
        out.append({'caption': None, 'page': seg['page'], 'bbox': [round(v, 1) for v in r], 'join': None if in_cell or not row else row[0]})
        if in_cell:
            out[-1]['cell'] = True                    # (cut exactly: the store never grows it into the header row)
    return out


def diagrams(doc, seg, lines, captioned):
    """Maths: drawings with no caption (a triangle 'NOT TO SCALE', axes, a grid to draw on, a stem-and-leaf box ...) inside
    a segment -> figure crops {'caption': None, 'page', 'bbox'}. Not figures: answer lines and dots, fraction bars and
    root signs inside a text line, ruled tables of text (kept as text + rules, store decision 4), the page furniture."""
    _CHEM_LBL[0] = chem_doc(doc)
    page = doc[seg['page']]
    top, bottom = page_bounds(page)
    y0s, y1s = max(seg['y0'], top), min(seg['y1'], bottom)
    seg_r_ = fitz.Rect(0, y0s, 10000, y1s)
    taken = [fitz.Rect(f['bbox']) for f in captioned]
    text = [l for l in lines]
    tboxes = [fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1']) for l in text]
    items = []
    drs_all = clipped_drawings(page)
    m_y = re.search(r'/(\d{4})-[A-Z]{2}/', (doc.name or '').replace('\\', '/'))
    if chem_doc(doc) and m_y and int(m_y.group(1)) < 2005:     # (C8) the examiner-column rule down the right of the page
        drs_ = []                                              # (2002 ON 02, 2003 ON 03): page furniture, not a diagram -
        for d_ in drs_all:                                     # one drawing held it with a stray arrow: the box spanned
            its_ = [it for it in d_['items'] if not (it[0] == 'l' and abs(it[1].x - it[2].x) < 3 and min(it[1].x, it[2].x) > 480
                                                     and abs(it[1].y - it[2].y) > 0.6 * page.rect.height)]
            if len(its_) < len(d_['items']):    # the rule's path also holds the examiner's mark boxes beside it: furniture too
                its_ = [it for it in its_ if not all(getattr(pt, 'x', 999) > 478 for pt in (it[1:] if it[0] != 're' else
                                                                                         [it[1].tl, it[1].br]))]
            if not its_:
                continue
            def box_(it):
                if it[0] == 're':
                    return fitz.Rect(it[1])
                if it[0] == 'qu':
                    return it[1].rect
                pts_ = [pt for pt in it[1:] if hasattr(pt, 'x')]
                return fitz.Rect(min(p_.x for p_ in pts_) - 0.3, min(p_.y for p_ in pts_) - 0.3,       # (a vertical line has an
                                 max(p_.x for p_ in pts_) + 0.3, max(p_.y for p_ in pts_) + 0.3)       # empty box: lost in a union)
            grp_ = []                                          # one path held the equation's arrow and a table 230 pt
            for it in sorted(its_, key=lambda it: box_(it).y0):    # lower (2003 ON 03 q1): split at vertical gaps > 12 pt
                b_ = box_(it)
                if grp_ and b_.y0 - grp_[-1][1].y1 <= 12:
                    grp_[-1][0].append(it); grp_[-1][1] |= b_
                else:
                    grp_.append([[it], fitz.Rect(b_)])
            if len(grp_) > 1 and not any(g_r.height < 15 and g_r.width < 40 for _, g_r in grp_):
                u0_ = fitz.Rect(grp_[0][1])
                for _, g_r in grp_[1:]:
                    u0_ |= g_r
                grp_ = [[its_, u0_]]                                                   # (only a small symbol
                #   - the equation's arrow - is split off; answer boxes and their leaders 110 pt apart stay one path,
                #   2003 MJ 06 q1)
            if len(grp_) == 1 and len(its_) == len(d_['items']):
                u_ = grp_[0][1] + (0.3, 0.3, -0.3, -0.3) if grp_[0][1] is not None else None
                if u_ is not None and not d_.get('clipped') and not d_['rect'].contains(u_) and u_.width > 0 and u_.height > 0:
                    d_ = dict(d_, rect=u_ | d_['rect'])   # (PyMuPDF's box of a path left out the top of its line: 2004 MJ 02
                drs_.append(d_)                            #  q4(a), the matching line from 'methane' was cut)
                continue
            if len(grp_) == 1 and grp_[0][1] is None:
                pts_ = [b_ for it in its_ for b_ in [box_(it)]]
                u_ = fitz.Rect(pts_[0])
                for b_ in pts_[1:]:
                    u_ |= b_
                drs_.append(dict(d_, items=its_, rect=u_ + (0.3, 0.3, -0.3, -0.3)))
                continue
            for g_its, g_r in grp_:
                drs_.append(dict(d_, items=g_its, rect=g_r + (0.3, 0.3, -0.3, -0.3) if g_r.width > 1 and g_r.height > 1 else g_r))
        drs_all = [d_ for d_ in drs_ if not (d_['rect'].x0 > 478 and d_['rect'].x1 < 535 and d_['rect'].width < 45 and d_['items']
                                             and all(it[0] == 're' for it in d_['items']))]
        #   (the examiner's mark boxes down the right margin, 2003 ON 02: furniture, never a diagram)
    verts_ = [d_['rect'] for d_ in drs_all if d_['rect'].width < 1.6 and d_['rect'].height > 5]
    for d in drs_all:
        r = d['rect']
        if r.y1 < y0s - 1 or r.y0 > y1s + 1 or r.x1 < CONTENT_X0 + 2 or r.x0 > CONTENT_X1 - 2:
            continue
        if r.width > 0.95 * page.rect.width and r.height > 0.95 * page.rect.height:
            continue
        if d.get('fill') in ((1.0, 1.0, 1.0), (1, 1, 1)) and not d.get('color'):
            continue
        if r.height < 1.6 and r.width < 60 and any(t.y0 - 3 <= r.y0 <= t.y1 + 3 and t.x0 - 4 <= r.x0 and r.x1 <= t.x1 + 4 for t in tboxes):
            continue                                       # a fraction bar / overline inside a text line
        if r.height < 1.6 and r.width < 200 and any(0 <= r.y0 - t.y1 < 4 and t.x0 < r.x1 and t.x1 > r.x0 for t in tboxes) \
                and any(0 <= t.y0 - r.y1 < 4 and t.x0 < r.x1 and t.x1 > r.x0 for t in tboxes) \
                and not any(v.width < 1.6 and v.height > 5 and (abs(v.x0 - r.x0) < 2 or abs(v.x0 - r.x1) < 2) and v.y0 - 2 <= r.y0 <= v.y1 + 2
                            for v in verts_):              # (a table's row rule meets its column rules; a fraction bar does not)
            continue                                       # a wide fraction bar: text right above AND right below (round 28)
        aligned = all((it[0] == 're') or (it[0] == 'l' and (abs(it[1].x - it[2].x) < 0.6 or abs(it[1].y - it[2].y) < 0.6))
                      for it in d['items'])
        if not aligned:                                   # a box with rounded corners: straight sides + small corner arcs
            aligned = all((it[0] == 'l' and (abs(it[1].x - it[2].x) < 0.6 or abs(it[1].y - it[2].y) < 0.6)) or
                          (it[0] == 'c' and abs(it[1].x - it[4].x) < 15 and abs(it[1].y - it[4].y) < 15) or it[0] == 're'
                          for it in d['items']) and any(it[0] == 'l' for it in d['items']) and r.width > 60 and r.height > 30
        rr = fitz.Rect(r)
        if rr.width < 0.6:                                 # a vertical / horizontal line has an empty box, and PyMuPDF
            rr.x0 -= 0.3; rr.x1 += 0.3                     # leaves empty boxes out of a union: grids and axes were not in
        if rr.height < 0.6:                                # the crop (round 28, 2014 MJ 11 q12: dots without their grid)
            rr.y0 -= 0.3; rr.y1 += 0.3
        rr.aligned = aligned
        items.append(rr)
    for im in page.get_image_info():
        r = fitz.Rect(im['bbox'])
        if y0s - 1 <= r.y0 and r.y1 <= y1s + 1 and r.width > 8 and r.height > 8 and CONTENT_X0 - 2 <= r.x0:
            items.append(r)
    gl_ = []
    if chem_doc(doc) and m_y and int(m_y.group(1)) < 2005:    # (C8) arrows set as glyphs of a symbol font ('\x01' x 6 + '\x02',
        for b_ in page.get_text('rawdict')['blocks']:             # 2002 ON 02 q1): no word, no drawing - an item of the scheme
            for l_ in b_.get('lines', []):
                for s_ in l_['spans']:
                    cs_ = ''.join(c_['c'] for c_ in s_['chars']).strip()
                    r = fitz.Rect(s_['bbox'])
                    if cs_ and set(cs_) <= {'\x01', '\x02', '\x03', '\x04'} and y0s - 1 <= r.y0 and r.y1 <= y1s + 1:
                        if len(cs_) >= 3 and r.width > 2 * r.height:    # an arrow: its line, not the font's box
                            r.y0 = r.y1 = (r.y0 + r.y1) / 2
                            r.y0 -= 2; r.y1 += 2
                        r.aligned = True              # (round 63: bonds '|' and the polymer's brackets in MathematicalPi,
                        gl_.append(r)                 #  2003 MJ 03 q3(d)(i), are drawing too: the structure is a picture)
        mg_ = True                                    # glyphs of one structure (bonds and brackets 50 pt apart) are ONE item
        while mg_:
            mg_ = False
            for a_ in range(len(gl_)):
                for b_ in range(a_ + 1, len(gl_)):
                    A_, B_ = gl_[a_], gl_[b_]
                    if min(A_.y1, B_.y1) - max(A_.y0, B_.y0) > 0 and max(A_.x0, B_.x0) - min(A_.x1, B_.x1) < 60 and \
                            not (A_.height < 6 and B_.height < 6):
                        U_ = fitz.Rect(A_) | B_; U_.aligned = False
                        gl_[a_] = U_; del gl_[b_]; mg_ = True
                        break
                if mg_:
                    break
        items += gl_
    items = [r for r in items if not any(t.intersects(r) for t in taken)]
    # ruled tables of text found BEFORE clustering (a table 15 pt under a diagram joined its cluster and the crop took
    # it, round 28 2019 ON 62 q3): >= 3 horizontal rules with the same ends, vertical rules inside, text between
    pre_tables = []
    pieces_h = sorted([r for r in items if getattr(r, 'aligned', False) and r.height < 1.6 and r.width > 1.5],
                      key=lambda r: (round(r.y0), r.x0))
    hz_ = []                                         # rule pieces at one height joined (rules drawn cell by cell, dotted
    for r in pieces_h:                               # separators: 2014 MJ 63 q2, 2021 FM 52 q4)
        if hz_ and abs(hz_[-1].y0 - r.y0) < 0.8 and r.x0 - hz_[-1].x1 < 4:
            hz_[-1] = hz_[-1] | r
        else:
            hz_.append(fitz.Rect(r))
    hz_ = [r for r in hz_ if r.width > 30]
    groups = {}
    for r in hz_:
        groups.setdefault((round(r.x0 / 3), round(r.x1 / 3)), []).append(r)
    for g in groups.values():
        if len(g) < 3:
            continue
        tr = fitz.Rect(min(r.x0 for r in g), min(r.y0 for r in g), max(r.x1 for r in g), max(r.y1 for r in g))
        vv = [r for r in items if r.width < 1.6 and r.height > 5 and tr.x0 - 2 <= r.x0 <= tr.x1 + 2 and tr.y0 - 2 <= r.y0 and r.y1 <= tr.y1 + 2]
        inside_t = [t for t in tboxes if tr.contains(t)]
        ys = sorted({round(r.y0) for r in g})
        bands = list(zip(ys, ys[1:]))
        filled = sum(1 for a_, b_ in bands if any(a_ < (t.y0 + t.y1) / 2 < b_ for t in inside_t))
        if sum(r.height for r in vv) >= 0.7 * tr.height and len(inside_t) >= 2 and tr.height > 15 \
                and len(ys) <= 16 and bands and filled >= 0.5 * len(bands):    # text in most rows: a table, not a grid
            pre_tables.append(tr)
    merged_t = True
    while merged_t:                                  # a table drawn as two halves (rules split at a column) is one
        merged_t = False
        for a in pre_tables:
            for b in pre_tables:
                if a is not b and (a + (-3, -3, 3, 3)).intersects(b):
                    a |= b; pre_tables.remove(b); merged_t = True
                    break
            if merged_t:
                break

    # clusters: drawings closer than 10 pt are one diagram
    cl = []
    for r in sorted(items, key=lambda r: (r.y0, r.x0)):
        g = fitz.Rect(r) + (-10, -10, 10, 10)
        hit = [c for c in cl if c['g'].intersects(g)]
        if hit:
            base = hit[0]
            for c in hit[1:]:
                base['r'] |= c['r']; base['n'] += c['n']; base['rs'] += c['rs']; cl.remove(c)
            base['r'] |= r; base['n'] += 1; base['rs'].append(r)
            base['g'] = base['r'] + (-10, -10, 10, 10)
        else:
            cl.append({'r': fitz.Rect(r), 'g': g, 'n': 1, 'rs': [r]})
    if maths_doc(doc):        # maths: a column of the SAME thin shape (the arrows of a mapping diagram, 20.7 pt apart) is
        again_ = True         # one diagram - the 10 pt rule joined only two of five (2018 ON 11 q15 lost its first row;
        while again_:         # M3 reasons, pattern 247)
            again_ = False
            cl.sort(key=lambda c: c['r'].y0)
            for a_ in cl:
                for b_ in cl:
                    A_, B_ = a_['r'], b_['r']
                    if a_ is b_ or not (0 <= B_.y0 - A_.y1 < 30) or abs(A_.x0 - B_.x0) > 1.5 or abs(A_.x1 - B_.x1) > 1.5:
                        continue
                    if min(x.height for x in a_['rs'] + b_['rs']) < 1 or max(x.height for x in a_['rs'] + b_['rs']) > 15 \
                            or min(x.width for x in a_['rs'] + b_['rs']) < 25:
                        continue          # (every piece a long thin shape: an arrow - never dots of a lattice)
                    a_['r'] |= B_; a_['n'] += b_['n']; a_['rs'] += b_['rs']; a_['g'] = a_['r'] + (-10, -10, 10, 10)
                    cl.remove(b_); again_ = True
                    break
                if again_:
                    break
    if maths_doc(doc):        # maths: a chart's legend (small key boxes 18 pt beside the bars, inside the chart's height) is
        for c_ in [c for c in cl if c['n'] >= 3 and 10 <= c['r'].width <= 30 and c['r'].height >= 20      # part of the chart
                   and sum(1 for t in tboxes if 0 <= t.x0 - c['r'].x1 < 12 and c['r'].y0 - 3 <= (t.y0 + t.y1) / 2 <= c['r'].y1 + 3) >= 2]:
            #   (a column of key boxes with their labels to the right; never formula pieces: 2024 ON 41 q10b; 2020 ON 11 q8,
            big_ = [b for b in cl if b is not c_ and b['r'].width >= 60 and b['r'].height >= 60   # pattern 248)
                    and b['r'].y0 - 5 <= c_['r'].y0 and c_['r'].y1 <= b['r'].y1 + 5
                    and (0 <= c_['r'].x0 - b['r'].x1 < 40 or 0 <= b['r'].x0 - c_['r'].x1 < 40)]
            if big_ and c_ in cl:
                b = big_[0]; b['r'] |= c_['r']; b['n'] += c_['n']; b['rs'] += c_['rs']; cl.remove(c_)
    if chem_doc(doc):         # (C5 r60 blast, 2012 MJ 21 q4) a MATCHING exercise (boxes of words, the example joined by a
        again_ = True         # drawn line): the cluster of the line took only its two rows - the whole exercise is the picture
        while again_:         # (Dhruv round 40: a partial picture is very bad)
            again_ = False
            wbox_ = lambda x: getattr(x, 'aligned', False) and x.width > 40 and 10 < x.height < 40 and \
                any(x.contains(fitz.Point((t.x0 + t.x1) / 2, (t.y0 + t.y1) / 2)) for t in tboxes)
            for a_ in cl:
                bx_ = [x for x in a_['rs'] if wbox_(x)]
                ln_ = [x for x in a_['rs'] if not getattr(x, 'aligned', False)]
                if not (a_.get('match') or len(bx_) >= 2 and 1 <= len(ln_) <= 2 and len(bx_) + len(ln_) == len(a_['rs'])):
                    continue
                a_['match'] = True
                for b_ in cl:
                    B_ = b_['r']
                    if b_ is a_ or len(b_['rs']) != 1 or not wbox_(b_['rs'][0]) or \
                            min(B_.x1, a_['r'].x1) - max(B_.x0, a_['r'].x0) < 0.6 * B_.width or \
                            not (B_.y0 < a_['r'].y1 + 32 and B_.y1 > a_['r'].y0 - 32):
                        continue
                    a_['r'] |= B_; a_['n'] += b_['n']; a_['rs'] += b_['rs']; a_['g'] = a_['r'] + (-10, -10, 10, 10)
                    cl.remove(b_); again_ = True
                    break
                if again_:
                    break
    out, tables = [], list(pre_tables)
    boxes_ = []
    dots_ = [d_['rect'] for d_ in drs_all if d_.get('fill') is not None and d_['rect'].width <= 4 and d_['rect'].height <= 4
             and seg_r_.intersects(d_['rect'])] if maths_doc(doc) else []
    smalls_ = []
    rd_ = [d_ for d_ in dots_ if abs(d_.width - d_.height) < 0.6]          # a DOT LATTICE: >= 40 round dots on a grid
    xs_ = {round((d_.x0 + d_.x1) / 2) for d_ in rd_}; ys_ = {round((d_.y0 + d_.y1) / 2) for d_ in rd_}
    lattice_ = None
    if len(rd_) >= 40 and len(xs_) >= 6 and len(ys_) >= 4 and len(rd_) >= 0.7 * len(xs_) * len(ys_):
        lattice_ = fitz.Rect(rd_[0])
        for d_ in rd_:
            lattice_ |= d_
    tri_whole_ = None
    if lattice_ is None and maths_doc(doc):    # (Dhruv round 39, 2025 FM 52 q2) TRIANGLE dot paper (every other row moved
        tri_ = [d_['rect'] for d_ in drs_all if d_.get('fill') is not None and 1.5 <= d_['rect'].width <= 5.5    # half a
                and abs(d_['rect'].width - d_['rect'].height) < 0.6 and seg_r_.intersects(d_['rect'])]           # step) with
        ok_ = False
        if len(tri_) >= 12 and len({round(r_.width, 1) for r_ in tri_}) <= 2:     # one dot size, a real lattice:
            rows_ = {}
            for r_ in tri_:
                rows_.setdefault(round((r_.y0 + r_.y1) / 2), []).append((r_.x0 + r_.x1) / 2)
            full_ = [sorted({round(x_, 0) for x_ in v}) for v in rows_.values()]   # (a dot printed twice: one dot)
            full_ = [v for v in full_ if len(v) >= 2]
            if len(full_) >= 4 and sum(len(v) for v in full_) >= 0.9 * len({(round((r_.x0 + r_.x1) / 2), round((r_.y0 + r_.y1) / 2)) for r_ in tri_}):
                gaps_ = sorted(round(v[i + 1] - v[i], 0) for v in full_ for i in range(len(v) - 1))
                d_ = gaps_[len(gaps_) // 2]                                         # (same step along every row,
                if d_ > 12 and all(abs(g - d_) <= 1.5 for g in gaps_):              # neighbouring rows moved half of it)
                    offs_ = sorted({round(v[0] % d_) for v in full_})
                    ys_ = sorted(rows_)
                    ok_ = len(offs_) >= 2 and any(abs(abs(o - offs_[0]) - d_ / 2) <= 2.5 for o in offs_[1:]) and len(ys_) >= 3
        big_ = [c_ for c_ in cl if c_['r'].width >= 25 and c_['r'].height >= 20]
        if ok_ and sum(1 for r_ in tri_ if any((c_['r'] + (-12, -12, 12, 12)).contains(r_) for c_ in big_)) >= 0.8 * len(tri_):
            ok_ = False        # the pictures already hold the whole lattice (house-of-cards patterns, 2024 ON 61): approved, unchanged
        if ok_:
            lattice_ = fitz.Rect(tri_[0])
            for d_ in tri_:
                lattice_ |= d_
            # (Dhruv round 40: 'it should be whole as a image, partial image is very bad'): each PATCH of dot paper (dots
            # joined at most 1.6 steps apart - text between two patches splits them, 2022 ON 51 q1) and the shapes on it
            # are ONE picture, never a piece of it
            pts_ = list({(round((r_.x0 + r_.x1) / 2, 1), round((r_.y0 + r_.y1) / 2, 1)) for r_ in tri_})
            nn_ = min(h_ for a in pts_ for b in pts_ for h_ in [math.hypot(a[0] - b[0], a[1] - b[1])] if h_ > 3)   # the diagonal step (a dot printed twice is not a step)
            par_ = list(range(len(pts_)))
            def fd_(i):
                while par_[i] != i:
                    par_[i] = par_[par_[i]]; i = par_[i]
                return i
            for i in range(len(pts_)):
                for j in range(i + 1, len(pts_)):
                    if math.hypot(pts_[i][0] - pts_[j][0], pts_[i][1] - pts_[j][1]) <= 1.25 * nn_:
                        par_[fd_(i)] = fd_(j)
            grp_ = {}
            for i, (x_, y_) in enumerate(pts_):
                grp_.setdefault(fd_(i), []).append((x_, y_))
            tri_whole_ = []
            for g_ in grp_.values():
                if len(g_) < 6:
                    continue
                R_ = fitz.Rect(min(x for x, _ in g_) - 2.4, min(y for _, y in g_) - 2.4, max(x for x, _ in g_) + 2.4, max(y for _, y in g_) + 2.4)
                for c_ in cl:
                    if (R_ + (-15, -15, 15, 15)).contains(c_['r']):
                        R_ |= c_['r']
                tri_whole_.append(R_)
    for c in cl:
        r = c['r']
        if r.width < 25 or r.height < 20:
            if maths_doc(doc) and 12 <= r.width and 12 <= r.height:
                smalls_.append(r)          # a one-square diagram: a picture only if it joins a row of diagrams (below)
            continue                                       # a root sign, a tick box, a short rule
        if lattice_ is not None and (lattice_ + (-15, -15, 15, 15)).contains(r):
            continue    # maths: shapes on DOTTY PAPER stay drawn with the dots, no picture (Dhruv, round 35: 2020 ON 51 q2
            #             'if you can draw using lines and dots then no image')
        if any((t & r).get_area() > 0.6 * max(r.get_area(), 1) for t in pre_tables):
            continue                                       # the cluster is (mostly) a ruled table: text + rules (round 28)
        straight = [x for x in c['rs'] if x.width < 1.6 or x.height < 1.6]
        horiz = [x for x in straight if x.height < 1.6]
        if len(straight) == len(c['rs']) and len(horiz) == len(c['rs']):
            continue                                       # only horizontal lines: answer lines
        inside = [t for t in text if fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1']).intersects(r)]
        if maths_doc(doc) and r.height < 40 and r.width < 200 and len(c['rs']) <= 4 and any('=' in t['text'] for t in text
                                                                                    if fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1']).intersects(r + (-60, 0, 0, 0))):
            continue                    # a formula with a root sign ('H = sqrt(h1^2 + D^2)', 2026 MJ 63 q8, Dhruv round 33):
            #                             text + root, never a picture
        if all(getattr(x, 'aligned', False) for x in c['rs']) and len(inside) >= 2 and \
                len({round(x.x0) for x in c['rs'] if x.width < 1.6}) <= 25 and len({round(x.y0) for x in c['rs'] if x.height < 1.6}) <= 25 and \
                all(len(t['text']) < 60 for t in inside):
            vert = [x for x in c['rs'] if x.width < 1.6 and x.height > 5]
            hz = [x for x in c['rs'] if x.height < 1.6 and x.width > 5]
            fills = [x for x in c['rs'] if x.width >= 1.6 and x.height >= 1.6]
            import collections as _c
            vc, hc = _c.Counter(), _c.Counter()
            for x in vert:
                vc[round(x.x0)] += x.height
            for x in hz:
                hc[round(x.y0)] += x.width
            full_v = sum(1 for h_ in vc.values() if h_ >= 0.8 * r.height)
            full_h = sum(1 for w_ in hc.values() if w_ >= 0.8 * r.width)
            if full_v >= 3 and full_h >= 2:
                tables.append(fitz.Rect(r))
                continue                                   # a ruled table of text (column rules top to bottom): stays text + rules
        if not inside and all(getattr(x, 'aligned', False) for x in c['rs']) and r.height < 40:
            boxes_.append(fitz.Rect(r))                    # (kept aside: it may sit beside a diagram, joined below)
            if maths_doc(doc) and abs(r.width - r.height) < 3:
                smalls_.append(fitz.Rect(r))               # (a lone square may be the first diagram of a row, round 35)
            continue                                       # an empty answer box ('FG = [  ]', 2025 MJ 61 q5), no diagram
        if all(getattr(x, 'aligned', False) for x in c['rs']) and max(max(x.width, x.height) for x in c['rs']) <= 42:
            bx_ = []                                       # only small EMPTY boxes on equation lines ('100 = 10 x 10 = 2 x 5
            for x in sorted(c['rs'], key=lambda q_: (q_.y0, q_.x0)):    # x [ ] x [ ]', 2019 ON 53 q1, round 30): answer
                h_ = [b_ for b_ in bx_ if (b_ + (-1.5, -1.5, 1.5, 1.5)).intersects(x)]   # boxes in the text, no diagram
                nb = fitz.Rect(x)
                for b_ in h_:
                    nb |= b_; bx_.remove(b_)
                bx_.append(nb)
            if all(b_.width <= 42 and b_.height <= 42 and not any(
                    b_.contains(fitz.Point((t['x0'] + t['x1']) / 2, (t['y0'] + t['y1']) / 2)) for t in text) for b_ in bx_):
                continue
        if inside and r.height < 120:                      # a boxed formula ('You may find this formula useful', 2014 MJ 62
            edge_ = [x for x in c['rs'] if getattr(x, 'aligned', False) and (abs(x.x0 - r.x0) < 2 or abs(x.x1 - r.x1) < 2
                                                                           or abs(x.y0 - r.y0) < 2 or abs(x.y1 - r.y1) < 2)]
            rest_ = [x for x in c['rs'] if x not in edge_]
            if len(edge_) >= 4 and len(rest_) <= 8 and all(x.height < 22 and x.width < 160 for x in rest_):
                tables.append(fitz.Rect(r))                # q3): text + LaTeX + its box lines, never a picture (round 30)
                continue
        if inside and all(getattr(x, 'aligned', False) for x in c['rs']) and all(
                abs(x.x0 - r.x0) < 2 or abs(x.x1 - r.x1) < 2 or abs(x.y0 - r.y0) < 2 or abs(x.y1 - r.y1) < 2 for x in c['rs']):
            tables.append(fitz.Rect(r))
            continue                                       # a box of words (arc / sector / ...): text + rules, no picture (round 28)
        if maths_doc(doc) and r.height < 60 and len(inside) == 1 and len(inside[0]['text'].strip()) >= 15 \
                and inside[0]['x1'] - inside[0]['x0'] > 0.5 * r.width \
                and (sum(1 for x in c['rs'] if x.height < 1.6 and x.width > 0.8 * r.width) >= 2 or (len(c['rs']) <= 2 and any(
                    abs(x.x0 - r.x0) < 2 and abs(x.x1 - r.x1) < 2 and abs(x.y0 - r.y0) < 2 and abs(x.y1 - r.y1) < 2 for x in c['rs']))) and all(
                min(abs(x.x0 - r.x0), abs(x.x1 - r.x1)) < 3 or min(abs(x.y0 - r.y0), abs(x.y1 - r.y1)) < 3 for x in c['rs']):
            #   (ONE long text line between a full-width top and bottom rule: never a small drawing with a label -
            #    pass 4 dropped a number line, a triangle, cubes, M2)
            tables.append(fitz.Rect(r))                # a formula in a ROUNDED box (corners are curves, not aligned rules:
            continue                                   # 'profit = income ... - his costs', 2022 ON 61 q6, M2): text + box
        # labels touching the drawing (A, B, 68°, x, y, axis numbers) belong to it; sentences do not
        box = fitz.Rect(r)
        wbox_ = [d_['rect'] for d_ in page.get_drawings() if maths_doc(doc) and d_['rect'].width > 100 and d_['rect'].height > 20
                 and [i_[0] for i_ in d_['items']] == ['re'] and not (d_['rect'] & r).get_area()
                 and sum(1 for t in tboxes if d_['rect'].contains(t)) >= 3
                 and not any(d2['rect'] != d_['rect'] and d_['rect'].contains(d2['rect']) for d2 in page.get_drawings())]
        #   (ONE drawn rectangle holding only text: another shape beside a shape is no word box - pass 4 cut 'x cm' labels)
        #   (words in a separate drawn box - the word list under the circle, 2023 MJ 11 q3, M2 - are never its labels)
        for _ in range(3):
            for t in text:
                tb = fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1'])
                if any(w_.contains(tb) for w_ in wbox_):
                    continue
                if re.search(r'NOT TO SCALE|^NOT\s+TO$|^SCALE$', t['text'].strip()) and tb.intersects(box + (-200, -30, 200, 30)):
                    box |= tb
                elif tb.intersects(box + (-14, -12, 14, 12)) and _label_like(t, tb, box, text):
                    box |= tb
        dl = [(''.join(sp['text'] for sp in l_['spans']).strip(), fitz.Rect(l_['bbox']))
              for b_ in page.get_text('dict')['blocks'] for l_ in b_.get('lines', [])]
        for _ in range(2):                              # axis titles printed sideways, tick labels and point names a little further out
            for lt, lb in dl:
                if lt and lb.intersects(box + (-26, -16, 26, 16)) and not lb.intersects(box) and len(lt) <= 22 and y0s - 1 <= lb.y0 \
                        and not any(w_.contains(lb) for w_ in wbox_) \
                        and lb.y1 <= y1s + 1 and not (re.fullmatch(r'\d{1,2}', lt) and lb.x0 < 62) and not DOTS.search(lt) and not MARK.fullmatch(lt) and not (re.fullmatch(r'\d{1,2}', lt) and lb.x0 < 62) and not re.match(r'^\(?[a-z]\)|^\([ivx]+\)', lt) \
                        and not any(abs(ob.y0 - lb.y0) < 2 and len(ot) > 22 for ot, ob in dl):
                    box |= lb
        if any((box & tk).get_area() > 0.3 * box.get_area() for tk in taken):
            continue
        prose = [fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1']) for t in text
                 if len(t['text'].strip()) > 22 or DOTS.search(t['text']) or _sentence(t, text)]
        box = grow_to_ink(page, box, fitz.Rect(CONTENT_X0 - 5, y0s, CONTENT_X1 + 5, y1s), max_grow=120, exclude=prose)
        box = _grow_light(page, box, fitz.Rect(CONTENT_X0 - 5, y0s, CONTENT_X1 + 5, y1s), prose)   # light grey grids too
        grown = fitz.Rect(box)
        for _ in range(2):                              # labels next to what the growing found (axis numbers beside an axis)
            for t in text:
                tb = fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1'])
                if tb.intersects(box + (-14, -12, 14, 12)) and _label_like(t, tb, box, text):
                    box |= tb
            for lt, lb in dl:
                if lt and lb.intersects(box + (-26, -16, 26, 16)) and len(lt) <= 22 and y0s - 1 <= lb.y0 and lb.y1 <= y1s + 1 \
                        and not DOTS.search(lt) and not MARK.fullmatch(lt) and not (re.fullmatch(r'\d{1,2}', lt) and lb.x0 < 62) and not re.match(r'^\(?[a-z]\)|^\([ivx]+\)', lt) \
                        and not any(abs(ob.y0 - lb.y0) < 2 and len(ot) > 22 for ot, ob in dl):
                    box |= lb
        if box != grown:
            box = _grow_light(page, box, fitz.Rect(CONTENT_X0 - 5, y0s, CONTENT_X1 + 5, y1s), prose)
        def band_text(t):                               # the whole printed line: pieces at the same height joined
            same = sorted([o for o in text if abs((o['y0'] + o['y1']) - (t['y0'] + t['y1'])) < 6], key=lambda o: o['x0'])
            return ' '.join(o['text'].strip() for o in same), same
        for t in text:                                  # a sentence touching the crop's top or bottom edge stays outside it
            tb = fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1'])
            bt, same = band_text(t)
            qline = len(bt) > 22 and len(re.findall(r'[A-Za-z]{2,}', bt)) >= 3 or \
                re.match(r'^(\d{1,2}\s+)?\(([a-z]|[ivx]+)\)\s+\S', bt) and min(o['x0'] for o in same) < 110   # '(ii) Sketch ...' (round 28)
            beside = ((tb.y1 <= r.y0 + 2 or tb.y0 >= r.y1 - 2) and (tb.x1 < r.x0 - 14 or tb.x0 > r.x1 + 14) or
                      ('=' in bt and len(bt) > 6 and (tb.y1 <= r.y0 + 1 or tb.y0 >= r.y1 - 1))) and \
                not re.search(r'NOT|SCALE', bt)            # (an equation line above / below the drawing too: 'f(x) = ...')            # a line above / below the drawing and off to its side: question
            #                                                text ('So N(6, 4) = 15 + 4 = 19.' over the pyramid, round 28)
            if not tb.intersects(box) or not (_sentence(t, text) or len(t['text'].strip()) > 22 or qline or beside) or DOTS.search(t['text']):
                continue
            if tb.y0 <= box.y0 + 14 and tb.y1 < box.y0 + 0.5 * box.height:
                box.y0 = tb.y1 + 0.5
            elif tb.y1 >= box.y1 - 14 and tb.y0 > box.y0 + 0.5 * box.height:
                box.y1 = tb.y0 - 0.5
        for t in text:                                  # a stacked formula under / over the drawing ('f(x) = (3x + 2) /
            tb = fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1'])   # ((x + 2)(x - 3))', 2019 ON 43 q12): its '=' line and the
            bt, same = band_text(t)                     # pieces stacked on it stay out together
            if '=' not in bt or len(bt) < 5 or not (tb.y0 >= r.y1 - 1 or tb.y1 <= r.y0 + 1):
                continue
            stack = [o for o in text if fitz.Rect(o['x0'], o['y0'], o['x1'], o['y1']).intersects(
                fitz.Rect(min(x['x0'] for x in same), tb.y0 - 12, max(x['x1'] for x in same) + 60, tb.y1 + 12))]
            if tb.y0 >= r.y1 - 1:
                box.y1 = min(box.y1, min(o['y0'] for o in stack) - 2.5)
            else:
                box.y0 = max(box.y0, max(o['y1'] for o in stack) + 2.5)
        for o in [o for o in out if fitz.Rect(o['bbox']).intersects(box)]:   # crops that overlap after taking labels: one
            box |= fitz.Rect(o['bbox']) + (3, 3, -3, -3)
            out.remove(o)
        out.append({'caption': None, 'page': seg['page'],
                    'bbox': [round(box.x0 - 4, 1), round(max(box.y0 - 1, seg['y0']), 1), round(box.x1 + 6, 1), round(min(box.y1 + 1.5, seg['y1']), 1)]})
    for o in out:                                    # a crop never runs into a table / box of words kept as text (round 28,
        ob = fitz.Rect(o['bbox'])                    # 2019 ON 62 q3: the diagram grew down through the table below it)
        for t in tables:
            if ob.intersects(t) and not t.contains(ob):
                if t.y0 >= ob.y0 + 0.5 * ob.height:
                    ob.y1 = min(ob.y1, t.y0 - 1)
                elif t.y1 <= ob.y0 + 0.5 * ob.height:
                    ob.y0 = max(ob.y0, t.y1 + 1)
        o['bbox'] = [round(v, 1) for v in ob]
    nts_ = [fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1']) for t in text if re.search(r'NOT TO SCALE|^NOT\s+TO$|^SCALE$', t['text'].strip())]
    cands_ = list(tables) + [b_ for b_ in boxes_ if any(n_.y0 < b_.y1 + 30 and n_.y1 > b_.y0 - 30 for n_ in nts_)]
    #   (an empty box joins only on a band with 'NOT TO SCALE': an answer box 'FG = [ ]' never does)
    for t_ in cands_:                                # a plain box with only short labels (a rectangle 'x + 9', '2') beside a
        lab_ = [t for t in text if fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1']).intersects(t_ + (-14, -12, 14, 12))]
        if any(t_ == p_ for p_ in pre_tables) or len(lab_) > 4 or any(len(t['text'].strip()) > 8 for t in lab_):   # diagram on the same band is part of that diagram (round 32,
            continue                                 # 2025 ON 23 q15: the right rectangle was drawn as question lines)
        for o in out:
            A = fitz.Rect(o['bbox'])
            ov = min(A.y1, t_.y1) - max(A.y0, t_.y0)
            gap = max(t_.x0 - A.x1, A.x0 - t_.x1)
            if ov > 0.6 * t_.height and gap < 160 and not any(
                    len(t['text'].strip()) > 22 and fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1']).intersects(
                        fitz.Rect(min(A.x1, t_.x1), max(A.y0, t_.y0), max(A.x0, t_.x0), min(A.y1, t_.y1))) for t in text):
                box_ = A | t_
                for t in lab_:
                    box_ |= fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1'])
                for t in text:                       # its NOT TO SCALE goes with it
                    tb = fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1'])
                    if re.search(r'NOT TO SCALE|^NOT\s+TO$|^SCALE$', t['text'].strip()) and tb.intersects(box_ + (-200, -30, 200, 30)):
                        box_ |= tb
                o['bbox'] = [round(v, 1) for v in box_]
                if t_ in tables:
                    tables.remove(t_)
                break
    merged = True                                    # drawings side by side at one height are ONE picture (Dhruv, round
    while merged:                                    # 30, 2014 MJ 43 q13: 'make that 2 image as one image')
        merged = False
        for a in out:
            for b in out:
                A, B_ = fitz.Rect(a['bbox']), fitz.Rect(b['bbox'])
                ov = min(A.y1, B_.y1) - max(A.y0, B_.y0)
                if a is not b and ov > 0.7 * min(A.height, B_.height) and 0 <= B_.x0 - A.x1 < 60 and not any(
                        (fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1']) & fitz.Rect(A.x1, max(A.y0, B_.y0), B_.x0, min(A.y1, B_.y1))).get_area() > 4
                        and len(t['text'].strip()) > 22 for t in text):
                    a['bbox'] = list(A | B_); out.remove(b); merged = True
                    break
            if merged:
                break
    if maths_doc(doc):          # one cluster holding two pictures stacked closer than 10 pt, each with its own text line
        for o in list(out):     # beside it ('Step 1 ...' / 'Step 2 ...', 2023 MJ 53 q3 / 63 q3): split at the empty band
            O = fitz.Rect(o['bbox'])
            side = sorted((t['y0'] + t['y1']) / 2 for t in text if len(t['text'].strip()) >= 15
                          and (t['x1'] < O.x0 - 4 or t['x0'] > O.x1 + 4) and O.y0 - 20 <= (t['y0'] + t['y1']) / 2 <= O.y1)
            if len(side) < 2 or side[-1] - side[0] < 0.3 * O.height:
                continue
            ink = [r for r in items if (r & O).get_area() > 0 or O.contains(r)]
            ink += [fitz.Rect(t['x0'], t['y0'] + 0.25 * (t['y1'] - t['y0']), t['x1'], t['y1'] - 0.2 * (t['y1'] - t['y0']))
                    for t in text if O.contains(fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1']))]   # (glyph height, not line box)
            best = None
            for y in range(int(max(side[0], O.y0)) + 20, int(side[-1])):
                if not any(r.y0 - 1 < y < r.y1 + 1 for r in ink):
                    best = y if best is None or abs(y - (side[0] + side[-1]) / 2) < abs(best - (side[0] + side[-1]) / 2) else best
            if best is None:
                continue
            up = [r for r in ink if r.y1 <= best]; dn = [r for r in ink if r.y0 >= best]
            if not up or not dn or min(max(r.y1 for r in up) - min(r.y0 for r in up), max(r.y1 for r in dn) - min(r.y0 for r in dn)) < 40:
                continue
            u_, d_ = fitz.Rect(up[0]), fitz.Rect(dn[0])
            for r in up: u_ |= r
            for r in dn: d_ |= r
            o['bbox'] = [round(v, 1) for v in u_]
            out.insert(out.index(o) + 1, dict(o, bbox=[round(v, 1) for v in d_]))
    if maths_doc(doc):          # a box of words printed under (or over) a diagram, closer than the 10 pt cluster gap: the
        for o in list(out):     # crop took it ('an obtuse / a chord / ...' under the circle, 2023 MJ 11 q3, M2) -> the box
            O = fitz.Rect(o['bbox'])                   # is text + rules, the crop keeps the drawing only
            ink = [r for r in items if (O + (-3, -3, 3, 3)).intersects(r) or (O + (-3, -3, 3, 3)).contains(r)]
            for bx in [r for r in ink if r.width > 0.6 * O.width and r.height > 20]:     # a drawn box ('re')
                txt_in = [t for t in text if bx.contains(fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1']))]
                hi = [r for r in ink if r is not bx and r.y1 < bx.y0 - 4]
                if len(txt_in) >= 3 and hi and all(r is bx or r.y1 < bx.y0 - 4 or bx.contains(r) for r in ink):
                    H = fitz.Rect(hi[0])
                    for r in hi:
                        H |= r
                    for t in text:
                        tb = fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1'])
                        if O.contains(tb) and tb.y1 < bx.y0 - 1 and tb.intersects(H + (-14, -12, 14, 12)):
                            H |= tb
                    H = H + (-1.5, -1.5, 1.5, 1.5)        # the stroke's width (the circle's bottom was shaved flat)
                    o['bbox'] = [round(v, 1) for v in H]
                    tables.append(fitz.Rect(bx))
                    break
    def own_side_text(A, B_):                        # stacked crops that each have their own text line beside them
        side = [fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1']) for t in text if len(t['text'].strip()) >= 15]  # ('Step 1
        side = [t for t in side if t.x1 < min(A.x0, B_.x0) - 4 or t.x0 > max(A.x1, B_.x1) + 4]   # Draw a square ...' /
        inA = any(A.y0 - 20 <= (t.y0 + t.y1) / 2 <= A.y1 for t in side)                # 'Step 2 Fill ...' beside two
        inB = any(B_.y0 - 20 <= (t.y0 + t.y1) / 2 <= B_.y1 for t in side)              # grids, 2023 MJ 53 q3 / 63 q3):
        return maths_doc(doc) and inA and inB                                          # two pictures (M2 round 34)
    if maths_doc(doc):                               # a tree printed as two clusters (branches end at their labels, the
        merged = True                                # '0.80 / wakes before 7am' labels between): one picture when only short
        while merged:                                # labels lie between them (2023 MJ 32 q11 tree in 2 crops, M2)
            merged = False
            for a in out:
                for b in out:
                    A, B_ = fitz.Rect(a['bbox']), fitz.Rect(b['bbox'])
                    hov = min(A.x1, B_.x1) - max(A.x0, B_.x0)
                    if a is b or not (0 <= B_.y0 - A.y1 < 20) or hov < 0.3 * min(A.width, B_.width) or own_side_text(A, B_):
                        continue
                    if any(any(abs(d_['rect'].x0 - X.x0) < 4 and abs(d_['rect'].x1 - X.x1) < 4 and abs(d_['rect'].y0 - X.y0) < 4
                               and abs(d_['rect'].y1 - X.y1) < 4 for d_ in page.get_drawings()) for X in (A, B_)):
                        continue        # one of them is a single drawn box (a word list, 2023 MJ 11 q3): no tree half
                    gapr = fitz.Rect(min(A.x0, B_.x0) - 120, A.y1, max(A.x1, B_.x1), B_.y0)
                    ends_ = lambda X: [pt for d_ in page.get_drawings() if (X + (-8, -8, 8, 8)).intersects(d_['rect'])
                                       for i_ in d_['items'] if i_[0] == 'l' for pt in i_[1:3] if (X + (-8, -8, 8, 8)).contains(pt)]
                    eA, eB = ends_(A), ends_(B_)
                    def at_(pts, x, t):
                        return any(abs(pt.x - x) < 8 and t['y0'] - 6 < pt.y < t['y1'] + 6 for pt in pts)
                    def at2_(pts, x, t):          # a branch leaves a little right of its label
                        return any(0 <= pt.x - x < 25 and t['y0'] - 30 < pt.y < t['y1'] + 30 for pt in pts)
                    node = any((at_(eA, t['x0'], t) and at2_(eB, t['x1'], t)) or (at_(eB, t['x0'], t) and at2_(eA, t['x1'], t))
                               for t in text if len(t['text'].strip()) <= 25)
                    #   (a tree NODE: a branch of one crop ends at a label and a branch of the other starts at it - never
                    #    just two drawings close together: pass 4 merged grid rows and diagram pairs, M2)
                    if node and not any((fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1']) & gapr).get_area() > 4 and len(t['text'].strip()) > 22
                               for t in text):
                        a['bbox'] = list(A | B_); out.remove(b); merged = True
                        break
                if merged:
                    break
    merged = True                                    # crops that touch or overlap are one diagram (round 27: '2 images')
    while merged:
        merged = False
        for a in out:
            for b in out:
                if a is not b and (fitz.Rect(a['bbox']) + (-3, -3, 3, 3)).intersects(fitz.Rect(b['bbox'])) \
                        and not own_side_text(fitz.Rect(a['bbox']), fitz.Rect(b['bbox'])):
                    a['bbox'] = list(fitz.Rect(a['bbox']) | fitz.Rect(b['bbox'])); out.remove(b); merged = True
                    break
            if merged:
                break
    if out:
        out += [{'caption': None, 'page': seg['page'], 'bbox': [round(r_.x0 - 4, 1), round(r_.y0 - 1, 1), round(r_.x1 + 4, 1), round(r_.y1 + 1.5, 1)], 'small_': True} for r_ in smalls_]
    merged = True     # (Dhruv, round 35, 2020 ON 51 q2) diagrams SIDE BY SIDE or ONE ABOVE THE OTHER with no text or other
    while merged:     # break between them are one picture; with text between them they stay separate
        merged = False
        for a in out:
            for b in out:
                if a is b:
                    continue
                A, B_ = fitz.Rect(a['bbox']), fitz.Rect(b['bbox'])
                if A.x0 > B_.x0 if abs(min(A.y1, B_.y1) - max(A.y0, B_.y0)) > 0 else A.y0 > B_.y0:
                    continue
                vo = min(A.y1, B_.y1) - max(A.y0, B_.y0); ho = min(A.x1, B_.x1) - max(A.x0, B_.x0)
                if vo >= 0.5 * min(A.height, B_.height) and 0 < B_.x0 - A.x1 < 200:
                    gap = fitz.Rect(A.x1, max(A.y0, B_.y0), B_.x0, min(A.y1, B_.y1))
                elif ho >= 0.5 * min(A.width, B_.width) and 0 < B_.y0 - A.y1 < 60:
                    gap = fitz.Rect(max(A.x0, B_.x0), A.y1, min(A.x1, B_.x1), B_.y0)
                else:
                    continue
                if any((fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1']) & gap).get_area() > 1 for t in text) or \
                        any((tb & gap).get_area() > 1 for tb in tables):
                    continue
                a['bbox'] = list(A | B_); a['row_'] = True; a['small_'] = a.get('small_') and b.get('small_'); out.remove(b); merged = True
                break
            if merged:
                break
    out = [a for a in out if not a.pop('small_', False)]
    for a in out:          # ... and the caption lines under them ('Height = 2 squares') are inside whole, never cut through
        if not a.pop('row_', False):
            continue
        A = fitz.Rect(a['bbox']); grown = True
        while grown:
            grown = False
            for t in text:
                T = fitz.Rect(t['x0'], t['y0'], t['x1'], t['y1'])
                if T.x0 >= A.x0 - 5 and T.x1 <= A.x1 + 60 and T.y0 < A.y1 + 12 and (T.y1 > A.y1 + 0.5 or (T.x1 > A.x1 + 0.5
                        and T.y0 < A.y1 - 1)) and T.y1 <= y1s and len(t['text'].strip()) < 45 \
                        and not re.search(r'\[\s*\d+\s*\]|\.{4}', t['text']) \
                        and not re.match(r'^\((?:[a-h]|[ivx]+)\)', t['text'].strip()):     # (never a mark '[2]' or answer dots)
                    A.y1 = max(A.y1, T.y1 + 1); A.x1 = max(A.x1, T.x1 + 1); grown = True
        a['bbox'] = list(A)
    for tw_ in (tri_whole_ or []):             # each whole patch of triangle dot paper as one picture (round 40)
        out = [o for o in out if not fitz.Rect(o['bbox']).intersects(tw_)]
        out.append({'caption': None, 'page': seg['page'],
                    'bbox': [round(tw_.x0 - 4, 1), round(max(tw_.y0 - 4, seg['y0']), 1),
                             round(tw_.x1 + 4, 1), round(min(tw_.y1 + 4, seg['y1']), 1)]})
    if tri_whole_:
        out.sort(key=lambda o: (o['bbox'][1], o['bbox'][0]))
    return out


def find_figures(doc, seg, lines):
    """Captioned figures (Fig. 1.1 / Table 2.1) inside a segment: band from the prose above to the caption."""
    page = doc[seg['page']]
    top, bottom = page_bounds(page)
    figs = []
    from layout import dark_mask
    mk = dark_mask(page)
    def inked(l):        # invisible text (an OCR layer: 'Fig. 12' in Courier, 2004 ON 02 q12) prints nothing and is no caption
        return bool(mk[int(l['y0'] * ZOOM):int(l['y1'] * ZOOM) + 1, int(l['x0'] * ZOOM):int(l['x1'] * ZOOM) + 1].any())
    caps = [l for l in lines if CAPTION.match(l['text']) and inked(l)]
    marks_text = [fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1']) for l in lines
                  if MARK.fullmatch(l['text'].strip()) or TOTAL.fullmatch(l['text'].strip()) or DOTS.search(l['text'])]
    drawings = [r for r in ink_boxes(page, top, bottom) if seg['y0'] <= r.y0 and r.y1 <= seg['y1'] + 1
                and not any(abs(r.x0 - m.x0) < 1 and abs(r.y0 - m.y0) < 1 and abs(r.x1 - m.x1) < 1 for m in marks_text)]
    # side-by-side captions printed as one text line were split by segment_text: split their ink box too
    split = []
    for r in drawings:
        parts = [fitz.Rect(c['x0'], c['y0'], c['x1'], c['y1']) for c in caps
                 if abs(c['y0'] - r.y0) < 1.5 and r.x0 - 1 <= c['x0'] and c['x1'] <= r.x1 + 1]
        split += parts if len(parts) >= 2 else [r]
    drawings = split
    long_lines = [l for l in lines if len(l['text']) >= 25]
    para_x0 = [l['x0'] for l in lines if len(l['text']) >= 45]       # left edges of real paragraphs
    text_boxes = [fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1']) for l in lines]
    frames = [r for r in drawings if r.width < 0.9 * page.rect.width and r.height > 18
              and not any(abs(r.x0 - t.x0) < 1 and abs(r.y0 - t.y0) < 1 for t in text_boxes)]
    vrules = [r for r in drawings if r.width <= 1.5 and r.height > 5]
    def in_grid(l):               # a cell of a ruled table: vertical rules on both sides at that height
        ym = (l['y0'] + l['y1']) / 2
        span = [r for r in vrules if r.y0 - 1 <= ym <= r.y1 + 1]
        return any(r.x0 <= l['x0'] + 1 for r in span) and any(r.x0 >= l['x1'] - 1 for r in span)
    def prose_like(l):            # a sentence of the question, not an axis title or label inside a figure
        if in_grid(l):
            return False
        if DOTS.search(l['text']):
            return False          # an answer line ('Vs = .........') can sit beside a figure
        lr = fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1'])
        if any(f.contains(lr) for f in frames):
            return False          # text printed inside a drawn box (a notice, a label) is part of the figure
        words = len(re.findall(r'[A-Za-z]{2,}', l['text']))
        return len(l['text']) >= 45 or (len(l['text']) >= 25 and words >= 4 and any(abs(l['x0'] - x) < 2.5 for x in para_x0))
    bullets = [l for l in lines if l['text'].lstrip().startswith('•')
               and not any(f.contains(fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1'])) for f in frames)]
    def bullet_item(l):           # '• metre ruler': a list item of the question, never part of a figure
        return l in bullets or any(abs(l['y0'] - b['y0']) < 2.5 and 0 < l['x0'] - b['x0'] < 40 for b in bullets)
    caps = [c for c in caps if not in_grid(c)]       # 'Fig. 5.2' written in a table cell is a reference, not a caption
    for cap in caps:
        is_table = cap['text'].startswith('Table')
        prose_above = [l for l in lines if l['y1'] <= cap['y0'] and not DOTS.search(l['text'])
                       and not re.fullmatch(r'[\s\d.,+—–−-]*(o?C|°C)?', l['text'].strip())    # a scale '−10 0 10 … 110 °C' is part of the figure
                       and (len(re.sub(r'\W', '', l['text'])) > 2 or re.match(r'\s*(\(?[a-z]+\)|\d{1,2})\s', l['text'] + ' '))   # 'C      D' labels (2007 MJ 05 Fig 3.1)
                       and (prose_like(l) or bullet_item(l) or (re.match(r'^(\d{1,2}|\([a-z]+\))\s', l['text']) and l['x0'] < 110)
                                                                    or (re.fullmatch(r'\([a-z]+\)', l['text'].strip()) and l['x0'] < 110)
                                                                    or re.fullmatch(r'Method \d', l['text'].strip())
                                                                    or (len(l['text'].split()) >= 4 and l['text'].rstrip().endswith('.')
                                                                        and any(abs(o['y0'] - l['y0']) < 3 and re.fullmatch(r'\[\d{1,2}\]', o['text'].strip()) for o in lines))   # 'Draw the best curve for these points.   [2]'
                                                                    or (l['x0'] <= 76 and l['text'].rstrip().endswith('.'))
                                                                    or (l['text'].rstrip().endswith(('.', ':')) and l['x0'] < 130 and any(abs(l['x0'] - o['x0']) < 2 for o in long_lines if o is not l)))]
        for l in sorted(lines, key=lambda l: l['y0']):    # last line of a sentence ('Fig. 2.2.' after a long line)
            if l['y1'] <= cap['y0'] and l not in prose_above and re.search(r'[a-z]', l['text']) and \
                    l['text'].rstrip()[-1:] in '.:?' and any(0 < l['y0'] - p['y0'] < 1.6 * (l['y1'] - l['y0'])
                                                             and p['x0'] - 3 <= l['x0'] <= p['x0'] + 70 for p in prose_above):
                prose_above.append(l)
            elif l['y1'] <= cap['y0'] and l not in prose_above and re.search(r'\bFig\. \d+\.\d+\.?$', l['text'].rstrip()) and \
                    not CAPTION.match(l['text']) and any(abs(l['x0'] - p['x1']) < 8 and p['y0'] - 6 < l['y0'] < p['y1']
                                                         for p in prose_above) and subjects.is_alevel(subjects.path_syl(doc.name) or ''):
                prose_above.append(l)     # 9702 (A3, 511): '(b) Values of n, I and 1/n are given in Fig. 2.2.' split at the
                #   stacked fraction: the right half ('n are given in Fig. 2.2.', same row) is the sentence's end, not a label
        for l in lines:   # the denominator of an inline fraction at the end of a sentence ('ρ = m/VA'), hanging below it
            if l['y1'] <= cap['y0'] and l not in prose_above and 0 < len(l['text'].replace(' ', '')) <= 4 and \
                    re.search(r'[A-Za-z0-9]', l['text']) and any(
                        p['y0'] < l['y0'] < p['y1'] < l['y1'] and len(p['text']) >= 45
                        and p['x1'] - 15 <= l['x0'] <= p['x1'] + 2 and l['x1'] <= p['x1'] + 8 for p in prose_above):
                prose_above.append(l)
        rules = [r for r in drawings if not any(abs(r.x0 - t.x0) < 1 and abs(r.y0 - t.y0) < 1 for t in text_boxes)]
        grid_below = [r for r in rules if cap['y1'] - 1 <= r.y0 <= cap['y1'] + 18]   # 2010 MJ 52: table 15 pt under its caption
        grid_above = [r for r in rules if cap['y0'] - 30 <= r.y1 <= cap['y0'] + 1]
        if is_table and (grid_below or not grid_above):
            # table caption sits above the table (the usual case)
            prose_below = [l for l in lines if l['y0'] > cap['y1'] + 4 and len(l['text']) > 40
                           and not DOTS.search(l['text']) and not in_grid(l)]
            band = (cap['y0'] - 2, (min(l['y0'] for l in prose_below) - 4) if prose_below else seg['y1'])
        else:          # figure caption, or a table captioned underneath (table drawn just above, nothing below)
            band = ((max(l['y1'] for l in prose_above) + 2) if prose_above else seg['y0'], cap['y1'] + 2)
            # figures stacked with no sentence between them: each caption closes its own figure, so this
            # figure starts below the previous 'Fig.' caption (one caption = one figure, however many drawings)
            prev = [c['y1'] for c in caps if c is not cap and c['y1'] <= cap['y0'] and not c['text'].startswith('Table')]
            if prev and max(prev) + 2 > band[0]:
                band = (max(prev) + 2, band[1])
        # figures side by side, each with its own caption on the same row: one caption = one figure, so
        # split the row halfway between neighbouring captions (one caption under several drawings = one figure)
        cx = (cap['x0'] + cap['x1']) / 2
        row = sorted((c['x0'] + c['x1']) / 2 for c in caps if abs(c['y0'] - cap['y0']) < 4)
        k = row.index(cx) if cx in row else 0
        def gap(a, b):
            """Where to split two side-by-side figures whose captions are centred at a and b: among the empty
            columns between them, the one that leaves each caption best centred under its own drawing."""
            from layout import dark_mask
            mk = dark_mask(page)
            ya, yb = int(max(0, band[0]) * ZOOM), int(band[1] * ZOOM)
            colsum = mk[ya:yb].sum(axis=0)
            lo, hi = int(a * ZOOM), int(b * ZOOM)
            cols = colsum[lo:hi]
            if not len(cols):
                return (a + b) / 2
            m = cols.min()
            # never split inside a printed word: the gaps between letters of a label ('clamp') are empty
            # columns too, and a split there hands the label to the wrong figure
            words = [(l['x0'] * ZOOM, l['x1'] * ZOOM) for l in lines
                     if l['y1'] >= band[0] and l['y0'] <= band[1] and l is not cap and not CAPTION.match(l['text'])]
            def in_word(x):
                return any(w0 < x < w1 for w0, w1 in words)
            runs, start = [], None
            for i, v in enumerate(list(cols) + [m + 1]):
                if v == m and start is None:
                    start = i
                elif v != m and start is not None:
                    runs.append((start + i - 1) / 2); start = None
            runs = [r for r in runs if not in_word(lo + r)] or runs
            inked = [i for i, v in enumerate(colsum) if v]
            def score(c):
                x = lo + c
                left = [i for i in inked if int(CONTENT_X0 * ZOOM) <= i < x]
                right = [i for i in inked if x <= i < int(CONTENT_X1 * ZOOM)]
                if not left or not right:
                    return 1e9
                # only the ink between the neighbouring captions' outer limits counts (with a third figure
                # beside them, halfway to its caption: its ink must not pull this figure's centre)
                ia, ib = row.index(a), row.index(b)
                la = (row[ia - 1] + a) / 2 if ia > 0 else 2 * a - b
                rb = (b + row[ib + 1]) / 2 if ib + 1 < len(row) else 2 * b - a
                left_in = [i for i in left if i >= int(la * ZOOM)] or left
                right_in = [i for i in right if i <= int(rb * ZOOM)] or right
                lc = (left_in[0] + left_in[-1]) / 2
                rc = (right_in[0] + right_in[-1]) / 2
                return abs(lc - a * ZOOM) + abs(rc - b * ZOOM)
            best = min(runs, key=score)
            return (lo + best) / ZOOM
        xa = gap(row[k - 1], cx) if k > 0 else 0
        xb = gap(cx, row[k + 1]) if k + 1 < len(row) else page.rect.width
        strip = fitz.Rect(0, band[0] - 1, page.rect.width, band[1] + 1)
        grown = [fitz.Rect(r.x0 - 1, r.y0 - 1, r.x1 + 1, r.y1 + 1) for r in drawings]   # lines have zero height
        # a drawing belongs to the caption whose column holds its centre and is kept whole (side-by-side
        # figures may overlap a little; cutting a drawing in two would be worse)
        inside = [tight_ink(page, g & strip, marks_text) for g in grown
                  if g.y1 >= strip.y0 and g.y0 <= strip.y1 and not (g & strip).is_empty and xa <= (g.x0 + g.x1) / 2 <= xb]
        inside = [r for r in inside if r is not None]       # what is printed, inside the band
        if not inside:
            continue
        if xa > 0 or xb < page.rect.width:
            # side by side: also take drawings joined to this figure (a leader line reaching across the split)
            # and the labels at the end of those lines ('measuring cylinder' printed beside the next figure)
            for _ in range(3):
                more = [tight_ink(page, g & strip, marks_text) for g in grown
                        if not (g & strip).is_empty and not (xa <= (g.x0 + g.x1) / 2 <= xb)
                        and any((g + (-.5, -.5, .5, .5)).intersects(r) for r in inside)]
                more = [r for r in more if r is not None and not any(abs(r.x0 - o.x0) < .1 and abs(r.y0 - o.y0) < .1 for o in inside)]
                if not more:
                    break
                inside += more
            for l in lines:
                lr = fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1'])
                if band[0] <= lr.y0 and lr.y1 <= band[1] + 1 and l is not cap and not CAPTION.match(l['text']) \
                        and not (xa <= (lr.x0 + lr.x1) / 2 <= xb) and any((lr + (-3, -3, 3, 3)).intersects(r) and min(r.width, r.height) < 3 for r in inside):
                    inside.append(lr)
        x0 = min(r.x0 for r in inside); x1 = max(r.x1 for r in inside)
        y0 = min(r.y0 for r in inside); y1 = max(r.y1 for r in inside)
        top_lim = max(seg['y0'], band[0] - 1)
        mg = 80
        if prose_above and int((re.search(r'/((?:19|20)\d\d)-', doc.name or '') or [0, '9999'])[1]) < 2013 and \
                not any(l['x0'] < x1 - 2 and l['x1'] > x0 + 2 for l in prose_above if l['y1'] > band[0] - 30):
            top_lim = seg['y0']             # pre-2013: every sentence above sits BESIDE the figure (2008 MJ 02 Fig 4.1, text in a column;
                                            # 2012 MJ 22/23 q4 the cliff, round 26 - the crop had lost its top half)
            mg = 400                        # a tall figure beside a column of text: grow as far as its ink goes
        elif prose_above and int((re.search(r'/((?:19|20)\d\d)-', doc.name or '') or [0, '9999'])[1]) < 2009:     # pre-2009: a figure printed close under its sentence (thermometer
            top_lim = max(seg['y0'], max(l['y1'] for l in prose_above) - 2.5)   # 2006 MJ 06 q4) may reach into the line's descent
        if prose_above:      # the sentence that closes the band sits BESIDE the figure (bottles next to the question text): its top may rise past it
            last = max(prose_above, key=lambda l: l['y1'])
            if last['x1'] < x0 - 2 or last['x0'] > x1 + 2:
                top_lim = seg['y0']
        g = grow_to_ink(page, fitz.Rect(x0, y0, x1, y1), fitz.Rect(max(CONTENT_X0, min(xa, x0)), top_lim, min(CONTENT_X1, max(xb, x1)), min(seg['y1'], band[1] + 1)),
                        exclude=[_beside_part(l, x0, x1, rules) if mg > 80 else fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1']) for l in prose_above]
                        + ([fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1']) for l in lines if re.fullmatch(r'\d{1,2}', l['text'].strip()) and l['x0'] < 60]
                           if mg > 80 else []), max_grow=mg)    # the question number beside a tall figure (2008 MJ 02 q4) is not ink of it
        x0, y0, x1, y1 = g.x0, g.y0, g.x1, g.y1
        if mg > 80:                     # beside a column of text: a label the crop's edge runs through is taken whole
            for _ in range(2):          # ('basket of' half outside, 2012 MJ 22 q4, round 26 - its line was read together
                for r in drawings:      # with the question text beside the figure, so it was never inside the band)
                    if r.x0 < x1 and r.x1 > x0 and (r.x0 < x0 or r.x1 > x1) and r.y0 >= y0 - 1 and r.y1 <= y1 + 1 \
                            and r.x1 - r.x0 < 120 and r.x0 >= CONTENT_X0:
                        x0, x1 = min(x0, r.x0), max(x1, r.x1)
        for l in lines:                 # answer lines printed inside the figure ('nebula which contains .......')
            if DOTS.search(l['text']) and l['y0'] >= y0 - 2 and l['y1'] <= y1 + 2 and l['x0'] < x1 and l['x1'] > x0:
                x0, x1 = min(x0, l['x0']), max(x1, l['x1'])
        top_ = max(y0 - 3, seg['y0'])
        for l in lines:                 # a question number at the top-left corner of the crop (2008 MJ 02 Fig 4.1): stays out
            if re.fullmatch(r'\d{1,2}', l['text'].strip()) and l['x0'] < 60 and l['x1'] > x0 - 3 and l['y0'] < top_ < l['y1'] and l['y1'] <= y0 + 2:
                top_ = l['y1'] + 0.3
        figs.append({'caption': cap['text'], 'page': seg['page'],
                     'bbox': [round(x0 - 3, 1), round(top_, 1), round(x1 + 3, 1),
                              round(min(y1 + 3, seg['y1']), 1)]})    # a crop never reaches past its piece
        if cap.get('split'):
            figs[-1]['_row'] = round(cap['y0'])
    # captions split from one printed line: when the drawings are joined (a bench line under both, labels
    # printed between them) the crops run into each other; then each caption gets the whole row of figures
    # rather than a crop that cuts the neighbour (or a label) in two
    rows = {}
    for f in figs:
        if '_row' in f:
            rows.setdefault(f.pop('_row'), []).append(f)
    for row in rows.values():
        row.sort(key=lambda f: f['bbox'][0])
        if any(p['bbox'][2] - q['bbox'][0] > 12 for p, q in zip(row, row[1:])):
            u = [min(f['bbox'][0] for f in row), min(f['bbox'][1] for f in row),
                 max(f['bbox'][2] for f in row), max(f['bbox'][3] for f in row)]
            for f in row:
                f['bbox'] = list(u)
    return figs


def mcq_options(lines):
    """Options A-D: the last A<B<C<D run of bold letters; text is whatever follows on the same row."""
    cands = [l for l in lines if re.fullmatch(r'[ABCD]', l['text']) or
             (re.match(r'^[ABCD]\s', l['text']) and 64 <= l['x0'] <= 82)]
    cands.sort(key=lambda d: (round(d['y0']), d['x0']))
    chosen, want, limit = {}, 'DCBA', len(cands)
    for letter in want:
        idx = max((i for i in range(limit) if cands[i]['text'][0] == letter), default=None)
        if idx is None:
            break
        chosen[letter], limit = cands[idx], idx
    labels = list(chosen.values())
    opts = {}
    for letter, lab in chosen.items():
        if len(lab['text']) > 1:
            opts[letter] = lab['text'][1:].strip(); continue
        row_next = [o['x0'] for o in labels if abs(o['y0'] - lab['y0']) < 3 and o['x0'] > lab['x0']]
        limit_x = min(row_next) if row_next else 1e9
        same = [l for l in lines if abs(l['y0'] - lab['y0']) < 3.5 and lab['x1'] < l['x0'] < limit_x and l is not lab]
        opts[letter] = ' '.join(l['text'] for l in sorted(same, key=lambda d: d['x0'])).strip()
    return [{'label': k, 'text': opts[k]} for k in 'ABCD' if k in opts]


def node_for(tree, path):
    node = tree
    for depth in range(1, len(path)):
        label = path[depth]
        kids = node.setdefault('parts', [])
        found = next((k for k in kids if k['label'] == label), None)
        if not found:
            found = {'label': label, 'segments': [], 'text': '', 'marks': 0}
            kids.append(found)
        node = found
    return node


def extract(pdf_path, syllabus, year, session, pv):
    doc = fitz.open(pdf_path)
    meta = paper_meta(doc, syllabus, year, session, pv)
    bnds = boundaries(doc)
    segs = [s for s in (trim(doc, s) for s in raw_segments(doc, bnds)) if s]
    if subjects.subject(syllabus)['maths_text']:
        segs = maths_paper_parts(doc, bnds, segs, meta)
    if subjects.rule(syllabus, 'data_sheet'):     # chemistry periodic table / 9702 data + formulae pages (ALEVEL_PLAN A3)
        ds = []
        for p in range(1, len(doc)):
            k = data_page_kind(doc[p])
            if k:
                top, bottom = page_bounds(doc[p])
                ds.append({'kind': k, 'page': p + 1, 'bbox': [0.0, round(top, 1), round(doc[p].rect.width, 1), round(bottom, 1)]})
        if ds:
            meta['data_sheet'] = ds
    sid = f"{syllabus}_{year}{session}_{pv}"
    questions = {}
    for s in segs:
        qn = s['path'][0]
        q = questions.setdefault(qn, {'id': f'{sid}_q{qn:02d}', 'number': qn, 'segments': [], 'text': '',
                                     'marks': 0, 'figures': [], 'review': {'reasons': []}})
        lines = segment_text(doc, s)
        if subjects.is_chem(syllabus) and int(str(year)[:4]) < 2005 and s['continued'] and len(s['path']) > 1 and lines \
                and not any(MARK.search(l['text']) or '....' in l['text'] for l in lines) \
                and all(len(l['text']) <= 25 for l in lines):
            def _grid_part(n_, path_):          # (C8, 2003 MJ 06 q5) a graph grid printed on the page after the last
                for k_ in n_.get('parts', []):  # part ('plotted on the grid (opposite)') goes with the part that says
                    p_ = path_ + (k_['label'],) #  'on the grid', not with the last part it happened to follow
                    if re.search(r'\bon the grid\b', k_.get('text', '')) and not k_.get('parts'):
                        return p_
                    r_ = _grid_part(k_, p_)
                    if r_:
                        return r_
            gp_ = _grid_part(q, (qn,))
            if gp_ and gp_ != tuple(s['path']):
                s = dict(s, path=gp_)
        node = node_for(q, s['path'])
        body = '\n'.join(strip_label(l['text'], s['path']) if i == 0 and not s['continued'] else l['text']
                         for i, l in enumerate(lines) if not CAPTION.match(l['text']))
        marks = sum(int(m) for l in lines for m in MARK.findall(l['text']) if not TOTAL.search(l['text']))
        total = [int(m) for l in lines for m in TOTAL.findall(l['text'])]
        if total:
            q['total_marks'] = total[-1]
        node['text'] = (node['text'] + '\n' + body).strip()
        node['marks'] += marks
        seg_rec = {'page': s['page'] + 1, 'bbox': s['bbox'], 'continued': s['continued'],
                   'answer_space': answer_space(lines, s)}
        node['segments'].append(seg_rec)
        found = find_figures(doc, s, lines)
        if subjects.subject(syllabus)['maths_text'] or ((_chem_nocap(doc, syllabus) or (subjects.is_chem(syllabus) and int(str(year)[:4]) < 2015)) and   # maths diagrams carry no 'Fig.' caption; chemistry < 2015: also papers with SOME captions (2014 MJ 22 q4 graph, C5 r60; 2015+ approved without: a wider gate made tables of drawings pictures, against round 41, and half pictures in 2015)
                                                        (not meta.get('is_mcq') if int(str(year)[:4]) < 2015 else int(str(pv)[0]) not in subjects.subject(syllabus).get('mcq_papers', ())) and str(pv) != '01'):   # (C5 r60: paper 2 before 2016 is theory, not MCQ)   # (old '01' = MCQ paper 1, 405)
            # (ERROR_PATTERNS 68); nor do chemistry papers before 2023 (C2b, ERROR_PATTERNS 355: 0 figures in every theory /
            # practical paper of 2015 MJ and 2021-2022 - the diagrams were loose lines + text, rotated labels broken)
            dg_ = diagrams(doc, s, lines, found)
            if subjects.is_chem(syllabus):         # drawings of one row side by side are ONE picture: a small one between
                mg_ = []                           # them was lost ('B' of five atoms A-E, 2022 FM 32 q1a; C2b 355)
                for f in sorted(dg_, key=lambda g: (g['page'], g['bbox'][0])):
                    o_ = next((m for m in mg_ if m['page'] == f['page'] and
                               min(m['bbox'][3], f['bbox'][3]) - max(m['bbox'][1], f['bbox'][1]) >
                               0.8 * min(m['bbox'][3] - m['bbox'][1], f['bbox'][3] - f['bbox'][1])), None)
                    if o_ is None:
                        mg_.append(dict(f))
                    else:
                        o_['bbox'] = [min(o_['bbox'][0], f['bbox'][0]), min(o_['bbox'][1], f['bbox'][1]),
                                      max(o_['bbox'][2], f['bbox'][2]), max(o_['bbox'][3], f['bbox'][3])]
                dg_ = mg_
            for k, f in enumerate(dg_, 1):
                if not subjects.subject(syllabus)['maths_text']:     # chemistry: a mark '[2]' / '[Total: 8]' line is never part of the picture
                    fb_ = fitz.Rect(f['bbox'])
                    hseg_, vseg_ = {}, {}            # ruled TABLE: full-width horizontal rules (one by one, as the frame of
                    for d_ in doc[f['page']].get_drawings():          # one drawing, or cell by cell: 2022 MJ 61 q2, 2015 MJ 51 q2)
                        for it_ in d_['items']:
                            if it_[0] == 'l':
                                p_, q_ = it_[1], it_[2]
                                if abs(p_.y - q_.y) < 1:
                                    hseg_.setdefault(round(p_.y), []).append((min(p_.x, q_.x), max(p_.x, q_.x)))
                                elif abs(p_.x - q_.x) < 1:
                                    vseg_.setdefault(round(p_.x), []).append((min(p_.y, q_.y), max(p_.y, q_.y)))
                            elif it_[0] == 're':
                                r_ = it_[1]
                                for y_ in (r_.y0, r_.y1):
                                    hseg_.setdefault(round(y_), []).append((r_.x0, r_.x1))
                                for x_ in (r_.x0, r_.x1):
                                    vseg_.setdefault(round(x_), []).append((r_.y0, r_.y1))
                    def _cov(segs, lo, hi):
                        segs = sorted((max(a, lo), min(b, hi)) for a, b in segs if b > lo and a < hi)
                        tot, end = 0, lo
                        for a, b in segs:
                            if b > end:
                                tot += b - max(a, end); end = b
                        return tot
                    hy_ = {y_ for y_, sg in hseg_.items() if fb_.y0 - 1 <= y_ <= fb_.y1 + 1 and _cov(sg, fb_.x0, fb_.x1) > 0.8 * fb_.width}
                    vx_ = {x_ for x_, sg in vseg_.items() if fb_.x0 + 10 < x_ < fb_.x1 - 10 and _cov(sg, fb_.y0, fb_.y1) > 0.9 * fb_.height}
                    vx7_ = {x_ for x_, sg in vseg_.items() if fb_.x0 + 10 < x_ < fb_.x1 - 10 and _cov(sg, fb_.y0, fb_.y1) > 0.7 * fb_.height}
                    side_ = [x_ for x_, sg in vseg_.items() if (abs(x_ - fb_.x0) < 8 or abs(x_ - fb_.x1) < 8)
                             and _cov(sg, fb_.y0, fb_.y1) > 0.9 * fb_.height]
                    wds_ = [w_ for w_ in doc[f['page']].get_text('words') if fb_.contains(fitz.Rect(w_[:4])) and len(w_[4]) >= 3]
                    its0_ = [it_ for d_ in doc[f['page']].get_drawings() if fb_.intersects(d_['rect']) for it_ in d_['items']]
                    ink0_ = any(it_[0] in ('c', 'qu') for it_ in its0_) or \
                        sum(1 for it_ in its0_ if it_[0] == 'l' and 3 < abs(it_[1] - it_[2]) < 25) >= 6   # drawn ink (tube bottoms)
                    if (len(wds_) >= 4 or not ink0_ or int(str(year)[:4]) >= 2015) and len(hy_) <= 25 and (1 <= len(vx_) <= 8 and (len(hy_) >= 2 or len(side_) >= 2)
                                           or len(hy_) >= 4 and 1 <= len(vx7_) <= 12):   # (C5 r60: a test-tube RACK has no words in 'cells' - before 2016 only; columns: a framed
                                                     # chromatogram with its two lines is a drawing, 2015 MJ 61 q3; a grid has many)
                        continue                     # a ruled TABLE (thermometers in its cells, 2022 FM 62 q2): stays a table (round 41)
                    if int(str(year)[:4]) < 2015 and len(wds_) >= 4 and its0_ and not ink0_ and all(
                            (it_[0] == 're' and min(it_[1].width, it_[1].height) < 1.5) or
                            (it_[0] == 'l' and (abs(it_[1].x - it_[2].x) < 0.6 or abs(it_[1].y - it_[2].y) < 0.6)) for it_ in its0_) and \
                            len([x_ for x_, sg in vseg_.items() if (abs(x_ - fb_.x0) < 8 or abs(x_ - fb_.x1) < 8)
                                 and _cov(sg, fb_.y0, fb_.y1) > 0.6 * fb_.height]) >= 2:
                        continue                     # (C6, 2009 ON 05 q2) cells of a tests table drawn as thin rectangles only:
                        #                              text between two column rules, no drawn ink - a table, never a picture
                    for w_ in doc[f['page']].get_text('words'):
                        wr_ = fitz.Rect(w_[:4])
                        if re.fullmatch(r'\[(?:Total:)?\d*\]?|\d+\]', w_[4]) and fb_.intersects(wr_) and wr_.y0 > fb_.y0 + 0.5 * fb_.height:
                            fb_.y1 = min(fb_.y1, wr_.y0 - 1)
                    pw_ = doc[f['page']].get_text('words')
                    pg_ = doc[f['page']]                 # the rest of a drawing printed on the same row ('-> product' of a
                    dr_ = [d_['rect'] for d_ in pg_.get_drawings() if d_['rect'].width < 0.9 * pg_.rect.width]   # reaction,
                    oy0_, oy1_ = fb_.y0, fb_.y1          # (sideways only: the rows above / below are question text)
                    for _ in range(4):                   # 2022 FM 42 q5(c)(ii), round 48): ink level with the box joins it
                        grown_ = False
                        for r_ in dr_ + [fitz.Rect(w_[:4]) for w_ in pw_ if not re.fullmatch(r'\.{3,}|\[\d+\]', w_[4])]:
                            cy_ = (r_.y0 + r_.y1) / 2
                            if oy0_ + 1 < cy_ < oy1_ - 1 and r_.y0 > oy0_ - 6 and r_.y1 < oy1_ + 6 \
                                    and (r_.x1 <= fb_.x0 and fb_.x0 - r_.x1 < 40 or r_.x0 >= fb_.x1 and r_.x0 - fb_.x1 < 40) \
                                    and r_.x0 > 40 and r_.x1 < pg_.rect.width - 30:
                                fb_.x0, fb_.x1 = min(fb_.x0, r_.x0 - 1.5), max(fb_.x1, r_.x1 + 1.5); grown_ = True   # (italic 'l' overhangs)
                        if not grown_:
                            break
                    for _ in range(3):               # ... but a short label line right under it belongs to it (the 2nd line
                        below_ = [fitz.Rect(w_[:4]) for w_ in pw_         # of an axis label, 2021 MJ 31 q4(e); C2b 355)
                                  if -3 <= w_[1] - fb_.y1 <= 5 and w_[3] > fb_.y1 + 2 and fb_.x0 - 2 <= w_[0] and w_[2] <= fb_.x1 + 2]
                        row_ = [fitz.Rect(w_[:4]) for w_ in pw_ if below_ and abs(w_[1] - below_[0].y0) < 2]
                        rs_ = sorted(row_, key=lambda r_: r_.x0)      # (labels of drawings side by side: each group short)
                        grp_ = [1]
                        for a_, b_ in zip(rs_, rs_[1:]):
                            grp_ = grp_[:-1] + [grp_[-1] + 1] if b_.x0 - a_.x1 < 15 else grp_ + [1]
                        if not below_ or max(grp_) > 5 or any(r_.x0 < fb_.x0 - 2 or r_.x1 > fb_.x1 + 2 for r_ in row_) \
                                or any(w_[4] in ('●', '•') or re.match(r'\(|\[|\d+\]$', w_[4]) for w_ in pw_ if fitz.Rect(w_[:4]) in row_):
                            break
                        fb_.y1 = max(r_.y1 for r_ in row_) + 0.5
                    lns_ = {}                        # ... nor a line of the question under the drawing: a bullet, an
                    for w_ in doc[f['page']].get_text('words'):      # 'Experiment 1' heading or a long sentence (C2b 355)
                        wr_ = fitz.Rect(w_[:4])
                        if fb_.intersects(wr_) and (wr_.y0 + wr_.y1) / 2 > fb_.y0 + 0.4 * fb_.height:
                            lns_.setdefault(round((wr_.y0 + wr_.y1) / 2 / 3), []).append((wr_, w_[4]))
                    bx_ = [it_[1] for d_ in doc[f['page']].get_drawings() if fb_.intersects(d_['rect'])
                           for it_ in d_['items'] if it_[0] == 're' and it_[1].width > 40 and 10 < it_[1].height < 60]
                    for k_ in sorted(lns_):
                        ws_ = sorted(lns_[k_], key=lambda t: t[0].x0); txt_ = ' '.join(t[1] for t in ws_)
                        if any(all(B_.contains(t[0]) for t in ws_) for B_ in bx_):
                            continue                 # words in a drawn box (a matching exercise, 2011 ON 22 q5a; C6)
                        gaps_ = [b_[0].x0 - a_[0].x1 for a_, b_ in zip(ws_, ws_[1:])]
                        if ws_[0][1] in ('●', '•') or (re.match(r'Experiment \d', txt_) and ws_[0][0].x0 <= fb_.x0 + 0.3 * fb_.width) or \
                                (len(ws_) >= 3 and txt_[-1:] in '.?' and ws_[0][1][:1].isupper() and ws_[0][0].x0 <= fb_.x0 + 8) or \
                                (len(ws_) >= 4 and re.fullmatch(r'\d{1,2}', ws_[0][1]) and ws_[1][1][:1].isupper() and txt_[-1:] in '.?'
                                 and ws_[0][0].x0 <= fb_.x0 + 8) or \
                                (len(ws_) >= 8 and max(gaps_ or [0]) < 15) or \
                                (int(str(year)[:4]) < 2015 and len(ws_) >= 3 and re.fullmatch(r'\((?:[a-h]|[ivx]{1,4})\)', ws_[0][1])
                                 and ws_[0][0].x0 <= fb_.x0 + 0.3 * fb_.width) or \
                                (int(str(year)[:4]) < 2015 and len(ws_) == 1 and re.fullmatch(r'[A-Z][a-z]+:', ws_[0][1])):
                            # (labels of three drawings side by side: no; C5 r60 check: '(i) Suggest ...' under the
                            #  apparatus, 2014 ON 23 q6b; 'Deduce:' under a table, 2014 MJ 21 q2c)
                            fb_.y1 = min(fb_.y1, min(t[0].y0 for t in ws_) - 1)
                            break
                    if fb_.height < 8:
                        continue
                    f['bbox'] = [round(v, 1) for v in fb_]
                near = [g for g in q['figures'] if g.get('kind') == 'diagram' and g['page'] == f['page'] + 1
                        and (fitz.Rect(g['bbox']) + (-3, -3, 3, 3)).intersects(fitz.Rect(f['bbox']))]
                if near:                                   # one drawing cut by a part boundary: one picture (round 27)
                    near[0]['bbox'] = [round(v, 1) for v in fitz.Rect(near[0]['bbox']) | fitz.Rect(f['bbox'])]
                    continue
                label = ''.join(str(x) for x in s['path'][1:])
                n_ = sum(1 for g in q['figures'] if g.get('kind') == 'diagram' and '_struct' not in g.get('id', '')) + 1
                f.update(id=f"{q['id']}{label}_diagram{n_}", page=f['page'] + 1, alt='', kind='diagram',
                         part='(' + ')('.join(str(x) for x in s['path'][1:]) + ')' if len(s['path']) > 1 else '')
                q['figures'].append(f)
        if subjects.is_alevel(syllabus) and not meta['is_mcq']:
            # 9702 (Dhruv r64): a graph grid to plot on (no caption, 2 mm squares) is a figure 'graph_grid' of its part
            pg_ = doc[s['page']]
            sb_ = fitz.Rect(s['bbox'])
            hx_, vx_ = set(), set()
            gx_, gy_ = [], []
            for d_ in pg_.get_drawings():
                r_ = d_['rect']                                  # (zero-width rules: no Rect intersection test)
                if r_.y1 < sb_.y0 or r_.y0 > sb_.y1 or r_.x1 < sb_.x0 or r_.x0 > sb_.x1:
                    continue
                for it_ in d_['items']:
                    if it_[0] == 'l':
                        p_, q_ = it_[1], it_[2]
                        if abs(p_.y - q_.y) < 0.5 and abs(p_.x - q_.x) > 100:
                            hx_.add(round(p_.y, 1)); gx_ += [p_.x, q_.x]; gy_.append(p_.y)
                        elif abs(p_.x - q_.x) < 0.5 and abs(p_.y - q_.y) > 100:
                            vx_.add(round(p_.x, 1)); gy_ += [p_.y, q_.y]; gx_.append(p_.x)
            def dense_(v_):
                v_ = sorted(v_)
                gaps_ = sorted(b - a for a, b in zip(v_, v_[1:]))
                return len(v_) >= 20 and gaps_ and gaps_[len(gaps_) // 2] <= 10
            gb_ = fitz.Rect(min(gx_), min(gy_), max(gx_), max(gy_)) if gx_ and gy_ else fitz.Rect()
            if dense_(hx_) and dense_(vx_) and gb_.width > 120 and gb_.height > 120 and not any(
                    f_.get('page') == s['page'] and (fitz.Rect(f_['bbox']) & gb_).get_area() >
                    0.5 * min(gb_.get_area(), fitz.Rect(f_['bbox']).get_area()) for f_ in found) \
                    and not any(re.fullmatch(r'Fig(?:ure|\.)\s*\d{1,2}\.\d{1,2}(?:\s*\(.{0,20}\))?', ''.join(sp_['text'] for sp_ in l_['spans']).strip())
                                and l_['dir'][0] > 0.9 and gb_.y0 <= l_['bbox'][1] <= gb_.y1 + 45   # (a rotated graph's turned
                                and gb_.x0 <= (l_['bbox'][0] + l_['bbox'][2]) / 2 <= gb_.x1      # caption: the grid IS its picture)
                                for b_ in pg_.get_text('dict')['blocks'] for l_ in b_.get('lines', [])):
                # (a 'Fig. n.m' / 'Figure n.m' caption under or between the grids: printed graphs, read from the page itself)
                # (A1 482) a printed graph with its own caption ('Fig. 4.2') is that figure, not a grid to plot on
                for _k in range(3):                            # the frame, axes and tick marks touching the grid, then the
                    for d_ in pg_.get_drawings():              # scale numbers / axis labels beside it (short words)
                        r_ = fitz.Rect(d_['rect'])
                        if r_.x1 >= gb_.x0 - 3 and r_.x0 <= gb_.x1 + 3 and r_.y1 >= gb_.y0 - 3 and r_.y0 <= gb_.y1 + 3 \
                                and r_.width < 1.3 * gb_.width + 10 and r_.height < 1.3 * gb_.height + 10:
                            gb_ = fitz.Rect(min(gb_.x0, r_.x0), min(gb_.y0, r_.y0), max(gb_.x1, r_.x1), max(gb_.y1, r_.y1))
                    for w_ in pg_.get_text('words'):
                        wr_ = fitz.Rect(w_[:4])
                        side_ = wr_.x1 <= min(vx_) + 2 or wr_.x0 >= max(vx_) - 2  # scale numbers beside the grid: also
                        if gb_.intersects(wr_) and not gb_.contains(wr_) and (sb_ + (-3, -3, 3, 3)).contains(wr_):
                            gb_ = gb_ | wr_              # a word the crop would cut (axis titles, rotated labels)
                            continue
                        if len(w_[4]) <= 10 and wr_.x1 >= gb_.x0 - 40 and wr_.x0 <= gb_.x1 + 40 \
                                and wr_.y0 >= min(hx_) - (12 if side_ else 2) \
                                and wr_.y0 <= gb_.y1 + 25 and not gb_.contains(wr_) and (sb_ + (-3, -3, 3, 3)).contains(wr_):   # the top one
                            gb_ = gb_ | wr_
                gb_ = (gb_ + (-2, -2, 2, 2)) & (sb_ + (-3, -3, 3, 3))
                if not any(g.get('page') == s['page'] + 1 and fitz.Rect(g['bbox']).intersects(gb_) for g in q['figures']):
                    label = ''.join(str(x) for x in s['path'][1:])
                    n_ = sum(1 for g in q['figures'] if g.get('kind') == 'graph_grid') + 1
                    q['figures'].append({'id': f"{q['id']}{label}_grid{n_}", 'caption': None, 'page': s['page'] + 1,
                                         'bbox': [round(v, 1) for v in gb_], 'alt': '', 'kind': 'graph_grid',
                                         'part': '(' + ')('.join(str(x) for x in s['path'][1:]) + ')' if len(s['path']) > 1 else ''})
        if subjects.is_chem(syllabus) and not meta['is_mcq']:
            # structures printed as text letters + drawn bonds: exact cuts of the print (CHEM_PLAN 14 S2)
            tk_ = [dict(g, page=g['page'] - 1) for g in q['figures']]
            for f in chem_structures(doc, s, tk_ + list(found)):
                j_ = f.pop('join')
                if j_ is not None and j_ < len(tk_):
                    g_ = q['figures'][j_]
                    u_ = fitz.Rect(g_['bbox']) | fitz.Rect(f['bbox'])
                    pg_ = doc[s['page']]                  # ... with the rest of its molecules (ink within 12 pt, no words)
                    ink_ = [fitz.Rect(d_['rect']) for d_ in clipped_drawings(pg_) if d_['rect'].width < 200] + \
                           [fitz.Rect(w_[:4]) for w_ in pg_.get_text('words') if _FORMULA_W.match(w_[4])]
                    for _ in range(6):
                        grown_ = False
                        for r_ in ink_:
                            if (u_ + (-12, -12, 12, 12)).intersects(r_) and not u_.contains(r_) and s['y0'] <= r_.y0 and r_.y1 <= s['y1']:
                                u_ |= r_; grown_ = True
                        if not grown_:
                            break
                    g_['bbox'] = [round(v, 1) for v in u_]
                    continue
                label = ''.join(str(x) for x in s['path'][1:])
                n_ = sum(1 for g in q['figures'] if g.get('id', '').startswith(f"{q['id']}{label}_struct")) + 1     # own numbering: the ids of the
                f.update(id=f"{q['id']}{label}_struct{n_}", page=f['page'] + 1, alt='', kind='diagram',   # other diagrams
                         part='(' + ')('.join(str(x) for x in s['path'][1:]) + ')' if len(s['path']) > 1 else '')   # stay as they were
                q['figures'].append(f)
            # uncaptioned diagrams of one part stacked with NOTHING printed between them ('C D' above 'E F', 2020 FM 32 q8):
            # ONE picture (Dhruv round 56)
            pw_ = [w_ for w_ in doc[s['page']].get_text('words')]
            again_ = True
            while again_:
                again_ = False
                ds_ = [g for g in q['figures'] if not g.get('caption') and g.get('page') == s['page'] + 1 and g.get('kind') == 'diagram']
                for a_ in ds_:
                    for b_ in ds_:
                        if a_ is b_ or a_.get('part') != b_.get('part'):
                            continue
                        A_, B_ = fitz.Rect(a_['bbox']), fitz.Rect(b_['bbox'])
                        if A_.y0 > B_.y0:
                            continue
                        gap_ = B_.y0 - A_.y1
                        xo_ = min(A_.x1, B_.x1) - max(A_.x0, B_.x0)
                        mid_ = fitz.Rect(min(A_.x0, B_.x0), A_.y1, max(A_.x1, B_.x1), B_.y0)
                        between_ = [w_ for w_ in pw_ if mid_.intersects(fitz.Rect(w_[:4]))]
                        st_ = '_struct' in a_['id'] or '_struct' in b_['id']
                        # (round 59, 2016 MJ 31 q4: rows P Q R / S T U, the name letters S T U printed between: ONE picture, 432)
                        names_ = between_ and all(re.fullmatch(r'[A-Z]', w_[4]) for w_ in between_)
                        if xo_ > 0.5 * min(A_.width, B_.width) and (
                                (0 <= gap_ <= 30 and not between_ and not st_) or (0 <= gap_ <= 60 and names_)):
                            keep_, drop_ = (a_, b_) if q['figures'].index(a_) < q['figures'].index(b_) else (b_, a_)
                            keep_['bbox'] = [round(v, 1) for v in A_ | B_]
                            q['figures'].remove(drop_); again_ = True
                            break
                    if again_:
                        break
            if subjects.is_chem(syllabus):         # (C5, 432 extended) the TOP name row of stacked structures ('A B' over the first
                for g_ in q['figures']:              # row, 2012 MJ 22 q6, 2014 ON 21 q1): single capitals just above, over the picture
                    if g_.get('caption') or g_.get('page') != s['page'] + 1 or g_.get('kind') != 'diagram':
                        continue
                    G_ = fitz.Rect(g_['bbox'])
                    inner_ = [w_ for w_ in pw_ if G_.contains(fitz.Rect(w_[:4])) and re.fullmatch(r'[A-Z]', w_[4])
                              and not any(o_ is not w_ and abs(o_[1] - w_[1]) < 3 and 0 < abs(o_[0] - w_[2]) < 12 for o_ in pw_)]
                    row_ = [w_ for w_ in pw_ if 0 <= G_.y0 - w_[3] <= 20 and G_.x0 - 10 <= w_[0] and w_[2] <= G_.x1 + 10]
                    dr_ = [x_['rect'] for x_ in doc[s['page']].get_drawings() if x_['rect'].width < 300]
                    bond_ = lambda w_: any((r_.x0 <= w_[2] + 1 and r_.x1 >= w_[0] - 1 and (-1 <= r_.y0 - w_[3] <= 5 or -1 <= w_[1] - r_.y1 <= 5))
                                           or (r_.y0 - 1 <= (w_[1] + w_[3]) / 2 <= r_.y1 + 1 and r_.x0 <= w_[2] + 5 and r_.x1 >= w_[0] - 5)
                                           for r_ in dr_)         # an ATOM has a bond line beside / under / over it; a name stands free
                    xs_ = sorted(w_[0] for w_ in row_)
                    if len(inner_) >= 2 and len(row_) >= 2 and all(re.fullmatch(r'[A-GI-Z]', w_[4]) for w_ in row_) \
                            and max(w_[1] for w_ in row_) - min(w_[1] for w_ in row_) < 3 and not any(bond_(w_) for w_ in row_) \
                            and all(b2_ - a2_ >= 50 for a2_, b2_ in zip(xs_, xs_[1:])):
                        for w_ in row_:
                            G_ = G_ | fitz.Rect(w_[:4])
                        g_['bbox'] = [round(v, 1) for v in G_]
                _chem_named_set(doc, s, q)
        for f in found:
            num = ''.join(re.match(r'^(?:Fig\.?|Figure|Table)\s*([\d.]+)([a-d]?)', f['caption']).groups()).replace('.', '-')   # 'Fig. 2.1a' -> 2-1a
            kind = 'table' if f['caption'].startswith('Table') else 'fig'
            label = ''.join(str(x) for x in s['path'][1:])
            f['id'] = f"{q['id']}{label}_{kind}{num}"
            f['page'] += 1
            f['part'] = '(' + ')('.join(str(x) for x in s['path'][1:]) + ')' if len(s['path']) > 1 else ''
            f['alt'] = ''
            q['figures'].append(f)
    out = []
    for qn in sorted(questions):
        q = questions[qn]
        if meta['is_mcq']:
            q['type'] = 'mcq'
            q['marks'] = 1
            q['options'] = mcq_options(segment_text_all(doc, q))
            if len(q['options']) < 4:
                q['review']['reasons'].append('options not found as text (likely in a table or diagrams)')
            q['has_diagram'] = bool(q['figures']) or has_drawings(doc, q)
        else:
            q['type'] = 'structured'
            if int(year) < 2013:
                block_marks(q)
            q['marks'] = sum_marks(q)
            if q['marks'] == 0 and not q.get('parts') and q.get('total_marks'):
                q['marks'] = q['total_marks']        # single-part question marked only by '[Total: n]'
            if q['marks'] == 0 and q.get('parts') and q.get('total_marks') and subjects.subject(syllabus).get('chem'):
                # (C6, 2011 MJ 21 q1) six one-line parts (a)-(f), no '[1]' printed, only '[Total: 6]': one mark each
                leaves_ = []
                def _lv(n_):
                    for k_ in n_.get('parts', []):
                        (_lv(k_) if k_.get('parts') else leaves_.append(k_))
                _lv(q)
                if len(leaves_) == q['total_marks']:
                    for k_ in leaves_:
                        k_['marks'] = 1
                else:
                    q['marks_own'] = q['total_marks']
                q['marks'] = sum_marks(q) or q['total_marks']
            if subjects.subject(syllabus).get('chem') and int(year) < 2009 and q.get('parts') and \
                    all(not k_.get('parts') for k_ in q['parts']) and len(q['parts']) >= 3 and \
                    not any(k_.get('marks') for k_ in q['parts'][:-1]) and q['parts'][-1].get('marks') == len(q['parts']):
                own_ = q['marks'] - sum(sum_marks(k_) for k_ in q['parts'])
                for k_ in q['parts']:              # (C7 457) '1 (i) ... (vi) [6]' (2006 ON 03 q1): one mark each, the one
                    k_['marks'] = 1                # printed [6] closes the list of six one-word answers
                q['marks'] = own_ + sum(sum_marks(k_) for k_ in q['parts'])
            if 'total_marks' in q and q['total_marks'] != q['marks']:
                if q['id'] not in TOTAL_SLIPS:
                    q['review']['reasons'].append(f"marks found {q['marks']} but [Total: {q['total_marks']}]")
        if len(q['segments']) == 0 and not q.get('parts'):
            q['review']['reasons'].append('no content found')
        q['review']['status'] = 'flagged' if q['review']['reasons'] else 'auto'
        out.append(q)
    if subjects.is_alevel(syllabus):              # 9702 to ~2010: 'For Examiner's Use' column right of a rule at x ~527-529
        ecol_ = {}                                # (mark boxes, total circle): never part of a piece or figure (Dhruv r64)
        for pg in doc:                               # (the cleaned copy has lost the 'For Examiner's Use' words and rule:
            bx_ = [d_['rect'].x0 for d_ in pg.get_drawings() if 528 < d_['rect'].x0 < 560 and d_['rect'].x1 < 580]
            #   (the mark boxes - often drawn line by line - and the total circle show it; papers to 2012 only:
            #   later pages have other ink there)
            if bx_ and int(str(year)[:4]) <= 2012:
                ecol_[pg.number + 1] = 527.0
        if ecol_:
            meta['examiner_column'] = {str(k): round(v, 1) for k, v in ecol_.items()}
            def eclip_(n_):
                for key_ in ('segments', 'figures'):
                    for sg_ in n_.get(key_, []):
                        x_ = ecol_.get(sg_.get('page'))
                        if x_ and sg_.get('bbox') and sg_['bbox'][2] > x_:
                            sg_['bbox'] = [sg_['bbox'][0], sg_['bbox'][1], round(x_, 1), sg_['bbox'][3]]
                for k_ in n_.get('parts', []):
                    eclip_(k_)
            for q in out:
                eclip_(q)
    if subjects.is_alevel(syllabus) and meta['paper_type'] == 'options':     # 9702 2002-2006 paper 6 (Dhruv D2): answer
        opts = alevel_options(doc)                                           # two of five options; each question names its
        if opts:                                                             # option, the paper keeps the list
            meta['options'] = opts
            meta['answer_options'] = 2
            for pg in doc:                                                   # the rubric + list of options: kept once
                ls_ = [(b_[1], b_[3], b_[4]) for b_ in pg.get_text('blocks')]   # per paper (like a data sheet)
                y0_ = [y0 for y0, y1, t in ls_ if 'any two of the Options' in ' '.join(t.split())]
                y1_ = [y1 for y0, y1, t in ls_ if re.search(r'questions?\s+[\d ,]+and\s+%d\b' % opts[-1]['questions'][-1], ' '.join(t.split()))]
                if y0_ and y1_:
                    meta.setdefault('data_sheet', []).append({'kind': 'options_list', 'page': pg.number + 1,
                                                              'bbox': [0.0, round(y0_[0] - 3, 1), round(pg.rect.width, 1), round(y1_[-1] + 3, 1)]})
                    break
            for pg in doc:                                                   # 'Option F / The Physics of Fluids' heading above
                bl_ = pg.get_text('blocks')                                  # an option's first question: no piece holds it
                for i_, b_ in enumerate(bl_):
                    m_ = re.fullmatch(r'Option ([A-Z])', b_[4].strip())
                    nx_ = [c_ for c_ in bl_ if 0 < c_[1] - b_[3] < 30 and 150 < c_[0] < 330]
                    o_ = next((o for o in opts if m_ and o['letter'] == m_.group(1)), None)
                    if not (o_ and nx_ and ' '.join(nx_[0][4].split()) == o_['name']):
                        continue
                    hb_ = [30.0, round(b_[1] - 2, 1), round(pg.rect.width - 25, 1), round(nx_[0][3] + 2, 1)]
                    o_['heading'] = {'page': pg.number + 1, 'bbox': hb_}
                    def clip_(n_):
                        keep_ = []
                        for sg_ in n_.get('segments', []):
                            if sg_['page'] == pg.number + 1 and sg_['bbox'][1] < hb_[3] and sg_['bbox'][3] > hb_[1] \
                                    and sg_['bbox'][1] >= hb_[1] - 8:
                                sg_ = dict(sg_, bbox=[sg_['bbox'][0], hb_[3] + 1, sg_['bbox'][2], sg_['bbox'][3]])
                                if sg_['bbox'][3] - sg_['bbox'][1] < 12:
                                    continue
                            keep_.append(sg_)
                        if 'segments' in n_:
                            n_['segments'] = keep_
                        for k_ in n_.get('parts', []):
                            clip_(k_)
                    for q in out:
                        clip_(q)
            for q in out:
                o_ = next((o for o in opts if q['number'] in o['questions']), None)
                if o_:
                    q['option'] = o_['name']
                    o_['marks'] = o_.get('marks', 0) + q['marks']
    return meta, out


def alevel_options(doc):
    """9702 paper 6 (2002-2006): 'Option A / Astrophysics and Cosmology / questions 1, 2 and 3' -> list of options."""
    for page in doc:
        t = page.get_text()
        if 'any two of the Options' not in ' '.join(t.split()):
            continue
        out = []
        for m in re.finditer(r'Option\s+([A-Z])\s*\n\s*([^\n]+?)\s*\n\s*questions?\s+([\d ,and]+)', t):
            qs = [int(x) for x in re.findall(r'\d+', m.group(3))]
            if qs and not any(o['letter'] == m.group(1) for o in out):
                out.append({'letter': m.group(1), 'name': ' '.join(m.group(2).split()), 'questions': qs})
        return out
    return []


SECTION_HEAD = re.compile(r'^(?:Section\s+([AB])|([AB]))$')
TASK_HEAD = re.compile(r'^(?:Modelling|MODELLING|Investigation|INVESTIGATION)\b')   # a task heading with no section letter


def _sec_of(head):
    if head.get('letter'):
        return head['letter']
    m = SECTION_HEAD.match(head['text'].strip())
    return m.group(1) or m.group(2)


def maths_paper_parts(doc, bnds, segs, meta):
    """Maths only (ERROR_PATTERNS 65-66). Text that belongs to no question:
    - the formula list (page 2) -> meta['formula_list'] = {page, bbox} (stored once per paper, exact print + LaTeX);
    - the introduction of an investigation / modelling section (page 2 before Q1; 'B  MODELLING' or 'Section B'
      heading before the first question of part B) -> meta['intros'] = [{section, before, segments}].
    Questions keep only their own text; each question of a section points to its intro (store)."""
    for p in range(1, min(4, len(doc))):
        if is_formula_page(doc[p]):
            top, bottom = page_bounds(doc[p])
            t = trim(doc, {'path': ('formula',), 'page': p, 'y0': top - 6, 'y1': bottom, 'continued': True})
            if t:
                meta['formula_list'] = {'page': p + 1, 'bbox': t['bbox']}
    if not bnds:
        return segs
    intros = []
    first = bnds[0]
    pre = []
    for p in range(1, first['page'] + 1):
        if skipped_page(doc[p]):
            continue
        top, bottom = page_bounds(doc[p])
        y1 = bottom
        if p == first['page']:
            fs = [s for s in segs if s['page'] == p and not s['continued']]
            y1 = min(s['y0'] for s in fs) if fs else first['y'] - PAD_TOP
        t = trim(doc, {'path': ('intro',), 'page': p, 'y0': top, 'y1': y1, 'continued': True})
        if t and t['y1'] - t['y0'] > 12:
            pre.append({'page': p + 1, 'bbox': t['bbox']})
    if pre:
        heads = [SECTION_HEAD.match(l['text'].strip()) for x in pre
                 for l in visible_lines(doc[x['page'] - 1], x['bbox'][1], x['bbox'][3])]
        heads = [h.group(1) or h.group(2) for h in heads if h]
        intros.append({'section': heads[0] if heads else None, 'before': 1, 'segments': pre})
    # a section heading inside a question's last piece: that piece ends at the heading
    out, cut_path = [], None
    for s in segs:
        if cut_path is not None and s['path'] == cut_path:
            intros[-1]['segments'].append({'page': s['page'] + 1, 'bbox': s['bbox']})
            continue
        cut_path = None
        page = doc[s['page']]
        head = None
        lines = visible_lines(page, s['y0'], s['y1'])
        for i, l in enumerate(lines):
            m = SECTION_HEAD.match(l['text'].strip())
            nxt = ' '.join(x['text'] for x in lines if abs(x['y0'] - l['y0']) < 3 and x is not l) + ' ' + \
                  ' '.join(x['text'] for x in lines[i + 1:i + 3])
            if not m and TASK_HEAD.match(l['text'].strip()) and re.search(r'You are advised', nxt):
                head = dict(l, letter=chr(ord('A') + len([x for x in intros if x.get('section')])))
                break                     # 'Modelling   Helix' with no 'Section B' (2026 MJ 63)
            if not m:
                continue
            if m.group(1) or re.search(r'MODELLING|INVESTIGATION', nxt):
                head = l
                break
        if head is None or head['y0'] - s['y0'] < 2:
            if head is not None:          # the piece starts with the heading: all of it is intro
                intros.append({'section': _sec_of(head),
                               'before': s['path'][0] + 1, 'segments': [{'page': s['page'] + 1, 'bbox': s['bbox']}]})
                cut_path = s['path']
                continue
            out.append(s)
            continue
        above = trim(doc, dict(s, y1=head['y0'] - 3))
        below = trim(doc, dict(s, y0=head['y0'] - 3, continued=True))
        if above:
            out.append(above)
        intros.append({'section': _sec_of(head), 'before': s['path'][0] + 1,
                       'segments': [{'page': s['page'] + 1, 'bbox': below['bbox']}] if below else []})
        cut_path = s['path']
    for it in intros:                     # a picture in the intro (the chequered flag, 2017 ON 63 A; Dhruv round 46
        figs = []                         # 'there should be 3 images'): a figure of the task like a question's diagram
        for s_ in it['segments']:
            sg = {'page': s_['page'] - 1, 'y0': s_['bbox'][1], 'y1': s_['bbox'][3], 'bbox': s_['bbox'],
                  'path': ('intro',), 'continued': True}
            lines_ = segment_text(doc, sg)
            got = [fitz.Rect(f['bbox']) for f in diagrams(doc, sg, lines_, [])]
            again = True                  # pieces of one drawing beside each other (the arrows left and right of the
            while again:                  # trunk, 2024 MJ 52 A: the table between them is part of the tree): one picture
                again = False
                for i, a in enumerate(got):
                    for j, b in enumerate(got):
                        if i != j and min(a.y1, b.y1) - max(a.y0, b.y0) > -25 and min(a.x1, b.x1) - max(a.x0, b.x0) < 0:
                            got[i] = a | b; del got[j]; again = True
                            break
                    if again:
                        break
            for r in got:                 # a piece inside a sentence (a circled number 'Corner (1)', 2018 ON 62 A; one row
                if any(l['y0'] < (r.y0 + r.y1) / 2 < l['y1'] and (l['x1'] - l['x0']) > r.width + 60  #  of a step table,
                       and l['x0'] < r.x1 and l['x1'] > r.x0 for l in lines_) or \
                        (r.height < 30 and any((r + (-2, -2, 2, 2)).contains(fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1']))
                                               and l['x1'] - l['x0'] > 0.5 * r.width for l in lines_)):  #  2024 MJ 61 A): no picture
                    continue
                figs.append({'page': s_['page'], 'bbox': [round(v, 1) for v in r], 'caption': None, 'kind': 'diagram'})
        if figs:
            it['figures'] = figs
    if intros:
        meta['intros'] = intros
    return out


def segment_text_all(doc, q):
    lines = []
    for s in q['segments']:
        seg = {'page': s['page'] - 1, 'y0': s['bbox'][1], 'y1': s['bbox'][3]}
        lines += segment_text(doc, seg)
    return lines


def has_drawings(doc, q):
    for s in q['segments']:
        page = doc[s['page'] - 1]
        top, bottom = page_bounds(page)
        text = [fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1']) for l in visible_lines(page, top, bottom)]
        for r in ink_boxes(page, top, bottom):
            if r.y0 >= s['bbox'][1] and r.y1 <= s['bbox'][3] and not any(r.intersects(t) for t in text) and r.width * r.height > 40:
                return True
    return False


def block_marks(node):
    """Old papers print one bracket for a whole block of sub-parts, after the last one: '(a)(i) ... (ii) ... (iii) ...
    (iv) Calculate the density. [3]' - the 3 marks are for (a), not for (a)(iv) (Dhruv, round 26, 2011 ON 53 q1).
    When every sub-part but the last has no mark, the last one's marks go to the part itself (the total is unchanged)."""
    kids = node.get('parts', [])
    for k in kids:
        block_marks(k)
    if 'id' not in node and len(kids) >= 2 and all(not k.get('parts') for k in kids) \
            and all(not k.get('marks') for k in kids[:-1]) and kids[-1].get('marks'):
        node['marks'] = node.get('marks', 0) + kids[-1]['marks']
        kids[-1]['marks'] = 0


def sum_marks(node):
    return node.get('marks', 0) + sum(sum_marks(k) for k in node.get('parts', []))
