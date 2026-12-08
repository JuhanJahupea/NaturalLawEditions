# jbp46_data.py <out data.json>: Grotius, De iure belli ac pacis (Amsterdam: Blaeu 1646), from the page transcription
# (texts/grotius-de-jure-belli-1646/JBP46.json, the Naples copy, archive.org bub_gb_9GTcjhD3wRgC; work/tr/JBP46 before export)
# to a working-edition data.json for tools/convert_grotius_de_jure_belli_1646.py.
#  - Units: Ded (the dedication); Prol.0 (the heading) and Prol.<n> (§ n of the Prolegomena: the print numbers none; the 62 §§
#    of the English of 1738 are placed in the Latin by PROL, the words each § begins with); I.0.0 (a book's heading); I.<c>.0 (a
#    chapter's heading and title); I.<c>.<n> (§ n of the chapter, n as the print numbers it: II.13 has no § IV and III.23 no
#    § VI, where the print gives no number; misprinted numerals, as "VIII." for XVII on p. 54, are read as the § they stand for).
#  - The chapter's summary (<<SUMMARIUM>>): item n becomes the margin of § n.
#  - Notes of a unit: Grotius's annotations (mark "*"), each on the § its marginal reference ("§. XVI") names; an annotation without
#    one goes with the annotation before it; the Prolegomena's annotations go to the paragraph that holds their lemma. Then the
#    marginal citations of the text (mark "m"), in order.
#  - Reading text: as tools/transcription/off73_data.py (long s as s, hyphens joined, italics kept, catchwords dropped).
import sys, os, re, json, glob, collections, unicodedata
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
def fold(s):
    s = re.sub(r'<[^>]+>|\[[^\]]*\]', ' ', s.replace('ſ', 's')).lower()
    s = ''.join(unicodedata.normalize('NFD', c)[0] for c in s)
    return re.sub(r'[^a-zα-ω]+', ' ', s.replace('æ', 'ae').replace('œ', 'oe')).strip()
PAGEFIX = {401: 367}   # misprinted page numbers: p. 367 prints "467"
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
            k = rom(n['ref']); t = [x for x in units if x['para'] == k]
            if not t: problems.append('%s.%d: annotation names § %d, which is not there: %s' % (ROMB.get(b, 'Prol'), c, k, lem)); t = [last] if last else []
        elif b == 0:
            t = []
            for w in (4, 3, 2):   # the lemma's first words, fewer where the reading differs
                l2 = ' '.join(lemma[:w])
                t = [x for x in units if l2 and l2 in fold(reading('\n'.join(r[1] for r in x['raw'] if r[0] == 't'))) and (last is None or x['para'] >= last['para'])]
                if t: break
            if not t: problems.append('Prolegomena: lemma not found: %s' % lem); t = [last] if last else []
        else: t = [last] if last else []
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
            elif kind == 'P' and mode == 'PROL': prol += 1; cur = new('Prol.%d' % prol, 'section', prol, div='Prol', unnumbered=True)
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
                    if n != cnt: misprint.append('%s.%d: § %d follows %d §§ (scan %d, p. %s)' % (ROMB[book], chap, n, cnt - 1, s, printed))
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
    items = re.split(r'\n(?=(?:<i>)?[IVXLC]+\.\s)', '\n'.join(ls))
    items = [x for x in items if re.match(r'(?:<i>)?[IVXLC]+\.', x)]
    units = {x['para']: x for x in secs if x['kind'] == 'section' and x['book'] == b and x['chap'] == c}
    for it in items:
        k = rom(re.match(r'(?:<i>)?([IVXLC]+)\.', it).group(1)); txt = re.sub(r'^(?:<i>)?[IVXLC]+\.\s*', '', it)
        t = re.sub(r'<[^>]+>', '', reading(txt)).strip()
        if k in units: units[k]['summary'] = t
        else: problems.append('%s.%d: summary item %d has no §' % (ROMB[b], c, k))
    if len(items) != len(units): problems.append('%s.%d: %d summary items, %d §§' % (ROMB[b], c, len(items), len(units)))
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
for x in secs:
    out = ''; pbs = []
    for r in x.pop('raw'):
        if r[0] == 'pb':
            pbs.append(PB % (r[1], r[2], r[3] or '[%s]' % r[2]))
            if re.search(r'(\w)-\s*(</i>)?\s*$', out): x['_hold'] = len(pbs) - 1
            else: out = out.rstrip() + ' \x00%d\x00 ' % (len(pbs) - 1)
            continue
        t = balance(esc(reading(r[1])))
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
    x['notes'] = [{'mark': '*', 'html': balance(esc(reading(n['text']))).strip()} for n in x.pop('anns')]
    x['notes'] += [{'mark': 'm', 'html': esc(reading(t)).strip()} for t in x.pop('margins')]
    if x['kind'] == 'heading':
        plain = re.sub(r'<[^>]+>', '', re.sub(r'<span class="pb"[^>]*>.*?</span>', '', x['html'])).strip()
        titles[x['div'] if not x['chap'] else '%s.%d' % (x['div'], x['chap'])] = plain
LINK = 'https://archive.org/details/bub_gb_9GTcjhD3wRgC/page/n{leaf}/mode/1up'
for x in secs:
    x['book'] = x.pop('div'); x['chap'] = str(x['chap']); x['para'] = str(x['para']); x['margin'] = x.pop('summary', ''); x['citedBy'] = []
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK.format(leaf=p['leaf'])
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'misprints': misprint, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['kind'] for x in secs)), 'chapters', len([x for x in secs if x['kind'] == 'heading' and x['chap'] != '0']),
      'annotations', sum(1 for x in secs for n in x['notes'] if n['mark'] == '*'), 'margins', sum(1 for x in secs for n in x['notes'] if n['mark'] == 'm'),
      'duplicates', dup[:10])
print('misprinted § numbers:', len(misprint)); [print(' ', m) for m in misprint]
print('problems:', len(problems)); [print(' ', m) for m in problems[:60]]
