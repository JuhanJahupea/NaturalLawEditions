# off_shared.py <out dir>: reuse rows of Pufendorf's De officio (Lund 1673) from shared wording, through Barbeyrac's French.
# The collection holds no Latin of the De jure naturae et gentium. Barbeyrac translated both books (DEV56, Devoirs 1756, from his
# 1707 text; PUF34, Droit de la nature et des gens 1734): where Pufendorf repeats his own Latin, Barbeyrac's two French texts share
# words. Grotius in Barbeyrac's French (GRO24) the same way.
#  - Step S: for each Latin unit, its DEV56 text (off_map.dev56; Barbeyrac's notes left out) against the text segments of PUF34
#    and GRO24: Pufendorf's and Grotius's own text (Barbeyrac's notes, prefaces and discourses left out: they postdate 1673). Segments sharing at least three rare word 5-grams (a 5-gram in at most
#    three segments; words folded: case, accents, long s, oi/ai, y/i) are aligned word by word (difflib); matching runs of three
#    words or more, with gaps of at most eight words on both sides, make a stretch; a stretch of twelve matched words or more is a
#    row. Coverage = matched words / the longer side's words. Label: close paraphrase (coverage 0.6 or more) or loose paraphrase:
#    the Latin is not compared. Confidence 0.45 + coverage / 2.
#  - The row's Latin passage: the Latin sentences aligned with the DEV56 sentences of the stretch (Gale-Church by length). Rows of
#    one unit and one segment whose Latin passages overlap are joined, the source passage running from the first stretch to the
#    last (if within 1500 characters).
#  - Gold set: the references to the De jure naturae et gentium in the margins of the 1716 English ("L. N. N. l. 2. c. 3. §5."),
#    written to <out>/gold.json with whether a step-S row covers them (a row within three §§ of the same chapter: the margins
#    number the §§ of 1672, Barbeyrac's French those of 1688).
#  - Writes <out>/segments.json (PUF34, GRO24 and DEV56 text segments), <out>/pages.json (segment -> [[offset, page id]]),
#    <out>/rows_S.json, <out>/gold.json, <out>/fr_align.json (unit -> DEV56 text, Latin and French sentence spans, groups).
import sys, os, re, json, difflib, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import off_map as M
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ED = 'pufendorf-de-officio-1673'
SRC = {'PUF34': 'pufendorf-barbeyrac-1734', 'GRO24': 'grotius-barbeyrac-1724', 'DEV56': 'pufendorf-devoirs-barbeyrac-1756'}
AUTH = {'PUF34': 'P', 'GRO24': 'G'}
def toks(s):
    out = []
    for m in re.finditer(r'[A-Za-zÀ-ÿſŒœÆæ]+', s):
        w = unicodedata.normalize('NFD', m.group(0).lower().replace('ſ', 's').replace('œ', 'oe').replace('æ', 'ae'))
        w = ''.join(c for c in w if not unicodedata.combining(c)).replace('y', 'i').replace('oi', 'ai')
        out.append((w, m.start(), m.end()))
    for m in re.finditer(r'&', s): out.append(('et', m.start(), m.end()))
    return sorted(out, key=lambda x: x[1])
SEG, PAGES = {}, collections.defaultdict(list)
for k in SRC:
    parts = collections.defaultdict(list)
    for p in json.load(open(os.path.join(WORK, 'corpus', k + '.json')))['pages']:
        for a, b, loc in p['spans']:
            if loc: parts['%s:%s' % (k, loc)].append((p['id'], p['text'][a:b].strip()))
    for sid, pcs in parts.items():
        t = ''
        for pid, x in pcs:
            if not x: continue
            PAGES[sid].append([len(t) + (1 if t else 0), pid]); t += (' ' if t else '') + x
        if t: SEG[sid] = {'src': k, 'locus': sid.split(':', 1)[1], 'notes': False, 'text': t}
