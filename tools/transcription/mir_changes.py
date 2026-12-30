# mir_changes.py: the changes layer of turnbull-miracles-1739 (TRIAGE J31): the readings of the first edition (London 1731) and
# of the second (London 1732) where they differ from the third (London 1739), the base.
# The prints (Stewart and Wood's note on the text, Liberty Fund 2014, in the OLL XML): 1732 is reset, "thoroughly revised and
# substantially enlarged" (new notes, sentences and paragraphs, a new section in Part II, two in Part III, six Queries). 1739
# reissues the 1732 sheets of pp. 1-86 (checked here line by line: `sheets`), resets the preface and the advertisement, adds the
# Advertisement to this Edition, resets Queries IV-VI (V and VI revised), adds Queries VII and VIII, rewords the last paragraph and
# adds the Appendix (pp. 89-98). So on pp. 1-86 the 1732 reading is the 1739 reading, and the 1731 reading is collated there.
# Witnesses (work/turnbull_life/ia/, the ECCO films on archive.org): 1731 bim_..._1731 (64 leaves), 1732 bim_..._1732 (93),
# 1739 bim_..._1739 (102). Two OCRs of 1731: archive.org's (djvu) and Tesseract's (`tess`: work/turnbull_life/tess_1731.json from
# tools/transcription/mvg_tess.py on the leaf images, work/turnbull_life/img31/, written as djvu XML for mil_collate.Witness).
# The collation (`cands`): the notes at the foot of each 1731 page are set apart (the block under the last wide gap, in smaller type,
# with a note's mark or a Scripture reference); the text of every unit of pp. 1-89 is aligned in one sequence with the text stream
# of each OCR (anchors: 5-grams found once in each, their longest chain in order; difflib between them), each note with the notes.
# A group of differences is "confirmed" where both OCRs read the same real words, OCR noise by rule (long s, OCR letters, small
# capitals, a large initial, junk in a divided word, words that stand elsewhere in the OCR's stream), else read on a crop.
# The first reading (`batch`): Claude Sonnet reads the places on crops (READ_PROMPT_MIR.md) and transcribes whole pages (the front
# matter of 1731 and 1732, 1731 pp. 41-45 that 1732 rewrites, 1731 p. 58, 1732 pp. 87-88) and the 1731 notes (TRANSCRIBE_PROMPT_MIR.md);
# Claude Opus reads a sample: 12 places the script confirms, 8 it takes for noise, 12 of the places read.
# Usage: python3 -I tools/transcription/mir_changes.py tess     the Tesseract OCR of 1731 as djvu XML
#        python3 -I tools/transcription/mir_changes.py sheets   1732 and 1739 pp. 1-86 compared line by line (one setting?)
#        python3 -I tools/transcription/mir_changes.py cands    the collation with 1731 (work/turnbull_life/changes/cands.json)
#        python3 -I tools/transcription/mir_changes.py batch    the batches of the first reading (work/turnbull_life/changes/readers/)
#                                                               and the jobs files (work/open_problems/readers/mir_round1.json, mir_opus1.json)
#        python3 -I tools/transcription/mir_changes.py round2   the check batch of Claude Opus (readers/in/k01.json; read in the building session,
#                                                               readers/out/k01.json)
#        python3 -I tools/transcription/mir_changes.py write    the layer (editions/turnbull-miracles-1739/layers/changes-1731-1732.json) and its
#                                                               marks in work/turnbull_life/mir/data.json (mil_collate.mark_data), read back here;
#                                                               then tel_edition.py and tools/convert_turnbull_life.py turnbull-miracles-1739
# The check of the places that rest on the two OCRs alone (32) and of 6 places set aside as noise was made on crops by Claude Opus
# in the building session: all 32 hold; 2 of the noise places hold a change (CHECKED below).
import collections, difflib, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc
from tel_common import W as TW

ROOT = mc.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from nle import Split

ED = 'turnbull-miracles-1739'
R = os.path.join(TW, 'changes')
IA = os.path.join(TW, 'ia')
DATA = os.path.join(TW, 'mir', 'data.json')
ITEM = {y: 'bim_eighteenth-century_a-philosophical-enquiry-_turnbull-george_' + y for y in ('1731', '1732', '1739')}
IMG = {'1731': os.path.join(TW, 'img31'), '1732': os.path.join(TW, 'img32'), '1739': os.path.join(TW, 'img39')}
TESS = os.path.join(TW, 'tess_1731.json'); TESS_XML = os.path.join(TW, 'tess_1731_djvu.xml')
PB = json.load(open(os.path.join(ROOT, 'editions', ED, 'edition.json'), encoding='utf-8'))['viewer']['pageBreak']
OLD_TITLE = 'reading of 1731 or 1732 (the card names the print)'   # the layer's otherTitle (tools/convert_turnbull_life.py)
COLLATE = ('P1', 'P2', 'P3', 'Q')   # the divisions of pp. 1-89 collated with the 1731 OCR (1731 has no Queries: they come out as added)


def link(y, leaf): return 'https://archive.org/details/%s/page/n%d/mode/1up' % (ITEM[y], leaf)


def text_units():
    """The units of data.json as the converter splits them (text.json), with the marks of an earlier run set aside."""
    D = json.load(open(DATA, encoding='utf-8'))
    return Split(D['sections'], lambda s: {'id': s['id'], 'div': s['book'], 'pages': s['pages']}, PB, OLD_TITLE).units


def parts(u): return [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]


# ---------- tess: the Tesseract words as djvu XML ----------
def cmd_tess():
    T = json.load(open(TESS, encoding='utf-8'))
    out = ['<DjVuXML><BODY>']
    for lf in sorted(T['leaves'], key=int):
        wd, ht = T['size'][lf]
        lines = collections.OrderedDict()
        for w, l, t, r, b, lid in T['leaves'][lf]:
            lines.setdefault(tuple(int(x) for x in lid.split('.')), []).append((w, l, t, r, b))
        out.append('<OBJECT data="n%s" width="%d" height="%d"><HIDDENTEXT><PAGECOLUMN><REGION><PARAGRAPH>' % (lf, wd, ht))
        for k in sorted(lines):
            out.append('<LINE>' + ''.join('<WORD coords="%d,%d,%d,%d">%s</WORD>' % (l, b, r, t, html.escape(w, quote=False)) for w, l, t, r, b in lines[k]) + '</LINE>')
        out.append('</PARAGRAPH></REGION></PAGECOLUMN></HIDDENTEXT></OBJECT>')
    out.append('</BODY></DjVuXML>')
    open(TESS_XML, 'w', encoding='utf-8').write('\n'.join(out))
    print(TESS_XML, len(T['leaves']), 'leaves')


def witnesses(V):
    W = {'D': mc.Witness(os.path.join(IA, ITEM['1731'] + '_djvu.xml'), ITEM['1731'], IMG['1731'], 'm1731', vocab=V),
         'T': mc.Witness(TESS_XML, ITEM['1731'], IMG['1731'], 'm1731', vocab=V)}
    for w in W.values(): w.toks = [(('god',) + t[1:]) if t[0] == 'gop' else t for t in w.toks]   # GOD in small capitals
    return W


MARK = re.compile(r"^[^\w*†‡§+¶|]{0,2}[*†‡§+¶|](?!\s*T[i'’]s\b)")   # a note's mark at the start of the line ("*Tis" is 'Tis)
MARK2 = re.compile(r"^\W{0,2}(?:[*†‡§¶]|\|\|)(?!\s*T[i'’]s\b)")   # a note's mark, the marks OCR makes of quotation marks (+, |) left out
REF = re.compile(r'\b(Matth|Mat|Mark|Luke|John|Acts|Rom|Cor|Gal|Eph|Heb|James|Pet|Ibid|Rev|Psal)\b\.?\s*[0-9ivxlIVXL]')


