# jbp46_data.py <out data.json>: Grotius, De iure belli ac pacis (Amsterdam: Blaeu 1646), from the page transcription
# (texts/grotius-de-jure-belli-1646/JBP46.json, the Naples copy, archive.org bub_gb_9GTcjhD3wRgC; work/tr/JBP46 before export)
# to a working-edition data.json for tools/convert_grotius_de_jure_belli_1646.py.
#  - Units: Ded (the dedication); Prol.0 (the heading) and Prol.<n> (§ n of the Prolegomena: the print numbers none; the 62 §§
#    of the English of 1738 are placed in the Latin by PROL, the words each § begins with); I.0.0 (a book's heading); I.<c>.0 (a
#    chapter's heading and title); I.<c>.<n> (§ n of the chapter, as the chapter's summary numbers it: the marker <<§ n>> gives
#    the § a numeral stands for, as "VIII." for XVII on p. 54; SPLITS places the two §§ the summary lists and the text does not
#    number, II.13 § IV and III.23 § XII, the text numbering III.23 §§ VI-XI as VII-XII).
#  - The chapter's summary (<<SUMMARIUM>>): item n becomes the margin of § n.
#  - Notes of a unit: Grotius's annotations (mark "*"), each on the § its marginal reference ("§. XVI") names; an annotation without
#    one goes to the § that holds its lemma (from the § of the annotation before it on), else with the annotation before it; the
#    Prolegomena's annotations go to the § that holds their lemma. Then the
#    marginal citations of the text (mark "marg."), in order.
#  - Reading text: as tools/transcription/off73_data.py (long s as s, hyphens joined, italics kept, catchwords dropped); a Greek word
#    divided at a line end before a letter with tonos or a letter not read is joined too (greek_join).
import sys, os, re, json, glob, collections, unicodedata, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'grotius-de-jure-belli-1646'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
ROMB = {1: 'I', 2: 'II', 3: 'III'}
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(s): return sum(ROM[c] * (-1 if i + 1 < len(s) and ROM[s[i + 1]] > ROM[c] else 1) for i, c in enumerate(s))
import importlib.util
_spec = importlib.util.spec_from_file_location('o73', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'off73_data.py'))
def _helpers():
    # esc, reading and balance as off73_data.py defines them, without running that script
    src = open(_spec.origin).read(); ns = {'re': re, 'html': __import__('html')}
    for name in ('esc', 'reading', 'balance'):
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return ns['esc'], ns['reading'], ns['balance']
esc, reading, balance = _helpers()
GJOIN = re.compile(r'([\u0370-\u03ff\u1f00-\u1fff])- (?=[\u0370-\u03ff\u1f00-\u1fff]|\[\?\])')
def greek_join(t):
    """A Greek word divided at a line end that reading() leaves divided: before a letter with tonos (U+0386-03CE), which it does not
    count as lower case, or before a letter not read ("[?]"). Prol.46, note: \"ἀδι- [?]ευστον\" (J15)."""
    return GJOIN.sub(r'\1', t)
def fold(s):
    s = re.sub(r'\[[^\]]*\]', ' ', re.sub(r'<[^>]+>', '', s.replace('ſ', 's'))).lower()
    s = s.replace('j', 'i').replace('w', 'uu').replace('v', 'u')
    s = ''.join(unicodedata.normalize('NFD', c)[0] for c in s)
    return re.sub(r'[^a-zα-ω]+', ' ', s.replace('æ', 'ae').replace('œ', 'oe')).strip()
PAGEFIX = {320: 286, 401: 367, 465: 422}   # misprinted page numbers: pp. 286, 367, 422 print "236", "467", "412"
def pages():
    """The pages in the order of the book. The Naples scan holds some leaves twice (repeat_of: left out) and puts pp. 465-481
    out of order (scans 517-546); from scan 33 (p. 1) the pages are taken in the order of their printed numbers."""
    f = os.path.join(ROOT, 'texts', TID, 'JBP46.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/JBP46/s*.json'))]
    P = [p for p in sorted(P, key=lambda p: int(p['scan'])) if not p.get('repeat_of')]
    keys, last = [], 0
    for p in P:
        s = int(p['scan']); pg = (p.get('page') or '').strip()
        if s < 33: keys.append((0, s, 0)); continue
        n = PAGEFIX.get(s) or (int(pg) if pg.isdigit() else last + 0.5); last = n; keys.append((1, n, s))
    return [p for k, p in sorted(zip(keys, P), key=lambda x: x[0])]
