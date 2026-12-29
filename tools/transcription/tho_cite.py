# tho_cite.py list | batches <dir> | write <dir> <date> [--write]: citation rows (step C) of Thomasius, Institutiones jurisprudentiae
# divinae (Frankfurt and Leipzig 1688), against Pufendorf, De jure naturae et gentium (DJN, Amsterdam 1688, the text of Frankfurt 1684),
# as tools/transcription/hei_cite.py does for Heineccius.
#  - The citations: every mention of De jure naturae ("de J. N. & G.", "de Jure Naturæ & Gentium", "Jur. Nat. & Gent.") that names a
#    book and chapter ("lib. 1. cap. 5."), with or without a §. Thomasius names few places: he says (Diss. § 22) that he cited no modern
#    author in the text, not even Pufendorf. Mentions of the work with no place are listed and left out.
#  - A citation may name the place of the Institutiones it speaks of. PLACES gives those §§ (Diss. § 41: "Canones de imputativitate
#    actionum moralium, quas trado c. 1. §. 66. ferè omnes hausi ex ... de J. N. & G. lib. 1. cap. 5.": canons I to X stand in I.1 §§ 66
#    to 77). Each such § is an item, read against the cited chapter; so is the citing § itself.
#  - batches: the items, 20 a batch or fewer, for Claude Sonnet (LEAN_CITE_PROMPT_THO.md): the cited chapter (every §, whole) once at
#    the head of the batch, or the cited § with the item; then each item, Thomasius's § (the citing § with 700 characters before the
#    name and 300 after). <dir>/in/cNNN.txt and cNNN.json; the reader writes <dir>/out/cNNN.json.
#  - write: each verdict "row" becomes a row of step C in editions/thomasius-institutiones-1688/passes/pufendorf-de-jure-naturae-1688.json,
#    after the rows of tho_merge.py --src DJN (run that first); rows of step C written before are replaced. The passages are placed by
#    tools/transcription/merge_find.py. A C row on the same § and the same source § as a kept S row is left out. Ids 9500 + n. The rows
#    whose source passage stands in a 1684 addition of De jure naturae are counted, not marked (Thomasius wrote after 1684).
import sys, os, re, json, glob, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'thomasius-institutiones-1688'; MODE = sys.argv[1]
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
U = {u['id']: u for u in T}
TID = 'pufendorf-de-jure-naturae-1688'
DJ = json.load(open(os.path.join(ROOT, 'editions', TID, 'text.json')))
SRC = {u['id']: u for u in DJ['units']}
WORKN = 'Pufendorf, De jure naturae et gentium (1688)'
TITLE = 'Pufendorf, De jure naturae et gentium (Amsterdam 1688)'
PASS = os.path.join(ROOT, 'editions', ED, 'passes', TID + '.json')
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
def parts(u): return [('t', u.get('text', ''))] + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]
def part_text(uid, part): return U[uid].get('text', '') if part == 't' else U[uid]['notes'][int(part[1:])]['text']
N = r'([IVXLC]+|\d+)'
WORK_RE = re.compile(r'\b(?:de\s+)?(?:[IJ]\.\s*N\.\s*(?:&|et)\s*G\.|[IJ]ur(?:e|is|\.)\s*Nat(?:urae|uræ|\.)?\s*(?:&|et)\s*Gent(?:ium|\.)?)', re.I)
PLACE = re.compile(r'\W*(?:lib|l)\.\s*' + N + r'\s*[.,]\s*(?:cap|c)\.\s*' + N + r'\.?(?:\s*§\.\s*' + N + r')?', re.I)
NAME = re.compile(r'Puff?endorf\w*|PUFF?ENDORF\w*|Puf\.')
# the §§ of the Institutiones a citation speaks of: (unit, the first 30 characters of the citation) -> §§
PLACES = {('Diss.41', 'de J. N. & G. lib. 1. cap. 5.'): ['I.1.%d' % n for n in range(66, 78)]}   # "quas trado c. 1. §. 66.": canons I-X
def citations():
    out = []
    for u in T:
        for part, t in parts(u):
            for m in WORK_RE.finditer(t):
                rec = {'unit': u['id'], 'part': part, 'at': m.start(), 'end': m.end(), 'raw': t[m.start():m.end() + 60],
                       'named': bool(NAME.search(t[max(0, m.start() - 120):m.start()]))}
                p = PLACE.match(t, m.end())
                if not p: out.append(dict(rec, skip='no place')); continue
                b, c, s = p.group(1), p.group(2), p.group(3)
                ch = '%s.%d' % (roman(num(b)), num(c))
                loci = ['%s.%d' % (ch, num(s))] if s else sorted([k for k in SRC if re.match(re.escape(ch) + r'\.\d+$', k) and k != ch + '.0'], key=lambda k: int(k.split('.')[-1]))
                if not loci or any(x not in SRC for x in loci): out.append(dict(rec, skip='no such place in the edition: %s' % ch)); continue
                rec.update(raw=t[m.start():p.end()], chapter=ch, loci=loci, whole=not s, places=PLACES.get((u['id'], t[m.start():p.end()][:30]), []))
                out.append(rec)
    return out
