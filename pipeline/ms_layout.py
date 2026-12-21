"""Portrait mark scheme of one question with OUR consistent frame (decided with Dhruv 2026-11-03).

    build(q, store) -> {'w': 523, 'h': ..., 'rows': [unit, ...], 'problems': [...], 'modes': {...}}

- header row once at the top (Q | Answer | Marks), grey;
- rows re-wrapped by ms_portrait (column widths from the content of the whole question);
- full black frame: left and right border and a line under every row;
- 'Total: n' is its own last row (label "Total" in the answer column, number under Marks).
Units are the same layout units as everywhere else (draw with store.unit_svg).
"""
import collections, difflib
import os, json, copy, re
import fitz
import ms_portrait as MP
import subjects
from ms import MS_RELABEL, MS_SPLIT
def _R(name):
    """A chemistry rule another subject shares by name (subjects.rule): chemistry = MP.CHEM as before."""
    return subjects.rule(getattr(MP, 'SYL', '0625'), name)


AL_FIX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alevel_ms_fix.json')))   # 9702 slips (r75)
MS_MAP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ms_map.json')))   # rows by meaning (ms_align.py)

W = 523.0
FRAME = '#000000'


def _rect(x0, y0, x1, y1, fill=FRAME):
    return {'d': f'M{x0:.2f} {y0:.2f}L{x1:.2f} {y0:.2f}L{x1:.2f} {y1:.2f}L{x0:.2f} {y1:.2f}Z', 'fill': fill}


def _frame(v, top=False, t=0.6, bottom_from=0.0, bottom_to=None):
    h = v['h']
    v['lines'] += [_rect(0, 0, t, h), _rect(W - t, 0, W, h), _rect(bottom_from, h - t, W if bottom_to is None else bottom_to, h)]
    if top:
        v['lines'].append(_rect(0, 0, W, t))


def _mark_spans(out, Lq, Mx):
    """Cambridge groups rows with a brace and writes 'all 3 B1' beside the middle one: one mark for the three
    parts together (2011 MJ 31 q5(a)(i)-(iii)). Dhruv, round 26: the rows keep their own Q cells, the Marks cell
    is merged over them, and the brace and the words 'all 3' go. Returns how many groups were merged."""
    def num_bb(l):
        pts = [float(x) for x in MP.NUM.findall(l['d'])]
        return (min(pts[0::2]), min(pts[1::2]), max(pts[0::2]), max(pts[1::2])) if len(pts) >= 4 else None
    def has_mark(v):
        return any(t['x'] >= Mx - 1 for t in v['text'])
    n = 0
    for i, v in enumerate(out):
        ans = sorted([t for t in v['text'] if Lq < t['x'] < Mx - 1], key=lambda t: (t['y'], t['x']))
        k = next((j for j in range(len(ans) - 1) if ans[j]['t'].lower() == 'all' and
                  re.fullmatch(r'\d|two|three|four', ans[j + 1]['t'].lower()) and
                  not any(o['y'] == ans[j]['y'] and o['x'] > ans[j + 1]['x'] for o in ans)), None)
        if k is None or not has_mark(v):
            continue
        N = {'two': 2, 'three': 3, 'four': 4}.get(ans[k + 1]['t'].lower()) or int(ans[k + 1]['t'])
        if N < 2:
            continue
        for a in range(max(1, i - N + 1), i + 1):     # a window of N rows holding this one, the others without a mark
            grp = out[a:a + N]
            if len(grp) == N and all(not has_mark(w) for w in grp if w is not v) and \
                    not any(w.get('heading') or any(re.fullmatch(r'Total:?', t['t']) for t in w['text']) for w in grp):
                break
        else:
            continue
        v['text'] = [t for t in v['text'] if t is not ans[k] and t is not ans[k + 1]]
        for w in grp:                                  # the brace: tall stroked pieces in the answer column
            w['lines'] = [l for l in w['lines'] if not (l.get('stroke') and not l.get('fill') and (lambda b: b is not None
                          and Lq < b[0] and b[2] < Mx and b[3] - b[1] > 0.4 * w['h'])(num_bb(l)))]
        for w in grp[:-1]:
            w['mjoin'] = True
        n += 1
    return n



def _shift_path(d, dx):
    """Move an absolute M/L/H/V/C/Z path by dx (x only)."""
    out = []
    for cmd, args in re.findall(r'([A-Za-z])([^A-Za-z]*)', d):
        n = [float(x) for x in MP.NUM.findall(args)]
        if cmd in 'MLCSQT':
            n = [v + dx if i % 2 == 0 else v for i, v in enumerate(n)]
        elif cmd == 'H':
            n = [v + dx for v in n]
        out.append(cmd + ' '.join(f'{v:.2f}' for v in n))
    return ''.join(out)


def _scale_path(d, k):
    out = []
    for cmd, args in re.findall(r'([A-Za-z])([^A-Za-z]*)', d):
        n = [float(x) * k for x in MP.NUM.findall(args)]
        out.append(cmd + ' '.join(f'{v:.2f}' for v in n))
    return ''.join(out)


def _unshrink(u):
    """A landscape mark scheme printed shrunk onto portrait paper (2019 ON 42: 8 pt text): scale the row back up to the
    usual 11 pt so it is laid out like every other year (otherwise it would be kept as printed, tiny and without our frame)."""
    ss = sorted(t['s'] for t in u['text'] if t.get('s'))
    if not ss:
        return u
    med = ss[len(ss) // 2]
    if med >= 9.5 or u['w'] < 400:
        return u
    k = 11.0 / med
    v = copy.deepcopy(u)
    for t in v['text']:
        for key in ('x', 'y', 'w', 's'):
            if key in t:
                t[key] = round(t[key] * k, 2)
    for f in v.get('figs', []) + (v.get('images') or []) + (v.get('glyphs') or []):
        for key in ('x', 'y', 'w', 'h'):
            if key in f:
                f[key] = round(f[key] * k, 2)
        if 'k' in f or f in v.get('figs', []):
            f['k'] = round(f.get('k', 1) * k, 4)
    v['lines'] = [{**l, 'd': _scale_path(l['d'], k)} for l in v['lines']]
    v['w'] = round(u['w'] * k, 2); v['h'] = round(u['h'] * k, 2)
    return v


def _dedupe(u):
    """Some mark schemes draw each cell's text in clipped pieces that repeat a letter where they overlap
    ('ci' + 'ircuit', '1' + '0(a)'): join overlapping pieces on one baseline and drop the repeated letters."""
    ws = sorted(u['text'], key=lambda t: (round(t['y'], 1), t['x']))
    out = []
    for t in ws:
        p = out[-1] if out else None
        if p and abs(p['y'] - t['y']) < 0.6 and p.get('s') == t.get('s') and t['x'] < p['x'] + p['w'] - 0.8 and t['x'] > p['x']:
            if t['x'] + t['w'] <= p['x'] + p['w'] + 0.6 and t['t'] in p['t']:
                continue                              # a repeated piece printed inside the word ('acceptable' + 'a')
            over = max([m for m in range(1, len(t['t']) + 1) if p['t'].endswith(t['t'][:m])] + [0])
            rest = t['t'][over:]
            p = dict(p); p['t'] = p['t'] + rest; p['w'] = round(max(p['x'] + p['w'], t['x'] + t['w']) - p['x'], 2)
            out[-1] = p
            continue
        if p and abs(p['y'] - t['y']) < 0.6 and p.get('s') == t.get('s') and abs(t['x'] - (p['x'] + p['w'])) < 0.4 \
                and not p['t'][-1:] in ',;' and t['t'][:1].isalnum() and p['t'][-1:].isalnum() \
                and p.get('b') == t.get('b') and p.get('i') == t.get('i'):
            p = dict(p); p['t'] = p['t'] + t['t']; p['w'] = round(t['x'] + t['w'] - p['x'], 2)
            out[-1] = p                               # a word split into touching pieces ('a' + 'rrows')
            continue
        out.append(dict(t))
    if len(out) == len(u['text']):
        return u
    v = dict(u); v['text'] = out
    return v


def _dedupe_strict(u):
    """Maths: a BROKEN text layer only (2017 MJ 42 q7: 'B' + 'B1', 'for 310° b' + 'bearing', '(2' + '270'): a piece that
    starts where another starts with the same letters, or whose first letters repeat the end of the piece before it at
    the place those letters are printed. Any other overlap (stacked digits, indices, fractions) is maths, never joined
    (ERROR_PATTERNS 358)."""
    ws = sorted(u['text'], key=lambda t: (round(t['y'], 1), round(t['x'], 1), -len(t['t'])))
    out = []
    for t in ws:
        p = out[-1] if out else None
        if p and abs(p['y'] - t['y']) < 0.3 and abs(p.get('s', 11) - t.get('s', 11)) < 0.1 and abs(t['x'] - p['x']) < 1.0 \
                and t['t'].startswith(p['t']) and len(t['t']) > len(p['t']) and any(c.isalnum() for c in p['t']):
            out[-1] = dict(t)                         # '9' printed under '91.8' (a hair to its left)
            continue
        if p and abs(p['y'] - t['y']) < 0.3 and abs(p.get('s', 11) - t.get('s', 11)) < 0.1 and len(p['t']) > 1 \
                and p['x'] - 0.2 <= t['x'] < p['x'] + p['w'] - 0.8:
            cw = p['w'] / len(p['t'])
            if t['x'] > p['x'] and t['x'] + t['w'] <= p['x'] + p['w'] + 0.6 and p['t'].endswith(t['t']) and any(c.isalnum() for c in t['t']):
                continue                              # 'correct' + 't' printed over its last letter
            if abs(t['x'] - p['x']) < 1.0 and p['t'].startswith(t['t']) and len(t['t']) < len(p['t']):
                continue                              # 'B' printed under 'B1'
            over = max([m for m in range(1, len(t['t']) + 1) if p['t'].endswith(t['t'][:m])] + [0])
            if over and t['t'] != p['t'] and abs((p['x'] + p['w'] - t['x']) - over * cw) < 0.45 * cw * over + 1.0:
                p = dict(p); p['t'] = p['t'] + t['t'][over:]; p['w'] = round(max(p['x'] + p['w'], t['x'] + t['w']) - p['x'], 2)
                out[-1] = p                           # 'for 310° b' + 'bearing': the 'b' printed twice
                continue
        out.append(dict(t))
    if len(out) == len(u['text']):
        return u
    return dict(u, text=out)


def _under_images(u):
    """Words lying inside a small picture of the same label (2022 ON 41 q7, 2022 MJ 41 q9: the labels are printed as
    pictures with a hidden text copy underneath): the picture shows them, the copy would print them a second time."""
    ims = [im for im in (u.get('images') or []) if im.get('w', 0) * im.get('h', 0) < 4000]
    if not ims:
        return u
    inside = lambda t: any(im['x'] - 1 <= t['x'] and t['x'] + t['w'] <= im['x'] + im['w'] + 1
                           and im['y'] - 1 <= t['y'] - 0.7 * t.get('s', 10) and t['y'] <= im['y'] + im['h'] + 1 for im in ims)
    keep = [t for t in u['text'] if not inside(t)]
    if len(keep) == len(u['text']):
        return u
    return dict(u, text=keep)


TICK_GLYPH = re.compile(r'_(2713|2714|221a|f0fc|fc)_', re.I)


def _tidy_boxes(v):
    """Dhruv, round 19 (2024 ON 31 q7(c)): tick boxes look tidy - the tick sits in the exact centre of its box, and the
    words that label the box start a small space after it, on the box's middle line."""
    boxes = []
    for l in v.get('lines', []):
        b = MP._bbox(l['d'])
        if (b and l.get('stroke') and 8 <= b[2] - b[0] <= 26 and 8 <= b[3] - b[1] <= 26
                and abs((b[2] - b[0]) - (b[3] - b[1])) <= 4):
            boxes.append(b)
    if not boxes:
        return
    keep = []
    for g in v.get('glyphs') or []:
        b = None
        if TICK_GLYPH.search(g.get('file', '')):
            cx, cy = g['x'] + g['w'] / 2, g['y'] + g['h'] / 2
            b = next((b for b in boxes if b[0] - 4 <= cx <= b[2] + 4 and b[1] - 4 <= cy <= b[3] + 4), None)
        if b is None:
            keep.append(g); continue
        # the tick picture also caught bits of its box: drawn as a real tick character instead
        import store_text as ST
        sz = round(min(b[3] - b[1], b[2] - b[0]) * 0.75, 2)
        tw = ST._width('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '✓', sz) or sz * 0.78
        v['text'].append({'t': '✓', 'x': round((b[0] + b[2]) / 2 - tw / 2, 2), 'y': round((b[1] + b[3]) / 2 + 0.36 * sz, 2),
                          'w': round(tw, 2), 's': sz, 'f': 'symbol'})
    if v.get('glyphs'):
        v['glyphs'] = keep
    for t in v['text']:                               # ticks drawn as text
        if t['t'].strip() in ('✓', '✔', '√'):
            b = next((b for b in boxes if b[0] - 4 <= t['x'] + t['w'] / 2 <= b[2] + 4 and b[1] - 4 <= t['y'] - 0.35 * t['s'] <= b[3] + 4), None)
            if b is not None:
                t['x'] = round((b[0] + b[2]) / 2 - t['w'] / 2, 2); t['y'] = round((b[1] + b[3]) / 2 + 0.35 * t['s'], 2)
    for b in boxes:                                   # the label beside the box
        line = [t for t in v['text'] if b[2] - 3 <= t['x'] <= b[2] + 20 and b[1] - 2 <= t['y'] <= b[3] + 6]
        if not line:
            continue
        y0 = line[0]['y']
        words = sorted([t for t in v['text'] if abs(t['y'] - y0) < 1.5 and t['x'] >= b[2] - 3], key=lambda t: t['x'])
        dx = b[2] + 5 - words[0]['x']
        ny = round((b[1] + b[3]) / 2 + 0.35 * max(t['s'] for t in words), 2)
        for t in words:
            t['x'] = round(t['x'] + dx, 2); t['y'] = ny


def _full_edges(u):
    rr = MP._rules(u)
    if not rr:
        return None
    vs = [r for r in rr[0] if r[2] - r[0] < 1.3 and r[3] - r[1] > 1.5]
    cov = collections.defaultdict(float)
    xs = MP._cluster([(r[0] + r[2]) / 2 for r in vs])
    for r in vs:
        cov[min(xs, key=lambda e: abs(e - (r[0] + r[2]) / 2))] += r[3] - r[1]
    return sorted(x for x in xs if cov[x] >= 0.7 * u['h'] and x > 20)


def _common_columns(uniq):
    """A row whose printed table lost a column rule (an empty Marks cell drawn without its left line, 2024 MJ 43 q10(c))
    would be laid out with fewer columns: Q column a different width, no Marks column. It gets the missing rule back
    when the other rows of the question all have it and no word crosses it."""
    eds = [_full_edges(u) for _, u in uniq]
    common = collections.Counter(tuple(round(x) for x in e) for e in eds if e)
    if not common:
        return uniq
    std, n = common.most_common(1)[0]
    if n < 2:
        return uniq
    out = []
    for (r, u), e in zip(uniq, eds):
        if e and len(e) < len(std) and all(any(abs(x - s_) < 2 for s_ in std) for x in e):
            miss = [s_ for s_ in std if not any(abs(x - s_) < 2 for x in e)]
            if miss and not any(t['x'] < m_ < t['x'] + t['w'] for m_ in miss for t in u['text']):
                u = dict(u); u['w'] = max(u['w'], max(o_['w'] for _, o_ in uniq))   # (the cut stopped at the lost rule)
                u['lines'] = list(u['lines']) + [
                    {'d': f'M{m_ - 0.24:.2f} 0.00L{m_ + 0.24:.2f} 0.00L{m_ + 0.24:.2f} {u["h"]:.2f}L{m_ - 0.24:.2f} {u["h"]:.2f}Z',
                     'fill': '#000000'} for m_ in miss]
        out.append((r, u))
    return out


def _bottom_rule(u):
    """A row cut a few pt below its own bottom rule (2024 ON 31 q7(c): the cut ends 2.5 pt under it) would get our frame line
    too: two lines. The row ends on that rule when nothing is printed below it."""
    h = u['h']
    segs = collections.defaultdict(float)
    for l in u['lines']:
        b = MP._bbox(l['d'])
        if b is not None and b[3] - b[1] < 1.3 and h - 6 <= b[1] < h - 1.5:
            segs[round(b[1], 1)] += b[2] - b[0]
    ys_ = [y for y, wsum in segs.items() if wsum >= 0.85 * u['w']]
    if not ys_:
        return u
    y = max(ys_)
    below = [t for t in u['text'] if t['y'] - 0.7 * t.get('s', 10) > y] + \
            [f for k_ in ('figs', 'images', 'glyphs') for f in u.get(k_) or [] if f['y'] + f.get('h', 0) > y + 1]
    if below:
        return u
    v = dict(u); v['h'] = round(y + 0.5, 2); v['lines'] = _clip_lines(u['lines'], v['h'])
    return v


def _tighten(u):
    """Cut a row unit down to its table: some years print the table narrower than the cut (2016 ON: empty margins
    left and right of the borders). Without this the margins become empty 'columns'."""
    rr = MP._rules(u)
    if not rr or not u['text']:
        return u
    h = u['h']
    vs = [r for r in rr[0] if r[2] - r[0] < 1.3 and r[3] - r[1] > 1.5]
    cov = {}
    for x in MP._cluster([(r[0] + r[2]) / 2 for r in vs]):
        cov[x] = sum(r[3] - r[1] for r in vs if abs((r[0] + r[2]) / 2 - x) < 1.5)
    full = [x for x, c in cov.items() if c >= 0.7 * h]
    tmin = min(t['x'] for t in u['text']); tmax = max(t['x'] + t['w'] for t in u['text'])
    for f in u.get('figs', []) + (u.get('images') or []):
        tmin = min(tmin, f['x'])
    left = max([x for x in full if x < tmin - 1] + [None], key=lambda v: -1e9 if v is None else v)
    right = min([x for x in full if x > tmax + 1] + [None], key=lambda v: 1e9 if v is None else v)
    if _R('ms_guidance_frame') and right is not None:      # chemistry: an empty Guidance cell (2015, 2026) is still table:
        right = max(x for x in full if x > tmax + 1)          # the OUTER border, not the first rule (ERROR_PATTERNS 282)
    if _R('ms_guidance_frame') and left is not None and \
            any(re.fullmatch(r'\d{1,2}', t['t']) and t['x'] > 0.85 * u['w'] for t in u['text']):   # ... and an empty Q cell of a
        left = min(x for x in full if x < tmin - 1)           # MARKED row printed with no label (2021 MJ 31 2(d)): outer border (351)
    if left is None or left < 4:
        left = 0.0
    if right is None or u['w'] - right < 4:
        right = u['w']
    if left == 0.0 and right == u['w']:
        return u
    v = copy.deepcopy(u)
    dx = -left + 0.5 if left else 0.0
    for t in v['text']:
        t['x'] = round(t['x'] + dx, 2)
    for f in v.get('figs', []) + (v.get('images') or []) + (v.get('glyphs') or []):
        f['x'] = round(f['x'] + dx, 2)
    keep = []
    for l in v['lines']:
        b = MP._bbox(l['d'])
        if b is not None and (b[2] < left - 1 or b[0] > right + 1):
            continue                                  # outside the table
        keep.append({**l, 'd': _shift_path(l['d'], dx)})
    v['lines'] = keep
    v['w'] = round(right - left + 1.0, 2)
    return v


def _clip_lines(lines, h):
    """Drop rules that lie below h, cut those that cross it (the row is now shorter)."""
    out = []
    for l in lines:
        b = MP._bbox(l['d'])
        if b is not None and b[3] - b[1] < 3 and b[1] > h - 3.5:    # horizontal rule at/after the new bottom: our frame replaces it
            continue
        if b is None or b[3] <= h + 0.3:
            out.append(l); continue
        if b[1] >= h - 0.6:
            continue
        if b[2] - b[0] < 3 and not l.get('stroke'):          # vertical rule: shorten
            out.append({**l, 'd': f'M{b[0]:.2f} {b[1]:.2f}L{b[2]:.2f} {b[1]:.2f}L{b[2]:.2f} {h:.2f}L{b[0]:.2f} {h:.2f}Z'})
    return out


def _drop_slivers(v):
    """Vertical rules close to the right edge (the printed table's own border, a few pt inside ours): our frame replaces them."""
    keep = []
    for l in v['lines']:
        b = MP._bbox(l['d'])
        if b and b[2] - b[0] < 3 and (0.8 < b[0] < 20 or W - 20 < b[0] < W - 0.8):
            continue
        if b and b[3] - b[1] < 1.3 and b[2] - b[0] > 40 and W - 8 < b[2] < W - 0.7 and MP._bbox(l['d']) and re.fullmatch(r'M[^M]*Z?', l['d'].strip()):
            l = {**l, 'd': _rect(b[0], b[1], W, b[3])['d']}   # a row line that stops a few pt short of the frame (2023 ON 51 q4)
        keep.append(l)
    v['lines'] = keep


def _split_total(v, info):
    """Take 'Total:' and its number out of the row, if they are the last line; returns (row, total_row or None)."""
    ws = v['text']
    tot = [t for t in ws if re.fullmatch(r'Total:?', t['t'])]
    if len(tot) != 1 or info.get('mode') != 'wrap' or len([w for w in info['new_w'] if w >= 20]) != 3:
        return v, None
    T = tot[0]
    line = [t for t in ws if abs(t['y'] - T['y']) < 2.5]
    below = [t for t in ws if t['y'] > T['y'] + 2.5]
    nums = [t for t in line if t is not T and t['x'] > T['x'] and re.fullmatch(r'[\d.,]+', t['t'])]
    if below or len(nums) != 1:
        return v, None
    N = nums[0]
    lh = max(T.get('s', 11) * 1.25, 14.0)
    others = [t for t in ws if t not in (T, N)]
    v2 = copy.deepcopy(v) if others else None
    if v2 is not None:
        v2['text'] = [t for t in v2['text'] if not (abs(t['y'] - T['y']) < 2.5 and (t['t'] == T['t'] or t['t'] == N['t']))]
    cut = min(T['y'] - 3.0, max(t['y'] for t in others) + 7.0) if others else 0
    if v2 is not None:
        v2['h'] = round(cut + 1.0, 2) if cut + 1.0 < v['h'] else v['h']
    # rules that lie below the cut belong to the removed line
    if v2 is not None:
        v2['lines'] = _clip_lines(v2['lines'], v2['h'])
    nw = [w for w in info['new_w'] if w >= 20]; ne = info['new_edges'][:len(nw) - 1]
    ms0 = ne[-1]                                      # start of the marks column
    row = {'src': v['src'], 'w': W, 'h': 20.0, 'text': [], 'lines': [], 'figs': [], 'glyphs': []}
    a = dict(T); a['t'] = 'Total'; a['x'] = round(ms0 - 8 - a['w'] * 0.95, 2); a['y'] = 14.0
    b = dict(N); b['x'] = round(ms0 + (nw[-1] - b['w']) / 2, 2); b['y'] = 14.0
    row['text'] = [a, b]
    row['lines'].append(_rect(ms0 - 0.3, 0, ms0 + 0.3, 20.0))
    return v2, row


def _own_total(marks, info, rows):
    nw = [w for w in info['new_w'] if w >= 20]
    if len(nw) not in (3, 4, 5):                      # Q | Answer | Marks (| Guidance, 2026 MJ): the total in the Marks column
        return None                                   # (5: maths Q | Answer | Marks | Partial | Guidance, 2026 MJ - no Total
        #                                               row at all was made for every 2026 MJ maths question, M2 reasons)
    ms0 = info['new_edges'][1]
    tpl = next((dict(t) for v in rows for t in v['text'] if t.get('f') and (not MP.ALEVEL or t.get('s', 11) >= 10)),
               {'s': 11.0, 'f': 'sans'})                # (A7 r84, 2003 ON 06 q6: the first word was a superscript '3' -
    #                                                     'Total 8' came out at 7 pt)
    for k in ('i', 'c', 'role', 'u', 'dir'):
        tpl.pop(k, None)
    a = dict(tpl, t='Total', b=1, w=29.3, y=14.0); a['x'] = round(ms0 - 8 - a['w'], 2)
    num = str(marks)
    b = dict(tpl, t=num, b=1, w=round(6.1 * len(num), 2), y=14.0); b['x'] = round(ms0 + (nw[-1] - b['w']) / 2, 2)
    b['x'] = round(ms0 + (nw[2] - b['w']) / 2, 2)
    lines = [_rect(ms0 - 0.3, 0, ms0 + 0.3, 20.0)] + ([_rect(ms0 + nw[2] - 0.3, 0, ms0 + nw[2] + 0.3, 20.0)] if len(nw) >= 4 else [])
    return {'src': rows[-1]['src'], 'w': W, 'h': 20.0, 'text': [a, b], 'lines': lines,
            'figs': [], 'glyphs': [], 'own_total': True}


LABEL_RE = re.compile(r'^(\d{1,2})$|^\(([a-hj-p])\)$|^\(([ivx]{1,4})\)$')   # (practical papers run to (n))
NUMLAB_RE = re.compile(r'^\d{1,2}(\((?:[a-hj-p]|[ivx]{1,4})\)){1,3}$')   # '11(a)' printed as one word (2003 ON 03)
RANGE_RE = re.compile(r'^\(([a-h])\)[–-]\(([a-h])\)$')   # '(a)–(e)': one row for a run of parts (practical, pre-2009)
COMBO_RE = re.compile(r'^(\((?:[a-hj-p]|[ivx]{1,4})\)){2,4}$')   # one answer for several parts: '(iii)(iv)(v)', '(a)(i)(ii)', '(b)(c)'
MARK_RE = re.compile(r'^\(?(?:[ABCMP]\d{1,2}|B\d|\d)\)?$|^\[\d{1,2}\]$')
# marks-column pieces: codes, '[1]' (also printed as '[ ]' + '1', 2014 ON 63), 'max.' ('max. B2', 2015 MJ 23), '+' ('B1 + B1')
MARKISH = lambda x: bool(MARK_RE.match(x) or re.fullmatch(r'[\[\]\s]+|max\.?|\+', x))


def _brace_path(x0, y0, x1, y1, right=True):
    """A clean curly brace from y0 to y1 between x0 and x1 ('}' when right, else '{')."""
    w = max(4.0, min(x1 - x0, 8.0)); m = (y0 + y1) / 2; r = min(4.0, (y1 - y0) / 6)
    a, c = (x0, x0 + w / 2) if right else (x0 + w, x0 + w / 2)
    tip = x0 + w if right else x0
    return (f'M{a:.2f} {y0:.2f}Q{c:.2f} {y0:.2f} {c:.2f} {y0 + r:.2f}L{c:.2f} {m - r:.2f}Q{c:.2f} {m:.2f} {tip:.2f} {m:.2f}'
            f'Q{c:.2f} {m:.2f} {c:.2f} {m + r:.2f}L{c:.2f} {y1 - r:.2f}Q{c:.2f} {y1:.2f} {a:.2f} {y1:.2f}')


def _mnorm(t):
    """Compare a map prefix with a line the same way: marks print as '[1]' in our table but '1' in the
    mark scheme's own text, and a line may still start with the rest of a printed label ('& (ii)')."""
    t = re.sub(r'\[(\d{1,2})\]', r'\1', t)
    t = re.sub(r'\s(?:[ABCM]\d{1,2})(?=\s|$)', '', t)      # a mark code sits in the Marks column, not in the answer text
    toks = t.split()
    while toks and (toks[0] in ('&', '-', '\u2013', 'and', ',') or (toks[0] == 'to' and len(toks) > 1 and toks[1].startswith('(')) or re.fullmatch(r'\((?:[a-hj-p]|[ivx]{1,4})\)([-\u2013]\((?:[a-hj-p]|[ivx]{1,4})\))?,?', toks[0])):
        toks = toks[1:]
    return re.sub(r'\s+', ' ', ' '.join(toks)).strip()

def _merge_headings(out, L, M, pre09=False):
    """A heading without a mark ('trace:', 'Table:', 'Graph:') printed as a row of its own, above the row of the same
    part (Cambridge prints '4  trace:' and '(a) normal at 90°' on two rows): it goes on top of that row - never a row
    with an empty Marks cell (Dhruv, round 26, MS_TABLE_RULES 20)."""
    LH = 12.6
    i = 0
    while i < len(out) - 1:
        v, n_ = out[i], out[i + 1]
        ans = [t for t in v['text'] if L < t['x'] < M]
        marks = [t for t in v['text'] if t['x'] >= M]
        labs = [t for t in v['text'] if t['x'] <= L]
        n_labs = [t for t in n_['text'] if t['x'] <= L]
        txt = ' '.join(t['t'] for t in sorted(ans, key=lambda t: t['x']))
        chead_ = MP.CHEM and ans and not labs and not marks and n_labs and len(ans) <= 6 and (all(t.get('b') for t in ans) or (pre09 and re.fullmatch(
            r'(?i)tests? on (?:the )?(?:solution|solid|residue|filtrate|mixture|liquid)(?: [A-Z])?', txt.strip()))) \
            and len({round(t['y']) for t in ans}) == 1    # (Dhruv r61, 2009 ON 05 q2) 'tests on solution K': heading of the next part
        if chead_:
            labs = n_labs
        if ans and not marks and len({round(t['y']) for t in ans}) == 1 and (chead_ or re.fullmatch(r'[A-Za-z][A-Za-z ]{1,24}:', txt)) \
                and not v.get('lines_extra') and (chead_ or not n_labs or [t['t'] for t in n_labs] == [t['t'] for t in labs]):
            y0 = ans[0]['y']
            m_ = {'src': n_['src'], 'w': n_['w'], 'h': round(n_['h'] + LH, 2),
                  'text': labs + [dict(t, y=round(t['y'] - y0 + 14.0, 2)) for t in ans]
                          + [dict(t, y=round(t['y'] + LH, 2)) for t in n_['text'] if t['x'] > L],
                  'lines': [_rect(b_[0], 0, b_[2], n_['h'] + LH, l.get('fill', FRAME)) if (b_ := MP._bbox(l['d'])) and b_[2] - b_[0] < 2
                            and b_[3] - b_[1] >= n_['h'] - 1 else dict(l, d=_map_path(l['d'], lambda x: x, lambda y: y + LH))
                            for l in n_['lines']],          # column rules run the whole new height
                  'figs': [dict(f, y=f['y'] + LH) for f in n_.get('figs', [])],
                  'glyphs': [dict(g, y=g['y'] + LH) for g in n_.get('glyphs', []) or []]}
            for k in n_:
                if k not in m_:
                    m_[k] = n_[k]
            m_['cont'] = v.get('cont', False) if not (chead_ and pre09) else n_.get('cont', False)
            #   (C7 r62, 2008 ON 05 2(d)(i)): a heading split off the row above kept that row's 'cont' - no line in the Q column
            out[i:i + 2] = [m_]
            continue
        i += 1
    return out



def _chem_close_gaps(v, ne):
    """(C4a round 58, Dhruv) Empty bands inside a row: the Answer text printed a line BELOW the label (2016 ON 31 6(a),
    2016 ON 43 6(a)(i)) moves up level with it; a row ends one padding under its last text line (page-end rows ran on
    to the page's bottom rule or kept a printed stub of the next row: 2016 ON 31 6(c), 2016 ON 42 1(c)(ii), 2016 ON 43
    6(b)(ii); a re-wrapped line left its printed height: 2017 FM 32 2(f)(ii)). Never with a picture or drawn symbol."""
    if v.get('glyphs') or v.get('figs') or v.get('images') or not v.get('text'):
        return
    lab = [t for t in v['text'] if t['x'] < ne[0] - 1]
    ans = [t for t in v['text'] if ne[0] - 1 <= t['x'] < ne[1] - 1]
    if not ans:
        return
    def ys(l):
        return [float(a) for a in re.findall(r'[ML]\s*[-\d.]+[ ,]([-\d.]+)', l['d'])]
    inner = [l for l in v['lines'] if ys(l) and max(ys(l)) - min(ys(l)) < v['h'] - 1]   # not a full-height column rule
    top = min(t['y'] for t in lab) if lab else None
    b1 = min([t['y'] for t in ans if t.get('s', 11) >= 9] or [t['y'] for t in ans])   # (a superscript sits above its line)
    guid = any(t['x'] >= ne[1] - 1 and not t['t'].strip().isdigit() for t in v['text'])   # a Guidance column: rows keep their lines level
    if top is not None and not guid and b1 - top > 8 and not any(min(ys(l)) < b1 for l in inner if max(ys(l)) - min(ys(l)) < 2 and
                                                       min(ys(l)) > 1):
        d = b1 - top
        d = min(d, min(t['y'] for t in ans) - 2)          # never above the row
        for t in ans:
            t['y'] = round(t['y'] - d, 2)
        for j, l in enumerate(v['lines']):                # underlines / rules drawn under that text move with it
            x_ = [float(a) for a in re.findall(r'[ML]\s*([-\d.]+)[ ,][-\d.]+', l['d'])]
            if x_ and ys(l) and min(x_) > ne[0] + 1 and max(x_) < ne[1] - 1 and min(ys(l)) > b1 - 12:
                v['lines'][j] = dict(l, d=re.sub(r'([ML]\s*[-\d.]+[ ,])([-\d.]+)',
                                                 lambda m: m.group(1) + f'{float(m.group(2)) - d:.2f}', l['d']))
    last = max(t['y'] for t in v['text'])
    def xs(l):
        return [float(a) for a in re.findall(r'[ML]\s*([-\d.]+)[ ,][-\d.]+', l['d'])]
    body = [max(ys(l)) for l in inner if min(ys(l)) < last and max(ys(l)) < v['h'] - 1 and xs(l)
            and min(xs(l)) > ne[0] + 2 and max(xs(l)) < ne[1] - 2]                   # an inner table (Answer column) running on
    nh = round(max([last + 8.56] + [b + 6 for b in body]), 2)                         # below its last text line
    if v['h'] - nh <= 3:
        return
    keep = []
    for l in v['lines']:
        y_ = ys(l)
        if y_ and min(y_) >= nh - 1:
            continue                                       # a rule / printed stub under the last line
        if y_ and max(y_) > nh:
            l = dict(l, d=re.sub(r'([ML]\s*[-\d.]+[ ,])([-\d.]+)',
                                 lambda m: m.group(1) + (f'{nh:.2f}' if float(m.group(2)) > nh else m.group(2)), l['d']))
        keep.append(l)
    v['lines'] = keep
    v['h'] = nh


def _chem_rule_bottom(u):
    """(C4a, 2017 FM ruled portrait MS) A row whose box runs past the table's bottom rule (last row on a page: +6 pt) ends AT
    that rule when nothing is printed below it - else our frame draws a second line under an empty band."""
    hs = []
    for l in u.get('lines', []):
        m = re.fullmatch(r'M([\d.-]+) ([\d.-]+)H([\d.-]+)V([\d.-]+)H[\d.-]+Z', l.get('d', ''))
        if m:
            x0, y0, x1, y1 = map(float, m.groups())
            if abs(y1 - y0) < 1.5 and abs(x1 - x0) > 20:
                hs.append((max(y0, y1), abs(x1 - x0)))
    ys = {}
    for y, w in hs:
        ys[round(y)] = ys.get(round(y), 0) + w
    full = [y for y, w in ys.items() if w > 0.8 * u['w'] and 4 < y < u['h'] - 2]
    if not full:
        return u
    yb = max(full) + 1
    below = [t for t in u['text'] if t['y'] > yb - 2] + [f for f in u.get('figs', []) if f['y'] + f.get('h', 0) > yb]
    if below:
        return u
    u = dict(u, h=float(yb))
    u['lines'] = [l for l in u['lines'] if not any(float(v) > yb + 0.5 for v in re.findall(r'V([\d.-]+)', l.get('d', '')))]
    return u


def _chem_ruled(units):
    """Chemistry (C4a, 2017 FM papers 32/42): a PORTRAIT mark scheme printed as a ruled table (label | Answer | Marks, thin filled
    rects as column rules) fits our width, so it fell to the old text-MS path (_old_rows): the printed rules were copied beside
    ours and multi-line answers got braces. A table with >= 3 column rules in most rows takes the normal table path."""
    ruled = 0
    for u in units:
        xs = set()
        for l in u.get('lines', []):
            m = re.fullmatch(r'M([\d.-]+) ([\d.-]+)H([\d.-]+)V([\d.-]+)H[\d.-]+Z', l.get('d', ''))
            if m and l.get('fill') not in (None, 'none'):
                x0, y0, x1, y1 = map(float, m.groups())
                if abs(x1 - x0) < 1.5 and abs(y1 - y0) > 4:
                    xs.add(round(x0))
        ruled += len(xs) >= 3
    return ruled * 2 > len(units)



def _chem_drop_prompt(rows, q, L, M):
    """(Dhruv r62, 2006 ON 03 q1) '1 (i) noble gas  argon': the mark scheme repeats the paper's prompt before the answer
    in a list of one-word answers right under the question number. The prompt words go; the answer stays."""
    ptxt = {p.get('path'): set(re.findall(r'[a-z]+', (p.get('text') or '').lower())) for p in q.get('parts') or []}
    for v in rows:
        lab = next((t.get('path') or t['t'] for t in v['text'] if t['x'] <= L), None)
        if not (lab and re.fullmatch(r'\d+\((?:i|ii|iii|iv|v|vi|vii|viii|ix|x)\)', lab) and lab in ptxt):
            continue
        ans = sorted((t for t in v['text'] if L < t['x'] < M), key=lambda t: t['x'])
        if len({round(t['y']) for t in ans}) != 1:
            continue
        k = 0
        while k < len(ans) - 1 and re.fullmatch(r'[a-z]+', ans[k]['t'].lower()) and ans[k]['t'].lower() in ptxt[lab]:
            k += 1
        if k < 2:
            continue
        dx = ans[k]['x'] - ans[0]['x']
        drop = {id(t) for t in ans[:k]}
        v['text'] = [dict(t, x=round(t['x'] - dx, 2)) if (L < t['x'] < M) else t for t in v['text'] if id(t) not in drop]


def _chem_grid_table(rows, L, M):
    """(Dhruv r62, 2007 MJ 02 3(c)) An unruled two- or three-column table in the Answer cell ('Fraction | Use' under a bold
    header, every line starting at the header's columns): drawn with rules - a box, a rule between the columns, a rule
    under the header and between the rows (a row starts where the first column has a new entry; 'NOT:' / 'ALLOW:' lines
    stay in their row). 3 pt more space at each rule."""
    NOTE_ = re.compile(r'(?:NOT|ALLOW|IGNORE|REJECT|ACCEPT|OR|COND)\b:?')
    for v in rows:
        ans = [t for t in v['text'] if L < t['x'] < M]
        ys = sorted({round(t['y'], 1) for t in ans})
        byy = {y: sorted([t for t in ans if abs(t['y'] - y) < 0.6], key=lambda t: t['x']) for y in ys}
        for hi, hy in enumerate(ys):
            hd = byy[hy]
            if not (2 <= len(hd) <= 3 and all(t.get('b') for t in hd)):
                continue
            xs = [t['x'] for t in hd]
            if min(b_['x'] - (a_['x'] + a_['w']) for a_, b_ in zip(hd, hd[1:])) < 40:
                continue                                 # column headings stand apart ('Experiment 1' is one heading)
            body = []
            for y in ys[hi + 1:]:
                lw = byy[y]
                if all(any(abs(t['x'] - x) < 2.5 for x in xs) or any(o['x'] < t['x'] and abs(o['x'] + o['w'] - t['x']) < 40 and o in lw for o in lw)
                       for t in lw[:1]) and any(abs(t['x'] - x) < 2.5 for t in lw for x in xs[1:] + xs[:1]) and lw[0]['x'] >= xs[0] - 2.5:
                    body.append(y)
                else:
                    break
            starts = [y for y in body if abs(byy[y][0]['x'] - xs[0]) < 2.5 and not NOTE_.match(byy[y][0]['t'])]
            if len(body) < 3 or len(starts) < 2 or any(t['x'] < xs[0] - 2.5 for y in body for t in byy[y]):
                continue
            PAD = 3.0
            shift = {}; off = 0.0
            for y in ys:
                if y in starts or (body and y == body[0]):
                    off += PAD
                shift[y] = off if y > hy else 0.0
            tail_ = off
            for t in v['text']:
                k = min(ys, key=lambda y: abs(y - t['y'])) if L < t['x'] < M else None
                if k is not None and abs(k - t['y']) < 0.6:
                    t['y'] = round(t['y'] + shift[k], 2)
                elif t['x'] >= M and t['y'] > hy:
                    t['y'] = round(t['y'] + tail_, 2)
            top_ = hy - 11.0
            x0_ = xs[0] - 4; x1_ = min(M - 4, max(t['x'] + t['w'] for y in body for t in byy[y]) + 6)
            ends = [hy + 4.0 + PAD / 2]
            for y in body[1:]:
                if y in starts:
                    ends.append(y + shift[y] - 11.0 + 0.5)
            bot_ = body[-1] + shift[body[-1]] + 4.5
            T = 0.6
            v['lines'] += [_rect(x0_, top_, x1_, top_ + T), _rect(x0_, bot_ - T, x1_, bot_), _rect(x0_, top_, x0_ + T, bot_),
                           _rect(x1_ - T, top_, x1_, bot_)] + [_rect(x - 6, top_, x - 6 + T, bot_) for x in xs[1:]] \
                + [_rect(x0_, e_ - T / 2, x1_, e_ + T / 2) for e_ in ends]
            h_old = v['h']; v['h'] = round(h_old + tail_, 2)
            v['lines'] = [(_rect(b_[0], b_[1], b_[2], v['h'], l.get('fill', FRAME)) if (b_ := MP._bbox(l['d'])) and b_[2] - b_[0] < 2
                           and abs(b_[3] - h_old) < 0.6 else l) for l in v['lines']]
            break
    return rows


def _chem_trailing_heads(rows, L, M, pre09=False):
    """(Dhruv r61, 2009 ON 05 q2) A bold heading line printed under a part's mark ('tests on solution L' after 2(c)(iii) [1])
    heads the NEXT part: it leaves the row as a row of its own (no label, no mark) and _merge_headings puts it on top of
    the next row."""
    out = []
    for i, v in enumerate(rows):
        mk = [t for t in v['text'] if t['x'] >= M]
        last = max((t['y'] for t in mk), default=None)
        tail = [t for t in v['text'] if last is not None and t['y'] > last + 1 and L < t['x'] < M]
        head_ = all(t.get('b') for t in tail) or (pre09 and re.fullmatch(   # (C7 457) 2005-2008: not bold
            r'(?i)tests? on (?:the )?(?:solution|solid|residue|filtrate|mixture|liquid)(?: [A-Z])?',
            ' '.join(t['t'] for t in sorted(tail, key=lambda t: t['x'])).strip()))
        if not (tail and i + 1 < len(rows) and len(tail) <= 6 and head_
                and len({round(t['y']) for t in tail}) == 1 and not v.get('figs') and not v.get('glyphs')
                and all(t['y'] <= last + 1 or t in tail for t in v['text'])):
            out.append(v); continue
        y_ = tail[0]['y']; h1 = round(last + 6.0, 2); h0 = v['h']
        fix_ = lambda ls, h: [dict(l_, d=re.sub(r'(?<=[ L M])([\d.]+) ([\d.]+)', lambda m_: m_.group(1) + ' ' + (
            f'{h:.2f}' if abs(float(m_.group(2)) - h0) < 0.01 else m_.group(2)), l_['d'])) for l_ in ls]
        keep_ = [t for t in v['text'] if t not in tail]
        ans_ = [t for t in keep_ if L < t['x'] < M]
        sh_ = round(min(t['x'] for t in ans_) - (L + 5), 2) if (pre09 and ans_) else 0.0
        if sh_ > 3 and tail and min(t['x'] for t in tail) < min(t['x'] for t in ans_) - 3:
            #   (C7 457) the heading was the row's leftmost line: the answer lines it leaves move back to the margin
            keep_ = [dict(t, x=round(t['x'] - sh_, 2)) if L < t['x'] < M else t for t in keep_]
        out.append(dict(v, h=h1, text=keep_, lines=fix_(v.get('lines', []), h1)))
        out.append(dict(v, h=20.0, text=[dict(t, y=14.0) for t in tail], lines=fix_(v.get('lines', []), 20.0), cont=False))
    return out


def _chem_split_unlabelled(rows, q, M):
    """Chemistry, old text MS (Dhruv r61, 2010 MJ 62/63 4(f)): the print leaves out a part label - '(f) ... [1]' then
    '... [2]' that answers (g). A row with two marked groups is split after its first mark when the paper's NEXT part at
    the same level has no MS row and the two marks are exactly the paper's marks of the two parts."""
    parts = {p.get('path'): p for p in q.get('parts') or []}
    order = [p.get('path') for p in q.get('parts') or []]
    labs = {t['path'] for v in rows for t in v['text'] if t.get('path')}
    out = []
    for v in rows:
        lt = [t for t in v['text'] if t.get('path') and t['x'] < M]
        mk = sorted((t for t in v['text'] if t['x'] >= M and re.fullmatch(r'\d{1,2}', t['t'].strip())), key=lambda t: t['y'])
        lab = lt[0]['path'] if lt else None
        nxt = None
        if lab in order and lab.endswith(')'):
            par_ = lab.rsplit('(', 1)[0]
            sib = [o_ for o_ in order[order.index(lab) + 1:] if o_.rsplit('(', 1)[0] == par_ and o_.endswith(')')]
            nxt = sib[0] if sib else None
        if not (nxt and nxt not in labs and len(mk) == 2 and mk[0]['y'] < mk[1]['y']
                and int(mk[0]['t']) == (parts[lab].get('marks') or -1) and int(mk[1]['t']) == (parts[nxt].get('marks') or -1)):
            out.append(v); continue
        cut = mk[0]['y']
        below = [t for t in v['text'] if t['y'] > cut + 1]
        if not below:
            out.append(v); continue
        y0 = min(t['y'] for t in below); dy = round(y0 - 14.0, 2); h0 = v['h']
        h1 = round(cut + 6.0, 2); h2 = round(h0 - dy, 2)
        def _lines(ls, h):
            o_ = []
            for l_ in ls:
                d_ = re.sub(r'(?<=[ L M])([\d.]+) ([\d.]+)', lambda m_: m_.group(1) + ' ' + (f'{h:.2f}' if abs(float(m_.group(2)) - h0) < 0.01 else m_.group(2)), l_['d'])
                o_.append(dict(l_, d=d_))
            return o_
        a = dict(v, h=h1, text=[t for t in v['text'] if t['y'] <= cut + 1], lines=_lines(v.get('lines', []), h1))
        lw_ = round(fitz.get_text_length(nxt, 'helv', 11.0), 2)
        b = dict(v, h=h2, text=[dict(t, y=round(t['y'] - dy, 2)) for t in below] +
                 [dict(lt[0], t=nxt, path=nxt, w=lw_)], lines=_lines(v.get('lines', []), h2))
        a.pop('own_total', None); b.pop('own_total', None)
        out += [a, b]; labs.add(nxt)
    return out


def _chem_old_qp_marks(rows, q, M):
    """Chemistry, old text mark schemes (C5, ERROR_PATTERNS 434): a part printed with NO mark ('[Total: 6]' only, or '(1)'
    codes but no '[n]': 2012 ON 31 q1, 2014 ON 31 7(a)(i)) gets the question paper's [n] in the Marks column - rule 320
    (Dhruv round 45: an empty Marks cell is never 'as printed') for the old layout too."""
    parts = {p.get('path'): p for p in q.get('parts') or []}
    groups, cur = [], None                            # a label row + its continuation rows ('cont')
    for v in rows:
        lb = [t for t in v['text'] if t.get('s') == 11.0 and t['x'] < M and t['y'] == 14.0 and re.match(r'\d', t['t'])
              and t['x'] < 47]
        if lb and not v.get('cont'):
            cur = [lb[0]['t'], [v]]; groups.append(cur)
        elif cur:
            cur[1].append(v)
    labels = {g[0] for g in groups}
    rx = [t['x'] + t['w'] for v in rows for t in v['text'] if t['x'] >= M and re.fullmatch(r'\d{1,2}', t['t'])]
    right = sorted(rx)[len(rx) // 2] if rx else M + 34.0
    have = sum(int(t['t']) for v in rows for t in v['text'] if t['x'] >= M and re.fullmatch(r'\d{1,2}', t['t'].strip()))
    anc = {}                                          # MS rows the paper does not split ('5(c)(i)', '5(c)(ii)' for one 5(c) [4],
    for lab, vs in groups:                            # 2014 MJ 62): their marks come from the nearest part the paper has
        if lab not in parts:
            a_ = lab
            while a_.endswith(')') and a_ not in parts:
                a_ = a_.rsplit('(', 1)[0]
            if a_ in parts and a_ != lab and a_ not in labels:
                anc.setdefault(a_, []).append(vs)
    for a_, vss in anc.items():
        pm = parts[a_].get('marks') or 0
        if pm and not any(t['x'] >= M and re.fullmatch(r'\[?\d{1,2}\]?', t['t'].strip()) for vs in vss for v in vs for t in v['text']) \
                and have + pm <= (q.get('marks') or 0):
            have += pm
            k_ = len(vss)                             # Dhruv r60 (2014 MJ 62 5(c)): split equally over its rows when it divides
            share_ = [pm // k_] * k_ if k_ > 1 and pm % k_ == 0 else None
            for j_, vs_ in enumerate(vss if share_ else vss[-1:]):
                m_ = share_[j_] if share_ else pm
                w_ = round(fitz.get_text_length(str(m_), 'helv', 11.0), 2)
                yy_ = 14.0 if share_ else round(vs_[-1]['h'] - 6.0, 2)
                (vs_[0] if share_ else vs_[-1])['text'].append({'t': str(m_), 'x': round(right - w_, 2), 'y': yy_, 'w': w_,
                                                                's': 11.0, 'f': 'sans', 'b': 0})
    for lab, vs in groups:
        p = parts.get(lab)
        pm = (p or {}).get('marks') or 0
        if not pm or any(l_ != lab and l_.startswith(lab + '(') for l_ in labels):
            continue                                  # a parent row with its own sub-part rows
        if any(t['x'] >= M and re.fullmatch(r'\[?\d{1,2}\]?', t['t'].strip()) for v in vs for t in v['text']):
            continue
        par = lab.rsplit('(', 1)[0] if lab.endswith(')') else None
        if par and any(k.startswith(par + '(') and k != lab and not pp.get('marks')
                       and sum(m.get('marks') or 0 for m in pp.get('ms') or []) >= pm for k, pp in parts.items()):
            continue                                  # the MS prints this mark on a sibling (393)
        if have + pm > (q.get('marks') or 0):
            continue                                  # one printed mark covers several parts ('(v) [5]' for 1(a)(i)-(v))
        have += pm
        w_ = round(fitz.get_text_length(str(pm), 'helv', 11.0), 2)
        vs[0]['text'].append({'t': str(pm), 'x': round(right - w_, 2), 'y': 14.0, 'w': w_, 's': 11.0, 'f': 'sans', 'b': 0})
    qn_ = str(q.get('number') or q['id'].split('_q')[-1].lstrip('0'))
    if int(q['id'].split('_')[1][:4]) < 2009 and q.get('marks'):
        # (C7 457) practical 'Table of results' printed under the question number with '(1)' points and no '[n]': the
        # stem row takes what the paper gives the question beyond its parts (2006 ON 05 q1: 9 of 22)
        stem_ = [vs for lab, vs in groups if lab == qn_]
        stem_m = q['marks'] - sum(p.get('marks') or 0 for k, p in parts.items() if k != qn_ and not any(
            k2 != k and k2.startswith(k + '(') and (parts[k2].get('marks') or 0) for k2 in parts))
        if stem_ and stem_m > 0 and have + stem_m <= q['marks'] and not any(
                t['x'] >= M and re.fullmatch(r'\[?\d{1,2}\]?', t['t'].strip()) for v in stem_[0] for t in v['text']):
            vs = stem_[0]
            w_ = round(fitz.get_text_length(str(stem_m), 'helv', 11.0), 2)
            vs[-1]['text'].append({'t': str(stem_m), 'x': round(right - w_, 2), 'y': round(vs[-1]['h'] - 6.0, 2), 'w': w_,
                                   's': 11.0, 'f': 'sans', 'b': 0})


_AUTO_MAP = {}
ALEV_LABTOK = re.compile(r'^\((?:[a-h]|i{1,3}|iv|vi{0,3}|ix|x)\)$')


def _alev_under(l, bb, pairs):
    """9702 (round 65): an underline under several words that were re-wrapped onto other lines / places ('bar / rod falling',
    2026 MJ 51 D1) is drawn again under each word where it now stands, joined along one line. pairs: (printed word, new x,
    new y). Returns the new line dicts, or None when the underline is not under 2+ words."""
    ws_ = [(t, nx, ny) for t, nx, ny in pairs if 0.3 <= bb[1] - t['y'] <= 5 and bb[3] - bb[1] < 1.3
           and t['x'] + 0.5 < bb[2] and t['x'] + t['w'] - 0.5 > bb[0]]
    below_ = [t for t, nx, ny in pairs if -1 <= (t['y'] - 0.75 * t.get('s', 10)) - bb[3] <= 4 and t['x'] + 0.5 < bb[2]
              and t['x'] + t['w'] - 0.5 > bb[0]]
    y_ = ws_[0][0]['y'] if ws_ else 0
    sentence_ = any(abs(t['y'] - y_) < 1 and (t['x'] + t['w'] < bb[0] - 1 or t['x'] > bb[2] + 1) for t, nx, ny in pairs)
    if len(ws_) < 2 or (not sentence_ and below_ and all(bb[0] - 1.5 <= t['x'] and t['x'] + t['w'] <= bb[2] + 1.5 for t in below_)):
        #               (words on the same line outside it: an underline in a sentence, not a numerator over a bar)
        return None                                   # (words under it too: a fraction bar, not an underline)
    th = max(0.4, bb[3] - bb[1])
    segs = {}
    for t, nx, ny in ws_:
        x0_ = nx + max(0.0, bb[0] - t['x']); x1_ = nx + min(t['w'], bb[2] - t['x'])
        k_ = round(ny + (bb[1] - t['y']), 1)
        segs.setdefault(k_, []).append((x0_, x1_))
    out_ = []
    for y_, xs in segs.items():
        xs.sort()
        cur = list(xs[0])
        for a_, b_ in xs[1:]:
            if a_ - cur[1] < 6:                       # the space between two underlined words is underlined too
                cur[1] = max(cur[1], b_)
            else:
                out_.append(_rect(cur[0], y_, cur[1], y_ + th)); cur = [a_, b_]
        out_.append(_rect(cur[0], y_, cur[1], y_ + th))
    return [{**l, 'd': o['d']} for o in out_]


def _alev_tail_wrap(TT, decor, X, right, moves):
    """9702 (round 65): a cell row too wide for our Answer column only because of plain words printed AFTER a formula on
    the same line ('Calculation of g = 4pi^2(1+2/sqrt5)/P using candidate's value of'): those words go to a new line under
    the formula (starting where the line starts), the lines below move down - the formula keeps its printed shape and the
    normal size. A formula's numerator / denominator lines stay with their line. Fills moves {id(word): (dx, dy)}; False
    when the row is not of that kind (it is then shrunk as before)."""
    main = sorted((t for t in TT if t.get('s', 11) >= 8), key=lambda t: t['y'])
    if not main or any(t.get('s', 11) < 0.85 * max(o.get('s', 11) for o in TT) and len(t['t']) > 3 for t in TT):
        return False                                  # (long superscripts '10^{gradient×lg(...)}': the cell is kept)
    lines_ = []
    for t in main:
        if lines_ and t['y'] - lines_[-1][-1]['y'] <= 1.5:
            lines_[-1].append(t)
        else:
            lines_.append([t])
    blocks = []                                       # a text line + the stacked lines of its drawings (fractions, roots)
    for ln in lines_:
        y_ = ln[0]['y']
        if blocks and any(b[1] - 14 <= y_ <= b[3] + 14 and any(b[1] - 14 <= o['y'] <= b[3] + 14 for o in blocks[-1][0])
                          for l, b in decor):
            blocks[-1][0].extend(ln)
        else:
            blocks.append([list(ln)])
    s_ = max(t.get('s', 10) for t in main)
    lh = round(s_ * 1.25, 2)
    plan, extra, wrapped = {}, 0.0, False
    for blk in blocks:
        ws_ = sorted(blk[0], key=lambda t: t['x'])
        y0_, y1_ = min(t['y'] for t in ws_), max(t['y'] for t in ws_)
        dec_ = [b for l, b in decor if y0_ - 14 <= b[1] and b[3] <= y1_ + 14]
        over = [t for t in ws_ if X(t['x']) + t['w'] > right]
        if not over:
            for t in ws_:
                plan[id(t)] = (0.0, extra)
            continue
        dx_end = max([b[2] for b in dec_] + [-1e9])
        host_y = max(set(round(t['y']) for t in ws_), key=lambda y: sum(1 for t in ws_ if round(t['y']) == y))
        first = min(over, key=lambda t: t['x'])
        tail = [t for t in ws_ if t['x'] >= first['x'] and abs(t['y'] - host_y) <= 1.5]
        if not tail or first['x'] <= dx_end or any(abs(t['y'] - host_y) > 1.5 for t in over) or len(tail) == len(ws_):
            return False
        for t in ws_:
            if t not in tail:
                plan[id(t)] = (0.0, extra)
        x_ = X(min(t['x'] for t in ws_))
        ny_ = extra + (y1_ - host_y) + lh            # under the block (under a denominator)
        for t in tail:
            if x_ + t['w'] > right:
                return False
            plan[id(t)] = (x_ - X(t['x']), ny_ + (host_y - t['y']) * 0)
            x_ += t['w'] + 3.0
        extra = ny_ - (y1_ - host_y) + (y1_ - host_y) * 0
        extra = ny_ - (y1_ - host_y)                  # later lines move down by the new line
        wrapped = True
    if not wrapped:
        return False
    for t in TT:
        if id(t) not in plan:
            near = min(main, key=lambda o: abs(o['y'] - t['y']) + abs(o['x'] - t['x']) * 0.1)
            plan[id(t)] = plan.get(id(near), (0.0, 0.0))
    moves.update(plan)
    return True


def _alev_squeeze(ws, lines, avail):
    """9702 (rounds 65-66, 2026 MJ 44 1(c)): a tick table printed across a wide Guidance cell, drawn in our narrower one at the
    normal size: each column gets the width of its widest word + padding (spare room shared out, a little), words keep their
    place in their column (centred stays centred), rules move with the column edges. The table is closed all round (its
    bottom rule may lie under the printed row) and the Guidance cell's own border is no column. Returns (xmap, [(word, new x)],
    [(line, new path)], width) in table coordinates from 0, or None when it does not fit."""
    vx = sorted({round(bb[0], 1) for l, bb in lines if bb[2] - bb[0] < 1.3 and bb[3] - bb[1] > 8})
    if len(vx) < 3:
        return None
    while len(vx) >= 3 and not any(vx[-2] <= t['x'] + t['w'] / 2 <= vx[-1] for t in ws):
        vx = vx[:-1]                                  # an empty strip to the cell's own border is no column
    lines = [(l, bb) for l, bb in lines if bb[0] >= vx[0] - 1.5 and bb[2] <= vx[-1] + 1.5]
    cols = list(zip(vx[:-1], vx[1:]))
    wide = [max([t['w'] for t in ws if a <= t['x'] + t['w'] / 2 <= b] + [6.0]) for a, b in cols]
    pad = next((p_ for p_ in (10, 8, 6, 4) if sum(wide) + p_ * len(wide) <= avail), None)
    if pad is None:
        return None
    need = [w_ + pad for w_ in wide]
    spare = min((avail - sum(need)) / len(need), 8.0)
    nw = [n + spare for n in need]
    ne = [0.0]
    for w_ in nw:
        ne.append(ne[-1] + w_)
    def xm(x):
        if x <= vx[0]:
            return x - vx[0]
        for i, (a, b) in enumerate(cols):
            if x <= b + 0.01:
                return ne[i] + (x - a) * (nw[i] / max(b - a, 0.1))
        return ne[-1] + (x - vx[-1])
    txt = []
    for t in ws:
        c = t['x'] + t['w'] / 2
        i = next((i for i, (a, b) in enumerate(cols) if a <= c <= b), None)
        if i is None:
            txt.append((t, xm(t['x'])))
            continue
        a, b = cols[i]
        rel = (c - a) / max(b - a, 0.1)
        txt.append((t, ne[i] + rel * nw[i] - t['w'] / 2))
    lns = [(l, _map_path(l['d'], xm, lambda y: y)) for l, bb in lines]
    vb = [bb for l, bb in lines if bb[2] - bb[0] < 1.3 and bb[3] - bb[1] > 3]
    ybot = max(bb[3] for bb in vb) if vb else None
    if ybot is not None and not any(bb[3] - bb[1] < 1.3 and bb[2] - bb[0] > 5 and abs(bb[3] - ybot) < 1.5 for l, bb in lines):
        ref = min(vb, key=lambda bb: bb[2] - bb[0])
        lw = max(0.3, min(1.0, ref[2] - ref[0]))      # the missing bottom rule, as thick as the table's own rules
        l_ = _rect(vx[0], ybot - lw, vx[-1] + lw, ybot, fill=lines[0][0].get('fill') or FRAME)
        lns.append((l_, _map_path(l_['d'], xm, lambda y: y)))
    return xm, txt, lns, ne[-1] + 0.5


def _c1252(s):
    """(A6 637, 2007 ON 31) a Word font that prints Windows-1252 codes as C1 controls ('\x96' en dash, '\x92' right quote; '\x8f'
    is this font's opening quote): our font drew them as empty boxes. Written as the characters the print shows."""
    out = []
    for c in s:
        o = ord(c)
        if o == 0x8F:
            out.append('\u2018')
        elif 0x80 <= o < 0xA0:
            try:
                out.append(bytes([o]).decode('cp1252'))
            except UnicodeDecodeError:
                out.append(c)
        else:
            out.append(c)
    return ''.join(out)


def _only_frame(v_):
    """True when a row's lines are only its cell frame: full-height column rules and the bottom rule (r77 662)."""
    for l in v_['lines']:
        b_ = MP._bbox(l['d'])
        if not b_ or not ((b_[2] - b_[0] < 1 and b_[3] - b_[1] >= v_['h'] - 1)
                          or (b_[3] - b_[1] < 1 and b_[3] >= v_['h'] - 1)):
            return False
    return True


def _split_hbars(lines):
    """(Dhruv r78 665, 2008 ON 05 2(d) 'Delta(e/m) / (e/m) = Delta gradient / gradient'): the two fraction bars of an
    equation are ONE drawn path of two strokes at the same height; its box was taken as one bar under the words above
    and redrawn from 'm' to 'gradient' - one long bar through the '='. Each stroke is a bar of its own."""
    out_ = []
    for l in lines:
        d_ = l.get('d', '')
        sp_ = re.findall(r'M\s*([\d.]+)[ ,]([\d.]+)\s*L\s*([\d.]+)[ ,]([\d.]+)\s*(?=M|$)', d_)
        if len(sp_) >= 2 and re.fullmatch(r'(?:M\s*[\d.]+[ ,][\d.]+\s*L\s*[\d.]+[ ,][\d.]+\s*)+', d_) \
                and all(abs(float(a[1]) - float(a[3])) < 0.3 for a in sp_) \
                and max(float(a[1]) for a in sp_) - min(float(a[1]) for a in sp_) < 0.3:
            for a in sp_:
                out_.append({**l, 'd': f'M{a[0]} {a[1]}L{a[2]} {a[3]}'})
        else:
            out_.append(l)
    return out_


_VFRAC = '\u00bd\u00bc\u00be\u2153\u2154\u215b'


def _frac_size(v):
    """(Dhruv r77 664, 2008 ON 05 2(c)(iii) '2. Uncertainty = 1/2 (...)': 'that fraction looks odd') a fraction character
    printed at 14.3 pt in an 11 pt line: it takes the line's size; what follows on its line closes up."""
    out_ = []
    tx = v['text']
    big = [t for t in tx if t['t'] and t['t'][0] in _VFRAC and len(t['t']) <= 2 and t.get('s', 11) > 12]
    if not big:
        return v
    for f in big:
        ln_ = [t for t in tx if abs(t['y'] - f['y']) < 6 and t is not f]          # the line with its indices
        bs_ = [t.get('s', 11) for t in ln_ if abs(t['y'] - f['y']) < 1 and t.get('s', 11) >= 9]
        s_ = sorted(bs_)[len(bs_) // 2] if bs_ else 11.0
        k_ = s_ / f['s']
        dw_ = f['w'] * (1 - k_)
        for t in ln_:
            if t['x'] > f['x']:
                t['x'] = round(t['x'] - dw_, 2)
        f['s'], f['w'] = s_, round(f['w'] * k_, 2)
    return v


def _and_ii(out):
    """(Dhruv r80, 2009 MJ 31 2(e)(i) 'and (ii)' over the limitations table) a row whose answer is only 'and (ii)' / '& (ii)'
    under a label ending '(i)': the Q cell of the table row below shows '2(e)(i)' / '&' / '2(e)(ii)' on three lines, the
    'and (ii)' row goes."""
    res = []
    i = 0
    while i < len(out):
        v = out[i]
        lab = [t for t in v['text'] if re.fullmatch(r'\d{1,2}(\([a-z]\))+\(i\)', t['t']) and t['x'] < 40]
        ans = [t for t in v['text'] if t not in lab]
        if lab and i + 1 < len(out) and out[i + 1].get('cont') and [t['t'] for t in sorted(ans, key=lambda t: t['x'])] in (
                ['and', '(ii)'], ['&', '(ii)']) and not any(t['x'] < 40 for t in out[i + 1]['text']):
            l0 = lab[0]; nx = dict(out[i + 1]); s_ = l0.get('s', 11)
            c_ = l0['x'] + l0.get('w', 0.5 * s_ * len(l0['t'])) / 2
            two = l0['t'][:-3] + '(ii)'
            w2 = l0.get('w', 0.5 * s_ * len(l0['t'])) * len(two) / len(l0['t'])
            add = [dict(l0, y=round(l0['y'], 2)),
                   dict(l0, t='&', x=round(c_ - 0.33 * s_, 2), y=round(l0['y'] + 1.2 * s_, 2), w=round(0.67 * s_, 2), b=0),
                   dict(l0, t=two, x=round(c_ - w2 / 2, 2), y=round(l0['y'] + 2.4 * s_, 2), w=round(w2, 2))]
            nx['text'] = nx['text'] + add
            nx.pop('cont', None)
            res.append(nx); i += 2
            continue
        res.append(v); i += 1
    return res


def _nuc_gap(v):
    """(Dhruv r77 661, 2008 MJ 02 7(b)(i)) '236 92 U -> 232 90 Th' over '+ 4 2 He': the lower index of one line touched the
    upper index of the next (lines 12.7 pt apart, as printed for plain text). Lines carrying indices get the room they
    need: 1.5 pt between the lowest ink of a line and the highest of the next; what is below moves down, the row grows."""
    big = sorted({round(t['y'], 1) for t in v['text'] if t.get('s', 11) >= 9 and not t.get('dir')})
    if len(big) < 2 or not any(t.get('s', 11) < 9 for t in v['text']):
        return v
    ls = []
    for b in big:
        if ls and b - ls[-1] < 2.5:
            continue
        ls.append(b)
    own = {b: [] for b in ls}                          # each token with its own ink top / bottom
    for t in v['text']:
        if t.get('dir') or not t['t'].strip():
            continue
        b = min(ls, key=lambda b_: abs(b_ - t['y']))
        if abs(b - t['y']) < 7:
            sm = t.get('s', 11) < 9
            own[b].append((t['x'], t['x'] + t.get('w', 5), t['y'] - (5.0 if sm else 7.5), t['y'] + (1.5 if sm else 2.3),
                           sm and (t['y'] - b if True else 0)))   # > 0: a lower index, < 0: an upper index
    sh = []
    for a, b in zip(ls, ls[1:]):
        need = 0.0
        for x0, x1, _, bot, sa in own[a]:
            for u0, u1, top, _, sb in own[b]:
                if sa and sb and sa > 1 and sb < -1 and x0 < u1 + 1 and u0 < x1 + 1:   # a lower index over an upper one
                    need = max(need, bot + 0.8 - top)
        if need > 1.5:                                 # a real touch, not a hair's width
            sh.append(((a + b) / 2, round(need, 2)))
    acc = sum(d for c, d in sh)
    if not sh:
        return v
    def dy(y):
        return y + sum(d for c, d in sh if y > c)
    v = dict(v, text=[dict(t, y=round(dy(t['y']), 2)) for t in v['text']],
             lines=[dict(l, d=_map_path(l['d'], lambda x: x, dy)) for l in v['lines']], h=round(v['h'] + acc, 2))
    for k in ('glyphs', 'figs', 'images'):
        if v.get(k):
            v[k] = [dict(g, y=round(dy(g['y']), 2)) if 'y' in g else g for g in v[k]]
    return v


def _alev09_plus(u):
    """9702 2007-09 (Dhruv r76 658, 2008 MJ 02 7(b)(i) 'why He is below, it should be in same line'): an equation printed
    over two lines so that each mark (M1, A1) has its own line - '236U -> 232Th' / '+ 4He'. The '+ ...' line joins the
    line above (the marks stay where they are: the Marks column stacks them)."""
    tx = u['text']
    lines = {}
    for t in sorted([t for t in tx if t.get('s', 11) >= 9], key=lambda t: (t['y'], t['x'])):
        k = next((k_ for k_ in lines if abs(k_ - t['y']) < 2.5), t['y'])
        lines.setdefault(k, []).append(t)
    for t in tx:                                       # nuclide numbers / indices go with the nearest full-size line
        if t.get('s', 11) < 9 and lines:
            k = min(lines, key=lambda k_: abs(k_ - t['y']))
            if abs(k - t['y']) < 8:
                lines[k].append(t)
    ks = sorted(lines)
    mv = {}
    for a, b in zip(ks, ks[1:]):
        la = sorted([t for t in lines[a] if t['x'] < 0.75 * u['w']], key=lambda t: t['x'])
        lb = sorted([t for t in lines[b] if t['x'] < 0.75 * u['w']], key=lambda t: t['x'])
        big_a = [t for t in la if t.get('s', 11) >= 9]
        big_b = [t for t in lb if t.get('s', 11) >= 9]
        if not big_a or not big_b or big_b[0]['t'] not in ('+', '+ ') or not 8 < b - a < 22:
            continue
        if not any(t['t'] in ('→', '->', '=') for t in big_a) or any(t['t'] == '+' for t in big_a[-1:]):
            continue
        ea = max(t['x'] + t['w'] for t in la)
        if ea + 4 + (max(t['x'] + t['w'] for t in lb) - lb[0]['x']) > 0.75 * u['w'] or lb[0]['x'] < big_a[0]['x']:
            continue
        dx, dy = ea + 4 - lb[0]['x'], a - b
        for t in lb:
            mv[id(t)] = (dx, dy)
    if not mv:
        return u
    return dict(u, text=[dict(t, x=round(t['x'] + mv[id(t)][0], 2), y=round(t['y'] + mv[id(t)][1], 2)) if id(t) in mv else t
                         for t in tx])


def _alev09_plan(u, old_=False):
    """9702 2007-09 planning schemes (Dhruv r76 657, 2008 MJ 05: 'show it properly'): codes 'P1' / 'M3' / 'D1/2/3/4' print
    their text after a wide tab (57 pt) - the text goes 8 pt after the code (its hanging lines with it); a heading
    'Defining the problem (3 marks)' starts at the codes' left (2008 MJ 05 prints 'Safety considerations' 21 pt left of
    it) and is bold like 2007's."""
    tx = u['text']
    lines = {}
    for t in sorted(tx, key=lambda t: (t['y'], t['x'])):
        k = next((k_ for k_ in lines if abs(k_ - t['y']) < 2.5), t['y'])
        lines.setdefault(k, []).append(t)
    code_ = re.compile(r'[PMASDCT]\d(?:/\d)*' if not old_ else r'[A-D]\d?(?:/[A-D]?\d)*')   # (r82: 2003-06 'A1' 'C1/C2' 'D')
    mv, bold = {}, set()
    codes = []
    for k in sorted(lines):
        lw = sorted([t for t in lines[k] if t.get('s', 11) >= 9], key=lambda t: t['x'])
        if old_ and len(lw) >= 3 and re.fullmatch(r'\d{1,2}', lw[0]['t']) and code_.fullmatch(lw[1]['t']):
            lw = lw[1:]                                  # (r82) '2  A1  Use of ...': the question number before the code
        if len(lw) >= 2 and code_.fullmatch(lw[0]['t']) and lw[0]['x'] < 0.3 * u['w']:
            codes.append((k, lw))
    if not codes:
        return u
    cl_ = min(lw[0]['x'] for k, lw in codes)
    codes = [(k, lw) for k, lw in codes if lw[0]['x'] < cl_ + 4]   # 'A1 A2' heads of a ruled table sit further right
    ks = sorted(lines)
    for k, lw in codes:
        gap_ = lw[1]['x'] - (lw[0]['x'] + lw[0]['w'])
        if 3 <= gap_ <= 14:                              # 'D1/2/3/4Relevant' (2008 MJ 05) touches: 8 pt too
            continue
        tx0_ = lw[1]['x']
        d_ = -(gap_ - 8)
        for t in lines[k]:
            if t['x'] >= tx0_ - 0.5:
                mv[id(t)] = d_
        for k2 in ks[ks.index(k) + 1:]:                  # its hanging lines (start under the text, no code)
            l2 = sorted([t for t in lines[k2] if t.get('s', 11) >= 9], key=lambda t: t['x'])
            if not l2 or abs(l2[0]['x'] - tx0_) > 3 or code_.fullmatch(l2[0]['t']):
                break
            for t in lines[k2]:
                mv[id(t)] = d_
    for k in ks:
        lw = sorted([t for t in lines[k] if t.get('s', 11) >= 9], key=lambda t: t['x'])
        txt_ = ' '.join(t['t'] for t in lw)
        if lw and re.search(r'\(\d+ marks?\)\s*$', txt_) and not code_.fullmatch(lw[0]['t']) and lw[0]['x'] < 0.4 * u['w']:
            d_ = cl_ - lw[0]['x']
            for t in lines[k]:
                mv[id(t)] = d_
                bold.add(id(t))
    if not mv and not bold:
        return u
    mt_ = [t for t in tx if mv.get(id(t))]
    nl_ = []
    for l in u['lines']:                                 # underlines of moved words go with them
        b_ = MP._bbox(l['d'])
        if b_ and b_[3] - b_[1] < 1.6 and 2 < b_[2] - b_[0] < 0.5 * u['w']:
            t_ = next((t for t in mt_ if abs(b_[1] - t['y']) < 4 and b_[0] < t['x'] + t['w'] and b_[2] > t['x']), None)
            if t_ is not None:
                l = {**l, 'd': _map_path(l['d'], lambda x, d_=mv[id(t_)]: x + d_, lambda y: y)}
        nl_.append(l)
    return dict(u, lines=nl_, text=[dict(t, x=round(t['x'] + mv.get(id(t), 0), 2), **({'b': 1} if id(t) in bold else {})) for t in tx])


def _alev06_plan(uniq):
    """(A7 r82, 2005 MJ 05 'why so much space after A B C D'): the 2003-06 planning question (q2 of paper 5) prints its codes
    A1 / B2 / C1/C2 / D in a column and the text 50 pt right of them; the text column (every line from it, in every
    piece of the question, underlines too) moves to 8 pt after the widest code."""
    code_ = re.compile(r'[A-D]\d?(?:/[A-D]?\d)*')
    cr_, xs_, cl_ = [], [], []
    for r, u in uniq:
        lines = {}
        for t in sorted(u['text'], key=lambda t: (t['y'], t['x'])):
            if t.get('s', 11) >= 9:
                k = next((k_ for k_ in lines if abs(k_ - t['y']) < 2.5), t['y'])
                lines.setdefault(k, []).append(t)
        for k, lw in lines.items():
            lw = sorted(lw, key=lambda t: t['x'])
            if len(lw) >= 3 and re.fullmatch(r'\d{1,2}', lw[0]['t']) and code_.fullmatch(lw[1]['t']):
                lw = lw[1:]
            if len(lw) >= 2 and code_.fullmatch(lw[0]['t']) and lw[0]['x'] < 0.3 * u['w']:
                cr_.append(lw[0]['x'] + lw[0]['w']); xs_.append(round(lw[1]['x']))
                cl_.append(lw[1:])
    if len(xs_) < 3:
        return uniq
    X = collections.Counter(xs_).most_common(1)[0][0]
    d = round(max(cr_) + 8 - X, 2)
    if d > -6:
        return uniq
    T_ = round(max(cr_) + 8, 2)
    own_ = {}                                         # a code line's text starts at T_ itself (its words may have been
    for lw in cl_:                                    # widened by _alev03_pre: 2004 MJ 05 first lines 4 pt right)
        for t in lw:
            own_[id(t)] = T_ - lw[0]['x']
    out = []
    for r, u in uniq:
        mk_ = [t['x'] for t in u['text'] if t['x'] > 0.8 * u['w'] and re.fullmatch(r'\[\d{1,2}\]', t['t'])]
        R_ = min(mk_) - 1 if mk_ else u['w']           # (the '[n]' marks keep their column)
        tx = [dict(t, x=round(t['x'] + own_.get(id(t), d), 2)) if X - 1.0 <= t['x'] < R_ else t for t in u['text']]
        nl_ = []
        for l in u.get('lines') or []:
            b_ = MP._bbox(l['d'])
            if b_ and b_[3] - b_[1] < 1.6 and X - 1.0 <= b_[0] and b_[2] < R_:
                l = {**l, 'd': _map_path(l['d'], lambda x: x + d, lambda y: y)}
            nl_.append(l)
        out.append((r, dict(u, text=tx, lines=nl_)))
    return out


def _alev09_head_down(uniq):
    """9702 2007-09 papers 3 / 5 (Dhruv r76 655, chosen: 'top of its own row'): a skill / planning heading printed ABOVE a
    point ('Table of results (2 marks)', 'Quality of data', 'Graph (3 marks)') ended the unit before it - shown at the bottom
    of the wrong row. Trailing heading lines (every large word bold, no label, no mark, no 'Total') move to the top of the
    next unit; that unit's text and rules move down by the heading's height."""
    out = list(uniq)
    for k_ in range(len(out) - 1):
        r, u = out[k_]
        lines = {}
        for t in sorted(u['text'], key=lambda t: (t['y'], t['x'])):
            kk = next((a for a in lines if abs(a - t['y']) < 2.5), t['y'])
            lines.setdefault(kk, []).append(t)
        ks = sorted(lines)
        head = []
        for kk in reversed(ks):
            lw = sorted(lines[kk], key=lambda t: t['x'])
            big = [t for t in lw if t.get('s', 11) >= 9]
            if not big or not all(t.get('b') for t in big) or LABEL_RE.match(big[0]['t']) or COMBO_RE.match(big[0]['t']) \
                    or any(re.fullmatch(r'\[?\d{1,2}\]?', t['t']) and t['x'] > 0.55 * u['w'] for t in lw) \
                    or any('Total' in t['t'] for t in lw) or big[0]['x'] > 0.4 * u['w']:
                break
            head.insert(0, kk)
        if not head or len(head) == len(ks):
            continue
        r2, u2 = out[k_ + 1]
        y0_ = head[0] - 9.5                            # the heading block's top (line centre - ascent)
        dy_ = round(head[-1] - head[0] + 13.7, 2)      # its height, one line gap under it
        moved = [dict(t, y=round(t['y'] - (head[0] - 13.0), 2)) for kk in head for t in lines[kk]]
        keep = [t for kk in ks if kk not in head for t in lines[kk]]
        y_cut = head[0] - 9.5
        out[k_] = (r, dict(u, text=keep, lines=[l for l in u['lines'] if (b_ := MP._bbox(l['d'])) is None or b_[1] < y_cut],
                          h=round(max(0.0, min(u['h'], max([t['y'] + 4 for t in keep] + [0]))), 2)))
        t2 = [dict(t, y=round(t['y'] + dy_, 2)) for t in u2['text']]
        l2 = [dict(l, d=_map_path(l['d'], lambda a: a, lambda a, d_=dy_: a + d_)) for l in u2['lines']]
        f2 = [dict(f, y=round(f['y'] + dy_, 2)) if isinstance(f, dict) and 'y' in f else f for f in (u2.get('figs') or [])]
        out[k_ + 1] = (r2, dict(u2, text=moved + t2, lines=l2, figs=f2, h=round(u2['h'] + dy_, 2)))
    return out


def _alev09_heads(u, prac=False):
    """9702 2007-2009 papers 3 / 5 (A6 634): skill / planning headings ('Graph (3 marks)', 'Quality of data', '2 Analysis,
    ...') are printed at the number column, left of the answer text; a unit holding one made every labelled line of that
    unit start 40-64 pt right of our cell's left. A line with no label that starts left of the unit's labelled answer text
    moves right to that text's left (it is then laid at the cell's left like the answer). Lines inside tables never qualify
    (they start right of the text)."""
    tx = u['text']
    lines = {}
    for t in sorted(tx, key=lambda t: (t['y'], t['x'])):
        k = next((k_ for k_ in lines if abs(k_ - t['y']) < 2.5), t['y'])
        lines.setdefault(k, []).append(t)
    lab_ = lambda t: bool(LABEL_RE.match(t['t']) or COMBO_RE.match(t['t']) or NUMLAB_RE.match(t['t']))
    drop_ = set()                             # (A6 644) '(f) (i) & (ii) Identify ...' / '(e) (i) and (ii)': ONE row (ms.py), the
    for k, lw in lines.items():               # printed '(i) & (ii)' goes with the label
        lw = sorted(lw, key=lambda t: t['x'])
        for j_ in range(len(lw) - 2):
            if lw[j_]['t'] == '(i)' and lw[j_ + 1]['t'] in ('&', 'and') and lw[j_ + 2]['t'] == '(ii)' and lw[j_]['x'] < 0.3 * u['w']:
                drop_ |= {id(lw[j_]), id(lw[j_ + 1]), id(lw[j_ + 2])}
        if len(lw) >= 2 and lw[0]['t'] == 'Question' and re.fullmatch(r'\d{1,2}', lw[1]['t']) and lw[0]['x'] < 0.3 * u['w']:
            drop_ |= {id(lw[0]), id(lw[1])}       # (A6 646) 'Question 1' / 'Question 2 Analysis, ...' heads: the question
            #                                       number is our Q column (a stray heading row otherwise, r74)
        if len(lw) >= 2 and lw[0]['t'] in ('&', 'and') and lw[1]['t'] == '(ii)' and lw[0]['x'] < 0.3 * u['w']:
            drop_ |= {id(lw[0]), id(lw[1])}       # ('(e) (i)' at a page end, 'and (ii)' on the next page: 2009 MJ 31)
    if drop_:
        tx = [t for t in tx if id(t) not in drop_]
        u = dict(u, text=tx)
        lines = {k: [t for t in lw if id(t) not in drop_] for k, lw in lines.items()}
        lines = {k: lw for k, lw in lines.items() if lw}
    body = []
    for k, lw in lines.items():
        lw = sorted(lw, key=lambda t: t['x'])
        if lab_(lw[0]) and lw[0]['x'] < 0.3 * u['w'] and not re.fullmatch(r'\d{1,2}', lw[0]['t']):
            rest = [t for t in lw if not lab_(t) and t.get('s', 11) >= 9]   # ('1 Planning (15 marks)': a question number
            #                                                                    and its heading are no answer text)
            if rest:
                body.append(rest[0]['x'])
    if not body and prac:                     # (practical, a unit with no label: 'Graph: plotting of points' + '(Graph) All
        st_ = sorted(min(t['x'] for t in lw if t.get('s', 11) >= 9) for lw in lines.values()   # observations ...' at the
                     if any(t.get('s', 11) >= 9 for t in lw) and min(t['x'] for t in lw) < 0.3 * u['w'])   # number column,
        med_ = st_[len(st_) // 2] if st_ else None                   # its lines under the answer text: the median start)
        if med_ is not None and med_ - st_[0] > 20:
            body = [med_]
    if not body:
        return u
    xb = min(body)
    vr_ = [b_ for l in u['lines'] if (b_ := MP._bbox(l['d'])) and b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 6]
    mv = {}
    for k, lw in lines.items():
        lw = sorted(lw, key=lambda t: t['x'])
        if sum(1 for b_ in vr_ if b_[1] - 2 <= k <= b_[3] + 2) >= 2:
            continue                              # a line inside a ruled table keeps its place (its cells)
        big = [t for t in lw if t.get('s', 11) >= 9]
        if not big or lab_(big[0]) or big[0]['x'] > xb - 8 or big[0]['x'] > 0.3 * u['w']:
            continue
        if re.fullmatch(r'\d{1,2}', big[0]['t']) and len(big) > 1:     # '2 Analysis, ...': the question number stays
            big = big[1:]
            if big[0]['x'] > xb - 8:
                continue
        d_ = round(xb - big[0]['x'], 2)
        if any(t['x'] > 0.55 * u['w'] and re.fullmatch(r'[\[(]?\d{1,2}[\])]?', t['t']) for t in lw) and not prac:
            continue                              # (planning: a marked line stays - its mark must keep its gap)
        sm_ = [t for k2_, lw2_ in lines.items() if k2_ != k and -6 < k2_ - k < 4.5 for t in lw2_
               if t.get('s', 11) < 9 and t['x'] >= big[0]['x']]   # (r76 open, 2009 MJ 31 'Special case: If 2nd ...') its
        last_ = max(lw, key=lambda t: t['x'])
        for t in lw + sm_:                        # superscripts 2.5+ pt above the line ('nd') are keyed as a line of their own
            if (t in big or (t.get('s', 11) < 9 and t['x'] >= big[0]['x'])) and not (
                    t['x'] > 0.55 * u['w'] and re.fullmatch(r'[\[(]?\d{1,2}[\])]?', t['t'])
                    and (t is last_ or not prac)):  # (a '2' / '0' inside the text - 'then 2nd Vol = 0' - is no mark)
                mv[id(t)] = d_                    # (the line's mark stays in the marks area)
    if not mv:
        return u
    return dict(u, text=[dict(t, x=round(t['x'] + mv[id(t)], 2)) if id(t) in mv else t for t in tx])


def _Y0(q):
    """(A7) the 2007-2016 portrait rules start at 2003 for the 2003-2006 practical tests (papers 3 / 5): ALEVEL_PLAN 8."""
    return 2003 if (q['id'].split('_')[2].lstrip('0')[:1] in ('3', '5') and int(q['id'].split('_')[1][:4]) <= 2006
                    and os.environ.get('AL03', '1') == '1') else 2007   # (A7: on; AL03=0 = the old reader)


def _al06_eq(u):
    """(A7 r82, 2004 MJ 06 7(b)(i) 'why so much space after force on particle'): a stacked '=' column printed far right of
    its first line's words ('force on particle        = 4/3 πr³ ...' / '= 4/3 x π x ...') moves left to 8 pt after them,
    with every line of the column; a Greek letter keeps 1 pt before the next word (our π is wider: 'πr' overlapped)."""
    tx = [dict(t) for t in u['text']]
    big = [t for t in tx if t.get('s', 11) >= 9]
    mk_ = [t['x'] for t in big if t['x'] > 0.75 * u['w'] and MARKISH(t['t'])]
    R_ = min(mk_) - 2 if mk_ else 0.9 * u['w']      # (the marks column)
    lines = {}
    for t in sorted(big, key=lambda t: (t['y'], t['x'])):
        k = next((k_ for k_ in lines if abs(k_ - t['y']) < 1.5), t['y'])
        lines.setdefault(k, []).append(t)
    ks = sorted(lines)
    for k in ks:
        lines[k].sort(key=lambda t: t['x'])
    moved = set()
    for i, k in enumerate(ks):
        lw = lines[k]
        eq_ = [j for j, t in enumerate(lw) if t['t'] == '=' and j > 0]
        if not eq_:
            continue
        e = lw[eq_[0]]
        gap = e['x'] - (lw[eq_[0] - 1]['x'] + lw[eq_[0] - 1]['w'])
        if gap < 25 or lw[eq_[0] - 1]['x'] > 0.6 * u['w']:
            continue
        col = [k]
        for k2 in ks[i + 1:]:                         # the lines that start with '=' in that column
            if lines[k2][0]['t'] == '=' and abs(lines[k2][0]['x'] - e['x']) < 2.0:
                col.append(k2)
            else:
                break
        if len(col) < 2:
            continue
        d = -(gap - 8)
        for k2 in col:
            for t in lines[k2]:
                if t['x'] >= e['x'] - 0.5 and t['x'] < R_:
                    moved.add(id(t))
        for t in tx:                                  # the scripts of moved words go with them
            if t.get('s', 11) < 9 and any(-6 < t['y'] - k2 < 3.5 for k2 in col) and e['x'] - 0.5 <= t['x'] < R_:
                moved.add(id(t))
        for t in tx:
            if id(t) in moved:
                t['x'] = round(t['x'] + d, 2)
    for k in ks:                                      # '( ρ − ρw )g': a lone bracket printed apart from its contents
        lw = sorted(lines[k], key=lambda t: t['x'])
        for a, b in zip(lw, lw[1:]):
            g_ = b['x'] - (a['x'] + a['w'])
            if ((a['t'] == '(' or b['t'] == ')') and 1.5 < g_ < 4.5) and b['x'] < R_ and not any(
                    a['x'] + a['w'] - 0.5 < t['x'] < b['x'] and -6 < t['y'] - k < 3.5 for t in tx):   # (a script in the gap)
                d = round(-(g_ - 0.6), 2)
                for t in lw:
                    if t['x'] >= b['x'] - 0.01 and t['x'] < R_:
                        t['x'] = round(t['x'] + d, 2)
                for t in tx:
                    if t.get('s', 11) < 9 and -6 < t['y'] - k < 3.5 and t['x'] >= b['x'] - 0.01 and t['x'] < R_:
                        t['x'] = round(t['x'] + d, 2)
    for k in ks:                                      # Greek letters: 1 pt before the next word
        lw = sorted(lines[k], key=lambda t: t['x'])
        for a, b in zip(lw, lw[1:]):
            if len(a['t']) == 1 and '\u0391' <= a['t'] <= '\u03c9' and b['x'] - (a['x'] + a['w']) < 1.0 and b['x'] < R_:
                d = round(a['x'] + a['w'] + 1.0 - b['x'], 2)
                for t in lw:
                    if t['x'] >= b['x'] - 0.01 and t['x'] < R_:
                        t['x'] = round(t['x'] + d, 2)
                for t in tx:
                    if t.get('s', 11) < 9 and -6 < t['y'] - k < 3.5 and t['x'] >= b['x'] - 0.01 and t['x'] < R_:
                        t['x'] = round(t['x'] + d, 2)
    return dict(u, text=tx)


def _hw(x, s=11.0):
    """(A7 r82) a word's width in our font, char by char: fitz's helv length drops what follows '±' ('±1' = width of '±')
    and gives a Greek letter a space's width ('θ' 3.06 pt: 2003 MJ 03 'Δθto')."""
    return round(sum(_AL_GREEK_W[c_] * s if c_ in _AL_GREEK_W else fitz.get_text_length(c_, 'helv', s) for c_ in x), 2)


def _al_plusbar(u):
    """(r82, 9702 <= 2009) '+' with a bar drawn under it is '±' (2003 MJ 03 'Δθ to ±1°' and 2009 ON 31 were read as '+_')."""
    tx, nl_, hit_ = u['text'], [], False
    for l in u.get('lines') or []:
        m_ = re.fullmatch(r'M([\d.]+) ([\d.]+)H([\d.]+)V([\d.]+)H[\d.]+Z', l['d'])
        pp_ = [t for t in tx if t['t'].startswith('+') and m_ and abs(float(m_.group(1)) - t['x']) < 1.0
               and 0.5 < float(m_.group(2)) - t['y'] < 2.5 and 4.5 < float(m_.group(3)) - float(m_.group(1)) < 8] \
            if l.get('fill') and not l.get('stroke') else []
        if pp_:
            t = pp_[0]
            t['t'] = '±' + t['t'][1:]
            t['w'] = _hw(t['t'], t.get('s', 11))
            hit_ = True
            continue
        nl_.append(l)
    return dict(u, lines=nl_) if hit_ else u


def _alev03_pre(uniq, q):
    """(A7, 2003-2006 practical tests, papers 3 / 5, on the 2007-16 rules - ALEVEL_PLAN 8) the era's own print forms,
    cleaned before the layout: 'N marks in total' / '[Total: N marks]' lines go (our Total row); 'Part' before a label
    goes; '3/2/1/0' beside a point is its 3 marks; a label or mark printed 1-3 pt lower / higher than its point's first
    line (2003 MJ 03 '1 (a) (iv)' under '% uncertainty in') sits on that line; a criterion label '(g' + small '1' + ')'
    (2003 ON 03 / 05) is the part label '(g)'; a lone letter printed 2-4.5 pt under the line right after a word ('T' 'o')
    is its subscript; theta drawn as a filled glyph path (2003 MJ: Symbol font outlines) is the character; ASCII glyph
    pictures of a text-less font (2006 MJ 05 '4.7 x 10', 2004 MJ 05) are their characters; a bullet glyph is a bullet;
    an italic l / I (Times in print) is drawn in serif italic (l vs I, Dhruv r72)."""
    out = []
    W_ = _hw
    gq_ = []                                          # a double-spaced scheme (2004 ON 05): the whole question's line gaps
    for _, u in uniq:
        ys_ = sorted({round(t['y']) for t in u['text'] if t.get('s', 11) >= 9})
        gq_ += [b_ - a_ for a_, b_ in zip(ys_, ys_[1:]) if b_ - a_ > 4]
    MP._A03_DBL = len(gq_) >= 6 and sorted(gq_)[len(gq_) // 2] > 1.6 * 11
    ls0_ = []
    for _, u in uniq:
        bg_ = [t for t in u['text'] if t.get('s', 11) >= 9]
        ls0_ += [round(min(o['x'] for o in bg_ if abs(o['y'] - y0_) < 1.5)) for y0_ in {round(o['y'], 1) for o in bg_}]
    qtl_ = collections.Counter(ls0_).most_common(1)[0][0] if ls0_ else None
    for r, u in uniq:
        u = dict(u, text=[dict(t) for t in u['text']], lines=list(u.get('lines') or []), glyphs=list(u.get('glyphs') or []))
        tx = u['text']
        lines = {}
        for t in sorted(tx, key=lambda t: (t['y'], t['x'])):
            k = next((k_ for k_ in lines if abs(k_ - t['y']) < 1.5), t['y'])
            lines.setdefault(k, []).append(t)
        drop = set()
        for k in sorted(lines):
            lw = sorted(lines[k], key=lambda t: t['x'])
            s_ = ' '.join(t['t'] for t in lw).strip()
            if re.fullmatch(r'\[?(?:\d{1,2} marks? in tot\w*(?: for this question)?|Total(?: marks)?:? ?\d{1,2}(?: marks)?)\.?\]?', s_):
                drop |= {id(t) for t in lw}
                continue
            for t in lw:
                if t['t'] in ('Part', 'Question') and t['x'] < 0.3 * u['w'] and t.get('b'):
                    drop.add(id(t))
                ms_ = re.fullmatch(r'(\d)(?:/\d){2,}', t['t'])
                if ms_ and t['x'] > 0.7 * u['w']:
                    t['t'] = ms_.group(1); t['w'] = W_(t['t'], t.get('s', 11))
                if re.fullmatch(r'\d{1,2}', t['t']) and t['x'] > 0.7 * u['w'] and any(   # 'cannot be scored if B1 = 0'
                        o['t'] in ('=', '<', '>', '≤', '≥') and 0 <= t['x'] - (o['x'] + o['w']) < 8 for o in lw):
                    t['nomark'] = True
        for t in tx:                                  # 'Graph' printed in the label column (2004 MJ 03 / ON 05): a bold side
            if t['t'] == 'Graph' and t['x'] < 0.3 * u['w'] and id(t) not in drop:   # heading right before its point
                nx_ = [o for o in tx if abs(o['y'] - t['y']) < 1.5 and o['x'] > t['x'] + t['w'] and id(o) not in drop]
                if nx_:
                    f0_ = min(nx_, key=lambda o: o['x'])
                    t['b'] = 1; t['w'] = round(fitz.get_text_length('Graph', 'hebo', t.get('s', 11)), 2)
                    t['x'] = round(f0_['x'] - t['w'] - 3.06, 2)
        for t in tx:                                  # '(g' + small '1' + ')': the part label '(g)'
            if re.fullmatch(r'\([a-h]', t['t']) and t['x'] < 0.3 * u['w'] and id(t) not in drop:
                sub_ = [o for o in tx if o.get('s', 11) < 9 and re.fullmatch(r'\d', o['t']) and 0 <= o['y'] - t['y'] < 5
                        and -1 < o['x'] - (t['x'] + t['w']) < 3]
                cl_ = [o for o in tx if o['t'] == ')' and abs(o['y'] - t['y']) < 1.5 and 0 < o['x'] - (t['x'] + t['w']) < 12]
                if cl_:
                    t['t'] = t['t'] + ')'; t['w'] = W_(t['t'], t.get('s', 11))
                    drop |= {id(o) for o in sub_ + cl_[:1]}
        tx = [t for t in tx if id(t) not in drop]
        big_ = [t for t in tx if t.get('s', 11) >= 9]
        tl_ = qtl_                                    # the text's left edge (the question's most common line start)
        for t in big_:                                # '(d)(iii) gradient for m.' - a reference at the text's left edge
            if tl_ and re.fullmatch(r'\([a-h]\)(?:\((?:i{1,3}|iv|vi{0,3})\))+', t['t']) \
                    and t['x'] > max(0.12 * u['w'], tl_ - 5):
                t['t'] = t['t'] + '\u00a0'            #   continuing the line above is text, not a label (2006 MJ 05 1(d)(iii))
        def textline_(t):
            return [o for o in big_ if o is not t and abs(o['y'] - t['y']) < 1.5]
        for t in big_:                                # a label / mark a hair off its point's first line
            lab_ = t['x'] < 0.3 * u['w'] and (ALEV_LABTOK.match(t['t']) or re.fullmatch(r'\d{1,2}|\([a-h]\)', t['t']))
            mk_ = t['x'] > 0.7 * u['w'] and MARKISH(t['t'])
            if not (lab_ or mk_):
                continue
            own_ = [o for o in textline_(t) if 0.3 * u['w'] <= o['x'] <= 0.7 * u['w']]
            if own_:
                continue
            nb_ = [o for o in big_ if 0.3 * u['w'] <= o['x'] <= 0.7 * u['w'] and 1.0 <= abs(o['y'] - t['y']) <= 3.5]
            if nb_:
                t['y'] = min(nb_, key=lambda o: abs(o['y'] - t['y']))['y']
        for t in big_:                                # 'T' + 'o' printed 3 pt lower at full size: a subscript
            if len(t['t']) == 1 and t['t'].isalpha() and t['t'].islower() and not textline_(t):
                bs_ = [o for o in big_ if 2.0 <= t['y'] - o['y'] <= 4.5 and -0.5 <= t['x'] - (o['x'] + o['w']) <= 1.5]
                if bs_:
                    t['s'] = 7.0; t['w'] = W_(t['t'], 7.0)
        nl_ = []
        for l in u['lines']:                          # theta drawn as a filled outline (2003 MJ 03 / 05)
            n_ = [float(x_) for x_ in re.findall(r'-?\d+\.?\d*', l['d'])]
            b_ = (min(n_[0::2]), min(n_[1::2]), max(n_[0::2]), max(n_[1::2])) if len(n_) >= 4 and not len(n_) % 2 else None
            if b_ and l.get('fill') and not l.get('stroke') and 'C' in l['d'] and 4 <= b_[2] - b_[0] <= 9 \
                    and 7 <= b_[3] - b_[1] <= 11 and l['d'].count('M') in (2, 3):
                ln_ = [o for o in big_ if b_[1] - 1 <= o['y'] <= b_[3] + 4]
                y_ = min(ln_, key=lambda o: abs(o['y'] - b_[3]))['y'] if ln_ else round(b_[3], 2)
                th_ = {'t': 'θ', 'x': round(b_[0], 2), 'y': y_, 'w': W_('θ'), 's': 11.0, 'f': 'sans', 'i': 1}
                nx_ = [o for o in tx if abs(o['y'] - y_) < 1.5 and o['x'] > b_[0] + 1]
                if nx_:                               # our theta is wider than the printed outline: keep a space after it
                    n0_ = min(nx_, key=lambda o: o['x'])
                    d_ = th_['x'] + th_['w'] + (0.3 if re.match(r'[,.;:)\]]', n0_['t']) else 2.8) - n0_['x']
                    if d_ > 0:
                        for o in nx_:
                            o['x'] = round(o['x'] + d_, 2)
                tx.append(th_)
                continue
            nl_.append(l)
        u['lines'] = nl_
        ng_ = []
        for g in u['glyphs']:
            m_ = re.match(r'g_(.+?)_([0-9a-f]+)_\d+_\d+\.svg$', g.get('file', ''))
            c_ = int(m_.group(2), 16) if m_ else 0
            ln_ = [o for o in big_ if g['y'] - 2 <= o['y'] <= g['y'] + g['h'] + 3]
            y_ = min(ln_, key=lambda o: abs(o['y'] - (g['y'] + 0.78 * g['h'])))['y'] if ln_ else None
            if m_ and 0x20 < c_ < 0x7f and y_ is not None:
                tx.append({'t': chr(c_), 'x': round(g['x'], 2), 'y': y_, 'w': W_(chr(c_)), 's': 11.0, 'f': 'sans'})
                continue
            if m_ and c_ == 1 and y_ is not None and g['w'] < 9 and g['h'] <= 12.5 and any(   # a bullet: words start after it
                    0 < o['x'] - (g['x'] + g['w']) < 30 and abs(o['y'] - y_) < 1.5 for o in big_) \
                    and not any(0 < (g['x']) - (o['x'] + o['w']) < 30 and abs(o['y'] - y_) < 1.5 for o in big_):
                tx.append({'t': '▪', 'x': round(g['x'], 2), 'y': y_, 'w': W_('▪'), 's': 11.0, 'f': 'sans'})
                continue
            ng_.append(g)
        if u.get('glyphs') or ng_:
            u['glyphs'] = ng_
        for t in tx:
            if (t['t'] == 'l' or (t['t'] == 'I' and t.get('i'))) and t.get('f', 'sans') == 'sans':
                t['f'] = 'serif'; t['i'] = 1                # (the length l is never the word 'l')
        bigs_ = sorted([t for t in tx if t.get('s', 11) >= 9], key=lambda t: (round(t['y']), t['x']))
        lns_ = []                                     # a Times-printed scheme (2005 ON 03, 2006 ON 03) kept Times widths: our
        for t in bigs_:                               # words were squeezed / stretched to them ('fit' wide). Each word takes
            if lns_ and abs(lns_[-1][-1]['y'] - t['y']) < 1.5:   # our font's width; the printed gaps stay
                lns_[-1].append(t)
            else:
                lns_.append([t])
        marks_ = []
        for t in tx:                                  # '(1 mark)' inside the text: a note, never the Marks column
            if re.fullmatch(r'\(\d', t['t']) and any(re.fullmatch(r'marks?\)[.,;]?', o['t']) and abs(o['y'] - t['y']) < 1.5
                                                      and 0 < o['x'] - (t['x'] + t['w']) < 8 for o in tx):
                t['nomark'] = True
        for ln_ in lns_:
            ln_.sort(key=lambda t: t['x'])
            cum_ = 0.0
            if any(3 < abs(o['y'] - ln_[0]['y']) < 9 and ln_[0]['x'] - 5 < o['x'] < ln_[-1]['x'] + 5 for o in bigs_):
                continue                              # (a stacked formula beside it: its words keep their places)
            for t in ln_:
                x0_ = t['x']
                t['x'] = round(t['x'] + cum_, 2)
                if t['x'] > 0.7 * u['w'] and MARKISH(t['t']) and t is ln_[-1]:
                    t['x'] = round(x0_, 2)            # (the mark keeps its column)
                elif all(ord(c) < 0x250 for c in t['t']) and t['x'] >= 0.15 * u['w']:
                    fn_ = {(0, 0): 'helv', (1, 0): 'hebo', (0, 1): 'heit', (1, 1): 'hebi'}[(int(bool(t.get('b'))), int(bool(t.get('i'))))]
                    nw_ = round(sum(fitz.get_text_length(c_, fn_, t.get('s', 11)) for c_ in t['t']), 2)   # (char by char:
                    if t.get('f', 'sans') == 'sans' and nw_ > 0:                                   #  '±1', _hw)
                        cum_ += nw_ - t['w']; t['w'] = nw_
                marks_.append((x0_, t['y'], cum_))
        for t in tx:                                  # scripts follow the word before them
            if t.get('s', 11) < 9:
                c_ = [m_ for m_ in marks_ if m_[0] < t['x'] and -8 < t['y'] - m_[1] < 5]
                if c_:
                    t['x'] = round(t['x'] + max(c_, key=lambda m_: m_[0])[2], 2)
        u['text'] = tx
        pr_ = out[-1] if out else None
        if pr_ and pr_[0].get('label') == r.get('label') and pr_[1]['src']['page'] == u['src']['page'] \
                and abs(pr_[1]['src']['box'][3] - u['src']['box'][1]) < 1.5 and not u.get('lines') and not u.get('glyphs') \
                and not u.get('figs') and tx and not any(t['x'] > 0.7 * u['w'] and MARKISH(t['t']) and not t.get('nomark')
                                                          for t in tx):
            f_ = min(tx, key=lambda t: (round(t['y']), t['x']))
            lp_ = max(pr_[1]['text'], key=lambda t: (round(t['y']), t['x']), default=None)
            if (f_['t'].endswith('\u00a0') or f_['t'][:1].islower()) and lp_ and not re.search(r'[.:;]$', lp_['t']):
                dy_ = u['src']['box'][1] - pr_[1]['src']['box'][1]   # (r82, 2006 MJ 05 1(d)(iii)) a row that only goes on
                pu_ = pr_[1]                          # with the sentence above ('Allow ecf from / (d)(iii) gradient for m.')
                pu_['text'] = pu_['text'] + [dict(t, y=round(t['y'] + dy_, 2)) for t in tx]   # is that row's last line
                pu_['h'] = round(dy_ + u['h'], 2)
                pu_['src'] = dict(pu_['src'], box=pu_['src']['box'][:3] + [u['src']['box'][3]])
                continue
        if pr_ and pr_[0].get('label') == r.get('label') and u['src']['page'] == pr_[1]['src']['page'] + 1 and tx \
                and not u.get('glyphs') and not u.get('figs'):
            lys_ = sorted({round(t['y'], 1) for t in tx if t.get('s', 11) >= 9})
            lns2_ = [[t for t in tx if abs(t['y'] - y_) < 1.5] for y_ in lys_]
            mk_ = [any(t['x'] > 0.7 * u['w'] and MARKISH(t['t']) and not t.get('nomark') for t in ln_) for ln_ in lns2_]
            k_ = mk_.index(True) if True in mk_ else 0
            ptx_ = pr_[1]['text']
            plys_ = sorted({round(t['y'], 1) for t in ptx_ if t.get('s', 11) >= 9})
            pmk_ = [any(t['x'] > 0.7 * pr_[1]['w'] and MARKISH(t['t']) and not t.get('nomark') and abs(t['y'] - y_) < 1.5
                        for t in ptx_) for y_ in plys_]
            if 1 <= k_ <= 2 and plys_ and not pmk_[-1] and True in pmk_ and all(min(t['x'] for t in ln_) > 0.12 * u['w']
                                                                                 for ln_ in lns2_[:k_]) \
                    and not any(l_ for l_ in (u.get('lines') or []) if (b_ := MP._bbox(l_['d'])) and 1 < b_[3] and b_[1] < lys_[k_] - 6):
                # (A7 known, 2004 MJ 03 1(e)(iii)) the first line(s) of a page with no mark, before the next point's heading
                # line (its mark is on it: 'Quality of results  1'), end the point above ('Line of best fit ... /
                # Curved trend cannot score this mark.'): they go to that row
                pitch_ = (plys_[-1] - plys_[0]) / max(1, len(plys_) - 1) if len(plys_) > 1 else 11.5
                pitch_ = min(pitch_, 12.0)
                y0_ = plys_[-1] + pitch_ - lys_[0]
                mv_ = [t for ln_ in lns2_[:k_] for t in ln_]
                mvs_ = [t for t in tx if t.get('s', 11) < 9 and any(abs(t['y'] - o['y']) < 6 and abs(t['x'] - o['x'] - o['w']) < 3
                                                                    for o in mv_)]
                ids_ = {id(t) for t in mv_ + mvs_}
                pr_[1]['text'] = ptx_ + [dict(t, y=round(t['y'] + y0_, 2)) for t in mv_ + mvs_]
                pr_[1]['h'] = round(max(pr_[1]['h'], lys_[k_ - 1] + y0_ + 7.0), 2)
                up_ = lys_[k_] - lys_[0]
                u['text'] = [dict(t, y=round(t['y'] - up_, 2)) for t in tx if id(t) not in ids_]
                u['lines'] = [l_ if (MP._bbox(l_['d']) or [0, 0, 0, 0])[3] <= 1 else dict(l_, d=_map_path(l_['d'], lambda x: x, lambda y: y - up_))
                              for l_ in (u.get('lines') or [])]   # (the rule at the piece's top stays)
                u['h'] = round(u['h'] - up_, 2)
        out.append((r, u))
    return out


def _alev_old_practical(uniq, q):
    """9702 practical tests 2002-2006 (ERROR_PATTERNS 480): the mark scheme prints 'Part (b) (ii)', '(c)  (i)', '(d 1)',
    '2 A1' at the left of a line, '(1 mark)' notes inside the text and '3/2/1/0' as a part's mark. The reader (ms.py
    alevel_practical_rows) already knows each row's label: the printed labels are taken out, each row starts where its
    first line is (an automatic row map, like ms_map.json), '(1 mark)' stays text, '3/2/1/0' shows its top mark."""
    out, amap, last = [], [], None
    for r, u in uniq:
        u = dict(u, text=[dict(t) for t in u['text']])
        tx = u['text']
        lines = {}
        for t in sorted(tx, key=lambda t: (t['y'], t['x'])):
            k = next((k_ for k_ in lines if abs(k_ - t['y']) < 2.5), t['y'])
            lines.setdefault(k, []).append(t)
        drop = set()
        for k in sorted(lines):
            lw = sorted(lines[k], key=lambda t: t['x'])
            if re.fullmatch(r'\d{1,2} marks in total\.?', ' '.join(t['t'] for t in lw).strip()):
                drop |= {id(t) for t in lw}           # '25 marks in total.' (our Total row has it)
                continue
            i, labelled = 0, False
            while i < len(lw) and lw[i]['x'] < 0.3 * u['w']:
                t, nx = lw[i], (lw[i + 1] if i + 1 < len(lw) else None)
                m_ = re.match(r'^(\((?:[a-h]|i{1,3}|iv|vi{0,3}|ix|x)\))(\S+)$', t['t'])
                if t['t'] in ('Part', 'Question') or ALEV_LABTOK.match(t['t']) or re.fullmatch(r'\([a-h]\d?|\d?\)', t['t']):
                    drop.add(id(t)); labelled = True
                elif re.fullmatch(r'\d{1,2}', t['t']) and nx is not None and (ALEV_LABTOK.match(nx['t']) or re.match(r'\([a-h]', nx['t'])
                                                                              or re.fullmatch(r'[A-D]\d(?:/\d)?', nx['t']) or nx['t'] == 'Part'):
                    drop.add(id(t)); labelled = True  # the question number before its label / criterion ('2 A1')
                elif m_ and not re.match(r'^\((?:i\.e|e\.g)', t['t']):
                    w1_ = t['w'] * len(m_.group(1)) / max(1, len(t['t']))   # '(iii)Measure' printed as one word
                    t['t'], t['x'], t['w'] = m_.group(2), round(t['x'] + w1_ + 2, 2), round(t['w'] - w1_, 2)
                    labelled = True
                    break
                else:
                    break
                i += 1
        for t in tx:                                  # the criterion number under '(d' ')' ('(d 1)', 2003 ON 05): small, lower
            if re.fullmatch(r'\d', t['t']) and t['x'] < 0.3 * u['w'] and id(t) not in drop and any(
                    id(o) in drop and 0 < t['y'] - o['y'] < 8 and -2 < t['x'] - (o['x'] + o['w']) < 12 for o in tx):
                drop.add(id(t))
            mm_ = re.fullmatch(r'\(?(\d)', t['t'])
            if mm_ and t['t'].startswith('(') and any(o is not t and re.fullmatch(r'marks?\)[.,;]?', o['t']) and abs(o['y'] - t['y']) < 2.5
                                                      and 0 < o['x'] - (t['x'] + t['w']) < 8 for o in tx):
                t['nomark'] = True                    # '(1 mark)' inside the text: a note, not the Marks column
            ms_ = re.fullmatch(r'(\d)(?:/\d){2,}', t['t'])
            if ms_ and t['x'] > 0.7 * u['w']:
                t['t'], t['w'] = ms_.group(1), round(t['w'] / len(t['t']), 2)   # '3/2/1/0': the part's 3 marks
        u['text'] = [t for t in tx if id(t) not in drop]
        if r.get('label') != last and u['text']:      # the row starts at this unit's first line (the map entry)
            y0_ = min(t['y'] for t in u['text'])
            fl_ = sorted((t for t in u['text'] if abs(t['y'] - y0_) < 2.5 and t.get('s', 11) >= 9
                          and not (t['x'] > 0.7 * u['w'] and MARKISH(t['t']))), key=lambda t: t['x'])
            if fl_:
                amap.append([' '.join(t['t'] for t in fl_[:3]), r['label']])
        last = r.get('label')
        out.append((r, u))
    _AUTO_MAP[q['id']] = amap
    return out


def _alev_paren_table(u):                     # (Dhruv r67, 2022 MJ 41 3(b)(ii)) '(Fully correct table: <table> )': the
    ts_ = u['text']                       # brackets around an inner table go - a lone ')' line after the rules
    cl_ = [t for t in ts_ if t['t'] == ')' and not any(o is not t and abs(o['y'] - t['y']) < 2.5 for o in ts_)]
    if not cl_:
        return u
    c_ = cl_[0]
    op_ = [t for t in ts_ if t['t'].startswith('(') and ')' not in t['t'] and t['y'] < c_['y'] - 20
           and abs(t['x'] - c_['x']) < 6]
    if not op_:
        return u
    o_ = max(op_, key=lambda t: t['y'])
    hr_ = 0
    for l in u.get('lines', []):
        bb = MP._bbox(l['d']) if hasattr(MP, '_bbox') else None
        if bb and bb[3] - bb[1] < 1.6 and bb[2] - bb[0] > 40 and o_['y'] < bb[1] < c_['y']:
            hr_ += 1
    if hr_ < 2:
        return u
    w1_ = o_['w'] / max(1, len(o_['t']))
    out_ = [dict(t, t=t['t'][1:], x=round(t['x'] + w1_, 2), w=round(t['w'] - w1_, 2)) if t is o_ else t
            for t in ts_ if t is not c_]
    return dict(u, text=out_)


def _alev_line_wrap(ws, lns, avail):
    """9702 (Dhruv r67, 2026 MJ 41 2(d)(ii)): a Guidance block with tall brackets / stacked fractions at FULL size. Its
    printed lines (a line = items whose heights overlap, so a bracket holds its fraction) are kept whole; a line wider than
    the cell breaks only at a gap no item crosses ('Allow pV = NkT and' | 'p = (1/3)(Nm/V)<c2>'). Returns
    [(dx, dy, item)] moves for tokens ('t') and lines ('l'), and the height; None when a piece cannot fit."""
    items = [('t', t, t['x'], t['y'] - 0.78 * t.get('s', 10), t['x'] + t['w'], t['y'] + 0.25 * t.get('s', 10)) for t in ws]
    items += [('l', l, bb[0], bb[1], bb[2], bb[3]) for l, bb in lns]
    if not items:
        return None
    items.sort(key=lambda it: it[3])
    rows = []
    for it in items:                                   # vertical overlap = one printed line
        if rows and it[3] < rows[-1]['y1'] - 0.5:
            rows[-1]['its'].append(it); rows[-1]['y1'] = max(rows[-1]['y1'], it[5])
        else:
            rows.append({'its': [it], 'y0': it[3], 'y1': it[5]})
    x0 = min(it[2] for it in items)
    moves, cur = [], 0.0
    prev_y1 = None
    for r in rows:
        gap = 0.0 if prev_y1 is None else max(2.0, r['y0'] - prev_y1)
        cur += gap
        its = sorted(r['its'], key=lambda it: it[2])
        while its:
            right = max(it[4] for it in its)
            start = min(it[2] for it in its)
            if right - start <= avail + 0.5:
                cut = None
            else:
                spans = sorted((it[2], it[4]) for it in its)
                holes, reach = [], spans[0][1]
                for a, b in spans[1:]:
                    if a > reach + 1.5:
                        holes.append((reach, a))
                    reach = max(reach, b)
                ev = []                                # inside a pair of big brackets: no break
                for it in its:
                    if it[0] == 't':
                        tt = it[1]['t']
                        if '⎛' in tt or '⎞' in tt:
                            ev.append((it[2], tt.count('⎛') - tt.count('⎞'), '⎞' in tt and '⎛' in tt))
                def depth(x):
                    d = 0
                    for ex, de, both in sorted(ev):
                        if ex < x:
                            d += de
                            if both:
                                d = max(d, 1)
                    return d
                ops = {'=', '+', '−', '–', '-', '×', '/', '<', '>'}
                def near(h, side):
                    c = [it for it in its if it[0] == 't' and (abs(it[4] - h[0]) < 0.6 if side < 0 else abs(it[2] - h[1]) < 0.6)]
                    return c[0][1]['t'] if c else ''
                ok = [h for h in holes if h[0] - start <= avail + 0.5 and depth((h[0] + h[1]) / 2) == 0
                      and near(h, -1) not in ops and near(h, 1) not in ops]
                if not ok:
                    return None
                cut = ok[-1]
            part = its if cut is None else [it for it in its if it[4] <= cut[0] + 0.1]
            rest = [] if cut is None else [it for it in its if it[2] >= cut[1] - 0.1]
            py0 = min(it[3] for it in part); py1 = max(it[5] for it in part)
            dx = x0 - start
            for it in part:
                moves.append((it[0], it[1], dx, cur - py0))
            cur += py1 - py0
            if rest:
                cur += 2.0
            its = rest
        prev_y1 = r['y1']
    return moves, cur



def _old_rows(units, q, L=44.0, M=W - 44.0):
    """Old portrait mark schemes (up to 2016 FM: no table, 'n (a) answer ... B1'): put them in OUR table, like every
    other year (Dhruv 2026-11-06: 'we want each ms in our guideline layout, consistency in all ms').
    One row per question part; label 'n(a)(i)' in the Q column, answer at the normal size in the Answer column
    (re-wrapped when too wide), marks right-aligned in the Marks column; the printed '[Total: n]' goes (ours is drawn)."""
    A = M - L - 10
    alev_off_, alev_ref_ = {}, None               # (9702 517) a ruled table split over pages / rows: every piece is placed by the
    if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016:   # question's fullest piece (units start at their own left
        rs_ = {}                                  # edge: a piece printed without the label column sits 42 pt 'left')
        for u_ in units:
            bs_ = [b_ for l in u_['lines'] if (b_ := MP._bbox(l['d'])) and b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 8]
            if len({round(b_[0]) for b_ in bs_}) >= 3:
                rs_[id(u_)] = (sorted({round(b_[0], 1) for b_ in bs_}), max(b_[2] for b_ in bs_))
        if rs_:
            ref_ = max(rs_.values(), key=lambda v_: len(v_[0]))
            alev_ref_ = (ref_[0][0], ref_[1])
            for k_, (S_, _) in rs_.items():
                best_ = max(((sum(1 for s_ in S_ if any(abs(s_ + d_ - r_) < 1.6 for r_ in ref_[0])), d_)
                             for d_ in {round(r_ - s_, 1) for r_ in ref_[0] for s_ in S_}), default=(0, 0))
                if best_[0] >= max(2, len(S_) - 1):
                    alev_off_[k_] = best_[1]
    if MP.CHEM and int(q['id'].split('_')[1][:4]) < 2005:   # (C8) '(iii)from the more reactive' printed as one word (2004 ON 03 4(b))
        def _unglue(u):
            out_ = []
            tx_ = [dict(t) for t in u['text']]
            for a_ in tx_:                        # '(' + 'b)' in two fonts (2004 MJ 03 5(b)): one label
                if a_['t'] == '(':
                    b_ = next((o for o in tx_ if o is not a_ and abs(o['y'] - a_['y']) < 1 and -0.5 <= o['x'] - (a_['x'] + a_['w']) <= 1
                               and re.fullmatch(r'[a-h]\)|(?:i|ii|iii|iv|v|vi|vii)\)', o['t'])), None)
                    if b_ is not None:
                        a_['t'] = '(' + b_['t']; a_['w'] = round(b_['x'] + b_['w'] - a_['x'], 2)
                        if b_.get('b'):
                            a_['b'] = b_['b']
                        b_['t'] = ''
            for a_ in tx_:                        # '[1' + ']' in two sizes (2004 ON 03 1(d)(i)): one mark
                if re.fullmatch(r'\[\d{1,2}', a_['t']):
                    b_ = next((o for o in tx_ if o is not a_ and o['t'] == ']' and abs(o['y'] - a_['y']) < 1.5
                               and -0.5 <= o['x'] - (a_['x'] + a_['w']) <= 1.5), None)
                    if b_ is not None:
                        a_['t'] += ']'; a_['w'] = round(b_['x'] + b_['w'] - a_['x'], 2); b_['t'] = ''
            for t_ in tx_:                        # (C8) 2004 ON 05/06: '(2)' at the right edge is the part's mark ('[2]')
                if re.fullmatch(r'\(\d{1,2}\)', t_['t']) and t_['x'] > 0.88 * u['w'] and not any(
                        o is not t_ and o['t'] and abs(o['y'] - t_['y']) < 2.5 and o['x'] > t_['x'] for o in tx_):
                    t_['t'] = '[' + t_['t'][1:-1] + ']'
            for t_ in tx_:                        # (round 63) '2 max (2)' (2004 ON 06 5(c)(iii)): the 2 before 'max' repeats the
                if re.fullmatch(r'\d', t_['t']) and any(   # mark -> 'max 2'
                        o['t'] == 'max' and abs(o['y'] - t_['y']) < 2.5 and 0 <= o['x'] - (t_['x'] + t_['w']) < 15 for o in tx_) and any(
                        re.fullmatch(r'\[\d{1,2}\]', o['t']) and abs(o['y'] - t_['y']) < 2.5 and o['x'] > t_['x'] for o in tx_):
                    t_['t'] = ''
            for t_ in tx_:                        # an inline '(1)' after its words is part of the answer, never a mark
                if re.fullmatch(r'\(\d{1,2}\)', t_['t']) and any(o is not t_ and abs(o['y'] - t_['y']) < 2.5 and o['t']
                                                                and not re.fullmatch(r'[\[(]\d{1,2}[\])]|max\.?', o['t'])
                                                                and 0 <= t_['x'] - (o['x'] + o['w']) <= 30 for o in tx_):
                    t_['nomark'] = True
            for t in [t_ for t_ in tx_ if t_['t']]:
                m_ = re.fullmatch(r'(\((?:i|ii|iii|iv|v|vi|vii)\))([A-Za-z].*)', t['t'])
                if m_ and t['x'] < 0.3 * u['w']:
                    w1_ = round(t['w'] * len(m_.group(1)) / len(t['t']), 2)
                    out_ += [dict(t, t=m_.group(1), w=w1_), dict(t, t=m_.group(2), x=round(t['x'] + w1_ + 3, 2), w=round(t['w'] - w1_, 2))]
                else:
                    out_.append(t)
            return dict(u, text=out_)
        units = [_unglue(u) for u in units]
    if _R('ms_max_n'):                            # 'max 2 [2]' (2012-2014): the bare 2 repeats the mark - 'max' + '[2]' (434)
        def _nomax(u):
            drop = set(); moved = {}
            for a in u['text']:
                if re.fullmatch(r'max\.?', a['t'].strip()) and (a['x'] > 0.8 * u['w'] or _R('ms_max_n')) and not (
                        MP.ALEVEL and a['x'] <= 0.8 * u['w'] and int(q['id'].split('_')[1][:4]) <= 2009) and not (   # (A7: 2002-06 too)
                        MP.ALEVEL and int(q['id'].split('_')[1][:4]) < 2007 and any(   # (A7, 2004 MJ 06 4(a) '... comment (B1) – max 4)')
                            o['t'] in ('–', '-', '—') and abs(o['y'] - a['y']) < 2 and 0 < a['x'] - o['x'] < 25 for o in u['text'])) and not (
                        MP.ALEVEL and a['x'] <= 0.8 * u['w'] and any(o['t'] == ')' and abs(o['y'] - a['y']) < 2 and 0 < o['x'] - a['x'] < 45
                                                                     for o in u['text'])):   # (A5b 626: '(... M1 & A1 for each, max 4)'
                    #                               inside a bracketed note mid-line is text - it was dropped, a lone ')' left)
                    for b in u['text']:
                        if re.fullmatch(r'\d', b['t'].strip()) and abs(b['y'] - a['y']) < 2 and 0 <= b['x'] - (a['x'] + a['w']) <= 8 \
                                and any(c['t'].strip() == f"[{b['t'].strip()}]" and abs(c['y'] - a['y']) < 2 and c['x'] > b['x']
                                        for c in u['text']):
                            drop.add(id(b))
                            if a['x'] <= 0.8 * u['w']:     # (C6) 'max 2' mid-line: 'max' goes beside its '[2]' (Marks: 'max 2')
                                c_ = min((c for c in u['text'] if c['t'].strip() == f"[{b['t'].strip()}]" and abs(c['y'] - a['y']) < 2
                                          and c['x'] > b['x']), key=lambda c: c['x'])
                                moved[id(a)] = round(c_['x'] - a['w'] - 3, 2)
            if moved:
                u = dict(u, text=[dict(t, x=moved[id(t)]) if id(t) in moved else t for t in u['text']])
            return dict(u, text=[t for t in u['text'] if id(t) not in drop]) if drop else u
        units = [_nomax(u) for u in units]
        def _join_lab(u):                         # '(a' + ')' printed as two words (font change inside the label, 2010 MJ 21
            tx_ = sorted(u['text'], key=lambda t: (round(t['y']), t['x']))   # 4(a), C6): one label '(a)'
            out_, skip_ = [], set()
            for i_, t in enumerate(tx_):
                if id(t) in skip_:
                    continue
                n_ = tx_[i_ + 1] if i_ + 1 < len(tx_) else None
                if n_ is not None and re.fullmatch(r'\((?:[a-h]|[ivx]{1,4})', t['t']) and n_['t'] == ')' and abs(n_['y'] - t['y']) < 1 \
                        and -0.5 <= n_['x'] - (t['x'] + t['w']) <= 1.5:
                    out_.append(dict(t, t=t['t'] + ')', w=round(n_['x'] + n_['w'] - t['x'], 2))); skip_.add(id(n_))
                else:
                    out_.append(t)
            return dict(u, text=out_) if skip_ else u
        units = [_join_lab(u) for u in units]
        def _unglue(u):                           # 'darkness)[1]' printed as one token at the line end (2013 ON 32 2(c), 434)
            out_ = []
            for t in u['text']:
                m_ = re.fullmatch(r'(.*[^\s\[])(\[\d{1,2}\])', t['t'])
                if m_ and t['x'] + t['w'] > 0.8 * u['w']:
                    w2 = round(t['w'] * len(m_.group(2)) / len(t['t']), 2)
                    out_ += [dict(t, t=m_.group(1), w=round(t['w'] - w2, 2)),
                             dict(t, t=m_.group(2), x=round(u['w'] - w2 - 2, 2), w=w2)]
                else:
                    out_.append(t)
            return dict(u, text=out_) if len(out_) != len(u['text']) else u
        units = [_unglue(u) for u in units]
        def _brk(u):                              # '[11 marks]' (a total: our Total row has it) dropped; '[max 2]' -> 'max' '[2]' (r60)
            tx_ = u['text']; out_ = []; skip_ = set()
            for i_, t in enumerate(tx_):
                if id(t) in skip_:
                    continue
                nx_ = next((o for o in tx_ if o is not t and abs(o['y'] - t['y']) < 2 and 0 <= o['x'] - (t['x'] + t['w']) <= 8), None)
                if re.fullmatch(r'\[\d{1,2}', t['t']) and nx_ is not None and nx_['t'] in ('marks]', 'mark]'):
                    skip_.add(id(nx_)); continue
                if re.fullmatch(r'\[\d{1,2}', t['t']) and nx_ is None and t['x'] + t['w'] > 0.8 * u['w']:
                    out_.append(dict(t, t=t['t'] + ']')); skip_.add(-1); continue     # '[2' (the print lost its ']', 2012 ON 62 5(j))
                if t['t'] in ('[max', '[max.') and nx_ is not None and re.fullmatch(r'\d{1,2}\]', nx_['t']):
                    out_.append(dict(t, t='max', w=round(t['w'] * 3 / len(t['t']), 2), x=round(t['x'] + t['w'] / len(t['t']), 2)))
                    out_.append(dict(nx_, t='[' + nx_['t']))
                    skip_.add(id(nx_)); continue
                out_.append(t)
            return dict(u, text=out_) if skip_ else u
        units = [_brk(u) for u in units]
    if subjects.is_alevel(q['id']):              # 9702 portrait MS: a code glued to its dotted leader ('.........M1',
        def _ungl_code(u):                        # '…(A1)'): leader + code as two tokens, so the code goes to Marks (A0 472)
            out_ = []
            for t in u['text']:
                m_ = re.fullmatch(r'(.*?(?:\.{2,}|…+))\s*(\(?[ABCM]\d\)?,?)', t['t'])
                if m_ and len(t['t']) > len(m_.group(2)) + 1:
                    w2 = max(9.0, round(t['w'] * len(m_.group(2)) / len(t['t']), 2))
                    out_ += [dict(t, t=m_.group(1), w=round(t['w'] - w2, 2)), dict(t, t=m_.group(2), x=round(t['x'] + t['w'] - w2, 2), w=w2)]
                else:
                    out_.append(t)
            # Dhruv r64: no dotted leaders in the mark scheme - a token of dots goes, dots at a word's end / start go
            out2_ = []
            for t in out_:
                L_ = r'(?:\.{3,}|…[.…]*|·{3,})'
                if re.fullmatch(L_, t['t']):
                    continue
                m2_ = re.fullmatch(r'(%s)?(.*?)(%s)?' % (L_, L_), t['t'])
                core_ = m2_.group(2)
                g1_, g3_ = m2_.group(1) or '', m2_.group(3) or ''
                if _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and g3_ == '...' and not g1_ \
                        and re.fullmatch(r'[A-Za-z]+', core_ or ''):
                    g3_ = ''                          # (547) 'affected by...' / 'Increase T by...': an ellipsis, not a leader
                if int(q['id'].split('_')[1][:4]) >= 2012:
                    g1_ = g3_ = ''                    # (A5a 599) 2012+: kept as approved (no leaders there: '…leading', '...)')
                if g1_ and len(g1_) == 1 and re.match(r'[A-Za-z]', core_ or ''):
                    g1_ = ''                          # a single '…' before a word: an ellipsis
                if g3_ and len(g3_) == 1 and re.search(r'[A-Za-z]$', core_ or ''):
                    g3_ = ''                          # ('maximum…'): an ellipsis
                core_ = t['t'][len(g1_):len(t['t']) - len(g3_)]
                if core_ != t['t']:                   # (A5a 599: the strip lay inside the 547 branch - every '…(' / '..…(allow'
                    w_ = t['w'] / max(1, len(t['t']))   # leader came back from r71 on: 2009 ON rebuilt with '……(allow')
                    t = dict(t, t=core_, x=round(t['x'] + len(g1_) * w_, 2), w=round(len(core_) * w_, 2))
                    if int(q['id'].split('_')[1][:4]) < 2007 and core_ and not g1_:   # (A7) a word before a leader took a dot's
                        fn_ = {(0, 0): 'helv', (1, 0): 'hebo', (0, 1): 'heit', (1, 1): 'hebi'}[   # width per letter: squeezed
                            (int(bool(t.get('b'))), int(bool(t.get('i')))) ]          # ('energy', 'reduced') - its own width
                        t['w'] = round(fitz.get_text_length(core_, fn_, t.get('s', 11)), 2)
                out2_.append(t)
            out_ = out2_
            return dict(u, text=out_) if out_ != u['text'] else u
        units = [_ungl_code(u) for u in units]

    qn = str(int(q['id'].rsplit('_q', 1)[1]))
    # 2002-2008 mark schemes (rules 16): codes in their own column (x ~0.8 of the width) and a running part total
    # ('6', '[8]', underlined) to the right of / under them; practical lists end with 'TOTAL 15'.
    pre09 = int(q['id'].split('_')[1][:4]) < 2013     # the old printed layouts (rule 16) run to 2012 (2009-2010 checked in batch 3)
    CODE = re.compile(r'^(\([ABCM]\d{1,2}\)|[ABCM]\d{1,2}),?$')
    br_r = sorted(t['x'] + t['w'] for u in units for t in u['text'] if re.fullmatch(r'\[[ABCM]\d{1,2}\]', t['t'])) if pre09 else []
    br_r = br_r[len(br_r) // 2] if br_r else None   # right edge of '[B1]' codes: a '[1]' there is a mark, not a part total (round 25)
    if pre09:                                     # 2008: codes printed '[B1]'
        units = [dict(u, text=[dict(t, t=t['t'][1:-1], w=round(6.73 * (len(t['t']) - 2), 2))
                               if re.fullmatch(r'\[[ABCM]\d{1,2}\]', t['t']) else t for t in u['text']]) for u in units]
    code_xs = [t['x'] / u['w'] for u in units for t in u['text'] if CODE.match(t['t']) and t['x'] > 0.5 * u['w']
               and not (MP.ALEVEL and t.get('nomark'))] if pre09 else []     # (A7: '(B1)' inside a bracketed note is text)
    if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2009 and q['id'].split('_')[2].lstrip('0')[0] in '35':
        code_xs = []                              # (A6 638) papers 3 / 5 mark with '[n]': 'B1' / 'A2' in a limitations or analysis
        #                                           table (2009 MJ 32 q2, 2008 MJ 05 q1) made a codes column - every word right of
        #                                           it dropped as a side note, the '[1]' marks lost
    mk_x = (min(code_xs) - 0.01) if code_xs else 0.82          # left edge of the marks column, as a share of the width
    code_med = sorted(code_xs)[len(code_xs) // 2] if code_xs else 1.0
    JOINED = re.compile(r'^\(?[ABCM]\d{1,2}(\+[ABCM]\d{1,2})+\)?$|^[ABCM]\d[×x]\d$')   # 'B1+B1', 'B1×3'    # 'B1+B1' printed beside a brace (2004 MJ 02 q7)
    tot_x = None                                  # no codes, plain marks '1' + a part-total column right of them (2004 ON 03)
    al06_ = MP.ALEVEL and int(q['id'].split('_')[1][:4]) < 2007 and q['id'].split('_')[2].lstrip('0')[:1] in ('2', '4', '6')
    if pre09 and not code_xs:
        nx = sorted({round(t['x'] / u['w'], 2) for u in units for t in u['text']
                     if (re.fullmatch(r'\(?\d{1,2}\)?' if not (MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016)
                                      else r'\[\d{1,2}\]', t['t']) or (al06_ and re.fullmatch(r'\[\d{1,2}\]', t['t'])))
                     and t['x'] > 0.72 * u['w']   # (9702 A5a: marks are '[n]';
                     #                                     'scores 4 marks' / 'at least 4 points' in the text made a 'total column')
                     and not (MP.ALEVEL and t.get('nomark'))   # (9702 480) '(1 mark)' notes are no marks column
                     and not (MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and any(
                         o is not t and abs(o['y'] - t['y']) < 2.5 and o['x'] > t['x'] + t['w'] for o in u['text']))})
        #   (A5b 613, 2010 ON 31 '(ii) Improvements [4] | Do not credit': the head's '[4]' made a 'total column' and every
        #    '[1]' right of it a part total - all 12 marks lost; a mark is the last thing on its line)
        if nx and nx[-1] - nx[0] > 0.04 and MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2009 and sum(
                1 for u in units for t in u['text'] if re.fullmatch(r'\[\d{1,2}\]', t['t']) and t['x'] < (nx[-1] - 0.02) * u['w']
                and t['x'] > 0.72 * u['w']) < 2:
            nx = [nx[-1]]                          # (A6 636, 2007 MJ 32 2(d)(ii)) ONE '[4]' printed 15 pt left of the '[1]'s
            #                                        is no marks column: the '[1]'s were taken for part totals (4 of 20 marks)
        if nx and nx[-1] - nx[0] > (0.035 if al06_ else 0.04):   # (A7 2004 ON 04: '1' column + '[2]' part totals 0.04 apart)
            mk_x, tot_x = nx[0] - 0.01, nx[-1] - 0.02

    def in_marks(t, u):
        if t.get('nomark'):
            return False
        if al06_ and re.fullmatch(r'\d{1,2}', t['t']) and any(   # (A7 2004 ON 04 '= 3 mJ', '24 x 3 600'): a number with
                o is not t and abs(o['y'] - t['y']) < 2.5 and 0 <= o['x'] - (t['x'] + t['w']) <= 8 for o in u['text']):
            return False                          # a word right after it is text, never a mark
        if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and re.fullmatch(r'\d{1,2}', t['t']) and any(
                o is not t and abs(o['y'] - t['y']) < 2.5 and 0 <= t['x'] - (o['x'] + o['w']) <= 7 and re.search(r'[A-Za-z]', o['t'])
                and not re.fullmatch(r'[A-Z]\d{0,2}|max\.?|marks?', o['t']) for o in u['text']):
            return False                          # (539) '(at least 5' at a line end: a word right before it, not a mark
        if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and re.fullmatch(r'\d{1,2}', t['t']) and any(
                (bf_ := MP._bbox(sp_)) and bf_[3] - bf_[1] < 1.6 and bf_[2] - bf_[0] > 4 and bf_[0] - 1 < t['x'] + t['w'] / 2 < bf_[2] + 1
                and 0 < t['y'] - 0.7 * t.get('s', 11) - bf_[1] < 6 for l in u['lines'] for sp_ in (re.findall(r'M[^M]+', l['d']) or [l['d']])):
            return False                          # (A5b 620, 2011 MJ 52 A2 'v = ... x sqrt(g/2)') a denominator under its bar
        if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and re.fullmatch(r'\d{1,2}\)[.,;]?', t['t']):
            return False                          # (A5b 609, 2010 MJ 34 '(minimum 5) must be' near the right edge): '5)' is text
        if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2014 and re.fullmatch(r'\d{1,2}', t['t']) and any(
                o is not t and abs(o['y'] - t['y']) < 2.5 and 0 <= o['x'] - (t['x'] + t['w']) <= 8
                and not re.fullmatch(r'[\[(]?\d{1,2}[\])]?|[ABCM]\d{1,2}|max\.?|marks?', o['t']) for o in u['text']):
            return False                          # (A5a, 'n + 1/I / A-1' at the line end) a mark is the last thing on its line
        if (MP.CHEM or (MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016)) and t.get('s', 11) < 9 and any(
                o is not t and o.get('s', 11) >= 9 and abs(o['y'] - t['y']) < (6.5 if MP.ALEVEL else 5) and -1 <= t['x'] - (o['x'] + o['w']) <= 2
                for o in u['text']):                  # (9702 2010-16 too, 536: the '2' of 'k = pi2 x 10^2c' at the line end;
            #                                           A5a: 'A-1' raised 5 pt at the line end was a mark)
            return False                          # chemistry: the subscript of 'V2O5' at the line end (2005 MJ 03 4(c)(i), 294)
        if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and t.get('s', 11) < 9 and any(
                o is not t and o.get('s', 11) < 9 and abs(o['y'] - t['y']) < 1.5 and -0.5 <= t['x'] - (o['x'] + o['w']) <= 1.5
                and o['t'] in ('–', '-', '−') for o in u['text']):
            return False                          # (A5a 595, 2014 MJ 33 '(A–1)' superscript '–' + '1' split: the 1 was a mark)
        if MP.CHEM and re.fullmatch(r'\(?\d{1,2}\)?,?', t['t']) and t['x'] > mk_x * u['w'] and (
                any(o is not t and abs(o['y'] - t['y']) < 3 and 0 <= t['x'] - (o['x'] + o['w']) <= 7 and o['x'] < t['x']
                    and not re.fullmatch(r'[\[(]?\d{1,2}[\])]?|max\.?', o['t'].strip()) for o in u['text']) or
                any(o is not t and o.get('s', 11) < 9 and -1 <= o['x'] - (t['x'] + t['w']) <= 2 and abs(o['y'] - t['y']) < 6
                    for o in u['text'])):
            return False                          # chemistry: '... 6, 7' / '9th' / 'rate of reaction (1)' at a line end: words (434)
        if (MP.CHEM or (MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and not (
                re.fullmatch(r'\d{1,2}', t['t']) and not any(o is not t and abs(o['y'] - t['y']) < 2.5 and (
                    0 <= t['x'] - (o['x'] + o['w']) <= 8 or 0 <= o['x'] - (t['x'] + t['w']) <= 8) for o in u['text'])))) and any((lambda b_: b_ is not None and b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 8 and b_[0] > t['x'] + t['w']
                            and b_[1] - 2 <= t['y'] <= b_[3] + 2)(MP._bbox(l['d'])) for l in u['lines']):
            return False                          # chemistry: inside a ruled table (a column rule to its right): a cell, never a mark (r60)
            #                                         (9702 2010-2016 too: '+' of 'y = mx + c' in the planning table, A4 517)
        if MP.CHEM and re.fullmatch(r'\d{1,2}', t['t']) and int(q['id'].split('_')[1][:4]) < 2005 and sum(
                1 for o in u['text'] if o is not t and abs(o['y'] - t['y']) < 2.5 and o['x'] < t['x'] and re.fullmatch(r'\d+(?:\.\d+)?', o['t'])) >= 4:
            return False                          # (C8) the last values of a row of numbers ('Time/Min 0 0.5 1 ... 4 4.5 5', 2004 MJ 06 q4)
        if (MP.CHEM or (MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016)) and t['t'] == '+' and not any(
                o is not t and abs(o['y'] - t['y']) < 3 and CODE.match(o['t']) for o in u['text']):   # (9702 r70: 'y = mx + c')
            return False                          # chemistry: 'Na+ + e -> Na': the '+' between terms (C5 r60)
        if pre09 and JOINED.match(t['t']) and t['x'] > 0.5 * u['w']:
            return True
        if MP.CHEM and t['t'] == 'or' and t['x'] > mk_x * u['w'] and all(any(
                o is not t and abs(o['y'] - t['y']) < 3 and re.fullmatch(r'\[\d{1,2}\]', o['t']) and 0 <= sg_ * (o['x'] - t['x']) <= 25
                for o in u['text']) for sg_ in (-1, 1)):
            return True                           # chemistry: '[2] or [0]' (2010 MJ 32 7(b)(ii)): not '2 0' (C6)
        return t['x'] > mk_x * u['w'] and (MARKISH(t['t']) or bool(code_xs and CODE.match(t['t'])))

    def side_note(t, u):                          # right of the codes: the part maximum 'M2' and notes 'mark along- side diagram'
        return bool(code_xs) and t['x'] > (code_med + 0.04) * u['w'] and not re.fullmatch(r'[\[(]?\d{1,2}[\])]?', t['t']) \
            and not (MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and CODE.match(t['t']))
        #   (A5b 625, 2011 MJ 42 q11: (a)'s '(M1)' codes at 0.71 of the width, (b)'s 'B1' at 0.86 - a code is never a note)

    ctot_x = None                                 # (C8) chemistry 2004 practicals: a '1' per line and the part total '[3]'
    if MP.CHEM and pre09 and not code_xs and int(q['id'].split('_')[1][:4]) < 2005:   # in a column right of them (2004 MJ 05/06)
        bx_ = [t['x'] / u['w'] for u in units for t in u['text'] if re.fullmatch(r'\[\d{1,2}\]', t['t']) and t['x'] > 0.72 * u['w']]
        nx_ = [t['x'] / u['w'] for u in units for t in u['text'] if re.fullmatch(r'\d{1,2}', t['t']) and t['x'] > 0.72 * u['w']
               and not any(o is not t and abs(o['y'] - t['y']) < 2.5 and o['x'] > t['x'] and not re.fullmatch(r'\[\d{1,2}\]', o['t'])
                           for o in u['text'])
               and not any(o is not t and abs(o['y'] - t['y']) < 2.5 and 0 <= t['x'] - (o['x'] + o['w']) < 25 for o in u['text'])]
        md_ = sorted(nx_)[len(nx_) // 2] if nx_ else None     # a COLUMN of lone '1's (>= 3, one x) left of the '[n]' column
        if bx_ and len(nx_) >= 3 and sum(1 for v in nx_ if abs(v - md_) < 0.015) >= 3 and md_ < min(bx_) - 0.03:
            ctot_x = min(bx_) - 0.01

    def part_total(t, u):                         # pre-2009 with codes: a bare number in the marks area is the part total
        if MP.ALEVEL and t.get('nomark'):         # (A7, 2004 MJ 06 q4 '... (B1) – max 4)': the '4)' is the note's)
            return False
        if ctot_x is not None:
            return t['x'] > ctot_x * u['w'] and bool(re.fullmatch(r'\[\d{1,2}\]', t['t']))
        if MP.CHEM and not code_xs:               # chemistry 2005 prints no codes: '[1]' per line is a mark (295)
            return False
        if br_r is not None and re.fullmatch(r'\[\d{1,2}\]', t['t']) and abs(t['x'] + t['w'] - br_r) < 3:
            return False
        if tot_x is not None:
            return t['x'] > tot_x * u['w'] and bool(re.fullmatch(r'[\[(]?\d{1,2}[\])]?', t['t']))
        return bool(code_xs) and t['x'] > mk_x * u['w'] and bool(re.fullmatch(r'[\[(]?\d{1,2}[\])]?', t['t']))
    if pre09:
        # a note printed far right in the answer column ('(ecf NO)', '(too different, wtte)'): moved up beside its line, so
        # it does not wrap onto a line of its own (Dhruv round 25); short bars under it (underlines) move with it
        units = [dict(u, text=[dict(t) for t in u['text']], lines=list(u['lines'])) for u in units]
        for u in units:
            for t in u['text']:                   # '[M2]' beside a brace: at most 2 marks for the lines it groups (round 25)
                mm_ = re.fullmatch(r'\[?M(\d)\]?', t['t'])
                if mm_ and side_note(t, u):
                    row_ = [o for o in u['text'] if abs(o['y'] - t['y']) < 2 and o is not t and not in_marks(o, u) and o['x'] < mk_x * u['w']]
                    if row_:
                        t['t'] = f'(max {mm_.group(1)})'; t['w'] = round(5.5 * len(t['t']), 2); t['b'] = 0
                        t['x'] = round(max(o['x'] + o['w'] for o in row_) + 12, 2)
            big_ = sorted((t for t in u['text'] if t.get('s', 11) >= 9 and not in_marks(t, u) and not part_total(t, u)
                           and not side_note(t, u)), key=lambda t: (round(t['y']), t['x']))
            lines_ = []
            for t in big_:
                if lines_ and abs(lines_[-1][0]['y'] - t['y']) < 2:
                    lines_[-1].append(t)
                else:
                    lines_.append([t])
            ox_ = {id(t): (t['x'], t['w']) for t in u['text']} if (MP.CHEM and int(q['id'].split('_')[1][:4]) < 2005) else None
            gx_ = (lambda t: ox_.get(id(t), (t['x'], t['w']))) if ox_ is not None else (lambda t: (t['x'], t['w']))
            #   (C8 round 63) columns are matched on the PRINTED positions: closing one line's gap first moved '2nd' and
            #   then 16.3 no longer lined up with it (2003 MJ 05 2(f))
            for lw_ in lines_:
                lw_.sort(key=lambda t: t['x'])
                if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and (MP.ALEV16_KIND == 'P' or sum(
                        1 for a_, b_ in zip(lw_, lw_[1:]) if b_['x'] - (a_['x'] + a_['w']) > 25) >= 2):
                    continue                      # (A5b 621, 2011 MJ 52 A1 'q2 against p | q against sqrt p | ...') a line
                    #                               printed in columns: no note gap (the fill reflow lays the columns)
                for a_, b_ in zip(lw_, lw_[1:]):
                    gap_ = b_['x'] - (a_['x'] + a_['w'])
                    if gap_ <= 40 or a_['x'] < 0.12 * u['w']:
                        continue
                    al1012_ = MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016   # (9702 A5a: 2012 is 'pre09')
                    if ((MP.CHEM and int(q['id'].split('_')[1][:4]) < 2009) or al1012_) and any(
                            (bv_ := MP._bbox(l['d'])) and bv_[2] - bv_[0] < 1.6 and bv_[3] - bv_[1] > 8
                            and a_['x'] + a_['w'] <= bv_[0] <= b_['x'] and bv_[1] - 2 <= b_['y'] <= bv_[3] + 10 for l in u['lines']):
                        continue                  # (C7 457) cells of a ruled table: a column rule between them, no note
                    if al1012_ and any((bh_ := MP._bbox(sp_)) and bh_[3] - bh_[1] < 1.6 and bh_[2] - bh_[0] > 4
                                       and -13 <= (bh_[1] + bh_[3]) / 2 - b_['y'] <= 13 and bh_[0] < b_['x'] + b_['w'] + 2
                                       and a_['x'] + a_['w'] - 2 < bh_[2] for l in u['lines']
                                       for sp_ in (re.findall(r'M[^M]+', l['d']) or [l['d']])):   # (A5b 614: bars in one path)
                        continue                  # (A5a 575) 2012 is 'pre09': the gap between two numerators / denominators
                        #                           of a formula ('Δm/m x100 + 2 x ΔA/A') is no note gap - a fraction bar
                        #                           over / under the word or the gap: the line is a formula, laid as printed
                    eff_ = a_['x'] + a_['w']
                    if al1012_:                   # (A5b 606) the line's sub / superscripts right after the word count as its ink
                        for t in sorted((t for t in u['text'] if t.get('s', 11) < 9 and -6 <= t['y'] - b_['y'] <= 8
                                         and eff_ - 1 <= t['x'] < b_['x']), key=lambda t: t['x']):
                            if t['x'] - eff_ <= 8:   # ('t longer tube < t shorter tube', 2010 MJ 31-35: '<' was pulled over
                                eff_ = max(eff_, t['x'] + t['w'])   # them; '10^5 m s^-1   (allow ...)' is still a note gap)
                        if b_['x'] - eff_ <= 40:
                            continue
                        gap_ = b_['x'] - eff_
                    if MP.CHEM and int(q['id'].split('_')[1][:4]) < 2009 and sum(
                            1 for lw2_ in lines_ if lw2_ is not lw_ and any(abs(gx_(o)[0] - gx_(b_)[0]) < 3 or abs(
                                gx_(o)[0] + gx_(o)[1] - gx_(b_)[0] - gx_(b_)[1]) < 3 or abs(gx_(o)[0] + gx_(o)[1] / 2 - gx_(b_)[0] - gx_(b_)[1] / 2) < 4
                                for o in lw2_)) >= (1 if ox_ is not None else 2):
                        continue                  # (C7 457) a column of an unruled table ('liquid | colour | pH', 2007 ON 05 2(a))
                    d_ = gap_ - 8.0; x0_ = b_['x'] - 0.5; ly_ = b_['y']
                    xr_ = min([bv_[0] for l in u['lines'] if (bv_ := MP._bbox(l['d'])) and bv_[2] - bv_[0] < 1.6
                               and bv_[3] - bv_[1] > 8 and bv_[0] > b_['x'] and bv_[1] - 2 <= ly_ <= bv_[3] + 10] or [1e9]) \
                        if al1012_ else 1e9       # (r76 open, 2009 ON 33 2(h)) a head '... limitation.   [4] | Improvements.':
                    #                               the close stops at the column rule - the next cell's words stay in their cell
                    for t in u['text']:
                        if x0_ <= t['x'] < xr_ and ly_ - 8 <= t['y'] <= ly_ + 4 and not in_marks(t, u) and not part_total(t, u):
                            t['x'] = round(t['x'] - d_, 2)
                    for k_, l in enumerate(u['lines']):
                        bb_ = MP._bbox(l['d'])
                        if bb_ and bb_[0] >= x0_ - 1 and bb_[2] < xr_ and ly_ - 8 <= bb_[1] <= ly_ + 5 and bb_[3] - bb_[1] < 2 and bb_[2] < mk_x * u['w']:
                            u['lines'][k_] = {**l, 'd': _map_path(l['d'], lambda x, d_=d_: x - d_, lambda y: y)}
                    break                         # (one gap per line)
    # a brace running from one printed part into the next ('(d)(i) ... } both B1 (ii)', 2014 ON 21 q10): one unit, so one row
    def tall_braces(u):
        out_ = []
        for l in u['lines']:
            pts_ = [float(x_) for x_ in MP.NUM.findall(l['d'])]
            if len(pts_) >= 4:
                b_ = (min(pts_[0::2]), min(pts_[1::2]), max(pts_[0::2]), max(pts_[1::2]))
                if b_[2] - b_[0] < 14 and b_[0] > 0.1 * u['w']:
                    out_.append(b_)
        return out_
    merged = []
    for u in units:
        prev = merged[-1] if merged else None
        if (prev is not None and prev['src']['page'] == u['src']['page'] and abs(prev['src']['box'][3] - u['src']['box'][1]) < 1
                and abs(prev['src']['box'][0] - u['src']['box'][0]) < 1
                and any(b_[3] - b_[1] > 20 and b_[3] >= prev['h'] - 2 for b_ in tall_braces(prev))
                and any(b_[1] <= 2 for b_ in tall_braces(u))):
            dy_ = prev['h']
            m_ = dict(prev); m_['h'] = round(prev['h'] + u['h'], 2)
            m_['src'] = dict(prev['src'], box=[prev['src']['box'][0], prev['src']['box'][1], prev['src']['box'][2], u['src']['box'][3]])
            m_['text'] = prev['text'] + [dict(t, y=t['y'] + dy_) for t in u['text']]
            m_['lines'] = prev['lines'] + [{**l, 'd': _map_path(l['d'], lambda x: x, lambda y, dy_=dy_: y + dy_)} for l in u['lines']]
            for k_ in ('figs', 'images', 'glyphs'):
                if prev.get(k_) or u.get(k_):
                    m_[k_] = list(prev.get(k_) or []) + [dict(f, y=f['y'] + dy_) for f in u.get(k_) or []]
            merged[-1] = m_
        else:
            merged.append(u)
    units = merged
    state = {'l': None, 'r': None}
    MAPQ = (MS_MAP.get(q['id']) or _AUTO_MAP.get(q['id'])) if (pre09 or _R('ms_map_all')) else None   # Dhruv round 24: rows assigned to the paper's parts by reading them
    if MAPQ is not None:                             # '@original': Cambridge's own grouping kept on purpose (round 26)
        MAPQ = [e for e in MAPQ if not e[0].startswith('@')]
    map_i = [0]
    map_used = set()
    norm = lambda x: re.sub(r'\s+', ' ', x).strip()
    rows = []
    used = set()
    qparts = {p.get('path') for p in q.get('parts', [])}
    # (r72) Dhruv: 'use the whole cell width, not the printed line breaks' - 9702 2010-2016 papers 3 / 5: a printed line that
    # was full (its next word did not fit in the printed column) continues on the line above in our wider cell. The printed
    # column's right edge: a planning table column ('_cr', set by _alev16_flatten), else the text's right edge in the question
    al35_ = MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and q['id'].split('_')[2].lstrip('0')[0] in '35'
    al_rgap_ = None
    if al35_:
        rg_ = [u_['w'] - (t['x'] + t['w']) for u_ in units for t in u_['text'] if t.get('s', 11) >= 9 and '_cr' not in t
               and not in_marks(t, u_) and t['x'] > 0.1 * u_['w'] and t['x'] + t['w'] < 0.97 * u_['w']
               and len({round(b_[0]) for l in u_['lines'] if (b_ := MP._bbox(l['d'])) and b_[2] - b_[0] < 1.6
                        and b_[3] - b_[1] > 8}) < 3]          # (a ruled table's cells: not the text column)
        al_rgap_ = min(rg_) if rg_ else None
    for u in units:
        ws = [t for t in u['text'] if t.get('s', 10) >= 5]
        if pre09:
            ws = [dict(t) for t in ws]
            for t in sorted(ws, key=lambda t: t['x']):    # 'B1 x 4' printed as three words: one 'B1×4' (2005 MJ 02 q7)
                if CODE.match(t['t']):
                    xs_ = [o for o in ws if abs(o['y'] - t['y']) < 2.5 and 0 < o['x'] - t['x'] < 30 and o['t'] in ('x', '×')]
                    ns_ = [o for o in ws if xs_ and abs(o['y'] - t['y']) < 2.5 and 0 < o['x'] - xs_[0]['x'] < 15 and o['t'].isdigit()]
                    if xs_ and ns_:
                        t['t'] = t['t'] + '×' + ns_[0]['t']; t['w'] = round(6.73 * len(t['t']), 2)
                        xs_[0]['t'] = ns_[0]['t'] = ''
            gone_ = set()
            for pre_, lab_ in MS_SPLIT.get(q['id'], []):  # '(b) & (c)': the (c) is split off below (MS_SPLIT)
                let_ = re.findall(r'\(([a-h])\)', lab_)
                for t in ws:
                    if t['t'] == '&':
                        gone_.add(id(t))
                        gone_ |= {id(o) for o in ws if let_ and o['t'] == f'({let_[-1]})' and abs(o['y'] - t['y']) < 2.5}
            ws = [t for t in ws if t['t'] and id(t) not in gone_]
        # the printed total '[Total: 5]'
        drop = set()
        for t in ws:
            if re.fullmatch(r'\[?Total:?', t['t']) or (pre09 and re.fullmatch(r'\[?(TOTAL|total):?', t['t'])) or (
                    MP.CHEM and re.fullmatch(r'\[Total:\d+\]?', t['t'])):   # one token '[Total:9]' (2015 FM 32 FPDF copy, 424)
                if MP.CHEM:                       # chemistry 2005: 'N.B. a total of [3] not [2]' is a note, not the total (296)
                    nxt = min((o for o in ws if abs(o['y'] - t['y']) < 2.5 and o['x'] > t['x']), key=lambda o: o['x'], default=None)
                    if nxt is not None and nxt['t'].lower() == 'of':
                        continue
                    if any(abs(o['y'] - t['y']) < 2.5 and o['x'] > t['x'] and re.search(r'[a-z]{2}', o['t'])
                           and o['t'].lower() not in ('marks', 'mark') for o in ws):
                        continue                  # (C6) '(when total volume is same in all ...) [2]': words, not the total
                if MP.ALEVEL and t['t'] == 'total' and any(abs(o['y'] - t['y']) < 2.5 and o['x'] < t['x'] and re.search(r'[a-z]{2}', o['t'])
                                                          for o in ws):
                    continue                      # (9702 478) '... put a ringed total [4]': a word in the sentence, its mark stays
                if MP.ALEVEL and t['t'] in ('Total', 'total'):   # (9702 A2) '... plotted.  Total length of bar must ...': a sentence word
                    #   (A6 r76 654, 2009 ON 22 6(a) 'total resistance in series = 2R': 'total' and the '2' had been dropped)
                    nx_ = min((o for o in ws if abs(o['y'] - t['y']) < 2.5 and o['x'] > t['x']), key=lambda o: o['x'], default=None)
                    if nx_ is not None and re.fullmatch(r'[a-z]{2,}[a-z.,;]*', nx_['t']):
                        continue
                drop.add(id(t))
                for o in ws:
                    if abs(o['y'] - t['y']) < 2.5 and o['x'] > t['x'] and re.fullmatch(r'[\d\]\[:]+' if not MP.CHEM else r'[\d\]\[:=]+', o['t']):
                        drop.add(id(o))
        if pre09 and MP.CHEM and int(q['id'].split('_')[1][:4]) < 2009:   # (C7 457) '[Sub total = 18]', 'sub total [22]',
            for y_ in sorted({round(t['y']) for t in ws}):       # '[Total for paper: 40]', 'Total for paper = 60' on a line of their own
                line_ = [t for t in ws if abs(t['y'] - y_) < 2.5]
                txt_ = ' '.join(t['t'] for t in sorted(line_, key=lambda t: t['x']))
                if line_ and (re.fullmatch(r'\[?\s*(?:sub\s*|grand\s+)?total(?:\s+for\s+paper)?\s*[:=]?\s*\[?\s*\d{0,3}\s*\]?\s*\]?', txt_, re.I)
                              and re.search(r'sub|paper|grand', txt_, re.I)
                              or re.fullmatch(r'\[?\s*(?:for\s+paper\s*)?\d{1,2}(?:\s*\+\s*\d{1,2}){2,}(?:\s*=\s*\d{0,3})?\s*\]?', txt_, re.I)
                              or (re.fullmatch(r'=\s*\d{1,3}\s*\]', txt_) and any(id(o) in drop and 0 < y_ - o['y'] < 16 for o in ws))
                              or (int(q['id'].split('_')[1][:4]) < 2005 and (
                                  re.fullmatch(r'total\s+for\s+paper\s*=\s*(?:\[\d{1,2}\]\s*\+?\s*)+=\s*\[?\d{1,3}\]?', txt_, re.I)
                                  or re.fullmatch(r'\[?\s*question(?:\s+total\s*[:=]?\s*\d{0,3}\s*\]?)?', txt_, re.I)
                                  or re.fullmatch(r'total\s+marks\s+for\s+paper\s*\d{0,3}', txt_, re.I)))
                              or (int(q['id'].split('_')[1][:4]) < 2005 and re.fullmatch(r'\d{2,3}', txt_) and any(id(o) in drop and 0 < y_ - o['y'] < 16 and abs(o['x'] - line_[0]['x']) < 80
                                                                       and o['t'].lower() == 'paper' for o in ws))):
                    #   (C8: 'TOTAL for PAPER = [11] + [14] + ... = [80]' 2004 MJ 03; '[Question' + 'total: 22]' 2003 MJ 05)
                    #   (also the paper's sum '[6+6+9+9+11+13+11+15 = 80]' under the last question, 2006 ON 03 q8)
                    drop |= {id(t) for t in line_}
        ws = [t for t in ws if id(t) not in drop and not part_total(t, u) and not (pre09 and side_note(t, u))]
        if pre09:
            qx_ = 0.15 if (MP.CHEM and int(q['id'].split('_')[1][:4]) < 2005) else 0.1   # (C8) 2004 MJ 03: '1.' at x 90
            ws = [t for t in ws if not (t['t'] == qn + '.' and t['x'] < qx_ * u['w'] and not (
                MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and any(   # (A6 649, 2009 ON 51 / 52 'D ... 1. Detail
                    o['t'] in (str(int(qn) + 1) + '.', str(int(qn) - 1) + '.') and abs(o['x'] - t['x']) < 2 and 0 < abs(o['y'] - t['y']) < 60 for o in ws)))]
            #                                     on measuring ...': item 1. (with a 2. under it) is no question number
            HEAD = {'QU.', 'QUESTION', 'MARK', 'MARKS', 'SCHEME', 'TARGET', 'GRADE', 'QU', 'NO.'}
            for y_ in {round(t['y']) for t in ws}:      # the column heads repeated at a page top ('QU. SCHEME MARK')
                line_ = [t for t in ws if abs(t['y'] - y_) < 2.5]
                if line_ and all(t['t'] in HEAD for t in line_):
                    ws = [t for t in ws if t not in line_]   # '1.' heading of a practical question
                elif MP.CHEM and len(line_) == 2 and sorted(t['t'] for t in line_)[1] == 'Question' and \
                        sorted(t['t'] for t in line_)[0].isdigit():
                    ws = [t for t in ws if t not in line_]   # 'Question 2' heading (2005 ON 03, C7 457)
        if not ws:
            continue
        ws = [t for t in ws if t['t'].strip()]          # pieces blanked by the merges above
        if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016:   # (541) a 2.8pt-wide '=' in its own font next to
            ws = [t for t in ws if not (t['t'] == '=' and t['w'] < 0.35 * t.get('s', 11))]   # '<=': a spacer, not '='
        # lines by baseline; small raised/lowered pieces (cm³, ½mv², ¹³¹₅₄Xe) join the nearest normal line
        anch = sorted({round(t['y']) for t in ws if t.get('s', 11) >= 9})
        def key(t):
            y = round(t['y'])
            if t.get('s', 11) >= 9 or not anch:
                return y
            return min(anch, key=lambda a: abs(a - t['y'])) if min(abs(a - t['y']) for a in anch) <= 7 else y
        lines = collections.OrderedDict()
        for t in sorted(ws, key=lambda t: (key(t), t['x'])):
            lines.setdefault(key(t), []).append(t)
        lines = collections.OrderedDict(sorted(lines.items()))
        if pre09:                                 # '(a)' '–' '(d)' printed as three words: one token
            for lw_ in [ws]:
                srt = sorted(lw_, key=lambda t: (round(t['y']), t['x']))
                for i_ in range(len(srt) - 2):
                    a_, b_, c_ = srt[i_:i_ + 3]
                    if (re.fullmatch(r'\([a-h]\)', a_['t']) and b_['t'] in ('–', '-') and re.fullmatch(r'\([a-h]\)', c_['t'])
                            and abs(a_['y'] - c_['y']) < 2.5 and c_['x'] - a_['x'] < 40):
                        a_['t'] = a_['t'] + '–' + c_['t']; a_['w'] = round(c_['x'] + c_['w'] - a_['x'], 2)
                        b_['t'] = c_['t'] = ''
                ws = [t for t in ws if t['t']]
                lines = collections.OrderedDict((k_, [t for t in v_ if t['t']]) for k_, v_ in lines.items())
                lines = collections.OrderedDict((k_, v_) for k_, v_ in lines.items() if v_)
        if al35_ and len(lines) > 2:                  # (A5b 615, 2010 ON 34 1(d)(iii) '(Graph) Axes -') a side heading printed
            st_ = sorted(min(t['x'] for t in lw_ if not in_marks(t, u)) for lw_ in lines.values()   # in the label column: it
                         if any(not in_marks(t, u) for t in lw_))                                    # starts its line at the
            med_ = st_[len(st_) // 2] if st_ else None                                               # answer's left edge (it
            for lw_ in lines.values():                                                               # set the whole unit's
                bd_ = sorted([t for t in lw_ if not in_marks(t, u)], key=lambda t: t['x'])           # indent: all text moved
                if med_ and len(bd_) > 1 and re.fullmatch(r'\([A-Z][a-z]{2,}\)', bd_[0]['t']) and bd_[0]['x'] < med_ - 20 \
                        and abs(bd_[1]['x'] - med_) < 4:                                              # right by 55 pt)
                    d_ = round(med_ + bd_[0]['w'] + 3.1 - bd_[1]['x'], 2)
                    bd_[0]['x'] = med_
                    for t in bd_[1:] + [t for t in lw_ if in_marks(t, u) and False]:
                        t['x'] = round(t['x'] + d_, 2)
        cand = lambda t: ((LABEL_RE.match(t['t']) or COMBO_RE.match(t['t']) or (pre09 and (NUMLAB_RE.match(t['t']) or RANGE_RE.match(t['t']))))
                          and t['x'] < 0.3 * u['w']
                          and (not t['t'].isdigit() or t['t'] == qn)    # an answer '92' is not a label (2013 MJ 23 q12)
                          and not (t['t'].isdigit() and MP.CHEM and int(q['id'].split('_')[1][:4]) < 2005 and t['x'] > 0.12 * u['w']))
        #   (C8: '2 (HCl)' in the answer column of question 2 is the answer's coefficient, 2003 MJ 02 2(d)(i))
        plain = [t for lw in lines.values() for t in lw if not cand(t) and not in_marks(t, u)]
        indent = min([t['x'] for t in plain] + [u['w']])
        first_lw_ = next(iter(lines.values()), None) if (MP.CHEM and int(q['id'].split('_')[1][:4]) < 2009) else None
        pre05_ = MP.CHEM and int(q['id'].split('_')[1][:4]) < 2005
        def lead_labels(lw):                          # 'n', '(a)', '(i)' at the start of a line: bold, or left of the answer text
            out_ = []                                 # (2013 MJ 51: labels printed in a plain font)
            indent_ = indent
            if lw is first_lw_ and lw and cand(lw[0]) and not (lw[0].get('b') or lw[0]['x'] + lw[0]['w'] <= indent + 1):
                indent_ = max(indent, max(t['x'] + t['w'] for t in lw if cand(t)) + 1)                      # (C7 457) the unit's own label on its first line, even when a line below
            #                                           starts further left ('Experiments 4 and 5' under '(iii)', 2006 ON 05 q1)
            for t in lw:
                if t.get('_nl'):
                    break                             # (A5a 578) a part reference inside a flattened planning answer
                if MP.ALEVEL and t['t'] == '(i)' and any(o['t'] in ('Limitations', 'Problems') and abs(o['y'] - t['y']) < 2.5
                                                         and 0 < o['x'] - (t['x'] + t['w']) < 16 for o in lw):
                    break                             # (9702 A4, 518) '(i) Limitations' heads the practical table: text, not a label
                if MP.CHEM and re.fullmatch(r'\d{1,2}', t['t']) and any(o is not t and o.get('s', 11) < 9 and re.fullmatch(r'st|nd|rd|th', o['t'])
                                                                    and -1 <= o['x'] - (t['x'] + t['w']) <= 2 for o in lw):
                    break                             # chemistry: '3rd box down ticked' - an ordinal, not the label 3 (C6)
                if MP.ALEVEL and out_ == [] and cand(t) and re.fullmatch(r'\([a-hj-p]\)', t['t']) and any(
                        o['t'] in ('Limitations', 'Problems') and abs(o['y'] - t['y']) < 2.5 and 0 < o['x'] - t['x'] < 70 for o in lw):
                    out_.append(t)                    # (r70, 2016 MJ 32) '(g) | (i) Limitations': the letter heads the table row
                    continue
                if cand(t) and (t.get('b') or t['x'] + t['w'] <= indent_ + 1 or (out_ == [] and t['x'] < indent_ - 8 and COMBO_RE.match(t['t']))
                                or (pre05_ and out_ and re.fullmatch(r'\((?:i|ii|iii|iv|v|vi|vii)\)', t['t']) and re.fullmatch(r'\([a-h]\)', out_[-1]['t'])
                                    and t['x'] - (out_[-1]['x'] + out_[-1]['w']) < 40)):
                    out_.append(t)                    # (C8) '(b) (i) Cu2+ ...' with its '(i)' at the answer indent (2004 MJ 03 q5)
                else:
                    break
            return out_
        all_labs = {id(t) for lw in lines.values() for t in lead_labels(lw)}
        body = [t for t in ws if id(t) not in all_labs and not in_marks(t, u)]
        ax0 = min([t['x'] for t in body]) if body else 56.0
        # split the unit at lines that start with a part label
        segs = []
        pieces_ = []
        alev16_ = MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016   # (517) 9702 portrait: straight rules are table lines
        roots_ = []
        if alev16_:                                   # (A5a 576, 2012 MJ 52 2(a) '1/2 sqrt(T/mu)') a root sign drawn as straight
            for l in u['lines']:                      # strokes ending in its bar over the radicand is no brace: it and the
                pts_ = [float(x_) for x_ in MP.NUM.findall(l['d'])]   # strokes touching it stay a drawing
                if not re.search(r'[CcQqSsHhVvZz]', l['d']) and len(pts_) >= 6 and abs(pts_[-1] - pts_[-3]) < 0.3 \
                        and pts_[-2] - pts_[-4] >= 5 and pts_[-3] < pts_[-5] - 8:
                    roots_.append((min(pts_[0::2]), min(pts_[1::2]), max(pts_[0::2]), max(pts_[1::2])))
        for l in u['lines']:
            pts_ = [float(x_) for x_ in MP.NUM.findall(l['d'])]
            if len(pts_) >= 4:
                bb_ = (min(pts_[0::2]), min(pts_[1::2]), max(pts_[0::2]), max(pts_[1::2]))
                if roots_ and any(r_[0] - 6 <= bb_[0] and bb_[2] <= r_[2] + 1 and r_[1] - 1 <= bb_[1] and bb_[3] <= r_[3] + 1
                                  for r_ in roots_):
                    continue
                if bb_[2] - bb_[0] < 14 and bb_[0] > 0.1 * u['w'] and bb_[3] - bb_[1] > 4 and not (
                        (pre09 or MP.CHEM or alev16_) and not re.search(r'[CcQqSs]', l['d']) and bb_[2] - bb_[0] < 1.5):
                    pieces_.append(bb_)               # (pre-2009, chemistry: a straight thin rule is a column line, not a brace)
        pieces_.sort(key=lambda b_: b_[1])
        braces = []
        for b_ in pieces_:                            # a brace drawn in pieces (top, middle, bottom): one brace
            if braces and b_[1] <= braces[-1][3] + 3 and b_[0] < braces[-1][2] + 2 and b_[2] > braces[-1][0] - 2:
                c_ = braces[-1]; braces[-1] = (min(c_[0], b_[0]), c_[1], max(c_[2], b_[2]), max(c_[3], b_[3]))
            else:
                braces.append(b_)
        braces = [b_ for b_ in braces if b_[3] - b_[1] > 20]
        b_side = {}                                   # '}' when the point in the middle sticks out to the right
        for b_ in braces:
            mid_ = (b_[1] + b_[3]) / 2
            xs_ = [float(a_) for l in u['lines'] for a_, c_ in zip(MP.NUM.findall(l['d'])[0::2], MP.NUM.findall(l['d'])[1::2])
                   if b_[0] - 1 <= float(a_) <= b_[2] + 1 and abs(float(c_) - mid_) < 2]
            b_side[b_] = (sum(xs_) / len(xs_) > (b_[0] + b_[2]) / 2) if xs_ else True
        for y, lw in lines.items():
            labs = lead_labels(lw)
            if MAPQ is not None:                      # mapped question: printed labels ignored, rows start where the map says
                body_l = [t for t in lw if t not in labs]
                while body_l and not (MP.CHEM and body_l[0].get('s', 11) < 9 and int(q['id'].split('_')[1][:4]) < 2009) and (body_l[0]['t'] in ('&', '–', '-', 'and', 'to', ',') or re.fullmatch(r'\((?:[a-hj-p]|[ivx]{1,4})\)([–-]\((?:[a-hj-p]|[ivx]{1,4})\))?', body_l[0]['t'])) \
                        and len(body_l) > 1 and (body_l[0]['t'] not in ('and', 'to') or re.fullmatch(r'\(.*\)', body_l[1]['t'])):   # '(b) to (d)' (round 26)
                    body_l = body_l[1:]               # '& (ii) h value': the rest of a printed label
                txt_ = norm(' '.join(t['t'] for t in body_l if t.get('s', 11) >= 9 or not re.fullmatch(r'[\d\w]{1,2}', t['t'])))   # sub/superscripts out
                if not body_l or all(t['t'] in ('&', '–', '-', 'and', ',') or re.fullmatch(r'[,(].*\)?,?', t['t']) for t in body_l):
                    continue                          # a line left with only the rest of a printed label
                hit_ = next((j for j in range(map_i[0], min(len(MAPQ), map_i[0] + 3)) if _mnorm(txt_).startswith(_mnorm(MAPQ[j][0]))), None)
                if hit_ is None:      # the map is in the paper's order, the print's order can differ (2012 MJ 21 q8:
                    # the mark scheme prints (a)(iii) first). A line still matches an entry anywhere, if only one fits.
                    far_ = [j for j in range(len(MAPQ)) if j not in map_used and _mnorm(txt_).startswith(_mnorm(MAPQ[j][0]))]
                    hit_ = far_[0] if len(far_) == 1 else None
                if os.environ.get('MSDEBUG'):
                    print('LINE', repr(_mnorm(txt_)[:55]), '| hit', hit_)
                if hit_ is not None:                  # (an entry for a lone superscript line may never match: skip it)
                    ent = MAPQ[hit_]
                    if len(ent) == 3 and isinstance(ent[2], list):   # [prefix, label, [words to drop]]: a label printed
                        body_l = [t for t in body_l if t['t'] not in ent[2]]   # inside the text ('Experiment 1(a)', C7 r62)
                    segs.append({'y0': y, 'labs': [], 'lines': [], 'forced': ent[1],
                                 'shift': max(0.0, body_l[0]['x'] - min([t['x'] for t in ws if not cand(t)] or [body_l[0]['x']]))}); map_i[0] = max(map_i[0], hit_ + 1); map_used.add(hit_)
                    if len(ent) >= 4:                 # [prefix, label, word, next label(, words to drop)]: two parts on one line
                        cut = next((t for t in body_l if t['t'] == ent[2] and t['x'] > body_l[0]['x'] + 1), None)
                        if cut is not None:
                            drop_ = set(ent[4]) if len(ent) > 4 else set()
                            mf_ = len(ent) > 5 and ent[5] == 'marks_first'   # the line's mark goes with the first part (round 25)
                            a_ = [t for t in body_l if (t['x'] < cut['x'] or (mf_ and in_marks(t, u))) and t['t'] not in drop_]
                            b_ = [t for t in body_l if t['x'] >= cut['x'] and not (mf_ and in_marks(t, u))]
                            segs[-1]['lines'].append(a_)
                            segs.append({'y0': y + 0.5, 'labs': [], 'lines': [], 'forced': ent[3], 'shift': segs[-1]['shift'] + cut['x'] - body_l[0]['x']})
                            segs[-1]['lines'].append(b_)
                            continue
                elif not segs:
                    segs.append({'y0': y, 'labs': [], 'lines': []})
                if body_l:
                    segs[-1]['lines'].append(body_l)
                continue
            body_txt = ' '.join(t['t'] for t in lw if t not in labs)
            forced = next((lab_ for pre_, lab_ in MS_SPLIT.get(q['id'], []) if body_txt.startswith(pre_)), None)
            if forced:
                segs.append({'y0': y, 'labs': [], 'lines': [], 'forced': forced})
                segs[-1]['lines'].append([t for t in lw if t not in labs] if (MP.CHEM or MP.ALEVEL) else lw)   # (C8) the printed '(iii)' goes
                #   (A5b 608: 9702 too - 2010 ON 33 '2 Measurement of dA' showed the printed '2' beside our '2(a)')
                continue
            # parts joined by one brace share one answer and one mark ('(d)(i) ... } both B1 (ii)', 2014 ON 21 q10): one row
            joined = labs and segs and any(b_[1] < y - 9 and y - 4 < b_[3] and b_[1] < segs[-1]['y0'] + 4 for b_ in braces)
            if joined:
                segs[-1].setdefault('more', []).extend(labs)
                lw = [t for t in lw if t not in labs]
            elif labs or not segs:
                segs.append({'y0': y, 'labs': labs, 'lines': []})
            segs[-1]['lines'].append(lw)
        if pre09 or alev16_:                          # (9702 2010-2016 too, A4 525: '3/2 kT = 1/2 m<c2>' at a row start)
            # Dhruv, round 26: '1/u' printed as a fraction - the numerators ('1  1') and a superscript ('3' of cm3) are
            # a text line of their own just above the line they belong to; when a new row starts at that line, they
            # went to the row above. They join the line below them.
            size_ = lambda lw_: max(lw_, key=lambda t: t.get('s', 11))['y']
            orphan_ = []
            for i_ in range(1, len(segs)):
                a_, b_ = segs[i_ - 1], segs[i_]
                lone_ = len(a_['lines']) == 1 and not a_.get('forced') and not a_['labs']   # the unit starts with them
                if (len(a_['lines']) < 2 and not lone_) or not b_['lines']:
                    continue
                for rep_ in range(3 if alev16_ else 1):   # (r70) '3' and '1' of '3/2 kT = 1/2 m<c2>' a hair apart: two lines
                    if not a_['lines'] or (len(a_['lines']) < 2 and not lone_ and rep_ == 0):
                        break
                    th_ = a_['lines'][-1]; fl_ = b_['lines'][0]
                    xs_ = [t['x'] for t in fl_ if not in_marks(t, u)]
                    numer_ = alev16_ and xs_ and all(not in_marks(t, u) for t in th_) and any(
                        (bn_ := MP._bbox(sp_)) and bn_[3] - bn_[1] < 1.6 and bn_[2] - bn_[0] > 4 and size_(th_) < bn_[1] < size_(fl_)
                        and any(t['x'] < bn_[2] and bn_[0] < t['x'] + t['w'] for t in th_)
                        for l in u['lines'] for sp_ in (re.findall(r'M[^M]+', l['d']) or [l['d']]))   # (bars inside one path)
                    #   (A5b 614, 2010 ON 33 1(e) 'A/B = (y - intercept)/|-gradient|': a numerator line over a fraction bar
                    #    above the label's line, however long its words, joins that line)
                    if xs_ and (numer_ or all(len(t['t'].strip()) <= 3 and not in_marks(t, u) for t in th_)) and \
                            0 < size_(fl_) - size_(th_) < 9.5 and min(t['x'] for t in th_) >= min(xs_) - 2:
                        b_['lines'][0] = fl_ + th_
                        a_['lines'].pop()
                        if not a_['lines']:
                            orphan_.append(i_ - 1)
                    else:
                        break
            segs = [sg_ for k_, sg_ in enumerate(segs) if k_ not in orphan_]
            for sg_ in segs:                             # a stray '_' left at the end of a question (2012 ON 21 q12)
                sg_['lines'] = [lw_ for lw_ in sg_['lines'] if not all(re.fullmatch(r'_+', t['t'].strip()) for t in lw_ if t['t'].strip())] or sg_['lines']
        if alev16_ and q['id'].split('_')[2].lstrip('0')[0] in '35':
            # (r71, 533) Dhruv: 'like 2017-19' - every marking point its own sub-row (a divider between points, the Q cell
            # shared): a practical / planning row splits at a printed paragraph gap, before a heading line, and before a
            # numbered / coded list item; a ruled table inside a row is never split
            vr_ = [b_ for l in u['lines'] if (b_ := MP._bbox(l['d'])) and b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 8]
            def ruled_in_(a_, b_):                    # (a table's column rules run THROUGH the gap: inside a table;
                if len({round(v_[0]) for v_ in vr_ if v_[1] < a_ + 15 and v_[3] > b_ - 9}) >= 3:
                    return True                       #  or a ruled table drawn cell by cell: the same column rules
                up_ = {round(v_[0]) for v_ in vr_ if v_[1] < a_ and v_[3] > a_ - 4}   # beside both lines, 544)
                dn_ = {round(v_[0]) for v_ in vr_ if v_[1] < b_ and v_[3] > b_ - 4}
                return sum(1 for x_ in up_ if any(abs(x_ - y_) <= 1 for y_ in dn_)) >= 2   # (a one-column table: 2)
            hb_ = [b_ for l in u['lines'] if (b_ := MP._bbox(l['d'])) and b_[3] - b_[1] < 1.6 and 3 < b_[2] - b_[0] < 300]
            if al35_:                                 # (A5a 576) the bars of '1/2 sqrt(T/mu)' drawn as ONE path with the root's
                hb_ += [b_ for l in u['lines'] if l['d'].count('M') > 1 and not re.search(r'[CcQqSsHhVvZz]', l['d'])   # tick:
                        for sp_ in re.findall(r'M[^M]+', l['d'])                                             # its pieces
                        if (b_ := MP._bbox(sp_)) and b_[3] - b_[1] < 1.6 and 3 < b_[2] - b_[0] < 300]
            def frac_pair_(a_, b_):                   # a fraction bar between two lines: one formula, never cut
                ya_, yb_ = base_(a_), base_(b_)
                return any(ya_ - 4 < h_[1] < yb_ + 1 and 0 < yb_ - h_[1] < 14 and h_[1] - ya_ < 14   # (the numerator right
                           and not any(v_[1] - 1 <= h_[1] <= v_[3] + 1 and (abs(v_[0] - h_[0]) < 1.5 or abs(v_[2] - h_[2]) < 1.5)
                                       for v_ in vr_)     #  above, not a table's top rule; the denominator right under the bar;
                           and not 0.5 < h_[1] - ya_ < 2.0                       #  an underline is 1.1-1.2pt under its words,
                           and any(t['x'] + 0.5 < h_[2] and h_[0] < t['x'] + t['w'] - 0.5 and t['y'] > h_[1] for t in b_)
                           for h_ in hb_) or (all(len(t['t']) <= 3 for t in a_ if not in_marks(t, u)) and any(
                               2.3 <= h_[1] - ya_ <= 8 and any(t['x'] < h_[2] and h_[0] < t['x'] + t['w'] for t in a_)
                               for h_ in hb_))              # (a lone numerator line over its bar: it joins the next line)                     #  a fraction bar 2.3pt or more, or above a lifted numerator) or all(len(t['t']) <= 3 or t.get('s', 11) < 9 for t in a_ if not in_marks(t, u))
            def base_(lw_):
                return max(lw_, key=lambda t: t.get('s', 11))['y']
            def cols_line_(lw_):                      # words in columns: 2+ gaps of over 25pt
                ts_ = sorted([t for t in lw_ if not in_marks(t, u) and t not in sg_['labs']], key=lambda t: t['x'])
                return sum(1 for p_, n_ in zip(ts_, ts_[1:]) if n_['x'] - (p_['x'] + p_['w']) > 25) >= 2
            def starts_item_(lw_):
                bd_ = [t for lw2_ in [lw_] for t in lw2_ if t not in sg_['labs'] and not in_marks(t, u)]
                if not bd_:
                    return False
                f_ = min(bd_, key=lambda t: t['x'])
                nx_ = sorted(bd_, key=lambda t: t['x'])
                return bool(re.fullmatch(r'[PMADS]\d?|\u2713|\d{1,2}' + (r'|[A-D]\d?(?:/\d)*' if 0 < MP.ALEV_YR <= 2006 else ''),
                                         f_['t'])) and len(bd_) > 1 \
                    and nx_[1]['x'] - (f_['x'] + f_['w']) >= 5   # (a hanging item: a tab after its number / code;
                #                                     '5 points).' wrapped from '(at least', '1/V': no gap - not items)
            def heading_(lw_):
                bd_ = [t for t in lw_ if not in_marks(t, u) and t not in sg_['labs']]
                return len(bd_) >= 2 and all(t.get('b') for t in bd_) and not any(in_marks(t, u) for t in lw_) \
                    and not all(t['t'].lower() in ('or', 'and') for t in bd_)
            nsegs_ = []
            for sg_ in segs:
                lns_ = []
                for lw_ in sg_['lines']:                  # a mark a hair above its text line is the same line
                    if lns_ and abs(base_(lw_) - base_(lns_[-1])) < 2:
                        lns_[-1] = lns_[-1] + lw_
                    else:
                        lns_.append(lw_)
                for k_ in range(len(lns_) - 1, -1, -1):   # a line of marks only goes with the nearest text line (< 8pt)
                    if len(lns_) > 1 and all(in_marks(t, u) for t in lns_[k_]):
                        nb_ = [j_ for j_ in (k_ + 1, k_ - 1) if 0 <= j_ < len(lns_) and abs(base_(lns_[j_]) - base_(lns_[k_])) < 8]
                        if nb_:
                            j_ = min(nb_, key=lambda j_: abs(base_(lns_[j_]) - base_(lns_[k_])))
                            lns_[j_] = lns_[j_] + lns_[k_]; del lns_[k_]
                if len(lns_) < 2:
                    nsegs_.append(sg_); continue
                gs0_ = sorted(base_(b0_) - base_(a0_) for a0_, b0_ in zip(lns_, lns_[1:]))
                dbl_ = 0 < MP.ALEV_YR <= 2006 and getattr(MP, '_A03_DBL', False)
                cur_ = dict(sg_, lines=[lns_[0]]); n0_ = len(nsegs_)
                for k_ in range(1, len(lns_)):
                    a_, b_ = lns_[k_ - 1], lns_[k_]
                    gap_ = base_(b_) - base_(a_)
                    sz_ = max(t.get('s', 11) for t in a_)
                    orl_ = lambda lw_: [t['t'].lower().rstrip(':') for t in lw_ if t not in sg_['labs'] and not in_marks(t, u)] in (['or'], ['and'])
                    #   (A5b 616, 2010 ON 35 1(d)(iii) 'Either: ... Or: Check read-off ...': 'Or:' is an alternative too)
                    gdb_ = [t for t in b_ if not in_marks(t, u)]
                    two_ = any(in_marks(t, u) for t in b_) and any(in_marks(t, u) for lw_ in cur_['lines'] for t in lw_)
                    gapc_ = gap_ > 1.6 * sz_ and (MP.ALEV16_KIND != 'P' or any(t.get('_rs') for t in b_)
                                                  or not any(t.get('_rs') for lw_ in lns_ for t in lw_))
                    if gapc_ and dbl_ and not any(in_marks(t, o_) for o_ in [u] for t in b_):
                        gapc_ = False                 # (A7, 2004 ON 05) a double-spaced scheme: a point starts at its mark
                    #                                 (554: a flattened planning table cuts only where a printed row starts)
                    b2_ = b_ + lns_[k_ + 1] if (al35_ and k_ + 1 < len(lns_) and base_(lns_[k_ + 1]) - base_(b_) < 8) else b_
                    #   (r72: the item's code letter on the line just under a stacked first line - 'k =' over 'A k = ...')
                    cut_ = (gapc_ or heading_(b_) or heading_(a_) or starts_item_(b_) or two_
                            or (al35_ and b2_ is not b_ and starts_item_(b2_) and any(in_marks(t, u) for t in b2_))) \
                        and not orl_(a_) and not orl_(b_) \
                        and not (gdb_ and all(t.get('_gd') for t in gdb_)) \
                        and (not (cols_line_(a_) or cols_line_(b_))     # (a printed table of columns, no rules: one cell -
                             or heading_(a_) or heading_(b_)                # unless a heading ends / starts, or a marked
                             or (starts_item_(b2_) and any(in_marks(t, u) for t in b2_)))   # point starts)
                    lim_ = lambda lw_: any(re.match(r'(Limitations?|Problems|Improvements?)$', t['t']) for t in lw_)
                    if al35_ and MP.ALEV16_KIND == 'T' and not cut_ and lim_(b_) and not lim_(a_) \
                            and not ruled_in_(base_(a_), base_(b_)):
                        cut_ = True                   # (A5b 610, 2010 MJ 34 '(i) Identifying limitations and suggesting
                        #                               improvements' over the table): the table is a sub-row of its own
                    if cut_ and len(cur_['lines']) == 1 and all(t in sg_['labs'] for t in a_):
                        cut_ = False                  # (A5a) the part label alone on its line ('(g)' above the table): no empty sub-row
                    if cut_ and al35_ and int(q['id'].split('_')[1][:4]) < 2015 and gapc_ and not (
                            heading_(b_) or heading_(a_) or starts_item_(b_) or two_) \
                            and any(in_marks(t, u) for t in b_) and not any(in_marks(t, u) for lw_ in cur_['lines'] for t in lw_):
                        cut_ = False                  # (A5a 581, 2013 MJ 51 'A eta = ... / Must include gradient ... [1]') 2012-14
                        #                               points end with their mark: the gap under a formula is no new point
                    if cut_ and not ruled_in_(base_(a_), base_(b_)) and not frac_pair_(a_, b_) \
                            and not (al35_ and k_ + 1 < len(lns_) and base_(lns_[k_ + 1]) - base_(b_) < 10
                                     and frac_pair_(a_, b_ + lns_[k_ + 1])):   # (A5a 593: a numerator over 'A mu0 = / 0.72NI'
                        #                                                          whose denominator is the next line)
                        tail_ = []
                        if two_ and MP.ALEV16_KIND == 'P' and not any(t.get('_rs') for t in b_) and not (
                                gapc_ or heading_(b_) or heading_(a_) or starts_item_(b_)):
                            rs_i_ = max((i_ for i_, lw_ in enumerate(cur_['lines']) if i_ >= 1 and any(t.get('_rs') for t in lw_)),
                                        default=None)   # (A5a 588) a flattened planning table: a point starts where its printed
                            if rs_i_ is not None:      # row starts (its code's line), not after the previous point's mark line
                                tail_ = cur_['lines'][rs_i_:]
                                cur_ = dict(cur_, lines=cur_['lines'][:rs_i_])
                        elif two_ and 2012 <= int(q['id'].split('_')[1][:4]) < 2015 and not (gapc_ or heading_(b_) or heading_(a_)
                                                                                  or starts_item_(b_)):
                            mk_i_ = max((i_ for i_, lw_ in enumerate(cur_['lines']) if any(in_marks(t, u) for t in lw_)), default=None)
                            if mk_i_ is not None and mk_i_ < len(cur_['lines']) - 1 and not any(
                                    frac_pair_(cur_['lines'][mk_i_], cur_['lines'][mk_i_ + 1]) for _ in [0]):
                                tail_ = cur_['lines'][mk_i_ + 1:]       # (A5a 2012-14) a point ENDS with its mark ('... F also /
                                cur_ = dict(cur_, lines=cur_['lines'][:mk_i_ + 1])   # increases ... and vice versa. [1]'): the
                                #                                         new point starts after the line holding the last mark
                        nsegs_.append(cur_)
                        b0_ = tail_[0] if tail_ else b_
                        cur_ = {'y0': min(t['y'] for t in b0_) - 0.5, 'labs': [], 'lines': tail_ + [b_], '_sub': True,
                                '_cut': min([min(t['y'] - 0.8 * t.get('s', 11) for t in b0_)] + [   # (a table's top rule
                                    h_[1] for h_ in hb_ if 0 < min(t['y'] - 0.8 * t.get('s', 11) for t in b0_) - h_[1] < 8
                                    and any(t['x'] < h_[2] and h_[0] < t['x'] + t['w'] for t in b0_)]) - 1.5}   # above b_)
                        # drawings in the gap (a
                        #                         table's bottom rule, an underline) stay with the sub-row above
                    else:
                        cur_['lines'].append(b_)
                if len(nsegs_) == n0_:                    # nothing cut: the row as it was
                    cur_ = sg_
                nsegs_.append(cur_)
            segs = nsegs_
        sub_ = any(sg_.get('_sub') for sg_ in segs)
        for sg in segs:
            extra_lab = ''
            rng = None
            seg_letter = False                           # chemistry 2015 FM 32 q3: '(h) (i)' on ONE row = 3(h)(i) (round 59, 427)
            for t in sg['labs']:
                if RANGE_RE.match(t['t']):
                    rng = RANGE_RE.match(t['t']).groups()
                    state['l'], state['r'] = rng[0], None
                    continue
                pieces = re.findall(r'\(([a-hj-p]|[ivx]{1,4})\)', t['t']) or [t['t']]
                for k_, pc in enumerate(pieces):
                    roman = re.fullmatch(r'[ivx]{1,4}', pc) and not (pc in ('i', 'v', 'x') and state['r'] is None and k_ == 0
                                                                         and not any(re.fullmatch(r'[a-h]', o) for o in pieces[:k_]) and False)
                    if pc.isdigit():
                        continue
                    if pc == 'i' and state['l'] == 'h' and k_ == 0 and not ((MP.CHEM or alev16_) and seg_letter):   # (9702 2016 FM 33)
                        state['l'], state['r'] = 'i', None    # '(i)' after '(h)' is the letter i
                        continue
                    if MP.CHEM and pc == 'i' and k_ == 0 and len(pieces) == 1 and len(sg['labs']) == 1 and not seg_letter \
                            and state['l'] and f'{qn}(i)' in qparts \
                            and f"{qn}({state['l']})(i)" not in qparts:
                        state['l'], state['r'] = 'i', None    # '(i)' after '(e)' where the paper has letter (i), no (e)(i):
                        continue                              # practical '(f)-(h)' are table rows (2012 ON 62 q5, 434)
                    if re.fullmatch(r'[a-hj-p]', pc):
                        if extra_lab or (k_ and re.fullmatch(r'[a-hj-p]', pieces[k_ - 1])):
                            extra_lab += f'({pc})'           # '(b)(c)': one answer for both
                        else:
                            state['l'], state['r'] = pc, None
                            seg_letter = True
                    elif roman:
                        if state['r'] is not None and k_ and re.fullmatch(r'[ivx]{1,4}', pieces[k_ - 1]):
                            extra_lab += f'({pc})'           # '(iii)(iv)(v)'
                        else:
                            state['r'] = pc
            for t in sg.get('more', []):                # labels joined into this row by a brace: '(d)(i)(ii)'
                extra_lab += ''.join(f'({pc})' for pc in re.findall(r'\(([a-hj-p]|[ivx]{1,4})\)', t['t']))
            label = qn + (f"({state['l']})" if state['l'] else '') + (f"({state['r']})" if state['r'] else '') + extra_lab
            base_lab = qn + (f"({state['l']})" if state['l'] else '') + (f"({state['r']})" if state['r'] else '')
            if sg['labs'] and state['l'] and state['r'] and not extra_lab and ((base_lab in used or base_lab not in qparts) and not pre09):
                # Cambridge left out the letter ('(a)(ii)' then '(i)' meaning (b)(i), 2013 ON 31 q11): the next letter whose
                # part exists in the question paper
                for k in range(1, 4):
                    l2 = chr(ord(state['l']) + k)
                    lab2 = f"{qn}({l2})({state['r']})"
                    if lab2 in qparts and lab2 not in used:
                        state['l'], label = l2, lab2
                        break
            if rng:
                label = f"{qn}({rng[0]})–({rng[1]})"; state['l'] = rng[1]
            if sg.get('forced'):
                label = sg['forced']
                fl_ = re.findall(r'\(([a-hj-p]|[ivx]{1,4})\)', label)
                state['l'] = fl_[0] if fl_ else state['l']; state['r'] = fl_[1] if len(fl_) > 1 else None
            if pre09 and sg['labs'] and state['r'] and label in used and not (al35_ and int(q['id'].split('_')[1][:4]) < 2010):
                #   '(ii)' printed twice: the second is (iii) (2005 MJ 02 q10). (A6 635) not 9702 2007-09 papers 3 / 5: there a
                #   label repeats for every marking point of its part ('(a)(ii) First value of d' + '(a)(ii) First value of h')
                ROM_ = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii']
                if state['r'] in ROM_[:-1]:
                    nxt_ = f"{qn}({state['l']})({ROM_[ROM_.index(state['r']) + 1]})"
                    if nxt_ in qparts and nxt_ not in used:
                        state['r'] = ROM_[ROM_.index(state['r']) + 1]; label = nxt_
            relab = (MS_RELABEL.get('_'.join(q['id'].split('_')[:3])) or
                     (MS_RELABEL.get(q['id'].split('_')[1] + '_' + q['id'].split('_')[2], {}) if not MP.CHEM else {})).get(label)
            #   (the bare keys are PHYSICS slips: chemistry 2006 ON 06 q4 took physics' '4(c)' -> '4(b)(ii)', C7 457)
            if relab:                                   # Cambridge's own numbering slip (ms.MS_RELABEL)
                label = relab[0]
            if sg['labs']:
                used.add(label)
            tpl = dict(next((t for lw in sg['lines'] for t in lw if not t.get('b')), sg['lines'][0][0]))
            for k in ('i', 'c', 'role', 'u', 'dir'):
                tpl.pop(k, None)
            v = {'src': u['src'], 'w': W, 'h': 0.0, 'text': [], 'lines': [], 'figs': [], 'glyphs': [], 'old_portrait': True}
            top = max(sg['lines'][0], key=lambda t: t.get('s', 11))['y'] - 14.0
            if pre09 and len(sg['lines']) > 1 and all(t in sg['labs'] for t in sg['lines'][0]):
                top = max(sg['lines'][1], key=lambda t: t.get('s', 11))['y'] - 14.0   # label alone on its line: answer from the top
            extra = 0.0; cur_y = None
            seg_sh = 0.0
            if MAPQ is not None:                      # a mapped row starts flush left (its own indents kept)
                xs_ = [t['x'] for lw_ in sg['lines'] for t in lw_ if not in_marks(t, u)]
                seg_sh = max(0.0, (min(xs_) if xs_ else ax0) - ax0)
            first_sh = seg_sh
            if MAPQ is not None and sg['lines']:      # its first line too (the second part of a split line, a stripped label)
                xf_ = [t['x'] for t in sg['lines'][0] if not in_marks(t, u)]
                first_sh = max(0.0, (min(xf_) if xf_ else ax0) - ax0)
            gaps_ = []; prev_ly = None                 # pre-2013 double-spaced lines inside one row: closed up (round 25)
            carry_ = []; newpos_ = {}; consumed_ = set()
            ruled_ = False
            tk_ = 1.0                                 # chemistry: a ruled table in this segment is never wrapped - scaled to fit (r60,
            alev_rt_ = False                          # (9702 A4, 517) 2010-2016 portrait MS: the limitations / improvements table
            wc_box_ = None                            # (r70) the whole-cell table's printed box (x0, x1, y0, y1)
            if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and MP.ALEV16_KIND not in ('P', 'P2', 'Q'):   # (ruled, 3+ columns) was re-wrapped word by
                sy0_ = min(t['y'] for lw_ in sg['lines'] for t in lw_) - 12; sy1_ = max(t['y'] for lw_ in sg['lines'] for t in lw_) + 6
                vb_ = [MP._bbox(l['d']) for l in u['lines']]           # word into our narrower column: cells out of their rows
                vb_ = [b_ for b_ in vb_ if b_ and b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 8 and b_[1] < sy1_ and b_[3] > sy0_
                       and b_[0] < u['w'] - (3 if int(q['id'].split('_')[1][:4]) >= 2010 else -3)]   # (A6 641: 2008 ON 32 2(f) - the
                #                                       table's right border 1.4 pt past the unit edge: 2 columns, no table)
                alev_rt_ = len({round(b_[0]) for b_ in vb_}) >= 3       # -> the chemistry ruled-table path: rigid, scaled to fit
                if alev_rt_:                          # a table whose last column holds only the marks (planning 1: 'text | 1'):
                    xs_ = sorted({round(b_[0], 1) for b_ in [b_ for b_ in (MP._bbox(l['d']) for l in u['lines']) if b_ and
                                  b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 8 and b_[1] < sy1_ and b_[3] > sy0_]})
                    last_ = [t for lw_ in sg['lines'] for t in lw_ if len(xs_) >= 2 and xs_[-2] < t['x'] < xs_[-1]]
                    if last_ and all(re.fullmatch(r'\d{1,2}', t['t']) for t in last_):
                        alev_rt_ = False              # our Answer | Marks rows, as before (the marks go to our column)
            if alev16_ and not al35_ and not alev_rt_ and tk_ == 1.0:   # (r71) a line printed in columns ('Plot a graph of ... or ... or ...')
                for lw_ in sg['lines']:                   # wider than our column: the sub-row is scaled, not wrapped
                    bd_ = sorted([t for t in lw_ if not in_marks(t, u) and t not in sg['labs']], key=lambda t: t['x'])
                    big_g_ = sum(1 for a_, b_ in zip(bd_, bd_[1:]) if b_['x'] - (a_['x'] + a_['w']) > 25)
                    if big_g_ >= 2 and bd_ and bd_[-1]['x'] + bd_[-1]['w'] - ax0 > A - 6:
                        tk_ = max(0.6, round((A - 6) / (bd_[-1]['x'] + bd_[-1]['w'] - ax0), 3))
                        break
            if alev16_ and not al35_ and not alev_rt_:   # (9702 A4, 523) a formula line with stacked fractions wider than our column
            #   (r72, papers 3 / 5: never scaled - laid at full size, then broken at its '=' by _al_flow)
                tl_ = [t for lw_ in sg['lines'] for t in lw_ if not in_marks(t, u)]   # (2015 MJ 52 2(e) 'Δf = (ΔI/I + ...)f'):
                sw_ = (max(t['x'] + t['w'] for t in tl_) - ax0) if tl_ else 0         # scaled to fit, never wrapped (a wrap
                if sw_ > A - 6 and tk_ == 1.0:                                         # tore it into pieces and lost bars)
                    fy0_ = min(t['y'] for t in tl_) - 12; fy1_ = max(t['y'] for t in tl_) + 6
                    for l in u['lines']:
                        b_ = MP._bbox(l['d'])
                        if b_ and b_[3] - b_[1] < 2 and 4 < b_[2] - b_[0] < 200 and fy0_ < b_[1] < fy1_ and any(
                                2.5 < b_[1] - t['y'] < 8 and b_[0] - 2 <= t['x'] and t['x'] + t['w'] <= b_[2] + 2 for t in tl_) and any(
                                6 < t['y'] - b_[1] < 11.5 and b_[0] - 2 <= t['x'] and t['x'] + t['w'] <= b_[2] + 2 for t in tl_) and any(
                                abs(t['y'] - b_[1]) < 9 and (t['x'] > b_[2] or t['x'] + t['w'] < b_[0]) and t.get('s', 11) >= 9 for t in tl_) \
                                and max(t['x'] + t['w'] for t in tl_ if abs(t['y'] - b_[1]) < 14) - ax0 > A - 6:   # (the fraction's own line)
                            tk_ = max(0.6, round((A - 6) / sw_, 3))
                            break
            if MP.CHEM or alev_rt_:                   # 2015 FM 32 2(b): its rows drifted one line below the cells)
                sy0_ = min(t['y'] for lw_ in sg['lines'] for t in lw_) - 12; sy1_ = max(t['y'] for lw_ in sg['lines'] for t in lw_) + 6
                vb_ = [MP._bbox(l['d']) for l in u['lines']]
                vb_ = [b_ for b_ in vb_ if b_ and b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 8 and b_[1] < sy1_ and b_[3] > sy0_
                       and b_[0] < u['w'] - (3 if not (MP.ALEVEL and int(q['id'].split('_')[1][:4]) < 2010) else -3)]   # (A6 641)
                ruled_ = (min(b_[1] for b_ in vb_) - 2, max(b_[3] for b_ in vb_) + 2) if len({round(b_[0]) for b_ in vb_}) >= 3 \
                    and (int(q['id'].split('_')[1][:4]) < 2009 or alev_rt_) else False
                #   (C7 457, 2008 ON 31/32 6(a)(i)): a ruled table that FITS is not re-flowed either - cells keep their
                #   columns, its rules are no underlines (the R / NR cells moved under other metals)
                if ruled_ and MAPQ is not None:
                    seg_sh = first_sh = 0.0           # (C7 457) a mapped row that opens with a table keeps the cells in place
                if len({round(b_[0]) for b_ in vb_}) >= 3:
                    tw_ = max(b_[2] for b_ in vb_) - ax0
                    if alev_rt_:                      # (517) the table's right border (at the unit edge) and its last column count
                        ab_ = [b_ for b_ in (MP._bbox(l['d']) for l in u['lines']) if b_ and b_[2] - b_[0] < 1.6
                               and b_[3] - b_[1] > 8 and b_[1] < sy1_ and b_[3] > sy0_]
                        tw_ = max([tw_] + [b_[2] - ax0 for b_ in ab_] + [t['x'] + t['w'] - ax0 for lw_ in sg['lines'] for t in lw_
                                                                         if not in_marks(t, u)])
                        mr_ = min([b_[0] for b_ in ab_] + [ax0])   # the table's left border (left of the answer text: its letter
                        tw_ += ax0 - mr_                            # column) goes ON our Q | Answer rule, the table fits up to Marks
                        if id(u) in alev_off_:    # the question's fullest table piece sets origin and scale for all
                            mr_ = alev_ref_[0] - alev_off_[id(u)]
                            tw_ = max(alev_ref_[1] - alev_ref_[0], max([t['x'] + t['w'] for lw_ in sg['lines'] for t in lw_
                                                                        if not in_marks(t, u)] + [0]) - mr_)
                        tk_ = min(1.0, round((M - L - 3) / tw_, 3)) if tw_ > 0 else 1.0
                        if MP.ALEV16_KIND == 'T' and ab_:     # (r70, 527) Dhruv: the limitations table IS the cell - its outer
                            rb_ = max([b_[2] for b_ in ab_] + [t['x'] + t['w'] + 3 for lw_ in sg['lines'] for t in lw_
                                                               if not in_marks(t, u)])   # edges on our cell edges; scaled to fit
                            tk_ = round((M - L) / max(rb_ - mr_, 1), 3)
                            wc_box_ = (mr_, rb_, min(b_[1] for b_ in ab_), max(b_[3] for b_ in ab_))
                        seg_sh = first_sh = round(5 - tk_ * (ax0 - mr_), 2)
                        alev_rt_ = 'fit'
                    if tw_ > A - 6 and alev_rt_ != 'fit':
                        tk_ = round((A - 6) / tw_, 3)
            fill_ = al35_ and not wc_box_ and not alev_rt_ and tk_ == 1.0 and not ruled_
            struct_ = {}; band_of_ = {}; pen_ = None; ymap_ = []
            if fill_:                                 # (r72) the segment's printed lines grouped into bands (ink overlapping:
                band_of_, struct_ = _al_bands(sg, u, in_marks)   # a fraction, a stacked column group); a band with
                #                                       several baselines, drawings or columns is a formula: no wrap, no join
            def ysh(y_):
                r_ = -sum(c_ for ly_, c_ in gaps_ if y_ >= ly_ - 10)
                e_ = None                             # (r72) drawings follow their line's move (joins, wraps, gaps closed)
                for ly_, s_, e0_, e1_ in ymap_:
                    if y_ >= ly_ - 0.9 * s_:
                        e_ = e0_ if y_ <= ly_ + 0.6 * s_ else e1_
                return r_ + (e_ or 0.0)
            for lw in sg['lines']:
                if (MP.CHEM or alev16_) and id(lw) in consumed_:
                    continue                          # its subscripts / arrows went onto the line above (C5 r60)
                    #                                   (9702 r73: the '2' of a stacked 1/2 was drawn twice)
                ly0_ = max(lw, key=lambda t: t.get('s', 11))['y']
                if pre09 and not fill_ and prev_ly is not None and ly0_ - prev_ly > 15.5:   # (A5a: with the fill reflow its own
                    #                                                                           band gap closer does this - not twice)
                    busy_ = any(prev_ly + 4 < (MP._bbox(l['d']) or (0, -1e9, 0, -1e9))[3] and (MP._bbox(l['d']) or (0, 1e9))[1] < ly0_ - 10
                                for l in u['lines']) or any(prev_ly + 4 < f['y'] + f.get('h', 0) and f['y'] < ly0_ - 10
                                                            for k_ in ('figs', 'images', 'glyphs') for f in u.get(k_) or [])
                    if not busy_:
                        gaps_.append((ly0_, ly0_ - prev_ly - 12.7)); extra -= ly0_ - prev_ly - 12.7
                prev_ly = ly0_
                body_l = [t for t in lw if t not in sg['labs'] and not in_marks(t, u)]
                marks_l = [t for t in lw if in_marks(t, u)]
                if pre09:
                    marks_l = [dict(t, t=t['t'].rstrip(','), w=round(6.73 * len(t['t'].rstrip(',')), 2)) if CODE.match(t['t']) or JOINED.match(t['t']) else t for t in marks_l]
                # Dhruv, round 21: no brackets in our Marks column - '[1]' is shown as '1'; a part total '[5]' printed after
                # the codes ('B1 + B1 [5]') goes (our Total row has it)
                if any(re.fullmatch(r'\(?[ABCMP]\d{1,2}\)?', t['t']) for t in marks_l):
                    marks_l = [t for t in marks_l if not re.fullmatch(r'\[\d{1,2}\]|[\[\]\s]+', t['t'])]
                else:
                    nums_ = [dict(t, t=re.sub(r'[\[\]\s]', '', t['t'])) for t in marks_l if re.sub(r'[\[\]\s]', '', t['t'])]
                    for n_ in nums_:
                        n_['w'] = round(6.1 * len(n_['t']), 2)
                    marks_l = nums_
                ly = max(lw, key=lambda t: t.get('s', 11))['y']
                if fill_ and pen_ is not None and id(lw) in band_of_ and pen_['bo'] is not None and band_of_[id(lw)][0] != pen_['bo'][0]:
                    cb_, pb_ = band_of_[id(lw)], pen_['bo']   # (r72) Dhruv: 'no need for an empty space between the 2
                    gi_ = cb_[2] - pb_[3]                     # lines' - an empty band inside one cell is closed up
                    tg_ = 5.0 if (cb_[1] or pb_[1]) else 1.0  # (a formula keeps a little air)
                    if gi_ > tg_ + 4 and not any((b_ := MP._bbox(l['d'])) and b_[1] > pb_[3] - 0.5 and b_[3] < cb_[2] + 0.5
                                                 for l in u['lines']) \
                            and not any(pb_[3] < f['y'] + f.get('h', 0) / 2 < cb_[2] for k2_ in ('figs', 'images', 'glyphs')
                                        for f in u.get(k2_) or []):
                        extra -= gi_ - tg_
                y = ly - top + extra
                dx = 0.0; start = None
                sh_l = (first_sh if lw is sg['lines'][0] else seg_sh)
                if MP.CHEM or alev_rt_ or alev16_:    # C5 round 60: reflow (carry the overflow into the next printed line)
                    #                                   (9702 2010-2016 too, A4 522: planning lists wrapped word by word, marks and
                    #                                   underlines left behind)
                    li_ = sg['lines'].index(lw)
                    small_ = lambda t: t.get('s', 11) < 9.5 or t['t'] in ('→', '⇌', '←') or (len(t['t']) <= 1 and not t['t'].isalpha())
                    while li_ + 1 < len(sg['lines']) and sg['lines'][li_ + 1] and all(small_(t) for t in sg['lines'][li_ + 1]) \
                            and 0 < max(sg['lines'][li_ + 1], key=lambda t: t.get('s', 11))['y'] - ly < 7:
                        body_l = body_l + [t for t in sg['lines'][li_ + 1] if not in_marks(t, u)]
                        consumed_.add(id(sg['lines'][li_ + 1])); li_ += 1
                    nat_ = sorted([(t if tk_ == 1.0 else dict(t, s=round(t.get('s', 11) * tk_, 2), w=round(t['w'] * tk_, 2)),
                                    L + 5 + tk_ * (t['x'] - ax0) - sh_l, t['y'] - ly) for t in body_l], key=lambda e_: e_[1])
                    if al35_ and MP.ALEV16_KIND == 'T' and not wc_box_ and not alev_rt_ and nat_ and nat_[0][1] > L + 25 and any(
                            (bv_ := MP._bbox(l['d'])) and bv_[2] - bv_[0] < 1.6 and bv_[3] - bv_[1] > 8 and bv_[1] > ly
                            for l in u['lines']):            # (A5b 607) a line above the whole-cell table ('Identify limitations
                        d0_ = L + 5 - nat_[0][1]              # and improvements') starts at the cell's left, not at its printed
                        nat_ = [(t, xx_ + d0_, dyr_) for (t, xx_, dyr_) in nat_]   # indent right of the table's letter column
                    if carry_ and nat_:
                        x0c_ = nat_[0][1]; cx_ = x0c_; seq_ = []
                        for (ct_, rel_, dyr_) in carry_:
                            seq_.append((ct_, x0c_ + rel_, dyr_)); cx_ = x0c_ + rel_ + ct_['w']
                        shift_ = cx_ + 3.0 - x0c_
                        nat_ = seq_ + [(t, xx_ + shift_, dyr_) for (t, xx_, dyr_) in nat_]
                    elif carry_:
                        nat_ = [(ct_, L + 5 + rel_, dyr_) for (ct_, rel_, dyr_) in carry_]
                    carry_ = []
                    nxt_ = sg['lines'][li_ + 1] if li_ + 1 < len(sg['lines']) else None
                    def _cont(lw_a, lw_b):            # lw_b goes on the paragraph of lw_a (a justified line that wrapped)
                        if lw_b is None or marks_l:
                            return False
                        ba_ = [t for t in lw_a if t not in sg['labs'] and not in_marks(t, u)]
                        bb_ = [t for t in lw_b if t not in sg['labs'] and not in_marks(t, u)]
                        if not ba_ or not bb_ or bb_[0]['t'] in ('•', '-', '–') or re.match(r'\(?[a-z]{1,4}\)$|\d+$', bb_[0]['t']):
                            return False
                        lya_ = max(lw_a, key=lambda t: t.get('s', 11))['y']; lyb_ = max(lw_b, key=lambda t: t.get('s', 11))['y']
                        xa0_ = ba_[1]['x'] if alev16_ and len(ba_) > 1 and re.fullmatch(r'[A-Z]|\d{1,2}', ba_[0]['t']) else ba_[0]['x']
                        if not (0 < lyb_ - lya_ < 1.6 * ba_[0].get('s', 11)) or abs(bb_[0]['x'] - xa0_) > 4:   # (9702 522: after its
                            #                                                                    code letter 'M' / item number)
                            return False
                        rmax_ = max(t['x'] + t['w'] for lw_ in sg['lines'] for t in lw_ if not in_marks(t, u))
                        return ba_[-1]['x'] + ba_[-1]['w'] > rmax_ - (40 if alev16_ else 15)   # (r70: 9702 lists are ragged)
                    join_ = False; wr_ = False; placed_ = []; vf_ = 0
                    ms_ = max([t.get('s', 11) for t in body_l if t.get('s', 11) >= 9] or [11.0])
                    e0_ = extra
                    cp_ = {}
                    if fill_ and nat_ and id(lw) in band_of_ and not band_of_[id(lw)][1]:
                        bg_ = [round(e_[0].get('s', 11), 1) for e_ in nat_ if e_[0].get('s', 11) >= 9 and (
                            len(e_[0]['t']) > 1 or e_[0]['t'].isalpha()) and not re.fullmatch(r'[A-Z]', e_[0]['t'])]
                        md_ = max(set(bg_), key=bg_.count) if bg_ else 11.0    # (the most used size of its words)
                        if 9.5 <= md_ < 10.8:                 # (r72, 2016 MJ 52 q1 'method of analysis has a smaller font'):
                            k_ = round(11.0 / md_, 4)         # a 10 pt line of words / columns at our 11 pt (formulas keep
                            o_ = L + 5 + (band_of_[id(lw)][4] - ax0) - sh_l   # their printed size)
                            nat2_ = []
                            o2_ = o_                  # (A7 r82, 2004 MJ 05 q2) 'A1   Sensible ...': the words after a hanging
                            if 0 < MP.ALEV_YR <= 2006 and len(nat_) > 2 and re.fullmatch(r'[A-D]\d?(?:/\d)*', nat_[0][0]['t']) \
                                    and nat_[1][1] - (nat_[0][1] + nat_[0][0]['w']) >= 5:   # code grow from their own start
                                o2_ = nat_[1][1]      # (the code column), as the lines under them do
                            for j_, (t, x, dyr_) in enumerate(nat_):
                                k2_ = k_ if t.get('s', 11) < 10.8 else 1.0
                                c_ = dict(t, s=round(t.get('s', 11) * k2_, 2), w=round(t['w'] * k2_, 2)); cp_[id(c_)] = t
                                oo_ = o2_ if j_ else o_
                                nat2_.append((c_, oo_ + (x - oo_) * k_, dyr_ * k_))
                            nat_ = nat2_; ms_ = 11.0
                    if fill_ and int(q['id'].split('_')[1][:4]) < 2015 and id(lw) not in struct_ and len(nat_) > 2:
                        gs_ = [b2_[1] - (a2_[1] + a2_[0]['w']) for a2_, b2_ in zip(nat_, nat_[1:])]
                        big2_ = [k_ for k_, g_ in enumerate(gs_) if 0.33 * ms_ < g_ < 2.5 * ms_ and nat_[k_][0].get('s', 11) >= 9
                                 and nat_[k_ + 1][0].get('s', 11) >= 9]
                        hang_ = 0 if (re.fullmatch(r'[A-Z]\d?|\u2713|\d{1,2}\.?', nat_[0][0]['t']) and gs_[0] >= 5) else None
                        big2_ = [k_ for k_ in big2_ if k_ != hang_]
                        sm_ = [t for lw2_ in sg['lines'] if lw2_ is not lw for t in lw2_ if t.get('s', 11) < 9
                               and abs(t['y'] - ly) < 9]   # (A5a 577) the gap a superscript / subscript printed on a line
                        big2_ = [k_ for k_ in big2_ if not any(   # of its own sits in ('kg m-1 or N Hz-2 m-2') is no
                            nat_[k_][0]['x'] + nat_[k_][0]['w'] - 1.5 <= t['x'] <= nat_[k_ + 1][0]['x'] + 0.5 for t in sm_)]   # stretched gap
                        if len(big2_) >= 2:           # (A5a 2012-14) a JUSTIFIED printed line: its stretched word gaps go
                            sh2_ = 0.0; nn_ = [nat_[0]]   # back to a normal space (Dhruv: 'remove empty space not needed')
                            for k_, e_ in enumerate(nat_[1:]):
                                if k_ in big2_:
                                    sh2_ += 0.278 * ms_ - gs_[k_]
                                nn_.append((e_[0], e_[1] + sh2_, e_[2]))
                            nat_ = nn_
                    if fill_ and nat_ and pen_ is not None and id(lw) not in struct_ and id(pen_['lw']) not in struct_ \
                            and not (band_of_.get(id(lw)) or (0,) * 6)[5] \
                            and _al_soft(pen_['lw'], lw, pen_['wr'], sg, u, in_marks, (u['w'] - al_rgap_) if al_rgap_ else None):
                        join_ = True                  # (r72) a full printed line continues: on the line above, after its last word
                        dx = pen_['xe'] + (0.0 if pen_.get('hy') else 0.27 * pen_['s']) - nat_[0][1]   # ('y-' + 'intercept': no space)
                        extra += pen_['y'] - y; y = pen_['y']; e0_ = extra
                        start = pen_['start']
                    for k3_, (t, x, dyr_) in enumerate(nat_):
                        n = dict(t); x = x + dx
                        if start is None:
                            start = x
                        elif alev16_ and k3_ == 1 and not join_ and re.fullmatch(r'[A-Z]|\d{1,2}' + (r'\.?|[A-Z]\d' if fill_ else ''), nat_[0][0]['t']) \
                                and x - start < (50 if fill_ and re.fullmatch(r'[A-Z]\d', nat_[0][0]['t']) else 40) \
                                and not (fill_ and nat_[1][1] - (nat_[0][1] + nat_[0][0]['w']) < 4):   # ('Or' printed 'O' + 'r', r72)
                            start = x                 # (9702 522) a wrapped line hangs under the text, not under 'M' / '7'
                        if x + t['w'] > L + 5 + A and x > start + 1 and tk_ == 1.0 and not (ruled_ and ruled_[0] <= ly <= ruled_[1]) \
                                and not (alev16_ and re.fullmatch(r'[.,;:)\]]{1,2}', t['t']) and x + t['w'] <= L + 5 + A + (3.5 if fill_ else 6)) \
                                and not (fill_ and id(lw) in struct_):
                            # (550) a full stop never wraps alone onto a line of its own
                            if not fill_ and _cont(lw, nxt_):
                                b0_ = x
                                carry_ = [(c_[0], c_[1] + dx - b0_, c_[2]) for c_ in nat_[k3_:]]
                                break
                            if fill_:                 # (r72) Dhruv: 'don't break an equation partially' - a glued word ('(L-x' +
                                j_ = k3_              # ')') or a run joined by '=', '+', 'x' ... moves to the new line whole
                                while j_ > vf_ and _al_bound(nat_[j_ - 1], nat_[j_]):
                                    j_ -= 1
                                if j_ == vf_ and not (j_ == 0 and join_ and not wr_):
                                    j_ = k3_
                                pt_ = 1.15 * ms_
                                if j_ < k3_:
                                    xj_ = next(n_['x'] for kk_, n_ in placed_ if kk_ == j_)
                                    for kk_, n_ in placed_:
                                        if kk_ >= j_:
                                            n_['x'] = round(start + (n_['x'] - xj_), 2); n_['y'] = round(n_['y'] + pt_, 2)
                                    dx = dx + (start - xj_); x = x + (start - xj_)
                                else:
                                    dx = start - x + dx; x = start
                                extra += pt_; y += pt_; vf_ = j_; wr_ = True
                            else:
                                dx = start - x + dx; x = start
                                extra += t.get('s', 11) * 1.25; y += t.get('s', 11) * 1.25
                        n['x'] = round(x, 2); n['y'] = round(y + dyr_, 2); v['text'].append(n); newpos_[id(t)] = n
                        if fill_:
                            if id(t) in cp_:
                                newpos_[id(cp_[id(t)])] = n
                            placed_.append((k3_, n))
                            if id(lw) in struct_:
                                n['_bd'] = f"{id(sg)}_{struct_[id(lw)]}"
                    if fill_ and placed_:
                        last_ = [n_ for kk_, n_ in placed_ if kk_ >= vf_] or [placed_[-1][1]]
                        ln_ = max(last_, key=lambda n_: n_['x'] + n_['w'])
                        pen_ = {'lw': lw, 'xe': ln_['x'] + ln_['w'], 'y': y, 'start': start, 'wr': wr_,
                                'bo': band_of_.get(id(lw)), 's': ms_, 'hy': bool(re.search(r'[A-Za-z]-$', ln_['t']))}
                        ymap_.append((ly, ms_, e0_, extra))
                        if tk_ != 1.0:
                            for o_ in body_l:
                                if o_['x'] == t['x'] and o_['y'] == t['y'] and o_['t'] == t['t']:
                                    newpos_[id(o_)] = n
                else:
                  for t in body_l:
                    n = dict(t); x = L + 5 + (t['x'] - ax0) + dx - (first_sh if lw is sg['lines'][0] else seg_sh)
                    if start is None:
                        start = x
                    if x + t['w'] > L + 5 + A and x > start + 1:
                        dx = start - (L + 5 + (t['x'] - ax0)); extra += t.get('s', 11) * 1.25; y += t.get('s', 11) * 1.25
                        x = start
                    n['x'] = round(x, 2); n['y'] = round(y + (t['y'] - ly), 2); v['text'].append(n)
                codes_ = [t for t in marks_l if CODE.match(t['t'])]
                if pre09 and len(codes_) >= 2:        # 'B1 + B1' on one line: one code under the other (Dhruv round 24)
                    ly_ = max(lw, key=lambda t: t.get('s', 11))['y'] - top + extra
                    for k_, t in enumerate(sorted(codes_, key=lambda t: t['x'])):
                        n = dict(t, b=1, w=round(6.73 * len(t['t']), 2)); n['x'] = round(W - 6 - n['w'], 2); n['y'] = round(ly_ + 12.5 * k_, 2)
                        v['text'].append(n)
                    # the codes hang into the lines below when those have no marks of their own ('B1, B1' beside
                    # 'makes it hot' then 'causes friction': no gap, round 25)
                    rest_ = sg['lines'][sg['lines'].index(lw) + 1:]
                    free_ = 0.0
                    for lw2_ in rest_:
                        if any(in_marks(t, u) for t in lw2_):
                            break
                        free_ = max(lw2_, key=lambda t: t.get('s', 11))['y'] - max(lw, key=lambda t: t.get('s', 11))['y']
                    extra += max(0.0, 12.5 * (len(codes_) - 1) - free_)
                    marks_l = []
                if alev16_ and q['id'].split('_')[2].lstrip('0')[0] == '5':   # (r70, 528) a planning list item starts with its code ('P', 'M',
                    f_ = sorted([t for t in lw if id(t) in newpos_], key=lambda t: t['x'])   # a tick, '7'): its mark goes
                    if f_ and re.fullmatch(r'[A-Z]|\u2713|\d{1,2}', f_[0]['t']):          # beside its FIRST line (our way),
                        sg['_iy'] = newpos_[id(f_[0])]['y']                                # not the last printed one
                if marks_l:
                    a_ = min(t['x'] for t in marks_l); c_ = max(t['x'] + t['w'] for t in marks_l)
                    pos = {id(t): t['x'] - a_ for t in marks_l}
                    stack = [t for t in marks_l if re.fullmatch(r'max\.?', t['t'])]
                    if stack and c_ - a_ > (W - M) - 8 and not MP.CHEM:   # 'max. B2': 'max.' on the line above its code
                        #   (chemistry: 'max 2' stays on its line - above, it fell into the row before, 2009 MJ 05 2(g), C6)
                        for t in stack:
                            n = dict(t, b=0); n['x'] = round(W - 6 - t['w'], 2)
                            n['y'] = round(max(lw, key=lambda t: t.get('s', 11))['y'] - top + ysh(ly) - 0.9 * t.get('s', 11), 2)
                            v['text'].append(n)
                        marks_l = [t for t in marks_l if t not in stack]
                        a_ = min(t['x'] for t in marks_l); c_ = max(t['x'] + t['w'] for t in marks_l)
                        pos = {id(t): t['x'] - a_ for t in marks_l}
                    if c_ - a_ > (W - M) - 10:                # 'B1   [4]' wider than our Marks column: gaps closed up
                        xx = 0.0; pos = {}
                        for t in sorted(marks_l, key=lambda t: t['x']):
                            br = re.fullmatch(r'[\[\]\s]+', t['t'])
                            pos[id(t)] = xx; xx += t['w'] + (0.5 if br else 2.0)
                        c_ = a_ + xx - 2.0
                        if c_ - a_ > (W - M) - 8:               # ('B1 + B1' still touching the column line): closer to the edge
                            for k_ in pos:
                                pos[k_] += 2.0
                    for t in marks_l:
                        n = dict(t, b=1 if re.fullmatch(r'\(?[ABCMP]\d{1,2}\)?', t['t']) else 0)   # only mark codes bold
                        n['x'] = round(W - 6 - (c_ - a_) + pos[id(t)], 2); n['y'] = round(max(lw, key=lambda t: t.get('s', 11))['y'] - top + ysh(ly), 2)
                        if MP.CHEM or alev16_:
                            n['y'] = round(y, 2)              # (C5 round 60) beside the line where its text ends, after any wrap
                        if alev16_ and q['id'].split('_')[2].lstrip('0')[0] == '5' and sg.get('_iy') is not None and MP.ALEV16_KIND is None:
                            n['y'] = round(sg['_iy'], 2)     # (r70, 528) beside the first line of its item
                        v['text'].append(n)                   # mark codes in bold, like the later years
                    if alev16_:
                        sg['_iy'] = None                      # the next line starts a new item
            # drawings and pictures (underlines, braces, fraction bars, symbols) go with the segment they are printed in
            si = segs.index(sg)
            lo_ = -1e9 if si == 0 else sg.get('_cut', sg['y0'] - 12)
            hi_ = 1e9 if si == len(segs) - 1 else segs[si + 1].get('_cut', segs[si + 1]['y0'] - 12)
            def mine(y0_, y1_):
                c_ = (y0_ + y1_) / 2
                return lo_ <= c_ < hi_
            itab_ = None                              # (A5b 612, 2010 MJ 51 2(b) '1/f | Xc' values) a small ruled table inside
            if al35_ and pre09 and not wc_box_ and not ruled_ and not alev_rt_:   # an answer: its rules kept as drawn (the
                iv_ = [b_ for l in u['lines'] if (b_ := MP._bbox(l['d'])) and b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 8   # pre-2013
                       and 3 < b_[0] < u['w'] - 3 and mine(b_[1], b_[3])]      # rules for old column stubs dropped them all)
                if len({round(b_[0]) for b_ in iv_}) >= 2:
                    ib_ = (min(b_[0] for b_ in iv_), max(b_[2] for b_ in iv_), min(b_[1] for b_ in iv_), max(b_[3] for b_ in iv_))
                    in_ = [t for lw_ in sg['lines'] for t in lw_ if ib_[0] < t['x'] < ib_[1] and ib_[2] < t['y'] < ib_[3] + 2 and id(t) in newpos_]
                    if len(in_) >= 2 and ib_[1] - ib_[0] > 20:
                        itab_ = ib_ + (round(newpos_[id(in_[0])]['x'] - in_[0]['x'], 2),)
                        for ye_ in (ib_[2], ib_[3]):   # (its top / bottom edge dropped with the planning grid's row rule at
                            if not any((bh_ := MP._bbox(sp_)) and bh_[3] - bh_[1] < 1.6 and abs(bh_[1] - ye_) < 1.5   # the same y:
                                       and bh_[2] - bh_[0] > 0.5 * (ib_[1] - ib_[0]) for l in u['lines']   # drawn again)
                                       for sp_ in (re.findall(r'M[^M]+', l['d']) or [l['d']])):
                                v['lines'].append({'d': _map_path(f'M{ib_[0]:.2f} {ye_ - 0.24:.2f}L{ib_[1]:.2f} {ye_ - 0.24:.2f}'
                                                                  f'L{ib_[1]:.2f} {ye_ + 0.24:.2f}L{ib_[0]:.2f} {ye_ + 0.24:.2f}Z',
                                                                  lambda x: x + itab_[4], lambda y: y - top + ysh(y)),
                                                   'fill': '#000000', '_it': 1})
            for l in (_split_hbars(u["lines"]) if MP.ALEVEL else u["lines"]):   # (665: 2010+ too)
                pts_ = [float(x_) for x_ in MP.NUM.findall(l['d'])]
                bb = MP._bbox(l['d']) or ((min(pts_[0::2]), min(pts_[1::2]), max(pts_[0::2]), max(pts_[1::2])) if len(pts_) >= 4 else None)
                if bb is None or (min(bb[2] - bb[0], bb[3] - bb[1]) <= 1.0 and (bb[2] - bb[0] > 0.8 * u['w'] or bb[3] - bb[1] > 0.8 * u['h'])
                                  and not (alev_rt_ and ruled_ and bb[2] - bb[0] <= 1.0 and bb[2] < u['w'] - 3)):
                    continue                          # the old frame of the row: ours instead (9702 517: a table's column rule stays)
                if (pre09 or (alev16_ and sub_)) and bb[3] - bb[1] < 2 and bb[2] - bb[0] < 0.5 * u['w']:
                    # (r71: 9702 2010-16 rows cut into sub-rows too, 535) a bar just under words ('±' printed '+' over a bar, round 25; the underline of 'correctly', round 26):
                    # it goes with the line it is under, even when the next row starts right below that line
                    own_ = []
                    for k_, sg_ in enumerate(segs):
                        for lw_ in sg_['lines']:
                            over_ = [t for t in lw_ if 0 <= bb[1] - t['y'] <= 5 and t['x'] < bb[2] and bb[0] < t['x'] + t['w']]
                            if over_ and min(t['x'] for t in over_) - 1 <= bb[0] and bb[2] <= max(t['x'] + t['w'] for t in over_) + 1:
                                own_.append(k_)
                    if own_ and own_[0] != si:
                        continue
                    if not own_ and not mine(bb[1], bb[3]):
                        continue
                elif not mine(bb[1], bb[3]):
                    continue
                if itab_ and itab_[0] - 1.5 <= bb[0] and bb[2] <= itab_[1] + 1.5 and itab_[2] - 1.5 <= bb[1] and bb[3] <= itab_[3] + 1.5:
                    v['lines'].append({**l, 'd': _map_path(l['d'], lambda x: x + itab_[4], lambda y: y - top + ysh(y)), '_it': 1})
                    continue                          # (A5b 612) the rules of a small values table inside the cell: as drawn
                if wc_box_ and ((bb[2] - bb[0] < 1.6 and (abs(bb[0] - wc_box_[0]) < 1.5 or abs(bb[2] - wc_box_[1]) < 1.5)) or (
                        bb[3] - bb[1] < 1.6 and (abs(bb[1] - wc_box_[2]) < 1.5 or abs(bb[3] - wc_box_[3]) < 1.5))):
                    continue                          # (r70) its outer border: our cell's edges instead
                if wc_box_ and bb[3] - bb[1] < 1.6 and mine(bb[1], bb[3]) and wc_box_[2] - 1 <= bb[1] <= wc_box_[3] + 1:
                    v['lines'].append({**l, 'd': _map_path(l['d'], lambda x: L if x <= wc_box_[0] + 1.5 else M if x >= wc_box_[1] - 1.5
                                                           else L + tk_ * (x - wc_box_[0]), lambda y: y - top + ysh(y))})
                    continue                          # a row rule runs from our Q | Answer rule to our Answer | Marks rule
                if ruled_ and ruled_[0] - 1 <= bb[1] and bb[3] <= ruled_[1] + 1 and mine(bb[1], bb[3]):
                    v['lines'].append({**l, 'd': _map_path(l['d'], lambda x, sh_=seg_sh: L + 5 + tk_ * (x - ax0) - sh_,
                                                           lambda y: y - top + ysh(y))})
                    continue                          # (C7 457) the rules / shaded cells of a ruled table: all of them
                if pre09 and code_xs and bb[0] > (mk_x - 0.03) * u['w'] and bb[3] - bb[1] < 2 and bb[2] - bb[0] < 40:
                    continue                          # the underline that ends a part (its total is dropped too)
                if pre09 and code_xs and bb[0] > (code_med + 0.03) * u['w']:
                    continue                          # the brace of a side note ('mark alongside diagram')
                if pre09 and bb[3] - bb[1] < 2 and (bb[2] - bb[0] > 0.5 * u['w'] or not any(
                        t['x'] < bb[2] and t['x'] + t['w'] > bb[0] and -1 <= bb[1] - t['y'] <= 6 for t in u['text'])):
                    continue                          # pre-2009: an old table rule, or a rule under no text (header leftovers)
                if pre09 and bb[2] - bb[0] < 1.5 and (bb[3] - bb[1] < 8 or not re.search(r'[CcQqSs]', l['d'])):
                    continue                          # the stubs of old column rules cut at a page end
                if any(b_[0] - 1 <= bb[0] and bb[2] <= b_[2] + 1 and b_[1] - 1 <= bb[1] and bb[3] <= b_[3] + 1 for b_ in braces):
                    continue                          # a piece of a brace: ours is drawn instead (below)
                frac_ = alev16_ and any(0.5 < t['y'] - 0.75 * t.get('s', 11) - bb[1] < 9 and t['x'] < bb[2] - 0.5
                                        and bb[0] + 0.5 < t['x'] + t['w'] for t in u['text']) \
                    and not any(0.5 < bb[1] - t['y'] < 2.0 and t['x'] < bb[2] - 0.5 and bb[0] + 0.5 < t['x'] + t['w']
                                for t in u['text'])          # (549: 1.1-1.2pt under a word's baseline: its underline)
                # (r71, 532) text right under it: a
                if (MP.CHEM or (alev16_ and tk_ == 1.0 and not frac_)) and not (ruled_ and ruled_[0] <= bb[1] <= ruled_[1]) \
                        and bb[3] - bb[1] < 2 and bb[2] - bb[0] < 0.6 * u['w']:   # fraction bar, not an underline: mapped as drawn
                    und_ = [t for lw_ in sg['lines'] for t in lw_ if id(t) in newpos_ and 0 <= bb[1] - t['y'] <= 5
                            and t['x'] < bb[2] - 0.5 and bb[0] < t['x'] + t['w'] - 0.5]
                    if und_ and alev16_ and sum(min(bb[2], t['x'] + t['w']) - max(bb[0], t['x']) for t in und_) < 0.6 * (bb[2] - bb[0]):
                        und_ = []                     # (9702 r73) a bar far longer than the words just above it is a
                        #                               fraction bar ('1/2 (max k - min k) / k'), not their underline
                    if und_:                          # an underline under words that moved (reflow): redrawn under them (C5 r60)
                        grp_ = {}
                        for t in und_:
                            n_ = newpos_[id(t)]
                            grp_.setdefault(round(n_['y'] - (t['y'] - (bb[1])), 1), []).append((t, n_))
                        for yy_, tn_ in grp_.items():
                            xa_ = min(max(n_['x'], n_['x'] + (bb[0] - t['x'])) for t, n_ in tn_)
                            xb_ = max(min(n_['x'] + n_['w'], n_['x'] + (bb[2] - t['x'])) for t, n_ in tn_)
                            v['lines'].append({**l, 'd': f'M{xa_:.2f} {yy_:.2f}L{xb_:.2f} {yy_:.2f}',
                                               'stroke': l.get('stroke') or l.get('fill') or '#000000', 'sw': l.get('sw') or 0.6, 'fill': 'none'})
                        continue
                sh_ = seg_sh
                v['lines'].append({**l, 'd': _map_path(l['d'], lambda x, sh_=sh_: L + 5 + tk_ * (x - ax0) - sh_, lambda y: y - top + ysh(y))})
            # Dhruv, round 21: braces drawn clean - one '}' (or '{') from the first to the last line it groups, inside the row
            for b_ in braces:
                if not mine(b_[1], b_[3]):
                    continue
                if pre09 and code_xs and not any(b_[2] < t['x'] < mk_x * u['w'] and b_[1] - 4 <= t['y'] <= b_[3] + 4
                                                 for t in u['text'] if not side_note(t, u)):
                    continue                          # it grouped a side note we dropped ('mark alongside diagram')
                cusp_right = b_side.get(b_, True)
                x0b = L + 5 + (b_[0] - ax0); x1b = L + 5 + (b_[2] - ax0)
                y0b = max(2.0, b_[1] - top + ysh(b_[1]))
                txt_bot = max([t['y'] + 3 for t in v['text']] + [y0b + 10])
                y1b = min(b_[3] - top + ysh(b_[3]), txt_bot)          # never past its own last line (it crossed the row line, round 21)
                v['lines'].append({'d': _brace_path(x0b, y0b, x1b, y1b, cusp_right), 'stroke': '#000000', 'sw': 0.6, 'fill': 'none'})
            for k_ in ('figs', 'images', 'glyphs'):
                for f in u.get(k_) or []:
                    if not mine(f['y'], f['y'] + f.get('h', 0)):
                        continue
                    g = dict(f); g['x'] = round(L + 5 + (f['x'] - ax0), 2); g['y'] = round(f['y'] - top + ysh(f['y']), 2)
                    if alev16_ and tk_ != 1.0 and k_ == 'glyphs':   # (545) a scaled formula: its bracket pieces scale with it
                        g['x'] = round(L + 5 + tk_ * (f['x'] + f.get('w', 0) / 2 - ax0) - seg_sh - f.get('w', 0) / 2, 2)
                    v.setdefault(k_, []).append(g)
            CW_ = {'(': 3.66, ')': 3.66, 'i': 2.44, 'l': 2.44, 'j': 2.44, 'f': 3.06, 't': 3.06, 'r': 3.66, 'v': 5.5, 'x': 5.5,
                   'k': 5.5, 's': 5.5, 'c': 5.5, 'm': 9.16, 'w': 7.94}   # Arial 11 pt widths (a wrong width stretches the label)
            cw = sum(CW_.get(c, 6.12) for c in label) if pre09 else sum(3.7 if c in '()' else 2.4 if c == 'i' else 5.5 if c in 'vx' else 6.1 for c in label)
            # (2013-2016 keep the old estimate until their layout is rebuilt: ERROR_PATTERNS 39)
            tb_ = [b_ for l in v['lines'] if (b_ := MP._bbox(l['d']))] if ruled_ else []
            if wc_box_:                               # (r70) the table's top on our row's top, its bottom on our row's bottom
                d_ = round(-(wc_box_[2] - top + ysh(wc_box_[2])), 2)
                v['text'] = [dict(t, y=round(t['y'] + d_, 2)) for t in v['text']]
                v['lines'] = [dict(l, d=_map_path(l['d'], lambda x: x, lambda y, d_=d_: y + d_)) for l in v['lines']]
                for k_ in ('figs', 'images', 'glyphs'):
                    if v.get(k_):
                        v[k_] = [dict(f, y=round(f['y'] + d_, 2)) for f in v[k_]]
                v['_wc_h'] = round(wc_box_[3] - top + ysh(wc_box_[3]) + d_, 2)
                hy0_ = min([t['y'] for t in v['text'] if L < t['x'] < M] + [14.0])
                hy_ = min([t['y'] for t in v['text'] if L < t['x'] < M] + [1e9])      # (A5a 2012-14: '4 max.' unbracketed on
                pre_mx_ = [int(t['t']) for t in v['text'] if re.fullmatch(r'\d', t['t']) and abs(t['y'] - hy_) < 2 and any(   # the head
                    re.fullmatch(r'max\.?', o['t']) and abs(o['y'] - t['y']) < 2 and (0 < o['x'] - t['x'] < 14
                                                                                        or 0 < t['x'] - o['x'] < 30)   # (A5a 579:
                    for o in v['text'])]   # row)                                    'max. 4', 2013 MJ 31 - the 8 was lost)
                mxb_ = [int(re.sub(r'\D', '', t['t'])) for t in v['text'] if re.fullmatch(r'[\(\[]\d', t['t'])
                        and abs(t['y'] - hy_) < 2 and any(o['t'] in ('max.)', 'max)', 'max.]', 'max]') or o['t'].startswith('max')
                                                          for o in v['text'] if abs(o['y'] - t['y']) < 2 and 0 < o['x'] - t['x'] < 30)]
                #                                     (A5a 590: read on the printed head row - after the re-wrap '(4' / 'max)'
                #                                      can sit on two lines: 2014 MJ 33 had 4 for 8)
                for t in v['text']:                   # (A5b 605: 2010-11 'Limitations     (4) | Improvements     (4)', the '(4)'
                    if re.fullmatch(r'\(\d\)', t['t']) and abs(t['y'] - hy_) < 2:   # right-aligned in its head cell - 8 lost)
                        lf_ = [o for o in v['text'] if abs(o['y'] - t['y']) < 2 and o['x'] < t['x']]
                        if lf_ and re.match(r'(?i)(limitations?|improvements?)$', max(lf_, key=lambda o: o['x'])['t']):
                            pre_mx_.append(int(t['t'][1]))
                v['_wc_h'] = _wc_relayout(v, L, M, v['_wc_h'], tk_)   # (r71, 531) full size, re-wrapped in its columns
                hd_ = [t for t in v['text'] if re.fullmatch(r'[\(\[]\d\]?', t['t']) or re.fullmatch(r'\d', t['t'])]
                mx_ = [int(re.sub(r'\D', '', t['t'])) for t in v['text'] if re.fullmatch(r'[\(\[]\d', t['t'])
                       and t['y'] < 22 and any(o['t'] in ('max.)', 'max)', 'max.]', 'max]') or o['t'].startswith('max') for o in v['text']
                                                 if abs(o['y'] - t['y']) < 2 and 0 < o['x'] - t['x'] < 30)]
                if len(mxb_) > len(mx_):
                    mx_ = mxb_
                mx_ += [int(t['t'][1]) for t in v['text'] if re.fullmatch(r'\[\d\]', t['t']) and t['y'] < 22]
                mx_ += pre_mx_
                if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2009:   # (A6 640) 2007-09 head forms: '[4]' on the
                    hb9_ = min([t['y'] for t in v['text'] if L < t['x'] < M] + [14.0])   # head's line or the line under it, '(max 4
                    mx9_ = [int(t['t'][1]) for t in v['text'] if re.fullmatch(r'\[\d\]', t['t']) and t['y'] < hb9_ + 16]   # marks)'
                    mx9_ += [int(t['t']) for t in v['text'] if re.fullmatch(r'\d', t['t']) and any(
                        re.fullmatch(r'\(?[Mm]ax\.?', o['t']) and abs(o['y'] - t['y']) < 2 and 0 < t['x'] - o['x'] < 30 for o in v['text'])]
                    if mx9_:
                        mx_ = mx9_
                if mx_ and MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2009:
                    if label in MP._MX_SEEN:
                        mx_ = []                      # (A6 645, 2009 MJ 32 2(f)) the table's second piece (next page, merged
                    MP._MX_SEEN.add(label)            # into the same cell): its 8 once
                    pt_ = [t for t in v['text'] if t['x'] >= M - 1 and t['t'] == str(sum(mx_))] if mx_ else []
                    if pt_:                           # (2009 MJ 32 2(f): the printed '[8]' under the table is the same 8:
                        mx_ = []                      # it goes beside the head, like our other limitations tables)
                        pt_[0]['y'] = round(max(min([t['y'] for t in v['text'] if L < t['x'] < M] + [14.0]), 14.0), 2)
                if mx_:                               # '(i) Limitations (4 max.)' + '(ii) Improvements (4 max.)' -> 8 in Marks
                    n_ = str(sum(mx_))                # (r71) placed like every other mark: right-aligned, 11 pt, on the head line
                    hb_ = min([t['y'] for t in v['text'] if L < t['x'] < M] + [14.0])
                    v['text'].append(dict(tpl, t=n_, b=0, s=11.0, w=round(6.12 * len(n_), 2), x=round(W - 6 - 6.12 * len(n_), 2),
                                          y=round(max(hb_, 14.0), 2)))
                tb_ = []
            if tb_ and min(b_[1] for b_ in tb_) < 4:     # (C7 r62, 2008 MJ 32 2(a)) a table at the top of its cell: a margin
                d_ = round(5 - min(b_[1] for b_ in tb_), 2)
                v['text'] = [dict(t, y=round(t['y'] + d_, 2)) for t in v['text']]
                v['lines'] = [dict(l, d=_map_path(l['d'], lambda x: x, lambda y, d_=d_: y + d_)) for l in v['lines']]
                for k_ in ('figs', 'images', 'glyphs'):
                    if v.get(k_):
                        v[k_] = [dict(f, y=round(f['y'] + d_, 2)) for f in v[k_]]
                tb_ = [b_ for l in v['lines'] if (b_ := MP._bbox(l['d']))]
            if alev16_ and not wc_box_ and v['text']:   # (r70, 530) a numerator / superscript on the row's top line: a margin
                tp_ = min([t['y'] - 0.8 * t.get('s', 11) for t in v['text']]
                          + [b_[1] + 1 for l in v['lines'] if (b_ := MP._bbox(l['d']))])   # (551: a table's top rule too)
                if tp_ < 3:
                    d_ = round(3 - tp_, 2)
                    v['text'] = [dict(t, y=round(t['y'] + d_, 2)) for t in v['text']]
                    v['lines'] = [dict(l, d=_map_path(l['d'], lambda x: x, lambda y, d_=d_: y + d_)) for l in v['lines']]
                    for k_ in ('figs', 'images', 'glyphs'):
                        if v.get(k_):
                            v[k_] = [dict(f, y=round(f['y'] + d_, 2)) for f in v[k_]]
                    tb_ = [b_ for l in v['lines'] if (b_ := MP._bbox(l['d']))] if tb_ else tb_
            if alev16_ and q['id'].split('_')[2].lstrip('0')[0] in '35' and not wc_box_:
                mk_ = [t for t in v['text'] if t['x'] >= M - 1 and re.fullmatch(r'\d{1,2}', t['t'])]
                bd_ = [t for t in v['text'] if L < t['x'] < M and t.get('s', 11) >= 9]
                if len(mk_) == 1 and bd_:               # (538) like 2017-19: a point's mark beside its FIRST line
                    mk_[0]['y'] = round(min(t['y'] for t in bd_), 2)
            lab = dict(tpl, t=label, b=0, s=11.0, w=round(cw, 2))
            lab['x'] = round((L - lab['w']) / 2, 2); lab['y'] = 14.0
            v['text'].append(lab)
            if any(l.get('_it') for l in v['lines']):
                _al_itab_flat(v, L, M)                # (r75, 629) a small values table: one line per cell, columns widened
            bot = [t['y'] + 6 for t in v['text']] + [f['y'] + f.get('h', 0) + 4 for k_ in ('figs', 'images', 'glyphs') for f in v.get(k_) or []] \
                + [b_[3] + 4 for b_ in tb_]
            v['h'] = round(max(bot + [20.0]), 2)
            if alev16_ and not tb_ and v['lines']:      # (537) an unruled row's drawings (a small table) are inside it too
                v['h'] = round(max([v['h']] + [b_[3] + 4 for l in v['lines'] if (b_ := MP._bbox(l['d']))]), 2)
            if v.get('_wc_h') and max([t['y'] for t in v['text']] + [0]) < v['_wc_h']:
                v['h'] = v['_wc_h']                  # (r70) nothing under the table: the row ends on its bottom rule
            v.pop('_wc_h', None)
            v['lines'] += [_rect(L - 0.3, 0, L + 0.3, v['h']), _rect(M - 0.3, 0, M + 0.3, v['h'])]
            v['_lab'] = label
            rows.append(v)
    if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and rows:   # (540) 'Section B' (the next section's
        rows[:] = [v for v in rows if not re.fullmatch(r'Section [AB]',        # heading, printed under a question): not ours
                                                       ' '.join(t['t'] for t in sorted(v['text'], key=lambda t: t['x'])
                                                                if t['x'] > L - 1 and t['t'].strip()).strip())]
    if MP.ALEVEL and MP.ALEV16_KIND == 'P' and rows:
        # (r71, 534) the 2010-2016 planning block 'Uncertainties in Question 2' only shows HOW the marks U3 / U4 / U5 (already
        # on their table rows) are worked out: each piece goes under its own part's rows, '[U3]' dropped, no heading row
        def body_txt_(v):
            return ' '.join(t['t'] for t in sorted(v['text'], key=lambda t: (round(t['y']), t['x'])) if L < t['x'] < M)
        hd_ = next((k_ for k_, v in enumerate(rows) if re.search(r'Uncertainties in Question', body_txt_(v))), None)
        if hd_ is not None:
            v = rows[hd_]
            rest_ = [t for t in v['text'] if not (L < t['x'] < M and t['t'] in ('Uncertainties', 'in', 'Question') or
                                                   (L < t['x'] < M and re.fullmatch(r'\d', t['t']) and any(
                                                       o['t'] == 'Question' and abs(o['y'] - t['y']) < 2.5 for o in v['text'])))]
            if not [t for t in rest_ if L < t['x'] < M]:
                rows.pop(hd_)
            else:                                       # the heading shares its row: only its words go
                y_h = min(t['y'] for t in v['text'] if t['t'] == 'Uncertainties')
                v['text'] = [t for t in rest_ if not abs(t['y'] - y_h) < 2.5 or not (L < t['x'] < M)]
            tail_ = rows[hd_:]
            head_ = rows[:hd_]
            tgt_ = None                                 # (A5a 582) the row a piece belongs to: the one whose code it names
            for v in tail_:                             # ('(d) [U4]' -> the U4 point), else after the piece before it
                cd_ = next(('U' + t['t'][2:-1] for t in v['text'] if re.fullmatch(r'\[[UE]\d\]', t['t'])), None)
                v['text'] = [t for t in v['text'] if not re.fullmatch(r'\[[UE]\d\]', t['t'])]   # (A5b 611: 2010-11 name the
                #                                         working '[E3]' / '[E4]' / '[E5]' for the points U3 / U4 / U5)
                v['_umv'] = True                        # (it continues its part's last point: one cell, 529)
                lab_ = v.get('_lab')
                k_ = None
                if cd_:
                    k_ = max((i for i, w in enumerate(head_) if any(cd_ in (t.get('_codes') or ()) for t in w['text'])), default=None)
                elif tgt_ is not None and any(w is tgt_ for w in head_):
                    k_ = next(i for i, w in enumerate(head_) if w is tgt_)
                if k_ is not None:
                    while k_ + 1 < len(head_) and head_[k_ + 1].get('_umv') and head_[k_ + 1].get('_lab') == head_[k_].get('_lab'):
                        k_ += 1                         # (after the pieces already placed there)
                    pl_ = head_[k_].get('_lab') or ''
                    if pl_ != lab_:
                        for t in v['text']:
                            if t['x'] < L and t['t'] == lab_:
                                t['t'] = pl_; t['w'] = round(t['w'] * len(pl_) / max(len(lab_ or ' '), 1), 2)
                        v['_lab'] = pl_
                if k_ is None:
                    k_ = max((i for i, w in enumerate(head_) if w.get('_lab') == lab_), default=None)
                pl_ = lab_ or ''
                while k_ is None and re.search(r'\([a-hivx]{1,4}\)$', pl_):   # (A5a 578, 2012 MJ 52 '(e)(ii) [U5]': the table
                    pl_ = re.sub(r'\([a-hivx]{1,4}\)$', '', pl_)             # has only '(e)') - under the parent part's rows
                    k_ = max((i for i, w in enumerate(head_) if w.get('_lab') == pl_), default=None)
                    if k_ is not None:
                        for t in v['text']:
                            if t['x'] < L and t['t'] == lab_:
                                t['t'] = pl_; t['w'] = round(t['w'] * len(pl_) / max(len(lab_), 1), 2)
                        v['_lab'] = pl_
                if k_ is None:
                    head_.append(v)
                else:
                    head_.insert(k_ + 1, v)
                tgt_ = v
            rows[:] = head_
        rows[:] = [v for v in rows if any(L < t['x'] < M for t in v['text']) or v.get('glyphs') or v.get('figs')
                   or any(t['t'] and t['x'] < L for t in v['text']) and v is rows[0]]   # (a '[U4]'-only line left nothing)
        # Dhruv round 25: rows in the question's order ('(iii) Table' printed before '(i)' in practical schemes)
        order_ = []                      # every part in the paper's order, sub-parts too (round 26: '(ii)' printed before '(i)')
        def _walk(n):
            for c in n.get('parts', []) or []:
                order_.append(c.get('path')); _walk(c)
        _walk(q)
        last_ = -1
        for v in rows:
            m_ = re.match(r'^\d+(\([a-hj-p]\))?(\([ivx]{1,4}\))?', v['_lab'])
            pf_ = m_.group(0) if m_ else ''
            k_ = next((i for i, o in enumerate(order_) if o == pf_), None) if m_ and (m_.group(1) or m_.group(2)) else None
            if k_ is None and m_ and (m_.group(1) or m_.group(2)):
                k_ = next((i for i, o in enumerate(order_) if o and o.startswith(pf_ + '(')), None)
            last_ = k_ if k_ is not None else last_
            v['_k'] = last_
        rows.sort(key=lambda v: v['_k'])
    for v in rows:
        v.pop('_lab', None); v.pop('_k', None)
        if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016:   # (553) a big bracket token over its neighbour
            tx_ = v['text']                                                 # (2015 ON 51 '(0.32 x 10-3)2'): moved clear
            for t in tx_:
                if t['t'] not in ('(', ')') or t.get('s', 11) < 12:
                    continue
                same_ = [o for o in tx_ if o is not t and abs(o['y'] - t['y']) < 3 and o.get('s', 11) >= 9]
                if t['t'] == '(':
                    nx_ = min([o for o in same_ if o['x'] > t['x']], key=lambda o: o['x'], default=None)
                    if nx_ and t['x'] + max(t['w'], 0.33 * t['s']) > nx_['x']:
                        t['x'] = round(nx_['x'] - max(t['w'], 0.33 * t['s']) - 0.3, 2)
                else:
                    for o in tx_:                       # its superscript ('...)2') right of the drawn bracket
                        if o.get('s', 11) < 9 and t['x'] <= o['x'] < t['x'] + 0.34 * t['s'] + 0.3 and abs(o['y'] - t['y']) < 9:
                            o['x'] = round(t['x'] + 0.34 * t['s'] + 0.3, 2)
                    pv_ = max([o for o in same_ if o['x'] < t['x']], key=lambda o: o['x'] + o['w'], default=None)
                    if pv_ and pv_['x'] + pv_['w'] > t['x']:
                        d_ = round(pv_['x'] + pv_['w'] + 0.5 - t['x'], 2)
                        for o in tx_:
                            if o is t or (o['x'] >= t['x'] and abs(o['y'] - t['y']) < 9 and o['x'] - t['x'] < 6 + t['w']):
                                o['x'] = round(o['x'] + d_, 2)
        if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and any(t['t'] in ('#', '\u0336') for t in v['text']):
            for t in v['text']:                   # (A5a 586, 2012 MJ 33 2(b)(ii) '70° # θ # 80°') the PDF's substituted symbol
                if t['t'] == '#' and L < t['x'] < M:   # font prints '≤' as '#' (the page shows '#' too): a range sign
                    t['t'] = '≤'
                elif t['t'] == '\u0336' and L < t['x'] < M:   # (2014 ON 33 'Lmax ̶ Lmin') a lone combining long stroke
                    t['t'] = '–'                  # typed as the minus sign: drawn by us at the baseline ('_'): a minus,
                    bl_ = [o for o in v['text'] if o is not t and o.get('s', 11) >= 9 and abs(o['x'] - t['x']) < 20
                           and 0 < t['y'] - o['y'] < 3]   # on its line's baseline, with its width, clear of the next word
                    if bl_:
                        t['y'] = bl_[0]['y']
                    t['s'] = 11.0; t['w'] = 6.12
                    nx_ = [o for o in v['text'] if o is not t and abs(o['y'] - t['y']) < 3 and o['x'] >= t['x'] - 0.5]
                    if nx_ and min(o['x'] for o in nx_) < t['x'] + 6.12 + 3:
                        d_ = t['x'] + 6.12 + 3 - min(o['x'] for o in nx_)
                        for o in v['text']:
                            if o is not t and abs(o['y'] - t['y']) < 3 and o['x'] >= t['x'] - 0.5 and o['x'] < M:
                                o['x'] = round(o['x'] + d_, 2)
        if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and any(t.get('c') for t in v['text']):
            for t in v['text']:                   # (A5a 585) a full stop printed in red / green (a Word leftover): black, ours
                if t.get('c') and re.fullmatch(r'[.,;:]', t['t']):
                    t.pop('c')
        if al35_:                                 # (r72) bracket pieces drawn whole; a wide formula / a line printed in
            _al_brackets(v)                       # columns flowed at full size onto more lines (never scaled)
            _al_flow(v, L, M)
            _al_greek_gap(v, L, M)
            if int(q['id'].split('_')[1][:4]) < 2015:
                _al_op_gap(v, L, M)
        if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016:
            _al_greek_sub(v, L, M)                # (r74, 602) a sub / superscript after a Greek letter clear of our glyph
            _al_half(v, L, M)                     # (r74, 603) a tiny stacked 1/2 -> '½' at the line's size
            _al_boxbar(v, M)                      # (A5b 619) '│d│' printed with box-drawing bars -> '|d|' (604's look)
            _al_half_big(v, L, M, 1.3)   # (r75, 628) '½' 1.3x the
            #   line's size (Dhruv: 'looks small'); (r77 664, Dhruv: 2010-2019 at the line's size)
        if MP.ALEVEL and q['id'] in AL_FIX:
            _al_fix(v, L, M, AL_FIX[q['id']])     # (r75, 632-633) Cambridge's own slips, approved by Dhruv (data file)
        if MP.ALEVEL and int(q['id'].split('_')[1][:4]) <= 2016:
            _al_marks_w(v, M)                     # (r75, 627) codes in the Marks column at our font's own width
        if any('_it' in l for l in v['lines']):
            v['lines'] = [{k: x for k, x in l.items() if k != '_it'} for l in v['lines']]
        if any('_gd' in t or '_rs' in t or '_cr' in t or '_bd' in t or '_nl' in t or '_codes' in t for t in v['text']):
            v['text'] = [{k: x for k, x in t.items() if k not in ('_gd', '_rs', '_cr', '_bd', '_nl', '_codes')} for t in v['text']]
        if any('_br' in l for l in v['lines']):
            v['lines'] = [{k: x for k, x in l.items() if k != '_br'} for l in v['lines']]
        if MP.CHEM:                               # a page-header box edge of the next page, placed ABOVE the row's top and
            v['lines'] = [l for l in v['lines']   # drawn through the last line of the row before (2013 MJ 33 7(d), 434)
                          if not ((MP._bbox(l['d']) or (0, 0, 0, 1))[3] <= 0)]
    # one part printed in several units ('(c)' continued): no new label for a row that repeats the previous label
    shown_ = None                                # the label last shown (a row between may already have lost its repeat: round 25)
    for b_ in rows:
        lb = [t for t in b_['text'] if t.get('s') == 11.0 and t['x'] < L and t['y'] == 14.0]
        if lb and lb[0]['t'] == shown_:
            b_['text'] = [t for t in b_['text'] if t is not lb[0]]
            b_['cont'] = True
        elif lb or not pre09:
            shown_ = lb[0]['t'] if lb else None   # (2013+: only the row just above, as before)
    if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016:
        # (r70, 529) Dhruv: 'no need for a cell divider after the 6th point - the MS has a new page': a row with no label that
        # starts a new printed page continues the row above (one cell)
        mg_ = []
        for b_ in rows:
            umv_ = b_.pop('_umv', None)
            lb = [t for t in b_['text'] if t.get('s') == 11.0 and t['x'] < L and t['y'] == 14.0]
            body_ = sorted([t for t in b_['text'] if L < t['x'] < M], key=lambda t: (round(t['y']), t['x']))
            pbody_ = [t for t in mg_[-1]['text'] if L < t['x'] < M] if mg_ else []
            pend_ = max([t['y'] for t in pbody_] + [0])
            ended_ = bool(mg_) and any(t['x'] >= M and abs(t['y'] - pend_) < 4 for t in mg_[-1]['text'])
            item_ = bool(body_) and (bool(re.fullmatch(r'[PMADS]|\u2713|\d{1,2}' + (r'|[A-D]\d?(?:/\d)*' if 0 < MP.ALEV_YR <= 2006
                                                                                       else ''), body_[0]['t'])) or all(
                t.get('b') for t in body_ if abs(t['y'] - body_[0]['y']) < 2.5))
            if umv_ and body_:                       # (a numbered piece under a numerator line: '1  %uncertainty = ...';
                f0_ = min(body_, key=lambda t: t['x'])   #  A5a 582: a numerator '1' over 'min E x min m' is no item number)
                item_ = bool(re.fullmatch(r'\d{1,2}', f0_['t'])) and f0_['x'] < L + 12
            if mg_ and not lb and ((b_.get('src') or {}).get('page') != (mg_[-1].get('src') or {}).get('page') or umv_) \
                    and not b_.get('old_portrait') is False and (not ended_ or umv_ or (body_ and body_[0]['t'].lower() == 'or')) \
                    and not item_ and ((body_ and body_[0]['t'].lower() == 'or') or q['id'].split('_')[2].lstrip('0')[:1] not in '35'
                                       or not any(t['x'] >= M and re.fullmatch(r'\(?[A-Z]?\d{1,2}\)?', t['t']) for t in b_['text'])):
                #                                         (r71: only a point's tail, or an 'or' alternative - never a
                #                                          point with a mark of its own, 552)
                a_ = mg_[-1]; dy_ = a_['h']
                if al35_:                                # (r72) the two pieces of one cell: no empty band between them
                    def ebot_(r_):
                        ys_ = [t['y'] + 0.3 * t.get('s', 11) for t in r_['text'] if L < t['x'] < M] + \
                              [b2_[3] for l in r_['lines'] if (b2_ := MP._bbox(l['d'])) and L + 1 < b2_[0] and b2_[2] < M - 1
                               and b2_[3] < r_['h'] - 1] + [f['y'] + f.get('h', 0) for k_ in ('glyphs', 'figs') for f in r_.get(k_) or []]
                        return max(ys_) if ys_ else None
                    def etop_(r_):
                        ys_ = [t['y'] - 0.8 * t.get('s', 11) for t in r_['text'] if L < t['x'] < M] + \
                              [b2_[1] for l in r_['lines'] if (b2_ := MP._bbox(l['d'])) and L + 1 < b2_[0] and b2_[2] < M - 1
                               and b2_[1] > 1] + [f['y'] for k_ in ('glyphs', 'figs') for f in r_.get(k_) or []]
                        return min(ys_) if ys_ else None
                    ab_, bt_ = ebot_(a_), etop_(b_)
                    if ab_ is not None and bt_ is not None and dy_ + bt_ - ab_ > 7:
                        dy_ = round(ab_ + 5 - bt_, 2)
                def colr_(l, h_):
                    bb_ = MP._bbox(l['d'])
                    if bb_ and bb_[3] - bb_[1] < 1.6 and bb_[0] <= 0.5 and bb_[2] >= W - 0.5 and (bb_[1] <= 1 or bb_[3] >= h_ - 1):
                        return True                    # (542) the row's own top / bottom rule: one cell now
                    return bb_ and bb_[2] - bb_[0] < 1 and bb_[1] <= 0.5 and bb_[3] >= h_ - 0.5 and (abs(bb_[0] - (L - 0.3)) < 0.2
                                                                                                or abs(bb_[0] - (M - 0.3)) < 0.2)
                a_['lines'] = [l for l in a_['lines'] if not colr_(l, a_['h'])]
                a_['text'] = a_['text'] + [dict(t, y=round(t['y'] + dy_, 2)) for t in b_['text']]
                a_['lines'] = a_['lines'] + [dict(l, d=_map_path(l['d'], lambda x: x, lambda y, dy_=dy_: y + dy_))
                                             for l in b_['lines'] if not colr_(l, b_['h'])]
                for k_ in ('figs', 'images', 'glyphs'):
                    if b_.get(k_):
                        a_[k_] = (a_.get(k_) or []) + [dict(f, y=round(f['y'] + dy_, 2)) for f in b_[k_]]
                a_['h'] = round(dy_ + b_['h'], 2)
                a_['lines'] += [_rect(L - 0.3, 0, L + 0.3, a_['h']), _rect(M - 0.3, 0, M + 0.3, a_['h'])]
                continue
            mg_.append(b_)
        rows = mg_
    return rows


_AL_OPS = {'=', '+', '×', '±', '≤', '≥', '<', '>', '÷', '≈', '−', '/', '→', '∝'}
_AL_CONN = {'and', 'or', 'of', 'the', 'to', 'a', 'an', 'with', 'in', 'on', 'for', 'from', 'by', 'at', 'be', 'is', 'are', 'if',
            'that', 'than', 'as', 'e.g.', 'i.e.', 'must', 'not', 'should', 'can', 'will', 'between', 'into', 'using', 'use'}


def _al_bands(sg, u, in_marks):
    """(r72) 9702 2010-2016 papers 3 / 5: the printed lines of one sub-row grouped into bands - lines whose ink overlaps
    (a fraction: numerator, bar line, denominator) or lines printed in columns close together (a stacked 'f2 / against / 1/V'
    group). Returns id(line) -> (band, formula?, ink top, ink bottom) and id(line) -> band for the bands that are laid at
    full size as printed (several baselines, drawings, columns): never wrapped word by word, never joined (_al_flow breaks them)."""
    def bd_(lw_):
        return [t for t in lw_ if t not in sg['labs'] and not in_marks(t, u)]
    def base_(lw_):
        return max(lw_, key=lambda t: t.get('s', 11))['y']
    def ink_(lw_):                                   # (sub / superscripts do not tie two text lines together)
        ts_ = [t for t in bd_(lw_) if t.get('s', 11) >= 9] or bd_(lw_) or lw_
        return (min(t['y'] - 0.8 * t.get('s', 11) for t in ts_), max(t['y'] + 0.25 * t.get('s', 11) for t in ts_))
    def cols_(lw_):
        ts_ = sorted(bd_(lw_), key=lambda t: t['x'])
        return sum(1 for p_, n_ in zip(ts_, ts_[1:]) if n_['x'] - (p_['x'] + p_['w']) > 25) >= 2
    bands_ = []
    for lw_ in sg['lines']:
        if not bd_(lw_):
            continue
        i0_, i1_ = ink_(lw_)
        if bands_ and (i0_ < bands_[-1]['y1'] - 0.3 or (
                bands_[-1]['cols'] and i0_ - bands_[-1]['y1'] < 1.2 * max(t.get('s', 11) for t in lw_)
                and (cols_(lw_) or min(t['x'] for t in bd_(lw_)) > bands_[-1]['cx0'] + 5))):   # (an 'or' row / the next stacks under
            b_ = bands_[-1]; b_['lines'].append(lw_); b_['y0'] = min(b_['y0'], i0_); b_['y1'] = max(b_['y1'], i1_)   # the
            b_['cols'] = b_['cols'] or cols_(lw_)    # column group, not a sentence starting at the margin)
        else:
            ts_ = sorted(bd_(lw_), key=lambda t: t['x'])
            cx0_ = ts_[1]['x'] if len(ts_) > 1 and re.fullmatch(r'[A-Z]\d?|\u2713|\d{1,2}\.?', ts_[0]['t']) \
                and ts_[1]['x'] - (ts_[0]['x'] + ts_[0]['w']) >= 5 else ts_[0]['x']
            bands_.append({'lines': [lw_], 'y0': i0_, 'y1': i1_, 'cols': cols_(lw_), 'cx0': cx0_})
            continue
        ts_ = sorted(bd_(lw_), key=lambda t: t['x'])
        b_ = bands_[-1]
        b_['cx0'] = min(b_['cx0'], ts_[1]['x'] if len(ts_) > 1 and re.fullmatch(r'[A-Z]\d?|\u2713|\d{1,2}\.?', ts_[0]['t'])
                        and ts_[1]['x'] - (ts_[0]['x'] + ts_[0]['w']) >= 5 else ts_[0]['x'])
    dr_ = [b_ for l in u['lines'] if (b_ := MP._bbox(l['d'])) and b_[2] - b_[0] < 0.8 * u['w']]
    for bd in bands_:                                # a formula's bars, roots and bracket pieces are part of its ink
        xs_ = [t for lw_ in bd['lines'] for t in bd_(lw_)]
        x0_, x1_ = min(t['x'] for t in xs_) - 3, max(t['x'] + t['w'] for t in xs_) + 3
        for b_ in dr_:
            if bd['y0'] - 2 <= (b_[1] + b_[3]) / 2 <= bd['y1'] + 2 and b_[0] < x1_ and x0_ < b_[2] and b_[3] - b_[1] < 40:
                bd['y0'] = min(bd['y0'], b_[1]); bd['y1'] = max(bd['y1'], b_[3])
        for k2_ in ('glyphs', 'figs', 'images'):
            for f in u.get(k2_) or []:
                if bd['y0'] - 2 <= f['y'] + f.get('h', 0) / 2 <= bd['y1'] + 2 and x0_ < f['x'] + f.get('w', 0) / 2 < x1_:
                    bd['y0'] = min(bd['y0'], f['y']); bd['y1'] = max(bd['y1'], f['y'] + f.get('h', 0))
    band_of_, struct_ = {}, {}
    for k_, bd in enumerate(bands_):
        xs_ = [t for lw_ in bd['lines'] for t in bd_(lw_)]
        x0_, x1_ = min(t['x'] for t in xs_), max(t['x'] + t['w'] for t in xs_)
        bigl_ = [lw_ for lw_ in bd['lines'] if any(t.get('s', 11) >= 9 for t in bd_(lw_))]
        multi_ = len(bigl_) >= 2                     # (a superscript left on the mark's line is no baseline of its own)
        drawn_ = any(bd['y0'] - 1 <= b_[1] and b_[3] <= bd['y1'] + 1 and b_[0] < x1_ and x0_ < b_[2]
                     and not (b_[3] - b_[1] < 2 and any(0.5 <= b_[1] - t['y'] <= 2.6 and t['x'] < b_[2] and b_[0] < t['x'] + t['w']
                                                        for t in xs_))          # (an underline is text decoration)
                     for b_ in dr_) or any(bd['y0'] - 2 <= f['y'] + f.get('h', 0) / 2 <= bd['y1'] + 2
                                           and x0_ - 3 < f['x'] + f.get('w', 0) / 2 < x1_ + 3
                                           for k2_ in ('glyphs', 'figs', 'images') for f in u.get(k2_) or [])
        st_ = multi_ or drawn_ or any(cols_(lw_) for lw_ in bd['lines'])
        for lw_ in bd['lines']:
            pin_ = len(bigl_) < len(bd['lines'])     # (its line may not move: the small piece would stay behind)
            band_of_[id(lw_)] = (k_, multi_ or drawn_, bd['y0'], bd['y1'], min(t['x'] for t in xs_), pin_)
            if st_:
                struct_[id(lw_)] = k_
    return band_of_, struct_


def _al_opens_eq(ts_):
    """(A5a 573) a line that OPENS an equation ('k = ...', '=y-intercept', 'max k =', 'gradient ='): a relation sign among its
    first 4 words with only a short name before it. (A5b 617, 2010 ON 51 'square; penalise >= half a small square.': a
    sentence that has a sign later on is no equation - it continued the line above)"""
    for i_, t in enumerate(ts_[:4]):
        if re.fullmatch(r'[=≤≥<>≈⩽⩾].*|[A-Za-z]{0,3}=.*', t['t']):
            pre_ = ts_[:i_]                       # (the name before the sign: 'k', 'max k', 'y-intercept', 'gradient')
            return not any(re.search(r'[;,.:]$', o['t']) for o in pre_) and len(''.join(o['t'] for o in pre_)) <= 14
    return False


def _al_soft(pl, lw, wrapped, sg, u, in_marks, col_r):
    """(r72) Dhruv: 'use the whole cell width, no need to copy the printed line breaks': does printed line lw continue the
    paragraph of the line above it (pl)? Yes when pl was FULL in its printed column (lw's first word did not fit after it),
    or pl ends a clause (',', 'and', 'e.g.' ...) and lw goes on in lower case; never a new item, a heading, an 'or' line,
    after a ':' heading, or across columns (answer / guidance of a planning table)."""
    ba_ = sorted([t for t in pl if t not in sg['labs'] and not in_marks(t, u)], key=lambda t: t['x'])
    bb_ = sorted([t for t in lw if t not in sg['labs'] and not in_marks(t, u)], key=lambda t: t['x'])
    big_a = [t for t in ba_ if t.get('s', 11) >= 9]; big_b = [t for t in bb_ if t.get('s', 11) >= 9]
    if not big_a or not big_b:
        return False
    s_ = max(t.get('s', 11) for t in big_a)
    ya_ = max(pl, key=lambda t: t.get('s', 11))['y']; yb_ = max(lw, key=lambda t: t.get('s', 11))['y']
    if not (0.95 * s_ <= yb_ - ya_ <= 1.6 * s_):
        return False
    if any(abs(t['y'] - ya_) > 1.5 for t in big_a) or any(abs(t['y'] - yb_) > 1.5 for t in big_b):
        return False
    if bool(big_a[0].get('_gd')) != bool(big_b[0].get('_gd')) or big_a[-1].get('_cr') != big_b[0].get('_cr'):
        return False                                # (another printed column: answer vs guidance)
    def item_(ts_):
        return len(ts_) > 1 and bool(re.fullmatch(r'[A-Z]\d?|✓|\d{1,2}\.?', ts_[0]['t'])) \
            and ts_[1]['x'] - (ts_[0]['x'] + ts_[0]['w']) >= 5
    if 0 < MP.ALEV_YR <= 2006 and re.fullmatch(r'\(\d+ marks?\)[.,;]?', ' '.join(t['t'] for t in big_b)):
        return True                                 # (A7) '(1 mark)' printed right on a line of its own: the note of the line above
    xa0_ = big_a[1]['x'] if item_(big_a) else big_a[0]['x']
    if abs(big_b[0]['x'] - xa0_) > 4 or item_(big_b):
        return False
    f_ = big_b[0]['t']
    if 0 < MP.ALEV_YR <= 2006:                      # (A7) 2003-06 practical tests print lists without full stops: a line
        cn_ = big_a[-1]['t'].endswith(',') or big_a[-1]['t'].lower() in _AL_CONN or big_a[-1]['t'].lower() in (
            'to', 'of', 'in', 'than', 'from', 'and', 'or', 'be', 'is', 'are', 'at', 'with', 'the', 'a', '=', '±', '+', 'x', '×',
            'e.g.', '(e.g.', 'i.e.', '(i.e.')
        if (any(in_marks(t, u) for t in pl) and not cn_) or f_ in ('e.g.', '▪'):   # with the point's mark is its title,
            return False                            # 'e.g.' starts an example, and a new line in capitals / a number starts a new
        ra0_ = max(t['x'] + t['w'] for t in big_a)
        st_ = {}                                    # the text column's start: the leftmost place where a printed line
        for t in sorted(u['text'], key=lambda t: t['x']):   # starts (labels, codes and 'e.g.' are no line starts)
            if t.get('s', 11) >= 9 and t['x'] > 0.06 * u['w'] and not in_marks(t, u) \
                    and not re.fullmatch(r'\(?(?:[a-h]|[ivx]{1,4})\)|e\.g\.|[A-D]\d?(?:/[A-D]?\d)*|\d{1,2}', t['t']):
                st_.setdefault(round(t['y']), round(t['x']))
        cs_ = collections.Counter(st_.values())
        x0c_ = min(list(cs_) or [big_a[0]['x']])
        cn2_ = big_a[-1]['t'].endswith(',') or big_a[-1]['t'].lower() in (
            'to', 'of', 'in', 'than', 'from', 'and', 'or', 'be', 'is', 'are', 'at', 'with', 'the', 'a', 'an', 'for', 'by', 'on',
            'into', 'between', 'e.g.', 'i.e.', '=', '+', '±', 'x', '×')    # ('... when not in use' ends an item: 'use' is a noun)
        mxr_ = max([t['x'] + t['w'] for t in u['text'] if t.get('s', 11) >= 9 and not in_marks(t, u)] + [ra0_])
        if big_a[0]['x'] - x0c_ > 10 and not cn2_ and (ra0_ + 0.25 * s_ + big_b[0]['w'] < mxr_ - 1 or f_.lower() in (
                'use', 'do', 'store', 'keep', 'wear', 'place', 'avoid', 'check', 'measure', 'ensure', 'repeat', 'handle', 'never',
                'always', 'take', 'switch', 'stand', 'fix', 'tap', 'shield', 'screen')):
            #   (the next line's first word would have fitted: the line ended there on purpose, or it starts a new item with
            #    an instruction verb ('... high/low pressure / use safety screens'); a full line wrapped and goes on - 2004 ON
            #    05 'If incorrect, mark the / correct position ...')
            return False                            # (A7 known, 2005 MJ 05 q2 'store source in lead lined box when not in use /
            #                                         do not point source ...') an indented list: each printed line an item
        if re.match(r'[a-z(]', f_) and not cn_ and ra0_ < (col_r or 0.9 * u['w']) - 90:
            return False                            # (a short line, then lower case: the next item of an indented list)
        if (re.match(r'[A-Z]', f_) or re.match(r'\d', f_)) and not cn_:
            return False                            # statement (no join, however full the line above was)
    if f_ in ('•', '-', '–', '*') or re.fullmatch(r'\(?(?:[a-h]|[ivx]{1,4})\)', f_):
        return False
    if all(t.get('b') for t in big_a) or all(t.get('b') for t in big_b):
        return False                                # a bold heading keeps its own line
    ta_ = ' '.join(t['t'] for t in big_a).strip().lower(); tb_ = ' '.join(t['t'] for t in big_b).strip().lower()
    if ta_ in ('or', 'and', 'either', 'either:', 'or:') or tb_ in ('or', 'and', 'or:'):
        return False
    if big_a[-1]['t'].endswith(':'):
        return False
    def colgap_(ts_):                               # (A5a 2012 MJ 51 2(b)) a line printed in columns ('1.70 or 1.699   0.41 or
        k0_ = 1 if item_(ts_) else 0                # 0.415'): an unruled values table, never joined
        return any(b2_['x'] - (a2_['x'] + a2_['w']) > 18 for a2_, b2_ in zip(ts_[k0_:], ts_[k0_ + 1:]))
    def cstarts_(ts_):                              # column starts: words after a gap over 8 pt
        k0_ = 1 if item_(ts_) else 0
        return [b2_['x'] for a2_, b2_ in zip(ts_[k0_:], ts_[k0_ + 1:]) if b2_['x'] - (a2_['x'] + a2_['w']) > 8]
    if colgap_(big_a) or colgap_(big_b) or any(abs(x1_ - x2_) < 1.5 for x1_ in cstarts_(big_a) for x2_ in cstarts_(big_b)):
        return False                                # (the same column start on both lines: a table)
    if re.fullmatch(r'[A-Z][a-z]{2,}\W*', f_) and not big_a[-1]['t'].endswith(',') and big_a[-1]['t'].lower() not in _AL_CONN:
        return False                                # ('... absolute uncertainty' / 'Difference in ...': a statement of its own)
    if _al_opens_eq(big_b):
        return False                                # a line that opens an equation is a statement of its own ('k = ...',
        #                                             'max k = ...'); an '=' later in a running sentence is not (A5a 2012 ON 51)
    if re.search(r'[.!?;]["\u201d\u2019)]*$', big_a[-1]['t']) and big_a[-1]['t'] not in ('e.g.', 'i.e.') \
            and re.match(r'[A-Z"\u201c\u2018]', f_):
        return False                                # a new sentence on a new line stays there (each statement its own line)
    ra_ = max(t['x'] + t['w'] for t in ba_)
    col_r = (big_a[-1]['_cr'] - 5.4) if big_a[-1].get('_cr') else col_r   # (a table cell's text stops 5.4 pt inside its rule)
    if col_r:                                       # the next word (with what is glued to it: '2.7 x 10^7') did not fit
        e_ = big_b[0]['x'] + big_b[0]['w']; k_ = 1
        while k_ < len(bb_) and (bb_[k_]['x'] - e_ <= 0.8 or bb_[k_]['t'] in ('×', '±') or bb_[k_ - 1]['t'] in ('×', '±')):
            e_ = max(e_, bb_[k_]['x'] + bb_[k_]['w']); k_ += 1
        if ra_ + 0.25 * s_ + (e_ - big_b[0]['x']) > col_r - 1.0:
            return True
        if wrapped and ra_ > col_r - 40:
            return True
    if (big_a[-1]['t'].endswith(',') or big_a[-1]['t'].lower() in _AL_CONN) and re.match(r'[a-z(\d]', f_) \
            and not _al_opens_eq(big_b):
        return True
    if ((not re.search(r'[.:;!?]["\u201d\u2019)]*$', big_a[-1]['t']) and re.match(r'\(?[a-z]', f_))
            or (re.fullmatch(r'[a-z][a-z\-]+', big_a[-1]['t']) and re.match(r'\d', f_) and len(big_b) >= 2)) \
            and not _al_opens_eq(big_b):
        return True                                 # (a sentence going on in lower case: '... significant figures' / 'given by')
    return False


def _al_bound(e1, e2):
    """(r72) two neighbouring words that never part at a wrap: glued (no space: '(L-x' + ')', a superscript) or joined by
    an operator ('y = mx + c')."""
    return e2[1] - (e1[1] + e1[0]['w']) <= 0.8 or e1[0]['t'] in _AL_OPS or e2[0]['t'] in _AL_OPS \
        or e1[0]['t'] in ('–', '-') or e2[0]['t'] in ('–', '-') or bool(re.match(r'[–−-]\d', e2[0]['t'])) \
        or (e1[0].get('s', 11) < 9 and e2[1] - (e1[1] + e1[0]['w']) <= 2.0) \
        or (MP.ALEV_YR <= 2009 and bool(re.search(r'[(\[][\u00d7x\u00f7]?$', e1[0]['t']))) \
        or (bool(re.fullmatch(r'[\d.,]+', e1[0]['t'])) and bool(re.fullmatch(r'[a-zA-Z\u03a9\u03bc\u00b0%]{1,3}[.,;)]*', e2[0]['t']))
            and e2[1] - (e1[1] + e1[0]['w']) <= 3.5)   # ('1.4 -1.5', '2 - 5'; a unit 'mA-1 mm-1'; '0.90 s.')


_AL_BR = {0xf8eb: '(', 0xf8ec: '(', 0xf8ed: '(', 0xf8ee: '[', 0xf8ef: '[', 0xf8f0: '[',
          0xf8f6: ')', 0xf8f7: ')', 0xf8f8: ')', 0xf8f9: ']', 0xf8fa: ']', 0xf8fb: ']'}


def _al_brackets(v):
    """(r72, 2015 MJ 52 2(e): 'that last bracket looks broken') a tall bracket printed as Symbol pieces (top / extension /
    bottom, PUA F8EB-F8FB): each piece picture is cut at the character box and the hooks above it were lost. One bracket
    drawn whole from its first piece's top to its last piece's bottom (the font's own proportions)."""
    gs_ = v.get('glyphs') or []
    pcs_ = []
    for g in gs_:
        m_ = re.match(r'g_[A-Za-z0-9]*_([0-9a-f]{4})_', g.get('file', ''))
        if m_ and int(m_.group(1), 16) in _AL_BR:
            pcs_.append((g, _AL_BR[int(m_.group(1), 16)]))
    if not pcs_:
        return
    grs_ = []
    for g, k in sorted(pcs_, key=lambda e: e[0]['y']):
        S_ = g['h'] - 1.0
        t_, b_ = g['y'] + 0.5 - 0.127 * S_, g['y'] + 0.5 + 0.881 * S_
        cd_ = int(re.match(r'g_[A-Za-z0-9]*_([0-9a-f]{4})_', g['file']).group(1), 16)
        top_ = cd_ in (0xf8eb, 0xf8ee, 0xf8f6, 0xf8f9)    # a top piece starts a bracket, a bottom piece ends it (two
        hit_ = None if top_ else next((r_ for r_ in grs_ if r_['k'] == k and not r_['end'] and abs(r_['x'] - g['x']) < 1.5   # brackets
                                       and t_ <= r_['y1'] + 3 and b_ >= r_['y0'] - 3), None)   # stacked: two, not one tall)
        if hit_:
            hit_['y0'] = min(hit_['y0'], t_); hit_['y1'] = max(hit_['y1'], b_); hit_['g'].append(g)
        else:
            hit_ = {'k': k, 'x': g['x'], 'S': S_, 'y0': t_, 'y1': b_, 'g': [g], 'end': False}; grs_.append(hit_)
        if cd_ in (0xf8ed, 0xf8f0, 0xf8f8, 0xf8fb):
            hit_['end'] = True
    drop_ = {id(g) for r_ in grs_ for g in r_['g']}
    v['glyphs'] = [g for g in gs_ if id(g) not in drop_]
    bars_ = []
    for r_ in grs_:
        S_, x_ = r_['S'], r_['x'] + 0.5
        sw_ = round(0.048 * S_, 2); y0_ = r_['y0'] + sw_ / 2; y1_ = r_['y1'] - sw_ / 2; H_ = y1_ - y0_
        cds_ = {int(re.match(r'g_[A-Za-z0-9]*_([0-9a-f]{4})_', g['file']).group(1), 16) for g in r_['g']}
        if cds_ <= {0xf8ef, 0xf8fa, 0xf8ec, 0xf8f7}:   # (A5a 594, 2013 ON 36 '|b| in range') extension pieces only - no
            bars_.append((x_ + 0.19 * S_, (r_['y0'] + r_['y1']) / 2))   # top, no bottom: an absolute-value bar (r74 604:
            continue                                     # written as the character '|', tight to its letter, below)
        if r_['k'] in '[]':
            xs_, xh_ = (x_ + 0.024 * S_, x_ + 0.342 * S_) if r_['k'] == '[' else (x_ + 0.336 * S_, x_ + 0.02 * S_)
            d_ = f'M{xh_:.2f} {y0_:.2f}L{xs_:.2f} {y0_:.2f}L{xs_:.2f} {y1_:.2f}L{xh_:.2f} {y1_:.2f}'
        else:
            xs_, xt_ = (x_ + 0.064 * S_, x_ + 0.43 * S_) if r_['k'] == '(' else (x_ + 0.318 * S_, x_ - 0.05 * S_)
            pts_ = []                                 # the curve as short straight pieces (every path stays M / L: its
            for i_ in range(17):                      # box is known to the layout passes)
                c_ = i_ / 16.0
                bx_ = (1 - c_) ** 3 * xt_ + 3 * (1 - c_) ** 2 * c_ * xs_ + 3 * (1 - c_) * c_ ** 2 * xs_ + c_ ** 3 * xt_
                by_ = (1 - c_) ** 3 * y0_ + 3 * (1 - c_) ** 2 * c_ * (y0_ + 0.22 * H_) + 3 * (1 - c_) * c_ ** 2 * (y1_ - 0.22 * H_) + c_ ** 3 * y1_
                pts_.append(f'{bx_:.2f} {by_:.2f}')
            d_ = 'M' + 'L'.join(pts_)
        v['lines'].append({'d': d_, 'stroke': '#000000', 'sw': sw_, 'fill': 'none', '_br': r_['k']})
    tx_ = v['text']
    for k_, (bx_, by_) in enumerate(sorted(bars_)):
        ln_ = [t for t in tx_ if t.get('s', 11) >= 9 and abs(t['y'] - 0.35 * t.get('s', 11) - by_) < 7]
        if not ln_:
            continue
        base_ = min(ln_, key=lambda t: abs(t['x'] - bx_))
        s_ = base_.get('s', 11); bw_ = round(0.26 * s_, 2)
        rt_ = [t for t in ln_ if t['x'] >= bx_ - 1]
        lf_ = [t for t in ln_ if t['x'] + t['w'] <= bx_ + 1]
        opening_ = k_ % 2 == 0
        if opening_ and rt_:
            nx_ = min(rt_, key=lambda t: t['x'])
            x_ = nx_['x'] - bw_ - 0.6
        elif lf_:
            pv_ = max(lf_, key=lambda t: t['x'] + t['w'])
            x_ = pv_['x'] + pv_['w'] + 0.6
            nxt_ = [t for t in ln_ if t['x'] > x_ - 0.5]
            if nxt_ and min(t['x'] for t in nxt_) != x_ + bw_ + 3.0:   # (one space after the closing bar)
                d_ = x_ + bw_ + 3.0 - min(t['x'] for t in nxt_)
                for t in nxt_:
                    t['x'] = round(t['x'] + d_, 2)
        else:
            x_ = bx_ - bw_ / 2
        tx_.append(dict(base_, t='|', x=round(x_, 2), w=bw_, s=s_, f='sans', **{'i': 0}))
        tx_[-1].pop('i', None); tx_[-1].pop('b', None)


def _al_boxbar(v, M):
    """(A5b 619, 2011 MJ 33 2(d) 'second value of │d│ < first value of │d│') absolute-value bars printed as the box-drawing
    character U+2502 (drawn tall and wide in our font): written as '|' tight to its letter, one space after (as 604)."""
    tx_ = v['text']
    for l in list(v.get('lines') or []):         # (A5b 619b, 2011 ON 34 1(e) 'Value of |b|') the bars drawn as one path of
        m_ = re.fullmatch(r'M([\d.]+) ([\d.]+)L([\d.]+) ([\d.]+)M([\d.]+) ([\d.]+)L([\d.]+) ([\d.]+)', l['d'])   # two
        if not m_:                                # upright strokes around a letter: the character '|' (604's look)
            continue
        xa_, ya_, xb_, yb_, xc_, yc_, xd_, yd_ = map(float, m_.groups())
        if abs(xa_ - xb_) > 0.3 or abs(xc_ - xd_) > 0.3 or not 8 < yb_ - ya_ < 18 or abs(ya_ - yc_) > 1 or not 3 < xc_ - xa_ < 30:
            continue
        ins_ = [t for t in tx_ if xa_ < t['x'] and t['x'] + t['w'] < xc_ + 1 and ya_ < t['y'] < yb_ + 2 and t.get('s', 11) >= 9]
        if not ins_:
            continue
        s_ = ins_[0].get('s', 11); bw_ = round(0.26 * s_, 2); by_ = ins_[0]['y']
        x0_ = min(t['x'] for t in ins_); x1_ = max(t['x'] + t['w'] for t in ins_)
        nxt_ = [t for t in tx_ if abs(t['y'] - by_) < 2.5 and t['x'] >= x1_ - 0.5 and t not in ins_ and t['x'] < M]
        tx_.append(dict(ins_[0], t='|', x=round(x0_ - bw_ - 0.6, 2), w=bw_, f='sans'))
        tx_.append(dict(ins_[0], t='|', x=round(x1_ + 0.6, 2), w=bw_, f='sans'))
        for t in tx_[-2:]:
            t.pop('i', None); t.pop('b', None)
        if nxt_:
            d_ = x1_ + 0.6 + bw_ + 3.0 - min(t['x'] for t in nxt_)
            for t in nxt_:
                t['x'] = round(t['x'] + d_, 2)
        v['lines'].remove(l)
    if not any(t['t'].startswith('│') for t in tx_):
        return
    lines_ = {}
    for t in tx_:
        if t['x'] < M and t.get('s', 11) >= 9:
            lines_.setdefault(round(t['y']), []).append(t)
    for ln_ in lines_.values():
        ln_.sort(key=lambda t: t['x'])
        k_ = 0
        for i_, t in enumerate(ln_):
            if not t['t'].startswith('│'):
                continue
            s_ = t.get('s', 11); bw_ = round(0.26 * s_, 2); rest_ = t['t'][1:]
            t['t'] = '|' + rest_; t['w'] = round(bw_ + 0.278 * s_ * len(rest_), 2)
            if k_ % 2 == 0 and i_ + 1 < len(ln_):          # opening: tight before its letter
                t['x'] = round(ln_[i_ + 1]['x'] - bw_ - 0.6, 2)
            elif i_ > 0:                                    # closing: tight after it, one space before the next word
                t['x'] = round(ln_[i_ - 1]['x'] + ln_[i_ - 1]['w'] + 0.6, 2)
                if i_ + 1 < len(ln_):
                    d_ = t['x'] + t['w'] + 3.0 - ln_[i_ + 1]['x']
                    for o in ln_[i_ + 1:]:
                        o['x'] = round(o['x'] + d_, 2)
            k_ += 1


def _al_flow(v, L, M):
    """(r72) Dhruv: 'if you need an extra line take it - never squeeze or scale': a band laid at full size as printed (a
    formula, a line printed in columns, 'f2 / against / 1/V' stacks) that runs past the Answer cell is flowed: its column
    gaps closed up to 14 pt, its blocks (never split) moved onto new lines under the first; a block still too wide breaks
    before a top-level '=' (not inside a bracket), the new line starting under the first '='. Everything below moves down."""
    R_ = M - 5.0
    bds_ = {}
    for t in v['text']:
        if t.get('_bd') and L < t['x']:              # (a superscript pushed past the cell edge belongs to it too: '10^2c')
            bds_.setdefault(t['_bd'], []).append(t)
    for key_ in sorted(bds_, key=lambda k_: min(t['y'] for t in bds_[k_])):
        ts_ = bds_[key_]
        y0_ = min(t['y'] - 0.8 * t.get('s', 11) for t in ts_); y1_ = max(t['y'] + 0.25 * t.get('s', 11) for t in ts_)
        H0_ = y1_ - y0_
        lns_ = [l for l in v['lines'] if (b_ := MP._bbox(l['d'])) and y0_ - 1.5 <= (b_[1] + b_[3]) / 2 <= y1_ + 1.5
                and L + 1 < b_[0] and b_[0] < M + 60 and not (b_[1] <= 0.6 and b_[3] >= v['h'] - 0.6)
                and b_[3] - b_[1] < H0_ + 16 and b_[2] - b_[0] < 0.8 * (M - L)]   # (a tall bracket is the formula's)
        gls_ = [g for g in v.get('glyphs') or [] if y0_ - 2 <= g['y'] + g['h'] / 2 <= y1_ + 2 and L < g['x'] < M + 60]
        items_ = [('t', t, t['x'], t['x'] + t['w']) for t in ts_] + \
                 [('l', l, MP._bbox(l['d'])[0], MP._bbox(l['d'])[2]) for l in lns_] + [('g', g, g['x'], g['x'] + g['w']) for g in gls_]
        if max(e_[3] for e_ in items_) <= R_ + 0.5:
            continue
        ys_ = [y0_, y1_] + [MP._bbox(l['d'])[1] for l in lns_] + [MP._bbox(l['d'])[3] for l in lns_] + \
              [g['y'] + 0.1 * g['h'] for g in gls_] + [g['y'] + 0.85 * g['h'] for g in gls_]
        y0_, y1_ = min(ys_), max(ys_)
        H_ = y1_ - y0_
        spans_, stk_ = [], []                        # bracket pairs: a '=' inside is not top level
        brs_ = sorted([(MP._bbox(l['d'])[0], l['_br']) for l in lns_ if l.get('_br')] +
                      [(t['x'], t['t']) for t in ts_ if t['t'] in ('(', ')', '[', ']') and t.get('s', 11) >= 13])
        for x_, k_ in brs_:
            if k_ in '([':
                stk_.append(x_)
            elif stk_:
                spans_.append((stk_.pop(), x_))
        blocks_ = []
        for e_ in sorted(items_, key=lambda e_: e_[2]):
            if blocks_ and (e_[2] - blocks_[-1]['x1'] < 7 or any(a_ < e_[2] < b_ for a_, b_ in spans_)):
                blocks_[-1]['it'].append(e_); blocks_[-1]['x1'] = max(blocks_[-1]['x1'], e_[3])
            else:
                blocks_.append({'x0': e_[2], 'x1': e_[3], 'it': [e_]})
        code_ = len(blocks_) > 1 and len(blocks_[0]['it']) == 1 and blocks_[0]['it'][0][0] == 't' and \
            re.fullmatch(r'[A-Z]\d?|✓|\d{1,2}\.?', blocks_[0]['it'][0][1]['t'])
        xh_ = blocks_[1]['x0'] if code_ else blocks_[0]['x0']
        pieces_ = []
        for b_ in blocks_:                           # a block wider than the cell: cut before its top-level '='
            eqs_ = sorted(e_[2] for e_ in b_['it'] if e_[0] == 't' and e_[1]['t'] == '=' and e_[1].get('s', 11) >= 9
                          and not any(a_ < e_[2] < c_ for a_, c_ in spans_))
            if b_['x1'] - b_['x0'] > R_ - xh_ and eqs_:
                cuts_ = [b_['x0']] + [x_ for x_ in eqs_ if x_ > b_['x0'] + 1] + [1e9]
                for a_, c_ in zip(cuts_, cuts_[1:]):
                    it_ = [e_ for e_ in b_['it'] if a_ <= e_[2] < c_ or (a_ == b_['x0'] and e_[2] < a_)]
                    if it_:
                        pieces_.append({'x0': min(e_[2] for e_ in it_), 'x1': max(e_[3] for e_ in it_), 'it': it_, 'eq': a_ != b_['x0']})
            else:
                pieces_.append(dict(b_, eq=False))
        xeq_ = None; cur_ = None; row_ = 0; nrow_ = 0
        for k_, p_ in enumerate(pieces_):
            w_ = p_['x1'] - p_['x0']
            if cur_ is None:
                nx_ = p_['x0']
            else:
                g_ = min(p_['x0'] - pieces_[k_ - 1]['x1'], 14.0)
                nx_ = cur_ + max(g_, 0.0)
                if nx_ + w_ > R_ and nrow_ > (1 if code_ and row_ == 0 else 0):
                    row_ += 1; nrow_ = 0
                    nx_ = xeq_ if (p_['eq'] and xeq_ is not None) else xh_
            dx_ = nx_ - p_['x0']; dy_ = row_ * (H_ + 6)
            for kind_, o_, _, _ in p_['it']:
                if kind_ == 't':
                    o_['x'] = round(o_['x'] + dx_, 2); o_['y'] = round(o_['y'] + dy_, 2)
                    if o_['t'] == '=' and xeq_ is None and not any(a_ < o_['x'] - dx_ < c_ for a_, c_ in spans_):
                        xeq_ = o_['x']
                elif kind_ == 'l':
                    o_['d'] = _map_path(o_['d'], lambda x, d=dx_: x + d, lambda y, d=dy_: y + d)
                else:
                    o_['x'] = round(o_['x'] + dx_, 2); o_['y'] = round(o_['y'] + dy_, 2)
            cur_ = nx_ + w_; nrow_ += 1
        if row_ == 0:
            continue
        add_ = row_ * (H_ + 6)
        moved_ = {id(e_[1]) for p_ in pieces_ for e_ in p_['it']}
        for t in v['text']:
            if id(t) not in moved_ and t['y'] - 0.8 * t.get('s', 11) >= y1_ - 0.5:
                t['y'] = round(t['y'] + add_, 2)
        h0_ = v['h']
        nl_ = []
        for l in v['lines']:
            b_ = MP._bbox(l['d'])
            if id(l) in moved_ or not b_:
                nl_.append(l)
            elif b_[2] - b_[0] < 1.0 and b_[1] <= 0.6 and b_[3] >= h0_ - 0.6:
                nl_.append(dict(l, d=_map_path(l['d'], lambda x: x, lambda y: y if y < 1 else y + add_)))   # the cell's sides
            elif b_[1] >= y1_ - 0.5:
                nl_.append(dict(l, d=_map_path(l['d'], lambda x: x, lambda y: y + add_)))
            else:
                nl_.append(l)
        v['lines'] = nl_
        for k2_ in ('glyphs', 'figs'):
            for f in v.get(k2_) or []:
                if id(f) not in moved_ and f['y'] >= y1_ - 0.5:
                    f['y'] = round(f['y'] + add_, 2)
        v['h'] = round(v['h'] + add_, 2)


_AL_GREEK_W = {'Δ': 0.668, 'Θ': 0.778, 'Λ': 0.668, 'Σ': 0.618, 'Φ': 0.798, 'Ψ': 0.835, 'Ω': 0.748, 'α': 0.578, 'β': 0.575,
               'γ': 0.500, 'δ': 0.557, 'ε': 0.446, 'ζ': 0.441, 'η': 0.556, 'θ': 0.556, 'κ': 0.500, 'λ': 0.500, 'μ': 0.576,
               'ν': 0.500, 'ξ': 0.448, 'π': 0.690, 'ρ': 0.569, 'σ': 0.617, 'τ': 0.395, 'υ': 0.547, 'φ': 0.648, 'χ': 0.525,
               'ψ': 0.713, 'ω': 0.781}     # advance widths of our font (Liberation Sans), per em


def _al_greek_sub(v, L, M):
    """(r74, 602, 2014 MJ 51 '5g / 28 pi2' - 'that 2 looks odd'): a lone Greek letter printed in a symbol font larger than its
    line (pi at 13.9 pt among 10.9 pt words) is drawn at the line's size; a sub / superscript right after it (pi2, eps0,
    theta1, lambda max) moves clear of what our font draws, with the rest of its line when there is room."""
    tx_ = v['text']
    for t in sorted([t for t in tx_ if len(t['t']) == 1 and t['t'] in _AL_GREEK_W and L < t['x'] < M], key=lambda t: t['x']):
        s_ = t.get('s', 11)
        nb_ = [o.get('s', 11) for o in tx_ if o is not t and abs(o['y'] - t['y']) < 2 and o.get('s', 11) >= 9
               and abs(o['x'] - t['x']) < 80]
        if s_ >= 9 and nb_ and s_ > 1.15 * max(nb_):
            s_ = round(max(nb_), 2); t['s'] = s_
        ours_ = _AL_GREEK_W[t['t']] * s_
        sub_ = [o for o in tx_ if o.get('s', 11) < 9 and t['x'] + 0.4 * max(t['w'], 1) <= o['x'] < t['x'] + ours_ + 0.8
                and -0.75 * s_ < o['y'] - t['y'] < 0.4 * s_]
        if not sub_ or s_ < 9:
            continue
        d_ = t['x'] + ours_ + 0.4 - min(o['x'] for o in sub_)
        if d_ <= 0.05:
            continue
        x0_ = min(o['x'] for o in sub_) - 0.01
        mv_ = [o for o in tx_ if o is not t and o['x'] >= x0_ and o['x'] < M and (
            abs(o['y'] - t['y']) < 1.5 or (o.get('s', 11) < 9 and -0.75 * s_ < o['y'] - t['y'] < 0.4 * s_))]
        if max(o['x'] + o['w'] for o in mv_) + d_ > M - 2:
            mv_ = [o for o in mv_ if o.get('s', 11) < 9 and o['x'] < t['x'] + ours_ + 3]   # (no room: the script alone)
        for o in mv_:
            o['x'] = round(o['x'] + d_, 2)
        t['w'] = round(max(t['w'], ours_), 2)


def _al_tw(t, f, s, b=False):
    """Our font's width of a word: the metrics know Latin-1 only; a Greek letter takes its own width (_AL_GREEK_W), any
    other character 0.6 em (r75: 'ωa' measured 3 pt put '½' over it)."""
    from ms_maths import text_width as tw0_
    if all(ord(ch) < 256 for ch in t):
        return tw0_(t, f, s, b)
    return round(sum(tw0_(ch, f, s, b) if ord(ch) < 256 else _AL_GREEK_W.get(ch, 0.6) * s for ch in t), 2)


def _al_itab_flat(v, L, M):
    """(r75, 629, 2010 MJ 51 2(b) 'the number below in each cell: move it up, widen that column, remove the empty space'):
    a small values table inside an answer (612, rules kept) printed with narrow columns, so '330 or' / '333' wrapped in
    every cell. Our layout: each cell on one line, a column as wide as its widest cell, the rows one line high; what is
    under the table moves up by the height saved. Nothing changes when no cell wraps."""
    its_ = [l for l in v['lines'] if l.get('_it')]
    for l in its_:
        l.pop('_it', None)
    pcs_ = [b_ for l in its_ for pc_ in (re.findall(r'M[^M]+', l['d']) or [l['d']]) if (b_ := MP._bbox(pc_))]
    vx_ = MP._cluster([(b_[0] + b_[2]) / 2 for b_ in pcs_ if b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 8])
    hy_ = MP._cluster([(b_[1] + b_[3]) / 2 for b_ in pcs_ if b_[3] - b_[1] < 1.6 and b_[2] - b_[0] > 8])
    if len(vx_) < 2 or len(hy_) < 2:
        return
    X_, Y_ = sorted(vx_), sorted(hy_)
    inb_ = lambda t: X_[0] < t['x'] < X_[-1] and Y_[0] < t['y'] < Y_[-1] + 2
    tx_ = [t for t in v['text'] if inb_(t)]
    cells_, wrap_ = {}, False
    for t in tx_:
        i_ = max(k for k in range(len(X_) - 1) if t['x'] >= X_[k] - 0.5)
        j_ = max([k for k in range(len(Y_) - 1) if t['y'] > Y_[k]] or [0])
        cells_.setdefault((i_, j_), []).append(t)
    lines_ = {}
    for k_, ts_ in cells_.items():
        ls_ = []
        for t in sorted(ts_, key=lambda t: (t['y'], t['x'])):
            if ls_ and abs(ls_[-1][0]['y'] - t['y']) < 2:
                ls_[-1].append(t)
            else:
                ls_.append([t])
        lines_[k_] = [sorted(l_, key=lambda t: t['x']) for l_ in ls_]
        wrap_ = wrap_ or len(ls_) > 1
    if not wrap_:
        return
    pad_ = {i: min([l_[0][0]['x'] - X_[i] for (i2, _), l_ in lines_.items() if i2 == i] or [4.0]) for i in range(len(X_) - 1)}
    flat_, need_ = {}, collections.defaultdict(float)
    for (i, j), ls_ in lines_.items():
        x_, out_ = 0.0, []
        for n_, l_ in enumerate(ls_):
            x0_ = l_[0]['x']
            if n_:
                x_ += 0.28 * l_[0].get('s', 11)
            for t in l_:
                out_.append((t, x_ + t['x'] - x0_))
            x_ = out_[-1][1] + _al_tw(l_[-1]['t'], l_[-1].get('f', 'sans'), l_[-1].get('s', 11), bool(l_[-1].get('b')))
        flat_[(i, j)] = out_
        need_[i] = max(need_[i], x_ + 2 * pad_[i])
    nX_ = [X_[0]]
    for i in range(len(X_) - 1):
        nX_.append(nX_[-1] + max(X_[i + 1] - X_[i], need_[i]))
    if nX_[-1] > M - 6:
        return                                    # one line per cell does not fit the Answer column: as printed
    one_ = [Y_[j + 1] - Y_[j] for j in range(len(Y_) - 1) if all(len(ls_) == 1 for (i, j2), ls_ in lines_.items() if j2 == j)]
    pit_ = [ls_[1][0]['y'] - ls_[0][0]['y'] for ls_ in lines_.values() if len(ls_) > 1]
    nY_ = [Y_[0]]
    for j in range(len(Y_) - 1):
        nl_ = max([len(ls_) for (i, j2), ls_ in lines_.items() if j2 == j] or [1])
        nY_.append(nY_[-1] + max(16.0, min(one_) if one_ else Y_[j + 1] - Y_[j] - (nl_ - 1) * min(pit_)))
    for (i, j), out_ in flat_.items():
        b0_ = (nY_[j + 1] - nY_[j]) / 2 + 0.35 * lines_[(i, j)][0][0].get('s', 11)   # one line, centred in its row
        for t, dx_ in out_:
            t['x'] = round(nX_[i] + pad_[i] + dx_, 2); t['y'] = round(nY_[j] + b0_, 2)
    dy_ = Y_[-1] - nY_[-1]
    for t in v['text']:
        if t not in tx_ and t['y'] > Y_[-1] + 2:
            t['y'] = round(t['y'] - dy_, 2)
    for k_ in ('figs', 'glyphs', 'images'):
        for f in v.get(k_) or []:
            if f['y'] > Y_[-1]:
                f['y'] = round(f['y'] - dy_, 2)
    keep_ = []
    for l in v['lines']:
        if any(l is o for o in its_):
            continue
        bb_ = MP._bbox(l['d'])
        if bb_ and bb_[1] >= Y_[-1] - 0.5 and dy_:
            l = dict(l, d=_map_path(l['d'], lambda x: x, lambda y: y - dy_))
        keep_.append(l)
    keep_ += [_rect(x - 0.25, nY_[0] - 0.25, x + 0.25, nY_[-1] + 0.25, '#000000') for x in nX_]
    keep_ += [_rect(nX_[0] - 0.25, y - 0.25, nX_[-1] + 0.25, y + 0.25, '#000000') for y in nY_]
    v['lines'] = keep_


def _al_fix(v, L, M, fx):
    """(r75, 632-633) Cambridge's own slips in a 9702 scheme, corrected as Dhruv decided (pipeline/alevel_ms_fix.json):
    'lines': a printed line's words, old -> new (a blank glyph where a range sign belongs, a wrong count): new words are
    placed in the line's style, what follows moves right; 'marks': the mark beside the first line of the sub-row whose
    answer starts with the given words (a point Cambridge printed without its [1])."""
    main_ = sorted([t for t in v['text'] if L < t['x'] < M and t.get('s', 11) >= 9], key=lambda t: (t['y'], t['x']))
    lines_ = []
    for t in main_:
        if lines_ and abs(lines_[-1][0]['y'] - t['y']) < 1.5:
            lines_[-1].append(t)
        else:
            lines_.append([t])
    for old_, new_ in fx.get('lines', []):
        ln_ = next((sorted(l_, key=lambda t: t['x']) for l_ in lines_
                    if ' '.join(t['t'] for t in sorted(l_, key=lambda t: t['x'])) == old_), None)
        if ln_ is None:
            continue
        ow_, nw_ = [t['t'] for t in ln_], new_.split(' ')
        y_ = ln_[0]['y']
        def shift_(x0_, d_):
            for o in v['text']:
                dy_ = o['y'] - y_
                if o['x'] >= x0_ - 0.01 and o['x'] < M and ((o.get('s', 11) >= 9 and abs(dy_) < 1.5)
                                                            or (o.get('s', 11) < 9 and -7 < dy_ < 4.5)):
                    o['x'] = round(o['x'] + d_, 2)
        ops_ = difflib.SequenceMatcher(None, ow_, nw_, autojunk=False).get_opcodes()
        for tag_, i1, i2, j1, j2 in reversed(ops_):    # (right to left: earlier positions stay valid)
            if tag_ == 'equal':
                continue
            if tag_ == 'replace' and i2 - i1 == j2 - j1:
                for k_ in range(i2 - i1):
                    t = ln_[i1 + k_]
                    w_ = _al_tw(nw_[j1 + k_], t.get('f', 'sans'), t.get('s', 11), bool(t.get('b')))
                    shift_(t['x'] + 0.5, round(w_ - t['w'], 2))
                    t['t'], t['w'] = nw_[j1 + k_], round(w_, 2)
            elif tag_ == 'insert':
                prv_ = ln_[i1 - 1] if i1 else None
                st_ = prv_ or ln_[0]
                x_ = (prv_['x'] + prv_['w'] + 3.06) if prv_ else ln_[0]['x']
                sub_ = [o for o in v['text'] if prv_ is not None and o.get('s', 11) < 9 and -7 < o['y'] - y_ < 4.5
                        and prv_['x'] + prv_['w'] - 0.5 <= o['x'] < x_]   # (a subscript right after the word: after it)
                if sub_:
                    x_ = max(o['x'] + o['w'] for o in sub_) + 3.06
                add_ = []
                for w0_ in nw_[j1:j2]:
                    w_ = _al_tw(w0_, 'sans', st_.get('s', 11))
                    add_.append({'t': w0_, 'x': round(x_, 2), 'y': y_, 'w': round(w_, 2), 's': st_.get('s', 11), 'f': 'sans'})
                    x_ += w_ + 3.06
                if i1 < len(ln_):                     # the next word right after it: a printed blank gap closes
                    shift_(ln_[i1]['x'], round(x_ - ln_[i1]['x'], 2))
                v['text'] += add_
            else:
                return                                # (a deletion / uneven replace: not a slip this table describes)
    for pre_, mk_ in fx.get('marks', []):
        if not main_ or not ' '.join(t['t'] for t in sorted(lines_[0], key=lambda t: t['x'])).startswith(pre_):
            continue
        y0_ = lines_[0][0]['y']
        cur_ = [t for t in v['text'] if t['x'] >= M - 1 and re.fullmatch(r'\d{1,2}', t['t'])]
        w_ = _al_tw(mk_, 'sans', 11.0)
        if cur_:
            c_ = min(cur_, key=lambda t: t['y'])
            r_ = c_['x'] + c_['w']
            c_.update({'t': mk_, 'w': round(w_, 2), 'x': round(r_ - w_, 2)})
        else:
            v['text'].append({'t': mk_, 'x': round(M + (v['w'] - M) - 6.0 - w_, 2), 'y': y0_, 'w': round(w_, 2), 's': 11.0,
                              'f': 'sans', 'b': 0})


def _al_marks_w(v, M):
    """(r75, 627, 2011 MJ 42 11(a) '(M1) (A1) should be in our font and size', 2013 ON 41 q10 'B1 B2 look a different
    font'): a code keeps the printed font's width, and the SVG draws it with that width (textLength), so '(M1)' was
    stretched 19 % and 'B1' squeezed 4 %. Codes and marks in the Marks column take our font's own width, right edge kept."""
    from ms_maths import text_width as tw_
    for t in v['text']:
        if t['x'] < M - 1 or len(t['t']) < 2 or not MARK_RE.match(t['t']):
            continue
        n_ = round(tw_(t['t'], t.get('f', 'sans'), t.get('s', 11), bool(t.get('b'))), 2)
        if n_ > 0 and abs(n_ - t.get('w', 0)) > 0.05:
            t['x'] = round(t['x'] + t.get('w', 0) - n_, 2)
            t['w'] = n_


def _al_half_big(v, L, M, k0=1.3):
    """(r75, 628, 2012 ON 51 2(d)(ii) 'still 1/2 looks small, this is what I want', 2016 MJ 23 3(b)): our font's '½' is
    drawn small (its digits about half the line's figures). Every '½' in the Answer column is drawn at 1.3x its line's size,
    a token holding it ('½mv') split around it; what follows on its line moves right by the extra width."""
    K0_ = k0                                        # (Dhruv r80: 1.3 in all years)
    tg_ = [t for t in v['text'] if '½' in t['t'] and L < t['x'] < M and not t.get('_hb')]   # (r81, 672) scripts too:
    #   the '–½' power printed at 7 pt (2009 MJ 32 1(d) 'looks very small, increase it a bit') - 1.3x as every '½'
    for t in tg_:                                   # one size in the cell: a full line (no room to grow) keeps every '½'
        ln_ = [o for o in v['text'] if L < o['x'] < M and abs(o['y'] - t['y']) <= 8]   # of the cell at the size it fits
        n_ = sum(o['t'].count('½') for o in ln_ if o in tg_ and abs(o['y'] - t['y']) < 1.5)
        sl_ = M - 4 - max(o['x'] + o.get('w', 0) for o in ln_)
        K0_ = min(K0_, max(1.0, 1 + max(0.0, sl_) / (n_ * 0.834 * t.get('s', 11))))
    for t in tg_:
        if t not in v['text']:
            continue
        s_ = t.get('s', 11); f_ = t.get('f', 'sans'); b_ = bool(t.get('b'))
        K_ = K0_
        bits_ = [b for b in re.split(r'(½)', t['t']) if b]
        x_, new_ = t['x'], []
        for b in bits_:
            if b == '½':
                w_ = round(0.834 * s_ * K_, 2)
                new_.append(dict(t, t='½', x=round(x_, 2), s=round(s_ * K_, 2), w=w_, _hb=1))
            else:
                w_ = round(_al_tw(b, f_, s_, b_), 2)
                new_.append(dict(t, t=b, x=round(x_, 2), w=w_, _hb=1))
            x_ += w_
        d_ = round(x_ - (t['x'] + t.get('w', 0)), 2)
        i_ = v['text'].index(t)
        if d_ > 0:
            for o in v['text']:
                dy_o = o['y'] - t['y']             # its line: words and a fraction's parts (|dy| <= 8), its own scripts
                sc_ = t.get('s', 11) < 9                   # (672) a script '½': its base line lies below it
                if o is not t and o['x'] > t['x'] + 0.5 and o['x'] < M and (                # (not the line above's /
                        (o.get('s', 11) >= 9 and (-2 < dy_o <= 8 if sc_ else abs(dy_o) <= 8))
                        or (o.get('s', 11) < 9 and (abs(dy_o) < 2.5 if sc_ else -7 < dy_o < 4.5))):   # below's)
                    o['x'] = round(o['x'] + d_, 2)
            for l in v.get('lines', []):          # an underline / fraction bar right of it on its line moves too
                pcs_ = re.findall(r'M[^M]+', l['d']) if not re.search(r'[CcQqSsAa]', l['d']) else [l['d']]
                out_ = []                         # (bars printed as ONE path: each piece decided on its own)
                for pc_ in pcs_:
                    bb_ = MP._bbox(pc_)
                    if bb_ and bb_[0] > t['x'] + 0.5 and bb_[2] < M - 1 and t['y'] - 9 < bb_[1] and bb_[3] < t['y'] + 6 \
                            and bb_[3] - bb_[1] < 2:
                        pc_ = _map_path(pc_, lambda x: x + d_, lambda y: y)
                    out_.append(pc_)
                if len(pcs_) > 1 or out_[0] != l['d']:
                    l['d'] = ''.join(out_)
        v['text'][i_:i_ + 1] = new_
    for t in v['text']:
        t.pop('_hb', None)


def _al_half(v, L, M):
    """(r74, 603, 2012 ON 51 2(d)(ii) '1/2 looks small'): a tiny stacked fraction 1 over 2 (7 pt digits and a short bar) in a
    formula is written as one '½' at the formula's size; what follows on its lines moves right to make room."""
    tx_ = v['text']
    for a in [t for t in tx_ if t['t'] == '1' and t.get('s', 11) < 9 and L < t['x'] < M]:
        b = next((t for t in tx_ if t['t'] == '2' and t.get('s', 11) < 9 and abs(t['x'] - a['x']) < 1.5
                  and 4 < t['y'] - a['y'] < 10), None)
        if b is None or a not in tx_:
            continue
        mid_ = (a['y'] + b['y']) / 2
        main_ = [o for o in tx_ if o.get('s', 11) >= 9 and abs(o['y'] - (mid_ + 1.5)) < 4 and abs(o['x'] - a['x']) < 120]
        if not main_:
            continue
        base_ = min(main_, key=lambda o: abs(o['y'] - (mid_ + 1.5)))['y']
        s_ = max(o.get('s', 11) for o in main_)
        hw_ = round(0.834 * s_, 2)
        x0_, x1_ = min(a['x'], b['x']), max(a['x'] + a['w'], b['x'] + b['w'])
        d_ = max(0.0, x0_ + hw_ + 1.0 - x1_ - 0.5)
        y0_, y1_ = a['y'] - 9, b['y'] + 4
        nl_ = []                                    # (bars printed as ONE path: each piece decided on its own)
        for l in v['lines']:
            pcs_ = re.findall(r'M[^M]+', l['d']) if not re.search(r'[CcQqSsAa]', l['d']) else [l['d']]
            keep_ = []
            for pc_ in pcs_:
                bb_ = MP._bbox(pc_)
                if bb_ and bb_[3] - bb_[1] < 1.6 and bb_[2] - bb_[0] < 8 and x0_ - 2 <= bb_[0] and bb_[2] <= x1_ + 2 \
                        and a['y'] - 1 < bb_[1] < b['y']:
                    continue                        # the small fraction's own bar
                if bb_ and bb_[0] > x0_ + 0.5 and y0_ - 10 < bb_[1] and bb_[3] < y1_ + 6 and bb_[2] < M - 1:
                    pc_ = _map_path(pc_, lambda x, d_=d_: x + d_, lambda y: y)
                keep_.append(pc_)
            if keep_:
                nl_.append(dict(l, d=''.join(keep_)) if len(pcs_) > 1 or keep_[0] != l['d'] else l)
        for o in tx_:                               # the formula's band: everything right of the fraction moves right
            if o is not a and o is not b and o['x'] > x0_ + 0.5 and y0_ < o['y'] < y1_ and o['x'] < M:
                o['x'] = round(o['x'] + d_, 2)
        v['lines'] = nl_
        tx_.remove(b)
        a.update({'t': '½', 'x': round(x0_ + 0.5, 2), 'y': round(base_, 2), 's': s_, 'w': hw_})


def _al_greek_gap(v, L, M):
    """(r72, 2016 MJ 51 2(a) 'pi too close to E'): a single Greek letter is drawn in our font wider than printed (pi: 0.69 em,
    printed 0.55) - the word right after it moves clear of what our font draws, when there is room."""
    ts_ = [t for t in v['text'] if L < t['x'] < M + 60 and t.get('s', 11) >= 9]
    for t in sorted(ts_, key=lambda t: t['x']):
        if len(t['t']) != 1 or t['t'] not in _AL_GREEK_W:
            continue
        need_ = t['x'] + _AL_GREEK_W[t['t']] * t.get('s', 11) + (0.2 if t['t'] in 'Δδ' else 0.6)
        nx_ = min((o for o in ts_ if o is not t and abs(o['y'] - t['y']) < 1.0 and o['x'] >= t['x'] + 0.5 * t['w']),
                  key=lambda o: o['x'], default=None)
        if nx_ is None or nx_['x'] >= need_ or not re.match(r'[A-Za-z0-9(Α-ω]', nx_['t']):
            continue
        d_ = need_ - nx_['x']
        nn_ = min((o for o in ts_ if o is not nx_ and abs(o['y'] - nx_['y']) < 1.0 and o['x'] > nx_['x']),
                  key=lambda o: o['x'], default=None)
        if nn_ is None or nn_['x'] - (nx_['x'] + nx_['w']) > d_ + 0.3:
            nx_['x'] = round(nx_['x'] + d_, 2)


_AL_OP_W = {'<': 0.584, '>': 0.584, '=': 0.584, '+': 0.584, '±': 0.549, '×': 0.584, '≤': 0.549, '≥': 0.549, '−': 0.584,
            '÷': 0.549, '≈': 0.549, '⩽': 0.549, '⩾': 0.549}


def _al_op_gap(v, L, M):
    """(A5a 2012-14, 0.70 m >h0 >0.50 m) a relation / operator sign printed in a narrow symbol font is drawn in ours at full
    width and ran into its neighbours: the words after it on its line move right by what our glyph needs (with 1.2 pt air),
    and the sign moves clear of the word before it - while the line still fits the cell."""
    ts_ = [t for t in v['text'] if L < t['x'] < M + 60 and t.get('s', 11) >= 9]
    for t in sorted(ts_, key=lambda t: (round(t['y']), t['x'])):
        if t['t'] not in _AL_OP_W:
            continue
        s_ = t.get('s', 11)
        same_ = sorted([o for o in ts_ if o is not t and abs(o['y'] - t['y']) < 1.0 and o['x'] < M - 1], key=lambda o: o['x'])
        pv_ = max((o for o in same_ if o['x'] < t['x']), key=lambda o: o['x'] + o['w'], default=None)
        nx_ = [o for o in same_ if o['x'] >= t['x']]      # (A5a 584: the line's mark in the Marks column is not on the
        d0_ = 0.0                                         #  line - it stopped every move on a marked line)
        if pv_ is not None and pv_['x'] + pv_['w'] > t['x'] - 1.0 and t['x'] - (pv_['x'] + pv_['w']) > -2:
            d0_ = pv_['x'] + pv_['w'] + 1.2 - t['x']
        air_ = max(1.2, min(3.3, nx_[0]['x'] - (t['x'] + t['w']))) if nx_ else 1.2   # (584: the printed space after the
        need_ = t['x'] + d0_ + _AL_OP_W[t['t']] * s_ + air_                           #  narrow sign is kept after ours)
        d1_ = max(0.0, need_ - nx_[0]['x']) if nx_ else 0.0
        end_ = max([o['x'] + o['w'] for o in nx_] + [t['x'] + t['w']])
        if d0_ + d1_ <= 0 or end_ + d0_ + d1_ > M - 3:
            continue
        if any((b_ := MP._bbox(l['d'])) and b_[2] > t['x'] and L + 1 < b_[0] < M - 1 and abs((b_[1] + b_[3]) / 2 - t['y']) < 14
               and b_[3] - b_[1] < 30 for l in v['lines']) or any(
                abs(g['y'] + g.get('h', 0) / 2 - t['y']) < 14 and g['x'] > t['x'] - 2 for g in v.get('glyphs') or []):
            continue                                # (a formula with bars / drawn pieces: its parts stay where they are)
        x0_, xn_ = t['x'], (nx_[0]['x'] if nx_ else 1e9)
        subs_ = [o for o in v['text'] if o.get('s', 11) < 9 and abs(o['y'] - t['y']) < 6 and o['x'] >= x0_ + 0.5 and L < o['x'] < M + 60]
        t['x'] = round(t['x'] + d0_, 2)
        for o in nx_:
            o['x'] = round(o['x'] + d0_ + d1_, 2)
        for o in subs_:                             # small pieces on the line (subscripts) move with their word
            o['x'] = round(o['x'] + (d0_ + d1_ if o['x'] >= xn_ - 0.5 else d0_), 2)


def _alev16_kind(units, yr=2016):
    """(9702 r70, 527) the printed table of a 2010-2016 portrait mark scheme: 'P' planning 'Mark | Expected Answer |
    Additional Guidance', 'T' practical limitations / improvements (kept as a table, whole cell), 'Q' a 'Question | Answer |
    Marks' table (2016 ON 5x), None: free text."""
    words_ = {t['t'] for u in units for t in u['text']}
    if 'Guidance' in words_ and 'Expected' in words_:
        return 'P'
    if 'Expected' in words_ and 'Mark' in words_:
        return 'P2'                                 # 2016 FM 52: 'Part | Mark | Expected Answer' (no Guidance column)
    if 'Limitations' in words_ or 'Improvements' in words_:
        return 'T'
    if yr <= 2009 and any(re.fullmatch(r'(?i)(limitations?|improvements?|problems?|solutions?)[/.,:]*', w_) for w_ in words_):
        return 'T'                                  # (A6 639) 2007-09 heads 'Improvements.', 'Limitation (4 max)', 'Problem (P) |
        #                                             Solution (S)', 'Limitations/ sources of error': the whole-cell table
    for u in units:
        cols_ = _alev16_cols(u)
        if len(cols_) >= 2:
            last_ = [t for t in u['text'] if cols_[-2] < t['x'] < cols_[-1] and not t['t'] in ('Marks', 'Mark')]
            if last_ and all(re.fullmatch(r'\d{1,2}', t['t']) for t in last_):
                return 'Q'
    return None


def _alev16_cols(u):
    """x of the printed table's OUTER column rules: they run (nearly) the whole height of the table in this unit; the rules
    of an inner data table (a cell's values table) start and end inside it."""
    segs_ = {}
    for l in u['lines']:
        b_ = MP._bbox(l['d'])
        if b_ and b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 4:
            k_ = round((b_[0] + b_[2]) / 2)
            hit_ = next((x for x in segs_ if abs(x - k_) <= 1.5), k_)
            segs_.setdefault(hit_, []).append((b_[1], b_[3]))
    if not segs_:
        return []
    y0_ = min(a for v in segs_.values() for a, _ in v); y1_ = max(b for v in segs_.values() for _, b in v)
    if y1_ - y0_ < 8:
        return []
    def cover_(v):
        v = sorted(v); tot = 0; ca, cb = v[0]
        for a, b in v[1:]:
            if a <= cb + 2:
                cb = max(cb, b)
            else:
                tot += cb - ca; ca, cb = a, b
        return tot + cb - ca
    cols_ = sorted(x for x, v in segs_.items() if cover_(v) >= 0.85 * (y1_ - y0_))
    if cols_ and max(cols_) < u['w'] - 30 and len(cols_) >= 2 and any(
            t['x'] > max(cols_) + 2 and y0_ <= t['y'] <= y1_ for t in u['text']):
        cols_.append(u['w'])                       # the right border sits on the unit's edge (dropped as its frame)
    return cols_


def _alev16_flatten(u, kind):
    """(9702 r70, 527) Dhruv: 'do it like how we do it' - the printed planning table becomes OUR rows: the answer where the
    Mark column was, the Additional Guidance under it, the codes (A1, T1, U2 ...) counted into the Marks column (1 each);
    the printed grid goes (our row lines instead), an inner table inside a cell stays. 'Q' tables: only the grid goes.
    '[4 max]' -> 4 in the Marks column; '[Maximum mark: 20]' / '[Total: 15 marks]' dropped."""
    import copy
    u = copy.deepcopy(u)
    tx_ = u['text']
    # '[4 max]' / '[4 max.]' -> a mark; '[Maximum mark: 20]', '[Total: 15 marks]' -> nothing
    out_, i_ = [], 0
    srt_ = sorted(tx_, key=lambda t: (round(t['y']), t['x']))
    drop_ = set()
    for k_, t in enumerate(srt_):
        nx_ = [o for o in srt_ if abs(o['y'] - t['y']) < 2.5 and 0 <= o['x'] - (t['x'] + t['w']) < 12]
        if re.fullmatch(r'\[\d{1,2}', t['t']) and nx_ and re.fullmatch(r'max\.?\]', nx_[0]['t']):
            t['t'] = t['t'][1:]; t['x'] = round(u['w'] - 12 - 6 * len(t['t']), 2); t['w'] = round(6 * len(t['t']), 2)
            drop_.add(id(nx_[0]))
        if t['t'] in ('[Maximum', '[Total:', '[Total'):
            run_ = [t] + [o for o in srt_ if abs(o['y'] - t['y']) < 2.5 and o['x'] > t['x'] and o['x'] - t['x'] < 120]
            for o in run_:
                drop_.add(id(o))
                if o['t'].endswith(']'):
                    break
    u['text'] = [t for t in tx_ if id(t) not in drop_]
    if kind not in ('P', 'P2', 'Q'):
        return u
    cols_ = _alev16_cols(u)
    if kind == 'P2':                                # no Guidance column: an empty one after the last
        cols_ = cols_ + [cols_[-1]] if cols_ else cols_
    if len(cols_) < 3 if kind in ('P', 'P2') else len(cols_) < 2:
        return u
    left_, right_ = cols_[0], cols_[-1]
    V_, H_, keep_ = [], [], []
    for l in u['lines']:
        b_ = MP._bbox(l['d'])
        if not b_:
            keep_.append((l, b_)); continue
        if b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 8 and any(abs((b_[0] + b_[2]) / 2 - c_) <= 2 for c_ in cols_):
            V_.append(b_); continue                # an outer column rule
        keep_.append((l, b_))
    if not V_:
        return u
    ty0_, ty1_ = min(b_[1] for b_ in V_), max(b_[3] for b_ in V_)
    span0_ = cols_[-4] if kind in ('P', 'P2') and len(cols_) >= 4 else cols_[-3] if kind in ('P', 'P2') else cols_[0]
    exp_l_, exp_r_ = (cols_[-3], cols_[-2]) if kind in ('P', 'P2') else (cols_[0], cols_[-1])
    hy_ = {}                                        # horizontal pieces by y (a row rule is drawn cell by cell)
    for l, b_ in keep_:
        if b_ and b_[3] - b_[1] < 1.6 and b_[2] - b_[0] > 2 and ty0_ - 2 <= b_[1] <= ty1_ + 2:
            k_ = next((y for y in hy_ if abs(y - b_[1]) <= 1.0), round(b_[1], 1))
            hy_.setdefault(k_, []).append(b_)
    rule_y_ = {k_ for k_, v in hy_.items() if sum(b_[2] - b_[0] for b_ in v) >= 0.55 * (right_ - span0_)
               and min(b_[0] for b_ in v) <= span0_ + 3}
    k2_ = []
    for l, b_ in keep_:
        if b_ and b_[3] - b_[1] < 1.6 and any(abs(b_[1] - y) <= 1.0 for y in rule_y_) and (b_[0] < exp_l_ + 3 or b_[2] > exp_r_ - 3
                                                                                     or kind == 'Q'):
            H_.append(b_); continue                # a row rule of the printed table (pieces touching a column rule)
        k2_.append((l, b_))
    keep_ = k2_
    if kind == 'Q':
        u['lines'] = [l for l, b_ in keep_ if not (b_ and (
            (b_[2] - b_[0] < 1.6 and any(abs((b_[0] + b_[2]) / 2 - c_) <= 2 for c_ in cols_))
            or (b_[3] - b_[1] < 1.6 and any(abs(b_[0] - c_) <= 2 for c_ in cols_) and any(abs(b_[2] - c_) <= 2 for c_ in cols_))
            or (b_[3] - b_[1] < 1.6 and (any(abs(b_[1] - y) <= 1.0 for y in rule_y_) or abs(b_[1] - ty0_) <= 1.0
                                         or abs(b_[1] - ty1_) <= 1.0) and (b_[0] < cols_[0] + 3 or b_[2] > cols_[-1] - 3
                                                                           or b_[2] - b_[0] < 6))))]
        return u
    mark_ = (cols_[-4], cols_[-3]) if len(cols_) >= 4 else (cols_[-3] - 42, cols_[-3])
    exp_ = (cols_[-3], cols_[-2]); gd_ = (cols_[-2], cols_[-1])
    hs_ = sorted({round(b_[1], 1) for b_ in H_} | {round(ty0_, 1), round(ty1_, 1)})
    hs_ = [h for k_, h in enumerate(hs_) if k_ == 0 or h - hs_[k_ - 1] > 3]
    X0_ = mark_[0] + 4                              # the answer starts where the Mark column was
    def bot_(t):
        return t['y'] + 0.3 * t.get('s', 10)
    def top_(t):
        return t['y'] - 0.8 * t.get('s', 10)
    def grid_(b_):                                  # (r71) a stub of the printed grid is never cell content
        return (b_[2] - b_[0] < 1.6 and any(abs((b_[0] + b_[2]) / 2 - c_) <= 2.5 for c_ in cols_)) or \
            (b_[3] - b_[1] < 1.6 and (any(abs(b_[1] - y) <= 1.2 for y in rule_y_ | set(hs_))
                                      or (any(abs(b_[0] - c_) <= 2.5 for c_ in cols_) and any(abs(b_[2] - c_) <= 2.5 for c_ in cols_))))
    moved_ = {}                                     # id(token) -> (dx, dy)
    gd_ids_ = set(); rs_ids_ = set()
    lmove_ = []                                     # (line, dx, dy)
    gmove_ = []
    cursor_ = hs_[0]
    marks_new_ = []
    for r0_, r1_ in zip(hs_, hs_[1:]):
        inr_ = [t for t in u['text'] if t['x'] < right_ and (
            r0_ < t['y'] + 0.3 * t.get('s', 10) <= r1_ + 0.5 if int(u.get('_yr', 2016)) > 2011 else
            (r0_ < t['y'] - 0.25 * t.get('s', 10) and (t['y'] - 0.25 * t.get('s', 10) <= r1_
                                                         or (r1_ == hs_[-1] and t['y'] - 0.8 * t.get('s', 10) < r1_ - 2))))]
        #   (A5b 622, 2011 MJ 52: rows printed tight - a guidance line's baseline 1-2 pt over the row rule, its descent
        #    crossing it: the line was taken into the row below / left unmoved. 2010-11: a word's row is where its middle is)
        e_ = [t for t in inr_ if exp_[0] - 1 <= t['x'] < exp_[1] - 1]
        g_ = [t for t in inr_ if gd_[0] - 1 <= t['x'] < gd_[1]]
        m_ = [t for t in inr_ if mark_[0] - 1 <= t['x'] < mark_[1] - 1]
        lb_ = [t for t in inr_ if t['x'] < mark_[0] - 1]
        dy_e = cursor_ - r0_
        dx_e = X0_ - exp_[0] - 4 + 4
        if lb_ and e_:                              # a superscript / numerator line above the label's line ('k = 10^y-int'):
            ly_ = min(t['y'] for t in lb_)          # the label moves up to it, so the row starts there (not a row above)
            up_ = [t for t in e_ if ly_ - 9 < t['y'] < ly_ - 1.5]
            if up_ and all(t.get('s', 10) < 0.85 * max(o.get('s', 10) for o in e_) or len(t['t']) <= 3 for t in up_):
                for t in lb_:
                    t['y'] = min(o['y'] for o in up_)
        for t in e_ + lb_:
            moved_[id(t)] = (dx_e if t in e_ else 0, dy_e)
        for t in e_ + g_:                           # (A5a 578, 2012 MJ 52 U5 '(d)(ii) / 2') a part reference in the Expected
            if re.fullmatch(r'(?:\((?:[a-h]|[ivx]{1,4})\))+', t['t']):   # Answer column is text: the part is the Part column's
                t['_nl'] = 1
        if e_:                                       # (554) the first line of a printed row: a point may start here
            ty_ = min(t['y'] for t in e_)
            rs_ids_.update(id(t) for t in e_ if t['y'] - ty_ < 2.5)
        ebot_ = max([bot_(t) + dy_e for t in e_] + [cursor_ + 2])
        ebox_ = [(l, b_) for l, b_ in keep_ if b_ and not grid_(b_) and exp_[0] - 1 <= b_[0] and b_[2] <= exp_[1] + 1 and r0_ - 1 <= b_[1] and b_[3] <= r1_ + 1]
        for l, b_ in ebox_:
            lmove_.append((l, dx_e, dy_e)); ebot_ = max(ebot_, b_[3] + dy_e + 2)
        gl_ = [(l, b_) for l, b_ in keep_ if b_ and not grid_(b_) and gd_[0] - 1 <= b_[0] and b_[2] <= gd_[1] + 1 and r0_ - 1 <= b_[1] and b_[3] <= r1_ + 1]
        if g_ or gl_:
            gtop_ = min([top_(t) for t in g_] + [b_[1] for _, b_ in gl_])
            dy_g = (ebot_ + 4 if e_ or ebox_ else cursor_ + 3) - gtop_
            dx_g = X0_ - gd_[0]
            for t in g_:
                moved_[id(t)] = (dx_g, dy_g); gd_ids_.add(id(t))   # (546) Guidance: stays in its point's sub-row
            for l, b_ in gl_:
                lmove_.append((l, dx_g, dy_g))
            gbot_ = max([bot_(t) + dy_g for t in g_] + [b_[3] + dy_g for _, b_ in gl_])
        else:
            gbot_ = ebot_
        for f in u.get('glyphs') or []:
            if r0_ - 1 <= f['y'] <= r1_ + 1:              # (r71, 2015 ON 52 2(b)) a bracket of the Guidance moves with the Guidance
                gmove_.append((f, dx_e, dy_e) if f['x'] < exp_[1] else (f, X0_ - gd_[0], dy_g if (g_ or gl_) else dy_e))
        if any(t['t'] == 'Expected' for t in e_) and (kind == 'P2' or any(t['t'] == 'Guidance' for t in g_)):
            for t in inr_:
                moved_[id(t)] = None               # the printed head 'Mark | Expected Answer | Additional Guidance' goes
            for l, b_ in ebox_ + gl_:
                lmove_.remove(next(x for x in lmove_ if x[0] is l))
                keep_.remove((l, b_))
            continue
        codes_ = [t for t in m_ if re.fullmatch(r'[A-Z]\d{1,2}', t['t'])]
        for t in m_:
            moved_[id(t)] = None                    # the code goes (its mark is counted)
        if codes_:
            y_ = min([t['y'] for t in e_] + [min(t['y'] for t in codes_)]) + (dy_e if e_ else dy_e)
            wl_ = sorted({round(t['y'], 1) for t in e_ if t.get('s', 10) >= 9 and len(t['t']) >= 3 and t['t'][0].isalpha()})
            if e_ and not wl_ and all(t.get('s', 10) < 9 for t in e_ if t['y'] < min(t2['y'] for t2 in e_) + 1.5):
                by_ = collections.Counter(round(t['y'], 1) for t in e_ if t.get('s', 10) >= 9)   # (a superscript line first:
                wl_ = [by_.most_common(1)[0][0]] if by_ else []                                  #  '1/f / 10^-3 s')
            if e_ and wl_ and wl_[0] > min(t['y'] for t in e_) + 2.5 and wl_[0] - min(t['y'] for t in e_) < 12:
                y_ = wl_[0] + dy_e                  # (A5a 576) a formula's numerator line above the first words ('Gradient =
                #                                     1/2 sqrt(T/mu)'): the mark beside the words, not on the numerators
            if not e_:
                y_ = min(t['y'] for t in codes_) + dy_e
            n_ = str(len(codes_)); s_ = codes_[0].get('s', 10)
            marks_new_.append({'t': n_, 'x': round(u['w'] - 12 - 0.56 * s_ * len(n_), 2), 'y': round(y_, 2),
                               'w': round(0.56 * s_ * len(n_), 2), 's': s_, 'f': codes_[0].get('f', 'sans'),
                               '_codes': [t['t'] for t in codes_]})   # (582: the 'Uncertainties' pieces find their point)
        cursor_ = max(gbot_, ebot_) + 24                # (r71) each printed row is one marking point: a sub-row of its own
    dyb_ = cursor_ - hs_[-1]
    new_ = []
    for t in u['text']:
        mv_ = moved_.get(id(t), 'n')
        if mv_ is None:
            continue
        if mv_ == 'n':
            mv_ = (0, dyb_) if t['y'] > hs_[-1] + 0.5 else (0, 0)
        cr_ = {}                                    # (r72) the printed column's right edge, where it now stands: a line that
        if mv_ != (0, 0) and exp_[0] - 1 <= t['x'] < exp_[1] - 1 and id(t) not in gd_ids_:   # filled its column wrapped
            cr_ = {'_cr': round(exp_[1] + mv_[0], 2)}                                        # there (the fill reflow)
        elif id(t) in gd_ids_:
            cr_ = {'_cr': round(gd_[1] + mv_[0], 2)}
        new_.append(dict(t, x=round(t['x'] + mv_[0], 2), y=round(t['y'] + mv_[1], 2), **({'_gd': 1} if id(t) in gd_ids_ else {}), **({'_rs': 1} if id(t) in rs_ids_ else {}), **cr_))
    new_ += marks_new_
    lm_ = {id(l): (dx, dy) for l, dx, dy in lmove_}
    nl_ = []
    for l, b_ in keep_:
        if b_ and id(l) not in lm_ and (grid_(b_) or (b_[2] - b_[0] < 0.8 and b_[3] - b_[1] < 0.8)
                                         or (b_[3] - b_[1] < 1.6 and b_[2] <= cols_[0] + 2.5)):
            continue                                 # (r71) grid stubs below the table's last rule, specks; a border
            #                                          piece left of the table (the Q column of a grid cut at a page)
        if id(l) in lm_:
            dx, dy = lm_[id(l)]
        elif b_ and b_[1] > hs_[-1]:
            dx, dy = 0, dyb_
        elif b_ and hs_[0] - 1 <= b_[1] <= hs_[-1] + 1:
            continue                                 # a leftover piece of the printed grid inside the table
        elif b_ and ((b_[2] - b_[0] < 1.6 and any(abs((b_[0] + b_[2]) / 2 - c_) <= 2 for c_ in cols_))
                     or (b_[3] - b_[1] < 1.6 and any(abs(b_[1] - y) <= 1.0 for y in rule_y_ | set(hs_)))
                     or (b_[3] - b_[1] < 1.6 and any(abs(b_[0] - c_) <= 2 for c_ in cols_)
                         and any(abs(b_[2] - c_) <= 2 for c_ in cols_))):
            continue                                 # a stub of a column / row rule (cut at the unit's edge), a border piece
        else:
            dx, dy = 0, 0
        nl_.append(dict(l, d=_map_path(l['d'], lambda x, dx=dx: x + dx, lambda y, dy=dy: y + dy)))
    gm_ = {id(f): (dx, dy) for f, dx, dy in gmove_}
    for k_ in ('glyphs', 'figs'):
        if u.get(k_):
            u[k_] = [dict(f, x=round(f['x'] + gm_.get(id(f), (0, dyb_ if f['y'] > hs_[-1] else 0))[0], 2),
                          y=round(f['y'] + gm_.get(id(f), (0, dyb_ if f['y'] > hs_[-1] else 0))[1], 2)) for f in u[k_]]
    u['text'] = new_; u['lines'] = nl_; u['h'] = round(u['h'] + dyb_, 2)
    yb_ = cursor_                                   # free text under the table ('Uncertainties in Question 2' printed
    below_ = [t for t in u['text'] if t['y'] - 0.8 * t.get('s', 10) > yb_ - 2]   # further left): a unit of its own, so
    if below_ and min(t['x'] for t in below_) < X0_ - 6:                          # the table rows keep their left edge
        top_ = min(t['y'] - 0.8 * t.get('s', 10) for t in below_) - 3
        def low_(y):
            return y > top_
        lo_ = dict(u, text=[dict(t, y=round(t['y'] - top_, 2)) for t in u['text'] if low_(t['y'] - 0.8 * t.get('s', 10))],
                   lines=[dict(l, d=_map_path(l['d'], lambda x: x, lambda y: y - top_)) for l in u['lines']
                          if (b_ := MP._bbox(l['d'])) and b_[1] > top_],
                   h=round(u['h'] - top_, 2))
        for k_ in ('glyphs', 'figs'):
            if u.get(k_):
                lo_[k_] = [dict(f, y=round(f['y'] - top_, 2)) for f in u[k_] if f['y'] > top_]
                u[k_] = [f for f in u[k_] if f['y'] <= top_]
        u['text'] = [t for t in u['text'] if not low_(t['y'] - 0.8 * t.get('s', 10))]
        u['lines'] = [l for l in u['lines'] if not ((b_ := MP._bbox(l['d'])) and b_[1] > top_)]
        u['h'] = round(top_, 2)
        return [u, lo_]
    return u


def _wc_relayout(v, L, M, H0, tk):
    """(r71, 531) Dhruv: 'why does the font look smaller' - the whole-cell table at the normal size: the column lines stay where
    they are (L..M), each cell's text goes back to full size and is re-flowed inside its column: printed lines of one
    sentence are joined (a line ending in '/' or ':' or followed by a capital starts a new one), rows grow, underlines follow
    their words; the lines are drawn new from the row's top to its bottom (nothing pokes into the cell above).
    v: the row after the shift (table in y 0..H0). Returns the new table height."""
    if tk <= 0 or tk >= 0.999:
        tk = 1.0
    if MP.ALEVEL and not any(L < t['x'] < M and 0 < t['y'] <= H0 + 1 for t in v['text']) \
            and any(L < t['x'] < M and t['y'] > H0 + 1 for t in v['text']) and not v.get('figs') and not v.get('glyphs'):
        # (r75, 631, 2012 ON 34 / 35 2(f)) the table's last printed row ran onto the next unit empty (its blank foot):
        # no table here - the note under it starts at the top of our cell
        v['lines'] = [dict(l, d=_map_path(l['d'], lambda x: x, lambda y: y - H0)) for l in v['lines']
                      if (b_ := MP._bbox(l['d'])) and b_[1] > H0 + 1]
        for t in v['text']:
            if t['y'] > H0 + 1:
                t['y'] = round(t['y'] - H0, 2)
        _wc_note_flow(v, L, M, 0.0, tk)
        return 0.0
    lb_ = [(l, b_) for l in v['lines'] if (b_ := MP._bbox(l['d']))]
    vx_ = sorted({round((b_[0] + b_[2]) / 2, 1) for _, b_ in lb_ if b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 6 and L + 2 < b_[0] < M - 2})
    cov_ = {x: sum(b_[3] - b_[1] for _, b_ in lb_ if b_[2] - b_[0] < 1.6 and abs((b_[0] + b_[2]) / 2 - x) <= 1.0) for x in vx_}
    vx_ = [x for x in vx_ if cov_[x] >= 0.3 * H0 and L + 4 < x < M - 4]   # (r74 601: a border 3 pt inside our cell edge is
    #                                                 the table's own outer border - drawn on our edge, never twice)
    #                                                 (A5a 2013 MJ 33: the page-header box's rules caught in the unit are no
    #                                                 columns - a column rule runs through most of the table)
    cols_ = [L] + [x for k_, x in enumerate(vx_) if k_ == 0 or x - vx_[k_ - 1] > 2] + [M]
    if os.environ.get('WCDEBUG'):
        print('WC', L, M, H0, tk, cols_, sorted((round(t['x']), round(t['y']), t['t']) for t in v['text'] if t['y'] < 60)[:40])
    if len(cols_) >= 4 and cols_[1] - cols_[0] > 26:   # (A5a 591, 2014 MJ 33 / 34 2(f)) the printed first column holds only the
        fc_ = [t for t in v['text'] if cols_[0] <= t['x'] < cols_[1] - 1 and 0 < t['y'] <= H0 + 1]   # row letters (and the
        if fc_ and all(re.fullmatch(r'[A-H]\d?', t['t']) for t in fc_):                          # part label, moved out):
            LW_ = 16.0                                                                         # a letter column of ours
            k_ = (M - L - LW_) / (M - cols_[1])
            for t in v['text']:
                if cols_[1] - 1 <= t['x'] < M and 0 < t['y'] <= H0 + 1:
                    c0_ = max([c for c in cols_[1:-1] if c <= t['x'] + 1.0] or [cols_[1]])
                    t['x'] = round(L + LW_ + (c0_ - cols_[1]) * k_ + (t['x'] - c0_), 2)
            for t in fc_:
                t['x'] = round(L + 4.0, 2)
            for l, b_ in lb_:                        # underlines move with their words
                if b_[3] - b_[1] < 1.6 and cols_[1] < b_[0] < M:
                    c0_ = max([c for c in cols_[1:-1] if c <= b_[0] + 1.0] or [cols_[1]])
                    l['d'] = _map_path(l['d'], lambda x, c0_=c0_: L + LW_ + (c0_ - cols_[1]) * k_ + (x - c0_), lambda y: y)
            cols_ = [L, L + LW_] + [L + LW_ + (x - cols_[1]) * k_ for x in cols_[2:-1]] + [M]
            lb_ = [(l, b_) for l in v['lines'] if (b_ := MP._bbox(l['d']))]
    lets_ = [t for t in v['text'] if t['x'] < L and 4 < t['y'] <= H0 + 1 and re.fullmatch(r'[A-H]', t['t']) and not t.get('i')]
    if len(lets_) >= 3 and not any(L < t['x'] < L + 14 and re.fullmatch(r'[A-H]', t['t']) for t in v['text']):
        # (A5a 2014 ON 35 2(f)) the row letters A-F printed OUTSIDE the table's left rule (no border there): they drifted in
        # the Q column. A letter column of our own (like 2015-16 print it): the other columns narrow to make room
        LW_ = 16.0
        k_ = (M - L - LW_) / (M - L)
        for t in v['text']:                          # each word keeps its place in its column (gaps unchanged)
            if L < t['x'] < M and 0 < t['y'] <= H0 + 1:
                c0_ = max([c for c in cols_[:-1] if c <= t['x'] + 0.5] or [L])
                t['x'] = round(L + LW_ + (c0_ - L) * k_ + (t['x'] - c0_), 2)
        for t in lets_:
            t['x'] = round(L + 4.0, 2)
        cols_ = [L, L + LW_] + [L + LW_ + (x - L) * k_ for x in cols_[1:-1]] + [M]
        for l, b_ in lb_:                            # underlines move with their words
            if b_[3] - b_[1] < 1.6 and L < b_[0] < M:
                c0_ = max([c for c in cols_[:-1] if c <= b_[0] + 0.5] or [L])
                l['d'] = _map_path(l['d'], lambda x, c0_=c0_: L + LW_ + (c0_ - L) * k_ + (x - c0_), lambda y: y)
        lb_ = [(l, b_) for l in v['lines'] if (b_ := MP._bbox(l['d']))]
    hz_ = {}
    for _, b_ in lb_:
        if b_[3] - b_[1] < 1.6 and b_[2] - b_[0] > 3 and 1 < b_[1] < H0 - 1:
            k_ = next((y for y in hz_ if abs(y - b_[1]) <= 1.0), round(b_[1], 1))
            hz_.setdefault(k_, []).append(b_)
    rule_ys_ = sorted(y for y, bs_ in hz_.items() if sum(b_[2] - b_[0] for b_ in bs_) >= 0.6 * (M - L))
    rws_ = [0.0] + [y for k_, y in enumerate(rule_ys_) if k_ == 0 or y - rule_ys_[k_ - 1] > 2] + [H0]
    rset_ = set(rule_ys_)
    sty_ = next(({k: x for k, x in l.items() if k != 'd'} for l, b_ in lb_ if b_[2] - b_[0] < 1.6), {'fill': FRAME})
    und_ = [b_ for y, bs_ in hz_.items() if y not in rset_ for b_ in bs_]
    tab_ = [t for t in v['text'] if L < t['x'] < M and 0 < t['y'] <= H0 + 1]
    rest_ = [t for t in v['text'] if t not in tab_]
    bl_ = sorted([t for t in rest_ if t['y'] > H0 + 1 and L - 3 < t['x'] < M and t.get('s', 11) >= 9], key=lambda t: (round(t['y']), t['x']))
    if bl_ and (min(t['x'] for t in bl_) < L + 3 or MP.ALEV16_KIND == 'T'):   # (A5a 592, 2014 MJ 33 2(f)) a note printed under
        #   the table from its left border (A5b 624: or indented, 2011 ON 34 2(g) 'Do not allow ...': every note under the
        #   limitations table starts at the cell's text left)
        lns_ = []                                  # border, justified: at the cell's text left with one space between words
        for t in bl_:
            if lns_ and abs(lns_[-1][0]['y'] - t['y']) < 2:
                lns_[-1].append(t)
            else:
                lns_.append([t])
        for ln_ in lns_:
            cx_ = L + 5.0
            gp_ = [0.0] + [b2_['x'] - (a2_['x'] + a2_['w']) for a2_, b2_ in zip(ln_, ln_[1:])]   # (printed gaps, before moving)
            for k_, t in enumerate(ln_):
                if k_ and gp_[k_] > 0.8 * tk - 0.6:
                    cx_ += 3.06                    # (the table was scaled: its words' gaps shrank with it)
                nx_ = cx_
                for o in rest_:                    # (its small pieces move with it)
                    if o is not t and o.get('s', 11) < 9 and abs(o['y'] - t['y']) < 6 and t['x'] <= o['x'] < t['x'] + t['w'] + 0.5:
                        o['x'] = round(o['x'] + (nx_ - t['x']), 2)
                t['x'] = round(nx_, 2)
                cx_ = nx_ + t['w']
    def under_(t):
        return any(0.3 <= b_[1] - t['y'] <= 4 and b_[0] < t['x'] + t['w'] - 0.5 and t['x'] + 0.5 < b_[2] for b_ in und_)
    SP_ = 3.0
    new_t, new_l, ytop_, out_rows = [], [], 0.0, []
    for r0_, r1_ in zip(rws_, rws_[1:]):
        hmax_ = 0.0
        placed_ = []
        for c0_, c1_ in zip(cols_, cols_[1:]):
            ct_ = [t for t in tab_ if c0_ - (2.5 if (getattr(MP, 'ALEV_YR', 0) or 9999) <= 2009 and c0_ > L else 0) <= t['x']
                   < c1_ - (2.5 if (getattr(MP, 'ALEV_YR', 0) or 9999) <= 2009 and c1_ < M else 1) and r0_ < t['y'] <= r1_ + 0.5]
            #   (A6 643, 2009 ON 33 head 'Improvements.' printed 1.5 pt right of its column rule fell into the column before)
            if not ct_:
                continue
            big_ = max(t.get('s', 11) for t in ct_)
            mains_ = sorted([t for t in ct_ if t.get('s', 11) >= 0.85 * big_], key=lambda t: (t['y'], t['x']))
            lines_ = []
            for t in mains_:
                if lines_ and abs(lines_[-1][0] - t['y']) < 2.5:
                    lines_[-1][1].append(t)
                else:
                    lines_.append([t['y'], [t]])
            for t in ct_:
                if t not in mains_ and lines_:
                    min(lines_, key=lambda ln: abs(ln[0] - t['y']))[1].append(t)
            for ln in lines_:
                ln[1].sort(key=lambda t: t['x'])
            paras_ = []                               # [first printed y, [(token, gap before it)]], gap None = new line
            hang_x_ = None                            # (A5b 618) the text start of a numbered item ('1.  Use larger ...')
            for k_, (py_, toks_) in enumerate(lines_):
                start_new_ = not paras_
                item_ln_ = len(toks_) > 1 and bool(re.fullmatch(r'\d{1,2}\.?', toks_[0]['t'])) \
                    and toks_[1]['x'] - (toks_[0]['x'] + toks_[0]['w']) >= 5
                bg_ = [t for t in toks_ if t.get('s', 11) >= 0.85 * big_]
                if (getattr(MP, 'ALEV_YR', 0) or 9999) <= 2009 and len(bg_) > 1 and re.fullmatch(r'[A-HXY]\d?', bg_[0]['t']) \
                        and bg_[1]['x'] - (bg_[0]['x'] + bg_[0]['w']) >= 5:
                    item_ln_ = True                   # (A6 642) 2007-09 'Cs  Motion/position ...' (code + subscript): its
                    #                                   printed lines hang under the text - they continue it
                if paras_:
                    prev_ = lines_[k_ - 1]
                    last_t = prev_[1][-1]['t']
                    first_t = toks_[0]['t']
                    para_gap_ = py_ - prev_[0] > 1.6 * big_
                    start_new_ = para_gap_ or (last_t.endswith(('/', ':')) and not (
                        last_t.endswith('/') and hang_x_ is not None and (getattr(MP, 'ALEV_YR', 0) or 9999) <= 2009
                        and abs(toks_[0]['x'] - hang_x_) < 3)) or bool(re.match(r'[A-Z"“‘]', first_t)
                                                                                      and not re.fullmatch(r'[A-Z]', first_t)
                                                                                      and not (re.fullmatch(r'[A-Z]{2,}', first_t)
                                                                                               and re.fullmatch(r'[a-z]+', last_t))
                                                                                      and last_t not in ('e.g.', 'i.e.')) \
                        or len(toks_) == 1 and len(prev_[1]) == 1 \
                        or item_ln_ \
                        or (toks_[0]['x'] > min(t['x'] for t in ct_) + 6    # (548) an indented list line stays a line
                            and not (hang_x_ is not None and abs(toks_[0]['x'] - hang_x_) < 3))   # (618: not one hanging
                    #                                                         under its item's text: 'x value.' under '1. Use')
                if item_ln_:
                    hang_x_ = (bg_[1] if len(bg_) > 1 and bg_[0] is toks_[0] else toks_[1])['x']
                if start_new_:
                    paras_.append([py_, []])
                    if len(paras_) > 1 and py_ - lines_[k_ - 1][0] > 1.6 * big_:
                        paras_[-1].append('gap')
                for k2_, t in enumerate(toks_):
                    if k2_ == 0:
                        g_ = None if start_new_ else SP_
                        if g_ and re.search(r'[A-Za-z]-$', lines_[k_ - 1][1][-1]['t']) and re.match(r'[a-z]', t['t']):
                            g_ = 0.0              # (A5a 583) 'newton-' + 'meter', 'non-' + 'uniform': one word again
                    else:
                        g_ = max(0.0, (t['x'] - (toks_[k2_ - 1]['x'] + toks_[k2_ - 1]['w'])) / tk)
                        if g_ > 1.3 * SP_ and t.get('s', 11) >= 9 and toks_[k2_ - 1].get('s', 11) >= 9:
                            g_ = SP_              # (A5a 583) a tab gap ('(i)   Limitations      4 max.') or a justified one
                            #                       ('e  is  small  so'): one space, our cell
                    paras_[-1][1].append((t, g_, py_))
            pad_ = max(2.0, min(min(t['x'] for t in ct_) - c0_, 6.0))   # (A5a 583: a centred head 'Do not credit' starts
            #                                                                  at the cell's left like every cell, our style)
            x_l, x_r = c0_ + pad_, c1_ - pad_
            s_n = big_ / tk
            lh_ = 1.2 * s_n
            y_ = ytop_ + max(min(t['y'] for t in mains_) - r0_, 0.8 * s_n + 3)
            first_ = True
            for para_ in paras_:
                gap_par = len(para_) > 2 and para_[2] == 'gap'
                if not first_:
                    y_ += lh_ * (1.5 if gap_par else 1.0)
                first_ = False
                cx_ = x_l
                base_ = None
                pl_ = para_[1]
                runs_ = []                            # (A5b 623, 2011 ON 33 'timer/frame-by-' + 'frame/increase': a glued run
                for i_, (t, g_, py_) in enumerate(pl_):   # wider than its column ran into the next one) such a run breaks
                    if i_ and g_ is not None and g_ <= 0.8:   # after its '/' - only that run (approved cells unchanged)
                        runs_[-1].append(i_)
                    else:
                        runs_.append([i_])
                wide_ = {i_ for r_ in runs_ if sum(pl_[i_][0]['w'] / tk + (pl_[i_][1] or 0) for i_ in r_) - (pl_[r_[0]][1] or 0)
                         > x_r - x_l - 1 for i_ in r_}
                if wide_:
                    pl2_ = []
                    for i_, (t, g_, py_) in enumerate(pl_):
                        ps_ = re.findall(r'[^/]+/|[^/]+$', t['t']) if i_ in wide_ else [t['t']]
                        if len(ps_) < 2:
                            pl2_.append((t, g_, py_)); continue
                        cw_ = t['w'] / max(1, len(t['t'])); xx_ = t['x']
                        for j2_, p_ in enumerate(ps_):
                            pl2_.append((dict(t, t=p_, x=round(xx_, 2), w=round(cw_ * len(p_), 2)), g_ if j2_ == 0 else 0.85, py_))
                            xx_ += cw_ * len(p_)
                    pl_ = pl2_
                for k4_, (t, g_, py_) in enumerate(pl_):
                    w_ = t['w'] / tk
                    main_ = t.get('s', 11) >= 0.85 * big_
                    def glu_(pt_, g2_, nt_):          # glued, or joined by an operator ('(d2 - d1)')
                        if g2_ is not None and g2_ > 0.8 and pt_['t'] == '/' and re.fullmatch(r'[A-Za-z(‘\'"“]{1}[a-z]{2,}.*', nt_['t']):
                            return False              # (A5a 583) 'quickly / remove': a list '/' between words - a line may end
                        #                               after it (as printed), never start with it
                        if g2_ is not None and re.fullmatch(r'[(\[]?\d{1,2}', pt_['t']) and re.fullmatch(r'max\.?[)\]]?', nt_['t']):
                            return True               # ('4 max.' one unit)
                        return g2_ is not None and (g2_ <= 0.8 or pt_['t'] in _AL_OPS or nt_['t'] in _AL_OPS
                                                    or pt_['t'] in ('–', '-') or nt_['t'] in ('–', '-'))
                    if k4_ == 0:                      # where a wrap may come: not inside a glued word or an operator run;
                        ok_ = [True] + [not glu_(pl_[j_ - 1][0], pl_[j_][1], pl_[j_][0]) for j_ in range(1, len(pl_))]
                        j_ = 0                        # (A5a) a run wider than its column may break at its spaces
                        while j_ < len(pl_):
                            e_ = j_ + 1
                            while e_ < len(pl_) and not ok_[e_]:
                                e_ += 1
                            rw_ = sum(pl_[m_][0]['w'] / tk + (pl_[m_][1] or 0) for m_ in range(j_, e_)) - (pl_[j_][1] or 0)
                            if rw_ > x_r - x_l:
                                for m_ in range(j_ + 1, e_):
                                    ok_[m_] = not (pl_[m_][1] is not None and pl_[m_][1] <= 0.8)
                            j_ = e_
                    gw_ = w_                          # (r72) a glued word ('(L-x' + ')/clamp') wraps whole, never split
                    for m_ in range(k4_ + 1, len(pl_)):
                        if ok_[m_]:
                            break
                        gw_ += (pl_[m_][1] or 0) + pl_[m_][0]['w'] / tk
                    if not ok_[k4_]:
                        gw_ = 0.0                     # (inside a glued word: its start decided)
                    if g_ is not None and main_ and gw_ and cx_ + g_ + gw_ > x_r + 0.5 and cx_ > x_l:
                        y_ += lh_; cx_ = x_l; g_ = None
                    if g_:
                        cx_ += g_
                    dy_ = (t['y'] - py_) / tk if not main_ else 0.0
                    n_ = dict(t, x=round(cx_, 2), y=round(y_ + dy_, 2), s=round(t.get('s', 11) / tk, 2), w=round(w_, 2))
                    placed_.append((n_, under_(t)))
                    cx_ += w_
            bpad_ = max(4.0, r1_ - max(t['y'] for t in ct_) - 0.3 * big_)
            hmax_ = max(hmax_, y_ + 0.3 * s_n + min(bpad_, 10.0) - ytop_)
        rh_ = max(hmax_, 12.0)
        for n_, u_ in placed_:
            new_t.append(n_)
            if u_:                                    # (the '/' or ',' after an underlined word is not underlined)
                tr_ = len(n_['t']) - len(n_['t'].rstrip('/,.;:'))
                xe_ = n_['x'] + n_['w'] - tr_ * 0.3 * n_.get('s', 11)
                new_l.append({**sty_, 'd': f'M{n_["x"]:.2f} {n_["y"] + 1.3:.2f}H{xe_:.2f}V{n_["y"] + 1.8:.2f}H{n_["x"]:.2f}Z'})
        out_rows.append((ytop_, ytop_ + rh_))
        ytop_ += rh_
    H1 = round(ytop_, 2)
    for x in cols_[1:-1]:
        new_l.append({**sty_, 'd': f'M{x - 0.25:.2f} 0.00H{x + 0.25:.2f}V{H1:.2f}H{x - 0.25:.2f}Z'})
    for _, y1_ in out_rows[:-1]:
        new_l.append({**sty_, 'd': f'M{L:.2f} {y1_ - 0.25:.2f}H{M:.2f}V{y1_ + 0.25:.2f}H{L:.2f}Z'})
    if out_rows and any(t['y'] > H0 + 1 and L < t['x'] < M for t in rest_):
        new_l.append({**sty_, 'd': f'M{L:.2f} {H1 - 0.25:.2f}H{M:.2f}V{H1 + 0.25:.2f}H{L:.2f}Z'})   # (r74 601) a note under
        #                                                 the table in the same cell: the table's bottom edge drawn
    keep_l = [l for l, b_ in lb_ if b_[1] > H0 + 1 and not (b_[2] - b_[0] < 1.6 and b_[1] < H0 + 3)]
    dh_ = H1 - H0
    v['text'] = new_t + [dict(t, y=round(t['y'] + dh_, 2)) if t['y'] > H0 + 1 else t for t in rest_]
    v['lines'] = new_l + [dict(l, d=_map_path(l['d'], lambda x: x, lambda y: y + dh_)) for l in keep_l]
    for k_ in ('figs', 'images', 'glyphs'):
        if v.get(k_):
            v[k_] = [dict(f, y=round(f['y'] + dh_, 2)) if f['y'] > H0 + 1 else f for f in v[k_]]
    if MP.ALEVEL and not v.get('figs') and not v.get('glyphs'):
        _wc_note_flow(v, L, M, H1, tk)            # (r75, 630) the note under the table: 11 pt, one line's gap
    return H1


def _wc_note_flow(v, L, M, H1, tk):
    """(r75, 630, 2014 MJ 33 2(f) 'why space between the bottom of the table and the note, and the note should be in
    normal font size'): the words printed under a limitations table were scaled with the table (9.6 pt) and kept their
    printed distance under it (two lines). Ours: 11 pt, flowed from the cell's text left to the Answer column's right,
    a new line only where the printed line ended short; the first line one line under the table."""
    nt_ = sorted([t for t in v['text'] if t['y'] > H1 + 1 and L < t['x'] < M], key=lambda t: (round(t['y']), t['x']))
    bbs_ = [MP._bbox(l['d']) for l in v['lines']]
    if not nt_ or any(b_ and b_[1] > H1 + 1 and not (b_[3] - b_[1] < 2.5 and b_[2] - b_[0] < 200) for b_ in bbs_):
        return                                    # (drawings under it other than underlines: as placed)
    big_ = max(t.get('s', 11) for t in nt_)
    k_ = 11.0 / big_ if big_ < 11 else 1.0
    lns_ = []
    for t in nt_:
        if t.get('s', 11) >= 0.85 * big_ and (not lns_ or abs(lns_[-1][0]['y'] - t['y']) >= 2.5):
            lns_.append([t])
        elif lns_:
            lns_[-1].append(t)
    X0_, X1_ = L + 5.0, M - 5.0
    x_, y_ = X0_, H1 + 14.0
    moves_ = {}
    for n_, ln_ in enumerate(lns_):
        ln_.sort(key=lambda t: t['x'])
        if n_:
            prev_end_ = max(t['x'] + t['w'] for t in lns_[n_ - 1])
            if prev_end_ < M - 5 - 0.15 * (M - L) or ln_[0]['t'].startswith('*'):   # the printed line ended short /
                #                                 a new footnote ('** Credit in ...'): a new line
                x_, y_ = X0_, y_ + 12.64
            else:
                x_ += 3.06
        for j_, t in enumerate(ln_):
            sm_ = t.get('s', 11) < 0.85 * big_
            s_ = round(t.get('s', 11) * k_, 2)
            w_ = round(_al_tw(t['t'], t.get('f', 'sans'), s_, bool(t.get('b'))), 2) if not sm_ else round(t['w'] * k_, 2)
            if j_ and not sm_:
                g_ = t['x'] - (ln_[j_ - 1]['x'] + ln_[j_ - 1]['w'])
                if g_ > 0.5:
                    x_ += 3.06
            if not sm_ and x_ + w_ > X1_ and x_ > X0_ + 1:
                x_, y_ = X0_, y_ + 12.64
            base_ = ln_[0]['y']
            moves_[id(t)] = (round(x_, 2), round(y_ + (t['y'] - base_) * k_, 2), s_, w_, t['x'], t['y'])
            x_ += w_
    nl_ = []
    for l in v['lines']:                          # underlines go with their word
        b_ = MP._bbox(l['d'])
        if b_ and b_[1] > H1 + 1:
            o_ = next((t for t in nt_ if 0 <= b_[1] - t['y'] <= 4 and t['x'] - 1 <= b_[0] <= t['x'] + t['w']), None)
            if o_ is None:
                continue
            nx_, ny_, _, nw_, ox_, oy_ = moves_[id(o_)]
            l = dict(l, d=_map_path(l['d'], lambda x: nx_ + (x - ox_) * (nw_ / o_['w'] if o_['w'] else 1), lambda y: ny_ + (y - oy_)))
        nl_.append(l)
    v['lines'] = nl_
    for t in nt_:
        t['x'], t['y'], t['s'], t['w'] = moves_[id(t)][:4]

def _cell_fallback(u, first):
    """A row the re-wrap cannot handle (inner table, drawn symbol, fraction bars ...): keep OUR columns and sizes.
    Question label and marks stay 11 pt in our columns; only the answer cell's content is scaled to fit the Answer
    column (inner tables, diodes and fractions keep their drawing). Dhruv 2026-11-05: rows must look like the others."""
    rr = []                                           # thin rules only: other drawings (arrowheads, circles) stay as content
    for l in u['lines']:
        if l.get('fill', '#000000').lower() == '#ffffff' and 'stroke' not in l:
            continue
        for sub in re.findall(r'M[^M]+', l['d']):
            bb = MP._bbox(sub)
            if bb is not None and bb[3] > 0.6 and min(bb[2] - bb[0], bb[3] - bb[1]) <= 1.3:
                rr.append(bb)
    vs = [r for r in rr if r[2] - r[0] < 1.3 and r[3] - r[1] > 1.5]
    cov = {}
    for x in MP._cluster([(r[0] + r[2]) / 2 for r in vs]):
        cov[x] = sum(r[3] - r[1] for r in vs if abs((r[0] + r[2]) / 2 - x) < 1.5)
    h = u['h']
    tot_y = [t['y'] for t in u['text'] if re.fullmatch(r'Total:?', t['t'])]
    draw_y = []                                       # drawings count as content too (2023 MJ 33 q8: symbol boxes and matching lines)
    for l in u['lines']:
        bb_ = MP._bbox(l['d'])
        if bb_ is None:
            pts_ = [float(x) for x in MP.NUM.findall(l['d'])]
            bb_ = (min(pts_[0::2]), min(pts_[1::2]), max(pts_[0::2]), max(pts_[1::2])) if len(pts_) >= 4 else None
        if bb_ is not None and not (bb_[3] - bb_[1] < 1.3 and bb_[2] - bb_[0] > 0.5 * u['w']) and not (bb_[2] - bb_[0] < 1.3 and bb_[3] - bb_[1] > 0.5 * u['h']):
            draw_y.append(bb_[3])
    ink_y = [t['y'] for t in u['text'] if not any(abs(t['y'] - y) < 2.5 for y in tot_y)] + [f['y'] + f.get('h', 0) for k_ in ('figs', 'images', 'glyphs') for f in u.get(k_) or []] + draw_y
    hy = collections.defaultdict(float)
    for r in rr:
        if r[3] - r[1] < 1.3 and r[2] - r[0] > 1.3:
            hy[round(r[1])] += r[2] - r[0]
    for y in sorted(hy):                               # an empty band under a full-width rule (2017 MJ 32 q11): not part of the row
        if hy[y] > 0.9 * u['w'] and 4 < y < h - 4 and ink_y and max(ink_y) < y:
            h = float(y); break
    full = sorted(x for x, c in cov.items() if c >= 0.6 * h and 20 < x < u['w'] - 8)
    if MP.CHEM and first and first.get('edges'):     # (C4a 2017 MJ 41 1(c)) the Answer | Marks rule is missing beside an inner table
        inner_ = [x for x, c in cov.items() if 20 < x and c < 0.6 * h and not any(abs(x - e) < 6 for e in first['edges'])]
        if len(inner_) >= 2:                          # (only beside an inner table: its own rules; never a heading row, 2021 ON 63)
            full = sorted(set(full) | {x for x, c in cov.items() if c >= 0.3 * h and 20 < x < u['w'] - 8 and x not in full
                                       and any(abs(x - e) < 6 for e in first['edges'])})   # printed across both columns: still the column rule
    cx_ = [t['x'] + t['w'] / 2 for t in u['text']]
    four = bool(first) and len([w for w in first['new_w'] if w >= 20]) == 4
    while len(full) >= (4 if four else 2) and not any(c > full[-1] for c in cx_):
        if MP.ALEVEL and any(x > full[-1] + 20 and c >= 0.6 * h for x, c in cov.items()):
            break                                     # 9702 (A1 485): an empty Marks cell - the table's border is further right
        full.pop()                                    # the table's own right border (2016 MJ 43: 9 pt inside the cut)
                                                      # (not the Guidance rule of an empty Guidance cell, 2026 MJ 41 q8)
    left = [x for x, c in cov.items() if x <= 20 and c >= 0.6 * h]
    if len(full) == 1 and left and any(c > full[0] for c in cx_):
        full = [max(left)] + full                     # a continuation row with an empty question column (2020 MJ 31 q11, page 2)
    outer = [x for x in cov if x <= 20 or x >= u['w'] - 8 or (full and x > full[-1] + 2)]
    outer = [x for x in outer if x not in full]
    if len(full) >= 2:                                # the paper's grand total in a grey cell under the last question (2016 ON 43 q11)
        e2_ = full[-1]
        ink2 = [t['y'] for t in u['text'] if not any(abs(t['y'] - y) < 2.5 for y in tot_y)
                and not (t['x'] + t['w'] / 2 > e2_ and re.fullmatch(r'\d+', t['t']))] + \
               [f['y'] + f.get('h', 0) for k_ in ('figs', 'images', 'glyphs') for f in u.get(k_) or []] + draw_y
        for y in sorted(hy):
            if hy[y] > 0.6 * u['w'] and 4 < y < h - 4 and ink2 and max(ink2) < y:
                h = float(y); break
    if MP.ALEVEL and first and len(first.get('edges') or []) >= 3:   # 9702: only the table's own column rules split the
        full_ = [x for x in full if any(abs(x - e) < 6 for e in first['edges'])]   # row - a tick table inside the Guidance
        if len(full_) >= 2:                                               # cell has rules of its own (2026 MJ 44 1(c), r64)
            full = sorted(set(full_) | {x for x, c in cov.items() if c >= 0.3 * h and 20 < x < u['w'] - 8
                                        and any(abs(x - e) < 6 for e in first['edges'][:3])})   # (segmented column rules)
            best_ = {}                                # one rule per printed column edge: the tick table's own left border
            for x in full:                            # 5 pt right of the Guidance rule is not a second column (round 65)
                e_ = min(first['edges'], key=lambda e: abs(x - e))
                if e_ not in best_ or abs(x - e_) < abs(best_[e_] - e_):
                    best_[e_] = x
            full = sorted(best_.values())
    guide = None
    if first:
        nw = [w for w in first['new_w'] if w >= 20]
        L = first['new_edges'][0]; M = first['new_edges'][1 if len(nw) == 4 else len(nw) - 2]
        if len(nw) == 4 and len(full) >= 3:           # Q | Answer | Marks | Guidance (2026 MJ)
            xr = max([x for x in outer if x > full[-1]] + [u['w']])
            guide = {'G': first['new_edges'][2], 'e3': full[-1], 'xr': xr}
            full = full[:-1]
    else:
        L, M = 44.0, W - 44.0
    has_marks = True
    if len(full) >= 2:
        e1, e2 = full[0], full[-1]                    # label | answer ... answer | marks
    elif first and u['text'] and not u.get('figs') and not u.get('images') and not u.get('glyphs') and len({round(t['y']) for t in u['text']}) == 1:
        return _heading_row(u, L)                     # a heading row across answer and marks ('8  Hydroelectric', 2017 ON 41)
    else:
        return None
    return _cell_layout(u, h, e1, e2, L, M, has_marks, outer, rr, cov, guide=guide)


def _heading_row(u, L):
    ws = sorted(u['text'], key=lambda t: t['x'])
    lab = ws[0] if re.fullmatch(r'\d{1,2}(\([a-z]+\))*(\([ivx]+\))*', ws[0]['t']) else None
    rest = [t for t in ws if t is not lab]
    v = {'src': u['src'], 'w': W, 'h': 20.0, 'text': [], 'lines': [_rect(L - 0.3, 0, L + 0.3, 20.0)], 'figs': [], 'glyphs': [], 'heading': True}
    if lab is not None:
        n = dict(lab); n['x'] = round((L - lab['w']) / 2, 2); n['y'] = 14.0; v['text'].append(n)
    if rest:
        x0 = rest[0]['x']
        for t in rest:
            n = dict(t); n['x'] = round(L + 5 + (t['x'] - x0), 2); n['y'] = 14.0; v['text'].append(n)
    return v


def _map_path(d, fx, fy):
    out = []
    for cmd, args in re.findall(r'([A-Za-z])([^A-Za-z]*)', d):
        n = [float(x) for x in MP.NUM.findall(args)]
        if cmd in 'MLCSQT':
            n = [fx(a) if i % 2 == 0 else fy(a) for i, a in enumerate(n)]
        elif cmd == 'H':
            n = [fx(a) for a in n]
        elif cmd == 'V':
            n = [fy(a) for a in n]
        out.append(cmd + ' '.join(f'{a:.2f}' for a in n))
    return ''.join(out)


def _reflow_table(TT, LL, PP, vx, A, mins_in=None, rec=None, pad=10):
    """An inner table too wide for our Answer column even with narrow columns (side-by-side 'OR' alternatives,
    2019 ON 43 q9): keep the normal font size and wrap each cell's text inside its column; rows grow taller.
    Returns (texts, lines, pics, width, ymap) in table coordinates (x from 0, y = mapped source y)."""
    cw_ = lambda x: next((c - a for a, c in zip(vx, vx[1:]) if a - 1 <= x <= c + 1), 1e9)
    hz = [b for l, b in LL if b[3] - b[1] < 1.3 and b[0] < vx[-1] - 2 and b[2] > vx[0] + 2
          and b[2] - b[0] >= 0.6 * cw_((b[0] + b[2]) / 2)]        # (an underline is not a row rule: 2019 ON 41 q6 'joined')
    vt = [b for l, b in LL if b[2] - b[0] < 1.3 and b[3] - b[1] >= 4 and vx[0] - 2 <= (b[0] + b[2]) / 2 <= vx[-1] + 2]
    ytop = min([b[1] for b in vt] + [b[1] for b in hz]); ybot = max([b[3] for b in vt] + [b[3] for b in hz])
    ys = MP._cluster([(b[1] + b[3]) / 2 for b in hz if ytop - 1 <= b[1] <= ybot + 1])
    ys = sorted(set([round(ytop, 2)] + [y for y in ys if ytop + 2 < y < ybot - 2] + [round(ybot, 2)]))
    cols = list(zip(vx, vx[1:]))
    colof = lambda x: next((j for j, (a, c) in enumerate(cols) if a - 1 <= x <= c + 1), None)
    rowof = lambda y: next((i for i, (a, c) in enumerate(zip(ys, ys[1:])) if a - 1 <= y <= c + 1), None)
    cells = {}
    for t in TT:
        j = colof(t['x'] + t['w'] / 2); i = rowof(t['y'] - 0.35 * t.get('s', 10))
        if j is None or i is None:
            return None
        cells.setdefault((i, j), []).append(t)
    old = [c - a for a, c in cols]
    mins = [max([t['w'] for (i, j), ws in cells.items() if j == jj for t in ws] + [10]) + pad for jj in range(len(cols))]
    if rec is not None:
        rec.append(mins)
    if mins_in is not None:                            # the same table design in other sub-rows: same column widths (round 18)
        mins = [max(a, b) for a, b in zip(mins, mins_in)]
    avail = A - 4
    f = avail / sum(old)
    new = [max(m, w * f) for m, w in zip(mins, old)]
    over = sum(new) - avail
    if over > 0:
        flex = [n - m for n, m in zip(new, mins)]
        if sum(flex) < over:
            return None
        new = [n - over * fl / sum(flex) for n, fl in zip(new, flex)]
    nx = [0.0]
    for w in new:
        nx.append(nx[-1] + w)
    # reflow every cell; row heights from the tallest cell
    placed, need_h = [], {}
    for (i, j), ws in cells.items():
        a, c = cols[j]; x0 = nx[j] + pad / 2.5; x1 = nx[j + 1] - pad / 2.5
        anch = []
        for y0 in sorted(t['y'] for t in ws if t.get('s', 11) >= 9):   # baselines within 3 pt are one line (big brackets)
            if not anch or y0 - anch[-1] > 3:
                anch.append(round(y0))
        def key(t):                                    # sub/superscripts (R₁, cm³) stay on their line
            if not anch:
                return round(t['y'])
            a_ = min(anch, key=lambda a: abs(a - t['y']))
            return a_ if abs(a_ - t['y']) <= (3.5 if t.get('s', 11) >= 9 else 7) else round(t['y'])
        lines_ = {}
        for t in sorted(ws, key=lambda t: (key(t), t['x'])):
            lines_.setdefault(key(t), []).append(t)
        lines_ = dict(sorted(lines_.items()))
        # a line that ran to the cell's right edge was wrapped by the printer: it goes on in the next line (2024 MJ 43 q10
        # '... intact / pipe as well cracked'); a line starting 'OR' / 'AND' / a bullet is a new line
        mer = []
        base_of, joined = {}, set()
        for lw in lines_.values():
            b_ = max(lw, key=lambda o: o.get('s', 11))['y']
            for t in lw:
                base_of[id(t)] = b_
        for k_, lw in lines_.items():
            body_ = [t for t in lw if t.get('s', 11) >= 9] or lw
            w0 = min(body_, key=lambda t: t['x'])
            if (mer and max(t['x'] + t['w'] for t in mer[-1][1]) + 3 + w0['w'] >= c - 4 and min(t['x'] for t in body_) <= a + 12
                    and not re.match(r'(OR|AND|or|and)$|[•▪–-]$', min(body_, key=lambda t: t['x'])['t'].strip())):
                joined.add(id(min(body_, key=lambda t: t['x'])))
                mer[-1] = (mer[-1][0], mer[-1][1] + list(lw))
                continue
            mer.append((k_, list(lw)))
        lines_ = dict(mer)
        first = min(t['y'] for t in ws) - ys[i]
        lh = max(t.get('s', 10) for t in ws) * 1.2
        y = first; out = []
        centred = all(abs((min(t['x'] for t in lw) + max(t['x'] + t['w'] for t in lw)) / 2 - (a + c) / 2) < 4 for lw in lines_.values()) \
            and any(min(t['x'] for t in lw) - a > 8 for lw in lines_.values())   # (a line filling its cell is not centred: 2022 ON 42 q2)
        for k, lw in enumerate(lines_.values()):
            if k:
                y += lh
            cur, row_ = x0, []
            prev = None
            for t in lw:
                gap = 0 if prev is None else (3.0 if id(t) in joined else min(max(t['x'] - (prev['x'] + prev['w']), 2.0), 6.0))
                if row_ and cur + gap + t['w'] > x1:
                    out.append(row_); row_ = []; y += lh; cur = x0; gap = 0
                n = dict(t, _sx=t['x']); n['x'] = cur + gap; n['y'] = y + (t['y'] - base_of.get(id(t), t['y']))
                row_.append(n); cur = n['x'] + t['w']; prev = t
            out.append(row_)
        for row_ in out:
            if centred and row_:
                w_ = row_[-1]['x'] + row_[-1]['w'] - row_[0]['x']; sh = (x0 + x1) / 2 - w_ / 2 - row_[0]['x']
                for n in row_:
                    n['x'] += sh
            placed += [(i, n) for n in row_]
        need_h[i] = max(need_h.get(i, 0), y + 5)
    heights = [max(need_h.get(i, 0), 14.0) for i in range(len(ys) - 1)]
    Y = [0.0]
    for hgt in heights:
        Y.append(Y[-1] + hgt)
    def ymap(y):
        if y <= ys[0]:
            return y - ys[0]
        for i, (a, c) in enumerate(zip(ys, ys[1:])):
            if y <= c:
                return Y[i] + (y - a) / max(c - a, 1) * (Y[i + 1] - Y[i])
        return Y[-1] + (y - ys[-1])
    texts = [dict(n, y=round(Y[i] + n['y'], 2), x=round(n['x'], 2)) for i, n in placed]
    unders = []                                       # underlines ('joined', 'and') move with their word
    src_of = {}
    for (i, n), m in zip(placed, texts):
        src_of[(n['t'], n.get('_sx'))] = m
    for l, b in LL:
        if b[3] - b[1] < 1.3 and not any(b is h for h in hz) and b[2] - b[0] > 1:
            o = next((t for t in TT if 0.3 <= b[1] - t['y'] <= 5 and b[0] < t['x'] + t['w'] and b[2] > t['x']), None)
            m = src_of.get((o['t'], o['x'])) if o is not None else None
            if m is not None:
                unders.append(_rect(m['x'] + (b[0] - o['x']), m['y'] + (b[1] - o['y']), m['x'] + (b[2] - o['x']), m['y'] + (b[1] - o['y']) + max(b[3] - b[1], 0.5)))
    lines = []
    for k, y in enumerate(ys):                        # row rules where the source drew them (per column)
        for j, (a, c) in enumerate(cols):
            mid = (a + c) / 2
            if any(abs((b[1] + b[3]) / 2 - y) < 1.5 and b[0] <= mid <= b[2] for b in hz):
                lines.append(_rect(nx[j], Y[k] - 0.25, nx[j + 1], Y[k] + 0.25))
    for k in (0, len(ys) - 1):                        # the table's top/bottom edge lost with the row's own border (2023 FM 42 q1)
        y = ys[k]
        if not any(abs((b[1] + b[3]) / 2 - y) < 1.5 for b in hz) and any(b[1] - 1 <= y <= b[3] + 1 for b in vt):
            lines.append(_rect(nx[0], Y[k] - 0.25, nx[-1], Y[k] + 0.25))
    for j, x in enumerate(vx):                        # column rules where the source drew them (per row)
        for i, (a, c) in enumerate(zip(ys, ys[1:])):
            mid = (a + c) / 2
            if any(abs((b[0] + b[2]) / 2 - x) < 1.5 and b[1] <= mid <= b[3] for b in vt):
                lines.append(_rect(nx[j] - 0.25, Y[i], nx[j] + 0.25, Y[i + 1]))
    pics = []
    for k_, f_ in PP:
        j = colof(f_['x']); i = rowof(f_['y'])
        if j is None or i is None:
            return None
        g = dict(f_); g['x'] = round(nx[j] + (f_['x'] - cols[j][0]) * new[j] / old[j], 2); g['y'] = round(ymap(f_['y']), 2)
        pics.append((k_, g))
    for m in texts:
        m.pop('_sx', None)
    return texts, lines + unders, pics, nx[-1], ymap


def _guide_band(v, gd_t, inb, b0, band0, guide):
    """The Guidance column of one cell (2026 MJ; MS rules 13). Paragraphs are re-wrapped to our Guidance column and start
    level with the Answer line they stood beside in the print (guide['anchors']: printed y -> our y). Fractions stay stacked
    on their line. Pictures: pictures that touch count as ONE picture; a picture keeps its printed size, shrunk only to fit
    the column and never below 60 %; a picture that would have to shrink more goes to its own full-width line under the
    row (guide['wide']). Nothing overlaps. Returns the bottom of the column's content."""
    ws = [t for t in gd_t if inb(t['y'] - 0.35 * t.get('s', 10))]
    G, e3, xr = guide['G'], guide['e3'], guide['xr']
    nw = W - G
    pics = guide.get('pics') or []
    if not ws and not pics:
        return band0
    by_line = {}
    for sy, ny in guide.get('anchors') or [(b0, band0)]:
        k_ = round(sy)                                 # one anchor per printed line: the line's first (left-most) word
        if k_ not in by_line or ny < by_line[k_][1]:
            by_line[k_] = (sy, ny)
    anchors = sorted(by_line.values())
    def ymap(y):                                       # our y for a printed y: from the last Answer line at or above it
        a_ = [p_ for p_ in anchors if p_[0] <= y + 1]
        sy, ny = a_[-1] if a_ else anchors[0]
        return ny + (y - sy)
    # fractions: numerator + denominator over a bar move as one piece on their host line
    ws = [dict(t) for t in ws]
    for k, (l, bb) in enumerate(guide.get('lines') or []):
        if bb[3] - bb[1] > 1.3 or bb[2] - bb[0] > 90:
            continue
        num = [t for t in ws if 0.3 <= bb[1] - t['y'] <= 5 and bb[0] - 1 <= t['x'] + t['w'] / 2 <= bb[2] + 1]
        den = [t for t in ws if 0 < t['y'] - bb[3] <= 13 and bb[0] - 1 <= t['x'] + t['w'] / 2 <= bb[2] + 1]
        host = [t for t in ws if num and den and min(o['y'] for o in num) + 1 < t['y'] < max(o['y'] for o in den) - 1
                and t not in num + den]
        if num and den and host:
            hy = min(host, key=lambda t: abs(t['y'] - (bb[1] + 3)))['y']
            for t in num + den:
                t['_stack'] = k; t['_hy'] = hy
    s_ = max([t.get('s', 10) for t in ws] + [10])
    pitch = round(s_ * 1.18, 2)
    items = []
    for p in MP._paragraphs(MP._groups(ws), xr, e3, guidance=True):
        y0 = min(w['y'] - 0.8 * w.get('s', 10) for ln in p['lines'] for g in ln for w in g['ws'])
        items.append((y0, 'p', p))
    rows = []
    for k_, f in sorted(pics, key=lambda kf: kf[1]['y']):
        if rows and f['y'] < max(g['y'] + (g.get('h') or 0) for _, g in rows[-1]) - 2:
            rows[-1].append((k_, f))
        else:
            rows.append([(k_, f)])
    inline_ = []
    for r in rows:
        if MP.ALEVEL and len(r) == 1 and (r[0][1].get('h') or 0) < 16 and (r[0][1].get('w') or 0) < 24:
            f_ = r[0][1]                              # 9702 (round 65): a tick printed after 'Annotate with' stays on that line
            left_ = [w for w in ws if w['x'] + w['w'] <= f_['x'] + 1 and f_['y'] - 4 <= w['y'] - 0.35 * w.get('s', 10)
                     <= f_['y'] + (f_.get('h') or 0) + 4]
            if left_:
                inline_.append((r[0], max(left_, key=lambda w: w['x'])))
                continue
        items.append((min(f['y'] for _, f in r), 'r', r))
    items.sort(key=lambda it: it[0])
    bot, moved, prev = band0, [], None
    for y_src, kind, it in items:
        y = max(ymap(y_src), bot + (2 if kind == 'r' else 0))
        if prev is not None and prev[0] == 'r':      # text printed right under a picture follows it (the picture may be smaller)
            y = bot + max(2.0, min(y_src - prev[1], 6.0))
        if kind == 'r':
            it = sorted(it, key=lambda kf: kf[1]['x'])
            tw = (max(f['x'] + (f.get('w') or 0) for _, f in it) - min(f['x'] for _, f in it))   # touching = one picture
            k = min(1.0, (nw - 6) / tw) if tw else 1.0
            if k < 0.6:
                guide.setdefault('wide', []).append(it)      # too small in the column: a line of its own under the row
                continue
            x_base = min(f['x'] for _, f in it)
            x = G + 3 + max(0.0, (nw - 6 - tw * k) / 2)
            hmax = 0.0
            for k_, f in it:
                g = dict(f); g['x'] = round(x + (f['x'] - x_base) * k, 2); g['y'] = round(y + (f['y'] - y_src) * k, 2)
                if 'w' in g: g['w'] = round(g['w'] * k, 2)
                if 'h' in g: g['h'] = round(g['h'] * k, 2)
                if k_ == 'figs': g['k'] = round(f.get('k', 1) * k, 4)
                v.setdefault(k_, []).append(g)
                hmax = max(hmax, (g['y'] - y) + (g.get('h') or 0))
            bot = y + hmax + 2
            prev = ('r', max(f['y'] + (f.get('h') or 0) for _, f in it))
        else:
            prev = ('p', 0)
            rel = {'lines': [[dict(g, x=g['x'] - e3) for g in ln] for ln in it['lines']]}
            wl = MP._wrap(rel, nw - 2)
            g0 = it['lines'][0][0]; m0 = g0['ws'][0]
            base = y + 0.8 * m0.get('s', 10) if 'ref_y' not in g0 else y + 0.8 * s_
            first_ref = g0.get('ref_y', m0['y'])
            for j, ln in enumerate(wl):
                stacked = any('ref_y' in g for g, gx in ln)
                if stacked:
                    base += (0.7 if MP.ALEVEL else 0.45) * s_   # room for a fraction's numerator (9702: and a root's overline)
                for g, gx in ln:
                    m = g['ws'][0]; ref = g.get('ref_y', m['y'])
                    for w in g['ws']:
                        n = dict(w); n['x'] = round(G + gx + (w['x'] - m['x']), 2)
                        n['y'] = round(base + j * pitch + (w['y'] - ref), 2)
                        for k2 in ('_stack', '_hy'):
                            n.pop(k2, None)
                        v['text'].append(n); bot = max(bot, n['y'] + 4); moved.append((w, n))
                if stacked:
                    base += 0.45 * s_                  # ... and for its denominator
    for (k_, f), w0 in inline_:
        n0 = next((n for w, n in moved if w['x'] == w0['x'] and w['y'] == w0['y'] and w['t'] == w0['t']), None)
        if n0 is None:
            continue
        g = dict(f); g['x'] = round(n0['x'] + n0['w'] + (f['x'] - (w0['x'] + w0['w'])), 2)
        g['y'] = round(n0['y'] + (f['y'] - w0['y']), 2)
        v.setdefault(k_, []).append(g)
    for l, bb in guide.get('lines') or []:            # each drawing moves with the word it touches (or the nearest one)
        if not moved:
            break
        if MP.ALEVEL:
            nl_ = _alev_under(l, bb, [(w, n['x'], n['y']) for w, n in moved])
            if nl_:
                v['lines'] += nl_
                continue
            ov_ = [(w, n) for w, n in moved if bb[3] - bb[1] < 1.3 and -1 <= (w['y'] - 0.75 * w.get('s', 10)) - bb[3] <= 3
                   and w['x'] < bb[2] and w['x'] + w['w'] > bb[0]]
            if ov_:                                   # a root's overline goes with the word under it ('M' of sqrt(M/L)), not
                w, n = min(ov_, key=lambda wn: wn[0]['x'])   # with the end of the text line above it ('graph.', round 65)
                ddx, ddy = n['x'] - w['x'], n['y'] - w['y']
                v['lines'].append({**l, 'd': _map_path(l['d'], lambda x: x + ddx, lambda y: y + ddy)})
                continue
        def dist(w):
            dx_ = max(w['x'] - bb[2], bb[0] - (w['x'] + w['w']), 0)
            dy_ = max((w['y'] - 0.8 * w.get('s', 10)) - bb[3], bb[1] - (w['y'] + 0.25 * w.get('s', 10)), 0)
            return dx_ + 2 * dy_
        w, n = min(moved, key=lambda wn: dist(wn[0]))
        if dist(w) > 12:
            continue
        ddx, ddy = n['x'] - w['x'], n['y'] - w['y']
        v['lines'].append({**l, 'd': _map_path(l['d'], lambda x: x + ddx, lambda y: y + ddy)})
    return bot + 1


def _cell_layout(u, h, e1, e2, L, M, has_marks, outer, rr, cov=(), force=None, guide=None):
    """Dhruv 2026-11-05 (round 13): rows drawn cell-wise keep the NORMAL font size; the row grows instead.
    The answer cell is laid out band by band (bands = its sub-rows): an inner table gets narrower columns to fit its
    content; a text-only band that is too wide is re-wrapped; only a band with fractions/drawings that still does not
    fit is shrunk (just that band)."""
    T_ = 0.6
    WR = guide['G'] if guide else W               # right end of OUR marks column (Guidance follows, 2026 MJ)
    e3 = guide['e3'] if guide else 1e9
    A = M - L - 10                                    # room in our answer column
    v = {'src': u['src'], 'w': W, 'h': 0, 'text': [], 'lines': [], 'figs': [], 'glyphs': [], 'cell_scaled': 1.0}
    cy = lambda t: t['y'] - 0.35 * t.get('s', 10)
    ans_t = [t for t in u['text'] if e1 < t['x'] + t['w'] / 2 < e2 and t['y'] < h - 1]
    lab_t = [t for t in u['text'] if t['x'] + t['w'] / 2 < e1 and t['y'] < h - 1]
    mrk_t = [t for t in u['text'] if e2 < t['x'] + t['w'] / 2 < e3 and t['y'] < h - 1]
    gd_t = [t for t in u['text'] if t['x'] + t['w'] / 2 > e3 and t['y'] < h - 1]
    ans_l = []
    for l in u['lines']:
        if (l.get('fill') or '').lower() in ('#ffffff', '#fff') and not l.get('stroke') or (l.get('stroke') or '').lower() in ('#ffffff', '#fff'):
            continue                                  # white paint (a hidden line, 2022 MJ 41 q9): nothing to draw
        b = MP._bbox(l['d'])
        if b is None:
            bb = [MP._bbox(sub) for sub in re.findall(r'M[^M]+', l['d'])]
            b = None if any(x is None for x in bb) or not bb else (min(x[0] for x in bb), min(x[1] for x in bb), max(x[2] for x in bb), max(x[3] for x in bb))
        if b is None:                                 # a curve (brace, arc): keep it, place it by its first point
            allp = [float(x) for x in MP.NUM.findall(l['d'])]
            pts = allp[:2]
            if len(pts) == 2 and e1 < pts[0] < e2 and pts[1] < h:
                cb = (min(allp[0::2]), min(allp[1::2]), max(allp[0::2]), max(allp[1::2]))
                if cb[3] - cb[1] > 20 and cb[2] - cb[0] < 14:   # a tall brace: its whole box (it is stretched to its lines)
                    ans_l.append((l, cb)); continue
                ans_l.append((l, (pts[0], pts[1], pts[0], pts[1]))); continue
            continue
        if b[2] - b[0] < 1.3 and any(abs((b[0] + b[2]) / 2 - e) < 2 for e in [e1, e2] + outer):
            continue                                  # a column rule: ours are drawn instead
        if b[0] < e1 - 2 or b[2] > e2 + 2 or b[1] >= h - 1.5:
            continue
        if b[3] - b[1] < 1.3 and (b[1] <= 3.5 or b[3] >= h - 1.5) and b[2] - b[0] >= 0.85 * (e2 - e1):
            continue                                  # the row's own top/bottom border: ours instead (an inner table's own edge stays)
        if b[1] < -0.5 and b[3] <= 3.2:
            continue                                  # a strip of the header row above (grey, 2020 MJ 31 q11)
        ans_l.append((l, b))
    # a sub-row rule runs across the whole answer cell; an inner table's own edge stops short of it (2023 FM 42 q1)
    is_sep = lambda b: b[3] - b[1] < 1.3 and b[0] <= e1 + 4 and b[2] >= e2 - 4
    seps = MP._cluster([(b[1] + b[3]) / 2 for l, b in ans_l if is_sep(b)])
    sep_m = {y: any(r[3] - r[1] < 1.3 and abs((r[1] + r[3]) / 2 - y) < 1.5 and r[2] > e2 + 5 for r in rr) for y in seps}
    sep_g = {y: any(r[3] - r[1] < 1.3 and abs((r[1] + r[3]) / 2 - y) < 1.5 and r[2] > e3 + 5 for r in rr) for y in seps}
    gstate = {'start': None, 'y0': 0.0, 'bot': 0.0}   # a Guidance cell spanning several Answer sub-rows (no rule across it)
    def g_open(i, band0, b0):
        if not guide:
            return
        guide.setdefault('anchors', []).append((b0 - 0.01, band0))   # (the band's top; its lines' own anchors come first)
        if gstate['start'] is not None:
            return
        j = i
        while j < len(seps) and not sep_g.get(seps[j], True):
            j += 1                                    # bands i..j share one Guidance cell
        gstate.update(start=i, end=j, band0=band0, lo_y=b0)
    def g_close(i, cum):
        if not guide or gstate['start'] is None or i < gstate['end']:
            return cum
        if gstate['start'] in drop_g:                  # (r67) a tick table repeating the Answer: not drawn
            gstate['start'] = None
            return cum
        lo, hi = bounds[gstate['start']], bounds[gstate['end'] + 1]
        last = gstate['end'] + 1 == len(bounds) - 1
        inb_g = lambda y: lo <= y < hi or (last and y >= hi)
        guide['pics'] = [(k_, f) for k_, f in gpics if inb_g(f['y'] + f.get('h', 0) / 2)]
        guide['lines'] = [(l, bb) for l, bb in glines if inb_g((bb[1] + bb[3]) / 2)]
        g_ = dict(guide); g_['anchors'] = [a for a in guide['anchors'] if a[0] >= gstate['lo_y'] - 1]
        tv_ = {round(bb[0]) for l, bb in g_['lines'] if bb[2] - bb[0] < 1.3 and bb[3] - bb[1] > 8}
        br_ = [t for t in gd_t if inb_g(t['y'] - 0.35 * t.get('s', 10)) and set(t['t']) & set('⎛⎜⎝⎞⎟⎠')] if MP.ALEVEL else []
        if MP.ALEVEL and (len(tv_) >= 2 or len(br_) >= 3):   # 9702 (r64, 2026 MJ 44 1(c)): a TABLE in the Guidance cell keeps its
            # (491) so do tall bracket drawings '(1/3)(Nm/V)' (2026 MJ 41 2(d)(ii)): a re-wrap tore them from their words
            ws_ = [t for t in gd_t if inb_g(t['y'] - 0.35 * t.get('s', 10))]     # layout: one uniform copy, never re-wrapped
            g_['lines'] = [(l, bb) for l, bb in g_['lines'] if not (bb[2] - bb[0] < 1.3 and bb[0] >= guide['xr'] - 4)]   # (not the cell border)
            if len(tv_) < 2:                         # (491) brackets, no table: the Guidance cell's own rules are not part of it
                gw_ = max(1.0, guide['xr'] - min(bb[0] for l, bb in g_['lines'])) if g_['lines'] else 1.0
                g_['lines'] = [(l, bb) for l, bb in g_['lines'] if not (bb[3] - bb[1] < 1.3 and bb[2] - bb[0] > 0.8 * gw_)
                               and not (bb[2] - bb[0] < 1.3 and bb[3] - bb[1] > 20)]
                tx1_ = max([t['x'] + t['w'] for t in gd_t if inb_g(t['y'] - 0.35 * t.get('s', 10))] or [guide['xr']])
                g_['lines'] = [(l, bb) for l, bb in g_['lines'] if bb[0] <= tx1_ + 2]   # (corner stubs of the cell border)
            xs_ = [t['x'] for t in ws_] + [bb[0] for l, bb in g_['lines']]
            xe_ = [t['x'] + t['w'] for t in ws_] + [bb[2] for l, bb in g_['lines']]
            ys_ = [t['y'] - t.get('s', 10) for t in ws_] + [bb[1] for l, bb in g_['lines']]
            ye_ = [t['y'] + 3 for t in ws_] + [bb[3] for l, bb in g_['lines']]
            if xs_:
                x0_, y0_ = min(xs_), min(ys_)
                kk_ = min(1.0, (W - guide['G'] - 8) / max(1.0, max(xe_) - x0_))
                gx_, gy_ = guide['G'] + 4, gstate['band0'] + 4
                sq_ = _alev_squeeze(ws_, g_['lines'], W - guide['G'] - 12) if MP.ALEVEL and kk_ < 0.95 and len(tv_) >= 2 else None
                if sq_:                                # 9702 (rounds 65-66): the table's columns narrowed to their contents - it
                    xm_, txt_, lns_, tw_ = sq_         # fits the Guidance cell at the normal size, centred in it, closed all round
                    ox_ = guide['G'] + 6 + max(0.0, (W - guide['G'] - 12 - tw_) / 2)
                    ybt_ = gy_
                    for t, nx in txt_:
                        n_ = dict(t); n_['x'] = round(ox_ + nx, 2); n_['y'] = round(gy_ + (t['y'] - y0_), 2)
                        v['text'].append(n_)
                        ybt_ = max(ybt_, n_['y'] + 3)
                    for l, d_ in lns_:
                        n_ = dict(l); n_['d'] = _map_path(d_, lambda x: ox_ + x, lambda y: gy_ + (y - y0_))
                        v['lines'].append(n_)
                        bb_ = MP._bbox(n_['d'])
                        if bb_:
                            ybt_ = max(ybt_, bb_[3])
                    gstate['start'] = None
                    return max(cum, ybt_ + 6)
                lw_ = _alev_line_wrap(ws_, g_['lines'], W - guide['G'] - 12) if MP.ALEVEL and len(tv_) < 2 and kk_ < 0.999 else None
                if lw_:                                # (Dhruv r67) brackets at full size: lines broken between groups, not shrunk
                    mv_, hgt_ = lw_
                    for kind_, it_, dx_, dy_ in mv_:
                        if kind_ == 't':
                            n_ = dict(it_); n_['x'] = round(gx_ + it_['x'] + dx_ - x0_, 2); n_['y'] = round(gy_ + it_['y'] + dy_, 2)
                            v['text'].append(n_)
                        else:
                            n_ = dict(it_); n_['d'] = _map_path(it_['d'], lambda x, d=dx_: gx_ + (x + d - x0_), lambda y, d=dy_: gy_ + y + d)
                            v['lines'].append(n_)
                    gstate['start'] = None
                    return max(cum, gy_ + hgt_ + 4)
                if kk_ < 0.8:                          # too small in the Guidance column: under the Answer lines
                    kk_ = min(1.0, (M - L - 12) / max(1.0, max(xe_) - x0_))   # inside the Answer column
                    gx_, gy_ = L + 6, cum + 6
                for t in ws_:
                    n_ = dict(t); n_['x'] = round(gx_ + (t['x'] - x0_) * kk_, 2); n_['y'] = round(gy_ + (t['y'] - y0_) * kk_, 2)
                    n_['w'] = round(t['w'] * kk_, 2); n_['s'] = round(t.get('s', 10) * kk_, 2)
                    v['text'].append(n_)
                for l, bb in g_['lines']:
                    n_ = dict(l); n_['d'] = _map_path(l['d'], lambda x: gx_ + (x - x0_) * kk_, lambda y: gy_ + (y - y0_) * kk_)
                    if 'sw' in n_: n_['sw'] = round(n_['sw'] * kk_, 2)
                    v['lines'].append(n_)
                gstate['start'] = None
                return max(cum, gy_ + (max(ye_) - y0_) * kk_ + 4)
        bot = _guide_band(v, gd_t, inb_g, lo, gstate['band0'], g_)
        if g_.get('wide'):
            guide.setdefault('wide', []).extend(g_['wide'])
        gstate['start'] = None
        return max(cum, bot)
    ans_l = [(l, b) for l, b in ans_l if not is_sep(b)]
    pics = [(key, f) for key in ('figs', 'images', 'glyphs') for f in (u.get(key) or []) if f['x'] < e3]
    gpics = [(key, f) for key in ('figs', 'images', 'glyphs') for f in (u.get(key) or []) if f['x'] >= e3 - 2]
    glines = []                                        # drawings in the Guidance cell (root signs, fraction bars): move with their word
    if guide:
        for l in u['lines']:
            if (l.get('fill') or '').lower() in ('#ffffff', '#fff') and not l.get('stroke'):
                continue
            pts = [float(x) for x in MP.NUM.findall(l['d'])]
            if len(pts) < 4:
                continue
            bb = (min(pts[0::2]), min(pts[1::2]), max(pts[0::2]), max(pts[1::2]))
            if bb[0] < e3 + 1 or bb[1] >= h - 1.5 or (bb[3] - bb[1] < 1.3 and bb[2] - bb[0] > 0.8 * (u['w'] - e3)):
                continue                              # outside, or a rule of the cell
            if bb[2] - bb[0] < 1.3 and bb[3] - bb[1] > 0.6 * h:
                continue
            if any(f['x'] - 2 <= bb[0] and bb[2] <= f['x'] + (f.get('w') or 0) + 2 and f['y'] - 4 <= bb[1]
                   and bb[3] <= f['y'] + (f.get('h') or 0) + 2 for _, f in gpics):
                continue                              # drawn over a picture: part of the picture
            glines.append((l, bb))
    bounds = [0.0] + seps + [h]
    lines_m = {}
    for t in mrk_t:
        lines_m.setdefault(round(t['y']), []).append(t)
    lines_l = {}
    for t in lab_t:
        lines_l.setdefault(round(t['y']), []).append(t)
    span = lambda ws: (min(w['x'] for w in ws), max(w['x'] + w['w'] for w in ws))
    cum, sep_new, kmin, end_full = 0.0, [], 1.0, None
    drop_g, drop_sep = [], set()                       # 9702 (Dhruv r67, 2026 MJ 44 1(c)): a Guidance cell that is ONLY a tick
    if guide and MP.ALEVEL:                            # table (✓ under 'decreases / same / increases') repeats the Answer: it
        i_ = 0                                         # goes, and so do the sub-row lines it spanned
        while i_ < len(bounds) - 1:
            j_ = i_
            while j_ < len(seps) and not sep_g.get(seps[j_], True):
                j_ += 1
            lo_, hi_ = bounds[i_], bounds[min(j_ + 1, len(bounds) - 1)]
            gt_ = [t for t in gd_t if lo_ <= t['y'] - 0.35 * t.get('s', 10) < hi_]
            gv_ = {round(bb[0]) for l, bb in glines if lo_ <= (bb[1] + bb[3]) / 2 < hi_ and bb[2] - bb[0] < 1.3 and bb[3] - bb[1] > 8}
            if gt_ and any('✓' in t['t'] for t in gt_) and len(gv_) >= 2 and len(gt_) <= 16 and all(len(t['t']) <= 10 for t in gt_):
                drop_g.append(i_)
                drop_sep |= {bounds[k + 1] for k in range(i_, j_)}
            i_ = j_ + 1
    tabs = {}                                          # inner-table design (its column rules) -> [mins per band], reflowed?
    for i in range(len(bounds) - 1):
        b0, b1 = bounds[i], bounds[i + 1]
        inb = lambda y: b0 <= y < b1 or (i == len(bounds) - 2 and y >= b1)
        cut_ = sum(min(r[3], b1) - max(r[1], b0) for r in rr if r[2] - r[0] < 1.3 and abs((r[0] + r[2]) / 2 - e1) < 2 and r[3] > b0 and r[1] < b1)
        spanning = cut_ < 0.4 * (b1 - b0)            # a band across all columns ('Additional graph notes', 2020 ON 51 q4)
        if spanning and not any(sum(min(r[3], b1) - max(r[1], b0) for r in rr if r[2] - r[0] < 1.3 and abs((r[0] + r[2]) / 2 - x_) < 2
                                    and r[3] > b0 and r[1] < b1) >= 0.4 * (b1 - b0) for x_ in cov):
            continue                                  # text under the table, outside every cell ('Additional graph notes' below
                                                      # the table, 2020 ON 51 q4): general notes, not this question's answer
        if spanning:
            TT = [t for t in u['text'] if inb(cy(t)) and t['y'] < h - 1]
            e1b = min([t['x'] for t in TT] + [e1]) - 0.5
        else:
            TT = [t for t in ans_t if inb(cy(t))]
            e1b = e1
        LL = [(l, b) for l, b in ans_l if inb((b[1] + b[3]) / 2)]
        PP = [(k_, f) for k_, f in pics if inb(f['y'] + f.get('h', 0) / 2)]
        # an inner table: narrower columns, just wide enough for their content
        vx = MP._cluster([(b[0] + b[2]) / 2 for l, b in LL if b[2] - b[0] < 1.3 and b[3] - b[1] >= 6])
        if vx and not spanning and any(t['x'] + t['w'] / 2 < vx[0] for t in TT) and any(t['x'] + t['w'] / 2 > vx[-1] for t in TT):
            vx = [e1b + 0.5] + vx + [e2 - 0.5]          # columns filling the answer cell ('A ... | or | ... B', 2019 ON 43 q9, 41 q6)
        cols, chunk = [], {}
        if len(vx) >= 2:
            needs = []
            for a_, c_ in zip(vx, vx[1:]):
                ws = [t for t in TT if a_ < t['x'] + t['w'] / 2 < c_]
                byl = {}
                big = sorted({round(t['y']) for t in ws if t.get('s', 11) >= 9})
                for t in ws:                          # a sub/superscript belongs to its line ('a²', 2024 MJ 42 q1)
                    k_ = round(t['y'])
                    if t.get('s', 11) < 9 and big:
                        a_k = min(big, key=lambda b_: abs(b_ - t['y']))
                        if abs(a_k - t['y']) <= 7:
                            k_ = a_k
                    byl.setdefault(k_, []).append(t)
                wmax = 0.0
                for g in byl.values():                # a cell's line ('(output of AND)') moves as one piece
                    ga, gb = min(t['x'] for t in g), max(t['x'] + t['w'] for t in g)
                    for t in g:
                        chunk[id(t)] = (ga, gb)
                    wmax = max(wmax, gb - ga)
                needs.append((a_, c_, wmax + 12))
            tw_old = vx[-1] - vx[0]
            room = A - (vx[0] - e1b) - max(0.0, max([t['x'] + t['w'] for t in TT] + [vx[-1]]) - vx[-1]) - 4
            f = 1.0
            if tw_old > room:                         # shrink the columns only as much as needed, never below their content
                lo, hi = 0.0, 1.0
                for _ in range(30):
                    m_ = (lo + hi) / 2
                    if sum(max(nd, (c_ - a_) * m_) for a_, c_, nd in needs) > room: hi = m_
                    else: lo = m_
                f = lo
            cols = [(a_, c_, min(c_ - a_, max(nd, (c_ - a_) * f))) for a_, c_, nd in needs]
        def fxc(x, cols=cols):
            if not cols or x <= cols[0][0]:
                return x
            na = cols[0][0]
            for a_, c_, nwid in cols:
                if x <= c_:
                    return na + (x - a_) * nwid / (c_ - a_)
                na += nwid
            return x - (cols[-1][1] - na)
        def tx(t, cols=cols):                         # a table cell's text keeps its alignment inside the narrower column
            c = t['x'] + t['w'] / 2
            ga, gb = chunk.get(id(t), (t['x'], t['x'] + t['w']))
            gc = (ga + gb) / 2
            for j, (a_, c_, nwid) in enumerate(cols):
                if a_ < c < c_:
                    na = fxc(a_); nc = fxc(gc)
                    nx = max(na + 3, min(nc - (gb - ga) / 2, na + nwid - (gb - ga) - 3))
                    return nx + (t['x'] - ga)
            return fxc(t['x'])
        vys = [b for l, b in LL if b[2] - b[0] < 1.3 and b[3] - b[1] >= 6]
        tab_y0 = min([b[1] for b in vys] + [1e9]); tab_y1 = max([b[3] for b in vys] + [-1e9])
        tab_rows = lambda t: tab_y0 - 2 <= t['y'] - 0.35 * t.get('s', 10) <= tab_y1 + 2
        note = lambda t: bool(cols) and not tab_rows(t)   # a note above/below an inner table ('1 mark for each correct response')
        proxies = {}
        if MP.ALEVEL and PP and not cols:            # 9702 (Dhruv r66, 2025 ON 31 1(c)): a small sign printed as a picture inside a
            big_ = [t for t in TT if t.get('s', 11) >= 8]   # line ('increases ↑') is a word of that line: the row re-wraps at the
            keep_ = []                                 # normal size and the sign moves with its place in the line (never shrunk)
            for k_, f in PP:
                fw_, fh_ = f.get('w', 0), f.get('h', 0)
                on_ = [t for t in big_ if t['y'] - t.get('s', 10) - 1 <= f['y'] + fh_ / 2 <= t['y'] + 2]
                if 0 < fw_ < 14 and 0 < fh_ < 14 and on_:
                    o_ = min(on_, key=lambda t: abs(t['x'] - f['x']))
                    p_ = {'t': '\u2191', 'x': f['x'], 'w': fw_, 'y': o_['y'], 's': o_.get('s', 10), '_proxy': (k_, f)}
                    TT = TT + [p_]
                else:
                    keep_.append((k_, f))
            PP = keep_
        R = max([tx(t) + t['w'] for t in TT] + [fxc(b[2]) for l, b in LL] + [fxc(f['x']) + f.get('w', 0) for k_, f in PP] + [e1b])
        need = R - e1b
        e1b0 = e1b
        if need > A + 0.5:                            # blank space left of the content (an indented table, 2020 FM 32 q6): use it first
            lead = min([tx(t) for t in TT if not note(t)] + [fxc(b[0]) for l, b in LL] + [fxc(f['x']) for k_, f in PP] + [R]) - e1b
            sh = min(need - A, max(0.0, lead - 6))
            e1b += sh; need -= sh
        X = lambda x: L + 5 + (x - e1b)
        decor = [(l, b) for l, b in LL]
        under = {}
        for l, b in decor:                            # underlines: they move with their word
            o = next((t for t in TT if 0.3 <= b[1] - t['y'] <= 5 and b[0] < t['x'] + t['w'] and b[2] > t['x'] and b[3] - b[1] < 1.3), None)
            under[id(l)] = o
        is_brace = lambda b: b[3] - b[1] > 20 and b[2] - b[0] < 14   # a tall bracket beside a list (2026 MJ 32 q3(b))
        pure = not PP and not cols and all(under[id(l)] is not None or is_brace(b) for l, b in decor)
        # chemistry: pictures (displayed formulae, pattern 286) on lines of their own do not stop the re-wrap - the text is
        # re-wrapped at the normal size and each picture moves down with the lines above it (never shrunk: ERROR_PATTERNS 288)
        pic_own = bool(getattr(MP, 'CHEM', False) and PP and not cols and TT and not decor
                       and all(f.get('w', 0) <= A + 0.5 for k_, f in PP)
                       and not any(f['y'] - 1 < t['y'] and t['y'] - t.get('s', 10) < f['y'] + f.get('h', 0) + 1 for k_, f in PP for t in TT))
        pure = pure or pic_own
        if MP.ALEVEL and not pure and not PP and not cols and decor and all(   # 9702 (round 65): root signs / big brackets of a
                under[id(l)] is not None or is_brace(b) or (b[2] - b[0] < 30 and b[3] - b[1] < 30) for l, b in decor) and not any(
                b[3] - b[1] < 1.3 and sum(1 for t in TT if b[0] - 1 <= t['x'] + t['w'] / 2 <= b[2] + 1 and 0 < b[1] - t['y'] <= 14) > 1
                for l, b in decor) and not any(t.get('s', 11) < 0.85 * max(o.get('s', 11) for o in TT) and len(t['t']) > 3
                                               for t in TT):   # (no long superscripts: '10^{gradient×lg(...)}' stays whole)
            #                                         (a wide fraction bar - a whole formula over P, 2026 MJ 37 1(f) - keeps the cell)
            pure = True                               # formula move with their words: the row re-wraps at the normal size
        kb, moves, extra = 1.0, {}, 0.0
        tkey = tuple(round(x) for x in vx) if cols else None
        if tkey and not spanning:                      # remember each band's table needs (same design in several sub-rows)
            rm = []
            _reflow_table([t for t in TT if tab_rows(t)], LL, PP, vx, A, rec=rm)
            if rm:
                tabs.setdefault(tkey, [[], False])[0].append(rm[0])
        if (need > A + 0.5 or spanning) and pure and TT:   # re-wrap the text lines of this band (wide gaps closed up)
            # a fraction (numerator / bar / denominator) belongs to the text line it sits in (2022 FM 32 q11 '... OR 240×48/590')
            line_of = {}
            ref_y = []                                  # baselines within 1.5 pt are one line ('ρ=' 0.8 pt off its brackets, 2026 MJ 41 q2)
            for t in sorted((t for t in TT if t.get('s', 11) >= 8), key=lambda t: t['y']):
                if ref_y and t['y'] - ref_y[-1][0] <= 1.5:
                    line_of[id(t)] = ref_y[-1][1]
                else:
                    ref_y.append((t['y'], round(t['y']))); line_of[id(t)] = round(t['y'])
            for t in TT:                                # a sub/superscript ('×10ᴺ') goes with the line it sits on
                if id(t) not in line_of:
                    near = min(ref_y, key=lambda r: abs(r[0] - t['y'])) if ref_y else None
                    line_of[id(t)] = near[1] if near and abs(near[0] - t['y']) <= 7 else round(t['y'])
            for l, b in decor:
                num = [t for t in TT if 0.3 <= b[1] - t['y'] <= 5 and b[0] - 1 <= t['x'] + t['w'] / 2 <= b[2] + 1]
                den = [t for t in TT if 0 < t['y'] - b[3] <= 13 and b[0] - 1 <= t['x'] + t['w'] / 2 <= b[2] + 1]
                if num and den:
                    yn, yd = min(t['y'] for t in num), max(t['y'] for t in den)
                    host = [t for t in TT if yn + 1 < t['y'] < yd - 1 and t not in num + den]
                    if host:
                        hy = line_of[id(min(host, key=lambda t: abs(t['y'] - (b[1] + 3))))]
                        for t in num + den:
                            line_of[id(t)] = hy
            gid_ = {}
            if MP.ALEVEL:                               # (Dhruv r67, 2021 ON 33 1(c)) a pair of BIG brackets and all between them
                bp_ = sorted((t for t in TT if set(t['t']) & set('⎛⎜⎝⎞⎟⎠')), key=lambda t: t['x'])   # (a fraction) is ONE
                cols_ = []                              # token on its host line: the wrap never tears it
                for t in bp_:
                    if cols_ and abs(t['x'] - cols_[-1][0]['x']) < 2:
                        cols_[-1].append(t)
                    else:
                        cols_.append([t])
                stk_, pairs_ = [], []
                for c_ in cols_:
                    tt_ = ''.join(t['t'] for t in c_)
                    if '⎞' in tt_ and stk_:
                        pairs_.append((stk_.pop(), c_))
                    if '⎛' in tt_:
                        stk_.append(c_)
                for k_, (o_, c_) in enumerate(pairs_):
                    top_ = min(t['y'] - t.get('s', 10) for t in o_ + c_); bot_ = max(t['y'] for t in o_ + c_)
                    xa_, xb_ = min(t['x'] for t in o_), max(t['x'] + t['w'] for t in c_)
                    mid_ = (top_ + bot_) / 2
                    ing_ = lambda t: xa_ - 0.5 <= t['x'] + t['w'] / 2 <= xb_ + 0.5 and top_ - 1 <= t['y'] - 0.35 * t.get('s', 10) <= bot_ + 1
                    hosts_ = [r for r in ref_y if top_ < r[0] < bot_ + 1 and any(
                        not ing_(o) and o.get('s', 11) >= 8 and abs(o['y'] - r[0]) <= 1.5 for o in TT)]
                    if not hosts_:
                        continue
                    hy_ = min(hosts_, key=lambda r: abs(r[0] - 3 - mid_))[1]
                    for t in TT:
                        if ing_(t):
                            line_of[id(t)] = hy_; gid_[id(t)] = k_
            for t in TT:                                # a sub/superscript follows the word it is attached to ('2.8×10ᴺ')
                if id(t) in gid_:
                    continue
                if t.get('s', 11) < 8:
                    base = [o for o in TT if o.get('s', 11) >= 8 and abs(o['y'] - t['y']) <= 7
                            and t['x'] - 3 <= o['x'] + o['w'] <= t['x'] + 1]
                    if base:
                        line_of[id(t)] = line_of[id(max(base, key=lambda o: o['x'] + o['w']))]
            rows_ = collections.OrderedDict()
            for t in sorted(TT, key=lambda t: (line_of[id(t)], t['x'])):
                rows_.setdefault(line_of[id(t)], []).append(t)
            rows_ = collections.OrderedDict(sorted(rows_.items()))
            for y_, ws in rows_.items():
                # pieces stacked over each other (a fraction) move as one token
                toks = []
                for t in sorted(ws, key=lambda t: t['x']):
                    if toks and id(t) in gid_ and any(gid_.get(id(o)) == gid_[id(t)] for o in toks[-1]):
                        toks[-1].append(t)                 # (r67) inside one pair of big brackets
                    elif toks and t['x'] < max(o['x'] + o['w'] for o in toks[-1]) - 0.5 and abs(t['y'] - toks[-1][0]['y']) > 2:
                        toks[-1].append(t)
                    elif toks and t['x'] - max(o['x'] + o['w'] for o in toks[-1]) < 2.0:
                        toks[-1].append(t)                 # no space between them ('2.8×10ᴺ'): never split
                    else:
                        toks.append([t])
                tx0 = lambda tk: min(o['x'] for o in tk); tw_ = lambda tk: max(o['x'] + o['w'] for o in tk) - tx0(tk)
                span_y = max(t['y'] for t in ws) - min(t['y'] for t in ws)
                if any(id(t) in gid_ for t in ws):       # (r67) a bracket group hangs ~1 line below its host line, not 2
                    span_y = max(0.0, max(t['y'] for t in ws) - y_)
                start = X(tx0(toks[0])); dx = 0.0; lh = max(t.get('s', 10) for t in ws) * 1.25 + span_y; prev = None; hang = None
                for tk in toks:
                    if prev is not None:
                        gap = (X(tx0(tk)) + dx) - (X(tx0(prev)) + moves[id(prev[0])][0] + tw_(prev))
                        if gap > 12 and (spanning or X(tx0(tk)) + dx + tw_(tk) > L + 5 + A):
                            dx -= gap - 3.5                # a wide gap (justified or column text): one space
                        elif gap > 12 and hang is None and not spanning:
                            hang = X(tx0(tk)) + dx         # 'MP2   Correct circuit ...': wrapped lines hang under 'Correct'
                    if X(tx0(tk)) + dx + tw_(tk) > L + 5 + A and X(tx0(tk)) + dx > start + 1:
                        dx = (hang if hang is not None and hang < L + 5 + A / 2 else start) - X(tx0(tk)); extra += lh
                    for t in tk:
                        moves[id(t)] = (dx, extra)
                    prev = tk
                # following lines move down by the extra lines so far (applied via moves of later words)
            for t in TT:
                if id(t) not in moves:
                    moves[id(t)] = (0.0, 0.0)
        elif (need > A + 0.5 or (force and tkey in force)) and cols and not spanning and all(vx[0] - 3 <= t['x'] + t['w'] / 2 <= vx[-1] + 3 or not tab_rows(t) for t in TT):
            full_ = abs(vx[0] - (e1b + 0.5)) < 0.01 and abs(vx[-1] - (e2 - 0.5)) < 0.01
            TT_out = [t for t in TT if not tab_rows(t)]   # a note under/over the table ('1 mark for each correct column')
            rf = _reflow_table([t for t in TT if tab_rows(t)], LL, PP, vx, (M - L + 4) if full_ else A,
                               mins_in=(force or {}).get(tkey))
            tight = False
            if rf is None and not full_:              # Dhruv, round 20: normal font size always - before any shrinking, the table
                rf = _reflow_table([t for t in TT if tab_rows(t)], LL, PP, vx, M - L + 2,   # may use the whole Answer cell with
                                   mins_in=(force or {}).get(tkey), pad=6)                 # slimmer cell padding (2026 MJ 43 q5)
                tight = rf is not None
            if rf is not None:
                tabs.setdefault(tkey, [[], False])[1] = True
            if rf is not None:                        # the table at the normal size, text wrapped inside its cells
                texts_, lines_, pics_, tw_, ymap_ = rf
                ox = L if full_ else (L + max(1.0, (M - L - tw_) / 2) if tight else L + 5 + (A - tw_) / 2)   # a table filling the cell meets our column rules (round 16)
                ytab = min([b[1] for l, b in LL if b[2] - b[0] < 1.3 and b[3] - b[1] >= 4] or [b0])   # the table's top
                oy = cum if full_ else cum + max(0.0, ytab - b0)   # a full-cell table starts on the row line (round 17)
                for n in texts_:
                    n['x'] = round(n['x'] + ox, 2); n['y'] = round(n['y'] + oy, 2); v['text'].append(n)
                for l in lines_:
                    v['lines'].append({**l, 'd': _map_path(l['d'], lambda x: x + ox, lambda y: y + oy)})
                for k_, g in pics_:
                    g['x'] = round(g['x'] + ox, 2); g['y'] = round(g['y'] + oy, 2); v.setdefault(k_, []).append(g)
                Ymap = lambda y: oy + ymap_(y)
                if has_marks:                         # the marks column's own sub-row lines, at the table's new row heights
                    for y_m in MP._cluster([(r[1] + r[3]) / 2 for r in rr if r[3] - r[1] < 1.3 and r[0] >= e2 - 2 and r[2] <= e3 + 2 and r[2] - r[0] > 5
                                            and b0 + 2 < (r[1] + r[3]) / 2 < b1 - 2 and (r[1] + r[3]) / 2 < h - 2]):
                        v['lines'].append(_rect(M, Ymap(y_m) - 0.25, WR, Ymap(y_m) + 0.25))
                for y_, ws in lines_m.items():
                    if not inb(y_ - 3):
                        continue
                    a_, c_ = span(ws)
                    for t in ws:
                        n = dict(t); n['x'] = round(WR - 6 - (c_ - a_) + (t['x'] - a_), 2)
                        n['y'] = round(cum + (t['y'] - b0) if t['y'] - 0.7 * t.get('s', 10) < ytab + 2 else Ymap(t['y']), 2)   # level with the label
                        v['text'].append(n)
                for y_, ws in lines_l.items():
                    if not inb(y_ - 3):
                        continue
                    a_, c_ = span(ws)
                    for t in ws:
                        n = dict(t); n['x'] = round((L - (c_ - a_)) / 2 + (t['x'] - a_), 2); n['y'] = round(cum + (t['y'] - b0), 2)
                        v['text'].append(n)
                tb = max([MP._bbox(l['d'])[3] for l in v['lines'][-len(lines_):] if MP._bbox(l['d'])] + [oy]) if lines_ else oy
                for t in TT_out:                      # notes keep their place above/below the table, left-aligned
                    n = dict(t); n['x'] = round(L + 5 + (t['x'] - (e1b0 if getattr(MP, 'CHEM', False) else e1b)), 2)   # (chemistry: never
                    #   the lead shift of an indented table - 2018 ON 43 4(b) notes went left out of the cell, 392)
                    n['y'] = round(cum + (t['y'] - b0) if t['y'] < tab_y0 else tb + (t['y'] - tab_y1), 2)
                    v['text'].append(n)
                g_open(i, cum, b0)
                cum = max([tb + (0 if full_ else 6)] + [n['y'] + 5 for n in v['text'] if n['x'] < WR])   # a full-cell table ends on the row line
                cum = g_close(i, cum)
                if full_ and cum > tb + 0.5:              # its column lines run on to the row line
                    for l in list(v['lines'][-len(lines_):]):
                        bb_ = MP._bbox(l['d'])
                        if bb_ and bb_[2] - bb_[0] < 1.3 and abs(bb_[3] - tb) < 0.6:
                            v['lines'].append(_rect(bb_[0], tb, bb_[2], cum))
                if i < len(bounds) - 2:
                    sep_new.append((cum, (sep_m.get(bounds[i + 1], False), sep_g.get(bounds[i + 1], False)) if guide else sep_m.get(bounds[i + 1], False))) if bounds[i + 1] not in drop_sep else None
                elif full_:
                    end_full = cum                    # the row ends on the table's last line (no 2 pt gap under it)
                continue
            kb = A / need
        elif MP.ALEVEL and need > A + 0.5 and not cols and not PP and TT and _alev_tail_wrap(TT, decor, X, L + 5 + A, moves):
            pass                                      # 9702 (round 65, 2026 MJ 37 1(f)): plain words after a formula wrap
        elif need > A + 0.5:
            kb = A / need
        kmin = min(kmin, kb)
        cxs = 0.0
        if (cols or PP) and not spanning and (TT or PP):
            # Dhruv, rounds 15-16: 'horizontal responsiveness' - a table or drawing keeps its ORIGINAL alignment in the answer
            # cell (centred stays centred, left stays left, right stays right), only fitted to our portrait column
            sx0 = min([t['x'] for t in TT if not note(t)] + [b[0] for l, b in LL] + [f['x'] for k_, f in PP])
            sx1 = max([t['x'] + t['w'] for t in TT if not note(t)] + [b[2] for l, b in LL] + [f['x'] + f.get('w', 0) for k_, f in PP])
            ml, mr = sx0 - e1, e2 - sx1
            nx0 = L + 5 + (fxc(sx0) - e1b) * kb; nx1 = L + 5 + (fxc(sx1) - e1b) * kb; bw = nx1 - nx0
            if abs(ml - mr) <= 0.25 * max(ml + mr, 1) + 6:
                cxs = (L + 5 + (A - bw) / 2) - nx0
            elif mr < ml:
                cxs = (L + 5 + A - bw - min(mr, 6)) - nx0
            cxs = max(L + 5 - nx0, min(cxs, L + 5 + A - nx1))
        def fy(y, dy=0.0):
            return cum + (y - b0) * kb + dy
        for t in TT:
            n = dict(t); dx, dy = moves.get(id(t), (0.0, 0.0))
            n['x'] = round(L + 5 + (tx(t) - e1b) * kb + dx + cxs, 2) if not note(t) else round(L + 5 + (t['x'] - e1b0) * kb + dx, 2)
            n['y'] = round(fy(t['y'], dy), 2)
            if t.get('_proxy'):                       # the sign's picture, where its proxy word went
                k_, f = t['_proxy']; g = dict(f)
                g['x'] = n['x']; g['y'] = round(n['y'] - (t['y'] - f['y']) * kb, 2)
                if kb < 1:
                    if 'w' in g: g['w'] = round(g['w'] * kb, 2)
                    if 'h' in g: g['h'] = round(g['h'] * kb, 2)
                    if k_ == 'figs': g['k'] = round(f.get('k', 1) * kb, 4)
                v.setdefault(k_, []).append(g)
                continue
            if kb < 1:
                n['s'] = round(t['s'] * kb, 2); n['w'] = round(t['w'] * kb, 2)
            v['text'].append(n)
            if guide and t.get('s', 11) >= 8:          # Guidance lines up with the Answer line it stood beside
                guide.setdefault('anchors', []).append((t['y'] - 0.8 * t['s'], n['y'] - 0.8 * n['s']))
        lbot = 0.0
        for l, b in LL:
            o = under.get(id(l)); dx, dy = moves.get(id(o), (0.0, 0.0)) if o is not None else (0.0, 0.0)
            if o is None and moves and not is_brace(b) and b[2] - b[0] < 40:
                # a drawn sign (root sign, bracket piece) moves with the word that follows it ('(v =)√{2×2.5/0.18}', 2026 MJ 41 q1)
                nxt = [t for t in TT if t['x'] >= b[0] - 1.5 and t['y'] - t.get('s', 10) - 4 <= b[3] and t['y'] + 4 >= b[1]]
                if nxt:
                    dx, dy = moves.get(id(min(nxt, key=lambda t: t['x'])), (0.0, 0.0))
            if o is None and moves and is_brace(b):      # a bracket stays beside its (re-wrapped) lines and spans them
                beside = [t for t in TT if b[1] - 3 <= t['y'] - 0.35 * t.get('s', 10) <= b[3] + 3 and t['x'] < b[0]]
                if beside:
                    def nyt(t):
                        return fy(t['y'], moves.get(id(t), (0, 0))[1])
                    top_t = min(beside, key=lambda t: t['y']); bot_t = max(beside, key=lambda t: t['y'])
                    ny0 = nyt(top_t) - (top_t['y'] - b[1]); ny1 = nyt(bot_t) + (b[3] - bot_t['y'])
                    nr = max(L + 5 + (tx(t) - e1b) + moves.get(id(t), (0, 0))[0] + t['w'] for t in beside)
                    sy = (ny1 - ny0) / max(b[3] - b[1], 1)
                    d_ = _map_path(l['d'], lambda x: nr + 4 + (x - b[0]), lambda y: ny0 + (y - b[1]) * sy)
                    v['lines'].append({**l, 'd': d_})
                    lbot = max(lbot, ny1)
                    continue
            if MP.ALEVEL and o is not None and moves and not cols:
                nl_ = _alev_under(l, b, [(t, L + 5 + (tx(t) - e1b) * kb + moves.get(id(t), (0.0, 0.0))[0] + cxs,
                                         fy(t['y'], moves.get(id(t), (0.0, 0.0))[1])) for t in TT if not note(t)])
                if nl_:
                    v['lines'] += nl_
                    continue
            if o is not None and cols and not note(o):   # an underline moves with its word (2024 MJ 42 q1 'vectors')
                d_ = _map_path(l['d'], lambda x, o=o: L + 5 + (tx(o) + (x - o['x']) - e1b) * kb + dx + cxs, lambda y: fy(y, dy))
            else:
                d_ = _map_path(l['d'], lambda x: L + 5 + (fxc(x) - e1b) * kb + dx + cxs, lambda y: fy(y, dy))
            v['lines'].append({**l, 'd': d_})
            bb_ = MP._bbox(d_)
            if bb_ is not None:
                lbot = max(lbot, bb_[3])
        if cols:                                      # the table's bottom edge was the row's own border: draw it (round 15)
            vb = max(b[3] for l, b in LL if b[2] - b[0] < 1.3 and b[3] - b[1] >= 6)
            has_bottom = any(b[3] - b[1] < 1.3 and abs(b[1] - vb) < 2 and b[0] <= vx[0] + 2 and b[2] >= vx[-1] - 2 for l, b in LL)
            if not has_bottom:
                x0_ = L + 5 + (fxc(vx[0]) - e1b) * kb + cxs; x1_ = L + 5 + (fxc(vx[-1]) - e1b) * kb + cxs
                v['lines'].append(_rect(x0_ - 0.25, fy(vb) - 0.5, x1_ + 0.25, fy(vb)))
                lbot = max(lbot, fy(vb))
        for k_, f in PP:
            g = dict(f); g['x'] = round(L + 5 + (fxc(f['x']) - e1b) * kb + cxs, 2); g['y'] = round(fy(f['y']), 2)
            if pic_own and moves:                     # chemistry: down by the extra lines of the text above it, inside the column
                above = [moves.get(id(t), (0, 0))[1] for t in TT if t['y'] <= f['y'] + 1]
                g['y'] = round(fy(f['y'], max(above) if above else 0.0), 2)
                g['x'] = round(max(L + 5, min(g['x'], L + 5 + A - f.get('w', 0))), 2)
            if kb < 1:
                if 'w' in g: g['w'] = round(g['w'] * kb, 2)
                if 'h' in g: g['h'] = round(g['h'] * kb, 2)
                if k_ == 'figs': g['k'] = round(f.get('k', 1) * kb, 4)
            v.setdefault(k_, []).append(g)
        if has_marks and not spanning:               # the marks column's own sub-row lines (2021 ON 32 q6(a))
            for y_m in MP._cluster([(r[1] + r[3]) / 2 for r in rr if r[3] - r[1] < 1.3 and r[0] >= e2 - 2 and r[2] <= e3 + 2 and r[2] - r[0] > 5
                                    and b0 + 2 < (r[1] + r[3]) / 2 < b1 - 2 and (r[1] + r[3]) / 2 < h - 2]):
                v['lines'].append(_rect(M, fy(y_m) - 0.25, WR, fy(y_m) + 0.25))
        for y_, ws in lines_m.items():                # marks: right-aligned in our marks column, at the band's top offset
            if spanning or not inb(y_ - 3):
                continue
            a_, c_ = span(ws)
            for t in ws:
                n = dict(t); n['x'] = round(WR - 6 - (c_ - a_) + (t['x'] - a_), 2); n['y'] = round(cum + (t['y'] - b0), 2)
                v['text'].append(n)
        for y_, ws in lines_l.items():                # question label: centred in our label column
            if spanning or not inb(y_ - 3):
                continue
            a_, c_ = span(ws)
            for t in ws:
                n = dict(t); n['x'] = round((L - (c_ - a_)) / 2 + (t['x'] - a_), 2); n['y'] = round(cum + (t['y'] - b0), 2)
                v['text'].append(n)
        bot = [n['y'] + 5 for n in v['text'] if n['x'] < WR]
        g_open(i, cum, b0)
        cum = max([(b1 - b0) * kb + extra + cum] + [y for y in bot] + ([lbot + 6] if cols else []))   # room under an inner table's edge
        cum = g_close(i, cum)
        if i < len(bounds) - 2:
            sep_new.append((cum, (sep_m.get(bounds[i + 1], False), sep_g.get(bounds[i + 1], False)) if guide else sep_m.get(bounds[i + 1], False))) if bounds[i + 1] not in drop_sep else None
    if force is None:
        # Dhruv, round 18 (2023 FM 42 q1): the same inner table in several sub-rows keeps ONE design - if one of them has
        # to be re-wrapped, all of them are, with the same column widths (the widest each column needs)
        f_ = {k: [max(c) for c in zip(*ms_)] for k, (ms_, rfl) in tabs.items() if rfl and len(ms_) >= 2}
        if f_:
            return _cell_layout(u, h, e1, e2, L, M, has_marks, outer, rr, cov, force=f_, guide=guide)
    wide_y = None
    if guide and guide.get('wide'):                   # Guidance pictures too wide for the column: a full-width line under the row
        wide_y = cum + 2
        y_ = wide_y + 4
        for it in guide['wide']:
            tw = max(f['x'] + (f.get('w') or 0) for _, f in it) - min(f['x'] for _, f in it)
            k = min(1.0, (W - L - 10) / tw) if tw else 1.0
            x_base, y_base = min(f['x'] for _, f in it), min(f['y'] for _, f in it)
            x0_ = L + max(5.0, (W - L - tw * k) / 2)
            hmax = 0.0
            for k_, f in it:
                g = dict(f); g['x'] = round(x0_ + (f['x'] - x_base) * k, 2); g['y'] = round(y_ + (f['y'] - y_base) * k, 2)
                if 'w' in g: g['w'] = round(g['w'] * k, 2)
                if 'h' in g: g['h'] = round(g['h'] * k, 2)
                if k_ == 'figs': g['k'] = round(f.get('k', 1) * k, 4)
                v.setdefault(k_, []).append(g)
                hmax = max(hmax, (g['y'] - y_) + (g.get('h') or 0))
            y_ += hmax + 4
        v['lines'].append(_rect(L, wide_y, W, wide_y + T_ * 0.8))
        cum = y_ + 2
        end_full = None
    v['h'] = round(cum if end_full is not None and abs(end_full - cum) < 0.01 else cum + 2, 2)
    v['cell_scaled'] = round(kmin, 3)
    for y, into_m in sep_new:
        if y >= cum - 0.5:
            continue                                  # the bands below were dropped: the row's own bottom border is enough
        if guide:                                     # Marks: into the marks column; Guidance: only where its own rule is
            into_m, into_g = into_m
            v['lines'].append(_rect(L, y, (W if into_g else WR) if into_m else M, y + T_ * 0.8))
            continue
        v['lines'].append(_rect(L, y, W if into_m else M, y + T_ * 0.8))
    v['lines'].append(_rect(L - 0.3, 0, L + 0.3, v['h']))
    if has_marks:
        v['lines'].append(_rect(M - 0.3, 0, M + 0.3, wide_y if wide_y else v['h']))
    if guide:
        v['lines'].append(_rect(WR - 0.3, 0, WR + 0.3, wide_y if wide_y else v['h']))
    if MP.ALEVEL and not wide_y:      # 9702 (Dhruv r68, 2026 MJ 44 1(c)): an empty band under the cells (a dropped tick table's
        MP._trim_bottom(v)            # sub-rows, printed blank lines) closes up, as in the re-wrap (503)
    return v


def _wrap_overrun(v, ne):
    """Chemistry: a text line of the Answer cell that runs past the Answer column (rows kept by the cell / table fallback, a
    line the re-wrap could not break: 2025 MJ 53 1(a), 2026 MJ 41 4(c)(i), 2015 MJ 32 3(b)(i) - words over the marks /
    guidance, ERROR_PATTERNS 319): its words past the column go to a new line under it, and everything lower in the row
    moves down by one line."""
    if len(ne) < 2:
        return v
    a0, a1 = ne[0], ne[1]
    for _ in range(12):
        TT = v['text']
        hit, owned = None, set()      # owned: every word of an Answer line (also the part past the column)
        i = 0
        while i < len(TT):           # a line = a run of words in reading order (the list keeps the print's order), left to right
            t = TT[i]
            if not (a0 - 1 <= t['x'] < a1 - 40) or not t['t'].strip():
                i += 1
                continue
            ln = [t]
            j = i + 1
            while j < len(TT) and abs(TT[j]['y'] - t['y']) < 1.2:
                o = TT[j]
                if o['x'] >= a1 - 3 and re.fullmatch(r'\d{1,2}', o['t'].strip()):
                    j += 1                   # the row's mark in the Marks column (printed inside the long line): not a word
                    continue
                if not (-2 <= o['x'] - (ln[-1]['x'] + ln[-1]['w']) <= 8):
                    j += 1                   # another column's word on the same line (marks, Total, Guidance): skipped,
                    continue                 # the Answer line may go on after it in the list (2015 MJ 32 3(b)(i) 'anions;')
                ln.append(o); j += 1
            owned |= {id(o) for o in ln}
            if hit is None and ln[-1]['x'] + ln[-1]['w'] > a1 - 3 and ln[0]['x'] + ln[0]['w'] <= a1 - 3:
                hit = (t['y'], ln)           # (a line whose FIRST word is already too long cannot be broken: skipped)
            i = j
        if hit is None:
            return v
        y, ln = hit
        k = next(i for i, t in enumerate(ln) if t['x'] + t['w'] > a1 - 3)
        s_ = max(t.get('s', 11) for t in ln)
        pitch = round(1.25 * s_, 2)
        mv = ln[k:]
        x0_, dx = ln[0]['x'], mv[0]['x'] - ln[0]['x']
        ids_ = {id(t) for t in mv}
        inA = lambda x: a0 - 1 <= x <= a1 + 1
        h0 = v['h']
        bot0 = max((t['y'] for t in v['text']), default=0)
        # Marks / Guidance move down WITH the Answer lines beside them (Dhruv round 45: 2015 MJ 32 3(a) guidance 'A ... electron'
        # must stay level with M3), except a Guidance paragraph that began at or above the broken line (kept in one piece)
        other = sorted((t for t in v['text'] if not inA(t['x']) and id(t) not in owned and t['x'] >= a1 - 3), key=lambda t: t['y'])
        keep, py, start = set(), None, None
        for t in other:
            if py is None or t['y'] - py > 1.6 * t.get('s', 11):
                start = t['y']
            if start <= y + 1.2:
                keep.add(id(t))
            py = t['y']
        for t in v['text']:
            if id(t) not in ids_ and id(t) not in keep and t['y'] > y + 1.2:
                t['y'] = round(t['y'] + pitch, 2)
        for t in mv:
            t['x'] = round(t['x'] - dx, 2); t['y'] = round(t['y'] + pitch, 2)
        for k_ in ('figs', 'images', 'glyphs'):
            for g in v.get(k_) or []:
                if g['y'] > y:
                    g['y'] = round(g['y'] + pitch, 2)
        # the row grows only by what the text needs: free space at the bottom of the cell is used first (Dhruv round 45:
        # 2015 MJ 21 6(a)(iv) had extra space below)
        grow = max(0.0, max(t['y'] for t in v['text']) - bot0)
        figb = [g['y'] + g.get('h', 0) for k_ in ('figs', 'images') for g in v.get(k_) or []]
        if figb:
            grow = max(grow, max(figb) - h0 + 2)
        grow = round(min(pitch, grow), 2)
        def mp_(d):
            out = []
            ys_ = [float(a) for cmd, args in re.findall(r'([A-Za-z])([^A-Za-z]*)', d) if cmd in 'MLCSQTV'
                   for a in (MP.NUM.findall(args) if cmd == 'V' else MP.NUM.findall(args)[1::2])]
            thin = bool(ys_) and max(ys_) - min(ys_) < 3      # a thin rule drawn as a filled box moves as ONE piece
            for cmd, args in re.findall(r'([A-Za-z])([^A-Za-z]*)', d):
                n = [float(a) for a in MP.NUM.findall(args)]
                if cmd in 'MLCSQT':
                    for i_ in range(1, len(n), 2):
                        yy = min(ys_) if thin else n[i_]
                        if yy >= h0 - 1:
                            n[i_] += grow
                        elif yy > y + 1:
                            n[i_] += pitch
                elif cmd == 'V':               # (V carries a y too: 2025 MJ 63 stop-clock boxes went black when it did not move)
                    n = [a + (grow if (min(ys_) if thin else a) >= h0 - 1 else pitch if (min(ys_) if thin else a) > y + 1 else 0)
                         for a in n]
                out.append(cmd + ' '.join(f'{a:.2f}' for a in n))
            return ''.join(out)
        v['lines'] = [{**l, 'd': mp_(l['d'])} for l in v['lines']]
        v['h'] = round(h0 + grow, 2)
    return v



def _chem_left(rows, info):
    """Chemistry (Dhruv, round 49): a structure picture in the Answer cell starts at the cell's text margin, even where the
    mark scheme printed it centred - unless text stands before it on its own lines."""
    if not info:
        return
    a, b = info['new_edges'][0], info['new_edges'][1]
    for v in rows:
        ims = [im for im in (v.get('images') or []) if im.get('structure') and a <= im['x'] < b]
        if not ims:
            continue
        tx = [t['x'] for t in v['text'] if a < t['x'] < b and t.get('role') != 'mslabel']
        left = min(tx) if tx else a + 5.3
        groups = []
        for im in sorted(ims, key=lambda m: m['y']):
            g = next((g for g in groups if im['y'] < max(m['y'] + m['h'] for m in g) and im['y'] + im['h'] > min(m['y'] for m in g)), None)
            (g.append(im) if g else groups.append([im]))
        for g in groups:
            y0, y1, x0 = min(m['y'] for m in g), max(m['y'] + m['h'] for m in g), min(m['x'] for m in g)
            if x0 <= left + 1 or any(y0 - 2 < t['y'] < y1 + 2 and a < t['x'] < x0 for t in v['text']):
                continue
            for m in g:
                m['x'] = round(m['x'] - (x0 - left), 2)

_CHEM_SPECS = None


def _chem_nuclide(u):
    """Chemistry (Dhruv round 57, 2018 MJ 31 6(d)): a nuclide printed on THREE lines in the mark scheme ('235' / 'U' / '92',
    small numbers above and below the symbol, left-aligned with it) is set in standard notation: mass number up, proton number
    down, both LEFT of the symbol (399)."""
    T = u.get('text') or []
    for s in T:
        if not re.fullmatch(r'[A-Z][a-z]?', s['t']):
            continue
        sz = s.get('s', 11)
        num = lambda t: re.fullmatch(r'\d{1,3}', t['t']) and t.get('s', 11) < 0.8 * sz and abs(t['x'] - s['x']) < 4
        up = [t for t in T if num(t) and 8 <= s['y'] - t['y'] <= 15]
        dn = [t for t in T if num(t) and 5 <= t['y'] - s['y'] <= 12]
        if len(up) != 1 or len(dn) != 1 or any(t is not s and abs(t['y'] - s['y']) < 4 and 0 < t['x'] - s['x'] < 40 for t in T):
            continue
        a_, b_ = up[0], dn[0]
        top = a_['y']
        w = max(a_.get('w', 0), b_.get('w', 0))
        for t, dy in ((a_, -0.42 * sz), (b_, 0.22 * sz)):
            t['x'] = round(s['x'] + w - t.get('w', 0), 2)          # right-aligned before the symbol
            t['y'] = round(s['y'] + dy, 2)
        s['x'] = round(s['x'] + w + 0.5, 2)
        lift = a_['y'] - top                                         # the group starts where the printed one did
        for t in (a_, b_, s):
            t['y'] = round(t['y'] - lift, 2)
    return u


def _chem_total(u):
    """Chemistry 2016 MJ (Dhruv, after round 59): the mark scheme prints the PART TOTAL alone on the label line (bold, right of
    the column) and a mark beside each answer line below it, so our row had an empty-looking first line and every point mark
    one line below its answer. The total is dropped and the rows below move up one line; when the point marks add up to MORE
    than the total (OR alternatives, 'max'), the total is kept as 'max N' on the line that frees up (430)."""
    T = u.get('text') or []
    lab = [t for t in T if t.get('role') == 'mslabel']
    if not lab:
        return u
    ly = min(t['y'] for t in lab)
    num = lambda t: re.fullmatch(r'\d{1,2}', t['t']) and t['x'] > 0.8 * u['w']
    tot = [t for t in T if num(t) and t.get('b') and abs(t['y'] - ly) < 2]
    pts = [t for t in T if num(t) and not t.get('b') and t['y'] > ly + 4]
    if len(tot) != 1 or not pts or tot[0]['x'] < max(p['x'] for p in pts) + 15:
        return u
    if any(abs(t['y'] - ly) < 2 and t is not tot[0] and t not in lab for t in T):
        return u                                      # answer text on the label line: not this layout
    t0 = tot[0]; total = int(t0['t']); s = sum(int(p['t']) for p in pts)
    if s < total:
        return u
    d = min(t['y'] for t in T if t not in lab and t is not t0) - ly
    if d <= 0:
        return u
    last = max(p['y'] for p in pts)
    T.remove(t0)
    for t in T:
        if t not in lab:
            t['y'] = round(t['y'] - d, 2)
    for im in u.get('images') or []:
        im['y'] = round(im['y'] - d, 2)
    if s > total:                                     # 'max N' on the freed line, under the point marks
        T.append({**pts[0], 't': f'max {total}', 'y': round(last, 2), 'w': round(5.6 * (4 + len(str(total))), 2)})
        x1 = max(p['x'] + p.get('w', 6) for p in pts)
        T[-1]['x'] = round(x1 - T[-1]['w'], 2)
    else:
        u['h'] = round(u['h'] - d, 2)
    return u


def _chem_redraw(u, store):
    """Chemistry (Dhruv round 55, CHEM_PLAN 14): a mark-scheme picture that is a displayed formula with a spec in
    pipeline/chem_structs.json is replaced by OUR drawing (chem_draw: MS font 11 pt, clean bonds, printed colours); the row
    takes the drawing's own size. Pictures without a spec stay as printed."""
    global _CHEM_SPECS
    fn_ = 'alevel_ms_draws.json' if MP.ALEVEL else 'chem_structs.json'   # 9702: scans drawn on the question figure (alevel_draw)
    if _CHEM_SPECS is None or _CHEM_SPECS.get('__file') != fn_:
        fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), fn_)
        _CHEM_SPECS = json.load(open(fp)) if os.path.exists(fp) else {}
        _CHEM_SPECS['__file'] = fn_
    ims = u.get('images') or []
    parts = os.path.normpath(store).split(os.sep)
    key0 = f'{parts[-2]}/{parts[-1]}:'
    if not any(key0 + im.get('file', '') in _CHEM_SPECS for im in ims):
        return u
    import chem_draw
    u = copy.deepcopy(u)
    ss = sorted(t['s'] for t in u['text'] if t.get('s'))
    med = ss[len(ss) // 2] if ss else 11.0
    k = 11.0 / med if (med < 9.5 and u['w'] >= 400) else 1.0     # _unshrink scales the row by k later: enter at size / k
    vr = []                                                       # vertical cell rules of the row
    for ln in u.get('lines') or []:
        nums = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', ln.get('d', ''))]
        xs_, ys_ = nums[0::2], nums[1::2]
        if xs_ and max(xs_) - min(xs_) < 1.5 and max(ys_) - min(ys_) > 0.5 * u['h']:
            vr.append(min(xs_))
    def cell_right(x):                                            # the Answer cell's right edge (never Marks / Guidance)
        r_ = [v for v in vr if v > x + 5]
        return min(r_) if r_ else 0.88 * u['w']
    xlim = 0.88 * u['w']
    def move_pts(d, below, ddy):
        nums = re.findall(r'-?\d+(?:\.\d+)?', d)
        vals = [float(v) for v in nums]
        for n_ in range(1, len(vals), 2):
            if vals[n_] >= below:
                vals[n_] += ddy
        it = iter(vals)
        return re.sub(r'-?\d+(?:\.\d+)?', lambda m_: f'{next(it):.2f}', d)
    def shift(right_of=None, band=None, below=None, ddx=0.0, ddy=0.0, skip=None):
        for k_ in ('text', 'images', 'glyphs', 'figs'):
            for e in u.get(k_) or []:
                if e is skip:
                    continue
                ey0 = e['y'] - e.get('s', 0) if k_ == 'text' else e['y']
                ey1 = e['y'] if k_ == 'text' else e['y'] + e.get('h', 0)
                if right_of is not None and right_of <= e['x'] < xlim and ey1 > band[0] and ey0 < band[1]:
                    e['x'] = round(e['x'] + ddx, 2)
                if below is not None and ey0 >= below:
                    e['y'] = round(e['y'] + ddy, 2)
        if below is not None:                     # rules: points under the picture move down (full-height rules stretch)
            for ln in u.get('lines') or []:
                if 'd' in ln:
                    ln['d'] = move_pts(ln['d'], below, ddy)
    grow = 0.0
    def items():
        for k_ in ('text', 'images', 'glyphs', 'figs'):
            for e in u.get(k_) or []:
                y0_ = e['y'] - e.get('s', 0) * 0.75 if k_ == 'text' else e['y']
                y1_ = e['y'] if k_ == 'text' else e['y'] + e.get('h', 0)
                yield k_, e, y0_, y1_
    drop = [i for i in u['images'] if (_CHEM_SPECS.get(key0 + i.get('file', '')) or {}).get('drop')]
    if drop:                                                      # junk crops (a stray letter cut from a structure; charges now drawn
        u['images'] = [i for i in u['images'] if i not in drop]  # inside their dot-and-cross redraw) - CHEM_PLAN 14
    for im in [i for i in u['images'] if 'astext' in (_CHEM_SPECS.get(key0 + i.get('file', '')) or {})]:
        # a picture that is only a formula ('CO2' pasted as an image): TEXT, our font, sub / superscripts (Dhruv 2026-12-03:
        # 'crop as image only what cannot be text')
        x_, base_ = im['x'], im['y'] + im['h'] * 0.78
        nb_ = [t for t in u['text'] if t.get('s', 11) >= 9.5 and im['y'] - 2 <= t['y'] <= im['y'] + im['h'] + 6
               and (0 <= im['x'] - (t['x'] + t.get('w', 0)) <= 12 or 0 <= t['x'] - (im['x'] + im['w']) <= 12)]
        if nb_:                                       # on the baseline of the words beside it (r60: 2013 ON 33 '⇌' sat high)
            base_ = min(nb_, key=lambda t: min(abs(im['x'] - t['x'] - t.get('w', 0)), abs(t['x'] - im['x'] - im['w'])))['y']
        for t_, kind_ in _CHEM_SPECS[key0 + im['file']]['astext']:
            sz_ = 10.98 if kind_ == 'n' else 7.02
            dy_ = 0 if kind_ == 'n' else (1.5 if kind_ == 'sub' else -4.0)
            w_ = chem_draw.tw(t_, sz_)
            u['text'].append({'t': t_, 'x': round(x_, 2), 'y': round(base_ + dy_, 2), 'w': round(w_, 2), 's': sz_,
                              'f': 'symbol' if t_ in ('→', '⇌', '←') else 'sans'})
            x_ += w_
        u['images'] = [i for i in u['images'] if i is not im]
    for im in [i for i in u['images'] if 'cover' in (_CHEM_SPECS.get(key0 + i.get('file', '')) or {})]:
        # a structure printed in PIECES (2018 MJ 42 q7, 2019 MJ 42 4(c)(ii): vector cuts + letter strips + text letters + bond
        # lines - ERROR_PATTERNS 389/390): 'cover' [dx0, dy0, dx1, dy1] (pt, from this picture's corner) is the whole printed
        # structure; every other piece inside it goes, the drawing takes the whole box
        c0, c1, c2, c3 = _CHEM_SPECS[key0 + im['file']]['cover']
        X0, Y0, X1, Y1 = im['x'] + c0, im['y'] + c1, im['x'] + c2, im['y'] + c3
        def inside(a, b, c, d, t=1.5):
            return a >= X0 - t and c <= X1 + t and b >= Y0 - t and d <= Y1 + t
        u['images'] = [i for i in u['images'] if i is im or not inside(i['x'], i['y'], i['x'] + i['w'], i['y'] + i['h'])]
        u['text'] = [t for t in u['text'] if not inside(t['x'], t['y'] - 0.75 * t.get('s', 11), t['x'] + t.get('w', 0), t['y'])]
        if u.get('glyphs'):
            u['glyphs'] = [g for g in u['glyphs'] if not ('w' in g and inside(g['x'], g['y'], g['x'] + g['w'], g['y'] + g.get('h', 0)))]
        keep = []
        for ln in u.get('lines') or []:
            nums = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', ln.get('d', ''))]
            if nums and inside(min(nums[0::2]), min(nums[1::2]), max(nums[0::2]), max(nums[1::2])):
                continue
            keep.append(ln)
        if 'lines' in u:
            u['lines'] = keep
        im.update(x=round(X0, 2), y=round(Y0, 2), w=round(X1 - X0, 2), h=round(Y1 - Y0, 2))
    bands = []
    for im in sorted([i for i in u['images'] if key0 + i.get('file', '') in _CHEM_SPECS], key=lambda i: -i['x']):
        sp = _CHEM_SPECS[key0 + im['file']]
        if 'onfig' in sp:
            import alevel_draw
            svg, w, h = alevel_draw.draw(sp, store)
            above_ = [t['y'] + 3 for t in u['text'] if t['y'] - 0.75 * t.get('s', 11) < im['y'] + 8
                      and t['x'] < im['x'] + w and t['x'] + t.get('w', 0) > im['x'] and t['y'] < im['y'] + im['h']]
            if above_ and max(above_) + 4 > im['y']:   # the scan's blank top sat under the answer text: the drawing starts below it
                im['y'] = round(max(above_) + 4, 2)
        else:
            svg, w, h = chem_draw.draw(sp)
        w, h = w / k, h / k
        xlim = cell_right(im['x']) - 2
        if im['x'] + w > xlim and xlim - im['x'] > 20:            # wider than its cell (4-column MS): scaled to fit
            f_ = (xlim - im['x']) / w
            w, h = w * f_, h * f_
        name = ('msdraw_' if MP.ALEVEL else 'chemfml_') + os.path.splitext(im['file'])[0] + '.svg'
        os.makedirs(os.path.join(store, 'figures'), exist_ok=True)
        open(os.path.join(store, 'figures', name), 'w').write(svg)
        ox1, oy0, oy1 = im['x'] + im['w'], im['y'], im['y'] + im['h']
        dw, dh = w - im['w'], h - im['h']
        ny = oy0
        if sp.get('anchor') == 'bottom':          # text printed LEFT of the drawing on its bond line ('H or C --C-O-C', 2025 MJ 41
            ny = oy1 + sp.get('anchor_dy', 0.0) - h   # 5(d)(i)): the drawing keeps its bottom row level with that text
            dh = ny + h - oy1
        # beside it (to its right in the Answer cell, wholly within its printed height): a second structure, '(1)'
        side = [(k_, e) for k_, e, a_, b_ in items() if e is not im and ox1 - 1 <= e['x'] < xlim and a_ >= oy0 - 1 and b_ <= oy1 + 1]
        for k_, e in side:
            if dw > 0:
                e['x'] = round(e['x'] + dw + 3, 2)
            e['y'] = round(oy0 + (e['y'] - oy0) * (h / im['h']), 2)     # same place relative to the new drawing
        sid = {id(e) for _, e in side}
        under = [(k_, e) for k_, e, a_, b_ in items() if e is not im and id(e) not in sid and a_ >= oy1 - 1]
        busy = [e for k_, e, a_, b_ in items() if e is not im and id(e) not in sid and a_ < oy1 - 1 and b_ > oy0 + min(h, im['h']) + 1]
        room_ = min([a_ for k_, e, a_, b_ in items() if e is not im and a_ >= oy1 - 1] + [u['h']]) - oy1   # printed space under it
        need_ = max(0.0, 6.0 - room_)             # Dhruv round 57 ('empty space needed' under a drawing): keep 6 pt (400)
        ddy = dh + max(1.5, need_) if dh > 0 else dh + need_
        if dh <= 0 and (busy or -3 <= ddy <= 0):
            ddy = 0.0
        if ddy:
            for k_, e in under:
                e['y'] = round(e['y'] + ddy, 2)
            for ln in u.get('lines') or []:
                if 'd' in ln:
                    ln['d'] = move_pts(ln['d'], oy1 - 1, ddy)
            if all(oy1 <= b0 + 1 or oy0 >= b1 - 1 for b0, b1 in bands):   # stacked under / over the earlier redraws (2019 MJ 42 4(c)(ii)):
                grow += ddy                                     # their moves add up, so does the row (390)
            else:
                grow = max(grow, ddy) if ddy > 0 else min(grow, ddy)
        if not ddy and dh < -4 and not side and sp.get('anchor') != 'bottom':
            ny = oy0 - dh / 2                     # smaller than the printed picture, text below stays: CENTRED in that space, not
            #                                       touching the line above (Dhruv round 59, 2015 ON 31 7(c)(iii); 431)
        bands.append((ny, ny + h))
        im.update(file=name, w=round(w, 2), h=round(h, 2), y=round(ny, 2))
    if grow:
        u['h'] = round(u['h'] + grow, 2)
    return u


def build(q, store):
    MP.EQUAL_FLEX = subjects.is_maths(str((q.get('paper') or {}).get('syllabus', '0625')))
    MP.ALEVEL = subjects.is_alevel(str((q.get('paper') or {}).get('syllabus', '0625')))
    MP.CHEM = subjects.is_chem(str((q.get('paper') or {}).get('syllabus', '0625')))   # maths: Answer = Partial Marks width
    MP.SYL = str((q.get('paper') or {}).get('syllabus', '0625'))   # shared chemistry rules by name (_R, ALEVEL_PLAN 4)
    sizes = {f['id']: tuple(f['size_pt']) for f in q.get('figures', [])}
    rows = [(r, u) for p in q['parts'] for r in p['ms'] for u in r['layout']]
    seen, uniq = set(), []
    for r, u in rows:                                 # one mark-scheme row can belong to several parts: once
        k = (u['src']['page'], tuple(u['src']['box']))
        if k not in seen:
            seen.add(k); uniq.append((r, u))
    if not uniq:
        return None
    if MP.CHEM:                                       # chemistry: displayed formulae REDRAWN from their checked specs (CHEM_PLAN 14)
        uniq = [(r, _chem_redraw(_chem_total(_chem_nuclide(copy.deepcopy(u))), store)) for r, u in uniq]
    elif MP.ALEVEL:                                   # 9702: a scanned answer picture drawn on the question figure (Dhruv r68, 508)
        uniq = [(r, _chem_redraw(copy.deepcopy(u), store)) for r, u in uniq]
    uniq.sort(key=lambda ru: (ru[1]['src']['page'], ru[1]['src']['box'][1]))   # the mark scheme's own order (2017 ON 41 q8: 8 Hydroelectric (a)(b)(c), 8 Tidal flow (a)(b)(c) ...)
    if MP.EQUAL_FLEX:                                 # maths: its own cell layout (pipeline/ms_maths.py, MS_TABLE_RULES 24)
        import ms_maths
        def hdr_unit(first, ncols, fam=None):
            names = ['Q', 'Answer', 'Marks', 'Partial Marks', 'Guidance'][:ncols]
            fake = {'src': uniq[0][1]['src'], 'w': W, 'h': 22.0,
                    'text': [{'t': n, 'x': 100.0 * k_, 'y': 15.0, 'w': 6.4 * len(n), 's': 11.0, 'f': fam or 'sans', 'b': 1} for k_, n in enumerate(names)]}
            return _header_unit(fake, first)
        uniq = [(r, _dedupe_strict(u)) for r, u in uniq]   # a broken text layer: one word, not overlapping pieces (358)
        try:
            res = ms_maths.build(q, uniq, store, hdr_unit, _own_total, _frame)
        except ImportError:
            raise                                     # a missing module is never a silent fallback (ERROR_PATTERNS 209)
        except Exception as e:
            res = None
            print(f"  {q['id']}: maths mark-scheme layout failed: {type(e).__name__}: {e}"); import traceback, os as _o; _o.environ.get("MSTB") and traceback.print_exc()
        if res:
            for v_ in res['rows']:
                _close_brackets(v_)                   # (maths only: this branch; 0625 is frozen)
            return res
    MP.FORCE_WRAP = False
    MP.CHEM_RULED = False
    MP.ALEV16_KIND = None
    MP._MX_SEEN = set()
    if MP.EQUAL_FLEX and all(u['w'] <= W + 2 for _, u in uniq):
        ruled = _maths_ruled(uniq)                    # 2014 maths: a ruled table without a header, Q | Answer | Mark | Notes
        if ruled:
            uniq = ruled
            MP.FORCE_WRAP = True
    uniq = [(r, _tighten(_under_images(_dedupe(_unshrink(_bottom_rule(u)))))) for r, u in uniq]
    if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and (q.get('paper') or {}).get('paper') in (3, 5):
        uniq = [(r, dict(u, w=W) if W + 2 < u['w'] <= W + 15 else u) for r, u in uniq]   # (A5a 596, 2013 ON 51 q1) a '[1]'
        #   printed past the page's right edge widened its unit by 8 pt: the whole scheme fell to the printed copy ('same'),
        #   marks inside the text - the unit keeps our width, the mark still goes to the Marks column
        for _, u in uniq:                             # (A5b 607, 2010 MJ 32-35) '(f)(i),(ii)' printed as one word labels the
            for t in u['text']:                       # limitations table: the part letter, ONE row (518)
                if re.fullmatch(r'\(([a-p])\)\(i\),\(ii\)', t['t']):
                    t['t'] = t['t'][:3]; t['w'] = round(fitz.get_text_length(t['t'], 'helv', t.get('s', 11)), 2)
    uniq = _common_columns(uniq)
    MP._A03_DBL = False
    if MP.ALEVEL and int(q['id'].split('_')[1][:4]) <= 2009:
        uniq = [(r, _al_plusbar(dict(u, text=[dict(t) for t in u['text']]))) for r, u in uniq]
    if MP.ALEVEL and int(q['id'].split('_')[1][:4]) < 2007:
        def _op_base(u):                              # (A7, 2004 ON 06 q3 '3.1 × 10^19' garbled) an operator in the Symbol
            tx_ = [dict(t) for t in u['text']]        # font (10 pt, 2 pt above the line) went with the line's superscripts:
            for t in tx_:                             # it sits on its line, at the line's size
                if t['t'] in ('×', '÷', '±', '≈') and 9.3 < t.get('s', 11) < 10.8:
                    nb_ = [o for o in tx_ if o is not t and o.get('s', 11) >= 10.8 and 1.0 < o['y'] - t['y'] < 3.2
                           and -25 < o['x'] - t['x'] < 25]
                    if nb_:
                        o_ = min(nb_, key=lambda o: abs(o['x'] - t['x']))
                        t['y'] = o_['y']; t['s'] = o_.get('s', 11)
            return dict(u, text=tx_)
        uniq = [(r, _al06_eq(_op_base(u))) for r, u in uniq]    # (A7 r82)
    if MP.ALEVEL and int(q['id'].split('_')[1][:4]) < 2007 and (q.get('paper') or {}).get('paper') in (2, 4, 6):
        def _opt_head(u):                             # (A7) 'Option M – Medical Physics': the NEXT option's heading printed
            tx_ = u['text']                           # under a question's last row (paper 6 2003-06) - not its scheme
            ys_ = {round(t['y'], 1) for t in tx_ if t['t'] == 'Option' and t.get('b')}
            dr_ = set()
            for y_ in ys_:
                ln_ = sorted([t for t in tx_ if abs(t['y'] - y_) < 1.5], key=lambda t: t['x'])
                if len(ln_) >= 3 and ln_[0]['t'] == 'Option' and re.fullmatch(r'[A-Z]', ln_[1]['t']) and ln_[2]['t'] in ('–', '-', '—'):
                    dr_ |= {id(t) for t in ln_}
            for t in tx_:                             # (A7, 2004 ON 06 q2) 'Al' / '(Al)' printed for the code A1
                if re.fullmatch(r'\(?Al\)?', t['t']) and t['x'] > 0.7 * u['w']:
                    t['t'] = t['t'].replace('Al', 'A1')
            for y_ in {round(t['y'], 1) for t in tx_ if t['t'] == 'max'}:   # (A7 known, 2004 MJ 06 q4) '(any sensible suggestion
                ln_ = sorted([t for t in tx_ if abs(t['y'] - y_) < 1.5 and t.get('s', 11) >= 9], key=lambda t: t['x'])   # (B1)
                if ln_ and ln_[0]['t'].startswith('(') and re.fullmatch(r'\d{1,2}\)', ln_[-1]['t']):   # with ... (B1) - max 4)':
                    for t in ln_:                     # a note in brackets, its codes and 'max 4)' are text, no marks
                        t['nomark'] = True
            sp_ = []                                  # (A7 known) '(ii)1' / '(i)2': item 1 of (b)(ii) printed glued to its label:
            for t in tx_:                             # the label is '(ii)', the '1' starts the text (2003 ON 04 q5, 2004 MJ 04 q8)
                m_ = re.fullmatch(r'(\((?:i|ii|iii|iv|v|vi)\))([1-3])', t['t'])
                if m_ and t['x'] < 0.3 * u['w']:
                    w1_ = _hw(m_.group(1), t.get('s', 11)) * (1.06 if t.get('b') else 1.0)
                    if m_.group(2) == '1':                # items 2, 3: the same part, no new label
                        sp_.append(dict(t, t=m_.group(1), w=round(min(w1_, t['w'] - 2), 2)))
                    sp_.append(dict(t, t=m_.group(2), x=round(t['x'] + t['w'] - _hw(m_.group(2), t.get('s', 11)), 2),
                                    w=_hw(m_.group(2), t.get('s', 11))))
                else:
                    sp_.append(t)
            tx_ = sp_
            return dict(u, text=[t for t in tx_ if id(t) not in dr_])
        uniq = [(r, _opt_head(dict(u, text=[dict(t) for t in u['text']]))) for r, u in uniq]
    if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2006 and (q.get('paper') or {}).get('paper') in (3, 5):
        uniq = _alev03_pre(uniq, q)                   # (A7) the 2003-06 practical tests' print forms
    if MP.ALEVEL and any(0x80 <= ord(c_) < 0xA0 for _, u in uniq for t in u['text'] for c_ in t['t']):
        uniq = [(r, dict(u, text=[dict(t, t=_c1252(t['t'])) for t in u['text']])) for r, u in uniq]   # (A6 637)
    if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2009 and (q.get('paper') or {}).get('paper') in (3, 5):
        uniq = [(r, _alev09_heads(u, (q.get('paper') or {}).get('paper') == 3)) for r, u in uniq]   # (A6 634)
        if (q.get('paper') or {}).get('paper') == 5 and q['id'].endswith('_q01'):   # the planning question only
            uniq = [(r, _alev09_plan(u)) for r, u in uniq]   # (A6 r76 657)
        elif (q.get('paper') or {}).get('paper') == 5 and q['id'].endswith('_q02') and int(q['id'].split('_')[1][:4]) <= 2006:
            uniq = _alev06_plan(uniq)                 # (r82, 2005 MJ 05) 2003-06: the planning question is q2
        uniq = _alev09_head_down(uniq)                # (A6 r76 655) a heading belongs to the point under it
        cut_ = False                                  # (A6 650, 2008 ON 05) 'Summary of shorthand notation which may be used in
        for k_, (r, u) in enumerate(uniq):            # annotating scripts' printed after the last question: not its scheme
            if cut_:
                uniq[k_] = (r, dict(u, text=[], lines=[]))
                continue
            hy_ = [t['y'] for t in u['text'] if t['t'] == 'Summary' and any(o['t'] == 'shorthand' and abs(o['y'] - t['y']) < 2 for o in u['text'])]
            if hy_:
                cut_ = True
                y0_ = min(hy_) - 8
                uniq[k_] = (r, dict(u, text=[t for t in u['text'] if t['y'] < y0_],
                                    lines=[l for l in u['lines'] if (b_ := MP._bbox(l['d'])) is None or b_[3] < y0_]))
        uniq = [(r, u) for r, u in uniq if u['text'] or u['lines']]   # headings printed at the number column set the unit's left
    if MP.ALEVEL and int(q['id'].split('_')[1][:4]) < _Y0(q) and (q.get('paper') or {}).get('paper') in (3, 5):
        uniq = _alev_old_practical(uniq, q)           # 9702 practical tests 2002-2006: rows by the reader's labels (480)
    units = [u for _, u in uniq]
    if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2016 and all(u['w'] <= W + 2 for u in units):
        def _hdr_box(u):                              # (A5a 580, 2013 MJ 35 1(c)(iii)) the bottom of the page header box
            tt_ = [t['y'] - 0.8 * t.get('s', 11) for t in u['text']]   # ('Page 3 | Mark Scheme | Syllabus | Paper') caught
            if not tt_:                               # above a unit's first text on a new page: its stubs poke in from above
                return u                              # the unit - drawn as stubs over the row. Dropped
            top_ = min(tt_)
            bs_ = [(l, MP._bbox(l['d'])) for l in u['lines']]
            hy_ = [b_[3] for l, b_ in bs_ if b_ and b_[1] < -0.5 and b_[3] - b_[1] < 12 and b_[3] < min(top_ - 1, 14)]
            if not hy_:
                return u
            yb_ = max(hy_) + 0.6
            return dict(u, lines=[l for l, b_ in bs_ if not (b_ and b_[3] <= yb_ and b_[1] >= -3)])
        def _split_lab(u):                            # (A5a 589, 2014 MJ 32 '(a) (i)') a label printed as '(' + bold 'a)':
            tx_ = sorted(u['text'], key=lambda t: (round(t['y']), t['x']))   # one token again (else no label: '2' + '2(ii)')
            out_, skip_ = [], set()
            for k_, t in enumerate(tx_):
                if id(t) in skip_:
                    continue
                n_ = tx_[k_ + 1] if k_ + 1 < len(tx_) else None
                if t['t'] == '(' and n_ is not None and abs(n_['y'] - t['y']) < 1 and -0.5 <= n_['x'] - (t['x'] + t['w']) < 1.0 \
                        and re.fullmatch(r'(?:[a-h]|[ivx]{1,4})\)', n_['t']):
                    out_.append(dict(n_, t='(' + n_['t'], x=t['x'], w=round(n_['x'] + n_['w'] - t['x'], 2)))
                    skip_.add(id(n_))
                else:
                    out_.append(t)
            return dict(u, text=out_) if skip_ else u
        def _sec_edge(u):                             # (r74, 600) a 'Section B' heading line inside a unit (2013 ON 41 q8: in
            tx_ = u['text']                           # its last cell) is the next section's heading - not ours
            ys_ = {round(t['y']) for t in tx_ if t['t'] == 'Section'}
            drop_ = set()
            for y_ in ys_:
                ln_ = [t for t in tx_ if abs(t['y'] - y_) < 2]
                if re.fullmatch(r'Section [AB]', ' '.join(t['t'] for t in sorted(ln_, key=lambda t: t['x']))):
                    drop_ |= {id(t) for t in ln_}
            ls_ = u['lines']
            if MP.ALEVEL and (q.get('paper') or {}).get('paper') in (3, 5):   # (r74, 601, 2014 MJ 33) a ruled table's top edge
                bs_ = [(l, MP._bbox(l['d'])) for l in ls_]                        # printed at the very bottom of the unit
                stubs_ = [b_ for l, b_ in bs_ if b_ and b_[2] - b_[0] < 1.6 and b_[3] >= u['h'] - 1 and b_[3] - b_[1] < 4]
                if len(stubs_) >= 2:                  # above (its column stubs hang to the unit's bottom): it belongs to the
                    y0_ = min(b_[1] for b_ in stubs_) - 1   # table in the next unit, not to this row
                    ls_ = [l for l, b_ in bs_ if not (b_ and b_[1] >= y0_ and b_[3] - b_[1] < 4)]
            if not drop_ and ls_ is u['lines']:
                return u
            return dict(u, text=[t for t in tx_ if id(t) not in drop_], lines=ls_)
        uniq = [(r, _sec_edge(_split_lab(_hdr_box(u)))) for r, u in uniq]
        units = [u for _, u in uniq]
        kind_ = _alev16_kind(units, int(q['id'].split('_')[1][:4]) if (q.get('paper') or {}).get('paper') == 3 else 9999)                   # (r70, 527) the printed planning table -> our rows; grids go
        fl_ = [(r, _alev16_flatten(dict(u, _yr=int(q['id'].split('_')[1][:4])), kind_)) for r, u in uniq]
        uniq = [(r, x) for r, v in fl_ for x in (v if isinstance(v, list) else [v])]
        units = [u for _, u in uniq]
        MP.ALEV16_KIND = 'P' if kind_ == 'P2' else kind_
    MP.ALEV_YR = int(q['id'].split('_')[1][:4]) if MP.ALEVEL else 0
    if MP.CHEM and int(q['id'].split('_')[1][:4]) >= 2013 and all(u['w'] <= W + 2 for u in units) and _chem_ruled(units):
        MP.CHEM_RULED = True                          # (C4a) a ruled portrait table: re-laid out in our columns like the landscape era
        units = [_chem_rule_bottom(u) for u in units]  # the row box runs 6 pt past the table's bottom rule at a page end
        uniq = [(r, u) for (r, _), u in zip(uniq, units)]
    if not MP.FORCE_WRAP and (all(u['w'] <= W + 2 for u in units) or int(q['id'].split('_')[1][:4]) < 2013) \
            and not MP.CHEM_RULED:                    # the old portrait era: our table too (no printed one to follow)
        first = {'edges': [], 'new_edges': [44.0, W - 44.0], 'new_w': [44.0, W - 88.0, 44.0], 'default': True}
        out = _old_rows(units, q)
        if MP.CHEM:                                   # chemistry: the same proportion as its other tables (47 | 436 | 40)
            first = {'edges': [], 'new_edges': [47.0, W - 40.0], 'new_w': [47.0, W - 87.0, 40.0], 'default': True}
            out = _old_rows(units, q, L=47.0, M=W - 40.0)
        labw = max([t['w'] for v in out for t in v['text'] if t.get('s') == 11.0 and t['x'] < 44 and t['y'] == 14.0] + [0])
        if labw + 8 > first['new_w'][0]:              # a long label ('1(a)(i)(ii)', '3(a)(iii)(iv)(v)'): a wider Q column
            Lq_ = float(int(labw + 9))
            M_, R_ = first['new_edges'][1], first['new_w'][2]     # (44 | 44 physics / maths, 47 | 40 chemistry: unchanged there)
            first = {'edges': [], 'new_edges': [Lq_, M_], 'new_w': [Lq_, M_ - Lq_, R_], 'default': True}
            out = _old_rows(units, q, L=Lq_, M=M_)
        if MP.CHEM:
            out = _chem_split_unlabelled(out, q, first['new_edges'][1])
            _chem_old_qp_marks(out, q, first['new_edges'][1])
        old_ = int(q['id'].split('_')[1][:4]) < 2013          # round-26 fixes: old papers only (final years never move)
        if MP.CHEM and int(q['id'].split('_')[1][:4]) < 2009:
            _chem_drop_prompt(out, q, first['new_edges'][0], first['new_edges'][1])
            _chem_grid_table(out, first['new_edges'][0], first['new_edges'][1])
        if old_ and MP.CHEM:
            out = _chem_trailing_heads(out, first['new_edges'][0], first['new_edges'][1],
                                       pre09=int(q['id'].split('_')[1][:4]) < 2009)
        if old_:
            out = _merge_headings(out, first['new_edges'][0], first['new_edges'][1],
                                  pre09=MP.CHEM and int(q['id'].split('_')[1][:4]) < 2009)
        modes = {'old': len(out)}
        hdr = _header_unit({'src': units[0]['src'], 'text': []}, first)
        total_row = _own_total(q['marks'], first, out) if q.get('marks') else None
        out = [hdr] + out + ([total_row] if total_row else [])
        if old_:
            _mark_spans(out, first['new_edges'][0], first['new_edges'][1])
        for i, v in enumerate(out[1:], 1):
            _drop_slivers(v)
            _tidy_boxes(v)
            nxt = out[i + 1] if i + 1 < len(out) else None
            _frame(v, bottom_from=first['new_edges'][0] if nxt is not None and nxt.get('cont') else 0.0,
                   bottom_to=first['new_edges'][1] if v.get('mjoin') else None)
        if MP.CHEM:
            _chem_left(out, first)
            for v in out:                             # a row that opens with a structure picture: it starts at the top (r60, 2014 MJ 23 5(b))
                ims_ = [im for im in (v.get('images') or []) if im['x'] >= first['new_edges'][0] - 1]
                if not ims_:
                    continue
                y0_ = min(im['y'] for im in ims_)
                txt_above_ = [t for t in v['text'] if first['new_edges'][0] <= t['x'] < first['new_edges'][1] and t['y'] < y0_ + 4]
                d_ = round(y0_ - 5.0, 2)
                if txt_above_ or d_ < 4:
                    continue
                for im in v.get('images') or []:
                    im['y'] = round(im['y'] - d_, 2)
                for t in v['text']:
                    if t['x'] >= first['new_edges'][0] - 1:
                        t['y'] = round(max(14.0, t['y'] - d_), 2)
                v['h'] = round(v['h'] - d_, 2)
                v['lines'] = [dict(l, d=_map_path(l['d'], lambda x: x, lambda y, h0_=v['h'] + d_: v['h'] if y >= h0_ - 1 else y))
                              for l in v['lines']]
            L_, M_ = first['new_edges'][0], first['new_edges'][1]
            for v in out:                             # an inner table / box printed left of the answer text lands ON the column line:
                inner_ = []                           # moved clear of it (Dhruv r60, 2014 MJ 31 4(a)(i), 7(a)(i))
                for l in v['lines']:
                    b_ = MP._bbox(l['d'])
                    if b_ and L_ - 2 <= b_[0] and b_[2] <= M_ - 1 and not (b_[1] <= 0.5 and b_[3] >= v['h'] - 0.5):
                        inner_.append((l, b_))
                if not inner_:
                    continue
                vx_ = [b_ for l, b_ in inner_ if b_[2] - b_[0] < 1.6 and b_[3] - b_[1] > 5]
                if not vx_ or min(b_[0] for b_ in vx_) > L_ + 3:
                    continue
                cells_ = sorted({round(b_[0], 0) for b_ in vx_})
                diag_ = [l for l, b_ in inner_ if re.fullmatch(r'M[\d. ]+L[\d. ]+M[\d. ]+L[\d. ]+', l['d'].strip())
                         and b_[2] - b_[0] > 20 and b_[3] - b_[1] > 15
                         and any(abs(b_[0] - c) < 2 for c in cells_) and any(abs(b_[2] - c) < 2 for c in cells_)]
                v['lines'] = [l for l in v['lines'] if l not in diag_]   # a cross over a whole cell (Dhruv r60: removed)
                v['text'] = [t for t in v['text'] if not (t['t'] in ('X', 'x') and any(
                    o['t'] == '✗' and abs(o['y'] - t['y']) < 3 and -3 <= o['x'] - (t['x'] + t['w']) <= 6 for o in v['text']))]
                d_ = round(L_ + 6 - min(b_[0] for b_ in vx_), 2)
                ids_ = {id(l) for l, _ in inner_}
                v['lines'] = [dict(l, d=_map_path(l['d'], lambda x, d_=d_: x + d_, lambda y: y)) if id(l) in ids_ else l
                              for l in v['lines']]
                for t in v['text']:
                    if L_ <= t['x'] < M_ - 2:
                        t['x'] = round(t['x'] + d_, 2)
                for im in v.get('images') or []:
                    if L_ <= im['x'] < M_:
                        im['x'] = round(im['x'] + d_, 2)
            for v in out:                             # 419 for the old layout too: a lone sans '→' draws small and low (C5, 434)
                for t in v['text']:
                    if t['t'] == '→' and t.get('f') == 'sans':
                        t['f'] = 'symbol'
        if MP.ALEVEL and _Y0(q) <= int(q['id'].split('_')[1][:4]) <= 2009 and (q.get('paper') or {}).get('paper') in (3, 5):
            ql_ = (first.get('new_edges') or [44.0])[0]   # (A6 r76 655) a heading moved to the top of its
            fx_ = sorted(min(t['x'] for t in r_['text'] if t['x'] >= ql_) for r_ in out[1:]
                         if any(ql_ <= t['x'] < W - 44 for t in r_['text']))
            ax_ = fx_[len(fx_) // 4] if fx_ else ql_ + 5
            for r_ in out[1:]:                        # (A6 r76 655) a lone bold heading printed indented ('1(d)  Conclusions',
                a_ = [t for t in r_['text'] if ql_ <= t['x'] < W - 44]   # 2009 MJ 32) starts at the answer left
                if a_ and all(t.get('b') for t in a_ if t.get('s', 11) >= 9) and min(t['x'] for t in a_) > ax_ + 10 \
                        and not any(t['t'].lower().startswith('total') for t in r_['text']) \
                        and max(t['y'] for t in a_) - min(t['y'] for t in a_) < 3:
                    d_ = min(t['x'] for t in a_) - ax_
                    r_['text'] = [dict(t, x=round(t['x'] - d_, 2)) if ql_ <= t['x'] < W - 44 else t for t in r_['text']]
            for i_ in range(2, len(out)):             # point's unit is that row's first sub-row: the Q label (and the row rule)
                n_ = out[i_]                          # go up to it (over every heading stacked above it in the unit)
                if n_.get('cont') or not any(t['x'] < ql_ for t in n_['text']):
                    continue
                j_ = i_
                while j_ - 1 >= 1 and out[j_ - 1].get('cont') \
                        and not any(t['x'] < ql_ for t in out[j_ - 1]['text']) and out[j_ - 1]['text'] \
                        and all(t.get('b') for t in out[j_ - 1]['text'] if t.get('s', 11) >= 9 and t['x'] < W - 44):
                    j_ -= 1
                if j_ == i_:
                    continue
                v = out[j_]
                labs_ = [t for t in n_['text'] if t['x'] < ql_]
                n_['text'] = [t for t in n_['text'] if t['x'] >= ql_]
                v['text'] = v['text'] + [dict(t, y=min([o['y'] for o in v['text']] + [t['y']])) for t in labs_]
                v.pop('cont', None)
                n_['cont'] = True
                def _bot(r_, x0_):                    # the row's bottom rule from x0_ (0: across Q, ql_: answer only)
                    for k2, l in enumerate(r_['lines']):
                        b_ = MP._bbox(l['d'])
                        if b_ and b_[3] - b_[1] < 1 and abs(b_[3] - r_['h']) < 1 and b_[2] - b_[0] > 0.5 * W:
                            r_['lines'][k2] = {**l, 'd': 'M%.2f %.2fL%.2f %.2fL%.2f %.2fL%.2f %.2fZ' % (
                                x0_, b_[1], b_[2], b_[1], b_[2], b_[3], x0_, b_[3])}
                _bot(out[i_ - 1], ql_)
                if j_ - 1 >= 1:
                    _bot(out[j_ - 1], 0.0)
            for i_ in range(1, len(out)):             # (A6 r76 656) 'Max 4  Max 4' printed under a limitations table: its 8
                v = out[i_]                           # goes beside the table head, the line goes (the head says '(4 max)')
                ans_ = [t for t in v['text'] if ql_ <= t['x'] < W - 44]
                if ans_ and all(re.fullmatch(r'[Mm]ax\.?|\d', t['t']) for t in ans_) and any(t['t'].lower().startswith('max') for t in ans_):
                    tab_ = next((k_ for k_ in range(i_ - 1, 0, -1) if out[k_]['lines']), None)
                    if tab_ is not None:
                        mk_ = [t for t in v['text'] if t['x'] >= W - 44]
                        tv_ = out[tab_]
                        y_ = min([t['y'] for t in tv_['text'] if ql_ <= t['x'] < W - 44] + [14.0])
                        tv_['text'] = [t for t in tv_['text'] if t['x'] < W - 44] + [dict(t, y=round(max(y_, 14.0), 2)) for t in mk_]
                        v['text'] = []
            out = [v for v in out if v['text'] or not _only_frame(v) or v.get('figs') or v.get('images')]   # (r77 662)
            for i_ in range(1, len(out)):             # (A6 r76 656) notes printed indented under a limitations table start at
                v = out[i_]                           # the cell's text left like every other line ('X - Other valid ...')
                if not v.get('cont') or not any(not _only_frame(out[k_]) for k_ in (i_ - 1, i_ - 2) if k_ >= 1) or not _only_frame(v):
                    continue
                ans_ = [t for t in v['text'] if ql_ <= t['x'] < W - 44]
                if ans_ and min(t['x'] for t in ans_) > ql_ + 40:
                    d_ = round(ql_ + 5 - min(t['x'] for t in ans_), 2)
                    v['text'] = [dict(t, x=round(t['x'] + d_, 2)) if ql_ <= t['x'] < W - 44 else t for t in v['text']]
        if MP.ALEVEL and (2007 <= MP.ALEV_YR <= 2009 or os.environ.get('NUCGAP')):
            out = [_nuc_gap(copy.deepcopy(v)) for v in out]   # (A6 r77 661; 664 '_frac_size' undone, Dhruv r80: '½' 1.3x everywhere)
            out = _and_ii(out)                        # (Dhruv r80, 2009 MJ 31 2(e)) '(e)(i)' + 'and (ii)': stacked label
        return {'w': W, 'h': round(sum(v['h'] for v in out), 2), 'rows': out, 'problems': [], 'modes': modes,
                'printed_total': None, 'info': {k: first[k] for k in ('edges', 'new_edges', 'new_w')}, 'has_header': True}
    widths = MP.column_widths(units)
    out, modes, problems, first = [], {}, [], None
    total_row = None
    hdr_p = os.path.join(store, 'ms_header.json')
    if MP.FORCE_WRAP:                                 # no printed header: ours (Q | Answer | Marks | Partial Marks)
        hdr_p = os.path.join(store, 'ms_header_maths.json')
        if not os.path.exists(hdr_p):
            json.dump({'src': units[0]['src'], 'w': W, 'h': 22.0, 'text': [
                {'t': n, 'x': 100.0 * k, 'y': 15.0, 'w': 6.4 * len(n), 's': 11.0, 'f': 'sans', 'b': 1}
                for k, n in enumerate(['Q', 'Answer', 'Marks', 'Partial Marks'])], 'lines': []}, open(hdr_p, 'w'))
    ncol = lambda info: len([w for w in info['new_w'] if w >= 20])
    expected = None
    if os.path.exists(hdr_p):                         # the printed header says how many columns the table has
        names_ = [n for t in json.load(open(hdr_p))['text']
                  for pat, n in NAMES[:1] + NAMES[1:] if re.search(pat, t['t'].strip().lower())]
        for i_ in range(len(names_) - 1, 0, -1):     # 'Partial Marks' (maths) is one heading of two words
            if names_[i_] == 'Marks' and names_[i_ - 1] == 'Partial Marks':
                del names_[i_]
        expected = len(names_) if len(names_) >= 3 else None   # Question | Answer | Marks (| Guidance)
    for i, (r, u) in enumerate(uniq):
        if MP.ALEVEL:
            u = _alev_paren_table(u)
        v, info = MP.portrait_unit(u, widths=widths, sizes=sizes)
        if info['mode'] == 'wrap' and MP.ALEVEL and expected == 4 and len(info.get('edges') or []) >= 3:
            # 9702 2026 (Dhruv r64, 2026 MJ 44 1(c)): a tick table INSIDE the Guidance cell - its rules were moved line by line
            # and the ticks lost their columns: the row is drawn cell-wise (as an inner table)
            g0_ = info['edges'][2] + 3
            vr_ = set()
            for l_ in u['lines']:
                for sub_ in re.findall(r'M[^M]+', l_['d']):
                    bb_ = MP._bbox(sub_)
                    if bb_ and bb_[2] - bb_[0] < 1.3 and bb_[3] - bb_[1] > 8 and g0_ < bb_[0] < u['w'] - 3:
                        vr_.add(round(bb_[0]))
            if len(vr_) >= 2:
                v, info = MP._scaled(u, W, 'table inside the Guidance cell') if hasattr(MP, '_scaled') else (u, {'mode': 'scale'})
                info = dict(info, mode='scale')
        if info['mode'] == 'wrap' and expected and ncol(info) > expected:
            # an inner table's lines read as extra columns (2021 FM 32 q11 carbon-12/14 table): drawn cell-wise instead
            v, info = MP._scaled(u, W, 'inner table read as columns') if hasattr(MP, '_scaled') else (u, {'mode': 'scale'})
            info = dict(info, mode='scale')
        modes[info['mode']] = modes.get(info['mode'], 0) + 1
        if info['mode'] == 'wrap':
            first = first or info
            problems += [(r['label'], p) for p in MP.check(u, v)]
        if total_row is None and info['mode'] == 'wrap' and any(re.fullmatch(r'Total:?', t['t']) for t in v['text']):
            v, total_row = _split_total(v, info)      # the printed Total can sit in any row (rows follow the parts' order)
        ne_ = (info.get('new_edges') or (first or {}).get('new_edges')) if v is not None else None
        if v is not None and MP.CHEM and ne_ and len(ne_) >= 3 and r.get('label') and not r.get('codes') and \
                not any(x.get('codes') and (x['label'] == r['label'] or x['label'].startswith(r['label'] + '('))
                        for x, _ in uniq):
            pm_ = next((p.get('marks') for p in q.get('parts') or [] if p.get('path') == r['label']), None)
            dig = [t for t in v['text'] if ne_[1] - 1 <= t['x'] < ne_[2] and re.fullmatch(r'\d{1,2}', t['t'].strip())]
            par_ = r['label'].rsplit('(', 1)[0] if r['label'].endswith(')') else None
            moved_ = par_ and any(p2.get('path', '').startswith(par_ + '(') and p2.get('path') != r['label'] and not p2.get('marks')
                                  and sum(m_.get('marks') or 0 for m_ in p2.get('ms') or []) >= pm_
                                  for p2 in q.get('parts') or [])
            # (the MS prints the mark on a SIBLING the paper gives none - QP '(i) ... (ii) ... [2]', MS '2(b)(i) M1 ... 2' /
            #  '2(b)(ii) M2 ...': the mark is there once already, 2018 ON 42 2(b)(ii), 393)
            if pm_ and not dig and v['text'] and not moved_:
                # chemistry: the mark scheme prints no mark for this part (2025 FM 42 5(d)(iii) M1-M3, 2026 MJ 63 2(h)):
                # the question paper's [n] goes into the Marks column (Dhruv round 45, ERROR_PATTERNS 320)
                y0_ = min((t['y'] for t in v['text'] if t['x'] < ne_[0] - 2), default=min(t['y'] for t in v['text']))
                w_ = round(fitz.get_text_length(str(pm_), 'hebo', 11.23), 2)
                v['text'].append({'t': str(pm_), 'x': round((ne_[1] + ne_[2]) / 2 - w_ / 2, 2), 'y': y0_, 'w': w_, 's': 11.23,
                                  'f': 'sans', 'b': 1})
        if v is not None and MP.CHEM and info.get('mode') == 'wrap' and r.get('label') and info.get('new_edges'):
            qt_ = sorted((t for t in v['text'] if t['x'] < info['new_edges'][0] - 2), key=lambda t: (t['y'], t['x']))
            pr_ = ''.join(t['t'] for t in qt_).replace(' ', '')
            if qt_ and re.match(r'\d|\([a-z]', pr_) and pr_ != r['label']:   # ('(a)(ii)' printed without its number: 2025 MJ 33)   # chemistry: a misprinted label ('1b(i)', marking points
                t0 = qt_[0]                                    # '(iii)' of a part the paper does not split) shows the
                sz_ = t0.get('s', 11)                          # paper's own (304)
                while fitz.get_text_length(r['label'], 'helv', sz_) > info['new_edges'][0] - 6 and sz_ > 7:
                    sz_ -= 0.5
                t0['t'] = r['label']; t0['s'] = sz_; t0['w'] = round(fitz.get_text_length(r['label'], 'helv', sz_), 2)
                t0['x'] = round((info['new_edges'][0] - t0['w']) / 2, 2); t0.pop('b', None)
                ids_ = {id(t) for t in qt_[1:]}
                v['text'] = [t for t in v['text'] if id(t) not in ids_]
            elif not qt_ and v['text'] and re.match(r'\d', r['label']) and any(re.fullmatch(r'\d{1,2}', t['t']) and
                    t['x'] > info['new_edges'][-2] - 2 for t in v['text']):   # a MARKED row printed with NO label (2021 MJ 31 'pH 4 circled'
                sz_ = 11.23                                    # = 2(d), C2b 351): the paper's label in the Q cell
                while fitz.get_text_length(r['label'], 'helv', sz_) > info['new_edges'][0] - 6 and sz_ > 7:
                    sz_ -= 0.5
                w_ = round(fitz.get_text_length(r['label'], 'helv', sz_), 2)
                y_ = min(t['y'] for t in v['text'])
                v['text'].append({'t': r['label'], 'x': round((info['new_edges'][0] - w_) / 2, 2), 'y': y_, 'w': w_, 's': sz_, 'f': 'sans'})
        if v is not None:
            out.append((v, info, u))
    if first is None and expected == 4 and MP.EQUAL_FLEX:   # maths: Q | Answer | Marks | Partial Marks from the printed rules
        for _, _, u_ in out or [(None, None, u) for r, u in uniq]:
            vx = MP._rules(u_)
            if not vx:
                continue
            vs_ = [r_ for r_ in vx[0] if r_[2] - r_[0] < 1.3 and r_[3] - r_[1] > 0.7 * u_['h']]
            ed = sorted(x for x in MP._cluster([(r_[0] + r_[2]) / 2 for r_ in vs_]) if 20 < x < u_['w'] - 8)
            if len(ed) == 3:
                a_ = (W - 88.0) / 2
                first = {'edges': ed, 'new_edges': [44.0, 44.0 + a_, 88.0 + a_], 'new_w': [44.0, a_, 44.0, a_], 'default': True}
                break
    if first is None:                                 # no row could be re-wrapped: our default columns (Q 44 | Answer | Marks 44)
        first = {'edges': [], 'new_edges': [44.0, W - 44.0], 'new_w': [44.0, W - 88.0, 44.0], 'default': True}
    fixed = []
    for v, info, u in out:
        if info['mode'] == 'scale':
            c = _cell_fallback(u, first)
            if c is not None:
                v = c; modes['scale'] -= 1; modes['cell'] = modes.get('cell', 0) + 1
        if total_row is None and info['mode'] != 'wrap':   # a printed 'Total: n' inside a fallback row: take it out, ours instead
            tw = [t for t in v['text'] if re.fullmatch(r'Total:?', t['t'])]
            if len(tw) == 1:
                T = tw[0]
                same = [t for t in v['text'] if abs(t['y'] - T['y']) < 2.5 and t['x'] > T['x'] and re.fullmatch(r'[\d.,]+', t['t'])]
            if len(tw) == 1 and MP.ALEVEL and not same:   # (9702 A2) 'plotted.  Total length of bar ...' in a cell row: a word
                tw = []
            if len(tw) == 1:
                v = dict(v); v['text'] = [t for t in v['text'] if t is not T and t not in same[:1]]
                total_row = _own_total(q['marks'], first, [v]) if q.get('marks') else None
                if not v['text'] and not v.get('figs') and not v.get('images') and not v.get('glyphs'):
                    continue                          # the row held only the printed total
        if (MP.CHEM or MP.ALEVEL) and v is not None and first.get('new_edges'):   # (9702 A2: 2022 MJ 41 3(b)(ii) ran into Marks)
            v = _wrap_overrun(v, first['new_edges'])
        fixed.append(v)
    out = []
    for v in fixed:                                   # the PAPER's total ('[Total: 80]' under the last question, 2016 MJ 43): not ours
        pt = [t for t in v['text'] if re.fullmatch(r'\[Total:?', t['t'])]
        if pt:
            drop = {id(t) for T in pt for t in v['text'] if abs(t['y'] - T['y']) < 2.5 and t['x'] >= T['x'] - 1 and re.fullmatch(r'\[Total:?|\d+\]', t['t'])}
            v = dict(v); v['text'] = [t for t in v['text'] if id(t) not in drop]
            ty = min(T['y'] - 0.8 * T.get('s', 10) for T in pt)
            above = [t['y'] + 3 for t in v['text'] if t['y'] < ty] + [f['y'] + f.get('h', 0) for k_ in ('figs', 'images', 'glyphs') for f in v.get(k_) or []]
            if above:                                 # its own strip of the row goes too: the row ends on the rule above it
                rl_ = [b[1] for b in (MP._bbox(l['d']) for l in v['lines']) if b and b[3] - b[1] < 1.5 and b[2] - b[0] > 0.5 * v['w']
                       and max(above) - 1 <= b[1] <= ty]
                if rl_:
                    v['h'] = round(min(rl_) + 0.6, 2); v['lines'] = _clip_lines(v['lines'], v['h'])
            if not any(t['t'].strip() for t in v['text']) and not v.get('figs') and not v.get('images') and not v.get('glyphs'):
                continue
        out.append(v)
    if first and os.path.exists(hdr_p):
        out.insert(0, _header_unit(json.load(open(hdr_p)), first))
    def printed_total(v):                             # 'Total: 6' on its own (not 'Total p.d. = ...' inside an answer)
        for t in v['text']:
            if re.fullmatch(r'Total:?', t['t']):
                after = sorted((o for o in v['text'] if abs(o['y'] - t['y']) < 2.5 and o['x'] > t['x']), key=lambda o: o['x'])
                if len(after) == 1 and re.fullmatch(r'\d+', after[0]['t']):
                    return True
        return False
    if total_row is None and first and q.get('marks') and not any(printed_total(v) for v in out):
        total_row = _own_total(q['marks'], first, out)      # the mark scheme prints no total (e.g. 2016 MJ 43): add ours
    printed_total = None
    if total_row and q.get('marks') and total_row['text'][1]['t'] != str(q['marks']):
        printed_total = total_row['text'][1]['t']     # Cambridge misprint (2016 ON 43 q04 prints 5 for 7 marks): show the question's marks
        total_row['text'][1]['t'] = str(q['marks'])
        total_row['text'][1]['w'] = round(6.1 * len(str(q['marks'])), 2)
    if total_row:
        out.append(total_row)
    Lq = first['new_edges'][0] if first else 44.0
    if MP.ALEVEL:                                     # 9702 (round 65): Cambridge repeats the Q label ('1', '1(d)(i)') at the top
        last_ = None                                  # of each new page; shown once, the next page's cell continues the Q cell
        import ms as _ms
        rel_ = {k: v for k, v in _ms.MS_RELABEL.get(q['id'].rsplit('_', 1)[0], {}).items()
                if not k.startswith(v[0])}            # (a print slip '2(g)(ii)' -> '2(f)(ii)'; not rows merged into their part)
        for v in out:
            if v.get('heading') or 'src' not in v:
                last_ = None if 'src' not in v else last_
                continue
            qt_ = [t for t in v['text'] if t['x'] + t['w'] / 2 < Lq]
            lab_ = ''.join(t['t'] for t in sorted(qt_, key=lambda t: (t['y'], t['x'])))
            if lab_ in rel_ and qt_:                  # a Cambridge label slip put right (MS_RELABEL): shown as the paper's part
                q0_ = min(qt_, key=lambda t: (t['y'], t['x']))
                q0_['t'] = rel_[lab_][0]; q0_['w'] = round(q0_['w'] * len(q0_['t']) / max(1, len(lab_)), 2)
                v['text'] = [t for t in v['text'] if t is q0_ or not any(t is o for o in qt_)]
                qt_ = [q0_]; lab_ = q0_['t']
            mk_ = {t['t'] for t in v['text'] if t['x'] > Lq and re.fullmatch(r'\d{1,2}', t['t'])}
            lines_ = {}
            for t in v['text']:
                if t['x'] + t['w'] / 2 >= Lq:
                    lines_.setdefault(round(t['y']), []).append(t)
            for y_, ws_ in lines_.items():            # '4 max' under a part that shows 4 in its Marks cell (Dhruv r65)
                tx_ = ' '.join(t['t'] for t in sorted(ws_, key=lambda t: t['x']))
                m_ = re.fullmatch(r'(\d{1,2}) max|max\.? (\d{1,2})', tx_)
                if m_ and (m_.group(1) or m_.group(2)) in mk_:
                    v['text'] = [t for t in v['text'] if not any(t is o for o in ws_)]
            if lab_ and lab_ == last_:
                v['text'] = [t for t in v['text'] if not any(t is o for o in qt_)]
            elif lab_:
                last_ = lab_
    def continues(v, prev):                           # the same cell carried over to the next page (2020 MJ 31 q11): one Q cell
        return ('src' in v and 'src' in prev and v['src']['page'] != prev['src']['page'] and v['text']
                and not v.get('heading') and not any(t['x'] + t['w'] / 2 < Lq for t in v['text']))
    if MP.CHEM and first and first.get('new_edges'):
        for i, v in enumerate(out):
            if not (i == 0 and os.path.exists(hdr_p)):
                _chem_close_gaps(v, first['new_edges'])
            for t in v['text']:                       # (C4a round 58) a lone '→' in the sans font draws small and low;
                if t['t'] == '→' and t.get('f') == 'sans':   # the symbol font's arrow is full size, on the middle of the line
                    t['f'] = 'symbol'
    for i, v in enumerate(out):
        _drop_slivers(v)
        _tidy_boxes(v)
        if not (i == 0 and first and os.path.exists(hdr_p)):
            nxt = out[i + 1] if i + 1 < len(out) else None
            cont = nxt is not None and continues(nxt, v)
            if cont:                                  # the row's own bottom rule stops at the Q column too
                keep = []
                for l in v['lines']:
                    bb = MP._bbox(l['d'])
                    if bb is not None and bb[3] - bb[1] < 1.5 and bb[1] >= v['h'] - 2.5 and bb[0] < Lq - 1 and bb[2] > Lq:
                        keep.append({**l, 'd': f'M{Lq:.2f} {bb[1]:.2f}L{bb[2]:.2f} {bb[1]:.2f}L{bb[2]:.2f} {bb[3]:.2f}L{Lq:.2f} {bb[3]:.2f}Z'})
                    elif bb is not None and bb[3] - bb[1] < 1.5 and bb[1] >= v['h'] - 2.5 and bb[2] <= Lq + 1:
                        continue
                    else:
                        keep.append(l)
                v['lines'] = keep
            _frame(v, top=(i == 0), bottom_from=Lq if cont else 0.0)

    if MP.CHEM and first:
        _chem_left(out, first)
    if MP.ALEVEL and first and first.get('new_edges') and int(q['id'].split('_')[1][:4]) > 2016:
        ne_ = first['new_edges']                      # (r75, 628: Dhruv 'yes, all years') the same '½' in 2017+:
        eg_ = list(ne_[:2]) if len(ne_) < 3 else list(ne_[:3]) + [W]   # the Answer and Guidance columns, each on its own
        for v in out:
            for c0_, c1_ in zip(eg_, eg_[1:]):
                if c1_ - c0_ > 60:
                    _al_half_big(v, c0_, c1_, 1.3)   # (Dhruv r80: 1.3x in ALL years - 664 / 667 undone)
    return {'w': W, 'h': round(sum(v['h'] for v in out), 2), 'rows': out, 'problems': problems, 'modes': modes,
            'printed_total': printed_total,
            'info': {k: first[k] for k in ('edges', 'new_edges', 'new_w')} if first else None,
            'has_header': bool(first and os.path.exists(hdr_p))}


_BR_TOP = {'⎛': '⎜', '⎞': '⎟', '⎡': '⎢', '⎤': '⎥'}
_BR_BOT = {'⎝', '⎠', '⎣', '⎦'}


def _close_brackets(v):
    """A tall bracket is printed as pieces (top, extender, bottom). A vector with a wide row gap prints the pieces further
    apart than our smaller piece glyphs are tall: the bracket showed a gap on each side of the extender (2021 FM 22 q2,
    round 34, pattern 236). Extenders are added between pieces that are more than 1.2 glyph heights apart; a bracket whose
    pieces already touch is left as it is."""
    import collections
    import math
    g = collections.defaultdict(list)
    for t in v['text']:
        if t['t'] in _BR_TOP or t['t'] in _BR_TOP.values() or t['t'] in _BR_BOT or t['t'] in ('⎜', '⎟', '⎢', '⎥'):
            g[round(t['x'] / 1.5)].append(t)
    new = []
    for ts in g.values():
        ts = sorted(ts, key=lambda t: t['y'])
        top = next((t for t in ts if t['t'] in _BR_TOP), None)
        if top is None:
            continue
        ext = _BR_TOP[top['t']]
        for a, b in zip(ts, ts[1:]):
            s_ = a.get('s', 8.74) or 8.74
            gap = b['y'] - a['y']
            top_ = a['t'] in _BR_TOP or a['t'] in _BR_TOP.values() or a['t'] in ('⎜', '⎟', '⎢', '⎥')
            bot_ = b['t'] in _BR_BOT or b['t'] in ('⎜', '⎟', '⎢', '⎥')
            # only a top/extender piece to the bottom/extender piece right below it, at most 3 glyph heights apart: pieces of
            # different brackets at the same x (2023 ON 41 q1 1(d)(ii): a line down the whole cell) are not one bracket
            if 1.2 * s_ < gap <= 3 * s_ and top_ and bot_ and b['t'] != top['t']:
                n = math.ceil(gap / s_) - 1
                for k in range(1, n + 1):
                    new.append(dict(a, t=ext, y=round(a['y'] + gap * k / (n + 1), 2)))
    v['text'].extend(new)


def _maths_ruled(uniq):
    """2014 maths mark schemes are portrait tables ruled into 4 columns with no header: label | answer | mark | notes.
    The printed label column holds '2', '(a)', '(i)' in separate places and only on the first row of a question: our
    Q column shows the row's full label instead. Returns uniq with relabelled units, or None for other layouts."""
    out = []
    for r, u in uniq:
        vs = []
        for l in u['lines']:
            for sub in re.findall(r'M[^M]+', l['d']):
                b = MP._bbox(sub)
                if b is not None and b[2] - b[0] < 1.3 and b[3] - b[1] > 1.0:
                    vs.append(b)
        xs = MP._cluster([(b[0] + b[2]) / 2 for b in vs])
        cov = {x: sum(b[3] - b[1] for b in vs if abs((b[0] + b[2]) / 2 - x) < 1.6) for x in xs}
        inner = [x for x in xs if 20 < x < u['w'] - 8 and cov[x] > 0.6 * u['h']]
        if len(inner) == 5 and inner[-1] - inner[0] < u['w'] - 30:   # a table narrower than the unit: its outer borders
            inner = inner[1:4]                                        # are no inner rules (2014 ON 51-53; M4, pattern 334)
        if len(inner) != 3:
            return None
        e0 = inner[0]
        keep = [t for t in u['text'] if t['x'] + t['w'] / 2 > e0]
        lab = [t for t in u['text'] if t['x'] + t['w'] / 2 <= e0]
        y = min([t['y'] for t in lab] + [t['y'] for t in keep if t.get('s', 11) >= 9] or [14.0])
        L = r['label']
        if lab or True:
            s0 = max([t.get('s', 11) for t in lab] + [11.0])
            keep.append({'t': L, 'x': round(max(2.0, (e0 - 6.0 * len(L)) / 2), 2), 'y': y, 'w': round(6.0 * len(L), 2), 's': s0, 'f': 'serif'})
        out.append((r, dict(u, text=keep)))
    return out


NAMES = [(r'^(question|q)$', 'Q'), (r'answer', 'Answer'), (r'^partial', 'Partial Marks'), (r'^marks?$', 'Marks'),
         (r'guidance|notes?|additional', 'Guidance')]


def _header_unit(hdr, info):
    """Our own header row: the same short names in every year (Q | Answer | Marks | Guidance), centred in the
    columns of the rows below. Only the ORDER of the printed header words is used, not their positions."""
    nw = list(info['new_w']); starts = [0.0] + list(info['new_edges'])
    real = [i for i, w in enumerate(nw) if w >= 20]
    top_y = min([t['y'] for t in hdr['text']] or [0])   # the header line only (2026 MJ 62: an examiner note printed under it)
    ws = sorted((t for t in hdr['text'] if t['y'] <= top_y + 3), key=lambda t: t['x'])
    phrases = []
    for t in ws:
        if phrases and t['x'] - (phrases[-1][-1]['x'] + phrases[-1][-1]['w']) < 12:
            phrases[-1].append(t)
        else:
            phrases.append([t])
    def norm(ph):
        txt = ' '.join(t['t'] for t in ph).strip()
        return next((n for pat, n in NAMES if re.search(pat, txt.lower())), txt)
    names = [norm(p) for p in phrases]
    if len(names) != len(real):
        names = ['Q', 'Answer', 'Marks'] if len(real) == 3 else (names + [''] * len(real))[:len(real)]
    tpl = dict(ws[0]) if ws else {'s': 11.0, 'f': 'sans'}
    for k in ('i', 'c', 'role', 'u', 'dir'):
        tpl.pop(k, None)
    H = 22.0
    v = {'src': hdr['src'], 'w': W, 'h': H, 'text': [], 'lines': [_rect(0, 0, W, H, '#f2f2f2')], 'figs': [], 'glyphs': []}
    for k, (c, name) in enumerate(zip(real, names)):
        x0 = starts[c]
        x1 = W if k == len(real) - 1 else starts[c] + nw[c]
        if k < len(real) - 1:
            v['lines'].append(_rect(x1 - 0.3, 0, x1 + 0.3, H))
        t = dict(tpl, t=name, b=1, s=11.0, y=15.0)
        t['w'] = round(len(name) * 6.4, 2)
        t['x'] = round(x0 + (x1 - x0 - t['w']) / 2, 2)
        v['text'].append(t)
    _frame(v, top=True)
    return v


def attach_header(rec, store):
    """The header file is written after the questions: put the header row on top of rec['ms_p'] when it was missing."""
    mp = rec.get('ms_p')
    hdr_p = os.path.join(store, 'ms_header.json')
    if not mp or mp.get('has_header') or not mp.get('info') or not os.path.exists(hdr_p):
        return False
    v = _header_unit(json.load(open(hdr_p)), mp['info'])
    mp['rows'].insert(0, v); mp['h'] = round(mp['h'] + v['h'], 2); mp['has_header'] = True
    return True
