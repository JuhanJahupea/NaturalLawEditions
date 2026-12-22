# ver24_data.py <out data.json>: Grotius, De veritate religionis christianae, ed. Le Clerc (The Hague: Vaillant & Prevost
# 1724), from the page transcription (texts/grotius-de-veritate-1724/VER24.json; work/tr/VER24 before export) to a working-edition
# data.json for tools/convert_grotius_de_veritate_1724.py.
#  - Units: Tit (the title page); Ded (Le Clerc's dedication "Veritatis et virtutis amantibus", 1724); Lect.1 (his address to the
#    reader of 1709) and Lect.2 (its additions of 1717 and 1724, from "EIDEM"); Big (Grotius's dedication to Jérôme Bignon, 1639);
#    Anal (the Analysis, the list of the sections); I.1 ... VI.n (the sections of Grotius's six books); III.Add (the "Addenda a
#    superioribus notis" at the end of Book III); Typ (the printer's address); Loca.1 ... (the Loca praetermissa, one unit for
#    each page reference "Pag. n", its margin); El.1 ... (Le Clerc, De eligenda inter dissentientes Christianos sententia);
#    In.1 ... (Le Clerc, Contra indifferentiam religionum); Test.0 (the address to the reader of the testimonies) and Test.1 ...
#    (the letters).
#  - Titles: a book's heading; a section's heading without its number ("§ VI. Deum esse aeternum ..." gives "Deum esse
#    aeternum ..."). The heading lines are not in the unit's text.
#  - Notes (Grotius's annotations and Le Clerc's notes, the latter signed "Clericus" or "Idem"): each with the unit that holds its
#    call. The print numbers the notes of each opening (pages 2k and 2k + 1) from 1 and sets a note on either page of the opening,
#    before or after its call. A note is matched to the first open call with its number in the same opening, else in the opening
#    before (a numbered note run on); else it waits for its call later in the opening. A note marked "cont" continues the note before
#    it. A note without a call goes with the unit of the note before it; the problems list it.
#    Calls are set in the text as superior figures before their word, as printed.
#  - Reading text: long s as s, line-end hyphens joined, italics kept, catchwords dropped.
#  - Page numbers as printed; the front matter has none (its scan in brackets).
#  - The Naples scan lacks pp. 242 and 260. Their text and notes come from the London reprint of 1755 (texts/<id>/NOU55.json),
#    inserted after scans 275 and 292, with that copy's page breaks (volume NOU55); their opening is that of the lost page.
import sys, os, re, json, glob, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'grotius-de-veritate-1724'
VOL = 'VER24'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
SCANS = list(range(5, 210)) + list(range(224, 417))
def _helpers(fn, names):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read(); ns = {'re': re, 'html': html}
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
esc, _reading, balance = _helpers('off73_data.py', ('esc', 'reading', 'balance'))
flat_i, = _helpers('car24_data.py', ('flat_i',))
SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
def reading(t):
    t = re.sub(r'(\w+)-\n<i>', r'<i>\1-\n', t); t = re.sub(r'-</i>\n(\w+)', r'-\n\1</i>', t)
    t = flat_i(_reading(t))
    return re.sub(r' +([,.;:?!])', r'\1', t)
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(s): return sum(ROM[c] * (-1 if i + 1 < len(s) and ROM[s[i + 1]] > ROM[c] else 1) for i, c in enumerate(s))
BOOKS = {'LIBER %d' % i: r for i, r in enumerate(['I', 'II', 'III', 'IV', 'V', 'VI'], 1)}
BOOKS.update({'ELIGENDA': 'El', 'INDIFFERENTIA': 'In'})
def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    if os.path.exists(f): P = sorted(json.load(open(f))['pages'], key=lambda p: SCANS.index(int(p['scan'])))
    else: P = [json.load(open(WORK + '/tr/%s/s%04d.json' % (VOL, s))) for s in SCANS if os.path.exists(WORK + '/tr/%s/s%04d.json' % (VOL, s))]
    # the pages the Naples scan lacks (1724 pp. 242 and 260), from the London reprint of 1755 (texts/<id>/NOU55.json)
    sup = collections.defaultdict(list)
    for q in json.load(open(os.path.join(ROOT, 'texts', TID, 'NOU55.json')))['pages']: sup[q['after']].append(q)
    out = []
    for p in P:
        out.append(p); out += sup.get(int(p['scan']), [])
    return out
blocks = collections.OrderedDict(); titles = {}; problems = []
NBASE = 0xF0000; NOTES = []   # notes: {'mark', 'text', 'unit'}; a call is a private character NBASE + index in the text
def put(key, text, vol, s, printed):
    x = blocks.setdefault(key, {'raw': [], 'pages': []})
    if not x['pages'] or (x['pages'][-1]['vol'], x['pages'][-1]['scan']) != (vol, s):
        if x['raw']: x['raw'].append(('pb', vol, s, printed))
        x['pages'].append({'vol': vol, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][2:] == (vol, s): x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, vol, s)
    else: x['raw'].append(('t', text, vol, s))