C = citations()
def items():
    """One item for the citing §, one for each § of the Institutiones the citation speaks of."""
    its = []
    for c in C:
        if 'skip' in c: continue
        for uid in [c['unit']] + c['places']:
            its.append(dict(c, item=uid))
    for i, x in enumerate(its): x['key'] = 'C%03d' % i
    return its
def kept_rows():
    """(unit, source unit) of the S rows the DJN pass holds."""
    if not os.path.exists(PASS): return set()
    return {(r['unit'], r.get('toUnit')) for r in json.load(open(PASS))['rows'] if r.get('step') != 'C'}
if MODE == 'list':
    for c in C:
        print('SKIP' if 'skip' in c else 'CITE', c['unit'], c['part'], '|', c['raw'][:80], '|', c.get('skip') or '%s, %d §§; places %s' % (c['chapter'], len(c['loci']), c['places']))
    its = items(); have = kept_rows()
    for x in its: print(' ', x['key'], x['item'], 'S rows on the chapter:', sorted(t for u, t in have if u == x['item'] and t in x['loci']))
    print(len(C), 'mentions;', sum('skip' not in c for c in C), 'with a place;', len(its), 'items')
    sys.exit()
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
if MODE == 'batches':
    D = sys.argv[2]; os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True)
    its = items(); groups = collections.OrderedDict()
    for x in its: groups.setdefault((x['unit'], x['at']), []).append(x)
    b = 0
    for g in groups.values():
        for k in range(0, len(g), 20):
            part = g[k:k + 20]; c = part[0]; name = 'c%03d' % b; b += 1; o = []
            if c['whole']:
                o.append('=============== CITED CHAPTER: %s %s, every § ===============\n%s\n' % (TITLE, c['chapter'], DJ['titles'].get(c['chapter'], '')))
                for x in c['loci']: o.append('--- § %s ---\n%s\n' % (x, SRC[x].get('text', '')))
            t = part_text(c['unit'], c['part']); a, e = c['at'], c['end']
            o.append('=============== THE CITATION: Institutiones %s ===============\n%s\n' % (c['unit'], t[max(0, a - 700):a] + '[[' + t[a:e] + ']]' + t[e:e + 300]))
            for x in part:
                o.append('=============== ITEM %s: Institutiones %s ===============\nCITATION: %s (Institutiones %s)' % (x['key'], x['item'], x['raw'], x['unit']))
                if x['item'] == x['unit']: o.append('THOMASIUS: the citation above (the citing § itself).\n')
                else: o.append('THOMASIUS (the whole §):\n%s\n' % part_text(x['item'], 't'))
                if not x['whole']:
                    for l in x['loci']: o.append('--- CITED § %s %s ---\n%s\n' % (TITLE, l, SRC[l].get('text', '')))
            open('%s/in/%s.txt' % (D, name), 'w').write(wrap(o)); json.dump(part, open('%s/in/%s.json' % (D, name), 'w'), ensure_ascii=False)
    print(len(its), 'items;', b, 'batches')
    sys.exit()
