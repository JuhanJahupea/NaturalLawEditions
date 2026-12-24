# QC of Lobban's text of Kames's Principles of Equity (1778) against four witnesses: the 1778 print (djvu OCR of the ECCO films,
# both volumes, read page by page on the leaves data.json gives each unit), P; the same page images read by Tesseract 5
# (tools/transcription/keq_tess.py), Q; the "new edition" of 1825 (djvu OCR of the Google copy, principlesequit00kamegoog), N; and
# the second edition, 1767 (ECCO-TCP keyed text K057664.000), T. The Preliminary Discourse and the Notandum Bene are of 1767: for
# them the 1767 film stands in for the 1778 print.
# Usage: python3 tools/transcription/keq_qc.py work/kames_equity
# Writes work/kames_equity/qc.json: per unit and note the share of its words matched in each witness; the places where the print
# (P) and one other witness (Q, N 1825, T 1767) read the same one or two words against the XML (agree); those where only N and T
# agree (agreeNT); the places where the print alone reads another form of the same word (spellP). An item whose XML word is in
# none of the witnesses and not elsewhere in the text is marked odd. printOnly: P alone, in known words (mostly OCR noise).
# Words: lower case, long s read as s; for the OCR of the films, s and f are one letter.
import collections, difflib, html, json, os, re, sys

D = sys.argv[1]
DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
FILMS = {'1767': 'bim_eighteenth-century_principles-of-equity_kames-henry-home-lord_1767',
         'I': 'bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_1',
         'II': 'bim_eighteenth-century_principles-of-equity-th_kames-henry-home-lord_1778_2'}
N25 = 'principlesequit00kamegoog'


def fold(t):
    return t.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")


def words(t): return re.findall(r"[a-z]+", fold(t))


def fs(w): return w.replace('s', 'f')


def plain(h):
    h = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', h)
    return html.unescape(re.sub(r'<[^>]+>', ' ', h))


CVOC = collections.Counter()
for s in DATA['sections']:
    CVOC.update(words(plain(s['html'])))
    for n in s['notes']: CVOC.update(words(plain(n['html'])))
FVOC = {fs(w) for w in CVOC}


def ocr_words(t):
    """The OCR's words. A hyphen before a space ("law- ſuits", "in- tended": the OCR keeps compounds and line ends alike) joins
    the two parts when the joined word is in the text, or when one part is not; otherwise the parts stay two words."""
    t = fold(html.unescape(t))
    t = re.sub(r'([a-z])[-¬]\s+([a-z])', '\\1\x01\\2', t)
    out = []
    for tok in re.findall(r'[a-z\x01]+', t):
        parts = [x for x in tok.split('\x01') if x]
        if not parts: continue
        cur = parts[0]
        for b in parts[1:]:
            j = cur + b
            if fs(j) in FVOC or not (fs(cur) in FVOC and fs(b) in FVOC): cur = j
            else: out.append(cur); cur = b
        out.append(cur)
    return out


def ocr_words_pos(elems):
    """ocr_words over a leaf's WORD elements, with the elements each word comes from: [(word, [element indices])]."""
    s = []; own = []
    for k, t in enumerate(elems):
        f = fold(html.unescape(t))
        if k: s.append(' '); own.append(None)
        s.append(f); own += [k] * len(f)
    t = ''.join(s)
    t = re.sub(r'([a-z])[-¬]\s+([a-z])', lambda m: m.group(1) + '\x01' * (len(m.group(0)) - 2) + m.group(2), t)
    out = []
    for m in re.finditer(r'[a-z\x01]+', t):
        parts = [(p.group(), m.start() + p.start(), m.start() + p.end()) for p in re.finditer(r'[a-z]+', m.group())]
        if not parts: continue
        cur, a, b = parts[0]
        for w, a2, b2 in parts[1:]:
            j = cur + w
            if fs(j) in FVOC or not (fs(cur) in FVOC and fs(w) in FVOC): cur, b = j, b2
            else: out.append((cur, a, b)); cur, a, b = w, a2, b2
        out.append((cur, a, b))
    return [(w, sorted({own[i] for i in range(a, b) if own[i] is not None})) for w, a, b in out]


