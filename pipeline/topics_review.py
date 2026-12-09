#!/usr/bin/env python3
"""Topics track: build the topics review page (its own artifact, not the paper review page).

    python3 pipeline/topics_review.py 0625 T0 2024-MJ/21 2024-MJ/41 ...   -> out/topics/review/index.html

Embeds question text, part text, mark-scheme text and Claude's tags (topics/<code>/<paper>.json), the code list
(taxonomy.json) and the rule checks (topics/<code>/rule_checks_<batch>.json). Dhruv's answers are saved in the
artifact's database: collection '<batch>' (doc id = question id: {parts: {path: {v: ok|change, codes, ps, level,
note}}}) and '<batch>_rules' (doc id = rule id: {choice, note}). Read them with db_list.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import topics_extract as tx  # noqa: E402
import topics_tags as tt  # noqa: E402

ROOT = tx.ROOT
TYPES = {'mcq': 'MCQ', 'theory': 'Theory', 'practical': 'Practical test', 'atp': 'Alternative to practical'}


def ptype(code, year, paper):
    p = int(paper[0])
    if p in (1,) or (p == 2 and year >= 2016):
        return 'mcq'
    if p in (5,):
        return 'practical'
    if p in (6,):
        return 'atp'
    return 'theory'


def era(year):
    return 'E1' if year < 2016 else 'E2' if year < 2023 else 'E3'


def build(code, batch, sels):
    t, _, _ = tt.tax(code)
    names = {n['code']: n['name'] for n in t['nodes']}
    removed = {r['code']: r for r in t['removed']}
    for r in removed.values():
        names[r['code']] = r['name']
    ps = t['practical_skills']
    for n in ps['skills']:
        names[n['code']] = n['name']
    for c in ps['contexts']:
        names[c['code']] = c['name']
    qs = []
    for sel in sels:
        tags = json.load(open(tt.tag_path(code, sel)))
        sess, paper = sel.split('/')
        for q in tx.questions(code, sel):
            year = q['year']
            item = {'id': q['id'], 'paper': f"{q['paper_code']} {sess}", 'era': era(year),
                    'type': ptype(code, year, paper), 'n': q['number'], 'marks': q.get('marks')}
            if q.get('type') == 'mcq':
                item['stem'] = tx.clean(re.sub(r'^\d+\s*\n', '', q.get('text', '')), 700)
                item['opts'] = [f"{o['label']}  {tx.clean(o.get('text'), 160)}" for o in q.get('options', [])]
                item['key'] = q.get('answer')
                item['parts'] = [{'path': str(q['number']), 'marks': 1, 'tag': tags[q['id']][str(q['number'])]}]
            else:
                item['stem'] = tx.clean(re.sub(r'^\d+\s*', '', q.get('text', '')), 700)
                parts = []
                if not q.get('parts'):
                    ms = ' / '.join(tx.clean(m.get('text'), 700) for m in q.get('mark_scheme', []) or [])
                    parts.append({'path': str(q['number']), 'marks': q.get('marks'), 'text': '(whole question)',
                                  'ms': ms, 'tag': tags[q['id']][str(q['number'])]})
                for kind, p in tx.leaves(q):
                    if kind == 'stem':
                        parts.append({'path': p['path'], 'stem': tx.clean(p.get('text'), 400)})
                        continue
                    ms = ' / '.join(tx.clean(m.get('text'), 500) for m in p.get('mark_scheme', []) or [])
                    parts.append({'path': p['path'], 'marks': p.get('marks'), 'text': tx.clean(p.get('text'), 600),
                                  'ms': ms, 'tag': tags[q['id']][p['path']]})
                item['parts'] = parts
            qs.append(item)
    rules_f = os.path.join(ROOT, 'topics', code, f'rule_checks_{batch}.json')
    rules = json.load(open(rules_f)) if os.path.exists(rules_f) else []
    codes = [{'c': n['code'], 'n': n['name'], 'l': n['level']} for n in t['nodes'] if n['level'] != 'unit'] + \
            [{'c': r['code'], 'n': r['name'], 'l': 'removed', 's': r['official_source']} for r in t['removed']]
    psl = [{'c': n['code'], 'n': n['name'], 'l': n['level']} for n in ps['skills']] + \
          [{'c': c['code'], 'n': c['name'], 'l': 'context'} for c in ps['contexts']]
    data = {'batch': batch, 'code': code, 'qs': qs, 'names': names, 'codes': codes, 'ps': psl, 'rules': rules,
            'units': {n['code']: n['name'] for n in t['nodes'] if n['level'] == 'unit'}}
    tpl = open(os.path.join(ROOT, 'pipeline', 'topics_review.html')).read()
    js = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    out = os.path.join(ROOT, 'out', 'topics', 'review', 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(tpl.replace('/*DATA*/null', js))
    n = sum(1 for q in qs for p in q['parts'] if 'tag' in p)
    print(out, len(qs), 'questions', n, 'parts', len(rules), 'rule checks')


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3:])
