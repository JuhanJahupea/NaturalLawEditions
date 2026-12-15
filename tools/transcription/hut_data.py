# Hutcheson, Philosophiae moralis institutio compendiaria (Glasgow 1745), from Turco's edition (Liberty Fund 2007) as the OLL PDF serves it
# (title 2059, PDF v6.0): the working-edition data for tools/convert_hutcheson_institutio_1745.py, and the 1747 English per unit.
# Usage: python tools/transcription/hut_data.py work/hut/pdf/Hutcheson_1417_EBk_v6.0.pdf work/hut
# Writes <out>/data.json (sections, titles, vars, rows: none), <out>/en_units.json, <out>/report.json.
#
# Turco's marks in the Latin (Editorial Principles): {added in 1745}; <1742 text dropped in 1745>; [1745 text] [1742 text];
# a single [1742 text] after a 1745 passage of as many words. The 1745 reading keeps the braced text and the first of two brackets.
# In the English: {added by the translator}, kept; <Latin the translator left out>, dropped; single [Turco's better rendering], dropped;
# [1747 text] [Turco's rendering]: the first kept.
# Turco's numbered notes are left out. Their calls are found by aligning the candidate calls of the text with the endnotes in order.
# Notes marked *, †, ‡, § are Hutcheson's (Latin) or Hutcheson's and the translator's (English).
import collections, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hut_pdf import paragraphs

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'hutcheson-institutio-1745'
PDF, OUT = sys.argv[1], sys.argv[2]
GREEK = json.load(open(os.path.join(ROOT, 'editions', ED, 'provenance', 'greek.json'), encoding='utf-8'))['items']
NOTE = ''   # a note call in the char stream
PARA = '\x03'     # a paragraph break inside a unit
SYM = '*†‡§'

# ---------- corrections to the OLL text: (PDF page, old, new). Each old occurs once on its page. ----------
FIX = [
    # brackets lost or garbled in the PDF
    (22, 'si quid ea afferat [quae discentium', 'si quid ea afferat] [quae discentium'),
    (22, 'in nostra methodo sitquod', 'in nostra methodo sit] quod'),
    (78, 'I. Quum communi omnium saluti', 'I. [Quum communi omnium saluti'),
    (73, 'laetabi[bhle', 'laetabile'),
    # small capitals of the title page, lower case in the PDF text
    (19, 'glasguae,', 'Glasguae,'),
    (19, 'm dcc xlv.', 'M DCC XLV.'),
    # Turco's comments inside Hutcheson's notes
    (357, ' [2.148.5–11]', ''),
    (360, ' [This reference is wrong]', ''),
    # words run together in the PDF (checked against the Dublin 1787 reprint)
] + [(None, a, b) for a, b in [
    ('clarisaliorum', 'claris aliorum'), ('Verumreputabam', 'Verum reputabam'), ('exprimitis,puriores', 'exprimitis, puriores'),
    ('Invoce', 'In voce'), ('benigno abiis', 'benigno ab iis'), ('hiscuris', 'his curis'), ('homini despe', 'homini de spe'),
    ('quae apprivatis', 'quae a privatis'), (' ineorum ', ' in eorum '), ('naturaliaquae', 'naturalia quae'), ('primòtenentur', 'primò tenentur'),
    ('suicausa', 'sui causa'), ('objustam', 'ob justam'), ('idipsius', 'id ipsius'), ('nontamen', 'non tamen'), ('utnulla', 'ut nulla'),
    ('victorijus', 'victori jus'), ('pignorisjus', 'pignoris jus'),
    # letters misread in the OLL text (f for long s and the like), corrected from 1787
    ('soeda', 'foeda'), (' sert ', ' fert '), ('sovent', 'fovent'), ('sovendi', 'fovendi'), ('consicere', 'conficere'), ('ipsus', 'ipsius'),
    ('quod virtue et', 'quod virtute et'), ('ortatur', 'oriatur'), ('inhexausti', 'inexhausti'), ('feriùs', 'seriùs'), ('alienius', 'alienus'),
    ('alacrios', 'alacrius'), ('sussulta', 'suffulta'), ('homihnes', 'homines'), ('actichonibus', 'actionibus'), ('exigerit', 'exegerit'),
    ('sallacia', 'fallacia'), ('insidis', 'infidis'), ('mereatura', 'mercatura'), ('diffentientibus', 'dissentientibus'),
    ('imperitiorum', 'imperitorum'),
    # the same in Turco's 1742 readings (no scan checked)
    ('sempre', 'semper'), ('servavetur', 'servaretur'), ('praeferibere', 'praescribere'), ('cedere debunt', 'cedere debent'),
    ('de defunti', 'de defuncti'), ('ipsis numera', 'ipsis munera'),
]] + [('all', ' sines', ' fines')]


