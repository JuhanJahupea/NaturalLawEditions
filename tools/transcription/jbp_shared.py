# jbp_shared.py <out dir>: reuse rows of Grotius, De iure belli ac pacis (1646) from shared wording with Cicero and Seneca
# (work/latlib/segments.json, tools/transcription/latin_sources.py), Latin against Latin.
#  - Words folded: case, accents, long s, æ/œ, j/i, v/u, "quum" as "cum". Each part of a unit (its text, each annotation and
#    marginal citation) against the source segments that share a rare word 4-gram with it (a 4-gram in at most three segments).
#    The two word lists are aligned (difflib); matching runs of two words or more, with gaps of at most four words on both sides,
#    make a stretch; a stretch of four matched words or more, three of them outside the stop list, holding a rare 4-gram, is a row.
#    Coverage = matched words / the stretch's words on Grotius's side. Label: verbatim (0.8 or more), close paraphrase (0.6) or
#    loose paraphrase. Confidence 0.45 + coverage / 2. Of rows on overlapping letters of the same part, the one with the most
#    matched words stays.
#  - Gold set: Grotius's references to a work of Cicero or Seneca by name ("Cicero de Officiis primo", "Seneca IV de Beneficiis"),
#    in the text, the annotations and the marginal citations, with whether a row of the same unit covers the work.
#  - Step F: near each mention the rows do not cover (400 characters from the name), words cut to their first five letters against
#    the segments of the named work (of the author, if no work is named); the stretch with the most words outside the stop list
#    (three or more, one word pair in at most twenty segments) is a candidate row, for the second reader.
#  - Writes <out>/rows_S.json, <out>/rows_F.json and <out>/gold.json.
import sys, os, re, json, difflib, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ED = 'grotius-de-jure-belli-1646'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
SEG = json.load(open(os.path.join(WORK, 'latlib', 'segments.json')))
STOP = set('et in est non ad ut cum quod qui quae quam si sed de ex a ab e nec aut atque ac quid esse sit se sunt enim autem etiam per hoc '
           'id ea eius eo eam haec hic illa ille ita tam vel neque nam pro sine sub tamen quoque iam tum ne an quidem nos uos me te mihi tibi '
           'sibi suis suo sua suam is erat fuit esset omnia omnes quibus quo qua quem cuius rem re res'.replace('v', 'u').split())
def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe'))
    w = ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')
    return 'cum' if w == 'quum' else w
def toks(s): return [(fold(m.group(0)), m.start(), m.end()) for m in re.finditer(r'[A-Za-zÀ-ÿſæœÆŒ]+', s)]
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
MINW = int(os.environ.get("MINW", 4)); rows = []
for u in T['units']:
    parts = [('t', u.get('text', ''))] + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]
    for part, text in parts:
        tk = toks(text); w = [t[0] for t in tk]
        cand = collections.Counter()
        for k in range(len(w) - 3):
            for i in RARE.get((w[k], w[k + 1], w[k + 2], w[k + 3]), ()): cand[i] += 1
        for i in cand:
            sw = [t[0] for t in SRC[i]]
            for a0, a1, b0, b1, bl in stretches(w, sw):
                matched = sum(m.size for m in bl)
                content = sum(1 for m in bl for x in range(m.a, m.a + m.size) if w[x] not in STOP)
                grams = {tuple(w[k:k + 4]) for k in range(a0, a1 - 3)}
                if matched < MINW or content < 3 or not any(g in RARE and i in RARE[g] for g in grams): continue
                cov = matched / (a1 - a0)
                st = SRC[i]; s = SEG[i]
                rows.append({'unit': u['id'], 'part': part, 'at': [part, tk[a0][1], tk[a1 - 1][2]], 'seg': i, 'matched': matched, 'cov': round(cov, 2),
                             'passage': text[tk[a0][1]:tk[a1 - 1][2]], 'source': s['text'][st[b0][1]:st[b1 - 1][2]],
                             'src': s['src'], 'work': s['work'], 'locus': s['locus'], 'url': s['url']})
