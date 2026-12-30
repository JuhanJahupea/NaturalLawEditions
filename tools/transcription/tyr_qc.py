# tyr_qc.py <work dir>: collate the base text of tyrrell-patriarcha-1681 (the EEBO-TCP keyed text A64092, as tyr_data.py builds it:
# <work>/plain_raw.json) with the two check witnesses: the Online Library of Liberty XML (title 2168, <work>/oll/Tyrrell_1453.xml, a
# transcription of the same print) and the djvu OCR of the archive.org scan of the EEBO film (<work>/ia/T81_djvu.xml).
# Word by word (difflib, per division; the side-notes one by one, in order). Words are compared folded: lower case, long s as s.
# Each place where the TCP text and the OLL text differ, or where the TCP text has a gap, is looked up in the OCR of its leaf (the
# words around it located by their sequence) and given a class:
#   gap-auto     a TCP gap; the OLL reading and the OCR agree (the OCR word equals the OLL word, long s and f folded): filled from
#                the OLL text.
#   gap-read     a TCP gap otherwise (the Greek, which the TCP never keys and the OLL keys badly, always): read on the page image.
#   sf-auto      the TCP word differs from the OLL word only by f for s or s for f, the TCP form occurs nowhere else in the TCP text
#                and the OLL form does: a long s keyed as f (or f as long s); corrected to the OLL form.
#   read         the OCR agrees with the OLL text against the TCP text: read on the page image.
#   tcp          the OCR agrees with the TCP text; or the difference is one of spacing, of the OLL text's marks of illegible letters,
#                of a capital V the print sets for U (the swash italic V, leaf 73), or words the OLL text leaves out: the TCP text stands.
# The rest (the TCP and OLL texts differ and the OCR confirms neither) is read on the page image too.
# Writes <work>/qc/collation.json (every place with its class), <work>/qc/pages.json (the check of the page breaks: TCP against the
# OLL and the OCR of the leaf) and prints the counts.
import collections, difflib, html, json, os, re, sys, unicodedata

W = sys.argv[1]
P = json.load(open(os.path.join(W, 'plain_raw.json'), encoding='utf-8'))
OUT = os.path.join(W, 'qc'); os.makedirs(OUT, exist_ok=True)
GAPMARK = '\u25ca'; OLLGAP = '\u00a4'
WORDRX = re.compile(r"[0-9A-Za-z\u00c0-\u024f\u0370-\u03ff\u1f00-\u1fff\u0300-\u036f" + GAPMARK + OLLGAP + r"]+")


def fold(w):
    w = unicodedata.normalize('NFC', w).replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('Æ', 'Ae').replace('Œ', 'Oe')
    return w.lower()


def sf(w): return fold(w).replace('f', 's')


def words(t, base=0):
    return [(m.group(), m.start() + base, m.end() + base) for m in WORDRX.finditer(t)]


# ---------- the OLL text ----------
def oll():
    s = open(os.path.join(W, 'oll', 'Tyrrell_1453.xml'), encoding='utf-8').read()
    s = s[s.find('<document>'):].replace('&sinsideo;', 'σ')
    s = re.sub(r'\[Editor: illegible (?:character|word)\]', OLLGAP, s)
    s = re.sub(r'<gap[^>]*/>', OLLGAP, s)
    divs = [('Fr', 'lf1453_div_001'), ('Tit', '<titlepage'), ('Pref', 'lf1453_div_002'), ('C1', 'lf1453_div_004'),
            ('C2', 'lf1453_div_005'), ('C3', 'lf1453_div_006'), ('C4', 'lf1453_div_007'), ('Err', 'lf1453_div_008'),
            ('Add', 'lf1453_div_009')]
    pos = [(k, s.rfind('<', 0, s.find(m) + 1)) for k, m in divs] + [('end', len(s))]
    out = {}; notes = []; k_pb = [0]
    # page breaks numbered in document order
    pbpos = [m.start() for m in re.finditer(r'<pb\b', s)]
    for (key, a), (_, b) in zip(pos, pos[1:]):
        x = s[a:b]
        x = re.sub(r'<head\b.*?</head>|<label\b.*?</label>', ' ', x, flags=re.S)
        def note(m):
            notes.append((key, html.unescape(re.sub(r'<[^>]+>', ' ', m.group(1))))); return ' '
        x = re.sub(r'<note\b[^>]*>(.*?)</note>', note, x, flags=re.S)
        n0 = sum(1 for p in pbpos if p < a)
        cnt = [n0]
        def pb(m):
            r = ' \x00%d\x00 ' % cnt[0]; cnt[0] += 1; return r
        x = re.sub(r'<pb\b[^>]*/>', pb, x)
        x = html.unescape(re.sub(r'<[^>]+>', ' ', x))
        out[key] = x
    return out, notes