def load_chars(p):
    """A paragraph as a list of [char, italic, page]. Line ends become spaces; a page break counts as a line end."""
    out = []; ital = False; pg = p['pg']; t = p['text']; i = 0
    while i < len(t):
        c = t[i]
        if c == '\x01': ital = True
        elif c == '\x02': ital = False
        elif c == '\x0c':
            j = t.index('\x0c', i + 1)
            if out and out[-1][0] not in ' -': out.append([' ', ital, pg])
            pg = int(t[i + 1:j]); i = j
        elif c == '\n':
            if out and out[-1][0] == '-' and not t[i - 9:i].endswith('Temperan-'): pass  # compound split at the line end
            elif out and out[-1][0] == '-': out.pop()
            elif out and out[-1][0] != ' ': out.append([' ', ital, pg])
        else: out.append([c, ital, pg])
        i += 1
    return out


def plain(ch): return ''.join(c[0] for c in ch)


def splice(ch, i, j, new):
    a = ch[i] if i < len(ch) else ch[i - 1]
    ch[i:j] = [[c, a[1], a[2]] for c in new]


PDF_URL = 'https://oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/2059/Hutcheson_1417_EBk_v6.0.pdf'
report = collections.defaultdict(list)
P = paragraphs(PDF)
for p in P:
    p['ch'] = load_chars(p); p['pages'] = sorted({c[2] for c in p['ch']}) or [p['pg']]

def on_page(pg): return [p for p in P if pg in p['pages']]
def pl0(p): return plain(p['ch'])

LATIN_PAGES = range(19, 179)  # the title page to the end of the Latin text
for pg, old, new in FIX:
    pool = on_page(pg) if isinstance(pg, int) else [p for p in P if p['pg'] in LATIN_PAGES or (p['pg'] >= 353 and pl0(p).startswith(('[* ]', '[† ]', '[‡ ]')))]
    hits = [(p, m.start()) for p in pool for m in re.finditer(re.escape(old), plain(p['ch']))]
    assert len(hits) == 1 or (pg == 'all' and hits), (pg, old, len(hits))
    for p, k in sorted(hits, key=lambda h: -h[1]): splice(p['ch'], k, k + len(old), new)
    report['corrections'].append(old)
for g in GREEK:  # damaged Greek, in order of occurrence on its page
    dam = g['damaged']
    hits = [(p, plain(p['ch']).find(dam)) for p in on_page(g['pg']) if dam in plain(p['ch'])]
    assert hits, (g['id'], dam)
    p, k = hits[0]; splice(p['ch'], k, k + len(dam), g['restored'])

# ---------- endnotes and note calls ----------
pl = lambda p: plain(p['ch'])
i_end = next(i for i, p in enumerate(P) if pl(p).startswith('[1. ]See Leechman'))
i_intro = next(i for i, p in enumerate(P) if pl(p) == 'INTRODUCTION')
ENT = re.compile(r'\[(?:(\d+)\.? |([*†‡§]) )\]')
ents = []
for p in P[i_end:]:
    m = ENT.match(pl(p))
    if m:
        ch = p['ch'][m.end():]
        ents.append({'lab': m.group(1) or m.group(2), 'ch': ch, 'pg': p['pg']})
    else: ents[-1]['ch'] += [[PARA, False, p['pg']]] + p['ch']
CALL = re.compile(r'(?<=[^\s\d(])(\d{1,2})(?!\d|\.\))|([*†‡§])|\A(\d{1,2})(?= )')
cands = []
for pi in range(i_intro, i_end):
    for m in CALL.finditer(pl(P[pi])):
        g = 1 if m.group(1) else 2 if m.group(2) else 3
        cands.append((m.group(g), pi, m.start(g), m.end(g)))
