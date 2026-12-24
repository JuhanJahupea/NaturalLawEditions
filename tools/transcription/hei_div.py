# hei_div.py: the divergence layer of Heineccius, Elementa iuris naturae et gentium (Halle 1738), against Grotius, De iure belli ac
# pacis (1646, Latin: JBP46), Pufendorf, De officio hominis et civis (1673, Latin: OFF73) and Pufendorf, De iure naturae et gentium
# (in Barbeyrac's French of 1734: PUF34, the text of 1688; the collection holds no Latin of it).
#   hei_div.py screen <out dir> [units per batch]: screen batches (LEAN_DIV_SCREEN_PROMPT_HEI.md). Items: the §§ that cite Grotius
#     or Pufendorf by book, chapter and § ("Grot. de iure belli et pac. II, 8, 1.", "Pufendorff. de iure nat. et gent. II, 3, 10.",
#     "de offic. hom. et ciu. I, 12, 7.", "Grotius prolegom. §. XII.") or have a reuse row against JBP46 or OFF73 (the pass files).
#     Candidates: the cited sections and the rows' sections, at most 4, each cut at 3000 characters. Turnbull's English of the §
#     (1741) goes with it, to help the reader. Writes <out>/in/dNNN.txt and dNNN.json.
#   hei_div.py verify <screen dir> <out dir> [min confidence, default 0.4]: the flagged pairs (same question, diverges or partly) in
#     batches of 8 for LEAN_DIV_VERIFY_PROMPT_HEI.md, each with the whole section (cut at 15000 characters).
#   hei_div.py write <verify dir> <date> [--write]: the kept verdicts (confidence >= 0.5) ->
#     editions/heineccius-elementa-1738/passes/divergences-<text id>.json (nle-pass/1, items of the comments layer).
#   --djn (2026-12-24), with each mode: Pufendorf's De iure naturae et gentium in the Latin of 1688 (DJN88, the edition
#     pufendorf-de-jure-naturae-1688) in place of Barbeyrac's French (PUF34), and only the pairs on it: the §§ that cite a section of
#     it, and the §§ with shared wording (the S rows of tools/transcription/hei_shared.py --src DJN of eight matched words or more,
#     work/j16/reuse_djn/rows_S.json, or the DJN pass once written). Prompts LEAN_DIV_SCREEN_PROMPT_HEI_DJN.md and
#     LEAN_DIV_VERIFY_PROMPT_HEI_DJN.md. The pass divergences-pufendorf-de-jure-naturae-1688.json replaces the one on PUF34.
import sys, os, re, json, glob, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'heineccius-elementa-1738'; MODE = sys.argv[1]
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units'] if u['kind'] == 'section' and u['id'][0] == 'I'}
EN = {k: v['text'] for k, v in json.load(open(os.path.join(WORK, 'en', 'hei', 'units.json'))).items()}
DJN = '--djn' in sys.argv; sys.argv = [a for a in sys.argv if a != '--djn']
TID = {'JBP46': 'grotius-de-jure-belli-1646', 'OFF73': 'pufendorf-de-officio-1673', 'PUF34': 'pufendorf-barbeyrac-1734', 'DJN88': 'pufendorf-de-jure-naturae-1688'}
NAME = {'JBP46': 'Grotius, De iure belli ac pacis (Amsterdam 1646, Latin)', 'OFF73': 'Pufendorf, De officio hominis et civis (Lund 1673, Latin)',
        'PUF34': 'Pufendorf, Le droit de la nature et des gens (Barbeyrac 1734, French; the Latin text of 1688)',
        'DJN88': 'Pufendorf, De iure naturae et gentium (Amsterdam 1688, Latin)'}
TITLE = {'JBP46': 'De iure belli ac pacis', 'OFF73': 'De officio hominis et civis', 'PUF34': 'Droit de la nature et des gens', 'DJN88': 'De iure naturae et gentium'}
SEG = {}
for k in ('JBP46', 'OFF73') + (('DJN88',) if DJN else ()):
    for u in json.load(open(os.path.join(ROOT, 'editions', TID[k], 'text.json')))['units']:
        if u.get('text'): SEG['%s:%s' % (k, u['id'])] = {'src': k, 'locus': u['id'], 'text': u['text']}