def strip_pb(x):
    pbs = []; t = ''
    for tk in re.split(r'(\x00\d+\x00)', x):
        if tk.startswith('\x00'): pbs.append((len(t), int(tk.strip('\x00'))))
        else: t += tk
    return t, pbs


O, ON = oll()

# ---------- the OCR ----------
def ocr():
    s = open(os.path.join(W, 'ia', 'T81_djvu.xml'), encoding='utf-8', errors='replace').read()
    leaves = []
    for o in re.findall(r'<OBJECT.*?</OBJECT>', s, re.S):
        wd = re.search(r'width="(\d+)"', o); wd = int(wd.group(1)) if wd else 0
        lines = []
        for l in re.findall(r'<LINE>(.*?)</LINE>', o, re.S):
            ws = [(html.unescape(w), tuple(int(c) for c in co.split(','))) for co, w in re.findall(r'<WORD coords="([^"]+)"[^>]*>([^<]*)</WORD>', l)]
            if ws: lines.append(ws)
        leaves.append({'width': wd, 'lines': lines})
    return leaves


L = ocr()


def leaf_words(lf):
    out = []
    if lf < 0 or lf >= len(L): return out
    for li, ln in enumerate(L[lf]['lines']):
        for w, co in ln:
            for m in WORDRX.finditer(w): out.append((sf(m.group()), li, co, w))
    return out


# ---------- the TCP text, by division ----------
U = P['units']
bydiv = collections.OrderedDict()
for u in U: bydiv.setdefault(u['id'].split('.')[0], []).append(u)
VOC_TCP = collections.Counter(fold(w) for u in U for t in [u['text']] + u['notes'] for w, a, b in words(t))
VOC_OLL = collections.Counter(fold(w) for x in list(O.values()) + [n for k, n in ON] for w, a, b in words(strip_pb(x)[0]))


def leaf_at(u, off):
    lf = u['first']
    for o, scan in u['pb']:
        if o <= off: lf = scan - 1
    return lf


def ocr_check(ctx_before, ctx_after, lf, cands):
    """Locate the place in the OCR of leaf lf (and its neighbours) by the words around it; return the OCR words found between the
    context words, or None."""
    best = None
    for l2 in (lf, lf - 1, lf + 1):
        ow = leaf_words(l2)
        if not ow: continue
        seq = [x[0] for x in ow]
        b = [sf(w) for w in ctx_before][-4:]; a = [sf(w) for w in ctx_after][:4]
        # find positions where at least 2 of the last before-words match in order, then the after-words within 6 words
        for i in range(len(seq)):
            score_b = sum(1 for j, w in enumerate(reversed(b)) if i - 1 - j >= 0 and seq[i - 1 - j] == w)
            if score_b < min(2, len(b)): continue
            for k in range(i, min(i + 7, len(seq))):
                score_a = sum(1 for j, w in enumerate(a) if k + j < len(seq) and seq[k + j] == w)
                if score_a >= min(2, len(a)):
                    sc = score_b + score_a - abs((k - i) - 1) * 0.1
                    if best is None or sc > best[0]: best = (sc, l2, i, k, ow)
                    break
    if best is None: return None
    sc, l2, i, k, ow = best
    mid = ow[i:k]
    return {'leaf': l2, 'words': [x[3] for x in mid], 'fold': ' '.join(x[0] for x in mid), 'lines': sorted({x[1] for x in ow[max(0, i - 1):k + 1]}),
            'box': [min(x[2][0] for x in ow[max(0, i - 2):k + 2]), min(x[2][3] for x in ow[max(0, i - 2):k + 2]),
                    max(x[2][2] for x in ow[max(0, i - 2):k + 2]), max(x[2][1] for x in ow[max(0, i - 2):k + 2])], 'score': sc}


places = []; pbcheck = []
GEXT = {g['id']: g for g in P['gaps']}


