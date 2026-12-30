# hob_qc.py: collate the base text of the Leviathan edition (EEBO-TCP A43998, the Head edition of 1651) with the check texts:
# the OLL XML of the Oxford reprint of 1909 (title 869) and the djvu OCR of two copies of the Head edition on archive.org (H1, the
# EEBO film of the Yale copy's edition; H2, the Smithsonian copy, which the page links open). Run with python3 -I.
# Usage: python3 -I tools/transcription/hob_qc.py
# Writes work/hobbes/qc/resolve.json (the changes hob_data.py makes to the TCP text by rule), readers.json (the places for the
# readers), report.json (counts and lists), pages.json (the leaf of each page of the base on H1 and H2).
#
# Each chapter (or front unit) of the TCP text is aligned word by word with the same stretch of the OLL text (tokens folded:
# case, long s, u/v, i/j, vv, ae ligatures). The differences fall into classes:
#  - by rule, from the OLL text (resolve.json):
#    gap      a TCP gap (illegible letters or words) where the OLL word fits the letters the keyers read: the OLL word.
#    greek    a TCP gap for Greek ("in non-Latin alphabet"): the OLL Greek, read again by the readers on the page images.
#    stop     a stop the keyers could not read (char:punc): the OLL stop.
#    hyphen   a word the keyers joined at a line-end hyphen where the OLL keeps the hyphen ("Common-wealth"): the hyphen.
#    lig      "ae", "oe" where the OLL has the ligature: the TCP text has no æ or œ; the print has them (p. 70, "præsumed").
#  - kept (TCP), counted: u/v, i/j and vv where the OLL text modernizes ("Iesus", "Vniverse", "VVord"); case where the OLL
#    differs (the capital after a decorated initial, "THe", "YOur", is the print's); a hyphen the TCP text has and the OLL
#    drops; the print's marks of abbreviation ("cōmon", "thē"), which the OLL expands.
#  - the contents (Cn) and the table of chapter 9 (I.9.3) are not collated here: the OLL has the table as a picture; both go to
#    the readers whole.
#  - other differences of words and stops: looked up in the OCR of both Head copies. Where the OCR of a copy reads with the OLL
#    against the TCP text, the place goes to the readers (readers.json); else the TCP text stands.
# Margin notes are aligned chapter by chapter and collated the same way.
import collections, difflib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hob_shared import *

OUT = os.path.join(W, 'qc'); os.makedirs(OUT, exist_ok=True)
U, TITLES, R0 = tcp_units()
O, _ = oll_units()
WORDCH = r"[\w’'\u25ca\u25c8\u0300-\u036f]"
TOKRE = re.compile(WORDCH + r"+|[^\s]")


def note_text(items):
    return re.sub(r'\s+', ' ', ''.join(c[1] for c in items if c[0] == 'c')).strip()


LASTPB = [None]


def unit_parts(u):
    """The parts of a TCP unit: ('t', text, eol flags, page index per char) and ('m<k>', note text, flags, page). The page
    carries over from the unit before (LASTPB): call in the order of the text."""
    out = []; t = []; eol = []; pgs = []; page = LASTPB; k = 0
    for x in u.items:
        if x[0] == 'pb': page[0] = x
        elif x[0] == 'c': t.append(x[1]); eol.append(bool(x[3])); pgs.append(page[0])
        elif x[0] == 'note':
            nt = ''.join(c[1] for c in x[1] if c[0] == 'c'); ne = [bool(c[3]) for c in x[1] if c[0] == 'c']
            out.append(('m%d' % k, nt, ne, [page[0]] * len(nt))); k += 1
    out.insert(0, ('t', ''.join(t), eol, pgs))
    return out


def unit_parts_plain(u):
    out = [''.join(x[1] for x in u.items if x[0] == 'c')]
    out += [note_text(x[1]) for x in u.items if x[0] == 'note']
    return out


# ---------- page index ----------
P = tcp_pages(U)
pidx = {}   # (page token, facs) -> index in P
for i, (tok, facs, ws) in enumerate(P): pidx.setdefault((tok, facs), i)
PL = {k: place_pages(k, P) for k in ('H1', 'H2')}


