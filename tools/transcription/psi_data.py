# psi_data.py <out data.json>: Pufendorf (Severinus de Monzambano), De statu imperii Germanici ("Veronae, apud Franciscum Giulium"
# 1667; Staatsbibliothek zu Berlin PPN575569220; siglum PSI67), from the page transcription (texts/pufendorf-de-statu-imperii-1667/
# PSI67.json; work/pufendorf_statu/tr/PSI67 before export) to a working-edition data.json for
# tools/convert_pufendorf_de_statu_imperii_1667.py.
#  - Units: Tit (the title page); Ep (the letter to Laelius, "Epistola"); Index (the Index capitum); I.1 ... VIII.10 (the §§ of the
#    eight chapters, by the printed numbers). The book's title on p. 1 and the chapter headings go to the titles.
#  - Reading text: long s as s, line-end hyphens joined, a space after a comma, semicolon, colon or stop before a word, no space before a
#    comma, stop, colon, semicolon, question or exclamation mark; accents, e caudata (ę), tildes, "q;", "ij", V for U in capitals and italics as
#    printed; misprints kept. Running heads, catchwords and signatures left out; "FINIS." at the end of VIII.10 left out.
#  - SETTLE: the marks of doubt the readers left ([?], [word?]), settled on the image (2026-12-22); the reason with each. The
#    German translation of 1667 (DTA pufendorf_bericht_1667) and the Verona 1668 reprint were read where the image left a doubt.
#  - Page numbers as printed (p. 162 is printed "168": "168 [162]"); the front matter has none (its scan in brackets). Page links
#    go to the SBB viewer (PHYSID = the image number).
import sys, os, re, json, glob, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'pufendorf-de-statu-imperii-1667'
VOL = 'PSI67'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
def _helpers(fn, names):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read(); ns = {'re': re, 'html': html}
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
esc, _reading, balance = _helpers('off73_data.py', ('esc', 'reading', 'balance'))
flat_i, = _helpers('car24_data.py', ('flat_i',))
def reading(t):
    t = re.sub(r'(\w+)-\n<i>', r'<i>\1-\n', t); t = re.sub(r'-</i>\n(\w+)', r'-\n\1</i>', t)
    t = flat_i(_reading(t))
    t = re.sub(r' +([,.:;?!])', r'\1', t)   # the print sets a space before many commas
    t = re.sub(r'([,;:])(?=(?:<i>)?[A-Za-zæœÆŒ&])', r'\1 ', t)
    t = re.sub(r'([.?!])(?=(?:<i>)?[A-Za-zæœÆŒ])', r'\1 ', t)   # the print often sets no space after a stop
    t = re.sub(r'([.?!]</i>)(?=[A-Za-zæœÆŒ])', r'\1 ', t)
    return re.sub(r'(\))(?=[A-Za-zæœÆŒ])', r'\1 ', re.sub(r'([,;:])\(', r'\1 (', t))

