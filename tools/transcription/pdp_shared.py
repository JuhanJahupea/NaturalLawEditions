# pdp_shared.py <work> <out dir> [--write <date>]: reuse rows of Burlamaqui's Principes du droit politique (1751) from shared
# wording with Barbeyrac's translations: Pufendorf, Le droit de la nature et des gens (1734; PUF34), Les devoirs de l'homme et du
# citoyen (1756 printing; DEV56), Grotius, Le droit de la guerre et de la paix (1724; GRO24), each section with Barbeyrac's notes
# (<work>/corpus/<K>.json: pages with section spans and notes by locus). Burlamaqui copies these texts, often word for word.
#  - Step S: for each § of the PDP, the source segments (a section's text, or its notes) that share at least three rare word
#    5-grams with it (a 5-gram in at most three segments; words folded: case, accents, long s, oi/ai, y/i) are aligned word by
#    word (difflib); matching runs of three words or more, with gaps of at most eight words on both sides, make a stretch; a
#    stretch of eight matched words or more is a row. Coverage = matched words / the longer side's words in the stretch:
#    0.9 or more verbatim, 0.6 or more close paraphrase, else loose paraphrase. Confidence 0.5 + coverage / 2.
#  - Gold set: the loci Petter Korkman's notes to the Liberty Fund edition name for each § (work/en/pdp_en.json, notes),
#    written to <out>/gold.json with whether a step-S row covers them; the §§ whose gold locus no row covers go to the judges.
#  - Writes <out>/segments.json (every segment, for the readers' own search), <out>/pages.json (segment -> [[offset, page id]]),
#    <out>/rows_S.json; with --write the pass files editions/burlamaqui-droit-politique-1751/passes/<text id>.json.
import sys, os, re, json, difflib, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK as W0
S, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
ED = 'burlamaqui-droit-politique-1751'
SRC = {'PUF34': 'pufendorf-barbeyrac-1734', 'DEV56': 'pufendorf-devoirs-barbeyrac-1756', 'GRO24': 'grotius-barbeyrac-1724'}
WORKS = {'PUF34': 'Pufendorf-Barbeyrac, Le droit de la nature et des gens (1734)', 'DEV56': "Pufendorf, Devoirs de l'homme et du citoyen (Barbeyrac 1756)",
         'GRO24': 'Grotius-Barbeyrac, Le droit de la guerre et de la paix (1724)'}
AUTH = {'PUF34': 'P', 'DEV56': 'P', 'GRO24': 'G'}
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
    for p in json.load(open(os.path.join(S, 'corpus', k + '.json')))['pages']:
        for a, b, loc in p['spans']:
            if loc: parts['%s:%s' % (k, loc)].append((p['id'], p['text'][a:b].strip()))
        for n in p['notes']:
            if n.get('locus'): parts['%s:%s|notes' % (k, n['locus'])].append((p['id'], '%s %s' % (n.get('mark', ''), n['text'].strip())))
    for sid, pcs in parts.items():
        t = ''
        for pid, x in pcs:
            if not x: continue
            PAGES[sid].append([len(t) + (1 if t else 0), pid]); t += (' ' if t else '') + x
        if t: SEG[sid] = {'src': k, 'locus': sid.split(':', 1)[1].replace('|notes', ''), 'notes': sid.endswith('|notes'), 'text': t}
json.dump(SEG, open(os.path.join(OUT, 'segments.json'), 'w'), ensure_ascii=False)
json.dump(PAGES, open(os.path.join(OUT, 'pages.json'), 'w'), ensure_ascii=False)
TK = {sid: toks(s['text']) for sid, s in SEG.items()}
G = collections.defaultdict(set)
for sid, tk in TK.items():
    w = [x[0] for x in tk]
    for i in range(len(w) - 4): G[' '.join(w[i:i + 5])].add(sid)
U = [u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['kind'] == 'section']
def page_of(sid, off):
    pg = PAGES[sid][0][1]
    for o, pid in PAGES[sid]:
        if o <= off: pg = pid
    return pg
rows, stats = [], collections.Counter()
for u in U:
    uk = toks(u['text']); uw = [x[0] for x in uk]; c = collections.Counter()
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
            if m < 8: continue
            cov = m / max(a1 - a0, b1 - b0); seg = SEG[sid]; so, se = TK[sid][b0][1], TK[sid][b1 - 1][2]
            rows.append({'unit': u['id'], 'at': [['t', uk[a0][1], uk[a1 - 1][2]]], 'seg': sid, 'src': seg['src'], 'locus': seg['locus'], 'notes': seg['notes'],
                         'page': page_of(sid, so), 'passage': u['text'][uk[a0][1]:uk[a1 - 1][2]], 'source': seg['text'][so:se],
                         'label': 'verbatim' if cov >= 0.9 else 'close paraphrase' if cov >= 0.6 else 'loose paraphrase',
                         'confidence': round(0.5 + cov / 2, 2), 'words': m, 'reason': '%d words in common, coverage %.2f.' % (m, cov)})
            stats[seg['src'] + (' notes' if seg['notes'] else '')] += 1
json.dump(rows, open(os.path.join(OUT, 'rows_S.json'), 'w'), ensure_ascii=False)
print(len(rows), 'rows from shared wording', dict(stats), collections.Counter(r['label'] for r in rows), 'in', len({r['unit'] for r in rows}), '§§')

# Korkman's loci
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def roman(n):
    out = ''
    for v, s_ in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += s_; n -= v
    return out
NOTES = json.load(open(os.path.join(W0, 'en', 'pdp_en.json')))['notes']
ABB = {'DNG': 'PUF34', 'DHC': 'DEV56', 'DGP': 'GRO24'}
covered = {(r['unit'], r['src'], r['locus']) for r in rows}
gold = []
for uid, ns in NOTES.items():
    for n in ns:
        for m in re.finditer(r'\b(DNG|DHC|DGP)\s+([IVX]+)\.(\d+)(?:\s*§§?\s*(\d+)(?:\s*[–-]\s*(\d+))?)?', n['text']):
            k = ABB[m.group(1)]; liv, ch = m.group(2), int(m.group(3))
            a = int(m.group(4)) if m.group(4) else None; b = int(m.group(5)) if m.group(5) else a
            secs = list(range(a, (b or a) + 1))[:6] if a else []
            locs = ['Liv. %s ch. %s § %d' % (liv, roman(ch), x) for x in secs] or ['Liv. %s ch. %s' % (liv, roman(ch))]
            locs = [l for l in locs if '%s:%s' % (k, l) in SEG or not a]
            gold.append({'unit': uid, 'src': k, 'loci': locs, 'ref': m.group(0).strip(), 'covered': any((uid, k, l) in covered for l in locs)})
json.dump(gold, open(os.path.join(OUT, 'gold.json'), 'w'), ensure_ascii=False, indent=1)
print(len(gold), 'gold loci;', sum(g['covered'] for g in gold), 'covered by a step-S row;', len({g['unit'] for g in gold if not g['covered']}), '§§ with an uncovered locus')