def interpolate(pl):
    """Leaves for the pages the matcher missed: between two placed pages with as many leaves as pages between them."""
    out = dict(pl); known = sorted(pl)
    for a, b in zip(known, known[1:]):
        if b - a > 1 and pl[b][0] - pl[a][0] == b - a:
            for i in range(a + 1, b): out[i] = (pl[a][0] + i - a, None)
    return out
PLI = {k: interpolate(v) for k, v in PL.items()}
json.dump({'pages': [{'i': i, 'page': P[i][0], 'facs': P[i][1],
                      **{k: (PLI[k][i][0] if i in PLI[k] else None) for k in PLI},
                      **{k + 'score': (round(PLI[k][i][1], 3) if i in PLI[k] and PLI[k][i][1] is not None else None) for k in PLI}}
                     for i in range(len(P))]}, open(os.path.join(OUT, 'pages.json'), 'w'), ensure_ascii=False, indent=0)
LV = {k: leaves(k) for k in ('H1', 'H2')}


def page_of(pbitem):
    if pbitem is None: return None
    return pidx.get((pbitem[1] or 'f' + (pbitem[2] or '').split(':')[-1], pbitem[2]))


# ---------- OCR lookup ----------
def ocr_words(key, pi):
    """Words of the leaves of page index pi and its neighbours: [(raw, folded)]."""
    out = []
    if pi is None: return out
    for j in (pi - 1, pi, pi + 1):
        lf = PLI[key].get(j)
        if lf is None: continue
        for ln in LV[key][lf[0]]:
            for w in ln:
                f = fold(w)
                if f: out.append((w, f))
    return out


def best(ws, ctx):
    """The window of ws (folded) that best matches the folded words ctx: (ratio, start, end)."""
    if not ws or not ctx: return (0, 0, 0)
    target = ' '.join(ctx); n = len(ctx); fw = [f for _, f in ws]
    anchors = set(ctx)
    bestr = (0, 0, 0)
    for s in range(0, len(fw)):
        if fw[s] not in anchors and (s + 1 >= len(fw) or fw[s + 1] not in anchors): continue
        for m in (n - 1, n, n + 1):
            e = min(len(fw), s + m)
            r = difflib.SequenceMatcher(None, target, ' '.join(fw[s:e]), autojunk=False).ratio()
            if r > bestr[0]: bestr = (r, s, e)
    return bestr


def ocr_verdict(pi, before, a, b, after):
    """Compare the TCP reading a and the OLL reading b (lists of tokens) with the OCR of each Head copy."""
    res = {}
    fa = [fold(x) for x in before + a + after if fold(x)]; fb = [fold(x) for x in before + b + after if fold(x)]
    for key in ('H1', 'H2'):
        ws = ocr_words(key, pi)
        ra = best(ws, fa); rb = best(ws, fb)
        win = ' '.join(w for w, _ in ws[min(ra[1], rb[1]):max(ra[2], rb[2])])
        res[key] = {'tcp': round(ra[0], 3), 'oll': round(rb[0], 3), 'ocr': win}
    return res


