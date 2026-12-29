# kec_dating.py: the dates of the changes between the first edition of Kames's Elements of Criticism (Edinburgh 1762) and the
# sixth (1785), for the items c62 of kames-criticism-1785's variants layer, from the OCR of the Edinburgh editions between.
# Usage: python3 -I tools/transcription/kec_dating.py write     the collation of 1762 (kames_collate.py kec, unchanged) with each
#                                                                item dated: work/kames_criticism/collation.json and data.json
#        python3 -I tools/transcription/kec_dating.py stats     the same counts, nothing written
#        python3 -I tools/transcription/kec_dating.py checks    the counts, with the facsimile of 1762 and Dublin 1772 against them
#        python3 -I tools/transcription/kec_dating.py batches   the sample for Claude Opus: crops, batch files, jobs file (after write)
# Run it in place of `kames_collate.py kec`, after kec_data.py and before tools/convert_kames_criticism.py.
#
# Prints read (archive.org; the OCR in work/open_problems/dl/<id>/):
#   1765, "The third edition. With additions and improvements", 2 vols.: the ECCO film (bim_..._1765_1, _2) and the Google copy
#         (elementscritici16kamegoog vol. I, elementscritici05kamegoog vol. II): two OCRs of one print.
#   1769, "The fourth edition. With additions and improvements", 2 vols.: the ECCO film (bim_..._1769_1, _2).
#   Controls, whose reading is known: 1762, the ECCO film (bim_..._1762_1 to _3), the Google copy (elementscritici19kamegoog,
#         08kamegoog, 07kamegoog) and, for vol. III, the Johnson Reprint (elementsofcritic0003unse); 1785, the ECCO film and the
#         BSB copy (work/kames_criticism/ia/).
# Not read: 1763 (2nd ed.) and 1774 (5th ed.): no copy on archive.org. elementsofcritic0003unse, which archive.org dates 1763, is
# vol. III of the Johnson Reprint (New York 1967) of 1762: its title page reads MDCCLXII with no edition statement, and its pages
# are those of the 1762 film line for line. elementsofcritic02inkame and elementscritici09kamegoog are Dublin 1772, "The fifth
# edition. With additions and improvements", printed by Charles Ingham: a Dublin reprint of 1769 ("checks" measures it), not an
# edition Kames revised; not used.
#
# Method. For each copy, kames_collate.py's own verdict (Witness.verdict: the OCR's words at the place against the words of 1785
# and of 1762). A note, and a passage of 1762 that stands between two units of 1785, is looked up in the stretch of the OCR the
# unit stands in (Kames moved passages and repeats his cross-references): found, the print reads as 1762 (a dropped note or
# passage) or as 1785 (an added note); less than 15 per cent of its words found there, the reverse; a note or passage of fewer
# than six words is not decided. A heading: the words that 1762 and 1785 do not share, looked up before the division's first words.
# A print reads as 1785 or as 1762 where its copies agree, or one decides and the other does not; where they disagree it does
# not decide. Then:
#   1765 as 1785                      in 1763 or 1765 (1763 not read)
#   1765 as 1762, 1769 as 1785        in 1769
#   1769 as 1762                      after 1769 (in 1774 or 1785)
#   1765 as 1762, 1769 not decided    after 1765
#   1765 not decided, 1769 as 1785    in 1763, 1765 or 1769
#   neither decides, or 1765 as 1785 and 1769 as 1762: after 1762
# The controls: where two OCRs of 1762 read as 1785 inside a unit and none as 1762, the keyed text has a slip and the difference
# is not an item (set aside before the ids are given). Where one OCR of 1762 reads as 1785, or one OCR of 1785 reads as 1762, the
# item is not dated (after 1762). READ holds the readings of Claude Opus on the crops where they differ from the script (a sample
# of 56 items: 68 of the 71 crops where the script decided agree; at 3 the print has a third wording; no print reads the reverse).
# A dated item links to its page in the earliest print read that has the 1785 words (1765: the ECCO film where its OCR places
# them, else the Google copy; 1769); the others keep the link to the 1762 film.
import collections, difflib, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kames_collate as kc
from kames_collate import ROOT, load, dump, fs, norm, WORD, base_tokens

DL = 'work/open_problems/dl/'
W = os.path.join(ROOT, 'work', 'kames_criticism')


def djvu(i): return DL + i + '/' + i + '_djvu.xml'


def spec(year, copy, films, files=None):
    return {'year': year, 'kind': 'djvu', 'files': files or [djvu(f) for f in films], 'film': films, 'copy': copy}