D, DATE = sys.argv[2:4]
ins = {c['key']: c for f in sorted(glob.glob(D + '/in/c*.json')) for c in json.load(open(f))}
V = [v for f in sorted(glob.glob(D + '/out/c*.json')) for v in json.load(open(f)).get('items', [])]
LABELS = {'verbatim', 'close paraphrase', 'loose paraphrase', 'shared argument', 'citation'}
ADD = collections.defaultdict(list)   # the 1684 additions of De jure naturae, by unit
for it in json.load(open(os.path.join(ROOT, 'editions', TID, 'layers', 'additions-1684.json')))['items']:
    if it['type'] != 'dropped in 1684': ADD[it['unit']] += [(a, b) for p, a, b in it.get('at', []) if p == 't']
kept = kept_rows(); rows, st = [], collections.Counter()
order = {u['id']: i for i, u in enumerate(T)}
for v in V:
    c = ins.get(v.get('key'))
    if not c: st['unknown key'] += 1; continue
    if v.get('verdict') != 'row': st['none'] += 1; continue
    loc = v.get('cited') or ''
    if loc not in c['loci']: st['cited § not in the chapter'] += 1; print('cited § not in the chapter:', c['key'], loc); continue
    uid = c['item']; part = c['part'] if uid == c['unit'] else 't'
    if (uid, loc) in kept: st['covered by an S row'] += 1; continue
    t = part_text(uid, part); a = find(t, v.get('thomasius_passage', ''))
    stext = SRC[loc].get('text', ''); b = find(stext, v.get('source_passage', ''))
    if not a: st['Thomasius passage not found'] += 1; print('not found (T):', c['key'], v.get('thomasius_passage', '')[:80]); continue
    if not b: st['source passage not found'] += 1; print('not found (S):', c['key'], loc, v.get('source_passage', '')[:80]); continue
    lab = (v.get('label') or 'citation').lower(); lab = lab if lab in LABELS else 'citation'
    conf = round(min(0.95, max(0.3, float(v.get('confidence', 0.5)))), 2)
    reason = (v.get('reason') or '').strip()
    if uid != c['unit']: reason = 'Thomasius names the source of this § at %s. %s' % (c['unit'], reason)
    share = sum(max(0, min(b[1], y) - max(b[0], x)) for x, y in ADD[loc]) / max(1, b[1] - b[0])
    if share > 0: st['touching a 1684 addition'] += 1
    if share >= 0.5: st['on a 1684 addition (half or more)'] += 1
    rows.append({'unit': uid, 'at': [[part, a[0], a[1]]], 'family': 'P', 'work': WORKN, 'locus': loc, 'page': '', 'inNote': part != 't', 'label': lab,
                 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': 'C', 'passage': t[a[0]:a[1]], 'source': stext[b[0]:b[1]],
                 'toUnit': loc, 'reason': reason, 'links': [], 'citation': c['raw'][:60].strip()})
    st['row'] += 1
print(dict(st), len(rows), dict(collections.Counter(x['label'] for x in rows)))
if '--write' in sys.argv:
    STEP = ("Thomasius's citations of a place of De jure naturae (book and chapter) that no shared-wording row covers, each read against the cited chapter by Claude Sonnet "
            "(tools/transcription/tho_cite.py, LEAN_CITE_PROMPT_THO.md); where the citation names the §§ of the Institutiones it speaks of, each § is read too: "
            "the source passage he cites, or his wording where he follows it")
    P = json.load(open(PASS)); P['rows'] = [r for r in P['rows'] if r.get('step') != 'C']
    rs = sorted(rows, key=lambda r: (order[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
    P['rows'] += [dict({'id': 9500 + i}, **r) for i, r in enumerate(rs)]
    P['table']['steps'] = {s: v for s, v in P['table']['steps'].items() if s != 'C'} | ({'C': STEP} if rs else {})
    json.dump(P, open(PASS, 'w'), ensure_ascii=False, indent=1)
    print('written')
