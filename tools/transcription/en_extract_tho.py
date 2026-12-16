# en_extract_tho.py <oll_paste.txt> <out.json>: Thomasius, Institutes of Divine Jurisprudence, Thomas Ahnert's translation of the
# Leipzig text of 1688 (Liberty Fund, 2011), from the text of Liberty Fund's print PDF (Thomasius_1590_LFeBk.pdf), supplied in chat on
# 2026-12-15 -> {"units": {id: {page, text, pages}}, "titles": {chapter id: title}, "notes": {book: {n: text}}, "problems": [...]}.
# Units as the Latin (tools/transcription/tho88_data.py): Diss.<§> (the introductory dissertation), <book>.<chapter>.<§> (I.1.1),
# II.0 (the Lactantius motto of Book II), III.0 (the motto of Book III and the dedication to August Heiland).
# Left out: Liberty Fund's front matter, Ahnert's introduction, note on the text and acknowledgments, his notes (numbered per book;
# kept apart under "notes" for reference, not for the layer), the running heads, the page numbers, the "end of the ... book" lines, the
# bibliography and index, and the selections from the Foundations (1705), a different work. Note calls are taken out by following
# each book's note numbers in order. Words the PDF split after the fi and fl ligatures ("fi nally") are joined; a line that ends
# without a space is joined to the next without one only when the joined word occurs elsewhere in the text.
import sys, re, json, collections
src, out = sys.argv[1:3]
RAW = [l.rstrip('\r\n') for l in open(src, encoding='utf-8', newline='')]
# \x02 marks where the print broke a word over a line; it stands for a soft hyphen and also for the hyphen of a compound ("self\x02defense").
# Keep a hyphen when the hyphenated form occurs elsewhere in the text, or the parts are both words that occur hyphenated.
HYPH = set(m.group(0).lower() for m in re.finditer(r'[A-Za-z]+-[A-Za-z]+', '\n'.join(RAW)))
HYL = set(w.split('-')[0] for w in HYPH)
def dehyph(l):
    def f(m):
        a, b = m.group(1), m.group(2)
        return a + ('-' if (a + '-' + b).lower() in HYPH or a.lower() in ('self', 'well', 'master', 'long', 'non') else '') + b
    return re.sub(r'([A-Za-z]+)\x02([A-Za-z]+)', f, l).replace('\x02', '')
RAW = [dehyph(l) for l in RAW]
PRE = [('of chapter 282 I stated', 'of chapter 2 I stated')]   # a note call (82) set against a figure; the call is dropped here
for a, b in PRE:
    k = [i for i, l in enumerate(RAW) if a in l]
    assert len(k) == 1, a
    RAW[k[0]] = RAW[k[0]].replace(a, b)
start = next(i for i, l in enumerate(RAW) if l.strip() == 'Introductory Dissertation,' and i > 600)
end = next(i for i, l in enumerate(RAW) if l.strip() == 'end of the third book') + 1
# the notes of the third book run on after "end of the third book"; stop at the Foundations
fend = next(i for i in range(end, len(RAW)) if RAW[i].strip().startswith('Selections from'))
L = RAW[start:fend]
HEAD = re.compile(r'^(\d+ institutes of divine jurisprudence|introductory dissertation \d+|book i{1,3} \d+|\d{1,3})\s*$')
VOCAB = collections.Counter(w.lower() for w in re.findall(r'[A-Za-z]+', re.sub(r'\bf([il]) (?=[a-z])', r'f\1', '\n'.join(RAW))))
# pass 1: pages and lines; mark page breaks
lines, page = [], None
for j, l in enumerate(L):
    s = l.strip()
    m = re.search(r'(?<=[a-z])(\d{1,3})$', s)
    if m:   # a page number glued to the last line of its page ("the common544", the next page's head "book iii 545")
        nxt = next((x.strip() for x in L[j + 1:j + 4] if HEAD.match(x.strip())), '')
        n = re.search(r'\d+', nxt)
        if n and int(n.group(0)) == int(m.group(1)) + 1:
            l = l.rstrip()[:-len(m.group(1))]; s = l.strip()
    m = HEAD.match(s)
    if m:
        n = re.search(r'\d+', s); page = int(n.group(0)); lines.append(('PAGE', page)); continue
    if not s:
        lines.append(('PAGE', page)); continue
    lines.append(('T', l))
