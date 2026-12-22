# thoess_shared.py <VOL> <out dir>: reuse rows of the six Thomasius essays (HNR07, MIT05, KIR25, REL24, HAE97, MAG01) from
# shared wording, word against word: Pufendorf's De habitu religionis (1687), Elementorum (1672) and De officio (1673), Grotius,
# De iure belli ac pacis (1646), Thomasius's Institutiones jurisprudentiae divinae (1688), the essays printed before the one
# searched, Cicero and Seneca (work/latlib/segments.json). As tools/transcription/jfd_shared.py, with the units' notes and side
# notes searched as well and German stop words added; in the German essays only Latin quotations and German reworkings of an
# earlier essay can match.
#  - Writes <out>/rows_S.json, <out>/rows_F.json and <out>/gold.json.
import sys, os, re, json, difflib, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
VOL, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
ESS = {'HAE97': ('thomasius-an-haeresis-1697', 'Thomasius, An haeresis sit crimen? (1697)', 1697),
       'MAG01': ('thomasius-de-crimine-magiae-1701', 'Thomasius, De crimine magiae (1701)', 1701),
       'MIT05': ('thomasius-mitteldingen-1705', 'Thomasius, Recht evangelischer Fürsten in Mittel-Dingen (1705)', 1705),
       'HNR07': ('thomasius-historie-naturrecht-1707', 'Thomasius, Historie des Rechts der Natur (1707)', 1707),
       'REL24': ('thomasius-religionssachen-1724', 'Thomasius, Recht eines christlichen Fürsten in Religions-Sachen (1724)', 1724),
       'KIR25': ('thomasius-kirchengehen-1725', 'Thomasius, Kirchen-Gehen (1725)', 1725)}
ED = ESS[VOL][0]
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
SEG = [s for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))) if s['src'] in ('CIC', 'SEN')]
EDS = {'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)'), 'OFF': ('pufendorf-de-officio-1673', 'Pufendorf, De officio hominis et civis (1673)'),
       'ELE': ('pufendorf-elementorum-1672', 'Pufendorf, Elementorum jurisprudentiae universalis (1672)'),
       'HAB': ('pufendorf-de-habitu-1687', 'Pufendorf, De habitu religionis christianae ad vitam civilem (1687)'),
       'THO': ('thomasius-institutiones-1688', 'Thomasius, Institutiones jurisprudentiae divinae (1688)')}
for k, (ed, work, yr) in ESS.items():
    if yr < ESS[VOL][2]: EDS[k] = (ed, work)
ED_SRC = tuple(EDS)
for src, (ed, work) in EDS.items():
    for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
        if u.get('text'): SEG.append({'src': src, 'work': work, 'locus': u['id'], 'unit': u['id'], 'url': '', 'text': u['text']})
        for k, n in enumerate(u.get('notes', [])):
            SEG.append({'src': src, 'work': work, 'locus': u['id'] + ' note', 'unit': u['id'], 'note': k, 'url': '', 'text': n['text']})
STOP = set('et in est non ad ut cum quod qui quae quam si sed de ex a ab e nec aut atque ac quid esse sit se sunt enim autem etiam per hoc '
           'id ea eius eo eam haec hic illa ille ita tam vel neque nam pro sine sub tamen quoque iam tum ne an quidem nos uos me te mihi tibi '
           'sibi suis suo sua suam is erat fuit esset omnia omnes quibus quo qua quem cuius rem re res ius iure iuris'.replace('v', 'u').split())
STOP |= set('der die das den dem des ein eine einen einem einer eines und oder aber auch nicht nur so als wie wenn daß dass da '
            'ist sind war waren seyn sein seine seiner seinen seinem sich er sie es wir ihr ich mich mir uns man zu zum zur von vom mit '
            'auf auff aus bey bei nach vor vnd an im in ob noch doch schon sehr sey welche welcher welches welchen dieser diese dieses '
            'diesem diesen jener solche solcher solchen kan kann können muß müssen will wollen soll sollen hat haben hatte wird werden '
            'worden durch gegen über unter umb um alle allen aller alles was wer wo hier dann denn weil also'.replace('v', 'u').replace('j', 'i').split())
CITE = set('d l ll c lib cap tit leg sect num n ff cod inst nou dig pr ibid'.split())   # abbreviations of legal and book citations
def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe'))
    w = ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')
    return 'cum' if w == 'quum' else w
# letters in braces were supplied: the braces are part of the word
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
def parts(u):
    out = [('t', u['text'])] if u.get('text') and u['kind'] != 'heading' else []
    return out + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', [])) if n.get('text')]
