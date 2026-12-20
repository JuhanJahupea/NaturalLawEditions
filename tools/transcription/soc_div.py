# soc_div.py: the divergence layer of Hutcheson's oration De naturali hominum socialitate (1730; Glasgow reprint 1756), against
# Pufendorf, De officio hominis et civis (1673: OFF73), and the Prolegomena and Book I ch. 1 of Grotius, De iure belli ac pacis
# (1646, Latin: JBP46), as hab_div.py. The oration asks in what sense social life is natural to man, and answers Pufendorf's
# account of sociability from need and weakness.
#   soc_div.py screen <out dir> [units per batch]: screen batches (LEAN_DIV_SCREEN_PROMPT_SOC.md). Candidates from vocabulary (tf-idf
#     of word stems, cosine; chapter heads left out): the TOP pairs of a paragraph and a source section with the highest cosine, at
#     most 2 a unit and 3 a source section. Then, for the 10 units closest to a section of De officio I.3 (the law of sociability),
#     II.1 (the natural state) or II.5 (why states were formed), that section; for the 6 units closest to Grotius Prol. 6-8 or 16
#     (the appetite for society), that section. Each cut at 3000 characters. Writes <out>/in/dNNN.txt and dNNN.json.
#   soc_div.py verify <screen dir> <out dir> [min confidence, default 0.4]: the flagged pairs in batches of 8 for
#     LEAN_DIV_VERIFY_PROMPT_SOC.md, each with the whole section (cut at 15000 characters). Then, in a batch of its own, the
#     paragraphs that name Pufendorf and the one before them against De officio I.3.7 (sociability from need), unscreened.
#   soc_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/hutcheson-de-socialitate-1756/passes/divergences-<text id>.json.
import sys, os, re, json, glob, collections, textwrap, math, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'hutcheson-de-socialitate-1756'; MODE = sys.argv[1]; TOP = 40
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['id'].startswith('O.')}
TID = {'JBP46': 'grotius-de-jure-belli-1646', 'OFF73': 'pufendorf-de-officio-1673'}
NAME = {'JBP46': 'Grotius, De iure belli ac pacis (Amsterdam 1646, Latin)', 'OFF73': 'Pufendorf, De officio hominis et civis (Lund 1673)'}
TITLE = {'JBP46': 'De iure belli ac pacis', 'OFF73': 'De officio hominis et civis'}
SEG = {}
for k in TID:
    for u in json.load(open(os.path.join(ROOT, 'editions', TID[k], 'text.json')))['units']:
        if u.get('text') and (k == 'OFF73' or re.match(r'(Prol\.|I\.1\.)', u['id'])): SEG['%s:%s' % (k, u['id'])] = {'src': k, 'locus': u['id'], 'text': u['text']}
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def num(s):
    if s.isdigit(): return int(s)
    n = 0
    for i, c in enumerate(s):
        v = ROM[c]; n += -v if i + 1 < len(s) and ROM[s[i + 1]] > v else v
    return n
def roman(n):
    out = ''
    for v, r in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += r; n -= v
    return out
N = r'([IVXLC]+|\d+)'
# "Grotium de jure belli,lib. 1. c. 2.", "Grotius de Jur. Belli lib. 2. cap. 2. sect. 2."
LOC = re.compile(r'lib\.\s*' + N + r'\.?\s*,?\s*c(?:ap)?\.\s*' + N + r'\.?(?:\s*,?\s*(?:sect|§)\.?\s*' + N + r')?', re.I)
def cites(text):
    """(source, section key or chapter key 'JBP46:II.2.*') for each citation of Grotius by book and chapter in the text."""
    out = []
    for m in re.finditer(r'\bGrot\w*', text):
        l = LOC.search(text, m.end(), m.end() + 60)
        if not l: continue
        b, c = num(l.group(1)), num(l.group(2))
        out.append(('JBP46', 'JBP46:%s.%d.%s' % (roman(b), c, l.group(3) and num(l.group(3)) or '*')))
    return out
# vocabulary: word stems (first five letters of the normalized word, words of five letters or more), tf-idf, cosine
def norm(t):
    t = t.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('j', 'i').replace('v', 'u')
    t = unicodedata.normalize('NFD', t); return ''.join(c for c in t if not unicodedata.combining(c))
