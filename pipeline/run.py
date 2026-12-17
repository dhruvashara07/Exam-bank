"""Process question papers + mark schemes into question JSON and SVG assets.

Usage:  python3 pipeline/run.py                              # every paper under raw/
        python3 pipeline/run.py 2025-MJ/41 0625/2025-ON/42   # some papers
Outputs: bank/<board-exam>/<syllabus-subject>/<year-session>/p<pv>/  (layout: see paths.py)
         bank/index.json, review/queue.json
"""
import json, os, re, sys, glob, hashlib
import pymupdf as fitz
import fontTools  # noqa: F401 - required; without it maths layouts silently fell back on GitHub (ERROR_PATTERNS 209)

sys.path.insert(0, os.path.dirname(__file__))
from clean import clean
from extract import extract, segment_text_all
import editable
from golden import cut_hash
from layout import page_bounds, visible_lines, ink_boxes, tight_ink, grow_to_ink, split_prose_rows, CONTENT_X0, CONTENT_X1
from ms import mcq_key, structured_rows, MS_RELABEL, MS_SPLIT, fold_communication
import subjects

SCAN_QMARKS = {'2002ON_05': {1: 15, 2: 15, 3: 15, 4: 15}}    # 'TOTAL 15' under each question of the scanned mark scheme
SCAN_TOTALS = {'2002ON_05': 60}    # 'MAXIMUM MARK : 60' on the scanned cover of the Nov 2002 practical mark scheme
# (C8) chemistry scans, read by eye: the covers' MAXIMUM MARK and the Nov 2003 MCQ key (keys carry the syllabus: physics'
# bare keys never apply to chemistry)
SCAN_TOTALS.update({'0620_2002ON_02': 80, '0620_2002ON_03': 80, '0620_2002ON_05': 40, '0620_2002ON_06': 60,
                    '0620_2003ON_01': 40, '0620_2003ON_02': 80, '0620_2003ON_03': 80, '0620_2003ON_05': 40, '0620_2003ON_06': 60})
SCAN_KEYS = {'0620_2003ON_01': 'ADBCBDACBBBDADDBCCCCDACABBBADDDBACBACABB'}
import paths

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
CACHE = os.path.join(ROOT, 'out', 'clean')


MS_TOTAL_SLIPS = {'0620_2012ON_32': 80,   # 'maximum raw mark 50' printed on the MS cover; paper 3 parts add to 80 (C5)
                  '0620_2004ON_03': 80}   # 'MAXIMUM MARK: 150' on the Nov 2004 paper 3 MS cover; parts add to 80 (C8)

def cleaned(path):
    rel = os.path.relpath(path, os.path.join(ROOT, 'raw'))
    dst = os.path.join(CACHE, rel)
    code = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'clean.py')
    if not os.path.exists(dst) or os.path.getmtime(dst) < max(os.path.getmtime(path), os.path.getmtime(code)):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        clean(path, dst)
        _own_pages(path, dst)
    return dst


def _own_pages(path, dst):
    """(C7) chemistry 2008 MJ ms_31.pdf holds the mark schemes of 0620/31 AND /32 (the original keeps its name): the
    cleaned copy keeps only the pages of its own paper (a page without a code goes with the page before it)."""
    m_ = re.search(r'[/\\](\d{4})[/\\](200[0-9])-\w\w[/\\](?:qp|ms)_(\d\d)\.pdf$', path)
    if not m_ or not subjects.is_chem(m_.group(1)):
        return
    import old_papers
    doc = fitz.open(dst)
    groups = old_papers.split_by_code(doc, m_.group(1))
    real = {c: p for c, p in groups.items() if c != '?' and len(c) == 2}
    if len(real) > 1 and m_.group(3) in real:
        keep = sorted(set(real[m_.group(3)]) | (set(groups.get('?', [])) if min(real[m_.group(3)]) == min(
            p for ps in real.values() for p in ps) else set()))
        doc.select(keep)
        doc.save(dst + '.tmp', garbage=3, deflate=True)
        os.replace(dst + '.tmp', dst)


def label_of(path):
    return '-'.join(str(x) for x in path[1:]) or 'stem'


def paren(path):
    return f"{path[0]}" + ''.join(f'({x})' for x in path[1:])


class Writer:
    def __init__(self, meta):
        self.pdir = paths.paper_dir(meta)
        if os.path.isdir(self.pdir):          # a re-run replaces the paper completely (no stale files)
            import shutil; shutil.rmtree(self.pdir)
        os.makedirs(self.pdir)

    def qdir(self, qid):
        return os.path.join(self.pdir, qid.split('_')[3][:3])      # 'q01' from 'q01', 'q01b', ...


_PIX = {}


def visible_ink(page, r, text_rects, zoom=2):
    """True if the rendered page shows non-white pixels inside r outside text boxes.
    Pattern (hatching) cells are reported by PyMuPDF at positions where nothing is drawn."""
    import numpy as np
    key = (id(page.parent), page.number)
    if key not in _PIX:
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), colorspace=fitz.csGRAY)
        _PIX.clear()
        _PIX[key] = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    img = _PIX[key]
    x0, y0 = max(int((r.x0 - 1) * zoom), 0), max(int((r.y0 - 1) * zoom), 0)
    x1, y1 = int((r.x1 + 1) * zoom) + 1, int((r.y1 + 1) * zoom) + 1
    mask = img[y0:y1, x0:x1] < 200
    for t in text_rects:
        tx0, ty0 = int(t.x0 * zoom) - x0, int(t.y0 * zoom) - y0
        tx1, ty1 = int(t.x1 * zoom) + 1 - x0, int(t.y1 * zoom) + 1 - y0
        if tx1 > 0 and ty1 > 0:
            mask[max(ty0, 0):max(ty1, 0), max(tx0, 0):max(tx1, 0)] = False
    return bool(mask.any())