n, m = len(cands), len(ents)
S = [[0] * (m + 1) for _ in range(n + 1)]
for j in range(1, m + 1): S[0][j] = -100 * j
for i in range(1, n + 1):
    ci = cands[i - 1][0]; Si = S[i]; Sp = S[i - 1]
    for j in range(1, m + 1):
        best = max(Sp[j], Si[j - 1] - 100)
        if ci == ents[j - 1]['lab'] and Sp[j - 1] + 1 >= best: best = Sp[j - 1] + 1
        Si[j] = best
i, j = n, m; match = {}
while i > 0 and j > 0:
    if cands[i - 1][0] == ents[j - 1]['lab'] and S[i][j] == S[i - 1][j - 1] + 1: match[j - 1] = i - 1; i -= 1; j -= 1
    elif S[i][j] == S[i - 1][j]: i -= 1
    else: j -= 1
unmatched = [j for j in range(m) if j not in match]
assert [ents[j]['lab'] for j in unmatched] == ['1', '1'], unmatched  # two of Turco's notes have no call in the PDF
calls = collections.defaultdict(list)  # paragraph -> [(start, end, entry)]
for j, i in match.items():
    lab, pi, a, b = cands[i]; calls[pi].append((a, b, j))
for pi in calls:
    ch = P[pi]['ch']; marks = []
    for a, b, j in sorted(calls[pi], reverse=True):
        if ents[j]['lab'] in SYM:
            ch[a][0] = NOTE; marks.append(j)
        else:
            left = ch[a - 1][0] if a > 0 else ' '; right = ch[b][0] if b < len(ch) else ' '
            if a == 0 and right == ' ': del ch[a:b + 1]
            elif left not in ' ' and right not in ' .,;:”’)]}' and right.isalpha(): splice(ch, a, b, ' ')
            else: del ch[a:b]
    P[pi]['notes'] = marks[::-1]
    assert plain(ch).count(NOTE) == len(P[pi]['notes'])

# ---------- chunks ----------
chunks = [[]]
for pi in range(i_intro, i_end):
    t = pl(P[pi])
    if t == '[Back to Table of Contents]': chunks.append([]); continue
    chunks[-1].append(pi)
def head(c): return pl(P[c[0]])
LAT0 = next(k for k, c in enumerate(chunks) if head(c) == 'JUVENTUTI ACADEMICAE SALUTEM.')
ENP = next(k for k, c in enumerate(chunks) if head(c) == 'TO THE STUDENTS IN UNIVERSITIES.')
LAT1 = next(k for k, c in enumerate(chunks) if head(c).startswith('Philosophiae Moralis Institutio Compendiaria'))
EN1 = next(k for k, c in enumerate(chunks) if head(c).startswith('A SHORT INTRODUCTION TO MORAL PHILOSOPHY'))
ENEND = next(k for k, c in enumerate(chunks) if head(c).startswith('BIBLIOGRAPHY'))
GEN = next(k for k, c in enumerate(chunks) if head(c) == 'GENERAL NOTE')
ROMAN = {v: i for i, v in enumerate(['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII',
                                     'XIX', 'XX', 'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII', 'XXIX', 'XXX'])}

# ---------- units: lists of paragraphs ----------
def strip_lead(pi, k):
    del P[pi]['ch'][:k]

units = []   # {'id', 'div', 'chap', 'n', 'kind', 'paras': [pi], 'unnum'}
titles = {}
# title page of 1745
gen = chunks[GEN]; k0 = next(i for i, pi in enumerate(gen) if pl(P[pi]) == 'PHILOSOPHIAE')
k1 = next(i for i, pi in enumerate(gen) if pl(P[pi]).startswith('M DCC XLV'))
units.append({'id': 'Tit', 'div': 'Tit', 'chap': '0', 'n': '0', 'kind': 'front', 'paras': gen[k0:k1 + 1]})
lat = chunks[LAT0][1:]
mot = next(i for i, pi in enumerate(lat) if re.search('[Ͱ-Ͽἀ-῿]', pl(P[pi])))
for k, pi in enumerate(lat[:mot]):
    units.append({'id': 'Praef.%d' % (k + 1), 'div': 'Praef', 'chap': '0', 'n': str(k + 1), 'kind': 'section', 'paras': [pi], 'unnum': True})
