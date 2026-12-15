# en_extract_car.py <oll_paste.txt> <units_en.json>: the English of Carmichael's Supplementa et observationes (1724), from the text of
# Liberty Fund's PDF of Natural Rights on the Threshold of the Scottish Enlightenment: The Writings of Gershom Carmichael, ed. James Moore
# and Michael Silverthorne (2002; Online Library of Liberty, title 1707, generated September 2011), Part I. Silverthorne translates the
# dedication, Carmichael's preface, the four supplements, the appendix of theses and most of the observations; the editors arrange the
# observations by subject and end each with Carmichael's number (book.chapter.section.note: [II.4.5.i]).
#  - Pages: the PDF page of the line (the footer "PLL v6.0 ... N http://oll.libertyfund.org/title/1707" ends page N).
#  - Left out: the editors' chapter titles and subheadings, their bracketed paragraphs that give Pufendorf's text or bridge two
#    observations ("[Pufendorf says: ... Carmichael comments:]"), their note calls (numbered 1, 2 ... in each chapter; the endnotes at the
#    end of the book give the count) and their bracketed cross-references to the observation numbers.
#  - Kept: the brackets inside Carmichael's sentences, in which the translator supplies words.
#  - Two passages of the English preface are Carmichael's footnotes (the editors' notes 14 and 22 say so): they become the notes of
#    Praef.10, marked as in the Latin (‡ and *).
#  - Three observations (I.6.11 (2), I.6.12 (1) and (2)) the editors quote in an endnote to their chapter 20; they are taken from there.
# Writes {'units': {id: {'page', 'text', 'pages'}}, 'notes': {id: {index: {'page', 'text', 'part'}}}}.
import sys, re, json, collections
src, out = sys.argv[1:3]
L = open(src, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
FOOT = re.compile(r'^PLL v6\.0 \(generated September, 2011\) (\d+) http://oll\.libertyfund\.org/title/1707$')
HEAD = ('Online Library of Liberty: Natural Rights on the Threshold', 'Writings of Gershom Carmichael')
SEP = '[Back to Table of Contents]'
start = next(i for i in range(1, len(L)) if L[i] == 'Part I' and L[i - 1] == SEP)
end = next(i for i in range(start, len(L)) if L[i] == 'Part Ii') - 1
page, cur = [None] * len(L), None
for i in range(len(L) - 1, -1, -1):
    m = FOOT.match(L[i])
    if m: cur = m.group(1)
    page[i] = cur
# the editors' endnotes: one group per chapter, numbered from 1 (the introduction's group first)
groups = []
for s in L[end:]:
    m = re.match(r'\[(\d+)\.\]', s)
    if m:
        if m.group(1) == '1': groups.append([])
        groups[-1].append(s)
NCALL = {c: len(groups[c]) for c in range(1, 24)}
# chunks between the separators
chunks, cur = [], None
for i in range(start, end):
    s = L[i]
    if s == SEP: cur = []; chunks.append(cur); continue
    if cur is None or not s.strip() or FOOT.match(s) or s.startswith(HEAD): continue
    cur.append((s, page[i]))
chap = {}
for ch in chunks:
    m = re.fullmatch(r'Chapter (\d+)', ch[0][0]) if ch else None
    if m: chap[int(m.group(1))] = ch[1:]
    elif ch and ch[0][0] == 'Supplements And Observations': ded = ch
SMALL = set('of the and in to a an on or by for with from at as upon its his their which'.split())
def heading(s):
    s2 = re.sub(r'\d+$', '', s).strip()
    if not s2 or len(s2) > 75 or s2[-1] in '.,;:' or '[' in s2 or ']' in s2: return False
    w = re.findall(r'[A-Za-z’\'-]+', s2)
    return bool(w) and all(x[0].isupper() or x in SMALL for x in w)
def text_of(lines):   # one string; a page for every character
    t, pg = '', []
    for s, p in lines:
        if t: t += '\n'; pg.append(p)
        s = s.rstrip(); t += s; pg.extend([p] * len(s))
    return t, pg
def delete(t, pg, spans):
    keep, last, pp = [], 0, []
    for a, b in sorted(spans):
        keep.append(t[last:a]); pp.extend(pg[last:a]); last = max(last, b)
    keep.append(t[last:]); pp.extend(pg[last:])
    return ''.join(keep), pp
risky = []
CALLAT = {(9, 5): ('II.14.1.25', 9)}   # the call stands after a figure: "Digest, II.14.1.2" and call 5
KEY = re.compile(r'\[(from )?(?:“Author’s Preface,” (\d+)\.(\d+)|(I|II)\.(\d+)\.(\d+)\.([ivx]+|\d+))( part)?(?:\s+and ([ivx]+))?\]')
def strip_calls(t, pg, n, c):
    # the editors' calls run 1 ... n through the chapter; a figure after a roman numeral or a figure and a point ("II.IV.3", "no. 19.4")
    # is a citation, unless no other figure follows for that call
    w = KEY.sub(lambda m: '#' * len(m.group(0)), t)
    w = re.sub(r'\[[^\[\]]*(?:On the Duty of Man and Citizen|Of the Law of Nature and Nations)[^\[\]]*\]', lambda m: '#' * len(m.group(0)), w)
    pos, spans = 0, []
    for k in range(1, n + 1):
        if (c, k) in CALLAT:
            ctx, off = CALLAT[(c, k)]; a = w.index(ctx, pos) + off; spans.append((a, a + len(str(k)))); pos = a + len(str(k)); continue
        m = re.compile(r'(?<=[A-Za-z’”.,;:!?)\]])(?<![IVXLC]\.)(?<!\d\.)%d(?!\d)' % k).search(w, pos)
        m = m or re.compile(r'(?<=[A-Za-z’”.,;:!?)\]])%d(?!\d)' % k).search(w, pos)
        if not m: print('ch %d: call %d not found' % (c, k)); continue
        if re.search(r'(?:[IVXLC]|\d)\.$', t[:m.start()]) or re.match(r'[A-Za-z0-9]', t[m.end():m.end() + 1]):
            risky.append('ch %d n.%d: %s' % (c, k, t[max(0, m.start() - 40):m.end() + 25].replace('\n', ' ')))
        spans.append((m.start(), m.end())); pos = m.end()
    return delete(t, pg, spans)
ROMAN = {'i': 1, 'ii': 2, 'iii': 3, 'iv': 4, 'v': 5, 'vi': 6, 'vii': 7, 'viii': 8, 'ix': 9, 'x': 10}
def key_of(m):
    if m.group(2): uid, n = 'AP.' + m.group(2), int(m.group(3))
    else: uid, n = '%s.%s.%s' % (m.group(4), m.group(5), m.group(6)), (int(m.group(7)) if m.group(7).isdigit() else ROMAN[m.group(7)])
    if uid == 'I.3.5': uid = 'II.3.5'   # printed [I.3.5.i] in the chapter on parents and children: II.3.5 (1)
    return uid, n, bool(m.group(1) or m.group(8)), ROMAN[m.group(9)] if m.group(9) else None
def clean(s):
    s = re.sub(r'(?:^|\n)\x00[^\n]*', '\n', s)
    s = re.sub(r'\s*\n\s*', ' ', s).strip()
    return re.sub(r'\s{2,}', ' ', s)
units, notes, heads, bridges, refs = {}, collections.defaultdict(dict), [], [], []
def put(uid, t, pg, a, b):
    txt, pages, last, off = '', [], None, a
    for line in t[a:b].split('\n'):
        p = pg[off] if off < len(pg) else pg[-1]; off += len(line) + 1; line = line.strip()
        if not line or line.startswith('\x00'): continue
        if txt: txt += ' '
        if p != last: pages.append([len(txt), p]); last = p
        txt += line
    if not txt: return
    units[uid] = {'page': pages[0][1], 'text': re.sub(r'\s{2,}', ' ', txt), 'pages': pages}
def put_note(uid, n, t, pg, a, b, part):
    s = clean(t[a:b])
    if not s: return
    if n in notes[uid]:
        o = notes[uid][n]; o['text'] += ' ' + s; o['part'] = o['part'] or part
    else: notes[uid][n] = {'page': pg[a] if a < len(pg) else pg[-1], 'text': s, 'part': part}
SECOND = {('II.2.4', 1): 2}   # the second [II.2.4.i] is II.2.4 (2): "Imò uterque, sive a viro sive a fœmina contractus incipiat"
ORPHAN = {21: ('II.18.10', 1)}   # the observation on lawyers and physicians ends chapter 21 with no number: II.18.10 (*)
def observations(t, pg, a, b, c=None):
    # the observations between a and b: each ends with its number at the end of a line; a bracketed paragraph of the editors at the
    # start of a line, closed at the end of a line, goes out; a number inside a line is a cross-reference and goes out
    seen, pos = set(), a
    for m in list(KEY.finditer(t, a, b)):
        if t[m.end():m.end() + 1] not in ('\n', '') and m.end() != b:
            refs.append(t[max(0, m.start() - 30):m.end() + 20].replace('\n', ' ')); continue
        uid, n, part, n2 = key_of(m)
        if (uid, n) in seen and (uid, n) in SECOND: n = SECOND[(uid, n)]
        seen.add((uid, n))
        put_note(uid, n, t, pg, pos, m.start(), part)
        if n2: notes[uid][n]['marks'] = list(range(n, n2 + 1))   # one English block for two observations: [I.9.6.i and ii]
        pos = m.end()
    rest = re.sub(r'(?:^|\n)\x00[^\n]*', '', t[pos:b]).strip()
    if rest and c in ORPHAN: put_note(*ORPHAN[c], t, pg, pos, b, False)
    elif rest: print('text after the last observation:', repr(rest[:200]))
def drop_brackets(t, pg):
    # the editors' paragraphs: "[" at a line start, its "]" at a line end
    spans, i = [], 0
    while True:
        i = t.find('[', i)
        if i < 0: break
        if i == 0 or t[i - 1] == '\n':
            d, j = 0, i
            while j < len(t):
                if t[j] == '[': d += 1
                elif t[j] == ']':
                    d -= 1
                    if d == 0: break
                j += 1
            if j < len(t) and (j + 1 == len(t) or t[j + 1] == '\n') and not KEY.fullmatch(t[i:j + 1]):
                bridges.append(t[i:j + 1].replace('\n', ' ')); spans.append((i, j + 1)); i = j + 1; continue
        i += 1
    return delete(t, pg, spans)
def drop_refs(t, pg):   # cross-references [I.9.1.i] inside a line
    spans = []
    for m in KEY.finditer(t):
        if t[m.end():m.end() + 1] not in ('\n', ''):
            a = m.start() - 1 if m.start() and t[m.start() - 1] == ' ' else m.start()
            refs.append(t[max(0, a - 30):m.end() + 20].replace('\n', ' ')); spans.append((a, m.end()))
    return delete(t, pg, spans)
# the dedication
i = next(k for k, (s, p) in enumerate(ded) if s.startswith('To the Most Noble'))
t, pg = text_of(ded[i:]); put('Ded', t, pg, 0, len(t))
PARA = {2: ('S1', None), 5: ('S2', 'The Basic Precepts Of Natural Law'), 7: ('S3', 'On The Duties Of A Man Toward His Own Mind'),
        11: ('S4', 'Ii. On Quasi Contracts'), 23: ('App', None)}
for c in range(1, 24):
    lines = chap[c]
    body = []
    for k, (s, p) in enumerate(lines):
        if c == 2 and k < 3 and not heading(s): heads.append((c, s)); body.append(('\x00' + s, p)); continue   # the subtitle of Supplement I
        if heading(s) and s != 'THE END': heads.append((c, s)); body.append(('\x00' + s, p))   # a title or subheading: marked, dropped later
        else: body.append((s, p))
    t, pg = text_of(body)
    t, pg = strip_calls(t, pg, NCALL[c], c)
    if c == 1:   # the preface
        t, pg = drop_brackets(t, pg)
        a = t.index('I note in particular'); b = t.index('what cause they serve.') + len('what cause they serve.')
        put_note('Praef.10', 1, t, pg, a, b, False)
        a2 = t.index('This letter appears among'); b2 = t.index('of his French translation of this text.') + len('of his French translation of this text.')
        put_note('Praef.10', 2, t, pg, a2, b2, False)
        d = t.index('From my house in the college of Glasgow')
        put('Praef.17', t, pg, d, len(t))
        t2, pg2 = delete(t, pg, [(a, b), (a2, b2), (d, len(t))])
        put('Praef', t2, pg2, 0, len(t2))
        continue
    t, pg = drop_refs(t, pg)
    t, pg = drop_brackets(t, pg)
    if c in PARA:
        div, head = PARA[c]
        a = t.index('\x00' + head) if head else 0
        while t.startswith('\x00', a): a = t.index('\n', a) + 1   # past the title lines
        # the end of the supplement: the next subheading or the end of the chapter
        b = t.find('\x00', a); b = len(t) if b < 0 else b
        if c == 23: b = t.index('THE END') + len('THE END')
        observations(t, pg, 0, a, c)
        num = re.compile(r'(?<![^\n])(X{0,4}(?:IX|IV|V?I{0,3}))\. ' if c == 23 else r'(?<![^\n])(\d+)\. ')   # a paragraph or thesis number at a line start
        ms = [m for m in num.finditer(t, a, b) if m.group(1)]
        first = ms[0].start() if ms else b
        if t[a:first].strip(): put(div + '.0', t, pg, a, first)
        for j, m in enumerate(ms):
            n = m.group(1)
            n = int(n) if n.isdigit() else j + 1
            e = ms[j + 1].start() if j + 1 < len(ms) else b
            put('%s.%d' % (div, n), t, pg, m.start(), e)
        observations(t, pg, b, len(t), c)
    else: observations(t, pg, 0, len(t), c)
# the three observations quoted in the editors' endnote 4 to chapter 20
e4 = next(i for i in range(end, len(L)) if L[i].startswith('[4.] Noxal damage'))
s = ' '.join(L[e4:e4 + 14]); s = s[:s.index('[5.]')] if '[5.]' in s else s
for m in re.finditer(r'“(.+?)”\s*(\[I\.6\.1[12]\.[iv]+\])', s):
    uid, n, part, _ = key_of(KEY.match(m.group(2)))
    notes[uid][n] = {'page': None, 'text': re.sub(r'\s+', ' ', m.group(1)), 'part': uid == 'I.6.11', 'from': 'editors\' note 4 to chapter 20'}
# Carmichael's bracketed paragraphs on advocates and physicians stand in Pufendorf's text of II.18.10, after the observation's mark;
# the editors print them with the observation
o = notes['II.18.10'][1]; i = o['text'].index('Let those who devote themselves')
units['II.18.10/ins'] = {'page': '135', 'text': o['text'][i:], 'pages': [[0, '135']]}; o['text'] = o['text'][:i].rstrip()
# the observation on I.7 § 3 the 1724 print heads "§ II." and the edition keeps with § 2, as its second observation
notes['I.7.2'][2] = notes['I.7.3'].pop(1); del notes['I.7.3']
json.dump({'units': units, 'notes': {k: dict(sorted(v.items())) for k, v in notes.items()}}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(units), 'units;', sum(len(v) for v in notes.values()), 'observations in', len(notes), 'units')
print('headings:', len(heads)); [print('  H', c, s) for c, s in heads]
print('bridges:', len(bridges)); [print('  B', b[:110]) for b in bridges]
print('cross-references:', len(refs)); [print('  R', r) for r in refs]
print('risky calls:', len(risky)); [print('  C', r) for r in risky]