FR = json.load(open(os.path.join(WORK, 'off_reuse', 'segments.json'))); PAGES = json.load(open(os.path.join(WORK, 'off_reuse', 'pages.json')))
SEG.update({key: s for key, s in FR.items() if key.startswith('PUF34:Liv.')})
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
LOC = re.compile(r'(?:Lib\.\s*)?' + N + r'\.?\s*[,.]\s*(?:Cap\.\s*)?' + N + r'\.?\s*[,.]\s*(?:§\.\s*)?' + N + r'\b')
NAMES = re.compile(r'\b(Grot\w*\.?|Pufendorf\w*\.?|Pufend\.|Pusendorf\w*\.?|Pusend\.)')
def cites(text):
    """(source, section key) for each citation by book, chapter and § in the text."""
    out = []
    for m in NAMES.finditer(text):
        win = text[m.end():m.end() + 90]; g = m.group(1).startswith('Grot')
        if re.match(r'\s*(?:ad\s|de\s+(?:Aequit|verit|imper)|Specim|Exerc|ibid)', win): continue
        p = re.match(r'[^()]{0,30}?proleg(?:om)?\.?[^§]{0,25}§\.\s*' + N, win)
        if g and p: out.append(('JBP46', 'JBP46:Prol.%d' % num(p.group(1)))); continue
        l = LOC.search(win)
        if not l or l.start() > 60: continue
        b, c, s = (num(x) for x in l.groups()); pre = win[:l.start()]
        if g: out.append(('JBP46', 'JBP46:%s.%d.%d' % (roman(b), c, s)))
        elif re.search(r'offic', pre): out.append(('OFF73', 'OFF73:%s.%d.%d' % (roman(b), c, s)))
        elif DJN: out.append(('DJN88', 'DJN88:%s.%d.%d' % (roman(b), c, s)))
        else: out.append(('PUF34', 'PUF34:Liv. %s ch. %s § %d' % (roman(b), roman(c), s)))
    return out
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
def seg_block(key, n): s = SEG[key]; return '--- SEGMENT %s ---\n[%s, %s]\n%s\n' % (key, NAME[s['src']], s['locus'], cap(s['text'], n))
def full(u): return u['text'] + ''.join('\n[note %s] %s' % (x['mark'], x['text']) for x in u.get('notes', []))
ORDER = list(U)

if MODE == 'screen':
    out = sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 8; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    cand = collections.defaultdict(collections.Counter); why = collections.defaultdict(set); unknown = collections.Counter()
    for uid, u in U.items():
        for k, key in cites(full(u)):
            if DJN and k != 'DJN88': continue
            if key in SEG: cand[uid][key] += 2; why[(uid, key)].add('cited')
            else: unknown[k] += 1
    for k in (('DJN88',) if DJN else ('JBP46', 'OFF73')):
        fn = os.path.join(ROOT, 'editions', ED, 'passes', TID[k] + '.json')
        if k == 'DJN88' and not os.path.exists(fn):
            rows = [dict(r, label=r['label']) for r in json.load(open(os.path.join(WORK, 'j16', 'reuse_djn', 'rows_S.json'))) if r['matched'] >= 8 and r['toUnit']]
        elif not os.path.exists(fn): continue
        else: rows = json.load(open(fn))['rows']
        for r in rows:
            key = '%s:%s' % (k, r.get('toUnit', ''))
            if key in SEG and r['unit'] in U: cand[r['unit']][key] += 1; why[(r['unit'], key)].add('reuse: ' + r['label'])
    items = [{'unit': uid, 'candidates': [{'key': c, 'why': sorted(why[(uid, c)])} for c, _ in cand[uid].most_common(4)]} for uid in ORDER if cand.get(uid)]
    for b in range(0, len(items), per):
        its = items[b:b + per]; name = 'd%03d' % (b // per); o = []
        for k, it in enumerate(its):
            o.append('=============== ITEM %d: %s ===============\nHEINECCIUS, ELEMENTA (Latin, 1738), the § and its notes:\n%s\n' % (k + 1, it['unit'], full(U[it['unit']])))
            o.append("TURNBULL'S ENGLISH OF THE § (1741; for orientation only, do not quote it):\n%s\n" % cap(EN.get(it['unit'], ''), 4000))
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
                items.append({'unit': uid, 'source_ref': pr['key'], 'screen': {x: pr.get(x, '') for x in ('relation', 'source_answer', 'heineccius_answer')} | {'question': it.get('question', '')}})
    for b in range(0, len(items), 8):
        its = items[b:b + 8]; name = 'v%03d' % (b // 8); o = []
        for k, it in enumerate(its):
            sc = it['screen']
            o.append('=============== ITEM %d: %s × %s ===============\nHEINECCIUS, ELEMENTA (Latin, 1738), the § and its notes:\n%s\n' % (k + 1, it['unit'], it['source_ref'], full(U[it['unit']])))
            o.append("TURNBULL'S ENGLISH OF THE § (1741; for orientation only, do not quote it):\n%s\n" % cap(EN.get(it['unit'], ''), 4000))
            o.append(seg_block(it['source_ref'], 15000))
            o.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nsource answer: %s\nHeineccius answer: %s\n' % (
                sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('heineccius_answer', '')))
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (out, name), 'w'), ensure_ascii=False)
    print(dict(st), ';', len(items), 'flagged;', (len(items) + 7) // 8, 'batches')
    sys.exit()

vd, DATE = sys.argv[2:4]
ZOT = {'PUF34T1': 'L42CQ82S', 'PUF34T2': 'S7XSE8FS'}
IA = {'PUF34T1': 'ledroitdelanatur01pufe', 'PUF34T2': 'ledroitdelanatur02pufe'}
def links(key, off):
    s = SEG[key]
    if s['src'] != 'PUF34': return [['%s %s' % (TITLE[s['src']], s['locus']), '?ed=%s#%s' % (TID[s['src']], s['locus'])]]   # JBP46, OFF73, DJN88
    pg = PAGES[key][0][1]
    for o, pid in PAGES[key]:
        if o <= off: pg = pid
    vol, scan = pg.split('.p'); scan = int(scan)
    return ([['Zotero p. %d' % scan, 'zotero://open-pdf/library/items/%s?page=%d' % (ZOT[vol], scan)]] if vol in ZOT else []) + \
           ([['archive.org', 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA[vol], scan - 1)]] if vol in IA else [])
