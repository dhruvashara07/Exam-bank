#!/usr/bin/env python3
"""Topics track: write and check part tags (topics/<code>/<session>_<paper>.json). Never touches bank/.

    python3 pipeline/topics_tags.py 0625 load 2024-MJ/41 out/topics/0625/2024-MJ_41.tags
    python3 pipeline/topics_tags.py 0625 check 2024-MJ/41 ...      # every leaf tagged, codes valid
    python3 pipeline/topics_tags.py 0625 stats 2024-MJ/41 ...

Tag line format v2 (one answerable part per line; '#' comments):
    <path> ; <objective ids, main first> ; <ps codes + context PS.Cn> ; <keyword, keyword> ; <conf 0-1> [; note]
    e.g. 3(b)(ii) ; 4.3.3.2 4.2.4.1 ; ; potential divider, resistance ; .8
Each token: an objective id (<subtopic>.<printed number>, out/topics/<code>/objectives_list.txt), a subtopic code
(4.2.4) or an old code (E2-2.2.4, optional .C/.S). Topic codes are derived. LEVEL COMES FROM THE PAPER
(syllabus/<code>/paper_levels.json: core / extended / both), never from the part (Dhruv 2026-12-14).
List only what a candidate NEEDS for the part. MCQ path = question number.
A part tagged by Dhruv (by: dhruv) is never overwritten.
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


def objectives(code):
    """{objective id: (tier C/S, text)}; id = <subtopic>.<number printed in the syllabus> (text starts with it)."""
    o = json.load(open(os.path.join(ROOT, 'syllabus', code, 'objectives_E3.json')))['objectives']
    out = {}
    for k, v in o.items():
        for tier in ('Core', 'Supplement'):
            for txt in v.get(tier, []) or []:
                out[f'{k}.{txt.split()[0]}'] = (tier[0], txt)
    return out


def old_objectives(code):
    """{old objective id (E1:... / E2:...): removed-group code} for content not (fully) in the current syllabus,
    from taxonomy.json 'removed' (built from syllabus/<code>/change_register.json)."""
    return {o: r['code'] for r in tax(code)[0]['removed'] for o in r.get('objectives', [])}


def parse_obj(code, ob, objs, removed, codes=None, old=None):
    """current objective id / current subtopic code / old objective id (E1:..., E2:...) -> (topic code, tier) or None.
    Old content MUST be tagged with its own old objective id; only ids the change register lists as removed or
    partly removed are accepted (docs/SYLLABUS_CHANGES_0625.md)."""
    if ob in objs:
        return ob.rsplit('.', 1)[0], objs[ob][0]
    if codes and ob in codes:
        return ob, ''
    if old and ob in old:
        return old[ob], ''
    return None


def paper_level(code, sel):
    """core / extended / both for a paper, from syllabus/<code>/paper_levels.json (by year and paper series)."""
    t = json.load(open(os.path.join(ROOT, 'syllabus', code, 'paper_levels.json')))
    sess, paper = sel.split('/')
    year, series = int(sess[:4]), paper[0]
    for r in t['ranges']:
        if r['from'] <= year <= r['to'] and series in r['papers']:
            return r['papers'][series]['level']
    raise SystemExit(f'no level for {sel} in paper_levels.json')


def tag_path(code, sel):
    return os.path.join(ROOT, 'topics', code, sel.replace('/', '_') + '.json')


def qid_for(code, sel, path):
    sess, paper = sel.split('/')
    num = int(path.split('(')[0])
    return f"{code}_{sess.replace('-', '')}_{paper}_q{num:02d}"


def load(code, sel, src):
    global OBJ, REM, CODES, LEVEL, OLD
    OLD = old_objectives(code)
    OBJ = objectives(code)
    REM = {r['code'] for r in tax(code)[0]['removed']}
    CODES = {n['code'] for n in tax(code)[0]['nodes'] if n['level'] != 'unit'}
    LEVEL = paper_level(code, sel)
    out = tag_path(code, sel)
    old = json.load(open(out)) if os.path.exists(out) else {}
    new = {}
    for ln in open(src):
        ln = ln.split('#', 1)[0].strip() if not ln.lstrip().startswith('#') else ''
        if not ln:
            continue
        f = [x.strip() for x in ln.split(';')]
        f += [''] * (6 - len(f))
        path, obs, ps, kw, conf, note = f[:6]
        ps_l = ps.split()
        codes, tiers, bad = [], [], []
        for ob in obs.split():
            r = parse_obj(code, ob, OBJ, REM, CODES, OLD)
            if not r:
                bad.append(ob)
                continue
            if r[0] not in codes:
                codes.append(r[0])
            tiers.append(r[1])
        rec = {'obj': obs.split(), 'codes': codes, 'ps': [p for p in ps_l if not p.startswith('PS.C')],
               'ctx': [p for p in ps_l if p.startswith('PS.C')],
               'level': LEVEL,
               'kw': [k.strip() for k in kw.split(',') if k.strip()],
               'by': 'claude', 'conf': float(conf or 0)}
        if bad:
            rec['bad'] = bad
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
            if r['level'] != paper_level(code, sel):
                errs.append(f"bad level {q['id']} {path}")
            for b in r.get('bad', []):
                errs.append(f"bad objective {b} {q['id']} {path}")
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
    elif cmd == 'load_to':          # load into another folder (blind pass): load_to <dir> <sel> <tags>
        global_out = args[0]
        tag_path = lambda c, sel, d=global_out: os.path.join(ROOT, d, sel.replace('/', '_') + '.json')  # noqa: E731
        print(load(code, args[1], args[2]))
        n, e = check(code, args[1])
        print(args[1], n, 'leaves', len(e), 'problems', *e[:20], sep='\n  ' if e else ' ')
    elif cmd == 'objlist':          # out/topics/<code>/objectives_list.txt for taggers (ids = printed numbers)
        t = tax(code)[0]
        names = {n['code']: n['name'] for n in t['nodes']}
        L = ['# Objectives, current syllabus. id = <subtopic>.<printed number>; [C] Core, [S] Supplement.']
        last = None
        for oid, (tier, txt) in objectives(code).items():
            sub = oid.rsplit('.', 1)[0]
            if sub != last:
                L.append(f'\n## {sub} {names.get(sub, "")}')
                last = sub
            L.append(f"{oid} [{tier}] {' '.join(txt.split()[1:])}")
        L.append('\n## Not in the current syllabus: use <code>.C / <code>.S by the tier in the paper\'s own era syllabus')
        L += [f"{r['code']}  {r['name']} - {r['official_source']}" for r in t['removed']]
        L.append('\n## Practical skills')
        L += [f"{n['code']} {n['name']}" for n in t['practical_skills']['skills']]
        L += [f"{c['code']} (context) {c['name']}" for c in t['practical_skills']['contexts']]
        out = os.path.join(ROOT, 'out', 'topics', code, 'objectives_list.txt')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w').write('\n'.join(L) + '\n')
        print(out, len(L))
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
