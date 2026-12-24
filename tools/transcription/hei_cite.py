# hei_cite.py list | batches <dir> | write <dir> <date> [--write]: citation rows of Heineccius, Elementa iuris naturae et gentium
# (Halle 1738): his citations of a place in Grotius, De iure belli ac pacis (JBP, the 1646 edition of the collection), Pufendorf,
# De officio hominis et civis (OFF, 1673) and Pufendorf, De iure naturae et gentium (DJN, 1688), read against the cited §.
#  - The citations: every mention of Grotius or Pufendorf ("Grot. de iure belli et pac. II, 8, 1.", "Pufendorff. de iure nat. et
#    gent. II, 3, 10. et 11.", "Pufend. de offic. hom. et ciu. I, 12, 7.", "Grot. proleg. §. XI.", "Grotius Lib. III. Cap. XVII.
#    §. III.", "Pufend. ibid. IIII, 6, 10.") that names a place to the §. "ibid." takes the work, and the book and chapter where it
#    gives only the §, of the citation before it in the same part. Left out: a commentator's note on the place ("Hert. ad
#    Pufend.", "Ziegl. ad Grot.", "Boecler. in Grot."), Grotius's other works (the annotations on Scripture, De aequitate),
#    Pufendorf's other works (Specimen controversiarum, Exercitationes, the dissertations), a place given only to the chapter.
#    "sequ." adds the next §; "et 11." adds § 11. Rows already in the passes on the cited § of the same Heineccius § (the shared
#    wording of hei_shared.py, steps S and F; for DJN the S rows of eight matched words or more) cover the citation.
#  - batches: the citations no row covers, 20 a batch or fewer, for Claude Sonnet (LEAN_CITE_PROMPT_HEI.md): Heineccius's context
#    (700 characters before the citation, 300 after) and the cited §§ (the text, cut at 6,000 characters each; Grotius's notes
#    after his text, cut at 2,000). <dir>/in/cNNN.txt and cNNN.json; the reader writes <dir>/out/cNNN.json.
#  - write: each verdict "row" becomes a row of step C in the pass of its source (editions/heineccius-elementa-1738/passes/
#    <text id>.json), after the rows of hei_merge.py (run that first); rows of step C written before are replaced. The passages
#    are placed by tools/transcription/merge_find.py. A C row on the same § and the same source § as a kept S or F row is left out.
#    Ids: 1500 + n (Grotius), 3500 + n (De officio), 9500 + n (De iure naturae et gentium).
import sys, os, re, json, glob, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'heineccius-elementa-1738'; MODE = sys.argv[1]
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
U = {u['id']: u for u in T}
TID = {'JBP': 'grotius-de-jure-belli-1646', 'OFF': 'pufendorf-de-officio-1673', 'DJN': 'pufendorf-de-jure-naturae-1688'}
WORKN = {'JBP': 'Grotius, De iure belli ac pacis (1646)', 'OFF': 'Pufendorf, De officio hominis et civis (1673)', 'DJN': 'Pufendorf, De iure naturae et gentium (1688)'}
SRC = {k: {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', t, 'text.json')))['units']} for k, t in TID.items()}
BASE = {'JBP': 1500, 'OFF': 3500, 'DJN': 9500}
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
NAME = re.compile(r'\b(Grot(?:ius|ii|io|ium|\.)|Pufendorf\w*\.?|Pufend\.|Puf\.|Pusendorf\w*\.?|Pusend\.)')
COMMENT = re.compile(r'\b(?:ad|in)\s*$')   # "Hert. ad Pufend.", "Boecler. in Grot."
OTHERW = re.compile(r'^\W*(?:ad\s+(?:Rom|Deut|Matth|Luc|Ioan|Act|Cor|Gen|Exod|Leuit|Psalm)|de\s+(?:Aequit|verit|imper|antiq)|Specim|Exerc|Diss|tum\s+singulari)')
PREFIX = re.compile(r'^\W*(?:qui\s+|ibid\.\s*)?(?:(?:de\s+)?(?:iure?|iur\.|ius|I\.)\s*(?:B\.|bel\w*|nat\w*)[^,§()]{0,30}?|(?:de\s+)?offic[^,§()]{0,30}?)?$', re.I)
TRIPLE = re.compile(N + r'\s*[,.]\s*' + N + r'(?:\.?\s*[,.]\s*|\s+)' + N + r'\b')
LCS = re.compile(r'Lib\.\s*' + N + r'\.\s*(?:de\s+[^§()]{0,30}?)?Cap\.\s*' + N + r'\.\s*§\.\s*' + N + r'\b')
# places the patterns cannot read: (unit, the first 40 characters of the citation) -> source and §§
OVERRIDE = {('II.77', 'Pufendorffius iur. nat. et gent. III, 28'): ('DJN', ['III.2.8', 'VI.3.2']),   # "III, 28." for III, 2, 8 (Aristotle's natural slaves)
            ('II.52', 'Pufendorffius satisfacit, qui Lib. VI. de'): ('DJN', ['VI.2.4'])}
def chapter_last(src, b, c):
    ids = [k for k in SRC[src] if re.match(r'%s\.%d\.\d+$' % (b, c), k)]
    return max(ids, key=lambda k: int(k.split('.')[-1])) if ids else None
def locus(m): b, c, s = (num(x) for x in m.groups()[:3]); return roman(b), c, s
def citations():
    out = []; last = {}
    for u in T:
        for part, t in parts(u):
            for m in NAME.finditer(t):
                g = m.group(1).startswith('Grot'); auth = 'JBP' if g else 'PUF'
                pre = t[max(0, m.start() - 12):m.start()]; win = t[m.end():m.end() + 130]
                rec = {'unit': u['id'], 'part': part, 'at': m.start(), 'name': m.group(1), 'raw': t[m.start():m.end() + 90]}
                if COMMENT.search(pre): out.append(dict(rec, skip='a commentator on the place')); continue
                if OTHERW.match(win): out.append(dict(rec, skip='another work')); continue
                src = 'JBP' if g else ('OFF' if re.match(r'\W*(?:de\s+)?offic', win) else 'DJN')
                ov = OVERRIDE.get((u['id'], rec['raw'][:40]))
                loci = []; end = None
                p = re.match(r'[^()]{0,40}?proleg(?:om)?\.?[^§()]{0,30}§\.\s*' + N + r'\.?(\s*et\s+sequ)?', win)
                ib = re.match(r'\W*ibid\.\s*(?:§\.\s*' + N + r'|n\.\s*(\d+))?', win)
                l = LCS.search(win[:80]); tr = TRIPLE.search(win[:70])
                if ov: src, loci = ov; end = len(win)
                elif g and p:
                    n = num(p.group(1)); loci = ['Prol.%d' % n] + (['Prol.%d' % (n + 1)] if p.group(2) else []); end = p.end()
                elif ib and auth in last and not (tr and tr.start() < 12):
                    src, prev = last[auth]
                    if ib.group(1): bb, cc = prev.split('.')[:2]; loci = ['%s.%s.%d' % (bb, cc, num(ib.group(1)))]
                    else: loci = [prev]
                    end = ib.end()
                elif l and (not tr or l.start() <= tr.start()) and PREFIX.match(win[:l.start()]):
                    b, c, s_ = locus(l); loci = ['%s.%d.%d' % (b, c, s_)]; end = l.end()
                elif tr:
                    if not PREFIX.match(win[:tr.start()]): out.append(dict(rec, skip='place not next to the name: ' + win[:tr.start()][:40])); continue
                    b, c, s_ = locus(tr); loci = ['%s.%d.%d' % (b, c, s_)]; end = tr.end()
                else:
                    vul = re.match(r'\W*(?:de\s+[^,§()]{0,30}?)?' + N + r'\s*,\s*' + N + r'\s*,\s*§\.\s*vlt', win)
                    if vul:
                        lc = chapter_last(src, roman(num(vul.group(1))), num(vul.group(2)))
                        if lc: loci = [lc]; end = vul.end()
                    if not loci:
                        ch = re.match(r'\W*(?:de\s+[^,§()]{0,30}?|[IiI]ur[^,§()]{0,30}?)?' + N + r'\s*[,.]\s*' + N + r'\s*[.,]', win)
                        out.append(dict(rec, skip='a chapter, no §' if ch else 'no place')); continue
                if not ov:
                    rest = win[end:]
                    while True:   # further places: "II, 3, 10. et 11.", "II, 6, 1, 2. II, 8, 25.", "sequ.", "et Lib. III. Cap. XVIIII. §. XI."
                        rest = re.sub(r'^\s*[,.]\s*\d+(?=\s*[.,])', '', rest, count=1); rest = re.sub(r'^\s*\.?\s*n\.\s*\d+', '', rest, count=1)
                        b, c, s_ = loci[-1].split('.') if not loci[-1].startswith('Prol') else ('', 0, 0)
                        et = re.match(r'\s*\.?\s*et\s+(\d+|[IVXLC]+)\s*\.', rest)
                        if b and et and not re.match(r'\s*\.?\s*et\s+(?:\d+|[IVXLC]+)\s*[,.]\s*(?:\d|[IVXLC]+\b)', rest):
                            loci.append('%s.%s.%d' % (b, c, num(et.group(1)))); rest = rest[et.end():]; continue
                        if b and re.match(r'[\s.,:]*(?:et\s+)?seq', rest):
                            loci.append('%s.%s.%d' % (b, c, int(s_) + 1)); rest = re.sub(r'^[\s.,:]*(?:et\s+)?sequ?\.?', '', rest, count=1); continue
                        nx = re.match(r'\s*\.?\s*(?:et\s+)?(?:' + LCS.pattern + '|' + TRIPLE.pattern + r')', rest)
                        if nx:
                            gs = [x for x in nx.groups() if x is not None][:3]
                            loci.append('%s.%d.%d' % (roman(num(gs[0])), num(gs[1]), num(gs[2]))); rest = rest[nx.end():]; continue
                        break
                loci = list(dict.fromkeys(loci))
                bad = [x for x in loci if x not in SRC[src]]
                if bad: out.append(dict(rec, skip='no such § in the edition: %s' % ', '.join(bad), src=src)); continue
                last[auth] = (src, loci[0])
                out.append(dict(rec, src=src, loci=loci))
    return out
C = citations()
for i, c in enumerate(C): c['key'] = 'C%03d' % i
def covered():
    """(unit, src, source unit) of the rows the passes hold, and the DJN S rows of eight words or more."""
    cov = set()
    for k, t in TID.items():
        f = os.path.join(ROOT, 'editions', ED, 'passes', t + '.json')
        if os.path.exists(f):
            for r in json.load(open(f))['rows']:
                if r.get('step') in ('S', 'F') and r.get('toUnit'): cov.add((r['unit'], k, r['toUnit']))
    f = os.path.join(WORK, 'j16', 'reuse_djn', 'rows_S.json')
    if os.path.exists(f):
        for r in json.load(open(f)):
            if r['matched'] >= 8: cov.add((r['unit'], 'DJN', r['toUnit']))
    return cov
if MODE == 'list':
    cov = covered(); st = collections.Counter()
    for c in C:
        if 'skip' in c: st['skip: ' + c['skip'].split(':')[0]] += 1; print('SKIP', c['key'], c['unit'], c['part'], '|', c['raw'][:90], '|', c['skip']); continue
        cv = [x for x in c['loci'] if (c['unit'], c['src'], x) in cov]
        st['covered' if cv else 'to read ' + c['src']] += 1
        print('COV ' if cv else 'READ', c['key'], c['unit'], c['part'], c['src'], c['loci'], '|', c['raw'][:90])
    print(dict(st))
    sys.exit()
def cap(t, n): return t if len(t) <= n else t[:n] + ' [... cut]'
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
TITLE = {'JBP': 'Grotius, De iure belli ac pacis (Amsterdam 1646)', 'OFF': 'Pufendorf, De officio hominis et civis (Lund 1673)', 'DJN': 'Pufendorf, De iure naturae et gentium (Amsterdam 1688)'}
if MODE == 'batches':
    D = sys.argv[2]; os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True); cov = covered()
    todo = [c for c in C if 'skip' not in c and not any((c['unit'], c['src'], x) in cov for x in c['loci'])]
    per = -(-len(todo) // -(-len(todo) // 20))   # batches of 20 or fewer, evenly filled
    for b in range(0, len(todo), per):
        its = todo[b:b + per]; name = 'c%03d' % (b // per); o = []
        for c in its:
            t = part_text(c['unit'], c['part']); a = c['at']; e = a + len(c['name'])
            ctx = t[max(0, a - 700):a] + '[[' + t[a:e] + ']]' + t[e:e + 300]
            o.append('=============== ITEM %s: Heineccius %s, %s ===============\nCITATION: %s\nHEINECCIUS (the name in [[ ]], with its context):\n%s\n' % (
                c['key'], c['unit'], 'text' if c['part'] == 't' else 'note', c['raw'][:90].strip(), ctx))
            for x in c['loci']:
                s = SRC[c['src']][x]
                o.append('--- CITED § %s %s ---\n%s\n' % (TITLE[c['src']], x, cap(s.get('text', ''), 6000)))
                if c['src'] == 'JBP' and s.get('notes'):
                    o.append("[Grotius's notes to the §] %s\n" % cap(' | '.join(n['text'] for n in s['notes']), 2000))
        open('%s/in/%s.txt' % (D, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (D, name), 'w'), ensure_ascii=False)
    print(len(todo), 'citations;', (len(todo) + per - 1) // per, 'batches', dict(collections.Counter(c['src'] for c in todo)))
    sys.exit()
D, DATE = sys.argv[2:4]
ins = {c['key']: c for f in sorted(glob.glob(D + '/in/c*.json')) for c in json.load(open(f))}
V = [v for f in sorted(glob.glob(D + '/out/c*.json')) for v in json.load(open(f)).get('items', [])]
LABELS = {'verbatim', 'close paraphrase', 'loose paraphrase', 'shared argument', 'citation'}
kept = {}
for k, t in TID.items():
    f = os.path.join(ROOT, 'editions', ED, 'passes', t + '.json')
    if os.path.exists(f): kept[k] = {(r['unit'], r.get('toUnit')) for r in json.load(open(f))['rows'] if r.get('step') != 'C'}
rows, st = collections.defaultdict(list), collections.Counter()
order = {u['id']: i for i, u in enumerate(T)}
for v in V:
    c = ins.get(v.get('key'))
    if not c: st['unknown key'] += 1; continue
    if v.get('verdict') != 'row': st['none'] += 1; continue
    loc = v.get('cited') or c['loci'][0]
    if loc not in c['loci']: loc = c['loci'][0]
    if (c['unit'], loc) in kept.get(c['src'], set()): st['covered by an S or F row'] += 1; continue
    t = part_text(c['unit'], c['part']); a = find(t, v.get('heineccius_passage', ''))
    s = SRC[c['src']][loc]; stext = s.get('text', ''); b = find(stext, v.get('source_passage', ''))
    if not a: st['Heineccius passage not found'] += 1; print('not found (H):', c['key'], v.get('heineccius_passage', '')[:80]); continue
    if not b: st['source passage not found'] += 1; print('not found (S):', c['key'], loc, v.get('source_passage', '')[:80]); continue
    lab = (v.get('label') or 'citation').lower(); lab = lab if lab in LABELS else 'citation'
    conf = round(min(0.95, max(0.3, float(v.get('confidence', 0.5)))), 2)
    rows[c['src']].append({'unit': c['unit'], 'at': [[c['part'], a[0], a[1]]], 'family': 'G' if c['src'] == 'JBP' else 'P', 'work': WORKN[c['src']],
                           'locus': loc, 'page': '', 'inNote': c['part'] != 't', 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible',
                           'step': 'C', 'passage': t[a[0]:a[1]], 'source': stext[b[0]:b[1]], 'toUnit': loc,
                           'reason': (v.get('reason') or '').strip(), 'links': [], 'citation': c['raw'][:60].strip()})
    st['row ' + c['src']] += 1
print(dict(st), {k: (len(r), dict(collections.Counter(x['label'] for x in r))) for k, r in rows.items()})
if '--write' in sys.argv:
    STEP = ("Heineccius's citations of a place (book, chapter and §) that no shared-wording row covers, each read against the cited § by Claude Sonnet "
            "(tools/transcription/hei_cite.py, LEAN_CITE_PROMPT_HEI.md): the source passage he cites, or his wording where he quotes or paraphrases it")
    for k, t in TID.items():
        f = os.path.join(ROOT, 'editions', ED, 'passes', t + '.json')
        if not os.path.exists(f): continue
        P = json.load(open(f)); P['rows'] = [r for r in P['rows'] if r.get('step') != 'C']
        rs = sorted(rows.get(k, []), key=lambda r: (order[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
        P['rows'] += [dict({'id': BASE[k] + i}, **r) for i, r in enumerate(rs)]
        P['table']['steps'] = {s: v for s, v in P['table']['steps'].items() if s != 'C'} | ({'C': STEP} if rs else {})
        json.dump(P, open(f, 'w'), ensure_ascii=False, indent=1)
    print('written')
