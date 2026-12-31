# pei_1683.py: Pufendorf, Einleitung zu der Historie (Frankfurt am Main 1682) against the prints "zum andernmal gedruckt und
# verbessert" of 1683 and 1684 (changes job 14, TRIAGE J28 item 15.2).
# Usage: python3 -I tools/transcription/pei_1683.py cands    the collation, its counts and the reader batches
#        python3 -I tools/transcription/pei_1683.py write    after the readings: layers/changes-1683.json and its marks in data.json
# Witnesses: the djvu OCR of four BSB copies on archive.org (Tesseract, deu+Fraktur):
#   P82  11343463bsb  Frankfurt 1682 (Passau copy): the base print, a control for the OCR
#   I83  10408178bsb  Frankfurt 1683, BSB Eur. 611: title "Zum andernmal gedruckt und verbessert", but the sheets of 1682
#   R83  10618375bsb  Frankfurt 1683, BSB Eur. 612: a new setting with a revised text
#   R84  11246842bsb  Frankfurt 1684 (Augsburg copy): another new setting of the revised text, page for page with 1682
# Each unit's text (text.json) is aligned word by word with the body of each witness (mil_collate.align): words folded (umlauts
# and accents dropped; long s, s and f one letter; u/v, i/j; the tilde of an abbreviation written out: ẽ en, ñ nn, ď der). The
# OCR words in the outer margin (the side notes) are left out by their position. A place is a difference of words between the
# text and R83 or R84. Differences of spelling only (spell(): abbreviations, doubled letters, h, ck, tz, y, umb, a final e, word
# division) are counted, not listed. A place where R83 and R84 read the same other words, words of the collection, and the 1682
# OCR (P82) does not read them, is taken from the OCR; other places where one of them reads other real words are read on crops
# of the lines of 1682 (P82), 1683 (R83) and 1684 (R84) by Claude Sonnet (READ_1683_PROMPT_PEI.md); Claude Opus reads a sample
# of the places taken from the OCR the same way.
import collections, difflib, glob, html, json, os, random, re, shutil, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc

ROOT = mc.ROOT
ED = 'pufendorf-einleitung-1682'
EDD = os.path.join(ROOT, 'editions', ED)
W = os.path.join(ROOT, 'work', 'pufendorf_einleitung')
R = os.path.join(W, 'later')
WIT = {'P82': ('11343463bsb', os.path.join(W, 'ocr', '11343463bsb_djvu.xml')),
       'I83': ('10408178bsb', os.path.join(W, 'ia_10408178bsb', '10408178bsb_djvu.xml')),
       'R83': ('10618375bsb', os.path.join(W, 'ia_10618375bsb', '10618375bsb_djvu.xml')),
       'R84': ('11246842bsb', os.path.join(W, 'ocr', '11246842bsb_djvu.xml'))}
YEAR = {'P82': '1682', 'I83': '1683 (Eur. 611)', 'R83': '1683', 'R84': '1684'}
LINK = 'https://archive.org/details/{item}/page/n{leaf}/mode/1up'
DTAIMG = os.path.join(W, 'scans', 'full', 'PEI82', 'p%04d.jpg')
TOK = re.compile(r'(?:[^\W_]|[\u0300-\u036f])+')
TILDE = {'e': 'en', 'a': 'an', 'o': 'on', 'u': 'un', 'i': 'in', 'n': 'nn', 'm': 'mm'}


def fold(w, tilde=None):
    """The form in which words are compared. tilde: the letter a tilde over a vowel stands for (default n: ẽ en; "m": ẽ em)."""
    w = unicodedata.normalize('NFD', w)
    w = re.sub(r'([a-zA-Z])\u0303', lambda m: (m.group(1).lower() + tilde) if tilde and m.group(1).lower() in 'aeiou'
               else TILDE.get(m.group(1).lower(), m.group(1)), w)
    w = re.sub(r'([dD])\u030c', r'\1er', w)
    w = ''.join(c for c in w if not unicodedata.combining(c)).lower()
    w = w.replace('ſ', 's').replace('ꝛ', 'r').replace('ß', 'ss').replace('æ', 'ae').replace('œ', 'oe')
    return w.replace('s', 'f').replace('v', 'u').replace('j', 'i')


def tokens(text):
    """[(folded token, start, end)] of a reading text."""
    return [(fold(m.group()), m.start(), m.end()) for m in TOK.finditer(text)]


# ---------- spelling: the differences a resetting makes
ABBR = {'u': 'und', 'unn': 'und', 'un': 'und', 'dz': 'daff', 'wz': 'waf', 'ao': 'anno', 'an': 'anno', 'a': 'anno', 'anno': 'anno',
        'nit': 'nicht'}
VOW = set('aeiouy')
CUT2 = {'sp', 'hr', 'hn', 'gr'}   # two-letter abbreviations of the print (skeletons): "des Sp. Reichs", "deß Span. Reichs"


def skel(w):
    w = ABBR.get(w, w)
    w = w.replace('uu', 'w')                       # Cromwel Cromvvel (vv folded to uu)
    w = re.sub(r'^dr(?=au|an|in|um|ue)', 'dar', w)  # drauf darauf
    w = w.replace('ligkeit', 'lichkeit').replace('bt', 'pt')   # Geschickligkeit Geschicklichkeit, behaubten behaupten
    w = re.sub(r'(?<=[a-z])h', '', w)              # kahm kam, Guth Gut, wohl wol (an h after a letter)
    w = w.replace('ck', 'k').replace('c', 'k').replace('tz', 'z').replace('dt', 't').replace('ae', 'a').replace('ph', 'f')
    w = w.replace('ay', 'ei').replace('ey', 'ei').replace('ai', 'ei').replace('y', 'i').replace('ie', 'i')
    w = w.replace('mpt', 'mt').replace('qu', 'kw')
    w = re.sub(r'mb(?=[^aeiou]|$)', 'm', w)        # umb, wiederumb, darumb
    w = re.sub(r'd(?=[^aeiou]|$)', 't', w)         # Brod Brodt, tödtlich todlich
    w = re.sub(r'(.)\1+', r'\1', w)                # doubled letters
    return w


def vowel(a, b):
    """a and b (skeletons) differ in one vowel inside a word of six letters or more (not in its last two letters): ältister
    ältester, erwählet erwehlet, Jtaliener Italianer."""
    if len(a) != len(b) or len(a) < 6: return False
    d = [i for i in range(len(a)) if a[i] != b[i]]
    return len(d) == 1 and d[0] < len(a) - 2 and a[d[0]] in VOW and b[d[0]] in VOW


def spell(tt, wt):
    """True if the two runs of folded words differ only in spelling, abbreviation or word division."""
    if not tt or not wt: return False
    a = [skel(x) for x in tt]; b = [skel(x) for x in wt]
    A, B = ''.join(a), ''.join(b)
    if A == B: return True
    A0, B0 = ''.join(ABBR.get(x, x) for x in tt), ''.join(ABBR.get(x, x) for x in wt)
    if skel(A0) == skel(B0) or skel(''.join(tt)) == skel(''.join(wt)): return True   # word division: zu halten, zuhalten
    if abs(len(A0) - len(B0)) <= 1 and skel(A0.replace('e', '')) == skel(B0.replace('e', '')): return True   # Friedrich Friederich
    if re.sub(r'e(?=\W|$)', '', ' '.join(a)) == re.sub(r'e(?=\W|$)', '', ' '.join(b)): return True   # a final e: Reich Reiche
    if len(tt) == len(wt) and all(x == y or vowel(x, y) or (len(x) >= 3 and (y.startswith(x) or x.startswith(y)) and min(len(x), len(y)) >= 0.5 * max(len(x), len(y)))
                                  or (min(x, y, key=len) in CUT2 and max(x, y, key=len).startswith(min(x, y, key=len)))
                                  for x, y in zip(a, b)): return True   # cut short: Christl. Christliche, Reform. Reformirten, Sp. Span.
    if vowel(A, B): return True
    return A.replace('e', '') == B.replace('e', '') and abs(len(A) - len(B)) <= 1