units.append({'id': 'Mot', 'div': 'Mot', 'chap': '0', 'n': '0', 'kind': 'front', 'paras': lat[mot:]})
titles['Praef'] = 'Juventuti academicae salutem.'
SEC = re.compile(r'\A(?P<o>[{(\[]?)(?P<r>[IVXL]+)(?P<c>[})\]]?)(?:\.|(?<=[})\]])|(?= ?\[))')
book = chap = None; state = None
for k in range(LAT1, EN1):
    for pi in chunks[k]:
        t = pl(P[pi]); big = P[pi]['size'] == 16
        if t.startswith(('Philosophiae Moralis Institutio Compendiaria With', 'PHILOSOPHIAE MORALIS INSTITUTIO COMPENDIARIA')): continue
        mb = re.fullmatch(r'LIBER ([IVX]+)', t)
        if mb: book = mb.group(1); state = 'book'; continue
        mc = re.fullmatch(r'(\{?)CAPUT ([IVX]+)', t)
        if mc:
            chap = str(ROMAN[mc.group(2)]); state = 'chap'
            if mc.group(1): P[pi]['ch'] = P[pi]['ch'][:1]; added_chapter = pi  # '{' opens the chapter added in 1745
            else: added_chapter = None
            capnum = mc.group(2); continue
        if big and state == 'book': titles[book] = 'Liber %s. %s' % (book, t); continue
        if big and state == 'chap':
            titles['%s.%s' % (book, chap)] = 'Caput %s. %s' % (capnum, t); state = None; continue
        assert not big, t
        ms = SEC.match(t)
        if ms and ROMAN.get(ms.group('r')):
            nn = ROMAN[ms.group('r')]
            u = {'id': '%s.%s.%d' % (book, chap, nn), 'div': book, 'chap': chap, 'n': str(nn), 'kind': 'section', 'paras': [pi]}
            if ms.group('o') == '[':  # Turco supplies a number Hutcheson left out
                lead = re.match(r'\[[IVXL]+\.?\]\s*', t).group(); del P[pi]['ch'][:len(lead)]; u['unnum'] = True
            if added_chapter is not None and not any(x['div'] == book and x['chap'] == chap for x in units): u['paras'] = [added_chapter, pi]
            units.append(u)
        else:
            u = units[-1]
            if u['div'] != book or u['chap'] != chap:
                units.append({'id': '%s.%s.0' % (book, chap), 'div': book, 'chap': chap, 'n': '0', 'kind': 'section', 'paras': [pi], 'unnum': True})
                report['unnumbered opening'].append(units[-1]['id'])
            else: u['paras'].append(pi)
# section numbers: Turco's [III.] supplies a number Hutcheson left out; check the sequence in each chapter
seen = collections.Counter(u['id'] for u in units)
for u in units:
    if seen[u['id']] > 1: report['duplicate id'].append(u['id'])
prev = None
for u in units:
    if u['kind'] != 'section' or u['div'] == 'Praef': continue
    key = (u['div'], u['chap'])
    if prev and prev[0] == key and int(u['n']) != int(prev[1]) + 1: report['number gap'].append((prev[2], u['id']))
    prev = (key, u['n'], u['id'])

# ---------- the Latin stream ----------
def unit_chars(u):
    """The unit's chars, paragraphs joined by PARA, with the note entries of its calls in order."""
    out = []; notes = []
    for pi in u['paras']:
        ch = [c[:] for c in P[pi]['ch']]
        while ch and ch[0][0] == ' ': ch.pop(0)
        while ch and ch[-1][0] == ' ': ch.pop()
        if not ch: continue
        if plain(out) == '{': out += ch; continue  # the brace that opens a chapter added in 1745
        if out: out.append([' ', out[-1][1], out[-1][2]]); out.append([PARA, False, ch[0][2]])
        out += ch; notes += P[pi].get('notes', [])
    return out, notes

stream = []; unit_notes = []
for k, u in enumerate(units):
    ch, notes = unit_chars(u); unit_notes.append(notes)
    stream += [c + [k] for c in ch]
S = plain(stream)
# a note added in 1745: {* } -> the call alone, the note flagged as added
added_calls = set()
for m in reversed(list(re.finditer(r'\{(%s) ?\}' % NOTE, S))):
    k = stream[m.start()][3]
    nth = S[:m.start(1)].count(NOTE) - sum(len(unit_notes[x]) for x in range(k))  # the call's index in its unit
    added_calls.add((k, nth))
    del stream[m.end(1):m.end()]; del stream[m.start():m.start(1)]
