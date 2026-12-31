# thoess_data.py <VOL> <out data.json>: the six Thomasius essays from the page transcription (texts/<edition>/<VOL>.json;
# work/tr/<VOL> before export) to a working-edition data.json for tools/convert_thomasius_essays.py.
#  HNR07, Vorrede to the German Grotius (Leipzig 1707): Beg (the "Kurtzer Begriff der Vorrede", the list of heads);
#    S.1 ... S.31 (the paragraphs, numbered I-XXXI in the print). Titles from the Kurtzer Begriff.
#  MIT05, Abhandlung vom Recht Evangelischer Fürsten in Mittel-Dingen (Halle 1705): Tit (the section title page); Zeug (the
#    quotations of church ordinances and the Augsburg Confession); H.c.0 (the Inhalt of chapter c) and H.c.n (its §§);
#    E.0 ... E.20 (Thomasius's "Erinnerung" to the respondent: the heading and opening, then its numbered paragraphs);
#    Z.1 ... (the "Zugabe", the corollaries). Titles of the §§ from the Inhalt, where each summary ends with its "§. n.".
#  KIR25, III. Handel of the Gemischte Händel III (Halle 1725): S.1 ... S.8 (the §§).
#  REL24, I. Handel of the Gemischte Händel II (Halle 1724): S.0 (the Vorrede) and S.1 ... S.98 (the theses).
#  HAE97, An haeresis sit crimen? (Halle 1697): Tit; S.1 ... S.12 (the sections of the dialogue); Sum (the Summaria
#    dissertationis); Ep (the praeses's letter to the respondent). Titles from the Summaria.
#  MAG01, De crimine magiae (Halle 1701): Tit; Sum (the Summaria); S.1 ... S.56 (the §§); Ep (the praeses's letter).
#    Titles from the Summaria, where each summary ends with its "§. n.".
#  - A <<§ n>> opens a unit only where n follows the last number (or the one after it follows, a misprinted number);
#    otherwise it is a reference at the head of a paragraph (MIT05 "§. 22. Und ist gewißlich …", Thomasius answering §. 22
#    of the dissertation) and stands as a paragraph.
#  - Reading text: long s as s, line-end hyphens joined (a hyphen before a capital kept: "Kirchen-Ordnung"), no space
#    before a comma, colon, semicolon, question or exclamation mark or before a virgule, one space after; "ꝛc.", umlauts,
#    accents, tildes and italics as printed. Side notes as the unit's margin text; footnotes with the unit that holds the
#    call, a continued note joined to the one before. Headings go to the titles. A catchword repeated as the last body line
#    is dropped.
import sys, os, re, json, glob, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
VOL, OUT = sys.argv[1], sys.argv[2]
TID = {'HNR07': 'thomasius-historie-naturrecht-1707', 'MIT05': 'thomasius-mitteldingen-1705', 'KIR25': 'thomasius-kirchengehen-1725',
       'REL24': 'thomasius-religionssachen-1724', 'HAE97': 'thomasius-an-haeresis-1697', 'MAG01': 'thomasius-de-crimine-magiae-1701'}[VOL]
