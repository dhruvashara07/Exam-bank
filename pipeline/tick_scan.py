"""Chemistry: questions whose printed ticks / crosses (control-code glyphs of symbol fonts) are missing in store (ERROR_PATTERNS 397).
    python3 pipeline/tick_scan.py <session> ...   (needs the QP PDFs: raw_store.py fetch)"""
import fitz,json,glob,sys,re,warnings; warnings.filterwarnings('ignore')
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run import cleaned          # the copy the pipeline reads (FPDF 2015 pages are rescaled to A4 there)
sess=sys.argv[1:]
tot=bad=0
for s in sess:
    for f in sorted(glob.glob(f'store/cambridge-igcse/0620-chemistry/{s}/p*/q*.json')):
        q=json.load(open(f)); p=f.split('/')[4][1:]
        pdf=f'raw/0620/{s}/qp_{p}.pdf'
        try: d=fitz.open(cleaned(pdf))
        except Exception: continue
        boxes=[fitz.Rect(fg['source']['box']) for fg in q.get('figures',[]) if fg.get('source')]
        for part in q.get('parts') or []:
            for u in part.get('layout') or []:
                if u['src']['doc']!='qp': continue
                pg=d[u['src']['page']-1]; B=fitz.Rect(u['src']['box'])
                n=0
                for b in pg.get_text('rawdict',clip=B)['blocks']:
                    for l in b.get('lines',[]):
                        for sp in l['spans']:
                            for c in sp['chars']:
                                o=ord(c['c'][0]) if c['c'] else 99
                                r=fitz.Rect(c['bbox'])
                                if o<32 and o not in (7,8,9,10) and (('sorts' in sp['font'].lower()) or 'symbol' in sp['font'].lower() or re.match(r'TT[0-9A-F]+o00$', sp['font'].split('+')[-1])) and B.contains(fitz.Point((r.x0+r.x1)/2,(r.y0+r.y1)/2)) and not any(bx.contains(r) for bx in boxes) and r.width>2:
                                    n+=1
                if n:
                    have=sum(1 for t in u['text'] if t['t'] in ('✓','✗','✔','✘','→','°'))+len(u.get('glyphs') or [])
                    tot+=1
                    if have < n: bad+=1; print('MISSING', f.split('chemistry/')[1], part['path'], 'printed',n,'have',have)
print('units with codes',tot,'missing',bad)
