# car_shared.py <out dir>: reuse rows of Carmichael's Supplementa et observationes on Pufendorf's De officio (Edinburgh 1724) from
# shared wording, Latin against Latin: Pufendorf, De officio (1673; editions/pufendorf-de-officio-1673), Grotius, De iure belli ac
# pacis (1646), Cumberland, De legibus naturae (1672), Cicero and Seneca (work/latlib/segments.json). The method, the gold set of
# mentions and step F are those of tools/transcription/cum_shared.py.
#  - Only Carmichael's own words are searched: the text of the dedication, his preface, Supplementa I-IV and the Appendix, and the
#    observations of every unit. The text of Pufendorf's preface and of Libri I-II is Pufendorf's (the collation against 1673 is
#    tools/transcription/car_collate.py).
#  - An observation opens with a lemma, the words of the section it comments on: a De officio row whose section is the unit of the
#    observation (AP = Praef of 1673) is left out.
#  - Writes <out>/rows_S.json, <out>/rows_F.json and <out>/gold.json.
#  - --src DJN (2026-12-29): Pufendorf, De iure naturae et gentium (Amsterdam 1688; editions/pufendorf-de-jure-naturae-1688)
#    alone, step S only, as tools/transcription/hei_shared.py --src DJN: the rows of the other sources are not written again
#    (their passes stand), but Cicero and Seneca stay in the segments, so that a DJN row gives way to a classical row as a JBP row
#    does. De officio is not in the segments: a passage that matches both keeps a row in each table. The lemma: a DJN row in an
#    observation whose words stand in the De officio text that Carmichael prints in the same unit (half of its word 4-grams or
#    more) is left out. Carmichael's citations of a place in De iure naturae et gentium are read as citation rows
#    (tools/transcription/car_cite.py), not by step F.
import sys, os, re, json, difflib, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
SRCS = sys.argv[sys.argv.index('--src') + 1].split(',') if '--src' in sys.argv else ['CIC', 'SEN', 'JBP', 'OFF', 'CUM']
DJN = SRCS == ['DJN']
ED = 'carmichael-supplementa-1724'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
SEG = [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in ('CIC', 'SEN')]
EDS = {'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)'), 'OFF': ('pufendorf-de-officio-1673', 'Pufendorf, De officio hominis et civis (1673)'),
       'CUM': ('cumberland-de-legibus-1672', 'Cumberland, De legibus naturae (1672)'),
       'DJN': ('pufendorf-de-jure-naturae-1688', 'Pufendorf, De iure naturae et gentium (1688)')}
EDS = {k: v for k, v in EDS.items() if k in SRCS}
for src, (ed, work) in EDS.items():
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
        if u.get('text'): SEG.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
        for k, n in enumerate(u.get('notes', [])):
            SEG.append({'src': src, 'work': work, 'locus': u['id'] + ' note', 'unit': u['id'], 'note': k, 'url': '', 'text': n['text']})
STOP = set('et in est non ad ut cum quod qui quae quam si sed de ex a ab e nec aut atque ac quid esse sit se sunt enim autem etiam per hoc '
           'id ea eius eo eam haec hic illa ille ita tam vel neque nam pro sine sub tamen quoque iam tum ne an quidem nos uos me te mihi tibi '
           'sibi suis suo sua suam is erat fuit esset omnia omnes quibus quo qua quem cuius rem re res ius iure iuris'.replace('v', 'u').split())
CITE = set('d l ll c lib cap tit leg sect num n ff cod inst nou dig pr ibid'.split())   # abbreviations of legal and book citations
def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe'))
    w = ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')
    return 'cum' if w == 'quum' else w