BIM = 'bim_eighteenth-century_elements-of-criticism-'
E65 = [BIM + '_kames-henry-home-lord_1765_%d' % k for k in (1, 2)]; G65 = ['elementscritici16kamegoog', 'elementscritici05kamegoog']
E69 = [BIM + '_kames-henry-home-lord_1769_%d' % k for k in (1, 2)]
E62 = [BIM + 'i_kames-henry-home-lord_1762_%d' % k for k in (1, 2, 3)]; G62 = ['elementscritici19kamegoog', 'elementscritici08kamegoog', 'elementscritici07kamegoog']
E85 = [BIM + 't_home-henry-lord-kames_1785_%d' % k for k in (1, 2)]; B85 = ['10574056bsb', '10574057bsb']
PRINTS = [('1765', [spec('1765', 'the ECCO film', E65), spec('1765', 'the Google copy', G65)]),
          ('1769', [spec('1769', 'the ECCO film', E69)])]
FIRST = [spec('1762', 'the ECCO film of 1762', E62), spec('1762', 'the Google copy of 1762', G62),
         dict(spec('1762', 'the Johnson Reprint of 1762', ['elementsofcritic0003unse']), only='III')]
LAST = [spec('1785', 'the ECCO film of 1785', E85, ['work/kames_criticism/ia/%s_djvu.xml' % f for f in E85]),
        spec('1785', 'the BSB copy of 1785', B85, ['work/kames_criticism/ia/%s_djvu.xml' % f for f in B85])]
CHECKS = {'1772 Dublin': spec('1772', 'Dublin 1772', ['elementsofcritic02inkame', 'elementscritici09kamegoog'])}
VOLS = ['I', 'II']
# The sample read by Claude Opus on crops of 1765 and 1769 (batches, 2026-12-29; work/open_problems/readers/out/kec_dating_*_opus.json):
# 56 items. READ: where the reading on the page image differs from the script, or quotes a third wording more exactly than the
# OCR. {year: 'first' | 'last' | ('other', the words as printed), 'note': a sentence added to content}. CHECKED: the others,
# which agree with the script.
WD = 'evidently no resemblance of sound to motion, nor of sound to sentiment. In this matter, we are'
READ = {
    'c62.2114': {'1765': ('other', 'and even the same person is more disposed to laugh at one time than another; for')},   # script: as 1762
    'c62.2198': {'1765': ('other', 'opposition between')},   # script: as 1762
    'c62.2995': {'1765': ('other', 'and when that is the case, they'), '1769': ('other', 'so as to')},   # script: 1769 not decided
    'c62.2285': {'1765': ('other', 'between them, which the foregoing propensity makes us conceive')},
    'c62.2798': {'1765': ('other', 'it be painted in so lively colours')},
    'c62.2353': {'1765': ('other', 'rousing')},
    'c62.2307': {'1765': ('other', 'belongs to'), '1769': ('other', 'belongs to')},
    'c62.4070': {'1765': ('other', WD), '1769': ('other', WD)},
    'c62.1820': {'note': 'On the page image, 1765 ends the passage "a good illustration of this doctrine", where 1785 has "of that observation".'},
}
CHECKED = {
    'c62.0142', 'c62.0409', 'c62.0460', 'c62.0623', 'c62.0636', 'c62.1023', 'c62.1060', 'c62.1090',
    'c62.1196', 'c62.1223', 'c62.1315', 'c62.1517', 'c62.1634', 'c62.1642', 'c62.1678', 'c62.1784',
    'c62.1902', 'c62.2158', 'c62.2210', 'c62.2446', 'c62.2505', 'c62.2846', 'c62.2880', 'c62.3002',
    'c62.3235', 'c62.3290', 'c62.3358', 'c62.3579', 'c62.3757', 'c62.3909', 'c62.3930', 'c62.4243',
    'c62.4295', 'c62.4332', 'c62.4627', 'c62.4740', 'c62.4855', 'c62.5100', 'c62.5463', 'c62.5891',
    'c62.5965', 'c62.6024', 'c62.6101', 'c62.6105', 'c62.6692', 'c62.6819', 'c62.6866',
}


# ---------- the verdict of one copy ----------
SHORT = 6   # align() and share() need five words: a note or a passage shorter than this is not decided


def ambiguous(B, r):
    """True where the words added or dropped begin with the word after them or end with the word before them: the alignment
    can place them a word off."""
    i1, i2 = r['bi']
    if r['kind'] == 'dropped': run = [t[0] for t in r['ttoks']]; nxt = B[i1][0] if i1 < len(B) else None; prv = B[i1 - 1][0] if i1 else None
    elif r['kind'] == 'added': run = [b[0] for b in B[i1:i2]]; nxt = B[i2][0] if i2 < len(B) else None; prv = B[i1 - 1][0] if i1 else None
    else: return False
    return bool(run) and (run[0] == nxt or run[-1] == prv)


NUM = re.compile(r'\d+|[ivxlc]+')


def unreadable(B, r):
    """Differences the OCR does not tell apart: numerals only (3 and 8, I, l and 1), or a ligature (oeconomy, economy)."""
    if 'bi' not in r: return False
    i1, i2 = r['bi']; b = [x[0] for x in B[i1:i2]]; t = [x[0] for x in r.get('ttoks', [])]
    if b + t and all(NUM.fullmatch(w) for w in b + t): return True
    lig = lambda ws: ''.join(ws).replace('oe', 'e').replace('ae', 'e')
    return bool(b and t) and b != t and lig(b) == lig(t)


