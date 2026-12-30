# fr_off.py: the French translation layer of Pufendorf, De officio (Lund 1673; edition pufendorf-de-officio-1673): Barbeyrac's
# Les devoirs de l'homme et du citoyen in the printing of 1756 (texts/pufendorf-devoirs-barbeyrac-1756, DEV56; first 1707),
# aligned unit by unit with the Latin by sentence length (Gale-Church, as the English layer, en_align_off.py).
# Writes editions/pufendorf-de-officio-1673/layers/french.json and work/fr_off/report.json (counts, gaps, doubtful readings, the
# groups for a reader round). Run: python3 -I tools/transcription/fr_off.py
#  - Text: the page transcription, read as the collection reads its base texts (tools/transcription/fr_pages.py). Not corrected.
#  - Units: DEV56 follows Barbeyrac's French of 1707, from a later text of De officio (off_map.py). Its I.5 §§ 3-9, from De jure
#    naturae et gentium II.iv, have no Latin: they stand in I.5.2 as French with no Latin after its § 2. Its § 10 is Latin § 3 and
#    so on (off_map.FR). Its I.13 § 4 holds Latin §§ 4-10: it is cut before its sub-numbers "2." to "7.", which open Latin §§ 5-10.
#    The Préface de l'auteur (its §§ 1-9 and the text before them) is the unit Praef. Book and chapter titles stand in the heading
#    units (I.0.0, I.1.0). The dedication is not in DEV56. Barbeyrac's Avertissements, the Avis postérieur, the Préface du
#    traducteur, Leibniz's Jugement with Barbeyrac's Réflexions and his two Discours have no unit and are left out, and so are the
#    end-of-volume line of vol. I and the title pages of vol. II.
#  - Gap: the scan of vol. I lacks pp. 78-79. The French of I.2.5 stops in a sentence; I.2.6 starts in one (its § mark is on the
#    lost pages, so the text from p. 80 is moved from DEV56 § 5 to § 6). Their alignment leaves the Latin outside the French free.
#  - Latin sentences: the spans of the English layer (en_align_off.py), so both translations split the Latin alike; for a unit
#    the English lacks (the headings), the same splitter.
#  - notes: Barbeyrac's notes, as printed with their marks ("(1) ...", the marginal notes "(a) ..."), in the order of their calls;
#    not aligned. margin: his marginal summaries. pages: the printed pages of the French of the unit, with their scans.
#  - Readings: editions/<id>/provenance/fr_align_readings.json (tools/transcription/fr_readers.py) replaces the machine's groups of
#    a unit where it was made for the same numbers of Latin and French sentences. The report keeps the machine's groups.
import sys, os, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import fr_pages as P, fr_align as A, off_map as M
ED = 'pufendorf-de-officio-1673'; TX = os.path.join(ROOT, 'texts', 'pufendorf-devoirs-barbeyrac-1756')
ITEMS = {'DEV56T1': 'bub_gb_dDKCHraV9BoC', 'DEV56T2': 'bub_gb_unXpgRJJud0C'}
FRONT = {'DEV56T1': [(11, None), (55, 'prefauteur'), (79, None), (83, 'text')], 'DEV56T2': [(1, None), (11, 'text'), (205, None)]}   # vol. II 1-10: title pages
pages = P.load(TX, ['DEV56T1', 'DEV56T2'])
S = P.walk(pages, FRONT); UNC = S.uncalled
# the gap: the text from p. 80 (scan 160) to the § 7 mark is § 6
k5, k6 = ('text', 1, 2, 5), ('text', 1, 2, 6)
g5 = S[k5]; cut = next(o for o, pg in g5.pb if pg['scan'] == 160 and pg['vol'] == 'DEV56T1')
g6 = P.Seg(); g6.text = g5.text[cut:]; g5.text = g5.text[:cut].rstrip()
g6.pb = [[o - cut, pg] for o, pg in g5.pb if o > cut]; g6.pages = [pg for pg in g5.pages if pg['vol'] == 'DEV56T1' and pg['scan'] >= 160]
g5.pb = [[o, pg] for o, pg in g5.pb if o < cut]; g5.pages = [pg for pg in g5.pages if not (pg['vol'] == 'DEV56T1' and pg['scan'] >= 160)]
for f in ('notes', 'marg', 'lettered'):
    setattr(g6, f, [x for x in getattr(g5, f) if x['page']['scan'] >= 160]); setattr(g5, f, [x for x in getattr(g5, f) if x['page']['scan'] < 160])
