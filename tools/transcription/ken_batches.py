# ken_batches.py: writes work/djng_en/batches.json, the jobs of the transcription of Kennett's Pufendorf, 5th edition,
# London 1749 (siglum K49): the first reading (Claude Sonnet, TRANSCRIBE_PROMPT_KEN.md) and the second reading (Claude
# Opus, CHECK_PROMPT_KEN.md) of each batch. Pages are the kept leaves of work/djng_en/pages.json (one shot of each
# reshot opening), in page order; the pieces of each page are those of work/djng_en/img/K49/clips.json (ken_crop.py).
# Batches, 12 to 14 pages each, in the order of the book: K49-d01..d06 the front matter (title, dedication, Kennett's
# preface with Barrow's paragraph, the discourse's contents), Barbeyrac's prefatory discourse (pp. 1-75) and the
# advertisement; K49-t001..t073 the work. Not transcribed: the blank verso of the title (scan 2), the contents of the
# work (scans 89-100) and the two indexes (scans 1064-1091).
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK, ROOT
D = os.path.join(WORK, 'djng_en')
TP = os.path.join(ROOT, 'tools', 'transcription', 'TRANSCRIBE_PROMPT_KEN.md')
CP = os.path.join(ROOT, 'tools', 'transcription', 'CHECK_PROMPT_KEN.md')
VOL = 'K49'
IMG = os.path.join(D, 'img', VOL, 'p<NNNN>_<kk>.jpg')
OUT = os.path.join(D, 'tr', VOL, 's<NNNN>.json')
FRONT = ['title', 'dedication', 'preface', 'discourse-contents', 'advertisement']

pages = json.load(open(os.path.join(D, 'pages.json')))
clips = json.load(open(os.path.join(D, 'img', VOL, 'clips.json')))
kept = [r for r in pages if r['keep']]
npieces = {int(k): len(v['pieces']) for k, v in clips.items()}

def split(seq, size):
    n = max(1, len(seq) // size)                      # n batches of size or size+1 (the remainder spread from the front)
    q, r = divmod(len(seq), n)
    out, i = [], 0
    for b in range(n):
        k = q + (1 if b < r else 0); out.append(seq[i:i + k]); i += k
    return out

front = sorted([r for r in kept if r['part'] in FRONT and r['part'] != 'advertisement'], key=lambda r: r['scan'])
adv = [r for r in kept if r['part'] == 'advertisement']
disc = sorted([r for r in kept if r['part'] == 'discourse'], key=lambda r: int(r['page']))
text = sorted([r for r in kept if r['part'] == 'text'], key=lambda r: int(r['page']))
def span(g):
    ps = [r['page'] for r in g if r['part'] == 'discourse']
    w = (['front matter'] if g[0]['part'] in FRONT else []) + (['discourse pp. %s-%s' % (ps[0], ps[-1])] if ps else [])
    return ', '.join(w + (['advertisement'] if g[-1]['part'] == 'advertisement' else []))
groups = [('d%02d' % (i + 1), g, span(g)) for i, g in enumerate(split(front + disc + adv, 12))]
groups += [('t%03d' % (i + 1), g, 'work, pages %s-%s by count' % (g[0]['page'], g[-1]['page'])) for i, g in enumerate(split(text, 12))]

def listing(rs):
    return ', '.join('%d (%d pieces)' % (r['scan'], npieces[r['scan']]) for r in rs)

jobs = []
for b, rs, what in groups:
    missing = [r['scan'] for r in rs if r['scan'] not in npieces]
    if missing: sys.exit('no pieces for scans %s: run ken_crop.py' % missing)
    name = '%s-%s' % (VOL, b)
    jobs.append({
        'vol': VOL, 'batch': name,
        'task': 'Read %s and follow it. Your range: SIGLUM %s, scans %s.' % (TP, VOL, listing(rs)),
        'check': 'Read %s and follow it. Your batch: %s-check, SIGLUM %s, scans %s.' % (CP, name, VOL, listing(rs)),
        'img': IMG, 'out': OUT, 'checkOut': os.path.join(D, 'tr', VOL + '_check', name + '-check.json'),
        'skipTranscribe': False,
        'scans': [r['scan'] for r in rs], 'pages': len(rs), 'pieces': sum(npieces[r['scan']] for r in rs), 'what': what,
    })
json.dump({'jobs': jobs}, open(os.path.join(D, 'batches.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(jobs), 'jobs;', sum(j['pages'] for j in jobs), 'pages;', sum(j['pieces'] for j in jobs), 'pieces')
for j in jobs[:8] + jobs[-2:]: print(' ', j['batch'], j['pages'], j['pieces'], j['what'])
