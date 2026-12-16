# m_tfidf.py: method T, bag of words. TF-IDF (folded words of 4+ letters, sublinear tf) over the French source segments and
# the query §§; for each §, the source segments with cosine >= 0.2, at most five. The hit is the whole §: no passage.
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, save, fold
from sklearn.feature_extraction.text import TfidfVectorizer
t0 = time.time()
Q, SRC = load('query.json'), load('sources.json')
FR = [k for k, s in SRC.items() if s['lang'] == 'fr']
vec = TfidfVectorizer(token_pattern=r'\b[a-z]{4,}\b', sublinear_tf=True, max_df=0.3, min_df=1)
X = vec.fit_transform([fold(SRC[k]['text'])[0] for k in FR] + [fold(t)[0] for t in Q.values()])
S, V = X[:len(FR)], X[len(FR):]
sim = (V @ S.T).toarray()
hits = []
for i, v in enumerate(Q):
    for j in sim[i].argsort()[::-1][:5]:
        if sim[i, j] < 0.2: break
        hits.append({'v': v, 's': FR[j], 'va': [0, len(Q[v])], 'score': round(float(sim[i, j]), 3)})
save('hits_T.json', {'method': 'T', 'seconds': round(time.time() - t0, 1), 'hits': hits})
print('T:', len(hits), 'hits,', round(time.time() - t0, 1), 's')