IA = {'HNR07': '11224313bsb', 'MIT05': 'ThomasensChristianAuserleseneUndInDeutschNochNieGedruckteSchriften1705854S.ScanFraktur',
      'KIR25': '11246029bsb', 'REL24': '11246028bsb', 'HAE97': 'bub_gb_tc8iWKzG2BEC',
      'MAG01': 'per_witchcraft-in-europe-and-america_thomasius-christia_1701_965'}[VOL]
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
def _helpers(fn, names):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read(); ns = {'re': re, 'html': html}
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
esc, balance = _helpers('off73_data.py', ('esc', 'balance'))
flat_i, = _helpers('car24_data.py', ('flat_i',))
LOW = r'(?=[a-zäöüßàâçéèêëîïôûùæœ\u0300-\u036f\u03b1-\u03c9\u1f00-\u1fff])'
def reading(s):
    s = s.replace('ſ', 's')
    s = re.sub(r'(\w)-</i>\s*\n\s*<i>' + LOW, r'\1', s)
    s = re.sub(r'</i>(\s*)\n(\s*)<i>', ' ', s)
    s = re.sub(r'([A-ZÆŒ])-\n(?=[A-ZÆŒ]{2})', r'\1', s)
    s = re.sub(r'([\w\u0300-\u036f])-(</i>)?\n(<i>)?' + LOW, lambda m: m.group(1) + ('' if m.group(2) and m.group(3) else (m.group(2) or '') + (m.group(3) or '')), s)
    s = re.sub(r'-\n', '-', s)
    s = re.sub(r'\s*\n\s*', ' ', s)
    s = re.sub(r' +([,:;?!])', r'\1', s)
    s = re.sub(r'(?<!<)\s*/(?!i>)\s*', '/ ', s)
    return re.sub(r'([,;:])(?=(?:<i>)?[A-Za-zäöüÄÖÜæœÆŒ])', r'\1 ', s)
ROMAN = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(s):   # with the print's subtractive runs: IIX = 8, XCIIX = 98
    v = [ROMAN[c] for c in s]; total = 0; i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[j + 1] == v[i]: j += 1
        run = (j - i + 1) * v[i]
        total += -run if j + 1 < len(v) and v[j + 1] > v[i] else run
        i = j + 1
    return total
problems = []
def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/%s/s*.json' % VOL))]
    P = sorted(P, key=lambda p: int(p['scan']))
    for p in P:
        pg = (p.get('page') or '').replace(' ', '').strip()
        p['_printed'] = pg or '[%d]' % int(p['scan'])
    return P
P = pages()
# the § markers in order, to tell a misprinted number from a reference
ALLM = [(int(p['scan']), i, m.group(1), int(m.group(2)) if m.group(2) else None) for p in P
        for i, ln in enumerate(p.get('body', '').split('\n')) for m in [re.match(r'<<([A-ZÄÖÜ§]+)(?: (\d+))?>>$', ln.strip())] if m]
blocks = collections.OrderedDict(); titles = {}; margins = collections.defaultdict(list); notes = collections.defaultdict(list)
def put(key, text, s, printed):
    x = blocks.setdefault(key, {'raw': [], 'pages': []})
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if text == '\x01':
        if x['raw'] and any(r[0] == 't' for r in x['raw']): x['raw'].append(('t', '\x01', VOL, s))
        return
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s and x['raw'][-1][1] != '\x01': x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))
key = None; mode = 'TEXT'; hkey = None; chap = 0; last = 0; part = 'S'; ecount = 0; para = False; done = False
order = []   # unit keys in order of opening
def open_unit(k):
    global key, para
    key = k; para = False
    if k not in order: order.append(k)
