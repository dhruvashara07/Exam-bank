#!/usr/bin/env python3
"""Topics track: build the topics check page (its own artifact; not the paper review page).

    python3 pipeline/topics_review.py 0625 topics/0625/review_T0b.json   -> out/topics/review/index.html

The spec lists only what Dhruv must decide: rule questions, unclear parts and random spot checks (each with the
question picture and Claude's tag in words). Pictures come from the original PDFs (run topics_pics.py first).
Answers are saved in the artifact's database, collection = spec 'batch', doc id = item id: {choice, note, at}.
Read them with db_list (slug in topics/<code>/review.json).
"""
import base64
import io
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import topics_extract as tx  # noqa: E402
import topics_pics as tp  # noqa: E402
import topics_tags as tt  # noqa: E402

ROOT = tx.ROOT


def find(code, qid):
    _, sess, paper, _ = qid.split('_')
    sel = f'{sess[:4]}-{sess[4:]}/{paper}'
    for q in tx.questions(code, sel):
        if q['id'] == qid:
            return sel, q


def part_node(q, path):
    """(node, [ancestor parts]) for a part path."""
    def walk(n, anc):
        for p in n.get('parts', []) or []:
            if p.get('path') == path:
                return p, anc
            r = walk(p, anc + [p])
            if r:
                return r
    return walk(q, []) or (None, [])


def picture(code, sel, q, path):
    """Question stem + the part's own segments (whole question for MCQ / part-less), as a JPEG data URI."""
    sess, paper = sel.split('/')
    pdf = os.path.join(ROOT, 'raw', code, sess, f'qp_{paper}.pdf')
    node, anc = part_node(q, path)
    segs = list(q.get('segments', []) or [])
    if node is not None:
        for a in anc:
            segs += list(a.get('segments', []) or [])
        segs += list(tp.allsegs(node))
    else:
        segs = list(tp.allsegs(q))
    segs = sorted({(s['page'], tuple(s['bbox'])) for s in segs if s.get('bbox')}, key=lambda x: (x[0], x[1][1]))
    with tempfile.TemporaryDirectory() as tmp:
        ims = [tp.crop(pdf, pg, bb, tmp) for pg, bb in segs]
    w = max(i.width for i in ims)
    c = Image.new('L', (w, sum(i.height for i in ims) + 8 * len(ims)), 255)
    y = 0
    for i in ims:
        c.paste(i, (0, y))
        y += i.height + 8
    if c.width > 760:
        c = c.resize((760, int(c.height * 760 / c.width)))
    b = io.BytesIO()
    c.save(b, 'JPEG', quality=62)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


def describe(code, rec):
    """Claude's tag in words."""
    t, _, _ = tt.tax(code)
    names = {n['code']: n['name'] for n in t['nodes']}
    rem = {r['code']: r['name'] for r in t['removed']}
    ps = {n['code']: n['name'] for n in t['practical_skills']['skills']}
    ps.update({c['code']: c['name'] for c in t['practical_skills']['contexts']})
    objs = tt.objectives(code)
    lines = []
    for o in rec.get('obj', []):
        if o in objs:
            sub = o.rsplit('.', 1)[0]
            txt = ' '.join(objs[o][1].split()[1:])
            lines.append({'code': sub, 'name': names.get(sub, ''), 'line': f"Syllabus line {o.rsplit('.', 1)[1]}: {txt}"})
        elif o in names:
            lines.append({'code': o, 'name': names[o], 'line': 'Current syllabus'})
        else:
            c = o.rsplit('.', 1)[0] if o not in rem else o
            lines.append({'code': c, 'name': rem.get(c, ''), 'line': 'Not in the current syllabus', 'off': True})
    return {'lines': lines, 'level': rec.get('level'), 'ps': [f"{p} {ps.get(p, '')}" for p in rec.get('ps', []) + rec.get('ctx', [])],
            'kw': rec.get('kw', []), 'note': rec.get('note', '')}


def build(code, spec_path):
    spec = json.load(open(os.path.join(ROOT, spec_path)))
    for it in spec['items']:
        sel, q = find(code, it['q'])
        tags = json.load(open(tt.tag_path(code, sel)))
        it['paper'] = f"{q['paper_code']} {sel.split('/')[0]} Q{q['number']}"
        it['img'] = picture(code, sel, q, it['path'])
        it['tag'] = describe(code, tags[it['q']][it['path']])
    tpl = open(os.path.join(ROOT, 'pipeline', 'topics_review.html')).read()
    js = json.dumps(spec, ensure_ascii=False).replace('<', '\\u003c')
    out = os.path.join(ROOT, 'out', 'topics', 'review', 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(tpl.replace('/*DATA*/null', js))
    print(out, len(spec['items']), 'items', os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