SETTLE = [   # (scan, line as transcribed, line as settled, reason)
    (15, 'mines in[?]atiabile ſcribendi cacoë-', 'mines inſatiabile ſcribendi cacoë-', 'the long s did not print; the gap is there'),
    (52, 'in ordinem redigere,aut Romanos alió[?]ve', 'in ordinem redigere,aut Romanos alióſve', 'one letter did not print ("aliosve")'),
    (61, 'bat facere.Poſtea [paulatim?] tenuiores,quos', 'bat facere.Poſtea paulatim tenuiores,quos', 'a blot over the i'),
    (94, 'ſed etiam per pacta de [mutua?] ſucceſſione,', 'ſed etiam per pacta de mutua ſucceſſione,', 'a blot over the t; the strokes fit'),
    (99, 'Vvorma[?]ienſibus renunciavit iuri Epiſco-', 'Vvormatienſibus renunciavit iuri Epiſco-', 'a blot over the t'),
    (124, '[prætextui?] ſumi tralatitium eſt. Genuina', 'prætextui ſumi tralatitium eſt. Genuina', 'the r is faint'),
    (130, 'tem in Ordines affectare ; aut ſi tal[?]quid', 'tem in Ordines affectare ; aut ſi tale quid', 'a blot over the e; the 1668 reprint reads "tale quid"'),
    (153, 'ſpeculum juris Saxoni[?], & Suevici, ut &', 'ſpeculum juris Saxoni, & Suevici, ut &', 'the print has "Saxoni," (for Saxonici; the 1668 reprint "Saxonici")'),
    (157, 'bus provocabatur tum ad Miſſos Regi[?]s,', 'bus provocabatur tum ad Miſſos Regios,', 'a blot over the o'),
    (157, 'qu certis temporibus Provincias circu[?]-', 'qu certis temporibus Provincias circum-', 'a blot over the m; "qu" as printed'),
    (157, 'Rex, aut Comes Palatinus, cujus etia[?]', 'Rex, aut Comes Palatinus, cujus etiam', 'the m is faint; the 1668 reprint "etiam"'),
    (159, '[Principes?] cauſarum cognitionem ſuſce-', 'Principes cauſarum cognitionem ſuſce-', 'a blot over the p'),
    (191, 'tem, ſed ſalva ſua [liberalitate?], ſuiſque ju-', 'tem, ſed ſalva ſua liberalitate, ſuiſque ju-', 'a blot over two letters with an ascender in it (checked again by the main session): "liberalitate". The 1668 reprint reads "libertate", the German of 1667 "Freyheit", Bohun "Liberties": probably a misprint, kept'),
    (255, 'ptum novitioru[?] eſſe: nec tibi fas fuerit,', 'ptum novitiorum eſſe: nec tibi fas fuerit,', 'a blot over the m'),
    (257, 'nia quod queratur. [Quin?] longe anguſtior', 'nia quod queratur. Quin longe anguſtior', 'the u is faint'),
]
PRINTED = {192: '168 [162]'}   # a misprinted page number
PARAS = {(26, 'Vides jam, FRATRVM')}   # the one indented paragraph inside a unit (the letter's last paragraph); the §§ have none
LINK = 'https://digital.staatsbibliothek-berlin.de/werkansicht/?PPN=PPN575569220&PHYSID=PHYS_{leaf}'

def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/pufendorf_statu/tr/%s/s*.json' % VOL))]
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

key = None; mode = None; chap = 0; head = []
for p in pages():
    s = int(p['scan']); body = p.get('body', '')
    if s < 7: continue
    for sc, old, new, why in SETTLE:
        if sc == s:
            assert body.count(old) == 1, (s, old); body = body.replace(old, new); settled += 1
    printed = PRINTED.get(s) or (p.get('page') or '').strip() or '[%d]' % s
    if s == 7: key = 'Tit'; mode = 'TEXT'
    lines = body.split('\n')
    for i, ln in enumerate(lines, 1):
        st = ln.strip()
        m = re.match(r'<<([A-Z§]+)(?: (\d+))?>>$', st)
        if m:
            k = m.group(1)
            if k == 'EPISTOLA': key = 'Ep'; mode = 'EH'; head = []
            elif k == 'INDEX': key = 'Index'; mode = 'IH'; head = []
            elif k == 'TEXTUS': key = None; mode = 'WORK'; head = []
            elif k == 'CAPUT':
                chap = int(m.group(2)); mode = 'CH'; head = []; key = None
                if chap != len([t for t in titles if t in ROM]) + 1: problems.append('scan %d: CAPUT %d out of order' % (s, chap))
            elif k == '§':
                n = int(m.group(2)); key = '%s.%d' % (ROM[chap - 1], n); mode = 'TEXT'
                nxt = lines[i].strip() if i < len(lines) else ''
                r = re.match(r'§\s*\.?\s*(\d+)\s*\.?', nxt)
                if not r: problems.append('scan %d: § %d opens without its number: %s' % (s, n, nxt[:30]))
                elif int(r.group(1)) != n: problems.append('scan %d: § %d printed %s' % (s, n, r.group(0)))
            continue
        if not st: continue
        if mode == 'EH':   # the letter's heading, to "S. P. D."
            head.append(st)
            if 'S. P. D.' in st: titles['Ep'] = '\n'.join(head); mode = 'TEXT'
            continue
        if mode == 'IH':   # "INDEX CAPITVM." and "CAP. Pag."
            head.append(st)
            if st.startswith('CAP.'): titles['Index'] = '\n'.join(head); mode = 'TEXT'
            continue
        if mode == 'WORK': head.append(st); titles['Work'] = '\n'.join(head); continue
        if mode == 'CH': head.append(st); titles[ROM[chap - 1]] = '\n'.join(head); continue
        if key is None: problems.append('scan %d line %d: text outside a unit: %s' % (s, i, st[:40])); continue
        if key == 'VIII.10' and st == '<i>FINIS.</i>': continue
        # the Index: each entry ("I.", "II." ... "VIII.") a paragraph
        put(key, ln, s, printed, para=(key == 'Index' and bool(re.match(r'[IVX]+\.\s', st))) or (s, st) in PARAS)

