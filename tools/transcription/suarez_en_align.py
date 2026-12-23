# suarez_en_align.py: the English layer of the three Suárez editions from the Carnegie translation as Liberty Fund prints it
# (editions/<id>/provenance/english_carnegie.json, written by tools/transcription/suarez_en_extract.py).
# Used by tools/suarez_convert.py, which writes editions/<id>/layers/english.json. Run alone it prints the counts and writes
# nothing: python3 -I tools/transcription/suarez_en_align.py [<edition id> ...]
#  - Units. The English §§ carry Carnegie's numbers, the Latin units the edition's. Within each chapter (or section, preface,
#    introduction) the English §§ are paired with the Latin units by their lengths (a dynamic programme with a bonus for the same
#    number). Where every § pairs with the unit of its number, each unit is aligned alone. Where they do not (Carnegie numbers a
#    paragraph the Latin print leaves unnumbered, or starts a § at another sentence), the run of §§ and units that do not pair is
#    aligned as one sequence, with the Latin unit starts as hard boundaries. The front matter whose English paragraphs do not
#    match the Latin units one to one (the De legibus preface, the introductions of Books I, II, III, VII, Disputation XVIII) comes
#    from the extractor as one record and is aligned the same way.
#  - Sentences. Latin: split at . ? ! before a capital, not after an abbreviation (ABB: the words the print abbreviates, found in
#    the three texts: "cap.", "lib.", "q.", "D. Thom.", "l. Si", ...), not after a short word when the next word has a stop of its
#    own ("de libert. Christian. cap. 10."), and not after a number unless the next word opens a sentence (START: "q. 90. art. 1.
#    Et ..."). English: tools/transcription/en_align_tho.py's splitter with the abbreviations of the
#    Carnegie references (Bk., chap., qu., art., Pt., tit., dist., can., St., ...); not across paragraphs.
#  - Groups: Gale-Church length costs and priors (tools/transcription/praedae_align.py, align and tidy), C fixed (below).
#  - page: the Liberty Fund page where the unit's English begins (no page marker stands in the sentences).
#  - notes: the translators' renderings of Suárez's side notes (the italic subheadings), and Suárez's own notes ("* "), in order.
import collections, json, math, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from praedae_align import align, tidy, sentences, EN_ABBR as _EN0
from paths import ROOT

EDS = ('suarez-de-legibus-1612', 'suarez-defensio-fidei-1613', 'suarez-de-triplici-virtute-1621')
# English characters per Latin character over the units that pair one to one (1.4369 when the layer was first aligned and the
# translation check read it). Fixed, so that a change to one unit does not move the alignment, and the flags, of others.
C = 1.4369