def line_geo(Wk, lf):
    """(centre y, height, line index) of the body lines of a leaf that hold letters, by the median of their word boxes."""
    out = []
    for li in Wk.body[lf]:
        ws = [b for w, b in Wk.leaves[lf][2][li] if re.search(r'[^\W\d_]', w)]
        if not ws: continue
        cs = sorted((b[1] + b[3]) / 2 for b in ws); hs = sorted(b[3] - b[1] for b in ws)
        out.append((cs[len(cs) // 2], hs[len(hs) // 2], li))
    out.sort()
    return out


def zone(Wk, lf):
    """Where the notes at the foot of a leaf begin, as a share of the leaf's height, or None: the block under the last gap of more
    than 1.35 lines in the lower half of the text, set closer than the text (smaller type) or opening with a note's mark, or citing
    Scripture."""
    wd, ht, lines = Wk.leaves[lf]
    g = line_geo(Wk, lf)
    hmed = sorted(h for _, h, _ in g)[len(g) // 2] if g else 0
    g = [x for x in g if x[1] > 0.35 * hmed]
    if len(g) < 4: return None
    d = sorted(b[0] - a[0] for a, b in zip(g, g[1:]))
    pitch = d[len(d) // 2]
    if pitch <= 0: return None
    top, bot = g[0][0], g[-1][0]
    for k in range(len(g) - 1, 0, -1):
        if g[k][0] - g[k - 1][0] > 1.35 * pitch and g[k][0] > top + 0.5 * (bot - top):
            blk = g[k:]
            if len(blk) > 16: return None
            bd = sorted(b[0] - a[0] for a, b in zip(blk, blk[1:]))
            close = len(bd) >= 1 and bd[len(bd) // 2] <= 0.9 * pitch
            txt = [' '.join(w for w, _ in lines[li]) for _, _, li in blk]
            refs = any(REF.search(t) for t in txt)
            if refs or (MARK.match(txt[0]) and (close or len(blk) <= 2)) or (close and len(blk) >= 2 and not re.match(r"^\W*[A-Z][a-z]", txt[0])):
                return (g[k - 1][0] + g[k][0]) / 2 / ht
            return None
    return None


def note_lines(W):
    """The lines of each leaf that hold the notes at the foot of the page, in both OCRs: under the place where the notes begin,
    found in the Tesseract OCR (its lines are in order), else in archive.org's."""
    out = {k: set() for k in W}; Z = {}
    for lf in range(len(W['D'].leaves)):
        z = zone(W['T'], lf)
        if z is None: z = zone(W['D'], lf)
        if z is None: continue
        Z[lf] = round(z, 3)
        for k, Wk in W.items():
            ht = Wk.leaves[lf][1]
            for c, h, li in line_geo(Wk, lf):
                if c / ht > z: out[k].add((lf, li))
    return out, Z


def substream(Wk, keep):
    """A copy of a witness whose stream holds only the tokens keep(token) accepts (mil_collate.Witness methods work on it)."""
    import copy
    S = copy.copy(Wk)
    S.toks = [t for t in Wk.toks if keep(t)]
    S.words = [t[0] for t in S.toks]
    S.ix = collections.defaultdict(list)
    for i in range(len(S.words) - 4): S.ix[tuple(S.words[i:i + 5])].append(i)
    return S


def edge(Wk, t):
    """A word in the outer 7 per cent of the leaf: the edge of the facing page in the film."""
    wd = Wk.leaves[t[1]][0]; b = Wk.leaves[t[1]][2][t[2]][t[3]][1]
    return b[2] < 0.07 * wd or b[0] > 0.93 * wd


def streams(W):
    """Per OCR: the text stream (the notes at the page foot and the edge of the facing page left out) and the notes stream."""
    out = {}; NL, Z = note_lines(W)
    for k, Wk in W.items():
        nl = NL[k]
        out[k] = (substream(Wk, lambda t: (t[1], t[2]) not in nl and not edge(Wk, t)),
                  substream(Wk, lambda t: (t[1], t[2]) in nl and not edge(Wk, t)), substream(Wk, lambda t: not edge(Wk, t)))
        print(k, 'note lines', len(nl), 'text tokens', len(out[k][0].words), 'note tokens', len(out[k][1].words))
    return out


# ---------- sheets: is 1739 pp. 1-86 the 1732 setting? ----------
def cmd_sheets():
    """Each body line of 1739 leaves 4-89 (pp. 1-86) against the lines of the same leaf of 1732 (and the two next to it): the share
    of lines that have a line of like letters (ratio > 0.8). One setting gives the same line breaks; another setting does not.
    Result: 2,508 of 2,646 lines (0.948). The lines without a match are on four leaves (17, 56, 79, 89) where one OCR is poor; the
    letters still show the same line breaks there."""
    V = mc.vocabulary()
    W = {y: mc.Witness(os.path.join(IA, ITEM[y] + '_djvu.xml'), ITEM[y], IMG[y], 'm' + y, vocab=V) for y in ('1732', '1739')}
    res = {}
    for other in ('1732',):
        tot = [0, 0]; low = []
        for lf in range(4, 90):
            got = [0, 0]
            for li in W['1739'].body[lf]:
                t = W['1739'].line_text(lf, li)
                if len(t) < 25: continue
                got[1] += 1
                best = 0
                for lb in range(max(0, lf - 2), min(len(W[other].leaves), lf + 3)):
                    for k in W[other].body.get(lb, []):
                        sm = difflib.SequenceMatcher(None, t, W[other].line_text(lb, k), autojunk=False)
                        if sm.real_quick_ratio() > best and sm.quick_ratio() > best: best = max(best, sm.ratio())
                if best > 0.8: got[0] += 1
            tot[0] += got[0]; tot[1] += got[1]
            if got[1] and got[0] / got[1] < 0.7: low.append((lf, got))
        res[other] = (tot, low)
        print('1739 leaves 4-89 against %s: %d of %d lines have a line of like letters (%.3f); leaves under 0.7: %s' % (
            other, tot[0], tot[1], tot[0] / max(1, tot[1]), low))
    os.makedirs(R, exist_ok=True)
    json.dump({k: {'lines': v[0], 'low': v[1]} for k, v in res.items()}, open(os.path.join(R, 'sheets.json'), 'w'), indent=1)


# ---------- cands: the collation with 1731 ----------
SHARED_NOISE = {'long s', 'ocr letters', 'letters', 'figure', 'cut short', 'initial', 'heading', 'division', 'accent', 'running head'}


def lis(pairs):
    """The longest chain of pairs increasing in both members (pairs sorted by the first)."""
    import bisect
    tails = []; idx = []; prev = [-1] * len(pairs)
    for k, (i, j) in enumerate(pairs):
        p = bisect.bisect_left(tails, j)
        if p == len(tails): tails.append(j); idx.append(k)
        else: tails[p] = j; idx[p] = k
        prev[k] = idx[p - 1] if p else -1
    out = []; k = idx[-1] if idx else -1
    while k >= 0: out.append(pairs[k]); k = prev[k]
    return out[::-1]


def anchored(A, B, n=5):
    """The words of A matched in B, {i: j}: the n-grams found once in each list are anchors; their longest chain in order is kept;
    between two anchors difflib matches the rest (runs of one word count only where the gap is short on both sides)."""
    ga = collections.Counter(tuple(A[i:i + n]) for i in range(len(A) - n + 1))
    gb = collections.Counter(tuple(B[j:j + n]) for j in range(len(B) - n + 1))
    pb = {tuple(B[j:j + n]): j for j in range(len(B) - n + 1) if gb[tuple(B[j:j + n])] == 1}
    pairs = sorted((i, pb[tuple(A[i:i + n])]) for i in range(len(A) - n + 1) if ga[tuple(A[i:i + n])] == 1 and tuple(A[i:i + n]) in pb)
    chain = lis(pairs); m = {}

    def gap(a0, a1, b0, b1):
        if a1 <= a0 or b1 <= b0: return
        sm = difflib.SequenceMatcher(None, A[a0:a1], B[b0:b1], autojunk=False)
        short = (a1 - a0) <= 12 and (b1 - b0) <= 12
        for bl in sm.get_matching_blocks():
            if bl.size >= (1 if short else 2):
                for k in range(bl.size): m[a0 + bl.a + k] = b0 + bl.b + k
    pa, pb_ = 0, 0
    for i, j in chain:
        if i < pa or j < pb_: continue
        gap(pa, i, pb_, j)
        for k in range(n): m[i + k] = j + k
        pa, pb_ = i + n, j + n
    gap(pa, len(A), pb_, len(B))
    return m


def segments_of(m, n, nb):
    """The differences of a match map over A (n words) against B: [(i1, i2, j1, j2)] with i1..i2 unmatched words of A (an empty
    run where B has words that A lacks) between matched neighbours; j1..j2 the B words between the neighbours' matches."""
    out = []; i = 0; last = -1   # last: the index of the last matched A word
    while i < n:
        if i in m:
            if last >= 0 and m[i] > m[last] + 1: out.append((last + 1, i, m[last] + 1, m[i]))   # B words between matched neighbours
            last = i; i += 1; continue
        k = i
        while k < n and k not in m: k += 1
        j1 = m[last] + 1 if last >= 0 else (m[k] if k < n else 0)
        j2 = m[k] if k < n else (m[last] + 1 if last >= 0 else 0)
        out.append((i, k, j1, max(j1, j2)))
        if k < n: last = k; i = k + 1
        else: i = k
    return out


def collate():
    V = mc.vocabulary()
    W0 = witnesses(V); S = streams(W0)
    for k in 'DT': S[k] = tuple(join_divided(x, V) for x in S[k])
    U = text_units()
    notes_near = {}
    for k, u in enumerate(U):
        near = U[max(0, k - 2):k + 3]
        notes_near[u['id']] = [[t[0] for t in mc.tokens(n['text'])] for x in near for n in x.get('notes', [])]
    groups = []; absent = []; share = collections.defaultdict(list); covered = set()
    key = lambda t: (t[1], t[2], t[3])
    # the text of every unit collated, in one sequence, against the text stream of each OCR
    A = []; where = []   # where[i] = (unit index, token index in the unit's text)
    segs = []
    for ui, u in enumerate(U):
        if u['div'] not in COLLATE: continue
        tk = mc.tokens(u['text']); segs.append((ui, len(A), len(A) + len(tk), tk))
        A += [t[0] for t in tk]; where += [(ui, x) for x in range(len(tk))]
    M = {k: anchored(A, S[k][0].words) for k in 'DT'}
    for k in 'DT': print(k, 'text words matched %.3f' % (len(M[k]) / len(A)))
    unit_leaves = {}
    for ui, a0, a1, tk in segs:   # the 1731 leaves each unit's matched words stand on (both OCRs)
        unit_leaves[U[ui]['id']] = sorted({S[k][0].toks[j][1] for k in 'DT' for i, j in M[k].items() if a0 <= i < a1})
    for ui, a0, a1, tk in segs:
        u = U[ui]; n = a1 - a0
        al = {k: (None, [], set(), {i - a0: j for i, j in M[k].items() if a0 <= i < a1}) for k in 'DT'}
        for k in 'DT': share[(True, k)].append(len(al[k][3]) / max(1, n))
        groups += part_groups(u, 't', u['text'], tk, al, {k: S[k][0] for k in 'DT'}, V, notes_near)
        for k in 'DT': covered.update((k,) + key(S[k][0].toks[j]) for j in al[k][3].values())
    # the notes, one by one, against the notes at the page foot (else the whole stream)
    for u in U:
        if u['div'] not in COLLATE: continue
        for part, text in parts(u)[1:]:
            tk = mc.tokens(text); T = [t[0] for t in tk]; n = len(T)
            if n < 3: continue
            W = {k: S[k][1] for k in 'DT'}
            al = {k: mc.align(T, W[k]) for k in 'DT'}
            if not (al['D'] and al['T']):
                W = {k: S[k][2] for k in 'DT'}; al = {k: mc.align(T, W[k]) for k in 'DT'}
            for k in 'DT': share[(False, k)].append(al[k][0] if al[k] else 0)
            if not al['D'] and not al['T']:
                absent.append({'unit': u['id'], 'part': part, 'words': n}); continue
            groups += part_groups(u, part, text, tk, al, W, V, notes_near)
            for k in 'DT':
                if al[k]: covered.update((k,) + key(W[k].toks[j]) for j in al[k][3].values())
    for kk in sorted(share): print('text' if kk[0] else 'notes', kk[1], 'mean share', round(sum(share[kk]) / len(share[kk]), 3), len(share[kk]))
    elsewhere(groups, S, V)
    # 1731 words that no part takes and that a group's reading does not hold: passages that 1732 dropped (or the 1731 front
    # matter, the running matter, OCR noise)
    for c in groups:
        for k in 'DT':
            for t in (c['loc'][k] or []): covered.add((k, t[0], t[1], t[2]))
    left = []
    for k in 'DT':
        Wk = S[k][2]; run = []
        for j, t in enumerate(Wk.toks):
            if (k,) + key(t) in covered or edge(Wk, t):
                if len(run) >= 6: left.append((k, run[0], run[-1] + 1))
                run = []
            else: run.append(j)
        if len(run) >= 6: left.append((k, run[0], run[-1] + 1))
    left = [{'ocr': k, 'leaf': S[k][2].toks[a][1], 'line': S[k][2].toks[a][2], 'words': b - a, 'real': sum(V.get(w, 0) > 0 for w in S[k][2].words[a:b]),
             'text': S[k][2].original(a, b)} for k, a, b in left]
    return groups, absent, left, S, U, V, unit_leaves


def contains(seq, sub):
    n = len(sub)
    return n > 0 and any(seq[i:i + n] == sub for i in range(len(seq) - n + 1))


def elsewhere(groups, S, V):
    """Groups that are artefacts of the OCR's stream, not of the print: the text's words stand inside an OCR's reading with other
    words between them and the neighbours (a footnote set between the lines of the stretch, or lines out of order), or the
    reading lacks them but the OCR has them in order on the same leaves (in the lines taken for notes at the page foot, or out of
    order). The classes of the print's differences are kept for groups whose readings hold other real words in their place."""
    pos = {k: {tuple(t[1:4]): i for i, t in enumerate(S[k][2].toks)} for k in 'DT'}
    n = 0
    for c in groups:
        tt = c['tt']
        if not tt or c['class'].startswith('noise') or c['class'] in ('division', 'absent', 'not found'): continue
        hit = None
        for k in 'DT':
            ws = c[k]
            if ws and len(ws) > len(tt) and contains(ws, tt): hit = 'note in the stream'; break
        if not hit and all(not c[k] or (len(c[k]) <= 1 and not real(c[k], V)) for k in 'DT'):
            for k in 'DT':   # near the neighbours in the whole stream: 15 words for one word, 60 for more
                Wf = S[k][2]; js = []
                for x in (c['near'][k] or []):
                    js += [i for key_, i in pos[k].items() if key_[0] == x[0] and key_[1] == x[1]]
                if not js: continue
                w = 15 if len(tt) == 1 else 60
                if contains(Wf.words[max(0, min(js) - w):max(js) + w], tt): hit = 'elsewhere in the OCR'; break
        if hit: c['class'] = 'noise: ' + hit; n += 1
    print('groups that are artefacts of the OCR stream:', n)


def join_divided(Wk, V):
    """Words divided at a line end that the OCR's stream keeps apart (a mark of the margin stood between the halves): joined where
    the first half ends with a hyphen at the end of its line and the joined form is a word of the collection."""
    out = []; T = Wk.toks; i = 0
    while i < len(T):
        t = T[i]
        if len(t) == 4 and i + 1 < len(T) and len(T[i + 1]) == 4:
            line = Wk.leaves[t[1]][2][t[2]]; w = line[t[3]][0]
            endw = not any(re.search(r'[^\W\d_]', x) for x, _ in line[t[3] + 1:])
            nx = T[i + 1]
            if endw and re.search(r'[-¬]\W*$', w) and (nx[1], nx[2]) != (t[1], t[2]) and V.get(t[0] + nx[0], 0) > 0:
                out.append((t[0] + nx[0], t[1], t[2], t[3], nx[1], nx[2], nx[3])); i += 2; continue
        out.append(t); i += 1
    import copy
    S2 = copy.copy(Wk); S2.toks = out; S2.words = [t[0] for t in out]
    S2.ix = collections.defaultdict(list)
    for i in range(len(S2.words) - 4): S2.ix[tuple(S2.words[i:i + 5])].append(i)
    return S2


def part_groups(u, part, text, tk, al, W, V, notes_near):
    """The groups of differences of one part (a unit's text or a note) with both OCRs: runs where either OCR does not match the
    text, merged; each with what each OCR reads there (the words between its matches of the neighbours)."""
    T = [t[0] for t in tk]; n = len(T); out = []
    spans = []
    for k in 'DT':
        if not al[k]: spans.append((0, n, None)); continue
        m = al[k][3]
        for i1, i2, j1, j2 in segments_of(m, n, len(W[k].words)): spans.append((i1, i2, k))
    spans.sort(key=lambda x: (x[0], x[1])); G = []
    for a_, b_, _ in spans:
        if G and (a_ < G[-1][1] or (a_ == G[-1][1] and (a_ == b_ or G[-1][0] == G[-1][1]))): G[-1][1] = max(G[-1][1], b_)
        else: G.append([a_, b_])
    for g1, g2 in G:
        rd = {}
        for k in 'DT':
            if not al[k]: rd[k] = None; continue
            m = al[k][3]
            lo = m[g1 - 1] + 1 if g1 > 0 and g1 - 1 in m else None
            hi = m[g2] if g2 < n and g2 in m else None
            if lo is None and hi is None: rd[k] = None
            elif lo is None: rd[k] = (hi, hi) if g1 == 0 else None
            elif hi is None: rd[k] = (lo, lo) if g2 == n else None
            else: rd[k] = (lo, max(lo, hi))
        tt = T[g1:g2]
        ws = {k: (W[k].words[rd[k][0]:rd[k][1]] if rd[k] else None) for k in 'DT'}
        if any(ws[k] == tt for k in 'DT'): continue   # one OCR reads the text: noise of the other
        if g2 > g1: a, b = tk[g1][1], tk[g2 - 1][2]
        else: a = b = tk[g1 - 1][2] if g1 > 0 else 0
        c = {'unit': u['id'], 'part': part, 'g': [g1, g2], 'at': [a, b], 'text': text[a:b],
             'before': text[tk[max(0, g1 - 4)][1]:tk[g1 - 1][2]] if g1 > 0 else '',
             'after': text[tk[g2][1]:tk[min(n, g2 + 4) - 1][2]] if g2 < n else '',
             'tt': tt, 'D': ws['D'], 'T': ws['T'],
             'loc': {k: [list(t[1:]) for t in W[k].toks[rd[k][0]:rd[k][1]]] if rd[k] else None for k in 'DT'},
             'near': {k: nearby(al[k], W[k], g1, g2) for k in 'DT'},
             'oD': W['D'].original(*rd['D']) if rd['D'] else None, 'oT': W['T'].original(*rd['T']) if rd['T'] else None}
        c['class'] = classify(c, V, notes_near[u['id']], part, text)
        if c['class'] == 'not found' and g1 == 0 and g2 == n: c['class'] = 'absent'
        out.append(c)
    return out


def nearby(al, Wk, g1, g2):
    """The (leaf, line) of the witness words matched next to a group: where to cut the crop."""
    if not al: return None
    m = al[3]
    js = [m[i] for i in range(max(0, g1 - 3), g2 + 3) if i in m]
    return sorted({tuple(Wk.place(j)[0]) for j in js}) if js else None


def real(ws, V): return all(V.get(w, 0) > 0 for w in ws)


CAPS = re.compile(r"^[A-Z’']{2,}$")


def letters_of(ws, V):
    """The letters of OCR words with the junk a mark of the margin or a fleck adds (short non-words) left out."""
    return ''.join(w for w in ws if len(w) > 2 or V.get(w, 0) > 1000)


def noise_rule(c, V, ws, o, agreed=False):
    """OCR noise that mil_collate does not know: a word in small capitals read as fragments (SAVIOUR, CHRIST); junk inside a
    divided word ("hap- E pinefs"); a word broken by a space."""
    tt = c['tt']
    if ws is None or not tt: return None
    words = re.findall(r"[^\W\d_]+", c['text'])
    if words and all(CAPS.match(w) for w in words) and ws and difflib.SequenceMatcher(None, ''.join(tt), ''.join(ws).lower()).ratio() >= 0.5:
        return 'small capitals'
    if ''.join(tt) == letters_of(ws, V): return 'junk letters'
    if ''.join(tt) == ''.join(ws): return 'division'
    j = ''.join(ws)
    if not agreed and len(tt) == 1 and len(j) >= 4 and difflib.SequenceMatcher(None, tt[0], j).ratio() >= 0.85 and V.get(j, 0) == 0: return 'ocr letters'
    return None


def classify(c, V, nn, part, text):
    tt, d, t = c['tt'], c['D'], c['T']
    if d is None and t is None: return 'not found'
    long_ = len(tt) > 3 or max(len(d or []), len(t or [])) > 3
    for ws in (d, t):   # 1731 words that are a nearby note's words (the notes of a page stand in the stream at its foot)
        if ws and not tt and len(ws) >= 3:
            for nw in nn:
                sm = difflib.SequenceMatcher(None, ws, nw, autojunk=False)
                if sum(b.size for b in sm.get_matching_blocks()) >= 0.7 * len(ws): return 'note words'
    if d is not None and t is not None and d == t:
        if ''.join(tt) == ''.join(d): return 'division'
        r = noise_rule(c, V, d, c['oD'], True)
        if r: return 'noise: ' + r
        if long_:
            if not d: return 'added (both OCRs)'
            if not tt: return 'dropped (both OCRs)' if real(d, V) else 'noise (both OCRs, no words)'
            return 'long (both OCRs)' if real(d, V) else 'long'
        if not d and part == 't' and c['g'][0] == 0: return 'noise: initial'   # both OCRs lose a paragraph's first word (a large initial)
        if not d and part != 't' and all(re.fullmatch(r'[ivxlcd]+|\d+|c|ibid|&', w) for w in tt): return 'noise: figure'
        k = mc.classify(tt, d, V, c['text'], c['oD'] or '', part, c['g'][0], '', False, False)
        if k in ('read', 'unrelated') and real(d, V): return 'confirmed'
        if k in SHARED_NOISE: return 'noise: ' + k
        return 'read'
    rs = [noise_rule(c, V, ws, o) for ws, o in ((d, c['oD']), (t, c['oT'])) if ws is not None]
    if rs and all(rs): return 'noise: ' + '/'.join(sorted(set(rs)))
    if long_:
        dd = [x for x in (d, t) if x is not None]
        if tt and all(len(x) <= 1 for x in dd): return 'added (gap)'
        return 'long'
    ks = []
    for ws, o in ((d, c['oD']), (t, c['oT'])):
        if ws is None: continue
        k = noise_rule(c, V, ws, o) or mc.classify(tt, ws, V, c['text'], o or '', part, c['g'][0], '', False, True)
        ks.append(k)
    if ks and all(k != 'read' for k in ks): return 'noise: ' + '/'.join(sorted(set(ks)))
    return 'read'


def cmd_cands():
    groups, absent, left, S, U, V, unit_leaves = collate()
    cnt = collections.Counter(g['class'] for g in groups)
    for k, v in sorted(cnt.items(), key=lambda x: -x[1]): print('%5d %s' % (v, k))
    print('parts absent in both OCRs:', len(absent), sum(a['words'] for a in absent), 'words')
    os.makedirs(R, exist_ok=True)
    print('1731 runs no part takes (6 words or more):', len(left), collections.Counter(x['ocr'] for x in left))
    json.dump({'groups': groups, 'absent': absent, 'left': left, 'unitLeaves': unit_leaves},
              open(os.path.join(R, 'cands.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


# ---------- batch: the first reading ----------
RB = os.path.join(R, 'readers')
PAGES = {'1731': [0, 2, 3, 4, 5, 46, 47, 48, 49, 50, 63], '1732': [0, 2, 3, 90, 91]}   # read whole: the front matter of 1731 and
# 1732, the pages of 1731 that Part III, Sect. IV rewrites (1731 pp. 41-45), the last page of 1731 (poor OCR), 1732 pp. 87-88
NOTE_LEAVES = {31: 0.55}   # leaf: where its notes begin (share of the height); p. 26's note, seen on a crop of the text
READ = {'read', 'long', 'long (both OCRs)', 'dropped (both OCRs)', 'added (both OCRs)', 'added (gap)', 'note words'}
JOBS = {'Claude Sonnet': os.path.join(ROOT, 'work', 'open_problems', 'readers', 'mir_round1.json'),
        'Claude Opus': os.path.join(ROOT, 'work', 'open_problems', 'readers', 'mir_opus1.json')}


def text_block(Wk, lf):
    """(x0, x1) of the text of a leaf in image pixels of the leaf's jpg, the edge of the facing page left out."""
    from PIL import Image
    wd, ht, lines = Wk.leaves[lf]
    xs = [b for li in Wk.body[lf] for _, b in lines[li] if 0.07 * wd < (b[0] + b[2]) / 2 < 0.93 * wd]
    f = Image.open(Wk.image(lf)).width / wd
    if not xs: return None
    x0 = sorted(b[0] for b in xs)[len(xs) // 50]; x1 = sorted(b[2] for b in xs)[-1 - len(xs) // 50]
    return int(x0 * f), int(x1 * f), f


def crop_lines(Wk, lf, lis, pad=1.0):
    """A crop of the full width of the text across the lines lis of a leaf (pad lines above and below)."""
    from PIL import Image
    wd, ht, lines = Wk.leaves[lf]
    bx = [b for li in lis for _, b in lines[li]]
    hs = sorted(b[3] - b[1] for b in bx); lh = hs[len(hs) // 2] * 1.6 if hs else ht / 40
    y0 = min(b[1] for b in bx) - pad * lh; y1 = max(b[3] for b in bx) + pad * lh
    x0, x1, f = text_block(Wk, lf)
    im = Image.open(Wk.image(lf)).convert('L')
    return im.crop((max(0, x0 - 30), max(0, int(y0 * f)), min(im.width, x1 + 30), min(im.height, int(y1 * f))))


def page_crop(Wk, lf, whole=False):
    """The text block of a leaf (whole: the leaf without the facing page's edge)."""
    from PIL import Image
    im = Image.open(Wk.image(lf)).convert('L')
    tb = text_block(Wk, lf) if not whole else None
    if tb and not whole:
        wd, ht, lines = Wk.leaves[lf]
        ys = [b for li in range(len(lines)) for _, b in lines[li] if 0.07 * wd < (b[0] + b[2]) / 2 < 0.93 * wd]
        f = tb[2]
        y0 = max(0, int((min(b[1] for b in ys) - 80) * f)); y1 = min(im.height, int((max(b[3] for b in ys) + 80) * f))
        im = im.crop((max(0, tb[0] - 60), y0, min(im.width, tb[1] + 60), y1))
    else:
        im = im.crop((int(0.06 * im.width), 0, int(0.94 * im.width), im.height))
    if im.width > 1500: im = im.resize((1500, int(im.height * 1500 / im.width)))
    return im


def place_lines(c, W):
    """{leaf: [lines]} of a group in the Tesseract OCR (else archive.org's): the lines of its reading and of its matched neighbours."""
    for k in ('T', 'D'):
        got = collections.defaultdict(set)
        for t in (c['loc'][k] or []):
            got[t[0]].add(t[1])
            if len(t) > 3: got[t[3]].add(t[4])
        for lf, li in (c['near'][k] or []): got[lf].add(li)
        if got: return k, {lf: sorted(v) for lf, v in got.items()}
    return None, {}


def cmd_batch():
    import random
    V = mc.vocabulary(); W = witnesses(V)
    C = json.load(open(os.path.join(R, 'cands.json'), encoding='utf-8'))
    U = {u['id']: u for u in text_units()}
    for d in ('img', 'in', 'out'): os.makedirs(os.path.join(RB, d), exist_ok=True)
    # places: groups of one unit's text less than 7 words apart are read together
    G = [g for g in C['groups'] if g['part'] == 't' and g['class'] in READ]
    conf = [g for g in C['groups'] if g['class'] == 'confirmed' and g['part'] == 't']
    items = []; skipped = 0
    def make(gs, key):
        u = U[gs[0]['unit']]; text = u['text']; tk = mc.tokens(text)
        g1, g2 = gs[0]['g'][0], gs[-1]['g'][1]
        b0 = max(0, g1 - 5); a1 = min(len(tk), g2 + 5)
        before = text[tk[b0][1]:tk[g1 - 1][2]] if g1 > 0 else ''
        after = text[tk[g2][1]:tk[a1 - 1][2]] if g2 < len(tk) else ''
        words = text[gs[0]['at'][0]:gs[-1]['at'][1]]
        k, pl = 'T', collections.defaultdict(set)
        for g in gs:
            kk, d = place_lines(g, W)
            if kk is None: continue
            k = kk
            for lf, lis in d.items(): pl[(kk, lf)].update(lis)
        if not pl: return None
        if any(lf in PAGES['1731'] for _, lf in pl): return 'page'
        parts_ = []
        for (kk, lf) in sorted(pl, key=lambda x: x[1]):
            lis = sorted(pl[(kk, lf)])
            if len(pl) > 1 and len({x[1] for x in pl}) > 1 or True:
                parts_.append(('1731 p. %d' % (lf - 5), crop_lines(W[kk], lf, lis)))
        fn = os.path.join(RB, 'img', key + '.jpg')
        mc.stack(parts_, fn)
        return {'key': key, 'unit': u['id'], 'image': fn, 'before': before, 'words': words, 'after': after,
                'groups': [[g['unit'], g['g'][0], g['g'][1]] for g in gs], 'class': sorted({g['class'] for g in gs})}
    G.sort(key=lambda g: (list(U).index(g['unit']), g['g'][0]))
    runs = []
    for g in G:
        if runs and runs[-1][-1]['unit'] == g['unit'] and g['g'][0] - runs[-1][-1]['g'][1] < 7: runs[-1].append(g)
        else: runs.append([g])
    for i, gs in enumerate(runs):
        it = make(gs, 'm%03d' % (i + 1))
        if it == 'page' or it is None: skipped += 1; continue
        items.append(it)
    random.seed(1739)
    sample_r = random.sample(items, 12)
    opus = []; pool = conf[:]; random.shuffle(pool)
    for g in pool:   # places the script confirms (both OCRs read the same real words), off the pages read whole
        if len(opus) == 12: break
        it = make([g], 'c%03d' % (len(opus) + 1))
        if isinstance(it, dict): opus.append(it)
    noise = [g for g in C['groups'] if g['part'] == 't' and g['class'].startswith('noise') and g['tt']]
    random.shuffle(noise); k0 = len(opus)
    for g in noise:   # places the script takes for OCR noise
        if len(opus) - k0 == 8: break
        it = make([g], 'z%03d' % (len(opus) - k0 + 1))
        if isinstance(it, dict): opus.append(it)
    opus += sample_r
    # notes at the page foot of 1731 (the leaves read whole aside)
    NL, Z = note_lines(W)
    notes = []
    for lf in range(6, len(W['T'].leaves)):
        if lf in PAGES['1731']: continue
        lis = [li for c_, h, li in line_geo(W['T'], lf) if (lf, li) in NL['T']]
        k = 'T'
        if not lis:   # no notes found by the gap: a line in the lower part of the page that opens with a note's mark or cites Scripture
            for kk in ('T', 'D'):
                Wk = W[kk]; ht = Wk.leaves[lf][1]; g = line_geo(Wk, lf)
                first = [c_ for c_, h, li in g[-8:] if c_ / ht > 0.5 and (lambda t: (MARK2.match(t) and len(t.split()) >= 3) or REF.search(t))(
                    ' '.join(w for w, _ in Wk.leaves[lf][2][li]))]
                if first:
                    lis = [li for c_, h, li in g if c_ >= min(first)]; k = kk; break
        if not lis and lf in NOTE_LEAVES:   # seen on the crops: notes neither rule finds
            Wk = W['T']; g = line_geo(Wk, lf); ht = Wk.leaves[lf][1]
            lis = [li for c_, h, li in g if c_ / ht > NOTE_LEAVES[lf]]
        if not lis: continue
        fn = os.path.join(RB, 'img', 'n1731_%02d.jpg' % lf)
        mc.stack([('1731 p. %d, foot' % (lf - 5), crop_lines(W[k], lf, lis, pad=0.8))], fn)
        notes.append({'key': 'n1731_%02d' % lf, 'task': 'notes', 'image': fn, 'leaf': lf, 'page': lf - 5})
    # whole pages
    pages = []
    W32 = mc.Witness(os.path.join(IA, ITEM['1732'] + '_djvu.xml'), ITEM['1732'], IMG['1732'], 'm1732')
    for y, Wk in (('1731', W['D']), ('1732', W32)):
        for lf in PAGES[y]:
            fn = os.path.join(RB, 'img', 'p%s_%02d.jpg' % (y, lf))
            page_crop(Wk, lf, whole=lf == 0).convert('RGB').save(fn, quality=85)
            pages.append({'key': 'p%s_%02d' % (y, lf), 'task': 'page', 'image': fn, 'print': y, 'leaf': lf})
    # batch files and the jobs file
    jobs = []; places = {}
    def write(name, its, model, prompt):
        fi = os.path.join(RB, 'in', name + '.json'); fo = os.path.join(RB, 'out', name + '.json')
        for it in its: places[it['key']] = dict(it)
        its = [{k: v for k, v in it.items() if k not in ('groups', 'class')} for it in its]   # the readers do not see the classes
        json.dump({'items': its}, open(fi, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'MIR-' + name, 'model': model, 'prompt': 'Read %s and follow it. Input %s, output %s.' % (
            os.path.join(ROOT, 'tools', 'transcription', prompt), fi, fo)})
    n = max(1, round(len(items) / 26))
    for b in range(n):
        write('r%02d' % (b + 1), items[b::n] if False else items[b * len(items) // n:(b + 1) * len(items) // n], 'Claude Sonnet', 'READ_PROMPT_MIR.md')
    write('t01', pages[:8], 'Claude Sonnet', 'TRANSCRIBE_PROMPT_MIR.md')
    write('t02', pages[8:], 'Claude Sonnet', 'TRANSCRIBE_PROMPT_MIR.md')
    h = (len(notes) + 1) // 2
    write('t03', notes[:h], 'Claude Sonnet', 'TRANSCRIBE_PROMPT_MIR.md')
    write('t04', notes[h:], 'Claude Sonnet', 'TRANSCRIBE_PROMPT_MIR.md')
    write('o01', opus, 'Claude Opus', 'READ_PROMPT_MIR.md')
    json.dump(places, open(os.path.join(RB, 'items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for model, fn in JOBS.items():
        os.makedirs(os.path.dirname(fn), exist_ok=True)
        json.dump([j for j in jobs if j['model'] == model], open(fn, 'w', encoding='utf-8'), indent=1)
    print('places', len(items), 'from', len(G), 'groups; on pages read whole', skipped, '; notes crops', len(notes), '; pages', len(pages),
          '; Opus sample', len(opus), '(confirmed 12, noise 8, read %d)' % len(sample_r))
    print(JOBS, collections.Counter(j['model'] for j in jobs))
    # the cost: per agent about $0.18 for 24 crops of a few lines and $0.30 for 8 whole pages (Claude Sonnet); Claude Opus about
    # three times that


# ---------- round2: the check by Claude Opus (small) ----------
def round1():
    """The readings of the first round: {key: reading} of Claude Sonnet (r01-r03) and of Claude Opus (o01, the blind sample)."""
    S, O = {}, {}
    for n in ('r01', 'r02', 'r03'):
        for r in json.load(open(os.path.join(RB, 'out', n + '.json'), encoding='utf-8'))['readings']: S[r['key']] = r
    for r in json.load(open(os.path.join(RB, 'out', 'o01.json'), encoding='utf-8'))['readings']: O[r['key']] = r
    return S, O


def cmd_round2():
    """Claude Opus checks the places where the first reading and the OCRs disagree: a place cut off below its crop (m006, crop
    made again with more lines); places the first reading finds as the text where both OCRs lack the words (a paragraph's
    first words under a large initial); and the places the script confirms where both OCRs lack the text's words at the end of
    a paragraph (the sample found one wrong: P2.10.2 "it", both OCRs lost the paragraph's last line)."""
    V = mc.vocabulary(); W = witnesses(V)
    C = json.load(open(os.path.join(R, 'cands.json'), encoding='utf-8'))
    P = json.load(open(os.path.join(RB, 'items.json'), encoding='utf-8'))
    U = {u['id']: u for u in text_units()}
    S, O = round1()
    items = []
    # m006 again, with five more lines below
    it = dict(P['m006']); G = {(g['unit'], g['g'][0], g['g'][1]): g for g in C['groups'] if g['part'] == 't'}
    pl = collections.defaultdict(set)
    for gk in it['groups']:
        kk, d = place_lines(G[tuple(gk)], W)
        for lf, lis in d.items(): pl[(kk, lf)].update(lis)
    parts_ = []
    for (kk, lf) in sorted(pl, key=lambda x: x[1]):
        lis = sorted(pl[(kk, lf)]); body = [li for c_, h, li in line_geo(W[kk], lf)]
        k0 = body.index(lis[-1]) if lis[-1] in body else len(body) - 1
        lis = sorted(set(lis) | set(body[k0:k0 + 6]))
        parts_.append(('1731 p. %d' % (lf - 5), crop_lines(W[kk], lf, lis)))
    fn = os.path.join(RB, 'img', 'm006b.jpg'); mc.stack(parts_, fn)
    it.update(key='m006b', image=fn); items.append(it)
    for k in ('m038', 'm047'): items.append(dict(P[k]))
    # confirmed: both OCRs lack the words at the end of a paragraph (the leaves read whole aside)
    n = 0
    for g in C['groups']:
        if g['class'] != 'confirmed' or g['part'] != 't' or g['D'] or g['T']: continue
        u = U[g['unit']]
        if g['g'][1] != len(mc.tokens(u['text'])): continue
        if (g['unit'], g['g'][0], g['g'][1]) in {(x[0], x[1], x[2]) for k_, x_ in P.items() if k_.startswith('c') for x in x_['groups']}: continue
        n += 1
        it2 = cmd_place(g, U, W, 'e%03d' % n)
        if isinstance(it2, dict): items.append(it2)
        else: n -= 1
    fi = os.path.join(RB, 'in', 'k01.json'); fo = os.path.join(RB, 'out', 'k01.json')
    for x in items: P[x['key']] = x
    json.dump(P, open(os.path.join(RB, 'items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump({'items': [{k: v for k, v in x.items() if k not in ('groups', 'class')} for x in items]}, open(fi, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs = [{'task': 'MIR-k01', 'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Input %s, output %s.' % (
        os.path.join(ROOT, 'tools', 'transcription', 'READ_PROMPT_MIR.md'), fi, fo)}]
    fn = os.path.join(ROOT, 'work', 'open_problems', 'readers', 'mir_round2.json')
    json.dump(jobs, open(fn, 'w', encoding='utf-8'), indent=1)
    print(len(items), 'places to check', [x['key'] for x in items], fn)


def cmd_place(g, U, W, key):
    """A batch item for one group (as cmd_batch's make)."""
    u = U[g['unit']]; text = u['text']; tk = mc.tokens(text)
    g1, g2 = g['g']
    before = text[tk[max(0, g1 - 5)][1]:tk[g1 - 1][2]] if g1 > 0 else ''
    after = text[tk[g2][1]:tk[min(len(tk), g2 + 5) - 1][2]] if g2 < len(tk) else ''
    kk, d = place_lines(g, W)
    if kk is None or any(lf in PAGES['1731'] for lf in d): return None
    parts_ = []
    for lf in sorted(d):
        lis = d[lf]; body = [li for c_, h, li in line_geo(W[kk], lf)]
        k0 = body.index(lis[-1]) if lis[-1] in body else len(body) - 1
        lis = sorted(set(lis) | set(body[k0:k0 + 3]))   # the lines below: the paragraph's end
        parts_.append(('1731 p. %d' % (lf - 5), crop_lines(W[kk], lf, lis)))
    fn = os.path.join(RB, 'img', key + '.jpg'); mc.stack(parts_, fn)
    return {'key': key, 'unit': u['id'], 'image': fn, 'before': before, 'words': text[g['at'][0]:g['at'][1]], 'after': after,
            'groups': [[g['unit'], g1, g2]], 'class': [g['class']]}


# ---------- write: the layer ----------
LAYER = 'changes-1731-1732'
LAYER_FILE = os.path.join(ROOT, 'editions', ED, 'layers', LAYER + '.json')
SAME32 = ' 1732 reads as 1739.'   # 1739 pp. 1-86 are the sheets of 1732 (cmd_sheets)
REGIONS = [   # 1731 leaves read whole and the 1739 units they hold: (first unit, last unit, B starts with the first unit, B ends with the last)
    ([46, 47, 48, 49, 50], 'P3.3.3', 'P3.6.1', True, False),   # 1731 pp. 41-45: Part III, Sect. IV rewritten; Sect. V of 1732 is new
    ([63], 'P3.9.4', 'P3.9.4', False, True)]                   # 1731 p. 58, the last page (poor OCR)
FRONT = {'1731': {0: 'title page', 2: 'preface', 3: 'advertisement', 4: 'summary of the contents', 5: 'summary of the contents'},
         '1732': {0: 'title page', 2: 'preface', 3: 'advertisement'}}
HEAD = re.compile(r'^\W*(?:S\s*E\s*C\s*T\.?\s*[IVXL]+\.?|PREFACE\.|ADVERTISEMENT\.|QUERY\s+[IVXL]+\.|FINIS\.)\W*$')   # headings: not compared
NOTE_MARK = re.compile(r'(?:^|(?<=\s))(\*|†|‡|§|¶|\|\|)\s+')
MERGE_GAP = 3   # differences fewer than this many words apart are one item


def where(y, lf):
    if lf in FRONT[y]: return '%s, %s' % (y, FRONT[y][lf])
    return '%s, p. %d' % (y, lf - (5 if y == '1731' else 3))


def pages(y, lfs):
    lfs = sorted({l for l in lfs if l is not None})
    if not lfs: return y
    a, b = where(y, lfs[0]), where(y, lfs[-1])
    if a == b: return a
    if ', p. ' in a and ', p. ' in b: return '%s, pp. %s–%s' % (y, a.split('p. ')[1], b.split('p. ')[1])
    return a + '; ' + b.split(', ', 1)[1]


def transcriptions():
    T = {}
    for n in ('t01', 't02', 't03', 't04'):
        for i in json.load(open(os.path.join(RB, 'out', n + '.json'), encoding='utf-8'))['items']: T[i['key']] = i
    return T


def page_text(T, key):
    return mc.join_lines('|'.join(l for l in T[key]['lines'] if not HEAD.match(l.strip())))


def notes_1731(T):
    """The notes of 1731 as read: [(leaf, mark, text)] in page order (a mark starts a note; a line without one goes on the last)."""
    out = []
    for key in sorted([k for k in T if k.startswith(('n1731_', 'p1731_'))], key=lambda k: int(k.split('_')[1])):
        lf = int(key.split('_')[1])
        for line in T[key]['notes']:
            m0 = re.match(r'([a-f])\s+(?=[A-Z])', line)
            if m0: out.append([lf, m0.group(1), [line[m0.end():]]]); continue
            bits = NOTE_MARK.split(line)
            if bits[0].strip():
                if out and out[-1][0] == lf: out[-1][2].append(bits[0])
                else: out.append([lf, '', [bits[0]]])
            for k in range(1, len(bits), 2): out.append([lf, bits[k], [bits[k + 1]]])
    return [(lf, mk, mc.join_lines('|'.join(ls))) for lf, mk, ls in out]


def sim(a, b, contain=False):
    """The likeness of two passages as letters; with contain, a passage of 40 letters or more that the other holds nearly whole
    counts as alike (a note that a later print enlarges)."""
    x, y = mc.letters(a), mc.letters(b)
    if not x or not y: return 0.0
    sm = difflib.SequenceMatcher(None, x, y, autojunk=False); r = sm.ratio()
    if contain and min(len(x), len(y)) >= 40:
        held = sum(bl.size for bl in sm.get_matching_blocks()) / min(len(x), len(y))
        if held >= 0.8: r = max(r, held)
    return r


def pair_notes(N39, N31, floor=0.5):
    """The notes of the two prints paired in order (the best sum of likeness, pairs of likeness 0.5 or more): {i39: j31}."""
    n, m = len(N39), len(N31)
    S = [[0.0] * (m + 1) for _ in range(n + 1)]; back = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(m + 1):
            if not i and not j: continue
            best, arg = -1.0, None
            if i and S[i - 1][j] > best: best, arg = S[i - 1][j], 'a'
            if j and S[i][j - 1] > best: best, arg = S[i][j - 1], 'b'
            if i and j:
                x = sim(N39[i - 1][2], N31[j - 1][2], True)
                if x >= floor and S[i - 1][j - 1] + x > best: best, arg = S[i - 1][j - 1] + x, 'p'
            S[i][j], back[i][j] = best, arg
    out = {}; i, j = n, m
    while i or j:
        g = back[i][j]
        if g == 'p': out[i - 1] = j - 1; i -= 1; j -= 1
        elif g == 'a': i -= 1
        else: j -= 1
    return out


def place_any(reads, before, words, after):
    """The words of a reading at the place (mc.place_text); where the reading lacks the words after the place (a paragraph that
    ends sooner in 1731) or before it, the reading's words from the end of `before` to the start of `after`, as far as it goes."""
    pt = mc.place_text(reads, before, words, after)
    if pt is not None: return pt
    s = mc.join_lines(reads)
    Rt = [(mc.fold(m.group()), m.start(), m.end()) for m in mc.WORDRE.finditer(s)]; r = [t[0] for t in Rt]
    B = [t[0] for t in mc.tokens(before)]; A = [t[0] for t in mc.tokens(after)]
    jb = 0
    if B:
        bl = [x for x in difflib.SequenceMatcher(None, B, r, autojunk=False).get_matching_blocks() if x.size]
        if not bl or bl[-1].a + bl[-1].size < len(B) - 1: return None
        jb = bl[-1].b + bl[-1].size
    ja = len(r)
    if A:
        bl = [x for x in difflib.SequenceMatcher(None, A, r[jb:], autojunk=False).get_matching_blocks() if x.size]
        if bl:
            if bl[0].a > 1: return None
            ja = jb + max(0, bl[0].b - bl[0].a)
    return s[Rt[jb][1]:Rt[ja - 1][2]] if ja > jb else ''


def lev1(x, y):
    """Whether two words differ by one letter (one changed, added or left out)."""
    if abs(len(x) - len(y)) > 1 or x == y: return False
    if len(x) == len(y): return sum(a != b for a, b in zip(x, y)) == 1
    if len(x) > len(y): x, y = y, x
    return any(y[:k] + y[k + 1:] == x for k in range(len(y)))


def place_wide(reads, before, words, after, text, a0, b0):
    """The reading over the whole stretch the reader copied: (a, b, words), text[a:b] the 1739 words from the first word of `before`
    that the reading holds to the last word of `after` it holds (to the paragraph's end where `after` is empty); None where the
    reading misses more than two words at either end, or has letters it could not read."""
    s = mc.join_lines(reads)
    if '[?]' in s: return None
    bs = text.rfind(before, 0, a0 + 1) if before else 0
    ae = (text.find(after, b0) + len(after) if text.find(after, b0) >= 0 else -1) if after else len(text)
    if bs < 0 or ae < 0: return None
    C = [(w, x + bs, y + bs) for w, x, y in toks(text[bs:ae])]; r = toks(s)
    if not C or not r: return None
    bl = [x for x in difflib.SequenceMatcher(None, [c[0] for c in C], [x[0] for x in r], autojunk=False).get_matching_blocks() if x.size]
    if not bl: return None
    f, l = bl[0], bl[-1]
    if f.a > 2 or (after and len(C) - (l.a + l.size) > 2): return None
    a, rs = C[f.a][1], r[f.b][1]
    if after: b, re_ = C[l.a + l.size - 1][2], r[l.b + l.size - 1][2]
    else: b, re_ = C[-1][2], r[-1][2]
    return a, b, tidy(s[rs:re_])


def ocr_words(o):
    """An OCR reading as words: long s as s, a word divided at the line end joined, the punctuation at the ends left out."""
    o = re.sub(r'(?<=[^\W\d_])-\s+(?=[^\W\d_])', '', (o or '').replace('ſ', 's'))
    return re.sub(r'^\W+|\W+$', '', o)


def toks(t):
    """The words and figures of a passage, folded (mc.fold), with their offsets."""
    return [(mc.fold(m.group()), m.start(), m.end()) for m in re.finditer(r'[^\W_]+', t)]


def tidy(s):
    """A reading as the layer shows it: one space between words, none before a stop."""
    s = re.sub(r'(^|\s)[“"]\s+', r'\1', s)   # the quotation marks that 1731 repeats at the start of each line of a quotation
    s = re.sub(r'\s+', ' ', s).strip()
    return re.sub(r'\s+(?=[,;:.?!)\]])', '', s)


def ops_of(text, other, gap=None):
    """The differences of `other` from `text` by words and figures, as letters (capitals, punctuation, word division aside):
    [(a, b, s, i1, i2, oa, ob)] with text[a:b] the words of this text (a == b: none) and s = other[oa:ob] the other's words ('' : none).
    Differences fewer than MERGE_GAP words apart are one; a run of words one print lacks is moved back over the same words before it."""
    A = toks(text); B = toks(other); fa = [t[0] for t in A]; fb = [t[0] for t in B]
    sm = difflib.SequenceMatcher(None, fa, fb, autojunk=False)
    ops = [list(o[1:]) for o in sm.get_opcodes() if o[0] != 'equal']
    pi, pj = 0, 0
    for o in ops:   # "If [therefore ... If] it is said" -> "[If therefore ...] If it is said"
        if o[3] == o[2] and o[1] - o[0] >= 3:
            while o[0] > pi and o[2] > pj and fa[o[0] - 1] == fa[o[1] - 1]: o[0] -= 1; o[1] -= 1; o[2] -= 1; o[3] -= 1
        elif o[1] == o[0] and o[3] - o[2] >= 3:
            while o[2] > pj and o[0] > pi and fb[o[2] - 1] == fb[o[3] - 1]: o[0] -= 1; o[1] -= 1; o[2] -= 1; o[3] -= 1
        pi, pj = o[1], o[3]
    merged = []
    for o in ops:
        g = MERGE_GAP if gap is None else gap
        if merged and o[0] - merged[-1][1] < g and o[2] - merged[-1][3] < g: merged[-1][1], merged[-1][3] = o[1], o[3]
        else: merged.append(o)
    out = []
    for i1, i2, j1, j2 in merged:
        if i2 > i1: a, b = A[i1][1], A[i2 - 1][2]
        else: a = b = A[i1][1] if i1 < len(A) else (A[-1][2] if A else 0)   # before the next word, after the stop
        oa, ob = (B[j1][1], B[j2 - 1][2]) if j2 > j1 else (None, None)
        if a < b and text[a] == 'c' and a and text[a - 1] == '&': a -= 1   # &c
        if oa is not None and other[oa] == 'c' and oa and other[oa - 1] == '&': oa -= 1
        s = tidy(other[oa:ob]) if oa is not None else ''
        if ''.join(fa[i1:i2]) == ''.join(fb[j1:j2]): continue
        out.append((a, b, s, i1, i2, oa, ob))
    return out


def describe(text, ops):
    """The differences of a print, in words: “its words” for “ours”."""
    out = []
    for a, b, s, *_ in ops:
        if a < b and s: out.append('“%s” for “%s”' % (s, text[a:b]))
        elif a < b: out.append('lacks “%s”' % text[a:b])
        else: out.append('adds “%s” after “%s”' % (s, ' '.join(text[:a].split()[-3:])))
    return '; '.join(out)


def cmd_write():
    V = mc.vocabulary(); W = witnesses(V)
    C = json.load(open(os.path.join(R, 'cands.json'), encoding='utf-8'))
    P = json.load(open(os.path.join(RB, 'items.json'), encoding='utf-8'))
    T = transcriptions()
    units = text_units(); U = {u['id']: u for u in units}; order = {u['id']: n for n, u in enumerate(units)}
    UL = C['unitLeaves']
    G = {(g['unit'], g['g'][0], g['g'][1]): g for g in C['groups'] if g['part'] == 't'}
    S1, O1 = round1()
    RD = dict(S1); RD.update(O1); K1 = set()
    for r in json.load(open(os.path.join(RB, 'out', 'k01.json'), encoding='utf-8'))['readings']: RD[r['key']] = r; K1.add(r['key'])
    stats = collections.Counter(); unread = []

    def leaves_of(gs):
        out = set()
        for g in gs:
            for k in ('D', 'T'):
                for x in (g['loc'] or {}).get(k) or []: out.add(x[0])
            if not out:
                for k in ('D', 'T'):
                    for x in (g['near'] or {}).get(k) or []: out.add(x[0])
        return out

    # 1. the substitutions of 1731 words in the 1739 text: (a, b, words, leaves, priority, source) per unit
    subs = collections.defaultdict(list)
    covered = set()
    for key, it in P.items():
        if key[0] not in 'mcz' + 'ef' or 'groups' not in it or (key + 'b') in P: continue
        r = RD.get(key)
        if r is None: unread.append((key, 'no reading')); continue
        gs = [G[tuple(x)] for x in it['groups']]
        for x in it['groups']: covered.add(tuple(x))
        text = U[it['unit']]['text']
        a0, b0 = min(g['at'][0] for g in gs), max(g['at'][1] for g in gs)
        assert text[a0:b0].strip() == it['words'].strip(), (key, text[a0:b0], it['words'])
        pt = place_any(r['reads1731'], it['before'], it['words'], it['after'])
        if pt is None: unread.append((key, 'reading does not hold the place')); continue
        if '[?]' in pt:   # letters under a blot: settled where an OCR reads the text's words
            if any(g.get(k) is not None and ''.join(g[k]) == ''.join(g['tt']) for g in gs for k in ('D', 'T')): stats['blot settled by the OCR'] += 1; continue
            unread.append((key, 'blot: ' + pt)); continue
        prio = 5 if key in K1 else 4 if key in O1 else 2   # the check of round 2, the blind sample (Claude Opus), the first reading
        wide = place_wide(r['reads1731'], it['before'], it['words'], it['after'], text, a0, b0)
        narrow = (a0, b0, tidy(pt))
        subs[it['unit']].append((wide or narrow) + (leaves_of(gs), prio, key, narrow if wide else None))
    front = set(PAGES['1731'])
    for g in C['groups']:
        if g['part'] != 't' or (g['unit'], g['g'][0], g['g'][1]) in covered: continue
        lv = leaves_of([g])
        if lv & front: continue
        if g['class'] == 'confirmed':
            o = g['oD'] if g['D'] is not None else g['oT']
            w = [t[0] for t in toks(ocr_words(o))]
            if len(w) == 1 and len(g['tt']) == 1 and max(len(w[0]), len(g['tt'][0])) <= 3 and lev1(w[0], g['tt'][0]):   # ail, Ta: a letter misread
                stats['OCR: one letter of a short word'] += 1; continue
            subs[g['unit']].append((g['at'][0], g['at'][1], ocr_words(o), lv, 1, 'ocr', None))
        elif g['class'] == 'absent' and g['unit'].startswith('P'):   # the Queries: below
            subs[g['unit']].append((0, len(U[g['unit']]['text']), '', set(), 1, 'absent', None))
        elif g['class'] in READ: unread.append(('%s %s' % (g['unit'], g['g']), 'not read: ' + g['class']))
    for g in C['groups']:   # places the script set aside as OCR noise that Claude Opus read on the page image (cmd_write's check)
        key = (g['unit'], g['at'][0], g['at'][1])
        if g['part'] == 't' and key in CHECKED: subs[g['unit']].append(key[1:] + (CHECKED[key], leaves_of([g]), 5, 'checked', None))
    # 2. the leaves read whole replace the rest where they reach
    for lvs, u1, u2, from_start, to_end in REGIONS:
        ids = [u['id'] for u in units if order[u1] <= order[u['id']] <= order[u2]]
        A = [(t[0], uid, t[1], t[2]) for uid in ids for t in mc.tokens(U[uid]['text'])]
        lines = []; ends = []
        for lf in lvs:
            lines += [l for l in T['p1731_%02d' % lf]['lines'] if not HEAD.match(l.strip())]; ends.append((lf, len(lines)))
        Sx = mc.join_lines('|'.join(lines)); Bt = mc.tokens(Sx)
        cut = [(lf, len(mc.tokens(mc.join_lines('|'.join(lines[:n]))))) for lf, n in ends]
        bleaf = [next(lf for lf, n in cut if j < n) for j in range(len(Bt))]
        m = anchored([x[0] for x in A], [t[0] for t in Bt])
        ks = sorted(m); runs_m = []   # a match of one to three words between long gaps is chance ("the power"): left out
        for i in ks:
            if runs_m and i == runs_m[-1][-1] + 1 and m[i] == m[runs_m[-1][-1]] + 1: runs_m[-1].append(i)
            else: runs_m.append([i])
        for n_, r_ in enumerate(runs_m):
            gb = r_[0] - (runs_m[n_ - 1][-1] + 1) if n_ else r_[0]
            ga = (runs_m[n_ + 1][0] if n_ + 1 < len(runs_m) else len(A)) - r_[-1] - 1
            if len(r_) < 4 and max(gb, ga) >= 10:
                for i in r_: del m[i]
        segs = segments_of(m, len(A), len(Bt))
        i_first, i_last = min(m), max(m)
        cs = 0 if from_start else i_first; ce = len(A) if to_end else i_last + 1
        segs = [list(x) for x in segs]
        if segs and from_start and segs[0][0] == 0: segs[0][2] = 0
        if segs and to_end and segs[-1][1] == len(A): segs[-1][3] = len(Bt)
        cov = collections.defaultdict(lambda: [None, None])
        for i in range(cs, ce):
            c = cov[A[i][1]]; c[0] = A[i][2] if c[0] is None else c[0]; c[1] = A[i][3]
        for uid, (ca, cb) in cov.items():
            if from_start or uid != A[cs][1]: ca = 0
            if to_end or uid != A[ce - 1][1]: cb = len(U[uid]['text'])
            subs[uid] = [x for x in subs[uid] if not (x[0] < cb and ca < x[1]) and not (x[0] == x[1] and ca <= x[0] <= cb)]
        for i1, i2, j1, j2 in segs:
            if i2 <= cs or i1 >= ce: continue
            i1, i2 = max(i1, cs), min(i2, ce)
            s31 = Sx[Bt[j1][1]:Bt[j2 - 1][2]] if j2 > j1 else ''
            lv = {bleaf[j] for j in range(j1, j2)} or {bleaf[min(j1, len(Bt) - 1)]}
            if i2 == i1:
                if i1 < len(A) and (i1 == 0 or A[i1][1] == A[i1 - 1][1]): uid, pos = A[i1][1], A[i1][2]
                else: uid, pos = A[i1 - 1][1], A[i1 - 1][3]
                subs[uid].append((pos, pos, s31, lv, 9, 'page', None)); continue
            runs = []
            for i in range(i1, i2):
                if runs and runs[-1][0] == A[i][1]: runs[-1][2] = A[i][3]; runs[-1][4] = i + 1
                else: runs.append([A[i][1], A[i][2], A[i][3], i, i + 1])
            share = [''] * len(runs)
            part_ = [n_ for n_, x in enumerate(runs) if not (x[1] == 0 and x[2] >= len(U[x[0]]['text'].rstrip(' ”"’.')) - 1)]
            if len(runs) == 1: share[0] = s31
            elif j2 > j1 and len(part_) == 1: share[part_[0]] = s31
            elif j2 > j1 and len(part_) >= 2:   # the 1731 words split where they best fit the end of the first unit and the start of the last
                f_, l_ = part_[0], part_[-1]
                t1 = ' '.join(x[0] for x in A[runs[f_][3]:runs[f_][4]]); t2 = ' '.join(x[0] for x in A[runs[l_][3]:runs[l_][4]])
                bw = [Bt[j][0] for j in range(j1, j2)]
                def fit(q):
                    m1 = difflib.SequenceMatcher(None, t1, ' '.join(bw[:q]), autojunk=False); m2 = difflib.SequenceMatcher(None, t2, ' '.join(bw[q:]), autojunk=False)
                    return sum(b.size for b in m1.get_matching_blocks()) + sum(b.size for b in m2.get_matching_blocks())
                q = max(range(len(bw) + 1), key=fit)
                share[f_] = Sx[Bt[j1][1]:Bt[j1 + q - 1][2]] if q else ''
                share[l_] = Sx[Bt[j1 + q][1]:Bt[j2 - 1][2]] if q < len(bw) else ''
            elif j2 > j1: share[0] = s31
            for n_, (uid, a, b, k1, k2) in enumerate(runs):
                if share[n_] and n_ not in part_ and sim(U[uid]['text'], share[n_]) < 0.3:   # a whole paragraph 1731 lacks: its words go to a neighbour
                    if k1 > 0 and k1 > cs: subs[A[k1 - 1][1]].append((A[k1 - 1][3], A[k1 - 1][3], share[n_], lv, 9, 'page', None))
                    elif k2 < len(A): subs[A[k2][1]].append((A[k2][2], A[k2][2], share[n_], lv, 9, 'page', None))
                    share[n_] = ''
                subs[uid].append((a, b, share[n_], lv, 9, 'page', None))
    # 3. the text of each unit as 1731 has it, and its differences from 1739
    items = []; whole_units = set()

    def add(it, o):
        it['_o'] = o; items.append(it); stats[it['type']] += 1

    for uid in [u['id'] for u in units]:
        if uid not in subs: continue
        text = U[uid]['text']; xs = sorted(subs[uid], key=lambda x: (x[0], x[1], -x[4]))
        kept = []; shadow = []
        clash = lambda x: any((x[0] < k[1] and k[0] < x[1]) or (x[0] == x[1] == k[0] == k[1]) or (x[0] == x[1] and k[0] < x[0] < k[1])
                              or (k[0] == k[1] and x[0] < k[0] < x[1]) for k in kept)
        for x in sorted(xs, key=lambda x: -x[4]):   # the better source first; a reading over its context gives way to its place alone
            if clash(x) and x[6] and x[4] >= 2:   # two readings: a kept reading over its context gives way to its place alone
                xn = x[6] + x[3:]
                for n_, k in enumerate(kept):
                    if k[6] and k[4] >= 2 and (lambda kk: (xn[0] < kk[1] and kk[0] < xn[1]))(k) and not (xn[0] < k[6][1] and k[6][0] < xn[1]):
                        kept[n_] = k[6] + k[3:]; shadow.append((k[0], k[1]))
            if x[4] < 2 and any(x[0] <= b_ and a_ <= x[1] for a_, b_ in shadow):   # the OCR inside a stretch a reader copied
                stats['set aside: overlaps a better source'] += 1; continue
            if clash(x):
                if x[6] and not clash(x[6]): x = x[6] + x[3:]
                else:
                    stats['set aside: overlaps a better source'] += 1
                    if x[4] >= 2: unread.append((x[5], 'set aside: its place overlaps a better reading'))
                    continue
            kept.append(x)
        kept.sort(key=lambda x: (x[0], x[1]))
        out = ''; pos = 0; marks = []
        for a, b, s31, lv, pr, src, _ in kept:
            out += text[pos:a]; st = len(out); out += ' ' + s31 + ' '; marks.append((st, len(out), lv, a, b, src)); pos = b
        out += text[pos:]
        REBUILT[uid] = out
        ntok = len(toks(text)); OPS = ops_of(text, out)
        changed = sum(i2 - i1 for a, b, s31, i1, i2, oa, ob in OPS)
        if OPS and changed >= 0.5 * ntok and any(s31 for a, b, s31, *_ in OPS) and src_page(kept):   # rewritten: one item for the paragraph
            lv = set().union(*[x[3] for x in kept]); pg = pages('1731', lv); s31 = tidy(re.sub(r'([,;:.])(\s*[,;:.])+', r'\1', out))
            add({'id': '', 'unit': uid, 'placed': True, 'type': 'changed after 1731',
                 'content': '1731 has the paragraph in another form (%s): %s%s' % (pg, s31, SAME32), 'passage': text, 'at': [['t', 0, len(text)]],
                 'otherPassage': s31, 'otherPages': pg, 'otherLink': link('1731', min(lv))}, (uid, 0, 0))
            stats['paragraph in another form'] += 1; OPS = []
        for a, b, s31, i1, i2, oa, ob in OPS:
            lv = set(); srcs = set()
            for st, en, l, ka, kb, sr in marks:
                if (oa is not None and oa < en and st < ob) or (oa is None and ka <= b and a <= kb): lv |= l; srcs.add(sr)
            if not lv:
                prev = [u_ for u_ in units[:order[uid] + 1] if UL.get(u_['id'])]
                lv = {UL[prev[-1]['id']][-1]} if prev else set()
            pg = pages('1731', lv); lk = link('1731', min(lv)) if lv else None
            whole = i1 == 0 and i2 == ntok and not s31.strip()
            it = {'id': '', 'unit': uid, 'placed': True}
            if uid == 'P3.9.4' and text[a:b] == '&c':   # 1731 p. 58: "I am &", nothing legible after it
                it.update(type='changed after 1731', content='1731: I am & (%s); nothing is legible after the ampersand.%s' % (pg, SAME32),
                          passage=text[a:b], at=[['t', a, b]], otherPassage='&')
            elif whole:
                nn = list(range(len(U[uid].get('notes', []))))
                at = [['t', 0, len(text)]] + [['n%d' % k, 0, len(U[uid]['notes'][k]['text'])] for k in nn]
                it.update(type='added after 1731', content='Not in 1731: 1732 added the paragraph%s (%s).%s' % (
                    ' and its notes' if len(nn) > 1 else ' and its note' if nn else '', pg, SAME32), passage=text, at=at)
                if nn: it['wholeNotes'] = nn
                whole_units.add(uid)
            elif a < b and s31:
                it.update(type='changed after 1731', content='1731: %s (%s).%s' % (s31, pg, SAME32), passage=text[a:b], at=[['t', a, b]], otherPassage=s31)
            elif a < b:
                it.update(type='added after 1731', content='Not in 1731 (%s).%s' % (pg, SAME32), passage=text[a:b], at=[['t', a, b]])
            else:
                rd = (s31 + ' ') if i1 < ntok else (' ' + s31)
                it.update(type='dropped after 1731', content='1731 has these words here (%s).%s' % (pg, SAME32), otherPassage=s31, otherReadings=[['t', a, rd]])
            it['otherPages'] = pg
            if lk: it['otherLink'] = lk
            SRC[(uid, a, b)] = sorted(srcs)
            add(it, (uid, 0, it['at'][0][1] if it.get('at') else it['otherReadings'][0][1]))
    # 4. the notes
    N39 = [(u['id'], k, n['text']) for u in units if u['id'].startswith(('P', 'Q')) for k, n in enumerate(u.get('notes', []))]
    N31 = notes_1731(T)
    pr = pair_notes(N39, N31)
    paired31 = set(pr.values())
    for i, (uid, k, nt) in enumerate(N39):
        if uid in whole_units: continue
        part = 'n%d' % k
        if i not in pr:
            lv = {UL[uid][-1]} if UL.get(uid) else set()
            it = {'id': '', 'unit': uid, 'placed': True, 'type': 'added after 1731',
                  'content': 'Not in 1731: 1732 added the note.' + SAME32, 'passage': nt, 'at': [[part, 0, len(nt)]], 'wholeNotes': [k]}
            if lv: it['otherPages'] = pages('1731', lv); it['otherLink'] = link('1731', min(lv))
            add(it, (uid, k + 1, 0)); continue
        lf, mk, t31 = N31[pr[i]]; pg = where('1731', lf); lk = link('1731', lf)
        for a, b, s31, i1, *_ in ops_of(nt, t31):
            it = {'id': '', 'unit': uid, 'placed': True}
            if a < b and s31: it.update(type='changed after 1731', content='1731: %s (%s).%s' % (s31, pg, SAME32), passage=nt[a:b], at=[[part, a, b]], otherPassage=s31)
            elif a < b: it.update(type='added after 1731', content='Not in 1731 (%s).%s' % (pg, SAME32), passage=nt[a:b], at=[[part, a, b]])
            else:
                it.update(type='dropped after 1731', content='1731 has these words here (%s).%s' % (pg, SAME32), otherPassage=s31,
                          otherReadings=[[part, a, (s31 + ' ') if i1 < len(toks(nt)) else (' ' + s31)]])
            it['otherPages'] = pg; it['otherLink'] = lk
            add(it, (uid, k + 1, a))
    # notes of 1731 that 1739 lacks: taken into the text, or dropped (placed after the words before the note's mark)
    moved = 0
    for j, (lf, mk, t31) in enumerate(N31):
        if j in paired31: continue
        host = [i for i in items if i['type'] == 'added after 1731' and i.get('at') and i['at'][0][0] == 't' and sim(i['passage'], t31) >= 0.8]
        if host:
            h = host[0]; h['content'] = 'Not in the 1731 text: 1731 has these words as a note (%s): %s%s' % (where('1731', lf), t31, SAME32)
            h['otherPassage'] = t31; h['otherPages'] = where('1731', lf); h['otherLink'] = link('1731', lf); h['type'] = 'changed after 1731'
            stats['note of 1731 taken into the text'] += 1; stats['added after 1731'] -= 1; stats['changed after 1731'] += 1; moved += 1; continue
        uid, pos, before = note_place(W, lf, mk, units, UL, order)
        it = {'id': '', 'unit': uid, 'type': 'dropped after 1731', 'otherPassage': t31, 'otherPages': where('1731', lf), 'otherLink': link('1731', lf)}
        if pos is None:
            it.update(placed=False, content='1731 has a note on this page that 1732 and 1739 drop (%s).' % where('1731', lf))
            add(it, (uid, 99, 0))
        else:
            it.update(placed=True, content='1731 has a note here, after “%s” (%s). 1732 and 1739 drop it.' % (before, where('1731', lf)),
                      otherReadings=[['t', pos, ' ' + t31]])
            add(it, (uid, 0, pos))
    # 5. the front matter, the Queries of 1732 and what 1739 adds
    t31 = {k: page_text(T, 'p1731_%02d' % k) for k in (2, 3)}; t32 = {k: page_text(T, 'p1732_%02d' % k) for k in (2, 3)}
    title = lambda key: ' / '.join(l.strip() for l in T[key]['lines'])
    tx = U['Tit']['text']
    add({'id': '', 'unit': 'Tit', 'placed': True, 'type': 'changed in 1739',
         'content': 'The title page of 1731: %s (1731, title page). The title page of 1732: %s (1732, title page).' % (title('p1731_00'), title('p1732_00')),
         'passage': tx, 'at': [['t', 0, len(tx)]], 'otherPassage': title('p1731_00'), 'otherPages': '1731, title page; 1732, title page',
         'otherLink': link('1731', 0)}, ('Tit', 0, 0))
    tx = U['Pref.1']['text']
    nend = len(toks(tx))
    o31 = {(a, b, mc.letters(s)): (a, b, s) for a, b, s, i1, *_ in ops_of(tx, t31[2], 1)}
    o32 = {(a, b, mc.letters(s)): (a, b, s) for a, b, s, i1, *_ in ops_of(tx, t32[2], 1)}
    spans = collections.defaultdict(dict)
    for y, O in (('1731', o31), ('1732', o32)):
        for a, b, s in O.values(): spans[(a, b)][y] = s
    for (a, b), d in sorted(spans.items()):   # the two prints differ from 1739 at the same words in two ways: one item
        if len(d) < 2 or mc.letters(d['1731']) == mc.letters(d['1732']): continue
        for y in d: (o31 if y == '1731' else o32).pop((a, b, mc.letters(d[y])))
        pg = '1731, preface; 1732, preface'
        add({'id': '', 'unit': 'Pref.1', 'placed': True, 'type': 'changed in 1739', 'content': '%s (%s).' % ('. '.join(
            ('%s: %s' % (y, d[y])) if d[y] else 'Not in %s' % y for y in ('1731', '1732')), pg), 'passage': tx[a:b], 'at': [['t', a, b]],
            'otherPassage': d['1731'] or d['1732'], 'otherPages': pg, 'otherLink': link('1731', 2)}, ('Pref.1', 0, a))
    for key in sorted(set(o31) | set(o32)):
        a, b, s = (o31.get(key) or o32.get(key)); both = key in o31 and key in o32
        ys = ['1731', '1732'] if both else ['1731'] if key in o31 else ['1732']
        who = ' and '.join(ys); pg = '; '.join(where(y, 2) for y in ys)
        tail = '' if both else ' %s reads as 1739.' % ('1732' if ys == ['1731'] else '1731')
        when = 'in 1739' if both else 'after 1731' if ys == ['1731'] else 'in 1732 only'
        it = {'id': '', 'unit': 'Pref.1', 'placed': True}
        if a < b and s: it.update(type='changed ' + when, content='%s: %s (%s).%s' % (who, s, pg, tail), passage=tx[a:b], at=[['t', a, b]], otherPassage=s)
        elif a < b: it.update(type='added ' + when, content='Not in %s (%s).%s' % (who, pg, tail), passage=tx[a:b], at=[['t', a, b]])
        else: it.update(type='dropped ' + when, content='%s %s these words here (%s).%s' % (who, 'have' if both else 'has', pg, tail), otherPassage=s,
                        otherReadings=[['t', a, (s + ' ') if a < len(tx.rstrip()) - 1 else (' ' + s)]])
        it['otherPages'] = pg; it['otherLink'] = link(ys[0], 2)
        add(it, ('Pref.1', 0, a))
    tx = U['Adv.1']['text']; d32 = describe(tx, ops_of(tx, t32[3]))
    add({'id': '', 'unit': 'Adv.1', 'placed': True, 'type': 'added after 1731',
         'content': 'Not in 1731: 1732 added this advertisement (1732, advertisement)%s. 1731 has another, listed under this paragraph.' % (
             ', and %s' % d32 if d32 else ', as 1739 has it'),
         'passage': tx, 'at': [['t', 0, len(tx)]], 'otherPassage': t32[3], 'otherPages': '1732, advertisement', 'otherLink': link('1732', 3)}, ('Adv.1', 0, 0))
    add({'id': '', 'unit': 'Adv.1', 'placed': False, 'type': 'dropped after 1731',
         'content': '1731 has another advertisement, which 1732 replaced with this one (1731, advertisement).',
         'otherPassage': t31[3], 'otherPages': '1731, advertisement', 'otherLink': link('1731', 3)}, ('Adv.1', 99, 0))
    summ = mc.join_lines('|'.join(T['p1731_04']['lines'][1:] + T['p1731_05']['lines']))
    add({'id': '', 'unit': 'P1.0.1', 'placed': False, 'type': 'dropped after 1731',
         'content': '1731 has a summary of the contents before the text (1731, summary of the contents). 1732 and 1739 have none.',
         'otherPassage': summ, 'otherPages': '1731, summary of the contents', 'otherLink': link('1731', 4)}, ('P1.0.1', 99, 0))
    q32 = mc.join_lines('|'.join(T['p1732_90']['lines'] + T['p1732_91']['lines']))
    q4, q5, q6 = re.split(r'\s*QUERY\s+[IVX]+\.\s*', q32)[1:]
    k = q6.index('These Queries serve')
    q32 = {4: q4.strip(), 5: q5.strip(), 6: q6[:k].strip(), 0: q6[k:].strip()}
    for u in units:
        uid = u['id']; tx = u['text']
        if uid in ('Q.1.1', 'Q.2.1', 'Q.3.1'):
            add({'id': '', 'unit': uid, 'placed': True, 'type': 'added after 1731', 'content': 'Not in 1731: the Queries are new in 1732.' + SAME32,
                 'passage': tx, 'at': [['t', 0, len(tx)]]}, (uid, 0, 0))
        elif uid in ('Q.4.1', 'Q.5.1', 'Q.6.1'):
            n = int(uid[2]); d32 = describe(tx, ops_of(tx, q32[n]))
            it = {'id': '', 'unit': uid, 'placed': True, 'type': 'added after 1731',
                  'content': 'Not in 1731: the Queries are new in 1732. 1732 (%s) %s.' % (pages('1732', [90, 91] if n == 6 else [90]), d32 if d32 else 'reads as 1739'),
                  'passage': tx, 'at': [['t', 0, len(tx)]], 'otherPages': pages('1732', [90, 91] if n == 6 else [90]), 'otherLink': link('1732', 90)}
            if d32: it['otherPassage'] = q32[n]
            add(it, (uid, 0, 0))
        elif uid in ('Q.7.1', 'Q.8.1') or uid.startswith(('Adv3.', 'App.')):
            what = 'Query' if uid.startswith('Q.') else 'appendix' if uid.startswith('App.') else 'advertisement to this edition'
            add({'id': '', 'unit': uid, 'placed': True, 'type': 'added in 1739',
                 'content': 'Not in 1731 or 1732: the %s is new in 1739.' % what + (' 1732 ends with Query VI.' if what == 'Query' else ''),
                 'passage': tx, 'at': [['t', 0, len(tx)]]}, (uid, 0, 0))
        elif uid == 'Q.8.2':
            m0 = re.search(re.escape('These Queries serve to give a short view of the chief design of this ENQUIRY'), tx)
            spans = [(0, m0.start(), 'new'), (m0.start(), m0.end(), '1732'), (m0.end(), len(tx), 'new')]
            assert mc.letters(tx[m0.start():m0.end()]) == mc.letters(q32[0])
            for a, b, k in spans:
                while a < b and not tx[a].isalnum(): a += 1
                while b > a and not tx[b - 1].isalnum(): b -= 1
                if a >= b: continue
                if k == 'new': it = {'type': 'added in 1739', 'content': 'Not in 1731 or 1732: new in 1739.'}
                else: it = {'type': 'added after 1731', 'content': 'Not in 1731. 1732 ends its Queries with these words (1732, p. 88).',
                            'otherPages': '1732, p. 88', 'otherLink': link('1732', 91)}
                it.update({'id': '', 'unit': uid, 'placed': True, 'passage': tx[a:b], 'at': [['t', a, b]]})
                add(it, (uid, 0, a))
    # 6. checks, ids, the file, the marks
    sp = collections.defaultdict(list)
    for i in items:
        for p_, a, b in i.get('at', []): sp[(i['unit'], p_)].append((a, b))
    overlap = [(k, x, y) for k, v in sp.items() for x, y in zip(sorted(v), sorted(v)[1:]) if y[0] < x[1]]
    assert not overlap, overlap
    for i in items:
        for p_, a, b in i.get('at', []):
            t = U[i['unit']]['text'] if p_ == 't' else U[i['unit']]['notes'][int(p_[1:])]['text']
            assert 0 <= a < b <= len(t)
            if p_ == i['at'][0][0]: assert t[a:b] == i['passage'], (i['unit'], p_, a, b)
    items.sort(key=lambda i: (order[i['unit']], i['_o'][1], i['_o'][2]))
    for n, it in enumerate(items, 1): it['id'] = 'c31.%04d' % n; it.pop('_o')
    nt = collections.Counter(i['type'] for i in items)
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': LAYER, 'kind': 'variants',
         'base': 'London 1739, the third edition: the sheets of 1732 for pp. 1-86, with a new preface, advertisements, Queries IV-VIII and an appendix',
         'other': 'London 1731, the first edition (archive.org %s), and London 1732, the second, "with large Additions" (archive.org %s)' % (ITEM['1731'], ITEM['1732']),
         'description': DESCRIPTION, 'items': items}
    with open(LAYER_FILE, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')
    mc.mark_data(DATA, items, OLD_TITLE, PB)
    D = json.load(open(DATA, encoding='utf-8')); whole = collections.defaultdict(set)
    for it in items:
        for k in it.get('wholeNotes', []): whole[it['unit']].add(k)
    for s_ in D['sections']:
        for k, n_ in enumerate(s_['notes']):
            n_.pop('added', None)
            if k in whole.get(s_['id'], ()): n_['added'] = True
    with open(DATA, 'w', encoding='utf-8') as f: json.dump(D, f, ensure_ascii=False, indent=1)
    Y = Split(D['sections'], lambda s: {'id': s['id']}, PB, OLD_TITLE)   # the marks read back as the layer has them
    assert [u['text'] for u in Y.units] == [u['text'] for u in units]
    for it in items:
        assert Y.var_at.get(it['id'], []) == it.get('at', []), (it['id'], Y.var_at.get(it['id']), it.get('at'))
        assert Y.older.get(it['id'], []) == it.get('otherReadings', []), it['id']
        assert Y.whole.get(it['id'], []) == it.get('wholeNotes', []), it['id']
    print('items', len(items), dict(nt))
    print('stats', dict(stats))
    print('not read', len(unread)); [print('  ', x) for x in unread]
    print('1731 notes', len(N31), 'paired', len(pr), 'of', len(N39), '1739 notes; moved into the text', moved)


def src_page(kept):
    """Whether the 1731 words of a unit come from the leaves read whole (a reading of the whole paragraph)."""
    return any(x[5] == 'page' for x in kept)


def note_place(W, lf, mk, units, UL, order):
    """Where a note of 1731 that 1739 lacks stood: the unit, the offset after the words before its mark in the djvu OCR of the leaf, and
    those words; (unit, None, '') where the mark is not found."""
    cand = [u for u in units if lf in (UL.get(u['id']) or [])]
    uid = cand[0]['id'] if cand else None
    if not mk or not cand: return uid, None, ''
    Wk = W['D']; z = zone(Wk, lf); wd, ht, lines = Wk.leaves[lf]
    sym = {'||': ('||', '‖', 'II', '|'), '*': ('*',), '†': ('†', '+', 't')}.get(mk, (mk,))
    words = []
    for li in Wk.body[lf]:
        ln = lines[li]
        if z and ln and ln[0][1][1] >= z * ht: continue
        for w, b in ln: words.append(w)
    for k, w in enumerate(words):
        if k and any(w.endswith(s_) or w == s_ for s_ in sym[:1]):
            prev = ' '.join(words[max(0, k - 5):k + 1]).replace('ſ', 's')
            pt = [t[0] for t in mc.tokens(prev)][-4:]
            if len(pt) < 3: continue
            for u in cand:
                tk = mc.tokens(u['text']); f = [t[0] for t in tk]
                for i in range(len(f) - len(pt) + 1):
                    if f[i:i + len(pt)] == pt:
                        e = tk[i + len(pt) - 1][2]
                        return u['id'], e, u['text'][tk[i][1]:e]
    return uid, None, ''


DESCRIPTION = 'The readings of the first edition (London 1731) and the second (London 1732) where their words or letters differ from this text, the third edition (London 1739). The card names the print and links to its page. 1739 reissues the 1732 sheets for pp. 1–86 (the OCRs of the two films match line by line), so there 1732 reads as 1739 and the card gives the reading of 1731. The type dates each change: “changed”, “added” or “dropped after 1731” where 1732 first reads as 1739; “added in 1739” for the advertisement to this edition, Queries VII and VIII and the appendix; “changed in 1739” where the title page or the reset preface differ from both earlier prints; “changed in 1732 only” where only 1732 differs. Queries I–VI are new in 1732; the card of Queries IV–VI gives the readings of 1732. Three paragraphs of Part III that 1732 rewrites are one item each (“in another form”). A 1731 note that 1732 takes into the text is one item (Part II, Sect. VIII). Four 1731 notes that 1732 drops are shown under their unit. 1731’s advertisement and summary of contents are shown under the advertisement and the first paragraph. Found by a collation of two OCRs of the 1731 film (archive.org’s and Tesseract’s) with this text, unit by unit and note by note. 81 places were read on crops of the 1731 lines by Claude Sonnet. Claude Opus read a blind sample of 32 places (12 the script took from the OCRs, of which it corrected 1; 8 it set aside as OCR noise, all noise; 12 read by Claude Sonnet, of which it read 11 alike), then 14 places where the readings and the OCRs disagree, and the 32 places that rest on the two OCRs alone (all hold). Claude Sonnet transcribed whole the title pages, prefaces and advertisements of both prints, 1731’s summary of contents, 1731 pp. 41–45 (Part III, Sect. IV, which 1732 rewrites) and p. 58, 1732 pp. 87–88 and the notes of 1731 (32 pages). Not compared: capitals, punctuation, italics, word division and headings. Not read: one word under an ink blot (Part II, Sect. VIII, “knowledge”), and 157 places in the text that the script set aside as OCR noise (of 14 read on the page images, 2 held a change, now in the layer). On 1731 p. 58 nothing is legible after “I am &”. Misprints of 1731 are given as printed (“predidictions”, “pratice”, “absurdam”). Handwritten marks on the title pages are left out. tools/transcription/mir_changes.py.'
REBUILT = {}   # unit: its text as 1731 has it (cmd_write)
CHECKED = {('P2.9.2', 1379, 1382): 'a', ('P3.9.3', 1069, 1074): 'if I again'}   # noise by the script, read on the crop by Claude Opus
SRC = {}       # (unit, a, b): the sources of an item's 1731 words (cmd_write; for the check of the OCR's differences)


if __name__ == '__main__':
    {'tess': cmd_tess, 'sheets': cmd_sheets, 'cands': cmd_cands, 'batch': cmd_batch, 'round2': cmd_round2, 'write': cmd_write}[sys.argv[1]]()
