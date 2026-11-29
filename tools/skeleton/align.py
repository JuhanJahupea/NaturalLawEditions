# align.py <A text id> <B text id> [shuffles]: skeleton map of a later text A against an earlier text B,
# skeleton/<a>__<b>.json (format nle-skeleton-map/1). Standard library only.
#  1. Each section is read as its printed label and its first sentence (for a Latin text, their French renderings).
#  2. Similarity: TF-IDF cosine over folded French words (three letters or more, stop words out) and word pairs, with the
#     document frequencies of both texts together. Each A section keeps its K nearest B sections as anchors.
#  3. Alignment: local, order-preserving chains of anchors (Smith-Waterman on the sparse anchor set). An anchor scores
#     cos - THETA, THETA the median cosine of all anchors; a step from one anchor to the next costs nothing when it moves
#     one A section and at most one B section forward, else GO + GE per section skipped on the longer side. Chains run
#     forward in A and do not go back in B, and may skip up to WIN sections on either side. The best chain is cut into
#     blocks wherever it jumps more than JUMP sections in A or in B (pieces of fewer than three pairs are dropped); the A
#     sections inside its blocks are removed, and the search repeats until no chain scores MINSCORE. A section in a gap can
#     so join a later chain: a transposition.
#  4. Significance: B's order is shuffled N times (the cosines stay, the positions change) and the best chain of each
#     shuffle is scored. A block is kept when the chain it was cut from beats 99 per cent of these.
#  5. The rest: A sections in no block (insertions), B sections in no block's span (omissions), blocks that go back in B
#     against the block before them in A (transpositions).
import sys, os, re, json, math, random, collections, unicodedata, statistics
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A_ID, B_ID = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
K, GO, GE, WIN, MINSCORE = [float(x) if '.' in x else int(x) for x in os.environ.get('SKEL_PARAMS', '10,0.05,0.005,30,0.5').split(',')]
JUMP = 10
STOP = set('''le la les de des du un une et en au aux que qui ne pas se sa son ses on il ils elle elles nous vous je est sont ce
cette ces par pour dans sur plus ou mais si lui leur leurs tout tous toute toutes comme dont etre avoir fait faire meme aussi
peut doit cela celle celui ceux autre autres point rien quand donc ainsi elles sans avec entre tres bien'''.split())
def fold(t):
    t = unicodedata.normalize('NFD', (t or '').lower().replace('ſ', 's').replace('&', ' et ').replace('œ', 'oe').replace('æ', 'ae'))
    t = ''.join(c for c in t if not unicodedata.combining(c)).replace('y', 'i').replace('oi', 'ai')
    return [w for w in re.findall(r'[a-z]+', t) if len(w) > 2 and w not in STOP]
def feats(t):
    w = [x[:7] for x in fold(t)]                                  # a crude stem: the first seven letters
    return collections.Counter(w + [a + '_' + b for a, b in zip(w, w[1:])])
def load(tid):
    d = json.load(open(os.path.join(ROOT, 'skeleton', tid + '.json')))
    secs = [n for n in d['nodes'] if n['level'] == 3]
    for n in secs:
        n['_text'] = (n.get('labelFr') or n['label']) + ' ' + (n.get('leadFr') or n.get('lead', '')) if n['lang'] == 'la' else n['label'] + ' ' + n.get('lead', '')
    return d, secs
DA, A = load(A_ID); DB, B = load(B_ID)
FA = [feats(n['_text']) for n in A]; FB = [feats(n['_text']) for n in B]
df = collections.Counter(); [df.update(set(f)) for f in FA + FB]; ND = len(FA) + len(FB)
def vec(c):
    v = {k: (1 + math.log(x)) * math.log(ND / df[k]) for k, x in c.items()}; z = math.sqrt(sum(x * x for x in v.values())) or 1
    return {k: x / z for k, x in v.items()}
VA = [vec(f) for f in FA]; VB = [vec(f) for f in FB]
inv = collections.defaultdict(list)
for j, v in enumerate(VB):
    for t, x in v.items(): inv[t].append((j, x))
anchors = []                                                     # (a, b, cos)
for i, v in enumerate(VA):
    sc = collections.Counter()
    for t, x in v.items():
        for j, y in inv.get(t, ()): sc[j] += x * y
    for j, s in sc.most_common(K):
        if s > 0: anchors.append((i, j, s))