key = None; mode = None; book = None; head = []; open_calls = []; waiting = []; last_note = None; loca = 0; lect2 = False
cur_op = None; prev_n = None
def tail(w):   # a note whose call never came: with the unit of the note before it
    NOTES[w]['tail'] = True; NOTES[w]['unit'] = NOTES[w - 1]['unit'] if w else key
    problems.append('scan %d: note %s has no call; with %s' % (NOTES[w]['scan'], NOTES[w]['mark'], NOTES[w]['unit']))
for p in pages():
    s = int(p['scan']); body = p.get('body', ''); vol = p.get('vol', VOL)
    # the opening (verso and recto, pages 2k and 2k + 1): the print numbers the notes of each opening from 1, and sets a note on
    # either page of it, before or after its call; a note that runs on to the next opening continues there ("cont")
    n = p.get('for') or (p.get('page') or '').strip()
    if re.fullmatch(r'\d+', n):
        n = int(n)
        if prev_n and n < prev_n: n += 100 * round((prev_n - n) / 100)   # "141" for 241, "159" for 259
        prev_n = n; op = n // 2
    else: op = -s   # an unnumbered page is an opening of its own
    if op != cur_op:
        for w in [w for w in waiting if NOTES[w]['op'] != op]: waiting.remove(w); tail(w)
        for j in [j for j in open_calls if NOTES[j]['op'] not in (op, op - 1)]:
            open_calls.remove(j); problems.append('scan %d: call %s in %s has no note' % (NOTES[j]['scan'], NOTES[j]['mark'], NOTES[j]['unit']))
        cur_op = op
    printed = (p.get('page') or '').strip() or '[%d]' % s
    if vol != VOL: printed = '%s (1755 p. %s)' % (p['for'], p['page'])   # a lost page of 1724, from the 1755 reprint
    lines = body.split('\n')
    for i, ln in enumerate(lines, 1):
        st = ln.strip()
        m = re.match(r'<<([A-Z§ ]+?)(?: (\d+))?>>$', st)
        if m:
            k, n = m.group(1), m.group(2)
            if k == 'TITULUS': key = 'Tit'; mode = 'TEXT'
            elif k == 'DEDICATIO': key = 'Ded'; mode = 'TEXT'
            elif k == 'LECTORI': key = 'Lect.1'; mode = 'TEXT'
            elif k == 'BIGNONIO': key = 'Big'; mode = 'TEXT'
            elif k == 'ANALYSIS': key = 'Anal'; mode = 'TEXT'
            elif k == 'TYPOGRAPHUS': key = 'Typ'; mode = 'TEXT'
            elif k == 'LOCA': key = None; mode = 'LH'
            elif k == 'PAG': loca += 1; key = 'Loca.%d' % loca; mode = 'TEXT'; titles[key] = 'Pag. %s' % n
            elif k == 'TESTIMONIA': key = 'Test.0'; mode = 'TH'; book = 'Test'; head = []
            elif k == 'T': key = 'Test.%s' % n; mode = 'TEXT'
            elif k in BOOKS or (k == 'LIBER' and 'LIBER %s' % n in BOOKS):
                book = BOOKS[k if k in BOOKS else 'LIBER %s' % n]; key = None; mode = 'BH'; head = []
            elif k == '§':
                key = '%s.%s' % (book, n); mode = 'SH'; head = []
                if key in blocks: problems.append('scan %d: § %s of %s again' % (s, n, book))
            elif k == 'P': pass
            else: problems.append('scan %d: marker %s' % (s, st))
            continue
        if not st: continue
        if mode == 'BH':   # a book's heading lines, to its first § marker
            titles[book] = (titles.get(book, '') + '\n' + ln).strip(); continue
        if mode == 'LH': continue   # "LOCA PRÆTERMISSA."
        if mode == 'SH':   # the § heading: "§ VI. <i>Deum esse ...</i>", to the line its italics close
            head.append(ln)
            h = '\n'.join(head)
            if h.count('<i>') <= h.count('</i>') and (h.count('<i>') or not re.match(r'§', st)) and not h.rstrip().endswith('-'):
                t = re.sub(r'^§\s*([IVXLC]+)\s*\.\s*', '', h.strip())
                r = re.match(r'§\s*([IVXLC]+)', h)
                if r and str(rom(r.group(1))) != key.split('.')[1]: problems.append('scan %d: %s printed %s' % (s, key, r.group(0)))
                titles[key] = t; mode = 'TEXT'
            continue
        if mode == 'TH':   # the heading of the testimonies, to its first line of text
            if re.search(r'[a-zſ]{3}', re.sub(r'<[^>]+>', '', st)) and len(head) >= 2 and not st.isupper():
                mode = 'TEXT'; titles['Test'] = ' '.join(head)
            else: head.append(st); continue
        if key is None: problems.append('scan %d: text outside a unit: %s' % (s, st[:40])); continue
        if key == 'Lect.1' and re.match(r'EIDEM\b', st): key = 'Lect.2'
        if key.startswith('III.') and re.match(r'(<i>)?ADDENDA (A )?S[UV]PERIORIB[UV]S NOTIS', st): key = 'III.Add'; titles[key] = 'Addenda superioribus notis'; put(key, st, vol, s, printed); continue
        def call(mm):
            w = next((w for w in waiting if NOTES[w]['mark'] == mm.group(1)), None)
            if w is not None:   # its note stood before it in the opening
                waiting.remove(w); NOTES[w]['unit'] = key; return chr(NBASE + w)
            NOTES.append({'mark': mm.group(1), 'text': None, 'unit': key, 'scan': s, 'op': op}); open_calls.append(len(NOTES) - 1)
            return chr(NBASE + len(NOTES) - 1)
        ln = re.sub(r'\[\^([0-9*]+)\]', call, ln)
        put(key, ln, vol, s, printed)
    for nt in p.get('notes', []):
        mk = str(nt.get('mark', '')).strip(); tx = nt.get('text', '')
        if mk == 'cont':
            if last_note is None: problems.append('scan %d: a continued note with no note before it' % s); continue
            a = NOTES[last_note]['text'] or ''
            if a.count('<i>') > a.count('</i>') and tx.lstrip().startswith('<i>'): tx = tx.lstrip()[3:]
            NOTES[last_note]['text'] = (a[:-1] + tx.lstrip()) if re.search(r'\w-$', a) else (a + ' ' + tx).strip(); continue
        if mk.startswith('Ad Not'):   # the addenda to the notes of Book III (scan 224)
            NOTES.append({'mark': mk, 'text': tx, 'unit': 'III.Add', 'scan': s, 'op': op}); last_note = len(NOTES) - 1; continue
        j = next((j for j in open_calls if NOTES[j]['mark'] == mk and NOTES[j]['op'] == op), None)
        if j is None: j = next((j for j in open_calls if NOTES[j]['mark'] == mk), None)   # a numbered note run on from the opening before
        if j is None:   # its call follows in the opening
            NOTES.append({'mark': mk, 'text': tx, 'unit': key, 'scan': s, 'op': op}); waiting.append(len(NOTES) - 1); last_note = len(NOTES) - 1; continue
        open_calls.remove(j); NOTES[j]['text'] = tx; last_note = j
