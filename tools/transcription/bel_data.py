# bel_data.py <VOL> <out data.json>: Bellarmine, from the page transcription (texts/<text id>/<VOL>.json; work/tr/<VOL> before
# export) to a working-edition data.json for tools/convert_bellarmine.py.
#   LAI20: De laicis sive saecularibus, the third book of the second general controversy (Disputationes de controversiis,
#          tom. II, Paris: Billaine 1620, coll. 505-556).
#   POT10: Tractatus de potestate summi pontificis in rebus temporalibus adversus Gulielmum Barclaium (Rome: Zannetti 1610).
#  - Units: each chapter is a division (I, II, ...); its units are the print's paragraphs, numbered from 1 in the chapter
#    ("XI.3"); a paragraph under 300 characters is joined to the next one (the last to the one before). POT10 also has Tit (the
#    title page), Imp (the imprimaturs), Praef (the preface), S1-S6 (the testimonies of the authors of Italy, France, Spain,
#    Germany, England and Scotland, and of the councils), Epil (the epilogue) and Ind (the index of chapters), with paragraph
#    units as the chapters have them (Tit, Imp and Ind are one unit each). Until 2026-12-30 the join of a short last paragraph
#    wrote over the paragraph before the one it joined: De laicis lost II.6 and XXI.17, the Tractatus XLI.3, and the unit
#    after each repeated the start of the text of the one before.
#  - Titles: a chapter's heading without "CAPVT n." or "Cap. n." (its italic title); the heading lines are not in the text.
#  - Left out: LAI20's book heading ("LIBER TERTIVS, DE LAICIS SIVE SAECVLARIBVS", the edition's title) and the colophon after
#    chapter XXII ("Finis secundae Controversiae generalis. Laus Deo Virginique Matri Mariae"); POT10's half-title, "FINIS." and
#    the errata list (scan 284), whose sixteen corrections are applied (ERRATA).
#  - LAI20's 34 marks of doubt ("[?]", most at the cut edge of a right-hand column) are supplied as Venice 1599 prints the place
#    (tools/transcription/bel_j25.py FIX, read by Claude Opus; 2026-12-30): a line-end hyphen, letters or a stop.
#  - POT10 divides two words at a page end without a hyphen, as the catchword shows ("conſan" / "guini-", p. 218; "Triden" /
#    "tinum,", p. 244; read on the images, 2026-12-31): they are joined as a line-end hyphen is (PAGEJOIN).
#  - Reading text: long s as s, line-end hyphens joined, italics kept, catchwords and direction lines dropped; tildes, e caudata,
#    "q;", accents, capitals and the paragraph sign ¶ (POT10's quotations of Barclay) as printed.
#  - Page breaks: LAI20 by the pair of columns of a page ("coll. 505-506"), POT10 by page, the front matter by its scan in
#    brackets. POT10's scans 184-185 repeat pp. 180-181 and are left out.
import sys, os, re, json, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
VOL, OUT = sys.argv[1], sys.argv[2]
CONF = {'LAI20': {'tid': 'bellarmine-de-laicis-1620', 'ia': 'bub_gb_ro9lq_bPMkEC', 'mark': 'coll.', 'scans': range(270, 296)},
        'POT10': {'tid': 'bellarmine-de-potestate-1610', 'ia': 'bub_gb_SAPwFvAuMVMC', 'mark': 'p.', 'scans': range(3, 285)}}[VOL]
