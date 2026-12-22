# bay_data.py <out data.json>: Bayle, Commentaire philosophique (1686-1688), from the page transcription
# (texts/bayle-commentaire-1686/<VOL>.json; work/tr/<VOL> before export) to a working-edition data.json for tools/convert_bayle.py.
#   BAY86A: tome I (1686): title (TitA), Le Libraire au lecteur (Lib), Discours préliminaire (Disc), the table of tomes I-II (TabA),
#           Part I (I). BAY86B: tome II (1686): title (TitB), Part II (II). BAY87: Part III (1687): title (TitC), the author's
#           letter to his publisher (Let), the preface (PrC), Part III (III), its table (TabC). BAY88: the Suplément (1688): title
#           (TitD), the preface (PrD), the table of chapters and articles (TabD), the Supplement (IV, as the English calls it
#           "The Fourth Part").
#  - Units: in Parts I, II and IV a chapter's units are the print's paragraphs, numbered from 1 in the chapter ("I.3.2"); a
#    paragraph under 300 characters is joined to the next one (the last to the one before). Chapter 0 of each part is its heading
#    ("I.0.1"); Part III's chapter 0 also holds the introduction before the first extract (III.0.2 ...). In Part III each of the
#    forty extracts of Augustine is a chapter: unit 1 is Augustine's words, units 2 ... the paragraphs of Bayle's answer
#    ("III.12.1", "III.12.2"). The Discours and the two prefaces are numbered by paragraph (Disc.4). The title pages, the
#    Libraire's note and the letter are one unit each; a table is one unit per page (TabA.3).
#  - Titles: a chapter's heading without "CHAPITRE n."; the heading lines are not in the text. In Part III a chapter's title is
#    the first words of Augustine's extract.
#  - The errata: tome I's note (scan 102) says that the title of chapter X of Part II ends at "quoi qu'elle ne le faſſe pas
#    toûjours" and that the rest begins the chapter: so it is here, in roman type. Part III's erratum (scan 278) and the
#    Suplément's seventeen (scan 468) are applied (ERRATA), and the paragraph of the Suplément's p. 205 that the errata call a
#    heading is set in italics. The errata lists are left out, as are "FIN." and catchwords, signatures and running heads.
#  - Reading text: long s as s, line-end hyphens joined (kept where the hyphenated word stands in the print within a line, as
#    "plus-grand", "Jesus-Chrit"), italics kept, no space before punctuation and one after a comma, colon or semicolon; spelling,
#    accents and capitals as printed.
#  - Notes: the print's notes stand on the page of their call; each goes with the unit of its call. The note of BAY87 scan 144,
#    whose call is not printed, goes with the unit of the page's last line.
import sys, os, re, json, collections, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'bayle-commentaire-1686'
VOLS = ['BAY86A', 'BAY86B', 'BAY87', 'BAY88']
IA = {'BAY86A': 'commentairephilo01bayl', 'BAY86B': 'commentairephilo02bayl', 'BAY87': 'commentairephilo03bayl', 'BAY88': 'suplementducomme00bayl'}
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
def _helpers(fn, names):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read(); ns = {'re': re, 'html': html}
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
esc, _reading, balance = _helpers('off73_data.py', ('esc', 'reading', 'balance'))
flat_i, = _helpers('car24_data.py', ('flat_i',))
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(s): return sum(ROM[c] * (-1 if i + 1 < len(s) and ROM[s[i + 1]] > ROM[c] else 1) for i, c in enumerate(s))
def roman(n):
    out = ''
    for v, r in ((50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += r; n -= v
    return out
# the errata: (volume, page, as printed, as corrected); a string must stand once on its page
ERRATA = [
    ('BAY87', '208', 'a aimé', 'a armé'),
    ('BAY88', '11', 'ces\nraiſons de la loi', 'ces\nraions de la loi'),
    ('BAY88', '20', 'Qui répondrons', "Qu'y répondrons"),
    ('BAY88', '49', 'qui demeure dans', 'qui ne demeure dans'),
    ('BAY88', '142', 'en li-', 'en la li-'),
    ('BAY88', '157', 'allée\ndans le', 'allée à ſon lieu marqué, ſavoir\ndans le'),
    ('BAY88', '193', "l'acte de ceux qui rencontrent la véri-", "l'acte de ceux qui ſe trompent, ſe trouve dans l'acte de ceux qui rencontrent la véri-"),
    ('BAY88', '206', 'infidéle des\nobjets.', "infidéle des\nobjets tels qu'ils ſont hors de l'entendement."),
    ('BAY88', '222', 'induire\nſi celui-ci', 'induire\nque ſi celui-ci'),
    ('BAY88', '229', 'vin & de biere', 'vin ou de biere'),
    ('BAY88', '232', 'rejoit', 'rejoüit'),
    ('BAY88', '238', 'qui comman-\ndoit une', 'qui commande\nune'),
    ('BAY88', '296', 'renvoiant', 'renviant'),
    ('BAY88', '307', 'au chapitre où', 'au champ où'),
    ('BAY88', '311', 'Spinoriſme', 'Spinoziſme'),
    ('BAY88', '322', 'lui conſerve', 'lui confere'),
    ('BAY88', '349', 'apper-\nvable', 'apperce-\nvable'),
    ('BAY88', '374', 'trop ſuſpect', 'non ſuſpect'),
    ('BAY88', '205', 'Combien il importe de ne point con-\nfondre dans les actes de nôtre ame le\nmoral avec le phiſique.',
     '<i>Combien il importe de ne point con-</i>\n<i>fondre dans les actes de nôtre ame le</i>\n<i>moral avec le phiſique.</i>')]
# page numbers: misprints corrected, the first page of the Discours (unnumbered) given its number
TRUE = {('BAY86B', 24): '208', ('BAY88', 236): '164', ('BAY86A', 7): 'v'}
PART = {'BAY86A': 'I', 'BAY86B': 'II', 'BAY87': 'III', 'BAY88': 'IV'}
TIT = {'BAY86A': 'TitA', 'BAY86B': 'TitB', 'BAY87': 'TitC', 'BAY88': 'TitD'}
TAB = {'BAY86A': 'TabA', 'BAY87': 'TabC', 'BAY88': 'TabD'}
PREF = {'BAY87': 'PrC', 'BAY88': 'PrD'}
def pages():
    out = []
    for vol in VOLS:
        f = os.path.join(ROOT, 'texts', TID, vol + '.json')
        if os.path.exists(f): P = json.load(open(f))['pages']
        else: P = [json.load(open(x)) for x in sorted(__import__('glob').glob(WORK + '/tr/%s/s*.json' % vol))]
        for p in sorted(P, key=lambda p: int(p['scan'])):
            if p.get('kind') in ('blank', 'other'): continue
            p = dict(p); p['vol'] = vol; out.append(p)
    return out
P = pages()
# ---------- line-end hyphens: joined, or kept where the print has the hyphenated word within a line ----------
_all = re.sub(r'(?<=[^\W\d_]) - (?=[^\W\d_])', '-', re.sub(r'</?i>', '', '\n'.join(p.get('body', '') for p in P).replace('ſ', 's')))
_rest = re.sub(r"[^\W\d_]+-\n[^\W\d_]+", ' ', _all)
WORDS = collections.Counter(w.lower() for w in re.findall(r"(?<![\w-])[^\W\d_]+(?![\w-])", _rest))
HYPH = collections.Counter(w.lower() for w in re.findall(r"(?<![\w-])[^\W\d_]+-[^\W\d_]+(?![\w-])", _rest))
PREFIX = {'plus', 'tres', 'très', 'peut', 'eux', 'lui', 'elle', 'elles', 'celui', 'celle', 'ceux', 'celles', 'long', 'entre', 'aussi'}
CLITIC = {'il', 'ils', 'elle', 'elles', 'on', 'je', 'nous', 'vous', 'ci', 'là', 'même', 'mêmes', 'moi', 't'}
def keep(a, b):
    a, b = a.replace('ſ', 's'), b.replace('ſ', 's'); j, h = (a + b).lower(), (a + '-' + b).lower()
    if HYPH[h] and not WORDS[j]: return True
    if not HYPH[h] and not WORDS[j]: return a.lower() in PREFIX or b.lower() in CLITIC
    return False
def reading(t):
    t = re.sub(r'(?<=[^\W\d_]) - (?=[^\W\d_])', '-', t)   # "plus - fort", "a - t - on": a hyphen the first reading spaced
    t = re.sub(r"([^\W\d_]+)-((?:</i>)?\n(?:<i>)?)([^\W\d_]+)", lambda m: m.group(1) + ('\x03' if keep(m.group(1), m.group(3)) else '-') + m.group(2) + m.group(3), t)
    t = re.sub(r'(\w+)-\n<i>', r'<i>\1-\n', t); t = re.sub(r'-</i>\n(\w+)', r'-\n\1</i>', t)
    t = re.sub(r'\x03((?:</i>)?)\n((?:<i>)?)', lambda m: '-' + ('' if m.group(1) and m.group(2) else m.group(1) + m.group(2)), t)
    t = flat_i(_reading(t))
    t = re.sub(r' +([,.;:?!])', r'\1', t)
    return re.sub(r'([,;:])(?=(?:<i>)?[^\W\d_]|&)', r'\1 ', t)
# ---------- the state machine ----------
blocks = collections.OrderedDict(); titles = {}; problems = []; nerr = 0
NBASE = 0xF0000; NOTES = []
def put(key, text, vol, s, printed):
    x = blocks.setdefault(key, {'raw': [], 'pages': []})
    if not x['pages'] or (x['pages'][-1]['vol'], x['pages'][-1]['scan']) != (vol, s):
        if x['raw']: x['raw'].append(('pb', vol, s, printed))
        x['pages'].append({'vol': vol, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][2:] == (vol, s): x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, vol, s)
    else: x['raw'].append(('t', text, vol, s))
def para(key, vol, s, printed):
    if key in blocks: put(key, '\x01', vol, s, printed)
key = None; mode = None; head = []; part = None; tabn = 0
for p in P:
    vol = p['vol']; s = int(p['scan']); body = p.get('body', '')
    pg = (p.get('page') or '').strip()
    printed = TRUE.get((vol, s), pg) or '[%d]' % s
    for v0, pa, a0, b0 in ERRATA:
        if (v0, pa) != (vol, printed): continue
        if body.count(a0) == 1: body = body.replace(a0, b0); nerr += 1
        else: problems.append('%s scan %d (p. %s): erratum %r found %d times' % (vol, s, pa, a0, body.count(a0)))
    if p.get('kind') == 'table' and key and key.startswith('Tab'):   # a table: one unit per page
        tabn += 1; key = '%s.%d' % (TAB[vol], tabn)
    calls_here = []
    lines = body.split('\n')
    for i, ln in enumerate(lines):
        st = ln.strip()
        m = re.match(r'<<([A-Z]+)(?: (\d+))?>>$', st)
        if m:
            k, n = m.group(1), m.group(2)
            nxt = next((x.strip() for x in lines[i + 1:] if x.strip()), '')
            if k == 'TITULUS': key = TIT[vol]; mode = 'TEXT'; titles[key] = 'Titre'
            elif k == 'LIBRAIRE': key = 'Lib'; mode = 'HEAD'; head = []
            elif k == 'DISCOURS': key = 'Disc'; mode = 'HEAD'; head = []
            elif k == 'LETTRE': key = 'Let'; mode = 'HEAD'; head = []
            elif k == 'PREFACE': key = PREF[vol]; mode = 'HEAD'; head = []
            elif k == 'TABLE': tabn = 1; key = '%s.%d' % (TAB[vol], tabn); mode = 'TAB'
            elif k == 'PARTIE': part = PART[vol]; key = '%s.0' % part; mode = 'PHEAD'; titles[key] = {'I': 'Première partie', 'II': 'Seconde partie', 'III': 'Troisième partie', 'IV': 'Suplément'}[part]
            elif k == 'CHAP': key = '%s.%s' % (part, n); mode = 'CH'; head = []
            elif k == 'AUG': key = 'III.%s.A' % n; mode = 'AH'; head = []
            elif k == 'REPONSE': key = 'III.%s' % key.split('.')[1]; mode = 'RH'
            elif k == 'ERRATA': key = None; mode = 'SKIP'
            elif k == 'H':
                if mode == 'TAB' or mode == 'PHEAD' or mode == 'AH': pass
                elif re.fullmatch(r'F\s*I\s*N\.?', nxt): mode = 'SKIP'
                elif nxt == 'ERRATA.': key = None; mode = 'SKIP'
                elif mode == 'TEXT': para(key, vol, s, printed)   # a heading within the text: a paragraph of its own
            elif k == 'P':
                if mode == 'TEXT': para(key, vol, s, printed)
                elif mode == 'PHEAD': para(key, vol, s, printed); mode = 'TEXT'
                elif mode == 'HEAD': titles[key] = '\n'.join(head); mode = 'TEXT'
                elif mode == 'CH':
                    h = '\n'.join(head)
                    if key == 'II.10':   # the errata of tome I: the title ends at "toûjours"; the rest begins the chapter, in roman
                        a, b = h.split('jours.', 1); h = a + 'jours.</i>'
                        for x in re.sub(r'</?i>', '', b).strip().split('\n'): put(key, x, vol, s, printed)
                        para(key, vol, s, printed)
                    titles[key] = h; mode = 'TEXT'
                    if len(head) > 12: problems.append('%s scan %d: heading of %s has %d lines' % (vol, s, key, len(head)))
                elif mode == 'AH': mode = 'AUG'
                elif mode == 'RH': mode = 'TEXT'
            else: problems.append('%s scan %d: marker %s' % (vol, s, st))
            continue
        if not st or mode == 'SKIP': continue
        if mode == 'HEAD': head.append(ln); continue
        if mode == 'CH':
            if not head and re.match(r'CHAPI[TR]+E\b|CHAP\.', st):
                r = re.search(r'\b([IVXL]+)\b', st)
                if r and str(rom(r.group(1))) != key.split('.')[1]: problems.append('%s scan %d: chapter %s printed %s' % (vol, s, key, st))
                continue
            head.append(ln); continue
        if mode == 'AH':
            if re.fullmatch(r'[IVXL]+\.?', st):
                if str(rom(st.rstrip('.'))) != key.split('.')[1]: problems.append('%s scan %d: extract %s printed %s' % (vol, s, key, st))
                continue
            if re.match(r'PAROLES DE S', st): continue
            mode = 'AUG'
        if mode == 'RH':
            if re.fullmatch(r'R[EÉ]PONSE\.?', st): continue
            mode = 'TEXT'
        if key is None: problems.append('%s scan %d: text outside a unit: %s' % (vol, s, st[:40])); continue
        def call(mm):
            NOTES.append({'mark': mm.group(1), 'text': None, 'key': key, 'vol': vol, 'scan': s}); calls_here.append(len(NOTES) - 1)
            return chr(NBASE + len(NOTES) - 1)
        ln = re.sub(r'\[\^([^\]]+)\]', call, ln)
        put(key, ln, vol, s, printed)
    for nt in p.get('notes', []):
        mk = str(nt.get('mark', '')).strip(); tx = nt.get('text', '')
        j = next((j for j in calls_here if NOTES[j]['mark'] == mk and NOTES[j]['text'] is None), None)
        if j is None:   # no call on the page: with the page's last line
            problems.append('%s scan %d: note %s has no call; with %s' % (vol, s, mk, key))
            NOTES.append({'mark': mk, 'text': tx, 'key': key, 'vol': vol, 'scan': s, 'tail': True})
            put(key, chr(NBASE + len(NOTES) - 1), vol, s, printed)
        else: NOTES[j]['text'] = tx
    for j in calls_here:
        if NOTES[j]['text'] is None: problems.append('%s scan %d: call %s has no note' % (vol, s, NOTES[j]['mark']))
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
            k = x.pop('_hold'); m = re.search(r'([^\W\d_]+)-\s*(</i>)?\s*$', out)
            w = re.match(r'(<i>)?([\w\u0300-\u036f]+)(.*)', t.lstrip(), re.S)
            if m and w and (w.group(2)[:1].islower() or keep(m.group(1), w.group(2))):
                ital = bool(m.group(2) and w.group(1))
                close = '</i>' if m.group(2) and not w.group(1) else ''
                rest = w.group(3).lstrip()
                if w.group(1) and not m.group(2): rest = '<i>' + rest
                hy = '-' if keep(m.group(1), w.group(2)) else ''
                out = out[:m.end(1)] + hy + w.group(2) + close + ('</i> \x00%d\x00 <i>' if ital else ' \x00%d\x00 ') % k + rest; continue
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
SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
def plain_len(h): return len(re.sub(r'<[^>]+>', '', h))
def note_html(t): return balance(esc(flat_i(re.sub(r'\s+', ' ', reading(t)).strip())))
secs = []; count = collections.Counter(); prevpage = {}
for k, x in blocks.items():
    h = to_html(x); first = x['pages'][0]
    single = k in TIT.values() or k in ('Lib', 'Let') or k.startswith('Tab') or k.endswith('.A') or re.fullmatch(r'[IV]+\.0', k) and not k.startswith('III')
    parts = [h.replace('\x01', ' ')] if single else [q for q in h.split('\x01') if q.strip()]
    if k == 'III.0':   # the heading of Part III, then the introduction
        parts = [q for q in h.split('\x01') if q.strip()]; head0 = parts.pop(0)
    merged = []
    for q in parts:
        if merged and plain_len(merged[-1]) < MIN: merged[-1] = merged[-1] + ' ' + q
        else: merged.append(q)
    if len(merged) > 1 and plain_len(merged[-1]) < MIN: last = merged.pop(); merged[-1] = merged[-1] + ' ' + last
    if k == 'III.0': merged.insert(0, head0)
    prev = dict(first)
    for q in merged:
        pbs = [(mm.group(1), int(mm.group(2)), mm.group(3)) for mm in PBRX.finditer(q)]
        lead = re.match(r'\s*(<span class="pb"[^>]*>[^<]*</span>)\s*', q)
        pg = [] if lead else [prev]
        pg += [{'vol': a, 'scan': b, 'printed': c} for a, b, c in pbs]
        if pbs: prev = pg[-1]
        if k.endswith('.A'): ch = k[:-2]
        else: ch = k
        if single and not k.endswith('.A') and not re.fullmatch(r'[IV]+\.0', k): uid, div, chap, n = k, k.split('.')[0], '0', (k.split('.') + ['0'])[1]
        else:
            count[ch] += 1
            if '.' in ch and ch.split('.')[0] in PART.values(): uid = '%s.%d' % (ch, count[ch]); div, chap = ch.split('.'); n = str(count[ch])
            else: uid = '%s.%d' % (ch, count[ch]); div, chap, n = ch, '0', str(count[ch])
        notes = []
        def take(mm):
            j = ord(mm.group(0)) - NBASE; nt = NOTES[j]
            if nt['text'] is None: return ''
            notes.append(j); return '' if nt.get('tail') else (nt['mark'].translate(SUP) if nt['mark'].isdigit() else nt['mark'])
        q = re.sub('[\U000F0000-\U000FFFFF]', take, q)
        q = re.sub(r'([⁰¹²³⁴⁵⁶⁷⁸⁹*]+) +(?=[,.;:])', r'\1', q).strip()
        kind = 'title' if k in TIT.values() else 'contents' if k.startswith('Tab') else 'section'
        secs.append({'id': uid, 'book': div, 'chap': chap, 'para': n, 'kind': kind, 'html': balance(q.strip()), 'pages': pg,
                     'notes': [{'mark': NOTES[j]['mark'], 'html': note_html(NOTES[j]['text'])} for j in notes], 'margin': '', 'citedBy': []})
# titles of Part III's chapters: the first words of Augustine's extract
for x in secs:
    if x['book'] == 'III' and x['chap'] != '0' and x['para'] == '1':
        w = re.sub(r'<[^>]+>', '', x['html']).split()
        titles['III.%s' % x['chap']] = 'Paroles de S. Augustin %s. %s' % (roman(int(x['chap'])), ' '.join(w[:9]) + ('…' if len(w) > 9 else ''))
for k, v in {'TitA': 'Titre (tome I, 1686)', 'TitB': 'Titre (tome II, 1686)', 'TitC': 'Titre (troisième partie, 1687)', 'TitD': 'Titre (Suplément, 1688)',
             'TabA': 'Table des matières (tomes I–II)', 'TabC': 'Table des matières (troisième partie)', 'TabD': 'Table des chapitres et des articles (Suplément)'}.items():
    titles[k] = v
for x in secs:
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA[p['vol']], p['leaf'])
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup)
print('errata applied', nerr, 'of', len(ERRATA), '; notes', sum(len(x['notes']) for x in secs), 'of', len(NOTES), '; titles', len(titles))
L = sorted(plain_len(x['html']) for x in secs); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
print('problems:', len(problems)); [print(' ', m) for m in problems[:60]]
