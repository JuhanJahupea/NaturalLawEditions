# djn_shared.py <out dir>: reuse candidates of Pufendorf's De jure naturae et gentium (Amsterdam 1688) from shared wording, Latin against
# Latin, as tools/transcription/jfd_shared.py and suarez_shared.py: rare word 4-grams (at most 3 segments of all the sources share them),
# then word alignment (difflib), runs of four matched words or more with three content words. Sources: Grotius, De iure belli ac pacis
# (1646), Cumberland, De legibus naturae (1672), Pufendorf's own Elementorum (1672) (editions of the collection), Justinian's Digest, Code
# and Institutes (work/latlib/justinian.json), Cicero and Seneca (work/latlib/segments.json) and Aquinas's Summa theologiae
# (work/latlib/aquinas.json). The collection holds no Latin Hobbes (De cive, Leviathan): only Humane Nature in English.
# The side titles (the chapter summaries) and the headings are not searched; the Index capitum neither.
#  - Writes <out>/rows_S.json (one row per run, the longest first, no two rows on the same letters of a unit) and <out>/gold.json
#    (the mentions of Grotius, Cumberland, Cicero, Seneca and the Digest in the text, with the S rows that cover them).
import sys, os, re, json, difflib, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ED = 'pufendorf-de-jure-naturae-1688'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
SEG = [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in ('CIC', 'SEN')]
SEG += json.load(open(os.path.join(WORK, 'latlib', 'justinian.json')))
SEG += json.load(open(os.path.join(WORK, 'latlib', 'aquinas.json')))
EDS = {'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)'),
       'CUM': ('cumberland-de-legibus-1672', 'Cumberland, De legibus naturae (1672)'),
       'ELE': ('pufendorf-elementorum-1672', 'Pufendorf, Elementorum jurisprudentiae universalis (1672)')}
ED_SRC = tuple(EDS)
for src, (ed, work) in EDS.items():
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
        if u.get('text') and u['kind'] != 'heading': SEG.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
        for k, n in enumerate(u.get('notes', [])):
            SEG.append({'src': src, 'work': work, 'locus': u['id'] + ' note', 'unit': u['id'], 'note': k, 'url': '', 'text': n['text']})
STOP = set('et in est non ad ut cum quod qui quae quam si sed de ex a ab e nec aut atque ac quid esse sit se sunt enim autem etiam per hoc '
           'id ea eius eo eam haec hic illa ille ita tam vel neque nam pro sine sub tamen quoque iam tum ne an quidem nos uos me te mihi tibi '
           'sibi suis suo sua suam is erat fuit esset omnia omnes quibus quo qua quem cuius rem re res ius iure iuris'.replace('v', 'u').split())
CITE = set('d l ll c lib cap tit leg sect num n ff cod inst nou dig pr ibid add uid conf'.split())   # abbreviations of legal and book citations
def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('ę', 'ae'))
    w = ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')
    return 'cum' if w == 'quum' else w
def toks(s): return [(fold(m.group(0)), m.start(), m.end()) for m in re.finditer(r'[A-Za-zÀ-ÿſæœÆŒęĘ]+', s)]
SRC = [toks(s['text']) for s in SEG]
df = collections.defaultdict(set)
for i, tk in enumerate(SRC):
    w = [t[0] for t in tk]
    for k in range(len(w) - 3):
        g = (w[k], w[k + 1], w[k + 2], w[k + 3]); s = df[g]
        if len(s) <= 3: s.add(i)
RARE = {g: s for g, s in df.items() if len(s) <= 3}
del df
def stretches(a, b):
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    bl = [m for m in sm.get_matching_blocks() if m.size >= 2]; out = []; cur = None
    for m in bl:
        if cur and m.a - cur[1] <= 4 and m.b - cur[3] <= 4 and m.a >= cur[1] and m.b >= cur[3]:
            cur = [cur[0], m.a + m.size, cur[2], m.b + m.size, cur[4] + [m]]
        else:
            if cur: out.append(cur)
            cur = [m.a, m.a + m.size, m.b, m.b + m.size, [m]]
    if cur: out.append(cur)
    return out
def parts(u): return [('t', u['text'])] if u.get('text') and u['kind'] not in ('heading', 'contents', 'title') else []
def row(u, part, text, tk, a0, a1, i, b0, b1, matched):
    st = SRC[i]; s = SEG[i]; cov = matched / (a1 - a0)
    r = {'unit': u, 'part': part, 'at': [part, tk[a0][1], tk[a1 - 1][2]], 'seg': i, 'matched': matched, 'cov': round(cov, 2),
         'passage': text[tk[a0][1]:tk[a1 - 1][2]], 'source': s['text'][st[b0][1]:st[b1 - 1][2]],
         'src': s['src'], 'work': s['work'], 'locus': s['locus'], 'url': s.get('url', '')}
    if 'unit' in s: r['toUnit'] = s['unit']
    return r
