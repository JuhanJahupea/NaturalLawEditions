# hei38_data.py <out data.json>: Heineccius, Elementa iuris naturae et gentium (Halle 1738), from the page transcription
# (texts/heineccius-elementa-1738/HEI38.json, the Getty copy, archive.org gottlheineccii00hein; HEI38N.json, pp. 190-191 from the Naples copy,
# archive.org bub_gb_QeiUgZDCT_4C, which the Getty copy lacks; work/tr/HEI38 and HEI38N before export)
# to a working-edition data.json for tools/convert_heineccius_elementa_1738.py.
#  - Units: Ded (the dedication); Praef.<n> (paragraph n of the preface); I.<n> and II.<n> (§ n of the book: the §§ run
#    through each book; chap = the chapter, in Roman numerals). A § is numbered by its place in the book, as in the English of
#    1741: the print skips some numbers and repeats or misprints others; the printed numeral stays in the text, and the
#    misprints are listed. The table of chapters is left out.
#  - Titles: the book's heading (I, II) and each chapter's (I.II = Liber I, caput II).
#  - The marginal summaries of a § are its margin. Notes of a §: Heineccius's notes (mark "*"), in order; a note continued
#    on the next page is joined to it.
#  - Reading text: as tools/transcription/off73_data.py (long s as s, hyphens joined, italics kept, catchwords dropped).
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'heineccius-elementa-1738'
VOL = 'HEI38'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
ROMB = {1: 'I', 2: 'II'}
def fromroman(t): return sum({'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500}[c] * (-1 if j + 1 < len(t) and 'IVXLCD'.index(t[j + 1]) > 'IVXLCD'.index(c) else 1) for j, c in enumerate(t))
def toroman(n):
    out = ''
    for v, r in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += r; n -= v
    return out
import importlib.util
_spec = importlib.util.spec_from_file_location('o73', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'off73_data.py'))
def _helpers():
    # esc, reading and balance as off73_data.py defines them, without running that script
    src = open(_spec.origin).read(); ns = {'re': re, 'html': __import__('html')}
    for name in ('esc', 'reading', 'balance'):
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return ns['esc'], ns['reading'], ns['balance']
esc, reading, balance = _helpers()
_reading = reading
def reading(t):   # an italic that opens or closes at a line-end hyphen is moved to the edge of the word
    t = re.sub(r'(\w+)-\n<i>', r'<i>\1-\n', t); t = re.sub(r'-</i>\n(\w+)', r'-\n\1</i>', t)
    return flat_i(_reading(t))
def flat_i(t):   # an italic opened while one is open (a reader who left it open at a page end) is the same italic; a stray close is dropped
    out, d, k = [], 0, 0
    for m in re.finditer(r'</?i>', t):
        out.append(t[k:m.start()]); k = m.end()
        if m.group() == '<i>' and d == 0: out.append('<i>'); d = 1
        elif m.group() == '</i>' and d == 1: out.append('</i>'); d = 0
    return ''.join(out) + t[k:] + ('</i>' if d else '')
def pages():
    def load(v):
        f = os.path.join(ROOT, 'texts', TID, v + '.json')
        P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/%s/s*.json' % v))]
        return [dict(p, vol=v) for p in sorted(P, key=lambda p: int(p['scan'])) if not p.get('repeat_of')]
    G, N = load('HEI38'), load('HEI38N')   # the Getty copy lacks pp. 190-191: the Naples copy's, after Getty scan 225 (p. 189)
    i = next((k + 1 for k, p in enumerate(G) if p['scan'] == 225), len(G)); P = G[:i] + N + G[i:]
    # a § heading printed as the catchword at the foot of a page and again at the top of the next: the foot copy is dropped
    for a, b in zip(P, P[1:]):
        L = a.get('body', '').rstrip().split('\n'); m = re.match(r'<<§ (\d+)>>$', L[-2].strip()) if len(L) > 1 else None
        if m and re.match(r'§\.?\s*[IVXLCD]+\.?$', L[-1].strip()) and b.get('body', '').lstrip().startswith('<<§ %s>>' % m.group(1)):
            a['body'] = '\n'.join(L[:-2]); FOOT.append(a['scan'])
    return P
FOOT = []
MARK = re.compile(r'<<(DEDICATIO|PRAEFATIO|ELENCHUS|P|LIBER|CAPUT|§|NOTA)(?: (\d+))?>>$')
secs, titles, misprint, problems = [], {}, [], []
cur = None; mode = None; book = chap = 0; praef = 0; note = None; head = None
def new(uid, kind, div, para=0, **kw):
    x = dict({'id': uid, 'div': div, 'book': book, 'chap': toroman(chap) if chap else 0, 'para': para, 'kind': kind, 'raw': [], 'pages': [], 'margins': [], 'anns': []}, **kw)
    secs.append(x); return x
def put(x, text, s, printed):
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))
for p in pages():
    VOL = p['vol']; body = p.get('body', '')
    if p.get('kind') in ('blank', 'title', 'other') and not re.search(r'<<\w', body): continue
    s = int(p['scan']); printed = (p.get('page') or '').strip()
    lines = body.rstrip().split('\n'); norm = lambda x: re.sub(r'<[^>]+>|\s', '', x).replace('ſ', 's')
    if len(lines) > 1 and p.get('catch') and norm(lines[-1]) == norm(p['catch']): lines = lines[:-1]
    at_line = {}
    for i, ln in enumerate(lines, 1):
        m = MARK.match(ln.strip())
        if m:
            kind, n = m.group(1), int(m.group(2)) if m.group(2) else None
            if kind == 'DEDICATIO': mode = 'DED'; cur = new('Ded', 'front', 'Ded')
            elif kind == 'PRAEFATIO': mode = 'PRAEF'; praef = 0; cur = None; head = 'Praef'; titles['Praef'] = ''
            elif kind == 'ELENCHUS': mode = 'SKIP'; cur = None
            elif kind == 'P':
                if mode == 'PRAEF': praef += 1; cur = new('Praef.%d' % praef, 'section', 'Praef', praef, unnumbered=True)
            elif kind == 'LIBER': mode = 'HEAD'; book = n; chap = 0; cur = None; head = ROMB[book]; titles[head] = ''
            elif kind == 'CAPUT': mode = 'HEAD'; chap = n; cur = None; head = '%s.%s' % (ROMB[book], toroman(chap)); titles[head] = ''
            elif kind == '§':
                mode = 'TEXT'; note = None
                if cur and cur['kind'] == 'section' and cur['div'] == ROMB[book] and n == cur['mark'] and not any(l.strip() for l in lines[:i - 1]):
                    pass   # the § repeated at the top of a page
                else:
                    k = sum(1 for x in secs if x['kind'] == 'section' and x['div'] == ROMB[book]) + 1   # the § is numbered by its place
                    r = re.match(r'(?:§\.?)?\s*([IVXLCDG]+)\s*[.,]', lines[i].strip().replace(' ', '')) if i < len(lines) else None
                    v = fromroman(r.group(1).replace('G', 'C')) if r else None
                    if v != k: misprint.append('%s.%d printed %s (%s scan %d, p. %s)' % (ROMB[book], k, lines[i].strip() if i < len(lines) else '?', VOL, s, printed))
                    cur = new('%s.%d' % (ROMB[book], k), 'section', ROMB[book], k, mark=n)
            elif kind == 'NOTA':
                if cur is None or cur['kind'] != 'section' or cur['div'] not in ('I', 'II'): problems.append('scan %d: note outside a §' % s); continue
                t = '\n'.join(lines[i:i + 1])
                cont = i == 1 or not any(l.strip() for l in lines[:i - 1] if not MARK.match(l.strip()))
                if note is not None and cont and not re.match(r'\s*(<i>)?\*', t): mode = 'NOTE'   # continued from the page before
                else: note = {'text': ''}; cur['anns'].append(note); mode = 'NOTE'
            at_line[i] = cur; continue
        if mode == 'SKIP' or (mode is None and cur is None): continue
        if mode == 'HEAD':
            titles[head] = (titles[head] + ' ' + ln.strip()).strip(); at_line[i] = cur; continue
        if mode == 'PRAEF' and cur is None:
            titles['Praef'] = (titles['Praef'] + ' ' + ln.strip()).strip(); continue
        if mode == 'NOTE':
            if cur['pages'][-1]['scan'] != s: cur['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})   # a note runs onto this page
            note['text'] += ('\n' if note['text'] else '') + ln; at_line[i] = cur; continue
        if cur is None: continue
        put(cur, ln, s, printed); at_line[i] = cur
    for mg in p.get('margin', []):
        k = mg.get('line') or 1; t = mg.get('text', '').strip()
        u = at_line.get(k) or at_line.get(max([j for j in at_line if j <= k] or [0])) or cur
        if u is not None and t: u['margins'].append(t)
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
    x['margin'] = ' '.join(re.sub(r'<[^>]+>', '', reading(t)).strip() for t in x.pop('margins'))
titles = {k: re.sub(r'<[^>]+>', '', reading(v)).strip() for k, v in titles.items()}
LINK = {'HEI38': 'https://archive.org/details/gottlheineccii00hein/page/n{leaf}/mode/1up', 'HEI38N': 'https://archive.org/details/bub_gb_QeiUgZDCT_4C/page/n{leaf}/mode/1up'}
for x in secs:
    x.pop('mark', None); x['book'] = x.pop('div'); x['chap'] = str(x['chap']); x['para'] = str(x['para']); x['citedBy'] = []
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK[p['vol']].format(leaf=p['leaf'])
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'misprints': misprint, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'chapters', len([k for k in titles if k.count('.') == 1 and k != 'Praef']),
      'notes', sum(len(x['notes']) for x in secs), 'margins', sum(1 for x in secs if x['margin']), 'duplicates', dup[:10])
print('§ headings at the foot of a page dropped (printed again on the next):', len(FOOT))
print('misprinted § numbers:', len(misprint)); [print(' ', m) for m in misprint]
print('problems:', len(problems)); [print(' ', m) for m in problems[:60]]
