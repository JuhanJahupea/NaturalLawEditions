# hab87_data.py <out data.json>: Pufendorf, De habitu religionis christianae ad vitam civilem (Bremen 1687), from the page
# transcription (texts/pufendorf-de-habitu-1687/HAB87.json; work/tr/HAB87 before export) to a working-edition data.json for
# tools/convert_pufendorf_de_habitu_1687.py.
#  - Units: Tit (the title page); Ded (the dedication to Friedrich Wilhelm of Brandenburg); Epit (the Epitome, the list of the
#    §§); S.0 (the unnumbered opening paragraph, "Argumenti nobilitas" in the Epitome) and S.1 ... S.54 (the §§; there is no
#    S.36: the print runs § 35 on to § 37, see the README); App.0 ... App.9 (the appendix on Houtuyn, by the paragraphs of the
#    print, App.0 the introduction).
#  - Titles: each § takes its entry in the Epitome; the appendix its heading.
#  - Side notes: all of a unit's, in order, as plain text joined by " | " (margin).
#  - Reading text: long s as s, J before a consonant as I (a swash capital: "Js", "Jn", "Jta"), line-end hyphens joined, the
#    quotation marks the print sets at the line ends of a quotation dropped, no space before a colon, semicolon, question or
#    exclamation mark; tildes, "q;" with or without its accent, "qv" and italics as printed.
#  - Page numbers as printed; the front matter has none (its scan in brackets).
import sys, os, re, json, glob, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'pufendorf-de-habitu-1687'
VOL = 'HAB87'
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
    t = re.sub(r'\s*“\s*(?=\n|$)', '', t); t = re.sub(r'(^|\n)\s*“\s*', r'\1', t)   # quotation marks at line ends
    t = flat_i(_reading(t))
    t = re.sub(r'\bJ(?=[bcdfghklmnpqrstvwxz])', 'I', t)
    t = re.sub(r' +([:;?!])', r'\1', t)
    return re.sub(r'([,;:])(?=(?:<i>)?[A-Za-zæœÆŒ])', r'\1 ', t)
# the appendix's paragraphs: (scan, body line) of each first line after the introduction
APP_CUTS = [(218, 1), (219, 18), (221, 1), (221, 16), (225, 13), (232, 10), (233, 2), (237, 9), (238, 21)]
def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/%s/s*.json' % VOL))]
    return sorted(P, key=lambda p: int(p['scan']))
MBASE = 0xF8000; MARG = []
blocks = collections.OrderedDict(); titles = {}; problems = []; printed_n = {}
def put(key, text, s, printed):
    x = blocks.setdefault(key, {'raw': [], 'pages': []})
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))
key = None; mode = None; app = 0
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
            k = m.group(1)
            if k == 'DEDICATIO': key = 'Ded'; mode = 'TEXT'
            elif k == 'EPITOME': key = 'Epit'; mode = 'H'; titles['Epit'] = ''
            elif k == 'TEXTUS': key = 'S.0'; mode = 'TEXT'
            elif k == '§':
                n = int(m.group(2)); key = 'S.%d' % n; mode = 'TEXT'
                nxt = lines[i].strip() if i < len(lines) else ''
                r = re.match(r'§\s*\.?\s*(\d+)\s*\.', nxt)
                if not r: problems.append('scan %d: § %d opens without its number: %s' % (s, n, nxt[:30]))
                elif int(r.group(1)) != n: problems.append('scan %d: § %d printed %s' % (s, n, r.group(0)))
            elif k == 'APPENDIX': key = 'App.0'; mode = 'AH'; titles['App'] = ''
            continue
        if not st or key is None: continue
        if mode == 'H':   # the Epitome's heading, to "EPITOME."
            titles['Epit'] += '\n' + ln
            if re.match(r'EPITOME\.?$', st): mode = 'TEXT'
            continue
        if mode == 'AH':   # the appendix's heading, to its first text line ("CUinam ...")
            if re.match(r'[A-Z][A-Za-z]', st) and not re.match(r'[A-Z]{2,}[ ,.]|[A-Z]{2,}$', st) and titles['App'].count('\n') >= 4 and re.match(r'[A-Z]{2}[a-zſ]', st):
                mode = 'TEXT'
            else:
                titles['App'] += '\n' + ln; continue
        if key.startswith('App') and (s, i) in APP_CUTS:
            app += 1; key = 'App.%d' % app
        if margins.get(i):
            ids = ''.join(chr(MBASE + len(MARG) + q) for q in range(len(margins[i])))
            MARG.extend(margins[i])
            ln = re.sub(r'^(\S+)', lambda mm: mm.group(1) + ids, ln, count=1)
        put(key, ln, s, printed)
if app != len(APP_CUTS): problems.append('appendix cuts: %d of %d' % (app, len(APP_CUTS)))
# ---------- html ----------
def margin_text(t):   # side notes as plain text: hyphens joined, italics and long s out
    t = re.sub(r'</?i>', '', t).replace('ſ', 's')
    t = re.sub(r'(\w)-\s*\n\s*(?=[a-z])', r'\1', t)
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
    if k == 'S.0' or div == 'App': secs[-1]['unnumbered'] = True
# the §§' titles from the Epitome: "Argumenti nobilitas. 1. De Religione ante civitates. 2. ..."
ep = re.sub(r'<[^>]+>', '', next(x['html'] for x in secs if x['id'] == 'Epit'))
ep = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', next(x['html'] for x in secs if x['id'] == 'Epit'))
ep = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', ep)).strip()
parts = re.split(r'(?:(?<=[.?!;]) |^)(\d{1,2})\. (?=[A-ZÆ])', ep)
titles['S.0'] = re.sub(r'^([A-Z])([A-Z])(?=[a-z])', lambda m: m.group(1) + m.group(2).lower(), parts[0].strip())   # "ARgumenti": the decorated initial
entries = {int(parts[j]): parts[j + 1].strip() for j in range(1, len(parts) - 1, 2)}
for n in range(1, 55):
    if n in entries: titles['S.%d' % n] = entries[n]
    else: problems.append('Epitome: no entry %d' % n)
titles['Ded'] = 'Dedicatio'; titles['Tit'] = 'Titulus'; titles['S'] = 'De habitu religionis christianae ad vitam civilem'
LINK = 'https://archive.org/details/bub_gb_K5UKOICcYckC/page/n{leaf}/mode/1up'
for x in secs:
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK.format(leaf=p['leaf'])
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
miss = [n for n in range(0, 55) if 'S.%d' % n not in ids]
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup, 'missing §§', miss)
print('side notes', len(MARG), 'titles', len(titles), 'App title:', titles.get('App', '')[:120])
L = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
print('problems:', len(problems)); [print(' ', m) for m in problems]
