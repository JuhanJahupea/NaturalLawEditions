# en_align_cum.py <text.json>: the English layer of Cumberland, De legibus naturae (London 1672): A Treatise of the Laws of Nature
# (London 1727), John Maxwell's translation, from the page transcription (texts/cumberland-de-legibus-1672/MAX27.json; work/tr/MAX27
# before export), aligned with the Latin by sentence length (Gale-Church costs and priors, as in en_align_hei.py).
# Writes editions/cumberland-de-legibus-1672/layers/english.json.
#  - English units: the Introduction's §§ 1-30 (the Latin Prolegomena) and each chapter's §§; a chapter's text before its first
#    numbered § is its § 1. The two heading lines of a chapter, the § numerals, Maxwell's footnotes and marginal summaries are left out.
#  - Maxwell numbers most §§ as the Latin. Where he does not, a block of Latin §§ is aligned with a block of his (BLOCKS): he splits
#    Latin II § 28 into his §§ 28-29, joins Latin VIII §§ 12-17 into his §§ 12-13, and Latin IX §§ 10-23 into his §§ 9-14
#    (the 1672 print has no IX § 9). The English sentences of a block go to the Latin § of the sentences they align with.
#  - The dedication and the Alloquium have no English: Maxwell did not translate them. Maxwell's remarks after Chapters I-V and the
#    half-title before Chapter I are left out.
import sys, os, re, json, math, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
tf = sys.argv[1]
T = json.load(open(tf)); ED = 'cumberland-de-legibus-1672'
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX']
def mpages():
    f = os.path.join(ROOT, 'texts', ED, 'MAX27.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/MAX27/s*.json'))]
    return sorted(P, key=lambda p: int(p['scan']))
# Maxwell's own remarks after Chapters I-V ("REMARK on Chap. I.", "General Remarks on Chap. II.", with an extract of Wollaston
# after Chapter III) run to the next chapter: they are left out, § markers inside them too.
EN = {}; cur = None; skip = 0; div = None; remark = False
for p in mpages():
    head = int(p['scan']) == 243
    for ln in p.get('body', '').split('\n'):
        st = ln.strip(); m = re.match(r'<<(CONTENTS|CONT|INTRODUCTION|CHAP|§)(?: (\d+))?>>$', st)
        if re.match(r'(?i)(general\s+)?remarks?\s+on\s+chap', re.sub(r'<[^>]+>', '', st)): remark = True; continue
        if remark and not (m and m.group(1) in ('CHAP', 'CONTENTS', 'CONT', 'INTRODUCTION')): continue
        if m: head = False
        if head: continue   # scan 243: the half-title before Chap. I
        remark = False
        if m:
            k, n = m.group(1), int(m.group(2)) if m.group(2) else None
            if k in ('CONTENTS', 'CONT'): div = None; cur = None
            elif k == 'INTRODUCTION': div = 'Prol'; cur = None; skip = 1
            elif k == 'CHAP': div = ROM[n - 1]; skip = 2; cur = EN.setdefault('%s.1' % div, {'page': None, 'parts': []})
            elif div: cur = EN.setdefault('%s.%d' % (div, n), {'page': p['page'], 'parts': []})
            continue
        if not st or div is None: continue
        if skip: skip -= 1; continue
        if cur is None: continue
        if cur['page'] is None: cur['page'] = p['page']
        cur['parts'].append(st)
for k, e in EN.items():
    t = ' '.join(e.pop('parts')); t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'^\s*§\.?\s*[IVXLC]+\.\s*', '', t)          # the § numeral
    t = re.sub(r'\s+([;:,.?!])', r'\1', t)                   # a space the 1727 print sets before a stop
    e['text'] = re.sub(r'\s+', ' ', t).strip()