# letters in braces were supplied from the Basel reprint: the braces are part of the word
def toks(s): return [(fold(m.group(0).replace('{', '').replace('}', '')), m.start(), m.end()) for m in re.finditer(r'[{}]*[A-Za-zÀ-ÿſæœÆŒ][A-Za-zÀ-ÿſæœÆŒ{}]*', s)]
SRC = [toks(s['text']) for s in SEG]
df = collections.defaultdict(set)
for i, tk in enumerate(SRC):
    w = [t[0] for t in tk]
    for k in range(len(w) - 3): df[(w[k], w[k + 1], w[k + 2], w[k + 3])].add(i)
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
OWN = ('Ded', 'Praef', 'S1', 'S2', 'S3', 'S4', 'App')
def parts(u): return ([('t', u.get('text', ''))] if u['div'] in OWN else []) + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]
def same(uid, to): return to == ('Praef' if uid.startswith('AP.') else uid)
def row(u, part, text, tk, a0, a1, i, b0, b1, matched):
    st = SRC[i]; s = SEG[i]; cov = matched / (a1 - a0)
    r = {'unit': u, 'part': part, 'at': [part, tk[a0][1], tk[a1 - 1][2]], 'seg': i, 'matched': matched, 'cov': round(cov, 2),
         'passage': text[tk[a0][1]:tk[a1 - 1][2]], 'source': s['text'][st[b0][1]:st[b1 - 1][2]],
         'src': s['src'], 'work': s['work'], 'locus': s['locus'], 'url': s['url']}
    if 'unit' in s: r['toUnit'] = s['unit']
    return r
MINW = int(os.environ.get('MINW', 4)); rows = []; lemma = [0]
def printed(u):   # the word 4-grams of the De officio text Carmichael prints in the unit (Pufendorf's preface, Libri I-II)
    if u['div'] in OWN: return set()
    w = [t[0] for t in toks(u.get('text', ''))]; return {tuple(w[k:k + 4]) for k in range(len(w) - 3)}
for u in T['units']:
    pg = printed(u) if DJN else set()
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
                if SEG[i]['src'] == 'OFF' and same(u['id'], SEG[i]['unit']): lemma[0] += 1; continue
                if SEG[i]['src'] == 'DJN' and part != 't' and a1 - a0 >= 4 and \
                        sum(tuple(w[k:k + 4]) in pg for k in range(a0, a1 - 3)) >= 0.5 * (a1 - a0 - 3): lemma[0] += 1; continue
                rows.append(row(u['id'], part, text, tk, a0, a1, i, b0, b1, matched))
# a classical source before Grotius or Pufendorf quoting it: a JBP or OFF row gives way to a Cicero or Seneca row on the same
# letters of the same part with at least 0.6 of its matched words
def over(r, q): return r['unit'] == q['unit'] and r['part'] == q['part'] and r['at'][1] < q['at'][2] and q['at'][1] < r['at'][2]
cl = collections.defaultdict(list)
for r in rows:
    if r['src'] in ('CIC', 'SEN'): cl[(r['unit'], r['part'])].append(r)
yielded = [r for r in rows if r['src'] in ('JBP', 'OFF', 'CUM', 'DJN') and any(over(r, q) and q['matched'] >= 0.6 * r['matched'] for q in cl[(r['unit'], r['part'])])]
rows = [r for r in rows if r not in yielded]
rows.sort(key=lambda r: (-r['matched'], -r['cov']))
keep = []; taken = collections.defaultdict(list)
for r in rows:
    k = (r['unit'], r['part']); a, b = r['at'][1], r['at'][2]
    if any(a < y and x < b for x, y in taken[k]): continue
    taken[k].append((a, b)); keep.append(r)