json.dump(SEG, open(os.path.join(OUT, 'segments.json'), 'w'), ensure_ascii=False)
json.dump(PAGES, open(os.path.join(OUT, 'pages.json'), 'w'), ensure_ascii=False)
# the sources' own text: Pufendorf's books and preface, Grotius's books and Discours préliminaire (not Barbeyrac's prefaces and discourses)
OWN = lambda s: s['src'] != 'DEV56' and (s['locus'].startswith('Liv.') or s['locus'].startswith("Préface de l'auteur") or s['locus'].startswith('Discours préliminaire'))
TK = {sid: toks(s['text']) for sid, s in SEG.items() if OWN(s)}
G = collections.defaultdict(set)
for sid, tk in TK.items():
    w = [x[0] for x in tk]
    for i in range(len(w) - 4): G[' '.join(w[i:i + 5])].add(sid)
U = [u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['kind'] in ('section', 'front') and M.dev56(u['id'])]
def page_of(sid, off):
    pg = PAGES[sid][0][1]
    for o, pid in PAGES[sid]:
        if o <= off: pg = pid
    return pg
# Latin-French sentence alignment per unit
plain = lambda h: re.sub(r'<[^>]+>', '', h)
FA = {}
tot_la = tot_fr = 0
for u in U:
    fr = ' '.join(SEG['DEV56:' + l]['text'] for l in M.dev56(u['id']) if 'DEV56:' + l in SEG)
    FA[u['id']] = {'fr': fr}; tot_la += len(plain(u['text'])); tot_fr += len(fr)
C = tot_fr / tot_la
shared = collections.Counter(M.dev56(u['id'])[0] for u in U)   # I.13 §§ 5-11 share one DEV56 segment
for u in U:
    la = u['text']; fr = FA[u['id']]['fr']
    LS = M.sentences(la, M.LA_ABBR); FS = M.sentences(fr, M.FR_ABBR)
    g = M.align([len(plain(la[a:b])) for a, b in LS], [b - a for a, b in FS], C) if shared[M.dev56(u['id'])[0]] == 1 else []
    FA[u['id']].update({'la_s': LS, 'fr_s': FS, 'groups': g})
json.dump(FA, open(os.path.join(OUT, 'fr_align.json'), 'w'), ensure_ascii=False)
def latin_span(uid, fa, fb):
    """the Latin sentences aligned with the DEV56 sentences that overlap [fa, fb); the whole unit if there is no alignment."""
    A = FA[uid]; la = [u for u in U if u['id'] == uid][0]['text']
    if not A['groups']: return [0, len(la.rstrip())]
    fs = {i for i, (a, b) in enumerate(A['fr_s']) if a < fb and b > fa}
    ls = sorted({i for f, e in A['groups'] if set(e) & fs for i in f})
    if not ls: return [0, len(la.rstrip())]
    return [A['la_s'][ls[0]][0], A['la_s'][ls[-1]][1]]
MINW = 12   # matched words: shorter stretches are mostly Barbeyrac's stock phrasing
rows, stats = [], collections.Counter()
for u in U:
    fr = FA[u['id']]['fr']; uk = toks(fr); uw = [x[0] for x in uk]; c = collections.Counter()
    for g in {' '.join(uw[i:i + 5]) for i in range(len(uw) - 4)}:
        if len(G.get(g, ())) <= 3:
            for sid in G[g]: c[sid] += 1
    for sid, k in c.most_common(6):
        if k < 3: continue
        sw = [x[0] for x in TK[sid]]; st = []
        for b in difflib.SequenceMatcher(None, uw, sw, autojunk=False).get_matching_blocks():
            if b.size < 3: continue
            if st and 0 <= b.a - st[-1][1] <= 8 and 0 <= b.b - st[-1][3] <= 8:
                s_ = st[-1]; st[-1] = [s_[0], b.a + b.size, s_[2], b.b + b.size, s_[4] + b.size]
            else: st.append([b.a, b.a + b.size, b.b, b.b + b.size, b.size])
        for a0, a1, b0, b1, m in st:
            if m < MINW: continue
            cov = m / max(a1 - a0, b1 - b0); seg = SEG[sid]; so, se = TK[sid][b0][1], TK[sid][b1 - 1][2]
            fa, fb = uk[a0][1], uk[a1 - 1][2]; la0, la1 = latin_span(u['id'], fa, fb)
            rows.append({'unit': u['id'], 'at': [['t', la0, la1]], 'seg': sid, 'src': seg['src'], 'locus': seg['locus'], 'notes': False,
                         'page': page_of(sid, so), 'passage': u['text'][la0:la1], 'source': seg['text'][so:se], 'french': fr[fa:fb], 'so': so, 'se': se, 'fa': fa, 'fb': fb,
                         'label': 'close paraphrase' if cov >= 0.6 else 'loose paraphrase', 'confidence': round(0.45 + cov / 2, 2), 'words': m,
                         'reason': "Barbeyrac's French of the passage (Devoirs) shares %d words with his French of the source, coverage %.2f." % (m, cov)})
            stats[seg['src']] += 1
