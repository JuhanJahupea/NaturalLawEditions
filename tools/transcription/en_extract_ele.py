# en_extract_ele.py <oll.txt> <out.json>: Pufendorf, Two Books of the Elements of Universal Jurisprudence, William Abbott Oldfather's
# translation (1931) of the Cambridge text of 1672, revised by Thomas Behme (Liberty Fund, 2009), from the text of Liberty Fund's PDF
# (OLL title 2220, Pufendorf_1495_EBk_v6.0.pdf, generated September 2011) -> {"units": {id: {page, text} or {page, sents}}, "problems": [...]}.
# Text units carry "pages": [[offset, PDF page], ...] where a page begins.
# Units as the Latin (tools/transcription/ele72_data.py): Ded (heading, letter and date), Praef (the preface, one text; the Latin is cut by
# page), Def.<n>.0, Ax.<n>.0, Obs.<n>.0 (the statement, then the summary, one item a sentence), Def.<n>.<§> etc., App.0 (without its title).
# Left out: Liberty Fund's front matter, Behme's introduction, note on the text, abbreviations and bibliography, the title page, all notes
# (Behme's and the few of Oldfather's he keeps), the running heads and feet, and the book headings. Note calls (figures after a word or
# a stop, and * † in the text) are taken out. The statements, which the PDF prints in title case, are put in sentence case. Greek letters
# the PDF text lost (printed "?") are restored from the Latin; words the PDF joined over a line end are separated (JOIN).
import sys, re, json
src, out = sys.argv[1:3]
RAW = open(src, encoding='utf-8').read().split('\n')
FOOT = re.compile(r'PLL v6\.0 \(generated September, 2011\) (\d+) http://oll\.libertyfund\.org/title/2220')
HEAD = 'Online Library of Liberty: Two Books of the Elements of Universal Jurisprudence'
# lines with the PDF page they stand on (a foot closes its page)
lines, buf = [], []
for t in RAW:
    m = FOOT.fullmatch(t.strip())
    if m:
        lines += [(x, int(m.group(1))) for x in buf]; buf = []; continue
    if t.strip() == HEAD: continue
    buf.append(t.rstrip())
lines += [(x, None) for x in buf]
start = next(i for i, (t, p) in enumerate(lines) if t.startswith('TO THE MOST SERENE PRINCE'))
end = next(i for i, (t, p) in enumerate(lines) if t.strip() == 'BIBLIOGRAPHY OF WORKS CITED IN THE')
body = lines[start:end]
# blocks between the "[Back to Table of Contents]" links
blocks, cur = [], []
for t, p in body:
    if t.strip() == '[Back to Table of Contents]':
        blocks.append(cur); cur = []
    else: cur.append((t, p))
blocks.append(cur)
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(s):
    n = 0
    for i, c in enumerate(s):
        v = ROM[c]; n += -v if i + 1 < len(s) and ROM[s[i + 1]] > v else v
    return n
GREEK = [('?πο?ατικω?ς', 'ἀποφατικῶς'), ('στερητικω?ς', 'στερητικῶς'), ('κοιν?ς συνθήκας', 'κοινὰς συνθήκας'), ('?πιμαχίαι', 'ἐπιμαχίαι'),
         ('μονομερω?ς', 'μονομερῶς'), ('?ς ?ν παρέργ?', 'ὡς ἐν παρέργῳ')]
JOIN = [('imperfectlymutual', 'imperfectly mutual'), ('wellknown', 'well-known'), ('selfmutilation', 'self-mutilation'), ('socalled', 'so-called'),
        ('nonatheists', 'non-atheists'), ('Leyden,September', 'Leyden, September'), ('Your Serenity’S', 'Your Serenity’s'),
        ('tomorrow', 'to-morrow'), ('nonentity', 'non-entity')]
# hyphens of the print that the PDF keeps inside a line: the word is printed whole elsewhere
JOIN += [(w, w.replace('-', '')) for w in ('pro-prietorship', 'inheri-tance', 'appro-priate', 'sove-reignty', 'incon-gruously', 'im-perfect',
         'other-wise', 'main-tained', 'obliga-tion', 'per-chance', 'further-more', 'punish-ment', 'restitu-tion', 'wrong-doing', 'under-taken')]
def clean(t):
    for a, b in GREEK + JOIN: t = t.replace(a, b)
    t = re.sub(r'[*†‡]', '', t)
    t = re.sub(r'(?<=[A-Za-z’”.,;:!?)\]])\d{1,2}(?=[\s.,;:)\]’”—]|$)', '', t)       # note calls
    t = re.sub(r'(?<=[.;:])\d{1,2}(?=[A-Z][a-z])', '', t)
    t = re.sub(r'([.;:?!])(?=[A-Z][a-z])', r'\1 ', t)                                  # a stop the note call joined to the next word
    return re.sub(r'\s+', ' ', t).strip()
