# qc_pdp.py [--export]: checks of the page transcriptions of Burlamaqui, Principes du droit politique (Amsterdam 1751; MDZ
# bsb10040032 = PDP51T1, bsb10040033 = PDP51T2), and with --export the pages into
# texts/burlamaqui-droit-politique-1751/<SIGLUM>.json (nle-transcription/1).
#  - every canvas of the text has a file; printed page = canvas - offset (T1: 6, T2: 2);
#  - markers: each Part and chapter once; in each chapter the §§ run 1..n, each once, in order; n against the chapters of
#    the English (work/en/pdp_en.json);
#  - the catchword leads into the next page;
#  - agreement with MDZ's OCR of the same canvas (work/scans/ocr/<SIGLUM>/NNNN.txt; words of six letters or more, long s and
#    f as one letter, u/v and i/j as one letter, accents folded).
import sys, os, re, json, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
TID = 'burlamaqui-droit-politique-1751'
CFG = {'PDP51T1': dict(text=list(range(7, 310)), title=[1], off=6, bsb='bsb10040032'),
       'PDP51T2': dict(text=list(range(3, 223)), title=[1], off=2, bsb='bsb10040033')}
def fold(t):
    t = re.sub(r'<[^>]+>', '', t).replace('æ', 'ae').replace('œ', 'oe').replace('ſ', 's')
    t = unicodedata.normalize('NFD', t.lower()); t = ''.join(c for c in t if not unicodedata.combining(c))
    return t.replace('s', 'f').replace('v', 'u').replace('j', 'i')
EN = collections.Counter(k.rsplit('.', 1)[0] for k in json.load(open(os.path.join(WORK, 'en', 'pdp_en.json')))['units'])
ALL, seq = {}, []
for SIG, C in CFG.items():
    P = {}
    for s in C['title'] + C['text']:
        f = os.path.join(WORK, 'tr', SIG, 's%04d.json' % s)
        if not os.path.exists(f): print(SIG, 'missing canvas', s); continue
        try: P[s] = json.load(open(f))
        except Exception as e: print(SIG, 'bad json', s, e)
    ALL[SIG] = P; agr, low = [], []
    for s, d in sorted(P.items()):
        if s in C['text'] and str(d.get('page', '')).strip() not in (str(s - C['off']), ''):
            print(SIG, 'page number', s, repr(d.get('page')), 'expected', s - C['off'])
        body = d.get('body', '')
        for m in re.finditer(r'<<(PART|CHAP|§) (\d+)>>', body): seq.append((SIG, s, m.group(1), int(m.group(2))))
        ws = set(re.findall(r'[a-z]{6,}', fold(body)))
        of = os.path.join(WORK, 'scans', 'ocr', SIG, '%04d.txt' % s)
        if ws and os.path.exists(of):
            o = re.sub(r'\s+', ' ', fold(open(of).read()))
            a = sum(1 for w in ws if w in o) / len(ws); agr.append(a)
            if a < 0.6: low.append((s, round(a, 2)))
    for s in sorted(P):
        c = (P[s].get('catch') or '').strip()
        if c and s + 1 in P:
            first = re.sub(r'<<[^>]*>>|<[^>]+>', '', P[s + 1].get('body', ''))
            a, b = re.sub(r'[^a-z0-9]', '', fold(c)), re.sub(r'[^a-z0-9]', '', fold(first))
            if a and not b.startswith(a[:5]): print(SIG, 'catchword', s, repr(c), 'next begins', repr(first[:30]))
    agr.sort()
    print('%s: %d pages; OCR agreement median %.2f, lowest %s; below 60%%: %s' % (SIG, len(P), agr[len(agr) // 2], [round(x, 2) for x in agr[:3]], low))
# structure
part = chap = 0; got = collections.OrderedDict(); last = None; probs = []
for SIG, s, k, n in seq:
    if k == 'PART': part = n; chap = 0
    elif k == 'CHAP':
        chap = n; key = 'P%d.%s' % (part, chap)
        if key in got: probs.append(('chapter twice', key, SIG, s))
        got[key] = []; last = 0
    else:
        key = 'P%d.%s' % (part, chap)
        if n == last: continue                                   # a marker repeated at the top of a page
        if n == 1 and last > 2: chap = '%sbis' % chap; key = 'P%d.%s' % (part, chap); got[key] = []; last = 0   # a numbering restart
        if n != last + 1: probs.append(('§ order', key, last, n, SIG, s))
        got.setdefault(key, []).append(n); last = n
for key, v in got.items():
    if EN.get(key) and EN[key] != len(v): probs.append(('§§ against the English', key, len(v), EN[key]))
print(len(got), 'chapters,', sum(len(v) for v in got.values()), '§§; problems:', len(probs))
for p in probs: print('  ', p)
if '--export' in sys.argv:
    KEYS = ['scan', 'kind', 'page', 'head', 'body', 'notes', 'catch', 'sig', 'notes_scan']
    for SIG, P in ALL.items():
        pages = []
        for s, d in sorted(P.items()):
            p = {k: d.get(k, [] if k == 'notes' else '') for k in KEYS}; p['scan'] = s
            p['notes'] = [n if isinstance(n, dict) else {'mark': '', 'text': str(n)} for n in p['notes']]
            pages.append(p)
        out = {'format': 'nle-transcription/1', 'text': TID, 'volume': SIG,
               'scan': {'source': 'MDZ, Bayerische Staatsbibliothek, %s (IIIF canvases)' % CFG[SIG]['bsb'], 'pages': len(pages),
                        'note': 'scan numbers are the MDZ canvases; printed page = canvas - %d' % CFG[SIG]['off']},
               'pages': pages}
        d = os.path.join(ROOT, 'texts', TID); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, SIG + '.json'), 'w', encoding='utf-8') as f:
            json.dump(out, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
        print('exported', SIG, len(pages), 'pages')
