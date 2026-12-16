# praedae_align.py: sentence alignment of Grotius's De jure praedae (Hamaker 1868) with the English of Prize and Booty (Liberty
# Fund 2006), one chapter at a time: Gale-Church length costs and priors as in en_align_tho.py, in a band around the diagonal
# (a chapter has up to 2,000 sentences). Used by ham68_data.py (to cut Hamaker's longest paragraphs where the English begins a
# paragraph) and by en_align_praedae.py (the English layer).
import re, math, os
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'en_align_tho.py')).read()
_ns = {'re': re, 'math': math}
exec(re.search(r"^LA_ABBR = .*?(?=^ef, tf = )", _src, re.S | re.M).group(0), _ns)
LA_ABBR, EN_ABBR, sentences, cost, tidy, PRIOR = (_ns[k] for k in ('LA_ABBR', 'EN_ABBR', 'sentences', 'cost', 'tidy', 'PRIOR'))
LA_ABBR = LA_ABBR[:-1] + r'|ff|Arist|Plut|Thom|Summ|Sylv|Silv|Covarr|Vict|Bart|Bald|Ang|Ros|Inn|Hostiens|Panorm|Plin|Liv|Tacit|Thuc|Polyb|Diod|Xen|Plat|Herod|Dion|Halic|Hom|Virg|Ovid|Hor|Lucan|Stat|Aug|Ambr|Hier|Chrys|Lact|Tert|Greg|Isid|Fest|Gell|Val|Max|Quint|Suet|Iust|Just|Jur|art|q|qu|quaest|concl|Concl|Coroll|Artic|Probl|Reg|Dem|vs|sqq|sq|pr|cf)'
def plain(html):
    t = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', html)
    t = re.sub(r'<[^>]+>', '', t)
    import html as H
    return H.unescape(t)
def align(F, E, C, band=None, hard=(), FA=None, EA=None, W=1.5):
    """Latin lengths F, English lengths E -> groups [[Latin indices], [English indices]], within a band of the diagonal.
    hard: Latin indices that must begin a group (the first sentences of units). FA, EA: anchor sets of each Latin and English
    sentence (names, numbers, Greek words); a group gains W for each anchor its two sides share."""
    n, m = len(F), len(E); INF = float('inf')
    if band is None: band = max(40, int(0.08 * max(n, m)))
    D = {(0, 0): 0.0}; B = {}
    for i in range(n + 1):
        jc = round(i * m / n) if n else 0
        for j in range(max(0, jc - band), min(m, jc + band) + 1):
            d = D.get((i, j))
            if d is None: continue
            for (p, q), pr in PRIOR.items():
                if i + p > n or j + q > m or (p > 1 and any(i < b < i + p for b in hard)): continue
                c = d - math.log(pr) + cost(sum(F[i:i + p]), sum(E[j:j + q]), C)
                if FA is not None and p and q: c -= W * len(set().union(*FA[i:i + p]) & set().union(*EA[j:j + q]))
                k = (i + p, j + q)
                if c < D.get(k, INF): D[k] = c; B[k] = (p, q)
    if (n, m) not in B and (n or m): return [[list(range(n)), list(range(m))]]
    groups = []; i, j = n, m
    while i or j:
        p, q = B[(i, j)]; groups.append([list(range(i - p, i)), list(range(j - q, j))]); i -= p; j -= q
    groups.reverse()
    k = 0
    while k + 1 < len(groups):
        g, h = groups[k], groups[k + 1]
        if ((not g[1] and not h[0]) or (not g[0] and not h[1])) and not (h[0] and h[0][0] in hard): groups[k:k + 2] = [[g[0] + h[0], g[1] + h[1]]]; k = max(0, k - 1)
        else: k += 1
    return groups
def la_sentences(t): return sentences(t, LA_ABBR)
def en_sentences(t): return sentences(t, EN_ABBR)
