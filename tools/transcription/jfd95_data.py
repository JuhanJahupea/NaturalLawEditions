# jfd95_data.py <out data.json>: Pufendorf, Jus feciale divinum sive de consensu et dissensu Protestantium (Lübeck 1695), from
# the page transcription (texts/pufendorf-jus-feciale-1695/JFD95.json; work/tr/JFD95 before export) to a working-edition
# data.json for tools/convert_pufendorf_jus_feciale_1695.py.
#  - Units: Tit (the title page and the motto on its verso); Lect (the heirs' address "Lectori pio et candido salutem");
#    Epit (the Epitome, the list of the §§); S.1 ... S.94 (the §§; § 1 has no number in the print); F.1 ... F.24 (the §§ I-XXIV
#    of the union formula of 1683 that § 13 quotes and annotates; F.24 runs on to Pufendorf's comment on the whole formula
#    and Hildebrand's opinion, up to § 14).
#  - Titles: each § takes its entry in the Epitome; each formula § its first words.
#  - Side notes: all of a unit's, in order, as plain text joined by " | " (margin).
#  - Reading text: long s as s, line-end hyphens joined, no space before a comma, colon, semicolon, question or exclamation mark;
#    tildes, "q;", accents and italics as printed.
#  - Page numbers as printed; the front matter has none (its scan in brackets).
import sys, os, re, json, glob, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'pufendorf-jus-feciale-1695'
VOL = 'JFD95'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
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
    t = re.sub(r' +([,:;?!])', r'\1', t)
    return re.sub(r'([,;:])(?=(?:<i>)?[A-Za-zæœÆŒ])', r'\1 ', t)
ROMAN = {v: i for i, v in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV'.split(), 1)}
def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/%s/s*.json' % VOL))]
    return sorted(P, key=lambda p: int(p['scan']))
MBASE = 0xF8000; MARG = []
blocks = collections.OrderedDict(); titles = {}; problems = []
def put(key, text, s, printed):
    x = blocks.setdefault(key, {'raw': [], 'pages': []})
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))
key = None; mode = None
for p in pages():
    s = int(p['scan']); body = p.get('body', '')
    printed = (p.get('page') or '').strip() or '[%d]' % s
    if s == 5: key = 'Tit'; mode = 'TEXT'
    lines = body.split('\n')
    margins = collections.defaultdict(list)
    for m in p.get('margin', []):
        if isinstance(m, dict): margins[min(len(lines), max(1, int(m.get('line') or 1)))].append(m['text'])
    for i, ln in enumerate(lines, 1):
        st = ln.strip()
        m = re.match(r'<<([A-Z§]+)(?: (\d+))?>>$', st)
        if m:
            k = m.group(1); nxt = lines[i].strip() if i < len(lines) else ''
            if k == 'LECTORI': key = 'Lect'; mode = 'H'; titles['Lect'] = ''
            elif k == 'EPITOME': key = 'Epit'; mode = 'H'; titles['Epit'] = ''
            elif k == 'TEXTUS': key = 'S.1'; mode = 'TEXT'
            elif k == '§':
                n = int(m.group(2)); key = 'S.%d' % n; mode = 'TEXT'
                r = re.match(r'§\s*\.?\s*(\d+)\s*\.', nxt)
                if not r: problems.append('scan %d: § %d opens without its number: %s' % (s, n, nxt[:30]))
                elif int(r.group(1)) != n: problems.append('scan %d: § %d printed %s' % (s, n, r.group(0)))
            elif k == 'FORM':
                n = int(m.group(2)); key = 'F.%d' % n; mode = 'TEXT'
                r = re.match(r'§\s*\.?\s*([IVX]+)\s*\.', nxt)
                if not r or ROMAN.get(r.group(1)) != n: problems.append('scan %d: formula § %d opens %s' % (s, n, nxt[:30]))
            continue
        if not st or key is None: continue
        if mode == 'H':   # the heading of the address (to "SALUTEM.") or of the Epitome (to "EPITOME.")
            titles[key] += '\n' + ln
            if re.match(r'(SALUTEM|EPITOME)\.?$', st): mode = 'TEXT'
            continue
        if margins.get(i):
            ids = ''.join(chr(MBASE + len(MARG) + q) for q in range(len(margins[i])))
            MARG.extend(margins[i])
            ln = re.sub(r'^(\S+)', lambda mm: mm.group(1) + ids, ln, count=1)
        put(key, ln, s, printed)
