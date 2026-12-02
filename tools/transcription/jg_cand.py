# jg_cand.py <work> <out dir> [units per batch]: judge batches for the reuse pass of Wolff's Jus gentium (1749) against
# Grotius's Droit de la guerre et de la paix and Pufendorf's Droit de la nature et des gens, both in Barbeyrac's French
# (<work>/corpus/GRO24.json, PUF34.json: pages with section spans). Wolff read both in Latin; the collection holds the French.
# Segments: one per section of the source, the author's text only (Barbeyrac's notes and the marginal citations left out):
#   GRO24:<locus>, e.g. "GRO24:Liv. II ch. IV § 15", "GRO24:Discours préliminaire § 17"; PUF34:<locus>.
# Candidates per Jus gentium unit and source:
#   (1) cited: the loci of Grotius Wolff cites ("lib. 2. c. 4. §. 15.", "l. c. §. 22.", "§. 17. 23. Proleg."), resolved
#       against the last full reference before them; his Prolegomena §§ are Barbeyrac's § + 1;
#   (2) bridge: loci of the source that Vattel 1773 reuses in a section where he also reuses this § of Wolff (the rows of
#       reuse/vattel-1773__*.json, not rejected), the three most frequent;
#   (3) skeleton: the two nearest sections by the skeleton map's anchors (French labels and first sentences), cosine 0.10 or more.
# Writes <out>/segments.json (all segments, for the readers' own search), <out>/<SRC>_index.tsv (segment id, the section's
# marginal summary or first words), <out>/pages.json (segment id -> [[offset, page id]]) and <out>/bNNN.json.
import sys, os, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
# --src GRO24: candidates of that source only. --skip <dir>: leave out the units already judged in <dir>/*.json (their "units").
# --prefix c: batch files <prefix>NNN.json (default b).
A = [a for a in sys.argv[1:]]
def opt(k, d=None):
    if k in A: i = A.index(k); v = A[i + 1]; del A[i:i + 2]; return v
    return d
ONLY, SKIP, PFX = opt('--src'), opt('--skip'), opt('--prefix', 'b')
S, OUT = A[0], A[1]; PER = int(A[2]) if len(A) > 2 else 6
os.makedirs(OUT, exist_ok=True)
SRC = {'GRO24': 'grotius-barbeyrac-1724', 'PUF34': 'pufendorf-barbeyrac-1734'}
SEG, PAGES, LABEL = {}, collections.defaultdict(list), {}
for k in SRC:
    parts = collections.defaultdict(list)
    for p in json.load(open(os.path.join(S, 'corpus', k + '.json')))['pages']:
        for a, b, loc in p['spans']:
            if not (loc.startswith('Liv.') or loc.startswith('Discours préliminaire §')): continue
            parts['%s:%s' % (k, loc)].append((p['id'], p['text'][a:b].strip()))
        for m in p['margin']:
            if m.get('mark') == '' and m.get('locus'): LABEL.setdefault('%s:%s' % (k, m['locus']), m['text'])
    for sid, pcs in parts.items():
        t = ''
        for pid, x in pcs:
            if not x: continue
            PAGES[sid].append([len(t) + (1 if t else 0), pid]); t += (' ' if t else '') + x
        if t: SEG[sid] = {'src': k, 'locus': sid.split(':', 1)[1], 'text': t}
json.dump(SEG, open(os.path.join(OUT, 'segments.json'), 'w'), ensure_ascii=False)
json.dump(PAGES, open(os.path.join(OUT, 'pages.json'), 'w'), ensure_ascii=False)
for k in SRC:
    with open(os.path.join(OUT, k + '_index.tsv'), 'w') as f:
        for sid, s in SEG.items():
            if s['src'] == k: f.write('%s\t%s\n' % (sid, re.sub(r'\s+', ' ', LABEL.get(sid) or s['text'][:120])))

U = [u for u in json.load(open(os.path.join(ROOT, 'editions', 'wolff-jus-gentium-1749', 'text.json')))['units']]
# (1) Wolff's references to Grotius
def rom(n): return ['', 'I', 'II', 'III'][n]
def roman(n):
    out = ''
    for v, s in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += s; n -= v
    return out
