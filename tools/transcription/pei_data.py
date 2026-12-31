# pei_data.py <out data.json>: Pufendorf, Einleitung zu der Historie der vornehmsten Reiche und Staaten (Frankfurt am Main 1682),
# from the page transcription (texts/pufendorf-einleitung-1682/PEI82.json; work/pufendorf_einleitung/tr/PEI82 before export) to a
# working-edition data.json for tools/convert_pufendorf_einleitung_1682.py.
#  - Units: Tit (the title page, scan 7); Ded (the publisher Friedrich Knoch's dedication to Ernst Ludwig, hereditary prince of
#    Hessen, scans 9-22); Vorr (Pufendorf's Vorrede "An den Günstigen Leser", scans 23-30); C.c.n (chapter c, 1-12, § n: the
#    248 §§, numbered as the sequence requires; three §§ carry a wrong number in the print, scans 139, 638, 795); Reg (the
#    Register, scans 927-939); Err (the Errata, scan 940).
#  - Titles: C (the heading of the work on p. 1), C.c (the chapter headings), Vorr (its heading); each § takes its first side
#    note, a § without one its first words.
#  - Side notes: all of a unit's, in order, as plain text joined by " | " (margin). A note set beside a marker line or a heading
#    line goes with the next line of text.
#  - Reading text: long s as s, line-end hyphens joined (a hyphen before a capital kept: "Erb-Printz"), no space before a comma,
#    colon, semicolon, question or exclamation mark or before a virgule, one space after; "ꝛc.", umlauts, tildes, the print's
#    spelling and misprints and italics as printed; roman type among Fraktur not marked. Running heads, signatures and
#    catchwords left out. The Register: a paragraph for each entry (a line that ends in a page number ends the entry).
#  - Fixes: tools/transcription/pei_fix.py apply() on each page as it is read (17 side-note words divided at a line end without
#    a hyphen, two Register entries run together, one word order in C.8.7).
#  - Pages: printed page numbers; a wrong one with the right number after it ("142 [242]"); the unnumbered front matter by its
#    scan in brackets ("[9]"). Links to the DTA's image of the page.
import sys, os, re, json, glob, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pei_fix   # corrections the open problems settled (2026-12-30): side-note line ends, the Register's spaces, a word order
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1]
TID = 'pufendorf-einleitung-1682'
VOL = 'PEI82'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
LINK = 'https://www.deutschestextarchiv.de/media/images/pufendorf_einleitung_1682/pufendorf_einleitung_1682_{facs}_1600px.jpg'
def _helpers(fn, names):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read(); ns = {'re': re, 'html': html}
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
esc, balance = _helpers('off73_data.py', ('esc', 'balance'))
flat_i, = _helpers('car24_data.py', ('flat_i',))
LOW = r'(?=[a-zäöüßàâçéèêëîïôûùæœ\u0300-\u036f])'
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
    s = re.sub(r'/ ([)\]])', r'/\1', s)
    return re.sub(r'([,;:])(?=(?:<i>)?[A-Za-zäöüÄÖÜæœÆŒ])', r'\1 ', s)
def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else \
        [json.load(open(x)) for x in sorted(glob.glob(os.path.join(ROOT, 'work', 'pufendorf_einleitung', 'tr', VOL, 's*.json')))]
    return [pei_fix.apply(p) for p in sorted(P, key=lambda p: int(p['scan']))]
problems = []
blocks = collections.OrderedDict(); titles = {}; margins = collections.defaultdict(list); order = []
def printed_of(p):
    s = int(p['scan']); pg = (p.get('page') or '').strip()
    if not pg: return '[%d]' % s
    if 31 <= s <= 925 and pg != str(s - 30): return '%s [%d]' % (pg, s - 30)
    return pg
def put(key, text, s, printed):
    x = blocks.setdefault(key, {'raw': [], 'pages': []})
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed, 'facs': '%04d' % s})
    if text == '\x01':
        if x['raw'] and any(r[0] == 't' for r in x['raw']): x['raw'].append(('t', '\x01', VOL, s))
        return
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s and x['raw'][-1][1] != '\x01': x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))
key = None; mode = None; hkey = None; chap = 0; para = False; pending = []
def open_unit(k):
    global key, para
    key = k; para = False
    assert k not in order, k
    order.append(k)