# join the rows of one unit and segment whose Latin passages overlap
joined = []
for r in rows:
    j = next((x for x in joined if x['unit'] == r['unit'] and x['seg'] == r['seg'] and x['at'][0][1] < r['at'][0][2] and r['at'][0][1] < x['at'][0][2]
              and max(x['se'], r['se']) - min(x['so'], r['so']) <= 1500), None)
    if not j: joined.append(r); continue
    seg = SEG[r['seg']]; ut = next(u for u in U if u['id'] == r['unit'])['text']; fr = FA[r['unit']]['fr']
    j['at'] = [['t', min(j['at'][0][1], r['at'][0][1]), max(j['at'][0][2], r['at'][0][2])]]; j['passage'] = ut[j['at'][0][1]:j['at'][0][2]]
    j['so'], j['se'] = min(j['so'], r['so']), max(j['se'], r['se']); j['source'] = seg['text'][j['so']:j['se']]
    j['fa'], j['fb'] = min(j['fa'], r['fa']), max(j['fb'], r['fb']); j['french'] = fr[j['fa']:j['fb']]
    j['page'] = page_of(r['seg'], j['so']); j['words'] += r['words']
    j['confidence'] = max(j['confidence'], r['confidence']); j['label'] = 'close paraphrase' if 'close paraphrase' in (j['label'], r['label']) else j['label']
    j['reason'] = "Barbeyrac's French of the passage (Devoirs) shares %d words with his French of the source." % j['words']
stats = collections.Counter(r['src'] for r in joined); rows = joined
json.dump(rows, open(os.path.join(OUT, 'rows_S.json'), 'w'), ensure_ascii=False)
print(len(rows), 'rows from shared wording', dict(stats), dict(collections.Counter(r['label'] for r in rows)), 'in', len({r['unit'] for r in rows}), 'units;',
      'French/Latin chars %.2f' % C)
# the 1716 margins: L. N. N. = De jure naturae et gentium
EN = json.load(open(os.path.join(WORK, 'en', 'units_en.json')))['lnn']
# the margins number the §§ of the 1672 edition; Barbeyrac translates the 1688 edition, which adds §§: a locus within three §§ of
# the same chapter counts as covered
def near_loc(a, b):
    x, y = re.match(r'(.*?)(?: § (\d+))?$', a), re.match(r'(.*?)(?: § (\d+))?$', b)
    return x.group(1) == y.group(1) and (not x.group(2) or not y.group(2) or abs(int(x.group(2)) - int(y.group(2))) <= 3)
cov_by = collections.defaultdict(set)
for r in rows:
    if r['src'] == 'PUF34': cov_by[r['unit']].add(r['locus'])
gold = []
for eid, refs in EN.items():
    uid = M.latin_of_en(eid)
    for ref in refs:
        m = re.search(r'l\.\s*(\d+)\.?\s*c\.\s*(\d+)\.?\s*(?:§\s*(\d+))?', ref)
        if not m: continue
        liv, ch = M._rom(int(m.group(1))), M._rom(int(m.group(2)))
        locs = ['Liv. %s ch. %s § %s' % (liv, ch, m.group(3))] if m.group(3) else ['Liv. %s ch. %s' % (liv, ch)]
        locs = [l for l in locs if 'PUF34:' + l in SEG] or locs
        gold.append({'unit': uid, 'src': 'PUF34', 'loci': locs, 'ref': ref, 'covered': any(near_loc(l, c) for l in locs for c in cov_by[uid])})
json.dump(gold, open(os.path.join(OUT, 'gold.json'), 'w'), ensure_ascii=False, indent=1)
print(len(gold), 'gold loci;', sum(g['covered'] for g in gold), 'covered by a step-S row;', len({g['unit'] for g in gold if not g['covered']}), 'units with an uncovered locus;',
      sum(1 for g in gold if not any('PUF34:' + l in SEG for l in g['loci'])), 'loci not in PUF34')
