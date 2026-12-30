# mvg_vg12.py: the first edition (London, April 1791) and the second, "corrected" (London, July 1791) of the Vindiciae Gallicae
# against the third (August 1791), the base of mackintosh-vindiciae-1791: the layer changes-1791-1st-2nd.
# Usage: python3 -I tools/transcription/mvg_vg12.py cands   the collation, the crops and the batches of the first reading
#        python3 -I tools/transcription/mvg_vg12.py check   the check of the first reading (Claude Opus)
#        python3 -I tools/transcription/mvg_vg12.py write   after the readings: editions/mackintosh-vindiciae-1791/layers/
#                                                           changes-1791-1st-2nd.json, and its marks in work/mackintosh/vg/data.json
# Build order: mvg_data.py vg work/mackintosh/vg; mvg_vg12.py write; tools/convert_mackintosh.py vg work/mackintosh/vg/data.json.
# Witnesses (work/mackintosh/vg12_ia/, from archive.org): E1 the ECCO film of the first edition, E2 the ECCO film of the second
# (title page: "The second edition, corrected"); for the third, the ECCO film and the Osmania copy (work/mackintosh/ia/), whose OCR
# tells where a reading of an early print is also the OCR's reading of the third (a fault of the OCR, not a change).
# The method of mhv_early.py (Millar's 1787 and 1790): each part of a unit (the text and each note) is aligned word by word with the
# body of each print (mil_collate.py: s and f one letter, accents dropped). A place is a candidate where the 1st or the 2nd differs
# from the text in one to three words, or in four to twelve words that look like a revision. OCR confusions are set aside by rule;
# where one print alone differs, its words must be words of the collection or period spellings. The other places are read on crops
# of the lines of both prints by Claude Sonnet (READ_PROMPT_VG12.md), and Claude Opus checks the readings (CHECK_PROMPT_VG12.md).
# Passages: stretches of more than twelve words of the text that a print lacks, and of a print that the text lacks, are found from
# the alignment of each print page by page (the three editions have the same pages up to the end of Section V; the third inserts
# pp. *203-*205) and read on the whole pages. Section VI and the advertisement to the third edition are one item each.
# Round 1 (cands): 448 places read by Claude Sonnet (in/, out/; with a sample of 60 places the script would leave unread), and the
# passages (pin/, pout/). Round 2 (check): Claude Opus checks 93 readings and two whole-page copies (cin/, cout/), and reads the 222
# places the script set aside where an OCR reads other words (rin/, rout/). Jobs: work/open_problems/readers/vg12_round1.json, _round2.json.
# write: the reading of each print at each place by rank (checked by Claude Opus, read by Claude Opus, read by Claude Sonnet, both
# OCRs of the print), with OVERRIDE (the coordinator's word on broken type, and places read on the page images); the differences
# from the base word by word, capitals, accents, punctuation and word division aside; the passages a print lacks (PASSAGE readings,
# ABSENT_TAIL); the items, both prints together, dated by the 2nd edition. NOTCHANGE: places that are not changes.
import collections, glob, json, os, random, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc

ROOT = mc.ROOT
ED = 'mackintosh-vindiciae-1791'
EDD = os.path.join(ROOT, 'editions', ED)
W = os.path.join(ROOT, 'work', 'mackintosh')
R = os.path.join(W, 'vg12')
IA12 = os.path.join(W, 'vg12_ia'); IA3 = os.path.join(W, 'ia')
FILMS = {'E1': ('bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791', 'pages_e1', 'tess_e1.json'),
         'E2': ('bim_eighteenth-century_vindiciae-gallicae-defe_mackintosh-james-sir_1791', 'pages_e2', 'tess_e2.json')}
OCRS = {'E1': ('E1d', 'E1t'), 'E2': ('E2d', 'E2t')}   # two OCRs of each print: archive.org's djvu and Tesseract (mvg_tess.py)
THIRD = {'B3': ('bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791_0_djvu.xml', 'bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791_0'),
         'O3': ('dli81047_djvu.xml', 'in.ernet.dli.2015.81047')}
PRINTS = {'E1': '1st', 'E2': '2nd'}
NAME = {'E1': '1st ed.', 'E2': '2nd ed.'}
LINK = 'https://archive.org/details/{item}/page/n{leaf}/mode/1up'
PER = 25


class Film(mc.Witness):
    """A witness whose page images are work/mackintosh/vg12/<dir>/n<leaf>.jpg (shared by the two OCRs of a film)."""
    def image(self, lf):
        os.makedirs(self.imgdir, exist_ok=True)
        fn = os.path.join(self.imgdir, 'n%d.jpg' % lf)
        if not os.path.exists(fn) or os.path.getsize(fn) < 1000:
            subprocess.run(['curl', '-sfL', '--retry', '3', '-o', fn, 'https://archive.org/download/%s/page/n%d_w2000.jpg' % (self.item, lf)], check=True)
        return fn


def tess_xml(src, out):
    """The Tesseract words of mvg_tess.py written as a djvu XML (OBJECT, LINE, WORD coords="l,b,r,t"), for mil_collate.Witness."""
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(src): return out
    T = json.load(open(src, encoding='utf-8'))
    esc = lambda w: w.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    o = ['<DjVuXML><BODY>']
    for leaf in range(max(map(int, T['leaves'])) + 1):
        wd, ht = T['size'].get(str(leaf), (1000, 1000))
        o.append('<OBJECT width="%d" height="%d">' % (wd, ht))
        lines = collections.OrderedDict()
        for w, l, t, r, b, ln in T['leaves'].get(str(leaf), []): lines.setdefault(ln, []).append((w, l, t, r, b))
        for ln, ws in lines.items():
            o.append('<LINE>' + ''.join('<WORD coords="%d,%d,%d,%d">%s</WORD>' % (l, b, r, t, esc(w)) for w, l, t, r, b in ws) + '</LINE>')
        o.append('</OBJECT>')
    o.append('</BODY></DjVuXML>')
    open(out, 'w', encoding='utf-8').write('\n'.join(o))
    return out


def witnesses(V):
    Ws = {}
    for k, (item, d, tess) in FILMS.items():
        img = os.path.join(R, d)
        Ws[k + 'd'] = Film(os.path.join(IA12, item + '_djvu.xml'), item, img, k, vocab=V)
        Ws[k + 't'] = Film(tess_xml(os.path.join(R, tess), os.path.join(R, tess.replace('.json', '_djvu.xml'))), item, img, k, vocab=V)
    for k, (f, item) in THIRD.items():
        Ws[k] = mc.Witness(os.path.join(IA3, f), item, os.path.join(R, 'img3'), k.lower(), vocab=V)
    return Ws


# ---------- the rules of mhv_early.py for OCR faults of one film (copied, not imported: that script is Millar's)
OCRBAD = 'fltijbhrdmkcn'


def noise(a, b):
    ops = mc.ops_of(a, b)
    if not ops: return False
    for tag, i1, i2, j1, j2 in ops:
        x, y = a[i1:i2], b[j1:j2]
        if not (set(x) & set('fct')) or len(x) > 3: return False
        if len(y) > 3 or any(c not in OCRBAD for c in y): return False
    return True


LOOK = set('ceonuarilthbfjvyk')


def _last(t): return (t[4], t[5], t[6]) if len(t) > 4 else (t[1], t[2], t[3])