def to_html(x):
    out = ''; pbs = []
    for r in x['raw']:
        if r[0] == 'para': out = out.rstrip() + ' \x01 '; continue
        if r[0] == 'pb':
            pbs.append(PB % (r[1], r[2], r[3]))
            if re.search(r'(\w)-\s*(</i>)?\s*$', out): x['_hold'] = len(pbs) - 1
            else: out = out.rstrip() + ' \x00%d\x00 ' % (len(pbs) - 1)
            continue
        t = balance(esc(reading(r[1])))
        if '_hold' in x:
            k = x.pop('_hold'); m = re.search(r'(\w)-\s*(</i>)?\s*$', out)
            w = re.match(r'(<i>)?([\w\u0300-\u036f]+)(.*)', t.lstrip(), re.S)
            if w and w.group(2)[:1].islower():
                ital = bool(m.group(2) and w.group(1))
                close = '</i>' if m.group(2) and not w.group(1) else ''
                rest = w.group(3).lstrip(); word = w.group(2)
                pm = re.match(r'([.,;:?!)]+)\s*', rest)   # a stop after the word goes before the page break
                if pm and not ital: word += pm.group(1); rest = rest[pm.end():]
                if w.group(1) and not m.group(2): rest = '<i>' + rest
                out = out[:m.start(1) + 1] + word + close + ('</i> \x00%d\x00 <i>' if ital else ' \x00%d\x00 ') % k + rest; continue
            out = out.rstrip() + ' \x00%d\x00 ' % k
        out += t if out.endswith(' ') or not out else ' ' + t
    out = flat_i(re.sub(r'[ \t\n]+', ' ', out).strip())
    out = re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out)
    out = re.sub(r'\s*\x01\s*', ' <span class="para"></span>', out)
    return re.sub(r'<i></i>', '', out)
def title(v): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', reading(v.strip()))).strip()
titles = {k: title(v) for k, v in titles.items()}
secs = []
for k, x in blocks.items():
    h = to_html(x).strip()
    div, n = (k.split('.') + ['0'])[:2]
    kind = {'Tit': 'title', 'Index': 'contents', 'Ep': 'front'}.get(k, 'section')
    for pg in x['pages']: pg['leaf'] = '%04d' % pg['scan']; pg['z'] = LINK.format(leaf=pg['leaf'])
    secs.append({'id': k, 'book': div, 'chap': div if div in ROM else '0', 'para': n, 'kind': kind, 'html': h, 'pages': x['pages'],
                 'notes': [], 'margin': '', 'citedBy': []})
titles['Tit'] = 'Titulus'
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'problems': problems, 'link': LINK,
           'settled': [{'scan': a, 'was': b, 'now': c, 'reason': d} for a, b, c, d in SETTLE]},
          open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup, 'settled', settled, 'of', len(SETTLE))
print('titles', {k: v[:60] for k, v in titles.items()})
L = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
left = sum(len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]<]+\?\]', x['html'])) for x in secs); print('marks of doubt left', left)
print('problems:', len(problems)); [print(' ', m) for m in problems]
