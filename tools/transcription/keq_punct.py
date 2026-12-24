# The stops of Lobban's text of the Principles of Equity against the two OCRs of the films (keq_qc.py compares words only).
# Between two words that both OCRs read as the text has them, the stop of the text (, ; : . ? ! or none) is set against the stop
# of archive.org's djvu OCR (P) and of the Tesseract OCR (Q), and of the 1825 reprint (N) where it can be found. A place where P
# and Q read the same stop and the text another is a candidate: the print may differ from the text there. This is an estimate
# for a reading on the page images, not a reading.
# Usage: python3 -I tools/transcription/keq_punct.py work/kames_equity
# Writes work/kames_equity/punct.json: counts; the candidates (rows) with their unit, words, stops, the text around the place and
# the WORD elements of archive.org's OCR for the two words (at: [[leaf, [elements]]]); and the places where the two OCRs read
# different stops and neither the text's (split).
import collections, difflib, html, json, os, re, sys

D = os.path.abspath(sys.argv[1])
DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
FILMS = {'1767': 'bim_eighteenth-century_principles-of-equity_kames-henry-home-lord_1767',
         'I': 'bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_1',
         'II': 'bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_2'}
N25 = 'principlesequit00kamegoog'
STOPS = ',;:.?!'


def fold(t):
    return t.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")


def fs(w): return w.replace('s', 'f')


def plain(h):
    h = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', h)
    h = h.replace('<span class="para"></span>', ' ')
    h = re.sub(r'<sup[^>]*>.*?</sup>', ' ', h)
    return html.unescape(re.sub(r'<[^>]+>', '', h))


def toks(t, ocr, own=None):
    """[(word, stop after it, element)]: the word folded (s as f), the stop the last of , ; : . ? ! between it and the next
    word (the OCRs often read a full stop as ",." or ", ."); for the djvu OCR (own: the WORD element of each character of t)
    the element the word ends in."""
    t = fold(t)
    if ocr: t = re.sub(r'([a-z])[-¬]\s+([a-z])', lambda m: m.group(1) + '\x01' * (len(m.group(0)) - 2) + m.group(2), t)
    ms = list(re.finditer(r'[a-z][a-z\x01]*[a-z]|[a-z]', t)); out = []
    for k, m in enumerate(ms):
        gap = t[m.end():ms[k + 1].start() if k + 1 < len(ms) else len(t)]
        st = next((c for c in reversed(gap) if c in STOPS), '')
        out.append((fs(m.group().replace('\x01', '')), st, own[m.end() - 1] if own else None))
    return out


def text_toks(t):
    """toks(t, False), each word with its span in t and the end of the gap after it: [(word, stop, (a, b, c))]."""
    f = []; src = []
    for k, ch in enumerate(t):
        g = fold(ch); f.append(g); src += [k] * len(g)
    f = ''.join(f); ms = list(re.finditer(r'[a-z]+', f)); out = []
    for k, m in enumerate(ms):
        e = ms[k + 1].start() if k + 1 < len(ms) else len(f)
        gap = f[m.end():e]
        st = next((c for c in reversed(gap) if c in STOPS), '')
        out.append((fs(m.group()), st, (src[m.start()], src[m.end() - 1] + 1, src[e] if e < len(f) else len(t))))
    return out