order = {u['id']: i for i, u in enumerate(T['units'])}
keep.sort(key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][1]))
def label(c): return 'verbatim' if c >= 0.8 else 'close paraphrase' if c >= 0.6 else 'loose paraphrase'
for r in keep: r['label'] = label(r['cov']); r['confidence'] = round(min(0.95, 0.45 + r['cov'] / 2), 2)
keep = [r for r in keep if r['src'] in SRCS]
json.dump(keep, open(os.path.join(OUT, 'rows_S.json'), 'w'), ensure_ascii=False, indent=0)
# gold set
WORKS = [('JBP', r'[ij]ur(?:e|\.)\s*bel|[IJ]\.\s*B\.|belli\s+ac\s+pac|prolegom', 'De iure belli ac pacis'), ('JBP', r'mare\s+lib', 'Mare liberum'),
         ('PUF', r'offic', 'De officio hominis et civis'), ('PUF', r'[ij]ur(?:e|\.)\s*nat|[IJ]\.\s*N\.|nat\.\s*(?:et|&)\s*gent', 'De iure naturae et gentium'),
         ('PUF', r'elem', 'Elementa iurisprudentiae universalis'), ('CUM', r'', 'De legibus naturae'),
         ('CIC', r'off(?:ic|\.)', 'De officiis'), ('CIC', r'legib|de leg\.?\b', 'De legibus'), ('CIC', r'rep(?:ub|\.)', 'De re publica'),
         ('CIC', r'finib|de fin\.', 'De finibus'), ('CIC', r'nat(?:ura|\.) deor', 'De natura deorum'), ('CIC', r'tusc', 'Tusculanae disputationes'),
         ('CIC', r'phil(?:ipp|\.)', 'Philippicae'), ('CIC', r'verr', 'In Verrem'), ('CIC', r'attic', 'Epistulae ad Atticum'),
         ('CIC', r'famil|epist', 'Epistulae ad familiares'), ('CIC', r'invent', 'De inventione'), ('CIC', r'oratore|de orat\.', 'De oratore'),
         ('CIC', r'amicit', 'De amicitia'), ('CIC', r'senect', 'De senectute'), ('CIC', r'divinat', 'De divinatione'), ('CIC', r'topic', 'Topica'),
         ('CIC', r'acad', 'Academica'), ('CIC', r'\bpro\s+\w+|\bin\s+(?:pison|catil|vatin|rull)', 'a speech'),
         ('SEN', r'benef', 'De beneficiis'), ('SEN', r'clem', 'De clementia'), ('SEN', r'\bira\b|de ira', 'De ira'), ('SEN', r'epist', 'Epistulae morales'),
         ('SEN', r'quaest|natural', 'Naturales quaestiones'), ('SEN', r'provid', 'De providentia'), ('SEN', r'tranq', 'De tranquillitate animi'),
         ('SEN', r'vita beata|beata vita', 'De vita beata'), ('SEN', r'brevit', 'De brevitate vitae'), ('SEN', r'consol|helv|marc|polyb', 'Consolationes'),
         ('SEN', r'constant', 'De constantia sapientis'), ('SEN', r'otio', 'De otio'), ('SEN', r'thyest|troad|herc|medea|oedip|phoen|agam|octav|hippol|phaedr', 'a tragedy')]
NAME = re.compile(r'\b(Grot(?:ius|ii|io|ium|\.)|Pu(?:f|ff)endorf\w*\.?|Pu(?:f|ff)(?:end)?\.|Cumberl\w*\.?|Cicero(?:nis|ni|nem)?|Cic\.|Tull(?:ius|ii)\b|Senec(?:a|ae|æ|am)|Sen\.)(?!\s*(?:pater|rhetor|Controv))')
def author(n): return 'JBP' if n.startswith('Grot') else 'PUF' if n.startswith('Pu') else 'CUM' if n.startswith('Cumb') else 'CIC' if n[0] in 'CT' else 'SEN'
HELD = {'De iure belli ac pacis': 'JBP', 'De officio hominis et civis': 'OFF', 'De legibus naturae': 'CUM', 'De iure naturae et gentium': 'DJN'}
HELD = {k: v for k, v in HELD.items() if v in SRCS}
def src_of(g): return HELD.get(g['work']) if g['src'] in ('JBP', 'PUF', 'CUM') else g['src']
def wkey(w): return re.sub(r'\s*\d+$', '', w)
def covers(g, rs):
    s = src_of(g)
    if not s: return False
    if g['src'] in ('JBP', 'PUF', 'CUM'): return any(r['src'] == s for r in rs)
    return any(r['src'] == s and (not g['work'] or g['work'] in ('a speech', 'Consolationes', 'a tragedy') or wkey(r['work']) == g['work']) for r in rs)
gold = []
for u in T['units']:
    for part, text in parts(u):
        for m in NAME.finditer(text):
            au = author(m.group(1)); win = text[m.end():m.end() + 45]
            work = next((wk for a, rx, wk in WORKS if a == au and re.search(rx, win, re.I)), '')
            if au == 'JBP' and not work: work = 'De iure belli ac pacis'   # Carmichael's Grotius is De iure belli ac pacis
            gold.append({'unit': u['id'], 'part': part, 'src': au, 'work': work, 'raw': text[m.start():m.end() + 45]})