# ---- Latin sentences
# the abbreviations of the three prints: a word that stands before a full stop and is followed by a small letter or a number in
# at least three of ten cases, and that the text does not use more often without the stop; and every single letter. Found in the
# three texts when the layer was first aligned and fixed here.
# Added by hand: words the print abbreviates before a capital ("verb. Consuetudo", "cæt.", "Petr.", "Serm.", "Conc.", "Gloss.").
ABB = set('''Abb Abul Abulens Actor Alens Alex Alexand Almai Almain Alẽs Ambr Ambros Anchar Andr Angel Ansel Anselm Antiquit Anto Anton
Antoni Antonin Archid Arist Aristot Aristotel Aug August Augustin Authent Bal Bald Baron Bart Barth Barthol Bartol Basil
Bellarmin Bellum Bernard Bon Bonau Bonauent Butr C Caiet Caietan Cast Castr Censib Censur Cf Christoph Christophor Chrysost
Cicer Ciuit Clandestin Clemen Cleri Cleric Cod Cognat Colos Comment Commentar Conan Conc Consti Constit Constitut
Constitution Consuet Consuetu Consuetud Consuetudin Cor Cordub Corinth Couar Couarr Couarru Curt Cyril Cõc Cõment Cõstit
Cõsuet Cõsuetud Cõsuetudin D Damasc Deci Decret Deuteron Deuteronom Domin Dried Duellum Durand Ecclesiarum Elect Eliberit
Epiphan Episc Epist Epistol Ethic Ethicor Etymol Etymolog Euseb Exod Extrauag F Faust Felin Fridericum Gabr Galat Gemin
Genes Gers Gerson Gloss Gratian Greg Gregor Gregorius Hieron Hieronym Homicid Homil Hostes Hostiens Hostiẽs I IV Ias Ibid Id
Imperat Innoc Innocen Innocent Instit Inuent Ioan Iob Isidor Iudi Iudæi Iudæus Iulian Iur Iuram Iurisdict Iust Iustinian
Iustit L Lectur Leg Legib Leuit Liber Luc Mac Maiest Maiorit Manumissiones Mascard Matrim Matt Matth Matthæ Medin Metaph
Molin Moral Nauar Nauarr Nicephor Num Ocham Offic Opusc Orat Orig P Palud Paludan Panorm Panormit Panormitan Paul Peccatum
Peccatũ Perueni Pet Petr Plutarc Polit Politic Possessor Probat Prouerb Proœm Præben Præbend Præfat Præscrip Præscript
Pręfat Psal Psalm Pœnal Pœnit Raptorib Recopil Reg Regim Regul Regular Relect Relig Repetit Repub Rer Rescrip Retra Retract
Richard Roch Rom Roman Rubr Rubri Rubric Sanci Sapient Scot Sentent Sepul Serm Simon Sot Sum Summ Sylu Syluest Tauri Tempor
Terent Tertul Thom Timot Tiraquel Treg Tridentin Trin Turrec Turrecr Turrecrem V Variar Verb Verbor Vict Victor Vid Vincent
Vit Vlpian Vsucap Vulgar X Zachar alien ann ar arbit arbitr armata art artic articul c ca canon cap capit captiuis cf ciuil
col compet concl conclus cons consuet consuetud corol culpatur cæt d dict disp dispensat disput dist distinct dub eod epist
epistol epistolar errorẽ ff fil furiosus g gent ibid id iniuncto iud iudic iudicabit iudicij iur iust l lect leg legib li
lib libr lit long mai meas memb n natur notab nu num numer o obedien offic opposit opusc p par part partit penult princ
princi princip punit q quæst quæstion quęst quęstion regul relig sc schol sect sentent seq seqq sequentib sess solut specul
spirit sqq sum tit titul tom tract tribuatur v verb vers vid vlt vltim vnic vtatur à'''.split())
# words that open a sentence after a number ("... q. 90. art. 1. Et ideo ..."): the commonest openers of the three texts, less
# those that also open references or the titles of decretal chapters (In, Idem, Per, Cum, Si, Vbi, Qui, Quis, Ad, De, Ex)
START = set('''Et Sed Nam Nã At Vnde Quia Sic Ita Non Quod Quòd Ergo Igitur Itaque Item Itẽ Secundò Secundo Tertiò Tertio Quartò Quarto
Primò Primo Imò Atque Atq Præterea Dico Dixi Potest Hoc Hæc Hęc Quæ Quę Alij Quando Lex Ratio Nihilominus Nihilominùs Tandem
Denique Deniq Deinde Hinc Maior Minor Est Probatur Confirmatur Respondeo Respondetur Dices Neque Nec Neq Tamen Verum Veruntamen
Verumtamen Quapropter Quocirca Accedit Addo Adde Similiter Aliter Iam Tum Tunc Nunc Vt Sicut Superest Declaratur Patet'''.split())
LW = r"[A-Za-zÀ-ÿĀ-žẽũõãĩỹꝑꝓꝗœæŒÆęǫ\u0300-\u036f]"
def la_spans(t):
    out, start, depth = [], 0, 0
    for i, ch in enumerate(t):
        if ch in '([': depth += 1
        elif ch in ')]': depth = max(0, depth - 1)
        if ch not in '.?!' or depth: continue
        m = re.match(r'[.?!]["»”’)]*\s+(?=[«"“(]?(%s+)(\.?))' % LW, t[i:])
        if not m or not m.group(1)[0].isupper(): continue
        if ch == '.' and t[i - 1:i] == '§': continue            # "in §. Ius autem"
        w = re.search(r'(%s+|\d+)$' % LW, t[max(0, i - 20):i])
        if ch == '.' and w:
            w = w.group(1)
            if w in ABB: continue
            # a short word before a word that has a stop of its own: a reference ("de libert. Christian. cap. 10.")
            if len(w) <= 8 and m.group(2) and m.group(1) not in START: continue
            if w.isdigit() or re.fullmatch(r'[ivxlcdm]+|[IVXLCDM]+', w):
                if m.group(1) not in START or m.group(2): continue
        end = i + 1
        while end < len(t) and t[end] in '"»”’)': end += 1
        if t[start:end].strip(): out.append((start, end))
        start = i + len(m.group(0))
    if t[start:].strip(): out.append((start, len(t.rstrip())))
    return out