def stems(t): return [w[:5] for w in re.findall(r'[a-z]{5,}', norm(t))]
DOCS = {k: collections.Counter(stems(s['text'])) for k, s in SEG.items()}
DF = collections.Counter(w for c in DOCS.values() for w in c)
def vec(c):
    v = {w: (1 + math.log(n)) * math.log(len(DOCS) / DF[w]) for w, n in c.items() if DF.get(w)}
    z = math.sqrt(sum(x * x for x in v.values())) or 1; return {w: x / z for w, x in v.items()}
VEC = {k: vec(c) for k, c in DOCS.items()}
def cos(a, b): return sum(x * b.get(w, 0) for w, x in a.items())
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
def seg_block(key, n): s = SEG[key]; return '--- SEGMENT %s ---\n[%s, %s]\n%s\n' % (key, NAME[s['src']], s['locus'], cap(s['text'], n))
def full(u): return u['text'] + ''.join('\n[note %s] %s' % (x['mark'], x['text']) for x in u.get('notes', []))
ORDER = list(U)

if MODE == 'screen':
    out = sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 8; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    cand = collections.defaultdict(collections.Counter); why = collections.defaultdict(set); unknown = collections.Counter()
    UV = {uid: vec(collections.Counter(stems(full(u)))) for uid, u in U.items()}
    pairs = []
    for uid in U:
        if len(U[uid]['text']) <= 300 or not uid.startswith('O.'): continue
        for x in VEC:
            if not x.endswith('.0'): pairs.append((cos(UV[uid], VEC[x]), uid, x))
    per_unit, per_sec, n = collections.Counter(), collections.Counter(), 0
    for c, uid, x in sorted(pairs, reverse=True):
        if per_unit[uid] >= 2 or per_sec[x] >= 3: continue
        cand[uid][x] += 1; why[(uid, x)].add('vocabulary %.2f' % c); per_unit[uid] += 1; per_sec[x] += 1; n += 1
        if n == TOP: break
    # the topic sections: De officio I.3, II.1 and II.5 for 10 units; Grotius Prol. 6-8 and 16 for 6 units
    for pat, many, what in ((r'OFF73:(I\.3|II\.1|II\.5)\.\d+$', 10, 'De officio I.3, II.1, II.5 (sociability, the natural state, why states were formed)'),
                            (r'JBP46:Prol\.([678]|16)$', 6, 'Grotius Prol. 6-8, 16 (the appetite for society)')):
        REL = [x for x in VEC if re.match(pat, x) and not x.endswith('.0')]
        extra = sorted(((max(cos(UV[uid], VEC[x]) for x in REL), uid) for uid in U if len(U[uid]['text']) > 300), reverse=True)
        k = 0
        for c, uid in extra:
            x = max(REL, key=lambda x: cos(UV[uid], VEC[x]))
            if x in cand[uid]: continue
            cand[uid][x] += 1; why[(uid, x)].add('topic: %s; vocabulary %.2f' % (what, c)); k += 1
            if k == many: break
    items = [{'unit': uid, 'candidates': [{'key': c, 'why': sorted(why[(uid, c)])} for c, _ in cand[uid].most_common(4)]} for uid in ORDER if cand.get(uid)]
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'd%03d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\nHUTCHESON, DE NATURALI HOMINUM SOCIALITATE (Latin, 1730), the paragraph:\n%s\n' % (k + 1, it['unit'], full(U[it['unit']])))
            for c in it['candidates']: o.append(seg_block(c['key'], 3000).replace('\n', ' (%s)\n' % '; '.join(c['why']), 1))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(len(items), 'items;', sum(len(x['candidates']) for x in items), 'pairs', dict(collections.Counter(c['key'].split(':')[0] for x in items for c in x['candidates'])),
          ';', (len(items) + per - 1) // per, 'batches; citations to sections not found', dict(unknown))
    sys.exit()

if MODE == 'verify':
    sd, out = sys.argv[2:4]; MINC = float(sys.argv[4]) if len(sys.argv) > 4 else 0.4; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    items, seen, st = [], set(), collections.Counter()
    for f in sorted(glob.glob(sd + '/out/d*.json')):
        for it in json.load(open(f))['items']:
            uid = it.get('unit')
            for pr in it.get('pairs', []):
                st[pr.get('relation') if pr.get('same_question') else 'other'] += 1
                if not pr.get('same_question') or pr.get('relation') not in ('diverges', 'partly'): continue
                if float(pr.get('confidence', 0)) < MINC or pr.get('key') not in SEG or uid not in U or (uid, pr['key']) in seen: continue
                seen.add((uid, pr['key']))
                items.append({'unit': uid, 'source_ref': pr['key'], 'screen': {x: pr.get(x, '') for x in ('relation', 'source_answer', 'hutcheson_answer')} | {'question': it.get('question', '')}})
    # the paragraphs that name Pufendorf (O.20, O.21) and the one before them, which puts the question, against De officio I.3.7,
    # where Pufendorf grounds sociability in need: in a batch of their own, after the screened pairs, without a first reading
    named = [uid for uid in ORDER if re.search(r'Puff?endorf', U[uid]['text'])]
    named = sorted(set(named) | {ORDER[ORDER.index(u) - 1] for u in named}, key=ORDER.index)
    batches = [items[b:b + 8] for b in range(0, len(items), 8)]
    pin = [{'unit': uid, 'source_ref': 'OFF73:I.3.7', 'screen': {'question': '', 'relation': 'not screened (the paragraph names Pufendorf, or puts the question the next one answers)', 'source_answer': '', 'hutcheson_answer': ''}}
           for uid in named if (uid, 'OFF73:I.3.7') not in seen]
    if pin: batches.append(pin)
    for b, its in enumerate(batches):
        name = 'v%03d' % b; o = []
        for k, it in enumerate(its):
            sc = it['screen']
            o.append('=============== ITEM %d: %s × %s ===============\nHUTCHESON, DE NATURALI HOMINUM SOCIALITATE (Latin, 1730), the paragraph:\n%s\n' % (k + 1, it['unit'], it['source_ref'], full(U[it['unit']])))
            o.append(seg_block(it['source_ref'], 15000))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nsource answer: %s\nHutcheson answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('hutcheson_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged;', len(pin), 'pinned', [x['unit'] for x in pin], ';', len(batches), 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]
def links(key, off):
    s = SEG[key]; return [['%s %s' % (TITLE[s['src']], s['locus']), '?ed=%s#%s' % (TID[s['src']], s['locus'])]]
def source_id(key): k, loc = key.split(':', 1); return '%s.%s' % (k, loc)
ins = {(it['unit'], it['source_ref']): it for f in sorted(glob.glob(vd + '/in/v*.json')) for it in json.load(open(f))}
items, fails, seen = [], collections.Counter(), set()
for f in sorted(glob.glob(vd + '/out/v*.json')):
    for v in json.load(open(f))['items']:
        if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
        if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
        key = (v.get('unit'), v.get('source_ref'))
        if key not in ins or key in seen: fails['unknown or repeated pair'] += 1; continue
        seen.add(key); u = U[key[0]]; s = SEG[key[1]]
        a = find(full(u), v.get('hutcheson_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['Hutcheson passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        k = s['src']
        items.append({'unit': u['id'], 'text': TID[k], 'locus': '%s, %s' % (TITLE[k], s['locus']), 'sourceId': source_id(key[1]),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                      'comment': v['comment'].strip(), 'passage': full(u)[a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': 'G' if k == 'JBP46' else 'P', 'links': links(key[1], b[0])})
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
      'by source', dict(collections.Counter(d['text'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    SRC = {'JBP46': "Grotius, De iure belli ac pacis (Amsterdam 1646), the collection's Latin edition", 'OFF73': "Pufendorf, De officio hominis et civis (Lund 1673), the collection's edition"}
    for k, tid in TID.items():
        its = [d for d in items if d['text'] == tid]
        if not its: continue
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE,
             'source': '%s: pairs screened by Claude Sonnet (the %d pairs of a paragraph and a section closest in vocabulary, and the sections on sociability, the natural state and the origin of states closest to 16 paragraphs), kept or rejected by Claude Opus; and the paragraphs that name Pufendorf against De officio I.3.7, read by Claude Opus alone' % (SRC[k], TOP), 'items': its}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written')
