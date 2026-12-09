#!/usr/bin/env python3
"""Topics track: compact text of papers for tagging (read-only on bank/).

    python3 pipeline/topics_extract.py 0625 2024-MJ/41 2024-MJ/21 ...   -> out/topics/<code>/<session>_<paper>.txt
    python3 pipeline/topics_extract.py 0625 --leaves 2024-MJ/41          -> print leaf parts (qid path marks)

Each answerable part (leaf) is listed with its question stem (once), its own text (answer dots removed),
its mark-scheme text and marks. MCQ: stem, options, key. Used by Claude to write topics/<code>/<paper>.json.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBJ = {'0625': 'cambridge-igcse/0625-physics', '0620': 'cambridge-igcse/0620-chemistry',
        '0607': 'cambridge-igcse/0607-maths'}


def clean(s, n=None):
    s = re.sub(r'[.…]{4,}', ' ', s or '')
    s = re.sub(r'\s*\[\d+\]\s*', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s if not n or len(s) <= n else s[:n] + '…'


def leaves(node):
    for p in node.get('parts', []) or []:
        if p.get('parts'):
            yield ('stem', p)
            yield from leaves(p)
        else:
            yield ('leaf', p)


def questions(code, sel):
    sess, paper = sel.split('/')
    files = sorted(glob.glob(os.path.join(ROOT, 'bank', SUBJ[code], sess, 'p' + paper, 'q*', '*.json')))
    for f in files:
        yield json.load(open(f))


def leaf_list(q):
    if q.get('type') == 'mcq' or not q.get('parts'):
        return [(str(q['number']), q.get('marks', 1))]
    return [(p['path'], p.get('marks', 0)) for k, p in leaves(q) if k == 'leaf']


def dump(code, sel, out):
    lines = []
    for q in questions(code, sel):
        figs = ', '.join(f.get('caption', '') for f in q.get('figures', []) if f.get('caption'))
        if q.get('type') == 'mcq':
            opts = ' | '.join(f"{o['label']}: {clean(o.get('text'), 90)}" for o in q.get('options', []))
            stem = clean(re.sub(r'^\d+\s*\n', '', q.get('text', '')), 420)
            lines.append(f"## {q['id']} [MCQ key {q.get('answer')}] {stem}\n   OPT {opts}")
            continue
        lines.append(f"## {q['id']} ({q.get('marks')} marks) {clean(re.sub(r'^\\d+\\s*', '', q.get('text', '')), 500)}"
                     + (f"  [figs: {figs}]" if figs else ''))
        if not q.get('parts'):
            ms = ' / '.join(clean(m.get('text'), 500) for m in q.get('mark_scheme', []) or [])
            lines.append(f"  - {q['number']} [{q.get('marks')}] (whole question)\n      MS: {ms}")
        for kind, p in leaves(q):
            if kind == 'stem':
                t = clean(p.get('text'), 300)
                if t:
                    lines.append(f"  ~{p['path']}: {t}")
                continue
            ms = ' / '.join(clean(m.get('text'), 260) for m in p.get('mark_scheme', []) or [])
            lines.append(f"  - {p['path']} [{p.get('marks')}] {clean(p.get('text'), 380)}\n      MS: {clean(ms, 420)}")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write('\n'.join(lines) + '\n')
    return len(lines)


if __name__ == '__main__':
    code, args = sys.argv[1], sys.argv[2:]
    if args and args[0] == '--leaves':
        for sel in args[1:]:
            for q in questions(code, sel):
                for path, m in leaf_list(q):
                    print(q['id'], path, m)
        sys.exit()
    for sel in args:
        out = os.path.join(ROOT, 'out', 'topics', code, sel.replace('/', '_') + '.txt')
        print(sel, dump(code, sel, out), '->', os.path.relpath(out, ROOT))