mpos = 0
for p in P:
    if done: break
    s = int(p['scan']); pr = p['_printed']
    lines = p.get('body', '').rstrip().split('\n')
    nrm = lambda x: re.sub(r'<[^>]+>|\W', '', x).replace('ſ', 's')
    if len(lines) > 1 and p.get('catch') and nrm(lines[-1]) == nrm(p['catch']): lines = lines[:-1]
    mg = collections.defaultdict(list)
    for m in p.get('margin', []):
        if isinstance(m, dict) and m.get('text'): mg[min(len(lines), max(1, int(m.get('line') or 1)))].append(m['text'])
    pnotes = [dict(n) for n in p.get('notes', [])]
    for i, ln in enumerate(lines, 1):
        st = ln.strip()
        m = re.match(r'<<([A-ZÄÖÜ§]+)(?: (\d+))?>>$', st)
        if m:
            k, n = m.group(1), (int(m.group(2)) if m.group(2) else None); mpos += 1
            if k == 'TITULUS': open_unit('Tit'); mode = 'TEXT'
            elif k == 'UEBERSCHRIFT': mode = 'H'; hkey = 'S'; titles.setdefault('S', '')
            elif k == 'BEGRIFF': open_unit('Beg'); mode = 'H1'; hkey = 'Beg'; titles['Beg'] = ''
            elif k == 'VORREDE': open_unit('S.0'); mode = 'TEXT'
            elif k == 'ZEUGNISSE': open_unit('Zeug'); mode = 'TEXT'
            elif k == 'CAP': chap = n; last = 0; part = 'H'; mode = 'H'; hkey = 'H.%d' % n; titles[hkey] = ''
            elif k == 'INHALT': open_unit('H.%d.0' % chap); mode = 'H1'; hkey = None
            elif k == 'SUMMARIA': open_unit('Sum'); mode = 'H1'; hkey = 'Sum'; titles['Sum'] = ''
            elif k == 'EPISTOLA': open_unit('Ep'); mode = 'TEXT'
            elif k == 'ENDE': done = True; break
            elif k == 'P': para = True
            elif k == '§' and part == 'E': para = True   # the numbered paragraphs of the Erinnerung open by their "n. "
            elif k == '§':
                nxt = [x for x in ALLM[mpos:] if x[2] in ('§', 'CAP')][:1]
                if part == 'Z' or (part == 'H' and chap is None): exp = last + 1
                else: exp = last + 1
                if n == exp or (n != exp and nxt and nxt[0][2] == '§' and nxt[0][3] == exp + 1):
                    if n != exp: problems.append('scan %d: § printed %d, taken as %d' % (s, n, exp))
                    last = exp
                    open_unit({'S': 'S.%d', 'H': 'H.%d.%%d' % chap, 'Z': 'Z.%d'}[part] % exp if part != 'H' else 'H.%d.%d' % (chap, exp)); mode = 'TEXT'
                else:
                    problems.append('scan %d: § %d after § %d: a paragraph' % (s, n, last)); para = True
            continue
        if not st or key is None and mode == 'TEXT': continue
        # MIT05: the Erinnerung and the Zugabe
        if VOL == 'MIT05' and re.match(r'Erinnerung des Herrn', st): open_unit('E.0'); mode = 'H'; hkey = 'E'; titles['E'] = ''; ecount = 0; part = 'E'
        if VOL == 'MIT05' and re.match(r'Zugabe\.?$', st): titles['Z'] = 'Zugabe'; part = 'Z'; last = 0; mode = 'HZ'; continue
        if mode == 'HZ': continue
        if mode == 'H':   # heading lines up to the next marker or paragraph
            if para and hkey in ('E',): mode = 'TEXT'
            else:
                titles[hkey] = titles.get(hkey, '') + '\n' + ln; continue
        if mode == 'H1':   # the first line after the marker is the unit's heading ("Kurtzer Begriff der Vorrede.", "Inhalt.", "SUMMARIA.")
            # "Jnhalt." as well (J27, 2026-12-31: the heading of MIT05 chapter II was printed "Jnhalt." and stood in the text of H.2.0;
            # chapter I takes "Jnhalt." too, read on the image)
            if re.match(r'(Kurtzer Begriff|[IJ]nhalt|SUMMARIA)', re.sub(r'<[^>]+>', '', st)):
                if hkey: titles[hkey] = ln
                mode = 'TEXT'; continue
            mode = 'TEXT'
        # numbered paragraphs of the Erinnerung and the Zugabe: "n. " at a line start after a sentence end or a marker
        prevl = lines[i - 2].strip() if i > 1 else ''
        brk = para or i == 1 or re.search(r'[.?!:)]$', prevl) or prevl.startswith('<<')
        m2 = re.match(r'(\d+)\.\s+(?=[A-ZÄÖÜa-z])', st)
        if part == 'E' and m2 and brk:
            if int(m2.group(1)) == ecount + 1: ecount += 1; open_unit('E.%d' % ecount)
            elif int(m2.group(1)) == 2 and ecount == 0: ecount = 2; open_unit('E.2'); problems.append('scan %d: Erinnerung opens at 2' % s)
        if part == 'Z' and m2 and brk and int(m2.group(1)) == last + 1 and last:
            last += 1; open_unit('Z.%d' % last)
        if margins is not None and mg.get(i): margins[key].extend(mg[i])
        if para: put(key, '\x01', s, pr); para = False
        put(key, ln, s, pr)
        for nt in pnotes:
            mk = nt.get('mark', '')
            if mk and mk != '+' and not nt.get('_done') and re.search(r'(?<![\w(])' + re.escape(mk), re.sub(r'<[^>]+>', '', ln)):
                notes[key].append({'mark': mk, 'text': nt['text']}); nt['_done'] = True
    for nt in pnotes:
        if nt.get('_done'): continue
        if nt.get('mark') in ('', '+'):
            k2 = next((k for k in reversed(order) if notes.get(k)), None)
            if k2: notes[k2][-1]['text'] += '\n' + nt['text']; continue
        k2 = key   # a call not found: the note goes with the unit that ends the page
        problems.append('scan %d: note %s without its call, put with %s' % (s, nt.get('mark'), k2))
        notes[k2].append({'mark': nt.get('mark', ''), 'text': nt['text']})