POSL = {}   # (film, leaf) -> the element indices of each word of P[film][leaf]


def leaves(name):
    x = open(os.path.join(D, 'ia', name + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for lf, p in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
        el = re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p)
        wp = ocr_words_pos(el)
        assert [w for w, _ in wp] == ocr_words(' '.join(el)), (name, lf)
        POSL[(name, lf)] = [e for _, e in wp]
        out.append([w for w, _ in wp])
    return out


def tcp():
    x = open(os.path.join(D, 'tcp', 'K057664.000.xml'), encoding='utf-8').read()
    x = x[x.find('<text'):]
    x = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', x)
    x = re.sub(r'<[^>]+>', ' ', x)
    return words(html.unescape(x))


P = {v: [[fs(w) for w in L] for L in leaves(n)] for v, n in FILMS.items()}


def tess(vol):
    d = os.path.join(D, 'tess', vol); out = {}
    for f in os.listdir(d):
        if f.endswith('.txt'): out[int(f[:-4])] = [fs(w) for w in ocr_words(open(os.path.join(d, f), encoding='utf-8').read())]
    return out


Q = {v: tess(v) for v in FILMS}
NL = leaves(N25); N = [w for L in NL for w in L]
T = tcp()
VOC = collections.Counter(N) + collections.Counter(T) + collections.Counter(w for v in P for L in P[v] for w in L)


def index(W):
    ix = collections.defaultdict(list)
    for i in range(len(W) - 4): ix[tuple(W[i:i + 5])].append(i)
    return ix


IN, IT = index(N), index(T)


def locate(uw, W, ix, pos=None):
    """The window of W that best matches the words uw: near pos, or where most of its 5-grams fall."""
    hits = collections.Counter()
    for i in range(len(uw) - 4):
        for j in ix.get(tuple(uw[i:i + 5]), [])[:3]: hits[(j - i) // 500] += 1
    starts = ([max(0, pos - 1500)] if pos is not None else []) + [max(0, k * 500 - 1000) for k, _ in hits.most_common(2)]
    best = None
    for start in starts:
        win = W[start:start + len(uw) * 2 + 3000]
        sm = difflib.SequenceMatcher(None, uw, win, autojunk=False)
        bl = [b for b in sm.get_matching_blocks() if b.size >= 3]
        got = sum(b.size for b in bl)
        if best is None or got > best[0]: best = (got, start, bl)
        if got / max(1, len(uw)) > 0.7: break
    if not best or not best[2]: return None
    got, start, bl = best
    return start + bl[0].b, start + bl[-1].b + bl[-1].size, got / max(1, len(uw))


def diffs(uw, W, conv=lambda x: x, pos=None):
    """Replace, delete and insert operations of one or two words: {(i1, i2): words of W}. Those between two runs of at least
    three equal words are clean (CLEAN, for the print). pos, if given, takes the place of each in W: {(i1, i2): (j1, j2)}."""
    cw = [conv(x) for x in uw]
    sm = difflib.SequenceMatcher(None, cw, W, autojunk=False)
    out = {}; ops = sm.get_opcodes()
    for k, (tag, i1, i2, j1, j2) in enumerate(ops):
        key = None
        if tag == 'replace' and i2 - i1 <= 2 and j2 - j1 <= 2: key = (i1, i2); out[key] = W[j1:j2]
        if tag == 'delete' and i2 - i1 <= 2: key = (i1, i2); out[key] = []
        if tag == 'insert' and j2 - j1 <= 2: key = (i1, i1); out[key] = W[j1:j2]
        if key and pos is not None: pos[key] = (j1, j2)
        if key and 0 < k < len(ops) - 1 and ops[k - 1][0] == ops[k + 1][0] == 'equal' and \
                ops[k - 1][2] - ops[k - 1][1] >= 3 and ops[k + 1][2] - ops[k + 1][1] >= 3:
            CLEAN.add(key)
    return out, sum(b.size for b in sm.get_matching_blocks()) / max(1, len(uw))


CONF = set('hb tf ec nu il rt fl ft ao cr ce ri in ni rn mn'.split())


def ocr_like(a, b):
    """An OCR slip of one letter, or the loss of a first letter ("still" read "till")."""
    if a[1:] == b or a[:-1] == b: return True
    if len(a) != len(b): return False
    d = [(x, y) for x, y in zip(a, b) if x != y]
    return len(d) == 1 and (d[0][0] + d[0][1] in CONF or d[0][1] + d[0][0] in CONF)


out = {'units': {}, 'agree': [], 'agreeNT': [], 'odd': [], 'spellP': [], 'printOnly': []}
RVOC = FVOC | {fs(w) for w in T}   # known words: the XML's and the 1767 text's
CLEAN = set()
def skel(t):
    """A word with the period's variable spellings levelled: judg(e)ment, en-/in-, em-/im-, -'d/-ed, -ise/-ize, -our/-or, shew/show,
    alledge/allege, ae/e, cloath/cloth, -iencies/-iences, farther/further. In the film's letters (s read as f)."""
    t = fs(t).replace(' ', '')
    for a, b in (('judgement', 'judgment'), ('acknowledgement', 'acknowledgment'), ('alledg', 'alleg'), ('fhew', 'fhow'),
                 ('cloath', 'cloth'), ('iencief', 'iencef'), ('farther', 'further'), ('ae', 'e'), ('oe', 'e')):
        t = t.replace(a, b)
    t = re.sub(r'^(un|re)?(in|en)', r'\1en', t); t = re.sub(r'^(un|re)?(im|em)', r'\1em', t)
    t = re.sub(r'([a-z])d$', lambda m: m.group(1) + 'd' if m.group(1) == 'e' else m.group(1) + 'ed', t)
    t = re.sub(r'if(e|ed|ef|ing|ation)$', r'iz\1', t); t = re.sub(r'our$', 'or', t); t = re.sub(r'our(f|ed|ing|able)$', r'or\1', t)
    return t


def spelling(c, w):
    """The print alone reads another spelling of the same word ("judgement", "intitle", "convey'd")."""
    a, b = fs(' '.join(c)), ' '.join(w)
    if not w or a.replace(' ', '') == b.replace(' ', ''): return False
    return skel(a) == skel(b)



posN = posT = None
for s in DATA['sections']:
    vol = s['pages'][0]['vol'] if s['pages'] else None
    lv = sorted({p['leaf'] for p in s['pages']})
    win = []; qwin = []; wpos = []
    if vol and lv:
        for L in range(max(0, lv[0] - 1), min(len(P[vol]), lv[-1] + 2)):
            win += P[vol][L]; qwin += Q[vol].get(L, []); wpos += [(L, e) for e in POSL[(FILMS[vol], L)]]
    parts = [('t', s['html'])] + [('n%d' % k, n['html']) for k, n in enumerate(s['notes'])]
    rec = {}
    for part, h in parts:
        uw = words(plain(h))
        if len(uw) < 4: continue
        CLEAN.clear(); pp = {}; dp, sp = diffs(uw, win, fs, pp) if win else ({}, 0); cleanP = set(CLEAN)
        dq, sq = diffs(uw, qwin, fs) if qwin else ({}, 0)
        rn = locate(uw, N, IN, posN if part != 't' else posN)
        rt = locate(uw, T, IT, posT)
        if part == 't':
            if rn and rn[2] > 0.5: posN = rn[0]
            if rt and rt[2] > 0.5: posT = rt[0]
        dn, sn = diffs(uw, N[rn[0]:rn[1]]) if rn and rn[2] > 0.4 else ({}, 0)
        dt, st = diffs(uw, T[rt[0]:rt[1]]) if rt and rt[2] > 0.4 else ({}, 0)
        rec[part] = {'P': round(sp, 2), 'Q': round(sq, 2), 'N': round(sn, 2), 'T': round(st, 2)}
        for key in set(dp) | set(dn) | set(dt):
            c = uw[key[0]:key[1]]
            if all(len(x) == 1 for x in c + dp.get(key, [])): continue   # a letter of the OCR's noise
            got = {}
            if key in dp: got['P'] = dp[key]
            if key in dq: got['Q'] = dq[key]
            if key in dn: got['N'] = [fs(x) for x in dn[key]]
            if key in dt: got['T'] = [fs(x) for x in dt[key]]
            if 'P' in got and (got.get('N') == got['P'] or got.get('T') == got['P'] or got.get('Q') == got['P']):
                wit = ''.join(k for k in 'PQNT' if got.get(k) == got['P'])
                item = {'unit': s['id'], 'part': part, 'C': ' '.join(c), 'W': ' '.join(dn[key] if 'N' in wit else dt[key] if 'T' in wit else got['P']), 'by': wit,
                        'N': ' '.join(dn.get(key, c)) if sn else '', 'T': ' '.join(dt.get(key, c)) if st else '',
                        'Nside': 'P' if 'N' in wit else ('X' if sn and key not in dn else '?'),
                        'ctx': ' '.join(uw[max(0, key[0] - 6):key[1] + 6]), 'spell': spelling(c, got['P'])}
                out['agree'].append(item)
                if any(VOC[w] == 0 and VOC[fs(w)] == 0 and CVOC[w] <= 1 for w in c): out['odd'].append(item)
            elif 'P' in got and spelling(c, got['P']):
                out['spellP'].append({'unit': s['id'], 'part': part, 'C': ' '.join(c), 'W': ' '.join(got['P']),
                                      'Q': ' '.join(got.get('Q', [])), 'N': ' '.join(got.get('N', [])), 'T': ' '.join(got.get('T', [])),
                                      'ctx': ' '.join(uw[max(0, key[0] - 6):key[1] + 6])})
            elif 'P' in got and key in cleanP and all(len(x) > 1 and x in RVOC for x in got['P']) and \
                    fs(''.join(c)) != ''.join(got['P']) and not (len(c) == 1 == len(got['P']) and ocr_like(fs(c[0]), got['P'][0])):
                # the print alone, in known words: with the 1825 copy on the XML's side (XN) or not
                # where on the film: the leaf and the WORD elements of the print's words, or of the words either side of the gap
                j1, j2 = pp[key]; gap = j1 == j2
                at = [wpos[j] for j in (range(j1, j2) if not gap else (j1 - 1, j1)) if 0 <= j < len(wpos)]
                out['printOnly'].append({'unit': s['id'], 'part': part, 'C': ' '.join(c), 'W': ' '.join(got['P']),
                                         'by': 'XN' if sn and key not in dn else '', 'T': ' '.join(dt.get(key, [])) if key in dt else '',
                                         'ctx': ' '.join(uw[max(0, key[0] - 6):key[1] + 6]), 'ix': [key[0], key[1]],
                                         'vol': vol, 'gap': gap, 'at': [[L, e] for L, e in at]})
            elif 'N' in got and 'T' in got and got['N'] == got['T'] and got['N']:
                out['agreeNT'].append({'unit': s['id'], 'part': part, 'C': ' '.join(c), 'W': ' '.join(dn[key]),
                                       'ctx': ' '.join(uw[max(0, key[0] - 6):key[1] + 6])})
    out['units'][s['id']] = rec
json.dump(out, open(os.path.join(D, 'qc.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k in 'PQNT':
    v = [r[k] for u in out['units'].values() for p, r in u.items() if p == 't']
    w = [r[k] for u in out['units'].values() for p, r in u.items() if p != 't']
    print('%s: text mean %.3f (%d units, %d under 0.5); notes mean %.3f (%d)' % (k, sum(v) / len(v), len(v), sum(x < 0.5 for x in v),
                                                                             sum(w) / max(1, len(w)), len(w)))
print('agree', len(out['agree']), collections.Counter(i['by'] for i in out['agree']), 'agreeNT', len(out['agreeNT']), 'odd', len(out['odd']))
print('agree with Q', collections.Counter((i['by'], i['Nside']) for i in out['agree'] if 'Q' in i['by']))
print('spellP', len(out['spellP']), 'printOnly', len(out['printOnly']), collections.Counter(i['by'] for i in out['printOnly']))