S = plain(stream)


class Var:
    def __init__(self, typ, k):
        self.typ, self.k, self.older = typ, k, None


def matching(S, i, o, c):
    d = 0
    for j in range(i, len(S)):
        if S[j] == o: d += 1
        elif S[j] == c:
            d -= 1
            if d == 0: return j
    raise ValueError(S[i:i + 80])


def parse(S, A, unit_of):
    """1745 reading of a marked string. Returns out [(src index, Var or None)], ins [(out pos, Var, older text, unit)], vars."""
    out = []; ins = []; vars_ = []; stack = []; ends = {}; i = 0
    def new(typ, k):
        v = Var(typ, k); vars_.append(v); return v
    def label(): return stack[-1] if stack else None
    while i < len(S):
        c = S[i]
        if i in ends:  # end of the 1745 text of a double bracket: the 1742 text follows
            v, j2, older = ends.pop(i); assert stack.pop() is v
            v.older = older; ins.append([len(out), v, older, unit_of(i)]); i = j2 + 1; continue
        if c == '{': stack.append(new('added', unit_of(i))); i += 1; continue
        if c == '}': stack.pop(); i += 1; continue
        if c == '<':
            j = S.index('>', i); older = S[i + 1:j].replace(PARA, ' ')
            v = new('dropped', unit_of(i)); nxt = S[j + 1] if j + 1 < len(S) else ''
            if out and S[out[-1][0]] == ' ' and nxt == ' ': j += 1
            elif out and S[out[-1][0]] == ' ' and nxt in '.,;:)':
                out.pop()
                if nxt in '.;:' and out and S[out[-1][0]] == ',': out.pop(); older = ', ' + older
            elif not out or S[out[-1][0]] == PARA:
                if nxt == ' ': j += 1
            v.older = older; ins.append([len(out), v, older, unit_of(i)]); i = j + 1; continue
        if c == '[':
            j = matching(S, i, '[', ']'); k = j + 1
            while k < len(S) and S[k] == ' ': k += 1
            if k < len(S) and S[k] == '[':
                j2 = matching(S, k, '[', ']'); v = new('changed', unit_of(i))
                ends[j] = (v, j2, S[k + 1:j2].replace(PARA, ' ')); stack.append(v); i += 1; continue
            older = S[i + 1:j]; v = new('changed', unit_of(i)); v.single = True
            sp = out and S[out[-1][0]] == ' '
            if sp: out.pop()
            nw = len(older.split()); e = len(out); b = e; w = 0
            while b > 0 and w < nw:
                while b > 0 and S[out[b - 1][0]] == ' ': b -= 1
                while b > 0 and S[out[b - 1][0]] not in (' ', PARA) and unit_of(out[b - 1][0]) == unit_of(i): b -= 1  # a unit's start is a word start
                w += 1
            assert w == nw and b < e, (S[max(0, i - 60):j + 1])
            for x in range(b, e): out[x] = (out[x][0], v)
            v.older = older; ins.append([e, v, older, unit_of(i)])
            if sp and S[j + 1:j + 2] not in (' ',) and S[j + 1:j + 2] not in tuple('.,;:)]}?!”’'): out.append((i - 1, label()))
            i = j + 1; continue
        assert c not in ']>', (c, S[max(0, i - 80):i + 20])
        out.append((i, label())); i += 1
    assert not stack and not ends, S[:80]
    return out, ins, vars_




def reading(s):
    """The 1745 reading of a short marked string (titles)."""
    o, _, _ = parse(s, None, lambda i: 0)
    return ''.join(s[i] for i, v in o)

titles = {k: reading(v) for k, v in titles.items()}
out, ins, VARS = parse(S, stream, lambda i: stream[i][3])

# ---------- split into units ----------
import bisect
U_out = collections.defaultdict(list); U_glob = collections.defaultdict(list)
for gi, (src, v) in enumerate(out):
    k = stream[src][3]; U_out[k].append([stream[src][0], stream[src][1], stream[src][2], v]); U_glob[k].append(gi)
