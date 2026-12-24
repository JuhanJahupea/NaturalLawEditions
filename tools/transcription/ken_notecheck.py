# ken_notecheck.py: the note calls of Kennett's Pufendorf (1749) that ken_data.py could not pair (provenance/english_kennett.json,
# "unplaced" and "callsWithoutNote"), for a reading of the page images. Writes work/djng_en/notecheck/in.txt (per page: the
# transcription of the body with its calls, the notes, the questions), the images img/s<scan>_1.jpg and _2.jpg (the type area of the
# page in two halves, from work/djng_en/raw/K49/n<leaf>.jpg, leaf = scan - 1, scale 0.85) and the reader's job (jobs.json).
# Prompt: tools/transcription/KEN_NOTES_PROMPT.md; output work/djng_en/notecheck/out.json. The fixes the reading gives go into
# ken_data.py (NOTEFIX). Run with python3 -I.
import json, os, re, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ken_common import W, EDDIR
OUT = os.path.join(W, 'notecheck')
PROMPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'KEN_NOTES_PROMPT.md')
K = json.load(open(os.path.join(EDDIR, 'provenance', 'english_kennett.json')))
C = json.load(open(os.path.join(W, 'img', 'K49', 'clips.json')))
GROUP = {629: 630}   # two facing pages whose calls and notes may cross: one item (the questions of both)
os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)
probs = {}
for n, x in enumerate(K['unplaced'], 1):
    probs.setdefault(x['scan'], []).append(('N%d' % n, '%s "%s" (mark as transcribed: %s) has no call of that mark in the transcribed body. '
                                            'Where is its call printed, and with what mark?' % ('The author\'s note (above the rule)' if x['by'] == 'Pufendorf' else 'Barbeyrac\'s note (below the rule)', x['start'], x['mark'])))
left = {}
for x in K['callsWithoutNote']: left.setdefault(x['scan'], []).append(x['mark'])
for n, (scan, marks) in enumerate(sorted(left.items()), 1):
    p = json.load(open(os.path.join(W, 'tr', 'K49c', 's%04d.json' % scan)))
    calls = re.findall(r'\[\^([^\]]{1,4})\]', p.get('body', ''))
    nm = [str(x.get('mark')) for x in (p.get('notes') or []) + (p.get('bnotes') or [])]
    desc = '; '.join('the body has %d call(s) "%s" and the page %d note(s) "%s"' % (calls.count(m), m, nm.count(m), m) for m in sorted(set(marks)))
    probs.setdefault(scan, []).append(('C%d' % n, 'Calls left without a note: %s (%s). For each call of these marks in the body: what mark does '
                                       'the print show there, and which note answers it (or none)?' % (', '.join('"%s"' % m for m in marks), desc)))
def crops(scan):
    a = C[str(scan)]['area']; x0, x1, y0, y1 = a[0], a[1], a[2], a[3]
    im = Image.open(os.path.join(W, 'raw', 'K49', 'n%d.jpg' % (scan - 1))).convert('L')
    mid = (y0 + y1) // 2; out = []
    for i, (t, b) in enumerate(((y0 - 20, mid + 40), (mid - 40, y1 + 20)), 1):
        c = im.crop((max(0, x0 - 20), max(0, t), min(im.width, x1 + 20), min(im.height, b)))
        c = c.resize((int(c.width * 0.85), int(c.height * 0.85)), Image.LANCZOS)
        fn = os.path.join(OUT, 'img', 's%04d_%d.jpg' % (scan, i)); c.save(fn, quality=88); out.append(fn)
    return out
txt = []; nimg = 0
items = {}
for scan in probs: items.setdefault(GROUP.get(scan, scan), []).append(scan)
for key in sorted(items):
    pages = sorted(set(items[key] + [key])); scan = key
    block = ['=' * 70, 'PAGE ITEM scan %d' % scan]
    for s in pages:
        p = json.load(open(os.path.join(W, 'tr', 'K49c', 's%04d.json' % s)))
        ims = crops(s); nimg += len(ims)
        block.append('--- scan %d, printed page %s. Images: %s (top half), %s (bottom half)' % (s, p.get('page'), ims[0], ims[1]))
        block.append('BODY as transcribed (calls written [^mark]):')
        block.append(p.get('body', ''))
        block.append('NOTES above the rule (the author\'s references, lettered):')
        for nt in p.get('notes') or []: block.append('  [%s] %s' % (nt.get('mark'), re.sub(r'\s+', ' ', nt.get('text', ''))[:160]))
        block.append('NOTES below the rule (Barbeyrac\'s, numbered; "cont" = continued from the page before):')
        for nt in p.get('bnotes') or []: block.append('  [%s] %s' % (nt.get('mark'), re.sub(r'\s+', ' ', nt.get('text', ''))[:160]))
    block.append('QUESTIONS:')
    for s in pages:
        for qid, q in probs.get(s, []): block.append('  %s-%d (scan %d): %s' % (qid, s, s, q))
    txt.append('\n'.join(block))
open(os.path.join(OUT, 'in.txt'), 'w').write('\n\n'.join(txt) + '\n')
json.dump({'reader': 'Claude Opus', 'jobs': [{'task': 'KN01', 'pages': sorted(probs), 'images': nimg,
           'prompt': 'Read %s and follow it. Input %s, output %s.' % (PROMPT, os.path.join(OUT, 'in.txt'), os.path.join(OUT, 'out.json'))}]},
          open(os.path.join(OUT, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
print(len(probs), 'pages', sum(len(v) for v in probs.values()), 'questions', nimg, 'images ->', os.path.join(OUT, 'jobs.json'))