# ---------- html ----------
def margin_text(t):
    t = re.sub(r'</?i>', '', t).replace('ſ', 's')
    t = re.sub(r'(\w)-\s*\n\s*(?=[a-zäöüß])', r'\1', t)
    t = re.sub(r'\s*/\s*', '/ ', t)
    return re.sub(r'\s+', ' ', t).strip()
def to_html(x):
    out = ''; pbs = []
    for r in x['raw']:
        if r[0] == 'pb':
            pbs.append(PB % (r[1], r[2], r[3]))
            if re.search(r'(\w)-\s*(</i>)?\s*$', out): x['_hold'] = len(pbs) - 1
            else: out = out.rstrip() + ' \x00%d\x00 ' % (len(pbs) - 1)
            continue
        if r[1] == '\x01': out = out.rstrip() + '\x01'; continue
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
        out += t if out.endswith((' ', '\x01')) or not out else ' ' + t
    out = flat_i(re.sub(r'[ \t\n]+', ' ', out).strip())
    out = re.sub(r'<i></i>', '', re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))] + ' ', out))
    out = re.sub(r'  +', ' ', out)
    out = re.sub(r'^[\s\x01]+|[\s\x01]+$', '', re.sub(r'\s*\x01\s*', '\x01', out))
    out = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*\x01', '\x01' + r'\1', out)
    return re.sub(r'\x01+', '<span class="para"></span>', out)
def plain(h):
    h = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
secs = []
for k in order:
    if k not in blocks: continue
    x = blocks[k]; h = to_html(x)
    parts = k.split('.')
    if len(parts) == 3: div, chp, n = parts
    else: div, chp, n = parts[0], '0', (parts[1] if len(parts) > 1 else '0')
    kind = {'Tit': 'title', 'Beg': 'contents', 'Sum': 'contents'}.get(k, 'contents' if (div == 'H' and n == '0') else 'section')
    rec = {'id': k, 'book': div, 'chap': chp, 'para': n, 'kind': kind, 'html': h, 'pages': x['pages'],
           'notes': [{'mark': nt['mark'], 'html': balance(esc(reading(nt['text']))).strip()} for nt in notes.get(k, [])],
           'margin': ' | '.join(margin_text(t) for t in margins.get(k, [])), 'citedBy': []}
    if k in ('S.0', 'E.0') or (div == 'H' and n == '0'): rec['unnumbered'] = True
    secs.append(rec)
# ---------- titles ----------
def heading(v):
    v = reading(v.strip()); v = re.sub(r'<[^>]+>', '', v)
    return re.sub(r'\s+', ' ', v).strip()
T = {k: heading(v) for k, v in titles.items()}
def first_sentence(t, n=110):
    t = re.sub(r'^([A-ZÆ]) ?([A-ZÆ])(?=[a-zæœ])', lambda m: m.group(1) + m.group(2).lower(), t.strip())
    m = re.match(r'(.{12,}?[.?!;])(\s|$)', t)
    t = m.group(1) if m else t
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + ' …'
def first_words(h):
    t = re.sub(r'^(?:§\.?\s*)?(?:[IVXLC]+|\d+)\s*[.,]\s*', '', plain(h))
    return first_sentence(t, 80)
