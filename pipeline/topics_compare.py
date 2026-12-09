#!/usr/bin/env python3
"""Topics track: compare two independent tagging passes.

    python3 pipeline/topics_compare.py 0625 out/topics/0625/pass1 out/topics/0625/pass2 2024-MJ/21 ...

Per part: AGREE (same main objective's subtopic, same level, overlapping objectives), MINOR (same subtopic + level,
different objective lines or extra secondary codes) or DIFF (main subtopic or level differs). Prints DIFF and MINOR
lines with both tags; summary counts per paper.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import topics_tags as tt  # noqa: E402

ROOT = tt.ROOT


def main(code, a, b, sels):
    objs = tt.objectives(code)
    tot = {'AGREE': 0, 'MINOR': 0, 'DIFF': 0}
    for sel in sels:
        A = json.load(open(os.path.join(ROOT, a, sel.replace('/', '_') + '.json')))
        B = json.load(open(os.path.join(ROOT, b, sel.replace('/', '_') + '.json')))
        cnt = {'AGREE': 0, 'MINOR': 0, 'DIFF': 0}
        for qid, parts in A.items():
            for path, ra in parts.items():
                rb = B.get(qid, {}).get(path, {})
                ca, cb = ra.get('codes', []), rb.get('codes', [])
                same_main = bool(ca) and bool(cb) and (ca[0] == cb[0] or (ca[0] in cb and cb[0] in ca))
                if not ca and not cb:
                    k = 'AGREE'
                elif same_main and ra.get('level') == rb.get('level'):
                    k = 'AGREE' if set(ra.get('obj', [])) & set(rb.get('obj', [])) and \
                        ra.get('obj', [None])[0] == rb.get('obj', [None])[0] else 'MINOR'
                else:
                    k = 'DIFF'
                cnt[k] += 1
                if k != 'AGREE':
                    def s(r):
                        return (f"{' '.join(r.get('obj', []))} [{(r.get('level') or '?')[0]}] "
                                f"{' '.join(r.get('ps', []) + r.get('ctx', []))} c{r.get('conf')}"
                                + (f" | {r['note']}" if r.get('note') else ''))
                    print(f"{k} {qid[5:]} {path}\n   1: {s(ra)}\n   2: {s(rb)}")
        print(f'== {sel}', cnt)
        for k in tot:
            tot[k] += cnt[k]
    print('== total', tot)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