for p in pages():
    s = int(p['scan']); pr = printed_of(p)
    if p.get('kind') == 'blank': continue
    lines = p.get('body', '').split('\n')
    mg = collections.defaultdict(list)
    for m in p.get('margin', []):
        if isinstance(m, dict) and m.get('text'): mg[min(len(lines), max(1, int(m.get('line') or 1)))].append(m['text'])
    for i, ln in enumerate(lines, 1):
        st = ln.strip()
        pending += mg.get(i, [])
        m = re.match(r'<<([A-ZÄÖÜ§]+)(?: (\d+))?>>$', st)
        if m:
            k, n = m.group(1), (int(m.group(2)) if m.group(2) else None)
            if k == 'TITULUS': open_unit('Tit'); mode = 'TEXT'
            elif k == 'DEDICATIO': open_unit('Ded'); mode = 'TEXT'
            elif k == 'VORREDE': open_unit('Vorr'); mode = 'HV'; titles['Vorr'] = ''
            elif k == 'UEBERSCHRIFT': mode = 'H'; hkey = 'C'; titles['C'] = ''
            elif k == 'CAP': chap = n; mode = 'H'; hkey = 'C.%d' % n; titles[hkey] = ''
            elif k == '§':
                open_unit('C.%d.%d' % (chap, n)); mode = 'TEXT'
                r = re.match(r'§\s*\.?\s*(\d+)\s*\.?', re.sub(r'</?i>', '', lines[i].strip() if i < len(lines) else ''))
                if not r: problems.append('scan %d: § %d opens without its number' % (s, n))
                elif int(r.group(1)) != n: problems.append('scan %d: § %d printed "%s"' % (s, n, r.group(0)))
            elif k == 'REGISTER': open_unit('Reg'); mode = 'HR'; titles['Reg'] = ''
            elif k == 'ERRATA': open_unit('Err'); mode = 'HE'; titles['Err'] = ''
            elif k == 'P': para = True
            else: problems.append('scan %d: marker %s' % (s, st))
            continue
        if not st: continue
        if mode == 'H':   # the heading of the work or of a chapter, up to the next marker
            titles[hkey] += '\n' + ln; continue
        if mode == 'HV':  # "Vorrede/ An den Günstigen Leser."
            titles['Vorr'] += '\n' + ln
            if re.search(r'Le[ſs]er\.$', st): mode = 'TEXT'
            continue
        if mode == 'HR':  # "Register/ Der vornehmsten Sachen."
            titles['Reg'] += '\n' + ln
            if re.search(r'Sachen\.$', st): mode = 'TEXT'
            continue
        if mode == 'HE':
            titles['Err'] = ln; mode = 'TEXT'; continue
        if key is None: continue
        if pending: margins[key].extend(pending); pending = []
        if key == 'Reg':   # one paragraph per entry: a line that ends in a page number ends it; a letter heading stands alone
            prev = blocks.get('Reg', {}).get('raw', [])
            last = next((r[1] for r in reversed(prev) if r[0] == 't'), '')
            lastln = last.split('\n')[-1].strip() if last else ''
            if lastln and (re.search(r'\d[.,]?$', lastln) or re.fullmatch(r'[A-ZÄÖÜ]\.', lastln) or re.fullmatch(r'[A-ZÄÖÜ]\.', st)): para = True
        if para: put(key, '\x01', s, pr); para = False
        put(key, ln, s, pr)
    if pending and key: margins[key].extend(pending); pending = []
