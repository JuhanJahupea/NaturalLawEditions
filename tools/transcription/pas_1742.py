# pas_1742.py: the third edition of the Essay on the Passions (London 1742, "with Additions") against the text of
# hutcheson-passions-1728 (London 1728, Garrett's text): Garrett's textual notes checked, and the changes he does not record.
# Usage: python3 -I tools/transcription/pas_1742.py stats   the collation only: counts, work/passions/e1742/stats.json
#        python3 -I tools/transcription/pas_1742.py cands   the collation, the places to read, their crops and the batches of
#                                                           round 1 (work/passions/e1742/places.json, img/, pages/, in/;
#                                                           jobs: work/open_problems/readers/passions_1742_round1.json)
#        python3 -I tools/transcription/pas_1742.py round2  the batches of round 2 (work/passions/e1742/r2/; jobs: ..._round2.json)
#        python3 -I tools/transcription/pas_1742.py round3  the batches of round 3 (work/passions/e1742/r3/; jobs: ..._round3.json)
#        python3 -I tools/transcription/pas_1742.py write   after the readings: the items of the "1742 edition" layer, written
#                                                           into work/passions/data.json (key "vars1742" and their marks). Run it
#                                                           on a fresh build of tools/transcription/pas_data.py.
# Witnesses: two copies of London 1742 on archive.org, A the ECCO film (bim_eighteenth-century_an-essay-on-the-nature-a_
# hutcheson-francis_1742) and B the Internet Archive scan of a facsimile reprint (essayonnaturecon0000hutc, Kessinger); their
# djvu OCR is in work/passions/e1742_bim/ and work/passions/e1742_ia/. The words of each page that stand outside the column of
# the text (the marginal titles, "SECT. I.") are set aside (body_xml), the running head kept for the page numbers.
# Method. Garrett's readings (the "vars" of work/passions/data.json, from tools/transcription/pas_data.py) are put into the
# 1728 text: each part of a unit (the text, each note) becomes the text Garrett's notes give for 1742. That text is aligned word
# by word with the body of each copy (mil_collate.py: s and f one letter, accents and capitals aside). A note of Garrett is
# confirmed where both OCRs read its words at their place, and nothing more; for a note on punctuation, where both OCRs also
# show his stops there. Every other note goes to the readers. A place where neither OCR reads the text Garrett gives is a
# candidate change he does not record, unless the difference is one of spelling or word division (spell()), or the OCR of
# both copies is plainly at fault there (noise(), classify()). Round 1: Claude Sonnet reads the notes not confirmed, the
# candidates, a sample of 25 confirmed notes and a sample of 20 places set aside, on crops of copy B (copy A where B has no
# place), with whole pages for footnotes, headings, the title page and the contents (READ_PROMPT_PAS42.md). Round 2: Claude
# Opus checks the readings that differ from Garrett or from 1728, the doubts and a sample of the agreements
# (CHECK_PROMPT_PAS42.md); Claude Sonnet reads the marginal titles on strips of the margin, whose OCR is too poor to compare
# (MARGIN_PROMPT_PAS42.md). Round 3: Claude Opus checks the margin titles that differ from 1728 and a sample of the rest, and
# the doubts of round 2 on both copies (MARGIN_CHECK_PROMPT_PAS42.md). Where the copies differ, copy A is followed: B's
# differences are pen marks or worn type. The items link to the pages of copy A (ALINK).
import collections, difflib, glob, html, json, os, random, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc

ROOT = mc.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from nle import Split

ED = 'hutcheson-passions-1728'
EDD = os.path.join(ROOT, 'editions', ED)
PW = os.path.join(ROOT, 'work', 'passions')
DATA = os.path.join(PW, 'data.json')
R = os.path.join(PW, 'e1742')
IMG = os.path.join(PW, 'e1742_img')
WIT = {'A': ('bim_eighteenth-century_an-essay-on-the-nature-a_hutcheson-francis_1742', 'e1742_bim', 'b42', 'the ECCO film'),
       'B': ('essayonnaturecon0000hutc', 'e1742_ia', 'i42', 'the Internet Archive copy')}
LINK = 'B'   # the copy read on crops (the clearer scan); the items link to copy A (ALINK)
PB = '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>'   # edition.json viewer.pageBreak
TITLE = 'reading of 1742'   # the layer's otherTitle: the title of the d58 spans
PROMPTS = os.path.join(ROOT, 'tools', 'transcription')
PER = 25