# step F
BYW = collections.defaultdict(list)
for i, sg in enumerate(SEG):
    if sg['src'] in ('JBP', 'OFF', 'CUM'): BYW[(sg['src'], '')].append(i)
    else: BYW[(sg['src'], wkey(sg['work']))].append(i); BYW[(sg['src'], '')].append(i)
STEM = [[t[0][:5] for t in tk] for tk in SRC]
sdf = collections.Counter(g for st in STEM for g in {tuple(st[k:k + 2]) for k in range(len(st) - 1)})
U = {u['id']: u for u in T['units']}
def part_text(uid, part): return U[uid].get('text', '') if part == 't' else U[uid]['notes'][int(part[1:])]['text']
frows = []
for g in ([] if DJN else gold):
    s = src_of(g); rs = [r for r in keep if r['unit'] == g['unit']]
    if not s or covers(g, rs): continue
    text = part_text(g['unit'], g['part']); at = text.find(g['raw'][:30])
    tk = [t for t in toks(text) if at <= t[1] < at + 400]
    if len(tk) < 5: continue
    a = [t[0][:5] for t in tk]; best = None
    specific = g['work'] and g['work'] not in ('a speech', 'Consolationes', 'a tragedy') and s in ('CIC', 'SEN')
    pool = BYW.get((s, g['work']), []) if specific else BYW[(s, '')]
    pairs = {tuple(a[k:k + 2]) for k in range(len(a) - 1) if a[k] not in STOP or a[k + 1] not in STOP}
    for i in pool:
        st = STEM[i]
        if not pairs & {tuple(st[k:k + 2]) for k in range(len(st) - 1)}: continue
        for a0, a1, b0, b1, bl in stretches(a, st):
            content = sum(1 for m in bl for x in range(m.a, m.a + m.size) if a[x] not in STOP)
            rare = sum(1 for m in bl for x in range(m.a, m.a + m.size - 1) if sdf[(a[x], a[x + 1])] <= 20)
            if SEG[i]['src'] == 'OFF' and same(g['unit'], SEG[i]['unit']): continue
            if content >= 3 and rare >= 1 and (not best or content > best[0]): best = (content, i, a0, a1, b0, b1, sum(m.size for m in bl))
    if best:
        content, i, a0, a1, b0, b1, matched = best
        x, y = tk[a0][1], tk[a1 - 1][2]
        if any(r['unit'] == g['unit'] and r['part'] == g['part'] and r['at'][1] < y and x < r['at'][2] for r in keep + frows): continue
        r = row(g['unit'], g['part'], text, tk, a0, a1, i, b0, b1, matched)
        r.update(label=label(r['cov']), confidence=0.4, step='F', mention=g['raw']); frows.append(r)
json.dump(frows, open(os.path.join(OUT, 'rows_F.json'), 'w'), ensure_ascii=False, indent=0)
for g in gold: g['covered'] = covers(g, [r for r in keep if r['unit'] == g['unit']])
json.dump(gold, open(os.path.join(OUT, 'gold.json'), 'w'), ensure_ascii=False, indent=0)
print('%s rows on the lemma left out' % ('De iure naturae' if DJN else 'De officio'), lemma[0]); print('JBP/OFF/CUM/DJN rows yielding to a classical row', len(yielded))
print('rows S', len(keep), dict(collections.Counter(r['src'] for r in keep)), dict(collections.Counter(r['label'] for r in keep)),
      'units', len({r['unit'] for r in keep}), '| rows F', len(frows), dict(collections.Counter(r['src'] for r in frows)))
print('gold: mentions', len(gold), dict(collections.Counter(g['src'] for g in gold)))
for a in ('JBP', 'PUF', 'CUM', 'CIC', 'SEN'):
    G = [g for g in gold if g['src'] == a]
    print(' ', a, 'works', dict(collections.Counter(g['work'] or '-' for g in G)), 'covered', sum(g['covered'] for g in G), 'of', len(G))
