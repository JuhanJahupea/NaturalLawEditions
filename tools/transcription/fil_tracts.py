# fil_tracts.py: build the source text texts/filmer-tracts-1679/ (Filmer's political tracts as the volume of 1679 prints them):
# FT79.json (nle-transcription/1, one record per printed page of 1679) and fills.json (the letters and words of the keyed text's
# gaps, filled from the keyed text of the 1696 reissue of the 1684 collection).
# Usage: python3 -I tools/transcription/fil_tracts.py
# Inputs (work/filmer/, not kept in the repository):
#   tcp/A41303/A41303.xml  EEBO-TCP A41303 (CC0): The Free-holders Grand Inquest ... With Observations upon Forms of Government
#                           (London, 1679; Wing F914), keyed from EEBO image set 104419
#   tcp/A41307/A41307.xml  EEBO-TCP A41307 (CC0): Observations concerning the Original and Various Forms of Government (London, 1696;
#                           Wing F920), the sheets of the 1684 collection with a new title; its pages are those of 1684
#   ia/<IA79>/<IA79>_djvu.xml, ia/<IA84>/<IA84>_djvu.xml   archive.org OCR of the films of 1679 and 1684, to place the pages on leaves
import collections, difflib, html, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'filmer')
OUT = os.path.join(ROOT, 'texts', 'filmer-tracts-1679')
IA79 = 'bim_early-english-books-1641-1700_the-free-holders-grand-i_filmer-sir-robert_1679'
IA84 = 'bim_early-english-books-1641-1700_the-free-holders-grand-_filmer-sir-robert_1684'
GAP_L = '\ue010'      # illegible letters (one or more) in the 1679 keying
GAP_W = '\ue011'      # an illegible word
GREEK = '\u3008in non-Latin alphabet\u3009'
SEQ = {1: 'F', 2: 'O', 3: 'H', 4: 'A'}   # the four page sequences of 1679: Free-holders; Aristotle and Directions;
                                         # Hobbes, Milton, Grotius; the Anarchy and the tract on witches


