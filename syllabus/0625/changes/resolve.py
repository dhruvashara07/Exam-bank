import json,re,sys
sys.path.insert(0,'.')
from cmpmap import load
DEC={ # explicit resolutions of old->new disagreements (Claude, 2026-12-14): reason
 'E1:1.5(a).S5':('KEPT','curved path from a perpendicular force = the circular-path objective; no separate testable idea lost'),
 'E1:1.6(a).C1':('KEPT','energy due to motion / position = kinetic / gravitational potential energy (E2 1.7.1)'),
 'E1:4.1.C1':('KEPT','properties of magnets = forces between magnets / magnetic materials; poles still in E2 4.1'),
 'E1:5.1(c).C1':('KEPT','only the option of word equations went; decay equations stay (nuclide notation)'),
 'E1:5.2(c).S2':('KEPT','applications of isotopes = applications of alpha, beta, gamma emitters'),
 'E2:1.3.C3':('KEPT','mass (1.3.1) and weight (1.3.2) are defined separately; telling them apart is still examinable'),
 'E2:3.2.2.C2':('KEPT','E3 3.2.2: refraction by transparent blocks of different shapes includes parallel-sided blocks'),
 'E2:4.2.4.S1':('KEPT','V = W/Q (4.2.3.7) is the same statement as 1 V = 1 J/C'),
 'E2:4.4.S1':('KEPT','analogue vs digital now in 3.3.8 (signals)'),
 'E2:5.1.2.C5':('KEPT','nuclide notation kept (5.1.2.4)'),
}
def resolve(pair):
    A=load(f'{pair}_A/map_old_to_new.tsv'); B=load(f'{pair}_B/map_old_to_new.tsv')
    o2n={}
    for k,a in A.items():
        b=B.get(k,a)
        if k in DEC:
            st,why=DEC[k]; o2n[k]={'status':st,'to':sorted(a[1]|b[1]),'note':why,'agree':False}
        elif a[0]==b[0]:
            o2n[k]={'status':a[0],'to':sorted(a[1]|b[1]),'note':a[2] if len(a[2])>=len(b[2]) else b[2],'agree':True}
        else:
            raise SystemExit(f'unresolved {k}')
    A=load(f'{pair}_A/map_new_to_old.tsv'); B=load(f'{pair}_B/map_new_to_old.tsv')
    n2o={}
    for k,a in A.items():
        b=B.get(k,a); s={a[0],b[0]}
        if len(s)==1: st=a[0]
        elif s=={'OLD','PARTIAL-NEW'}: st='OLD'          # only wording / verb added
        elif 'NEW' in s: st='PARTIAL-NEW'                 # one pass found the idea in the old list
        else: st=a[0]
        n2o[k]={'status':st,'from':sorted(a[1]|b[1]),'note':a[2] if len(a[2])>=len(b[2]) else b[2],'agree':len(s)==1}
    json.dump({'old_to_new':o2n,'new_to_old':n2o},open(f'{pair}_resolved.json','w'),indent=1,ensure_ascii=False)
    from collections import Counter
    print(pair,Counter(v['status'] for v in o2n.values()),Counter(v['status'] for v in n2o.values()))
resolve('E12'); resolve('E23')