def joined(bl):   # the text of block lines, with the offsets where their PDF pages begin
    parts, last = [], None
    for t, p in bl:
        if p != last: parts.append('⟦%s⟧' % p); last = p
        parts.append(t)
    t = clean(' '.join(parts)); pages = []
    while True:
        m = re.search(r' ?⟦(\w+)⟧ ?', t)
        if not m: break
        pages.append([m.start() + (1 if m.start() and m.group(0)[0] == ' ' else 0), int(m.group(1)) if m.group(1).isdigit() else None])
        t = t[:m.start()] + (' ' if m.start() and m.end() < len(t) and m.group(0)[0] == ' ' and m.group(0)[-1] == ' ' else '') + t[m.end():]
    return t.strip(), pages
def titlecase(t):
    W = [w for w in re.findall(r'[A-Za-z’]+', t) if len(w) > 3]
    return not W or sum(w[0].isupper() for w in W) / len(W) >= .8
def sentence_case(t):
    t = re.sub(r'[A-Za-z’]+', lambda m: m.group(0) if re.fullmatch(r'[IVXLC]+', m.group(0)) else m.group(0).lower(), t)
    return re.sub(r'(^\W*|[.?!] )([a-z])', lambda m: m.group(1) + m.group(2).upper(), t)
units, problems = {}, []
DIV = {'DEFINITION': ('Def', 'Definition'), 'AXIOM': ('Ax', 'Axiom'), 'OBSERVATION': ('Obs', 'Observation')}
for bl in blocks:
    bl = [(t, p) for t, p in bl if t.strip()]
    if not bl: continue
    first = bl[0][0].strip()
    if first.startswith('TO THE MOST SERENE PRINCE'):
        t, pg = joined(bl); units['Ded'] = {'page': bl[0][1], 'text': t, 'pages': pg}; continue
    if first == 'PREFACE':
        t, pg = joined(bl[1:]); units['Praef'] = {'page': bl[1][1], 'text': t, 'pages': pg}; continue
    if first.startswith('Appendix To Definition XVIII'):
        k = next(i for i, (t, p) in enumerate(bl) if t.strip() == 'Explained') + 1
        t, pg = joined(bl[k:]); units['App.0'] = {'page': bl[k][1], 'text': t, 'pages': pg}; continue
    # a definition, axiom or observation; the book headings stand before the first of each book
    i = 0
    while not re.fullmatch(r'(DEFINITION|AXIOM|OBSERVATION) ([IVXL]+)', bl[i][0].strip()): i += 1
    word, num = bl[i][0].strip().split(); div, name = DIV[word]; n = rom(num); i += 1
    st = []
    while titlecase(bl[i][0]): st.append(bl[i][0]); i += 1
    items, page0 = [], bl[i][1]
    while not re.match(r'1\.\s*\S', bl[i][0]):
        t = bl[i][0].strip()
        if items and (not re.search(r'[.?!,;:]$', items[-1]) or t[:1].islower()): items[-1] += ' ' + t
        else: items.append(t)
        i += 1
    head = '%s %s. %s' % (name, num, sentence_case(clean(' '.join(st))))
    # Obs. III: the Latin items III and IV are empty ("III. IV. V. Respondetur ..."); the PDF prints ", , Answer is made ..."
    units['%s.%d.0' % (div, n)] = {'page': page0, 'sents': [head] + [re.sub(r'^[,\s]+', '', clean(x)) for x in items]}
    sec, cur = 0, None
    for t, p in bl[i:]:
        m = re.match(r'(\d+)\.\s*(?=\S)', t)
        if m and int(m.group(1)) == sec + 1:
            sec += 1; cur = units['%s.%d.%d' % (div, n, sec)] = {'page': p, 'lines': [(t[m.end():], p)]}
        else: cur['lines'].append((t, p))
    for s in range(1, sec + 1):
        u = units['%s.%d.%d' % (div, n, s)]; u['text'], u['pages'] = joined(u.pop('lines'))
u = units['Obs.5.23']
k = u['text'].rfind(' The End Glory to God')
if k > 0: u['text'] = u['text'][:k] + ' The End. Glory to God.'
else: problems.append('Obs.5.23: no "The End"')
for k, u in units.items():
    for t in u.get('sents', [u.get('text', '')]):
        for m in re.finditer(r'\S*[?][^\s.,;:)\]’”]\S*', t): problems.append('%s: lost letter? %s' % (k, m.group(0)))
        for m in re.finditer(r'[A-Za-z]\d|\d[A-Za-z]', t): problems.append('%s: figure in a word: %s' % (k, t[max(0, m.start() - 15):m.end() + 15]))
json.dump({'units': units, 'problems': problems}, open(out, 'w'), ensure_ascii=False, indent=1)
import collections
per = collections.Counter(k.rsplit('.', 1)[0] for k in units if k.count('.') == 2 and not k.endswith('.0'))
print(len(units), 'units;', sum(len(u.get('text', '')) + sum(map(len, u.get('sents', []))) for u in units.values()), 'chars')
print(' '.join('%s:%d' % (k, v) for k, v in per.items()))
print('problems:', problems)