THETA = statistics.median(s for _, _, s in anchors)
def chains(anc, pos, masked=frozenset()):
    """best local chain over anchors (a, b, cos) with B positions pos[b]; returns (score, [anchor indices])."""
    L = sorted((k for k, x in enumerate(anc) if x[0] not in masked), key=lambda k: (anc[k][0], pos[anc[k][1]]))
    best, back = {}, {}
    byrow = collections.defaultdict(list)
    top = (0.0, None)
    for k in L:
        a, b, s = anc[k]; pb = pos[b]; gain = s - THETA
        sc, bk = gain, None
        for da in range(1, WIN + 1):
            for q in byrow.get(a - da, ()):
                qb = pos[anc[q][1]]
                if qb > pb or pb - qb > WIN: continue
                db = pb - qb
                cost = 0.0 if da == 1 and db <= 1 else GO + GE * (max(da, db) - 1)
                v = best[q] - cost + gain
                if v > sc: sc, bk = v, q
        best[k] = sc; back[k] = bk; byrow[a].append(k)
        if sc > top[0]: top = (sc, k)
    path, k = [], top[1]
    while k is not None: path.append(k); k = back[k]
    return top[0], path[::-1]
ident = list(range(len(B)))
def split(rows):
    # a chain is cut where it jumps more than JUMP sections in A or in B; pieces of fewer than three pairs are dropped
    segs, cur = [], [rows[0]]
    for x, y in zip(rows, rows[1:]):
        if y[0] - x[0] > JUMP or y[1] - x[1] > JUMP: segs.append(cur); cur = []
        cur.append(y)
    segs.append(cur)
    return [s for s in segs if len(s) >= 3]
blocks, masked, nchains = [], set(), 0
while True:
    sc, path = chains(anchors, ident, frozenset(masked))
    if sc < MINSCORE or not path: break
    nchains += 1; rows = [anchors[k] for k in path]; segs = split(rows)
    for sg in segs:
        blocks.append({'score': round(sc, 3), 'chain': nchains, 'anchors': sg})
        masked |= set(range(sg[0][0], sg[-1][0] + 1))
    if not segs: masked |= {r[0] for r in rows}
rnd = random.Random(1741); null = []
for _ in range(N):
    perm = ident[:]; rnd.shuffle(perm)
    null.append(chains(anchors, perm)[0])
null.sort(); cut = null[int(0.99 * len(null)) - 1] if null else 0
kept = [b for b in blocks if b['score'] > cut]
kept.sort(key=lambda b: b['anchors'][0][0])
out_blocks, inA, spanB = [], set(), set()
prev_end = -1
for b in kept:
    an = b['anchors']; a0, a1 = an[0][0], an[-1][0]; b0, b1 = min(x[1] for x in an), max(x[1] for x in an)
    inA |= set(range(a0, a1 + 1)); spanB |= set(range(b0, b1 + 1))
    out_blocks.append({'chain': b['chain'], 'a': [A[a0]['id'], A[a1]['id']], 'b': [B[b0]['id'], B[b1]['id']], 'aIndex': [a0, a1], 'bIndex': [b0, b1],
                       'score': b['score'], 'p': round(sum(1 for x in null if x >= b['score']) / max(1, len(null)), 4),
                       'transposed': b0 < prev_end - WIN,
                       'pairs': [[A[x[0]]['id'], B[x[1]]['id'], round(x[2], 3)] for x in an]})
    prev_end = max(prev_end, b1)
doc = {'format': 'nle-skeleton-map/1', 'a': A_ID, 'b': B_ID,
       'method': {'k': K, 'theta': round(THETA, 4), 'gapOpen': GO, 'gapExtend': GE, 'window': WIN, 'minScore': MINSCORE,
                  'jump': JUMP, 'shuffles': N, 'cut99': round(cut, 3), 'features': 'printed label + first sentence; Latin through labelFr/leadFr'},
       'blocks': out_blocks, 'blocksBeforeTest': len(blocks), 'chains': nchains, 'chainsKept': len({b['chain'] for b in kept}),
       'insertions': [A[i]['id'] for i in range(len(A)) if i not in inA],
       'omissions': [B[j]['id'] for j in range(len(B)) if j not in spanB],
       'anchors': [[A[a]['id'], B[b]['id'], round(s, 3)] for a, b, s in anchors]}
json.dump(doc, open(os.path.join(ROOT, 'skeleton', '%s__%s.json' % (A_ID, B_ID)), 'w', encoding='utf-8'), ensure_ascii=False)
print('%s x %s: %d chains above %.1f, %d kept (shuffle cut 99%%: %.2f); %d blocks, %d transposed; A sections in blocks %d of %d; B sections in block spans %d of %d'
      % (A_ID, B_ID, nchains, MINSCORE, len({b['chain'] for b in kept}), cut, len(kept), sum(b['transposed'] for b in out_blocks), len(inA), len(A), len(spanB), len(B)))