# ---- English sentences
EN_ABBR = _EN0[:-1] + (r'|Bk|Bks|bk|bks|chaps|Chap|Chaps|qu|Qu|qq|Tit|arts|Art|Pt|pt|Pts|no|No|nos|Nos|dist|Dist|dists|can|cans|'
                       r'Sect|sect|Vol|vols|Disp|disp|Disps|tract|Tract|memb|Tr|concl|concls|Concl|corol|corols|epist|loc|cit|op|consil|'
                       r'cons|vv|Lect|lect|Pref|notab|tr|opposit|col|cols|Repetit|Reg|lit|cf|Cf|viz|Fr|SS|Ep|Epist|Hom|Serm|ed|eds|'
                       r'A|B|E|F|G|H|J|K|O|P|R|U|W|Ps|Matt|Rom|Cor|Gal|Eph|Sess|Conc|ff)')
def en_spans(t):
    """sentence spans of an English text with paragraph breaks ("\n"); a sentence does not run over a break"""
    out = []; o = 0
    for para in t.split('\n'):
        for a, b in sentences(para, EN_ABBR):
            s = para[a:b]
            if s.strip(): x = a + (len(s) - len(s.lstrip())); out.append((o + x, o + b))
        o += len(para) + 1
    return out

# ---- anchors: numbers (arabic in the Latin; arabic or roman in the English references) and names (the first letters of a
# capitalised word: "Aug." / "Augustine", "Caiet." / "Cajetan", "Couarr." / "Covarruvias"). A group gains W_ANCHOR for each
# anchor its Latin and its English share.
W_ANCHOR = 1.0
def _norm(w):
    w = unicodedata.normalize('NFD', w.lower())
    w = ''.join(c for c in w if not unicodedata.combining(c))
    return w.replace('æ', 'ae').replace('œ', 'oe').replace('ę', 'ae').replace('j', 'i').replace('v', 'u').replace('y', 'i')
ROM = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100, 'd': 500, 'm': 1000}
def _roman(r):
    n = 0; r = r.lower()
    for k, ch in enumerate(r):
        v = ROM[ch]; n += -v if k + 1 < len(r) and ROM[r[k + 1]] > v else v
    return n
def la_anchors(s):
    keys = {'#%d' % int(x) for x in re.findall(r'\d+', s) if int(x) >= 3}
    for k, w in enumerate(re.findall(LW + '+', s)):
        if k and w[0].isupper() and len(w) >= 3: keys.add('@' + _norm(w)[:4 if len(w) >= 4 else 3])
    return keys
def en_anchors(s):
    keys = {'#%d' % int(x) for x in re.findall(r'\d+', s) if int(x) >= 3}
    for m in re.finditer(r'(?<![\w’])(?:([ivxlc]{2,})|((?:chaps?|Chaps?|qu|dist|tit|Disp|disp|sect|Sect|lect|art|can|no|nos)\.\s)([ivxl])|([IVXLC]{2,}))(?![\w’])', s):
        r = m.group(1) or m.group(3) or m.group(4)
        try: n = _roman(r)
        except KeyError: continue
        if n >= 3: keys.add('#%d' % n)
    for k, w in enumerate(re.findall(r"[A-Za-zÀ-ÿĀ-ž]+", s)):
        if k and w[0].isupper() and len(w) >= 3: nw = _norm(w); keys.add('@' + nw[:3]); keys.add('@' + nw[:4])
    return keys