for w in waiting: tail(w)
for j in open_calls: problems.append('scan %d: call %s in %s has no note' % (NOTES[j]['scan'], NOTES[j]['mark'], NOTES[j]['unit']))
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
    return re.sub(r'<i></i>', '', re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out))
def title(v): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', reading(v.strip()))).strip()
titles = {k: title(v) for k, v in titles.items()}
def note_html(t): return balance(esc(flat_i(re.sub(r'\s+', ' ', t.replace('ſ', 's')).strip())))
secs = []; byunit = collections.defaultdict(list)
for j, nt in enumerate(NOTES):
    if nt.get('tail') or nt['mark'].startswith('Ad Not'): byunit[nt['unit']].append(j)
for k, x in blocks.items():
    h = to_html(x); notes = []
    def take(m):
        j = ord(m.group(0)) - NBASE; nt = NOTES[j]
        if nt['text'] is None: return ''
        notes.append(j); return nt['mark'].translate(SUP)
    h = re.sub('[\U000F0000-\U000FFFFF]', take, h)
    h = re.sub(r'([⁰¹²³⁴⁵⁶⁷⁸⁹*]+) +', r'\1', h).strip()
    notes += byunit.get(k, [])
    div, n = (k.split('.') + ['0'])[:2]
    kind = {'Tit': 'title', 'Anal': 'contents'}.get(k, 'section')
    secs.append({'id': k, 'book': div, 'chap': '0', 'para': n, 'kind': kind, 'html': h, 'pages': x['pages'],
                 'notes': [{'mark': NOTES[j]['mark'], 'html': note_html(NOTES[j]['text'])} for j in notes],
                 'margin': '', 'citedBy': []})
    if not re.fullmatch(r'\d+', n): secs[-1]['unnumbered'] = True
for k in [x['id'] for x in secs if x['id'] not in titles]:
    titles[k] = {'Tit': 'Titulus', 'Ded': 'Veritatis et virtutis amantibus', 'Lect.1': 'Lectori', 'Lect.2': 'Eidem', 'Big': 'Hieronymo Bignonio',
                 'Anal': 'Analysis', 'Typ': 'Typographus lectori', 'Test.0': 'Lectori'}.get(k, '')
LINK = {'VER24': 'https://archive.org/details/bub_gb_yT1XXJjh-24C/page/n{leaf}/mode/1up',
        'NOU55': 'https://archive.org/details/hugogrotiusdeve00clergoog/page/n{leaf}/mode/1up'}
for x in secs:
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK[p['vol']].format(leaf=p['leaf'])
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup)
print('notes', sum(len(x['notes']) for x in secs), 'of', len(NOTES), '; titles', len(titles))
L = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
print('problems:', len(problems)); [print(' ', m) for m in problems[:80]]