# pass 2: walk the text; books, chapters, §§, notes
units, titles, notes, problems = collections.OrderedDict(), {}, collections.defaultdict(dict), []
book, chap, sec = 'D', 0, 0
cur = None            # list of (text, page) of the open unit
notemode = False; nextnote = 1; pg = None
pending_title = None
def uid():
    return 'Diss.%d' % sec if book == 'D' else '%s.%d.%d' % (book, chap, sec)
ROM = {'i': 1, 'ii': 2, 'iii': 3, 'iv': 4, 'v': 5, 'vi': 6, 'vii': 7, 'viii': 8, 'ix': 9, 'x': 10, 'xi': 11}
lastnote = None
since = ''
i = 0
while i < len(lines):
    k, v = lines[i]; i += 1
    if k == 'PAGE':
        pg = v; notemode = False; continue
    s = v.strip()
    if notemode:
        m = re.match(r'(\d{1,3})\. ', s)
        if m and int(m.group(1)) == nextnote:
            lastnote = (book, nextnote); notes[book][nextnote] = s[m.end():]; nextnote += 1
        else:
            notes[lastnote[0]][lastnote[1]] += ' ' + s
        continue
    if cur is not None:   # a note glued to the last body line of its page ("jurispru1. At the time ...")
        g = re.search(r'(?<=[a-z])(%d)\. (?=[A-Z“])' % nextnote, s)
        if g:
            txt = since + ' ' + s[:g.start()]
            if re.search(r'(?:(?<=[A-Za-z’”.,;:!?)\]])|(?<=[A-Za-z] )|(?<=\d )(?=\d+ \()|(?<=[a-z]\. )(?=\d+ “))%d(?=\s|$|[,.;:)’”\]—])' % nextnote, txt):
                lines.insert(i, ('T', s[:g.start()])); lines.insert(i + 1, ('T', s[g.start():])); continue
    m = re.match(r'(\d{1,3})\. (?=\S)', s)
    if m and int(m.group(1)) == nextnote:
        # a note begins if its call stands in the text since the last note
        txt = since
        if re.search(r'(?:(?<=[A-Za-z’”.,;:!?)\]])|(?<=[A-Za-z] )|(?<=\d )(?=\d+ \()|(?<=[a-z]\. )(?=\d+ “))%d(?=\s|$|[,.;:)’”\]—])' % nextnote, txt) or s.startswith('%d. ' % nextnote) and nextnote == 1:
            notemode = True; lastnote = (book, nextnote); notes[book][nextnote] = s[m.end():]; nextnote += 1; since = since[-400:]; continue
    if s == 'BOOK I':
        book, chap, sec = 'I', 0, 0; nextnote = 1; continue
    if s in ('BOOK II', 'BOOK III'):
        book = s.split()[1]; chap, sec = 0, 0; nextnote = 1
        cur = units[book + '.0'] = []; continue
    if s.startswith('the end of the first book') or s.startswith('end of the second book') or s.startswith('end of the third book'):
        cur = None; continue
    m = re.fullmatch(r'u chapter ([ivx]+) u', s)
    if m:
        chap = ROM[m.group(1)]; sec = 0; pending_title = []; cur = None; continue
    if pending_title is not None and not s.startswith('§1.'):
        pending_title.append(s); continue
    if s.startswith('Introductory Dissertation') or s == 'Addressed to My Audience':
        continue
    m = re.match(r'§(\d+)\. ?', s)
    if m and int(m.group(1)) == sec + 1:
        if pending_title is not None:
            titles['%s.%d' % (book, chap)] = ' '.join(pending_title); pending_title = None
        sec += 1; cur = units[uid()] = [(v[m.end():] if v.startswith('§') else v, pg)]; since += ' ' + v.strip(); continue
    if cur is None:
        problems.append('stray line p.%s: %s' % (pg, s[:80])); continue
    cur.append((v, pg)); since += ' ' + v.strip()
