# m_embed.py: method E, meaning vectors. LaBSE (sentence-transformers/LaBSE; 109 languages, Latin among them) embeds clauses
# (split at . ; : ? ! followed by a space; 40-600 characters, longer ones cut) of the query §§ and of every source segment,
# French and Latin. For each query clause, the five nearest source clauses by cosine. Hits keep cosine >= 0.6; the threshold
# for the comparison is set in compare.py. Vectors are cached in work/rm/embed/.
import sys, os, re, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, save, D
import numpy as np, torch
from sentence_transformers import SentenceTransformer
torch.set_num_threads(4)
t0 = time.time()
Q, SRC = load('query.json'), load('sources.json')
E = os.path.join(D, 'embed'); os.makedirs(E, exist_ok=True)
def clauses(text):
    out, a = [], 0
    for m in re.finditer(r'[.;:?!](?=\s)|$', text):
        b = m.end()
        seg = text[a:b].strip()
        if len(seg) >= 40:
            s0 = a + (len(text[a:b]) - len(text[a:b].lstrip()))
            out.append((s0, min(b, s0 + 600)))
        a = b
    return out
def build(items, name):
    meta = [(k, s, e) for k, t in items for s, e in clauses(t)]
    f = os.path.join(E, name + '.npy')
    if os.path.exists(f): return meta, np.load(f)
    txt = {k: t for k, t in items}
    model = build.model = getattr(build, 'model', None) or SentenceTransformer('sentence-transformers/LaBSE')
    X = model.encode([txt[k][s:e] for k, s, e in meta], batch_size=64, normalize_embeddings=True, show_progress_bar=False, convert_to_numpy=True)
    np.save(f, X.astype(np.float32)); return meta, X
qm, QX = build(list(Q.items()), 'query')
t1 = time.time()
sm, SX = build([(k, s['text']) for k, s in SRC.items()], 'sources')
t2 = time.time()
hits = []
for i in range(0, len(qm), 256):
    sim = QX[i:i + 256] @ SX.T
    top = np.argpartition(-sim, 5, axis=1)[:, :5]
    for r, row in enumerate(top):
        v, a, b = qm[i + r]
        for j in row:
            c = float(sim[r, j])
            if c < 0.6: continue
            k, s, e = sm[j]
            hits.append({'v': v, 's': k, 'va': [a, b], 'sa': [s, e], 'score': round(c, 4), 'lang': SRC[k]['lang']})
save('hits_E.json', {'method': 'E', 'seconds': round(time.time() - t0, 1), 'encode_query_s': round(t1 - t0, 1), 'encode_sources_s': round(t2 - t1, 1),
                     'clauses': [len(qm), len(sm)], 'hits': hits})
print('E:', len(qm), 'query clauses,', len(sm), 'source clauses,', len(hits), 'hits,', round(time.time() - t0, 1), 's')