def parse(path, gaps_ok):
    """The keyed text as pages: {n, facs, dup, kind, part, paras: [str], notes: [str]}; paragraphs keep <i> marks."""
    s = open(path, encoding='utf-8').read()
    s = s[re.search(r'<text[\s>]', s).start():s.rindex('</text>')]
    s = re.sub(r'<g ref="char:EOLhyphen"/>\s*(<pb [^>]*/>)?\s*', lambda m: (m.group(1) or ''), s)
    s = re.sub(r'<gap reason="illegible"[^>]*extent="1 word"[^>]*>\s*<desc>[^<]*</desc>\s*</gap>', GAP_W, s)
    s = re.sub(r'<gap reason="illegible"[^>]*>\s*<desc>[^<]*</desc>\s*</gap>', GAP_L, s)
    s = re.sub(r'<gap reason="foreign"[^>]*>\s*<desc>[^<]*</desc>\s*</gap>', GREEK, s)
    s = re.sub(r'<gap reason="blank"[^>]*>\s*<desc>[^<]*</desc>\s*</gap>', '_____', s)
    s = re.sub(r'<gap reason="duplicate"[^>]*>\s*<desc>[^<]*</desc>\s*</gap>', '\ue012', s)
    s = re.sub(r'<expan>\s*<am>\s*<g ref="char:([^"]*)"/>\s*</am>\s*<ex>([^<]*)</ex>\s*</expan>', r'\2', s)
    s = re.sub(r'<g ref="char:punc"/>', '.', s)
    s = re.sub(r'<g ref="char:[^"]*"/>', '', s)
    assert '<gap' not in s, re.search(r'<gap[^>]*>', s).group()
    pages = []; cur = {'n': '', 'facs': '', 'paras': [], 'notes': [], 'kind': '', 'part': None, 'dup': False}
    buf = []; ital = 0; divs = []; note = None; parts_seen = []
    BLOCK = {'p', 'head', 'l', 'item', 'trailer', 'signed', 'closer', 'salute', 'dateline', 'bibl', 'argument', 'q', 'cell', 'byline',
             'label', 'docTitle', 'titlePart', 'docImprint', 'opener'}

    def endpara():
        t = re.sub(r'\s+', ' ', ''.join(buf)).strip()
        t = re.sub(r'<i>(\s*)</i>', r'\1', t); t = re.sub(r'(\s+)</i>', r'</i>\1', t); t = re.sub(r'<i>(\s+)', r'\1<i>', t)
        t = re.sub(r'\s+', ' ', t).strip()
        if t: (note if note is not None else cur['paras']).append(t)
        buf.clear()
    pending_head = None
    for t in re.findall(r'<!--.*?-->|<[^>]+>|[^<]+', s, re.S):
        if t.startswith('<!--'): continue
        if t.startswith('<'):
            m = re.match(r'<(/?)([\w:]+)([^>]*?)(/?)>', t); close, tag, attrs, empty = m.groups()
            if tag == 'pb':
                endpara(); pages.append(cur)
                n = re.search(r'\bn="([^"]*)"', attrs); f = re.search(r'facs="([^"]*)"', attrs)
                cur = {'n': n.group(1) if n else '', 'facs': f.group(1) if f else '', 'paras': [], 'notes': [],
                       'kind': divs[-1][0] if divs else '', 'part': pages[-1]['part'] if pages else None, 'dup': False}
                continue
            if tag == 'div':
                endpara()
                if close: divs.pop()
                else:
                    ty = re.search(r'type="([^"]*)"', attrs); divs.append([ty.group(1) if ty else '', None])
                    if not cur['paras']: cur['kind'] = divs[-1][0]
                continue
            if tag == 'head' and divs:
                if not close: endpara(); pending_head = len(cur['paras'])
                else:
                    endpara()
                    top = [d for d in divs if d[0] in ('text', 'part', 'note_to_witchcraft_juries')]
                    if divs[-1][0] in ('text', 'part', 'note_to_witchcraft_juries') and len(top) == 1 and divs[-1][1] is None \
                            and len(cur['paras']) > (pending_head or 0):
                        h = re.sub(r'<[^>]+>', '', cur['paras'][pending_head]); divs[-1][1] = h
                        cur['part'] = h if not cur['paras'][:pending_head] else cur['part']
                        cur.setdefault('starts', []).append(h); parts_seen.append(h)
                continue
            if tag == 'note':
                if not close: endpara(); note = []
                else:
                    endpara(); cur['notes'].append(' '.join(note)); note = None
                continue
            if tag == 'hi': buf.append('</i>' if close else '<i>'); continue
            if tag in BLOCK or tag in ('lg', 'list', 'table', 'row', 'figure', 'sp', 'speaker'): endpara(); continue
            if tag in ('lb',): buf.append(' '); continue
            continue
        buf.append(html.unescape(t).replace('\ue012', '\ue012'))
    endpara(); pages.append(cur)
    for p in pages:
        txt = ' '.join(p['paras'])
        if '\ue012' in txt: p['dup'] = True
    return [p for p in pages if p['n'] or p['facs']], parts_seen


def norm(w):
    w = w.lower().replace('ſ', 's').replace('j', 'i').replace('v', 'u')
    return re.sub(r'[^a-z\ue010\ue011]', '', w)


def words(t):
    t = re.sub(r'<[^>]+>', '', t)
    return [w for w in (norm(x) for x in t.split()) if w]


P79, parts79 = parse(os.path.join(W, 'tcp', 'A41303', 'A41303.xml'), True)
P96, parts96 = parse(os.path.join(W, 'tcp', 'A41307', 'A41307.xml'), False)
report = collections.defaultdict(list)

# ---------- the 1679 pages: sequences, ids ----------
seq = 0; last = None; recs = []; seen = collections.Counter()
for k, p in enumerate(P79):
    if p['dup']: report['duplicate photographs left out'].append(p['n']); continue
    n = p['n']
    if not n:
        kind = 'front'
    else:
        kind = 'text'
        v = int(n) if n.isdigit() else None
        if v is not None and ((v == 1 and (last is None or last > 1)) or (v == 257 and last != 256)): seq += 1
        last = v if v is not None and v != 220 else last
    p['seq'] = seq; p['ftype'] = kind
    recs.append(p)
# unnumbered pages (title pages, prefaces) belong to the sequence that follows
for k in range(len(recs) - 1, -1, -1):
    if recs[k]['ftype'] == 'front' and k + 1 < len(recs): recs[k]['seq'] = recs[k + 1]['seq'] if recs[k + 1]['seq'] else 1
for p in recs:
    if p['seq'] == 0: p['seq'] = 1
ids = collections.Counter()
for p in recs:
    base = SEQ[p['seq']] + '.' + (p['n'] if p['n'] else 'u')
    ids[base] += 1
    p['id'] = base if ids[base] == 1 else base + chr(ord('a') + ids[base] - 1)
    if ids[base] > 1 and p['n']: report['page number repeated in the print'].append(p['id'])
