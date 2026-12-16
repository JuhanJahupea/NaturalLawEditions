# sys_shared.py <out dir>: reuse rows of Hutcheson's A System of Moral Philosophy (1755) from shared wording: English against his
# Inquiry (1726) and Essay on the Passions (1730), Latin against Cicero, Seneca, Carmichael's own words, De officio 1673, Grotius 1646
# and Cumberland 1672 (tools/transcription/sys_sources.py). The method of tools/transcription/hut_shared.py: rare word 4-grams
# (in at most 3 segments), then word alignment. The 1726 and 1730 OCR reads long s as f or ſ: s, ſ and f are one letter on both sides.
#  - Writes <out>/rows_S.json, <out>/rows_F.json (near Hutcheson's mentions of Cicero, Seneca, Grotius, Pufendorf, Cumberland,
#    the Inquiry and the Essay, the named work's segments) and <out>/gold.json (the mentions).
import sys, os, re, json, difflib, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from sys_sources import segments
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ED = 'hutcheson-system-1755'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
SEG = segments()
STOP = set('the and of to in a that is as be it by for or not are which this with their our his from have they all any we its but so these those '
           'such more than other own may can will shall very most what when where there whose some each one upon them been were also has had '
           'he him who would should could must into an no nor yet if then only even much many same itself himself themselves us our ours '
           'do does did done being was tho though thus how whom whose let ’tis tis our'.split())
STOP |= set('et in est non ad ut cum quod qui quae quam si sed de ex a ab e nec aut atque ac quid esse sit se sunt enim autem etiam per hoc '
            'id ea eius eo eam haec hic illa ille ita tam vel neque nam pro sine sub tamen quoque iam tum ne an quidem nos uos me te mihi tibi '
            'sibi suis suo sua suam is erat fuit esset omnia omnes quibus quo qua quem cuius rem re res ius iure iuris'.replace('v', 'u').split())
CITE = set('d l ll c lib cap tit leg sect num n ff cod inst nou dig pr ibid b p ch'.split())


def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('æ', 'ae').replace('œ', 'oe'))
    w = ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u').replace('ſ', 's').replace('f', 's')
    return 'cum' if w == 'quum' else w


STOP = {fold(w) for w in STOP}
def toks(s): return [(fold(m.group(0)), m.start(), m.end()) for m in re.finditer(r'[A-Za-zÀ-ÿſæœÆŒ’]+(?<!’)', s)]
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


def parts(u): return ([('t', u['text'])] if u.get('text') else []) + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]


def row(u, part, text, tk, a0, a1, i, b0, b1, matched):
    st = SRC[i]; s = SEG[i]; cov = matched / (a1 - a0)
    r = {'unit': u, 'part': part, 'at': [part, tk[a0][1], tk[a1 - 1][2]], 'seg': i, 'matched': matched, 'cov': round(cov, 2),
         'passage': text[tk[a0][1]:tk[a1 - 1][2]], 'source': s['text'][st[b0][1]:st[b1 - 1][2]],
         'src': s['src'], 'work': s['work'], 'locus': s['locus'], 'url': s['url']}
    if 'unit' in s: r['toUnit'] = s['unit']
    return r


EN = ('HUT26', 'HUT30')
ENW = [int(x) for x in os.environ.get('ENW', '5,3,1').split(',')]   # English: matched words, content words, rare 4-grams
rows = []
for u in T['units']:
    for part, text in parts(u):
        tk = toks(text); w = [t[0] for t in tk]
        cand = collections.Counter()
        for k in range(len(w) - 3):
            for i in RARE.get((w[k], w[k + 1], w[k + 2], w[k + 3]), ()): cand[i] += 1
        for i in cand:
            sw = [t[0] for t in SRC[i]]; en = SEG[i]['src'] in EN
            for a0, a1, b0, b1, bl in stretches(w, sw):
                matched = sum(m.size for m in bl)
                content = sum(1 for m in bl for x in range(m.a, m.a + m.size) if w[x] not in STOP and w[x] not in CITE)
                grams = {tuple(w[k:k + 4]) for k in range(a0, a1 - 3)}
                rare = sum(1 for g in grams if g in RARE and i in RARE[g])
                # English: ENW (default a run of 5 matched words with 3 content words and 1 rare 4-gram; the check drops the commonplaces); Latin: 4 words, 3 content words, 1 rare 4-gram
                if en and (matched < ENW[0] or content < ENW[1] or rare < ENW[2]): continue
                if not en and (matched < 4 or content < 3 or rare < 1): continue
                rows.append(row(u['id'], part, text, tk, a0, a1, i, b0, b1, matched))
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

# gold: Hutcheson's mentions of the sources
NAME = re.compile(r'\b(Grotius|Puff?end(?:orf|\.)|Cumberland|Cicero|Tully|Seneca|Inquiry|Essay on the Passions)')
def author(n): return {'G': 'JBP', 'P': 'OFF', 'C': 'CUM' if n.startswith('Cum') else 'CIC', 'T': 'CIC', 'S': 'SEN', 'I': 'HUT26', 'E': 'HUT30'}[n[0]]
CICW = [(r'off', 'De officiis'), (r'fin', 'De finibus'), (r'tusc', 'Tusculanae disputationes'), (r'amic', 'De amicitia')]
gold = []
for u in T['units']:
    for part, text in parts(u):
        for m in NAME.finditer(text):
            au = author(m.group(1)); win = text[m.end():m.end() + 30]
            work = next((wk for rx, wk in CICW if re.search(rx, win, re.I)), '') if au == 'CIC' else ''
            gold.append({'unit': u['id'], 'part': part, 'src': au, 'work': work, 'raw': text[m.start():m.end() + 45]})
# step F: near a mention no S row covers, the named author's segments (the named work for Cicero)
STEM = [[t[0][:5] for t in tk] for tk in SRC]
sdf = collections.Counter(g for st in STEM for g in {tuple(st[k:k + 2]) for k in range(len(st) - 1)})
U = {u['id']: u for u in T['units']}
def part_text(uid, part): return U[uid].get('text', '') if part == 't' else U[uid]['notes'][int(part[1:])]['text']
frows = []
for g in gold:
    rs = [r for r in keep if r['unit'] == g['unit'] and r['src'] == g['src']]
    if rs: g['covered'] = True; continue
    text = part_text(g['unit'], g['part']); at = text.find(g['raw'][:30])
    tk = [t for t in toks(text) if at <= t[1] < at + 400]
    if len(tk) < 5: continue
    a = [t[0][:5] for t in tk]; best = None
    pool = [i for i, s in enumerate(SEG) if s['src'] == g['src'] and (not g['work'] or s['work'] == g['work'])]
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
json.dump(gold, open(os.path.join(OUT, 'gold.json'), 'w'), ensure_ascii=False, indent=0)
print('rows S', len(keep), dict(collections.Counter(r['src'] for r in keep)), dict(collections.Counter(r['label'] for r in keep)),
      'units', len({r['unit'] for r in keep}), '| rows F', len(frows), dict(collections.Counter(r['src'] for r in frows)))
print('gold: mentions', len(gold), dict(collections.Counter(g['src'] for g in gold)), 'covered by S', sum(bool(g.get('covered')) for g in gold))
