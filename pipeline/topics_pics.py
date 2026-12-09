#!/usr/bin/env python3
"""Topics track: pictures of each question (from the original PDF) and mark-scheme text, for tagging and review.

    python3 pipeline/topics_pics.py 0625 2024-MJ/41 ...
      -> out/topics/<code>/pics/<qid>.jpg   (every segment of the question, stacked; 100 dpi)
      -> out/topics/<code>/ms/<session>_<paper>.txt   (pdftotext -layout of the mark scheme)
PDFs must be local first: python3 pipeline/raw_store.py fetch <code>/<session>/<paper> ...
Read-only on bank/ and raw/.
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import topics_extract as tx  # noqa: E402

ROOT = tx.ROOT
DPI = 100


def crop(pdf, page, bbox, tmp):
    s = DPI / 72
    x0, y0, x1, y1 = bbox
    out = os.path.join(tmp, f'p{page}_{int(y0)}')
    subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-r', str(DPI), '-x', str(int(x0 * s)),
                    '-y', str(int(y0 * s)), '-W', str(int((x1 - x0) * s) + 1), '-H', str(int((y1 - y0) * s) + 1),
                    '-singlefile', '-png', pdf, out], check=True)
    return Image.open(out + '.png').convert('L')


def allsegs(node):
    yield from node.get('segments', []) or []
    for p in node.get('parts', []) or []:
        yield from allsegs(p)


def run(code, sel):
    sess, paper = sel.split('/')
    raw = os.path.join(ROOT, 'raw', code, sess)
    qp, ms = os.path.join(raw, f'qp_{paper}.pdf'), os.path.join(raw, f'ms_{paper}.pdf')
    pics = os.path.join(ROOT, 'out', 'topics', code, 'pics')
    os.makedirs(pics, exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'out', 'topics', code, 'ms'), exist_ok=True)
    if os.path.exists(ms):
        subprocess.run(['pdftotext', '-layout', ms, os.path.join(ROOT, 'out', 'topics', code, 'ms',
                                                                  f'{sess}_{paper}.txt')], check=True)
    n = 0
    with tempfile.TemporaryDirectory() as tmp:
        for q in tx.questions(code, sel):
            segs = sorted({(s['page'], tuple(s['bbox'])) for s in allsegs(q) if s.get('bbox')}, key=lambda x: (x[0], x[1][1]))
            ims = [crop(qp, pg, bb, tmp) for pg, bb in segs]
            if not ims:
                continue
            w = max(i.width for i in ims)
            canvas = Image.new('L', (w, sum(i.height for i in ims) + 6 * (len(ims) - 1)), 255)
            y = 0
            for i in ims:
                canvas.paste(i, (0, y))
                y += i.height + 6
            canvas.save(os.path.join(pics, q['id'] + '.jpg'), quality=70)
            n += 1
    return n


if __name__ == '__main__':
    code = sys.argv[1]
    for sel in sys.argv[2:]:
        print(sel, run(code, sel), 'pictures')