# number the unnumbered pages within their sequence
cnt = collections.Counter()
for p in recs:
    if not p['n']:
        cnt[p['seq']] += 1; p['id'] = '%s.u%d' % (SEQ[p['seq']], cnt[p['seq']])
assert len({p['id'] for p in recs}) == len(recs)
# parts: the tract a page belongs to: for a numbered page the part in force at its top; an unnumbered page (title page,
# preface) takes the first part that starts on or after it
for k, p in enumerate(recs):
    if p['ftype'] == 'front':
        nxt = next((q for q in recs[k:] if q.get('starts')), None)
        if nxt: p['part'] = nxt['starts'][0]

# ---------- align with 1696 (1684 pages): fill the gaps, list the 1684 pages of each 1679 page ----------
W96 = []; PG96 = []
for p in P96:
    for w in words(' '.join(p['paras'] + p['notes'])): W96.append(w); PG96.append(p['n'])
idx = collections.defaultdict(list)
for i in range(len(W96) - 3): idx[tuple(W96[i:i + 4])].append(i)
SURF96 = []
for p in P96:
    for x in re.sub(r'<[^>]+>', '', ' '.join(p['paras'] + p['notes'])).split():
        if norm(x): SURF96.append(x.replace('ſ', 's'))
assert len(SURF96) == len(W96)


def pattern(w):
    return re.compile('^' + ''.join('[a-z]*' if c == GAP_L else '[a-z]+' if c == GAP_W else re.escape(c) for c in w) + '$')