MINW = int(os.environ.get('MINW', 4)); rows = []
for u in T['units']:
    for part, text in parts(u):
        tk = toks(text); w = [t[0] for t in tk]
        cand = collections.Counter()
        for k in range(len(w) - 3):
            for i in RARE.get((w[k], w[k + 1], w[k + 2], w[k + 3]), ()): cand[i] += 1
        for i in cand:
            sw = [t[0] for t in SRC[i]]
            for a0, a1, b0, b1, bl in stretches(w, sw):
                matched = sum(m.size for m in bl)
                content = sum(1 for m in bl for x in range(m.a, m.a + m.size) if w[x] not in STOP and w[x] not in CITE)
                grams = {tuple(w[k:k + 4]) for k in range(a0, a1 - 3)}
                if matched < MINW or content < 3 or not any(g in RARE and i in RARE[g] for g in grams): continue
                rows.append(row(u['id'], part, text, tk, a0, a1, i, b0, b1, matched))
# a classical or legal source before Grotius quoting it: a JBP, CUM or ELE row gives way to a classical row on the same letters with at
# least 0.6 of its matched words
CLASSIC = ('CIC', 'SEN', 'DIG', 'COD', 'INST', 'STH')
def over(r, q): return r['unit'] == q['unit'] and r['part'] == q['part'] and r['at'][1] < q['at'][2] and q['at'][1] < r['at'][2]
cl = collections.defaultdict(list)
for r in rows:
    if r['src'] in CLASSIC: cl[(r['unit'], r['part'])].append(r)
yielded = [r for r in rows if r['src'] in ED_SRC and any(over(r, q) and q['matched'] >= 0.6 * r['matched'] for q in cl[(r['unit'], r['part'])])]
rows = [r for r in rows if r not in yielded]
rows.sort(key=lambda r: (-r['matched'], -r['cov']))
keep = []; taken = collections.defaultdict(list)
for r in rows:
    k = (r['unit'], r['part']); a, b = r['at'][1], r['at'][2]
    if any(a < y and x < b for x, y in taken[k]): continue
    taken[k].append((a, b)); keep.append(r)
order = {u['id']: i for i, u in enumerate(T['units'])}
keep.sort(key=lambda r: (order[r['unit']], r['part'], r['at'][1]))
def label(c): return 'verbatim' if c >= 0.8 else 'close paraphrase' if c >= 0.6 else 'loose paraphrase'
for r in keep: r['label'] = label(r['cov'])
json.dump(keep, open(os.path.join(OUT, 'rows_S.json'), 'w'), ensure_ascii=False, indent=0)
# gold: mentions of the sources by name
NAME = re.compile(r'\b(Grot(?:ius|ii|io|ium|\.)|Cumberland\w*|Cicero(?:nis|ni|nem)?|Cic\.|Tull(?:ius|ii)\b|Senec(?:a|ae|æ|am)|Sen\.|D\.\s*(?:de|ad)\b|ff\.)')
def author(n):
    return 'JBP' if n.startswith('Grot') else 'CUM' if n.startswith('Cumb') else 'CIC' if n[0] in 'CT' else 'SEN' if n.startswith('Sen') else 'DIG'
gold = []
for u in T['units']:
    for part, text in parts(u):
        for m in NAME.finditer(text):
            gold.append({'unit': u['id'], 'part': part, 'src': author(m.group(1)), 'raw': text[max(0, m.start() - 40):m.end() + 45]})
for g in gold: g['covered'] = any(r['unit'] == g['unit'] and r['src'] == g['src'] for r in keep)
json.dump(gold, open(os.path.join(OUT, 'gold.json'), 'w'), ensure_ascii=False, indent=0)
print('edition rows yielding to a classical row', len(yielded))
print('rows S', len(keep), dict(collections.Counter(r['src'] for r in keep)), dict(collections.Counter(r['label'] for r in keep)), 'units', len({r['unit'] for r in keep}))
print('matched words', dict(collections.Counter(min(r['matched'], 12) for r in keep)))
print('gold: mentions', len(gold), {a: '%d/%d covered' % (sum(g['covered'] for g in gold if g['src'] == a), sum(1 for g in gold if g['src'] == a)) for a in ('JBP', 'CUM', 'CIC', 'SEN', 'DIG')})