class Copy(kc.Witness):
    """A copy read by its OCR: kames_collate's verdict at a place inside a unit; a note, or a passage between units, looked up
    in the stretch the unit stands in; the leaf of the place."""
    def amap(self, key, B):
        if key not in self.maps: self.maps[key] = self.O.align(B)
        return self.maps[key]

    def window(self, ut, Bt, pad=250):
        """The stretch of the OCR (lo, hi) the unit's text stands in, the stray matches at either end set aside, with pad words
        either side (the notes of its last page); None where less than half of the unit's words are found."""
        m, sh = self.amap(ut, Bt)
        if not m or sh < 0.5: return None
        ks = sorted(m.values()); ks = ks[len(ks) // 10:len(ks) - len(ks) // 10] or ks
        return max(0, ks[0] - pad), min(len(self.O.words), ks[-1] + pad)

    def local(self, words, win):
        """The share of the words (norms) that stand in the stretch win in runs of three or more."""
        w = [fs(x) for x in words]; ow = [x[0] for x in self.O.words[win[0]:win[1]]]
        bl = difflib.SequenceMatcher(None, w, ow, autojunk=False).get_matching_blocks()
        return sum(x.size for x in bl if x.size >= 3) / len(w)

    def place(self, key, B, r, unit, absent=True, strict=False):
        """(verdict, leaf) at a raw difference r; unit: (key, words) of the unit's text. absent: whether a note or passage of
        1762 that the OCR lacks reads as 1785. Inside a unit, the verdict stands where the wider stretch (wide) gives the same or
        does not decide; where the words of the difference repeat a neighbour (ambiguous), or strict, only where it gives the same."""
        kind = r['kind']
        if kind == 'note added' or kind == 'note dropped' or r.get('between'):
            words = [b[0] for b in B] if kind == 'note added' else [t[0] for t in r['ttoks']]
            win = self.window(*unit)
            if not win or len(words) < SHORT: return None, None
            s = self.local(words, win); there, gone = ('last', 'first') if kind == 'note added' else ('first', 'last')
            if s >= 0.5:
                if kind != 'note added': return there, None
                m, sh = self.amap(key, B)
                return there, self.leaf_of(m[min(m)] if m and sh >= 0.5 else win[0] + 250)
            if s < 0.15 and (absent or kind == 'note added'):
                if kind == 'note added': return gone, None
                m, sh = self.amap(key, B)   # the part is the unit's text: pos is an offset in it
                near = [m[i] for i in sorted(m) if B[i][2] <= r['pos']][-1:]
                return gone, self.leaf_of(near[0] if near else win[0] + 250)
            return None, None
        m, sh = self.amap(key, B)
        if r.get('unitWhole'):
            v, _ = self.verdict(key, B, r)
            if v == 'last' and m: return v, self.leaf_of(m[min(m)])
            if v == 'last':   # a part the alignment of 5-grams missed but share() found
                w = [fs(b[0]) for b in B]; rg = self.O.ix.region(w, len(self.O.words))
                return v, (self.leaf_of(rg[0] + 30) if rg else None)
            return v, None
        v, leaf = self.verdict(key, B, r)
        if not v: return None, None
        w = self.wide(key, B, r)
        if w != v and (w is not None or strict or ambiguous(B, r)): return None, None
        return v, leaf

    def wide(self, key, B, r, n=2, reach=8):
        """The verdict on a wider stretch: the OCR between the second word the OCR shares with the base on either side of the
        place, against the base and the first edition over the same stretch. A difference whose words begin or end with a word
        of its neighbours ("the [celebrated poem of Hudibras, the] double rhymes") can be found a word off by the alignment."""
        m, sh = self.amap(key, B)
        i1, i2 = r['bi']; tt = r.get('ttoks', [])
        L = [i for i in range(i1 - 1, max(-1, i1 - 1 - reach), -1) if i in m][:n]
        R = [i for i in range(i2, min(len(B), i2 + reach)) if i in m][:n]
        if not L or not R: return None
        La, Ra = L[-1], R[-1]; lo, hi = m[La], m[Ra]
        if hi <= lo or hi - lo > 3 * (i2 - i1 + len(tt)) + 20: return None
        b = [x[0] for x in B[La:Ra + 1]]
        t = [x[0] for x in B[La:i1]] + [x[0] for x in tt] + [x[0] for x in B[i2:Ra + 1]]
        return kc.verdict(self.O.words[lo:hi + 1], b, t)

    def leaf_of(self, k): return (self.O.words[k][1], self.O.words[k][2])

    def stretch(self, key, B, r):
        """The OCR words between the anchors of the place (span): (folded words, words as the OCR reads them, long s as s); None where the
        alignment does not reach."""
        sp = self.span(key, B, r)
        if not sp: return None
        lo, hi = sp
        return [w[0] for w in self.O.words[lo + 1:hi]], [self.O.raw[k].replace('ſ', 's') for k in range(lo + 1, hi)]

    def span(self, key, B, r, reach=3):
        """The OCR word indices (lo, hi) of the nearest words either side of the place B[i1:i2] that the OCR shares with the
        base (as OCR.reading finds them); None where the alignment does not reach."""
        m, sh = self.amap(key, B)
        if 'bi' not in r or not m: return None
        i1, i2 = r['bi']
        L = [i for i in range(i1 - 1, max(-1, i1 - 1 - reach), -1) if i in m]
        R = [i for i in range(i2, min(len(B), i2 + reach)) if i in m]
        if not L or not R: return None
        lo, hi = m[L[0]], m[R[0]]
        if hi <= lo or hi - lo > 3 * (i2 - i1) + 12: return None
        return lo, hi


def title_verdict(c, B, r):
    """A heading of 1762 worded otherwise: the words of the heading of 1785 and of 1762 that the other has not, looked up in the
    OCR in the 80 words before the first words of the division's first unit (B, its text)."""
    m, sh = c.amap((r['unit'], 't'), B)
    if not m or sh < 0.5: return None, None
    j0 = m[min(m)]; win = [w[0] for w in c.O.words[max(0, j0 - 80):j0 + 1]]
    tw = [fs(norm(w)) for w in WORD.findall(kc.NUM.sub('', r['title']))]
    hw = [fs(norm(w)) for w in WORD.findall(kc.NUM.sub('', r['head']['text']))]
    only_b = set(tw) - set(hw) - kc.FUNC; only_t = set(hw) - set(tw) - kc.FUNC
    if not only_b and not only_t: return None, None
    fb = sum(1 for w in only_b if w in win) / len(only_b) if only_b else None
    ft = sum(1 for w in only_t if w in win) / len(only_t) if only_t else None
    if (fb is None or fb >= 0.75) and (ft is None or ft <= 0.25): return 'last', c.leaf_of(j0)
    if (ft is None or ft >= 0.75) and (fb is None or fb <= 0.25): return 'first', None
    return None, None


# ---------- the date of an item ----------
def year_of(vs):
    """The verdict of a print from those of its copies, [(verdict, leaf)] -> (verdict, how)."""
    d = [v for v, l in vs if v]
    if not d: return None, 'none'
    if 'first' in d and 'last' in d: return None, 'copies differ'
    return d[0], ('both copies' if len(d) == 2 else 'one copy' if len(vs) == 2 else 'one OCR')


def date(v65, v69):
    """(type suffix, the print whose page the item links). 'other' (a third reading) counts as not yet the reading of 1785."""
    v65 = 'first' if v65 == 'other' else v65; v69 = 'first' if v69 == 'other' else v69
    if v65 == 'last' and v69 != 'first': return 'in 1763 or 1765', '1765'
    if v65 == 'first' and v69 == 'last': return 'in 1769', '1769'
    if v69 == 'first' and v65 != 'last': return 'after 1769', None
    if v65 == 'first': return 'after 1765', None
    if v65 is None and v69 == 'last': return 'in 1763, 1765 or 1769', '1769'
    return 'after 1762', None


HEADS = {}; PN = {}


def printed(film, leaf):
    """The printed page number of a leaf, from the page heads of its OCR (kames_collate.djvu_heads); or from the nearest heads
    within fifteen leaves on both sides, where they have the same leaf less page; or archive.org's page number of the leaf
    (page_numbers.json, its leaf numbers shifted to agree best with the heads), where the nearest head within forty leaves has
    the same leaf less page."""
    if film not in HEADS:
        HEADS[film] = {k: int(v) for k, v in kc.film_heads(film).items()}
        pn = {l: int(v) for l, v in kc.page_numbers(film).items() if str(v).isdigit()}
        sh = max((0, 1, -1), key=lambda d: sum(1 for l, p in HEADS[film].items() if pn.get(l + d) == p))
        PN[film] = {l - sh: p for l, p in pn.items()}
    h = HEADS[film]
    if leaf in h: return str(h[leaf])
    lo = [(l, p) for l, p in h.items() if leaf - 15 <= l < leaf]; hi = [(l, p) for l, p in h.items() if leaf < l <= leaf + 15]
    if lo and hi:
        (l1, p1), (l2, p2) = max(lo), min(hi)
        if l1 - p1 == l2 - p2: return str(leaf - (l1 - p1))
    p = PN[film].get(leaf)
    near = sorted((abs(l - leaf), l, q) for l, q in h.items() if abs(l - leaf) <= 40)
    if p and near and near[0][1] - near[0][2] == leaf - p: return str(p)
    return None


class Dater:
    def __init__(self, X, checks=False):
        self.U = {u['id']: u for u in X.units}; self.B = {}
        self.copies = {y: [Copy(s) for s in specs] for y, specs in PRINTS}
        self.first = [Copy(s) for s in FIRST]; self.last = [Copy(s) for s in LAST]
        self.checks = {k: Copy(s) for k, s in CHECKS.items()} if checks else {}
        self.stat = collections.Counter(); self.cstat = collections.Counter(); self.slips = []; self.rec = []; self.sl = {}; self.V = None; self.SP = None

    def tokens(self, unit, pk):
        u = self.U[unit]
        if (unit, pk) not in self.B:
            text = u['text'] if pk == 't' else u['notes'][int(pk[1:])]['text']
            self.B[(unit, pk)] = base_tokens(text, u.get('para', []) if pk == 't' else [])
        return self.B[(unit, pk)]

    def read(self, c, r, absent=True, strict=False):
        """One copy's (verdict, leaf) at a raw difference."""
        ut = (r['unit'], 't')
        if r['kind'] == 'title': return title_verdict(c, self.tokens(*ut), r)
        if unreadable(self.tokens(r['unit'], r['part']), r): return None, None
        if c.spec.get('only'):   # a copy of one volume of 1762: only where the keyed text's words stand in it
            tok = (r.get('ttoks') or [None])[0] or r.get('near')
            if not tok or tok[1] != c.spec['only']: return None, None
        return c.place((r['unit'], r['part']), self.tokens(r['unit'], r['part']), r, (ut, self.tokens(*ut)), absent, strict)

    def slip(self, r):
        """True where two OCRs of 1762 read as 1785 at a difference inside a unit and none reads as 1762: the keyed text is
        wrong there, and the difference is not a change."""
        if 'bi' not in r: return False
        if id(r) not in self.sl:
            vs = [self.read(c, r, absent=False, strict=True)[0] for c in self.first]
            self.sl[id(r)] = vs.count('last') >= 2 and 'first' not in vs
            if self.sl[id(r)]: self.slips.append(r)
        return self.sl[id(r)]

    def other(self, r, vs):
        """A third reading: where neither copy of 1765 decides and the OCRs of both read the same words at the place, words that
        are neither those of 1762 nor those of 1785 (Kames changed the place twice). {'words': the words of 1765, '1769': True
        where the OCR of 1769 reads them too}; None otherwise."""
        if r['kind'] not in ('changed', 'added', 'dropped') or 'bi' not in r or r.get('unitWhole') or r.get('between'): return None
        if any(v for v, l in vs['1765']): return None
        B = self.tokens(r['unit'], r['part']); key = (r['unit'], r['part']); i1, i2 = r['bi']
        st = [c.stretch(key, B, r) for c in self.copies['1765']]
        if not all(st) or st[0][0] != st[1][0] or not st[0][0]: return None
        b = [fs(x[0]) for x in B[i1:i2]]; t = [fs(x[0]) for x in r.get('ttoks', [])]
        if st[0][0] in (b, t) or len(st[0][0]) > 2 * max(len(b), len(t)) + 3: return None
        if self.V is None: self.V = kc.vocab('kec')
        if not all(w in self.V and (len(w) > 1 or w in 'aio') for w in st[0][0]): return None   # a word of the OCR's own
        s69 = self.copies['1769'][0].stretch(key, B, r)
        return {'words': ' '.join(self.spelt(f, w) for f, w in zip(*st[0])), '1769': bool(s69 and s69[0] == st[0][0])}

    def spelt(self, f, w):
        """A word of the OCR (folded f, as read w) spelt as the text of 1785 spells the word it folds to (the OCR reads long s
        as f), its first letter's case kept."""
        if self.SP is None:
            c = collections.defaultdict(collections.Counter)
            for u in self.U.values():
                for t in [u['text']] + [n['text'] for n in u.get('notes', [])]:
                    for m in WORD.finditer(t): c[fs(norm(m.group()))][norm(m.group())] += 1
            self.SP = {k: v.most_common(1)[0][0] for k, v in c.items()}
        x = self.SP.get(f, w.lower())
        return x[:1].upper() + x[1:] if w[:1].isupper() else x

    def apply(self, it, r):
        """The verdicts at one item of kames_collate.describe (type '<kind> after 1762'), kept in it['dating']; then its date."""
        assert it['type'].endswith(' after 1762'), it['type']
        vs = {y: [self.read(c, r) for c in cps] for y, cps in self.copies.items()}
        other = self.other(r, vs)
        ctl = [] if r['kind'] == 'title' else ([(c, self.read(c, r, absent=False)[0]) for c in self.first] + [(c, self.read(c, r)[0]) for c in self.last])
        it['dating'] = {y: [[v, list(l) if l else None] for v, l in x] for y, x in vs.items()}
        if other: it['dating']['other'] = other
        it['dating']['controls'] = [c.spec['copy'] for c, v in ctl if v and v != {'1762': 'first', '1785': 'last'}[c.spec['year']]]
        it['dating']['kames_collate'] = {k: it[k] for k in ('type', 'content', 'otherLink', 'otherPages') if k in it}
        for k, c in self.checks.items():
            if r['kind'] != 'title': it['dating'][k] = self.read(c, r)[0]
        return finish(it)


COPIES = {y: [s['copy'] for s in specs] for y, specs in PRINTS}
FILMS = {y: [s['film'] for s in specs] for y, specs in PRINTS}


def finish(it, read=None, checked=False):
    """type, content, otherLink and otherPages of an item from its verdicts (it['dating']) and, where Claude Opus read the
    place on the page image, from that reading (read: an entry of READ; checked: the reading agrees with the script)."""
    d = it['dating']; base = d['kames_collate']
    for k in ('otherLink', 'otherPages'): it.pop(k, None)
    it.update(base)
    vs = {y: [(v, tuple(l) if l else None) for v, l in d[y]] for y in COPIES}
    y = {k: year_of(v) for k, v in vs.items()}
    ot = d.get('other')
    if ot:
        y['1765'] = ('other', 'both copies')
        if ot['1769'] and not y['1769'][0]: y['1769'] = ('other', 'one OCR')
    rw = {}
    for k, v in (read or {}).items():
        if k in COPIES:
            if isinstance(v, tuple): v, rw[k] = v
            y[k] = (v, 'read')
    bad = d['controls']
    v65, v69 = y['1765'][0], y['1769'][0]
    when, linkyear = date(v65, v69) if not bad else ('after 1762', None)
    it['type'] = base['type'][:-len(' after 1762')] + ' ' + when
    words = {'first': 'as 1762', 'last': 'as 1785', 'other': 'neither as 1762 nor as 1785'}
    parts = []
    if bad: parts.append('Not dated: at this place the OCR of %s reads otherwise than that print.' % ' and of '.join(bad))
    else:
        for k in ('1765', '1769'):
            v, how = y[k]
            if how == 'read' and v == 'other' and k == '1769' and rw.get('1769') == rw.get('1765'): parts.append('1769 reads the same (read on the page image).')
            elif how == 'read' and v == 'other': parts.append('%s reads "%s", %s (read on the page image).' % (k, rw[k], words[v]))
            elif how == 'read': parts.append(('%s reads %s (read on the page image).' % (k, words[v])) if v else 'The page image of %s does not decide.' % k)
            elif v == 'other' and k == '1769': parts.append('1769 reads the same (OCR of %s).' % COPIES[k][0])
            elif v == 'other':
                parts.append('%s reads "%s", %s (OCR of %s).' % (k, ot['words'], words[v], ' and '.join(COPIES[k])))
            elif v:
                who = [cp for cp, (vv, l) in zip(COPIES[k], vs[k]) if vv == v]
                parts.append('%s reads %s (OCR of %s).' % (k, words[v], ' and '.join(who)))
            elif how == 'copies differ': parts.append('The two OCRs of %s differ.' % k)
            else: parts.append('The OCR of %s does not decide.' % k)
    linked = False
    if linkyear:
        got = [(cp, f, l) for cp, f, (vv, l) in zip(COPIES[linkyear], FILMS[linkyear], vs[linkyear]) if vv == 'last' and l]
        if got:
            cp, films, (vol, leaf) = got[0]; film = films[vol]; p = printed(film, leaf)
            where = '%s, vol. %s, %s' % (linkyear, VOLS[vol], 'p. %s' % p if p else 'leaf %d' % leaf)
            it['otherLink'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (film, leaf)
            it['otherPages'] = where; linked = True
            parts.append('The link opens %s (%s).' % (where, cp))
    if not linked and it.get('otherLink'): parts.append('The link opens the page of 1762.')
    if read and read.get('note'): parts.append(read['note'])
    if checked: parts.append('Checked on the page image.')
    it['content'] = base['content'] + ' ' + ' '.join(parts)
    d['how'] = [when, 'controls' if bad else y['1765'][1], '' if bad else y['1769'][1]]
    return it


# ---------- the run ----------
def run(write, checks=False):
    C = kc.CFG['kec']
    D = load(os.path.join(W, 'data.json')); MAN = load(os.path.join(ROOT, 'editions', C['ed'], 'edition.json'))
    X = kc.Split(D['sections'], kc.head, MAN['viewer']['pageBreak'], C['old'])
    dt = Dater(X, checks)

    raw_of = {}

    def describe(C_, r, *a):   # kames_collate's own item, then its date
        it = dt.apply(describe0(C_, r, *a), r); raw_of[id(it)] = r
        return it

    def build(key, *a, **k):   # kames_collate's own items and ids, less the slips of the keyed text (their ids are not given again)
        K, X_, items, cnt, stat, ed = build0(key, *a, **k)
        keep = []
        for it in items:
            if dt.slip(raw_of[id(it)]): stat[it['type']] -= 1; stat['slips of the keyed text (set aside)'] += 1
            else: keep.append(it)
        dt.rec = [(it, raw_of[id(it)]) for it in keep]
        return K, X_, keep, cnt, +stat, ed
    describe0, build0 = kc.describe, kc.build
    kc.describe, kc.build = describe, build
    try:
        if write: kc.write('kec')
        else: K, X2, items, cnt, stat, ed = kc.build('kec'); print(dict(stat))
    finally: kc.describe, kc.build = describe0, build0
    if write:   # the readings of Claude Opus (READ, by item id), and the description of this script
        p = os.path.join(W, 'collation.json'); CJ = load(p)
        for it in CJ['items']:
            if it['id'] in READ or it['id'] in CHECKED: finish(it, READ.get(it['id']), it['id'] in CHECKED)
        CJ['kept'] = dict(collections.Counter(it['type'] for it in CJ['items']))
        CJ['description'] = ('Readings of the first edition (1762) from the keyed text, for the variants layer of kames-criticism-1785, '
                             'dated by the OCR of 1765 and 1769: tools/transcription/kec_dating.py write (kames_collate.py kec, '
                             'with the slips of the keyed text set aside).')
        CJ['dating'] = dict(collections.Counter(' | '.join(it['dating']['how']) for it in CJ['items']).most_common())
        CJ['slips'] = [{'unit': r['unit'], 'part': r['part'], 'kind': r['kind'], '1762 keyed': ' '.join(t[0] for t in r.get('ttoks', [])),
                        '1785': ' '.join(b[0] for b in dt.tokens(r['unit'], r['part'])[r['bi'][0]:r['bi'][1]])} for r in dt.slips]
        dump(CJ, p)
    for it, r in dt.rec: dt.stat[tuple(it['dating']['how'])] += 1
    for it, r in dt.rec:
        for k in dt.checks:
            if k not in it['dating']: continue
            v69 = year_of([(v, l) for v, l in it['dating']['1769']])[0]
            dt.cstat[(k, 'item ' + it['dating']['how'][0], 'reads ' + str(it['dating'][k]))] += 1
            dt.cstat[(k, '1769 reads ' + str(v69), 'reads ' + str(it['dating'][k]))] += 1
    for k, v in sorted(dt.stat.items(), key=lambda kv: -kv[1]): print(v, k)
    for k, v in sorted(dt.cstat.items()): print(v, k)
    print('slips', len(dt.slips), [(r['unit'], ' '.join(t[0] for t in r.get('ttoks', []))) for r in dt.slips])
    return dt


# ---------- the sample for Claude Opus ----------
SAMPLE = [   # (stratum, how (date, 1765, 1769) or 'other', items, the prints cropped)
    ('1765 by both OCRs', ('in 1763 or 1765', 'both copies'), 10, ['1765']),
    ('1765 by one OCR', ('in 1763 or 1765', 'one copy'), 8, ['1765']),
    ('in 1769', ('in 1769', None), 10, ['1765', '1769']),
    ('after 1769', ('after 1769', None), 10, ['1769']),
    ('1769 alone', ('in 1763, 1765 or 1769', None), 6, ['1769']),
    ('after 1765', ('after 1765', None), 6, ['1765']),
    ('third reading', 'other', 6, ['1765', '1769'])]
SD = os.path.join(W, 'dating')
RD = os.path.join(ROOT, 'work', 'open_problems', 'readers')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'KEC_DATING_PROMPT.md')


def crop_at(c, key, B, r, out):
    """A crop of the copy at the place, the words between the anchors framed (the two anchors, where there are none): the file
    and its leaf (vol, leaf), or None where the alignment does not reach."""
    import kames_screens as ks
    sp = c.span(key, B, r, reach=4)
    if not sp: return None
    lo, hi = sp; O = c.O; vol, leaf = O.words[lo][1], O.words[lo][2]
    on = lambda k: 0 <= k < len(O.words) and (O.words[k][1], O.words[k][2]) == (vol, leaf) and O.words[k][3]
    boxes = [O.words[k][3] for k in range(lo - 12, hi + 13) if on(k)]
    marked = [O.words[k][3] for k in (range(lo + 1, hi) if hi - lo > 1 else (lo, hi)) if on(k)]
    if not marked: return None
    im = ks.crop(c.spec['film'][vol], os.path.join(ROOT, c.spec['files'][vol]), leaf, boxes, marked, lines=1.3)
    os.makedirs(os.path.dirname(out), exist_ok=True); im.save(out, quality=88)
    return out, (vol, leaf)


def around(text, B, i1, i2, n=10):
    """The text of a part from n words before the place to n words after it, the place in [ ]."""
    a = B[max(0, i1 - n)][1] if B else 0; z = B[min(len(B), i2 + n) - 1][2] if B else 0
    p = B[i1][1] if i1 < len(B) else len(text); q = B[i2 - 1][2] if i2 > i1 else p
    if q == p: return (text[a:p].rstrip() + ' [] ' + text[q:z].lstrip()).strip()
    return (text[a:p] + '[' + text[p:q] + ']' + text[q:z]).strip()


def batches(seed=1785):
    dt = run(False)
    C = kc.CFG['kec']
    K = kc.Keyed([os.path.join(ROOT, C['dir'], 'tcp', t + '.xml') for t in C['tcp']], C['vols'])
    U = dt.U; R = random.Random(seed); items = []; key_ = []
    for name, how, n, years in SAMPLE:
        if how == 'other': pool = [(it, r) for it, r in dt.rec if it['dating'].get('other') and it['dating']['how'][0] != 'after 1762']
        else: pool = [(it, r) for it, r in dt.rec if tuple(it['dating']['how'][:2]) == how or (how[1] is None and it['dating']['how'][0] == how[0])]
        pool = [(it, r) for it, r in pool if r['kind'] in ('changed', 'added', 'dropped') and 'bi' in r and not r.get('between')
                and not r.get('unitWhole') and r['part'] == 't']
        if how != 'other': pool = [(it, r) for it, r in pool if not it['dating'].get('other')]
        R.shuffle(pool); got = 0
        for it, r in pool:
            if got == n: break
            B = dt.tokens(r['unit'], r['part']); i1, i2 = r['bi']; k = (r['unit'], r['part'])
            imgs = []; exp = {}
            for y in years:
                vs = it['dating'][y]; order = [j for j, (v, l) in enumerate(vs) if v] + [j for j, (v, l) in enumerate(vs) if not v]
                for j in order:
                    c = dt.copies[y][j]
                    g = crop_at(c, k, B, r, os.path.join(SD, 'sample', '%s_%s.jpg' % (it['id'], y)))
                    if g:
                        (f, (vol, leaf)) = g; p = printed(c.spec['film'][vol], leaf)
                        imgs.append({'image': f, 'print': '%s (%s), vol. %s, %s' % (y, c.spec['copy'], VOLS[vol], 'p. ' + p if p else 'leaf %d' % leaf),
                                     'leaf': 'https://archive.org/details/%s/page/n%d/mode/1up' % (c.spec['film'][vol], leaf)})
                        exp[y] = vs[j][0] or ('other' if it['dating'].get('other') and (y == '1765' or it['dating']['other']['1769']) else None)
                        break
            if len(imgs) < len(years): continue
            u = U[r['unit']]; t = it.get('tcp')
            if t:
                seq = K.main if t[0] == 'm' else K.notes[t[1]]['toks']; i = t[1] if t[0] == 'm' else t[2]; nn = t[-1]
                kt = K.surface(seq[max(0, i - 10):i]) + ' [' + K.surface(seq[i:i + nn]) + '] ' + K.surface(seq[i + nn:i + nn + 10])
            else: kt = ''
            rec = {'id': it['id'], 'task': 'dating', '1785 text': u['text'][B[i1][1]:B[i2 - 1][2]] if i2 > i1 else '',
                   '1762 text': it.get('otherPassage', ''), '1785 text around': around(u['text'], B, i1, i2),
                   '1762 keyed text around': kt.strip(), 'images': [x['image'] for x in imgs],
                   'prints': [x['print'] for x in imgs], 'leaves': [x['leaf'] for x in imgs]}
            items.append(rec); key_.append({'id': it['id'], 'stratum': name, 'type': it['type'], 'expect': [exp[y] for y in years], 'years': years}); got += 1
        print(name, got, 'of', len(pool))
    dump(key_, os.path.join(SD, 'sample_key.json'))
    R.shuffle(items)
    jobs = []; nb = 4; per = -(-sum(len(x['images']) for x in items) // nb); cur = []; parts = []
    for x in items:   # four batches of about as many images
        if cur and len(parts) < nb - 1 and sum(len(y['images']) for y in cur) + len(x['images']) > per: parts.append(cur); cur = []
        cur.append(x)
    if cur: parts.append(cur)
    for f in os.listdir(RD):
        if re.fullmatch(r'kec_dating_\d+\.json', f): os.remove(os.path.join(RD, f))
    os.makedirs(os.path.join(RD, 'out'), exist_ok=True)
    for k, part in enumerate(parts, 1):
        name = 'kec_dating_%d' % k; f = os.path.join(RD, name + '.json'); dump(part, f)
        o = os.path.join(RD, 'out', name + '_opus.json')
        jobs.append({'task': '%s: %d items, %d images' % (name, len(part), sum(len(y['images']) for y in part)), 'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Batch: %s. Output: %s.' % (PROMPT, f, o)})
    dump(jobs, os.path.join(RD, 'kec_dating.json'))
    print(len(items), 'items', sum(len(x['images']) for x in items), 'images', len(jobs), 'jobs')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'stats'
    if cmd == 'stats': run(False)
    elif cmd == 'write': run(True)
    elif cmd == 'checks': run(False, True)
    elif cmd == 'batches': batches()