def ocr_cut(tt, wt):
    """The OCR reading is the text's word with letters lost at its start or end (both prints' OCR lose a large initial)."""
    if len(wt) != 1 or len(tt) != 1: return False
    a, b = tt[0], wt[0]
    return len(b) >= 2 and b != a and (a.endswith(b) or a.startswith(b)) and len(a) - len(b) <= 2


# ---------- the witnesses
class Witness(mc.Witness):
    """mil_collate's Witness with this edition's token stream: words in the outer margin left out, combining marks kept in the
    word, words divided at a line end (- or ⸗) joined where the joined form is a known word."""
    def __init__(self, key, vocab):
        item, path = WIT[key]
        super().__init__(path, item, os.path.join(W, 'later', 'img_' + key), key)
        toks = []
        for lf in range(len(self.leaves)):
            lines = self.leaves[lf][2]; body = self.body[lf]
            longl = [lines[li] for li in body if len(lines[li]) >= 4]
            if not longl: continue
            right = sorted(l[-1][1][2] for l in longl)[len(longl) // 2]; left = sorted(l[0][1][0] for l in longl)[len(longl) // 2]
            wd = max(1, right - left)
            for li in body:
                for wi, (w, b) in enumerate(lines[li]):
                    if b[0] > right + 0.02 * wd or b[2] < left - 0.08 * wd: continue
                    for m in TOK.finditer(w): toks.append((fold(m.group()), lf, li, wi))
        out = []; i = 0
        while i < len(toks):
            t = toks[i]; w = self.leaves[t[1]][2][t[2]][t[3]][0]
            if i + 1 < len(toks) and re.search(r'[-⸗=¬:]\W*$', w) and (toks[i + 1][1], toks[i + 1][2]) != (t[1], t[2]) \
                    and fold(TOK.findall(w)[-1]) == t[0] and vocab.get(t[0] + toks[i + 1][0], 0) > 0:
                n = toks[i + 1]; out.append((t[0] + n[0], t[1], t[2], t[3], n[1], n[2], n[3])); i += 2; continue
            out.append(t); i += 1
        self.toks = out; self.words = [t[0] for t in out]
        self.ix = collections.defaultdict(list)
        for i in range(len(self.words) - 4): self.ix[tuple(self.words[i:i + 5])].append(i)


def vocabulary():
    V = collections.Counter()
    for f in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
        p = os.path.join(ROOT, 'editions', f, 'text.json')
        if not os.path.exists(p): continue
        X = json.load(open(p, encoding='utf-8'))
        lang = json.load(open(os.path.join(ROOT, 'editions', f, 'edition.json'), encoding='utf-8')).get('lang', '')
        if lang != 'de' and f != ED: continue
        for u in X['units']:
            for t in [u.get('text', ''), u.get('margin', '')] + [n.get('text', '') for n in u.get('notes', [])]:
                V.update(x[0] for x in tokens(t))
    return V


def units():
    TX = json.load(open(os.path.join(EDD, 'text.json'), encoding='utf-8'))
    return [u for u in TX['units'] if u['div'] in ('Ded', 'Vorr', 'C')]


def page_of(u, a):
    """The 1682 page (scan, printed) that holds offset a of the unit's text."""
    pg = (u['pages'][0]['scan'], u['pages'][0]['printed'])
    for off, vol, scan, pr in u.get('pb', []):
        if off <= a: pg = (scan, pr)
    return pg


def real(wt, V):
    return bool(wt) and all(V.get(w, 0) > 0 or w.isdigit() for w in wt)


def anchor_reading(al, Wk, s, e):
    """The words of witness Wk between the text tokens s-1 and e (both matched; s = 0 or e = end of the text count as matched
    where the other side is): '=' if they are the text's, a list of folded words, or '?' where an anchor is not matched."""
    if al is None: return '?'
    m = al[3]
    if s > 0 and (s - 1) not in m: return '?'
    if e not in m: return '?'
    j1 = m[s - 1] + 1 if s > 0 else m[e] - e
    j2 = m[e]
    if j2 < j1 or j1 < 0: return '?'
    return list(Wk.words[j1:j2])


def align(T, Wk, least=0.2):
    """mil_collate.align with a lower least share (0.2 for 0.4): the OCR of some chapters of R83 and R84 is poor, and their
    units are found by locate() all the same."""
    r = mc.locate(T, Wk)
    if not r or r[2] < least: return None
    a0, a1, _ = r
    sm = difflib.SequenceMatcher(None, T, Wk.words[a0:a1], autojunk=False)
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


def widen(al, s, e, T, n=3):
    """The span s..e widened (n tokens at most each side) until both neighbours are matched in alignment al."""
    m = al[3] if al else {}
    for _ in range(n):
        if s == 0 or (s - 1) in m: break
        s -= 1
    for _ in range(n):
        if e >= len(T) or e in m: break
        e += 1
    return s, e


SMALLOP = 4


def collate(V, Ws):
    """The places where R83 or R84 differ from the text. Each small difference of one print (four words or fewer on either
    side) is a place; its span is widened until both prints have matched words on either side, and every witness is read there
    (the words between those neighbours). A larger difference of one print is a place 'long' unless the other print reads the
    text there (then the OCR of the first lost the place)."""
    places = []; share = collections.defaultdict(list)
    for u in units():
        text = u['text']; tk = tokens(text); T = [t[0] for t in tk]
        if len(T) < 6: continue
        al = {k: align(T, Ws[k]) for k in Ws}
        for k in al: share[k].append(al[k][0] if al[k] else 0)
        got = {}
        for k, o in (('R83', 'R84'), ('R84', 'R83')):
            if not al[k]: continue
            for tag, i1, i2, j1, j2 in al[k][1]:
                small = i2 - i1 <= SMALLOP and j2 - j1 <= SMALLOP
                s, e = widen(al[o], i1, i2, T)
                s, e = widen(al[k], s, e, T)
                if e >= len(T): continue
                if not small:
                    ro = anchor_reading(al[o], Ws[o], i1, i2)
                    if ro == '=' or (isinstance(ro, list) and spell(T[i1:i2], ro)): continue   # the OCR of k lost the place
                    s, e = i1, i2
                key = (s, e)
                if any(a < e and s < b or (a == b == s == e) for a, b in got): 
                    # an overlapping place is already taken: keep the smaller span
                    old = [(a, b) for a, b in got if a < e and s < b or (a == b == s == e)]
                    if all(b - a <= e - s for a, b in old): continue
                    for x in old: del got[x]
                got[key] = small
        for (s, e), small in sorted(got.items()):
            rd = {k: anchor_reading(al[k], Ws[k], s, e) for k in Ws}
            tt = T[s:e]
            for k in rd:
                if isinstance(rd[k], list) and rd[k] == tt: rd[k] = '='
                if isinstance(rd[k], list) and len(rd[k]) > len(tt) + 6: rd[k] = '?'   # the OCR runs on into other lines
            if s < e: a, b = tk[s][1], tk[e - 1][2]
            else: a = b = tk[s - 1][2] if s > 0 else 0
            js = {}
            for k in ('R83', 'R84'):   # the stream words of the place, between its anchors
                if al[k] and (s == 0 or (s - 1) in al[k][3]) and e in al[k][3]:
                    j1 = al[k][3][s - 1] + 1 if s > 0 else al[k][3][e] - e; j2 = al[k][3][e]
                    if 0 <= j1 <= j2: js[k] = (j1, j2)
            c = {'unit': u['id'], 'i1': s, 'i2': e, 'at': [a, b], 'text': text[a:b], 'tt': tt, 'j': js,
                 'before': text[tk[max(0, s - 4)][1]:tk[s - 1][2]] if s > 0 else '',
                 'after': text[tk[e][1]:tk[min(len(tk), e + 4) - 1][2]] if e < len(tk) else '',
                 'rd': rd, 'page': page_of(u, a), 'near': T[max(0, s - 1):s] + T[e:e + 1]}
            for k in rd:   # a signature or a catchword the OCR kept, or the word before or after read twice
                if isinstance(rd[k], list) and rd[k] != tt:
                    r = [w for w in rd[k] if w in tt or w in ABBR or not (re.fullmatch(r'[a-z]|[ivxl]{2,5}', w) or w in c['near'])]
                    rd[k] = '=' if r == tt else r
            c['class'] = classify(c, V)
            if c['class'] == 'long': c['class'] = long_kind(c, al, Ws, T, V)
            if c['class'] == 'both' and not clean(c, al, Ws): c['class'] = 'both (OCR may have lost words)'
            if c['class'] == 'both' and letters_only(c['tt'], c['rd']['R83']): c['class'] = 'both (a letter the OCR confuses)'
            places.append(c)
    return places, share


def window(al, Wk, s, e, span=8):
    r = near_j(al, s, e, span)
    return list(Wk.words[r[0]:r[1]]) if r else []


def long_kind(c, al, Ws, T, V):
    """A larger difference: 'long (shared words)' where the OCR of both prints has, near the place, a run of two words or more
    in common (words of the collection, three letters or more) that the text does not have there; else 'long (noise)'."""
    s, e = c['i1'], c['i2']
    a = window(al['R83'], Ws['R83'], s, e); b = window(al['R84'], Ws['R84'], s, e)
    near = set(T[max(0, s - 10):e + 10])
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for x in sm.get_matching_blocks():
        run = a[x.a:x.a + x.size]
        new = [w for w in run if w not in near and len(w) >= 3 and V.get(w, 0) > 0]
        if x.size >= 2 and len(new) >= 2: return 'long (shared words)'
    return 'long (noise)'


def lost_between(Wk, j):
    """True if the OCR may have lost a word between stream tokens j-1 and j: on one line, a gap wider than a line's height; on
    two lines, the first ends short of the column's right edge or the second starts right of its left edge."""
    if j <= 0 or j >= len(Wk.toks): return True
    a, b = Wk.toks[j - 1], Wk.toks[j]
    la = (a[4], a[5], a[6]) if len(a) > 4 else (a[1], a[2], a[3])
    lines = Wk.leaves[b[1]][2]
    if (la[0], la[1]) == (b[1], b[2]):
        line = lines[b[2]]; ba, bb = line[la[2]][1], line[b[3]][1]
        lh = max(1, sorted(w[1][3] - w[1][1] for w in line)[len(line) // 2])
        return bb[0] - ba[2] > 1.1 * lh
    edges = getattr(Wk, 'edges', None)
    if edges is None:
        edges = Wk.edges = {}
    for lf in {la[0], b[1]}:
        if lf in edges: continue
        ls = [Wk.leaves[lf][2][li] for li in Wk.body[lf] if len(Wk.leaves[lf][2][li]) >= 4]
        if not ls: edges[lf] = None; continue
        edges[lf] = (sorted(l[0][1][0] for l in ls)[len(ls) // 2], sorted(l[-1][1][2] for l in ls)[len(ls) // 2])
    ea, eb = edges[la[0]], edges[b[1]]
    if not ea or not eb: return True
    wa = ea[1] - ea[0]; wb = eb[1] - eb[0]
    prev_line = Wk.leaves[la[0]][2][la[1]]
    end = max(w[1][2] for w in prev_line[:la[2] + 1])
    start = min(w[1][0] for w in lines[b[2]][b[3]:b[3] + 1])
    first = b[3] == 0 or all(not re.search(r'\w', w[0]) for w in lines[b[2]][:b[3]])
    last = la[2] == len(prev_line) - 1 or all(not re.search(r'\w', w[0]) for w in prev_line[la[2] + 1:])
    return (last and end < ea[1] - 0.12 * wa) or (first and start > eb[0] + 0.12 * wb) or not first or not last


def clean(c, al, Ws):
    """For a place where both prints read alike: True unless the reading is empty or shorter than the text and the OCR of
    either print may have lost words there."""
    if len(c['rd']['R83']) >= len(c['tt']) and len(c['rd']['R84']) >= len(c['tt']): return True
    for k in ('R83', 'R84'):
        m = al[k][3]
        if c['i2'] not in m: return False
        j2 = m[c['i2']]; j1 = m[c['i1'] - 1] + 1 if c['i1'] > 0 else j2
        if any(lost_between(Ws[k], j) for j in range(j1, j2 + 1)): return False
    return True


def strong(tt, wt, V):
    """A reading of one print that is not likely a fault of its OCR: one to four words, each of three letters or more (or a
    short word the collection has often), each a word of the collection, none a piece of the text's words, no figure."""
    if not wt or len(wt) > 4 or len(tt) > 4: return False
    if any(w.isdigit() or any(ch.isdigit() for ch in w) for w in wt): return False
    tj = ''.join(tt)
    for w in wt:
        if V.get(w, 0) < 2: return False
        if len(w) < 3 and V.get(w, 0) < 200: return False
        if len(w) < len(tj) and w in tj and w not in tt: return False
    a, b = ''.join(tt), ''.join(wt)
    if difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.8 and abs(len(a) - len(b)) <= 1 and len(tt) == len(wt):
        ops = mc.ops_of(a, b)
        if all(o[0] == 'replace' and (a[o[1]:o[2]], b[o[3]:o[4]]) in mc.PAIRS for o in ops): return False
    return True


def classify(c, V):
    tt = c['tt']; rd = c['rd']; r83, r84, p82 = rd['R83'], rd['R84'], rd['P82']
    tm = [fold(m.group(), 'm') for m in TOK.finditer(c['text'])]   # a tilde read as m: nachdẽ nachdem, welchẽ welchem
    diff = {k: r for k, r in (('R83', r83), ('R84', r84)) if isinstance(r, list) and not spell(tt, r) and not spell(tm, r)}
    if not diff:
        return 'spelling' if any(isinstance(r, list) for r in (r83, r84)) else 'none'
    if any(ch.isdigit() for x in tt for ch in x) or any(ch.isdigit() for r in diff.values() for x in r for ch in x):
        if len(diff) == 2 and r83 == r84 and p82 != r83: return 'figure (both)'
        if len(diff) == 2 and same_digit(tt, r83, r84): return 'figure (both)'
        return 'figure'
    if len(tt) > 4 or any(len(r) > 4 for r in diff.values()): return 'long'
    if isinstance(p82, list) and any(p82 == r or spell(p82, r) for r in diff.values()): return '1682 OCR too'
    if all(ocr_cut(tt, r) for r in diff.values()): return 'noise'
    if len(diff) == 2:
        if r83 == [] and r84 == []: return 'both'                     # left out in both (clean() decides whether the OCR lost it)
        if lost_letters(tt, r83) or lost_letters(tt, r84): return 'noise'
        if (r83 == r84 or spell(r83, r84)) and real(r83, V) and real(r84, V) and all(len(w) >= 2 for w in r83 + r84): return 'both'
        if r83 == r84 and tt and all(len(w) >= 4 for w in r83) and not letters_only(tt, r83): return 'both (not words of the collection)'
        if common(tt, r83, r84, V) or common(tt, r84, r83, V): return 'two readings (a word in common)'
        return 'noise'
    k = next(iter(diff)); o = 'R84' if k == 'R83' else 'R83'
    if rd[o] == '=' or (isinstance(rd[o], list) and spell(tt, rd[o])): return 'one print (the other as 1682)'
    if strong(tt, diff[k], V) and extras(tt, diff[k], V): return 'one print (the other not read)'
    return 'noise'


FRAKTUR = {('f', 'l'), ('l', 'f'), ('r', 't'), ('t', 'r'), ('k', 't'), ('t', 'k'), ('b', 'v'), ('v', 'b'), ('u', 'ii'), ('m', 'in'),
           ('in', 'm'), ('ff', 'll'), ('ll', 'ff'), ('h', 'k'), ('k', 'h'), ('f', 'i'), ('i', 'f'), ('g', 'q'), ('n', 'm'), ('m', 'n'),
           ('u', 'li'), ('li', 'u'), ('b', 'p'), ('p', 'b'), ('r', 'z'), ('z', 'r'), ('c', 'g'), ('g', 'c'), ('d', 'o'), ('o', 'd')}


def lost_letters(tt, r):
    """The OCR lost letters of the text's words: the reading's letters stand in the text's letters in order, and it is shorter
    (nachtheilig "nach ig", endlich "end ich", auszurotten "zurotten"); not where its words are whole words of the text (a word
    left out, as "von von" read "von")."""
    a, b = ''.join(tt), ''.join(r)
    if not b or len(b) >= len(a) or all(w in tt for w in r): return False
    it = iter(a)
    return all(ch in it for ch in b)


def letters_only(tt, r):
    """The reading differs from the text by letters the OCR of Fraktur confuses (mil_collate.PAIRS and FRAKTUR): West Welt,
    Duc due, Cobham Gobham are left to the readers."""
    a, b = ''.join(tt), ''.join(r)
    if len(tt) != len(r) or abs(len(a) - len(b)) > 1: return False
    ops = mc.ops_of(a, b)
    return bool(ops) and all(o[0] == 'replace' and (a[o[1]:o[2]], b[o[3]:o[4]]) in (mc.PAIRS | FRAKTUR) for o in ops) and len(ops) <= 2


def extras(tt, r, V):
    """The words of a reading that the text does not have at the place (by spelling), of three letters or more, words of the
    collection, not a piece of a text word."""
    out = []
    for w in r:
        if len(w) < 3 or V.get(w, 0) == 0: continue
        if any(spell([t], [w]) or ocr_cut([t], [w]) or (len(w) >= 3 and w in t) for t in tt): continue
        out.append(w)
    return out


def common(tt, r, o, V):
    """An extra word of reading r (extras()) that reading o also has, or nearly (letters of the skeletons 75 per cent alike), and
    that is not like a word of the text."""
    for w in extras(tt, r, V):
        for x in o:
            if len(x) < 3: continue
            sx, sw = skel(x), skel(w)
            if sx == sw or difflib.SequenceMatcher(None, sx, sw, autojunk=False).ratio() >= 0.75:
                if not any(difflib.SequenceMatcher(None, skel(t), sx, autojunk=False).ratio() >= 0.75 for t in tt): return True
    return False


def same_digit(tt, a, b):
    """Both prints read the text's one number with the same digit changed (the OCR of figures is poor: one figure that both
    change alike)."""
    nt = [w for w in tt if w.isdigit()]; na = [w for w in a if w.isdigit()]; nb = [w for w in b if w.isdigit()]
    if len(nt) != 1 or not na or not nb: return False
    x, y, z = nt[0], na[-1], nb[-1]
    return len(x) == len(y) == len(z) and any(y[i] == z[i] != x[i] for i in range(len(x)))


def near_j(al, s, e, span=8):
    """Stream indices (j1, j2) of a witness around the text tokens s..e, from the nearest matched words on either side."""
    if al is None: return None
    m = al[3]
    a = next((m[i] for i in range(s - 1, max(-1, s - 1 - span), -1) if i in m), None)
    b = next((m[i] for i in range(e, e + span) if i in m), None)
    if a is None and b is None: return None
    if a is None: a = b - (e - s) - 1
    if b is None: b = a + (e - s) + 1
    return max(0, a), max(a + 1, b + 1)


def crops(c, Ws, als, out, ctx=0, dta=None):
    """One image: the lines of the place in 1682 (P82), 1683 (R83) and 1684 (R84), under red labels; dta: a crop of the DTA
    image of 1682 put first."""
    parts = [('%s   1682 (DTA image)   scan %d' % (c.get('key', ''), dta[0]), dta[1])] if dta else []
    for k in ('P82', 'R83', 'R84'):
        r = near_j(als[k], c['i1'], c['i2'])
        if r is None: continue
        Wk = Ws[k]; j1, j2 = r
        if j2 - j1 > 2 * (c['i2'] - c['i1']) + 30:   # the anchors lie far apart (the OCR lost the place): the lines after the left one
            j2 = j1 + (c['i2'] - c['i1']) + 12
        for lf, im in Wk.crop(range(j1, min(len(Wk.toks), j2)), pad_lines=ctx):
            parts.append(('%s   %s   leaf %d' % (c.get('key', ''), YEAR[k], lf), im))
            c.setdefault('leaf', {})[k] = lf
    if parts: mc.stack(parts, out)
    return bool(parts)


def main_stats():
    V = vocabulary()
    Ws = {k: Witness(k, V) for k in WIT}
    places, share = collate(V, Ws)
    for k in share: print(k, 'mean share', round(sum(share[k]) / len(share[k]), 3), 'units', len(share[k]), 'not aligned', sum(1 for x in share[k] if x == 0))
    print('places', len(places), collections.Counter(c['class'] for c in places))
    return places, Ws, V


READ = os.path.join(R, 'read')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'READ_1683_PROMPT_PEI.md')
TO_READ = ('both (a letter the OCR confuses)', 'both (OCR may have lost words)', 'both (not words of the collection)', 'two readings (a word in common)',
           'long (shared words)', 'one print (the other not read)', 'figure (both)')
PER_AGENT = 22
SAMPLE = 40


def pid(c): return '%s@%d' % (c['unit'], c['at'][0])


def ctx_words(text, a, b, n=7):
    """n words of the text before a and after b."""
    before = text[:a].split()[-n:]; after = text[b:].split()[:n]
    return ' '.join(before), ' '.join(after)


def suspects(places, V):
    """Places where the three OCRs of 1682, 1683 and 1684 read the same real word against the DTA text: a slip of the
    transcription, or a misprint of 1682 that the later prints correct. The readers read 1682 there too."""
    return [c for c in places if c['class'] == '1682 OCR too' and all(isinstance(c['rd'][k], list) for k in ('P82', 'R83', 'R84'))
            and c['rd']['P82'] == c['rd']['R83'] == c['rd']['R84'] and strong(c['tt'], c['rd']['P82'], V) and not letters_only(c['tt'], c['rd']['P82'])]


def fetch(Ws, need):
    """Download the page images of (witness, leaf) from archive.org, four at a time, as mil_collate.Witness.image names them."""
    import concurrent.futures, subprocess, time
    def one(x):
        Wk = Ws[x[0]]; os.makedirs(Wk.imgdir, exist_ok=True)
        fn = os.path.join(Wk.imgdir, '%s_n%d.jpg' % (Wk.prefix, x[1]))
        if os.path.exists(fn) and os.path.getsize(fn) >= 1000: return 0
        url = 'https://archive.org/download/%s/page/n%d_w2000.jpg' % (Wk.item, x[1])
        for t in range(10):
            if subprocess.run(['curl', '-sfL', '--retry', '3', '-o', fn, url]).returncode == 0 and os.path.getsize(fn) >= 1000: return 1
            time.sleep(2 + 2 * t)
        raise RuntimeError('no image: ' + url)
    with concurrent.futures.ThreadPoolExecutor(4) as ex: n = sum(ex.map(one, sorted(need)))
    print('images fetched', n, 'of', len(need))


def cmd_cands():
    V = vocabulary(); Ws = {k: Witness(k, V) for k in WIT}
    places, share = collate(V, Ws)
    T = {u['id']: u for u in units()}
    cnt = collections.Counter(c['class'] for c in places)
    # 1683, BSB Eur. 611: where 1683 (Eur. 612) and 1684 agree against 1682, does it read 1682 or them?
    i83 = collections.Counter()
    for c in places:
        if c['class'] != 'both': continue
        r = c['rd']['I83']
        i83['as 1682' if r == '=' or (isinstance(r, list) and spell(c['tt'], r)) else 'as 1683 and 1684' if isinstance(r, list) and spell(r, c['rd']['R83'])
            else 'not read'] += 1
    sus = suspects(places, V)
    read = [c for c in places if c['class'] in TO_READ]
    rng = random.Random(1683); sample = rng.sample([c for c in places if c['class'] == 'both'], SAMPLE)
    for c in sus: c['ask'] = '1682'
    for c in read + sample: c['ask'] = 'later'
    for d in ('crops', 'in'): shutil.rmtree(os.path.join(READ, d), ignore_errors=True)   # the readers' outputs (out/) stay
    for d in ('crops', 'in', 'out'): os.makedirs(os.path.join(READ, d), exist_ok=True)
    als = {}
    def al_of(uid, k):
        if (uid, k) not in als:
            toks = [t[0] for t in tokens(T[uid]['text'])]
            als[(uid, k)] = align(toks, Ws[k])
        return als[(uid, k)]
    import pei_errata as PE
    TT = json.load(open(os.path.join(EDD, 'text.json'), encoding='utf-8'))['units']
    pages = {p['scan']: p for p in json.load(open(PE.PAGES, encoding='utf-8'))['pages']}
    # errata whose line prints the right reading: the readers read the DTA image and the prints there
    byat = {(c['unit'], c['at'][0], c['at'][1]): c for c in places}
    for r in PE.build():
        if r['status'] != 'reads the correction': continue
        a, b = r['at']; c = byat.get((r['unit'], a, b))
        if c is None:
            toks = tokens(T[r['unit']]['text']); i1 = next(k for k, t in enumerate(toks) if t[1] >= a); i2 = next(k for k, t in enumerate(toks) if t[2] >= b) + 1
            c = {'unit': r['unit'], 'at': [a, b], 'i1': i1, 'i2': i2, 'class': 'erratum', 'text': T[r['unit']]['text'][a:b], 'tt': [], 'rd': {}}
        c['ask'] = '1682'; sus.append(c)
    def item(c):
        u = T[c['unit']]; a, b = c['at']
        img = os.path.join(READ, 'crops', re.sub(r'[^\w.@-]', '_', pid(c)) + '.jpg'); c['key'] = pid(c)
        dta = None
        if c['ask'] == '1682':
            sc, ln = PE.line_of(TT, pages, c['unit'], a); dta = (sc, PE.dta_strip(pages, sc, ln))
        ok = crops(c, Ws, {k: al_of(c['unit'], k) for k in ('P82', 'R83', 'R84')}, img, dta=dta)
        bf, af = ctx_words(u['text'], a, b)
        return {'id': pid(c), 'image': img if ok else None, 'before': bf, 'text': u['text'][a:b], 'after': af, 'ask': c['ask'],
                'page': '1682, p. %s' % page_of(u, a)[1]}
    need = set()
    for c in sus + read + sample:
        for k in ('P82', 'R83', 'R84'):
            r = near_j(al_of(c['unit'], k), c['i1'], c['i2'])
            if r: need |= {(k, lf) for lf, lo, hi in Ws[k].lines_of(range(r[0], min(len(Ws[k].toks), r[1])))}
    fetch(Ws, need)
    sonnet = [item(c) for c in sus + read]; opus = [item(c) for c in sample]
    jobs = []
    for name, model, its in (('s', 'Claude Sonnet', sonnet), ('o', 'Claude Opus', opus)):
        n = max(1, round(len(its) / PER_AGENT)); size = -(-len(its) // n)
        for b in range(n):
            part = its[b * size:(b + 1) * size]
            fi = os.path.join(READ, 'in', '%s%02d.json' % (name, b)); fo = os.path.join(READ, 'out', '%s%02d.json' % (name, b))
            with open(fi, 'w', encoding='utf-8') as f:
                f.write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in part) + '\n]\n')
            jobs.append({'task': 'PEI 1683/1684 %s%02d: Einleitung 1682 against 1683 and 1684, %d places on crops%s' % (
                name, b, len(part), '' if name == 's' else ' (check of places taken from the OCR)'), 'model': model,
                'prompt': 'Read %s and follow it. Input %s, output %s.' % (PROMPT, fi, fo)})
    keep = ['unit', 'at', 'text', 'tt', 'rd', 'page', 'class', 'i1', 'i2']
    with open(os.path.join(R, 'places.json'), 'w', encoding='utf-8') as f:
        json.dump({'counts': cnt, 'I83 at the places of both': i83, 'share': {k: round(sum(v) / len(v), 3) for k, v in share.items()},
                   'places': [dict({k: c[k] for k in keep}, id=pid(c), ask=c.get('ask'), leaf=c.get('leaf')) for c in places
                              if c['class'] not in ('none', 'spelling')]}, f, ensure_ascii=False)
    with open(os.path.join(R, 'jobs.json'), 'w', encoding='utf-8') as f: json.dump(jobs, f, ensure_ascii=False, indent=1)
    print('places', len(places), dict(cnt)); print('I83 at the places of both:', dict(i83))
    print('to read: Claude Sonnet', len(sonnet), '(1682 suspects %d)' % len(sus), 'Claude Opus sample', len(opus), 'agents',
          collections.Counter(j['model'] for j in jobs), 'crops missing', sum(1 for x in sonnet + opus if not x['image']))


# ---------- the layer
LAYER = 'changes-1683'
FIRST_RUN = 247   # places the OCR of both prints confirmed in the first run (work/pufendorf_einleitung/later/readings_round1/).
# Claude Opus read 40 of them (o00, o01): the OCR right at 37 (5 of them spelling only: C.2.15@50, C.8.18@766, C.4.30@1466,
# C.9.5@1315, C.5.22@4370), wrong at 2 (C.8.7@1309, a slip of the transcription; C.5.24@3403, "A." cut as a signature), 1 cut off
# (C.12.29@3431). sample_check() gives the same places against the present run.
OLD_TITLE = 'reading of 1683 and 1684'
DATE = '2026-12-30'


def raw_pieces(Wk):
    """The OCR's own letters of each stream token (parallel to Wk.toks): the part of the OCR word that gave it, the two parts of
    a word divided at a line end joined."""
    if getattr(Wk, 'raw', None) is not None: return Wk.raw
    out = []; seen = collections.Counter()
    for t in Wk.toks:
        w = Wk.leaves[t[1]][2][t[2]][t[3]][0]; ms = TOK.findall(w); k = (t[1], t[2], t[3])
        piece = ms[min(seen[k], len(ms) - 1)] if ms else w; seen[k] += 1
        if len(t) > 4:
            w2 = Wk.leaves[t[4]][2][t[5]][t[6]][0]; m2 = TOK.findall(w2); k2 = (t[4], t[5], t[6])
            piece = (ms[-1] if ms else w) + (m2[min(seen[k2], len(m2) - 1)] if m2 else w2); seen[k2] += 1
        piece = unicodedata.normalize('NFC', piece.replace('ſ', 's').replace('a\u0364', 'ä').replace('o\u0364', 'ö').replace('u\u0364', 'ü'))
        out.append(piece)
    Wk.raw = out
    return out


_FORMS = {}


def forms():
    """folded word -> its most frequent spelling in the German texts of the collection."""
    if not _FORMS:
        C = _FORMS.setdefault('', collections.defaultdict(collections.Counter))
        for f in sorted(os.listdir(os.path.join(ROOT, 'editions'))):
            pth = os.path.join(ROOT, 'editions', f, 'text.json')
            if not os.path.exists(pth): continue
            if json.load(open(os.path.join(ROOT, 'editions', f, 'edition.json'), encoding='utf-8')).get('lang', '') != 'de': continue
            for u in json.load(open(pth, encoding='utf-8'))['units']:
                for m in TOK.finditer(u.get('text', '')): C[fold(m.group())][m.group()] += 1
        _FORMS.update({k: v.most_common(1)[0][0] for k, v in C.items() if k})
    return _FORMS


def spelled(piece):
    """An OCR word in the spelling the collection's German texts give the same folded word most often (the OCR of Fraktur
    reads long s as f and drops umlauts), with the OCR's capital or small first letter; else as the OCR has it."""
    F = forms(); f = F.get(fold(piece))
    if not f or F[''][fold(piece)].get(piece): return piece   # the OCR's own spelling where the collection has it
    cap = piece[:1].isupper() or all(k[:1].isupper() for k in F[''][fold(piece)])   # a name the OCR read small
    return (f[0].upper() if cap else f[0].lower()) + f[1:]


def ocr_words(c, Ws):
    """The 1683 words of a place from its OCR (1684's where 1683's do not fold to the reading), spelled by spelled()."""
    for k in ('R83', 'R84'):
        if k not in c['j']: continue
        j1, j2 = c['j'][k]; pcs = raw_pieces(Ws[k])[j1:j2]
        if [fold(x) for x in pcs] == c['rd'][k] or (not pcs and c['rd'][k] == []): return ' '.join(spelled(x) for x in pcs), k
    return None, None


def ctx(text, a, b, n=5):
    """Offsets of n words before a and after b."""
    lo = a
    for _ in range(n):
        m = re.search(r'\S+\s*$', text[:lo])
        if not m: break
        lo = m.start()
    hi = b
    for _ in range(n):
        m = re.match(r'\s*\S+', text[hi:])
        if not m: break
        hi += m.end()
    return lo, hi


def readings_of():
    """The readings of the readers: {place id: {r83, r84, sure, note, by}}."""
    out = {}
    for f in sorted(glob.glob(os.path.join(READ, 'out', '*.json'))):
        by = 'Claude Opus' if os.path.basename(f).startswith('o') else 'Claude Sonnet'
        for r in json.load(open(f, encoding='utf-8'))['places']: out[r['id']] = dict(r, by=by)
    return out


def sample_check(places, R):
    """The places taken from the OCR that Claude Opus read blind: is the OCR's reading the print's?"""
    byid = {pid(c): c for c in places}; res = collections.Counter(); rows = []
    for rid, r in R.items():
        if r['by'] != 'Claude Opus': continue
        c = byid.get(rid)
        if c is None: res['place gone (text corrected)'] += 1; rows.append((rid, 'place gone')); continue
        if r['r83'] is None or r['r84'] is None: res['not read (cut off)'] += 1; rows.append((rid, 'not read')); continue
        f83 = [fold(m.group()) for m in TOK.finditer(r['r83'])]; f84 = [fold(m.group()) for m in TOK.finditer(r['r84'])]
        ok = all(f == c['rd'][k] or spell(f, c['rd'][k]) or (f == [] and c['rd'][k] == []) for f, k in ((f83, 'R83'), (f84, 'R84')))
        sp = spell(c['tt'], f83) or spell([fold(m.group(), 'm') for m in TOK.finditer(c['text'])], f83)
        key = ('OCR right' if ok else 'OCR wrong') + (', spelling only' if sp else '')
        res[key] += 1; rows.append((rid, key))
    return res, rows


def marginal(Wk, j):
    """Stream token j stands apart on its OCR line, as a side note does: alone there, or more than a line's height from the
    words beside it."""
    t = Wk.toks[j]; line = Wk.leaves[t[1]][2][t[2]]; b = line[t[3]][1]
    lh = max(1, sorted(w[1][3] - w[1][1] for w in line)[len(line) // 2])
    gaps = [b[0] - line[t[3] - 1][1][2]] if t[3] > 0 else []
    gaps += [line[t[3] + 1][1][0] - b[2]] if t[3] + 1 < len(line) else []
    return not gaps or min(gaps) > 1.2 * lh


def doubtful(c, Ws, V, T):
    """Why a place the OCR of both prints confirms is still left out, or None: letters lost in the transcription there ("[?]");
    added words that stand apart on their OCR lines in either print, or match the 1682 side notes at a line end (a side note);
    an added word that begins the next word of the text
    (a catchword); an added short word that is rare in the collection."""
    a, b = c['at']; text = T[c['unit']]['text']
    if '[' in text[max(0, a - 4):b + 4]: return 'a gap in the transcription'
    if a == b or min(len(c['rd'][x]) for x in ('R83', 'R84')) > len(c['tt']):
        for k in ('R83', 'R84'):
            if k in c['j'] and c['j'][k][1] > c['j'][k][0] and all(marginal(Ws[k], j) for j in range(*c['j'][k])): return 'a side note in the OCR'
    if a == b:
        r = c['rd']['R83']; nxt = tokens(text[b:b + 40])
        if nxt and len(r) == 1 and nxt[0][0].startswith(r[0]) and nxt[0][0] != r[0]: return 'a catchword'
        if any(len(w) <= 2 and w not in SHORT for w in r): return 'a short word the collection has seldom'
    if a < b and not c['rd']['R83']:
        if all(len(w) == 1 for w in c['tt']): return 'a single letter the OCR may lose'
        for k in ('R83', 'R84'):
            if k not in c['j']: continue
            j1, j2 = c['j'][k]; near = set(Ws[k].words[max(0, j1 - 6):j1] + Ws[k].words[j2:j2 + 6])
            if any(len(w) >= 5 and w in near for w in c['tt']): return 'the word stands near by in the OCR (a side note, or the OCR\'s order)'
    mg = [x[0] for x in tokens(T[c['unit']].get('margin', ''))]
    like = lambda w: any(w == m or difflib.SequenceMatcher(None, w, m).ratio() >= 0.75 for m in mg)
    for k in ('R83', 'R84'):
        if k not in c['j']: continue
        j1, j2 = c['j'][k]
        new = [j for j in range(j1, j2) if Ws[k].words[j] not in c['tt']]
        if not new or min(len(c['rd'][x]) for x in ('R83', 'R84')) <= len(c['tt']): continue   # a word for a word (Naeser Narses) is no side note
        # the new words, with the words from them to the end (or from the start) of their OCR line: all words of the side notes
        t1, t2 = Ws[k].toks[new[0]], Ws[k].toks[new[-1]]
        if t1[1:3] != t2[1:3]: continue
        line = Ws[k].leaves[t1[1]][2][t1[2]]
        tail = [fold(m.group()) for w in line[t2[3] + 1:] for m in TOK.finditer(w[0])]
        head = [fold(m.group()) for w in line[:t1[3]] for m in TOK.finditer(w[0])]
        words = [Ws[k].words[j] for j in new]
        if all(like(w) for w in words) and (all(like(w) for w in tail if len(w) > 1) or all(like(w) for w in head if len(w) > 1)):
            return 'a side note in the OCR'
        if a == b and (t2[3] == len(line) - 1 or t1[3] == 0) and re.search(r'\w\.$', line[t2[3]][0]): return 'a side note in the OCR'
    return None


SHORT = {'zu', 'in', 'an', 'er', 'es', 'so', 'da', 'ja', 'um', 'im', 'am', 'wo', 'ob', 'de', 'ab', 'od'}


def merge_places(P):
    """Places of one unit no more than two words apart are one item."""
    P = sorted(P, key=lambda c: (c['unit'], c['i1'])); out = []
    for c in P:
        if out and out[-1][-1]['unit'] == c['unit'] and c['i1'] - out[-1][-1]['i2'] <= 2: out[-1].append(c)
        else: out.append([c])
    return out


def cmd_write():
    import pei_errata as PE
    V = vocabulary(); Ws = {k: Witness(k, V) for k in WIT}
    places, share = collate(V, Ws)
    T = {u['id']: u for u in units()}
    RD = readings_of()
    res, rows = sample_check(places, RD)
    byid = {pid(c): c for c in places}
    take = [c for c in places if c['class'] == 'both']
    # a place Claude Opus read: its reading; one it read as spelling only, or as no change, is dropped
    keep = []; dropped = collections.Counter(); drows = []; nw = collections.Counter(); nwrows = []
    for c in take:
        why = doubtful(c, Ws, V, T)
        if why and not RD.get(pid(c)):
            dropped[why] += 1; drows.append((pid(c), why, c['text'], ' '.join(c['rd']['R83']))); continue
        r = RD.get(pid(c))
        if r and r['r83'] is not None and r['r84'] is not None:
            f = [fold(m.group()) for m in TOK.finditer(r['r83'])]
            if spell(c['tt'], f) or f == c['tt']: dropped['read: spelling or no change'] += 1; continue
            c['read'] = r
        if c.get('read'): c['words'] = c['read']['r83'].strip()
        else:
            words, src = ocr_words(c, Ws)
            pcs = raw_pieces(Ws['R83'])[slice(*c['j']['R83'])] if 'R83' in c['j'] else []
            if words is None and not c['rd']['R83'] and pcs:
                # the reading is empty only because single letters were cut as signatures: the OCR has letters there
                dropped['the OCR has single letters there'] += 1; drows.append((pid(c), 'single letters', c['text'], ' '.join(pcs))); continue
            if words is None:   # the OCR word folds otherwise than the reading (a ligature, a line-end division): the reading in
                # the collection's spelling, a capital where the 1682 word or the OCR word has one
                olds = [m.group() for m in TOK.finditer(c['text'])]
                cap = lambda i: any(x[:1].isupper() for x in (olds[i:i + 1] + pcs[i:i + 1]))
                words = ' '.join((lambda f: f[:1].upper() + f[1:] if cap(i) else f)(forms().get(w, w)) for i, w in enumerate(c['rd']['R83']))
                nw['OCR words not found'] += 1; nwrows.append((pid(c), c['text'], words, ' '.join(pcs)))
            c['words'] = words
        keep.append(c)
    # the Errata: their items, and which overlap a place
    ER = PE.build(places)
    eat = collections.defaultdict(list)
    for k, e in enumerate(ER):
        if e['status'] in ('ok', 'reads the correction'): eat[e['unit']].append((e['at'][0], e['at'][1], 'E%d' % (k + 1)))
    p83 = Ws['R83'].page_numbers(); p84 = Ws['R84'].page_numbers()
    items = []; kinds = collections.Counter(); how = collections.Counter()
    for grp in merge_places(keep):
        u = T[grp[0]['unit']]; text = u['text']
        at = []; orr = []; parts = []; errs = []; reps = []; leaf = {}
        for c in grp:
            a, b = c['at']
            words = c['words']; how['read by Claude Opus' if c.get('read') else 'both OCRs'] += 1
            for k in ('R83', 'R84'):
                if k in c['j'] and k not in leaf:
                    j = min(c['j'][k][0], len(Ws[k].toks) - 1); leaf[k] = Ws[k].toks[j][1]
            hit = [e for e in eat.get(u['id'], []) if e[0] < max(b, a + 1) and a < e[1]]
            errs += [e[2] for e in hit]
            old = text[a:b]
            if a == b: parts.append('add “%s”' % words); kinds['added'] += 1
            elif not words: parts.append('leave out “%s”' % old); kinds['dropped'] += 1
            else: parts.append('read “%s” for “%s”' % (words, old)); kinds['changed'] += 1
            if a < b and not hit: at.append(['t', a, b])
            ins = ' ' + words + ('' if a < b or text[a:a + 1] in ' /.,;:)' else ' ')
            if words: orr.append(['t', b, ins])
            reps.append((a, b, ins if a == b else words))
        a0, b0 = ctx(text, grp[0]['at'][0], grp[-1]['at'][1])
        other = ''; pos = a0
        for a, b, w in reps: other += text[pos:a] + w; pos = b
        other = re.sub(r'\s+', ' ', other + text[pos:b0]).strip()
        typ = 'changed in 1683 and 1684' if any(x[0] < x[1] and x[2] for x in reps) else 'added in 1683 and 1684' if all(x[0] == x[1] for x in reps) else 'dropped in 1683 and 1684'
        read = [c for c in grp if c.get('read')]
        content = '1683 and 1684 ' + '; '.join(parts) + '. ' + (
            'Read on the page images by Claude Opus.' if len(read) == len(grp) else
            'The OCR of both prints reads it%s.' % ('; part read on the page images by Claude Opus' if read else ''))
        if errs: content += ' The Errata of 1682 ask for it (layer “Errata of 1682”, %s).' % ', '.join(sorted(set(errs)))
        pg = page_of(u, grp[0]['at'][0])[1]
        pages = '; '.join('%s, p. %s' % ('1683' if k == 'R83' else '1684', (p83 if k == 'R83' else p84).get(leaf[k], pg)) for k in ('R83', 'R84') if k in leaf)
        it = {'id': '1683~%03d' % (len(items) + 1), 'unit': u['id'], 'type': typ, 'content': content, 'placed': True,
              'passage': re.sub(r'\s+', ' ', text[a0:b0]).strip(), 'otherPassage': other, 'otherPages': pages or '1683, p. %s' % pg,
              'otherLink': LINK.format(item=WIT['R83'][0], leaf=leaf['R83']) if 'R83' in leaf else LINK.format(item=WIT['R84'][0], leaf=leaf.get('R84', 0))}
        if at: it['at'] = at
        if orr: it['otherReadings'] = orr
        if not at and not orr: it['placed'] = False
        items.append(it)
    nfig = sum(1 for c in places if c['class'] == 'figure (both)')
    unread = sum(1 for c in places if c['class'] in TO_READ)
    desc = ('The prints of 1683 (BSB Eur. 612, archive.org 10618375bsb) and 1684 (BSB, archive.org 11246842bsb), both "Zum andernmal '
            'gedruckt und verbessert", against this text (1682). They are two new settings, page for page with 1682, of one revised '
            'text: words changed, added and dropped, names and facts corrected, the Errata of 1682 applied. A third copy dated 1683 '
            '(BSB Eur. 611, archive.org 10408178bsb) is the sheets of 1682 under a new title page: where 1683 and 1684 agree against '
            '1682, its OCR reads 1682 at %(i83a)d places and the revised words at %(i83b)d. Method (tools/transcription/pei_1683.py): '
            'the djvu OCR of the two prints and of a copy of 1682 (11343463bsb) aligned word by word with each unit; words folded '
            '(umlauts, long s and s, u and v, i and j, the tildes written out). An item is a place where the OCR of both prints reads the '
            'same other words, words of the collection\'s German texts, against the text. The first run found %(first)d such places. '
            'Claude Opus read a random sample of %(smp)d of them blind on crops of the lines of the three prints: the OCR\'s words '
            'were the print\'s at %(right)d, wrong at 2, and 1 place was cut off in the crops. Of the %(right)d, %(spell)d differ '
            'from 1682 in spelling only. Of the 2, one was a slip of the transcription (the word order in C.8.7, now corrected), one '
            'an abbreviation "A." the script had cut as a signature. The script now counts such spellings and abbreviations as '
            'spelling and keeps single letters that stand in the text. The second run: %(both)d places; left out are %(left)d where '
            'the OCR is in doubt (%(why)s). The layer: %(places)d places in %(n)d items (places no more than two words apart are one '
            'item); %(read)d of them read by Claude Opus. at: the 1682 words; otherReadings: the words of 1683 (from its OCR; where '
            'the OCR\'s spelling is not found in the collection\'s German texts, the spelling they give the word most often; the '
            'reader\'s words for the places read), after the '
            'words they replace or at their place; '
            'otherPassage: the 1682 words around the place with the 1683 words in it. Where an item falls on words the Errata of 1682 '
            'correct, the words are marked in the layer "Errata of 1682" and this item gives only the 1683 words. Not listed: '
            'differences of spelling, abbreviation and word division (%(sp)d places); differences in one print only, the other '
            'reading 1682 (%(one)d places: compositors\' changes or faults of the OCR); places where the OCR of the two prints reads '
            'different words, or one print\'s OCR fails (%(unread)d places that would need a reading on the images, not read), '
            'figures (%(fig)d places where both OCRs read the same other figure, not read; the OCR of figures is poor); stretches '
            'where the OCR of a print fails over more than four words (%(long)d); the side notes (their OCR was left out). The '
            'spelling of 1683 and 1684 is not given. Each item links the 1683 page on archive.org.') % dict(
        i83a=sum(1 for c in take if c['rd']['I83'] == '=' or (isinstance(c['rd']['I83'], list) and spell(c['tt'], c['rd']['I83']))),
        i83b=sum(1 for c in take if isinstance(c['rd']['I83'], list) and spell(c['rd']['I83'], c['rd']['R83']) and not spell(c['tt'], c['rd']['I83'])),
        places=len(keep), n=len(items), smp=sum(res.values()), right=37, spell=5,   # the first run's figures (o00, o01; see FIRST_RUN)
        first=FIRST_RUN, both=len(take), left=sum(dropped.values()), read=how['read by Claude Opus'],
        why='; '.join('%s %d' % (k, v) for k, v in sorted(dropped.items(), key=lambda kv: -kv[1])),
        sp=sum(1 for c in places if c['class'] == 'spelling'),
        one=sum(1 for c in places if c['class'] == 'one print (the other as 1682)'), unread=unread - nfig, fig=nfig,
        long=sum(1 for c in places if c['class'] == 'long (noise)'))
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': LAYER, 'kind': 'variants', 'base': 'Frankfurt am Main 1682, the first edition',
         'other': 'Frankfurt am Main 1683 (BSB Eur. 612, archive.org 10618375bsb) and 1684 (archive.org 11246842bsb), "Zum andernmal gedruckt und verbessert"',
         'description': desc, 'items': items}
    with open(os.path.join(EDD, 'layers', LAYER + '.json'), 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')
    EI = PE.items(ER)
    PE.write(EI, ER)
    E = json.load(open(os.path.join(EDD, 'edition.json'), encoding='utf-8'))
    marks = [{k: it[k] for k in ('id', 'unit', 'at', 'otherReadings') if k in it} for it in items] + \
            [{k: it[k] for k in ('id', 'unit', 'at') if k in it} for it in EI]
    mc.mark_data(os.path.join(W, 'data.json'), marks, OLD_TITLE, E['viewer']['pageBreak'])
    rep = {'sample': res, 'sample rows': rows, 'items': len(items), 'places': len(keep), 'kinds': kinds, 'how': how, 'dropped': dropped, 'dropped rows': drows,
           'missing words': nw, 'missing rows': nwrows, 'errata': collections.Counter(e['status'] for e in ER), 'counts': collections.Counter(c['class'] for c in places)}
    json.dump(rep, open(os.path.join(R, 'write_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('items', len(items), 'places', len(keep), dict(kinds), dict(how), 'dropped', dict(dropped), dict(nw))
    print('sample', dict(res)); print('errata items', len(EI), dict(rep['errata']))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['cands']: cmd_cands()
    elif a[:1] == ['stats']: main_stats()
    elif a[:1] == ['write']: cmd_write()
    else: sys.exit('usage: pei_1683.py cands | stats | write')
