"""Download missing past-paper PDFs from public mirrors into inbox/ (the shell of a Claude session cannot reach them;
the GitHub Action 'Fetch papers' can). The workflow then files them (inbox.py) and stores them in Releases
(raw_store.py upload), exactly like a store-* upload branch.

    python3 pipeline/fetch_papers.py 9702_m23_qp_12.pdf 9702_s05_qp_1.pdf ...   (Cambridge file names)

A file already in raw/manifest.json is skipped. Prints ok / FAIL per file; a file no mirror has is reported, not fatal.
"""
import json, os, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
PAPA = 'https://pastpapers.papacambridge.com/directories/CAIE/CAIE-pastpapers/upload/'
SUBJ = {'9702': 'Physics%20(9702)', '9709': 'Mathematics%20(9709)', '0625': 'Physics%20(0625)',
        '0620': 'Chemistry%20(0620)', '0607': 'Mathematics%20-%20International%20(0607)'}


def urls(name):
    syl = name[:4]
    lvl = 'Cambridge%20International%20A%20and%20AS%20Level' if syl.startswith('9') else 'Cambridge%20IGCSE'
    u = [PAPA + name,
         'https://pastpapers.papacambridge.com/download_file.php?files=' + urllib.parse.quote(PAPA + name, safe=''),
         f'https://papers.xtremepape.rs/CIE/{lvl}/{SUBJ.get(syl, syl)}/{name}']
    yr = '20' + name[6:8]
    gce = 'A%20Levels' if syl.startswith('9') else 'Cambridge%20IGCSE'
    bx = 'cambridge-international-a-level' if syl.startswith('9') else 'cambridge-igcse'
    slug = {'9702': 'physics-9702', '9709': 'mathematics-9709', '0625': 'physics-0625', '0620': 'chemistry-0620'}.get(syl, syl)
    u += [f'https://papers.gceguide.cc/{gce}/{SUBJ.get(syl, syl)}/{yr}/{name}',
          f'https://bestexamhelp.com/exam/{bx}/{slug}/{yr}/{name}']
    return u


def stored(name):
    m = json.load(open(os.path.join(ROOT, 'raw', 'manifest.json')))
    syl, rest = name[:4], name[5:]
    s, yy = rest[0], rest[1:3]
    folder = f"20{yy}-{ {'s': 'MJ', 'w': 'ON', 'm': 'FM'}[s] }"
    tail = rest[4:].replace('+', '-')
    return f'{syl}/{folder}/{tail}' in m


def main(names):
    os.makedirs(os.path.join(ROOT, 'inbox'), exist_ok=True)
    got = 0
    for n in names:
        if stored(n):
            print(f'have  {n}')
            continue
        fails = []
        for u in urls(n):
            try:
                data = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60).read()
                if not data.startswith(b'%PDF'):
                    raise ValueError(f'not a PDF ({len(data)} bytes)')
            except Exception as e:                       # noqa: BLE001 - report and try the next mirror
                fails.append(f'{u[:90]}: {str(e)[:80]}')
                continue
            open(os.path.join(ROOT, 'inbox', n), 'wb').write(data)
            print(f'ok    {n}  {len(data)} bytes  <- {u[:90]}')
            got += 1
            break
        else:
            print(f'FAIL  {n}: ' + ' | '.join(fails))
    print(f'{got} downloaded')


if __name__ == '__main__':
    main(sys.argv[1:])