U_ins = collections.defaultdict(list)
for pos, v, older, k in ins:
    U_ins[k].append([bisect.bisect_left(U_glob[k], pos), v, older])


def trim(chars, inss):
    """Drop spaces at both ends and around paragraph marks; keep insertion positions in step."""
    keep = []
    for x, c in enumerate(chars):
        if c[0] == ' ' and (not keep or keep[-1][1][0] in (' ', PARA) or x + 1 == len(chars) or chars[x + 1][0] in (' ', PARA)): continue
        keep.append((x, c))
    while keep and keep[-1][1][0] in (' ', PARA): keep.pop()
    newpos = {}; n = 0
    for x in range(len(chars) + 1):
        newpos[x] = n
        if n < len(keep) and keep[n][0] == x: n += 1
    return [c for _, c in keep], [[newpos[p], v, o] for p, v, o in inss]


def build(chars, inss, ids, part_t=True):
    """HTML of one part. chars: [c, ital, pg, var]; inss: [pos, var, older]; ids: Var -> item id."""
    paras = []; text = []
    for c in chars:
        if c[0] == PARA:
            assert part_t; paras.append(len(text))
            if text and text[-1][0] != ' ': text.append([' ', False, c[2], None])
        else: text.append(c)
    # paragraph offsets after the space that ends the paragraph before
    paras = [p + (1 if p < len(text) and text[p][0] == ' ' else 0) for p in paras]
    at = collections.defaultdict(list)
    for p in paras: at[p].append(('para',))
    for p, v, older in inss:
        at[min(p, len(text))].append(('d58', ids[v], older))
    if part_t:
        for p in range(1, len(text)):
            if text[p][2] != text[p - 1][2]: at[p].append(('pb', text[p][2]))
    h = []; cur = None
    def close():
        nonlocal cur
        if cur:
            if cur[0]: h.append('</i>')
            if cur[1]: h.append('</span>')
        cur = None
    for p in range(len(text) + 1):
        if p in at:
            close()
            for e in sorted(at[p], key=lambda e: {'para': 0, 'd58': 1, 'pb': 2}[e[0]]):
                if e[0] == 'para': h.append('<span class="para"></span>')
                elif e[0] == 'd58':
                    o = e[2].strip()
                    if p > 0 and text[p - 1][0] not in ' (': o = ' ' + o
                    elif p < len(text) and text[p][0] not in ' .,;:)': o = o + ' '
                    h.append('<span class="d58" data-v="%s" title="%s">%s</span>' % (e[1], OLD_TITLE, html.escape(o, quote=False)))
                else: h.append('<span class="pb" data-pg="OLL:%d"> p. %d </span>' % (e[1], e[1]))
        if p == len(text): break
        c = text[p]; key = (bool(c[1]), ids.get(c[3]) if c[3] else None)
        if cur != key:
            close()
            if key[1]: h.append('<span class="v73" data-v="%s">' % key[1])
            if key[0]: h.append('<i>')
            cur = key
        h.append(html.escape(c[0], quote=False))
    close()
    return ''.join(h)