LA_ABBR = r'(?:§|L|N|l|lib|Lib|c|cap|Cap|p|pp|n|v|vid|Vid|seq|seqq|conf|cf|ibid|Ibid|Id|id|Tom|tom|Gen|Exod|Levit|Deut|Matth|Rom|Cor|Act|Joh|Luc|Marc|Hebr|Ps|Prov|Eccl|Cic|Off|Sen|Ep|Dig|Cod|Inst|Nov|tit|leg|art|sect|Sect|ult|pen|D|C|M|S|T|Q|Sam|Reg|Ezech|Jer|Esa|Philipp|Ephes|Gal|Col|Thess|Tim|Tit|Pet|Jac|Civ|Leviath|Ang|Lat|Dn|Dr|Ed)'
EN_ABBR = r'(?:§|§§|L|N|l|lib|Lib|c|cap|Cap|p|pp|n|no|v|ver|vid|seq|sequ|cf|viz|etc|Mr|St|Dr|vol|ch|chap|Chap|ff|Ibid|ibid|Id|Tom|Gen|Exod|Deut|Matth|Rom|Cor|Act|Joh|Luc|Marc|Hebr|Ps|Prov|Cic|Off|Sen|Ep|Dig|Cod|Inst|Nov|tit|art|sec|sect|Sect|D|C|M|S|T|Sam|Reg|Ezek|Jer|Isa|Ephes|Gal|Col|Thess|Tim|Pet|Civ|Leviath|Ed|Cant|Exercit)'
def sentences(t, abbr):
    out, start, depth = [], 0, 0
    for i, ch in enumerate(t):
        if ch in '([': depth += 1
        elif ch in ')]': depth = max(0, depth - 1)
        if ch not in '.?!' or depth: continue
        m = re.match(r'[.?!]["»”’)]*\s+(?=(?:<[^>]+>)*[«"“A-ZÆŒ(])', t[i:])
        if not m: continue
        pre = t[max(0, i - 14):i + 1]
        if re.search(r'(?:^|[\s(>])' + abbr + r'\.$', pre) or re.search(r'\b\d+\.$', pre) or re.search(r'(?:^|\s)[IVXLC]+\.$', pre): continue
        end = i + 1
        while end < len(t) and t[end] in '"»”’)': end += 1
        if t[start:end].strip(): out.append((start, end))
        start = i + len(m.group(0))
    if t[start:].strip(): out.append((start, len(t.rstrip())))
    return out
def phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
PRIOR = {(1, 1): .89, (1, 0): .005, (0, 1): .005, (2, 1): .0445, (1, 2): .0445, (2, 2): .011, (3, 1): .003, (1, 3): .003, (3, 2): .002, (2, 3): .002,
         (4, 1): .0005, (1, 4): .0005, (5, 1): .0002, (1, 5): .0002, (4, 2): .0002, (2, 4): .0002}
def cost(lf, le, c, s2=6.8):
    if lf == 0 or le == 0: return 0.0
    m = (lf + le / c) / 2; d = (le - lf * c) / math.sqrt(m * s2)
    return -math.log(max(1e-12, 2 * (1 - phi(abs(d)))))
