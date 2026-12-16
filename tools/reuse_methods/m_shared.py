# m_shared.py: method S, the project's shared-wording step (tools/transcription/pdp_shared.py) on the experiment's data.
# Rare word 5-grams (in at most three French source segments), at least three shared with a § -> word alignment (difflib):
# matching runs of 3+ words joined across gaps of at most 8 words; a stretch of 8+ matched words is a hit.
import sys, os, re, time, difflib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, save, fold
t0 = time.time()
Q, SRC = load('query.json'), load('sources.json')
def toks(text):
    f, m = fold(text)
    return [(x.group(0), m[x.start()], m[x.end() - 1] + 1) for x in re.finditer(r'[a-z]+', f)]
FR = {k: s for k, s in SRC.items() if s['lang'] == 'fr'}
TK = {k: toks(s['text']) for k, s in FR.items()}
G = collections.defaultdict(set)
for k, tk in TK.items():
    w = [x[0] for x in tk]
    for i in range(len(w) - 4): G[' '.join(w[i:i + 5])].add(k)
hits = []
for v, text in Q.items():
    uk = toks(text); uw = [x[0] for x in uk]; c = collections.Counter()
    for g in {' '.join(uw[i:i + 5]) for i in range(len(uw) - 4)}:
        if len(G.get(g, ())) <= 3:
            for k in G[g]: c[k] += 1
    for k, n in c.most_common(6):
        if n < 3: continue
        sw = [x[0] for x in TK[k]]; st = []
        for b in difflib.SequenceMatcher(None, uw, sw, autojunk=False).get_matching_blocks():
            if b.size < 3: continue
            if st and 0 <= b.a - st[-1][1] <= 8 and 0 <= b.b - st[-1][3] <= 8:
                s_ = st[-1]; st[-1] = [s_[0], b.a + b.size, s_[2], b.b + b.size, s_[4] + b.size]
            else: st.append([b.a, b.a + b.size, b.b, b.b + b.size, b.size])
        for a0, a1, b0, b1, mm in st:
            if mm < 8: continue
            hits.append({'v': v, 's': k, 'va': [uk[a0][1], uk[a1 - 1][2]], 'sa': [TK[k][b0][1], TK[k][b1 - 1][2]],
                         'score': round(mm / max(a1 - a0, b1 - b0), 3), 'words': mm})
save('hits_S.json', {'method': 'S', 'seconds': round(time.time() - t0, 1), 'hits': hits})
print('S:', len(hits), 'hits,', len({(h['v'], h['s']) for h in hits}), 'pairs,', round(time.time() - t0, 1), 's')