OLD_TITLE = '1742 reading, dropped in 1745'
TYPE = {'added': 'added in 1745', 'dropped': 'dropped in 1745', 'changed': 'changed in 1745'}
CONTENT = {'added': 'Not in 1742.', 'dropped': 'In 1742 only.', 'changed': '1742 reads otherwise.'}
sections = []; var_items = []
for k, u in enumerate(units):
    chars, inss = trim(U_out[k], U_ins[k])
    # note calls
    marks = [ents[j]['lab'] for j in unit_notes[k]]
    assert sum(1 for c in chars if c[0] == NOTE) == len(marks), (u['id'], marks)
    it = iter(marks)
    for c in chars:
        if c[0] == NOTE: c[0] = next(it)
    ids = {}; order = []
    def vid(v):
        if v not in ids: ids[v] = '%s~%d' % (u['id'], len(ids)); order.append(v)
        return ids[v]
    for c in chars:
        if c[3]: vid(c[3])
    for p, v, o in inss: vid(v)
    notes = []
    for nth, j in enumerate(unit_notes[k]):
        e = ents[j]; nch = [c + [0] for c in e['ch']]
        ns = plain(nch)
        no, nins, nvars = parse(ns, nch, lambda i: 0)
        nchars = [[ns[i], nch[i][1], nch[i][2], v] for i, v in no]
        nchars = [[' ' if c[0] == PARA else c[0]] + c[1:] for c in nchars]
        nchars, nins2 = trim(nchars, [[p, v, o] for p, v, o, _ in nins])
        if (k, nth) in added_calls and not all(c[3] and c[3] is nchars[0][3] and c[3].typ == 'added' for c in nchars):
            wv = Var('added', k)  # the call is braced: the whole note is new in 1745
            for c in nchars: c[3] = wv
        for c in nchars:
            if c[3]: vid(c[3])
        for p, v, o in nins2: vid(v)
        nh = build(nchars, nins2, ids, part_t=False)
        rec = {'mark': e['lab'], 'html': nh}
        txt = ''.join(c[0] for c in nchars)
        whole = [v for v in set(c[3] for c in nchars) if v and all(c[3] is v for c in nchars)]
        if (k, nth) in added_calls or whole:
            if whole and whole[0].typ == 'added': rec['added'] = True
            else: report['braced note, plain call'].append((u['id'], e['lab'], txt[:60]))
        notes.append(rec)
    h = build(chars, inss, ids)
    pages = []
    for c in chars:
        if c[0] != PARA and c[2] not in pages: pages.append(c[2])
    sec = {'id': u['id'], 'book': u['div'], 'chap': u['chap'], 'para': u['n'], 'kind': u['kind'], 'html': h, 'notes': notes,
           'pages': [{'vol': 'OLL', 'scan': pg, 'printed': str(pg), 'z': PDF_URL + '#page=%d' % pg} for pg in pages], 'margin': '', 'citedBy': []}
    if u.get('unnum'): sec['unnumbered'] = True
    sections.append(sec)
    for v in order:
        whole_unit = v.typ == 'added' and all(c[3] is v for c in chars if c[0] not in (PARA,))
        var_items.append({'id': ids[v], 'unit': u['id'], 'type': TYPE[v.typ],
                          'content': 'Added in 1745 with the whole chapter.' if whole_unit and u['div'] == 'I' and u['chap'] == '7' else
                                     'Added in 1745, the whole section.' if whole_unit else CONTENT[v.typ],
                          'otherPassage': v.older or ''})
print('units', len(sections), 'vars', collections.Counter(i['type'] for i in var_items), 'notes', sum(len(s['notes']) for s in sections),
      'added notes', sum(1 for s in sections for n in s['notes'] if n.get('added')))