def align(F, E, C):
    """Gale-Church over Latin spans F (lengths) and English sentences E: groups [[latin idx], [english idx]]."""
    n, m = len(F), len(E); INF = float('inf')
    Dm = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]; Dm[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if Dm[i][j] == INF: continue
            for (p, q), pr in PRIOR.items():
                if i + p > n or j + q > m: continue
                lf = sum(F[x] for x in range(i, i + p)); le = sum(len(E[y]) for y in range(j, j + q))
                cc = Dm[i][j] - math.log(pr) + cost(lf, le, C)
                if cc < Dm[i + p][j + q]: Dm[i + p][j + q] = cc; B[i + p][j + q] = (p, q)
    groups = []; i, j = n, m
    while i or j:
        p, q = B[i][j]; groups.append([list(range(i - p, i)), list(range(j - q, j))]); i -= p; j -= q
    groups.reverse(); k = 0
    while k + 1 < len(groups):
        g, h = groups[k], groups[k + 1]
        if (not g[1] and not h[0]) or (not g[0] and not h[1]): groups[k:k + 2] = [[g[0] + h[0], g[1] + h[1]]]; k = max(0, k - 1)
        else: k += 1
    if (n == 1 or m == 1) and n and m: groups = [[list(range(n)), list(range(m))]]
    return groups
U = {u['id']: u for u in T['units'] if u['kind'] != 'heading'}
# Hand alignment (2026-12-24). The flag readers found Latin and English in different pairs in II.24, V.51, V.56, V.58 and VI.6-7;
# a check for a unit that ends with Latin alone next to one that begins with English alone found II.12-13, VIII.11-12, IX.1-2 and
# IX.8, and V.20 has the faults of V.56. In VIII.11 Maxwell also moves a clause to the next sentence. The causes: Maxwell begins some §§ one to eleven sentences away from the Latin (MOVES);
# a parenthesis the 1727 print opens and never closes ("(which is a Liquor" in II.24, "(see his Epistle" in V.56, "( which ( which"
# in V.20) makes one English sentence of half a page; a paragraph break with no space after its stop joins two Latin sentences.
# MOVES: (Maxwell's §, the Latin § whose English it holds, first words). Where the Latin § comes first, the English before the first
# words goes to the end of its English; where it comes after, the English from the first words on goes to the start of its
# English. A § whose English now begins elsewhere takes the page of the 1727 print where its first sentence stands.
MOVES = [('II.13', 'II.12', 'For, since the Life, Health'), ('V.52', 'V.51', 'Because I have before'),
         ('V.57', 'V.58', 'I have laid down these Observations'), ('VI.6', 'VI.7', 'From this Moderation'),
         ('VIII.12', 'VIII.11', 'Farther; hence may very clearly'), ('IX.2', 'IX.1', 'Having discovered, from these Natural'),
         ('IX.9', 'IX.8', 'All those Arguments, by which he endeavours')]
def letters(t): return re.sub(r'[^a-z]', '', re.sub(r'<[^>]+>', '', t).lower())
MPAGES = [(p['page'], letters(p.get('body', ''))) for p in mpages()]
def page_of(s, default):
    k = letters(s)
    for n in (40, 20):
        hits = [pg for pg, b in MPAGES if k[:n] in b]
        if len(hits) == 1: return hits[0]
    return default
def at(text, words):
    i = text.find(words); assert i >= 0 and text.find(words, i + 1) < 0, (words, text[:60]); return i
UORD = {u['id']: i for i, u in enumerate(T['units'])}
for src, dst, words in MOVES:
    t = EN[src]['text']; i = at(t, words)
    if UORD[dst] < UORD.get(src, UORD[dst] + 1):   # IX.9 is Maxwell's: no Latin § of that number; it follows IX.8
        EN[dst]['text'] += ' ' + t[:i].strip(); EN[src]['text'] = t[i:]; EN[src]['page'] = page_of(t[i:], EN[src]['page'])
    else:
        EN[dst]['text'] = t[i:].strip() + ' ' + EN[dst]['text']; EN[src]['text'] = t[:i].strip(); EN[dst]['page'] = page_of(t[i:], EN[dst]['page'])
def r(div, a, b): return ['%s.%d' % (div, k) for k in range(a, b + 1)]
BLOCKS = [(['II.28'], r('II', 28, 29)), (['II.29'], ['II.30']), (['II.30'], ['II.31']),
          (r('VIII', 12, 17), r('VIII', 12, 13)),
          (r('IX', 10, 11), ['IX.9']), (r('IX', 12, 13), ['IX.10']), (r('IX', 14, 16), ['IX.11']), (['IX.17'], ['IX.12']),
          (r('IX', 18, 22), ['IX.13']), (['IX.23'], ['IX.14'])]
inblock = {x for b in BLOCKS for x in b[0]}; eblock = {x for b in BLOCKS for x in b[1]}
for uid in U:
    if uid in inblock or uid.split('.')[0] in ('Ded', 'Allo'): continue
    if uid in EN and uid not in eblock: BLOCKS.append(([uid], [uid]))
used = {e for b in BLOCKS for e in b[1]}
assert not set(EN) - used, sorted(set(EN) - used)
missing = [e for b in BLOCKS for e in b[1] if e not in EN]; assert not missing, missing
C = sum(len(EN[e]['text']) for b in BLOCKS for e in b[1]) / sum(len(U[l]['text']) for b in BLOCKS for l in b[0])
def lspans(uid):
    lt = U[uid]['text']; F = sentences(lt, LA_ABBR)
    if len(F) > 1 and re.fullmatch(r'\s*(<i>)?§\.?\s*[IVXLC\d]+\.\s*', lt[F[0][0]:F[0][1]]): F = [[F[0][0], F[1][1]]] + F[2:]
    return [list(x) for x in F]
ASSIGN = collections.defaultdict(list); PAGE = {}
for L, E in BLOCKS:
    S = [EN[e]['text'][x:y].strip() for e in E for x, y in sentences(EN[e]['text'], EN_ABBR)]
    if len(L) == 1: ASSIGN[L[0]] += S; PAGE[L[0]] = EN[E[0]]['page']; continue
    F, owner = [], []
    for l in L:
        for x, y in lspans(l): F.append(y - x); owner.append(l)
    last = L[0]
    for f, e in align(F, S, C):   # an English-only group goes with the Latin § before it
        l = owner[f[0]] if f else last
        for j in e: ASSIGN[l].append(S[j])
        last = l
    # the English page of a Latin § in a block: the page of the 1727 print where its first sentence stands
    for l in L: PAGE[l] = page_of(ASSIGN[l][0], EN[E[0]]['page']) if ASSIGN[l] else EN[E[0]]['page']
# HAND[uid]: the groups of a unit aligned by hand, each by the first words of its Latin and of its English (after MOVES). A group runs
# to the next group's first words; the text is cut there and each piece is split into sentences.
HAND = {
    'II.24': [
        ('§. XXIV.', 'Secondly; In the human Body'), ('Sanguinis autem mensura', 'The Quantity of Blood varies'),
        ('Observârunt autem', 'Charlton, Lower'), ('Si itaque supponamus', 'If, therefore, we suppose'),
        ('Non multùm ab hâc', "Glisson's Computation"), ('In ove autem', 'But in a Sheep'), ('Hinc autem inferre licet', 'Hence we may infer'),
        ('In piscibus autem', 'But, in Fish and Birds'), ('In confesso', 'Anatomists likewise agree'), ('A copia autem', 'From the Plenty and Heat'),
        ('Id solum hîc', 'I thought proper to add here'), ('Modus autem quo', 'The manner how the Spirits'),
        ('Nostro sufficit', 'It is sufficient for my present'), ('Ego hoc tantùm', 'This further, only'),
        ('Quinetiam, fortasse', 'Further, it may not'), ('Nec prætereundum', 'Nor ought it to be omitted'),
        ('Hinc enim non solùm', 'For, hence, we are not only'), ('Ratio autem ob quam', 'The reason why I am of Opinion'),
        ('Videtur itaque mihi', 'It seems to me, that, while'), ('Crediderim itaque', 'Hence I think it probable'),
        ('Hinc opinor ascendere', 'Hence I imagine'), ('E trunco autem', 'From the ascending Trunk'),
        ('Non ego magnum', 'I do not think, that the Difference'), ('Adjungam itaque', 'I will therefore add another'),
        ('E fœlici autem concursu', 'From the happy Concurrence'), ('Non esset difficile', 'To confirm the Ascent'),
        ('Lector qui plura', 'The Reader, who desires'), ('Nec his quicquam obest', 'Nor is it any Objection'),
        ('Concedi enim potest', 'It may be granted'), ('Quinetiam tantillum', 'Moreover, so small'),
        ('Restat ut aliquid', 'I should now take notice'), ('Verùm hæc adeò plenè', 'Spirits. But Willis'),
        ('Mihi satìs est', 'It is sufficient for me, to have'), ('Hoc solum visum', 'This, however, I think proper'),
        ('Immo è contrà', 'On the contrary, I think Malpighius'), ('Vide Malpig', 'See Malpigh')],
    'V.20': [
        ('§. XX.', 'I chuse the rather'), ('Manifestum enim est', 'For it is manifest, both'), ('Idque  clariùs', 'Which will appear more clearly'),
        ('Hîc hoc solum', 'Here I have thought proper'), ('Omnes enim Virtutes', 'For all the Virtues spring'),
        ('Exæque omnes', 'And they are all only'), ('Nulla autem esse potest', 'But there can be no Happiness'),
        ('Nec prudentia esse', 'Nor can there be any Prudence'), ('Hoc est, si nihil', 'That is, if nothing be good'),
        ('Si publicum bonum', 'For Example, if the Publick'), ('Certè potentia', 'Certainly Power'),
        ('Quinetiam idcirco', 'This Reasoning is yet'), ('His autem nulla', 'But there is left no Subject'), ('His sublatis', 'Take them away')],
    'V.51': [
        ('§. LI.', 'Secondly, if by Security'), ('Necesse est autem ut cùm pericula', 'We must, however, when we compare'),
        ('Præterea etiam conferenda', 'Nor are these to be compar'), ('Ostensum autem est à me antea', 'I have already prov'),
        ('Hîc tantùm placet adjicere', 'However, I thought fit here to add'), ('Exempli gratiâ, cùm probare', 'As for Example, when he endeavours'),
        ('Cùm itaque in hoc casu', 'Since therefore, in this Instance'), ('Quisquis enim entium omnium', 'For whoever diligently considers'),
        ('Ea miseria pœnæ', 'That Misery is no contemptible'), ('Simile est quod in', 'Of a piece with this'),
        ('In Latina Editione', 'In the Latin Edition'), ('Quòd si pœnæ hæ', 'But, if these Punishments follow'),
        ('Non potest enim pœna', 'For Punishment cannot be inflicted'), ('Denique etsi è sola', "Altho' the Security of Just Men"),
        ('Nec quicquam in contrarium', 'Nor do some Examples')],
    'V.56': [
        ('§. LVI.', 'To this, if any one'), ('Enimvero Hobbius', 'Hobbes indeed alledges'), ('Videantur ejus verba', '(see his Epistle Dedicatory'),
        ('Postea in lib. de Homine', 'He tells us afterwards'), ('Hæc ego in humani', 'I look upon these Expressions'),
        ('In his tamen fundamenta', 'Yet upon these Principles'), ('Hobbiana enim methodus', "For Hobbes's Method"),
        ('Talia enim animalia', 'For such Animals cannot'), ('At si maxima pars', 'But, if the greatest Part'),
        ('Homines si tam malæ', 'If Men were as Faithless'), ('Necesse est ut pacta', 'It is necessary, "That Compacts'),
        ('Non possunt autem pacta', 'But "these Compacts'), ('Causæ enim vires', 'For the Powers of the Cause'),
        ('Nec quicquam idoneum', 'Nor can any adequate Cause'), ('Hæc si non sufficiant', 'If these be not sufficient'),
        ('Nam suffossis', "When the Foundation is undermin'd"), ('Verùm sufficiant hæc', 'So much may suffice')],
    'V.58': [
        ('§. LVIII.', 'I have laid down these Observations'), ('Lemmatis autem illius veritas', 'The Truth of the foregoing Lemma'),
        ('Cætera nempe bona', 'Other Advantages, which we cannot'), ('Non enim expectandum est', 'For it is not to be expected'),
        ('Effecta hæc actuum', 'These Effects of the Actions'), ('Lucri enim ut plurimùm', 'The value of a probable Gain'),
        ('Quanquam itaque aliquando', "Altho' therefore he who has aim"), ('Quemadmodum contingere potest', 'Just as it may happen'),
        ('Similitérque de damno', 'The like Judgment is to be made'), ('At si exemplum', 'But, if an Illustration from Nature'),
        ('Ventriculus ac intestina', 'The Stomach and Intestines'), ('At quoniam id certiùs', 'But, because that will more certainly'),
        ('Quoniam autem Lemmatis hujus', 'But, because the knowledge of this'), ('Præterea autem, cùm assensus', 'Farther; Since the assent'),
        ('Nullum enim est periculum', 'There is no danger of our making'), ('Mala enim omnia moralia', 'For all Moral Evils come'),
        ('Suadet itaque prima causa', '"The First Cause, therefore'), ('At qui suadet per argumenta', 'But "His Admonition'),
        ('Quod factu optimum', 'What the Roman Senate'), ('Ejus enim voluntas', 'For his Will, for this very Reason'),
        ('His tandem peractis', 'From what I have laid down'), ('Verùm hæc Lectorum', 'But these Points I thought')],
    'VIII.11': [
        ('§. XI.', 'I have thus briefly'), ('Mens autem hominis', 'The Mind of Man'), ('Priorem imitatur', 'A private Person imitates'),
        ('At qui præsunt', 'But they who preside'), ('Civitati Dei satìs', 'They think they sufficiently'),
        ('Hâc itaque methodo', 'It was very easy and necessary'), ('A totius autem cura', 'But, when we proceed'),
        ('Stabilitis autem hisce', 'These Laws being establish'), ('Constat enim omnes partes', 'For it is evident, “That all the Parts')],
    'VI.6': [
        ('§. VI.', 'The immediate, most general'), ('Est enim quædam judicii', 'For there is a kind of Immutability'),
        ('Constantia autem in prosecutione', 'Constancy in the Prosecution'), ('2. Moderatio est', '2. Moderation is'),
        ('At quia Prudentia', 'But, because Prudence always'), ('Supponimus autem', 'I suppose in the foregoing')],
    'VI.7': [
        ('§. VII.', 'From this Moderation'), ('Fatemur interim', 'I own, Moderation'), ('Hæc enim sese exerit', 'For this exerts itself'),
        ('Quoniam autem ejusdem', 'It belongs to the same Benevolence'), ('Fit enim haud rarò', 'For it often happens'),
        ('Postulat autem Boni', 'But the Love of the Common Good'), ('E lege hac naturali', 'From this Law of Nature'),
        ('Nihilominus quoniam', 'Yet, because it has other Uses')]}
def pieces(text, cuts, abbr):
    """Sentence spans of text cut at the positions cuts (the first is 0): one list of spans per piece."""
    cuts = cuts + [len(text)]
    return [[[a + x, a + y] for x, y in sentences(text[a:b], abbr)] for a, b in zip(cuts, cuts[1:])]
for uid, G in HAND.items():
    et = ' '.join(ASSIGN[uid]); lt = U[uid]['text']
    lc = [at(lt, g[0]) for g in G if g[0]]; ec = [at(et, g[1]) for g in G if g[1]]
    assert lc[0] == 0 and ec[0] == 0 and lc == sorted(lc) and ec == sorted(ec), uid
    LP, EP = pieces(lt, lc, LA_ABBR), pieces(et, ec, EN_ABBR)
    if len(LP[0]) > 1 and re.fullmatch(r'\s*(<i>)?§\.?\s*[IVXLC\d]+\.\s*', lt[LP[0][0][0]:LP[0][0][1]]): LP[0][0:2] = [[LP[0][0][0], LP[0][1][1]]]
    F, S, groups, li, ei = [], [], [], 0, 0
    for la, en in G:
        f = LP[li] if la else []; e = EP[ei] if en else []; li += bool(la); ei += bool(en)
        groups.append([list(range(len(F), len(F) + len(f))), list(range(len(S), len(S) + len(e)))])
        F += f; S += [et[x:y].strip() for x, y in e]
    ASSIGN[uid] = S; HAND[uid] = (F, groups)
layer, st = {}, collections.Counter()
for uid, E in ASSIGN.items():
    if uid in HAND: F, groups = HAND[uid]
    else:
        F = lspans(uid)
        groups = align([y - x for x, y in F], E, C) if E else [[list(range(len(F))), []]]
    layer[uid] = {'page': PAGE[uid], 'sents': E, 'notes': [], 'fr': F, 'align': groups, 'flags': []}
    st['units'] += 1; st['groups'] += len(groups); st['1-1'] += sum(1 for f, e in groups if len(f) == 1 and len(e) == 1)
    st['la only'] += sum(1 for f, e in groups if not e); st['en only'] += sum(1 for f, e in groups if not f)
order = {u['id']: i for i, u in enumerate(T['units'])}
layer = dict(sorted(layer.items(), key=lambda kv: order[kv[0]]))
p = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
moved = collections.Counter()
for k, u in layer.items():
    o = old.get(k)
    if not (o and o.get('flags')): continue
    if o['sents'] == u['sents'] and o['fr'] == u['fr'] and o['align'] == u['align']: u['flags'] = o['flags']; continue
    # the alignment changed: a flag goes to the new pair that holds both its phrases, else it is reported and dropped
    lt = U[k]['text']
    for f in o['flags']:
        ks = [j for j, (a, b) in enumerate(u['align']) if f['fr'] in ' '.join(lt[u['fr'][i][0]:u['fr'][i][1]] for i in a)
              and f['en'] in ' '.join(u['sents'][i] for i in b)]
        if ks: u['flags'].append(dict(f, k=ks[0])); moved['flags moved'] += 1
        else: moved['flags dropped'] += 1; print('flag dropped:', k, f['k'], f['fr'][:40], '|', f['en'][:40])
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation',
     'source': "Richard Cumberland, A Treatise of the Laws of Nature, made English from the Latin by John Maxwell (London: R. Phillips, 1727), "
               "the Introduction and Chapters I-IX, transcribed from the York University copy (archive.org treatiseoflawsof00cumbuoft). "
               "Maxwell's dedication, preface, introductory essays, remarks after Chapters I-V, footnotes, marginal summaries, appendices and index are left out.",
     'description': 'page: page of the 1727 print where the English of the unit begins. sents: English sentences. fr: spans of the Latin sentences in the unit text. '
                    'align: groups [[Latin sentence indices], [English sentence indices]], by sentence length within each §, or within a block of §§ '
                    'where Maxwell numbers them otherwise (Latin II §§ 28-30, VIII §§ 12-17, IX §§ 10-23). '
                    'Hand alignment (2026-12-24): where Maxwell begins a § one to eleven sentences away from the Latin, that English goes with '
                    'the Latin § it translates (II.12, V.51, V.58, VI.7, VIII.11, IX.1, IX.8 take it from the English § before or after); '
                    'II.24, V.20, V.51, V.56, V.58, VI.6, VI.7 and VIII.11 are aligned by hand, group by group (tools/transcription/en_align_cum.py, MOVES and HAND). '
                    'flags: translation problems. '
                    'Second reading of the flags (2026-12-24): the flags were read twice, first by Claude Sonnet, then by Claude Opus, each flag '
                    'against its pair and the pairs before and after it (tools/transcription/flags_second.py, tools/transcription/FLAGS_SECOND_PROMPT.md). '
                    'Of 109 flags read, 54 kept, 11 revised, 44 dropped. '
                    'The 106 pairs that the hand alignment made new (13 units) were read for flags by Claude Sonnet and its 11 flags read again '
                    'by Claude Opus (2026-12-28): 3 kept, 8 revised. Three flags (V.41, VII.6, IX.18) were dropped on 2026-12-28: they rested on '
                    'misreadings of the transcription of the 1727 print, corrected after a reading of the page images.',
     'units': layer}
with open(p, 'w', encoding='utf-8') as fh: json.dump(L, fh, ensure_ascii=False, separators=(',', ':')); fh.write('\n')
print(dict(st), dict(moved), 'chars en/la %.2f' % C, 'English units', len(EN), 'Latin units without English:', [u for u in U if u not in layer])
print('block sentences:', {tuple(b[0])[0] + '-' + b[0][-1]: [len(ASSIGN[l]) for l in b[0]] for b in BLOCKS if len(b[0]) > 1})