# ---------- html ----------
def margin_text(t):   # side notes as plain text: hyphens joined, italics and long s out
    t = re.sub(r'</?i>', '', t).replace('ſ', 's')
    t = re.sub(r'(\w)-\s*\n\s*(?=[a-zãẽĩõũ])', r'\1', t)
    return re.sub(r'\s+', ' ', t).strip()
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
    return re.sub(r'<i></i>', '', re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out))
def title(v): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', reading(v.strip()))).strip()
titles = {k: title(v) for k, v in titles.items()}
PRIV = re.compile('[\U000F0000-\U000FFFFF]')
secs = []
for k, x in blocks.items():
    h = to_html(x); ms = []
    h = re.sub(r'<i></i>', '', PRIV.sub(lambda m: ms.append(MARG[ord(m.group(0)) - MBASE]) or '', h)).strip()
    div, n = (k.split('.') + ['0'])[:2]
    kind = {'Tit': 'title', 'Epit': 'contents'}.get(k, 'section')
    secs.append({'id': k, 'book': div, 'chap': '0', 'para': n, 'kind': kind, 'html': h, 'pages': x['pages'], 'notes': [],
                 'margin': ' | '.join(margin_text(t) for t in ms), 'citedBy': []})
    if k == 'S.1': secs[-1]['unnumbered'] = True
    # §§ 14-94 follow the formula (F) in the print; the viewer groups a run of one division as one chapter, so they get a division of their own
    if div == 'S' and int(n) >= 14: secs[-1]['book'] = 'S2'
# the §§' titles from the Epitome: "Calamitatibus hominum causam praebet eorum malitia; 2. In quarum ..."
ep = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', next(x['html'] for x in secs if x['id'] == 'Epit'))
ep = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', ep)).strip())
cuts = [(1, 0, 0)]   # (n, start of the number, start of the entry): the numbers in order, each after a stop or a comma
for m in re.finditer(r'(?<=[.?!;,] )(\d{1,2})\. ', ep):
    if int(m.group(1)) == cuts[-1][0] + 1: cuts.append((int(m.group(1)), m.start(), m.end()))
entries = {n: ep[a:(cuts[j + 1][1] if j + 1 < len(cuts) else len(ep))].strip() for j, (n, _, a) in enumerate(cuts)}
entries[1] = re.sub(r'^([A-Z])([A-Z])(?=[a-z])', lambda m: m.group(1) + m.group(2).lower(), entries[1])   # "CAlamitatibus": the decorated initial
for n in range(1, 95):
    if n in entries: titles['S.%d' % n] = re.sub(r'\s*[;.,]$', '', entries[n])
    else: problems.append('Epitome: no entry %d' % n)
for x in secs:
    if x['book'] == 'F':
        t = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', x['html'])
        t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t)).strip())
        t = re.sub(r'^§\s*\.?\s*[IVX]+\s*\.\s*', '', t)
        w = t.split(' '); titles[x['id']] = ' '.join(w[:7]).rstrip(',;:') + ' …'
titles['Tit'] = 'Titulus'; titles['Lect'] = 'Lectori pio et candido salutem'; titles['Epit'] = 'Epitome'; titles['S'] = 'De consensu et dissensu Protestantium, §§ 1–13'; titles['S2'] = 'De consensu et dissensu Protestantium, §§ 14–94'; titles['F'] = 'Methodus reducendae unionis ecclesiasticae (1683)'
LINK = 'https://archive.org/details/samuelislibbarde00pufe/page/n{leaf}/mode/1up'
for x in secs:
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK.format(leaf=p['leaf'])
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
miss = [n for n in range(1, 95) if 'S.%d' % n not in ids] + ['F.%d' % n for n in range(1, 25) if 'F.%d' % n not in ids]
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup, 'missing', miss)
print('side notes', len(MARG), 'titles', len(titles))
L = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
print('problems:', len(problems)); [print(' ', m) for m in problems]