def token_verdict(pi, before, a, b, after):
    """Compare the TCP reading a and the OLL reading b (lists of tokens) with the OCR words at their place in each Head copy:
    the OCR words between the context before and after, found by a word alignment inside the best window."""
    res = {}
    fbef = [fold(x) for x in before if fold(x)][-5:]; faft = [fold(x) for x in after if fold(x)][:5]
    fa = [fold(x) for x in a if fold(x)]; fb = [fold(x) for x in b if fold(x)]
    for key in ('H1', 'H2'):
        ws = ocr_words(key, pi)
        ra = best(ws, fbef + fa + faft); rb = best(ws, fbef + fb + faft)
        s0 = max(0, min(ra[1], rb[1]) - 2); e0 = min(len(ws), max(ra[2], rb[2]) + 2)
        win = ws[s0:e0]; fw = [f for _, f in win]
        if max(ra[0], rb[0]) < 0.6: res[key] = {'ocr': None, 'tcp': 0, 'oll': 0}; continue
        sm = difflib.SequenceMatcher(None, fbef + fa + faft, fw, autojunk=False)
        # OCR words after the last matched word of the context before and before the first matched word of the context after
        lo, hi = 0, len(fw)
        for i, j, n in sm.get_matching_blocks():
            for k in range(n):
                if i + k < len(fbef): lo = max(lo, j + k + 1)
                if i + k >= len(fbef) + len(fa) and hi == len(fw): hi = j + k
        span = ''.join(fw[lo:hi]) if lo <= hi else ''
        ta = ''.join(fa); tb = ''.join(fb)
        sa = difflib.SequenceMatcher(None, ta, span).ratio() if (ta or span) else 1.0
        sb = difflib.SequenceMatcher(None, tb, span).ratio() if (tb or span) else 1.0
        res[key] = {'ocr': ' '.join(w for w, _ in win[lo:hi]), 'window': ' '.join(w for w, _ in win), 'tcp': round(sa, 3), 'oll': round(sb, 3),
                    'nwords': hi - lo}
    return res


def punct_verdict(pi, before, a, b, after):
    """For a difference of stops: the stop after the last word before it, in the OCR of each copy."""
    res = {}
    ctx = [fold(x) for x in before if fold(x)][-4:]
    for key in ('H1', 'H2'):
        ws = ocr_words(key, pi)
        r = best(ws, ctx)
        if r[0] < 0.7 or r[2] == 0: res[key] = {'ocr': None}; continue
        raw = ws[r[2] - 1][0]; nxt = ws[r[2]][0] if r[2] < len(ws) else ''
        m = re.search(r'([^\w\s]*)$', raw)
        stop = m.group(1) if m else ''
        if not stop and nxt and not re.search(r'\w', nxt): stop = nxt
        res[key] = {'ocr': raw + (' ' + nxt if nxt else ''), 'stop': stop}
    return res


# ---------- alignment ----------
def toks(s):
    return [(m.group(0), m.start(), m.end()) for m in TOKRE.finditer(s)]


def tf(t):
    """Folded form of a token for the alignment."""
    if re.fullmatch(r'[^\w\u25ca\u25c8]', t): return t if t != PUNC else '\u25aa'
    return fold(t) or t


def group_key(uid):
    return uid.rsplit('.', 1)[0] if uid.count('.') else uid


# word counts of the two texts, for the rare-word test
VT = collections.Counter(fold(w) for u in U for part in unit_parts_plain(u) for w in part.split())
VO = collections.Counter(fold(w) for o in O for w in plain(o['items']).split())
for o in O:
    for x in o['items']:
        if x[0] == 'note': VO.update(fold(w) for w in x[1].split())
resolve = []; readers = []; rep = collections.defaultdict(list); cnt = collections.Counter()
OG = collections.defaultdict(list)
for o in O: OG[group_key(o['id'])].append(o)
TG = collections.defaultdict(list)
for u in U: TG[group_key(u.id)].append(u)


TEXTS = {}
SKIP = {'Cn', 'I.9.3'}


def gap_fill(o, eol, tb):
    """The TCP stretch o with its gaps filled from the OLL tokens tb, where the OLL fits the letters the keyers read; else None.
    A gap stands for 1 to 12 letters; an unreadable stop for one stop. Case and the long s/f, u/v, i/j letters are not
    compared; the TCP letters stay."""
    bj = ''.join(tb)
    starts = set(); k = 0
    for t in tb: starts.add(k); k += len(t)
    pat = ''; groups = []
    for ch in o:
        if ch == GAP: pat += '(.{1,12}?)'; groups.append(ch)
        elif ch == PUNC: pat += '([^\\w\\s])'; groups.append(ch)
        elif ch == ' ': pat += '()'; groups.append(ch)   # an empty group: where the space falls in the OLL text
        else: pat += re.escape(ch) + '-?'
    m = re.fullmatch(pat, bj, re.I)
    if not m: return None
    out = []; gi = 0
    for i, ch in enumerate(o):
        if ch in (GAP, PUNC): out.append(m.group(gi + 1)); gi += 1
        elif ch == ' ':
            # a space the keyers put beside a gap inside a word ("Equ◊ lity", "acc◊ eth"): the OLL has one word there
            at = m.start(gi + 1); gi += 1
            nxt = o[i + 1] if i + 1 < len(o) else ''
            inside = at not in starts and 0 < at < len(bj) and bj[at - 1].isalpha() and bj[at].islower()
            if inside and GAP in (o[i - 1] if i else '', nxt): continue
            out.append(ch)
        else: out.append(ch)
    new = ''.join(out)
    new = re.sub(r'\s+([,.;:?!])', r'\1', new)   # the keyers put a space between a gap and an unreadable stop
    if GAP in new or PUNC in new or re.search(r'[\[\]]', new): return None
    return new


