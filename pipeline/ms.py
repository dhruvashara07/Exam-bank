"""Read Cambridge mark schemes.

MCQ (papers 1, 2): a table of question number -> letter.
Structured (papers 3-6): landscape table with a Question column (labels like 1(b)(iii)),
an Answer column and a Marks column. Each label's rows become one or more page strips.
"""
import os
import re
import pymupdf as fitz
import subjects
from layout import norm

LABEL = re.compile(r'^(\d{1,2})((?:\([a-z]\))?)((?:\([ivx]+\))?)((?:,\([a-z]+\))*)(\d?)\.?$')


def label_text(t):
    """A label cell as printed, tidied: no spaces, Cambridge typos '7(a)((i)' / '3(b((i)' fixed,
    '2(d)(i)&(ii)' read like '2(d)(i),(ii)'."""
    t = t.replace(' ', '').replace('&', ',')
    if _ALEV_LABELS:                       # 9702 (A2): a Symbol-font space glued to the label ('1(b)\uf020', 2021 ON 33 / 35)
        t = t.replace('\uf020', '')
    t = re.sub(r'(?<=\d)MP\d+$', '', t)                              # '4 MP1' (practical marking points, 2017 MJ 53)
    t = re.sub(r'\(\(+', '(', t)
    t = re.sub(r'^(\d{1,2})([a-z])(?=\(|$)', r'\1(\2)', t)          # '9b(i)'
    t = re.sub(r'^(\d{1,2})([a-z])\)', r'\1(\2)', t)                 # '9a)(ii)' (2024 MJ 43 ms, M1)
    t = re.sub(r'^\((\d{1,2})([a-z])\)$', r'\1(\2)', t)                 # '(12b)' (2018 ON 22 ms, M3 pattern 244)
    if _CHEM_LABELS:                       # chemistry only (C2a): '7(c)iii)' (2022 ON 33), '4biv' (2023 ON 42), '4(f)(iii)i' (2023 MJ 42)
        t = re.sub(r'^(\d{1,2}\([a-z]\))([ivx]+)\)$', r'\1(\2)', t)
        t = re.sub(r'^(\d{1,2}\([a-z]\)\([ivx]+)$', r'\1)', t)                  # '4(b)(iv' (2020 ON 42, C3a pattern 378)
        t = re.sub(r'^(\d{1,2}\([a-z]\))([ivx]+)$', r'\1(\2)', t)                 # '1(d)ii' (2017 ON 52, C4a pattern 413)
        t = re.sub(r'\((I[ivx]*|[ivx]*I[ivx]*)\)', lambda m_: '(' + m_.group(1).lower() + ')', t)   # '7(c)(Ii)' (2021 ON 31, C2b 351)
        t = re.sub(r'^(\d{1,2})([a-h])(i|ii|iii|iv|v|vi)$', r'\1(\2)(\3)', t)
        t = re.sub(r'^(\d{1,2}\([a-z]\)\(([ivx]+)\))([ivx])$', lambda m_: m_.group(1) if m_.group(2).endswith(m_.group(3)) else m_.group(0), t)
    return re.sub(r'\(([a-z]+)\(', r'(\1)(', t)


_CHEM_LABELS = False                       # set by structured_rows_table for a chemistry mark scheme
_ALEV_LABELS = False                       # set by structured_rows_table for a 9702 mark scheme


NONUM = re.compile(r'^\([a-z]\)(\([ivx]+\))?$')     # '(b)(ii)' printed without its question number
NONUML = re.compile(r'^\([a-z]\)(,\([a-z]\))+$')   # maths: '(a),(d)' beside ONE graph (2015 ON 41 q3, round 49)
NONUM4 = re.compile(r'^\([a-z]\)\([ivx]+\)\([a-h]\)$')   # maths: '(a)(ii)(b)' (4th level, no number: 2024 MJ 41 q2, M1)
# 1(a)(ii)        a normal row
# 2(a)(i),(ii)    one answer for several parts -> one row per listed part, same pieces
# 8(a)(ii)1       numbered item of 8(a)(ii) -> continues that row