# ---- pairing the English §§ with the Latin units of a division
PEN = {(1, 1): 0, (2, 1): 3, (1, 2): 3, (2, 2): 4, (3, 1): 6, (1, 3): 6, (3, 2): 6, (2, 3): 6, (1, 0): 8, (0, 1): 8}
def pair(E, L):
    """E: [(id, length)] of the English §§, L: [(id, length)] of the Latin units -> [[English ids], [Latin ids]]"""
    n, m = len(E), len(L); INF = float('inf'); D = {(0, 0): 0.0}; B = {}
    for i in range(n + 1):
        for j in range(m + 1):
            d = D.get((i, j))
            if d is None: continue
            for (p, q), pen in PEN.items():
                if i + p > n or j + q > m: continue
                c = d + pen
                if p and q:
                    e = sum(x[1] for x in E[i:i + p]); l = sum(x[1] for x in L[j:j + q])
                    z = math.log((e + 20) / (C * (l + 20))) / math.sqrt(0.0064 + 10 / (l + 20))
                    c += z * z / 2
                    if p == q == 1 and E[i][0] == L[j][0]: c -= 1
                k = (i + p, j + q)
                if c < D.get(k, INF): D[k] = c; B[k] = (p, q)
    out = []; i, j = n, m
    while i or j:
        p, q = B[(i, j)]; out.append([[x[0] for x in E[i - p:i]], [x[0] for x in L[j - q:j]]]); i -= p; j -= q
    return out[::-1]

def prefix(uid): return uid.rsplit('.', 1)[0] if '.' in uid else uid

def segments(T, R):
    """T: Latin units (text.json order), R: English records -> [(Latin ids, English records)]: one Latin unit and its § where
    they pair, a run of units and §§ where they do not"""
    by = collections.OrderedDict()
    for u in T: by.setdefault(prefix(u['id']), [[], []])[0].append(u)
    for r in R: by.setdefault(r['id'] if r.get('joint') else prefix(r['id']), [[], []])[1].append(r)
    out = []
    for pf, (lu, er) in by.items():
        joint = [r for r in er if r.get('joint')]
        if joint:
            assert len(er) == 1 and joint[0]['latin'] == [u['id'] for u in lu], pf
            out.append(([u['id'] for u in lu], er, 'front')); continue
        ER = {r['id']: r for r in er}
        P = pair([(r['id'], len(r['text'])) for r in er], [(u['id'], len(u['text'])) for u in lu])
        run = None
        for e, l in P:
            if len(e) == len(l) == 1 and e[0] == l[0]:
                if run: out.append(run + ('regrouped',)); run = None
                out.append((l, [ER[e[0]]], 'one'))
            else:
                run = ((run[0] if run else []) + l, (run[1] if run else []) + [ER[x] for x in e])
        if run: out.append(run + ('regrouped',))
    return out

# ---- one segment
def joined(recs):
    """the segment's English text and its marks, offsets in the joined text"""
    text = ''; heads, pages, notes, starts = [], [], [], []
    page0 = recs[0]['page'] if recs else ''
    for r in recs:
        if text: text += '\n'
        o = len(text); starts += [o + x for x in r.get('paraStarts', [0])]; text += r['text']
        heads += [[o + a, h] for a, h in r['heads']]; pages += [[o + a, p] for a, p in r['pagesLF']]
        notes += [[o + n['at'], n['text']] for n in r['notes']]
        if r['page'] and not any(a == o for a, p in pages): pages.append([o, r['page']])
    return text, sorted(heads, key=lambda x: x[0]), sorted(pages, key=lambda x: x[0]), sorted(notes, key=lambda x: x[0]), set(starts), page0

def page_at(pages, o, page0):
    p = page0
    for a, q in pages:
        if a <= o: p = q
        else: break
    return p