# of rows on overlapping letters of one part, the one with the most matched words
rows.sort(key=lambda r: (-r['matched'], -r['cov']))
keep = []; taken = collections.defaultdict(list)
for r in rows:
    k = (r['unit'], r['part']); a, b = r['at'][1], r['at'][2]
    if any(a < y and x < b for x, y in taken[k]): continue
    taken[k].append((a, b)); keep.append(r)
order = {u['id']: i for i, u in enumerate(T['units'])}
keep.sort(key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][1]))
for r in keep:
    c = r['cov']; r['label'] = 'verbatim' if c >= 0.8 else 'close paraphrase' if c >= 0.6 else 'loose paraphrase'
    r['confidence'] = round(min(0.95, 0.45 + c / 2), 2)
json.dump(keep, open(os.path.join(OUT, 'rows_S.json'), 'w'), ensure_ascii=False, indent=0)
# gold set
WORKS = [('CIC', r'off(?:ic|\.)', 'De officiis'), ('CIC', r'legib|de leg\.?\b', 'De legibus'), ('CIC', r'rep(?:ub|\.)', 'De re publica'),
         ('CIC', r'finib|de fin\.', 'De finibus'), ('CIC', r'nat(?:ura|\.) deor', 'De natura deorum'), ('CIC', r'tusc', 'Tusculanae disputationes'),
         ('CIC', r'phil(?:ipp|\.)', 'Philippicae'), ('CIC', r'verr', 'In Verrem'), ('CIC', r'milon', 'Pro Milone'), ('CIC', r'attic', 'Epistulae ad Atticum'),
         ('CIC', r'famil|epist', 'Epistulae ad familiares'), ('CIC', r'invent', 'De inventione'), ('CIC', r'oratore|de orat\.', 'De oratore'),
         ('CIC', r'amicit', 'De amicitia'), ('CIC', r'senect', 'De senectute'), ('CIC', r'divinat', 'De divinatione'), ('CIC', r'topic', 'Topica'),
         ('CIC', r'acad', 'Academica'), ('CIC', r'\bpro\s+\w+|\bin\s+(?:pison|catil|vatin|rull)|contra rull', 'a speech'),
         ('SEN', r'benef', 'De beneficiis'), ('SEN', r'clem', 'De clementia'), ('SEN', r'\bira\b|de ira', 'De ira'), ('SEN', r'epist', 'Epistulae morales'),
         ('SEN', r'thyest', 'Thyestes'), ('SEN', r'troad', 'Troades'), ('SEN', r'herc', 'Hercules'), ('SEN', r'medea', 'Medea'), ('SEN', r'oedip', 'Oedipus'),
         ('SEN', r'phoen', 'Phoenissae'), ('SEN', r'agam', 'Agamemnon'), ('SEN', r'octav', 'Octavia'), ('SEN', r'hippol|phaedr', 'Phaedra'),
         ('SEN', r'quaest|natural', 'Naturales quaestiones'), ('SEN', r'provid', 'De providentia'), ('SEN', r'tranq', 'De tranquillitate animi'),
         ('SEN', r'vita beata|beata vita', 'De vita beata'), ('SEN', r'brevit', 'De brevitate vitae'), ('SEN', r'consol|helv|marc|polyb', 'Consolationes'),
         ('SEN', r'constant', 'De constantia sapientis'), ('SEN', r'otio', 'De otio')]
NAME = re.compile(r'\b(Cicero(?:nis|ni|nem)?|Cic\.|Tull(?:ius|ii|io)|Senec(?:a|æ|am)|Sen\.)(?!\s*(?:pater|rhetor|Controv))')
gold = []
for u in T['units']:
    parts = [('t', u.get('text', ''))] + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]
    for part, text in parts:
        for m in NAME.finditer(text):
            au = 'CIC' if m.group(1)[0] in 'CT' else 'SEN'
            win = text[m.end():m.end() + 45]
            for a, rx, work in WORKS:
                if a == au and re.search(rx, win, re.I):
                    gold.append({'unit': u['id'], 'part': part, 'src': au, 'work': work, 'raw': text[m.start():m.end() + 45]}); break
            else:
                gold.append({'unit': u['id'], 'part': part, 'src': au, 'work': '', 'raw': text[m.start():m.end() + 45]})
