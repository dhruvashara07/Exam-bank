import time
"""Original PDFs live in GitHub Releases, not in git (keeps the repo small and fast).

One release per syllabus and year:  tag  raw-0625-2015  holds  0625_2015-MJ_qp_11.pdf, 0625_2015-MJ_ms_11.pdf, ...
raw/manifest.json (in git) lists every stored PDF:  {"0625/2015-MJ/qp_11.pdf": {tag, asset, size, sha256}}
Locally the files sit in raw/<syl>/<year>-<session>/ as before (git-ignored).

    python3 pipeline/raw_store.py upload             # (GitHub Action) upload raw/ PDFs missing from Releases
    python3 pipeline/raw_store.py fetch [papers...]  # download PDFs from Releases into raw/ (all, or e.g. 0625/2015-MJ/41)
    python3 pipeline/raw_store.py status             # what is local / stored
Needs the `gh` CLI with access to the repo (GH_TOKEN in Actions).
"""
import glob, hashlib, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(__file__))
from paths import ROOT

REPO = os.environ.get('GITHUB_REPOSITORY', 'dhruvashara07/Exam-bank')
MANIFEST = os.path.join(ROOT, 'raw', 'manifest.json')


def load():
    return json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}


def save(m):
    with open(MANIFEST, 'w') as f:
        json.dump(dict(sorted(m.items())), f, indent=1)


def rel(path):
    return os.path.relpath(path, os.path.join(ROOT, 'raw')).replace('\\', '/')


def asset_of(r):
    """'0625/2015-MJ/qp_11.pdf' -> ('raw-0625-2015', '0625_2015-MJ_qp_11.pdf')"""
    syl, folder, name = r.split('/')
    return f'raw-{syl}-{folder[:4]}', f'{syl}_{folder}_{name}'


def gh(*args, check=True, tries=4):
    """gh with retries: a long upload (9702: 1700 PDFs) meets GitHub's secondary rate limit; a failed call is tried
    again after 30 / 90 / 270 s before it counts (2026-12-08)."""
    for i in range(tries):
        r = subprocess.run(['gh', *args], capture_output=True, text=True)
        if r.returncode == 0 or i == tries - 1:
            break
        if args[:2] == ('release', 'view') and 'not found' in (r.stderr or '').lower():
            break                                   # a missing release is an answer, not a failure
        time.sleep(30 * 3 ** i)
    if check and r.returncode != 0:
        raise subprocess.CalledProcessError(r.returncode, ['gh', *args], r.stdout, r.stderr)
    return r


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def local_pdfs():
    return sorted(glob.glob(os.path.join(ROOT, 'raw', '*', '*', '*.pdf')))


def upload():
    m = load()
    tags = {}
    new = 0
    for p in local_pdfs():
        r = rel(p)
        digest = sha256(p)
        if r in m and m[r]['sha256'] == digest:
            continue
        tag, asset = asset_of(r)
        if tag not in tags:
            v = gh('release', 'view', tag, '-R', REPO, '--json', 'assets', check=False)
            if v.returncode != 0:
                gh('release', 'create', tag, '-R', REPO, '--title', tag,
                   '--notes', f'Original past-paper PDFs ({tag[4:]}). Managed by pipeline/raw_store.py.')
                tags[tag] = {}
            else:
                tags[tag] = {a['name']: a['size'] for a in json.loads(v.stdout)['assets']}
        if tags[tag].get(asset) == os.path.getsize(p):          # already stored (an earlier run)
            m[r] = {'tag': tag, 'asset': asset, 'size': os.path.getsize(p), 'sha256': digest}
            continue
        tmp = os.path.join('/tmp', asset)
        subprocess.run(['cp', p, tmp], check=True)
        gh('release', 'upload', tag, tmp, '-R', REPO, '--clobber')
        os.remove(tmp)
        m[r] = {'tag': tag, 'asset': asset, 'size': os.path.getsize(p), 'sha256': digest}
        new += 1
        if new % 50 == 0:
            print(f'  {new} uploaded'); save(m)
    save(m)
    print(f'{new} PDFs uploaded to Releases; manifest has {len(m)}')
    return new


