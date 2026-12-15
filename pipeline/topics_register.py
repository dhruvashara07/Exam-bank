#!/usr/bin/env python3
"""Topics track: build the 0625 syllabus change register from the checked objective mappings.

    python3 pipeline/topics_register.py      -> syllabus/0625/change_register.json + docs/SYLLABUS_CHANGES_0625.md

Inputs (syllabus/0625/changes/, see docs/SYLLABUS_CHANGES_0625.md 'How this was made'):
  E1_2011_objectives.txt, E2_2016-2022_objectives.txt (parsed from the official booklets), objectives_E3.json,
  E12_resolved.json / E23_resolved.json (two independent mappings per step, differences settled by Claude).
Every content item gets the exam years it was in the syllabus. Tagging looks old content up here - never guesses.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = os.path.join(ROOT, 'syllabus', '0625', 'changes')
VER = {
    'E1': {'years': '2011 booklet (verified); 2002-2010 and 2012-2015 booklets not yet checked',
           'first': 2002, 'last': 2015, 'verified': [2011]},
    'E2': {'years': '2016-2022 (booklets 2016-18, 2019, 2020-21, 2022: same content, checked)', 'first': 2016,
           'last': 2022, 'verified': list(range(2016, 2023))},
    'E3': {'years': '2023-2029 (booklets 2023-25, 2026-28, 2029: same content, checked)', 'first': 2023,
           'last': 2029, 'verified': list(range(2023, 2030))},
}


def objs(fname):
    out, sec = {}, None
    for line in open(os.path.join(CH, fname)):
        m = re.match(r'^## (\S+) (.*)', line)
        if m:
            sec = (m.group(1), m.group(2).strip())
            continue
        m = re.match(r'^(E[12]:\S+) \[(Core|Supplement)\] (.*)', line)
        if m:
            out[m.group(1)] = {'section': sec[0], 'section_title': sec[1], 'tier': m.group(2)[0], 'text': m.group(3).strip()}
    return out


def e3():
    t = json.load(open(os.path.join(ROOT, 'syllabus', '0625', 'taxonomy.json')))
    names = {n['code']: n['name'] for n in t['nodes']}
    o = json.load(open(os.path.join(ROOT, 'syllabus', '0625', 'objectives_E3.json')))['objectives']
    out = {}
    for sub, v in o.items():
        for tier in ('Core', 'Supplement'):
            for txt in v.get(tier, []) or []:
                n = txt.split()[0]
                out[f'{sub}.{n}'] = {'section': sub, 'section_title': names.get(sub, ''), 'tier': tier[0],
                                    'text': ' '.join(txt.split()[1:])}
    return out, names


def main():
    E1, E2 = objs('E1_2011_objectives.txt'), objs('E2_2016-2022_objectives.txt')
    E3, names = e3()
    m12 = json.load(open(os.path.join(CH, 'E12_resolved.json')))
    m23 = json.load(open(os.path.join(CH, 'E23_resolved.json')))
    imp = json.load(open(os.path.join(CH, 'implied_current.json')))['items']
    for k, (to, why) in imp.items():          # Dhruv 2026-12-15: implied by the current syllabus = current
        m = m12 if k.startswith('E1:') else m23
        m['old_to_new'][k] = {'status': 'KEPT', 'to': to if k.startswith('E2:') else
                              m['old_to_new'][k]['to'], 'note': 'implied by the current syllabus (Dhruv rule '
                              '2026-12-15): ' + why, 'implied': True, 'current_ids': to}
    items = []
    # every E1 objective: years in syllabus
    for k, o in E1.items():
        a = m12['old_to_new'][k]
        rec = {'id': k, 'era_text': '2011 booklet', **o, 'in_2016': a['status'], 'to_2016': a['to'], 'note_2016': a['note']}
        if a['status'] == 'REMOVED':
            rec.update(last_year=2015, status='removed 2016', in_current=False)
        else:
            st = [m23['old_to_new'][x]['status'] for x in a['to'] if x in m23['old_to_new']]
            to3 = sorted({y for x in a['to'] for y in m23['old_to_new'].get(x, {}).get('to', [])})
            if st and all(s == 'REMOVED' for s in st):
                rec.update(last_year=2022, status='removed 2023', in_current=False)
            elif 'REMOVED' in st or 'PARTIAL' in st or a['status'] == 'PARTIAL':
                rec.update(last_year=2029, status='partly current', in_current='partly', current=to3)
            else:
                rec.update(last_year=2029, status='current', in_current=True, current=to3)
        items.append(rec)
    for k, o in E2.items():
        a = m23['old_to_new'][k]
        b = m12['new_to_old'][k]
        first = 2016 if b['status'] == 'NEW' else 2011
        rec = {'id': k, **o, 'from_2011': b['status'], 'from_ids': b['from'], 'note_2011': b['note'],
               'in_2023': a['status'], 'to_2023': a['to'], 'note_2023': a['note'], 'first_year_checked': first}
        rec.update({'REMOVED': dict(last_year=2022, status='removed 2023', in_current=False),
                    'PARTIAL': dict(last_year=2029, status='partly current', in_current='partly'),
                    'KEPT': dict(last_year=2029, status='current', in_current=True)}[a['status']])
        items.append(rec)
    for k, o in E3.items():
        b = m23['new_to_old'][k]
        if b['status'] == 'NEW':
            first = 2023
        else:
            back = [m12['new_to_old'][x]['status'] for x in b['from'] if x in m12['new_to_old']]
            first = 2016 if back and all(s == 'NEW' for s in back) else 2011
        items.append({'id': k, **o, 'from_2016': b['status'], 'from_ids': b['from'], 'note_2016': b['note'],
                      'first_year_checked': first, 'last_year': 2029, 'status': 'current', 'in_current': True})
    reg = {'_note': 'Cambridge IGCSE Physics 0625 change register, objective level. Built by pipeline/topics_register.py '
                    'from the official booklets (syllabus/0625/changes/). first_year_checked 2011 means "in the 2011 booklet" '
                    '(2002-2010 and 2012-2015 not yet verified). Tag old content with its own objective id (E1:... / E2:...); '
                    'in_current says whether it is in the 2023-2029 syllabus.',
           'versions': VER, 'items': items}
    for r in items:
        k = r['id']
        if k in imp:
            r['implied_current'] = imp[k][0]
            r['implied_why'] = imp[k][1]
    json.dump(reg, open(os.path.join(ROOT, 'syllabus', '0625', 'change_register.json'), 'w'), indent=1, ensure_ascii=False)
    write_md(items, names, m12, m23, E2)
    removed_groups(items)
    print(len(items), 'items')


def removed_groups(items):
    """taxonomy.json 'removed' = old sections whose objectives are (partly) not current, from the register."""
    R = {x['id']: x for x in items}
    tp = os.path.join(ROOT, 'syllabus', '0625', 'taxonomy.json')
    t = json.load(open(tp))
    keep_names = {r['code']: r['name'] for r in t.get('removed_previous_handmade', [])}
    groups = {}
    for x in items:
        if ':' not in x['id'] or x.get('status') not in ('removed 2016', 'removed 2023', 'partly current'):
            continue
        lost16 = False
        if x['id'].startswith('E1:') and x['status'] != 'removed 2016':
            tos = [y for y in x.get('to_2016', []) if y in R]
            lost16 = x['status'] == 'partly current' and all(R[y]['status'] == 'current' for y in tos)
            g = 'E1-' + x['section'] if (lost16 or not tos) else 'E2-' + R[tos[0]]['section']
        else:
            g = x['id'][:2] + '-' + x['section']
        d = groups.setdefault(g, {'objectives': [], 'st': set(), 'eras': set(), 'title': x['section_title'] if
                                  x['id'][:2] == g[:2] else None})
        d['objectives'].append(x['id'])
        d['st'].add('partly removed 2016' if lost16 else x['status'])
        d['eras'].add(x['id'][:2])
        d['title'] = d['title'] or (x['section_title'] if x['id'][:2] == g[:2] else None)
    out = []
    for g, d in sorted(groups.items()):
        title = d['title'] or R[next(o for o in d['objectives'])]['section_title']
        when = 'removed 2016' if d['st'] == {'removed 2016'} else 'partly removed 2016' if d['st'] <= {
            'removed 2016', 'partly removed 2016'} else (
            'removed 2023' if 'removed 2023' in d['st'] else 'partly removed 2023')
        yrs = '2016-2022' if g.startswith('E2') else '2002-2015'
        out.append({'code': g, 'name': keep_names.get(g) or title, 'section_title': title,
                    'official_source': f'{yrs} syllabus {g[3:]} {title}', 'objectives': sorted(d['objectives']),
                    'when': when, 'valid_in': ' '.join(sorted(d['eras'] | {g[:2]})), 'in_current': False})
    t['removed'] = out
    t['removed_note'] = ('Built by pipeline/topics_register.py from syllabus/0625/change_register.json. A group = an old '
                         'syllabus section whose listed objectives are not, or only partly, in the current syllabus '
                         '(content the current syllabus implies counts as current: changes/implied_current.json). '
                         'Tag a part with the old objective id (E1:... 2002-2015 papers, E2:... 2016-2022); the group '
                         'code follows.')
    json.dump(t, open(tp, 'w'), indent=1, ensure_ascii=False)
    print(len(out), 'removed groups')


def write_md(items, names, m12, m23, E2):
    by = {}
    for r in items:
        by.setdefault(r['id'].split(':')[0] if ':' in r['id'] else 'E3', []).append(r)
    L = ['# Cambridge IGCSE Physics 0625 - syllabus change register',
         '',
         'Built 2026-12-14 from the official Cambridge booklets, objective by objective (pipeline/topics_register.py ->',
         'syllabus/0625/change_register.json). Use it to decide old vs current: never guess.',
         '',
         '## Versions and what is verified',
         '',
         '| Exam years | Booklets checked | Content |',
         '| --- | --- | --- |',
         '| 2002-2010 | none yet (not found online in a form we can download) | assumed = 2011, NOT verified |',
         '| 2011 | 2011 booklet | E1 list (234 objectives) |',
         '| 2012-2015 | none yet | assumed = 2011, NOT verified |',
         '| 2016-2022 | 2016-18, 2019, 2020-21, 2022 (word-compared: same content) | E2 list (289 objectives) |',
         '| 2023-2029 | 2023-25, 2026-28, 2029 (word-compared: same content) | E3 = current (324 objectives) |',
         '',
         "Cambridge's own change notes: 2016 - 'capacitors and transistors' and 'cathode rays and the oscilloscope'",
         "deleted, momentum added, material moved between Core and Supplement. 2023 - digital electronics, gas laws,",
         "measurement of temperature, barometers / manometers, thermal capacity removed; absolute temperature, EM",
         "communications, kWh, space physics added; 'other sections have had learning objectives added and removed'",
         '(not listed by Cambridge - found below by comparing every objective).',
         '']
    # implied = current (Dhruv rule)
    imp = json.load(open(os.path.join(CH, 'implied_current.json')))['items']
    L += ['## No longer written, but implied by the current syllabus = CURRENT (Dhruv 2026-12-15)', '',
          'A student of the current syllabus can answer these, so old questions on them count as current and are '
          'tagged with the current objectives. A part that also needs truly removed content (below) stays old.', '',
          '| Old objective | Old wording | Current objectives | Why |', '| --- | --- | --- | --- |']
    R = {r['id']: r for r in items}
    for k, (to, why) in imp.items():
        L.append(f"| {k} | {R[k]['text'][:110]} | {', '.join(to)} | {why} |")
    L.append('')
    # removed
    L += ['## Content NOT in the current syllabus (old questions on it are marked off-syllabus)', '']
    for when, title in (('removed 2016', 'In the syllabus up to 2015, removed in 2016'),
                        ('removed 2023', 'In the syllabus up to 2022, removed in 2023')):
        L += [f'### {title}', '', '| Old objective | Content | Section |', '| --- | --- | --- |']
        for r in items:
            if r.get('status') == when and ':' in r['id'] and (when == 'removed 2016' or r['id'].startswith('E2:')):
                L.append(f"| {r['id']} | {r['text'][:150]} | {r['section']} {r['section_title']} |")
        L.append('')
    L += ['### Partly removed (the objective stays, one piece went)', '',
          '| Old objective | What went | Still current as |', '| --- | --- | --- |']
    for r in items:
        if r['id'].startswith('E2:') and r.get('in_2023') == 'PARTIAL':
            L.append(f"| {r['id']} | {r['note_2023'][:170]} | {' '.join(r['to_2023'])} |")
        if r['id'].startswith('E1:') and r.get('in_2016') == 'PARTIAL':
            L.append(f"| {r['id']} (2016) | {r['note_2016'][:170]} | {' '.join(r['to_2016'])} |")
    L.append('')
    L += ['## Added content', '', '### New in 2023 (current objectives with no 2016-2022 equivalent)', '']
    cur = None
    for r in by['E3']:
        if r['from_2016'] == 'NEW':
            if r['section'] != cur:
                cur = r['section']
                L.append(f"- **{cur} {r['section_title']}**")
            L.append(f"  - {r['id']}: {r['text'][:140]}")
    L += ['', '### New in 2016 (2016-2022 objectives with no 2011 equivalent)', '']
    for r in by['E2']:
        if r['from_2011'] == 'NEW':
            L.append(f"- {r['id']} ({r['section']} {r['section_title']}): {r['text'][:140]}")
    L += ['',
          '## How this was made (repeat it for a new syllabus)',
          '1. Word-compare every booklet of an era (same content -> one list).',
          '2. Parse each era\'s objectives (syllabus/0625/changes/E1_2011_objectives.txt, E2_2016-2022_objectives.txt;',
          '   current: objectives_E3.json). Bullet counts checked against the PDF.',
          '3. Two independent mappings per step, both directions (changes/E12_A, E12_B, E23_A, E23_B; brief BRIEF_map.md).',
          '4. Claude settles every difference (changes/resolve.py lists each decision and its reason).',
          '5. pipeline/topics_register.py builds this file and change_register.json.', '']
    open(os.path.join(ROOT, 'docs', 'SYLLABUS_CHANGES_0625.md'), 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