def _lines(page):
    """Text lines of a mark-scheme page, rebuilt from characters. Some mark schemes draw every table
    cell's text in clipped pieces, so PyMuPDF reports 'Que' + 'estion' or '1' + '0(a)' with a character
    printed twice; duplicates are dropped and pieces on one baseline are joined. A gap of more than
    10 pt starts a new line (table columns stay apart)."""
    chars = []
    for b in page.get_text('rawdict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            if abs(l['dir'][1]) > 0.1:
                continue
            for s in l['spans']:
                for c in s['chars']:
                    chars.append((round(c['origin'][1], 1), c['bbox'][0], c['bbox'][2], c['c'], s['size'], c['bbox'][1], c['bbox'][3]))
    chars.sort(key=lambda c: (c[0], c[1]))
    rows = []                                    # group by baseline
    for c in chars:
        if rows and abs(rows[-1][0][0] - c[0]) < 1.2:
            rows[-1].append(c)
        else:
            rows.append([c])
    out = []
    for row in rows:
        row.sort(key=lambda c: c[1])
        kept = []
        for c in row:
            if kept and c[3] == kept[-1][3] and abs(c[1] - kept[-1][1]) < 1.5:
                continue                         # the same character printed twice
            kept.append(c)
        piece = []
        def flush():
            t = norm(''.join(p[3] for p in piece)).strip()
            if t:
                out.append({'x0': min(p[1] for p in piece), 'y0': min(p[5] for p in piece),
                            'x1': max(p[2] for p in piece), 'y1': max(p[6] for p in piece), 'text': re.sub(r'\s+', ' ', t)})
        last = None
        for c in kept:
            if c[3].strip():
                if last is not None and c[1] - last[2] > 10:
                    flush(); piece = []
                elif last is not None and c[1] - last[2] > 0.25 * c[4] and piece and piece[-1][3] != ' ':
                    piece.append((c[0], last[2], c[1], ' ', c[4], c[5], c[6]))
                last = c
            elif not piece:
                continue                         # leading spaces
            piece.append(c)
        flush()
    return sorted(out, key=lambda d: (round(d['y0']), d['x0']))


def mcq_key(doc):
    """Question number -> letter. Works for one table (2017+) and two side-by-side columns (2015-16):
    each number takes the nearest A-D letter to its right on the same row."""
    key = {}
    for page in doc:
        lines = _lines(page)
        nums = [l for l in lines if re.fullmatch(r'\d{1,2}', l['text']) and 1 <= int(l['text']) <= 40]
        letters = [l for l in lines if re.fullmatch(r'[ABCD]', l['text']) or re.search(r'discounted', l['text'], re.I)]
        for n in nums:
            right = [l for l in letters if abs(l['y0'] - n['y0']) < 3.5 and 0 < l['x0'] - n['x1'] < 180]
            if right:
                t = min(right, key=lambda l: l['x0'] - n['x1'])['text']
                key.setdefault(int(n['text']), 'DISCOUNTED' if 'discounted' in t.lower() else t)
    return key


def _table_area(page, lines):
    """Top (below the header row) and bottom (above the footer) of the answer table."""
    header = [l for l in lines if re.match(r'Question\b', l['text']) and l['y0'] < 120]
    if not header and (_maths(page.parent) or subjects.rule(subjects.path_syl(page.parent.name) or '', 'ms_no_header')):
        # maths / chemistry: the table can start lower on a page (general notes above it, 2019 ON 21 p3; chemistry 2024 MJ 41 p5)
        header = [l for l in lines if re.match(r'Question\b', l['text']) and l['x0'] < 130
                  and any(abs(o['y0'] - l['y0']) < 4 and re.match(r'Answer', o['text'].strip()) for o in lines)]
    top = None
    if not header and subjects.rule(subjects.path_syl(page.parent.name) or '', 'ms_no_header'):
        # chemistry 2015: the table runs on to a page with no header row (ms_21 p9: 6(b), Q7 lost, ERROR_PATTERNS 287):
        # it starts under the page's header box ('Page 9 | Mark Scheme | Syllabus | Paper')
        # (2016 MJ 52 p5: a question WITHOUT parts, bare '3' in the Q column, ERROR_PATTERNS 426)
        vr_ = {round(d_['rect'].x0) for d_ in page.get_drawings() if d_['rect'].width < 2 and d_['rect'].height > 40
               and 90 < d_['rect'].x0 < page.rect.width - 90}       # column rules INSIDE the table (Q | Answer | Marks)
        qcol = lambda l: l['x0'] < 100 and re.fullmatch(r'\d{1,2}', l['text'].strip()) and len(vr_) >= 2
        #   (a bare number only in a RULED table: never the numbered 'Generic marking principles' of 2020+ - caught by the blast)
        lab = [l for l in lines if re.match(r'\d{1,2}\([a-z]\)', l['text'].replace(' ', '')) or qcol(l)]
        box = [l for l in lines if l['y0'] < 130 and not re.match(r'\d{1,2}\(', l['text'].replace(' ', '')) and not qcol(l)
               and re.search(r'Page \d+|Mark Scheme|Syllabus|Paper|IGCSE|^\d{2,4}$', l['text'].strip())]
        if lab and box:
            top = max(l['y1'] for l in box) + 3
    if not header and _maths(page.parent) and any('Question' in p_.get_text() for p_ in page.parent):
        # maths 2015-2016: the table runs on to pages with no header row (2015 MJ 31 p3-5: 10 questions without a mark
        # scheme; M4, pattern 321): it starts under the page's header box, when a question number sits in the Q column
        lab = [l for l in lines if l['y0'] > 80 and ((l['x0'] < 60 and re.fullmatch(r'\d{1,2}(\s*\([a-z]\).*)?', l['text'].strip()))
               or (l['x0'] < 100 and re.match(r'\([a-h]\)(\s*\([ivx]+\))?$', l['text'].strip())))]   # ('(b) (i)': 2016 ON 31 p6)
        box = [l for l in lines if l['y0'] < 80 and re.search(
            r'Page \d+|Mark Scheme|Syllabus|Paper|IGCSE|Cambridge International Examinations|^\d{2,4}$', l['text'].strip())]
        vr_ = [d_['rect'] for d_ in page.get_drawings() if d_['rect'].width < 2 and d_['rect'].height > 40]
        if lab and box and min(a['y0'] for a in lab) > max(l['y1'] for l in box) + 10 and \
                len({round(r_.x0) for r_ in vr_}) >= 4:     # (a ruled table: never a page of numbered marking notes,
            top = max(l['y1'] for l in box) + 3            #  2018+ 'Generic marking principles' - caught by the blast)
    if header and header[0]['y0'] >= 120 and subjects.rule(subjects.path_syl(page.parent.name) or '', 'ms_no_header'):
        # chemistry 2025: the table runs on from the page before with NO header row and a new question's header row lower on
        # the page (2025 ON 33 p9: 4(e)(ii)-4(h) above 'Question | Answer | Marks' of Q5 were lost, ERROR_PATTERNS 313):
        # labels above that header row -> the table starts under the page header text
        above = [l for l in lines if re.match(r'\d{1,2}\([a-z]\)', l['text'].replace(' ', '')) and l['y0'] < header[0]['y0'] - 2
                 and l['x0'] < 130]
        box = [l for l in lines if l['y0'] < min((a['y0'] for a in above), default=0) and l['y0'] < 120
               and re.search(r'Page \d+|Mark Scheme|Syllabus|Paper|IGCSE|PUBLISHED|^\d{4}/\d{2}$|20\d\d$', l['text'].strip())]
        if above and box:
            top = max(l['y1'] for l in box) + 3
    if not header and top is None:
        return None
    top = header[0]['y1'] + 3 if top is None else top
    foot = [l['y0'] for l in lines if l['y0'] > page.rect.height - 80 and ('©' in l['text'] or 'Page ' in l['text'])]
    if not foot:                       # a landscape page printed shrunk onto portrait paper (2019 ON 42): footer higher up
        foot = [l['y0'] for l in lines if l['y0'] > top + 20 and ('©' in l['text'] or re.search(r'Page \d+ of \d+', l['text']))]
    bottom = (min(foot) if foot else page.rect.height - 40) - 6
    return top, bottom


def _columns(lines, maths=False):
    """x limits of the label column and the marks column, from the header row
    ('Question | Answer | Marks'); the table layout moved a little between years."""
    for h in lines:
        if re.match(r'Question\b', h['text']) and (h['y0'] < 120 or (maths and any(
                abs(o['y0'] - h['y0']) < 4 and re.match(r'Answer', o['text'].strip()) for o in lines))):
            mk = [l for l in lines if abs(l['y0'] - h['y0']) < 4 and re.fullmatch(r'Marks?', l['text'].strip())]
            if mk:
                return h['x1'] + 2, mk[0]['x0'] - 15
    return 120, 730


MS_RELABEL = {'9702_2009ON_21': {'5(b)(iii)': ('5(b)(ii)', (5, 'b', 'ii'))},     # 9702 A0: Cambridge label slips (MS vs paper)
              '9702_2009ON_31': {'2(a)(i)': ('2(a)', (2, 'a'))},
              '9702_2009ON_33': {'2(i)': ('2(h)', (2, 'h'))},                 # '(i) and (ii)' head of the limitations table
              '9702_2026MJ_34': {'1(a)(i)': ('1(a)', (1, 'a')), '1(a)(ii)': ('1(a)', (1, 'a'))},
              '9702_2011ON_34': {'1(a)': ('1(b)', (1, 'b'))},                 # A5b: 'Measurement for V ...' is the paper's (b)
              '9702_2005ON_04': {'1(b)(i)': ('1(b)', (1, 'b'))},
              '9702_2026FM_33': {'1(e)': ('1(d)', (1, 'd')), '2(g)(ii)': ('2(f)(ii)', (2, 'f', 'ii'))},   # A1: 1(d)'s units mark, 2(f)(ii)
              '2006ON_06': {'4(b)': ('4(b)(i)', (4, 'b', 'i')), '4(c)': ('4(b)(ii)', (4, 'b', 'ii')), '4(d)': ('4(b)(iii)', (4, 'b', 'iii'))},
              '2003ON_03': {'11(a)': ('11(a)(i)', (11, 'a', 'i')), '11(b)': ('11(a)(ii)', (11, 'a', 'ii')),
                            '11(c)(i)': ('11(b)(i)', (11, 'b', 'i')), '11(c)(ii)': ('11(b)(ii)', (11, 'b', 'ii'))},
              # chemistry (C8): the '(iv)' printed after 3(c) is the third mark of 3(d)(iii) (the paper has no (d)(iv))
              '0620_2003MJ_03': {'3(d)(iv)': ('3(d)(iii)', (3, 'd', 'iii'))}}
# (maths entries are keyed WITH the syllabus, '0607_2016ON_31': run.py and ms_layout look that key up first - M4)
# a part the mark scheme does not label: (text the line starts with, label) - read by eye (Dhruv, round 23)
MS_SPLIT = {'0625_2005MJ_02_q07': [('sound ticked', '7(b)')],
            '0625_2005ON_06_q03': [('well judged', '3(c)')],
            '0620_2004ON_03_q07': [('blue (solid)', '7(b)'), ('Mark consequentially', '7(c)')],   # (C8) printed under 7(a)(iii)
            '9702_2010MJ_33_q02': [('Limitations', '2(g)')],   # (A5b 608) the limitations table printed with no '(g)'
            '9702_2010MJ_31_q02': [('Limitations', '2(f)')],   # (A5b 608) ... with no '(f)' (on the page after 2(e))
            '9702_2010ON_33_q02': [('Measurement of d', '2(a)')],   # (A5b 608) the first two points printed with no '(a)'
            '9702_2011MJ_35_q01': [('Evidence of repeat', '1(b)(iv)')],   # (r75 632) Cambridge printed no [1] beside it: its
            '9702_2011MJ_35_q02': [('Evidence of repeat', '2(a)')]}       # own point (the paper gives (b) / (a) 2 marks)


QHEAD = re.compile(r'^(\d{1,2})\.?$')
TOTAL_LINE = re.compile(r'^TOTAL\s+(\d+)$')


def practical_rows(doc):
    """Practical-test mark schemes before 2009 (0625/05): numbered questions '1.' with one line per mark and
    'TOTAL 15' under the last one, no (a)/(b) labels and no table rules. One row per question, ended by its TOTAL line
    (marks_codes = [that total]; the paper itself prints no marks)."""
    rows, cur = [], None
    for pno, page in enumerate(doc):
        if pno == 0:
            continue
        lines = [l for l in _lines(page) if l['y0'] > 66 and l['y1'] < 800]    # page header / footer out
        seg = None

        def push():
            nonlocal seg
            if cur is not None and seg:
                cur['segments'].append({'page': pno + 1, 'bbox': [round(max(0.0, seg[2] - 6), 1), round(seg[0] - 3, 1),
                                                                  round(seg[3] + 6, 1), round(seg[1] + 4, 1)]})
            seg = None
        for l in lines:
            m = QHEAD.match(l['text'])
            if m and l['x0'] < 100 and (cur is None or cur.get('done')):
                cur = {'label': m.group(1), 'path': (int(m.group(1)),), 'segments': [], 'text': '', 'marks_codes': []}
                rows.append(cur)
            if cur is None or cur.get('done'):
                continue
            seg = [l['y0'], l['y1'], l['x0'], l['x1']] if not seg else \
                [seg[0], max(seg[1], l['y1']), min(seg[2], l['x0']), max(seg[3], l['x1'])]
            t = TOTAL_LINE.match(l['text'])
            if t:
                cur['marks_codes'], cur['done'] = [t.group(1)], True
                push()
            else:
                cur['text'] = (cur['text'] + '\n' + l['text']).strip()
        push()
    for r in rows:
        r.pop('done', None)
    return [r for r in rows if r['segments']]


ALEV_LAB = re.compile(r'^\s*(?:(?:Question\s+)?(\d{1,2})(?![\d.])\s*)?(?:Part\s*)?(?:\(([a-z])\s*\d?\s*\)\s*)?(?:\((i{1,3}|iv|vi{0,3}|ix|x)\))?\s*')
ALEV_CODE = re.compile(r'^\[?(\d{1,2})\]?(?:\s*/\s*\d{1,2})*$')


def alevel_practical_rows(doc):
    """9702 practical tests 2002-2006 (papers 3 and 5, ERROR_PATTERNS 480): no table and no question number on most
    papers; a label at the left of a line ('Part (b) (ii)', '(c)  (i)', '(e) (i)', '(d1)', 'Question 2') starts a row,
    criteria under it belong to it (a repeated label continues the row), the part's mark is printed at the right edge
    ('[2]', '2', '3/2/1/0' = 3). Rows without a right-edge mark count their '(1 mark)' notes."""
    rows, cur, q, letter = [], None, 1, None
    W = doc[0].rect.width
    for pno, page in enumerate(doc):
        if pno == 0:
            continue
        lines = _lines(page)
        alltext = ' '.join(l['text'] for l in lines)
        if re.search(r'minimum mark required|MAXIMUM MARK\s*:', alltext):
            continue                                       # grade thresholds / second cover (2005 MJ)
        head = [l['y1'] for l in lines if l['y0'] < 100 and re.search(r'Mark Scheme|Syllabus|GCE|Page \d|^\s*Paper\s*$|^\s*9702\s*$', l['text'])
                or (l['y0'] < 50 and re.search(r'^\s*0?[35]\s*$', l['text']))]   # (A7) not a part's mark '3' (2003 MJ 05 1(a)(v))
        top = (max(head) + 4) if head else 66
        foot = [l['y0'] for l in lines if l['y0'] > page.rect.height - 90 and re.search(r'©|UCLES|University of Cambridge', l['text'])]
        bottom = (min(foot) if foot else page.rect.height - 40) - 4
        gt_ = [l['y0'] for l in lines if l['text'].strip().startswith('Grade thresholds')]
        if gt_:
            bottom = min(bottom, min(gt_) - 4)
        lines = sorted([l for l in lines if top <= l['y0'] <= bottom], key=lambda l: (l['y0'], l['x0']))
        groups = []
        for l in lines:                                    # one printed row: lines within 3 pt
            if groups and abs(groups[-1][0]['y0'] - l['y0']) < 3:
                groups[-1].append(l)
            else:
                groups.append([l])
        words = page.get_text('words')
        starts = []
        for g in groups:
            g.sort(key=lambda l: l['x0'])
            left = ' '.join(l['text'].strip() for l in g if l['x0'] < 125)
            m = ALEV_LAB.match(left) if left else None
            if not m or not (m.group(1) or m.group(2) or m.group(3)) or m.end() == 0:
                continue
            nq, lt, rm = m.group(1), m.group(2), m.group(3)
            if nq and not (lt or rm):
                if int(nq) != q + 1 or not (re.fullmatch(r'\s*(?:Question\s+)?\d{1,2}(?:\s+[A-D]\d(?:/\d)?)?\s*', left)
                                            or re.fullmatch(r'\s*\d{1,2}\s+[A-D]\d(?:/\d)?\s+\S.*', left)) or \
                        (starts and 0 < g[0]['y0'] - starts[-1][0] < 8):
                    continue                               # '9 sets of readings ...', a criterion number under '(d 1)'
            elif nq and int(nq) not in (q, q + 1):
                continue
            if lt and not rm and lt in 'ivx' and letter and not (lt == chr(ord(letter) + 1)):
                lt, rm = None, lt                          # '(i)' after (c): a roman part, not a letter
            if nq:
                q, letter = int(nq), None
            if lt:
                letter = lt
            path = (q,) + ((letter,) if letter and (lt or rm) else ()) + ((rm,) if rm else ())
            starts.append((g[0]['y0'], path))
        cuts = [(y - 4, p) for y, p in starts]
        if cur is not None and (not cuts or cuts[0][0] > top + 2):
            cuts.insert(0, (top - 2, None))
        for i, (y, path) in enumerate(cuts):
            y_end = cuts[i + 1][0] if i + 1 < len(cuts) else bottom + 4
            if path is not None:
                label = str(path[0]) + ''.join(f'({x})' for x in path[1:])
                if not (cur is not None and cur['label'] == label):
                    cur = {'label': label, 'path': path, 'segments': [], 'text': '', 'marks_codes': [], 'notes': 0}
                    rows.append(cur)
            if cur is None:
                continue
            band = [l for l in lines if y <= l['y0'] < y_end]
            if not band:
                continue
            for l in band:
                t = l['text'].strip()
                if l['x0'] >= 440 and ALEV_CODE.match(t):
                    cur['marks_codes'].append(f'[{ALEV_CODE.match(t).group(1)}]')
                elif l['x0'] < 440:
                    cur['text'] = (cur['text'] + '\n' + t).strip()
                cur['notes'] += sum(int(n) for n in re.findall(r'\((\d) marks?\)', t, re.I))
            cur['marks_codes'] += [w[4] for w in words      # a '[2]' at the end of a long line (478)
                                   if y <= w[1] < y_end and w[0] >= 470 and re.fullmatch(r'\[\d{1,2}\]', w[4])
                                   and not any(l['x0'] >= 440 and abs(l['y0'] - w[1]) < 3 for l in band)]
            seg_bottom = min(y_end, max(l['y1'] for l in band) + 6)
            cur['segments'].append({'page': pno + 1, 'bbox': [36.0, round(y, 1), W - 36.0, round(seg_bottom, 1)]})
    for r in rows:
        n = r.pop('notes')
        if not r['marks_codes'] and n:
            r['marks_codes'] = [f'[{n}]']
        r['also'] = []
    return rows


def structured_rows(doc, old_practical=False):
    """old_practical: practical test before 2009 (one row per numbered question, ended by its TOTAL)."""
    rows = []
    if old_practical and subjects.is_alevel(subjects.path_syl(doc.name) or '') and \
            int((re.search(r'/((?:19|20)\d\d)-', doc.name or '') or [0, '9999'])[1]) < 2007:
        rows = alevel_practical_rows(doc)              # 9702 practical tests 2002-2006 (480)
    if not rows:
        rows = practical_rows(doc) if old_practical else []
    if len(rows) < 2:
        rows = structured_rows_columns(doc) if is_column_format(doc) else structured_rows_table(doc)
        if not rows:                   # 2008: the notes page names 'Question/Answer/Mark' but there is no table
            rows = structured_rows_columns(doc)
    out = []
    for r in rows:
        out.append(r)
        for p in r.pop('also', []):            # one answer for several parts: give each part the same pieces
            label = str(p[0]) + ''.join(f'({x})' for x in p[1:])
            out.append({**r, 'label': label, 'path': p, 'shared_with': r['label']})
    return out


def structured_rows_table(doc):
    """[{'label': '1(b)(iii)', 'path': (1,'b','iii'), 'segments': [{page, bbox}], 'text', 'marks_codes'}]"""
    rows, current = [], None
    MATHS = _maths(doc)
    CHEM = subjects.is_chem(subjects.path_syl(doc.name) or '')
    global _CHEM_LABELS
    _CHEM_LABELS = subjects.rule(subjects.path_syl(doc.name) or '', 'ms_labels')   # chemistry (+9702) label typos (label_text, ERROR_PATTERNS 342)
    global _ALEV_LABELS
    _ALEV_LABELS = subjects.is_alevel(subjects.path_syl(doc.name) or '')
    last_px = 1e9
    qoff = 0                     # maths 2015-2016 paper 6: part B numbers its questions from 1 again (M4, pattern 320)
    for pno, page in enumerate(doc):
        lines = _lines(page)
        area = _table_area(page, lines)
        if not area:
            continue
        top, bottom = area
        QX, CX = _columns(lines, MATHS)
        if MATHS and (QX, CX) == (120, 730):        # header words not found (2019 ON 11): the printed column rules decide
            import collections as _c
            cov_ = _c.Counter()
            for d in page.get_drawings():
                if d['rect'].width < 2 and d['rect'].height > 5:
                    cov_[round(d['rect'].x0)] += d['rect'].height
            top_ = max(cov_.values()) if cov_ else 0
            vr = sorted(x for x, h_ in cov_.items() if h_ > 0.5 * top_)          # the table's own rules, not inner tables
            vr = [x for i_, x in enumerate(vr) if not i_ or x - vr[i_ - 1] > 3]
            if len(vr) >= 4:
                QX, CX = vr[1] - 1, vr[2] - 2
                MROW = vr[3] + 1 if len(vr) >= 5 else 1e9
        PX = 1e9                                 # maths 'Partial Marks' column: its numbers (fractions, tables) are no marks
        if MATHS and 'MROW' in locals() and MROW < 1e9 and (QX, CX) != _columns(lines, MATHS):
            PX = MROW
        elif MATHS:
            pml = [l for l in lines if (l['text'].strip().startswith('Partial') or l['text'].strip() == 'Part Marks')
                   and (l['y0'] < 130 or any(abs(o['y0'] - l['y0']) < 4 and o['text'].strip().startswith('Question')
                                             for o in lines))]   # 2015-2017 print 'Part Marks', also under a title (pattern 320)
            pm = [l['x0'] for l in pml]
            if pm:
                mk_ = [o['x0'] + 8 for o in lines if o['text'].strip() in ('Mark', 'Marks') and abs(o['y0'] - pml[0]['y0']) < 4
                       and o['x0'] < pm[0]]        # (the rule right of the 'Mark' heading - not the Answer | Mark rule)
                vr = sorted(round(d['rect'].x0) for d in page.get_drawings() if d['rect'].width < 2 and d['rect'].height > 5
                            and max([CX + 10] + [m_ + 2 for m_ in mk_]) < d['rect'].x0 < pm[0])
                PX = (vr[0] + 1) if vr else pm[0] - 5
            elif last_px < 1e9:
                PX = last_px                         # a page without the header row keeps the scheme's Partial Marks column
            last_px = PX
        # notes printed UNDER the table, outside every cell ('Additional graph notes', 2023 ON 51 / 2020 ON 51 q4): general
        # marking notes, not the last question's answer - the row ends where the table's column rules end
        vb = [d['rect'].y1 for d in page.get_drawings() if d['rect'].height > 3 and d['rect'].width < 2 and d['rect'].y1 > top + 10]
        if vb and any(max(vb) + 4 < l['y0'] < bottom and l['x0'] < QX - 10 and not LABEL.match(label_text(l['text']))
                      for l in lines):
            bottom = min(bottom, max(vb) + 1)
        if MATHS:      # a label printed on ONE text line with its answer ('(a) (i) Correct graph', 2015 ON 42): the label
            wds_ = page.get_text('words')          # part is the words left of the Q column edge (M4, pattern 331)
            sp_ = []
            for l in lines:
                if l['x0'] < QX - 5 and l['x1'] > QX + 5 and re.match(r'\(?[a-z0-9]', l['text'].strip()) and top <= l['y0'] <= bottom:
                    ww = sorted([w for w in wds_ if abs((w[1] + w[3]) / 2 - (l['y0'] + l['y1']) / 2) < 3 and l['x0'] - 1 <= w[0] <= l['x1']],
                                key=lambda w: w[0])
                    lw_ = [w for w in ww if w[2] <= QX + 2]
                    rw_ = [w for w in ww if w[2] > QX + 2]
                    lt_ = ' '.join(w[4] for w in lw_)
                    if lw_ and rw_ and (LABEL.match(label_text(lt_)) or NONUM.match(label_text(lt_)) or ROMAN1.match(label_text(lt_))):
                        sp_.append(dict(l, text=lt_, x1=lw_[-1][2]))
                        sp_.append(dict(l, text=' '.join(w[4] for w in rw_), x0=rw_[0][0]))
                        continue
                sp_.append(l)
            lines = sp_
        qcol = [l for l in lines if l['x0'] < QX and top <= l['y0'] <= bottom]
        labels = [l for l in qcol if LABEL.match(label_text(l['text'])) or ((rows or ((MATHS or CHEM) and any(
                      LABEL.match(label_text(o['text'])) and o['y0'] < l['y0'] + (1 if MATHS else 0) for o in qcol))) and NONUM.match(label_text(l['text'])))
                  or (MATHS and NONUM4.match(label_text(l['text'])))
                  or (MATHS and NONUML.match(label_text(l['text'])) and any(LABEL.match(label_text(o['text'])) and abs(o['y0'] - l['y0']) < 3
                                                                       for o in qcol))
                  or (MATHS and SUB4.match(label_text(l['text'])))
                  or (MATHS and COMM.match(l['text']))
                  or (MATHS and ROMAN1.match(label_text(l['text'])) and (rows or any(
                      LABEL.match(label_text(o['text'])) and o['y0'] < l['y0'] + (1 if MATHS else 0) for o in qcol)))]
        #   maths 2015-2016: the roman label printed alone in the Q column ('(ii)' under '(b) (i)'): its rows were lost
        #   (M4, pattern 320)
        #   maths: '(a)(ii)' without its number is a label also when the first labelled row is on this page (2020 ON 41 q2:
        #   every row after 2(a)(i) was lost; M3 reasons, pattern 243); chemistry the same (2025 MJ 33 q2, pattern 314)
        if MATHS:                    # 2015-2017 print 'Communication in 2 from 1(c)(iii), ...' in the ANSWER column: it starts
            labels += [l for l in lines if l['x0'] < CX and top <= l['y0'] <= bottom and COMMX.match(l['text'].strip())
                       and l not in labels]
            labels.sort(key=lambda l_: l_['y0'])                   # the communication row all the same (M4, pattern 329)
        if MATHS:                    # a label wrapped in the Q column ('5(a)(iv)' over '(b)', 2023 FM 62, M2 reasons):
            mg = []                  # one label '5(a)(iv)(b)' (a 4th level of 5(a)(iv)), not a row '(b)' = 5(b)
            for l in labels:
                if (mg and re.fullmatch(r'\([a-h]\)', label_text(l['text'])) and 0 <= l['y0'] - mg[-1]['y1'] < 4
                        and LABEL.match(label_text(mg[-1]['text'])) and abs(l['x0'] - mg[-1]['x0']) < 25
                        and SUB4.match(label_text(mg[-1]['text']) + label_text(l['text']))):
                    mg[-1] = dict(mg[-1], text=label_text(mg[-1]['text']) + label_text(l['text']), y1=l['y1'])
                    continue
                mg.append(l)
            labels = mg
            mg = []                  # 2015-2016: number, letter and roman printed apart on ONE row ('1' | '(a) (i)'): one label
            for l in sorted(labels, key=lambda l_: l_['y0']):                           # (M4, pattern 320)
                if mg and abs(l['y0'] - mg[-1]['y0']) < 3 and not COMM.match(mg[-1]['text']) and not COMM.match(l['text']):
                    a_, b_ = (mg[-1], l) if mg[-1]['x0'] < l['x0'] else (l, mg[-1])          # left to right
                    ab_ = label_text(a_['text']) + label_text(b_['text'])
                    if (LABEL.match(label_text(a_['text'])) and LABEL.match(ab_)) or (NONUM.match(label_text(a_['text'])) and NONUM.match(ab_)):
                        mg[-1] = dict(a_, text=label_text(a_['text']) + label_text(b_['text']), x1=b_['x1'], y0=min(a_['y0'], b_['y0']))
                        continue
                mg.append(l)
            labels = sorted(mg, key=lambda l_: l_['y0'])
        if not labels and not current:
            continue
        x0, x1 = 58.0, page.rect.width - 58.0
        # some papers (2016 MJ 41/42/62/63 ...) print the table wider than the usual cut: keep marks, totals and the right border
        xr = max([l['x1'] for l in lines if top <= l['y0'] <= bottom] + [0])
        xl = min([l['x0'] for l in lines if top <= l['y0'] <= bottom] + [page.rect.width])
        for d in page.get_drawings():
            r = d['rect']
            if r.height > 3 and r.width < 2 and top - 20 <= r.y0 <= bottom:
                xr = max(xr, r.x1); xl = min(xl, r.x0)
        if xr > x1 - 1:
            x1 = min(page.rect.width, xr + 3)
        if xl < x0 + 1:                          # ... and wider on the left (2016 ON 43: labels at x 56)
            x0 = max(0.0, xl - 3)
        hrules = [d['rect'].y0 for d in page.get_drawings()
                  if d['rect'].height < 2 and d['rect'].width > 0.5 * (x1 - x0)]   # full-width row rules
        # a label printed in the MIDDLE of its cell (2019 ON 33 q11): the row starts at the rule above it, not 4 pt above the label
        qrules_ = sorted((d['rect'].y0, d['rect'].x0) for d in page.get_drawings()   # rules across the Q column = Q-cell boundaries
                         if d['rect'].height < 2 and d['rect'].x0 < QX - 10 and d['rect'].x1 > QX - 15 and d['rect'].width > 20)
        qrules = [ry for ry, _ in qrules_]
        cuts, comm_floor = [], {}
        for k, l in enumerate(labels):
            y_ = l['y0'] - 4
            prev = labels[k - 1]['y1'] if k else top
            above = [ry for ry in qrules if prev + 1 < ry < l['y0'] - 1]
            if MATHS:   # (all labels since round 37: a Venn of 1-pt image tiles touching the rule of 8(b)(ii) lifted its
                #           cut above the whole Venn - 2018 MJ 33 q8, 2020 MJ 31 q11, 2020 ON 33 q8, 2020 ON 43 q8)
                tight = [ry for ry, rx in qrules_ if l['y0'] - 9 < ry < l['y0'] and rx < l['x0'] - 1]
                if tight:              # maths: a 'Communication' row printed 6.5 pt under its full-width rule: the lift
                    comm_floor[id(l)] = max(tight) + 0.5   # climbed the column stubs above the text and the rules of the
                    #   merged cell above (2018 MJ 63 q4 'Justification', 9(b) A1 went into the communication row: marks 35
                    #   of 40; also approved 2019 ON 61 5(c)(ii); M3 reasons, pattern 242) -> never above that rule
            if above and y_ - max(above) > 4:
                y_ = max(above) + 1
            cuts.append((y_, l))
        if MATHS:
            cuts = _lift(page, cuts, QX - 2, top)
            cuts = [(max(c[0], comm_floor[id(c[1])]),) + tuple(c[1:]) if c[1] is not None and id(c[1]) in comm_floor
                    and c[0] < comm_floor[id(c[1])] - (1 if COMM.match(c[1]['text']) else 6) else c for c in cuts]
            #   (other labels: only a cut lifted > 6 pt above its row line - the 2 pt shifts of 92 papers stay as approved)
        if current and (not cuts or cuts[0][0] > top + 4):
            cuts.insert(0, (top, None))          # continuation of the previous label
        headers = [l['y0'] for l in lines if (re.match(r'Question\b', l['text']) and l['x0'] < 130)
                   or (MATHS and re.match(r'(MODELLING|INVESTIGATION)\b|(Modelling|Investigation):', l['text'].strip()))
                   or (MATHS and re.fullmatch(r"(Modelling|Investigation)(\s+[A-Z0-9][\w']*)*\s*", l['text'].strip()))]
        #   ('Modelling DELIVERIES BY SCOOTER', 'Modelling Waste Plastic', a bare 'Modelling': 2024-2025 titles, M1)
        #                                                  part B heading ('MODELLING ...' 2021, 'Modelling: ...' 2025; round 28)
        bheads = [l['y0'] for l in lines if MATHS and (re.match(r'(B\s+)?(MODELLING|Modelling)\b', l['text'].strip())
                                                       or (l['text'].strip() == 'B' and l['x0'] < 60))]
        for i, (y, lab) in enumerate(cuts):
            y_end = cuts[i + 1][0] if i + 1 < len(cuts) else bottom
            y_end = min([y_end] + [h - 3 for h in headers if h > y + 6 and (lab is None or h > lab['y0'])])
            # a new table starts mid-page (a header ABOVE the label never ends its row: the lifted first row of a page
            # reached over the table header and lost its content, round 28 2025 MJ 61 q1(a))
            if lab is not None and MATHS and (COMM.match(lab['text']) or COMMX.match(lab['text'].strip())):
                current = {'label': 'C', 'path': ('C',), 'segments': [], 'text': '', 'marks_codes': [], 'also': []}
                rows.append(current)
            elif lab is not None:
                text = label_text(lab['text'])
                cn = next((r_ for r_ in reversed(rows) if isinstance(r_['path'][0], int)), None) if MATHS else current
                if (MATHS and cn and ROMAN1.match(text) and len(cn['path']) >= 2 and cn['path'][1] not in ROMANS
                        and isinstance(cn['path'][1], str) and not (text == '(i)' and cn['path'][1] == 'h')):
                    text = str(cn['path'][0]) + '(' + cn['path'][1] + ')' + text   # lone roman = the current letter's
                elif MATHS and cn and ROMAN1.match(text) and (len(cn['path']) == 1 or cn['path'][1] in ROMANS):
                    text = str(cn['path'][0]) + text                          # '1(ii)' (no letter in this question)
                elif MATHS and cn and (NONUM.match(text) or NONUM4.match(text)):
                    text = str(cn['path'][0]) + text
                elif (NONUM.match(text) or (MATHS and NONUM4.match(text))) and current:
                    text = str(current['path'][0]) + text
                sub4 = SUB4.match(text) if MATHS else None   # '4(b)(iii)(a)': a fourth level, part of 4(b)(iii) (2021 FM 42)
                if sub4:
                    text = sub4.group(1)
                m = LABEL.match(text)
                if m is None:
                    raise ValueError(f"label {text!r} p{pno+1} y{lab['y0']:.0f} cn={cn and cn['path']}")
                path = (int(m.group(1)),) + tuple(g.strip('()') for g in m.groups()[1:3] if g)
                prev_y = cuts[i - 1][1]['y0'] if i and cuts[i - 1][1] is not None else -1
                if (MATHS and not qoff and path[0] == 1 and rows and any(prev_y < hy < lab['y0'] for hy in bheads)
                        and not (NONUM.match(label_text(lab['text'])) or ROMAN1.match(label_text(lab['text'])))):
                    qoff = max(r_['path'][0] for r_ in rows if isinstance(r_['path'][0], int))
                    #   part B (under its 'B MODELLING' heading) starts again at 1: it continues our numbering (2016 MJ 63)
                if MATHS and qoff and not (NONUM.match(label_text(lab['text'])) or ROMAN1.match(label_text(lab['text']))):
                    path = (path[0] + qoff,) + path[1:]
                if (MATHS and cn and rows and rows[-1]['path'][0] != 'C' and not any(r_['path'][0] == 'C' for r_ in rows)
                        and path[0] == cn['path'][0] - 1 and len(path) > 1 and len(cn['path']) > 1):
                    path = (cn['path'][0],) + path[1:]   # a label going BACK one question inside the next one ('10(b)' printed
                    #   after 11(a) for 11(b), 2017 ON 43): Cambridge's slip - never in communication criteria (M4, pattern 331)
                extra = [x for x in m.group(4).split(',') if x]        # ',(ii),(iii)'
                if (MATHS and not m.group(2) and m.group(3) and m.group(3) not in ('(i)',) and current
                        and len(current['path']) == 3 and current['path'][0] == path[0] and isinstance(current['path'][1], str)):
                    path = (path[0], current['path'][1], path[1])   # maths: '1(ii)' printed after 1(b)(i) = 1(b)(ii)
                    #                                                 (2018 ON 42 q1; M3 reasons, pattern 244)
                if m.group(5) and current and current['path'] == path:
                    pass                                               # numbered item: same row continues
                else:
                    label = str(path[0]) + ''.join(f'({x})' for x in path[1:]) + (sub4.group(2) if sub4 else '')
                    current = {'label': label, 'path': path, 'segments': [], 'text': '', 'marks_codes': [],
                               'also': [path[:-1] + (x.strip('()'),) for x in extra]}
                    rows.append(current)
            body = [l for l in lines if y - 1 <= l['y0'] < y_end - 1 and l['x0'] >= QX and l['x0'] < CX]
            codes = [l['text'] for l in lines if y - 1 <= l['y0'] < y_end - 1 and CX <= l['x0'] < PX and (re.fullmatch(r'\(?[ABCM]\d\)?|\d|\[\d\]', l['text'])
                     or (MATHS and re.fullmatch(r'\d(?:FT|ft|\s?dep)|FT\s?\d|D?[ABM]\d(?:FT|ft|\s?dep)?', l['text'].strip())))]
            if MATHS:                # an 'Alternative method' block repeats the marks: never counted twice (2017 MJ 61 7(b))
                alt_ = [l['y0'] for l in lines if y - 1 <= l['y0'] < y_end - 1 and QX - 5 <= l['x0'] < CX
                        and l['text'].strip().lower().startswith('alternative method')]   # (Answer column only)
                if alt_:
                    codes = [l['text'] for l in lines if y - 1 <= l['y0'] < min(alt_) and CX <= l['x0'] < PX and l['text'] in codes]
            #   (maths 2014-2017: marks printed '1FT', 'FT1', '2FT' - the FT marks were not counted: M4, pattern 329)
            ink = [fitz.Rect(l['x0'], l['y0'], l['x1'], l['y1']) for l in lines if y - 1 <= l['y0'] < y_end - 1]
            if not ink:
                continue
            # pictures in the answer cell count too (2023 MJ 33 q8: the symbol-matching picture under the
            # column headings was cut off at the last text line)
            rot = page.rotation_matrix                # image boxes are unrotated; text is as displayed (landscape pages)
            pics = [r for r in ((fitz.Rect(i['bbox']).quad * rot).rect for i in page.get_image_info())
                    if y - 1 <= r.y0 < y_end - 1 and r.x0 >= QX - 2 and r.x1 <= CX + 2 and r.height >= 12
                    and (r.width >= 12 or CHEM and not MATHS and r.width >= 4)]   # (chemistry: atom letters pasted as narrow
            #   images, 2021 FM 42 6(b)(i) lost its lower H row; round 48)
            # ... but not a picture of the next row (2016 MJ 41 q10: the diode starts above the next label)
            ink_y1 = max(r.y1 for r in ink)
            pics = [r for r in pics if not any(ink_y1 - 1 <= ry <= r.y0 + 1 for ry in hrules)]
            drawn = []
            if MATHS or CHEM:                         # vector drawings in the row count too (a Venn diagram / sketch; chemistry: a
                #   displayed formula drawn under the last text line, 2025 ON 43 6(d)(iv), ERROR_PATTERNS 317)
                for d_ in page.get_drawings():        # below the last text line was cut off, round 28: 2019 ON 42 q8)
                    r_ = d_['rect']
                    if not (y - 1 <= r_.y0 < y_end - 1 and r_.y1 <= y_end + 1 and r_.x0 >= QX - 2):
                        continue
                    if (r_.height < 1.6 and r_.width > 0.45 * (x1 - x0)) or r_.width > 0.9 * (x1 - x0) \
                            or (r_.width < 1.6 and not (CHEM and not MATHS and r_.height < 40 and QX + 6 < r_.x0 < CX - 6
                                                       and y + 2 < r_.y0 and r_.y1 < y_end - 2)):   # (chemistry: a vertical bond, round 48)
                        continue                      # table rules (row / column lines), the page box
                    if d_.get('fill') and not d_.get('color') and r_.width > 0.3 * (x1 - x0):
                        continue                      # a shaded cell background
                    if CHEM and not MATHS and (r_.x1 > CX + 2 or r_.x0 < QX + 2 or max(r_.width, r_.height) > 80
                                               or min(r_.width, r_.height) > 40):
                        continue                      # chemistry: only small strokes inside the Answer cell (bonds), no rules
                    drawn.append(r_)
            seg_bottom = min(y_end, max([r.y1 for r in ink] + [r.y1 for r in pics] + [r.y1 for r in drawn]) + 6)
            if CHEM and not MATHS:                    # (a letter image reaches past the row's own bottom rule: the rule must not
                low_ = max([r.y1 for r in ink] + [(r.y0 + r.y1) / 2 for r in pics] + [r.y1 for r in drawn])   # come into the
                below_ = [ry for ry in hrules if low_ < ry < seg_bottom]                                    # picture, round 49)
                if below_ and any(r.y1 > min(below_) for r in pics):
                    seg_bottom = min(below_) - 0.5
            current['segments'].append({'page': pno + 1, 'bbox': [x0, round(y, 1), x1, round(seg_bottom, 1)]})
            current['text'] = (current['text'] + '\n' + '\n'.join(l['text'] for l in body)).strip()
            current['marks_codes'] += codes
    return rows


SUB4 = re.compile(r'^(\d{1,2}\([a-z]\)\([ivx]+\))(\([a-z]\))$')     # maths: 4(b)(iii)(a)
ROMAN1 = re.compile(r'^\((?:i|ii|iii|iv|v|vi|vii|viii|ix|x)\)$')   # maths: a roman label alone in the Q column
COMM = re.compile(r'^Communication(?::|\s+seen)')
COMMX = re.compile(r'^Communication\s+(?:in|seen)\b')     # maths investigation papers: communication marks (ERROR_PATTERNS 67)


def _lift(page, cuts, x_min, top=None):
    """Maths: a row starts 4 pt above its label, but a numerator ('144' over '233'), a rotated table label ('All pos') or a
    table's top band can be printed higher (round 28): while a word or drawing crosses a row's top cut, the cut moves up
    above it (never above the previous label's line). cuts: [(y, label line or None, ...)] -> same list, y lifted."""
    W = page.rect.width
    ink = [fitz.Rect(w[:4]) for w in page.get_text('words') if w[0] >= x_min]
    ink += [fitz.Rect(im['bbox']) for im in page.get_image_info() if fitz.Rect(im['bbox']).x0 >= x_min   # pasted tables
            and min(fitz.Rect(im['bbox']).width, fitz.Rect(im['bbox']).height) >= 5]
    #   (never a picture of < 5 pt image TILES: the 2015 ON 31 tree's white tiles reach under the (b) label, the cut climbed over the
    #    whole tree and the tree went into row 10(b); M4 round 46, pattern 336)
    drs_ = page.get_drawings()
    import collections as _co
    cover_ = _co.Counter()
    for d in drs_:
        if d['rect'].width < 1.6:
            cover_[round(d['rect'].x0)] += d['rect'].height
    main_x = [x for x, h in cover_.items() if h > 0.3 * page.rect.height]
    for d in drs_:
        r = d['rect']
        if r.width < 1.6 and any(abs(r.x0 - x) < 2.5 for x in main_x):
            continue                                  # a piece of a main column rule (drawn row by row, or in 6 pt pieces:
            #                                           the cut climbed up them, 2021 FM 52 q4(c)(ii))
        if r.x0 < x_min or (r.height < 1.6 and r.width > 0.45 * W) or (r.width < 1.6 and r.height > 0.35 * page.rect.height) \
                or r.width > 0.8 * W:
            continue                                  # the page table's own rules (an inner table's border counts:
            #                                           2021 FM 52 q3(b), its top row printed above the label)
        ink.append(fitz.Rect(r.x0, r.y0, r.x1, max(r.y1, r.y0 + 0.3)))
    out = []
    for i, c in enumerate(cuts):
        y, lab = c[0], c[1]
        if lab is None or (i == 0 and top is None):
            out.append(c); continue
        prev = cuts[i - 1][1] if i else None
        floor = (prev['y1'] + 1) if prev else (cuts[i - 1][0] + 2 if i else top + 1)   # first row of a page: the table top (not the header: its rule came in)
        for _ in range(6):
            cross = [r.y0 for r in ink if r.y0 < y - 0.5 and r.y1 > y + 1 and r.y0 > floor and r.y1 < lab['y1'] + 30]
            if not cross:
                break
            y = min(cross) - 2
        out.append((y,) + tuple(c[1:]))
    return out


def _maths(doc):
    return subjects.is_maths(subjects.path_syl(doc.name) or '')


def _maths_rules(page):
    """2014 maths mark schemes: a ruled table without a header row, Q | Answer | Mark | Notes. x of the long column rules."""
    import collections
    c = collections.Counter()
    for d in page.get_drawings():
        r = d['rect']
        if r.width < 2 and r.height > 5:
            c[round(r.x0)] += r.height
    if not c:
        return None
    top = max(c.values())
    xs = sorted(x for x, h in c.items() if h >= 0.75 * top and h > 60)     # the table's own rules (not a header box, inner tables)
    return xs if len(xs) == 5 else None


NOTE_RE = re.compile(r'Throughout the (modelling|investigation)\b', re.I)


def section_notes(doc, rows):
    """Maths (2026 MJ paper 6): a section-wide note printed once ('Throughout the modelling allow 4% as ...') is cut out of
    the row it fell in and put at the top of the first row of EVERY question after it (Dhruv, M1: top of every modelling
    question). rows: in print order; changed in place."""
    notes = []
    for pno, page in enumerate(doc):
        for l in _lines(page):
            if NOTE_RE.match(l['text'].strip()) and l['x0'] < 160:
                hr = sorted(d['rect'].y0 for d in page.get_drawings()
                            if d['rect'].height < 2 and d['rect'].width > 0.5 * page.rect.width and d['rect'].y0 > l['y1'] + 2)
                txt = [m for m in _lines(page) if m['y0'] >= l['y0'] - 1 and (not hr or m['y1'] <= hr[0] + 1)]
                y1 = hr[0] if hr else max(m['y1'] for m in txt) + 3
                notes.append((pno, l['y0'] - 4, y1))
    for pno, y0, y1 in notes:
        xs = [s_['bbox'] for r in rows for s_ in r['segments'] if s_['page'] == pno + 1]
        if not xs:
            continue
        x0, x1 = min(b[0] for b in xs), max(b[2] for b in xs)
        for r in rows:                                   # cut the note out of the row it fell in
            keep = []
            for s_ in r['segments']:
                b = list(s_['bbox'])
                if s_['page'] == pno + 1 and b[1] < y1 and b[3] > y0:
                    if b[1] < y0 - 3:
                        b[3] = min(b[3], y0)
                    elif b[3] > y1 + 3:
                        b[1] = max(b[1], y1)
                    else:
                        continue
                keep.append({**s_, 'bbox': b})
            r['segments'] = keep
        seen = set()
        for r in rows:
            if not r['segments'] or not isinstance(r['path'][0], int):
                continue
            s0 = r['segments'][0]
            if (s0['page'], s0['bbox'][1]) < (pno + 1, y0) or r['path'][0] in seen:
                continue
            seen.add(r['path'][0])
            r['segments'] = [{'page': pno + 1, 'bbox': [x0, y0, x1, y1], 'note': True}] + r['segments']
    return rows


MATHS_COMM_MARKS = True     # (M4, pattern 329)


def fold_communication(rows):
    """A 'Communication' row (label 'C') owns the rows printed under it that name earlier questions (its criteria):
    they are not mark-scheme rows of those questions. Returns (rows, communication rows)."""
    out, comms, last = [], [], ()
    RN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x']
    def key(p):
        q = p[0] if isinstance(p[0], int) else 0
        let = ord(p[1]) if len(p) > 1 else 0
        rom = RN.index(p[2]) + 1 if len(p) > 2 and p[2] in RN else 0
        return (q, let, rom)
    cur = None
    for r in rows:
        if r['path'][0] == 'C':
            cur = dict(r, criteria=[]); comms.append(cur); continue
        if cur is not None and key(r['path']) <= key(last):
            cur['criteria'].append({'label': r['label'], 'text': r['text']})
            cur['segments'] += r['segments']
            if MATHS_COMM_MARKS and not cur.get('marks_codes') and r.get('marks_codes'):
                cur['marks_codes'] = list(r['marks_codes'])   # the C mark printed beside a criteria line under the label
            #                                                   (2015 MJ 61: 'Communication seen in one of ... / 10(b)' | 1)
            continue
        cur = None
        out.append(r); last = r['path']
    return out, comms


def is_column_format(doc):
    """2015-16 mark schemes: portrait pages, labels in columns (1 / (a) / (i)), no 'Question' table."""
    a_ = subjects.is_alevel(subjects.path_syl(doc.name) or '')
    for page in doc:
        if a_ and page.number == 0:            # 9702: the cover names '(A2 Structured Questions)' + 'answers' + 'MARK
            continue                           # SCHEME' (2009 ON 42: the whole MS read as a table, 1 row - ALEVEL A0)
        t = page.get_text()
        if 'Question' in t and re.search(r'\b[Aa]nswers?\b', t) and 'Mark' in t:    # 'Answer', 'Expected answer'
            if a_ and 2007 <= int((re.search(r'/((?:19|20)\d\d)-', doc.name or '') or [0, '9999'])[1]) <= 2016 and not any(
                    w[4] == 'Question' and any(abs(v[1] - w[1]) < 4 and re.fullmatch(r'[Aa]nswers?', v[4]) for v in ws_)
                    for ws_ in [page.get_text('words')] for w in ws_):
                continue      # (9702 A4, 521) 2016 MJ 5x: 'Question 2 Analysis ...' heading + a 'Mark | Expected Answer'
            return False      # table inside the answer: still the column layout (the table path read 9 'questions')
    return True


OLD_Q, OLD_L, OLD_R = (30, 58), (60, 80), (82, 100)
ROMANS = {'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x'}


def _label_columns(doc):
    """x ranges of the number / letter / roman label columns: they moved between years (2005 tables sit
    20 pt further right than 2015). Taken from where '(a)' and '(i)' tokens are printed most often."""
    import collections
    let, rom, num = collections.Counter(), collections.Counter(), collections.Counter()
    rom2 = []
    for page in doc:
        for x0, y0, x1, y1, w, *_ in page.get_text('words'):
            if x0 > 200:
                continue
            if re.fullmatch(r'\([a-h]\)', w) and w != '(i)':
                let[round(x0 / 4)] += 1
            elif re.fullmatch(r'\((?:i|ii|iii|iv)\)', w):
                rom[round(x0 / 4)] += 1
                if w in ('(ii)', '(iii)', '(iv)'):
                    rom2.append(x0)
            elif re.fullmatch(r'\d{1,2}\.?', w):
                num[round(x0 / 4)] += 1
    if not let:
        return OLD_Q, OLD_L, OLD_R
    lx = let.most_common(1)[0][0] * 4
    if abs(lx - 66) < 8:                      # the 2015-16 layout: keep the tuned ranges
        out = (OLD_Q, OLD_L, OLD_R)
    else:
        nx = max([k * 4 for k, n in num.items() if k * 4 < lx - 4] or [lx - 20], key=lambda x: num[round(x / 4)])
        rx = rom.most_common(1)[0][0] * 4 if rom else lx + 16
        out = ((nx - 8, lx - 4), (lx - 6, lx + 14), (rx - 6, rx + 14))
    if _maths(doc) and rom2:
        # maths 2014-2015: romans are printed RIGHT-aligned ('(iii)' 6 pt left of '(i)'): (ii), (iii) fell outside the roman
        # column and their rows were lost (2014 ON 42, 2015 MJ 42; M4, pattern 322) -> the column starts at the leftmost one
        lo = min(rom2) - 2
        if lo < out[2][0] and lo > lx + 6:
            out = (out[0], (out[1][0], min(out[1][1], lo - 0.5)), (lo, out[2][1]))
    return out


def structured_rows_columns(doc):
    """Rows for the old column layout: label tokens start rows; a row runs down to the next label."""
    cols = _label_columns(doc)
    OLD_Q, OLD_L, OLD_R = cols
    if int((re.search(r'/((?:19|20)\d\d)-', doc.name or '') or [0, '9999'])[1]) < 2013 and cols != (globals()['OLD_Q'], globals()['OLD_L'], globals()['OLD_R']):
        pre09_l = OLD_R[1]                               # pre-2009: a letter (not i/v/x) may sit in the roman column (2005 ON 03 q11)
    else:
        pre09_l = None
    CODE_X = 480 if cols == (globals()['OLD_Q'], globals()['OLD_L'], globals()['OLD_R']) else 420   # 2005: codes at 470
    rows, current, cur = [], None, [0, None, None]
    MATHS, mr, qoff = _maths(doc), None, 0
    CHEM_ = subjects.is_chem(subjects.path_syl(doc.name) or "")   # chemistry-only label rules (427)
    ALEV_ = subjects.is_alevel(subjects.path_syl(doc.name) or "")
    al06_ = ALEV_ and bool(re.search(r'/200[2-6]-[A-Z]{2}/ms', doc.name or ''))
    plan16_ = ALEV_ and bool(re.search(r'/(200[7-9]|201[0-6])-[A-Z]{2}/ms_(?:5\d|05)', doc.name or ''))   # 9702 planning MS 2010-2016 (526)
    old09_ = int((re.search(r'/((?:19|20)\d\d)-', doc.name or '') or [0, '9999'])[1]) < 2009
    old10_ = 2007 <= int((re.search(r'/((?:19|20)\d\d)-', doc.name or '') or [0, '9999'])[1]) < 2010
    old05_ = int((re.search(r'/((?:19|20)\d\d)-', doc.name or '') or [0, '9999'])[1]) < 2005
    doc_mr = None
    if MATHS:
        import collections as _c
        mrs = _c.Counter(tuple(m_) for m_ in (_maths_rules(p_) for p_ in doc) if m_)
        doc_mr = list(mrs.most_common(1)[0][0]) if mrs else None
    for pno, page in enumerate(doc):
        lines = _lines(page)
        words = page.get_text('words')
        if MATHS:                   # a broken text layer prints words as overlapping pieces ('(i' + 'ii)' = '(ii)', '1F' + 'FT'
            fixed = []              # = '1FT', 2014 MJ 62 p4: (f)(ii), (g)(ii) and a 1FT mark were lost - round 30). Normal text
            for w_ in sorted(words, key=lambda q_: q_[0]):          # never overlaps the word before it.
                pr = next((o for o in reversed(fixed) if abs(o[1] - w_[1]) < 2.5 and o[0] < w_[0] < o[2] - 1.0), None)
                if pr is not None:
                    a_, b_ = pr[4], w_[4]
                    k_ = max((n for n in range(1, min(len(a_), len(b_)) + 1) if a_[-n:] == b_[:n]), default=0)
                    if k_:
                        fixed[fixed.index(pr)] = (pr[0], pr[1], max(pr[2], w_[2]), max(pr[3], w_[3]), a_ + b_[k_:]) + tuple(pr[5:])
                        continue
                fixed.append(w_)
            words = fixed
        mr = (_maths_rules(page) or (mr if pno else None) or doc_mr) if MATHS else None   # 2014 maths: marks between the 3rd and 4th rule
        #   (doc_mr: a page whose own rules are hidden by drawn grids takes the scheme's usual rules - 2014 ON 51 p2, pattern 322)
        head = [l['y1'] for l in lines if l['y0'] < 80 and ('Cambridge' in l['text'] or 'Mark Scheme' in l['text'])]
        top = (max(head) + 8) if head else 60
        foot = [l['y0'] for l in lines if l['y0'] > page.rect.height - 80 and ('©' in l['text'] or 'UCLES' in l['text'])]
        bottom = (min(foot) if foot else page.rect.height - 40) - 6
        toks = []
        for x0, y0, x1, y1, w, *_ in words:
            if not (top <= y0 <= bottom):
                continue
            if ALEV_ and w == 'Question' and x0 <= OLD_L[1]:     # (9702 A4, 521) 2016 MJ 5x: 'Question 2 Analysis, ...' heads
                nq = [v for v in words if abs(v[1] - y0) < 3 and x1 < v[0] < x1 + 15 and re.fullmatch(r'\d{1,2}', v[4])]
                if nq:                                           # the question (no number in the number column)
                    toks.append((y0, 'q', int(nq[0][4])))
                    continue
            if ALEV_ and re.fullmatch(r'\([a-hj-p]\)', w) and cur[0] and any(abs(v[1] - y0) < 3 and v[4] in ('Limitations', 'Problems')
                                                                          and 0 < v[0] - x0 < 70 for v in words) \
                    and not (OLD_L[0] <= x0 <= OLD_L[1]):
                toks.append((y0, 'l', w[1]))                     # (r70, 2016 MJ 32) '(g) | (i) Limitations' right of the
                continue                                         # letter column: still the part letter
            if ALEV_ and OLD_L[0] <= x0 <= OLD_L[1] and re.fullmatch(r'\(([a-p])\)\(i\),\(ii\)', w):
                toks.append((y0, 'l', w[1]))                     # (A5b 607, 2010 MJ 32-35) '(f)(i),(ii) Identify limitations
                continue                                         # and improvements': the table is ONE row 2(f) (as 518)
            if ALEV_ and old10_ and w == '(i)' and any(abs(v[1] - y0) < 3 and 0 < v[0] - x1 < 14 and v[4] in ('and', '&') for v in words) \
                    and any(abs(v[1] - y0) < 3 and 0 < v[0] - x1 < 45 and v[4] == '(ii)' for v in words):
                continue      # (A6 644, 2007-09) '(f) (i) & (ii) Identify limitations ...' / '(e) (i) and (ii)': one row 2(f)
            if ALEV_ and w == '(i)' and any(abs(v[1] - y0) < 3 and 0 < v[0] - x1 < 16 and v[4] in ('Limitations', 'Problems') for v in words):
                continue      # (9702 A4, 518) '(g) | (i) Limitations | (ii) Improvements': the table's head, not a label (row 2(g))
            m = re.fullmatch(r'(\d{1,2})\(([a-p])\)[–-]\(([a-p])\)', w)         # '4(a)–(g)'
            m2 = re.fullmatch(r'\(([a-p])\)[–-]?\(([a-p])\)', w)                # '(h)(l)' = (h) to (l)
            m3 = re.fullmatch(r'\(([a-p])\)\(((?:i|ii|iii|iv|v|vi|vii|viii))\)', w) if (CHEM_ and pre09_l and old09_) or plan16_ or al06_ \
                else None         # (A7) 9702 2002-06: '3 (a)(i)' as one word (2004 ON 06 q3)
            if CHEM_ and pre09_l and old09_ and w == 'Question' and x0 <= OLD_L[1]:
                # chemistry 2005 ON 03 (C7, 457): 'Question 1' heading lines, labels '(a)(i)' as one word
                nq = [v for v in words if abs(v[1] - y0) < 3 and x1 < v[0] < x1 + 60 and re.fullmatch(r'\d{1,2}', v[4])]
                if nq:            # the row starts at the first label under the heading (the heading line is dropped)
                    lab = [v[1] for v in words if 0 < v[1] - y0 < 45 and OLD_L[0] <= v[0] <= OLD_L[1] and v[4].startswith('(')]
                    toks.append((min(lab) if lab else y0, 'q', int(nq[0][4])))
                continue
            if m3 and OLD_L[0] - (4 if plan16_ else 0) <= x0 <= OLD_L[1]:
                toks.append((y0, 'l', m3.group(1)))
                toks.append((y0 + 0.01, 'r', m3.group(2)))
                continue
            if plan16_ and x0 < 70 and re.fullmatch(r'[12]', w) and any(abs(v[1] - y0) < 3 and v[4] in ('Planning', 'Analysis,')
                                                                          for v in words):
                toks.append((y0, 'q', int(w)))                   # (526) '1 Planning (15 marks)' / '2 Analysis, ...' left of the
                continue                                         # number column found from the labels (2016 FM 52)
            if OLD_Q[0] <= x0 <= OLD_Q[1] and re.fullmatch(r'\d{1,2}\.?', w):
                if ALEV_ and plan16_ and not any(abs(v[1] - y0) < 3 and v[4] in ('marks)', 'Planning', 'Analysis,') for v in words):
                    continue  # (9702 A4, 526) planning 2010-2016: the numbered 'Additional detail' items 1-8 are no questions
                toks.append((y0, 'q', int(w.rstrip('.'))))   # 2011 MJ 52/61 print '1.' for the question number
            elif OLD_Q[0] <= x0 <= OLD_L[1] and m:
                toks.append((y0, 'q', int(m.group(1))))
                toks.append((y0 + 0.01, 'l', (m.group(2), m.group(3))))
            elif OLD_Q[0] <= x0 <= OLD_L[1] and re.fullmatch(r'(\d{1,2})\(([a-p])\)', w):      # '10(a)' printed as one word
                mm = re.fullmatch(r'(\d{1,2})\(([a-p])\)', w)
                toks.append((y0, 'q', int(mm.group(1))))
                toks.append((y0 + 0.01, 'l', mm.group(2)))
            elif OLD_L[0] <= x0 <= OLD_L[1] and m2 and m2.group(2) not in ROMANS and m2.group(2) > m2.group(1):
                toks.append((y0, 'l', (m2.group(1), m2.group(2))))
            elif 44 <= x0 <= (pre09_l if pre09_l and w[1:-1] not in ROMANS else OLD_L[1]) and re.fullmatch(r'\([a-p]\)', w):
                toks.append((y0, 'l', w[1:-1]))
            elif OLD_L[0] <= x0 <= OLD_L[1] and (re.fullmatch(r'\((?:ii|iii|iv|vi|vii)\)', w) or (CHEM_ and old09_ and w == '(v)')):
                toks.append((y0, 'r', w[1:-1]))                          # a roman part printed in the letter column
            elif OLD_R[0] <= x0 <= OLD_R[1] and re.fullmatch(r'\([ivx]+\)', w):
                toks.append((y0, 'r', w[1:-1]))
            elif ALEV_ and OLD_L[0] <= x0 <= OLD_R[1] + 4 and re.fullmatch(r'\((?:i|ii|iii|iv|v|vi)\)[1-3]', w):
                toks.append((y0, 'r', w[1:w.index(')')]))   # (A7) 9702 2003-04 '(ii)1': item 1 of (b)(ii) (its '2' is text)
            elif CHEM_ and old05_ and OLD_R[0] <= x0 <= OLD_R[1] + 25 and re.fullmatch(r'\((ii|iii|iv|v|vi|vii)\)[A-Za-z]\w*', w):
                toks.append((y0, 'r', re.match(r'\(([ivx]+)\)', w).group(1)))   # (C8) '(iii)from' as one word (2004 ON 03 4(b))
        if MATHS:
            toks += [(l['y0'], 'c', None) for l in lines if l['x0'] < 160 and (COMM.match(l['text']) or COMMX.match(l['text'].strip()))
                     and top <= l['y0'] <= bottom]   # 'Communication in two of 3(a), ...' in the Answer column (2014 ON 51: 329 in the
            #                                          column layout too, pattern 347)
            toks += [(l['y0'] - 0.01, 'b', None) for l in lines if l['x0'] < 60 and l['text'].strip() == 'B' and top <= l['y0'] <= bottom]
        order = {'q': 0, 'l': 1, 'r': 2, 'c': 0, 'b': -1}
        toks.sort(key=lambda t: t[0])
        grouped, row = [], []
        for t in toks:                                  # same text row: number, then letter, then roman
            if row and abs(t[0] - row[0][0]) >= 3:
                grouped += sorted(row, key=lambda r: order[r[1]]); row = []
            row.append(t)
        grouped += sorted(row, key=lambda r: order[r[1]])
        starts = []                                     # (y, path) - tokens on one row combine
        lastrng, rng = [], []
        for y, kind, val in grouped:
            if kind == 'c':
                starts.append((y, ('C',), []))
                continue
            if kind == 'b':                       # 2014 paper 6: part B numbers from 1 again (the paper's are ours, continued)
                qoff = cur[0]
                continue
            if kind == 'q':
                val = val + qoff
                if val != cur[0] + 1:
                    continue
                cur = [val, None, None]
            elif kind == 'l' and cur[0] and isinstance(val, str) and val > 'h' and \
                    not (cur[1] and (cur[1] == chr(ord(val) - 1) or (lastrng and lastrng[-1] >= chr(ord(val) - 1)))):
                if val in ROMANS and cur[1]:                 # '(i)' in the letter column: a roman part
                    cur = [cur[0], cur[1], val]
                elif val in ROMANS and CHEM_ and old09_ and (val == 'i' or cur[2]):
                    cur = [cur[0], None, val]                # (C7 457) '2 (i) ... (vi)': romans under the number
                elif val in ROMANS:
                    continue
                else:
                    continue
            elif kind == 'l' and cur[0] and CHEM_ and val in ROMANS and cur[1] and len(cur) > 1 and cur[2] is None and \
                    starts and abs(starts[-1][0] - y) < 3 and len(starts[-1][1]) == 2:
                cur = [cur[0], cur[1], val]   # chemistry: '(h) (i)' on ONE row = 3(h)(i), not a letter (i) (2015 FM 32 q3, 427)
            elif kind == 'l' and cur[0]:
                span = val if isinstance(val, tuple) else (val, val)
                cur = [cur[0], span[0], None]
                rng = [chr(c) for c in range(ord(span[0]) + 1, ord(span[1]) + 1)]
                lastrng = rng or lastrng
            elif kind == 'r' and cur[1]:
                cur = [cur[0], cur[1], val]
            elif kind == 'r' and CHEM_ and cur[0] and not cur[1] and old09_:
                cur = [cur[0], None, val]          # (C7 457) romans right under the question number: 3(i), 3(ii)
            else:
                continue
            path = tuple(x for x in cur if x is not None)
            also = [(cur[0], x) for x in rng] if kind == 'l' else []
            if starts and abs(starts[-1][0] - y) < 3:
                starts[-1] = (starts[-1][0], path, also or starts[-1][2])
            else:
                starts.append((y, path, also))
        if _maths(doc):     # labels STACKED on one row ('(a) (f)(i) (g)(i)' beside one graph, 2014 ON 42 q4, pattern 362): a label
            st_, ly_ = [], None   # one line under another whose part is printed AGAIN further down is that row's 'also', no row
            for k_, (y_, p_, a_) in enumerate(starts):
                if st_ and p_ != ('C',) and st_[-1][1] not in (None, ('C',)) and 0 < y_ - ly_ < 14 and p_[0] == st_[-1][1][0] \
                        and any(p2 == p_ for _, p2, _ in starts[k_ + 1:]) and len(p_) >= 2:
                    st_[-1] = (st_[-1][0], st_[-1][1], list(st_[-1][2]) + [p_])
                    ly_ = y_
                    continue
                st_.append((y_, p_, a_)); ly_ = y_
            starts = st_
        if CHEM_ and old05_:      # (C8) 'Grade thresholds taken for Syllabus 0620 ...' + its table after the last question
            gt_ = [l['y0'] for l in lines if l['x0'] < 200 and l['text'].strip().startswith('Grade thresholds') and top <= l['y0'] <= bottom]
            if gt_:                                       # (2003 MJ 06): no part of any row
                starts = sorted([s_ for s_ in starts if s_[0] < min(gt_) - 2] + [(min(gt_), ('STOP',), [])], key=lambda s_: s_[0])
        cuts = [(y - 4, p, a) for y, p, a in starts]
        if re.search(r'/(?:200\d|201[012])-', doc.name or '') or _maths(doc):   # (maths too: 2014 MJ 21 q5(b), round 28)
            # a fraction's numerators ('1/u' printed as a fraction, 2012 ON 63 q4(b), round 26) stand above the
            # label's line and reach into it: the row starts above them, not between them and their fraction
            cuts = [(min([y - 4] + [w[1] - 1 for w in words if y - 10 < w[1] < y - 4 and w[3] > y + 1]), p, a)
                    for (y, p, a) in [(y_, p_, a_) for y_, p_, a_ in starts]]
        if _maths(doc):
            labs = {}
            for l in lines:
                for (yy, p_, a_) in cuts:
                    if p_ is not None and abs(l['y0'] - (yy + 4)) < 0.6 and l['x0'] < 100:
                        labs.setdefault(yy, l)
            tmp = [(yy, labs.get(yy, {'y0': yy + 4, 'y1': yy + 14}) if p_ is not None else None, p_, a_) for yy, p_, a_ in cuts]
            cuts = [(t_[0], t_[2], t_[3]) for t_ in _lift(page, tmp, 90)]
        if current and (not cuts or cuts[0][0] > top + 4):
            cuts.insert(0, (top, None, []))
        for i, (y, path, also) in enumerate(cuts):
            y_end = cuts[i + 1][0] if i + 1 < len(cuts) else bottom
            if path == ('STOP',):
                current = None
                continue
            if path == ('C',):
                current = {'label': 'C', 'path': path, 'segments': [], 'text': '', 'marks_codes': [], 'also': []}
                rows.append(current)
            elif path is not None:
                label = str(path[0]) + ''.join(f'({x})' for x in path[1:])
                current = {'label': label, 'path': path, 'segments': [], 'text': '', 'marks_codes': [], 'also': also}
                rows.append(current)
            if current is None:
                continue
            band = [l for l in lines if y - 1 <= l['y0'] < y_end - 1]
            if not band:
                continue
            body = [l for l in band if 100 <= l['x0'] < 480]
            if mr:                                # 2014 maths: the Mark column (numbers, '2FT'); notes beside it are not marks
                codes = [w[4] for w in {(round(w[0]), round(w[1]), w[4]): w for w in words}.values()   # text printed twice (2014 MJ 62 p4)
                         if y - 1 <= w[1] < y_end - 1 and mr[2] - 2 <= w[0] < mr[3] and re.fullmatch(r'\d{1,2}(?:FT|ft)?|C\d|D?[ABM]\d(?:FT|ft)?|FT\d', w[4])]
            else:
                codes = [l['text'] for l in band if l['x0'] >= CODE_X and re.fullmatch(r'\(?[ABCM]\d\)?|\d|\[\d\]', l['text'])]
                if ALEV_:                          # 9702 (478): a '[1]' printed at the END of a long answer line (one span,
                    codes += [w[4] for w in words  # 2009 ON 31 1(d)(ii) 'A calculated correctly ... value. [1]') - the line
                              if y - 1 <= w[1] < y_end - 1 and w[0] >= CODE_X and re.fullmatch(r'\[\d{1,2}\]', w[4])
                              and any(l['x0'] < CODE_X and abs(l['y0'] - w[1]) < 3 for l in band)   # starts left of the codes
                              and not any(l['x0'] >= CODE_X - 1 and abs(l['y0'] - w[1]) < 3 for l in band)]
                if CHEM_ and old05_ and not codes:     # (C8) 2004 ON 05/06: the part's mark '(2)' at the right edge ('(1)'s are inline)
                    codes = ['[' + l['text'].strip()[1:-1] + ']' for l in band if l['x0'] >= 480 and re.fullmatch(r'\(\d{1,2}\)', l['text'].strip())]
            drawn = []
            if _maths(doc):                           # vector drawings in the row count too (2014 MJ 31 q10: the Venn
                for d_ in page.get_drawings():        # diagram's lower half was cut off at the last text line, round 28)
                    r_ = d_['rect']
                    if not (y - 1 <= r_.y0 < y_end - 1 and r_.y1 <= y_end + 1 and r_.x0 >= 90):
                        continue
                    if (r_.height < 1.6 and r_.width > 0.45 * page.rect.width) or r_.width < 1.6 or r_.width > 0.8 * page.rect.width:
                        continue
                    drawn.append(r_)
                for im_ in page.get_image_info():     # and pasted pictures (2014 ON 62 q3: the dotted grids are images -
                    r_ = fitz.Rect(im_['bbox'])       # the rows ended at their label line, pattern 361)
                    if y - 1 <= r_.y0 < y_end - 1 and r_.y1 <= y_end + 1 and r_.x0 >= 90 and min(r_.width, r_.height) >= 5:
                        drawn.append(r_)
            seg_bottom = min(y_end, max([l['y1'] for l in band] + [r.y1 for r in drawn]) + 6)
            current['segments'].append({'page': pno + 1, 'bbox': [36.0, round(y, 1), page.rect.width - 36.0, round(seg_bottom, 1)]})
            current['text'] = (current['text'] + '\n' + '\n'.join(l['text'] for l in body)).strip()
            current['marks_codes'] += codes
    return rows