def source_id(key):
    k, loc = key.split(':', 1)
    m = re.match(r'Liv\. ([IVX]+) ch\. ([IVXLC]+) § (\d+)$', loc)
    return '%s.%d.%d.%s' % (k, num(m.group(1)), num(m.group(2)), m.group(3)) if m else '%s.%s' % (k, loc)
ins = {(it['unit'], it['source_ref']): it for f in sorted(glob.glob(vd + '/in/v*.json')) for it in json.load(open(f))}
items, fails, seen = [], collections.Counter(), set()
for f in sorted(glob.glob(vd + '/out/v*.json')):
    for v in json.load(open(f))['items']:
        if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
        if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
        key = (v.get('unit'), v.get('source_ref'))
        if key not in ins or key in seen: fails['unknown or repeated pair'] += 1; continue
        seen.add(key); u = U[key[0]]; s = SEG[key[1]]
        a = find(full(u), v.get('heineccius_passage', '')); b = find(s['text'], v.get('source_passage', ''))
        if not a: fails['Latin passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        k = s['src']
        items.append({'unit': u['id'], 'text': TID[k], 'locus': '%s, %s' % (TITLE[k], s['locus']), 'sourceId': source_id(key[1]),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or ins[key]['screen']['question']).strip(),
                      'comment': v['comment'].strip(), 'passage': full(u)[a[0]:a[1]], 'sourcePassage': s['text'][b[0]:b[1]],
                      'confidence': round(float(v['confidence']), 2), 'family': 'G' if k == 'JBP46' else 'P', 'links': links(key[1], b[0])})
        if k == 'DJN88': items[-1]['sourceId'] = 'DJN88.%s' % s['locus']
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
      'by source', dict(collections.Counter(d['text'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    SRC = {'JBP46': "Grotius, De iure belli ac pacis (Amsterdam 1646), the collection's Latin edition",
           'OFF73': "Pufendorf, De officio hominis et civis (Lund 1673), the collection's Latin edition",
           'PUF34': 'Pufendorf, Le droit de la nature et des gens, trad. Barbeyrac (1734; the text of 1688; his notes left out)',
           'DJN88': "Pufendorf, De iure naturae et gentium (Amsterdam 1688), the collection's Latin edition"}
    for k, tid in TID.items():
        its = [d for d in items if d['text'] == tid]
        if not its: continue
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': DATE,
             'source': '%s: pairs screened by Claude Sonnet on the §§ that cite the section or reuse it, kept or rejected by Claude Opus' % SRC[k], 'items': its}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % tid), 'w'), ensure_ascii=False, indent=1)
    print('written')