def wanted(r, sels):
    if not sels:
        return True
    syl, folder, name = r.split('/')
    pv = re.search(r'_(\d\d)\.pdf$', name)
    for s in sels:
        parts = s.split('/')
        if len(parts) == 3 and parts[0] == syl and parts[1] == folder and (pv and parts[2] == pv.group(1)):
            return True
        # chemistry 2002-2009 is stored only as qp_1 / ms_5 / ms_1-2-3-5-6 (one digit): selector 0620/2005-MJ/01 fetches
        # those, fetch() then writes the qp_01 copies (old_papers.py). Physics has its renamed copies in Releases.
        if (len(parts) == 3 and syl != '0625' and parts[0] == syl and parts[1] == folder and parts[2][:1] == '0'
                and re.fullmatch(r'(qp|ms)_(\d|all|[\d-]+)\.pdf', name) and parts[2][1] in re.sub(r'\D', '', name)):
            return True
        if len(parts) == 3 and syl != '0625' and parts[0] == syl and parts[1] == folder and name == 'ms.pdf' and folder[:4] <= '2004':
            return True                     # (C8) 2004 MJ chemistry: one 'ms.pdf' holds every component (old_papers splits it)
        # chemistry May/June 2009: qp_1 / qp_3 hold BOTH variants (11 + 12, 31 + 32): selector 0620/2009-MJ/31 fetches qp_3
        # (and ms_3), fetch() splits them (old_papers.py)
        if (len(parts) == 3 and syl != '0625' and parts[0] == syl and parts[1] == folder and parts[2][:1] != '0'
                and re.fullmatch(r'(qp|ms)_(\d)\.pdf', name) and parts[2][:1] == name[3]):
            return True
        # chemistry 2008: qp_03 (2008 ON) and ms_31 (2008 MJ) hold BOTH 31 and 32: a 31/32 selector fetches every two-digit
        # paper-3 file of the session (fetch() splits them, old_papers.py)
        if (len(parts) == 3 and syl != '0625' and parts[0] == syl and parts[1] == folder and folder[:4] <= '2009'
                and parts[2][:1] != '0' and pv and pv.group(1)[:1] in ('0', parts[2][:1]) and pv.group(1)[-1] == parts[2][:1]
                or len(parts) == 3 and syl != '0625' and parts[0] == syl and parts[1] == folder and folder[:4] <= '2009'
                and parts[2][:1] != '0' and pv and pv.group(1)[:1] == parts[2][:1]):
            return True
        if len(parts) == 2 and parts[0] == folder and pv and parts[1] == pv.group(1):
            return True
        if len(parts) == 1 and parts[0] in (folder, folder[:4], syl):
            return True
    return False


def assets_of(tag):
    """{asset name: asset id} of one release (REST API: also works where GraphQL is blocked)."""
    rel = json.loads(gh('api', f'repos/{REPO}/releases/tags/{tag}').stdout)
    out = json.loads(gh('api', '--paginate', f'repos/{REPO}/releases/{rel["id"]}/assets?per_page=100').stdout.replace('][', ','))
    return {a['name']: a['id'] for a in out}


def fetch(sels=()):
    m = load()
    todo = [(r, v) for r, v in m.items() if wanted(r, sels)
            and not (os.path.exists(os.path.join(ROOT, 'raw', r)) and os.path.getsize(os.path.join(ROOT, 'raw', r)) == v['size'])]
    by_tag = {}
    for r, v in todo:
        by_tag.setdefault(v['tag'], []).append((r, v))
    got = 0
    for tag, items in by_tag.items():
        ids = assets_of(tag)
        for r, v in items:
            dst = os.path.join(ROOT, 'raw', r)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if v['asset'] not in ids:
                print('MISSING in release:', tag, v['asset']); continue
            with open(dst + '.part', 'wb') as f:
                p = subprocess.run(['gh', 'api', '-H', 'Accept: application/octet-stream',
                                    f'repos/{REPO}/releases/assets/{ids[v["asset"]]}'], stdout=f)
            if p.returncode == 0 and os.path.getsize(dst + '.part') == v['size'] and sha256(dst + '.part') == v['sha256']:
                os.replace(dst + '.part', dst); got += 1
            else:
                os.remove(dst + '.part'); print('download failed:', r)
    print(f'{got} PDFs fetched from Releases')
    old = [os.path.join(ROOT, 'raw', r) for r in m if r.split('/')[0] != '0625' and wanted(r, sels)
           and (re.fullmatch(r'(qp|ms)_(\d|all|[\d-]+)\.pdf', r.split('/')[2]) or r.split('/')[2] == 'ms.pdf')
           and os.path.exists(os.path.join(ROOT, 'raw', r))]          # ('ms.pdf': 2004 MJ chemistry, every component, C8)
    if old:                                    # one-digit old papers of another syllabus -> qp_01 ... (old_papers.py)
        import old_papers
        for syl in sorted({os.path.relpath(p, os.path.join(ROOT, 'raw')).split(os.sep)[0] for p in old}):
            old_papers.main(False, syl, [p for p in old if f'{os.sep}{syl}{os.sep}' in p])
    return got


def merge_into(path):
    """Merge this checkout's manifest into another manifest file (used to carry it over to main)."""
    other = json.load(open(path)) if os.path.exists(path) else {}
    other.update(load())
    with open(path, 'w') as f:
        json.dump(dict(sorted(other.items())), f, indent=1)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    if cmd == 'merge-into':
        merge_into(sys.argv[2]); sys.exit(0)
    if cmd == 'upload':
        upload()
    elif cmd == 'fetch':
        fetch(sys.argv[2:])
    else:
        m = load(); loc = {rel(p) for p in local_pdfs()}
        print(f'manifest: {len(m)} stored, local: {len(loc)}, local but not stored: {len(loc - set(m))}, '
              f'stored but not local: {len(set(m) - loc)}')
