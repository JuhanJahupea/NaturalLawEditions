# psi06_data.py [out.json]: the editio posthuma of Pufendorf, De statu imperii Germanici (Berlin: Rüdiger, 1706; siglum PSI06;
# archive.org bub_gb_AksQ4N0BfhYC), from the page transcription (texts/pufendorf-de-statu-imperii-1706/PSI06.json;
# work/pufendorf_statu/psi06/tr/PSI06 before export) to its reading text by unit, for psi06_collate.py.
# Default out: work/pufendorf_statu/psi06/data.json.
#  - Units: Tit (title page); Ded (Rüdiger's dedication to Marquard Ludwig von Prinz); Praef (Gundling's preface); Lect (the
#    unsigned preface "Lectori benevolo salutem", pp. [3]-5); Mez (Mézeray's letter, pp. 6-8); I.1 ... VIII.4 (the §§ by the printed
#    numbers; chapter I § 1 has no printed number). Book title and chapter headings go to the titles.
#  - Reading text by the rules of psi_data.py (the 1667 edition): long s as s, line-end hyphens joined, no space before a comma,
#    stop, colon, semicolon, question or exclamation mark and one after; accents, "q;", V for U, misprints as printed. Running
#    heads, catchwords and signatures left out; "FINIS." left out. <<P>> starts a paragraph.
#  - SETTLE: marks of doubt and readings the readers left open, settled on the images of this copy and of the Naples copy
#    (archive.org bub_gb_isCqvsZmPLkC), with the reason for each.
#  - Page numbers as printed; unnumbered front pages as "[scan N]". Page links go to the archive.org page of the leaf.
import sys, os, re, json, glob, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import nle
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WORK, 'pufendorf_statu', 'psi06', 'data.json')
TID = 'pufendorf-de-statu-imperii-1706'
VOL = 'PSI06'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
LINK = 'https://archive.org/details/bub_gb_AksQ4N0BfhYC/page/n{leaf}/mode/1up'
FRONT = {'DEDICATIO': 'Ded', 'PRAEFATIO': 'Praef', 'LECTORI': 'Lect', 'MEZERAI': 'Mez'}


def _helpers(fn, names, ns):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read()
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
NS = {'re': re, 'html': html, 'PB': PB, 'VOL': VOL}
esc, _reading, balance = _helpers('off73_data.py', ('esc', 'reading', 'balance'), NS)
flat_i, = _helpers('car24_data.py', ('flat_i',), NS)
NS['_reading'] = _reading
reading, to_html, title = _helpers('psi_data.py', ('reading', 'to_html', 'title'), NS)

SETTLE = [   # (scan, line as transcribed, line as settled, reason)
    (49, '[tanquam?] primarius civis, & ſacerdotum', 'tanquam primarius civis, & ſacerdotum',
     'the first letters are lost in the Florence copy; the Naples copy prints "tanquam"'),
    (113, 'nis Romauorum ditioni quondam ſub-', 'nis Romanorum ditioni quondam ſub-',
     'the n is broken at the top in both copies; not a turned u'),
]


def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/pufendorf_statu/psi06/tr/%s/s*.json' % VOL))]
    return sorted(P, key=lambda p: int(p['scan']))


blocks = collections.OrderedDict(); titles = {}; problems = []; settled = 0
def put(key, text, s, printed, para=False):
    x = blocks.setdefault(key, {'raw': [], 'pages': []})
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if para and x['raw']: x['raw'].append(('para',))
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))


key = None; mode = None; chap = 0; head = []; para = False
for p in pages():
    s = int(p['scan']); body = p.get('body', '')
    if p.get('kind') == 'blank': continue
    for sc, old, new, why in SETTLE:
        if sc == s:
            assert body.count(old) == 1, (s, old); body = body.replace(old, new); settled += 1
    printed = (p.get('page') or '').strip() or ('[1]' if s == 4 else '[scan %d]' % s)
    if s == 4: key = 'Tit'; mode = 'TEXT'
    lines = body.split('\n')
    for i, ln in enumerate(lines, 1):
        st = ln.strip()
        m = re.match(r'<<([A-Z§]+)(?: (\d+))?>>$', st)
        if m:
            k = m.group(1)
            if k in FRONT: key = FRONT[k]; mode = 'FH'; head = []
            elif k == 'P': para = True
            elif k == 'TEXTUS': key = None; mode = 'WORK'; head = []
            elif k == 'CAPUT':
                chap = int(m.group(2)); mode = 'CH'; head = []; key = None
                if chap != len([t for t in titles if t in ROM]) + 1: problems.append('scan %d: CAPUT %d out of order' % (s, chap))
            elif k == '§':
                n = int(m.group(2)); key = '%s.%d' % (ROM[chap - 1], n); mode = 'TEXT'; para = False
                nxt = lines[i].strip() if i < len(lines) else ''
                r = re.match(r'§\s*\.?\s*(\d+)\s*\.?', nxt)
                if not r:
                    if (chap, n) != (1, 1): problems.append('scan %d: § %d opens without its number: %s' % (s, n, nxt[:30]))
                elif int(r.group(1)) != n: problems.append('scan %d: § %d printed %s' % (s, n, r.group(0)))
            else: problems.append('scan %d: unknown marker %s' % (s, st))
            continue
        if not st: continue
        if mode == 'FH':   # a front part's heading, to its first <<P>>
            if para: mode = 'TEXT'
            else: head.append(st); titles[key] = '\n'.join(head); continue
        if mode == 'WORK': head.append(st); titles['Work'] = '\n'.join(head); continue
        if mode == 'CH': head.append(st); titles[ROM[chap - 1]] = '\n'.join(head); continue
        if key is None: problems.append('scan %d line %d: text outside a unit: %s' % (s, i, st[:40])); continue
        if key == 'VIII.4' and st == '<i>FINIS.</i>': continue
        put(key, ln, s, printed, para=para); para = False

titles = {k: title(v) for k, v in titles.items()}
PBX = nle.PageBreak(PB.replace('%s:%d', '{vol}:{scan}').replace('p. %s', 'p. {printed}'))
secs = []
for k, x in blocks.items():
    h = to_html(x).strip()
    P = nle.Parse(h, PBX); text = ''.join(c[0] for c in P.chars)
    pbs = [[o, e[2], e[3]] for o in sorted(P.at) for e in P.at[o] if e[0] == 'pb']
    paras = [o for o in sorted(P.at) for e in P.at[o] if e[0] == 'para']
    ital = [[a, b] for a, b, _ in nle.runs([c[1] for c in P.chars])]
    for pg in x['pages']: pg['leaf'] = pg['scan']; pg['url'] = LINK.format(leaf=pg['scan'])
    secs.append({'id': k, 'html': h, 'text': text, 'i': ital, 'pb': pbs, 'para': paras, 'pages': x['pages']})
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
json.dump({'format': 'psi06-data/1', 'volume': VOL, 'text': TID, 'sections': secs, 'titles': titles, 'problems': problems, 'link': LINK,
           'settled': [{'scan': a, 'was': b, 'now': c, 'reason': d} for a, b, c, d in SETTLE]},
          open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['id'].split('.')[0] for x in secs)), 'duplicates', dup, 'settled', settled, 'of', len(SETTLE))
print('titles', {k: v[:70] for k, v in titles.items()})
L = sorted(len(x['text']) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1], 'total', sum(L))
left = sum(len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]<]+\?\]', x['text'])) for x in secs); print('marks of doubt left', left)
print('problems:', len(problems)); [print(' ', m) for m in problems]