def collate(tparts, otext, label):
    """tparts: [(unit id, part, text, eol, pages)] in order; otext: the OLL text of the same stretch. Records the classes."""
    A = []   # tokens of the TCP stretch: (token, unit, part, start, end, eolflag, page)
    for uid, part, text, eol, pgs in tparts:
        TEXTS[(uid, part)] = (text, eol)
        for t, s, e in toks(text):
            A.append((t, uid, part, s, e, any(eol[s:e]), pgs[s] if s < len(pgs) else None))
        A.append(('\u00b6', uid, part, len(text), len(text), False, None))
    B = [t for t, s, e in toks(otext)]
    fa = [tf(x[0]) for x in A]; fb = [tf(x) for x in B]
    sm = difflib.SequenceMatcher(None, fa, fb, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for i, j in zip(range(i1, i2), range(j1, j2)):
                a = A[i]; b = B[j]
                if a[0] == b or a[0] == '\u00b6': continue
                if GAP in a[0] or PUNC in a[0]:   # fold() drops the placeholder: a gap at the edge of a word
                    o, oeol = TEXTS[(a[1], a[2])]
                    pg = page_of(a[6])
                    rec = {'unit': a[1], 'part': a[2], 'start': a[3], 'end': a[4], 'old': o[a[3]:a[4]], 'tcp': a[0], 'oll': b,
                           'page': P[pg][0] if pg is not None else None, 'pi': pg,
                           'before': ' '.join(x[0] for x in A[max(0, i - 6):i] if x[0] != '\u00b6'),
                           'after': ' '.join(x[0] for x in A[i + 1:i + 7] if x[0] != '\u00b6')}
                    fill = gap_fill(rec['old'], oeol[a[3]:a[4]], [b])
                    if fill is not None: cnt['gap'] += 1; rec.update(cls='gap', new=fill); resolve.append(rec)
                    else: cnt['gap, OLL does not fit'] += 1; rec['cls'] = 'gap?'; readers.append(rec)
                    continue
                if b.replace('æ', 'ae').replace('œ', 'oe').replace('Æ', 'Ae').replace('Œ', 'Oe') == a[0]:
                    resolve.append({'unit': a[1], 'part': a[2], 'start': a[3], 'end': a[4], 'old': a[0], 'new': b, 'cls': 'lig'}); cnt['lig'] += 1
                elif a[0].lower() == b.lower(): cnt['case kept'] += 1; rep['case kept'].append((a[1], a[0], b))
                else: cnt['u/v, i/j, vv kept'] += 1; rep['u/v, i/j, vv kept'].append((a[1], a[0], b))
            continue
        ta = A[i1:i2]; tb = B[j1:j2]
        if not ta:   # words of the OLL that the TCP text lacks: anchored after the token before (or before the token after)
            pv = A[i1 - 1] if i1 > 0 else None
            if pv is not None and pv[0] != '\u00b6': ta = [('', pv[1], pv[2], pv[4], pv[4], False, pv[6])]
            elif i1 < len(A) and A[i1][0] != '\u00b6': ta = [('', A[i1][1], A[i1][2], A[i1][3], A[i1][3], False, A[i1][6])]
            else: rep['OLL words at a unit boundary'].append((label, ' '.join(tb)[:80])); continue
        # a difference across a unit boundary: split at the boundary
        if any(x[0] == '\u00b6' for x in ta):
            if tb == ['\u00b6'] or not tb: pass
            rep['difference across units'].append((label, ' '.join(x[0] for x in ta)[:80], ' '.join(tb)[:80]))
            ta = [x for x in ta if x[0] != '\u00b6']
            if not ta: continue
        if len({(x[1], x[2]) for x in ta}) > 1:
            rep['difference across parts, not resolved'].append((label, ' '.join(x[0] for x in ta)[:80], ' '.join(tb)[:80])); continue
        astr = ' '.join(x[0] for x in ta); bstr = ' '.join(tb)
        uid, part = ta[0][1], ta[0][2]; s, e = ta[0][3], ta[-1][4]
        before = [x[0] for x in A[max(0, i1 - 6):i1] if x[0] != '\u00b6']; after = [x[0] for x in A[i2:i2 + 6] if x[0] != '\u00b6']
        pg = page_of(ta[0][6])
        rec = {'unit': uid, 'part': part, 'start': s, 'end': e, 'old': None, 'tcp': astr, 'oll': bstr, 'page': P[pg][0] if pg is not None else None,
               'pi': pg, 'before': ' '.join(before), 'after': ' '.join(after)}
        orig, oeol = TEXTS[(uid, part)]; o = orig[s:e]; rec['old'] = o
        if GAP in astr or FOREIGN in astr:
            if FOREIGN in astr:
                rec.update(cls='greek'); readers.append(rec); cnt['greek'] += 1
                continue
            fill = gap_fill(o, oeol[s:e], tb)
            if fill is not None:
                cnt['gap'] += 1; rec.update(cls='gap', new=fill); resolve.append(rec)
            else:
                cnt['gap, OLL does not fit'] += 1; rec['cls'] = 'gap?'; readers.append(rec)
            continue
        if PUNC in astr:
            if all(not re.search(r'\w', t) for t in tb) and len(tb) == 1 and astr.count(PUNC) == 1 and re.fullmatch(r'\W*', astr.replace(PUNC, '').replace(' ', '')):
                cnt['stop'] += 1; rec.update(cls='stop', new=o.replace(PUNC, tb[0])); resolve.append(rec)
            else:
                cnt['stop, OLL differs'] += 1; rec['cls'] = 'stop?'; readers.append(rec)
            continue
        if re.search('[\u0304\u0303āēīōūȳñ]', o) and not re.search('[\u0304\u0303āēīōūȳñ]', bstr):
            cnt['abbreviation kept (TCP)'] += 1; rep['abbreviation kept (TCP)'].append((uid, o, bstr)); continue
        if '-' in tb and any(oeol[s:e]):
            k = [i for i, f in enumerate(oeol[s:e]) if f]
            hy = o[:k[0]] + '-' + o[k[0]:]
            if hy.lower() == ''.join(tb).lower():
                cnt['hyphen'] += 1; rec.update(cls='hyphen', new=hy); resolve.append(rec); continue
        if '-' in astr and astr.replace(' ', '').replace('-', '') == bstr.replace(' ', ''):
            cnt['hyphen kept (TCP)'] += 1; rep['hyphen kept (TCP)'].append((uid, astr, bstr)); continue
        words_a = [t for t in [x[0] for x in ta] if re.search(r'\w', t)]; words_b = [t for t in tb if re.search(r'\w', t)]
        if not words_a and not words_b:
            v = punct_verdict(pg, before, [x[0] for x in ta], tb, after)
            sa = ''.join(x[0] for x in ta); sb = ''.join(tb)
            hits = [k for k in v if v[k].get('stop') is not None and v[k]['stop'] != '' and sb and sb in v[k]['stop'] and sa not in v[k]['stop']]
            rec['ocrcheck'] = v
            if hits:
                cnt['stop: OCR reads with the OLL'] += 1; rec['cls'] = 'stop-ocr'; readers.append(rec)
            else:
                cnt['stop kept (TCP)'] += 1; rep['stop kept (TCP)'].append(rec)
            continue
        if bstr.replace('œ', 'ae').replace('Œ', 'Ae') == astr:
            cnt['ligature: OLL oe, TCP ae'] += 1; rec['cls'] = 'lig?'; readers.append(rec); continue
        v = token_verdict(pg, before, [x[0] for x in ta], tb, after)
        rec['ocrcheck'] = v
        if astr.replace(' ', '') == bstr.replace(' ', ''):   # spacing only
            nb = len(words_b)
            if all(v[k].get('nwords') == nb for k in v) and nb != len(words_a):
                cnt['spacing: OCR reads with the OLL'] += 1; rec['cls'] = 'space-ocr'; readers.append(rec)
            else: cnt['spacing kept (TCP)'] += 1; rep['spacing kept (TCP)'].append((uid, astr, bstr))
            continue
        ca = sum(VT[fold(w)] for w in words_a) if len(words_a) == 1 else None
        cb = sum(VO[fold(w)] for w in words_b) if len(words_b) == 1 else None
        rec['freq'] = [ca, cb]
        sup_b = [k for k in v if v[k]['oll'] > v[k]['tcp'] + 0.05]
        sup_a = [k for k in v if v[k]['tcp'] > v[k]['oll'] + 0.05]
        if sup_b:   # the OCR of a Head copy reads with the OLL: the readers look
            cnt['word: OCR reads with the OLL'] += 1; rec['cls'] = 'word-ocr'; readers.append(rec); continue
        if sup_a:   # the OCR reads with the TCP text: a misprint of the base, or the OLL's change; the TCP text stands
            cnt['word kept (TCP; OCR reads with it)'] += 1; rec['cls'] = 'kept'; rep['word kept (TCP)'].append(rec); continue
        if not words_a or (ca is not None and cb is not None and ca <= 1 and cb >= 3):
            # no OCR verdict, and the TCP text lacks words the OLL has, or the TCP word is rare: the readers look
            cnt['word: no OCR verdict, TCP lacks words or its word is rare'] += 1; rec['cls'] = 'word-freq'; readers.append(rec); continue
        cnt['word kept (TCP; no OCR verdict)'] += 1; rec['cls'] = 'kept'; rep['word kept (TCP)'].append(rec)


for g in TG:
    tu = TG[g]; ou = OG.get(g, [])
    tparts = []; notes_t = []
    ou = [o for o in ou if o['id'] not in SKIP]
    for u in tu:
        if u.id in SKIP: unit_parts(u); continue   # keeps the page count
        for part, text, eol, pgs in unit_parts(u):
            if part == 't': tparts.append((u.id, part, text, eol, pgs))
            else: notes_t.append((u.id, part, text, eol, pgs))
    otext = ' \u00b6 '.join(plain([x for x in o['items'] if x[0] != 'note']) for o in ou)
    otext = otext.replace('\u00b6', ' ')
    collate(tparts, otext, g)
    # margin notes: the TCP keyers make a note of each word the printer set by itself in the margin ("Appetite.", "Desire."),
    # the OLL joins them; collate the notes of a chapter as one stretch
    on = [x[1] for o in ou for x in o['items'] if x[0] == 'note']
    if notes_t: collate(notes_t, ' '.join(on), g + ' margin')

json.dump({'resolve': resolve}, open(os.path.join(OUT, 'resolve.json'), 'w'), ensure_ascii=False, indent=0)
json.dump({'readers': readers}, open(os.path.join(OUT, 'readers.json'), 'w'), ensure_ascii=False, indent=0)
rep2 = {k: v for k, v in rep.items()}
rep2['counts'] = dict(cnt); rep2['tcp report'] = {k: v for k, v in R0.items() if k != 'tag'}
rep2['pages placed'] = {k: [len(PL[k]), len(PLI[k]), len(P)] for k in PL}
json.dump(rep2, open(os.path.join(OUT, 'report.json'), 'w'), ensure_ascii=False, indent=0)
print(dict(cnt))
print('readers', len(readers), collections.Counter(r['cls'] for r in readers))
for k, v in rep.items(): print(k, len(v))