items = list(S.items()); i5 = [k for k, _ in items].index(k5); items.insert(i5 + 1, (k6, g6)); S = collections.OrderedDict(items)
GAP = {'I.2.5': 'tail', 'I.2.6': 'head'}
ROM = lambda n: M._rom(n)
INV = collections.defaultdict(dict)   # (book, chap) -> DEV56 § -> Latin §§
for (b, c), mp in M.FR.items():
    for l, ds in mp.items():
        for d in ds: INV[(b, c)].setdefault(d, []).append(l)
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'))); TU = {u['id']: u for u in T['units']}
EN = json.load(open(os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')))['units']
# pieces: (Latin unit or None, DEV56 locus, segment) in the order of the French
def latin_units(k):
    if k[0] == 'prefauteur': return ['Praef']
    b, c, n = ROM(k[1]), k[2], k[3]
    if n == 0: return ['%s.%d.0' % (b, c)]
    mp = INV.get((b, c))
    if mp is None: return ['%s.%d.%d' % (b, c, n)]
    if n in mp: return ['%s.%d.%d' % (b, c, l) for l in sorted(mp[n])]
    if (b, c) == ('I', 5) and 3 <= n <= 9: return []   # from De jure naturae et gentium: no Latin
    return ['%s.%d.%d' % (b, c, n)]
def sub(g, a, b):
    """The part [a, b) of a segment's text, with its page breaks, pages, notes and margins (by the place of their calls)."""
    x = P.Seg(); x.text = g.text[a:b]
    x.pb = [[o - a, pg] for o, pg in g.pb if a < o < b]
    first = max([pg for o, pg in g.pb if o <= a] or [g.pages[0]], key=lambda pg: (pg['vol'], pg['scan']))
    x.pages = [first] + [pg for o, pg in x.pb]
    x.notes = [n for n in g.notes if a <= call_at(g, n) < b or (call_at(g, n) < 0 and a == 0)]
    x.lettered = [n for n in g.lettered if a <= call_at(g, n) < b or (call_at(g, n) < 0 and a == 0)]
    x.marg = g.marg if a == 0 else []
    return x
def page_span(g, pg):
    st = 0 if pg == g.pages[0] else next((o for o, p in g.pb if p == pg), 0)
    en = next((o for o, p in g.pb if o > st), len(g.text))
    return st, en
def call_at(g, n):
    call = '(%s)' % re.sub(r'[()]', '', n['mark'])
    if re.fullmatch(r'\([a-z]\)', call):   # letters start again on each page: the call on the note's page
        a, b = page_span(g, n['page']); i = g.text.find(call, a, b)
        return i if i >= 0 else g.text.find(call)
    return g.text.find(call)
PIECES = []
for k, g in S.items():
    L = latin_units(k)
    if len(L) > 1:   # I.13 § 4: cut before the sub-numbers that open the next Latin §§
        cuts, at = [0], 0
        for j in range(2, len(L) + 1):
            m = re.search(r'(?<=[.;:!?)] )%d\. ' % j, g.text[at:]); assert m, (k, j); at += m.start(); cuts.append(at)
        cuts.append(len(g.text))
        for u, a, b in zip(L, cuts, cuts[1:]): PIECES.append((u, k, sub(g, a, b), True))
    elif L: PIECES.append((L[0], k, g, True))
    else: PIECES.append((PIECES[-1][0], k, g, False))   # French with no Latin: after the unit before it
# units: the French pieces joined; aligned text and French with no Latin
UN = collections.OrderedDict()
for u, k, g, al in PIECES:
    UN.setdefault(u, []).append((k, g, al))
def join(parts):
    """parts: [(k, seg)]: one text with page breaks, pages, notes (with call offsets) and margins."""
    t, pb, pgs, notes, marg = '', [], [], [], []
    for k, g in parts:
        base = len(t) + (1 if t else 0)
        if t:
            if g.pages and pgs and g.pages[0] != pgs[-1]: pb.append([base, g.pages[0]])
            t += ' '
        t += g.text.strip()
        pb += [[o + base, pg] for o, pg in g.pb]
        for pg in g.pages:
            if pg not in pgs: pgs.append(pg)
        for n in g.notes + g.lettered:
            c = call_at(g, n); notes.append((base + c if c >= 0 else 10 ** 9 + len(notes), n))
        marg += [m['text'] for m in g.marg]
    return t, pb, pgs, [n for c, n in sorted(notes, key=lambda x: x[0])], marg
LA_ABBR = M.LA_ABBR
def latin_spans(u):
    if u in EN: return [tuple(x) for x in EN[u]['fr']]
    lt = TU[u]['text']; F = M.sentences(lt, LA_ABBR)
    if len(F) > 1 and re.fullmatch(r'\s*§\.?\s*\d+\.\s*', lt[F[0][0]:F[0][1]]): F = [(F[0][0], F[1][1])] + F[2:]
    return F
units, rep = {}, collections.defaultdict(list)
RF = os.path.join(ROOT, 'editions', ED, 'provenance', 'fr_align_readings.json')
READ = json.load(open(RF))['units'] if os.path.exists(RF) else {}
st = collections.Counter()
# the length ratio of French to Latin over the aligned text
tot_f = tot_l = 0
for u, parts in UN.items():
    if u not in TU: rep['no latin unit'].append(u); continue
    tot_l += len(TU[u]['text']); tot_f += sum(len(g.text) for k, g, al in parts if al)
C = tot_f / tot_l
for u, parts in UN.items():
    if u not in TU: continue
    al = [(k, g) for k, g, a in parts if a]; ex = [(k, g) for k, g, a in parts if not a]
    t, pb, pgs, notes, marg = join(al)
    sents, spans = A.sents(t, [[o, pg['printed']] for o, pg in pb])
    extra_s = []
    if ex:   # French with no Latin: its own sentences, after the aligned ones; its pages and notes join the unit's
        t2, pb2, pgs2, notes2, marg2 = join(ex)
        if pgs2 and pgs and pgs2[0] != pgs[-1]: pb2 = [[0, pgs2[0]]] + pb2
        extra_s, _ = A.sents(t2, [[o, pg['printed']] for o, pg in pb2])
        pgs += [pg for pg in pgs2 if pg not in pgs]; notes += notes2; marg += marg2
    lt = TU[u]['text']; F = latin_spans(u)
    Fl = [b - a for a, b in F]; El = [b - a for a, b in spans]
    gap = GAP.get(u)
    machine = A.align(Fl, El, C, head=gap == 'head', tail=gap == 'tail')
    costs = [A.group_cost(g, Fl, El, C) for g in machine if g[0] and g[1]]
    groups = machine; by = ''
    r = READ.get(u)
    if r and r['latin'] == len(F) and r['french'] == len(sents): groups = r['align']; by = r['by']; st['units re-aligned by readers'] += 1
    elif r: rep['readings not applied'].append(u)
    extra_g = [[[], [len(sents) + i]] for i in range(len(extra_s))]
    groups = groups + extra_g
    def note_s(n): return '%s %s' % (n['mark'], n['text'])
    rec = {'page': pgs[0]['printed'] if pgs else '', 'pages': [{k: pg[k] for k in ('vol', 'scan', 'printed', 'leaf')} for pg in pgs],
           'sents': sents + extra_s, 'notes': [note_s(n) for n in notes], 'fr': [list(x) for x in F], 'align': groups, 'flags': []}
    if marg: rec['margin'] = ' '.join(marg)
    if by: rec['alignBy'] = by
    units[u] = rec
    st['units'] += 1; st['sentences'] += len(sents) + len(extra_s); st['aligned sentences'] += len(sents); st['groups'] += len(groups)
    st['1-1'] += sum(1 for f, e in groups if len(f) == 1 and len(e) == 1)
    st['latin only'] += sum(1 for f, e in groups if not e); st['french only'] += sum(1 for f, e in groups if not f)
    st['notes'] += len(notes); st['pages'] += len(pgs)
    rep['units'].append({'unit': u, 'latin': len(F), 'french': len(sents), 'extra': len(extra_s), 'ratio': round(sum(El) / max(1, sum(Fl)) / C, 3),
                         'groups': machine + extra_g, 'final': groups, 'cost': [round(x, 2) for x in costs], 'maxcost': round(max(costs), 2) if costs else 0})
    for m in re.finditer(r'\[[^\]]*\?\]|\[\.\.\.\]', ' '.join(sents + extra_s)): rep['doubtful readings'].append({'unit': u, 'where': 'text', 'mark': m.group(0)})
    for n in rec['notes']:
        for m in re.finditer(r'\[[^\]]*\?\]|\[\.\.\.\]', n): rep['doubtful readings'].append({'unit': u, 'where': 'notes', 'mark': m.group(0)})
    calls = re.findall(r'\((\d{1,3})\)', t); marks = [re.sub(r'[()]', '', n['mark']) for n in notes]
    for c in calls:
        if c not in marks: rep['calls without a note'].append({'unit': u, 'call': '(%s)' % c})
    for n in notes:
        if '(%s)' % re.sub(r'[()]', '', n['mark']) not in t + ' '.join(extra_s): rep['notes without a call'].append({'unit': u, 'mark': n['mark']})
# units of the Latin with no French
for u in T['units']:
    if u['id'] not in units: rep['latin units without french'].append(u['id'])
# printed page numbers out of sequence
prev = None
for v, p in pages:
    pg = (p.get('page') or '').strip()
    if p.get('kind') not in ('text', 'preface') or not pg: continue
    num = int(pg) if pg.isdigit() else P.unroman(pg) if re.fullmatch(r'[ivxlcdmj]+', pg) else None
    if prev and prev[0] == v and num is not None and prev[2] is not None and p['scan'] - prev[1] == 1 and num != prev[2] + 1 and not (pg.isdigit() and not prev[3].isdigit()):
        rep['page numbers out of sequence'].append({'vol': v, 'scan': p['scan'], 'printed': pg, 'before': prev[3]})
    prev = (v, p['scan'], num, pg)
L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'french', 'kind': 'translation', 'lang': 'fr',
     'source': "Samuel Pufendorf, Les devoirs de l'homme et du citoyen, tels qu'ils lui sont prescrits par la loi naturelle, traduits du latin "
               "par Jean Barbeyrac (first 1707), in the printing of Amsterdam and Leipzig: Arkstée et Merkus, 1756, 2 vols (archive.org "
               "bub_gb_dDKCHraV9BoC and bub_gb_unXpgRJJud0C): the page transcription texts/pufendorf-devoirs-barbeyrac-1756 (DEV56), not "
               "corrected. Barbeyrac translates a later Latin text than 1673. In I.5 he inserts §§ 3-9 from De jure naturae et gentium II.iv; "
               "they stand as French with no Latin after Latin § 2, and Latin § 10 is his § 19. His I.13 § 4 holds Latin §§ 4-10 and is cut "
               "at its sub-numbers. He moves §§ in I.12, I.15, I.16, II.1 and II.3: each French § stands with the Latin § it translates "
               "(tools/transcription/off_map.py). The scan lacks pp. 78-79: I.2.5 lacks its end and I.2.6 its beginning. The Préface de "
               "l'auteur is the unit Praef. Barbeyrac's Avertissements, Avis postérieur and Préface du traducteur, Leibniz's Jugement with "
               "his Réflexions, and his two Discours have no unit in the Latin and are left out; the dedication is not in his French.",
     'description': 'page: printed page of the French. pages: the printed pages of the French of the unit with their scans (vol, scan, '
                    'printed, leaf; [xlv]: a page printed without its number). sents: French sentences, with the page numbers of the print '
                    'as <page>. fr: spans of the Latin sentences in the unit text (those of the English layer). align: groups [[Latin '
                    'sentence indices], [French sentence indices]], by sentence length within each unit, or by readers where alignBy names them (editions/pufendorf-de-officio-1673/provenance/fr_align_readings.json); a group with no Latin is French '
                    'with no Latin (I.5.2: the §§ Barbeyrac adds; I.2.5 and I.2.6: a gap in the scan). notes: Barbeyrac\'s notes and '
                    'marginal notes, with their marks as printed, in the order of their calls. margin: his marginal summaries. flags: none yet. '
                    'Reading text of the transcription: long s as s, line-end hyphens joined (kept where the volume prints the word with a '
                    'hyphen inside a line), italics not marked, spacing inside note calls closed up, catchwords left out; spelling, accents, punctuation and the '
                    'readers\' marks of doubt as transcribed. Built by tools/transcription/fr_off.py.',
     'units': units}
order = {u['id']: i for i, u in enumerate(T['units'])}
L['units'] = dict(sorted(units.items(), key=lambda kv: order[kv[0]]))
json.dump(L, open(os.path.join(ROOT, 'editions', ED, 'layers', 'french.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
os.makedirs(os.path.join(WORK, 'fr_off'), exist_ok=True)
rep['stats'] = dict(st); rep['ratio'] = round(C, 3); rep['uncalled marginal notes'] = UNC
json.dump(rep, open(os.path.join(WORK, 'fr_off', 'report.json'), 'w'), ensure_ascii=False, indent=1)
print(dict(st), 'chars fr/la %.2f' % C, {k: len(v) for k, v in rep.items() if isinstance(v, list)})
