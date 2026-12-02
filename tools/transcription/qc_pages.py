# qc_pages.py <SIGLUM> [--export]: checks of page transcriptions made for Vattel's early essays, and with --export the pages
# into texts/<text>/<SIGLUM>.json (nle-transcription/1). LOI47: the Dissertation (scans 87-110 = printed pp. 71-94), added to
# the pages of the Essai already in LOI47.json. AMU65: the Dialogue between the Prince and his Confidant (scans 30-58 =
# printed pp. 20-48). Scan numbers: LOI47 as in LOI47.json (the copy's PDF with one leaf before it); AMU65 the PDF pages.
#  - every scan has a file; printed page = scan - offset; the § markers run as expected, each once, in order;
#  - the catchword leads into the next page;
#  - agreement with the PDF's own OCR layer of the same page (words of six letters or more, long s and f as one letter,
#    u/v and i/j as one letter, accents and ligatures folded).
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import pymupdf as fitz
CFG = {
    'LOI47': dict(first=87, last=110, off=16, secs=list(range(1, 21)), text='vattel-loisir-1747'),
    'AMU65': dict(first=30, last=58, off=10, secs=[], text='vattel-amusemens-1765',
                  scan={'source': 'Google Books PDF of the BCU Lausanne copy', 'pages': 126,
                        'note': 'scan numbers are the PDF pages; printed page = scan - 10'}),
}
SIG = sys.argv[1]; C = CFG[SIG]
P = {}
for s in range(C['first'], C['last'] + 1):
    f = os.path.join(WORK, 'tr', SIG, 's%04d.json' % s)
    if not os.path.exists(f): print('missing scan', s); continue
    try: P[s] = json.load(open(f))
    except Exception as e: print('bad json', s, e)
def fold(t):
    t = re.sub(r'<[^>]+>', '', t).replace('æ', 'ae').replace('œ', 'oe').replace('Æ', 'ae').replace('ſ', 's')
    t = unicodedata.normalize('NFD', t.lower()); t = ''.join(c for c in t if not unicodedata.combining(c))
    return t.replace('s', 'f').replace('v', 'u').replace('j', 'i')
pdf = fitz.open(os.path.join(WORK, 'scans', 'pdf', SIG + '.pdf'))
secs, agr, low = [], [], []
for s, d in sorted(P.items()):
    if str(d.get('page', '')) != str(s - C['off']): print('page number', s, repr(d.get('page')), 'expected', s - C['off'])
    body = d.get('body', '')
    for m in re.finditer(r'<<§ ?([^>]*)>>', body): secs.append((int(re.sub(r'\D', '', m.group(1)) or 0), s))
    ws = set(re.findall(r'[a-z]{6,}', fold(body + ' ' + ' '.join(n.get('text', '') for n in d.get('notes', []) if isinstance(n, dict)))))
    o = re.sub(r'\s+', ' ', fold(pdf[s - 1].get_text()))
    if ws:
        a = sum(1 for w in ws if w in o) / len(ws); agr.append(a)
        if a < 0.6: low.append((s, round(a, 2)))
nums = [n for n, _ in secs]
if nums != C['secs']:
    print('§ sequence differs:', 'missing', sorted(set(C['secs']) - set(nums)), 'extra', [n for n in nums if nums.count(n) > 1 or n not in C['secs']])
elif nums: print('§ markers %d-%d, each once, in order' % (nums[0], nums[-1]))
for s in sorted(P):
    c = (P[s].get('catch') or '').strip()
    if c and s + 1 in P:
        first = re.sub(r'<<[^>]*>>|<[^>]+>', '', P[s + 1].get('body', ''))
        a, b = re.sub(r'[^a-z0-9]', '', fold(c)), re.sub(r'[^a-z0-9]', '', fold(first))
        if a and not b.startswith(a[:5]): print('catchword', s, repr(c), 'next begins', repr(first[:30]))
agr.sort()
print('%d pages; OCR agreement median %.2f, lowest %s; pages below 60%%: %s' % (len(P), agr[len(agr) // 2], [round(x, 2) for x in agr[:3]], low))
if '--export' in sys.argv:
    KEYS = ['scan', 'kind', 'page', 'head', 'body', 'notes', 'catch', 'catch_notes', 'sig', 'notes_scan']
    new = []
    for s, d in sorted(P.items()):
        p = {k: d.get(k, [] if k == 'notes' else '') for k in KEYS}; p['scan'] = s
        p['notes'] = [n if isinstance(n, dict) else {'mark': '', 'text': str(n)} for n in p['notes']]
        new.append(p)
    d = os.path.join(ROOT, 'texts', C['text']); os.makedirs(d, exist_ok=True); fn = os.path.join(d, SIG + '.json')
    if os.path.exists(fn):                     # keep the pages already there; replace those in this range
        out = json.load(open(fn)); keep = [p for p in out['pages'] if not C['first'] <= int(p['scan']) <= C['last']]
        out['pages'] = sorted(keep + new, key=lambda p: int(p['scan']))
    else:
        out = {'format': 'nle-transcription/1', 'text': C['text'], 'volume': SIG, 'scan': C['scan'], 'pages': new}
    with open(fn, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
    print('exported', len(new), 'pages to', os.path.relpath(fn, ROOT), '(%d in all)' % len(out['pages']))