def loc(b, c, s): return 'GRO24:Liv. %s ch. %s § %d' % (rom(b), roman(c), s)
CITED = collections.defaultdict(list); last = None
FULL = re.compile(r'(?:lib|l)\.\s*([123])\.\s*(?:c|cap)\.\s*(\d+)\.(?:\s*§\.\s*(\d+)\.)?')
LCC = re.compile(r'(?:l\.\s*c\.|loc\.\s*cit\.)\s*c\.\s*(\d+)\.\s*§\.\s*(\d+)')
LCS = re.compile(r'(?:l\.\s*c\.|loc\.\s*cit\.)\s*§\.\s*(\d+)')
PRO = re.compile(r'§\.\s*((?:\d+\.\s*)+)Proleg')
BARE = re.compile(r'Groti\w*\s+(?:\w+\s+){0,2}§\.\s*(\d+)\.')
# misprints in Wolff's references: JG.348 prints "lib. 3. c. 2." for Grotius II.ii (Liv. III ch. II has 7 §§; II.ii.22 is the
# "jus ad actus ex suppositione" Wolff discusses)
# and in JG.398 "loc. cit. §. 7." goes back to II.xv (JG.396), not to II.xii (JG.397)
FIX = {'JG.348': ('GRO24:Liv. III ch. II §', 'GRO24:Liv. II ch. II §'), 'JG.398': ('GRO24:Liv. II ch. XII §', 'GRO24:Liv. II ch. XV §')}
for u in U:
    t = u['text']
    if 'Groti' not in t and 'Proleg' not in t: continue
    hits = []
    for rx, kind in ((FULL, 'full'), (LCC, 'lcc'), (LCS, 'lcs'), (PRO, 'pro'), (BARE, 'bare')):
        for m in rx.finditer(t):
            # a full reference counts only near Grotius's name (Wolff cites his own works the same way)
            if kind == 'full' and 'Groti' not in t[max(0, m.start() - 160):m.start()] and 'J. B. & P.' not in t[m.end():m.end() + 20]: continue
            if kind == 'pro' and 'Groti' not in t[max(0, m.start() - 160):m.end() + 20]: continue
            hits.append((m.start(), kind, m))
    for _, kind, m in sorted(hits, key=lambda h: h[0]):
        if kind == 'full':
            b, c = int(m.group(1)), int(m.group(2)); s = int(m.group(3)) if m.group(3) else 1; last = (b, c)
            CITED[u['id']].append(loc(b, c, s))
        elif kind == 'lcc' and last: last = (last[0], int(m.group(1))); CITED[u['id']].append(loc(last[0], last[1], int(m.group(2))))
        elif kind in ('lcs', 'bare') and last: CITED[u['id']].append(loc(last[0], last[1], int(m.group(1))))
        elif kind == 'pro':
            # Wolff numbers the Prolegomena as the Latin editions do, one below Barbeyrac's Discours préliminaire
            # (his "Proleg. §. 46." is Barbeyrac's § 47)
            for n in re.findall(r'\d+', m.group(1)): CITED[u['id']].append('GRO24:Discours préliminaire § %d' % (int(n) + 1))
# (2) the Vattel bridge
V2J = collections.defaultdict(set)
for r in json.load(open(os.path.join(ROOT, 'reuse', 'vattel-1773__wolff-jus-gentium-1749.json')))['rows']:
    if r.get('status') != 'rejected' and r.get('toUnit'): V2J[r['unit']].add(r['toUnit'])
BR = {k: collections.defaultdict(collections.Counter) for k in SRC}
for k, tid in SRC.items():
    for r in json.load(open(os.path.join(ROOT, 'reuse', 'vattel-1773__%s.json' % tid)))['rows']:
        if r.get('status') == 'rejected' or r.get('family') not in ('G', 'P'): continue
        sid = '%s:%s' % (k, r.get('locus', ''))
        if sid not in SEG: continue
        for j in V2J.get(r['unit'], ()): BR[k][j][sid] += 1 + (r.get('status') == 'match')
# (3) skeleton anchors
SKID = lambda a: ('Prol.%s' % a[2:]) if int(a[2:]) <= 26 else 'JG.%s' % a[2:]
AN = {k: collections.defaultdict(list) for k in SRC}
for k, tid in SRC.items():
    for a, b, c in json.load(open(os.path.join(ROOT, 'skeleton', 'wolff-jus-gentium-1749__%s.json' % tid)))['anchors']:
        sid = '%s:%s' % (k, b)
        if c >= 0.10 and sid in SEG and re.match(r'§ \d+$', a): AN[k][SKID(a)].append((c, sid))

DONE = set()
if SKIP:
    import glob
    for f in glob.glob(os.path.join(SKIP, '*.json')): DONE |= {x['unit'] for x in json.load(open(f)).get('units', [])}
items, stats = [], collections.Counter()
for u in U:
    if u['id'] in DONE: stats['judged already'] += 1; continue
    cand, why = [], {}
    def add(sid, w):
        if sid in SEG and sid not in why: cand.append(sid); why[sid] = w
        elif sid in why and w not in why[sid]: why[sid] += '+' + w
    if u['id'] in FIX: CITED[u['id']] = [c.replace(*FIX[u['id']]) for c in CITED[u['id']]]
    cited = [c for c in CITED.get(u['id'], []) if c in SEG]
    for c in cited: add(c, 'cited')
    for k in [k for k in SRC if not ONLY or k == ONLY]:
        for sid, _ in BR[k][u['id']].most_common(3): add(sid, 'bridge')
        for c, sid in sorted(AN[k][u['id']], reverse=True)[:2]: add(sid, 'skeleton')
    for c in CITED.get(u['id'], []):
        if c not in SEG: stats['cited locus not in the corpus'] += 1
    if not cand: stats['no candidate'] += 1; continue
    for sid in cand:
        stats[sid[:5] + ' ' + why[sid].split('+')[0]] += 1
    items.append({'unit': u['id'], 'margin': u.get('margin', ''), 'text': u['text'], 'candidates': cand, 'cited': cited,
                  'why': {s: why[s] for s in cand}})
json.dump([u['id'] for u in U if u['id'] not in {it['unit'] for it in items} and u['id'] not in DONE], open(os.path.join(OUT, PFX + '_no_candidates.json'), 'w'))
batches = [items[i:i + PER] for i in range(0, len(items), PER)]
words = []
for b, its in enumerate(batches):
    ids = sorted({c for it in its for c in it['candidates']})
    json.dump({'segments': {k: SEG[k] for k in ids}, 'items': its}, open(os.path.join(OUT, '%s%03d.json' % (PFX, b)), 'w'), ensure_ascii=False, indent=1)
    words.append(sum(len(SEG[k]['text'].split()) for k in ids) + sum(len(it['text'].split()) for it in its))
print(len(SEG), 'segments;', len(items), 'units with candidates of', len(U), ';', len(batches), 'batches;', dict(stats))
print('cited loci', sum(len(v) for v in CITED.values()), 'in', len(CITED), 'units; words per batch: mean %d, max %d, total %d' % (sum(words) / len(words), max(words), sum(words)))