# ---------- the witnesses ----------
def body_xml(key):
    """A copy of the djvu XML of copy key without the words that stand outside the column of the text (marginal titles), the
    first line of each page (the running head) kept: work/passions/e1742/<key>_body.xml."""
    item, d, _, _ = WIT[key]
    out_path = os.path.join(R, '%s_body.xml' % key)
    if os.path.exists(out_path): return out_path
    x = open(os.path.join(PW, d, item + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = ['<DjVuXML><BODY>']
    pages = []
    for obj in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        wd = re.search(r'width="(\d+)"', obj).group(1); ht = re.search(r'height="(\d+)"', obj).group(1)
        lines = []
        for l in re.findall(r'<LINE[^>]*>(.*?)</LINE>', obj, re.S):
            ws = []
            for c, t in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', l):
                a = list(map(int, c.split(',')[:4])); ws.append((t, c, min(a[0], a[2]), max(a[0], a[2])))
            if ws: lines.append(ws)
        pages.append((wd, ht, lines))
    def letters(t): return re.sub(r'[^a-z]', '', html.unescape(t).lower().replace('ſ', 's'))
    for i, (wd, ht, lines) in enumerate(pages):   # the last line, a signature and a catchword ("B 4 from"): set aside
        nxt = next((p[2] for p in pages[i + 1:i + 3] if len(p[2]) > 2), None)
        if not lines or not nxt or len(lines[-1]) > 4: continue
        first = [letters(w[0]) for w in nxt[1] if letters(w[0])][:1] if len(nxt) > 1 else []
        last = [letters(w[0]) for w in lines[-1] if letters(w[0])]
        if first and last and difflib.SequenceMatcher(None, last[-1], first[0]).ratio() >= 0.7: lines.pop()
    for wd, ht, lines in pages:
        full = [l for l in lines[1:] if len(l) >= 4]
        if len(full) >= 5: lft = statistics.median(l[0][2] for l in full); rgt = statistics.median(l[-1][3] for l in full)
        else: lft, rgt = -1, 10 ** 9
        out.append('<OBJECT width="%s" height="%s">' % (wd, ht))
        for k, l in enumerate(lines):
            keep = l if k == 0 else [w for w in l if not (w[2] > rgt or w[3] < lft)]
            if k <= 1 and head_line(' '.join(w[0] for w in l)):   # the running head: one word "0", which mil_collate.Witness drops as a head
                keep = [(('0',) + l[-1][1:])]
            if keep: out.append('<LINE>' + ''.join('<WORD coords="%s">%s</WORD>' % (w[1], w[0]) for w in keep) + '</LINE>')
        out.append('</OBJECT>')
    out.append('</BODY></DjVuXML>')
    os.makedirs(R, exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f: f.write('\n'.join(out))
    return out_path


HEADS = ['of the passions', 'moral sense', 'the nature and conduct', 'illustrations upon the', 'the preface', 'the contents', 'contents']


def head_line(t):
    t = re.sub(r'[^a-z ]+', ' ', html.unescape(t).lower().replace('ſ', 's')); t = re.sub(r'\s+', ' ', t).strip()
    return bool(t) and len(t) <= 40 and any(difflib.SequenceMatcher(None, t, h).ratio() >= 0.75 or (h in t and len(t) <= len(h) + 8) for h in HEADS)


def witnesses(V):
    Ws = {}
    for k, (item, d, pre, _) in WIT.items():
        Ws[k] = mc.Witness(body_xml(k), item, IMG, pre, vocab=V)
        Ws[k].key = k
        pn = json.load(open(os.path.join(PW, d, item + '_page_numbers.json'), encoding='utf-8'))['pages']
        Ws[k].pn = {i: p['pageNumber'] for i, p in enumerate(pn) if p['pageNumber']}
    return Ws


# ---------- Garrett's notes ----------
def units_of(D):
    return Split(D['sections'], lambda s: {'id': s['id']}, PB, TITLE)


def part_text(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


def parse_note(c):
    """(kind, reading, lemma, label) of the content of one of Garrett's items (pas_data.py content())."""
    m = re.match(r'^1742 omits: (.*) Garrett, textual note (\S+)\.$', c, re.S)
    if m: return 'omit', '', m.group(1), m.group(2)
    if c.startswith('1742: ') and ' (1728: ' in c and c.endswith('.') and '). Garrett, textual note ' in c:
        k = c.rfind(' (1728: '); r = c[6:k]; rest = c[k + 8:]; j = rest.rfind('). Garrett, textual note ')
        return 'read', r, rest[:j], rest[j + 25:-1]
    if c.startswith('1742 adds a footnote: '): return 'footnote', c[len('1742 adds a footnote: '):].strip(), '', ''
    return 'remark', '', '', ''


def garrett(D, X):
    """Garrett's items with their spans (X.var_at; only the ids of D['vars'], which the write step keeps)."""
    G = []
    for v in D['vars']:
        kind, reading, lemma, label = parse_note(v['content'])
        at = X.var_at.get(v.get('same', v['id']), []) if v.get('placed', True) else []
        g = {'id': v['id'], 'unit': v['unit'], 'kind': kind, 'reading': reading, 'lemma': lemma, 'label': label, 'at': at,
             'content': v['content'], 'placed': bool(at)}
        if kind == 'read' and at:
            g['punct'] = mc.letters(reading) == mc.letters(' '.join(part_text(X_U[v['unit']], p)[a:b] for p, a, b in at))
        G.append(g)
    return G


X_U = {}


# ---------- the text Garrett gives for 1742 ----------
def expected(text, gs):
    """The tokens of a part with Garrett's readings put in: [(folded, kind, a, b)], kind 'b' (a 1728 word at a..b of the part)
    or an item id (a word of its reading, at a..b of the reading); and {item id: (first token, end token)}."""
    tk = mc.tokens(text); out = []; span = {}; pos = 0
    for g in sorted(gs, key=lambda g: g['at'][0][1]):
        _, a, b = g['at'][0]
        out += [(f, 'b', s, e) for f, s, e in tk if s >= pos and e <= a]
        k = len(out)
        rd = g['reading'] if g['kind'] == 'read' else ''
        out += [(f, g['id'], s, e) for f, s, e in mc.tokens(rd)]
        span[g['id']] = (k, len(out)); pos = b
    out += [(f, 'b', s, e) for f, s, e in tk if s >= pos]
    return out, span


def ops_in(T, Wk, a0, a1):
    """mil_collate.align on a given window of the stream."""
    win = Wk.words[a0:a1]
    sm = difflib.SequenceMatcher(None, T, win, autojunk=False)
    ops = []; eq = set(); m = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            eq.update(range(i1, i2)); m.update({i: a0 + j1 + (i - i1) for i in range(i1, i2)}); continue
        if i1 == 0 and tag == 'insert': continue
        if i2 == len(T) and tag == 'insert': continue
        if i1 == 0 and j2 - j1 > i2 - i1: j1 = j2 - (i2 - i1)
        if i2 == len(T) and j2 - j1 > i2 - i1: j2 = j1 + (i2 - i1)
        ops.append(('delete' if j1 == j2 else tag, i1, i2, a0 + j1, a0 + j2))
    return len(eq) / max(1, len(T)), ops, eq, m


def align_near(T, Wk, lo, hi):
    """A short part (a note) found in the stream window lo..hi by its best-matching stretch, then aligned there."""
    n = len(T); best = (0, None)
    for j in range(max(0, lo), max(lo, min(len(Wk.words), hi) - n) + 1):
        sm = difflib.SequenceMatcher(None, T, Wk.words[j:j + n + 2], autojunk=False)
        if sm.real_quick_ratio() > best[0] and sm.quick_ratio() > best[0]:
            r = sm.ratio()
            if r > best[0]: best = (r, j)
    if best[1] is None or best[0] < 0.6: return None
    j = best[1]
    al = ops_in(T, Wk, max(0, j - 3), min(len(Wk.words), j + n + 5))
    return al if al[0] >= 0.5 else None


def leaves_of(Wk, al):
    js = sorted(al[3].values())
    return (Wk.toks[js[0]][1], Wk.toks[js[-1]][1]) if js else None


def stream_range(Wk, lf0, lf1):
    """The stream indices of the tokens on leaves lf0..lf1."""
    idx = [i for i, t in enumerate(Wk.toks) if lf0 <= t[1] <= lf1]
    return (idx[0], idx[-1] + 1) if idx else (0, 0)


def between(al, i1, i2, n, reach=6):
    """The matched tokens around text tokens i1..i2 of an alignment: (lo, hi), lo < i1 and hi >= i2 (lo -1 and hi n at the ends
    of the part), or None where none is matched within reach."""
    if al is None: return None
    eq = al[2]
    lo = next((i for i in range(i1 - 1, max(-1, i1 - 1 - reach), -1) if i in eq), None)
    hi = next((i for i in range(i2, min(n, i2 + reach)) if i in eq), None)
    if lo is None and i1 == 0: lo = -1
    if hi is None and i2 == n: hi = n
    if lo is None or hi is None: return None
    return lo, hi


def wreading(al, Wk, lo, hi):
    """The stream tokens of a witness strictly between text tokens lo and hi (both matched): (j1, j2), or None at a part end."""
    m = al[3]
    if lo < 0 or hi not in m: return None
    return m[lo] + 1, m[hi]


def raw_gaps(Wk, j1, j2):
    """The OCR text of stream tokens j1..j2-1 as printed: the punctuation before the first word, between the words and after
    the last (to the next word of the stream), each as a string."""
    if j2 <= j1: return None
    def wpos(t): return [(t[1], t[2], t[3])] + ([(t[4], t[5], t[6])] if len(t) > 4 else [])
    first = wpos(Wk.toks[j1])[0]; last = wpos(Wk.toks[j2 - 1])[-1]
    nxt = wpos(Wk.toks[j2])[0] if j2 < len(Wk.toks) else None
    words = []; seen = set()
    for j in range(j1, j2):
        for p in wpos(Wk.toks[j]):
            if p not in seen: seen.add(p); words.append(p)
    # loose punctuation after the last word, on its line or the next line, up to the next token's word
    lf, li, wi = last; line = Wk.leaves[lf][2][li]; tail = ''
    k = wi + 1
    while k < len(line) and not re.search(r'[^\W\d_]', line[k][0]) and (nxt is None or (lf, li, k) != nxt): tail += line[k][0]; k += 1
    lf0, li0, wi0 = first; line0 = Wk.leaves[lf0][2][li0]; head = ''
    k = wi0 - 1
    while k >= 0 and not re.search(r'[^\W\d_]', line0[k][0]): head = line0[k][0] + head; k -= 1
    s = head + ' '.join(Wk.leaves[a][2][b][c][0] for a, b, c in words) + tail
    # an OCR word that also holds the word before or after the span ("be.remembred,"): those letters are set aside
    ex0 = sum(1 for j in range(max(0, j1 - 3), j1) if first in wpos(Wk.toks[j]))
    ex1 = sum(1 for j in range(j2, min(len(Wk.toks), j2 + 3)) if last in wpos(Wk.toks[j]))
    return s, ex0, ex1


QUOTES = '“”"‘’\'„'


def gaps(s):
    """The punctuation of a passage between its words: [before the first, between each pair, after the last]."""
    s = html.unescape(s)
    parts = re.split(r"[^\W\d_]+", s)
    out = []
    for g in parts:
        g = ''.join('"' if c in QUOTES else c for c in g if c in ',.;:!?()' + QUOTES)
        out.append(g)
    return out


def punct_ok(Wk, al, toks, span, reading, lemma_text):
    """For a note on punctuation: the OCR shows Garrett's stops in the gaps where his reading and the 1728 words differ."""
    g1, g2 = span
    if g2 <= g1 or not all(i in al[2] for i in range(g1, g2)): return False
    j1, j2 = al[3][g1], al[3][g2 - 1] + 1
    raw = raw_gaps(Wk, j1, j2)
    if raw is None: return False
    r, l, o = gaps(reading), gaps(lemma_text), gaps(raw[0])
    o = o[raw[1]:len(o) - raw[2]]
    if not (len(r) == len(l) == len(o)): return False
    for k in range(len(r)):
        if r[k] != l[k] and o[k] != r[k]: return False
        if r[k] == l[k] and 0 < k < len(r) - 1 and o[k] != r[k]: return False
    return True


# ---------- spelling and OCR faults ----------
EQUIV = [('although', 'altho'), ('through', 'thro'), ('though', 'tho'), ('fhew', 'fhow'), ('compleat', 'complete'),
         ('chuf', 'choof'), ('antient', 'ancient'), ('oeconom', 'econom'), ('ae', 'e'), ('ick', 'ic'), ('ck', 'c'),
         ('thorough', 'thorow'), ('otherwife', 'otherwayf'), ('defenfe', 'defence'), ('expenfe', 'expence'), ('fufpenfe', 'fufpence'), ('offenfe', 'offence'), ('pretenfe', 'pretence')]
CONTRACT = {('don', 't'): ['do', 'not'], ('can', 't'): ['cannot'], ('tif',): ['it', 'if'], ('twaf',): ['it', 'waf'], ('tho',): ['though'], ('won', 't'): ['will', 'not']}


def spell(tt, wt):
    """wt (1742, folded tokens) differs from tt (Garrett's text) only by spelling, contraction or word division: Garrett does
    not record these (his remarks on the editions), nor does this layer."""
    def c(ws):
        out = []; i = 0
        while i < len(ws):
            for k in (2, 1):
                if tuple(ws[i:i + k]) in CONTRACT: out += CONTRACT[tuple(ws[i:i + k])]; i += k; break
            else: out.append(ws[i]); i += 1
        return out
    a, b = ''.join(c(tt)), ''.join(c(wt))
    if a == b: return True
    def n(x):
        for p, q in EQUIV: x = x.replace(p, q)
        return x
    a, b = n(a), n(b)
    return a == b or mc.spelling(a, b) or mc.spelling(b, a)


# letters the OCR of these films takes for one another, beyond mil_collate.PAIRS: the italic J as F, the small capital D as P,
# h and b, the r of a worn t or f
PAIRS2 = {('j', 'f'), ('d', 'p'), ('h', 'b'), ('b', 'h'), ('t', 'r'), ('f', 'r'), ('i', 'r'), ('e', 'c'), ('c', 'e'), ('o', 'c'),
          ('u', 'n'), ('n', 'u'), ('y', 'v'), ('l', 'i'), ('i', 'l'), ('i', 't'), ('t', 'i'), ('f', 'l'), ('l', 'f'), ('a', 'e')}


def rare(w, V): return V.get(w, 0) <= 10


# the English editions whose words make the vocabulary (those of the collection when the collation was first run, 2026-12-29)
VOCAB_EDS = 'aurelius-meditations-1742 culverwell-light-of-nature-1652 delolme-constitution-1784 fordyce-elements-1754 hutcheson-burnet-letters-1735 hutcheson-fable-1729 hutcheson-inquiry-1726 hutcheson-laughter-1729 hutcheson-passions-1728 hutcheson-patronages-1735 hutcheson-system-1755 kames-criticism-1785 kames-equity-1778 kames-essays-1779 kames-law-tracts-1792 kames-sketches-1788 mackintosh-discourse-1799 mackintosh-letter-pitt-1792 mackintosh-state-of-france-1815 mackintosh-vindiciae-1791 millar-historical-view-1803 millar-ranks-1806 turnbull-ancient-painting-1740 turnbull-christianity-1732 turnbull-correspondence-1718 turnbull-impartial-enquiry-1740 turnbull-justin-1746 turnbull-miracles-1739 turnbull-observations-1742 turnbull-principles-1740 turnbull-religion-of-the-state-1723 turnbull-three-dissertations-1740'.split()


def vocabulary_en():
    """Folded words of the English editions of the collection (text and notes), with their counts."""
    Vc = collections.Counter()
    for e in VOCAB_EDS:
        f = os.path.join(ROOT, 'editions', e, 'text.json')
        if not os.path.exists(f): continue
        for u in json.load(open(f, encoding='utf-8'))['units']:
            for t in [u.get('text', '')] + [n.get('text', '') for n in u.get('notes', [])]: Vc.update(x[0] for x in mc.tokens(t))
    return Vc


JUNK = re.compile(r'[^\W\d_][\d/|\\$©®¢£#%&@*{}<>~^\]\[]+[^\W\d_]|[^\W\d_]\d|\d[^\W\d_]')


def junk(raw): return bool(JUNK.search(html.unescape(raw)))


def small_lines(Wk):
    """The (leaf, line) pairs of a copy set in the small type of the notes: lines whose words are under 0.82 of the height of
    the page's usual line."""
    H = {}
    for lf, (_, _, lines) in enumerate(Wk.leaves):
        for li, l in enumerate(lines): H[(lf, li)] = statistics.median([b[3] - b[1] for _, b in l])
    med = statistics.median(H.values())   # the copy's usual line (the text has most lines)
    out = set()
    for lf, (_, _, lines) in enumerate(Wk.leaves):   # the notes stand at the foot of the page, above the catchword
        li = len(lines) - 1
        if li >= 0 and len(lines[li]) <= 3: li -= 1
        while li > 0 and H[(lf, li)] < 0.9 * med: out.add((lf, li)); li -= 1
    return out


SECT = re.compile(r'^(?:f|s)?[eco][ecr][rt]{0,2}[tf]?$')


def clean(ws, tt):
    """The words of a copy at a place without what the OCR takes from the margin and the head of the page: single letters
    (the page's signature, a letter of "SECT."), the label "SECT." merged into a word, a running head."""
    out = [w for w in ws if not ((len(w) == 1 and w not in ('a', 'i', 'o')) or (SECT.match(w) and w not in tt and len(w) >= 3) or w in ('fect', 'fecrt', 'fecr'))
           or w in tt]
    for h in HEADS:
        hw = [x[0] for x in mc.tokens(h)]
        for i in range(len(out) - len(hw) + 1):
            if difflib.SequenceMatcher(None, ''.join(out[i:i + len(hw)]), ''.join(hw)).ratio() >= 0.75 and not any(w in tt for w in hw):
                out = out[:i] + out[i + len(hw):]; break
    return out


def strong_noise(tt, wt, V, initial=False):
    """An OCR reading that is not a reading of the print: a word no text of the collection has (or hardly any), a long s or a
    ligature misread, a word divided in two pieces that are no words; at the start of a paragraph (small capitals) any
    reading that keeps half the letters."""
    if any(rare(w, V) for w in wt): return True
    a, b = ''.join(tt), ''.join(wt)
    if mc.longs(a, b): return True
    if initial and difflib.SequenceMatcher(None, a, b).ratio() >= 0.5: return True
    # a short word in small capitals ("THE" read as Tue, Tux, Tur): the first letter kept, half the letters, and no common word
    if len(tt) == len(wt) == 1 and a[:1] == b[:1] and abs(len(a) - len(b)) <= 1 and difflib.SequenceMatcher(None, a, b).ratio() >= 0.5 \
            and V.get(b, 0) < 50: return True
    return False


def noise(tt, wt, V, initial=False):
    """strong_noise, or letters the OCR takes for one another, or a word cut short or run into the next."""
    if not wt: return True
    if strong_noise(tt, wt, V, initial): return True
    a, b = ''.join(tt), ''.join(wt)
    if mc.ocr_letters(a, b): return True
    ops = mc.ops_of(a, b)
    if ops and all(o[0] == 'replace' and (a[o[1]:o[2]], b[o[3]:o[4]]) in PAIRS2 | mc.PAIRS for o in ops): return True
    if (b in a or a in b) and abs(len(a) - len(b)) <= 2: return True
    return False


def greek(ws): return any(re.search(r'[\u0370-\u03ff\u1f00-\u1fff]', w) for w in ws)


# ---------- the collation ----------
def grams(words, n=3): return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


def in_set(ws, NG, share=0.6):
    """Most of the words ws are words of a note or a heading (that the OCR runs into the text)."""
    if len(ws) < 3: return False
    g = grams(ws)
    return len(g & NG) >= share * len(g)


def item_check(E, Ws, wr, V, initial):
    """Garrett's words E (with the matched words around) against the OCR words of each copy wr {k: words}: (confirmed, why)."""
    diffs = {}
    for k, w in wr.items():
        d = []
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, E, w, autojunk=False).get_opcodes():
            if tag == 'equal': continue
            d.append((i1, i2, tuple(w[j1:j2])))
        diffs[k] = d
    for k, d in diffs.items():
        for i1, i2, w in d:
            if not (noise(E[i1:i2], list(w), V, initial and i1 == 0) or spell(E[i1:i2], list(w))): return False, 'copy %s reads otherwise' % k
    if len(diffs) == 2:
        sa = {(i1, i2, w) for i1, i2, w in diffs['A']}; sb = {(i1, i2, w) for i1, i2, w in diffs['B']}
        if sa & sb: return False, 'both copies read otherwise'
        cov = lambda d: {i for i1, i2, _ in d for i in range(i1, max(i2, i1 + 1))}
        if cov(diffs['A']) & cov(diffs['B']): return False, 'neither copy reads a word'
    return True, ''


def real(t, w, raws, V):
    """Words w that a copy reads for Garrett's t are a reading of the print: words of the English texts of the collection, no
    mark of a fault of the OCR in them, not a spelling of t, not letters the OCR takes for one another."""
    if not w or all(len(x) == 1 for x in w): return False
    if any(rare(x, V) for x in w) or any(junk(r) for r in raws): return False
    if t and (spell(t, list(w)) or noise(t, list(w), V)): return False
    a, b = ''.join(t), ''.join(w)
    if t and subseq(b, a) and len(b) >= 0.3 * len(a): return False   # pieces of the word (a word divided at a line end, misread)
    if t and difflib.SequenceMatcher(None, a, b).ratio() >= 0.7 and any(re.search(r'[-¬]$', r) for r in raws): return False
    return True


def subseq(b, a):
    it = iter(a)
    return all(ch in it for ch in b)


def closer(x, a, b):
    """The letters x of the other copy are nearer to a (Garrett) than to b (this copy's reading)."""
    return difflib.SequenceMatcher(None, x, a).ratio() > difflib.SequenceMatcher(None, x, b).ratio()


def subops(tt, r):
    return [(i1, i2, tuple(r[j1:j2]), j1, j2) for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, tt, r, autojunk=False).get_opcodes() if tag != 'equal']


def classify(tt, rs, rb, raws, V, initial, NG, ctx=('', '')):
    """The kind of a place where neither OCR reads Garrett's text (tt): rs the words of each copy, rb the same without the words
    of the other type and the margin, as (word, stream index), raws the OCR words of each stream index."""
    rw = {k: [w for w, _ in v] for k, v in rb.items()}
    if any(r == tt for r in rs.values()) or any(r == tt for r in rw.values()): return 'one OCR reads the text'
    if greek(tt): return 'Greek'
    if any(spell(tt, r) for r in list(rs.values()) + list(rw.values())): return 'spelling'
    if any(len(r) > len(tt) + 2 for r in rs.values()) and all(in_set(r, NG) or in_set(r[len(tt):], NG) or in_set(r[:len(r) - len(tt)], NG)
                                                         for r in rs.values() if len(r) > len(tt) + 2):
        return 'note or heading in the text'
    so = {k: subops(tt, rw[k]) for k in rw}
    out = set()
    for k in rw:
        o = [x for x in rw if x != k]
        for i1, i2, w, j1, j2 in so[k]:
            same = [x for x in o if any((a, b, c) == (i1, i2, w) for a, b, c, _, _ in so[x])]
            if not w:   # words the copy lacks: a change only where the other copy lacks them too
                if same: out.add('agree')
                continue
            if not real(tt[i1:i2], w, [raws[k].get(rb[k][j][1], '') for j in range(j1, j2)], V): continue
            if same: out.add('agree'); continue
            if i1 == i2 and list(w) in ([ctx[0]], [ctx[1]], [tt[i1 - 1]] if i1 else [], [tt[i1]] if i1 < len(tt) else []): continue   # a catchword: the word repeated
            if i2 > i1 and mc.lev(''.join(tt[i1:i2]), ''.join(w)) <= 1: continue   # one letter, in one copy only: the OCR
            # the other copy reads Garrett's words there: the OCR of this copy is at fault
            contra = False
            for x in o:
                eqs = set(); blocks = difflib.SequenceMatcher(None, tt, rw[x], autojunk=False).get_matching_blocks()
                for b in blocks: eqs.update((b.a + q, b.b + q) for q in range(b.size))
                ea = {a for a, _ in eqs}; m = dict(eqs)
                if i2 > i1: contra = contra or all(i in ea for i in range(i1, i2))
                else: contra = contra or (i1 - 1 in ea and i1 in ea and m[i1] == m[i1 - 1] + 1)
                if i2 > i1 and not contra:   # the other copy's letters there are nearer to Garrett's words than to this reading
                    q1 = max([m[i] + 1 for i in range(i1) if i in ea] + [0]); q2 = min([m[i] for i in range(i2, len(tt)) if i in ea] + [len(rw[x])])
                    xl = ''.join(rw[x][q1:q2])
                    if xl and closer(xl, ''.join(tt[i1:i2]), ''.join(w)): contra = True
            if not contra: out.add('read'); WHY.append((k, tt[i1:i2], w))
    if 'agree' in out: return 'agree'
    if 'read' in out: return 'read'
    return 'noise'


WHY = []


SMALL = {}
SKIP = {'Tit', 'Cont'}   # the title page and the contents: not collated (the title page is read on its page)


def collate():
    V = vocabulary_en()
    Ws = witnesses(V)
    for k in Ws: SMALL[k] = small_lines(Ws[k])
    D = json.load(open(DATA, encoding='utf-8'))
    X = units_of(D); U = {u['id']: u for u in X.units}; X_U.update(U)
    G = garrett(D, X)
    for g in G:
        if g['kind'] == 'read' and g.get('punct'):
            lt = ' '.join(part_text(U[g['unit']], p)[a:b] for p, a, b in g['at'])
            if [t[0] for t in mc.tokens(lt)] != [t[0] for t in mc.tokens(g['reading'])]: g['punct'] = False; g['division'] = True
    byp = collections.defaultdict(list)
    for g in G:
        if g['at']: byp[(g['unit'], g['at'][0][0])].append(g)
    NG = set(); TG = set()
    for u in X.units:
        for n in u.get('notes', []): NG |= grams([t[0] for t in mc.tokens(n['text'])])
    for g in G:
        if g['kind'] == 'footnote' or (g['kind'] == 'read' and g['at'] and g['at'][0][0] != 't'): NG |= grams([t[0] for t in mc.tokens(g['reading'])])
    for t in D['titles'].values(): TG |= grams([x[0] for x in mc.tokens(html.unescape(re.sub(r'<[^>]+>', ' ', t)))])
    for u in X.units:
        if u.get('margin'): TG |= grams([x[0] for x in mc.tokens(u['margin'])])
    status = {}; cands = []; parts_al = {}; share = collections.defaultdict(list); covered = {k: set() for k in Ws}
    for u in X.units:
        if u['id'] in SKIP: continue
        lfr = {}
        parts = [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
        parts += [(g['id'], re.sub(r'^\s*[*†‖§]\s*', '', g['reading'])) for g in G if g['kind'] == 'footnote' and g['unit'] == u['id']]
        for p, text in parts:
            gs = byp[(u['id'], p)]
            toks, span = expected(text, gs)
            T = [t[0] for t in toks]; n = len(T)
            al = {}
            for k, Wk in Ws.items():
                a = mc.align(T, Wk) if n >= 8 else None
                if a is None and p != 't' and lfr.get(k): a = align_near(T, Wk, *stream_range(Wk, lfr[k][0] - 1, lfr[k][1] + 2))
                al[k] = a
                if a:
                    share[(p == 't', k)].append(a[0])
                    js = sorted(a[3].values()); covered[k].update(range(js[0], js[-1] + 1))
                else: share[(p == 't', k)].append(0)
            if p == 't': lfr = {k: leaves_of(Ws[k], al[k]) for k in al if al[k]}
            parts_al[(u['id'], p)] = (T, toks, al, text)
            starts = {0} | set(u.get('para', []) if p == 't' else [])
            ini = set()
            for s0 in starts:
                ks = [i for i, t in enumerate(toks) if t[1] == 'b' and t[2] >= s0][:3]
                ini.update(ks)
            # Garrett's added footnotes: the whole note against each copy
            if p.startswith('add'):
                wr = {k: Ws[k].words[min(al[k][3].values()):max(al[k][3].values()) + 1] for k in Ws if al[k]}
                if len(wr) < 2: status[p] = {'ok': False, 'why': 'not found in both copies', 'j': {k: [min(al[k][3].values()), max(al[k][3].values()) + 1] for k in wr}}
                else:
                    ok, why = item_check(T, Ws, wr, V, False)
                    status[p] = {'ok': ok, 'why': why, 'j': {k: [min(al[k][3].values()), max(al[k][3].values()) + 1] for k in wr}}
                continue
            # Garrett's notes
            for g in gs:
                g1, g2 = span[g['id']]; rec = {'span': [g1, g2], 'j': {}, 'ocr': {}}
                bts = {k: between(al[k], g1, g2, n) for k in Ws}
                if any(b is None for b in bts.values()):
                    rec.update(ok=False, why='not aligned in a copy')
                    for k, b in bts.items():
                        if b: rec['j'][k] = list(wreading(al[k], Ws[k], *b) or [])
                    status[g['id']] = rec; continue
                lo = min(b[0] for b in bts.values()); hi = max(b[1] for b in bts.values())
                if lo < 0 or hi >= n or any(lo not in al[k][2] or hi not in al[k][2] for k in Ws):
                    lo, hi = bts['A'] if bts['A'] == bts['B'] else (lo, hi)
                wrs = {}
                for k in Ws:
                    if lo >= 0 and hi < n and lo in al[k][2] and hi in al[k][2]:
                        j1, j2 = al[k][3][lo] + 1, al[k][3][hi]; wrs[k] = Ws[k].words[j1:j2]; rec['j'][k] = [j1, j2]; rec['ocr'][k] = Ws[k].original(j1, j2) if j2 > j1 else ''
                if len(wrs) < 2:
                    rec.update(ok=False, why='at the end of a part'); status[g['id']] = rec; continue
                ok, why = item_check(T[lo + 1:hi], Ws, wrs, V, (lo + 1) in ini)
                if ok and g.get('punct'):
                    pk = {k: punct_ok(Ws[k], al[k], toks, (g1, g2), g['reading'], ' '.join(text[x:y] for _, x, y in g['at'])) for k in Ws}
                    if not all(pk.values()): ok, why = False, 'stops not shown by both OCRs'
                rec.update(ok=ok, why=why, lohi=[lo, hi]); status[g['id']] = rec
            # places where neither OCR reads the text Garrett gives
            ks = [k for k in Ws if al[k]]
            if not ks: continue
            both = set.intersection(*[al[k][2] for k in ks])
            places = set()
            for k in ks:
                for tag, i1, i2, j1, j2 in al[k][1]:
                    lo = next((i for i in range(i1 - 1, max(-1, i1 - 8), -1) if i in both), None)
                    hi = next((i for i in range(i2, min(n, i2 + 8)) if i in both), None)
                    if lo is None or hi is None: continue
                    places.add((lo, hi))
            for lo, hi in sorted(places):
                tt = T[lo + 1:hi]
                if any(toks[i][1] != 'b' for i in range(lo + 1, hi)) or any(lo < span[g['id']][0] <= hi and span[g['id']][0] == span[g['id']][1] for g in gs): continue
                rs = {k: Ws[k].words[al[k][3][lo] + 1:al[k][3][hi]] for k in ks}
                c = {'unit': u['id'], 'part': p, 'lo': lo, 'hi': hi, 'tt': tt, 'r': rs,
                     'ocr': {k: Ws[k].original(al[k][3][lo] + 1, al[k][3][hi]) for k in ks},
                     'j': {k: [al[k][3][lo] + 1, al[k][3][hi]] for k in ks}, 'nwit': len(ks)}
                initial = (lo + 1) in ini
                # the words of the other type set aside: the notes of the page in the text, the text in a note
                rb = {}; raws = {}
                for k in ks:
                    j1, j2 = c['j'][k]
                    kept = [(Ws[k].words[j], j) for j in range(j1, j2) if ((Ws[k].toks[j][1], Ws[k].toks[j][2]) in SMALL[k]) == (p != 't')]
                    cw = clean([w for w, _ in kept], tt); q = 0; rb[k] = []
                    for w, j in kept:   # clean() keeps the order: the stream index of each word kept
                        if q < len(cw) and w == cw[q]: rb[k].append((w, j)); q += 1
                    raws[k] = {j: Ws[k].original(j, j + 1) for j in range(j1, j2)}
                del WHY[:]
                c['class'] = classify(tt, rs, rb, raws, V, initial, NG | TG, (T[lo] if lo >= 0 else '', T[hi] if hi < n else ''))
                if WHY: c['why'] = [list(map(list, x[1:])) + [x[0]] for x in WHY]
                if c['class'] == 'noise' and len(ks) == 2:   # both copies read the same other words: to be read
                    ra, rb2 = [w for w, _ in rb['A']], [w for w, _ in rb['B']]
                    if ra == rb2 and ra and ''.join(ra) != ''.join(tt) and all(V.get(x, 0) >= 50 for x in ra) \
                            and ''.join(ra) != ''.join(tt).replace('f', '', 1) and not spell(tt, ra): c['class'] = 'agree'
                cands.append(c)
    for key in sorted(share): print('text' if key[0] else 'notes', key[1], 'mean share', round(sum(share[key]) / len(share[key]), 3), len(share[key]))
    return G, status, cands, Ws, X, parts_al, V, covered, NG, TG



# ---------- the places for the readers ----------
WORDS = re.compile(r'\S+')


def context(text, a, b, n=6):
    """(before, words, after): the n words of the text before offset a, the text a..b, the n words after b."""
    ws = [m for m in WORDS.finditer(text[:a])]
    s0 = ws[-n].start() if len(ws) >= n else 0
    ws2 = [m for m in WORDS.finditer(text, b)]
    e0 = ws2[n - 1].end() if len(ws2) >= n else len(text)
    return text[s0:a].lstrip(), text[a:b], text[b:e0].rstrip()


def jrange(al, i1, i2, reach=40):
    """Stream indices (j1, j2) of a copy around text tokens i1..i2, from the nearest matched words on each side."""
    if not al: return None
    m = al[3]
    lo = next((i for i in range(i1 - 1, i1 - reach, -1) if i in m), None)
    hi = next((i for i in range(i2, i2 + reach) if i in m), None)
    if lo is None and hi is None: return None
    if lo is None: return (max(0, m[hi] - (i2 - i1) - 8), m[hi] + 1)
    if hi is None: return (m[lo], m[lo] + (i2 - i1) + 8)
    return (m[lo], m[hi] + 1)


def page_leaves(Wk, al):
    """The leaves of a copy where an aligned part stands."""
    if not al: return []
    js = sorted(al[3].values())
    return sorted({Wk.toks[j][1] for j in (js[0], js[-1])})


def crop_place(Ws, key, j, ctx=4):
    """[(label, image)] of the lines of copy key around stream tokens j = (j1, j2), one or two leaves."""
    Wk = Ws[key]; j1, j2 = j
    lo = max(0, j1 - ctx); hi = min(len(Wk.toks), max(j2, j1 + 1) + ctx)
    return [('1742 (copy %s), leaf %d, p. %s' % (key, lf, Wk.pn.get(lf) or '?'), im) for lf, im in Wk.crop(range(lo, hi), pad_lines=1)]


def whole_pages(Ws, key, leaves):
    out = []
    for lf in leaves:
        fn = os.path.join(R, 'pages', '%s_n%d.jpg' % (key, lf))
        if not os.path.exists(fn): mc.stack([('1742 (copy %s), whole page, leaf %d, p. %s' % (key, lf, Ws[key].pn.get(lf) or '?'), Ws[key].page(lf, width=1100))], fn, width=1100)
        out.append(fn)
    return out


def places():
    """The places to read: Garrett's notes not confirmed by the OCR, a sample of those confirmed, the candidate changes, a sample of
    the places the scripts set aside, and four places of their own kind (the two paragraphs of the preface that 1742 lacks, the
    title page, the contents, the margins Garrett speaks of)."""
    G, status, cands, Ws, X, parts_al, V, covered, NG, TG = collate()
    U = {u['id']: u for u in X.units}
    rnd = random.Random(1742)
    out = []

    def add(key, kind, unit, where, text, a, b, part=None, i12=None, pages=(), **kw):
        it = {'key': key, 'kind': kind, 'unit': unit, 'where': where}
        if text is not None:
            it['before'], it['words'], it['after'] = context(text, a, b)
        it.update(kw)
        it['_loc'] = (unit, part, i12, list(pages))
        out.append(it)

    TJ = {u['id']: u for u in json.load(open(os.path.join(EDD, 'text.json'), encoding='utf-8'))['units']}

    def tix(unit, part, a, b):
        toks = parts_al[(unit, part)][1]
        ks = [i for i, t in enumerate(toks) if t[1] == 'b' and t[2] >= a and t[3] <= max(b, a)]
        if ks and b > a: return (ks[0], ks[-1] + 1)
        k = next((i for i, t in enumerate(toks) if t[1] == 'b' and t[2] >= a), len(toks))
        return (k, k)
    confirmed = [g['id'] for g in G if status.get(g['id'], {}).get('ok')]
    sample = set(rnd.sample(sorted(confirmed), 25))
    margins = {'tn066': 'III.1.2', 'tn302': 'IV.1.35', 'tn324': 'IV.2.7', 'tn340': 'IV.3.10', 'tn377': 'IV.5.9'}
    for g in G:
        st = status.get(g['id'], {})
        if st.get('ok') and g['id'] not in sample: continue
        u = U[g['unit']]
        info = {'garrett': g['content'], 'status': 'confirmed by the OCR (sample)' if st.get('ok') else st.get('why', g['kind'])}
        if g['id'] in margins:
            uu = U[margins[g['id']]]
            al = parts_al[(uu['id'], 't')][2]
            k = LINK if al.get(LINK) else 'A'
            add(g['id'], 'margin', uu['id'], 'margin', None, 0, 0, pages=[(k, lf) for lf in page_leaves(Ws[k], al[k])[:1]],
                margin1728=TJ[uu['id']].get('margin', ''), first=' '.join(uu['text'].split()[:8]), **info)
            continue
        if g['kind'] == 'footnote':
            T, toks, al, text = parts_al[(g['unit'], g['id'])]
            j = st.get('j', {})
            k = LINK if LINK in j else ('A' if 'A' in j else None)
            if k: add(g['id'], 'footnote', g['unit'], 'footnote', None, 0, 0, j={k: j[k]}, note1742=g['reading'], **info)
            else:
                alt = parts_al[(g['unit'], 't')][2]
                add(g['id'], 'footnote', g['unit'], 'footnote', None, 0, 0, pages=[(LINK, lf) for lf in page_leaves(Ws[LINK], alt[LINK])],
                    note1742=g['reading'], **info)
            continue
        if g['id'] == 'tn102':   # one paragraph or two in 1742
            text = u['text']; a = text.find('The same'); add(g['id'], 'paragraph', g['unit'], 'text', text, a, a, part='t', i12=tix(g['unit'], 't', a, a), **info)
            continue
        if g['id'] == 'tn155':   # the title of Section IV of the Essay
            lf0 = page_leaves(Ws[LINK], parts_al[('III.4.1', 't')][2][LINK])[0]
            add(g['id'], 'heading', 'III.4.1', 'heading', None, 0, 0, pages=[(LINK, lf0 - 1), (LINK, lf0)],
                title1728=html.unescape(re.sub(r'<[^>]+>', '', json.load(open(DATA, encoding='utf-8'))['titles']['III.4'])), **info)
            continue
        if g['id'] == 'tn345':   # "Truth.”": two places in the unit
            text = u['text']; a = re.search(r'is Falshood,\s+viz\.', text).start(); b = text.find('Mr. Woolas', a)
            add(g['id'], 'text', g['unit'], 'text', text, a, b, part='t', i12=tix(g['unit'], 't', a, b), **info)
            continue
        if g['id'] == 'tn138':   # "tho … often": the end of a sentence in the unit
            text = u['text']; a = text.find('tho other Desires often'); b = a + len('tho other Desires often')
            add(g['id'], 'text', g['unit'], 'text', text, a, b, part='t', i12=tix(g['unit'], 't', a, b), **info)
            continue
        if not g['at']:
            text = u['text']; add(g['id'], 'text', g['unit'], 'text', text, 0, 0, part='t', pages=[(LINK, lf) for lf in page_leaves(Ws[LINK], parts_al[(g['unit'], 't')][2][LINK])], **info)
            continue
        p, a, b = g['at'][0][0], g['at'][0][1], g['at'][-1][2]
        T, toks, al, text = parts_al[(g['unit'], p)]
        i12 = tuple(st['span']) if st.get('span') else None
        long_ = len(g['reading'].split()) > 25
        add(g['id'], 'garrett', g['unit'], 'text' if p == 't' else 'note', text, a, b, part=p, i12=i12,
            pages=[(LINK, lf) for lf in page_leaves(Ws[LINK], al.get(LINK))] if long_ or not i12 else (), **info)
    # the candidates: places where both OCRs read other words than the text, and a sample of those set aside
    keep = [c for c in cands if c['class'] in ('agree', 'read')]
    rest = [c for c in cands if c['class'] in ('noise', 'one OCR reads the text')]
    smp = rnd.sample([c for c in rest if c['class'] == 'noise'], 10) + rnd.sample([c for c in rest if c['class'] != 'noise'], 10)
    for n, c in enumerate(keep + smp):
        T, toks, al, text = parts_al[(c['unit'], c['part'])]
        if c['lo'] + 1 < c['hi']: a, b = toks[c['lo'] + 1][2], toks[c['hi'] - 1][3]   # the 1728 words of the place
        elif c['hi'] < len(toks) and toks[c['hi']][1] == 'b': a = b = toks[c['hi']][2]
        elif c['lo'] >= 0 and toks[c['lo']][1] == 'b': a = b = toks[c['lo']][3]
        else: continue
        add('c%03d' % n, 'candidate' if n < len(keep) else 'sample', c['unit'], 'text' if c['part'] == 't' else 'note', text, a, b,
            part=c['part'], i12=(c['lo'] + 1, c['hi']), status=c['class'])
    # the two paragraphs of the preface: no OCR of 1742 has them
    u16, u19 = U['Pref.16'], U['Pref.19']
    al16 = parts_al[('Pref.16', 't')][2]; al19 = parts_al[('Pref.19', 't')][2]
    lv = sorted(set(page_leaves(Ws[LINK], al16[LINK])[-1:] + page_leaves(Ws[LINK], al19[LINK])[:1]))
    b16 = ' '.join(u16['text'].split()[-8:]); a19 = ' '.join(u19['text'].split()[:8])
    out.append({'key': 'x01', 'kind': 'dropped', 'unit': 'Pref.17', 'where': 'text', 'before': b16,
                'words': '[1728 has two paragraphs here: "%s ..." and "%s ..."]' % (' '.join(U['Pref.17']['text'].split()[:10]), ' '.join(U['Pref.18']['text'].split()[:10])),
                'after': a19, 'status': 'neither OCR has these paragraphs', '_loc': ('Pref.17', None, None, [(LINK, lf) for lf in lv])})
    # the title page and the contents
    out.append({'key': 'x02', 'kind': 'title', 'unit': 'Tit', 'where': 'title page', 'text1728': U['Tit']['text'], 'status': 'title page',
                '_loc': ('Tit', None, None, [(LINK, 2), ('A', 0)])})
    out.append({'key': 'x03', 'kind': 'contents', 'unit': 'Cont', 'where': 'contents', 'text1728': U['Cont']['text'], 'status': 'contents',
                '_loc': ('Cont', None, None, [(LINK, lf) for lf in (24, 25, 26)])})
    return out, Ws, parts_al, status, X


def cmd_cands():
    for d in ('img', 'pages', 'in', 'out'): os.makedirs(os.path.join(R, d), exist_ok=True)
    its, Ws, parts_al, status, X = places()
    need = set()
    for it in its:
        unit, part, i12, pages = it['_loc']
        if 'j' in it:
            k, (j1, j2) = next(iter(it['j'].items())); it['_j'] = (k, (j1, j2))
        elif part is not None and i12:
            al = parts_al[(unit, part)][2]
            for k in (LINK, 'A'):
                jr = jrange(al.get(k), *i12)
                if jr: it['_j'] = (k, jr); break
        if '_j' in it:
            k, (j1, j2) = it['_j']
            for i in range(max(0, j1 - 4), min(len(Ws[k].toks), j2 + 4)): need.update((k, lf) for lf, _ in Ws[k].place(i))
        need.update(pages)
        if '_j' not in it and not pages and part is not None:   # no place found: the pages of the part
            al = parts_al[(unit, part)][2]
            k = LINK if al.get(LINK) else 'A'
            it['_loc'] = (unit, part, i12, [(k, lf) for lf in page_leaves(Ws[k], al.get(k))]); need.update(it['_loc'][3])
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda kl: Ws[kl[0]].image(kl[1]), sorted(need)))
    print('page images', len(need))
    for it in its:
        if '_j' in it:
            k, j = it.pop('_j')
            it['image'] = os.path.join(R, 'img', it['key'] + '.jpg')
            mc.stack(crop_place(Ws, k, j), it['image'], width=1000)
            it['leaf'] = {k: Ws[k].toks[j[0]][1]}
        pages = it.pop('_loc')[3]
        if pages:
            it['pages'] = []
            for k in sorted({k for k, _ in pages}):
                it['pages'] += whole_pages(Ws, k, sorted(lf for kk, lf in pages if kk == k))
            it.setdefault('leaf', {}).setdefault(pages[0][0], pages[0][1])
    json.dump(its, open(os.path.join(R, 'places.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('places', len(its), collections.Counter(i['kind'] for i in its))
    # batches: at most PER images each
    show = ('key', 'unit', 'where', 'image', 'pages', 'before', 'words', 'after', 'note1742', 'margin1728', 'first', 'title1728', 'text1728')
    batches = []; cur = []; w = 0
    for it in its:
        n = (1 if it.get('image') else 0) + len(it.get('pages', []))
        if cur and w + n > PER: batches.append(cur); cur = []; w = 0
        cur.append({k: it[k] for k in show if k in it}); w += n
    if cur: batches.append(cur)
    P = os.path.join(PROMPTS, 'READ_PROMPT_PAS42.md')
    jobs = []
    for n, b in enumerate(batches):
        fin = os.path.join(R, 'in', 'r%02d.json' % n); fout = os.path.join(R, 'out', 'r%02d.json' % n)
        json.dump({'items': b}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'PAS42 r%02d: the Essay on the Passions, London 1742, read on the page, %d places' % (n, len(b)),
                     'model': 'Claude Sonnet', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (P, fin, fout)})
    os.makedirs(os.path.join(ROOT, 'work', 'open_problems', 'readers'), exist_ok=True)
    jf = os.path.join(ROOT, 'work', 'open_problems', 'readers', 'passions_1742_round1.json')
    json.dump(jobs, open(jf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('batches', len(batches), [len(b) for b in batches], jf)



# ---------- the readings ----------
# readings a reader gave in a note when the output file could not be rewritten (the coordinator's report on round 1)
FIX1 = {'c035': 'no happier for it, | there is little pleasure in Reflection;'}


def readings(rnd):
    out = {}
    for f in sorted(glob.glob(os.path.join(R, 'out' if rnd == 1 else 'out%d' % rnd, '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        for r in d.get('readings', d.get('checks', [])): out[r['key']] = r
    if rnd == 1:
        for k, v in FIX1.items(): out[k] = dict(out[k], reads=v, same='no', note='fixed from the reader\'s note')
    return out


def norm(s):
    """A reading with its line ends and paragraph marks taken out: a word divided at a line end made whole."""
    s = s.replace('¶', ' ')
    s = re.sub(r'-\s*\|\s*', '', s)
    s = re.sub(r'\s*\|\s*', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


ROMAN = re.compile(r'^(?=[ivxlc]{2,}$|[vx]$)c{0,3}(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})$')


def toks_of(s):
    """The folded words of a reading; numbers in roman figures left out (Garrett does not record figures: 17 or XVII)."""
    return [t[0] for t in mc.tokens(norm(s)) if not ROMAN.match(t[0])]


def wdiff(a, b):
    """The word differences of b from a (both texts), spelling, contraction and word division aside: [(a words, b words, i1, i2)]."""
    ta, tb = toks_of(a), toks_of(b)
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        if tag == 'equal': continue
        x, y = ta[i1:i2], tb[j1:j2]
        if x and y and spell(x, y): continue
        out.append((x, y, i1, i2))
    # a change split by the matcher into a deletion and an insertion side by side may still be spelling or division
    return [o for o in out if not (o[0] and o[1] and spell(o[0], o[1]))]


def stops(s):
    """[(word, the stops after it)] of a text: , ; : . ? ! ( ) only (quotation marks are typography here)."""
    s = norm(s); out = []
    ms = list(mc.WORDRE.finditer(s))
    for k, m in enumerate(ms):
        e = ms[k + 1].start() if k + 1 < len(ms) else len(s)
        out.append((mc.fold(m.group()), ''.join(c for c in s[m.end():e] if c in ',;:.?!()')))
    return out


def pdiff(a, b):
    """Words where the stops after them differ, in a stretch whose words agree: [(word, a stops, b stops)]."""
    sa, sb = stops(a), stops(b)
    out = []
    sm = difflib.SequenceMatcher(None, [w for w, _ in sa], [w for w, _ in sb], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != 'equal': continue
        for k in range(i2 - i1):
            if sa[i1 + k][1] != sb[j1 + k][1]: out.append((sa[i1 + k][0], sa[i1 + k][1], sb[j1 + k][1]))
    return out


def expected_window(p, G1):
    """The stretch of a place (before + words + after) as Garrett gives it for 1742: every reading of his whose span lies within
    the stretch put in (the place's own and its neighbours')."""
    base = p['before'] + p['words'] + p['after']
    u = X_U.get(p['unit'])
    if not u or p['kind'] not in ('garrett', 'candidate', 'sample', 'text'): return base
    g0 = G1.get(p['key'])
    part = g0['at'][0][0] if g0 and g0['at'] else 't'
    if p['where'] == 'note' and not (g0 and g0['at']):
        part = next(('n%d' % i for i, n in enumerate(u.get('notes', [])) if base in n['text']), None)
        if part is None: return base
    text = part_text(u, part)
    if g0 and g0['at']: a = g0['at'][0][1]
    else:
        a = text.find(p['before'] + p['words']) + len(p['before'])
        if a < len(p['before']): return base
    s0 = a - len(p['before']); e0 = s0 + len(base)
    if text[s0:e0] != base: return base
    subs = []
    for g in G1.values():
        if g['unit'] != p['unit'] or not g['at'] or g['at'][0][0] != part or g['kind'] not in ('read', 'omit'): continue
        ga, gb = g['at'][0][1], g['at'][-1][2]
        if s0 <= ga and gb <= e0: subs.append((ga, gb, g['reading'] if g['kind'] == 'read' else ' '))
    out = text[s0:e0]
    for ga, gb, rd in sorted(subs, reverse=True): out = out[:ga - s0] + rd + out[gb - s0:]
    return re.sub(r'([,;:.])\1', r'\1', out)


def judge(p, r, G1):
    """What a reading says at a place: (verdict, detail). Verdicts: 'agrees' (with Garrett, or with 1728 at a candidate),
    'differs' (from Garrett), 'change' (from 1728 at a candidate), 'edge' (the reading lacks the ends of the stretch),
    'unsure', 'special' (title page, contents, margins, headings, footnotes, paragraphs)."""
    rd = r.get('reads', '')
    if r.get('same') == 'unsure': return 'unsure', r.get('note', '')
    if p['kind'] in ('title', 'contents', 'margin', 'heading', 'footnote', 'paragraph', 'dropped'): return 'special', ''
    g = G1.get(p['key'])
    exp = expected_window(p, G1)
    d = wdiff(exp, rd)
    n = len(toks_of(exp))
    if d and all(i1 == 0 or i2 == n for _, y, i1, i2 in d if not y) and all((not y) for _, y, _, _ in d):
        return 'edge', d
    if any((not y) and (i1 == 0 or i2 == n) for _, y, i1, i2 in d): return 'edge', d
    if g and g.get('punct') and not d:
        pd = pdiff(exp, rd)
        lem = set(toks_of(g['reading']))
        pd = [x for x in pd if x[0] in lem]
        if pd: return 'differs', [('stops', x) for x in pd]
    if d: return ('differs' if g else 'change'), d
    return 'agrees', ''


def cmd_judge():
    P = json.load(open(os.path.join(R, 'places.json'), encoding='utf-8'))
    D = json.load(open(DATA, encoding='utf-8'))
    X = units_of(D); X_U.update({u['id']: u for u in X.units})
    G1 = {g['id']: g for g in garrett(D, X)}
    R1 = readings(1)
    C = collections.Counter(); out = {}
    for p in P:
        v, d = judge(p, R1[p['key']], G1)
        C[(p['kind'], p.get('status') if p['kind'] in ('sample',) else '', v)] += 1
        out[p['key']] = (v, d)
    for k, n in sorted(C.items()): print(n, k)
    return P, R1, G1, out



# ---------- round 2: Claude Opus checks round 1; Claude Sonnet reads the margin titles ----------
R2 = os.path.join(R, 'r2')
# places whose round-1 crop did not show the place, or showed it cut (the coordinator's report on round 1): whole pages
WHOLE2 = {'c055', 'c056', 'c057', 'c067', 'c068', 'tn033', 'tn036', 'tn080', 'tn097', 'tn208', 'tn238', 'c001', 'c002', 'c003', 'c007'}
SPECIAL2 = {'add03', 'add04', 'add06', 'add07', 'add11', 'tn102', 'x02'}   # footnotes that differ from Garrett's, a paragraph, the title page


def locate(Ws, parts_al, p, rd, copies=None):
    """The stream place (copy, (j1, j2)) of a stretch, found anew by its words (the reader's 1742 words, else the 1728 words) in
    the leaves of its unit."""
    cands = [toks_of(rd)] if rd and len(toks_of(rd)) >= 4 else []
    cands.append(toks_of((p.get('before') or '') + (p.get('words') or '') + (p.get('after') or '')))
    pa = parts_al.get((p['unit'], 't'))
    if not pa: return None
    for k in copies or (LINK, 'A'):
        a = pa[2].get(k)
        if not a: continue
        lv = page_leaves(Ws[k], a)
        lo, hi = stream_range(Ws[k], lv[0] - 1, lv[-1] + 1)
        for T in cands:
            if len(T) < 3: continue
            r = align_near(T, Ws[k], lo, hi)
            if r:
                js = sorted(r[3].values())
                return k, (js[0], js[-1] + 1)
    return None


def margin_pages(key):
    """Per leaf of a copy: the column of the text (left, right, top, bottom, page width) and the words in its margins."""
    item, d, _, _ = WIT[key]
    x = open(os.path.join(PW, d, item + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for obj in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        wd = int(re.search(r'width="(\d+)"', obj).group(1))
        lines = []
        for l in re.findall(r'<LINE[^>]*>(.*?)</LINE>', obj, re.S):
            ws = []
            for c, t in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', l):
                a = list(map(int, c.split(',')[:4])); ws.append((html.unescape(t), min(a[0], a[2]), max(a[0], a[2]), min(a[1], a[3]), max(a[1], a[3])))
            if ws: lines.append(ws)
        body = [l for l in lines[1:] if len(l) >= 4]
        if not body: out.append(None); continue
        lft = statistics.median(l[0][1] for l in body); rgt = statistics.median(l[-1][2] for l in body)
        top = min(w[3] for l in body for w in l); bot = max(w[4] for l in body for w in l)
        mw = [w for l in lines[1:] for w in l if w[1] > rgt + 5 or w[2] < lft - 5]
        mw = [w for w in mw if len(re.sub(r'[^A-Za-z]', '', w[0])) >= 3 and not SECT.match(mc.fold(re.sub(r'[^A-Za-z]', '', w[0])))]
        side = None
        if mw: side = 'left' if sum(1 for w in mw if w[2] < lft) > len(mw) / 2 else 'right'
        out.append({'lft': lft, 'rgt': rgt, 'top': top, 'bot': bot, 'wd': wd, 'mw': [w[0] for w in mw], 'side': side})
    return out


def margin_strips(Ws, parts_al, X, V):
    """Strips of the pages of copy B (the margin and the first or last third of the lines), over the leaves of the two treatises,
    where either copy's OCR has a word in a margin that is a word of the collection or near a word of the 1728 titles, and
    where a unit with titles in 1728 begins: [(key, leaf, side, image path)]."""
    from PIL import Image
    MP = {k: margin_pages(k) for k in Ws}
    TJ = {u['id']: u for u in json.load(open(os.path.join(EDD, 'text.json'), encoding='utf-8'))['units']}
    MV = {w[0] for u in TJ.values() for w in mc.tokens(u.get('margin', '')) if len(w[0]) >= 4}

    def good(m):
        if not m: return 0
        n = 0
        for w in m['mw']:
            f = mc.fold(re.sub(r'[^A-Za-z]', '', w))
            if len(f) >= 4 and (V.get(f, 0) >= 20 or difflib.get_close_matches(f, MV, 1, 0.75)): n += 1
        return n
    starts = set()
    for uid, u in TJ.items():
        if u.get('margin') and (uid, 't') in parts_al and parts_al[(uid, 't')][2].get('B'):
            starts.add(page_leaves(Ws['B'], parts_al[(uid, 't')][2]['B'])[0])
    lvs = []
    for u in X.units:
        if u['id'].startswith(('III.', 'IV.')) and (u['id'], 't') in parts_al and parts_al[(u['id'], 't')][2].get('B'):
            lvs += page_leaves(Ws['B'], parts_al[(u['id'], 't')][2]['B'])
    lf0, lf1 = min(lvs), max(lvs)
    byp = {}
    for lf, pn in Ws['A'].pn.items():
        if pn and MP['A'][lf] and MP['A'][lf]['mw']: byp[pn] = MP['A'][lf]
    par = collections.Counter()
    for lf in range(lf0, lf1 + 1):
        m = MP['B'][lf]; pn = Ws['B'].pn.get(lf)
        if m and m['side'] and pn and str(pn).isdigit(): par[(int(pn) % 2, m['side'])] += 1
    side_of = {r: max(('left', 'right'), key=lambda sd: par[(r, sd)]) for r in (0, 1)}
    out = []
    for lf in range(lf0, lf1 + 1):
        m = MP['B'][lf]; pn = Ws['B'].pn.get(lf)
        if not m: continue
        a = byp.get(pn)
        if not (good(m) + good(a) >= 1 or lf in starts): continue
        side = m['side'] or (side_of[int(pn) % 2] if pn and str(pn).isdigit() else None)
        if not side: continue
        im = Image.open(Ws['B'].image(lf)).convert('L'); f = im.width / m['wd']
        w = m['rgt'] - m['lft']
        x0, x1 = (0, m['lft'] + 0.3 * w) if side == 'left' else (m['rgt'] - 0.3 * w, m['wd'])
        box = (int(x0 * f), max(0, int((m['top'] - 30) * f)), int(min(m['wd'], x1) * f), min(im.height, int((m['bot'] + 30) * f)))
        c = im.crop(box)
        if c.width > 620: c = c.resize((620, int(c.height * 620 / c.width)))
        key = 'm%03d' % len(out)
        fn = os.path.join(R2, 'margins', key + '.jpg')
        mc.stack([('1742 (copy B), leaf %d, p. %s, %s margin' % (lf, pn or '?', side), c)], fn, width=640)
        out.append({'key': key, 'leaf': lf, 'page': pn, 'side': side, 'image': fn})
    return out


def cmd_round2():
    for d in ('img', 'pages', 'in', 'out', 'margins'): os.makedirs(os.path.join(R2, d), exist_ok=True)
    Pl, R1, G1, verdict = cmd_judge()
    G, status, cands, Ws, X, parts_al, V, covered, NG, TG = collate()
    rnd = random.Random(29)
    agree_g = [p['key'] for p in Pl if verdict[p['key']][0] == 'agrees' and p['kind'] == 'garrett' and not p['status'].startswith('confirmed')]
    agree_c = [p['key'] for p in Pl if verdict[p['key']][0] == 'agrees' and p['kind'] == 'candidate']
    sample = set(rnd.sample(sorted(agree_g), 15) + rnd.sample(sorted(agree_c), 8))
    items = []
    for p in Pl:
        v, d = verdict[p['key']]
        if not (v in ('differs', 'change', 'edge', 'unsure') and p['kind'] not in ('margin',)) and p['key'] not in SPECIAL2 | sample | WHOLE2: continue
        r = R1[p['key']]
        it = {'key': p['key'], 'unit': p['unit'], 'where': p['where']}
        for k in ('before', 'words', 'after', 'note1742'):
            if k in p: it[k] = p[k]
        it['reading'] = r.get('reads', ''); it['reader_note'] = r.get('note', '')
        g = G1.get(p['key'])
        if g and g['kind'] == 'read' and p['kind'] == 'garrett' and v != 'agrees': it['other'] = expected_window(p, G1)
        it['_why'] = 'sample' if p['key'] in sample else v
        pages = []
        if p['kind'] in ('garrett', 'candidate', 'sample', 'text'):
            loc = locate(Ws, parts_al, p, r.get('reads', ''))
            if loc:
                k, j = loc
                it['image'] = os.path.join(R2, 'img', p['key'] + '.jpg')
                mc.stack(crop_place(Ws, k, j, ctx=25 if v == 'edge' else 6), it['image'], width=1000)
                if p['key'] in WHOLE2 or (v == 'unsure' and 'image' in r.get('note', '')):
                    lv = sorted({Ws[k].toks[x][1] for x in (j[0], j[1] - 1)})
                    pages = [(k, lf) for lf in range(lv[0], lv[-1] + 2)]
            else:
                pa = parts_al[(p['unit'], 't')][2]
                pages = [(LINK, lf) for lf in page_leaves(Ws[LINK], pa[LINK])]
        elif p['key'] == 'x02': pages = [('A', 0), (LINK, 2)]
        elif p['key'] == 'add11':   # two notes in 1742, pp. 311 and 318
            pages = [(LINK, lf) for lf, pn in Ws[LINK].pn.items() if pn in ('311', '318')]
        else:
            if p.get('image'): it['image'] = p['image']
            for f in p.get('pages', []):
                m = re.search(r'([AB])_n(\d+)\.jpg$', f); pages.append((m.group(1), int(m.group(2))))
        if pages:
            it['pages'] = whole_pages_r2(Ws, pages)
        items.append(it)
    json.dump(items, open(os.path.join(R2, 'checks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('checks', len(items), collections.Counter(i['_why'] for i in items), 'pages', sum(len(i.get('pages', [])) for i in items))
    strips = margin_strips(Ws, parts_al, X, V)
    json.dump(strips, open(os.path.join(R2, 'strips.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('margin strips', len(strips))
    jobs = []
    show = ('key', 'unit', 'where', 'image', 'pages', 'before', 'words', 'after', 'note1742', 'reading', 'reader_note', 'other')
    b = []; w = 0; n = 0
    def flush(b, n):
        fin = os.path.join(R2, 'in', 'k%02d.json' % n); fout = os.path.join(R2, 'out', 'k%02d.json' % n)
        json.dump({'items': b}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'PAS42 k%02d: the Essay on the Passions, London 1742, check of round 1, %d places' % (n, len(b)), 'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(PROMPTS, 'CHECK_PROMPT_PAS42.md'), fin, fout)})
    for it in items:
        c = (1 if it.get('image') else 0) + len(it.get('pages', []))
        if b and (w + c > 22 or len(b) >= 20): flush(b, n); n += 1; b = []; w = 0
        b.append({k: it[k] for k in show if k in it}); w += c
    if b: flush(b, n)
    PER_M = 20
    for n, i in enumerate(range(0, len(strips), PER_M)):
        bb = [{'key': s_['key'], 'image': s_['image'], 'page': s_['page'], 'side': s_['side']} for s_ in strips[i:i + PER_M]]
        fin = os.path.join(R2, 'in', 'm%02d.json' % n); fout = os.path.join(R2, 'out', 'm%02d.json' % n)
        json.dump({'items': bb}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'PAS42 m%02d: the Essay on the Passions, London 1742, margin titles, %d page strips' % (n, len(bb)), 'model': 'Claude Sonnet',
                     'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(PROMPTS, 'MARGIN_PROMPT_PAS42.md'), fin, fout)})
    jf = os.path.join(ROOT, 'work', 'open_problems', 'readers', 'passions_1742_round2.json')
    json.dump(jobs, open(jf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('jobs', len(jobs), collections.Counter(j['model'] for j in jobs), jf)


def whole_pages_r2(Ws, pages):
    out = []
    for k, lf in pages:
        if not (0 <= lf < len(Ws[k].leaves)): continue
        fn = os.path.join(R2, 'pages', '%s_n%d.jpg' % (k, lf))
        if not os.path.exists(fn):
            Ws[k].image(lf)
            mc.stack([('1742 (copy %s), whole page, leaf %d, p. %s' % (k, lf, Ws[k].pn.get(lf) or '?'), Ws[k].page(lf, width=1100))], fn, width=1100)
        out.append(fn)
    return out



# ---------- the margin titles: 1728 and 1742 matched in the order of the book ----------
def titles_1728():
    """[(unit, n, title)] of the 1728 margin titles (text.json), in the order of the book."""
    TJ = json.load(open(os.path.join(EDD, 'text.json'), encoding='utf-8'))['units']
    return [(u['id'], n, t.strip()) for u in TJ if u.get('margin') for n, t in enumerate(u['margin'].split('·')) if t.strip()]


def titles_1742(rnd=2):
    """[(strip key, page, leaf, n, title, beside)] of the margin titles the readers copied, in the order of the book."""
    S = json.load(open(os.path.join(R2, 'strips.json'), encoding='utf-8'))
    M = {}
    for f in sorted(glob.glob(os.path.join(R2, 'out', 'm*.json'))):
        for c in json.load(open(f, encoding='utf-8'))['margins']: M[c['key']] = c
    return [(st['key'], st['page'], st['leaf'], n, norm(t['title']), t.get('beside', '')) for st in S for n, t in enumerate(M.get(st['key'], {}).get('titles', []))]


def tletters(t): return re.sub(r'[^a-z]', '', mc.letters(t))


def match_titles():
    """Pairs of 1728 and 1742 titles: [(1728 entry or None, 1742 entry or None, ratio)]. Each 1742 title takes the most like
    1728 title among the next unmatched ones (ratio of the letters 0.6 or more)."""
    A = titles_1728(); B = titles_1742()
    used = set(); pairs = []; ia = 0
    for b in B:
        best = (0, None)
        for k in range(ia, min(len(A), ia + 12)):
            if k in used: continue
            r = difflib.SequenceMatcher(None, tletters(A[k][2]), tletters(b[4]), autojunk=False).ratio()
            if r > best[0]: best = (r, k)
        if best[1] is not None and best[0] >= 0.6:
            k = best[1]
            for k2 in range(ia, k):
                if k2 not in used: pairs.append((A[k2], None, 0)); used.add(k2)
            pairs.append((A[k], b, best[0])); used.add(k); ia = k + 1
        else: pairs.append((None, b, best[0]))
    for k in range(ia, len(A)):
        if k not in used: pairs.append((A[k], None, 0))
    return pairs


def title_ops():
    """The word differences between all 1728 titles and all 1742 titles, each run as one text in the order of the book (the
    division into titles aside): [(1728 words, 1742 words, [1728 title indexes], [1742 title indexes])]."""
    A = titles_1728(); B = titles_1742()
    ta, oa, tb, ob = [], [], [], []
    for k, a in enumerate(A):
        for w in toks_of(a[2]): ta.append(w); oa.append(k)
    for k, b in enumerate(B):
        for w in toks_of(b[4]): tb.append(w); ob.append(k)
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        if tag == 'equal': continue
        x, y = ta[i1:i2], tb[j1:j2]
        if x and y and spell(x, y): continue
        ka = sorted(set(oa[i1:i2])) or ([oa[i1 - 1]] if i1 else [])
        kb = sorted(set(ob[j1:j2])) or ([ob[j1 - 1]] if j1 else [])
        out.append((x, y, ka, kb))
    return A, B, out


# ---------- round 3: Claude Opus checks the margin titles and the doubts of round 2 ----------
R3 = os.path.join(R, 'r3')
CUT2 = {'m025', 'm077', 'm116', 'm139', 'm068'}   # strips cut at the foot, or with letters not read: whole pages
SKIP3 = {('appearancef',)}   # "Appeararances" (p. 211): a misprint of 1742, not a change of wording
# doubts of round 2 to look at again: (key, copies to crop, the question)
DOUBTS3 = [('c073', ('A', 'B'), 'Does 1742 print "be" or "he" before "proposed"? Look at both copies.'),
           ('tn043', ('A',), 'Is there a printed comma after "them"? In copy B a pen comma may stand there; copy A is the clean witness.'),
           ('add06', ('A', 'B'), 'Read the two Greek words letter by letter in both copies: is the second word βουλευτὸν or βουλυτὸν?'),
           ('add11', (), 'On p. 311: is the number after "Art." printed as roman "II." or as old-style figures "11."? And is the sentence "In many Questions ..." a separate footnote on p. 318?'),
           ('add03', (), 'Pages 61 and 62 of both copies. 1742 adds two footnotes in this unit: "* See above, Sect. 2. Art. 1." and "* See Sect. 2. Art. 1.". Give the footnote that `note1742` names, as each copy prints it, with its mark and its page. Do the two copies differ here, or is the note on p. 61 the other footnote?')]
PAGES3 = {'add11': ('311', '318'), 'add03': ('61', '62')}


def cmd_round3():
    for d in ('img', 'pages', 'in', 'out'): os.makedirs(os.path.join(R3, d), exist_ok=True)
    G, status, cands, Ws, X, parts_al, V, covered, NG, TG = collate()
    D = json.load(open(DATA, encoding='utf-8'))
    G1 = {g['id']: g for g in G}
    Pl = {p['key']: p for p in json.load(open(os.path.join(R, 'places.json'), encoding='utf-8'))}
    R1 = readings(1)
    K2 = {}
    for f in sorted(glob.glob(os.path.join(R2, 'out', 'k*.json'))):
        for c in json.load(open(f, encoding='utf-8'))['checks']: K2[c['key']] = c
    S = {st['key']: st for st in json.load(open(os.path.join(R2, 'strips.json'), encoding='utf-8'))}
    A, B, ops = title_ops()
    TJ = {u['id']: u for u in json.load(open(os.path.join(EDD, 'text.json'), encoding='utf-8'))['units']}
    xml = open(os.path.join(PW, 'oll', 'Hutcheson_0150.xml'), encoding='utf-8').read()

    def para_after(title, nth=0):
        """The first words of the paragraph a 1728 title stands beside (Garrett's XML; nth: the title's place among titles of the
        same words)."""
        ms = list(re.finditer(r'<note type="margin"><p>' + re.escape(title).replace('\\ ', r'\s*') + r'</p></note>(.{0,1500})', xml, re.S))
        if len(ms) <= nth: return ''
        t = re.sub(r'<note\b.*?</note>', ' ', ms[nth].group(1), flags=re.S)
        t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
        t = re.sub(r'\[\s*\d+\s*\]|\[[^\]]*/[^\]]*\]', ' ', t)
        return ' '.join(t.split()[:10])

    def unit_pages(uid, first):
        pa = parts_al.get((uid, 't'))
        if not pa: return []
        loc = locate(Ws, parts_al, {'unit': uid, 'before': first, 'words': '', 'after': ''}, '', copies=(LINK,)) if first else None
        if loc:
            lf = Ws[LINK].toks[loc[1][0]][1]; return [(LINK, lf), (LINK, lf + 1)]
        return [(LINK, lf) for lf in page_leaves(Ws[LINK], pa[2][LINK])]

    items = []
    done = set()
    for n, (x, y, ka, kb) in enumerate(ops):
        if tuple(x) in SKIP3: continue
        it = {'key': 'g%02d' % n, 'where': 'margin'}
        a_titles = [A[k] for k in ka]; b_titles = [B[k] for k in kb]
        it['unit'] = a_titles[0][0] if a_titles else ''
        it['title1728'] = ' · '.join(t[2] for t in a_titles)
        if y:   # 1742 has other or more words: check the reader's titles on the strip
            it['reading'] = ' · '.join(t[4] for t in b_titles)
            st = S[b_titles[0][0]]
            if st['key'] in CUT2: it['pages'] = whole_pages_r3(Ws, [(LINK, st['leaf'])]); done.add(st['key'])
            else: it['image'] = st['image']
            it['first'] = b_titles[0][5]
            it['question'] = 'Check the 1742 title(s) in `reading` letter by letter. Where `title1728` differs, say which words 1742 prints.'
        else:   # 1728 words not found in 1742
            miss = [t for t in a_titles if set(toks_of(t[2])) & set(x)] or a_titles
            t = miss[-1]
            st = S[b_titles[0][0]] if b_titles else None
            if st and st['key'] in CUT2 and len(x) <= 2:
                it['reading'] = b_titles[0][4]; it['pages'] = whole_pages_r3(Ws, [(LINK, st['leaf'])]); done.add(st['key'])
                it['question'] = 'The first reader\'s strip was cut at the foot. Copy the whole 1742 title.'
            else:
                it['title1728'] = t[2]; it['unit'] = t[0]
                nth = sum(1 for a in A[:A.index(t)] if a[2] == t[2])
                it['first'] = para_after(t[2], nth) or ' '.join(TJ[t[0]]['text'].split()[:10])
                it['reading'] = ''
                it['pages'] = whole_pages_r3(Ws, unit_pages(t[0], it['first']))
                it['question'] = 'Find the paragraph that begins with `first`. Is the 1728 title printed in the margin beside it (or near it) in 1742? Copy it as printed, or answer "absent".'
        items.append(it)
    for k in sorted(CUT2 - done):
        st = S[k]
        items.append({'key': 'g' + k, 'where': 'margin', 'unit': '', 'title1728': '', 'reading': ' · '.join(t[4] for t in B if t[0] == k),
                      'pages': whole_pages_r3(Ws, [(LINK, st['leaf'])]), 'question': 'The first reader\'s strip was cut at the foot. Copy every margin title of this page.'})
    rnd = random.Random(30)
    same_strips = sorted({b[0] for b in B} - {B[k][0] for _, _, _, kb in ops for k in kb} - CUT2)
    for k in rnd.sample(same_strips, 10):
        items.append({'key': 's' + k, 'where': 'margin', 'unit': '', 'title1728': '', 'reading': ' · '.join(t[4] for t in B if t[0] == k),
                      'image': S[k]['image'], 'question': 'Check every title in `reading` letter by letter (titles separated by " · ").'})
    json.dump(items, open(os.path.join(R3, 'margins.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # the doubts of round 2: text and footnotes
    texts = []
    for key, copies, q in DOUBTS3:
        p = Pl[key]; it = {'key': key, 'unit': p['unit'], 'where': p['where']}
        for f in ('before', 'words', 'after', 'note1742'):
            if f in p: it[f] = p[f]
        c2 = K2.get(key, {})
        it['reading'] = c2.get('reads') or R1[key].get('reads', '')
        it['reader_note'] = q
        if copies:
            parts = []
            for k in copies:
                if p['where'] == 'footnote':
                    T = parts_al[(p['unit'], key)]; al = T[2].get(k)
                    if al: js = sorted(al[3].values()); parts += crop_place(Ws, k, (js[0], js[-1] + 1), ctx=2)
                else:
                    loc = locate(Ws, parts_al, p, it['reading'], copies=(k,))
                    if loc: parts += crop_place(Ws, loc[0], loc[1], ctx=6)
            if parts:
                it['image'] = os.path.join(R3, 'img', key + '.jpg'); mc.stack(parts, it['image'], width=1200)
        else:
            lv = [(kk, lf) for kk in ('A', LINK) for lf, pn in sorted(Ws[kk].pn.items()) if pn in PAGES3[key]]
            it['pages'] = whole_pages_r3(Ws, lv)
        texts.append(it)
    json.dump(texts, open(os.path.join(R3, 'texts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('margin items', len(items), 'text items', len(texts), 'pages', sum(len(i.get('pages', [])) for i in items + texts))
    jobs = []
    showm = ('key', 'unit', 'where', 'image', 'pages', 'title1728', 'reading', 'first', 'question')
    batches = []; b = []; w = 0
    for it in items:
        c = (1 if it.get('image') else 0) + len(it.get('pages', []))
        if b and w + c > 22: batches.append(b); b = []; w = 0
        b.append({k: it[k] for k in showm if k in it}); w += c
    if b: batches.append(b)
    for n, bb in enumerate(batches):
        fin = os.path.join(R3, 'in', 'g%02d.json' % n); fout = os.path.join(R3, 'out', 'g%02d.json' % n)
        json.dump({'items': bb}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'PAS42 g%02d: the Essay on the Passions, London 1742, check of the margin titles, %d places' % (n, len(bb)), 'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(PROMPTS, 'MARGIN_CHECK_PROMPT_PAS42.md'), fin, fout)})
    fin = os.path.join(R3, 'in', 't00.json'); fout = os.path.join(R3, 'out', 't00.json')
    json.dump({'items': [{k: v for k, v in it.items()} for it in texts]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs.append({'task': 'PAS42 t00: the Essay on the Passions, London 1742, doubts of round 2, %d places' % len(texts), 'model': 'Claude Opus',
                 'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(PROMPTS, 'CHECK_PROMPT_PAS42.md'), fin, fout)})
    jf = os.path.join(ROOT, 'work', 'open_problems', 'readers', 'passions_1742_round3.json')
    json.dump(jobs, open(jf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('jobs', len(jobs), collections.Counter(j['model'] for j in jobs), [len(b) for b in batches], jf)


def whole_pages_r3(Ws, pages):
    out = []
    for k, lf in pages:
        if not (0 <= lf < len(Ws[k].leaves)): continue
        fn = os.path.join(R3, 'pages', '%s_n%d.jpg' % (k, lf))
        if not os.path.exists(fn):
            Ws[k].image(lf)
            mc.stack([('1742 (copy %s), whole page, leaf %d, p. %s' % (k, lf, Ws[k].pn.get(lf) or '?'), Ws[k].page(lf, width=1300))], fn, width=1300)
        out.append(fn)
    return out


# ---------- the write step: the items of the "1742 edition" layer, and their marks in data.json ----------
# The layer keeps Garrett's 437 items, with his ids and words, and says for each how it was checked against the print and what the
# print has; it adds the changes his notes do not record. Each item links to its page in copy A (the ECCO film). A 1742 reading
# stands after the 1728 words it replaces (otherReadings; the layer is otherLater). The decisions below come from the readings of
# rounds 1-3 (work/passions/e1742/out/, r2/out/, r3/out/) and the coordinator's rulings on them.
FILM = WIT['A'][0]
ALINK = 'https://archive.org/details/' + FILM + '/page/n%d/mode/1up'
ROMANS = 'i ii iii iv v vi vii viii ix x xi xii xiii xiv xv xvi xvii xviii xix xx xxi xxii'.split()
PARA = ' This paragraph follows in the third edition: '
# Hutcheson's own bracketed words in the paragraph of tn303, which pas_data.py takes for a comment of Garrett's and drops; Garrett's
# XML and both OCRs of 1742 have them
BRACKETS = {'tn303': ('such as this or that Liking', 'such as this [when strait Lines intersect each other, the vertical Angles are equal;] or that Liking')}
# the added passages no reader saw whole, where ocr_confirm() fails: both OCRs have the passage at its place, and every difference
# of their words from Garrett's, listed word by word, is a fault of the OCR (letters misread, a running head or catchword, a word
# divided at a line end); the Greek is not read by the OCR
OCR_LOOKED = {'tn281': 'Both OCRs of the print have its words; their differences from Garrett\'s are faults of the OCR. The Greek was not checked.',
              'tn303': 'Both OCRs of the print have its words; their differences from Garrett\'s are faults of the OCR.',
              'tn367': 'Both OCRs of the print have the rest; their differences from Garrett\'s words are faults of the OCR.'}

# Garrett's notes whose span the first build put on other words than his note means: (part, the words before, his words, why).
# His lemma's last word was found too early (tn012, tn026, tn238), or his page and line give another occurrence (tn121, tn209).
# The marks move; his item, id and words stay.
MOVE = {
    'tn012': ('t', 'from particular Habits or Prejudices, ', 'every one is so constituted as to approve every particular kind Affection toward any one, which argues no want of Affection toward others. And constantly to approve',
              'his lemma "every one … to approve" ends at the second "to approve" ("And constantly to approve"), where 1742 goes on "that Temper which desires"'),
    'tn026': ('t', 'the Subject of our Debate. ', 'I have been since informed, that his Death disappointed my great Expectations from so ingenious a Correspondent. The Objections proposed in the first Section of Treatise IV, are not always those of Philaretus, tho I have endeavour’d to leave no Objections of his unanswer’d; but I also interspersed whatever Objections occurr’d to me in Conversation on these Subjects. I hope I have not used any Expressions inconsistent with the high Regard I have',
              'his lemma "I have … I have" ends at the last "I have" of the passage ("the high Regard I have"), where his reading ends "the high Regard he has"'),
    'tn121': ('t', 'that of the former, in a greater ', 'Ratio', 'his line 38/10 is the "Ratio" of "in a greater Ratio"; 1742 keeps the "Ratio" of "THE Ratio of the Hazard"'),
    'tn209': ('t', 'happier for it, there is ', 'no', 'his line 105/14 is the "no" of "there is no pleasure"; 1742 keeps the "no" of "we are no happier"'),
    'tn238': ('t', 'MIND with Power and Knowledge, ', 'is indeed an agreeable Object of Contemplation. But we must form our Ideas of all intelligent Natures, with some Resemblance or Analogy to our selves: We',
              'his lemma "is indeed … We" ends at the capital "We" of "We must also conceive", where 1742 goes on "we must also conceive"'),
}
# Garrett's notes on marginal titles that the first build put on words of the text, or in another unit: the unit whose margin has
# the title, why
MARGIN_OF = {'tn330': ('IV.3.5', 'his line 163/1 is the marginal title "Nor in Conclusions formed by Hearers.", not the "nor" of the text'),
             'tn339': ('IV.3.10', 'his lines 164/29-30 are the marginal title "The Significancy of Actions.", not the "of" of the text'),
             'tn324': ('IV.2.10', 'the only marginal title on his p. 159 is "Agreement with Relations presupposes also a moral Sense." (IV.2.10)')}
# Garrett's notes that the first build could not place, placed now: (part, the words before, the 1728 words, the 1742 words)
PLACE = {'tn138': ('t', 'denote by the Name Anger, ', 'tho other Desires often', 'tho’ other Degrees may often')}
# the margin titles of 1742 as read (rounds 2 and 3), for Garrett's notes on them and the changes he does not record:
# id -> (unit, 1742 title, 1742 page, round-3 key)
TITLES = {'tn066': ('III.1.2', 'The Use of these Associations.', '10', 'g00'),
          'tn302': ('IV.1.35', '1. That we judge our Senses themselves.', '237', 'g11'),
          'tn324': ('IV.2.10', '', '256', 'g12'),
          'tn330': ('IV.3.5', 'Not in Conclusions formed by Hearers', '260', 'g13'),
          'tn339': ('IV.3.10', 'The Significancy of some Actions.', '263', 'g14'),
          'tn340': ('IV.3.10', 'Three Sorts of Signifying.', '264', 'g15'),
          'tn377': ('IV.5.9', 'What Actions rewardable.', '297', 'g16')}
# Garrett's notes where the print differs from his reading: id -> (what 1742 prints for his lemma, why). Where 1742 prints the
# 1728 words, his note records no change.
PRINT = {
    'tn036': ('Smells, Colours, Sound, Cold, Heats, &c.', 'The print has "Heats" for "Heat". Garrett\'s reading gives the words of his 1728 text.'),
    'tn040': ('Perceptions', 'Copy A prints no comma. The comma in copy B is a pen mark.'),
    'tn041': ('as also', 'Copy A prints no comma. The comma in copy B is a pen mark.'),
    'tn042': ('ADDISON,', 'Copy A prints the comma. In copy B a pen mark covers it.'),
    'tn043': ('them,', 'Copy A prints the comma.'),
    'tn044': (None, 'Garrett\'s reading ends at "4."; the print goes on "4. The fourth Class", as 1728.'),
    'tn086': ('might,', 'The print keeps the comma.'),
    'tn116': ('(*universal Evil is scarce ever intended, and particular Evil only in violent Passions)', 'The print has "Passions", as 1728, for Garrett\'s "Passion".'),
    'tn187': ('Compassion;', ''),
    'tn254': ('Violence.', 'The print keeps the full stop and drops the quotation mark.'),
    'tn302': ('1. That', 'The print has the figure 1 before the title.'),
    'tn304': ('observed,', 'The print keeps the comma.'),
    'tn329': ('Signification', 'The print has no comma.'),
    'tn354': ('Observer.', '1742 leaves out "so that Virtue is not properly taught". Garrett\'s reading gives the words of his 1728 text.'),
    'tn387': ('yet', '1742 leaves out "do", not "yet": "yet remove these Obstacles".'),
    'tn411': ('Pattern;', 'The print has a semicolon.'),
    'add04': ('* See Marcus Antoninus, Lib. III. c. 11. and often elsewhere.', 'The print has "c. 11." in figures.'),
    'add06': ('* This is what Aristotle so often asserts that the Προαιρετὸν or βουλευτὸν is not the End, but the Means.',
              'The print has a capital Π and "βουλευτὸν" for Garrett\'s "βουλεντὸν".'),
    'add07': ('† The common Definition Vinculum Juris quo necessitate aastringimur alicujus rei praestandae, is wholly metaphorical, and can settle no Debate precisely.',
              'The print has "quo" for Garrett\'s "que", and no comma after "Definition".'),
    'add11': ('* See Treat. 2. Sect. 3. Art. 11. last Paragraph.',
              'The print has "Art. 11." in figures. The second sentence of Garrett\'s note is a footnote of its own on p. 318 (item add11.2).'),
}
# check sentences of their own
CHK = {'tn044': 'Checked against 1742: the print has Garrett\'s reading and then "The": "4. The fourth Class", as 1728.'}
# remarks on Garrett's notes that the print confirms
NOTE = {
    'tn017': '"are" stands after "Natural" in 1742 (tn018).',
    'tn080': 'The print has "the other two only shew that having the Desire of the Happiness of others" (tn079).',
    'tn095': 'The print has "their present or future Existence; so that we expect or judge" (tn094).',
    'tn135': 'The print has "Good present, raises joyful Love" (tn136).',
    'tn208': '1742 also leaves out the words after it, "as they are commonly practiced among us;" (item ng06).',
    'tn248': 'The print spells "Conveniencies".',
    'tn281': '1742 also drops "(i.e. strong Affection)". The paragraph Garrett gives stands in 1742 after the end of this paragraph ("without Desire or Affection.", p. 219), and is marked there.',
    'tn303': '1742 also drops the comma after "sweet". The paragraph Garrett gives stands in 1742 two paragraphs later, after "in Conformity to Reason." (IV.1.37, p. 240), and is marked there (item tn303.2).',
    'tn367': 'Claude Opus saw the added sentences to "But the Soul may be" on its crop; the rest was not read on the page.',
    'add03': 'The note has no printed mark in either copy. The * stands in the text after "itself."',
    'add10': 'The mark is †.',
    'tn345': 'Garrett\'s text of 1728 has the same comma ("the contrary Truth,” Mr. Woolaston’s"), so his lemma is not found and the item is not placed.',
    'tn066': 'The title stands beside the paragraph, as in 1728.',
    'tn324': 'The margins of pp. 256 and 257 have no title beside the paragraph.',
    'tn330': 'No full stop is visible after "Hearers".',
    'tn340': 'It stands beside the paragraph after the one with "The Significancy of some Actions." (tn339).',
    'tn377': '1742 prints "Merit, what." beside IV.5.2, as 1728, and adds this title on p. 297.',
}
# the changes Garrett does not record: (id, unit, part, the words before, the 1728 words, the 1742 words, type, the place read, remark).
# 1728 words None: an addition; the 1742 words None: dropped. A unit's whole text: the words before None.
NEW = [
    ('ng01', 'Pref.17', 't', None, None, None, 'dropped in 1742', 'x01', 'The next paragraph is dropped too (ng02): p. xx goes from "of such Distinction in the World." to "In the References".'),
    ('ng02', 'Pref.18', 't', None, None, None, 'dropped in 1742', 'x01', 'The paragraph before is dropped too (ng01).'),
    ('ng03', 'III.1.1', 'n1', 'It is not easy to divide ', 'definitely', 'distinctly', 'changed in 1742', 'c005', ''),
    ('ng04', 'III.2.2', 'n0', 'presenting farther ', 'notion', 'notions', 'changed in 1742', 'c011', ''),
    ('ng05', 'III.4.5', 't', 'tenus, si non datur ultra. ', '—Hor. Ep. 13.', None, 'dropped in 1742', 'c029', '1742 then begins a new paragraph, "3. FOR we may observe".'),
    ('ng06', 'III.5.8', 't', 'in defence of Duels, ', 'as they are commonly practiced among us;', None, 'dropped in 1742', 'tn208', '1742: "our Duels, when Men from a sudden Anger".'),
    ('ng07', 'III.5.10', 't', 'nor are we ever dissatisfied with ', 'the Fancy', 'it', 'changed in 1742', 'c036', ''),
    ('ng08', 'III.6.2', 't', 'Laudaturque Domus, longos ', 'qua', 'quae', 'changed in 1742', 'c042', 'The ae is a ligature.'),
    ('ng09', 'III.6.4', 't', 'lead to Good, infinite in ', 'Duration. Nor', 'Duration, Not', 'punctuation in 1742', 'c045', '"Not" is a misprint of 1742 for "Nor".'),
    ('ng10', 'IV.6.2', 't', 'want of Love toward our ', 'Fellow-Creature', 'Fellow-Creatures', 'changed in 1742', 'c077', ''),
]
# the margin titles that 1742 changes or adds and Garrett does not record: (id, unit, 1742 title, 1728 title, page, round-3 key, remark)
NEW_TITLES = [
    ('ng11', 'III.2.1', 'Other Affections, wherein different from Sensation.', '', '28', 'g01', '1742 prints "Proper Affections are Desire and Aversion." beside the paragraph before (p. 27), and adds this title.'),
    ('ng12', 'III.2.3', 'Natural Good and Evil.', '', '35', 'g02', 'The "d" of "and" is broken in copy B. 1742 prints "Definitions." beside the paragraph before, as 1728.'),
    ('ng13', 'III.5.6', 'Causes of Mistakes.', 'Causes of Mistake.', '143', 'g05', '1742 prints the first part of the 1728 title, "Moral Evil compared with other Evils, appears greater.", as a title of its own higher up the margin.'),
]
# the title page of 1742 (round 1 reading, checked by Claude Opus; both copies agree)
TITLE_PAGE = 'x02'
# the second footnote that Garrett joins to add11 (round 3, both copies, p. 318)
FOOT_PAGE = {'add11': '311'}   # the alignment of Garrett's note finds its second sentence, on p. 318
# notes whose 1742 words stand partly elsewhere, so that the alignment of the part goes astray: the page Claude Opus names (c055, c067)
ITEM_PAGE = {'tn281': '218', 'tn303': '237'}
ADD11B = ('add11.2', '318', '* In many Questions of this Nature we must have recourse with Aristotle to a Sense, which is the last Judge in particular Cases.')


def roman_page(k, lf):
    r = lf + 1 if k == 'A' else lf - 3
    return ROMANS[r - 1] if 3 <= r <= 20 else None


def page_of_leaf(Ws, k, lf):
    if lf in Ws[k].pn: return Ws[k].pn[lf]
    if (k, lf) in (('A', 24), ('B', 28)): return '1'
    return roman_page(k, lf)


def a_leaf(Ws, page):
    """The leaf of copy A that holds a page of 1742."""
    if page == 'title page': return 0
    if page in ROMANS: return ROMANS.index(page)
    inv = {v: k for k, v in Ws['A'].pn.items()}
    if page in inv: return inv[page]
    if page.isdigit():   # a page the film's page numbers lack (pp. 1 and 339): the leaf after the page before, or before the page after
        if str(int(page) - 1) in inv: return inv[str(int(page) - 1)] + 1
        if str(int(page) + 1) in inv: return inv[str(int(page) + 1)] - 1
    return None


def page_at(PA, Ws, unit, part, off):
    """The 1742 page that holds the 1728 words at an offset of a part: the nearest word of the part that a copy's OCR aligns."""
    if (unit, part) not in PA: return None
    T, toks, al, text = PA[(unit, part)]
    ks = [i for i, t in enumerate(toks) if t[1] == 'b' or part.startswith('add')] or list(range(len(toks)))   # a part that is all Garrett's reading
    if not ks: return None
    i0 = next((i for i in ks if toks[i][2] >= off), ks[-1])
    for k in ('A', 'B'):
        a = al.get(k)
        if not a or not a[3]: continue
        cand = [i for i in a[3] if toks[i][1] == 'b'] or list(a[3])   # a 1728 word, not a word of Garrett's reading (which 1742 may print elsewhere)
        i = min(cand, key=lambda i: abs(i - i0))
        pg = page_of_leaf(Ws, k, Ws[k].toks[a[3][i]][1])
        if pg: return pg
    return None


def find_span(text, before, words):
    """(a, b) of the words after the words before, spaces aside; the pair must occur once."""
    sp = lambda s: r'\s+'.join(re.escape(x) for x in s.split())
    ms = list(re.finditer(sp(before) + r'\s*(' + sp(words) + ')', text))
    assert len(ms) == 1, (before, words, len(ms))
    return ms[0].start(1), ms[0].end(1)


def ocr_confirm(text, Ws, V):
    """A passage that no reader saw whole, against the OCR of both copies, as the footnotes are (item_check): (confirmed, why)."""
    T = [t[0] for t in mc.tokens(text)]
    wr = {}
    for k, Wk in Ws.items():
        a = mc.align(T, Wk)
        if a and a[3]:
            js = sorted(a[3].values()); wr[k] = Wk.words[js[0]:js[-1] + 1]
    if len(wr) < 2: return False, 'not found in both copies'
    return item_check(T, Ws, wr, V, False)


def kind_of(lemma, reading):
    if not reading: return 'dropped in 1742'
    if mc.letters(lemma) == mc.letters(reading): return 'punctuation in 1742'
    tl, tr = [t[0] for t in mc.tokens(lemma)], [t[0] for t in mc.tokens(reading)]
    if tl and len(tr) > len(tl) and subseq(tl, tr): return 'added in 1742'
    return 'changed in 1742'


def how(by):
    o, s, k = 'ocr' in by, 'sonnet' in by, 'opus' in by
    if o and not s: return 'Both OCRs of the print read these words.'
    if o and s and not k: return 'Both OCRs of the print read these words, and Claude Sonnet read them on the page.'
    if o and k: return 'Both OCRs of the print read these words; Claude Sonnet read them on the page and Claude Opus checked them.'
    if s and k: return 'Read on the page by Claude Sonnet and checked by Claude Opus.'
    if k: return 'Read on the page by Claude Opus.'
    return 'Read on the page by Claude Sonnet.'


def by_label(by):
    xs = [x for x, y in (('both OCRs', 'ocr'), ('Claude Sonnet', 'sonnet'), ('Claude Opus', 'opus')) if y in by]
    return ', '.join(xs[:-1]) + ' and ' + xs[-1] if len(xs) > 1 else xs[0]


def cmd_write():
    D0 = json.load(open(DATA, encoding='utf-8'))
    assert 'vars1742' not in D0, 'data.json already carries the layer: build it again with tools/transcription/pas_data.py first'
    G, status, cands, Ws, X, PA, V, covered, NG, TG = collate()
    U = {u['id']: u for u in X.units}; order = {u['id']: i for i, u in enumerate(X.units)}
    Pl = {p['key']: p for p in json.load(open(os.path.join(R, 'places.json'), encoding='utf-8'))}
    R1 = readings(1)
    _, _, G1, J = cmd_judge()
    R2c = {}
    for f in sorted(glob.glob(os.path.join(R2, 'out', 'k*.json'))):
        for c in json.load(open(f, encoding='utf-8'))['checks']: R2c[c['key']] = c
    R3c = {}
    for f in sorted(glob.glob(os.path.join(R3, 'out', '*.json'))):
        for c in json.load(open(f, encoding='utf-8'))['checks']: R3c[c['key']] = c
    GV = {v['id']: v for v in D0['vars']}
    margin_keys = {'tn066', 'tn302', 'tn324', 'tn330', 'tn339', 'tn340', 'tn377'}
    T3 = {'tn043', 'add03', 'add06', 'add11'}
    items = []; C = collections.Counter(); tail = []

    def link(it, page):
        lf = a_leaf(Ws, page)
        assert lf is not None, (it['id'], page)
        it['otherPages'] = '1742, %s' % ('title page' if page == 'title page' else 'p. ' + page)
        it['otherLink'] = ALINK % lf

    def ptext(unit, part): return part_text(U[unit], part)

    for g in G:
        gid = g['id']; st = status.get(gid, {}); v = dict(GV[gid])
        if gid in BRACKETS:
            assert BRACKETS[gid][0] in v['content'] and BRACKETS[gid][0] in g['reading']
            v['content'] = v['content'].replace(*BRACKETS[gid]); g = dict(g, reading=g['reading'].replace(*BRACKETS[gid]))
        it = {'id': gid, 'unit': g['unit'], 'type': '', 'content': v['content'], 'placed': False}
        by = set()
        if st.get('ok'): by.add('ocr')
        if gid in Pl: by.add('sonnet')
        if gid in R2c or gid in T3 or gid in margin_keys: by.add('opus')
        if gid in margin_keys: by.add('sonnet')
        verdict = J.get(gid, ('', ''))[0] if gid in Pl else 'ocr'
        assert st.get('ok') or gid in Pl, gid
        r2 = R2c.get(gid, {}).get('verdict')
        result = 'as Garrett'; note = NOTE.get(gid, ''); why = ''
        reading = g['reading']
        # where the marks go
        at = [list(x) for x in g['at']]
        if gid in MOVE:
            part, before, words, why = MOVE[gid]
            a, b = find_span(ptext(g['unit'], part), before, words); at = [[part, a, b]]; result = 'moved'
        if gid in PLACE:
            part, before, words, reading = PLACE[gid]
            a, b = find_span(ptext(g['unit'], part), before, words); at = [[part, a, b]]
        if gid in MARGIN_OF:
            it['unit'], why = MARGIN_OF[gid]; at = []; result = 'moved'
        # what the print has
        if gid in PRINT:
            pw, pwhy = PRINT[gid]
            if gid == 'tn044': pw = reading + ' The'
            result = 'corrected'; reading = pw; note = pwhy
        elif verdict not in ('agrees', 'ocr') or r2 in ('corrected', 'unsure'):
            assert gid in MOVE or gid in NOTE or gid in MARGIN_OF or gid in PLACE or gid in TITLES or g['kind'] in ('footnote', 'remark') or gid in {
                'tn012', 'tn026', 'tn033', 'tn071', 'tn133', 'tn136', 'tn209', 'tn210', 'tn226', 'tn301', 'tn355', 'tn397', 'tn097', 'tn102', 'tn155', 'tn138'}, (gid, verdict, r2)
        if gid in TITLES:
            unit, title, page, k3 = TITLES[gid]
            assert R3c[k3]['verdict'] in ('right', 'corrected', 'absent'), k3
            it['unit'] = unit; at = []; reading = title
        # the type, the 1742 words, the marks
        if gid in TITLES: it['type'] = 'margin title dropped in 1742' if not reading else 'margin title in 1742'
        elif g['kind'] == 'footnote': it['type'] = 'note added in 1742'
        elif gid == 'tn102': it['type'] = 'paragraph in 1742'
        elif gid == 'tn155': it['type'] = 'heading in 1742'
        elif g['kind'] == 'omit': it['type'] = 'dropped in 1742'; reading = ''
        else:
            lemma = ' '.join(ptext(it['unit'], p)[a:b] for p, a, b in at) if at else g['lemma']
            if gid in ('tn281', 'tn303'): reading = reading.split(PARA)[0]
            same = lemma.split() == reading.split()
            it['type'] = 'no change in 1742' if result == 'corrected' and same else kind_of(lemma, reading)
        if g['kind'] == 'footnote':
            otherp = reading if gid in PRINT else g['reading']
        elif gid == 'tn155': otherp = norm(R1[gid]['reads'])
        elif gid == 'tn102': otherp = ''
        else: otherp = reading
        if it['type'] == 'no change in 1742': at = []   # the print has the 1728 words: nothing to mark in the text
        if at:
            it['placed'] = True; it['at'] = at
            if reading and g['kind'] != 'footnote' and gid not in ('tn102', 'tn155'):
                p_, a_, b_ = at[-1]
                it['otherReadings'] = [[p_, b_, ' ' + reading]]
        if gid == 'tn281':   # the paragraph 1742 adds after the end of this paragraph
            par = g['reading'].split(PARA)[1]; ok, w = ocr_confirm(par, Ws, V)
            n = len(ptext(g['unit'], 't')); it['otherReadings'].append(['t', n, ' ' + par]); otherp = reading + ' … ' + par
            note += ' ' + ('Both OCRs of the print read its words.' if ok else OCR_LOOKED[gid])
            C['paragraph ocr ' + str(ok)] += 1
        if gid == 'tn303':
            par = g['reading'].split(PARA)[1]; ok, w = ocr_confirm(par, Ws, V)
            n = len(ptext('IV.1.37', 't'))
            tail.append({'id': 'tn303.2', 'unit': 'IV.1.37', 'type': 'paragraph added in 1742',
                         'content': 'Garrett, textual note to "sweet" in IV.1.35 (item tn303): a paragraph that follows in the third edition. Checked against 1742: the paragraph stands here, after "in Conformity to Reason." '
                                    + ('Both OCRs of the print read its words.' if ok else OCR_LOOKED[gid]) + ' Hutcheson\'s words in brackets ("when strait Lines intersect each other, the vertical Angles are equal;"), which Garrett prints, are restored.',
                         'placed': True, 'otherReadings': [['t', n, ' ' + par]], 'otherPassage': par, 'checkedBy': 'both OCRs', 'checkResult': 'moved',
                         '_page': page_at(PA, Ws, 'IV.1.37', 't', n)})
            C['paragraph ocr ' + str(ok)] += 1
        if gid == 'tn367':
            add = reading.split('Affections? ', 1)[1]; ok, w = ocr_confirm(add, Ws, V)
            note = 'Claude Opus saw the added sentences to "But the Soul may be" on its crop. ' + ('Both OCRs of the print read the rest.' if ok else OCR_LOOKED[gid])
            C['tn367 ocr ' + str(ok)] += 1
        if otherp: it['otherPassage'] = otherp
        # the check sentence
        if gid in CHK: chk = CHK[gid] + ' ' + how(by)
        elif result == 'corrected':
            chk = 'Checked against 1742: the print has "%s"%s %s %s' % (reading, '' if reading[-1:] in '.?!' else '.', note, how(by)) if it['type'] != 'no change in 1742' else \
                  'Checked against 1742: the print has "%s", as 1728, so the item is not marked in the text. %s %s' % (reading, note, how(by))
        elif result == 'moved':
            chk = 'Checked against 1742: the print has Garrett\'s reading. The marks are moved to the words his note means: %s. %s %s' % (why, note, how(by))
        else:
            chk = 'Checked against 1742: the print has Garrett\'s reading. %s %s' % (note, how(by))
        if gid in TITLES and not reading: chk = 'Checked against 1742: the title is not printed. %s %s' % (note, how(by))
        it['content'] = v['content'] + (' ' if v['content'][-1:] in '.?!)]”' else '. ') + re.sub(r'\s+', ' ', chk).strip()
        it['checkedBy'] = by_label(by); it['checkResult'] = result
        # the page
        if gid in TITLES: page = TITLES[gid][2]
        elif gid in FOOT_PAGE: page = FOOT_PAGE[gid]
        elif gid in ITEM_PAGE: page = ITEM_PAGE[gid]
        elif g['kind'] == 'footnote': page = page_at(PA, Ws, g['unit'], gid, 0)
        elif gid == 'tn155': page = page_at(PA, Ws, 'III.4.1', 't', 0)
        elif gid == 'tn102': page = page_at(PA, Ws, g['unit'], 't', ptext(g['unit'], 't').find('The same'))
        elif at: page = page_at(PA, Ws, it['unit'], at[0][0], at[0][1])
        else: page = None
        if not page and Pl.get(gid, {}).get('leaf'):   # a note the OCR did not align: the leaf of the place read
            (k, lf), = Pl[gid]['leaf'].items(); page = page_of_leaf(Ws, k, lf)
        assert page, gid
        link(it, page)
        C[(result, it['type'])] += 1
        items.append(it)
    # the second footnote of add11
    gid, page, txt = ADD11B
    def ends(u):
        pg = page_at(PA, Ws, u['id'], 't', len(u['text'])) if (u['id'], 't') in PA else None
        return int(pg) if pg and pg.isdigit() else 0
    u318 = next(u['id'] for u in X.units if ends(u) >= int(page))   # the unit whose text runs onto p. 318
    it = {'id': gid, 'unit': u318, 'type': 'note added in 1742', 'placed': False,
          'content': 'Garrett prints this footnote as the second sentence of the note on p. 311 (item add11). Checked against 1742: it is a footnote of its own, with its own *, on p. 318 of both copies. Read on the page by Claude Opus.',
          'otherPassage': txt, 'checkedBy': 'Claude Opus', 'checkResult': 'not in Garrett'}
    link(it, page); items.append(it)
    for t in tail:
        link(t, t.pop('_page')); items.append(t)
    # the changes Garrett does not record
    for nid, unit, part, before, w28, w42, typ, key, rem in NEW:
        text = ptext(unit, part)
        if before is None: a, b = 0, len(text)
        else: a, b = find_span(text, before, w28)
        if key in Pl and key != 'x01':
            assert J[key][0] in ('change', 'edge', 'unsure', 'differs'), (key, J[key])
            assert key not in R2c or R2c[key]['verdict'] in ('right', 'corrected'), key
        by = {'sonnet'} | ({'opus'} if key in R2c else set())
        it = {'id': nid, 'unit': unit, 'type': typ, 'placed': True, 'at': [[part, a, b]]}
        if before is None: it['content'] = '1742 omits this paragraph. Not in Garrett\'s notes. %s %s' % (rem, how(by))
        elif w42 is None: it['content'] = '1742 omits "%s"%s Not in Garrett\'s notes. %s %s' % (w28, '' if w28.endswith('.') else '.', rem, how(by))
        else: it['content'] = '1742 has "%s" for "%s". Not in Garrett\'s notes. %s %s' % (w42, w28, rem, how(by))
        it['content'] = re.sub(r'\s+', ' ', it['content']).strip()
        if w42: it['otherPassage'] = w42; it['otherReadings'] = [[part, b, ' ' + w42]]
        it['checkedBy'] = by_label(by); it['checkResult'] = 'not in Garrett'
        link(it, 'xx' if key == 'x01' else page_at(PA, Ws, unit, part, a))
        C[('new', typ)] += 1; items.append(it)
    for nid, unit, t42, t28, page, k3, rem in NEW_TITLES:
        assert R3c[k3]['verdict'] in ('right', 'corrected', 'unsure'), k3
        it = {'id': nid, 'unit': unit, 'type': 'margin title in 1742', 'placed': False, 'otherPassage': t42,
              'content': re.sub(r'\s+', ' ', ('Marginal title: 1742 adds "%s" ' % t42 if not t28 else 'Marginal title: 1742 has "%s" for "%s" ' % (t42, t28)) +
                                'Not in Garrett\'s notes. %s Read on the page by Claude Sonnet and checked by Claude Opus.' % rem).strip(),
              'checkedBy': 'Claude Sonnet and Claude Opus', 'checkResult': 'not in Garrett'}
        link(it, page); C[('new', 'margin title')] += 1; items.append(it)
    tp = norm(R1[TITLE_PAGE]['reads'].replace(' / ', ' | '))
    it = {'id': 'ng14', 'unit': 'Tit', 'type': 'title page of 1742', 'placed': False, 'otherPassage': R1[TITLE_PAGE]['reads'],
          'content': 'The title page of 1742: "The THIRD EDITION, with ADDITIONS", a motto from Horace, and the imprint of A. Ward, J. and P. Knapton and others, London, MDCCXLII. '
                     'It drops "By the Author of the Inquiry into the Original of our Ideas of Beauty and Virtue". Both copies agree. Read on the page by Claude Sonnet and checked by Claude Opus.',
          'checkedBy': 'Claude Sonnet and Claude Opus', 'checkResult': 'not in Garrett'}
    assert R2c[TITLE_PAGE]['verdict'] == 'right'
    link(it, 'title page'); items.append(it)
    # the order of the book: unit, then the place of the first mark (unplaced items last)
    def key(it):
        pos = it['at'][0] if it.get('at') else it['otherReadings'][0] if it.get('otherReadings') else ['z', 10 ** 9]
        return (order[it['unit']], 0 if pos[0] == 't' else 1, pos[0], pos[1], it['id'])
    items.sort(key=key)
    ids = [it['id'] for it in items]; assert len(ids) == len(set(ids))
    # no two items mark the same letters
    occ = collections.defaultdict(dict)
    for it in items:
        for p, a, b in it.get('at', []):
            for q in range(a, b):
                assert q not in occ[(it['unit'], p)], (it['id'], occ[(it['unit'], p)][q]); occ[(it['unit'], p)][q] = it['id']
    D = mc.mark_data(DATA, items, TITLE, PB)
    D['vars1742'] = items
    with open(DATA, 'w', encoding='utf-8') as f: json.dump(D, f, ensure_ascii=False, indent=1)
    print('items', len(items), 'Garrett', sum(1 for i in items if i['checkResult'] != 'not in Garrett'), 'new', sum(1 for i in items if i['checkResult'] == 'not in Garrett'))
    print(collections.Counter(i['checkResult'] for i in items)); print(collections.Counter(i['checkedBy'] for i in items))
    print(collections.Counter(i['type'] for i in items))
    for k, n in sorted(C.items(), key=str): print(n, k)
    print('add11.2 in', u318)


if __name__ == '__main__' and sys.argv[1:] == ['write']:
    cmd_write()

if __name__ == '__main__' and sys.argv[1:] == ['round3']:
    cmd_round3()

if __name__ == '__main__' and sys.argv[1:] == ['round2']:
    cmd_round2()

if __name__ == '__main__' and sys.argv[1:2] == ['judge']:
    P, R1, G1, out = cmd_judge()
    want = sys.argv[2:]
    for p in P:
        v, d = out[p['key']]
        if (not want and v not in ('agrees', 'special')) or v in want or p['key'] in want:
            print(p['key'], p['kind'], v, d, '\n    1728:', p.get('before'), '[', p.get('words', '')[:150], ']', p.get('after'),
                  '\n    G:', G1[p['key']]['reading'][:150] if p['key'] in G1 else '', '\n    R:', R1[p['key']]['reads'][:300], '|', R1[p['key']].get('note'))

if __name__ == '__main__' and sys.argv[1:] == ['cands']:
    cmd_cands()

if __name__ == '__main__' and sys.argv[1:] == ['stats']:
    G, status, cands, Ws, X, parts_al, V, covered, NG, TG = collate()
    S = collections.Counter()
    for g in G:
        st = status.get(g['id'])
        if not st: S[(g['kind'], 'no status', g['placed'])] += 1; continue
        S[(g['kind'], 'punct' if g.get('punct') else 'division' if g.get('division') else 'words', 'confirmed' if st['ok'] else st['why'])] += 1
    for k, v in sorted(S.items(), key=lambda x: -x[1]): print(v, k)
    C = collections.Counter(c['class'] for c in cands); print(C)
    json.dump({'status': status, 'cands': cands}, open(os.path.join(R, 'stats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