def leaves(name):
    x = open(os.path.join(D, 'ia', name + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        s = []; own = []
        for k, w in enumerate(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p)):
            f = fold(html.unescape(w))
            if k: s.append(' '); own.append(None)
            s.append(f); own += [k] * len(f)
        out.append(toks(''.join(s), True, own))
    return out


P = {v: leaves(n) for v, n in FILMS.items()}
Q = {}
for v in FILMS:
    d = os.path.join(D, 'tess', v)
    Q[v] = {int(f[:-4]): toks(html.unescape(open(os.path.join(d, f), encoding='utf-8').read()), True) for f in os.listdir(d) if f.endswith('.txt')}
NT = [t for L in leaves(N25) for t in L]; NW = [t[0] for t in NT]
NIX = collections.defaultdict(list)
for i in range(len(NW) - 4): NIX[tuple(NW[i:i + 5])].append(i)


def stops_against(uw, W):
    """For each i where words i and i+1 of uw stand next to each other in W: i -> the tokens of W for words i and i+1."""
    sm = difflib.SequenceMatcher(None, [t[0] for t in uw], [t[0] for t in W], autojunk=False)
    out = {}
    for b in sm.get_matching_blocks():
        for k in range(b.size - 1): out[b.a + k] = (W[b.b + k], W[b.b + k + 1])
    return out


def mark(t, uw, i):
    """The text around the gap after word i, the gap between ⟦ ⟧: "by his agreement⟦? ⟧He undoubtedly"."""
    a = uw[max(0, i - 10)][2][0]; e = uw[min(len(uw) - 1, i + 11)][2][1]
    g0, g1 = uw[i][2][1], uw[i][2][2]
    return re.sub(r'\s+', ' ', t[a:g0] + '⟦' + t[g0:g1] + '⟧' + t[g1:e]).strip()


def n_window(uw):
    hits = collections.Counter()
    ws = [t[0] for t in uw]
    for i in range(len(ws) - 4):
        for j in NIX.get(tuple(ws[i:i + 5]), [])[:3]: hits[j - i] += 1
    if not hits: return []
    j = hits.most_common(1)[0][0]
    return NT[max(0, j - 50):j + len(uw) + 150]


rows = []; base = collections.Counter()
for s in DATA['sections']:
    if not s['pages']: continue
    vol = s['pages'][0]['vol']; lv = sorted({p['leaf'] for p in s['pages']})
    lv = list(range(lv[0], lv[-1] + 2))   # a note may run on to the next leaf
    PW = [t[:2] + ((L, t[2]),) for L in lv if L < len(P[vol]) for t in P[vol][L]]
    QW = [t for L in lv for t in Q[vol].get(L, [])]
    parts = [('t', s['html'])] + [('n%d' % k, n['html']) for k, n in enumerate(s['notes'])]
    for part, h in parts:
        pt = plain(h); uw = text_toks(pt)
        if len(uw) < 2: continue
        sp, sq = stops_against(uw, PW), stops_against(uw, QW)
        NWIN = n_window(uw); sn = stops_against(uw, NWIN) if NWIN else {}
        for i in range(len(uw) - 1):
            base['gaps'] += 1
            if i not in sp or i not in sq: continue
            x, p, q = uw[i][1], sp[i][0][1], sq[i][0][1]
            base['both'] += 1
            if p != q:
                base['ocr disagree'] += 1
                if x in (p, q): continue
                base['ocr disagree, neither as text'] += 1; kind = 'split'
            elif p == x: base['agree'] += 1; continue
            else: kind = 'other stop' if x and p else ('print none' if x else 'text none')
            at = collections.defaultdict(list)
            for tk in sp[i]: at[tk[2][0]].append(tk[2][1])
            rows.append({'unit': s['id'], 'part': part, 'vol': vol, 'i': i, 'words': [pt[uw[i][2][0]:uw[i][2][1]], pt[uw[i + 1][2][0]:uw[i + 1][2][1]]],
                         'text': x, 'ocr': p, 'ocr2': q, 'n1825': sn[i][0][1] if i in sn else None, 'kind': kind,
                         'ctx': mark(pt, uw, i), 'at': sorted([L, sorted(set(e))] for L, e in at.items())})

split = [r for r in rows if r['kind'] == 'split']; rows = [r for r in rows if r['kind'] != 'split']
kinds = collections.Counter(r['kind'] for r in rows)
pairs = collections.Counter((r['text'] or '_', r['ocr'] or '_') for r in rows)
withN = collections.Counter((r['kind'], 'N as text' if r['n1825'] == r['text'] else 'N as print' if r['n1825'] == r['ocr']
                             else 'N other' if r['n1825'] is not None else 'no N') for r in rows)
rep = {'gaps between words in the text': base['gaps'], 'gaps whose two words both OCRs read as the text': base['both'],
       'OCRs disagree': base['ocr disagree'], 'OCRs disagree, neither as text': base['ocr disagree, neither as text'],
       'agree with text': base['agree'],
       'candidates': len(rows), 'by kind': dict(kinds), 'by vol': dict(collections.Counter(r['vol'] for r in rows)),
       'pairs (text, print)': {'%s %s' % k: v for k, v in pairs.most_common()},
       'with 1825': {'%s / %s' % k: v for k, v in withN.most_common()}}
json.dump({'report': rep, 'rows': rows, 'split': split}, open(os.path.join(D, 'punct.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(rep, indent=1, ensure_ascii=False))