byid = {x['id']: x for x in secs}
def split_after(text):   # "summary §. n. summary §. n+1." -> {n: summary}
    out = {}; prev = 0; last = 0
    text = re.sub(r'^\s*(?:SVMMARIA|SUMMARIA|[IJ]nhalt)\.?\s*', '', text)
    for m in re.finditer(r'§\s*\.?\s*([IVXLC]+|\d+)\s*[.,]?', text):
        num = m.group(1); n = int(num) if num.isdigit() else rom(num)
        if last and n <= last: problems.append('summaries: § printed %s after § %d, taken as %d' % (num, last, last + 1)); n = last + 1
        last = n
        seg = text[prev:m.start()].strip(' ,;.')
        if seg: out.setdefault(n, seg)
        prev = m.end()
    return out
def split_before(text):   # "I. summary II. summary" -> {n: summary}
    out = {}
    parts = re.split(r'(?:^|(?<=[.?!;]) )([IVX]+)\. (?=(?:\d\.\)\s*)?[A-ZÆÄÖÜ])', text)
    for j in range(1, len(parts) - 1, 2): out.setdefault(rom(parts[j]), parts[j + 1].strip())
    return out
if VOL == 'HNR07' and 'Beg' in byid:
    t = plain(byid['Beg']['html']); E = split_before(t)
    for x in secs:
        if x['book'] == 'S' and x['para'] != '0':
            n = int(x['para'])
            if n in E: T[x['id']] = re.sub(r'^\d+\.\)\s*', '', E[n]).rstrip('.')
            else: problems.append('Begriff: no head %d' % n)
if VOL == 'MIT05':
    for c in range(1, chap + 1):
        if 'H.%d.0' % c not in byid: continue
        E = split_after(plain(byid['H.%d.0' % c]['html']))
        for x in secs:
            if x['book'] == 'H' and x['chap'] == str(c) and x['para'] != '0':
                n = int(x['para'])
                if n in E: T[x['id']] = first_sentence(E[n])
                else: problems.append('Inhalt %d: no summary for § %d' % (c, n))
        T['H.%d.0' % c] = 'Inhalt'
if VOL in ('HAE97', 'MAG01') and 'Sum' in byid:
    t = plain(byid['Sum']['html'])
    E = split_before(t) if VOL == 'HAE97' else split_after(t)
    for x in secs:
        if x['book'] == 'S':
            n = int(x['para'])
            if n in E: T[x['id']] = first_sentence(E[n])
            else: problems.append('Summaria: no summary for § %d' % n)
for x in secs:
    if x['id'] not in T or not T[x['id']]:
        if x['kind'] == 'section' and x['margin']: T[x['id']] = first_sentence(x['margin'].split(' | ')[0], 90).rstrip('.')
        elif x['kind'] == 'section': T[x['id']] = first_words(x['html'])
T.update({k: v for k, v in {'Tit': 'Titulus' if VOL in ('HAE97', 'MAG01') else 'Titel', 'Zeug': 'Zeugnisse',
                            'Ep': 'Epistola praesidis ad respondentem', 'S.0': 'Vorrede'}.items() if k in byid})
if 'Sum' in byid: T['Sum'] = T.get('Sum') or 'Summaria'
if 'Beg' in byid: T['Beg'] = T.get('Beg') or 'Kurtzer Begriff der Vorrede'
LINK = 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA
for x in secs:
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK.format(leaf=p['leaf'])
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
json.dump({'sections': secs, 'rows': [], 'titles': T, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(VOL, len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup)
print('side notes', sum(len(v) for v in margins.values()), 'notes', sum(len(v) for v in notes.values()), 'titles', len(T))
L = sorted((len(plain(x['html'])), x['id']) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
print('problems:', len(problems)); [print(' ', m) for m in problems]