TID = CONF['tid']
PB = '<span class="pb" data-pg="%s:%d"> ' + CONF['mark'] + ' %s </span>'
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
    t = re.sub(r' +([,.;:])', r'\1', t)
    return re.sub(r'([,;:])(?=(?:<i>)?[^\W\d_]|&)', r'\1 ', t)
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(s): return sum(ROM[c] * (-1 if i + 1 < len(s) and ROM[s[i + 1]] > ROM[c] else 1) for i, c in enumerate(s))
def roman(n):
    out = ''
    for v, r in ((50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += r; n -= v
    return out
# the errata of POT10 (scan 284): (page, as printed, as corrected); "Pag. 11. Lin. 22. Mediolanensis Meldensis" and so on
ERRATA = [('11', 'Mediolanenſis', 'Meldenſis'), ('11', 'Origene', 'origine'), ('17', '§ q.', '§ 9.'), ('38', 'ſpiritualem', 'ſpiritualem poteſtatem'),
          ('49', 'exhauthorare', 'exauctorare'), ('52', 'lib. 2.', 'lib. 12.'), ('55', 'incolumen', 'incolumem'), ('88', 'apponeremus', 'opponeremus'),
          ('106', 'in perſona', 'in percuſſione'), ('163', 'lineat', 'liceat'), ('170', 'ſex', 'ſed'), ('195', 'cornubus', 'cornibus'),
          ('220', 'parculari', 'particulari'), ('230', 'errant', 'errat'), ('239', 'coërceret', 'coërcerent'), ('263', 'publicatiane', 'publicatione')]
ERRLINE = {('11', 'Mediolanenſis'): 22, ('11', 'Origene'): 23, ('17', '§ q.'): 14, ('38', 'ſpiritualem'): 18, ('52', 'lib. 2.'): 17, ('170', 'ſex'): 10,
           ('230', 'errant'): 1, ('106', 'in perſona'): 15}
# misprinted page and column numbers: the page break gives the right number (the page file keeps the print's)
TRUE = {'LAI20': {281: '527-528'}, 'POT10': {188: '184', 266: '262'}}
# words divided at a page end without a hyphen (the catchword gives the rest): scan, the last word of the page
PAGEJOIN = {'POT10': {222: 'conſan', 248: 'Triden'}}.get(VOL, {})
def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    if os.path.exists(f): P = json.load(open(f))['pages']
    else: P = [json.load(open(WORK + '/tr/%s/s%04d.json' % (VOL, s))) for s in CONF['scans'] if os.path.exists(WORK + '/tr/%s/s%04d.json' % (VOL, s))]
    return sorted([p for p in P if p.get('kind') != 'other'], key=lambda p: int(p['scan']))
blocks = collections.OrderedDict(); titles = {}; problems = []; nerr = 0; nfix = 0
from bel_j25 import FIX   # the 34 marks of doubt of LAI20, supplied from Venice 1599 (2026-12-30)
def put(key, text, s, printed):
    x = blocks.setdefault(key, {'raw': [], 'pages': []})
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))
SENT = 0; key = None; mode = None; head = []
for p in pages():
    s = int(p['scan']); body = p.get('body', '')
    pg = (p.get('page') or '').strip()
    printed = TRUE.get(VOL, {}).get(s, pg).replace('-', '–') if pg else '[%d]' % s
    if VOL == 'POT10':
        for pa, a0, b0 in ERRATA:
            if pa != pg: continue
            L = body.split('\n'); want = ERRLINE.get((pa, a0))
            rx = (r'(?<!\w)' if a0[0].isalnum() else '') + re.escape(a0) + (r'(?!\w)' if a0[-1].isalnum() else '')
            hits = [i for i, ln in enumerate(L) if re.search(rx, ln)]
            if want and len(hits) > 1: hits = sorted(hits, key=lambda i: abs(i + 1 - want))[:1]
            if len(hits) == 1:
                L[hits[0]] = re.sub(rx, lambda m: b0, L[hits[0]], count=1); body = '\n'.join(L); nerr += 1
            else: problems.append('scan %d (p. %s): erratum %r found %d times' % (s, pa, a0, len(hits)))
    if s in PAGEJOIN:
        L = body.rstrip('\n').split('\n'); assert L[-1].rstrip().endswith(PAGEJOIN[s]), (s, L[-1])
        L[-1] = L[-1].rstrip() + '-'; body = '\n'.join(L)
    if VOL == 'LAI20':   # the marks of doubt at the cut edge, read in Venice 1599 (tools/transcription/bel_j25.py FIX, OPEN_PROBLEMS 23.3)
        L = body.split('\n')
        for fs, old, new, _ in FIX:
            if fs != s: continue
            hits = [i for i, ln in enumerate(L) if ln == old]
            assert len(hits) == 1, (s, old, len(hits))
            L[hits[0]] = new; nfix += 1
        body = '\n'.join(L)
    for ln in body.split('\n'):
        st = ln.strip()
        m = re.match(r'<<([A-Z]+)(?: (\d+))?>>$', st)
        if m:
            k, n = m.group(1), m.group(2)
            if k == 'TITULUS': key = 'Tit'; mode = 'TEXT'; titles['Tit'] = 'Titulus'
            elif k == 'IMPRIMATUR': key = 'Imp'; mode = 'TEXT'; titles['Imp'] = 'Imprimatur'
            elif k == 'HALFTITLE': key = None; mode = 'SKIP'
            elif k == 'PRAEFATIO': key = 'Praef'; mode = 'PH'
            elif k == 'SENT': SENT += 1; key = 'S%d' % SENT; mode = 'SH'; head = []
            elif k == 'CAP': key = roman(int(n)); mode = 'CH'; head = []
            elif k == 'H' and VOL == 'POT10' and s == 280: key = 'Epil'; mode = 'EH'
            elif k == 'INDEX': key = 'Ind'; mode = 'IH'; titles['Ind'] = 'Index capitum huius operis'
            elif k in ('FINIS', 'LIBER'): key = None; mode = 'SKIP'
            elif k == 'H': key = None; mode = 'SKIP'   # "Errata corrigenda" (scan 284)
            elif k == 'P':
                if mode == 'TEXT' and key in blocks: put(key, '\x01', s, printed)
            else: problems.append('scan %d: marker %s' % (s, st))
            continue
        if not st or mode == 'SKIP': continue
        if mode == 'PH':   # "PRAEFATIO."
            mode = 'TEXT'; titles['Praef'] = 'Praefatio'; continue
        if mode == 'EH':   # "EPILOGVS."
            mode = 'TEXT'; titles['Epil'] = 'Epilogus'; continue
        if mode == 'IH':   # "INDEX CAPITVM / HVIVS OPERIS."
            if re.fullmatch(r'(INDEX CAPITVM|HVIVS OPERIS\.)', st): continue
            mode = 'TEXT'
        if mode == 'SH':   # the italic heading of a testimony, to the line where its italics close after a full stop
            head.append(ln); h = '\n'.join(head)
            if (h.count('<i>') <= h.count('</i>') and re.sub(r'<[^>]+>', '', h).rstrip().endswith('.')) or len(head) > 3:
                titles[key] = h; mode = 'TEXT'
                if not h.lstrip().startswith('<i>'): problems.append('scan %d: heading of %s not in italics' % (s, key))
            continue
        if mode == 'CH':   # LAI20: "CAPVT IX." and the italic title; POT10: the title, to the line that ends "Cap. IX."
            if VOL == 'LAI20':
                if re.match(r'CAPVT\b', st): continue
                head.append(ln); h = '\n'.join(head)
                if h.count('<i>') <= h.count('</i>'): titles[key] = h; mode = 'TEXT'
                continue
            head.append(ln); h = '\n'.join(head)
            r = re.search(r'Cap(?:ut)?\s*\.?\s*([IVXL]+)\s*\.?\s*(</i>)?\s*$', re.sub(r'\s+', ' ', h))
            if r:
                if rom(r.group(1)) != rom(key): problems.append('scan %d: chapter %s printed %s' % (s, key, r.group(1)))
                titles[key] = re.sub(r'\s*(<i>)?Cap(?:ut)?\s*\.?\s*[IVXL]+\s*\.?\s*(</i>)?\s*$', r'\2', h.strip()); mode = 'TEXT'
            elif len(head) > 5: problems.append('scan %d: no end of the heading of %s' % (s, key)); titles[key] = h; mode = 'TEXT'
            continue
        if key is None: problems.append('scan %d: text outside a unit: %s' % (s, st[:40])); continue
        put(key, ln, s, printed)