os.makedirs(OUT, exist_ok=True)
json.dump({'sections': sections, 'titles': titles, 'vars': var_items, 'rows': []}, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(dict(report))


# ---------- the 1747 English ----------
EN_GLUE = {'reasonsof': 'reasons of', 'thecorresponding': 'the corresponding', 'notto': 'not to', 'practicaljudgments': 'practical judgments',
           'necessityof': 'necessity of', 'publickwars': 'publick wars', 'transferredat': 'transferred at', 'crownlands': 'crown lands'}
EN_FIX = [(' This added note is suggested by System 3.5.3, point 2, vol. II, pp. 229.', ''),  # Turco's comment, not bracketed
          ('any of athem', 'any of them')]
def en_reading(t):
    """The 1747 text: Turco's <additions> and [renderings] out, the translator's {additions} kept."""
    t = re.sub(r'<[^<>]*>', '', t)
    t = re.sub(r'\[([^\[\]]*)\]\s*\[[^\[\]]*\]', r'\1', t)
    t = re.sub(r'\s*\[[^\[\]]*\]', '', t)
    t = t.replace('{', '').replace('}', '')
    for a, b in EN_FIX: t = t.replace(a, b)
    t = re.sub(r'\b(%s)\b' % '|'.join(EN_GLUE), lambda m: EN_GLUE[m.group(1)], t)  # words run together in the PDF text
    t = re.sub(r'\s+([.,;:])', r'\1', t)
    return re.sub(r'\s+', ' ', t).strip()

def en_para(pi):
    t = plain(P[pi]['ch']); marks = [ents[j]['lab'] for j in P[pi].get('notes', [])]
    it = iter(marks); t = re.sub(NOTE, lambda m: next(it), t)
    notes = [en_reading(turco_out(plain(ents[j]['ch']).replace(PARA, ' '))) for j in P[pi].get('notes', [])]
    return en_reading(t), [(mk, n) for mk, n in zip(marks, notes) if n]

def turco_out(t):
    """Turco's comments in the English notes: a bracket of more than 60 characters, closed or running to the end of the note."""
    out, i = [], 0
    while i < len(t):
        if t[i] == '[':
            depth, j = 0, i
            while j < len(t):
                depth += {'[': 1, ']': -1}.get(t[j], 0)
                if depth == 0: break
                j += 1
            if j - i > 60:
                report['Turco comment in an English note'].append(t[i + 1:i + 50]); i = j + 1; continue
        out.append(t[i]); i += 1
    return ''.join(out)

EN = collections.OrderedDict()
def en_add(uid, pi):
    t, notes = en_para(pi)
    if not t: return
    e = EN.setdefault(uid, {'pg': P[pi]['pg'], 'paras': [], 'notes': []})
    e['paras'].append(t); e['notes'] += ['%s %s' % (mk, n) for mk, n in notes]
pre = chunks[ENP][1:]
mot_en = next(i for i, pi in enumerate(pre) if pl(P[pi]).startswith('Choose the best course'))
lat_praef = [u['id'] for u in units if u['div'] == 'Praef']
assert len(lat_praef) == mot_en, (lat_praef, mot_en)
for uid, pi in zip(lat_praef, pre[:mot_en]): en_add(uid, pi)
for pi in pre[mot_en:]: en_add('Mot', pi)
lat_ids = {u['id'] for u in units}
book = chap = None; state = None
for k in range(EN1, ENEND):
    for pi in chunks[k]:
        t = pl(P[pi]); big = P[pi]['size'] == 16
        if t.startswith('A SHORT INTRODUCTION TO MORAL PHILOSOPHY'): continue
        mb = re.fullmatch(r'BOOK ([IVX]+)', t)
        if mb: book = mb.group(1); state = 'book'; continue
        mc = re.fullmatch(r'\{?CHAPTER ([IVX]+)\}?', t)
        if mc: chap = str(ROMAN[mc.group(1)]); state = 'chap'; continue
        if big: state = None; continue
        ms = SEC.match(t)
        if ms and ROMAN.get(ms.group('r')):
            uid = '%s.%s.%d' % (book, chap, ROMAN[ms.group('r')])
            if uid in EN: report['English section number twice'].append(uid)
        en_add(uid, pi)
# sections the 1747 print starts inside a paragraph: split the paragraph at the number
RN = {v: k for k, v in ROMAN.items()}
EN_START = {'III.7.12': ': What we have said relates'}  # the number is lost in the PDF
for u in units:
    if u['id'] in EN or u['kind'] != 'section' or u['div'] not in ('I', 'II', 'III'): continue
    prev = '%s.%s.%d' % (u['div'], u['chap'], int(u['n']) - 1)
    if prev not in EN: continue
    paras = EN[prev]['paras']; hit = None
    for x, t in enumerate(paras):
        if u['id'] in EN_START and t.startswith(EN_START[u['id']]): hit = (x, 0); paras[x] = t[2:]; break
        m = re.search(r'(?<=[.:;?!”’)] )%s\. (?=[A-Z‘“’])' % RN[int(u['n'])], t)
        if m: hit = (x, m.start()); break
    if not hit: continue
    x, a = hit
    head_, tail = paras[x][:a].strip(), paras[x][a:].strip()
    rest = ([tail] if tail else []) + paras[x + 1:]
    EN[prev]['paras'] = paras[:x] + ([head_] if head_ else [])
    EN[u['id']] = {'pg': EN[prev]['pg'], 'paras': rest, 'notes': []}
    report['English section split from the one before'].append(u['id'])
EN = collections.OrderedDict(sorted(EN.items(), key=lambda kv: [u['id'] for u in units].index(kv[0]) if kv[0] in lat_ids else 10**6))
for uid in EN:
    if uid not in lat_ids: report['English unit without Latin'].append(uid)
for u in units:
    if u['id'] not in EN: report['Latin unit without English'].append(u['id'])
json.dump(EN, open(os.path.join(OUT, 'en_units.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('English units', len(EN), 'notes', sum(len(e['notes']) for e in EN.values()))
print({k: v for k, v in report.items()})