fills = []; prevpos = 0
for p in recs:
    raw = ' '.join(p['paras'] + p['notes'])
    toks = re.sub(r'<[^>]+>', '', raw).split()
    ws = [norm(x) for x in toks]; keep = [k for k, w in enumerate(ws) if w]
    w79 = [ws[k] for k in keep]
    hits = []
    for i in range(len(w79) - 3):
        g = tuple(w79[i:i + 4])
        if any(GAP_L in x or GAP_W in x for x in g): continue
        for j in idx.get(g, []):
            if len(idx[g]) <= 3: hits.append(j - i)
    p['pages1684'] = []
    if not hits or not w79: p['match'] = 0; continue
    off = sorted(hits)[len(hits) // 2]
    lo = max(0, off - 40); hi = min(len(W96), off + len(w79) + 60)
    sm = difflib.SequenceMatcher(None, w79, W96[lo:hi], autojunk=False)
    matched = 0; pg = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            matched += i2 - i1; pg += [PG96[lo + j] for j in range(j1, j2)]
        elif tag == 'replace' or tag == 'delete':
            gi = [i for i in range(i1, i2) if GAP_L in w79[i] or GAP_W in w79[i]]
            if not gi: continue
            if i2 - i1 == j2 - j1:
                pairs = [(i, j1 + (i - i1)) for i in gi]
            elif len(gi) == 1 and gi[0] == i1 and i2 - i1 == 1 and 1 <= j2 - j1 <= 4:
                pairs = [(gi[0], None)]
            else:   # in order: each gap token takes the next 1696 word that fits it; a keyed word moves on to its match
                pairs = []; jp = j1
                for i in range(i1, i2):
                    if i in gi:
                        pat = pattern(w79[i]); jj = next((j for j in range(jp, min(j2, jp + 3)) if pat.match(W96[lo + j])), None)
                        if jj is None: report['gap not filled (alignment)'].append((p['id'], toks[keep[i]])); continue
                        pairs.append((i, jj)); jp = jj + 1
                    else:
                        jj = next((j for j in range(jp, min(j2, jp + 3)) if W96[lo + j] == w79[i]), None)
                        if jj is not None: jp = jj + 1
            for i, j in pairs:
                t = toks[keep[i]]
                if j is None:
                    sur = ' '.join(SURF96[lo + jj] for jj in range(j1, j2)); nw = norm(sur.replace(' ', ''))
                else:
                    sur = SURF96[lo + j]; nw = W96[lo + j]
                if not pattern(w79[i]).match(nw):
                    report['gap not filled (1696 word does not fit)'].append((p['id'], t, sur)); continue
                fills.append({'page': p['id'], 'k': keep[i], 'keyed': t, 'fill': sur})
    p['match'] = round(matched / max(1, len(w79)), 3)
    p['pages1684'] = sorted(set(pg), key=lambda x: int(x) if x.isdigit() else 0)
    if p['match'] < 0.5: report['page with a weak match in 1696'].append((p['id'], p['match']))

VAR = {'i': '[ij]', 'j': '[ij]', 'u': '[uv]', 'v': '[uv]', 's': '[sſ]'}


def fill_core(bare, fill, trail):
    """The keyed token with its gaps filled from the 1696 word: the keyed letters kept, the missing letters (and a final
    stop the gap hid) taken from 1696."""
    pat = ''
    for c in bare:
        if c == GAP_L: pat += '([A-Za-zſ]*)'
        elif c == GAP_W: pat += '([A-Za-zſ ]+)'
        elif c.isalpha(): pat += VAR.get(c.lower(), re.escape(c.lower()))
        else: pat += re.escape(c)
    f = re.sub(r'^[^A-Za-zſ]+', '', fill)
    m = re.match('^' + pat + r'([^A-Za-zſ]*)$', f, re.I)
    if not m: return None
    g = iter(m.groups()[:-1]); out = ''.join(next(g) if c in (GAP_L, GAP_W) else c for c in bare)
    if bare and bare[-1] in (GAP_L, GAP_W) and not trail: out += m.groups()[-1]
    return out.replace('ſ', 's')


# apply the fills to the page text: the keyed token's letters with the gap replaced by the 1696 word, punctuation of 1679 kept
F = collections.defaultdict(dict)
for f in fills: F[f['page']][f['k']] = f
for p in recs:
    if p['id'] not in F: continue
    k = -1; out = []
    for para_list in ('paras', 'notes'):
        new = []
        for para in p[para_list]:
            parts = re.split(r'(\s+)', para); res = []
            for x in parts:
                if x.strip() and not x.isspace():
                    plain = re.sub(r'<[^>]+>', '', x)
                    f = None
                    if plain.split(): k += 1; f = F[p['id']].get(k)
                    if f is not None:
                        m = re.match(r'^((?:<[^>]+>)*[^A-Za-z\ue010\ue011<]*)(.*?)([^A-Za-z\ue010\ue011>]*(?:<[^>]+>)*)$', x)
                        core = m.group(2); tags = re.findall(r'<[^>]+>', core); bare = re.sub(r'<[^>]+>', '', core)
                        new_core = fill_core(bare, f['fill'], m.group(3))
                        if new_core is None:
                            report['gap not filled (letters)'].append((p['id'], bare, f['fill'])); f['skip'] = True
                        else:
                            x = m.group(1) + new_core + ''.join(tags) + m.group(3)
                            f['text'] = re.sub(r'<[^>]+>', '', x)
                res.append(x)
            new.append(''.join(res))
        p[para_list] = new

# ---------- leaves of the films ----------
def leaves(ia):
    s = open(os.path.join(W, 'ia', ia, ia + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for o in re.findall(r'<OBJECT.*?</OBJECT>', s, re.S):
        t = html.unescape(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', o))).lower().replace('ſ', 's').replace('s', 'f')
        t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t); w = re.findall(r'[a-z]+', t); out.append(set(zip(w, w[1:])))
    return out


def place(pages, L, text_of):
    res = []; prev = 0
    for p in pages:
        w = [x.replace('s', 'f') for x in re.findall(r'[a-z]+', re.sub(r'<[^>]+>', '', text_of(p)).lower())]
        ws = set(zip(w, w[1:]))
        if len(ws) < 5: res.append((None, 0)); continue
        sc = [(len(ws & L[c]) / len(ws), c) for c in range(len(L))]
        near = max((x for x in sc if prev <= x[1] <= prev + 8), default=(0, None))
        best = max(sc)
        pick = near if near[0] >= 0.3 or near[0] >= best[0] - 0.05 else best
        res.append((pick[1], round(pick[0], 2)))
        if pick[1] is not None and pick[0] >= 0.3: prev = pick[1]
    return res


L79 = leaves(IA79)
pl = place(recs, L79, lambda p: ' '.join(p['paras'] + p['notes']))
# pages too short to place (title pages, blank versos): between their neighbours
for k, (lf, sc) in enumerate(pl):
    recs[k]['leaf'] = lf; recs[k]['score'] = sc
for k, p in enumerate(recs):
    if p['leaf'] is None or p['score'] < 0.3:
        a = next((recs[j]['leaf'] + (k - j) for j in range(k - 1, -1, -1) if recs[j]['leaf'] is not None and recs[j]['score'] >= 0.3), None)
        p['leaf'] = a; p['approx'] = True
        report['page placed between its neighbours'].append((p['id'], p['score'], a))
L84 = leaves(IA84)
P96t = [p for p in P96 if not p['dup']]
pl84 = place(P96t, L84, lambda p: ' '.join(p['paras'] + p['notes']))
leaf84 = {}
for p, (lf, sc) in zip(P96t, pl84):
    if p['n'] and lf is not None and sc >= 0.3 and p['n'] not in leaf84: leaf84[p['n']] = lf
# a page of 1684 that the OCR does not place: from its neighbours
known = sorted((int(n), lf) for n, lf in leaf84.items() if n.isdigit())
for p in P96t:
    n = p['n']
    if n.isdigit() and n not in leaf84:
        lo_ = max((x for x in known if x[0] < int(n)), default=None); hi_ = min((x for x in known if x[0] > int(n)), default=None)
        if lo_ and hi_ and lo_[1] - lo_[0] == hi_[1] - hi_[0]: leaf84[n] = int(n) + lo_[1] - lo_[0]
        report['1684 page placed between its neighbours' if n in leaf84 else '1684 page not placed'].append(n)

# ---------- output ----------
os.makedirs(OUT, exist_ok=True)
records = []
for p in recs:
    body = '\n'.join(p['paras']).replace(GAP_L, '\u2022').replace(GAP_W, '\u2022\u2022\u2022')
    r = {'id': p['id'], 'scan': p['leaf'], 'kind': p['ftype'] if p['ftype'] == 'front' else 'text', 'page': p['n'],
         'part': re.sub(r'\s+', ' ', p['part'] or '').strip(), 'head': '', 'body': body,
         'margin': [m.replace(GAP_L, '\u2022').replace(GAP_W, '\u2022\u2022\u2022') for m in p['notes']], 'notes': [], 'catch': '',
         'pages1684': [n for n in p['pages1684'] if n],
         'scans1684': [leaf84.get(n) for n in p['pages1684'] if n]}
    if p.get('approx'): r['approx'] = True
    r['url'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA79, p['leaf']) if p['leaf'] is not None else ''
    records.append(r)
FT = {'format': 'nle-transcription/1', 'text': 'filmer-tracts-1679', 'volume': 'FT79',
      'scan': {'source': 'EEBO microfilm (Early English Books 1641-1700), archive.org', 'item': IA79,
               'url': 'https://archive.org/details/' + IA79, 'images': 'https://archive.org/download/%s/page/n<scan>.jpg' % IA79,
               'pages': len(records),
               'item1684': IA84, 'url1684': 'https://archive.org/details/' + IA84,
               'note': 'One record per printed page of 1679, in the order of the volume. id: the page sequence (F the Free-holders '
                       'Grand Inquest, pp. 1-88; O the Observations upon Aristotles Politiques and the Directions for Obedience, '
                       'pp. 1-76; H the Observations on Hobbes, Milton and Grotius, pp. 1-72; A the Anarchy and the tract on witches, '
                       'pp. 257-346) and the printed page; u1, u2 ... the unnumbered pages of a sequence; a second page with the '
                       'same number has a suffix b. scan: the leaf of the archive.org item (0-based). body: the keyed text, '
                       'paragraphs on lines, italics as <i>; \u2022 marks letters the keyers could not read and the 1696 keying '
                       'does not supply. margin: the marginal notes. pages1684: the pages of the 1684 collection (and its 1696 '
                       'reissue) on which the words of the page stand; scans1684: their leaves in the archive.org item of 1684.'},
      'pages': records}
json.dump(FT, open(os.path.join(OUT, 'FT79.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'format': 'fil-fills/1', 'text': 'filmer-tracts-1679',
           'note': 'The gaps of the 1679 keying (EEBO-TCP A41303) filled from the 1696 keying (A41307) by word alignment. page: the '
                   'record id in FT79.json; keyed: the token as keyed, \u2022 for the illegible letters; fill: the 1696 word(s); '
                   'text: the token in FT79.json.',
           'fills': [{'page': f['page'], 'keyed': f['keyed'].replace(GAP_L, '\u2022').replace(GAP_W, '\u2022\u2022\u2022'),
                      'fill': f['fill'], 'text': f.get('text', '')} for f in fills if not f.get('skip')]},
          open(os.path.join(OUT, 'fills.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
left = sum(r['body'].count('\u2022') + sum(m.count('\u2022') for m in r['margin']) for r in records)
rep = {k: v for k, v in report.items()}
rep['counts'] = {'pages': len(records), 'fills': sum(1 for f in fills if not f.get('skip')), 'gap marks left': left,
                 'pages by sequence': dict(collections.Counter(r['id'][0] for r in records)),
                 'greek': sum(r['body'].count(GREEK) for r in records)}
json.dump(rep, open(os.path.join(W, 'tracts_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(rep['counts'])
for k, v in report.items(): print(' ', k, len(v), v[:5])
print('parts', sorted(set(r['part'] for r in records)))