def gapfill(tws, ows, ol, c_f, u, part, unit_note):
    """The OLL reading of the gaps in a place: the OLL words must fit the TCP letters around each gap (a letter gap: one letter,
    or one or more; a word gap: one or more words); the spaces the TCP file sets next to a letter gap may be absent. Returns the
    class and, per gap, its reading and whether the space after (before) it goes."""
    gl = u['gaps'] if part == 't' else u['noteGaps'][unit_note]
    a, b = tws[0][2], tws[-1][3]
    ids = [g for g, o in gl if a <= o < b]
    if not ids or not ol or OLLGAP in ol or re.search(r'[\u0370-\u03ff\u1f00-\u1fff]', ol): return 'gap-read', None
    if any(GEXT[g]['reason'] == 'foreign' for g in ids): return 'gap-read', None
    t = u['text'] if part == 't' else u['notes'][unit_note]
    seg = t[a:b]; rx = ''; k = 0; pos = a
    for ch_i, ch in enumerate(seg):
        if ch == GAPMARK:
            ext = GEXT[ids[k]]['extent']; k += 1
            rx += {'1 letter': '(.)', '1+ letters': '(.+?)'}.get(ext, '(\\S+(?: \\S+)*?)')
        elif ch == ' ':
            near = (ch_i > 0 and seg[ch_i - 1] == GAPMARK) or (ch_i + 1 < len(seg) and seg[ch_i + 1] == GAPMARK)
            rx += '( ?)' if near else ' '
        else: rx += re.escape(ch)
    if k != len(ids): return 'gap-read', None
    words_ol = ' '.join(x[0] for x in ows)
    m = re.fullmatch(rx, words_ol, re.I)
    if not m: return 'gap-read', None
    fill = []; gi = 0; groups = list(m.groups()); gs = iter(groups)
    # rebuild: walk the pattern again to pair groups with gaps and spaces
    out = []; k = 0
    for ch_i, ch in enumerate(seg):
        if ch == GAPMARK: out.append(('gap', ids[k], next(gs))); k += 1
        elif ch == ' ':
            near = (ch_i > 0 and seg[ch_i - 1] == GAPMARK) or (ch_i + 1 < len(seg) and seg[ch_i + 1] == GAPMARK)
            if near: out.append(('sp', next(gs)))
    for i, x in enumerate(out):
        if x[0] != 'gap': continue
        nxt = out[i + 1] if i + 1 < len(out) and out[i + 1][0] == 'sp' else None
        prv = out[i - 1] if i > 0 and out[i - 1][0] == 'sp' else None
        fill.append({'gap': x[1], 'text': x[2], 'joinNext': bool(nxt and nxt[1] == ''), 'joinPrev': bool(prv and prv[1] == '')})
    exts = {GEXT[g]['extent'] for g in ids}
    filled = sf(words_ol)
    known = all(VOC_TCP[fold(w)] >= 1 or VOC_OLL[fold(w)] >= 2 for w in words_ol.split())
    if c_f is not None and c_f == filled: return 'gap-auto', fill
    if exts <= {'1 letter', '1+ letters'} and known: return 'gap-auto', fill
    return 'gap-read', fill