def wkey(w): return re.sub(r'\s*\d+$', '', w)
# step F: near each mention not covered, word stems (first five letters) against the author's segments (the named work's, if any)
BYW = collections.defaultdict(list)
for i, sg in enumerate(SEG): BYW[(sg['src'], wkey(sg['work']))].append(i); BYW[(sg['src'], '')].append(i)
STEM = [[t[0][:5] for t in tk] for tk in SRC]
sdf = collections.Counter(g for st in STEM for g in {tuple(st[k:k + 2]) for k in range(len(st) - 1)})
U = {u['id']: u for u in T['units']}
def part_text(uid, part): return U[uid].get('text', '') if part == 't' else U[uid]['notes'][int(part[1:])]['text']
frows = []
for g in gold:
    rs = [r for r in keep if r['unit'] == g['unit'] and r['src'] == g['src']]
    if any(not g['work'] or g['work'] in ('a speech', 'Consolationes', 'Hercules') or wkey(r['work']) == g['work'] for r in rs): continue
    text = part_text(g['unit'], g['part']); at = text.find(g['raw'][:30])
    tk = [t for t in toks(text) if at <= t[1] < at + 400]
    if len(tk) < 5: continue
    a = [t[0][:5] for t in tk]; best = None
    pool = BYW.get((g['src'], g['work']), []) if g['work'] and g['work'] not in ('a speech', 'Consolationes', 'Hercules') else BYW[(g['src'], '')]
    pairs = {tuple(a[k:k + 2]) for k in range(len(a) - 1) if a[k] not in STOP or a[k + 1] not in STOP}
    for i in pool:
        st = STEM[i]
        if not pairs & {tuple(st[k:k + 2]) for k in range(len(st) - 1)}: continue
        for a0, a1, b0, b1, bl in stretches(a, st):
            content = sum(1 for m in bl for x in range(m.a, m.a + m.size) if a[x] not in STOP)
            rare = sum(1 for m in bl for x in range(m.a, m.a + m.size - 1) if sdf[(a[x], a[x + 1])] <= 20)
            if content >= 3 and rare >= 1 and (not best or content > best[0]): best = (content, i, a0, a1, b0, b1, sum(m.size for m in bl))
    if best:
        content, i, a0, a1, b0, b1, matched = best; st = SRC[i]; sg = SEG[i]
        x, y = tk[a0][1], tk[a1 - 1][2]
        if any(r['unit'] == g['unit'] and r['part'] == g['part'] and r['at'][1] < y and x < r['at'][2] for r in keep + frows): continue
        frows.append({'unit': g['unit'], 'part': g['part'], 'at': [g['part'], tk[a0][1], tk[a1 - 1][2]], 'seg': i, 'matched': matched,
                      'cov': round(matched / (a1 - a0), 2), 'passage': text[tk[a0][1]:tk[a1 - 1][2]], 'source': sg['text'][st[b0][1]:st[b1 - 1][2]],
                      'src': sg['src'], 'work': sg['work'], 'locus': sg['locus'], 'url': sg['url'],
                      'label': 'verbatim' if matched / (a1 - a0) >= 0.8 else 'close paraphrase' if matched / (a1 - a0) >= 0.6 else 'loose paraphrase', 'confidence': 0.4,
                      'step': 'F', 'mention': g['raw']})
json.dump(frows, open(os.path.join(OUT, 'rows_F.json'), 'w'), ensure_ascii=False, indent=0)
print('step F rows', len(frows))
for g in gold:
    rs = [r for r in keep if r['unit'] == g['unit'] and r['src'] == g['src']]
    g['covered'] = any(not g['work'] or g['work'] in ('a speech', 'Consolationes', 'Hercules') or wkey(r['work']) == g['work'] for r in rs)
json.dump(gold, open(os.path.join(OUT, 'gold.json'), 'w'), ensure_ascii=False, indent=0)
print('rows', len(keep), dict(collections.Counter(r['src'] for r in keep)), dict(collections.Counter(r['label'] for r in keep)),
      'units', len({r['unit'] for r in keep}))
named = [g for g in gold if g['work']]
print('gold: mentions', len(gold), 'naming a work', len(named), 'covered', sum(g['covered'] for g in named), '| no work named, covered',
      sum(g['covered'] for g in gold if not g['work']), 'of', sum(1 for g in gold if not g['work']))
