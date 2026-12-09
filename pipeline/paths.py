"""Where everything lives. Every script finds files through here.

bank/
  index.json                                   one line per question (id, path, type, marks, topic...)
  cambridge-igcse/                             board-exam
    0625-physics/                              syllabus-subject
      2025-MJ/                                 year-session (FM = Feb/Mar, MJ = May/Jun, ON = Oct/Nov)
        p41/                                   paper + variant
          paper.json
          q01/
            0625_2025MJ_41_q01.json            the question: structure, text, marks, layout, links
            question/0625_2025MJ_41_q01_a-ii_s1.svg     exact printed pieces (with answer space)
            figures/0625_2025MJ_41_q01_fig1-1.svg       diagrams/tables on their own
            markscheme/0625_2025MJ_41_q01_a-ii_ms1.svg  mark-scheme rows
raw/<syllabus>/<year>-<session>/{qp,ms}_<pv>.pdf          the original PDFs

Cloudinary public id = question_bank/ + the path inside bank/ without '.svg', so the cloud folders
mirror the repo:  question_bank/cambridge-igcse/0625-physics/2025-MJ/p41/q01/question/0625_2025MJ_41_q01_a-ii_s1
review/approvals/<paper id>.json  papers Claude has checked; only these go to MongoDB (docs/DAILY_CHECK.md)
"""
import glob, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BANK = os.path.join(ROOT, 'bank')
STORE = os.path.join(ROOT, 'store')          # the finished data set: question JSON + figures (pipeline/store.py)
STORE_CHECKS = os.path.join(ROOT, 'review', 'store')      # per paper: units whose rebuild differs from the page
BOARD = {'CAIE': 'cambridge', 'IB': 'ib'}
KINDS = ('question', 'figures', 'markscheme')
CLOUD_ROOT = 'question_bank'                 # top Cloudinary folder
APPROVALS = os.path.join(ROOT, 'review', 'approvals')      # one <paper id>.json per approved paper
CHECKS = os.path.join(ROOT, 'review', 'checks')            # automatic check result per paper (pipeline/checks.py)
CLAUDE_CHECKS = os.path.join(ROOT, 'review', 'claude')     # Claude's visual check per paper
BATCHES = os.path.join(ROOT, 'review', 'batches')          # one file per upload batch
ROUNDS = os.path.join(ROOT, 'review', 'rounds')            # review rounds shown to Dhruv
PUBLISHED = os.path.join(ROOT, 'review', 'published.json')  # what the last MongoDB sync put online
PIPELINE_VERSION = '2.1'     # bump when the cutting/linking/editable rules change; stamped on every question


def paper_dir(meta):
    import subjects
    group = subjects.board_exam(meta['syllabus'])           # cambridge-igcse / cambridge-as-a-level (ALEVEL_PLAN 4, A1)
    subject = f"{meta['syllabus']}-{meta['subject'].lower().replace(' ', '-')}"
    return os.path.join(BANK, group, subject, f"{meta['year']}-{meta['session']}", f"p{meta['paper_code'].split('/')[1]}")


def store_dir(pid):
    """'0625_2024MJ_12' -> store/cambridge-igcse/0625-physics/2024-MJ/p12 (same tree as bank/)."""
    syl, ses, pv = pid.split('_')[:3]
    hits = glob.glob(os.path.join(BANK, '*', f'{syl}-*', f'{ses[:4]}-{ses[4:]}', f'p{pv}'))
    if not hits:
        raise FileNotFoundError(pid)
    return os.path.join(STORE, os.path.relpath(hits[0], BANK))


def split_id(qid):
    """'0625_2025MJ_41_q01' -> ('0625', '2025', 'MJ', '41', 'q01')"""
    syl, ses, pv, q = qid.split('_')[:4]
    return syl, ses[:4], ses[4:], pv, q


def question_dir(qid):
    syl, year, session, pv, q = split_id(qid)
    hits = glob.glob(os.path.join(BANK, '*', f'{syl}-*', f'{year}-{session}', f'p{pv}', q))
    if not hits:
        raise FileNotFoundError(qid)
    return hits[0]


def question_file(qid):
    qid = '_'.join(qid.split('_')[:4])
    return os.path.join(question_dir(qid), f'{qid}.json')


def question_files():
    return sorted(glob.glob(os.path.join(BANK, '*', '*', '*', 'p*', 'q*', '*.json')))


def paper_files():
    return sorted(glob.glob(os.path.join(BANK, '*', '*', '*', 'p*', 'paper.json')))


def paper_json(pid):
    """The bank paper.json of a paper id; files another process is rewriting at that moment are skipped (408)."""
    import json as _j
    for p in paper_files():
        try:
            if paper_id(_j.load(open(p))) == pid:
                return p
        except Exception:
            continue
    raise FileNotFoundError(pid)


def svg_files():
    return sorted(glob.glob(os.path.join(BANK, '**', '*.svg'), recursive=True))


def raw_pdfs(qid):
    syl, year, session, pv, _ = split_id(qid)
    d = os.path.join(ROOT, 'raw', syl, f'{year}-{session}')
    return os.path.join(d, f'qp_{pv}.pdf'), os.path.join(d, f'ms_{pv}.pdf')


def public_id(path):
    return CLOUD_ROOT + '/' + os.path.relpath(path, BANK).replace('\\', '/')[:-4]


def paper_id(meta):
    return f"{meta['syllabus']}_{meta['year']}{meta['session']}_{meta['paper_code'].split('/')[1]}"


def approvals():
    import json
    return {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(os.path.join(APPROVALS, '*.json')))}


def save_approvals(a):
    """Write exactly the given approvals: one file per paper, files of unapproved papers removed."""
    import json
    os.makedirs(APPROVALS, exist_ok=True)
    for f in glob.glob(os.path.join(APPROVALS, '*.json')):
        if os.path.basename(f)[:-5] not in a:
            os.remove(f)
    for pid, v in a.items():
        f = os.path.join(APPROVALS, pid + '.json')
        old = json.load(open(f)) if os.path.exists(f) else None
        if old != v:
            with open(f, 'w') as fh:
                json.dump(v, fh, indent=1)
