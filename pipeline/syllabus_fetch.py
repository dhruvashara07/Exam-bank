"""Download a subject's official syllabus PDFs into GitHub Releases (the shell of a Claude session cannot reach
cambridgeinternational.org; the GitHub Action can).

    python3 pipeline/syllabus_fetch.py 0625      # in the Action (workflow 'Syllabus'): reads syllabus/<code>/sources.json
    python3 pipeline/syllabus_fetch.py 0625 --get # in a Claude session: downloads the stored PDFs to out/syllabus/<code>/

sources.json: {syllabus, release, sources: [{file, years, kind, urls: [first that works wins]}]}
Writes syllabus/<code>/manifest.json: per file the URL used, size, sha256, or the URLs that failed. Originals are never
deleted (same rule as raw/ PDFs).
"""
import hashlib, json, os, subprocess, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = 'dhruvashara07/Exam-bank'
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'


def gh(*a, check=True):
    return subprocess.run(['gh', *a], capture_output=True, text=True, check=check)


def fetch(code):
    d = os.path.join(ROOT, 'syllabus', code)
    cfg = json.load(open(os.path.join(d, 'sources.json')))
    tag = cfg['release']
    mp = os.path.join(d, 'manifest.json')
    man = json.load(open(mp)) if os.path.exists(mp) else {}
    if gh('release', 'view', tag, '-R', REPO, check=False).returncode != 0:
        gh('release', 'create', tag, '-R', REPO, '--title', tag,
           '--notes', f'Official syllabus PDFs for {code}. Managed by pipeline/syllabus_fetch.py.')
    for s in cfg['sources']:
        f = s['file']
        if man.get(f, {}).get('sha256'):
            continue
        fails = []
        for u in s['urls']:
            try:
                req = urllib.request.Request(u, headers={'User-Agent': UA})
                data = urllib.request.urlopen(req, timeout=60).read()
                if not data.startswith(b'%PDF'):
                    raise ValueError(f'not a PDF ({len(data)} bytes)')
            except Exception as e:                      # noqa: BLE001 - every failure is reported, the next URL is tried
                fails.append(f'{u}: {str(e)[:120]}')
                continue
            p = os.path.join('/tmp', f)
            open(p, 'wb').write(data)
            gh('release', 'upload', tag, p, '-R', REPO, '--clobber')
            man[f] = {'years': s['years'], 'kind': s['kind'], 'url': u, 'size': len(data),
                      'sha256': hashlib.sha256(data).hexdigest()}
            print(f'ok    {f}  <- {u}')
            break
        else:
            man[f] = {'years': s['years'], 'kind': s['kind'], 'failed': fails}
            print(f'FAIL  {f}: ' + ' | '.join(fails))
    json.dump(dict(sorted(man.items())), open(mp, 'w'), indent=1)
    ok = sum(1 for v in man.values() if v.get('sha256'))
    print(f'{ok} of {len(man)} stored in release {tag}')


def get(code):
    cfg = json.load(open(os.path.join(ROOT, 'syllabus', code, 'sources.json')))
    out = os.path.join(ROOT, 'out', 'syllabus', code)
    os.makedirs(out, exist_ok=True)
    rel = json.loads(gh('api', f'repos/{REPO}/releases/tags/{cfg["release"]}').stdout)   # REST only (no GraphQL here)
    for a in rel['assets']:
        with open(os.path.join(out, a['name']), 'wb') as f:
            subprocess.run(['gh', 'api', '-H', 'Accept: application/octet-stream',
                            f'repos/{REPO}/releases/assets/{a["id"]}'], stdout=f, check=True)
    print(out, sorted(os.listdir(out)))


if __name__ == '__main__':
    (get if '--get' in sys.argv else fetch)(sys.argv[1])