PROL = [   # § n of the Prolegomena: (n, scan, the words before it on its line, the words it begins with)
    (1, 15, '', 'IVs civile ſive'), (2, 15, 'interſit humani generis. ', 'Vere enim Cicero'),
    (3, 15, '', 'Atque eo magis neceſſaria'), (4, 15, 's leges ut cogitem ?</i> ', 'In Chri-'),
    (5, 16, '', 'Cum vero fruſtra de'), (6, 16, 'lens. ', 'Verum quod hic dicit'),
    (7, 16, 'umtum concedi non debet. ', 'Nam & cæterarum'), (8, 16, 'naturæ congruentia. ', 'Hæc vero, quam'),
    (9, 16, 'æ inter homines meritum. ', 'Ab hac juris ſignificatione'), (10, 17, 'icet, eſſe intelligitur. ', 'At-'),
    (11, 17, '', 'Et hæc quidem quæ jam'), (12, 17, 'mus. ', 'Et hæc jam alia juris'),
    (13, 17, 'robabiliter dici poteſt. ', 'Accedit quod illa quoque'), (14, 17, '', 'Sed & hiſtoria ſacra,'),
    (15, 17, 'fas eſſe. ', 'Inter homines quaſi'), (16, 17, 'neris obſequium debetur. ', 'Deinde'),
    (17, 18, 'tas erat conſtituiſſent. ', 'Quod ergo dicitur non'), (18, 18, 'are ſolent, aut debent. ', 'Sed ſicut'),
    (19, 18, 'facere omnino debuiſſet. ', 'Male autem à Car-'), (20, 18, 'à natura noſtra nos duci ', 'ſentimus. Quare nec'),
    (21, 19, '', 'Neque tamen quamvis'), (22, 19, 'xemplis hiſtoriæ docent. ', 'Quod vero multi quam'),
    (23, 19, 'tur. ', 'Sed ut ne repetam'), (24, 19, 'mul à jure receſſum eſt. ', 'Si'),
    (25, 19, 'hil curant. ', 'Is ipſe quem nominavimus'), (26, 19, 'minaret. ', 'Tantum vero abeſt ut'),
    (27, 20, 'judicia exerceri ſolent. ', 'Sileant ergo leges inter'), (28, 20, 'in hoſtem nefas. ', 'Quantam vim habeat in'),
    (29, 20, ' fas, fidem vilia putat. ', 'Ego cum ob eas, quas'), (30, 20, 'a ſcelera emiſſo furore. ', 'Cujus'),
    (31, 20, 'mnia crederentur licere. ', 'Simul & juriſpruden-'), (32, 21, '', 'Quod ſi qui veræ'),
    (33, 21, 'pus confici. ', 'Nos certe quam viam'), (34, 21, 'e nobiliſſimam continet. ', 'Primo enim libro præfati'),
    (35, 21, 'dum fuit. ', 'Liber ſecundus, cum omnes'), (36, 21, 'tura, late exſequitur. ', 'Tertius liber primum'),
    (37, 21, 'tiones. ', 'Eo autem majus viſum'), (38, 21, 'ſſaliis capita fecerunt. ', 'Vidi & ſpe-'),
    (39, 21, 'erent atque confunderent.', 'Quod his omnibus maxi-'), (40, 22, 'attigit quidem. ', 'Nos ne quid tale'),
    (41, 22, 'ium, dicta approbantis. ', 'Vſus ſum etiam ad'), (42, 22, 'ate libera ortum habeat. ', 'Itaque hæc duo'),
    (43, 23, 'quid jam & ſupra diximus.', 'Inter philoſophos merito'), (44, 23, 'nam tradere diſciplinam. ', 'Inter cætera, ut hoc'),
    (45, 23, '', 'Non rectè autem univerſaliter'), (46, 23, 'o juſtitiæ proprium eſt. ', 'Vt redeam unde'),
    (47, 24, 'os veri ſtudio indulſit. ', 'Hiſtoriæ duplicem habent uſum'), (48, 24, 'probetur. ', 'Poetarum & oratorum'),
    (49, 24, 'ti accedat. ', 'Librorum, quos à Deo'), (50, 24, 'hriſtianorum ſcriptores. ', 'Ad percipien-'),
    (51, 24, 'os habuerunt percognita. ', 'Novo fe-'), (52, 24, 'ua non carituri mercede. ', 'Synodici canones qui recti'),
    (53, 25, 'tatem adulterare potuit. ', 'Qui'), (54, 25, 'animi. ', 'Iuris Romani ſcientiam profitentium'),
    (55, 25, ' ergo ut diſcernerentur, ', 'laboravimus.Se-'), (56, 25, 'teſtimonium perhibent. ', 'Tertii ordinis magiſtri'),
    (57, 26, ' ſuppeditabunt materiam. ', 'In toto opere'), (58, 26, 'diſtinguerem. ', 'Temperavi me ab his'),
    (59, 26, 'apertius diſtinguerem. ', 'Injuriam mihi faciet'), (60, 26, ' facto abduxiſſe animum. ', 'Dicendi genus quod at-'),
    (61, 26, 'extendere. ', 'Scriptorum veterum ipſa verba'), (62, 26, 'ui Græca non didicerunt. ', 'Quam vero ego in'),
]
SPLITS = {   # §§ the chapter's summary lists but the text does not number: (book, chap): [(n, scan, words before, words it begins with)]
    (2, 13): [(4, 277, 'ſtringitur. ', 'Ex his quæ diximus')],      # § IV: no numeral in the text
    (3, 23): [(12, 676, 'qui legem dedit. ', 'Vitam pactus non')],  # § XII: the text numbers VI-XI as VII-XII
}
MARK = re.compile(r'<<(DEDICATIO|PROLEGOMENA|P|LIBER|CAPUT|SUMMARIUM|§|ANNOTATA|NOTA)(?: (\d+))?>>$')
secs, titles, summ, misprint, problems = [], {}, {}, [], []
cur = None; mode = None; book = chap = 0; prol = 0; note = None; notes_of = []   # notes_of: the annotations of the chapter being read
def new(uid, kind, para=0, **kw):
    x = dict({'id': uid, 'div': ROMB.get(book, uid.split('.')[0]), 'book': book, 'chap': chap, 'para': para, 'kind': kind, 'raw': [], 'pages': [], 'margins': [], 'anns': []}, **kw)
    secs.append(x); return x