# ---------- html ----------
def to_html(x):
    out = ''; pbs = []
    for r in x['raw']:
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
                rest = w.group(3).lstrip()
                if w.group(1) and not m.group(2): rest = '<i>' + rest
                out = out[:m.start(1) + 1] + w.group(2) + close + ('</i> \x00%d\x00 <i>' if ital else ' \x00%d\x00 ') % k + rest; continue
            out = out.rstrip() + ' \x00%d\x00 ' % k
        out += t if out.endswith(' ') or not out else ' ' + t
    out = flat_i(re.sub(r'[ \t\n]+', ' ', out).strip())
    out = re.sub(r'<i></i>', '', re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out))
    out = re.sub(r'^[\s\x01]+|[\s\x01]+$', '', re.sub(r'\s*\x01\s*', '\x01', out))
    return re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*\x01', '\x01' + r'\1', out)
def title(v): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', reading(v.strip()))).strip()
titles = {k: title(v) for k, v in titles.items()}
PBRX = re.compile(r'<span class="pb" data-pg="([^:]*):(\d+)"> \S+ ([^<]*?) </span>')
MIN = 300
def plain_len(h): return len(re.sub(r'<[^>]+>', '', h))
secs = []
for k, x in blocks.items():
    h = to_html(x); first = x['pages'][0]
    parts = [q for q in h.split('\x01') if q.strip()] if k not in ('Tit', 'Imp', 'Ind') else [h.replace('\x01', ' ')]
    merged = []
    for q in parts:
        if merged and plain_len(merged[-1]) < MIN: merged[-1] = merged[-1] + ' ' + q
        else: merged.append(q)
    if len(merged) > 1 and plain_len(merged[-1]) < MIN: last = merged.pop(); merged[-1] = merged[-1] + ' ' + last
    pos = 0; prev = dict(first)
    for n, q in enumerate(merged, 1):
        pbs = [(mm.group(1), int(mm.group(2)), mm.group(3)) for mm in PBRX.finditer(q)]
        lead = re.match(r'\s*(<span class="pb"[^>]*>[^<]*</span>)\s*', q)
        pg = [] if lead else [prev]
        pg += [{'vol': a, 'scan': b, 'printed': c} for a, b, c in pbs]
        if pbs: prev = pg[-1]
        uid = k if k in ('Tit', 'Imp', 'Ind') else '%s.%d' % (k, n)
        kind = {'Tit': 'title', 'Ind': 'contents'}.get(k, 'section')
        secs.append({'id': uid, 'book': k, 'chap': '0', 'para': '0' if uid == k else str(n), 'kind': kind, 'html': balance(q.strip()),
                     'pages': pg, 'notes': [], 'margin': '', 'citedBy': []})
LINK = 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % CONF['ia']
for x in secs:
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK.format(leaf=p['leaf'])
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup)
print('errata applied', nerr, 'doubts supplied', nfix, 'titles', len(titles))
if VOL == 'LAI20': assert nfix == len(FIX), nfix
L = sorted(plain_len(x['html']) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
print('problems:', len(problems)); [print(' ', m) for m in problems[:60]]
