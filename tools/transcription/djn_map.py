# djn_map.py: the loci of Barbeyrac's French (PUF34, Le droit de la nature et des gens, 1706; the printing of 1734,
# texts/pufendorf-barbeyrac-1734) that translate a unit of Pufendorf, De jure naturae et gentium (Amsterdam 1688; edition
# pufendorf-de-jure-naturae-1688), and the rule by which a reuse row on PUF34 reaches the Latin (tools/link_editions.py).
#  - puf34(uid): Barbeyrac numbers the §§ as the Latin in 70 of the 74 chapters. His notes name the four that differ:
#    III.6, his § 4 is Latin § 5 and his § 5 Latin § 4 ("Ce paragraphe & le suivant sont transposez dans ma Traduction", § 4 n. 1);
#    VI.2, his §§ 10, 11, 12 are Latin §§ 11, 12, 10 ("Celui-ci est le 11. le suivant, le 12. & le dernier, le 10.", § 10 n. 1);
#    VIII.6, he leaves out Latin §§ 15, 17 and 19, "ne contenant que de simples renvois à GROTIUS": his §§ 15-23 are Latin 16,
#    18, 20-26 (§ 15 n. 1); VIII.7, he leaves out Latin §§ 9 and 13 for the same reason: his §§ 9-14 are Latin 10-12, 14-16
#    (§ 9 n. 1). Latin §§ VIII.6.15, 17, 19 and VIII.7.9, 13 have no French. Chapter heads (I.1.0) and the prefaces get none.
#  - row(path, r, inv): the Latin unit of a row, or None. A row links when its source passage is Pufendorf's text (family P,
#    no sourcePart) and its locus names a § ("Liv. II ch. III § 23"). Rows on Barbeyrac's notes (", n. 3"; family Bb), his
#    preface and the chapter titles (a locus with no §) get none.
#    The locus of a row was read from the § markers of the transcription. They stop early in III.5 (after § 4), VIII.4 (after
#    § 27) and VIII.6 (after § 19), and a side title can stand on the next §. Where the page shows the passage in another §
#    of the same chapter, the row takes that § (returned as `locus`): its passage stands in that § of the body text (at least
#    0.75 of its 5-letter sequences, on the row's scan or the next, and less than 0.5 in the § the locus names), or it is the
#    side title of that § (an unmarked margin item, on a page with as many such items as § starts).
#    Barbeyrac's French § VIII.6.21 is De officio II.16.14 (his note 1: the Latin § 24 only refers to Grotius). In 19 other
#    places his notes say he took a phrase, a sentence or the rest of a § from De officio (once from the Elementa) into the
#    text (INSERTED). A row gets none when at least half of its passage stands in such a passage.
import json, os, re, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII']
def _rom(n):
    out = ''
    for v, s in ((50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += s; n -= v
    return out
def _int(s):
    v = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}; t = 0
    for a, nx in zip(s, s[1:] + ' '): t += -v[a] if nx != ' ' and v.get(nx, 0) > v[a] else v[a]
    return t
# French § -> Latin § where they differ, by chapter
FR = {('III', 6): {4: 5, 5: 4}, ('VI', 2): {10: 11, 11: 12, 12: 10},
      ('VIII', 6): {15: 16, 16: 18, 17: 20, 18: 21, 19: 22, 20: 23, 21: 24, 22: 25, 23: 26},
      ('VIII', 7): {9: 10, 10: 11, 11: 12, 12: 14, 13: 15, 14: 16}}
LA = {k: {l: f for f, l in v.items()} for k, v in FR.items()}
def latin(b, c, f):
    """The Latin § of French § f of book b (Roman), chapter c."""
    return FR.get((b, c), {}).get(f, f)
def puf34(uid):
    m = re.fullmatch(r'(I|II|III|IV|V|VI|VII|VIII)\.(\d+)\.(\d+)', uid)
    if not m or m.group(3) == '0': return []
    b, c, n = m.group(1), int(m.group(2)), int(m.group(3))
    f = LA.get((b, c), {}).get(n, None if n in FR.get((b, c), {}) else n)
    return [] if f is None else ['Liv. %s ch. %s § %d' % (b, _rom(c), f)]
LOCUS = re.compile(r'Liv\. ([IVX]+) ch\. ([IVXL]+) § (\d+)')
NOT_LATIN = {(8, 6, 21): "Barbeyrac's § VIII.6.21 is De officio II.16.14; the Latin § 24 only refers to Grotius (his note 1)"}
# Passages Barbeyrac took from De officio (DO) into the text, as his notes say: (volume, scan of the note call, first words,
# last words or None for the first words alone, the note). The rest of his § VII.9.2 runs over four pages.
INSERTED = [
    ('T1', 220, "que, s'il est absent, elle le souhaite avec une ardeur extrême", None, 'I.4.6 n. 1: DO I.1.13'),
    ('T1', 306, "aux défenses d'une autre Loi", None, 'I.9 n. 9: Elementa p. 319'),
    ('T1', 444, 'en prenant de si bonnes précautions', 'mauvais succès de son entreprise', 'II.5.1 n. 2: DO I.5.12'),
    ('T1', 553, "homme, par exemple, m'ait empêché de me noier", "m'avoit jetté dans l'eau", 'III.3.16 n. 3: DO I.8.6'),
    ('T2', 21, 'une chose à plus haut prix, lors qu', 'vendue autrement', 'V.1.10 n. 1: DO I.14.6'),
    ('T2', 91, 'Que le Preneur doit jouïr en bon Pére de famille', 'dédommager le Propriétaire', 'V.6.3 n. 3: DO I.15.10'),
    ('T2', 203, 'renferme une promesse tacite', 'telle société', 'VI.1 n. 3: DO II.2.4'),
    ('T2', 282, "comme d'avoir une meilleure Education", 'commoditez de la Vie', 'VII.1 n. 3: DO II.5.7'),
    ('T2', 288, '& pour déterminer efficacement les volontez', 'prêter leur secours', 'VII.1.10 n. 2: DO II.5.8'),
    ('T2', 329, "met en sûreté celle d'autrui", None, 'VII.4.2 n. 2: DO II.7.2'),
    ('T2', 349, "ROME est par tout où se trouve l'Empereur", None, 'VII.5.10 n. 3: DO II.8.10'),
    ('T2', 369, 'dépendent de la', 'dans leur durée', 'VII.6.3 n. 3: DO II.9.3'),
    ('T2', 412, 'que de prendre les armes contre son Souverain', 'Pére de la Patrie', 'VII.8 n. 6: DO II.9.4'),
    ('T2', 425, 'Pour se rendre ensuite capables', "l'exercice actuel de leurs Devoirs", 'VII.9.2 n. 5: DO II.11.2'),
    ('T2', 458, "reste, ce que nous avons dit, qu'un Soldat", 'que ne le seroit ce poste', 'VIII.2 n. 3: DO II.13.2'),
    ('T2', 565, "la crainte que l'on a de la puissance d'un Voisin", '& autres motifs semblables', 'VIII.6 n. 6: DO II.16.3'),
    ('T2', 574, 'si on est tenu de livrer un Coupable', "contre l'Etat d'où il s'est sauvé", 'VIII.6.12 n. 2: DO II.16.9'),
    ('T2', 574, 'encore un usage établi entre les Peuples', 'souvent un prélude de la Guerre', 'VIII.6.13 n. 1: DO II.16.10'),
    ('T2', 600, 'toutes les Alliances, tant Egales', 'leur intérêt commun', 'VIII.9.6 n. 1: DO II.17.6'),
]

def _key(s):
    out = []
    for ch in s.lower():
        if ch in 'æ': out.append('ae'); continue
        if ch in 'œ': out.append('oe'); continue
        c = unicodedata.normalize('NFD', ch)[0]
        if c in 'ſf': c = 's'
        if 'a' <= c <= 'z': out.append(c)
    return ''.join(out)
def _grams(k, n=5): return {k[i:i + n] for i in range(len(k) - n + 1)}
_P = None
def _pages():
    """Per scan of PUF34: the body text cut into §§ by the markers and by the printed headings "§. XX." where a marker is
    missing [(book, chap, §, 5-grams)]; the side titles (unmarked margin items); the §§ that start on the page; the 5-grams
    of the passages taken from De officio [(volume, scans, 5-grams, note)]."""
    global _P
    if _P is not None: return _P
    seg, side, starts, text = {}, {}, {}, {}
    book = chap = sec = None
    for v in ('T1', 'T2'):
        with open(os.path.join(ROOT, 'texts', 'pufendorf-barbeyrac-1734', 'PUF34%s.json' % v), encoding='utf-8') as f: d = json.load(f)
        for p in d['pages']:
            if p.get('kind') != 'text': continue
            k = (v, p['scan']); L = seg[k] = []; S = starts[k] = []; buf = ''; text[k] = p.get('body') or ''
            for t in re.split(r'(<<[^>]*>>|(?m:^)§\.\s*[IVXL]+\s*\.)', p.get('body') or ''):
                if not t: continue
                m = re.fullmatch(r'<<(LIVRE|CHAP|§) (\d+)>>', t)
                h = re.fullmatch(r'§\.\s*([IVXL]+)\s*\.', t)
                if m or (h and sec is not None and _int(h.group(1)) == sec + 1):
                    if buf.strip(): L.append((book, chap, sec, _grams(_key(buf))))
                    buf = ''
                    if h: sec += 1; S.append((book, chap, sec)); buf = t; continue
                    if m.group(1) == 'LIVRE': book, chap, sec = int(m.group(2)), None, None
                    elif m.group(1) == 'CHAP': chap, sec = int(m.group(2)), None
                    else:
                        if (book, chap, int(m.group(2))) not in S: S.append((book, chap, int(m.group(2))))
                        sec = int(m.group(2))
                    continue
                buf += t
            if buf.strip(): L.append((book, chap, sec, _grams(_key(buf))))
            side[k] = [_grams(_key(mg['text'])) for mg in (p.get('margin') or []) if not mg.get('mark')]
    ins = []
    for v, s, a, z, note in INSERTED:
        ks = [_key(re.sub(r'<[^>]+>|-\n', '', text.get((v, s + d), ''))) for d in range(4)]
        k = ''.join(ks); i = k.index(_key(a)); j = i + len(_key(a)) if z is None else k.index(_key(z), i) + len(_key(z))
        last = s; n = 0
        for d, x in enumerate(ks):
            if n < j: last = s + d
            n += len(x)
        ins.append((v, range(s, last + 1), _grams(k[i:j]), note))
    _P = (seg, side, starts, ins)
    return _P

def place(r):
    """(book, chap, §) of the French where the row's source passage stands, by the page; None where the page does not decide."""
    m = LOCUS.fullmatch(r.get('locus') or ''); pm = re.fullmatch(r'PUF34(T\d)\.p(\d+)', r.get('page') or '')
    if not m or not pm: return None
    b, c, f = _int(m.group(1)), _int(m.group(2)), int(m.group(3)); v, s = pm.group(1), int(pm.group(2))
    seg, side, starts, _ = _pages(); q = _grams(_key(r.get('source') or ''))
    if not q: return None
    M, S = side.get((v, s), []), starts.get((v, s), [])
    if M and len(M) == len(S):
        sc, i = max((len(q & g) / len(q), i) for i, g in enumerate(M))
        if sc >= 0.8 and S[i][:2] == (b, c): return S[i]
    best, own = (0, None), 0
    for d in (0, 1):
        for (bb, cc, ff, g) in seg.get((v, s + d), []):
            sc = len(q & g) / len(q)
            if (bb, cc, ff) == (b, c, f): own = max(own, sc)
            if sc > best[0]: best = (sc, (bb, cc, ff))
    if best[0] >= 0.75 and own < 0.5 and best[1][:2] == (b, c): return best[1]
    return None

def resolve(r):
    """(French locus the row's passage stands in, Latin unit or None, reason)."""
    if r.get('family') != 'P' or r.get('sourcePart', 'text') != 'text': return None, None, "Barbeyrac's note or preface"
    m = LOCUS.fullmatch(r.get('locus') or '')
    if not m: return None, None, 'no § in the locus (preface, chapter title or note)'
    b, c, f = _int(m.group(1)), _int(m.group(2)), int(m.group(3))
    p = place(r)
    if p and p != (b, c, f): b, c, f = p
    loc = 'Liv. %s ch. %s § %d' % (ROM[b], _rom(c), f)
    if (b, c, f) in NOT_LATIN: return loc, None, NOT_LATIN[(b, c, f)]
    pm = re.fullmatch(r'PUF34(T\d)\.p(\d+)', r.get('page') or '')
    q = _grams(_key(r.get('source') or ''))
    for v, scans, g, note in _pages()[3]:
        if pm and pm.group(1) == v and int(pm.group(2)) in scans and q and len(q & g) / len(q) >= 0.5:
            return loc, None, 'Barbeyrac took the passage from De officio, not in the Latin (%s)' % note
    return loc, '%s.%d.%d' % (ROM[b], c, latin(ROM[b], c, f)), ''

def row(path, r, inv):
    """For tools/link_editions.py: (Latin unit, extra fields of `repeats`) or (None, {}). inv: French locus -> unit, from puf34.
    A row that stands on a heading unit of its own edition (number 0) gets none: tools/check_links.js counts headings as not
    shown, so the "reused in" link the Latin edition would draw to it counts as dead (Burlamaqui 1747 row 3571, on P2.12.0)."""
    if re.search(r'\.0$', r.get('unit') or ''): return None, {}
    loc, uid, why = resolve(r)
    if not uid: return None, {}
    assert inv.get(loc) in (uid, None), (path, r['id'], loc, uid, inv.get(loc))
    return inv.get(loc), ({'locus': loc} if loc != r.get('locus') else {})