def same(uid, to): return False
def row(u, part, text, tk, a0, a1, i, b0, b1, matched):
    st = SRC[i]; s = SEG[i]; cov = matched / (a1 - a0)
    r = {'unit': u, 'part': part, 'at': [part, tk[a0][1], tk[a1 - 1][2]], 'seg': i, 'matched': matched, 'cov': round(cov, 2),
         'passage': text[tk[a0][1]:tk[a1 - 1][2]], 'source': s['text'][st[b0][1]:st[b1 - 1][2]],
         'src': s['src'], 'work': s['work'], 'locus': s['locus'], 'url': s['url']}
    if 'unit' in s: r['toUnit'] = s['unit']
    return r
MINW = int(os.environ.get('MINW', 4)); rows = []; lemma = [0]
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
# a classical source before Grotius or Pufendorf quoting it: a JBP or OFF row gives way to a Cicero or Seneca row on the same
# letters of the same part with at least 0.6 of its matched words
def over(r, q): return r['unit'] == q['unit'] and r['part'] == q['part'] and r['at'][1] < q['at'][2] and q['at'][1] < r['at'][2]
cl = collections.defaultdict(list)
for r in rows:
    if r['src'] in ('CIC', 'SEN'): cl[(r['unit'], r['part'])].append(r)
yielded = [r for r in rows if r['src'] in ED_SRC and any(over(r, q) and q['matched'] >= 0.6 * r['matched'] for q in cl[(r['unit'], r['part'])])]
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
json.dump(keep, open(os.path.join(OUT, 'rows_S.json'), 'w'), ensure_ascii=False, indent=0)
# gold set
WORKS = [('JBP', r'[ij]ur(?:e|\.)\s*bel|[IJ]\.\s*B\.|belli\s+ac\s+pac|prolegom', 'De iure belli ac pacis'), ('JBP', r'mare\s+lib', 'Mare liberum'),
         ('PUF', r'offic', 'De officio hominis et civis'), ('PUF', r'[ij]ur(?:e|\.)\s*nat|[IJ]\.\s*N\.|nat\.\s*(?:et|&)\s*gent', 'De iure naturae et gentium'),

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
NAME = re.compile(r'\b(Grot(?:ius|ii|io|ium|\.)|Cicero(?:nis|ni|nem)?|Cic\.|Tull(?:ius|ii)\b|Senec(?:a|ae|æ|am)|Sen\.)(?!\s*(?:pater|rhetor|Controv))')
def author(n): return 'JBP' if n.startswith('Grot') else 'CIC' if n[0] in 'CT' else 'SEN'
HELD = {'De iure belli ac pacis': 'JBP'}
def src_of(g): return HELD.get(g['work']) if g['src'] == 'JBP' else g['src']
def wkey(w): return re.sub(r'\s*\d+$', '', w)
def covers(g, rs):
    s = src_of(g)
    if not s: return False
    if g['src'] == 'JBP': return any(r['src'] == s for r in rs)
    return any(r['src'] == s and (not g['work'] or g['work'] in ('a speech', 'Consolationes', 'a tragedy') or wkey(r['work']) == g['work']) for r in rs)
gold = []
for u in T['units']:
    for part, text in parts(u):
        for m in NAME.finditer(text):
            au = author(m.group(1)); win = text[m.end():m.end() + 45]
            work = next((wk for a, rx, wk in WORKS if a == au and re.search(rx, win, re.I)), '')
            if au == 'JBP' and not work: work = 'De iure belli ac pacis'   # Pufendorf's Grotius is De iure belli ac pacis
            gold.append({'unit': u['id'], 'part': part, 'src': au, 'work': work, 'raw': text[m.start():m.end() + 45]})
# step F
BYW = collections.defaultdict(list)
for i, sg in enumerate(SEG):
    if sg['src'] in ED_SRC: BYW[(sg['src'], '')].append(i)
    else: BYW[(sg['src'], wkey(sg['work']))].append(i); BYW[(sg['src'], '')].append(i)
STEM = [[t[0][:5] for t in tk] for tk in SRC]
sdf = collections.Counter(g for st in STEM for g in {tuple(st[k:k + 2]) for k in range(len(st) - 1)})
U = {u['id']: u for u in T['units']}
def part_text(uid, part): return U[uid].get('text', '') if part == 't' else U[uid]['notes'][int(part[1:])]['text']
frows = []
for g in gold:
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
print('edition rows yielding to a classical row', len(yielded))
print('rows S', len(keep), dict(collections.Counter(r['src'] for r in keep)), dict(collections.Counter(r['label'] for r in keep)),
      'units', len({r['unit'] for r in keep}), '| rows F', len(frows), dict(collections.Counter(r['src'] for r in frows)))
print('gold: mentions', len(gold), dict(collections.Counter(g['src'] for g in gold)))
for a in ('JBP', 'CIC', 'SEN'):
    G = [g for g in gold if g['src'] == a]
    print(' ', a, 'works', dict(collections.Counter(g['work'] or '-' for g in G)), 'covered', sum(g['covered'] for g in G), 'of', len(G))