def collate(key, units, oll_text, part='t', unit_note=None):
    # TCP words with their unit and offset
    tw = []
    for u in units:
        t = u['text'] if part == 't' else u['notes'][unit_note]
        for w, a, b in words(t): tw.append((w, u, a, b))
    ot, opbs = strip_pb(oll_text)
    ow = words(ot)
    A = [fold(x[0]) for x in tw]; B = [fold(x[0]) for x in ow]
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
    # map OLL char offsets to TCP word index (for the page breaks)
    if part == 't':
        omap = {}
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            for j in range(j1, j2): omap[j] = i1 + (j - j1 if tag == 'equal' else 0)
        for off, k in opbs:
            j = next((jj for jj, x in enumerate(ow) if x[1] >= off), len(ow))
            pbcheck.append({'div': key, 'oll_pb': k, 'tcp_word': omap.get(j), 'j': j})
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        tws = tw[i1:i2]; ows = ow[j1:j2]
        tt = ' '.join(x[0] for x in tws); ol = ' '.join(x[0] for x in ows)
        anchor = tw[i1] if i1 < len(tw) else tw[-1]
        u = anchor[1]
        t = u['text'] if part == 't' else u['notes'][unit_note]
        if tws: a, b = tws[0][2], tws[-1][3]
        else:
            a = b = (tw[i1 - 1][3] if i1 > 0 and tw[i1 - 1][1] is u else 0)
        before = [x[0] for x in tw[max(0, i1 - 5):i1]]; after = [x[0] for x in tw[i2:i2 + 5]]
        lf = leaf_at(u, a) if part == 't' else leaf_at(u, u['noteAt'][unit_note] if unit_note < len(u['noteAt']) else 0)
        oc = ocr_check(before, after, lf, (tt, ol))
        rec = {'unit': u['id'], 'part': part if part == 't' else 'n%d' % unit_note, 'at': [a, b], 'tcp': tt, 'oll': ol,
               'context': t[max(0, a - 80):a] + '[[' + t[a:b] + ']]' + t[b:b + 80], 'leaf': lf, 'ocr': oc}
        gap = GAPMARK in tt
        o_f = sf(ol); t_f = sf(tt); c_f = oc['fold'] if oc else None
        ocr_tcp = c_f is not None and c_f == t_f
        if gap:
            cl, fill = gapfill(tws, ows, ol, c_f, u, part, unit_note)
            if fill: rec['fill'] = fill
        elif all(a[0][:1] == 'V' and b[0][:1] == 'U' and a[0][1:] == b[0][1:] for a, b in zip(tws, ows)) and len(tws) == len(ows) \
                or tt.replace(' ', '') in ('V' + ol[1:],) and ol[:1] == 'U':
            cl = 'tcp'    # the print sets a swash italic V for U (leaf 73: "an Vsurper", "Vsurpation"); the OLL text has U
        elif len(ows) and len(tws) > len(ows) + 1 and all(x[0] in [y[0] for y in tws] for x in ows):
            cl = 'tcp'    # the OLL text leaves out words the TCP text has (the motto of the frontispiece and the like)
        elif len(tws) == 1 and len(ows) == 1 and fold(tws[0][0]) != fold(ows[0][0]) and sf(tws[0][0]) == sf(ows[0][0]):
            # f against long s: the OCR cannot tell them apart (it reads long s as f), so the image or the vocabulary decides
            if VOC_TCP[fold(tws[0][0])] == 1 and VOC_TCP[fold(ows[0][0])] >= 2: cl = 'sf-auto'
            else: cl = 'read'
        elif OLLGAP in ol or tt.replace(' ', '') == ol.replace(' ', '') and not (c_f is not None and c_f == o_f):
            cl = 'tcp'
        elif not tws or not ows:
            cl = 'read' if (c_f is not None and c_f == o_f) else 'tcp'
        elif ocr_tcp:
            cl = 'tcp'
        elif c_f is not None and c_f == o_f:
            cl = 'read'
        elif tt.lower() == ol.lower():
            cl = 'tcp'
        else:
            cl = 'read'   # the TCP and the OLL texts differ and the OCR, found or not, confirms neither: the image decides
        rec['class'] = cl
        places.append(rec)


for key, units in bydiv.items():
    if key not in O: continue
    collate(key, units, O[key])
# the side-notes, in order
tn = [(u, i) for u in U for i in range(len(u['notes']))]
assert len(tn) == len(ON), (len(tn), len(ON))
for (u, i), (k, otext) in zip(tn, ON):
    collate(u['id'].split('.')[0], [u], otext, part='n', unit_note=i)

# the page breaks: each TCP page against the OCR of its leaf (share of its first 30 words, folded, found on the leaf)
pages = []
for u in U:
    starts = [(0, u['first'] + 1)] + [(o, s) for o, s in u['pb']]
    for o, scan in starts:
        lf = scan - 1
        ws = [sf(w) for w, a, b in words(u['text'][o:o + 600]) if len(w) >= 5][:25]
        here = {x[0] for x in leaf_words(lf)}; prev = {x[0] for x in leaf_words(lf - 1)}; nxt = {x[0] for x in leaf_words(lf + 1)}
        sh = lambda S: round(sum(1 for w in ws if w in S) / len(ws), 2) if ws else None
        pages.append({'unit': u['id'], 'at': o, 'leaf': lf, 'here': sh(here), 'prev': sh(prev), 'next': sh(nxt)})
json.dump(pages, open(os.path.join(OUT, 'pages.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(places, open(os.path.join(OUT, 'collation.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
c = collections.Counter(p['class'] for p in places)
print('places', len(places), dict(c))
print('gaps in TCP', sum(1 for u in U for g in u['gaps']) + sum(len(x) for u in U for x in u['noteGaps']))
bad = [p for p in pages if p['here'] is not None and p['here'] < max(p['prev'] or 0, p['next'] or 0)]
print('pages', len(pages), 'where a neighbour leaf matches better', len(bad), bad[:5])
