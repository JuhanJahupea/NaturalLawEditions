# sid_pref.py: the title page and the preface of Sidney's Discourses (London 1698), which the Online Library of Liberty text does not
# hold, are read whole against the page images (film leaves 0, 2, 3) by two readers (Claude Sonnet and Claude Opus, PREF_PROMPT_SID.md).
# Usage: python3 -I tools/transcription/sid_pref.py   -> work/sidney/pref/in.txt, the page thirds in work/sidney/pref/img/, jobs_pref.json
import json, os, subprocess, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D = os.path.join(WORK, 'sidney', 'pref'); IMG = os.path.join(D, 'img'); LV = os.path.join(WORK, 'sidney', 'qc', 'leaves')
for d in (D, IMG, os.path.join(D, 'out'), LV): os.makedirs(d, exist_ok=True)
IA = 'bim_early-english-books-1641-1700_discourses-concerning-go_sidney-algernon_1698'
T = json.load(open(os.path.join(ROOT, 'editions', 'sidney-discourses-1698', 'text.json')))['units']


def marked(u):
    """The unit's text with italics as *...*, paragraph starts as ' / ' and page breaks as [p. N]."""
    t = u['text']; ev = []
    for a, b in u.get('i', []): ev += [(a, 0, '*'), (b, 3, '*')]   # at one place: the closing mark, the page or paragraph, the opening mark
    for p in u.get('para', []): ev.append((p, 1, ' / '))
    for pb in u.get('pb', []): ev.append((pb[0], 2, ' [p. %s] ' % pb[3]))
    for pos, _, s in sorted(ev, key=lambda e: (-e[0], e[1])): t = t[:pos] + s + t[pos:]
    return t


L = ['# The title page and the preface of the 1698 print', '']
imgs = []
for lf, name in ((0, 'title page'), (2, 'preface, first page'), (3, 'preface, second page')):
    f = os.path.join(LV, 'n%d.jpg' % lf)
    if not os.path.exists(f):
        subprocess.run(['curl', '-sL', '--fail', '-o', f, 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (IA, lf)], check=True)
    im = Image.open(f).convert('RGB'); W, H = im.size
    for k, (y0, y1) in enumerate(((0, 0.4), (0.3, 0.7), (0.6, 1.0))):
        g = os.path.join(IMG, 'n%d%s.jpg' % (lf, 'abc'[k])); im.crop((0, int(H * y0), W, int(H * y1))).save(g, quality=88)
        L.append('image (%s, %s third): %s' % (name, ('top', 'middle', 'bottom')[k], g)); imgs.append(g)
L.append('')
for u in T:
    if u['div'] in ('Tit', 'Pref'):
        L += ['## %s' % u['id'], marked(u), '']
fin = os.path.join(D, 'in.txt'); open(fin, 'w').write('\n'.join(L))
jobs = [{'task': 'Sidney 1698: read the title page and the preface against the page images (%s)' % m, 'model': m, 'batch': 'pref_' + k,
         'items': 7, 'images': len(imgs), 'in': fin, 'out': os.path.join(D, 'out', 'pref_%s.json' % k),
         'prompt': 'Read %s/tools/transcription/PREF_PROMPT_SID.md and follow it. Input: %s. Output: %s.' % (ROOT, fin, os.path.join(D, 'out', 'pref_%s.json' % k))}
        for k, m in (('s', 'Claude Sonnet'), ('o', 'Claude Opus'))]
json.dump(jobs, open(os.path.join(D, 'jobs_pref.json'), 'w'), ensure_ascii=False, indent=1)
print(fin, len(imgs), 'images')
