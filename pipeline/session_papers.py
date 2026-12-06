"""Papers of one session as run.py selectors:
    python3 pipeline/session_papers.py 2021-MJ        ->  2021-MJ/11 2021-MJ/12 ...         (physics 0625)
    python3 pipeline/session_papers.py 0607/2021-MJ   ->  0607/2021-MJ/11 0607/2021-MJ/12 ...  (any other syllabus)"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMBINED = {'0620/2009-MJ': {'1': ('11', '12'), '3': ('31', '32')},   # one-digit download -> its variants
            '0620/2008-MJ': {'3': ('31', '32')}, '0620/2008-ON': {'3': ('31', '32')}}   # (C7: qp_3 / qp_03 hold 31 + 32)
m = json.load(open(os.path.join(ROOT, 'raw', 'manifest.json')))
arg = sys.argv[1]
syl, ses = arg.split('/') if '/' in arg else ('0625', arg)
pre = '' if '/' not in arg else f'{syl}/'
sel = {f"{pre}{r.split('/')[1]}/{re.sub(r'^qp_|[.]pdf$', '', r.split('/')[2])}"
       for r in m if r.split('/')[0] == syl and r.split('/')[1] == ses and r.split('/')[2].startswith('qp_')}
# 2002-2009: the manifest holds both the original name (qp_3) and the renamed one (qp_03, old_papers.py):
# build the renamed one only, or every paper is built twice.
# 2008-2009: qp_3 holds 0625/31 and /32 together (split into qp_31, qp_32): skip the combined original too.
sel = {s for s in sel if not (re.search(r'/\d$', s) and any(o != s and re.fullmatch(re.escape(s[:-1]) + '0' + s[-1] + '|' + re.escape(s) + r'\d', o) for o in sel))}
# Other syllabuses store 2002-2009 only under the one-digit name (qp_1): build it as 0620/2005-MJ/01 (raw_store.fetch
# writes the qp_01 copy, old_papers.py). Physics is unchanged.
if syl != '0625':
    sel = {re.sub(r'/(\d)$', r'/0\1', s) for s in sel}
    # chemistry May/June 2009: the one-digit downloads qp_1 / qp_3 hold two variants each (old_papers.py splits them by the
    # code printed on every page): build 11 + 12 and 31 + 32, never 01 / 03 (C6, 2026-12-06)
    for one, two in COMBINED.get(f'{syl}/{ses}', {}).items():
        if f'{pre}{ses}/0{one}' in sel:
            sel = (sel - {f'{pre}{ses}/0{one}'}) | {f'{pre}{ses}/{v}' for v in two}
print(' '.join(sorted(sel)))
