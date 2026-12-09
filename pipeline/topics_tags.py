#!/usr/bin/env python3
"""Topics track: write and check part tags (topics/<code>/<session>_<paper>.json). Never touches bank/.

    python3 pipeline/topics_tags.py 0625 load 2024-MJ/41 out/topics/0625/2024-MJ_41.tags
    python3 pipeline/topics_tags.py 0625 check 2024-MJ/41 ...      # every leaf tagged, codes valid
    python3 pipeline/topics_tags.py 0625 stats 2024-MJ/41 ...

Tag line format (one answerable part per line; '#' comments):
    <path> ; <codes main first> ; <ps codes + context PS.Cn> ; <c|e> ; <keyword, keyword> ; <conf 0-1> [; note]
    e.g. 3(b)(ii) ; 4.2.4 4.3.2 ; ; e ; potential divider, resistance ; .8
MCQ path = question number. A part tagged by Dhruv (by: dhruv) is never overwritten.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import topics_extract as tx  # noqa: E402

ROOT = tx.ROOT


def tax(code):
    t = json.load(open(os.path.join(ROOT, 'syllabus', code, 'taxonomy.json')))
    codes = {n['code'] for n in t['nodes']} | {r['code'] for r in t['removed']}
    ps = {n['code'] for n in t['practical_skills']['skills']} | {c['code'] for c in t['practical_skills']['contexts']}
    return t, codes, ps


def tag_path(code, sel):
    return os.path.join(ROOT, 'topics', code, sel.replace('/', '_') + '.json')


def qid_for(code, sel, path):
    sess, paper = sel.split('/')
    num = int(path.split('(')[0])
    return f"{code}_{sess.replace('-', '')}_{paper}_q{num:02d}"


def load(code, sel, src):
    out = tag_path(code, sel)
    old = json.load(open(out)) if os.path.exists(out) else {}
    new = {}
    for ln in open(src):
        ln = ln.split('#', 1)[0].strip() if not ln.lstrip().startswith('#') else ''
        if not ln:
            continue
        f = [x.strip() for x in ln.split(';')]
        f += [''] * (7 - len(f))
        path, codes, ps, lvl, kw, conf, note = f[:7]
        ps_l = ps.split()
        rec = {'codes': codes.split(), 'ps': [p for p in ps_l if not p.startswith('PS.C')],
               'ctx': [p for p in ps_l if p.startswith('PS.C')],
               'level': {'c': 'core', 'e': 'extended'}.get(lvl, lvl),
               'kw': [k.strip() for k in kw.split(',') if k.strip()],
               'by': 'claude', 'conf': float(conf or 0)}
        if note:
            rec['note'] = note
        if not rec['ps']:
            del rec['ps']
        if not rec['ctx']:
            del rec['ctx']
        qid = qid_for(code, sel, path)
        prev = old.get(qid, {}).get(path)
        new.setdefault(qid, {})[path] = prev if prev and prev.get('by') == 'dhruv' else rec
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(new, open(out, 'w'), indent=1, ensure_ascii=False)
    return out


def check(code, sel):
    _, codes, ps = tax(code)
    tags = json.load(open(tag_path(code, sel)))
    errs, n = [], 0
    for q in tx.questions(code, sel):
        for path, m in tx.leaf_list(q):
            n += 1
            r = tags.get(q['id'], {}).get(path)
            if r is None:
                errs.append(f"untagged {q['id']} {path}")
                continue
            for c in r['codes']:
                if c not in codes:
                    errs.append(f"bad code {c} {q['id']} {path}")
            for c in r.get('ps', []) + r.get('ctx', []):
                if c not in ps:
                    errs.append(f"bad ps {c} {q['id']} {path}")
            if r['level'] not in ('core', 'extended'):
                errs.append(f"bad level {q['id']} {path}")
            if not r['codes'] and 'note' not in r:
                errs.append(f"no codes {q['id']} {path}")
    leaves = {(q['id'], p) for q in tx.questions(code, sel) for p, _ in tx.leaf_list(q)}
    for qid, parts in tags.items():
        for p in parts:
            if (qid, p) not in leaves:
                errs.append(f"tag without part {qid} {p}")
    return n, errs


if __name__ == '__main__':
    code, cmd, args = sys.argv[1], sys.argv[2], sys.argv[3:]
    if cmd == 'load':
        print(load(code, args[0], args[1]))
        n, e = check(code, args[0])
        print(args[0], n, 'leaves', len(e), 'problems', *e[:20], sep='\n  ' if e else ' ')
    elif cmd == 'check':
        for sel in args:
            n, e = check(code, sel)
            print(sel, n, 'leaves', len(e), 'problems', *e[:20], sep='\n  ' if e else ' ')
    elif cmd == 'stats':
        from collections import Counter
        c = Counter()
        for sel in args:
            for parts in json.load(open(tag_path(code, sel))).values():
                for r in parts.values():
                    c[r['codes'][0] if r['codes'] else '-'] += 1
        print(sorted(c.items()))