def align_segment(lat, recs, TX, W=1.0):
    """-> {Latin id: unit of the layer} (units the English does not reach are left out) and the segment's groups"""
    text, heads, pages, notes, pstarts, page0 = joined(recs)
    S = en_spans(text); ES = [text[a:b] for a, b in S]
    F = []; hard = []; own = []
    for uid in lat:
        sp = la_spans(TX[uid]); hard.append(len(F)); F += sp; own += [uid] * len(sp)
    Fl = [b - a for a, b in F]; El = [len(s) for s in ES]
    if not ES: return {}, []
    FA = [la_anchors(TX[own[i]][a:b]) for i, (a, b) in enumerate(F)]; EA = [en_anchors(x) for x in ES]
    if len(lat) > 1:      # a Latin unit start and an English paragraph start in one group: W more
        k = max(1, round(W / W_ANCHOR))
        for i in hard: FA[i] |= {'§%d' % x for x in range(k)}
        for j, (a, b) in enumerate(S):
            if a in pstarts: EA[j] |= {'§%d' % x for x in range(k)}
    G = align(Fl, El, C, hard=set(hard[1:]), FA=FA, EA=EA, W=W_ANCHOR)
    # the groups of each Latin unit; a group with no Latin goes with the unit before it
    per = collections.OrderedDict((uid, []) for uid in lat); cur = lat[0]
    for f, e in G:
        if f: cur = own[f[0]]
        per[cur].append([f, e])
    out = {}
    base = dict(zip(lat, hard))
    for uid, gs in per.items():
        en = [j for f, e in gs for j in e]
        if not en: continue
        j0 = min(en); jn = max(en)
        assert en == list(range(j0, jn + 1)), uid
        loc = tidy([[[i - base[uid] for i in f], [j - j0 for j in e]] for f, e in gs])
        a = S[j0][0]; b = S[jn][1]
        # notes: the subheadings and Suárez's notes that stand in the unit's English (a subheading just before its first sentence)
        nxt = S[jn + 1][0] if jn + 1 < len(S) else len(text) + 1
        lo = a if j0 > 0 else -1
        ns = [(o, 0, h) for o, h in heads if lo <= o < nxt] + [(o, 1, '* ' + t) for o, t in notes if lo <= o < nxt]
        out[uid] = {'page': page_at(pages, a, page0), 'sents': ES[j0:jn + 1], 'notes': [x[2] for x in sorted(ns)],
                    'fr': [[x, y] for x, y in la_spans(TX[uid])], 'align': loc, 'flags': []}
        p = out[uid]['page']; out[uid]['page'] = int(p) if str(p).isdigit() else p
    return out, G

def build(ed, old=None):
    """the units of editions/<ed>/layers/english.json, the counts, and the lines of the report"""
    TT = json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']
    TX = {u['id']: u['text'] for u in TT}
    EC = json.load(open(os.path.join(ROOT, 'editions', ed, 'provenance', 'english_carnegie.json'), encoding='utf-8'))
    st = collections.Counter(); rep = []
    layer = {}
    for lat, recs, kind in segments(TT, EC['units']):
        U, G = align_segment(lat, recs, TX)
        if kind != 'one':
            st['segments: ' + kind] += 1
            rep.append('%s: Latin %s; English %s%s' % (kind, ' '.join(lat), ' '.join(r['id'] for r in recs),
                       '; no English for ' + ' '.join(x for x in lat if x not in U) if any(x not in U for x in lat) else ''))
        layer.update(U)
    order = [u['id'] for u in TT]
    layer = {k: layer[k] for k in order if k in layer}
    for k, u in layer.items():
        o = (old or {}).get(k)
        if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr'] and o['align'] == u['align']:
            u['flags'] = o['flags']; st['flags kept'] += len(o['flags'])
        g = u['align']
        st['units'] += 1; st['groups'] += len(g); st['1-1'] += sum(1 for a, b in g if len(a) == 1 and len(b) == 1)
        st['la sents'] += len(u['fr']); st['en sents'] += len(u['sents']); st['notes'] += len(u['notes'])
        st['groups with no English'] += sum(1 for a, b in g if not b); st['groups with no Latin'] += sum(1 for a, b in g if not a)
        fr = [TX[k][x:y] for x, y in u['fr']]
        for a, b in g:
            lf = sum(len(fr[i]) for i in a); le = sum(len(u['sents'][j]) for j in b)
            if a and b and abs(math.log((le + 20) / (C * (lf + 20)))) > 0.5: st['groups off by more than 0.5 in log length ratio'] += 1
    st['Latin units without English'] = sum(1 for k in order if k not in layer)
    return layer, st, rep, [k for k in order if k not in layer], EC

if __name__ == '__main__':
    for ed in sys.argv[1:] or EDS:
        p = os.path.join(ROOT, 'editions', ed, 'layers', 'english.json')
        old = json.load(open(p))['units'] if os.path.exists(p) else None
        layer, st, rep, missing, EC = build(ed, old)
        print(ed, dict(st)); print('  without English:', missing)
        for r in rep: print('  ' + r)