# ---------- html ----------
def margin_text(t):
    t = re.sub(r'</?i>', '', t).replace('ſ', 's')
    t = re.sub(r'(\w)-\s*\n\s*(?=[a-zäöüß])', r'\1', t)
    t = re.sub(r'-\s*\n\s*', '-', t)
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
            w = re.match(r'(<i>)?([\w\u0300-\u036f]+)((?:</i>)?[/.,;:?!)]*)(.*)', t.lstrip(), re.S)
            if w and w.group(2)[:1].islower():
                # the word ends on the new page: the break goes after it and the punctuation that follows it ("ma-|chen/ daß")
                ital = bool(m.group(2) and w.group(1)) and '</i>' not in w.group(3)
                close = '</i>' if m.group(2) and not w.group(1) else ''
                punct = w.group(3); rest = w.group(4).lstrip()
                if w.group(1) and not m.group(2) and '</i>' not in punct: rest = '<i>' + rest
                if w.group(1) and not m.group(2) and '</i>' in punct: punct = punct.replace('</i>', '')
                out = out[:m.start(1) + 1] + w.group(2) + close + punct + ('</i> \x00%d\x00 <i>' if ital else ' \x00%d\x00 ') % k + rest; continue
            out = out.rstrip() + ' \x00%d\x00 ' % k
        out += t if out.endswith((' ', '\x01')) or not out else ' ' + t
    out = flat_i(re.sub(r'[ \t\n]+', ' ', out).strip())
    out = re.sub(r'<i></i>', '', re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out))   # one space, before the break
    out = re.sub(r'  +', ' ', out)
    out = re.sub(r'^[\s\x01]+|[\s\x01]+$', '', re.sub(r'\s*\x01\s*', '\x01', out))
    out = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*\x01', '\x01' + r'\1', out)
    return re.sub(r'\x01+', '<span class="para"></span>', out)
def plain(h):
    h = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
secs = []
for k in order:
    x = blocks[k]; h = to_html(x)
    parts = k.split('.')
    div, chp, n = (parts[0], parts[1], parts[2]) if len(parts) == 3 else (k, '0', '0')
    kind = {'Tit': 'title', 'Ded': 'front', 'Vorr': 'front', 'Reg': 'index', 'Err': 'errata'}.get(k, 'section')
    secs.append({'id': k, 'book': div, 'chap': chp, 'para': n, 'kind': kind, 'html': h, 'pages': x['pages'], 'notes': [],
                 'margin': ' | '.join(margin_text(t) for t in margins.get(k, [])), 'citedBy': []})
# ---------- titles ----------
def heading(v):
    v = reading(v.strip()); v = re.sub(r'<[^>]+>', '', v)
    return re.sub(r'\s+', ' ', v).strip()
T = {k: heading(v) for k, v in titles.items()}
def first_words(h, n=80):
    t = re.sub(r'^§\.?\s*\d+\s*\.\s*', '', plain(h))
    t = re.sub(r'^([A-ZÄÖÜ])([A-ZÄÖÜ])(?=[a-zäöü])', lambda m: m.group(1) + m.group(2).lower(), t)
    m = re.match(r'(.{12,}?[.?!;])(\s|$)', t); t = m.group(1) if m else t
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + ' …'
for x in secs:
    if x['kind'] == 'section':
        T[x['id']] = x['margin'].split(' | ')[0].rstrip('.') if x['margin'] else first_words(x['html'])
T.update({'Tit': 'Titelblatt', 'Ded': 'Widmung an Ernst Ludwig, Erbprinz zu Hessen'})
for x in secs:
    for p in x['pages']: p['z'] = LINK.format(facs=p['facs'])
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
NSEC = [20, 20, 10, 36, 29, 22, 10, 22, 12, 18, 8, 41]
for c, nn in enumerate(NSEC, 1):
    got = [int(x['para']) for x in secs if x['book'] == 'C' and x['chap'] == str(c)]
    if got != list(range(1, nn + 1)): problems.append('chapter %d: §§ %s' % (c, got))
json.dump({'sections': secs, 'rows': [], 'titles': T, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup)
print('side notes', sum(len(v) for v in margins.values()), 'titles', len(T), 'pages', sum(len(x['pages']) for x in secs),
      'paragraph marks', sum(x['html'].count('class="para"') for x in secs))
L = sorted((len(plain(x['html'])), x['id']) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
print('problems:', len(problems)); [print(' ', m) for m in problems]