def gap_ok(Wk, j1):
    if j1 <= 0 or j1 >= len(Wk.toks): return False
    a, b = Wk.toks[j1 - 1], Wk.toks[j1]
    la = _last(a)
    if (la[0], la[1]) != (b[1], b[2]) or b[3] - la[2] != 1: return False
    line = Wk.leaves[b[1]][2][b[2]]
    ba, bb = line[la[2]][1], line[b[3]][1]
    lh = max(1, sorted(w[1][3] - w[1][1] for w in line)[len(line) // 2])
    return bb[0] - ba[2] < 0.8 * lh


def gap_lost(Wk, j1):
    if j1 <= 0 or j1 >= len(Wk.toks): return False
    a, b = Wk.toks[j1 - 1], Wk.toks[j1]
    la = _last(a)
    if (la[0], la[1]) != (b[1], b[2]) or b[3] - la[2] > 1: return False
    line = Wk.leaves[b[1]][2][b[2]]
    ba, bb = line[la[2]][1], line[b[3]][1]
    lh = max(1, sorted(w[1][3] - w[1][1] for w in line)[len(line) // 2])
    return bb[0] - ba[2] > 1.1 * lh


def weak(tt, wt, V, Wx, x1, x2):
    if not wt: return not gap_ok(Wx, x1)
    o = Wx.original(x1, x2)
    if re.search(r'[&@/\\*><%$|\]\[{}^~_]|[^\W\d_][\'’][^\W\d_]', o): return True
    if any(V.get(w, 0) == 0 for w in wt): return True
    if not tt: return len(wt[0]) == 1 and wt[0] not in mc.SMALL
    a, b = ''.join(tt), ''.join(wt)
    if mc.spelling(a, b): return False
    if noise(a, b): return True
    if (b in a or a in b) and abs(len(a) - len(b)) <= 2: return True
    ops = mc.ops_of(a, b)
    if len(ops) <= 2 and all(o[0] == 'replace' and set(a[o[1]:o[2]] + b[o[3]:o[4]]) <= LOOK and o[2] - o[1] <= 2 and o[4] - o[3] <= 2 for o in ops): return True
    return False


def pitch_of(Wk):
    if getattr(Wk, 'pitch', None) is None:
        Wk.pitch = {}
        for lf, (_, _, lines) in enumerate(Wk.leaves):
            ys = [min(b[1] for _, b in l) for l in lines]
            d = sorted(y2 - y1 for y1, y2 in zip(ys, ys[1:]) if y2 > y1)
            if d: Wk.pitch[lf] = d[len(d) // 2]
    return Wk.pitch


def lines_lost(Wk, j1, j2):
    pitch = pitch_of(Wk)
    for j in range(max(1, j1), min(len(Wk.toks), j2 + 1)):
        a, b = Wk.toks[j - 1], Wk.toks[j]
        la = (a[4], a[5]) if len(a) > 4 else (a[1], a[2])
        if la[0] != b[1] or la[1] == b[2] or b[1] not in pitch: continue
        lines = Wk.leaves[b[1]][2]
        if min(x[1][1] for x in lines[b[2]]) - min(x[1][1] for x in lines[la[1]]) > 1.6 * pitch[b[1]]: return True
    return False


def long_ok(tt, wt, Wk, j1, j2, V, notewords):
    if len(tt) > 12 or len(wt) > 12: return False
    if len(tt) > len(wt) and lines_lost(Wk, j1, j2): return False
    if not wt: return gap_ok(Wk, j1)
    lv = {Wk.toks[j][1] for j in range(max(0, j1 - 1), min(len(Wk.toks), j2 + 1))}
    if len(lv) > 1: return False
    if re.search(r'\d', Wk.original(j1, j2)): return False
    if sum(V.get(w, 0) > 0 for w in wt) < 0.9 * len(wt): return False
    if any(' '.join(wt[i:i + 3]) in notewords for i in range(len(wt) - 2)): return False
    return True


# ---------- the collation of the word places
SKIP = ('Tit', 'Adv', 'Adv3', 'S6')   # the title page and the advertisement are read whole (passages); the advertisement to the third edition and Section VI are items of their own
MAXW = 12                      # a difference of more words is a passage


# the English editions of the collection when this layer was built (2026-12-29): the vocabulary does not move with later editions
VE_EDITIONS = ('aurelius-meditations-1742', 'culverwell-light-of-nature-1652', 'delolme-constitution-1784', 'fordyce-elements-1754',
               'hutcheson-burnet-letters-1735', 'hutcheson-fable-1729', 'hutcheson-inquiry-1726', 'hutcheson-laughter-1729',
               'hutcheson-passions-1728', 'hutcheson-patronages-1735', 'hutcheson-system-1755', 'kames-criticism-1785', 'kames-equity-1778',
               'kames-essays-1779', 'kames-law-tracts-1792', 'kames-sketches-1788', 'mackintosh-discourse-1799', 'mackintosh-letter-pitt-1792',
               'mackintosh-state-of-france-1815', 'mackintosh-vindiciae-1791', 'millar-historical-view-1803', 'millar-ranks-1806',
               'turnbull-ancient-painting-1740', 'turnbull-christianity-1732', 'turnbull-correspondence-1718', 'turnbull-impartial-enquiry-1740',
               'turnbull-justin-1746', 'turnbull-miracles-1739', 'turnbull-observations-1742', 'turnbull-principles-1740',
               'turnbull-religion-of-the-state-1723', 'turnbull-three-dissertations-1740')


# editions added to the collection after the collation (2026-12-29): left out of the vocabulary, so that the OCR tokens, and the
# places' word indices in cands.json, come out as they did (a word divided at a line end is joined when the vocabulary has it)
VA_SKIP = ('filmer-patriarcha-1680', 'hobbes-leviathan-1651', 'locke-two-treatises-1764', 'sidney-discourses-1698',
           'tyrrell-patriarcha-1681', 'vattel-defense-1741')


def vocab_all(): return mc.vocabulary(skip=VA_SKIP)


def vocab_en():
    """Folded words of the English editions of the collection (VE_EDITIONS), with their counts: a word of an OCR reading counts as a
    word only if it is found there twice (the Latin and French of the collection hold many short words that the OCR makes of noise)."""
    V = collections.Counter()
    for ed in VE_EDITIONS:
        tf = os.path.join(ROOT, 'editions', ed, 'text.json')
        for u in json.load(open(tf, encoding='utf-8'))['units']:
            for t in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]: V.update(x[0] for x in mc.tokens(t))
    return V


def text_units():
    return json.load(open(os.path.join(EDD, 'text.json'), encoding='utf-8'))['units']


def part_text(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


def parts_of(u): return [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]


def span_reading(al, n, i1, i2):
    """What an aligned OCR reads at text tokens i1..i2 (n tokens in the part): (j1, j2) of its stream between the matched words
    on either side, or None (not aligned there, or the place is at an end of the part)."""
    if al is None or i1 == 0 or i2 >= n: return None
    m = al[3]
    if i1 - 1 not in m or i2 not in m: return None
    j1, j2 = m[i1 - 1] + 1, m[i2]
    if j2 < j1 or j2 - j1 > 3 * (i2 - i1) + 6: return None
    return j1, j2


def print_places(als, ks, n):
    """The places where a print may differ, from its two OCRs: runs of text tokens that no OCR of the print matches where it is
    aligned (a token counts only for an OCR that matches a token within ten on either side), and the points where every OCR that
    matches the words on both sides reads words between them."""
    ms = [als[k][3] for k in ks if als[k]]
    if not ms: return []
    keys = [sorted(m) for m in ms]
    import bisect
    def present(m, km, i):
        q = bisect.bisect_left(km, i - 10)
        return q < len(km) and km[q] <= i + 10
    diff = [False] * n
    for i in range(n):
        pres = [m for m, km in zip(ms, keys) if present(m, km, i)]
        diff[i] = bool(pres) and all(i not in m for m in pres)
    out = []; i = 0
    while i < n:
        if diff[i]:
            j = i
            while j < n and diff[j]: j += 1
            out.append([i, j]); i = j
        else: i += 1
    for i in range(1, n):   # insertions
        if diff[i - 1] or diff[i]: continue
        got = [m[i] - m[i - 1] - 1 for m in ms if i - 1 in m and i in m]
        if got and all(g > 0 for g in got): out.append([i, i])
    out.sort()
    merged = []
    for a, b in out:
        if merged and a <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], b)
        else: merged.append([a, b])
    return merged


def places_of(als, n):
    """The places of a part where the 1st or the 2nd may differ: the places of each print (print_places), merged where they
    overlap or touch."""
    sp = sorted(tuple(x) for ks in OCRS.values() for x in print_places(als, ks, n))
    out = []
    for a, b in sp:
        if out and a <= out[-1][1]: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return [tuple(x) for x in out]


def ligature(a, b):
    """b (OCR, folded) is a with the ct or st ligature, or a long s, read as other letters (ft, d, &, et, fl, fi)."""
    for x, ys in (('ct', ('ft', 'd', 'et', 'tt', 'dt', 'c', 't', 'a')), ('ft', ('fl', 'fi', 'ff', 'f', 'h')), ('ff', ('fl', 'fi', 'f', 'h', 'ft'))):
        for i in range(len(a)):
            if a[i:i + len(x)] == x:
                for y in ys:
                    if a[:i] + y + a[i + len(x):] == b: return True
    return False


def final_s(x, y):
    """The words x and y (folded) differ by a final s (f here): a round s, which the OCR reads well (convulsion, convulsions)."""
    return len(x) == len(y) and any(p != q for p, q in zip(x, y)) and all(p == q or p + 'f' == q or q + 'f' == p for p, q in zip(x, y))


RANK = ['same', 'noise', 'nonword', 'small', 'spelling', 'real']


def clean(tt, wt):
    """The OCR tokens without what the page foot adds: a signature (one letter: B, L2) and a catchword repeated before the first
    word of the next page (fore fore)."""
    out = []
    for w in wt:
        if len(w) == 1 and w not in ('a', 'i', 'o') and w not in tt: continue
        if out and w == out[-1] and tt.count(w) < 2: continue
        out.append(w)
    return out


def judge(tt, wt, V, notewords=''):
    """The kind of the difference between text tokens tt and OCR tokens wt (folded): 'same' (word division only), 'noise' (a long
    s, a ligature or letters the OCR takes for others), 'nonword' (an OCR word that is no word of the collection), 'small' (a letter
    or two, a final s, a short word added or dropped), 'spelling' (a period spelling: a letter doubled, an e or a u, e and i, y and
    i) or 'real' (other words)."""
    import difflib
    wt = clean(tt, wt)
    if ''.join(tt) == ''.join(wt): return 'same'
    best = 'same'
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, tt, wt, autojunk=False).get_opcodes():
        if tag == 'equal': continue
        x, y = tt[i1:i2], wt[j1:j2]; a, b = ''.join(x), ''.join(y)
        if a == b: k = 'same'
        elif len(y) >= 2 and any(' '.join(y[q:q + 2]) in notewords for q in range(len(y) - 1)) and not any(' '.join(x[q:q + 2]) in notewords for q in range(len(x) - 1)): k = 'noise'   # words of a note at the page foot
        elif final_s(x, y): k = 'small'
        elif y and any(V.get(w, 0) < 2 for w in y):
            k = 'noise' if (not a or difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.6 or len(b) <= 2) else 'nonword'
        elif x and y and (mc.longs(a, b) or ligature(a, b) or noise(a, b) or mc.ocr_letters(a, b)): k = 'noise'
        elif not y: k = 'real' if (len(a) >= 4 or len(x) >= 2) else 'small'
        elif not x: k = 'real' if (len(b) >= 4 or len(y) >= 2) else 'small'
        elif mc.spelling(a, b): k = 'spelling'
        elif mc.lev(a, b) <= 2: k = 'small'
        else: k = 'real'
        if RANK.index(k) > RANK.index(best): best = k
    return best


def collate(V, Ws):
    units = [u for u in text_units() if u['div'] not in SKIP]
    places = []; big = []; share = collections.defaultdict(list); unal = []; cover = collections.defaultdict(set)
    for ui, u in enumerate(units):
        near = units[max(0, ui - 2):ui + 3]
        for part, text in parts_of(u):
            notewords = ' | '.join(' '.join(t[0] for t in mc.tokens(n_['text'])) for x in near for q, n_ in enumerate(x.get('notes', [])) if (x is not u or part != 'n%d' % q))
            tk = mc.tokens(text); T = [t[0] for t in tk]; n = len(T)
            als = {k: (mc.align(T, Ws[k]) if n >= 6 else None) for k in Ws}
            for k, al in als.items():
                share[(part == 't', k)].append(al[0] if al else 0)
                if al: cover[k].update(al[3].values())
            for P, ks in OCRS.items():
                if not any(als[k] for k in ks): unal.append({'unit': u['id'], 'part': part, 'print': P, 'n': n, 'ocr': [k for k in ks if als[k]]})
            for i1, i2 in places_of(als, n):
                tt = T[i1:i2]
                if i2 > i1: a, b = tk[i1][1], tk[i2 - 1][2]
                else: a = b = tk[i1 - 1][2] if i1 > 0 else 0
                c = {'unit': u['id'], 'part': part, 'i1': i1, 'i2': i2, 'at': [a, b], 'text': text[a:b],
                     'before': text[tk[max(0, i1 - 3)][1]:tk[i1 - 1][2]] if i1 > 0 else '',
                     'after': text[tk[i2][1]:tk[min(n, i2 + 3) - 1][2]] if i2 < n else '', 'tt': tt, 'ocr': {}, 'j': {}, 'dec': {}, 'kind': {}}
                c['near'] = {}
                for k in Ws:
                    r = span_reading(als[k], n, i1, i2)
                    if r: c['j'][k] = list(r); c['ocr'][k] = Ws[k].original(*r) if r[1] > r[0] else ''
                    q = mc.near(als[k], i1, i2, 6) or mc.near(als[k], i1, i2, 30)
                    if q: c['near'][k] = list(q)
                for P, ks in OCRS.items():
                    rs = {k: Ws[k].words[c['j'][k][0]:c['j'][k][1]] for k in ks if k in c['j']}
                    kinds = {k: judge(tt, w, V, notewords) for k, w in rs.items()}
                    for k, w in rs.items():   # one OCR reads nothing where the text has words: no word printed there only if its neighbours stand a word space apart
                        if kinds[k] == 'real' and not clean(tt, w) and len(rs) == 1 and not gap_ok(Ws[k], c['j'][k][0]): kinds[k] = 'noise'
                        if kinds[k] == 'real' and not clean(tt, w) and len(rs) == 2 and rs[ks[0]] != rs[ks[1]] and not gap_ok(Ws[k], c['j'][k][0]): kinds[k] = 'noise'
                    c['kind'][P] = kinds
                    ws = list(rs.values())
                    long_ = len(tt) > MAXW or any(len(w) > MAXW for w in ws)
                    lost = bool(rs) and len(tt) >= 4 and all(len(w) < len(tt) and lines_lost(Ws[k], *c['j'][k]) for k, w in rs.items())
                    if 'same' in kinds.values(): d = 'text'
                    elif not rs: d = 'not aligned'
                    elif long_: d = 'long'
                    elif lost: d = 'line lost'
                    elif len(ws) == 2 and ws[0] == ws[1]: d = 'agree ' + kinds[ks[0]]
                    else: d = 'one ' + max(kinds.values(), key=RANK.index)
                    c['dec'][P] = d
                d = c['dec']; vals = set(d.values())
                if vals == {'text'}: continue
                lt = ''.join(tt)
                b3 = [Ws[k].words[c['j'][k][0]:c['j'][k][1]] for k in THIRD if k in c['j']]
                c['third_as_early'] = any(''.join(w) != lt and any(w == Ws[kk].words[c['j'][kk][0]:c['j'][kk][1]] for P in OCRS for kk in OCRS[P] if kk in c['j']) for w in b3)
                strong = {'agree real', 'agree spelling'}
                # the script confirms only other words for words (an addition or omission may be a line or a word the OCR lost)
                drop = not tt or any(v in strong and not clean(tt, Ws[OCRS[P][0]].words[c['j'][OCRS[P][0]][0]:c['j'][OCRS[P][0]][1]]) for P, v in d.items())
                if 'long' in vals and not vals & (strong | {'agree small', 'one real', 'one spelling'}): c['class'] = 'long'; big.append(c); continue
                if vals <= strong | {'text'} and not c['third_as_early'] and not drop: c['class'] = 'confirmed'
                elif vals & (strong | {'agree small', 'one real', 'one spelling'}): c['class'] = 'read'
                elif 'not aligned' in vals and len(tt) >= 3 and vals <= {'not aligned', 'text', 'one noise', 'one small', 'agree noise', 'one nonword'}:
                    c['class'] = 'read'   # a print whose OCRs are not aligned at the place (most often the first or last words of a part)
                elif vals & {'agree nonword', 'agree small'}: c['class'] = 'agree, not a word'
                elif 'one small' in vals: c['class'] = 'one OCR, small'
                else: c['class'] = 'noise'
                places.append(c)
    for key in sorted(share): print('text' if key[0] else 'notes', key[1], 'mean share', round(sum(share[key]) / len(share[key]), 3), len(share[key]))
    return places, big, unal, units, cover


# ---------- passages: what a print has that the text lacks
MINRUN = 12


def uncovered(Ws, cover, VE):
    """Runs of at least MINRUN words of a print's OCR that no part of the text accounts for, within the leaves of the text, nine in
    ten of them words of the English collection: [(print, OCR, j1, j2)]. A run of one OCR counts if the other OCR of the print
    reads its words (four in a row) and they are not accounted for there either."""
    out = []
    for P, ks in OCRS.items():
        for k in ks:
            Wk = Ws[k]; cov = cover[k]
            if not cov: continue
            lo, hi = min(cov), max(cov)
            j = lo
            while j <= hi:
                if j in cov: j += 1; continue
                e = j
                while e <= hi and e not in cov: e += 1
                ws = [w for w in Wk.words[j:e] if len(w) > 1]
                if len(ws) >= MINRUN and sum(VE.get(w, 0) >= 2 for w in ws) >= 0.9 * len(ws):
                    o = [x for x in ks if x != k][0]; Wo = Ws[o]
                    hits = [Wo.ix.get(tuple(Wk.words[q:q + 5])) for q in range(j, e - 4)]
                    hits = [h[0] for h in hits if h and len(h) == 1]
                    other = 'not found' if not hits else ('accounted for' if sum(h in cover[o] for h in hits) > len(hits) / 2 else 'not accounted for')
                    out.append({'print': P, 'ocr': k, 'j': [j, e], 'leaf': Wk.toks[j][1], 'n': e - j, 'other': other, 'words': Wk.original(j, e)})
                j = e
    return out


# ---------- round 1: the batches of the first reading (Claude Sonnet)
TP = os.path.join(ROOT, 'tools', 'transcription')
JOBS = os.path.join(ROOT, 'work', 'open_problems', 'readers')
TITLE_LEAF = {'E1': 0, 'E2': 0}
ERRATA_LEAF = 3   # the errata of the 1st edition, after the advertisement


def page_img(Ws, P, lf, width=1000):
    """A whole page of print P, no wider than width (work/mackintosh/vg12/pages/)."""
    d = os.path.join(R, 'pages'); os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, '%s_n%d.jpg' % (PRINTS[P], lf))
    if not os.path.exists(fn):
        from PIL import Image
        im = Image.open(Ws[P + 'd'].image(lf)).convert('L')
        if im.width > width: im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
        im.save(fn, quality=80)
    return fn


def page_numbers(Ws):
    """leaf -> printed page of each print (the leaf less OFFSET, from the Introduction on)."""
    return {P: {lf: lf - OFFSET for lf in range(OFFSET + 1, len(Ws[P + 'd'].leaves))} for P in OCRS}


def crops_for(c, Ws):
    """The crops of a place: the lines of the 1st and of the 2nd that hold it, found from the OCR that reads the words on either
    side (Tesseract first), or else from the nearest words the OCRs align."""
    parts = []; c['leaf'] = {}
    for P, ks in OCRS.items():
        k = next((k for k in (ks[1], ks[0]) if k in c['j']), None); pad = 0
        if k: j1, j2 = c['j'][k]
        else:
            k = next((k for k in (ks[1], ks[0]) if k in c['near']), None); pad = 1
            if not k: continue
            j1, j2 = c['near'][k]
        Wk = Ws[k]
        lo = max(0, j1 - 4); hi = min(len(Wk.toks), max(j2, j1 + 1) + 4)
        for lf, im in Wk.crop(range(lo, hi), pad_lines=pad):
            parts.append(('%s   %s   leaf %d' % (c['key'], NAME[P], lf), im))
        c['leaf'][P] = Wk.place(lo)[0][0]
    return parts


def leaves_of(Ws, als, P):
    """The leaves of print P where its OCRs align a part."""
    ls = set()
    for k in OCRS[P]:
        al = als.get(k)
        if al: ls.update(Ws[k].toks[j][1] for j in al[3].values())
    return sorted(ls)


OFFSET = 3   # both prints: the leaf of printed page p is p + 3 (the running heads of all four OCRs agree on it, from the Introduction to the end)


def print_leaf(printed):
    """The leaf of the 1st and of the 2nd that holds the base's printed page (the pages *203 to *205 of the base, not in the earlier
    prints, fall between their pages 202 and 203)."""
    t = str(printed).strip('[]')
    if t.startswith('*'): return int(t[1:]) + OFFSET
    if re.fullmatch(r'[ivxl]+', t):   # the 3rd numbers the Introduction in roman; the earlier prints page it 1 to 13
        v = {'i': 1, 'v': 5, 'x': 10, 'l': 50}; n = 0
        for a, b in zip(t, t[1:] + ' '): n += -v[a] if v.get(b, 0) > v[a] else v[a]
        return n + OFFSET
    return int(t) + OFFSET if t.isdigit() else None


def base_pages(u, part, Ws):
    """The base's printed pages of a part: for a note, the pages of the unit where the 3rd's OCRs find it."""
    pg = [p['printed'] for p in u['pages']]
    if part == 't': return pg
    T = [t[0] for t in mc.tokens(part_text(u, part))]
    lf2pg = {p['leaf']: p['printed'] for p in u['pages']}
    got = []
    for k in THIRD:
        al = mc.align(T, Ws[k])
        if al: got += [lf2pg[Ws[k].toks[j][1]] for j in al[3].values() if Ws[k].toks[j][1] in lf2pg]
    return sorted(set(got), key=pg.index) if got else pg


def passages(Ws, unal, units):
    """The passages to read on whole pages: the parts of the text that a print's OCRs do not find (a note or a paragraph the print
    may lack), the title pages, the advertisement and errata leaves, and the last pages of each print (where the 3rd adds Section VI)."""
    U = {u['id']: u for u in units}; order = [u['id'] for u in units]; ALL = {u['id']: u for u in text_units()}
    groups = collections.defaultdict(list)
    for x in unal:
        if x['n'] >= 6: groups[(x['unit'], x['part'])].append(x['print'])
    items = []
    for (uid, part), ps in sorted(groups.items(), key=lambda g: (order.index(g[0][0]), g[0][1] != 't', g[0][1])):
        u = U[uid]; k = order.index(uid)
        pg = base_pages(u, part, Ws)
        lfs = sorted({print_leaf(p) for p in pg if print_leaf(p)})
        if any(str(p).startswith('*') for p in pg): lfs = [lfs[0] - 1, lfs[0]]   # the earlier prints go from p. 202 to p. 203
        lfs = lfs[:4]
        text = part_text(u, part)
        w = text.split()
        show = text if len(w) <= 90 else ' '.join(w[:45]) + ' […] ' + ' '.join(w[-30:])
        it = {'key': 'p%s.%s' % (uid, part), 'unit': uid, 'task': 'passage', 'where': 'a footnote' if part != 't' else 'a paragraph of the text',
              'base_pages': pg, 'passage': show, 'ocr_misses_it_in': [PRINTS[P] for P in ps],
              'pages1st': [page_img(Ws, 'E1', lf) for lf in lfs] if 'E1' in ps else [], 'pages2nd': [page_img(Ws, 'E2', lf) for lf in lfs] if 'E2' in ps else []}
        if part == 't':
            it['before'] = ' '.join(U[order[k - 1]]['text'].split()[-12:]); it['after'] = ' '.join(U[order[k + 1]]['text'].split()[:12])
        items.append(it)
    items.append({'key': 'ptitle', 'task': 'title', 'pages1st': [page_img(Ws, 'E1', TITLE_LEAF['E1'])], 'pages2nd': [page_img(Ws, 'E2', TITLE_LEAF['E2'])],
                  'passage': ALL['Tit']['text']})
    adv = [x for x in ALL.values() if x['div'] == 'Adv']
    items.append({'key': 'padv', 'task': 'advertisement', 'pages1st': [page_img(Ws, 'E1', lf) for lf in (2, 3)], 'pages2nd': [page_img(Ws, 'E2', lf) for lf in (2, 3)],
                  'passage': ' '.join(' '.join(x['text'].split()) for x in adv)})
    last = U[order[-1]]
    T = [t[0] for t in mc.tokens(last['text'])]
    end = {}
    for P in OCRS:
        lo = min(leaves_of(Ws, {kk: mc.align(T, Ws[kk]) for kk in OCRS[P]}, P))
        end[P] = [page_img(Ws, P, lf) for lf in range(lo, min(lo + 3, len(Ws[P + 'd'].leaves)))]
    items.append({'key': 'pend', 'task': 'end', 'pages1st': end['E1'], 'pages2nd': end['E2'], 'base_pages': [p['printed'] for p in last['pages']],
                  'passage': ' '.join(last['text'].split()[:30]) + ' […] ' + ' '.join(last['text'].split()[-60:])})
    return items


def cmd_cands():
    for d in ('img', 'in', 'out', 'pin', 'pout'): os.makedirs(os.path.join(R, d), exist_ok=True)
    V = vocab_all(); Ws = witnesses(V)
    places, big, unal, units, cover = collate(vocab_en(), Ws)
    allp = places + big
    order = {u['id']: n for n, u in enumerate(units)}
    allp.sort(key=lambda c: (order[c['unit']], c['part'] != 't', c['part'], c['i1']))
    for n, c in enumerate(allp): c['key'] = 'v%04d' % n
    pn = page_numbers(Ws)
    # a sample of the places the script leaves unread, to measure what it misses
    rnd = random.Random(1791)
    for cl, n in (('noise', 30), ('one OCR, small', 15), ('confirmed', 15)):
        xs = [c for c in allp if c['class'] == cl]
        for c in rnd.sample(xs, min(n, len(xs))): c['sample'] = True
    toread = [c for c in allp if c['class'] in ('read', 'long') or c.get('sample')]
    U = {u['id']: u for u in units}
    for c in toread:
        c['image'] = os.path.join(R, 'img', c['key'] + '.jpg')
        parts = crops_for(c, Ws)
        c['pageimgs'] = []
        for P in OCRS:
            if P not in c['leaf']:   # no OCR of this print stands near the place: the whole pages of the base's pages
                lfs = sorted({print_leaf(p['printed']) for p in U[c['unit']]['pages'] if print_leaf(p['printed'])})
                c['pageimgs'] += [page_img(Ws, P, lf) for lf in lfs[:2]]
                c['leaf'][P] = lfs[0]
        if parts: mc.stack(parts, c['image'])
        else: c['image'] = ''
        c['pages'] = {P: pn[P].get(lf) for P, lf in c['leaf'].items()}
    for c in allp:
        if c['class'] == 'confirmed':
            c['leaf'] = {P: Ws[next(k for k in (OCRS[P][1], OCRS[P][0]) if k in c['j'])].toks[c['j'][next(k for k in (OCRS[P][1], OCRS[P][0]) if k in c['j'])][0]][1]
                         for P in OCRS if any(k in c['j'] for k in OCRS[P])}
            c['pages'] = {P: pn[P].get(lf) for P, lf in c['leaf'].items()}
    unc = uncovered(Ws, cover, vocab_en())
    pas = passages(Ws, unal, units)
    json.dump({'places': allp, 'unal': unal, 'uncovered': unc, 'passages': pas, 'pn': {P: {str(k): v for k, v in d.items()} for P, d in pn.items()}},
              open(os.path.join(R, 'cands.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs = []
    for b in range(0, len(toread), PER):
        n = b // PER + 1
        items = []
        for c in toread[b:b + PER]:
            it = {'key': c['key'], 'unit': c['unit'], 'where': 'the text' if c['part'] == 't' else 'a footnote', 'image': c['image'],
                  'before': c['before'], 'words': c['text'], 'after': c['after']}
            if c['pageimgs']: it['pages'] = c['pageimgs']
            items.append(it)
        fin = os.path.join(R, 'in', 'b%02d.json' % n); fout = os.path.join(R, 'out', 'b%02d.json' % n)
        json.dump({'items': items}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'VG12-R%02d' % n, 'model': 'Claude Sonnet',
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (os.path.join(TP, 'READ_PROMPT_VG12.md'), fin, fout)})
    PP = 9
    for b in range(0, len(pas), PP):
        n = b // PP + 1
        fin = os.path.join(R, 'pin', 'p%02d.json' % n); fout = os.path.join(R, 'pout', 'p%02d.json' % n)
        json.dump({'items': pas[b:b + PP]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'VG12-P%02d' % n, 'model': 'Claude Sonnet',
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (os.path.join(TP, 'PASSAGE_PROMPT_VG12.md'), fin, fout)})
    json.dump(jobs, open(os.path.join(JOBS, 'vg12_round1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('places', len(allp), collections.Counter(c['class'] for c in allp))
    print('to read', len(toread), 'passages', len(pas), 'jobs', len(jobs), 'uncovered runs', len(unc))


# ---------- round 2: Claude Opus checks the first reading and reads the places the error sample showed the script had set aside
RECROP = ('v0039 v0103 v0256 v0265 v0347 v0392 v0657 v0667 v0682 v0683 v0708 v0733 v0760 v0957 v0999 v1034 v1142 v1184 v1185 '
          'v1214 v1309 v1356 v1383 v1480 v1871 v1872 v1873 v2025').split()   # crops that missed the place (the first readers' notes)
FIX1 = {'v0599': {'same2nd': 'no'}}   # the reader's own correction: the 2nd prints "even of those nations"
NOTCHANGE = {'v1379': 'the 3rd prints "Calonne, p. 383." as a note of its own (*); text.json joins it to the note marked †'}
PNAME = {'E1': '1st', 'E2': '2nd'}


def round1():
    R = {}
    for f in sorted(glob.glob(os.path.join(R_, 'out', 'b*.json'))):
        for r in json.load(open(f, encoding='utf-8'))['readings']: R[r['key']] = r
    for k, fx in FIX1.items(): R[k].update(fx)
    PS = {}
    for f in sorted(glob.glob(os.path.join(R_, 'pout', 'p*.json'))):
        for r in json.load(open(f, encoding='utf-8'))['passages']: PS[r['key']] = r
    return R, PS


R_ = R


def rtoks(s):
    """Folded tokens of a reader's copy: a word divided at a line end (|) joined, [?] kept as a mark of doubt."""
    s = re.sub(r'[-¬]\s*\|\s*', '', s or ''); s = re.sub(r'(?<=\w)\|(?=\w)', '', s); s = s.replace('|', ' ')
    return [t[0] for t in mc.tokens(s)]


def ocr_words(s):
    """Folded tokens of an OCR reading, a word divided at a line end joined."""
    return [t[0] for t in mc.tokens(re.sub(r'[-¬]\s+', '', s or ''))]


def rdiff(bt, rt):
    """The differences of a reading rt from the base tokens bt: [(i1, i2, j1, j2)], word division aside."""
    import difflib
    return [(i1, i2, j1, j2) for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, bt, rt, autojunk=False).get_opcodes()
            if tag != 'equal' and ''.join(bt[i1:i2]) != ''.join(rt[j1:j2])]


def stretch(c):
    return rtoks(c['before']), rtoks(c['text']), rtoks(c['after'])


def status(c, r, P, Ws):
    """What the first reading of print P says at place c: 'none' (no reading, or the reader unsure), 'same' (the base's words),
    'ocr' (other words, which an OCR of the print reads too), 'other' (other words no OCR supports)."""
    p = PNAME[P]; rd = r.get('reads' + p, ''); sm = r.get('same' + p, '')
    if not rd or sm in ('', 'unsure') or '[?]' in rd: return 'none'
    bt, wt, at = stretch(c); base = bt + wt + at; rt = rtoks(rd)
    ops = rdiff(base, rt)
    if not ops: return 'same'
    ocrs = {k: ocr_words(c['ocr'][k]) for k in OCRS[P] if k in c['ocr']}
    if rt[:len(bt)] == bt and (not at or rt[len(rt) - len(at):] == at):
        mid = rt[len(bt):len(rt) - len(at)] if at else rt[len(bt):]
        if any(''.join(clean(wt, o)) == ''.join(mid) for o in ocrs.values()): return 'ocr'
    # each difference: its words in an OCR of the print near the place (a word left out cannot be checked so)
    for i1, i2, j1, j2 in ops:
        ins = rt[j1:j2]
        if not ins: return 'other'
        ok = False
        for k in OCRS[P]:
            q = c['j'].get(k) or c['near'].get(k)
            if not q: continue
            win = ''.join(Ws[k].words[max(0, q[0] - 15):q[1] + 15])
            if ''.join(ins) in win: ok = True
        if not ok: return 'other'
    return 'ocr'


def conflict(c, P):
    """Both OCRs of print P agree on other words at the place (not a signature or a single letter)."""
    ws = [clean(c['tt'], [w for w in ocr_words(c['ocr'][k]) if len(w) > 1]) for k in OCRS[P] if k in c['ocr']]
    if not (len(ws) == 2 and ws[0] == ws[1] and ''.join(ws[0]) != ''.join(c['tt']) and c['dec'].get(P) in ('agree real', 'agree spelling')): return False
    bt, wt, at = stretch(c); w = ws[0]
    return not (w and not c['tt'] and (w == at[:len(w)] or w == bt[-len(w):]))   # the OCR's span takes in a word on either side


def worth_reading(c, VE, VA):
    """A place the script set aside where an OCR of a print reads other words of the language (a word divided at a line end
    joined): 'two' if both OCRs of the print agree, 'one' if one reads so and no confusion of letters explains it, else None."""
    tag = None
    for P, ks in OCRS.items():
        if c['dec'].get(P) in ('line lost', 'long', 'not aligned', 'text'): continue
        ws = {k: clean(c['tt'], ocr_words(c['ocr'][k])) for k in ks if k in c['ocr']}
        agree = len(ws) == 2 and len({tuple(w) for w in ws.values()}) == 1
        for k, w in ws.items():
            a, b = ''.join(c['tt']), ''.join(w)
            if not w or a == b or (len(w) == 1 and len(b) == 1): continue
            if not all(VE.get(x, 0) or VA.get(x, 0) for x in w): continue   # words found somewhere in the collection
            if a and (mc.longs(a, b) or ligature(a, b)): continue
            if len(a) > 3 and len(b) < len(a) and a.startswith(b) and len(a) - len(b) > 2: continue   # a word cut at the line end
            pre = len(b) < len(a) and a.endswith(b) and len(a) - len(b) >= 2   # a prefix more or less (interested, disinterested)
            if agree: tag = 'two'
            elif pre or not (a and noise(a, b)): tag = tag or 'one'
    return tag


# the places of the 1st's errata list that the round-1 sets left out (the errata say what the 1st prints there)
ERRATA_KEYS = ('v0170', 'v0435', 'v1931', 'v2022')
ERRATA_EXTRA = (('S3.3', 't', 'finds the last preponderate'),)   # p. 167 l. 12 "find": the collation made no place here


def extra_place(Ws, units, uid, part, phrase):
    """A place made by hand at the first word of phrase in a part, with the OCR readings and crops of both prints."""
    text = part_text(units[uid], part); tk = mc.tokens(text); T = [t[0] for t in tk]; n = len(T)
    a = text.index(phrase); i1 = next(i for i, t in enumerate(tk) if t[1] >= a); i2 = i1 + 1
    c = {'key': 'x%s.%s.%d' % (uid, part, i1), 'unit': uid, 'part': part, 'i1': i1, 'i2': i2, 'at': [tk[i1][1], tk[i1][2]],
         'text': text[tk[i1][1]:tk[i1][2]], 'before': text[tk[max(0, i1 - 3)][1]:tk[i1 - 1][2]], 'after': text[tk[i2][1]:tk[min(n, i2 + 3) - 1][2]],
         'tt': T[i1:i2], 'ocr': {}, 'j': {}, 'near': {}, 'dec': {}, 'kind': {}, 'class': 'errata'}
    for k in Ws:
        al = mc.align(T, Ws[k])
        r = span_reading(al, n, i1, i2)
        if r: c['j'][k] = list(r); c['ocr'][k] = Ws[k].original(*r)
        q = mc.near(al, i1, i2, 6)
        if q: c['near'][k] = list(q)
    return c


def base_leaf(c, units, P):
    """The leaf of print P that holds the base's page of the place (the prints go page for page with the base)."""
    u = units[c['unit']]
    if c['part'] == 't' and u.get('pb'):
        pg = u['pages'][0]['printed']
        for off, vol, scan, printed in u['pb']:
            if off <= c['at'][0]: pg = printed
        return print_leaf(pg)
    return c['leaf'].get(P) or print_leaf(u['pages'][0]['printed'])


def cmd_check():
    for d in ('cin', 'cout', 'rin', 'rout'): os.makedirs(os.path.join(R, d), exist_ok=True)
    C = json.load(open(os.path.join(R, 'cands.json'), encoding='utf-8'))
    C['places'] = [c for c in C['places'] if not c['key'].startswith('x')]   # made by an earlier run of this step
    P_ = {c['key']: c for c in C['places']}
    R1, PS = round1()
    V = vocab_all(); Ws = witnesses(V); VE = vocab_en()
    units = {u['id']: u for u in text_units()}
    rnd = random.Random(17910829)
    st = {}; checks = []; why = collections.Counter()
    for k, r in R1.items():
        c = P_[k]
        if k in NOTCHANGE: continue
        st[k] = {P: status(c, r, P, Ws) for P in OCRS}
        need = []
        if k in RECROP: need.append('recrop')
        if any(v == 'none' for v in st[k].values()): need.append('unsure')
        if any(v == 'other' for v in st[k].values()): need.append('other')
        if any(st[k][P] == 'same' and conflict(c, P) for P in OCRS): need.append('conflict')
        if need: checks.append((k, need)); why.update(need[:1]); c['need'] = need
    done = {k for k, _ in checks}
    ocr_ok = [k for k in st if k not in done and 'ocr' in st[k].values()]
    same = [k for k in st if k not in done and set(st[k].values()) == {'same'}]
    for k in rnd.sample(ocr_ok, 15): checks.append((k, ['sample: reading as an OCR'])); why['sample ocr'] += 1
    for k in rnd.sample(same, 10): checks.append((k, ['sample: as the base'])); why['sample same'] += 1
    order = {c['key']: n for n, c in enumerate(C['places'])}
    checks.sort(key=lambda x: order[x[0]])
    items = []
    for k, need in checks:
        c = P_[k]; r = R1[k]
        it = {'key': k, 'unit': c['unit'], 'where': 'the text' if c['part'] == 't' else 'a footnote', 'image': c['image'],
              'before': c['before'], 'words': c['text'], 'after': c['after'],
              'reading1st': r.get('reads1st', ''), 'reading2nd': r.get('reads2nd', ''), 'reader_note': r.get('note', '')}
        for P in OCRS:
            p = PNAME[P]
            if 'recrop' in need or st[k][P] == 'none':
                if 'recrop' in need and st[k][P] != 'none' and not re.search(p, r.get('note', '')): continue
                L = base_leaf(c, units, P); lo = c['leaf'].get(P, L)
                lfs = list(range(min(L, lo), max(L, lo) + 1))[:3] if L != lo else [L, L + 1]
                it['pages' + p] = [page_img(Ws, P, lf) for lf in lfs if 0 <= lf < len(Ws[P + 'd'].leaves)]
        items.append(it)
    # whole pages: the errata of the 1st and the end of both prints, as the passage readers copied them
    pas = {x['key']: x for x in json.load(open(os.path.join(R, 'cands.json'), encoding='utf-8'))['passages']}
    for key, what in (('padv', 'the errata list of the 1st edition, on the page after the advertisement (copy each entry, | between entries)'),
                      ('pend', 'each print from "Such are the sentiments" to FINIS, with | at the page break')):
        x = pas[key]; r = PS[key]
        items.append({'key': key, 'task': 'copy', 'what': what, 'pages1st': x['pages1st'][-1:] if key == 'padv' else x['pages1st'],
                      'pages2nd': [] if key == 'padv' else x['pages2nd'],
                      'reading1st': r['reads1st'].split('ERRATA.|', 1)[-1] if key == 'padv' else r['reads1st'],
                      'reading2nd': '' if key == 'padv' else r['reads2nd'], 'reader_note': r.get('note', '')})
    # places the script set aside where an OCR reads other words (found after the error sample of round 1)
    VA = V
    new = [c for c in C['places'] if c['key'] not in R1 and (c['key'] in ERRATA_KEYS or
           (c['class'] in ('noise', 'one OCR, small', 'agree, not a word') and worth_reading(c, VE, VA)))]
    new += [extra_place(Ws, units, *x) for x in ERRATA_EXTRA]
    # batches in order: the errata places and the places both OCRs of a print agree on, then the places of one OCR only
    for c in new: c['why2'] = 'errata' if (c['key'] in ERRATA_KEYS or c['key'].startswith('x')) else worth_reading(c, VE, VA)
    new.sort(key=lambda c: ({'errata': 0, 'two': 1, 'one': 2}[c['why2']], order.get(c['key'], 0)))
    pn = page_numbers(Ws)
    for c in new:
        c['image'] = os.path.join(R, 'img', c['key'] + '.jpg')
        parts = crops_for(c, Ws)
        if parts: mc.stack(parts, c['image'])
        c['pages'] = {P: pn[P].get(lf) for P, lf in c['leaf'].items()}
        c['round'] = 2
    newk = {c['key'] for c in new}
    for c in C['places']:
        if c['key'] in newk: c.update(next(x for x in new if x['key'] == c['key']))
    C['places'] += [c for c in new if c['key'].startswith('x')]
    json.dump(C, open(os.path.join(R, 'cands.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs = []
    CPER = 18
    for b in range(0, len(items), CPER):
        n = b // CPER + 1
        fin = os.path.join(R, 'cin', 'c%02d.json' % n); fout = os.path.join(R, 'cout', 'c%02d.json' % n)
        json.dump({'items': items[b:b + CPER]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'VG12-C%02d' % n, 'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (os.path.join(TP, 'CHECK_PROMPT_VG12.md'), fin, fout)})
    for b in range(0, len(new), PER):
        n = b // PER + 1
        its = [{'key': c['key'], 'unit': c['unit'], 'where': 'the text' if c['part'] == 't' else 'a footnote', 'image': c['image'],
                'before': c['before'], 'words': c['text'], 'after': c['after']} for c in new[b:b + PER]]
        fin = os.path.join(R, 'rin', 'r%02d.json' % n); fout = os.path.join(R, 'rout', 'r%02d.json' % n)
        json.dump({'items': its}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        kinds = sorted({c['why2'] for c in new[b:b + PER]})
        print('N%02d' % n, kinds)
        jobs.append({'task': 'VG12-N%02d' % n, 'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (os.path.join(TP, 'READ_PROMPT_VG12.md'), fin, fout)})
    json.dump(jobs, open(os.path.join(JOBS, 'vg12_round2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('status', collections.Counter(v for d in st.values() for v in d.values()))
    print('checks', len(items), dict(why), 'pages in', sum(1 for i in items if 'pages1st' in i or 'pages2nd' in i))
    print('new reads', len(new), collections.Counter(c['why2'] for c in new), 'jobs', len(jobs))


# ---------- write: the layer changes-1791-1st-2nd and its marks in work/mackintosh/vg/data.json
LAYER = 'changes-1791-1st-2nd'
OLD_TITLE = 'reading of the 1st or 2nd edition (the card names the print)'   # tools/convert_mackintosh.py reads the marks back with it
DATA = os.path.join(W, 'vg', 'data.json')
# the coordinator's and Claude Opus's word on places the checks left open: broken type, a damaged letter
OVERRIDE = {('v1525', '1st'): 'base',   # "twc": a damaged o (one OCR reads "twe", the other nothing)
            ('v1738', '1st'): 'base',   # "o?": a damaged f
            ('v0974', '1st'): 'base', ('v1721', '1st'): 'base', ('v1726', '2nd'): 'base',   # "arc", "word?", "nc": broken type
            ('v0558', '2nd'): 'base', ('v1336', '2nd'): 'base', ('v0037', '2nd'): 'base',   # "aud", "ce", "aud": a blotted or turned letter
            ('v1931', '1st'): 'base',   # "num?is": a blot; "nummis" is probable (the errata name a "numeris" this copy does not show)
            ('v0435', '1st'): ('read', 'asserted among the Jacobites, or in the', 3),   # blotted; the width fits "Jacobites", which the errata name
            # my own look at the page images: the OCRs lost a line or a letter, or the reader took the wrong line
            ('v1492', '1st'): 'base', ('v1507', '1st'): 'base', ('v1508', '1st'): 'base',   # "Ca-|binet, and the opposition ..."; "One circumstance ... the Legislature—the exclusion"
            ('v0759', '2nd'): 'base', ('v1947', '2nd'): 'base',   # "so" above the signature K 4; "the" in the gutter
            ('v0048', '2nd'): 'base',   # the reader copied the sentence of Intr.9; the 2nd's list reads "France. II. The Composition" (leaf 12)
            # the reader's copy cut where it runs past the place, or where the place's words end (the reader's note says so)
            ('v0079', '1st'): ('read', 'hostile to the views of', 2),   # the rest, "of kingly or popular tyrants.", is v0081's
            ('v1579', '1st'): ('read', 'Her Exchequer was too ruinously beggared for adopting', 2),   # "this" is the 3rd's next word
            ('v1075', '1st'): ('read', '', 2),
            ('v1980', '1st'): ('read', 'branches of the legislature have never been formidable', 4)}   # "1st lacks 'King and'; copied from 'the branches'"   # "the paragraph ends at 'form.'": the 1st lacks "the existence of those natural rights"
# passages a print lacks, besides the whole notes and paragraphs the passage readers found wanting: (unit, part, first words, prints)
ABSENT_TAIL = [('S4.48', 't', 'Happy if the example', ('E1', 'E2'),   # both prints end Section IV here (v1635-v1637)
                'Section IV ends with “the happiness of mankind.” (2nd ed.) or “the happiness of humanity.” (1st ed.).'),
               ('S2.12', 'n1', 'See also M. CONDORCET', ('E2',),   # the passage reader: the 2nd's note ends at "Seminary."
                'In 2nd ed. the note ends at “Seminary.”; 1st ed. lacks the whole note.')]
BROKEN_KEYS = ('v1525', 'v1738', 'v0974', 'v1721', 'v1726', 'v0558', 'v1336', 'v1931', 'v0037')   # OVERRIDE: broken, turned or blotted letters
CONF_FIXED = ('v1492', 'v1508', 'v0759', 'v1947')   # OVERRIDE: places taken from both OCRs, read on the page images
BROKEN = {('e', 'c'), ('o', 'c'), ('c', 'e'), ('n', 'u'), ('u', 'n'), ('a', 's')}   # a damaged or turned letter, as the readers saw it


def checks2():
    C2 = {}
    for f in sorted(glob.glob(os.path.join(R, 'cout', 'c*.json'))):
        for r in json.load(open(f, encoding='utf-8'))['checks']: C2[r['key']] = r
    N2 = {}
    for f in sorted(glob.glob(os.path.join(R, 'rout', 'r*.json'))):
        for r in json.load(open(f, encoding='utf-8'))['readings']: N2[r['key']] = r
    return C2, N2


_VE = {}   # the English vocabulary (vocab_en), set by cmd_write


def rclean(s):
    """A reader's copy with the line ends taken out: a word divided with a hyphen joined, any other line mark (|) a space; FINIS dropped."""
    s = re.sub(r'[-¬]\s*\|\s*', '', s or '')
    def join(m):   # "pro|moted" is one word, "most|vigilant" two: two words only where each is a word and together they are not
        a, b = m.group(1), m.group(2); w = lambda x: _VE.get(mc.fold(x))
        return a + (' ' if w(a) and w(b) and not w(a + b) else '') + b
    s = re.sub(r'(\w+)\|(\w+)', join, s); s = s.replace('|', ' ')
    s = re.sub(r'\bF\s*I\s*N\s*I\s*S\.?\s*$', '', s.strip())
    return re.sub(r'\s+', ' ', s).strip()


def final_reading(c, P, R1, C2, N2):
    """('read', copy, rank), ('base',), ('absent',) or ('unread', why) for print P at place c. Rank: 4 checked by Claude Opus,
    3 read by Claude Opus, 2 read by Claude Sonnet (its differences supported by an OCR of the print), 1 both OCRs (the script)."""
    p = PNAME[P]; k = c['key']
    if (k, p) in OVERRIDE: o = OVERRIDE[(k, p)]; return o if isinstance(o, tuple) else (o,)
    if k in C2:
        v = C2[k]['verdict' + p]
        if v == 'right':
            rd = R1[k].get('reads' + p, '')
            return ('read', rd, 4) if rd and '[?]' not in rd else ('unread', 'no reading')
        if v == 'corrected': return ('read', C2[k]['reads' + p], 4) if C2[k]['reads' + p] else ('unread', 'no reading')
        if v == 'absent': return ('absent',)
        return ('unread', v)
    for src, rank in ((N2, 3), (R1, 2)):
        if k in src:
            r = src[k]; rd = r.get('reads' + p, ''); sm = r.get('same' + p, '')
            if not rd or sm in ('', 'unsure') or '[?]' in rd: return ('unread', 'unsure')
            return ('read', rd, rank)
    if c['class'] == 'confirmed':
        d = c['dec'].get(P)
        if d == 'text': return ('base',)
        if d in ('agree real', 'agree spelling'):
            o = re.sub(r'(?<=\w)- (?=\w)', '', c['ocr'][OCRS[P][0]].replace('ſ', 's')).split()
            b, a = c['before'].split(), c['after'].split()
            if o and b and mc.fold(o[0]) == mc.fold(b[-1]): o = o[1:]   # the OCR's span takes in a word of the context
            if o and a and mc.fold(o[-1]) == mc.fold(a[0]): o = o[:-1]
            return ('read', ' '.join(b + o + a), 1)
    return None


def rtok(s):
    return [(mc.fold(m.group()), m.start(), m.end()) for m in mc.WORDRE.finditer(s)]


def leaf_at(c, P, Ws, units):
    """The leaf of print P at place c: that of the first word of the place in an OCR of the print (Tesseract first), else the leaf
    of the base's page."""
    for k in (OCRS[P][1], OCRS[P][0]):
        q = c['j'].get(k) or c['near'].get(k)
        if q and q[0] < len(Ws[k].toks): return Ws[k].toks[q[0]][1]
    return base_leaf(c, units, P)


def where(P, lf):
    if lf is None: return NAME[P]
    if lf == 0: return '%s, title page' % NAME[P]
    if lf < OFFSET + 1: return '%s, leaf %d of the scan' % (NAME[P], lf)
    return '%s, p. %d' % (NAME[P], lf - OFFSET)


def plink(P, lf): return LINK.format(item=FILMS[P][0], leaf=lf)


def cmd_write():
    C = json.load(open(os.path.join(R, 'cands.json'), encoding='utf-8')); R1, PS = round1(); C2, N2 = checks2()
    V = vocab_all(); Ws = witnesses(V); VE = vocab_en(); _VE.update(VE)   # fixed vocabularies: the layer does not move with later editions
    units = {u['id']: u for u in text_units()}
    TOK = {}
    def toks(uid, part):
        if (uid, part) not in TOK: TOK[(uid, part)] = mc.tokens(part_text(units[uid], part))
        return TOK[(uid, part)]
    stats = collections.Counter(); unread = collections.Counter(); log = collections.defaultdict(list)
    # 1. the readings: (unit, part, T1, T2, copy, rank, print, leaf, source)
    readings = []; cover = collections.defaultdict(list); unread_sp = collections.defaultdict(list)
    for c in C['places']:
        if c['key'] in NOTCHANGE: continue
        u = units[c['unit']]
        if part_text(u, c['part'])[c['at'][0]:c['at'][1]] != c['text']: log['offsets moved'].append(c['key']); continue
        n = len(toks(c['unit'], c['part']))
        T1 = max(0, c['i1'] - len(mc.tokens(c['before']))); T2 = min(n, c['i2'] + len(mc.tokens(c['after'])))
        for P in OCRS:
            f = final_reading(c, P, R1, C2, N2)
            if f is None: continue
            if f[0] == 'unread':
                unread[f[1]] += 1; log['unread'].append((c['key'], PNAME[P], f[1])); unread_sp[(c['unit'], c['part'], P)].append((c['i1'], c['i2'])); continue
            if f[0] == 'base': cover[(c['unit'], c['part'], P)].append((T1, T2)); continue
            if f[0] == 'absent': continue   # inside a passage the print lacks (ABSENT_TAIL)
            readings.append((c['unit'], c['part'], T1, T2, rclean(f[1]), f[2], P, leaf_at(c, P, Ws, units), c['key'], c['i1'], c['i2']))
    # whole-page readings: the end of both prints (S5.29), a note of the 1st that differs (S3.20)
    pend = C2['pend']
    for P in OCRS:
        p = PNAME[P]; rd = pend['reads' + p] if pend['verdict' + p] == 'corrected' else PS['pend']['reads' + p]
        n = len(toks('S5.29', 't')); lf = print_leaf(units['S5.29']['pages'][0]['printed'])
        readings.append(('S5.29', 't', 0, n, rclean(rd), 4, P, lf - 1, 'pend', 0, n))
    for key, x in PS.items():
        if key.startswith('pS') and x.get('in1st') == 'differs':
            uid, part = key[1:].rsplit('.', 1); n = len(toks(uid, part))
            pas = next(q for q in C['passages'] if q['key'] == key)
            lf = int(re.search(r'_n(\d+)', pas['pages1st'][-1]).group(1))
            readings.append((uid, part, 0, n, rclean(x['reads1st']), 3, 'E1', lf, key, 0, n))
    # 2. the passages a print lacks
    absent = collections.defaultdict(dict)   # (unit, part) -> {print: (T1, T2, leaf, what)}
    for key, x in PS.items():
        if not key.startswith('pS'): continue
        uid, part = key[1:].rsplit('.', 1); n = len(toks(uid, part))
        pas = next(q for q in C['passages'] if q['key'] == key)
        for P in OCRS:
            if x.get('in' + PNAME[P]) == 'no':
                pg = pas['pages' + PNAME[P]]
                lf = int(re.search(r'_n(\d+)', pg[0]).group(1)) if pg else print_leaf(units[uid]['pages'][0]['printed'])
                absent[(uid, part)][P] = (0, n, lf, 'note' if part != 't' else 'paragraph')
    remark = {}
    for uid, part, words, ps, rem in ABSENT_TAIL:
        t = part_text(units[uid], part); a0 = t.index(words); T = toks(uid, part)
        i0 = next(i for i, x in enumerate(T) if x[1] >= a0); remark[(uid, part)] = rem
        pas = next((q for q in C['passages'] if q['key'] == 'p%s.%s' % (uid, part)), {})
        for P in ps:
            pg = pas.get('pages' + PNAME[P])
            lf = int(re.search(r'_n(\d+)', pg[-1]).group(1)) if pg else print_leaf(units[uid]['pages'][-1]['printed'])
            absent[(uid, part)][P] = (i0, len(T), lf, 'passage')
    def in_absent(uid, part, P, A1, A2):
        x = absent.get((uid, part), {}).get(P)
        return x and x[0] <= A1 and A2 <= x[1] and not (A1 == A2 == x[1] and x[1] == len(toks(uid, part)) and x[0] > 0)
    # 3. the differences of each reading from the base, word division, capitals, accents and punctuation aside
    import difflib
    ops = collections.defaultdict(list)   # (unit, part, print) -> [op]
    for uid, part, T1, T2, rd, rank, P, lf, src, P1, P2 in readings:
        T = toks(uid, part); bt = [x[0] for x in T[T1:T2]]; rt = rtok(rd); rf = [x[0] for x in rt]
        # a copy that runs on into the 3rd's next words, or starts in its words before, is cut back to the stretch
        cut_s = cut_e = False   # where a copy is cut back, the words of the 3rd it lacks at that end are wanting in the print
        for k_ in (3, 2, 1):
            if T2 + k_ <= len(T) and len(rf) > k_ and rf[-k_:] == [x[0] for x in T[T2:T2 + k_]] and rf[-k_ - 1:] != bt[-k_ - 1:]:
                rd = rd[:rt[-k_][1]].rstrip(); rt = rt[:-k_]; rf = rf[:-k_]; stats['copy cut back'] += 1; cut_e = True; break
        for k_ in (3, 2, 1):
            if T1 - k_ >= 0 and len(rf) > k_ and rf[:k_] == [x[0] for x in T[T1 - k_:T1]] and rf[:k_ + 1] != bt[:k_ + 1]:
                off = rt[k_][1]; rd = rd[off:]; rt = [(f_, a_ - off, b_ - off) for f_, a_, b_ in rt[k_:]]; rf = rf[k_:]; stats['copy cut back'] += 1; cut_s = True; break
        cover[(uid, part, P)].append((T1, T2))
        raw = []
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, bt, rf, autojunk=False).get_opcodes():
            if tag == 'equal' or ''.join(bt[i1:i2]) == ''.join(rf[j1:j2]): continue
            if i2 - i1 == 1 and j2 - j1 == 1:   # one word for one word: a damaged or turned letter is not a change
                a_, b_ = bt[i1], rf[j1]
                d = [(x, y) for x, y in zip(a_, b_) if x != y] if len(a_) == len(b_) else None
                if d and len(d) == 1 and d[0] in BROKEN and VE.get(b_, 0) < 3:
                    stats['broken type, not listed'] += 1; log['broken'].append((src, PNAME[P], a_, b_)); continue
            if j1 == j2 and (i2 == len(bt) and j1 == len(rf) and T1 + i1 >= P2 and not cut_e or i1 == 0 and j1 == 0 and T1 + i2 <= P1 and not cut_s):
                stats['edge of a reading, not a change'] += 1; log['edge'].append((src, PNAME[P], bt[i1:i2])); continue   # the copy stops short
            if tag == 'replace' and j2 - j1 == 1 and i2 - i1 >= 2 and (
                                                      i1 == 0 and j1 == 0 and T1 + i2 <= P1 and bt[i2 - 1].endswith(rf[j1]) or
                                                      i2 == len(bt) and j2 == len(rf) and T1 + i1 >= P2 and bt[i1].startswith(rf[j1])):
                stats['edge of a reading, not a change'] += 1; log['edge'].append((src, PNAME[P], rf[j1:j2])); continue   # the copy starts or stops inside a word
            if i1 == i2 and (i1 == 0 and j1 == 0 and T1 < P1 or i1 == len(bt) and j2 == len(rf) and T2 > P2):
                stats['edge of a reading, not a change'] += 1; log['edge'].append((src, PNAME[P], rf[j1:j2])); continue   # the copy runs on
            r1 = rt[j1][1] if j2 > j1 else (rt[j1][1] if j1 < len(rt) else len(rd)); r2 = rt[j2 - 1][2] if j2 > j1 else r1
            raw.append([T1 + i1, T1 + i2, r1, r2])
        for A1, A2, r1, r2 in raw:
            # the reading's words for the base words A1..A2: from the reader's copy, between the words that agree on either side
            words = rd[r1:r2].strip()
            if in_absent(uid, part, P, A1, A2): continue
            x = absent.get((uid, part), {}).get(P)
            if x and A1 < x[0] < A2: A2 = x[0]   # a difference that runs into a passage the print lacks stops where the passage begins
            ops[(uid, part, P)].append({'A1': A1, 'A2': A2, 'words': words, 'fold': ''.join(x[0] for x in rtok(words)), 'rank': rank, 'leaf': lf, 'src': src})
    # one difference per stretch of a print: the reading of the higher rank; the same difference read twice counts once
    def overlap(a, b):
        if a['A1'] == a['A2'] and b['A1'] == b['A2']: return a['A1'] == b['A1']
        if a['A1'] == a['A2']: return b['A1'] < a['A1'] < b['A2']
        if b['A1'] == b['A2']: return a['A1'] < b['A1'] < a['A2']
        return a['A1'] < b['A2'] and b['A1'] < a['A2']
    # each reading's differences, those no more than two words apart taken together, are one stretch; where the stretches of two
    # readings of a print meet, the reading of the higher rank stands (two readings may divide a transposition differently)
    final = {}
    for key, os_ in ops.items():
        groups = []
        for src in dict.fromkeys(o['src'] for o in os_):
            mine = sorted((o for o in os_ if o['src'] == src), key=lambda o: (o['A1'], o['A2']))
            for o in mine:
                if groups and groups[-1]['src'] == src and o['A1'] - groups[-1]['S2'] <= 2:
                    groups[-1]['ops'].append(o); groups[-1]['S2'] = max(groups[-1]['S2'], o['A2'])
                else: groups.append({'src': src, 'rank': o['rank'], 'S1': o['A1'], 'S2': o['A2'], 'ops': [o]})
        keep = []
        for g in sorted(groups, key=lambda g: (-g['rank'], g['S1'])):
            sig = [(o['A1'], o['A2'], o['fold']) for o in g['ops']]
            if any(sig == [(o['A1'], o['A2'], o['fold']) for o in k_['ops']] for k_ in keep): continue
            # a difference of this reading that meets the stretch of a reading kept already gives way; the rest of its differences stand
            mine = []
            for o in g['ops']:
                clash = [k_ for k_ in keep if o['A1'] <= k_['S2'] and k_['S1'] <= o['A2']]
                if clash: log['clash'].append((key, g['src'], o['words'], [k_['src'] + ':' + '/'.join(q['words'] for q in k_['ops']) for k_ in clash]))
                else: mine.append(o)
            if mine: keep.append(dict(g, ops=mine, S1=min(o['A1'] for o in mine), S2=max(o['A2'] for o in mine)))
        keep = [o for g in keep for o in g['ops']]
        final[key] = sorted(keep, key=lambda o: (o['A1'], o['A2']))
    if os.environ.get('VG12_DEBUG'):
        for key in final:
            if key[0] == os.environ['VG12_DEBUG']: print(key, final[key])
    # 4. the items: the differences of both prints that overlap are one item
    items = []
    order = {u: n for n, u in enumerate(units)}
    parts = sorted({(k[0], k[1]) for k in final} | set(absent), key=lambda x: (order[x[0]], x[1] != 't', x[1]))
    def unread_at(uid, part, P, A1, A2):
        """A place of print P that the readers left open meets the stretch. Elsewhere the print reads as the 3rd: read so, or
        both its OCRs agree with the 3rd, or the script took the OCR's difference for noise."""
        return any(a <= max(A2, A1) and A1 <= b for a, b in unread_sp.get((uid, part, P), []))
    for uid, part in parts:
        text = part_text(units[uid], part); T = toks(uid, part); n = len(T)
        allo = [(P, o) for P in OCRS for o in final.get((uid, part, P), [])]
        allo.sort(key=lambda x: (x[1]['A1'], x[1]['A2']))
        clusters = []
        for P, o in allo:
            # one item: differences that overlap, and the differences of one print no more than two words apart
            if clusters and any(overlap(o, q) or (o['A1'] == q['A1'] and (o['A1'] == o['A2'] or q['A1'] == q['A2'])) or
                                (Q == P and o['A1'] - q['A2'] <= 2) for Q, q in clusters[-1]):
                clusters[-1].append((P, o))
            else: clusters.append([(P, o)])
        spans = []
        for cl in clusters:
            U1 = min(o['A1'] for _, o in cl); U2 = max(o['A2'] for _, o in cl)
            val = {}
            for P in OCRS:
                mine = [o for Q, o in cl if Q == P]
                ab = absent.get((uid, part), {}).get(P)
                if mine:
                    if U2 > U1:
                        cs, ce = T[U1][1], T[U2 - 1][2]; out = []; pos = cs
                        for o in mine:
                            if o['A2'] > o['A1']:
                                out.append(text[pos:T[o['A1']][1]]); out.append(o['words']); pos = T[o['A2'] - 1][2]
                            elif o['A1'] < U2:
                                q = T[o['A1']][1]; out.append(text[pos:q]); out.append(o['words'] + ' '); pos = q
                            else:
                                q = T[U2 - 1][2]; out.append(text[pos:q]); out.append(' ' + o['words']); pos = q
                        out.append(text[pos:ce]); w = re.sub(r'^[\s,;:.]+|[\s,;:]+$', '', re.sub(r'\s+', ' ', ''.join(out)))
                    else: w = ' '.join(o['words'] for o in mine)
                    val[P] = ('words', w, mine[0]['leaf'])
                elif ab and ab[0] <= U1 and U2 <= ab[1]: val[P] = ('words', '', ab[2])
                elif unread_at(uid, part, P, U1, U2): val[P] = ('unread',)
                else: val[P] = ('base',)
            D = [P for P in OCRS if val[P][0] == 'words']
            if not D: continue
            fold = lambda P: ''.join(x[0] for x in rtok(val[P][1]))
            groups = []
            for P in D:
                g = next((g for g in groups if fold(g[0]) == fold(P)), None)
                if g: g.append(P)
                else: groups.append([P])
            if U2 > U1 and all(fold(P) == ''.join(x[0] for x in T[U1:U2]) for P in D): continue
            S = [P for P in OCRS if val[P][0] == 'base']; X = [P for P in OCRS if val[P][0] == 'unread']
            verb = lambda g: ('changed' if val[g[0]][1] else 'added') if U2 > U1 else 'dropped'
            if len(groups) == 2: typ = 'changed in the 2nd and in the 3rd edition'
            elif len(D) == 2: typ = verb(D) + ' in the 3rd edition'
            elif D == ['E1']: typ = verb(D) + (' in the 2nd edition' if S else ' after the 1st edition')
            else: typ = {'changed': '2nd edition reads otherwise', 'added': 'not in the 2nd edition', 'dropped': 'only in the 2nd edition'}[verb(D)] if S else verb(D) + ' after the 2nd edition'
            pages = '; '.join(where(P, val[P][2]) for P in D)
            bits = []
            for g in groups:
                nm = ' and '.join(NAME[P] for P in g).replace('1st ed. and 2nd ed.', '1st and 2nd ed.')
                pg = '; '.join(where(P, val[P][2]) for P in g)
                w = val[g[0]][1]
                if U2 == U1: bits.append('%s %s these words here: %s (%s).' % (nm, 'have' if len(g) > 1 else 'has', w, pg))
                elif w: bits.append('%s: %s (%s).' % (nm, w, pg))
                else: bits.append('Not in %s (%s).' % (nm, pg))
            if S: bits.append('%s reads as 3rd ed.' % ' and '.join(NAME[P] for P in S))
            if X: bits.append('%s not read here.' % ' and '.join(NAME[P] for P in X))
            it = {'id': '', 'unit': uid, 'placed': True, 'type': typ, 'content': ' '.join(bits)}
            if U2 > U1:
                a_, b_ = T[U1][1], T[U2 - 1][2]
                it.update({'passage': text[a_:b_], 'at': [[part, a_, b_]]}); spans.append((a_, b_))
                if val[groups[0][0]][1]: it['otherPassage'] = val[groups[0][0]][1]
            else:
                pos = T[U1 - 1][2] if U1 > 0 else T[0][1]; w = val[groups[0][0]][1]
                it.update({'otherPassage': w, 'otherReadings': [[part, pos, (' ' + w) if U1 > 0 else (w + ' ')]]})
            it['otherPages'] = pages; it['otherLink'] = plink(D[0], val[D[0]][2])
            it['_o'] = (order[uid], part != 't', part, U1); items.append(it); stats[typ] += 1
        # a passage that a print lacks: one item for each stretch that the same prints lack, less the stretches of the items above
        if (uid, part) in absent:
            ab = absent[(uid, part)]
            cuts = sorted({x for P in ab for x in ab[P][:2]})
            for i0, i1 in zip(cuts, cuts[1:]):
                A = [P for P in OCRS if P in ab and ab[P][0] <= i0 and i1 <= ab[P][1]]
                if not A: continue
                a0 = T[i0][1]; b0 = T[i1 - 1][2] if i1 < n else len(text.rstrip())
                segs = []; pos = a0
                for a_, b_ in sorted(x for x in spans if x[1] > a0 and x[0] < b0):
                    if a_ > pos: segs.append([part, pos, a_])
                    pos = max(pos, b_)
                if pos < b0: segs.append([part, pos, b0])
                segs = [[p_, a_, b_] for p_, a_, b_ in segs if text[a_:b_].strip()]
                for sg in segs:   # trim spaces at the edges
                    while text[sg[1]].isspace(): sg[1] += 1
                    while text[sg[2] - 1].isspace(): sg[2] -= 1
                whole = i0 == 0 and i1 == n
                what = ab[A[0]][3] if whole else 'passage'
                pg = '; '.join(where(P, ab[P][2]) for P in A)
                if len(A) == 2: typ = 'added in the 3rd edition'; con = 'Not in 1st and 2nd ed.: the %s is wanting (%s).' % (what, pg)
                elif A == ['E1']: typ = 'added in the 2nd edition'; con = 'Not in 1st ed.: the %s is wanting (%s). 2nd ed. has it.' % (what, pg)
                else: typ = 'not in the 2nd edition'; con = 'Not in 2nd ed.: the %s is wanting (%s). 1st ed. has it.' % (what, pg)
                if (uid, part) in remark and len(A) == 2 or (uid, part) in remark and not whole: con += ' ' + remark[(uid, part)]
                it = {'id': '', 'unit': uid, 'placed': True, 'type': typ, 'content': con, 'passage': ' '.join(text[a_:b_] for _, a_, b_ in segs),
                      'at': segs, 'otherPages': pg, 'otherLink': plink(A[0], ab[A[0]][2]), '_o': (order[uid], part != 't', part, i0 - 0.5)}
                items.append(it); stats[typ + ' (a %s)' % what] += 1
    # 5. the parts not collated: the title page, the advertisements (the 1st's errata), Section VI
    tit = units['Tit']['text']
    def span(t, s_): a_ = t.index(s_); return [a_, a_ + len(s_)]
    a_, b_ = span(tit, 'OF LINCOLN’S INN, ESQUIRE.')
    items.append({'id': '', 'unit': 'Tit', 'placed': True, 'type': 'added in the 2nd edition', 'passage': tit[a_:b_], 'at': [['t', a_, b_]],
                  'content': 'Not in 1st ed.: the name reads “By JAMES MACKINTOSH.” (1st ed., title page). 2nd ed. reads as 3rd ed.',
                  'otherPages': where('E1', 0), 'otherLink': plink('E1', 0), '_o': (order['Tit'], False, 't', 0)})
    a_, b_ = span(tit, 'THE THIRD EDITION, WITH ADDITIONS.')
    items.append({'id': '', 'unit': 'Tit', 'placed': True, 'type': 'changed in the 2nd and in the 3rd edition', 'passage': tit[a_:b_], 'at': [['t', a_, b_]],
                  'content': '1st ed.: no edition statement (1st ed., title page). 2nd ed.: THE SECOND EDITION, CORRECTED. (2nd ed., title page).',
                  'otherPassage': 'THE SECOND EDITION, CORRECTED.', 'otherPages': '%s; %s' % (where('E1', 0), where('E2', 0)), 'otherLink': plink('E2', 0),
                  '_o': (order['Tit'], False, 't', 1)})
    stats['title page'] += 2
    adv = PS['padv']
    base_adv = [x[0] for u_ in ('Adv.1', 'Adv.2') for x in mc.tokens(units[u_]['text'])]
    for P in OCRS:
        body = adv['reads' + PNAME[P]].split('ERRATA.')[0]
        got = [x[0] for x in rtok(rclean(body))]
        if got and got[0] == mc.fold('ADVERTISEMENT'): got = got[1:]
        assert got == base_adv, ('the advertisement of the %s differs' % PNAME[P], [o for o in difflib.SequenceMatcher(None, base_adv, got).get_opcodes() if o[0] != 'equal'])
    errata = rclean(adv['reads1st'].split('ERRATA.|', 1)[1]).replace(' Page ', ' ').replace('Page ', '', 1) if 'ERRATA.|' in adv['reads1st'] else ''
    entries = [e.strip() for e in adv['reads1st'].split('ERRATA.|', 1)[1].split('|') if e.strip() and e.strip() != 'Page']
    t2 = units['Adv.2']['text']
    items.append({'id': '', 'unit': 'Adv.2', 'placed': True, 'type': 'dropped in the 2nd edition',
                  'content': '1st ed. has an errata list on the page after the advertisement (%s), not applied in this layer: %s. The page is blank in 2nd ed.' % (
                      where('E1', ERRATA_LEAF), '; '.join(entries)),
                  'otherPassage': 'ERRATA. ' + ' '.join(entries), 'otherReadings': [['t', len(t2), ' ERRATA.']],
                  'otherPages': where('E1', ERRATA_LEAF), 'otherLink': plink('E1', ERRATA_LEAF), '_o': (order['Adv.2'], False, 't', 10 ** 6)})
    stats['errata of the 1st'] += 1
    # S4.30, the note marked †: its last words, "Calonne, p. 383.", are a note of their own, marked *, in all three prints
    # (NOTCHANGE v1379); the 1st reads "* M. Calonne, p. 383." (p. 249, read on the page image)
    n30 = units['S4.30']['notes'][0]['text']; q = n30.rindex('Calonne, p. 383.') - 1
    items.append({'id': '', 'unit': 'S4.30', 'placed': True, 'type': 'dropped in the 2nd edition',
                  'content': '1st ed. has these words here: M. (1st ed., p. 249). 2nd ed. reads as 3rd ed. All three print “Calonne, p. 383.” as a '
                             'note of its own, marked *, at the foot of p. 249; this text joins it to the note marked †.',
                  'otherPassage': 'M.', 'otherReadings': [['n0', q, ' M.']], 'otherPages': where('E1', 252), 'otherLink': plink('E1', 252),
                  '_o': (order['S4.30'], True, 'n0', 10 ** 6)})
    stats['changed in the 2nd edition (hand)'] += 1
    a3 = units['Adv3.1']['text']; d3 = re.search(r'Little Ealing, [^.]*\d{4}\.?', units['Adv3.2']['text']).group()
    items.append({'id': '', 'unit': 'Adv3.1', 'placed': True, 'type': 'added in the 3rd edition', 'passage': a3, 'at': [['t', 0, len(a3.rstrip())]],
                  'content': 'Not in 1st and 2nd ed.: the advertisement to the third edition (two paragraphs, signed “%s”) is wanting. The page after the advertisement holds the errata in 1st ed. and is blank in 2nd ed. (%s; %s).' % (
                      d3, where('E1', ERRATA_LEAF), where('E2', ERRATA_LEAF)),
                  'otherPages': '%s; %s' % (where('E1', ERRATA_LEAF), where('E2', ERRATA_LEAF)), 'otherLink': plink('E1', ERRATA_LEAF), '_o': (order['Adv3.1'], False, 't', 0)})
    s6 = [u_ for u_ in units.values() if u_['div'] == 'S6']; t6 = s6[0]['text']
    end1 = int(re.search(r'_n(\d+)', [q for q in C['passages'] if q['key'] == 'pend'][0]['pages1st'][1]).group(1))
    items.append({'id': '', 'unit': s6[0]['id'], 'placed': True, 'type': 'added in the 3rd edition', 'passage': t6, 'at': [['t', 0, len(t6.rstrip())]],
                  'content': 'Not in 1st and 2nd ed.: Section VI (pp. %s–%s, %d paragraphs) is wanting. Both end with Section V and FINIS on p. %d (%s; %s).' % (
                      s6[0]['pages'][0]['printed'], s6[-1]['pages'][-1]['printed'], len(s6), end1 - OFFSET, where('E1', end1), where('E2', end1)),
                  'otherPages': '%s; %s' % (where('E1', end1), where('E2', end1)), 'otherLink': plink('E1', end1), '_o': (order[s6[0]['id']], False, 't', 0)})
    stats['added in the 3rd edition (Section VI, the advertisement to the third edition)'] += 2
    items.sort(key=lambda i: i['_o'])
    sp = collections.defaultdict(list)
    for i in items:
        for p_, a_, b_ in i.get('at', []): sp[(i['unit'], p_)].append((a_, b_))
    bad = [(k_, x, y) for k_, v in sp.items() for x, y in zip(sorted(v), sorted(v)[1:]) if y[0] < x[1]]
    assert not bad, bad
    for n_, it in enumerate(items, 1): it['id'] = 'v12.%04d' % n_; it.pop('_o')
    # 6. counts for the description, and the error measured on the samples
    # the readings left open, less those inside a passage the print lacks or under a whole-part reading of the print
    PK = {c['key']: c for c in C['places']}; PN = {v_: k_ for k_, v_ in PNAME.items()}
    whole = {(r[0], r[1], r[6]) for r in readings if r[8] == 'pend' or r[8].startswith('pS')}
    def moot(k_, p_):
        c = PK[k_]; P = PN[p_]; ab = absent.get((c['unit'], c['part']), {}).get(P)
        return (c['unit'], c['part'], P) in whole or bool(ab and ab[0] <= c['i1'] and c['i2'] <= ab[1])
    open_ = [(k_, p_, w_) for k_, p_, w_ in log['unread'] if not moot(k_, p_)]
    log['open'] = open_
    R1c = [c for c in C['places'] if c['key'] in R1]; N2c = [c for c in C['places'] if c['key'] in N2]
    srcs = {o['src'] for os_ in final.values() for o in os_}
    smp = [c for c in R1c if c.get('sample')]   # round 1: places the script would have left unread, read all the same
    sample = {cl: [sum(1 for c in smp if c['class'] == cl and c['key'] in srcs), sum(1 for c in smp if c['class'] == cl)]
              for cl in ('noise', 'one OCR, small', 'confirmed')}
    conf_wrong = [c['key'] for c in smp if c['class'] == 'confirmed' and any(
        c['dec'].get(P) in ('agree real', 'agree spelling') and R1[c['key']].get('same' + PNAME[P]) == 'yes' or
        c['dec'].get(P) == 'text' and R1[c['key']].get('same' + PNAME[P]) == 'no' for P in OCRS)]
    vk = [k_ for k_ in C2 if k_.startswith('v')]
    csm = [k_ for k_ in vk if not next(c for c in C['places'] if c['key'] == k_).get('need')]   # round 2: the check sample
    cs_read = sum(1 for k_ in csm for p in ('1st', '2nd') if C2[k_]['verdict' + p] in ('right', 'corrected'))
    cs_corr = [(k_, p) for k_ in csm for p in ('1st', '2nd') if C2[k_]['verdict' + p] == 'corrected']
    # a corrected reading that changes words, not only a divided-word mark or punctuation
    cs_words = [(k_, p) for k_, p in cs_corr if [x[0] for x in rtok(rclean(C2[k_]['reads' + p]))] != [x[0] for x in rtok(rclean(R1[k_]['reads' + p]))]]
    left = [c for c in C['places'] if c['key'] not in R1 and c['key'] not in N2 and not (c['class'] == 'confirmed')]
    # the places left are those round 2 did not choose: the part of the round-1 sample that round 2 would not have chosen measures them
    smp_left = [c for c in smp if c['class'] in ('noise', 'one OCR, small') and not worth_reading(c, VE, V) and c['key'] not in ERRATA_KEYS]
    smp_left_real = [c['key'] for c in smp_left if c['key'] in srcs or c['key'] == 'v1379']   # v1379: the 1st's "M. Calonne" (hand item)
    lc = collections.Counter(c['class'] for c in left)
    chk = {'checked': len(vk), 'corrected': sum(1 for k_ in vk if 'corrected' in (C2[k_]['verdict1st'], C2[k_]['verdict2nd'])),
           'sample places': len(csm), 'sample readings': cs_read, 'sample corrected': len(cs_corr), 'sample corrected words': cs_words}
    N = {'places': len(C['places']), 'read1': len(R1c), 'read2': len(N2c), 'confirmed': sum(1 for c in C['places'] if c['class'] == 'confirmed' and c['key'] not in R1),
         'unread': len(open_), 'items': len(items), 'sample': sample, 'confirmed wrong in sample': conf_wrong, 'checks': chk,
         'left unread': dict(lc), 'broken': len(BROKEN_KEYS) + stats['broken type, not listed'], 'sample like the left': [len(smp_left), smp_left_real],
         'round2 changes': sum(1 for c in N2c if any(N2[c['key']].get('same' + PNAME[P]) == 'no' for P in OCRS))}
    desc = ('The readings of the first edition (London, April 1791) and the second, “corrected” (London, July 1791), where their words or '
            'letters differ from this text, the third edition (August 1791). The card names the print that differs and links to its page. '
            'Section VI, the advertisement to the third edition and the paragraph of pp. *203–*205 are one item each, “added in the 3rd '
            'edition”; so is each note or passage that both earlier prints lack. The type dates each change by the 2nd edition: “in the '
            '2nd edition” where the 1st differs and the 2nd reads as the 3rd; “in the 3rd edition” where both earlier prints differ alike; '
            '“2nd edition reads otherwise” where only the 2nd differs. Found by a collation of two OCRs of each print (archive.org’s and '
            'Tesseract’s) with this text, part by part: %d places where an OCR differs. %d were read on crops of the lines of both prints by '
            'Claude Sonnet, and %d of these checked by Claude Opus (every reading no OCR supports, every place where the reader was unsure '
            'or the crop missed the place, and a sample). %d places the script had set aside, where an OCR reads other words, were read by '
            'Claude Opus. %d places where both OCRs of a print read the same other word were taken from the OCR, %d of them corrected on the '
            'page images. Whole pages were read for the notes and paragraphs an OCR does not find, the title pages, the advertisements and '
            'the last pages. Not compared: capitals, accents, punctuation, italics, word division, and broken, turned or blotted letters (%d). '
            'Not read: %d readings of a print that the readers could not settle, and %d places that the script set aside as OCR noise '
            '(in a sample of %d places of this kind, read in the first round, %d held a change). The 1st edition’s errata list is one item, not applied. '
            'Misprints of the earlier prints are given as printed. tools/transcription/mvg_vg12.py.' % (
                N['places'], N['read1'], chk['checked'], N['read2'], N['confirmed'], len(CONF_FIXED), N['broken'], N['unread'], len(left),
                len(smp_left), len(smp_left_real)))
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': LAYER, 'kind': 'variants',
         'base': 'London, August 1791, the third edition, “with additions”',
         'other': 'London, April 1791, the first edition (ECCO film, archive.org %s), and London, July 1791, the second, “corrected” (archive.org %s)' % (FILMS['E1'][0], FILMS['E2'][0]),
         'description': desc, 'items': items}
    with open(os.path.join(EDD, 'layers', LAYER + '.json'), 'w', encoding='utf-8') as f:
        json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')
    # the marks in work/mackintosh/vg/data.json (after mvg_data.py vg, before tools/convert_mackintosh.py vg)
    E = json.load(open(os.path.join(EDD, 'edition.json'), encoding='utf-8'))
    mc.mark_data(DATA, items, OLD_TITLE, E['viewer']['pageBreak'])
    # the version step of this layer
    E['version'] = '1.2'; E['changed'] = '2026-12-29'
    with open(os.path.join(EDD, 'edition.json'), 'w', encoding='utf-8') as f: json.dump(E, f, ensure_ascii=False, indent=1); f.write('\n')
    json.dump({'counts': N, 'stats': stats, 'unread': unread, 'log': log}, open(os.path.join(R, 'write_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=list)
    print('items', len(items), dict(collections.Counter(i['type'] for i in items)))
    print('counts', json.dumps(N, default=list)); print('stats', dict(stats)); print('unread', dict(unread))
    print('clashes', len(log['clash']), 'broken', log['broken'][:20], 'offsets moved', log['offsets moved'])


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'cands': cmd_cands()
    elif cmd == 'check': cmd_check()
    elif cmd == 'write': cmd_write()
    elif cmd == 'stats':
        V = vocab_all(); Ws = witnesses(V)
        places, big, unal, units, cover = collate(vocab_en(), Ws)
        print('places', len(places), collections.Counter(c['class'] for c in places))
    else: sys.exit('usage: mvg_vg12.py cands | check | write')