def put(x, text, vol, s, printed):
    if not x['pages'] or (x['pages'][-1]['vol'], x['pages'][-1]['scan']) != (vol, s):
        if x['raw']: x['raw'].append(('pb', vol, s, printed))
        x['pages'].append({'vol': vol, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, vol, s)
    else: x['raw'].append(('t', text, vol, s))
def close_notes():
    """Give the annotations of the chapter (or of the Prolegomena) to their units."""
    global notes_of
    units = [x for x in secs if x['kind'] == 'section' and x['book'] == notes_of[0][0] and x['chap'] == notes_of[0][1]] if notes_of else []
    last = None
    for (b, c), n in notes_of[1:] if notes_of else []:
        lemma = fold(reading(n['text'].split(']')[0])).split()[:4]; lem = ' '.join(lemma)
        if n.get('ref'):
            k = rom(n['ref']); k = k - 1 if (b, c) == (3, 23) and 7 <= k <= 12 else k   # the annotations cite the text's numerals
            t = [x for x in units if x['para'] == k]
            if not t: problems.append('%s.%d: annotation names § %d, which is not there: %s' % (ROMB.get(b, 'Prol'), c, k, lem)); t = [last] if last else []
        else:   # no § reference: the § that holds the lemma, from the last one on (in the Prolegomena always so)
            t = []
            for w in (4, 3, 2):   # the lemma's first words, fewer where the reading differs
                l2 = ' '.join(lemma[:w])
                t = [x for x in units if l2 and l2 in fold(reading('\n'.join(r[1] for r in x['raw'] if r[0] == 't'))) and (last is None or x['para'] >= last['para'])]
                if t: break
            if not t:   # the lemma's longer words close to words of the § ("Hebrai" for "Hebræi"); of three or more, one may differ
                long = [w for w in lemma if len(w) >= 4]
                close = lambda w, ws: any(difflib.SequenceMatcher(None, w, v).ratio() >= 0.8 for v in ws)
                t = [x for x in units if long and (last is None or x['para'] >= last['para'])
                     and sum(close(w, set(fold(reading('\n'.join(r[1] for r in x['raw'] if r[0] == 't'))).split())) for w in long) >= len(long) - (len(long) >= 3)]
            if not t and b == 0: problems.append('Prolegomena: lemma not found: %s' % lem)
            if not t: t = [last] if last else []
        if not t: problems.append('%s.%d: annotation with no §: %s' % (ROMB.get(b, 'Prol'), c, lem)); continue
        last = t[0]; last['anns'].append(n)
    notes_of = []
VOL = 'JBP46'
for p in pages():
    if p.get('kind') in ('blank', 'title', 'other') and not re.search(r'<<\w', p.get('body', '')): continue
    s = int(p['scan']); printed = (p.get('page') or '').strip(); body = p.get('body', '')
    lines = body.rstrip().split('\n'); norm = lambda x: re.sub(r'<[^>]+>|\s', '', x).replace('ſ', 's')
    if len(lines) > 1 and p.get('catch') and norm(lines[-1]) == norm(p['catch']): lines = lines[:-1]
    at_line = {}   # body line (1-based) -> (unit, annotation) the line belongs to
    for i, ln in enumerate(lines, 1):
        m = MARK.match(ln.strip())
        if m:
            kind, n = m.group(1), int(m.group(2)) if m.group(2) else None
            if kind == 'DEDICATIO': mode = 'DED'; cur = new('Ded', 'front', div='Ded')
            elif kind == 'PROLEGOMENA': mode = 'PROL'; book = chap = 0; cur = new('Prol.0', 'heading', div='Prol')
            elif kind == 'P' and mode == 'PROL': pass   # the print's paragraphs; the units are the §§ of PROL
            elif kind == 'LIBER':
                if notes_of: close_notes()
                mode = 'TEXT'; book = n; chap = 0; cur = new('%s.0.0' % ROMB[book], 'heading')
            elif kind == 'CAPUT':
                if notes_of: close_notes()
                mode = 'TEXT'; chap = n; cur = new('%s.%d.0' % (ROMB[book], chap), 'heading')
            elif kind == 'SUMMARIUM': mode = 'SUM'; summ[(book, chap)] = []
            elif kind == '§':
                mode = 'TEXT'
                cnt = sum(1 for x in secs if x['kind'] == 'section' and x['book'] == book and x['chap'] == chap) + 1
                if cur and cur['kind'] == 'section' and cur['book'] == book and cur['chap'] == chap and n == cur['printed'] and not any(l.strip() for l in lines[:i - 1]):
                    pass   # the § repeated at the top of a page
                else:
                    pr = [x['para'] for x in secs if x['kind'] == 'section' and x['book'] == book and x['chap'] == chap]
                    if n != (pr[-1] if pr else 0) + 1: misprint.append('%s.%d: § %d follows § %d (scan %d, p. %s)' % (ROMB[book], chap, n, pr[-1] if pr else 0, s, printed))
                    cur = new('%s.%d.%d' % (ROMB[book], chap, n), 'section', n, printed=n)
            elif kind == 'ANNOTATA':
                if notes_of: close_notes()
                mode = 'ANN'; notes_of = [(book, chap)]; note = None
            elif kind == 'NOTA':
                if mode != 'ANN': problems.append('scan %d: NOTA outside the annotations' % s); mode = 'ANN'; notes_of = notes_of or [(book, chap)]
                note = {'text': '', 'ref': None}; notes_of.append(((book, chap), note))
            at_line[i] = (cur, note if mode == 'ANN' else None); continue
        if mode == 'SUM': summ[(book, chap)].append(ln); at_line[i] = (cur, None); continue
        if mode == 'ANN':
            if note is not None: note['text'] += ('\n' if note['text'] else '') + ln
            at_line[i] = (cur, note); continue
        if cur is None: continue
        if mode == 'TEXT' and cur is not None and cur['kind'] == 'section':
            for n, sc, ctx, w in SPLITS.get((book, chap), []):
                if sc == s and n > cur['para'] and ctx + w in ln:
                    j = ln.index(ctx + w) + len(ctx)
                    if ln[:j].strip(): put(cur, ln[:j].rstrip(), VOL, s, printed)
                    cur = new('%s.%d.%d' % (ROMB[book], chap, n), 'section', n, printed=None); ln = ln[j:]
        if mode == 'PROL':
            for n, sc, ctx, w in PROL:
                if sc == s and n > prol and ctx + w in ln:
                    j = ln.index(ctx + w) + len(ctx)
                    if ln[:j].strip(): put(cur, ln[:j].rstrip(), VOL, s, printed)
                    prol = n; cur = new('Prol.%d' % n, 'section', n, div='Prol', unnumbered=True); ln = ln[j:]
        put(cur, ln, VOL, s, printed); at_line[i] = (cur, None)
    for mg in p.get('margin', []):
        k = mg.get('line') or 1; t = mg.get('text', '').strip()
        u, n = at_line.get(k) or at_line.get(max([j for j in at_line if j <= k] or [0])) or (cur, None)
        r = re.match(r'§\.?\s*([IVXLC]+)\.?$', t.replace(' ', ''))
        if n is not None and r and not n['ref']: n['ref'] = r.group(1); continue
        if n is not None and r: problems.append('scan %d: second § reference on one annotation: %s' % (s, t)); continue
        if u is not None and t: u['margins'].append(t)
if notes_of: close_notes()
# summaries: item n is the margin of § n
for (b, c), ls in summ.items():
    items = re.split(r'\n(?=(?:<i>)?[IVXLC]+\.?(?:\s|<i>))', '\n'.join(ls))
    items = [x for x in items if re.match(r'(?:<i>)?[IVXLC]+\.?(?:\s|<i>)', x)]
    units = {x['para']: x for x in secs if x['kind'] == 'section' and x['book'] == b and x['chap'] == c}
    for it in items:
        k = rom(re.match(r'(?:<i>)?([IVXLC]+)', it).group(1)); txt = re.sub(r'^(?:<i>)?[IVXLC]+\.?\s*', '', it)
        t = re.sub(r'<[^>]+>', '', reading(txt)).strip()
        if k in units: units[k]['summary'] = t
        else: problems.append('%s.%d: summary item %d has no §' % (ROMB[b], c, k))
    if len(items) != len(units): problems.append('%s.%d: %d summary items, %d §§' % (ROMB[b], c, len(items), len(units)))
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
problems += ['Prol.%d: its start (%r) not found on scan %d' % (n, w, sc) for n, sc, ctx, w in PROL if 'Prol.%d' % n not in ids]
problems += ['%s.%d.%d: its start (%r) not found on scan %d' % (ROMB[b], c, n, w, sc) for (b, c), v in SPLITS.items() for n, sc, ctx, w in v if '%s.%d.%d' % (ROMB[b], c, n) not in ids]
for x in secs:
    out = ''; pbs = []
    for r in x.pop('raw'):
        if r[0] == 'pb':
            pbs.append(PB % (r[1], r[2], r[3] or '[%s]' % r[2]))
            if re.search(r'(\w)-\s*(</i>)?\s*$', out): x['_hold'] = len(pbs) - 1
            else: out = out.rstrip() + ' \x00%d\x00 ' % (len(pbs) - 1)
            continue
        t = balance(esc(greek_join(reading(r[1]))))
        if '_hold' in x:
            k = x.pop('_hold'); m = re.search(r'(\w)-\s*(</i>)?\s*$', out)
            w = re.match(r'(<i>)?([\wàâçéèêëîïôûùüæœ̃]+)(.*)', t.lstrip(), re.S)
            if w and w.group(2)[:1].islower():
                ital = bool(m.group(2) and w.group(1))
                out = out[:m.start(1) + 1] + w.group(2) + ('</i> \x00%d\x00 <i>' if ital else ' \x00%d\x00 ') % k + w.group(3).lstrip(); continue
            out = out.rstrip() + ' \x00%d\x00 ' % k
        out += t if out.endswith(' ') or not out else ' ' + t
    out = re.sub(r'\s+', ' ', out).strip()
    x['html'] = re.sub(r'<i></i>', '', re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out))
    x['notes'] = [{'mark': '*', 'html': balance(esc(greek_join(reading(n['text'])))).strip()} for n in x.pop('anns')]
    x['notes'] += [{'mark': 'marg.', 'html': esc(reading(t)).strip()} for t in x.pop('margins')]
    if x['kind'] == 'heading':
        plain = re.sub(r'<[^>]+>', '', re.sub(r'<span class="pb"[^>]*>.*?</span>', '', x['html'])).strip()
        titles[x['div'] if not x['chap'] else '%s.%d' % (x['div'], x['chap'])] = plain
LINK = 'https://archive.org/details/bub_gb_9GTcjhD3wRgC/page/n{leaf}/mode/1up'
for x in secs:
    x['book'] = x.pop('div'); x['chap'] = str(x['chap']); x['para'] = str(x['para']); x['margin'] = x.pop('summary', ''); x['citedBy'] = []
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK.format(leaf=p['leaf'])
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'misprints': misprint, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['kind'] for x in secs)), 'chapters', len([x for x in secs if x['kind'] == 'heading' and x['chap'] != '0']),
      'annotations', sum(1 for x in secs for n in x['notes'] if n['mark'] == '*'), 'margins', sum(1 for x in secs for n in x['notes'] if n['mark'] == 'marg.'),
      'duplicates', dup[:10])
print('misprinted § numbers:', len(misprint)); [print(' ', m) for m in misprint]
print('problems:', len(problems)); [print(' ', m) for m in problems[:60]]