# join lines
def join(bl):
    out, pages, last = '', [], None
    prev_raw = ''
    for j, (t, p) in enumerate(bl):
        pr, prev_raw = prev_raw, t
        if p != last:
            pages.append([len(out) + (1 if out else 0), p]); last = p
        t2 = t.strip()
        if not out: out = t2; continue
        if pr.endswith(' ') or not t2: out += ' ' + t2
        elif re.search(r'[A-Za-z]$', out) and re.match(r'[a-z]', t2):
            a = re.search(r'[A-Za-z]+$', out).group(0); b = re.match(r'[a-z]+', t2).group(0)
            if VOCAB[(a + b).lower()] > 0 and (VOCAB[a.lower()] < 3 or VOCAB[b.lower()] < 3 or VOCAB[(a + b).lower()] >= 2): out += t2
            else: out += ' ' + t2
        elif out.endswith('-') or out.endswith('—'): out += t2
        else: out += ' ' + t2
    return out, pages
book_calls = collections.defaultdict(lambda: 1)
final = collections.OrderedDict()
for k, bl in units.items():
    if not bl: continue
    t, pages = join(bl)
    final[k] = {'page': bl[0][1], 'text': t, 'pages': pages}
# note calls, per book, in order
bk = lambda k: 'D' if k.startswith('Diss') else k.split('.')[0]
CALLS_DROPPED = {('D', 82)}
for b in ('D', 'I', 'II', 'III'):
    n = 1; maxn = max(notes[b]) if notes[b] else 0
    for k, u in final.items():
        if bk(k) != b: continue
        t = u['text']
        while n <= maxn:
            if (b, n) in CALLS_DROPPED: n += 1; continue
            m = re.search(r'(?:(?<=[A-Za-z’”.,;:!?)\]])|(?<=[A-Za-z] )(?=\d+(?: [a-z(]|—|\)))|(?<=\d )(?=\d+ \()|(?<=[a-z]\. )(?=\d+ “))%d(?=\s|$|[,.;:)’”\]—])' % n, t)
            if not m: break
            t = t[:m.start()] + t[m.end():]
            for pgp in u['pages']:
                if pgp[0] > m.start(): pgp[0] -= len(m.group(0))
            n += 1
        u['text'] = t
    if n <= maxn: problems.append('book %s: note calls found up to %d of %d' % (b, n - 1, maxn))
# a note that ran over a page: its tail stands in the text between the halves of a word (found by searching the units for references)
LEAK = [('Diss.46', 'Scho', 'orthodoxae theologiae conformatum', '(Leipzig, ca. 1685). ', 'D', 64)]
for k, w, a, b, nb, nn in LEAK:
    t = final[k]['text']; i = t.find(w + a); j = t.find(b, i) + len(b)
    assert i >= 0 and j > i, k
    notes[nb][nn] += ' ' + t[i + len(w):j].strip(); final[k]['text'] = t[:i + len(w)] + t[j:]
    for pgp in final[k]['pages']:
        if pgp[0] > i: pgp[0] -= j - i - len(w)
def clean(t):
    t = re.sub(r'\bf([il]) (?=[a-z])', r'f\1', t)
    t = re.sub(r'(?<=[a-z])ffi (?=[a-z])', 'ffi', t)
    return re.sub(r'\s+', ' ', t).strip()
for k, u in final.items():
    t0 = u['text']; t = clean(t0)
    if t != t0:  # recompute page offsets roughly: map by proportional shift of removed characters
        shift = []
        for pgp in u['pages']:
            pgp[0] = len(clean(t0[:pgp[0]] + 'X')) - 1 if pgp[0] else 0
    u['text'] = t
for b in notes:
    for n in notes[b]: notes[b][n] = clean(notes[b][n])
for k, u in final.items():
    for m in re.finditer(r'[a-z]\d|\d[a-z]{3,}', u['text']):
        problems.append('%s: figure in a word: %s' % (k, u['text'][max(0, m.start() - 20):m.end() + 20]))
json.dump({'units': final, 'titles': titles, 'notes': notes, 'problems': problems}, open(out, 'w'), ensure_ascii=False, indent=1)
per = collections.Counter(k.rsplit('.', 1)[0] for k in final)
print(len(final), 'units;', sum(len(u['text']) for u in final.values()), 'chars;', sum(len(v) for v in notes.values()), 'notes')
print(' '.join('%s:%d' % (k, v) for k, v in per.items()))
print('titles:', len(titles))
print('problems:', len(problems)); [print(' ', p) for p in problems[:40]]
