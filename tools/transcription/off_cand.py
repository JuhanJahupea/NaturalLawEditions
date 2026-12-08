# off_cand.py <reuse dir> [units per batch]: judge batches for the reuse pass of Pufendorf's De officio (Lund 1673) against
# Barbeyrac's French of Pufendorf's De jure naturae et gentium (PUF34) and of Grotius (GRO24), after off_shared.py.
# Items: (1) the units whose reference in the 1716 margins no step-S row covers; (2) the units with no step-S row.
# Candidates per unit, at most 7: for each uncovered reference, the three §§ of the cited chapter nearest by TF-IDF cosine to
# Barbeyrac's French of the unit (DEV56), within two §§ before and four after the cited § (the margins number the §§ of 1672,
# PUF34 those of 1688); the step-S segments of the unit; the two nearest PUF34 sections and the nearest GRO24 section anywhere.
# Writes <dir>/jNNN.json (items) and <dir>/jNNN.txt (the reader's one input file: the Latin, Barbeyrac's French of it for
# orientation, and every candidate segment, cut at 5000 characters).
# --only U1,U2,... --start N: only these units, batches numbered from N (a later batch, after a change of step S).
import sys, os, re, json, math, collections, unicodedata, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
import off_map as M
args = sys.argv[1:]; ONLY = None; START = 0
if '--only' in args: i = args.index('--only'); ONLY = set(args[i + 1].split(',')); del args[i:i + 2]
if '--start' in args: i = args.index('--start'); START = int(args[i + 1]); del args[i:i + 2]
D = args[0]; PER = int(args[1]) if len(args) > 1 else 5
SEG = json.load(open(os.path.join(D, 'segments.json'))); rows = json.load(open(os.path.join(D, 'rows_S.json'))); gold = json.load(open(os.path.join(D, 'gold.json')))
FA = json.load(open(os.path.join(D, 'fr_align.json')))
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', 'pufendorf-de-officio-1673', 'text.json')))['units']}
STOP = set('les des que qui une dans pour par sur pas est sont ont aux ces cette leur leurs elle elles nous vous ils ainsi plus tout tous toute comme mais donc car cela ceux celle dont meme sans peut doit etre avoir fait faire autre autres entre point fort tres bien'.split())
OWN = lambda k, s: s['src'] == k and (s['locus'].startswith('Liv.') or s['locus'].startswith("Préface de l'auteur") or s['locus'].startswith('Discours'))
def bag(t):
    t = unicodedata.normalize('NFD', t.lower().replace('ſ', 's')); t = ''.join(c for c in t if not unicodedata.combining(c))
    return collections.Counter(w for w in re.findall(r'[a-z]{4,}', t) if w not in STOP)
B = {k: bag(s['text']) for k, s in SEG.items() if OWN('PUF34', s) or OWN('GRO24', s)}
df = collections.Counter(w for b in B.values() for w in b); N = len(B)
def vec(b):
    v = {w: c * math.log(N / (1 + df[w])) for w, c in b.items() if df[w]}; n = math.sqrt(sum(x * x for x in v.values())) or 1
    return {w: x / n for w, x in v.items()}
V = {k: vec(b) for k, b in B.items()}
def cos(q, s): return sum(q[w] * V[s].get(w, 0) for w in q)
S_by = collections.defaultdict(list)
for r in rows: S_by[r['unit']].append(r)
G_by = collections.defaultdict(list)
for g in gold: G_by[g['unit']].append(g)
items, why = [], collections.Counter()
for uid, u in U.items():
    if u['kind'] not in ('section', 'front') or uid not in FA or (ONLY and uid not in ONLY): continue
    ug = [g for g in G_by.get(uid, []) if not g['covered']]
    if not ug and S_by.get(uid) and not ONLY: continue
    q = vec(bag(FA[uid]['fr']))
    cand, tag = [], {}
    def add(sid, w):
        if sid in SEG and sid not in tag and len(cand) < 7: cand.append(sid); tag[sid] = w
    for g in ug:
        m = re.match(r'(Liv\. \w+ ch\. \w+)(?: § (\d+))?$', g['loci'][0]); chap = m.group(1); n = int(m.group(2)) if m.group(2) else None
        pool = [k for k in V if k.startswith('PUF34:' + chap + ' § ') and (n is None or n - 2 <= int(k.rsplit(' ', 1)[1]) <= n + 4)]
        for c, k in sorted(((cos(q, k), k) for k in pool), reverse=True)[:3]: add(k, '1716 margin: %s' % g['ref'])
    for r in S_by.get(uid, []): add(r['seg'], 'shared wording')
    best = sorted(((cos(q, k), k) for k in V if k.startswith('PUF34:')), reverse=True)[:2] + sorted(((cos(q, k), k) for k in V if k.startswith('GRO24:')), reverse=True)[:1]
    for c, k in best: add(k, 'vocabulary %.2f' % c)
    why['margin' if ug else 'no row'] += 1
    items.append({'unit': uid, 'text': u['text'], 'french': FA[uid]['fr'], 'margin': [g['ref'] for g in ug],
                  'found': [{'seg': r['seg'], 'passage': r['passage'][:160]} for r in S_by.get(uid, [])], 'candidates': cand, 'why': tag})
NAME = {'PUF34': 'Pufendorf, Le droit de la nature et des gens (Barbeyrac 1734)', 'GRO24': 'Grotius, Le droit de la guerre et de la paix (Barbeyrac 1724)'}
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
sizes = []
for b in range(0, len(items), PER):
    its = items[b:b + PER]; name = 'j%03d' % (b // PER + START)
    json.dump({'items': its}, open(os.path.join(D, name + '.json'), 'w'), ensure_ascii=False, indent=1)
    out = []
    for k, it in enumerate(its):
        out.append('=============== ITEM %d: %s ===============\nPUFENDORF, DE OFFICIO (Latin, 1673):\n%s\n' % (k + 1, it['unit'], it['text']))
        out.append("BARBEYRAC'S FRENCH OF THIS § (Devoirs, 1756; for orientation only, do not quote it):\n%s\n" % cap(it['french'], 4000))
        out.append('1716 MARGIN REFERENCES (not yet covered): %s\n' % ('; '.join(it['margin']) or 'none'))
        out.append('ALREADY FOUND (do not repeat):\n%s\n' % ('\n'.join('- %s: %s' % (f['seg'], f['passage']) for f in it['found']) or 'none'))
        out.append('CANDIDATES: %s\n' % ', '.join('%s (%s)' % (c, it['why'][c]) for c in it['candidates']))
    out.append('\n=============== SEGMENTS ===============\n')
    for c in sorted({c for it in its for c in it['candidates']}):
        s = SEG[c]; out.append('--- SEGMENT %s ---\n[%s, %s]\n%s\n' % (c, NAME[s['src']], s['locus'], cap(s['text'], 5000)))
    text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
    open(os.path.join(D, name + '.txt'), 'w').write(text); sizes.append(len(text))
print(len(items), 'items', dict(why), len(sizes), 'batches; characters per batch mean %d max %d total %d' % (sum(sizes) / len(sizes), max(sizes), sum(sizes)))
