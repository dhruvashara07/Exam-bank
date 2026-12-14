import sys,csv,re
def load(p):
    d={}
    for l in open(p):
        if not l.strip() or l.startswith('#') or l.lower().startswith('old_id') or l.lower().startswith('new_id'): continue
        f=l.rstrip('\n').split('\t')+['','','']
        d[f[0].strip()]=(f[1].strip().upper(),set(f[2].split()),f[3].strip())
    return d
def cmp(a,b,ids,label):
    A,B=load(a),load(b); agree=0; diffs=[]
    for i in ids:
        x,y=A.get(i),B.get(i)
        if not x or not y: diffs.append((i,'MISSING',x,y)); continue
        if x[0]==y[0] and (x[0] in ('REMOVED','NEW') or x[1]==y[1] or x[1]&y[1]): agree+=1
        else: diffs.append((i,'DIFF',x,y))
    print(f'== {label}: {agree}/{len(ids)} agree, {len(diffs)} to resolve')
    return diffs
if __name__=='__main__':
    pair=sys.argv[1]
    old,new={'E12':('E1_2011_objectives.txt','E2_2016-2022_objectives.txt'),'E23':('E2_2016-2022_objectives.txt','E3_2023-2029_objectives.txt')}[pair]
    ids=lambda f: [l.split()[0] for l in open(f) if re.match(r'^(E[12]:|\d\.\d)',l) and not l.startswith('E1-') and not l.startswith('E2-') and '[' in l]
    oi,ni=ids(old),ids(new)
    ni=[i for i in ni if not i.startswith('PS.')]
    for direction,ii in (('map_old_to_new.tsv',oi),('map_new_to_old.tsv',ni)):
        d=cmp(f'{pair}_A/{direction}',f'{pair}_B/{direction}',ii,f'{pair} {direction}')
        with open(f'{pair}_diff_{direction}','w') as f:
            for i,k,x,y in d: f.write(f"{i}\t{k}\n  A: {x}\n  B: {y}\n")