def mcq_figures(doc, q):
    """Uncaptioned diagrams/tables in an MCQ.

    A figure is every drawing between two lines of question prose (stem sentences, option rows),
    plus all the short labels on or around it. No vertical-gap limit, so dots, hatching and
    split curves stay in one figure; prose lines are the only separators.
    """
    figs = []
    for s in q['segments']:
        page = doc[s['page'] - 1]
        top, bottom = page_bounds(page)
        y0, y1 = s['bbox'][1], s['bbox'][3]
        lines = [l for l in visible_lines(page, top, bottom) if y0 <= l['y0'] <= y1]
        def option_label(l):
            """'A 4.0 m/s' or a bare 'A' with answer text right after it (not a label above a diagram)."""
            if re.match(r'^[ABCD]\s+\S', l['text']):
                return True
            return re.fullmatch(r'[ABCD]', l['text']) is not None and any(
                abs(o['y0'] - l['y0']) < 4 and 0 <= o['x0'] - l['x1'] < 40 and not re.fullmatch(r'[ABCD]', o['text'])
                for o in lines)
        option_rows = [l['y0'] for l in lines if option_label(l)]
        def is_prose(l):
            t = l['text']
            if t.lstrip().startswith('='):
                return False         # a key entry ('= positive subatomic particles') belongs to the diagram
            return (len(t) >= 25 and ' ' in t) or (l['x0'] < 60 and re.match(r'^\d{1,2}(\s|$)', t) is not None) \
                or t.rstrip().endswith('?') \
                or (any(abs(l['y0'] - y) < 4 for y in option_rows) and len(option_rows) >= 2)
        prose_ids = {id(l) for l in lines if is_prose(l)}
        for l in sorted(lines, key=lambda l: l['y0']):      # the short last line of a sentence ('colours.')
            above = [p for p in lines if id(p) in prose_ids and 0 < l['y0'] - p['y0'] < 1.6 * (l['y1'] - l['y0'])
                     and (abs(p['x0'] - l['x0']) < 3 or (re.match(r'^\d{1,2}\s', p['text']) and 0 < l['x0'] - p['x0'] < 28))]
            if above and re.search(r'[a-z]', l['text']) and (l['text'].rstrip()[-1:] in '.?:' or len(l['text']) > 12):
                prose_ids.add(id(l))
        for _ in range(2):           # the rest of a prose row split off by a superscript ('… 110 × 10⁶' + 'km.')
            for l in lines:
                if id(l) not in prose_ids and any(id(p) in prose_ids and abs(p['y0'] - l['y0']) < 3 and -1 < l['x0'] - p['x1'] < 8
                                                  for p in lines):
                    prose_ids.add(id(l))
        split_rows = split_prose_rows(lines, prose_ids, ends=False)      # 'one tenth (1/10) of …' printed in pieces
        prose = [l for l in lines if id(l) in prose_ids]
        labels = [fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1']) for l in lines if id(l) not in prose_ids]
        prose_r = [fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1']) for l in prose] + split_rows
        draw = [r for r in ink_boxes(page, top, bottom) if r.y0 >= y0 - 1 and r.y1 <= y1 + 1]
        draw = [r for r in draw if not any(r in (p + (-1, -1, 1, 1)) for p in prose_r + labels)]   # text glyph boxes
        draw = [r for r in draw if r.width > 0.3 or r.height > 0.3]     # prose ink is masked out just below
        text_cover = [t + (-1.5, -1.5, 1.5, 1.5) for t in prose_r + labels]
        draw = [tight_ink(page, r, text_cover) for r in draw]       # what each drawing actually prints
        draw = [r for r in draw if r is not None]
        draw.sort(key=lambda r: r.y0)

        def union(a, b):                 # fitz '|' ignores zero-width rects (straight lines), so do it by hand
            return fitz.Rect(min(a.x0, b.x0), min(a.y0, b.y0), max(a.x1, b.x1), max(a.y1, b.y1))
        clusters, members = [], []
        for r in draw:
            if clusters and not any(clusters[-1].y1 < p.y0 and p.y1 < r.y0 for p in prose_r):
                clusters[-1] = union(clusters[-1], r); members[-1].append(r)
            else:
                clusters.append(fitz.Rect(r)); members.append([r])
        for c, mem in zip(clusters, members):
            if c.height < 8 and c.width < 40:
                continue
            if all(m.height < 1.2 and m.width < 160 for m in mem):
                continue                 # only fraction bars: an equation in the text/options, not a figure
            if c.height < 22 and c.width < 60 and all(m.width < 20 and m.height < 20 for m in mem):
                continue                 # a few small marks (nuclide notation, a symbol in the text), not a diagram
            for _ in range(3):           # labels hang off labels ("speed" over "m/s")
                for t in labels:
                    if t.intersects(c + (-30, -18, 30, 12)) and not any(c.y1 < p.y0 and p.y1 < t.y0 or t.y1 < p.y0 and p.y1 < c.y0 for p in prose_r):
                        c = union(c, t)
            if c.height < 10:            # a lone rule (e.g. end-of-paper line), not a figure
                continue
            c = grow_to_ink(page, c, fitz.Rect(CONTENT_X0, y0, CONTENT_X1, y1), exclude=prose_r)
            figs.append({'page': s['page'], 'bbox': [round(c.x0 - 3, 1), round(c.y0 - 3, 1), round(c.x1 + 3, 1), round(c.y1 + 3, 1)]})
    return figs


def find_node(q, path):
    node = q
    for label in path[1:]:
        kids = {k['label']: k for k in node.get('parts', [])}
        if label not in kids:
            return node, False
        node = kids[label]
    return node, True


def process(qp_path):
    m = re.search(r'raw/(\w+)/(\d{4})-(\w\w)/qp_(\d\d)\.pdf$', qp_path.replace('\\', '/'))
    syl, year, session, pv = m.group(1), int(m.group(2)), m.group(3), m.group(4)
    folder = f'{year}-{session}'
    qp = cleaned(qp_path)
    ms_raw = os.path.join(os.path.dirname(qp_path), f'ms_{pv}.pdf')
    ms = cleaned(ms_raw) if os.path.exists(ms_raw) else None
    meta, questions = extract(qp, syl, year, session, pv)
    doc = fitz.open(qp)
    msdoc = fitz.open(ms) if ms else None
    w = Writer(meta)
    ms_scan = bool(msdoc) and not any(pg.get_text().strip() for pg in msdoc[1:])   # Nov 2002: the mark scheme is page pictures
    if msdoc and meta.get('total_marks_source') == 'standard' and (pv[0] == '0' or subjects.rule(syl, 'ms_max_mark')):   # old covers print no
        # total: the mark scheme does. Chemistry: any year (2015 ATP = 60, not the standard 40; 'maximum raw mark 60')
        mm = re.search(r'MAXIMUM\s+(?:RAW\s+)?MARK:?\s*(\d+)' if subjects.rule(syl, 'ms_max_mark') else r'MAXIMUM\s+MARK:?\s*(\d+)',
                       ' '.join(pg.get_text() for pg in msdoc[:4]), re.I)
        if mm and f'{syl}_{year}{session}_{pv}' in MS_TOTAL_SLIPS:     # the MS cover misprints the total (C5)
            meta['total_marks'], meta['total_marks_source'] = MS_TOTAL_SLIPS[f'{syl}_{year}{session}_{pv}'], 'standard (MS cover slip)'
        elif mm:
            meta['total_marks'], meta['total_marks_source'] = int(mm.group(1)), 'mark scheme'
        elif f'{syl}_{year}{session}_{pv}' in SCAN_TOTALS:
            meta['total_marks'], meta['total_marks_source'] = SCAN_TOTALS[f'{syl}_{year}{session}_{pv}'], 'mark scheme (scan)'
        elif f'{year}{session}_{pv}' in SCAN_TOTALS and subjects.is_physics(syl):    # mark scheme cover is a picture: read by eye
            meta['total_marks'], meta['total_marks_source'] = SCAN_TOTALS[f'{year}{session}_{pv}'], 'mark scheme (scan)'
    key = mcq_key(msdoc) if (msdoc and meta['is_mcq']) else {}
    if meta['is_mcq'] and not key and f'{syl}_{year}{session}_{pv}' in SCAN_KEYS:   # (C8) key read by eye from the scan
        key = {i + 1: c for i, c in enumerate(SCAN_KEYS[f'{syl}_{year}{session}_{pv}'])}
    ms_rows = structured_rows(msdoc, meta['paper_type'] == 'practical_test' and pv[0] == '0') if (msdoc and not meta['is_mcq']) else []
    ms_qtotals = [int(x) for x in re.findall(r'\[\s*Total:?\s*(\d+)\s*\]', ' '.join(pg.get_text() for pg in msdoc[1:]), re.I)] \
        if (msdoc and pv[0] == '0' and meta['paper_type'] == 'practical_test') else []
    # 9702 practical / planning papers to 2009 print no [n]: the question marks come from the MS ('[Total: 20]' per question,
    # 2005: '20 marks in total') - ALEVEL_PLAN A0
    alev_pr = subjects.is_alevel(syl) and meta['paper_type'] in ('practical_test', 'advanced_practical_skills',
                                                                 'planning_analysis_evaluation')
    if msdoc and alev_pr:
        ms_qtotals = [int(a_ or b_) for a_, b_ in re.findall(r'\[\s*Total:?\s*(\d+)\s*\]|\b(\d{1,2}) marks in total',
                                                             ' '.join(pg.get_text() for pg in msdoc[1:]), re.I)]
    maths = subjects.subject(syl)['maths_text']
    comm_marks = 0
    if maths and ms_rows:              # a section-wide note at the top of every question after it (M1, Dhruv)
        from ms import section_notes
        ms_rows = section_notes(msdoc, ms_rows)
    if maths and ms_rows:              # investigation papers: communication marks belong to the paper, not to a part
        ms_rows, comms = fold_communication(ms_rows)
        if comms:
            meta['communication'] = []
            for c in comms:
                mk = sum(int(re.match(r'C?(\d+)', x).group(1)) for x in c['marks_codes'][:1] if re.match(r'C?\d+', x))
                meta['communication'].append({'marks': mk, 'text': c['text'], 'criteria': [k['label'] for k in c['criteria']],
                                              'segments': c['segments']})
                comm_marks += mk
    for r in ms_rows:                  # Cambridge numbered a mark scheme differently from its paper (read by eye, Dhruv round 22)
        fix = (MS_RELABEL.get(f'{syl}_{year}{session}_{pv}') or (MS_RELABEL.get(f'{year}{session}_{pv}', {})
               if subjects.is_physics(syl) else {})).get(r['label'])   # bare keys = physics slips (C7 457)
        if fix:
            r['label'], r['path'] = fix[0], fix[1]
    if not msdoc:
        meta['mark_scheme'] = 'missing'

    def export_segments(node, path, qid):
        for k in node.get('parts', []):
            k['path'] = paren(path + (k['label'],))
            export_segments(k, path + (k['label'],), qid)

    queue = []
    for q in questions:
        qid = q['id']
        path = (q['number'],)
        export_segments(q, path, qid)
        if q['type'] == 'mcq':
            for i, f in enumerate(mcq_figures(doc, q)):
                if subjects.is_chem(syl):  # end atoms sticking out of the crop leaked as text lines ('H H') (C2a r47, 349)
                    import store as _st
                    f['bbox'] = [round(v, 1) for v in _st.edge_words(doc[f['page'] - 1], fitz.Rect(f['bbox']), atoms_only=True)]
                f['id'] = f'{qid}_fig{chr(65 + i)}'
                f['caption'] = None; f['part'] = ''; f['alt'] = ''
                q['figures'].append(f)
            q['answer'] = key.get(q['number'])
            if q['answer'] == 'DISCOUNTED':        # Cambridge removed this question from the marking
                q['answer'], q['discounted'] = None, True
            elif not q['answer'] and msdoc:
                q['review']['reasons'].append('answer key not found in mark scheme')
        else:
            chem = subjects.is_chem(syl)
            if maths or chem:          # a mark-scheme label slip ('15(d)' for the paper's 15(c), 2025 ON 32, round 32): a
                def leaf_paths(n, pth):    # row whose part does not exist goes to the one leaf part no row names (same level)
                    ks = n.get('parts', [])
                    return [pth] if not ks else [x for k_ in ks for x in leaf_paths(k_, pth + (k_["label"],))]
                lv = leaf_paths(q, (q['number'],))
                _plab = lambda p_: str(p_[0]) + ''.join(f'({x})' for x in p_[1:])
                mine = [r for r in ms_rows if r['path'][0] == q['number']]
                seen_, odd_ = set(), set()     # rows whose label is no part, or a part already used (printed twice)
                for i_, r_ in enumerate(mine):
                    if tuple(r_['path']) not in lv or tuple(r_['path']) in seen_:
                        odd_.add(i_)
                    seen_.add(tuple(r_['path']))
                _cnt = {}
                for r_ in mine:
                    _cnt[tuple(r_['path'])] = _cnt.get(tuple(r_['path']), 0) + 1
                def _lm(pth, n=q):         # a leaf part's marks in the paper
                    for k_ in n.get('parts', []):
                        if k_['label'] == pth[0]:
                            return _lm(pth[1:], k_) if pth[1:] else k_.get('marks')
                    return None
                def _rm(r_):
                    return sum(int(c) for c in r_.get('marks_codes') or [] if str(c).isdigit())
                def _slip_ok(i_, r_):      # the FIRST of a label printed twice can be the slip ('2(e)(iii)' twice for (ii),
                    return _cnt[tuple(r_['path'])] > 1 and _rm(r_) == _lm(lv[i_][1:])   # (iii): 2023 ON 63, C2a 343)
                if chem and len(mine) == len(lv) and odd_ and all(
                        tuple(r_['path']) == lv[i_] or _slip_ok(i_, r_) for i_, r_ in enumerate(mine) if i_ not in odd_):
                    for i_, r_ in enumerate(mine):  # one row per part, in order, some labels misprinted ('2(b)' twice for
                        r_['path'] = lv[i_]         # 2(b) and 2(f), 2024 MJ 33; '6(e)(ii)' '6(f)' for 6(d)(ii) 6(e), 32): by order (301)
                        r_['label'] = _plab(lv[i_])  # (the Q column shows the paper's label, Dhruv round 42)
                if chem:                   # ONE paper part with no rows (C2b, ERROR_PATTERNS 351): (a) rows whose printed label is
                    have_ = {tuple(r_['path']) for r_ in mine}          # no part ('1(v)(i)'-(iii) for 1(a)(vi), 2021 FM 42) and whose
                    miss_ = [l_ for l_ in lv if l_ not in have_]      # marks add up to its marks; (b) else the extra LAST row of the part
                    if len(miss_) == 1 and _lm(miss_[0][1:]):       # before it ('pH 4 circled' printed with no label = 2(d), 2021 MJ 31)
                        L_ = miss_[0]; mL_ = _lm(L_[1:])
                        oddr_ = [r_ for r_ in mine if tuple(r_['path']) not in lv]
                        idx_ = [mine.index(r_) for r_ in oddr_]
                        if oddr_ and idx_ == list(range(idx_[0], idx_[0] + len(idx_))) and sum(_rm(r_) for r_ in oddr_) == mL_:
                            for r_ in oddr_:
                                r_['path'] = L_; r_['label'] = _plab(L_)
                        elif not oddr_ and lv.index(L_) > 0:
                            P_ = lv[lv.index(L_) - 1]
                            pr_ = [r_ for r_ in mine if tuple(r_['path']) == P_]
                            nxt_ = lv[lv.index(L_) + 1] if lv.index(L_) + 1 < len(lv) else None
                            after_ok = nxt_ is None or all(mine.index(r_) < mine.index(x_) for r_ in pr_ for x_ in mine
                                                           if tuple(x_['path']) == nxt_)
                            if len(pr_) >= 2 and after_ok and _lm(P_[1:]) is not None and \
                                    sum(_rm(r_) for r_ in pr_) - _lm(P_[1:]) == mL_ == _rm(pr_[-1]):
                                pr_[-1]['path'] = L_; pr_[-1]['label'] = _plab(L_)
                            elif len(pr_) == 1 and after_ok and msdoc and len(pr_[0].get('segments') or []) == 1 and \
                                    len(pr_[0].get('marks_codes') or []) == 2 and str(pr_[0]['marks_codes'][-1]) == str(mL_) and \
                                    _lm(P_[1:]) is not None and _rm(pr_[0]) - _lm(P_[1:]) == mL_:
                                r0_ = pr_[0]; sg_ = r0_['segments'][0]; pg_ = msdoc[sg_['page'] - 1]; bb_ = fitz.Rect(sg_['bbox'])
                                hs_ = sorted({round(min(d_['rect'].y0, d_['rect'].y1), 1) for d_ in pg_.get_drawings()
                                              if d_['rect'].height < 1.5 and d_['rect'].width > 0.5 * bb_.width
                                              and bb_.y0 + 4 < d_['rect'].y0 < bb_.y1 - 4})
                                if len(hs_) == 1:   # the printed row has no label of its own: split the merged row at its rule
                                    ys_ = hs_[0]
                                    top_ = [l_ for l_ in (r0_.get('text') or '').split('\n')]
                                    lines_ = [(round(w_[3]), w_[0], w_[4]) for w_ in pg_.get_text('words') if bb_.x0 < w_[0] < bb_.x1]
                                    below_ = ' '.join(t_ for y_, x_, t_ in sorted(lines_) if ys_ < y_ < bb_.y1 and not re.fullmatch(r'\d+', t_))
                                    new_ = dict(r0_, path=L_, label=_plab(L_), marks_codes=[r0_['marks_codes'][-1]],
                                                segments=[dict(sg_, bbox=[bb_.x0, ys_, bb_.x1, bb_.y1])], text=below_)
                                    r0_['marks_codes'] = r0_['marks_codes'][:-1]
                                    r0_['segments'] = [dict(sg_, bbox=[bb_.x0, bb_.y0, bb_.x1, ys_])]
                                    r0_['text'] = '\n'.join(l_ for l_ in top_ if l_.strip() and l_.strip() not in below_)
                                    ms_rows.insert(ms_rows.index(r0_) + 1, new_); mine.insert(mine.index(r0_) + 1, new_)
                if chem and odd_ and not (len(mine) == len(lv)):   # 2026 practical: every row is ONE marking point, a part's
                    grp_ = []                      # points run M1, M2, M3 while the rows are numbered (i), (ii), (iii)... (302)
                    for r_ in mine:
                        mm_ = re.match(r'[^A-Za-z]{0,4}M(\d)\b', r_.get('text') or '')     # ('+ M2': a charge above)
                        if grp_ and mm_ and int(mm_.group(1)) > 1:
                            grp_[-1].append(r_)
                        else:
                            grp_.append([r_])
                    def mk_(rs):
                        return sum(int(r_['marks_codes'][0]) for r_ in rs if r_.get('marks_codes') and str(r_['marks_codes'][0]).isdigit())
                    def leaf_marks(n, pth):
                        ks = n.get('parts', [])
                        return {pth: n.get('marks')} if not ks else {k: v for k_ in ks for k, v in leaf_marks(k_, pth + (k_['label'],)).items()}
                    pm_ = leaf_marks(q, (q['number'],))
                    if len(grp_) == len(lv) and (pm_ is None or all(mk_(g_) == pm_.get(lv[i_]) for i_, g_ in enumerate(grp_))):
                        for i_, g_ in enumerate(grp_):
                            for r_ in g_:
                                r_['path'] = lv[i_]
                                r_['label'] = _plab(lv[i_])
                if chem:                   # chemistry practical MS numbers its marking points '1(a)(i)'-'(iv)' under a part the
                    for r_ in mine:        # paper does not split (2026 MJ 51/52): the row belongs to that part (ERROR_PATTERNS 289)
                        p_ = tuple(r_['path'])
                        if p_ not in lv and len(p_) > 1 and p_[:-1] in lv:
                            r_['path'] = list(p_[:-1]) if isinstance(r_['path'], list) else p_[:-1]
                            r_['label'] = _plab(p_[:-1])
                named = {tuple(r['path']) for r in mine}
                orphan = [r for r in mine if tuple(r['path']) not in lv and not any(tuple(r['path'])[:len(x)] == x for x in lv)
                          and not any(x[:len(r['path'])] == tuple(r['path']) for x in lv)]
                free = [x for x in lv if x not in named and not any(tuple(r['path'])[:len(x)] == x for r in mine)]
                def _after_prev(o_, f_):   # chemistry: '8(c)(iii)' printed for the paper's 8(d) (2024 MJ 33): the orphan row
                    i_ = lv.index(f_)          # comes right after the rows of the leaf before the free one (ERROR_PATTERNS 281)
                    prev = [k_ for k_, r in enumerate(mine) if i_ and tuple(r['path']) == lv[i_ - 1]]
                    return bool(prev) and mine.index(o_) == max(prev) + 1
                if len(orphan) == 1 and len(free) == 1 and (len(orphan[0]['path']) == len(free[0])
                        and tuple(orphan[0]['path'])[:-1] == free[0][:-1] or chem and _after_prev(orphan[0], free[0])):
                    r_ = orphan[0]
                    r_['path'] = free[0]
                    r_['label'] = str(free[0][0]) + ''.join(f'({x})' for x in free[0][1:])
                elif not orphan and len(free) == 1 and lv.index(free[0]) > 0:
                    # the label printed twice ('12(a)(i)' over the rows of 12(a)(ii), 2023 ON 43, M2 reasons): the
                    # rows past the previous leaf's marks go to the one free leaf when their marks are exactly its marks
                    prv, fr = lv[lv.index(free[0]) - 1], free[0]
                    def mk(n_, pth):
                        for k_ in n_.get('parts', []):
                            if pth and k_['label'] == pth[0]:
                                return mk(k_, pth[1:]) if pth[1:] else k_.get('marks', 0)
                        return None
                    rows_p = [r for r in mine if tuple(r['path']) == prv]
                    val = lambda r: sum(int(c[1:]) if re.fullmatch(r'[ABCM]\d', c) else int(c) if c.isdigit() else 0
                                        for c in r['marks_codes'])
                    mp_, mf_ = mk(q, prv[1:]), mk(q, fr[1:])
                    if prv[:-1] == fr[:-1] and len(rows_p) > 1 and mp_ and mf_:
                        acc, k_ = 0, 0
                        while k_ < len(rows_p) and acc < mp_:
                            acc += val(rows_p[k_]); k_ += 1
                        rest = rows_p[k_:]
                        if acc == mp_ and rest and sum(val(r) for r in rest) == mf_:
                            for r_ in rest:
                                r_['path'] = fr
                                r_['label'] = str(fr[0]) + ''.join(f'({x})' for x in fr[1:])
                    elif maths and len(rows_p) == 1 and len(rows_p[0]['segments']) == 1 and mp_ and mf_ and msdoc is not None:
                        # a part printed with NO label: its answer and mark sit at the bottom of the row above (2016 MJ 41
                        # 13(b) under 13(a)(iii), ERROR_PATTERNS 360): the row's marks are the part's + the free part's ->
                        # cut the row at the mark that starts the free part's marks
                        r0 = rows_p[0]; cds = [c for c in r0['marks_codes'] if c.isdigit()]
                        acc, k_ = 0, 0
                        while k_ < len(cds) and acc < mp_:
                            acc += int(cds[k_]); k_ += 1
                        if acc == mp_ and k_ < len(cds) and sum(int(c) for c in cds[k_:]) == mf_:
                            sg = r0['segments'][0]; pg_ = msdoc[sg['page'] - 1]; x0, y0, x1, y1 = sg['bbox']
                            mx = [w for w in pg_.get_text('words', clip=fitz.Rect(x0, y0, x1, y1)) if w[4] in cds]
                            mx = sorted(mx, key=lambda w: w[1])
                            col_ = [w for w in mx if abs(w[0] - mx[-1][0]) < 6] if mx else []
                            if len(col_) == len(cds):
                                cut = col_[k_][1] - 2
                                prev_ = max([w[3] for w in pg_.get_text('words', clip=fitz.Rect(x0, y0, x1, cut))] + [y0])
                                cut = round((prev_ + col_[k_][1]) / 2, 1)
                                lo_ = [w[4] for w in sorted(pg_.get_text('words', clip=fitz.Rect(x0, cut, x1, y1)), key=lambda w: (w[1], w[0]))
                                       if abs(w[0] - col_[0][0]) >= 6]            # the free part's words (not its marks)
                                new_ = dict(r0, path=fr, label=str(fr[0]) + ''.join(f'({x})' for x in fr[1:]),
                                            segments=[dict(sg, bbox=[x0, cut, x1, y1])], marks_codes=cds[k_:], text='\n'.join(lo_))
                                r0['segments'] = [dict(sg, bbox=[x0, y0, x1, cut])]; r0['marks_codes'] = cds[:k_]
                                t_ = r0['text'].rstrip()
                                for w_ in reversed(lo_):
                                    if t_.endswith(w_):
                                        t_ = t_[:-len(w_)].rstrip()
                                r0['text'] = t_
                                ms_rows.insert(ms_rows.index(r0) + 1, new_)
            if q['id'].startswith('0620_') and MS_SPLIT.get(q['id']) and msdoc is not None:
                # (C8) chemistry: unlabelled parts printed inside another part's row (2004 ON 03: 7(b) and 7(c) under
                # 7(a)(iii)) - a row whose answer starts with the text takes the label; else the row is cut at that line
                for pre_, lab_ in MS_SPLIT[q['id']]:
                    pth_ = (q['number'],) + tuple(re.findall(r'\(([a-z]+)\)', lab_))
                    for r0 in [r for r in ms_rows if r['path'][0] == q['number']]:
                        lines_ = [l_ for l_ in r0['text'].split('\n') if l_.strip() and not re.fullmatch(r'\([a-z]+\)', l_.strip())]
                        if lines_ and lines_[0].startswith(pre_):
                            r0['path'], r0['label'] = pth_, lab_
                            break
                        if not any(l_.startswith(pre_) for l_ in lines_) or len(r0['segments']) != 1:
                            continue
                        sg = r0['segments'][0]; pg_ = msdoc[sg['page'] - 1]; x0, y0, x1, y1 = sg['bbox']
                        hit_ = [b_ for b_ in pg_.get_text('blocks', clip=fitz.Rect(x0, y0, x1, y1)) if b_[4].strip().startswith(pre_)] or \
                               [l_ for l_ in pg_.search_for(pre_, clip=fitz.Rect(x0, y0, x1, y1))]
                        if not hit_:
                            continue
                        cut = (hit_[0][1] if not isinstance(hit_[0], fitz.Rect) else hit_[0].y0) - 2
                        CD_ = re.compile(r'\(?[ABCM]\d\)?|\[\d{1,2}\]|\d')
                        up_ = [w[4] for w in pg_.get_text('words', clip=fitz.Rect(420, y0, x1, cut)) if CD_.fullmatch(w[4])]
                        k_ = min(len(up_), len(r0['marks_codes']))
                        i_ = next(i for i, l_ in enumerate(r0['text'].split('\n')) if l_.startswith(pre_))
                        tl_ = r0['text'].split('\n')
                        new_ = dict(r0, path=pth_, label=lab_, segments=[dict(sg, bbox=[x0, cut, x1, y1])],
                                    marks_codes=r0['marks_codes'][k_:], text='\n'.join(tl_[i_:]))
                        r0['segments'] = [dict(sg, bbox=[x0, y0, x1, cut])]; r0['marks_codes'] = r0['marks_codes'][:k_]
                        r0['text'] = '\n'.join(tl_[:i_])
                        ms_rows.insert(ms_rows.index(r0) + 1, new_)
                        break
            if q['id'].startswith('9702_') and MS_SPLIT.get(q['id']) and msdoc is not None:
                # (A5b 608) 9702: an unlabelled part printed on the next page of the part above (2010 MJ 33 2(g): the
                # limitations table has no '(g)') - the segment that starts with the text becomes a row of its own
                for pre_, lab_ in MS_SPLIT[q['id']]:
                    pth_ = (q['number'],) + tuple(re.findall(r'\(([a-z]+)\)', lab_))
                    for r0 in [r for r in ms_rows if r['path'][0] == q['number']]:
                        if len(r0['path']) == 1 and r0['segments'] and re.sub(r'^.{0,80}?\b9702\s+\d{1,2}\s+|^\d{1,2}\s+', '', ' '.join(
                                msdoc[r0['segments'][0]['page'] - 1].get_text('text', clip=fitz.Rect(r0['segments'][0]['bbox'])).split())
                                ).startswith(pre_):
                            r0['path'], r0['label'] = pth_, lab_   # (2010 ON 33: the question-level row IS the unlabelled part)
                            break
                        k_ = next((k for k, sg in enumerate(r0['segments']) if k and re.sub(r'^.{0,80}?\b9702\s+\d{1,2}\s+', '', ' '.join(
                            msdoc[sg['page'] - 1].get_text('text', clip=fitz.Rect(sg['bbox'])).split())).startswith(pre_)), None)
                        #   (the segment's text after the page-header box 'GCE AS/A LEVEL - May/June 2010 | 9702 | 33')
                        if k_ is None:
                            continue
                        tl_ = r0['text'].split('\n')
                        i_ = next((i for i, l_ in enumerate(tl_) if l_.strip().startswith(pre_)), len(tl_))
                        new_ = dict(r0, path=pth_, label=lab_, segments=r0['segments'][k_:], marks_codes=[],
                                    text='\n'.join(tl_[i_:]))
                        r0['segments'] = r0['segments'][:k_]; r0['text'] = '\n'.join(tl_[:i_])
                        ms_rows.insert(ms_rows.index(r0) + 1, new_)
                        break
            for row in [r for r in ms_rows if r['path'][0] == q['number']]:
                node, exact = find_node(q, row['path'])
                segs = []
                for j, s in enumerate(row['segments'], 1):
                    s = dict(s)
                    segs.append(s)
                entry = {'label': row['label'], 'text': row['text'], 'codes': row['marks_codes'], 'segments': segs}
                if row.get('shared_with'):
                    entry['shared_with'] = row['shared_with']
                node.setdefault('mark_scheme', []).append(entry)
                # A row nested deeper than the paper goes (MS numbers the bullets of a part, e.g. 6(a)(ii)
                # when the paper's 6(a) has no sub-parts) belongs to that part: fine. Anything else is a mismatch.
                deeper_ok = (not exact and not node.get('parts') and node is not q
                             and len(row['path']) == len(tuple(x for x in (node.get('path') or '') if x == '(')) + 2)
                if not exact and not deeper_ok:
                    q['review']['reasons'].append(f"mark scheme row {row['label']} has no matching part in the paper")
            if (meta['paper_type'] == 'practical_test' or alev_pr) and not q['marks']:   # pre-2009: marks only in the MS (TOTAL n)
                tot = [int(c) for r in ms_rows if tuple(r['path']) == (q['number'],) for c in r['marks_codes'] if str(c).isdigit()]
                if tot:
                    q['marks'] = tot[-1]
                elif len(ms_qtotals) == len(questions) and q['number'] <= len(ms_qtotals):   # 2005-2008: '[Total: 10]' per question
                    q['marks'] = ms_qtotals[q['number'] - 1]
                elif any(r['path'][0] == q['number'] for r in ms_rows):      # else the '[1]' per point, summed
                    q['marks'] = sum(int(m_.group(1)) for r in ms_rows if r['path'][0] == q['number']
                                     for c in r['marks_codes'] for m_ in [re.fullmatch(r'\[?(\d{1,2})\]?', str(c))] if m_)
                elif q['number'] in (SCAN_QMARKS.get(f'{year}{session}_{pv}', {}) if subjects.is_physics(syl) else {}):
                    q['marks'] = SCAN_QMARKS[f'{year}{session}_{pv}'][q['number']]
            if alev_pr and q['marks'] and not any(k.get('marks') for k in leaves(q)) and q.get('parts'):
                # 9702 practicals without printed [n] (Dhruv r64): each part's marks = the [n] of its MS rows (2005: 'Part (c)'
                # headings); a part marked together with its (i) / (ii) (limitations / improvements table) is split evenly;
                # check: the parts add up to the question total, a remainder goes to the parts the MS rows give nothing
                pm_ = {}
                for r in ms_rows:
                    if r['path'][0] == q['number']:
                        pm_[r['label']] = pm_.get(r['label'], 0) + sum(int(m_.group(1)) for c in r['marks_codes']
                                                                      for m_ in [re.fullmatch(r'\[(\d{1,2})\]', str(c))] if m_)
                if not pm_ and msdoc and len(questions) == 1:            # 2005 practical test: 'Part (b) (ii) ... [2]'
                    cur_ = None
                    for ln_ in '\n'.join(pg.get_text() for pg in msdoc[1:]).split('\n'):
                        m1_ = re.match(r'\s*Part\s*\(([a-z])\)\s*(?:\(([ivx]+)\))?', ln_)
                        m2_ = re.match(r'\s*\(([ivx]+)\)', ln_)
                        if m1_:
                            cur_ = f"{q['number']}({m1_.group(1)})" + (f"({m1_.group(2)})" if m1_.group(2) else '')
                        elif m2_ and cur_:
                            cur_ = re.sub(r'\([ivx]+\)$', '', cur_) + f'({m2_.group(1)})'
                        for n_ in re.findall(r'\[(\d{1,2})\]', ln_):
                            if cur_:
                                pm_[cur_] = pm_.get(cur_, 0) + int(n_)
                def node_ms_(k):
                    return sum(v for l_, v in pm_.items() if l_ == k['path'] or l_.startswith(k['path'] + '('))
                whole_ = set(pm_) <= {str(q['number'])}   # 2005 planning: criteria A1..D for the whole plan, no part rows
                given_ = 0
                def give_(n_):
                    nonlocal given_
                    for k in n_.get('parts', []):
                        if k.get('parts') and pm_.get(k['path']) and not any(node_ms_(c) for c in k['parts']):
                            ch_ = k['parts']                     # marked together: split evenly over (i), (ii)
                            for i_, c in enumerate(ch_):
                                c['marks'] = pm_[k['path']] // len(ch_) + (1 if i_ < pm_[k['path']] % len(ch_) else 0)
                            given_ += pm_[k['path']]
                        elif k.get('parts'):
                            give_(k)
                        else:
                            k['marks'] = node_ms_(k); given_ += k['marks']
                give_(q)
                rest_ = q['marks'] - given_
                zero_ = [k for k in leaves(q) if not k.get('marks') and re.sub(r'\([ivx]+\)$', '', k['path']) != k['path']]
                if rest_ > 0 and zero_ and len({re.sub(r'\([ivx]+\)$', '', k['path']) for k in zero_}) == 1:
                    for i_, k in enumerate(zero_):     # e.g. 2(f)(i) limitations / (ii) improvements with no [n] row
                        k['marks'] = rest_ // len(zero_) + (1 if i_ < rest_ % len(zero_) else 0)
                    rest_ = 0
                lim_ = [k for k in leaves(q) if re.search(r'(sources of (error|uncertainty)|limitations).*procedure|improvements? (that )?could',
                                                          ' '.join((k.get('text') or '').split()), re.I)]
                if rest_ > 0 and len(lim_) == 2 and rest_ + sum(k.get('marks') or 0 for k in lim_) == 8:
                    for k in lim_:                     # 'four sources of error or limitations' / 'four improvements':
                        k['marks'] = 4                 # 4 + 4 marks (the MS table prints them in its cells)
                    rest_ = 0
                def sums_(n_):                         # parents = the sum of their parts
                    for k in n_.get('parts', []):
                        if k.get('parts'):
                            sums_(k); k['marks'] = sum(c.get('marks') or 0 for c in k['parts'])
                sums_(q)
                if rest_ and not whole_:
                    q['review']['reasons'].append(f"part marks from the mark scheme add up to {q['marks'] - rest_} of {q['marks']}")
            with_ms = {str(q['number'])} if q.get('mark_scheme') else set()
            def collect(n):
                for k in n.get('parts', []):
                    if k.get('mark_scheme'):
                        with_ms.add(k['path'])
                    collect(k)
            collect(q)
            def covered(p):   # answered on its own row or on a parent's combined row
                return any(p == a or p.startswith(a + '(') for a in with_ms)
            for k in leaves(q):
                if not k.get('mark_scheme') and covered(k['path']):
                    k['mark_scheme_on'] = max((a for a in with_ms if k['path'].startswith(a + '(')), key=len)
            missing = [k['path'] for k in leaves(q) if k.get('marks') and not covered(k['path'])]
            if missing and msdoc and not ms_scan:
                q['review']['reasons'].append('no mark scheme for ' + ', '.join(missing))
        q.update({k: meta[k] for k in ('syllabus', 'subject', 'board', 'exam', 'year', 'session', 'season',
                                       'paper', 'variant', 'paper_code', 'paper_type')})
        q.setdefault('total_marks', q['marks'])
        q.update({'topic': None, 'subtopic': None, 'keywords': [], 'difficulty': None})
        q['pipeline_version'] = paths.PIPELINE_VERSION
        try:                                   # editable copy: text with bold/italic/sub/sup/maths, tables, figure refs
            editable.build(doc, q, msdoc)
        except Exception as e:                 # never lose a paper over it; the exact SVGs are the master copy
            q['review']['reasons'].append(f'editable content failed: {type(e).__name__}: {e}')
        if q['type'] == 'mcq' and subjects.is_alevel(syl):   # 9702 (Dhruv r67): fraction / root options as LaTeX text
            try:
                import alevel_tex
                alevel_tex.bank_options(doc, q)
                ob_ = [b for b in q.get('content', []) if b.get('type') == 'options' and len(b.get('options', [])) == 4]
                if ob_ and q.get('options') and not any((o.get('text') or '').strip() for o in q['options']):
                    # options read as fractions by editable: the record's option text was left empty (r67)
                    for o, b_ in zip(q['options'], ob_[0]['options']):
                        m_ = re.fullmatch(r'\\\((.*)\\\)', (b_.get('html') or '').strip())
                        if m_:
                            o['tex'] = m_.group(1)
                            o['text'] = alevel_tex.plain_of(m_.group(1))
                        else:
                            o['text'] = re.sub(r'<[^>]+>', '', b_.get('html') or '')
            except Exception as e:
                q['review']['reasons'].append(f'LaTeX options failed: {type(e).__name__}: {e}')
        OPT = 'options not found as text (likely in a table or diagrams)'
        if q['type'] == 'mcq' and OPT in q['review']['reasons']:
            blocks = q.get('content', [])
            if any(b.get('type') == 'table' and b.get('options') for b in blocks) or \
               any(b.get('type') == 'options' and (b.get('in_figure') or (len(b['options']) == 4 and all(o['html'] for o in b['options'])))
                   for b in blocks):
                q['review']['reasons'].remove(OPT)   # the editable layer found them (options table / drawn options / text)
        q['review']['status'] = 'flagged' if q['review']['reasons'] else 'auto'
        os.makedirs(w.qdir(qid), exist_ok=True)
        with open(os.path.join(w.qdir(qid), f"{qid}.json"), 'w') as f:
            json.dump(q, f, ensure_ascii=False, indent=1)
        if q['review']['reasons']:
            queue.append({'id': qid, 'reasons': q['review']['reasons']})

    if meta.get('erratum'):
        queue.append({'id': f'{syl}_{year}{session}_{pv}', 'reasons': ['paper has an erratum notice (page '
                      + ', '.join(str(e['page']) for e in meta['erratum']) + '): check the corrected question(s)']})
    if maths and 'investigation' in meta['paper_type'] and not sum(q['marks'] for q in questions) and msdoc:
        # 2014-2024 investigation papers print no [n] per part: the marks are in the mark scheme only (ERROR_PATTERNS 67)
        from extract import sum_marks
        def ms_marks(n):
            for k in n.get('parts', []):
                ms_marks(k)
            n['marks'] = sum(int(m_.group(1) or m_.group(2)) for r in n.get('mark_scheme', []) for c in r.get('codes', [])
                             for m_ in [re.match(r'D?[ABM]?(\d{1,2})(?:FT|ft|\s?dep)?$|FT\s?(\d)$', str(c))] if m_)
        for q in questions:
            ms_marks(q)
            q['marks'] = sum_marks(q)
            q['total_marks'] = q['marks']
            q['marks_source'] = 'mark scheme'
            with open(os.path.join(w.qdir(q['id']), f"{q['id']}.json"), 'w') as f:
                json.dump(q, f, ensure_ascii=False, indent=1)
        meta['marks_source'] = 'mark scheme'
    found = sum(q['marks'] for q in questions) + comm_marks
    meta['questions'] = len(questions)
    meta['marks_found'] = found
    meta['checks'] = {'marks_match_total': found == meta['total_marks']}
    if meta.get('options') and meta.get('answer_options') and meta['total_marks']:   # 9702 paper 6: each option is worth
        ok_ = all(o.get('marks') == meta['total_marks'] // meta['answer_options'] for o in meta['options'])   # total / 2
        meta['checks'] = {'marks_match_total': ok_, 'options_each': meta['total_marks'] // meta['answer_options']}
        found = meta['total_marks'] if ok_ else found
    if found != meta['total_marks']:
        queue.append({'id': f'{syl}_{year}{session}_{pv}', 'reasons': [f"paper marks found {found}, cover says {meta['total_marks']}"]})
    meta['question_ids'] = [q['id'] for q in questions]
    meta['pipeline_version'] = paths.PIPELINE_VERSION
    with open(os.path.join(w.pdir, 'paper.json'), 'w') as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    return meta, queue


def leaves(node):
    kids = node.get('parts', [])
    if not kids:
        return [node] if 'label' in node else []
    out = []
    for k in kids:
        out += leaves(k)
    return out


def write_index():
    """bank/index.json: one small row per question, for searching and the test builder."""
    rows = []
    for f in paths.question_files():
        q = json.load(open(f))
        rows.append({'id': q['id'], 'file': os.path.relpath(f, ROOT), 'paper_code': q['paper_code'],
                     'year': q['year'], 'session': q['session'], 'paper': q['paper'], 'variant': q['variant'],
                     'number': q['number'], 'type': q['type'], 'marks': q['marks'],
                     'parts': [k['path'] for k in leaves(q)], 'answer': q.get('answer'),
                     'figures': len(q['figures']), 'topic': q.get('topic'), 'keywords': q.get('keywords', []),
                     'review': q['review']['status'], 'text': (q.get('text') or '')[:160]})
    with open(os.path.join(paths.BANK, 'index.json'), 'w') as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=0)


def _safe_process(p):
    try:
        meta, queue = process(p)
    except Exception as e:  # keep going; record the failure for review
        return e
    try:                    # the finished question store (layout + figures + mark scheme), docs/STORE_DESIGN.md
        import store
        store.build(paths.paper_id(meta))
    except Exception as e:
        queue.append({'id': paths.paper_id(meta), 'reasons': [f'store build failed: {e!r}']})
    return meta, queue


if __name__ == '__main__':
    sels = sys.argv[1:]              # '2025-MJ/41' or '0625/2025-MJ/41'; none = every paper
    sel = bool(sels)
    papers = sorted(glob.glob(os.path.join(ROOT, 'raw', '*', '*', 'qp_*.pdf')))
    def wanted(p):
        p = p.replace('\\', '/')
        # '2025-MJ/41' = physics (0625) only; '0607/2025-MJ/41' = that syllabus
        return any(p.endswith(f"{s.rsplit('/', 1)[0] if s.count('/') == 2 else '0625/' + s.rsplit('/', 1)[0]}/qp_{s.rsplit('/', 1)[1]}.pdf") for s in sels)
    if sels:
        papers = [p for p in papers if wanted(p)]
    all_queue = []
    appr = paths.approvals()
    jobs = int(os.environ.get('JOBS', '0')) or min(4, os.cpu_count() or 1)
    if jobs > 1 and len(papers) > 1:
        import multiprocessing
        with multiprocessing.Pool(jobs) as pool:
            results = pool.map(_safe_process, papers, chunksize=1)
    else:
        results = [_safe_process(p) for p in papers]
    for p, res in zip(papers, results):
        try:
            if isinstance(res, Exception):
                raise res
            meta, queue = res
            all_queue += queue
            pid = paths.paper_id(meta)
            if pid in appr and appr[pid].get('cut') != cut_hash(os.path.join(paths.paper_dir(meta), 'paper.json')):
                appr.pop(pid)            # the cut changed: pending until Claude checks it again
            print(f"{meta['paper_code']} {meta['year']}-{meta['session']}: {meta['questions']} questions, "
                  f"marks {meta['marks_found']}/{meta['total_marks']}, flagged {len(queue)}")
        except Exception as e:  # keep going; record the failure for review
            all_queue.append({'id': os.path.relpath(p, ROOT), 'reasons': [f'pipeline error: {e!r}']})
            print('ERROR', p, repr(e))
    os.makedirs(os.path.join(ROOT, 'review'), exist_ok=True)
    qfile = os.path.join(ROOT, 'review', 'queue.json')
    old = json.load(open(qfile)) if (sel and os.path.exists(qfile)) else []
    def paper_id(p):
        m = re.search(r'raw/(\w+)/(\d{4})-(\w\w)/qp_(\d\d)\.pdf$', p.replace('\\', '/'))
        return f'{m.group(1)}_{m.group(2)}{m.group(3)}_{m.group(4)}'
    done = {paper_id(p) for p in papers} | {os.path.relpath(p, ROOT) for p in papers}
    merged = [o for o in old if o['id'].rsplit('_q', 1)[0] not in done] + all_queue
    json.dump(merged, open(qfile, 'w'), ensure_ascii=False, indent=1)
    print('review queue:', len(merged))
    paths.save_approvals(appr)
    write_index()
    import store                     # a question printed in two variants of one session is stored once
    for syl, ses in sorted({tuple(p.replace('\\', '/').split('/')[-3:-1]) for p in papers}):
        store.dupes(ses, syl)

