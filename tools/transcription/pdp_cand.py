# pdp_cand.py <reuse dir> [units per batch]: judge batches for the reuse pass of Burlamaqui's Principes du droit politique
# (1751) against Barbeyrac's Pufendorf (DNG 1734, Devoirs 1756) and Grotius (1724), after the rows from shared wording
# (pdp_shared.py: <dir>/segments.json, rows_S.json, gold.json).
# Items: (1) the §§ whose locus in Korkman's notes no step-S row covers; (2) the §§ with no step-S row whose nearest source
# section by TF-IDF cosine (words of four letters or more, stop words out) reaches 0.2.
# Candidates per §: the gold loci (each section and its notes segment), the step-S segments of the § (so that the readers see
# what is already found), and per source the two nearest sections by TF-IDF; at most 7. Texts cut at 3000 characters;
# the readers read whole segments in <dir>/segments.json. Writes <dir>/jNNN.json.
import sys, os, re, json, math, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = sys.argv[1]; PER = int(sys.argv[2]) if len(sys.argv) > 2 else 8
SEG = json.load(open(os.path.join(D, 'segments.json'))); rows = json.load(open(os.path.join(D, 'rows_S.json'))); gold = json.load(open(os.path.join(D, 'gold.json')))
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', 'burlamaqui-droit-politique-1751', 'text.json')))['units']}
STOP = set('les des que qui une dans pour par sur pas est sont ont aux ces cette leur leurs elle elles nous vous ils ainsi plus tout tous toute comme mais donc car cela ceux celle dont meme sans peut doit etre avoir fait faire autre autres entre point fort tres bien'.split())
def bag(t):
    t = unicodedata.normalize('NFD', t.lower().replace('ſ', 's')); t = ''.join(c for c in t if not unicodedata.combining(c))
    return collections.Counter(w for w in re.findall(r'[a-z]{4,}', t) if w not in STOP)
B = {k: bag(s['text']) for k, s in SEG.items() if not s['notes']}
df = collections.Counter(w for b in B.values() for w in b); N = len(B)
def vec(b):
    v = {w: c * math.log(N / (1 + df[w])) for w, c in b.items() if df[w]}; n = math.sqrt(sum(x * x for x in v.values())) or 1
    return {w: x / n for w, x in v.items()}
V = {k: vec(b) for k, b in B.items()}
S_by = collections.defaultdict(list)
for r in rows: S_by[r['unit']].append(r)
G_by = collections.defaultdict(list)
for g in gold: G_by[g['unit']].append(g)
def near(uid, k, n=2):
    q = vec(bag(U[uid]['text']))
    return sorted(((sum(q[w] * V[s].get(w, 0) for w in q), s) for s in V if s.startswith(k + ':')), reverse=True)[:n]
items, why = [], collections.Counter()
order = [u for u in U if U[u]['kind'] == 'section']
for uid in order:
    ug = [g for g in G_by.get(uid, []) if not g['covered']]
    cand, tag = [], {}
    def add(sid, w):
        if sid in SEG and sid not in tag and len(cand) < 7: cand.append(sid); tag[sid] = w
    for g in ug:
        for l in g['loci']:
            add('%s:%s' % (g['src'], l), 'Korkman'); add('%s:%s|notes' % (g['src'], l), 'Korkman (notes)')
    if not ug and S_by.get(uid): continue
    best = []
    for k in ('PUF34', 'DEV56', 'GRO24'): best += near(uid, k)
    if not ug and (not best or max(best)[0] < 0.2): continue
    for r in S_by.get(uid, []): add(r['seg'], 'shared wording')
    for c, sid in sorted(best, reverse=True)[:3]: add(sid, 'vocabulary %.2f' % c)
    why['gold' if ug else 'vocabulary'] += 1
    items.append({'unit': uid, 'text': U[uid]['text'], 'notes': [{'mark': n.get('mark', ''), 'text': n.get('text', '')} for n in U[uid].get('notes', [])],
                  'korkman': [g['ref'] for g in ug], 'found': [{'seg': r['seg'], 'passage': r['passage'][:200]} for r in S_by.get(uid, [])],
                  'candidates': cand, 'why': tag})
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [...]'
words = []
for b in range(0, len(items), PER):
    its = items[b:b + PER]; ids = sorted({c for it in its for c in it['candidates']})
    json.dump({'segments': {k: dict(SEG[k], text=cap(SEG[k]['text'], 3000)) for k in ids}, 'items': its},
              open(os.path.join(D, 'j%03d.json' % (b // PER)), 'w'), ensure_ascii=False, indent=1)
    words.append(sum(len(cap(SEG[k]['text'], 3000).split()) for k in ids) + sum(len(it['text'].split()) for it in its))
print(len(items), 'items', dict(why), (len(items) + PER - 1) // PER, 'batches; words per batch mean %d max %d total %d' % (sum(words) / len(words), max(words), sum(words)))
