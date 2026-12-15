# tho88_data.py <out data.json>: Thomasius, Institutiones jurisprudentiae divinae (Frankfurt and Leipzig 1688), from the page
# transcription (texts/thomasius-institutiones-1688/THO88.json, the BSB copy Ph.u. 503; work/tr/THO88 before export) to a
# working-edition data.json for tools/convert_thomasius_institutiones_1688.py.
#  - Units: Tit (the general title page); Ded (the dedication to Johann Friedrich von Rhez); Diss.<n> (§ n of the Dissertatio
#    prooemialis); <book>.<c>.<n> (§ n of chapter c of Liber I, II or III: I.1.1); Tit2 and Tit3 (the title pages of Libri II and
#    III, with their mottoes); Ded2 and Ded3 (the dedications to Bachoff von Echt and to Heiland), each its own division. The heading lines of a book
#    and of a chapter are titles, not text; "FINIS LIBRI ..." closes the last § of its book.
#  - A § marker carries the number the sequence requires; a § printed with another number is listed as a misprint.
#  - Reading text: as tools/transcription/ele72_data.py (long s as s, line-end hyphens joined, italics kept, catchwords dropped;
#    spelling, accents, "qv" and the space before ";" and ":" as printed).
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'thomasius-institutiones-1688'
VOL = 'THO88'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
def _helpers(fn, names):   # functions taken from another builder without running it
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read(); ns = {'re': re, 'html': __import__('html')}
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
esc, _reading, balance = _helpers('off73_data.py', ('esc', 'reading', 'balance'))
flat_i, = _helpers('car24_data.py', ('flat_i',))
def reading(t):   # an italic that opens or closes at a line-end hyphen is moved to the edge of the word
    t = re.sub(r'(\w+)-\n<i>', r'<i>\1-\n', t); t = re.sub(r'-</i>\n(\w+)', r'-\n\1</i>', t)
    return flat_i(_reading(t))
ROMB = {1: 'I', 2: 'II', 3: 'III'}
def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/%s/s*.json' % VOL))]
    return sorted(P, key=lambda p: int(p['scan']))
MARK = re.compile(r'<<(TITULUS|DEDICATIO|DISSERTATIO|LIBER|CAP|§|P|FINIS)(?: (\d+))?>>$')
secs, titles, misprint, problems = [], {}, [], []
cur = None; mode = None; book = None; chap = 0; head = None; ntit = 0
def new(uid, kind, d, chp, para, **kw):
    if any(x['id'] == uid for x in secs): problems.append('%s again' % uid); uid += 'b'
    x = dict({'id': uid, 'div': d, 'chap': str(chp), 'para': str(para), 'kind': kind, 'raw': [], 'pages': []}, **kw)
    secs.append(x); return x
def put(x, text, s, printed):
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))
for p in pages():
    body = p.get('body', ''); s = int(p['scan']); printed = (p.get('page') or '').strip()
    if p.get('kind') == 'blank' and not re.search(r'<<\w', body): continue
    lines = body.rstrip().split('\n'); nrm = lambda x: re.sub(r'<[^>]+>|\s', '', x).replace('ſ', 's')
    if len(lines) > 1 and p.get('catch') and nrm(lines[-1]) == nrm(p['catch']): lines = lines[:-1]
    for i, ln in enumerate(lines, 1):
        m = MARK.match(ln.strip())
        if m:
            kind, n = m.group(1), int(m.group(2)) if m.group(2) else None
            if kind == 'TITULUS':
                ntit += 1; mode = 'TEXT'
                uid = 'Tit' if ntit == 1 else 'Tit%d' % ntit
                cur = new(uid, 'front', uid, 0, 0, unnumbered=True)
            elif kind == 'DEDICATIO':
                mode = 'TEXT'; uid = 'Ded' if ntit == 1 else 'Ded%d' % ntit
                cur = new(uid, 'front', uid, 0, 0, unnumbered=True)
            elif kind == 'DISSERTATIO': book = 'Diss'; chap = 0; mode = 'HEAD'; head = 'Diss'; titles[head] = ''; cur = None
            elif kind == 'LIBER': book = ROMB[n]; chap = 0; mode = 'HEAD'; head = book; titles[head] = ''; cur = None
            elif kind == 'CAP': chap = n; mode = 'HEAD'; head = '%s.%d' % (book, n); titles[head] = ''; cur = None
            elif kind == 'P':
                if cur is not None: put(cur, '\x01', s, printed)   # a paragraph break inside a unit
            elif kind == 'FINIS': mode = 'FINIS'
            elif kind == '§':
                mode = 'TEXT'; last = max([int(x['para']) for x in secs if x['kind'] == 'section' and x['div'] == book and x['chap'] == str(chap)] or [0])
                if n != last + 1: n = last + 1   # the marker has the printed number; the unit takes the number of the sequence
                uid = 'Diss.%d' % n if book == 'Diss' else '%s.%d.%d' % (book, chap, n)
                # the § is sometimes printed broken, read as "ſ." or "S." (scans 261, 353, 791)
                r = re.match(r'§\s*[.,:]?\s*(\d(?: ?\d)*|[Il][Il1]?(?=[.,\s]))|(\d(?: ?\d)*)\s*[.,]|[ſS]\.\s*(\d+)\.', lines[i].strip()) if i < len(lines) else None
                v = int(re.sub('[Il]', '1', (r.group(1) or r.group(2) or r.group(3)).replace(' ', ''))) if r else None
                if v is None: problems.append('scan %d: %s opens without its number: %s' % (s, uid, lines[i][:30] if i < len(lines) else ''))
                elif v != n: misprint.append('%s printed "%s" (scan %d, p. %s)' % (uid, r.group(0), s, printed))
                cur = new(uid, 'section', book, chap, n)
            continue
        if mode is None: continue
        if mode == 'HEAD':
            titles[head] = (titles[head] + '\n' + ln.strip()).strip(); continue
        if mode == 'FINIS':
            titles[book + '.finis'] = (titles.get(book + '.finis', '') + '\n' + ln.strip()).strip(); continue
        if cur is None: problems.append('scan %d: text outside a unit: %s' % (s, ln[:40])); continue
        put(cur, ln, s, printed)
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
by = collections.defaultdict(list)
for x in secs:
    if x['kind'] == 'section': by[(x['div'], x['chap'])].append(int(x['para']))
for c, ns in by.items():
    if ns != list(range(1, len(ns) + 1)): problems.append('%s %s: §§ %s' % (c[0], c[1], ns))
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
            w = re.match(r'(<i>)?([\wàâçéèêëîïôûùüæœ̃{}]+)(.*)', t.lstrip(), re.S)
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
    out = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*\x01', '\x01' + r'\1', out)   # a paragraph mark goes before a page break at the same place
    x['html'] = re.sub(r'\x01+', '<span class="para"></span>', out)
    x['notes'] = []; x['margin'] = ''
titles = {k: re.sub(r'<[^>]+>', '', reading(v)).strip() for k, v in titles.items()}
LINK = 'https://www.digitale-sammlungen.de/en/view/bsb10047156?page={scan}'
for x in secs:
    x['book'] = x.pop('div'); x['citedBy'] = []
    for p in x['pages']: p['z'] = LINK.format(scan=p['scan'])
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'misprints': misprint, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup[:10])
print('titles', len(titles))
print('misprinted § numbers:', len(misprint)); [print(' ', m) for m in misprint]
print('problems:', len(problems)); [print(' ', m) for m in problems[:60]]
