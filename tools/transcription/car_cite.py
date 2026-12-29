# car_cite.py list | batches <dir> | write <dir> <date> [--write]: citation rows of Carmichael's Supplementa et observationes
# on Pufendorf's De officio (Edinburgh 1724): his citations of a place in Pufendorf's De iure naturae et gentium (DJN, the
# Amsterdam 1688 edition of the collection), read against the cited place. Modelled on tools/transcription/hei_cite.py.
#  - The citations: in Carmichael's own words (the dedication, his preface, Supplementa I-IV, the Appendix and every
#    observation), each "J. N. & G." ("de J. N. & G.", "in J. N. & G."), "de Jure Naturæ & Gentium" and "majoris Operis" (the
#    larger work) followed by a place: "Lib. II. Cap. IV. § 4.", "L. VIII. C. VII. § 2.", "Lib. III. Cap. ult." (the last
#    chapter of the book), "h. t. § 5." (hoc titulo: the chapter of DJN that the chapter of De officio under comment abridges;
#    the transcription often reads "b. t."), "d. Cap. § 9." (the chapter cited before), "l. c." and "dicto loco" (the place cited
#    before). "§§ 1. & 2." gives two §§, "& seqq." adds the next §, "§ ult." is the last § of the chapter. A place given to the
#    chapter only is read against the whole chapter (its heading and each §, cut). Left out: Wernher's Elementa ("Elem. J. N.
#    & G."), the English epitome of the work (II.9.5), Barbeyrac's notes and additions on the place ("a Cl. Barbeyracio, in J. N.
#    & G. b. t."), the title alone (Praef.2). A second citation of the same place in the same part is one item.
#  - HT: the DJN chapter of each De officio chapter cited "h. t.": the chapter that holds most of the DJN units named by the rows
#    of De officio's table on Barbeyrac's French (reuse/pufendorf-de-officio-1673__pufendorf-barbeyrac-1734.json, `repeats`), each
#    checked against the chapter titles. OVERRIDE: the places the patterns cannot read.
#  - batches: every citation, 12 a batch or fewer, for Claude Sonnet (LEAN_CITE_PROMPT_CAR.md): Carmichael's context (700
#    characters before the citation, 300 after) and the cited §§ (the text cut at 6,000 characters) or, for a chapter, its heading
#    and each § (side title and the first 900 characters). <dir>/in/cNNN.txt and cNNN.json; the reader writes <dir>/out/cNNN.json.
#  - write: each verdict "row" becomes a row of step C in editions/carmichael-supplementa-1724/passes/pufendorf-de-jure-naturae-1688.json,
#    after the rows of car_merge.py --src DJN (run that first); rows of step C written before are replaced. The passages are placed
#    by tools/transcription/merge_find.py (the source passage in the text of the §, else in its side title). A C row on the same
#    unit and the same DJN § as a kept S row is left out: the S row covers the citation. Ids 12500 + n. Page: the DJN88 scan of
#    the source passage. Where the reader gives the chapter heading (II.4.0) for a citation of the whole chapter, the row points to
#    the chapter's first § and its source passage is the opening clause of that §: the viewer does not open a heading as the
#    target of a row, and tools/link_editions.py would point the row at the heading again.
import sys, os, re, json, glob, collections, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
from merge_find import find
ED = 'carmichael-supplementa-1724'; TO = 'pufendorf-de-jure-naturae-1688'; MODE = sys.argv[1]
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
U = {u['id']: u for u in T}
DJ = json.load(open(os.path.join(ROOT, 'editions', TO, 'text.json')))
DU = {u['id']: u for u in DJ['units']}; TITLES = DJ['titles']
WORKN = 'Pufendorf, De iure naturae et gentium (1688)'; BASE = 12500
PASS = os.path.join(ROOT, 'editions', ED, 'passes', TO + '.json')
OWN = ('Ded', 'Praef', 'S1', 'S2', 'S3', 'S4', 'App')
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
def parts(u): return ([('t', u.get('text', ''))] if u['div'] in OWN else []) + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]
def part_text(uid, part): return U[uid].get('text', '') if part == 't' else U[uid]['notes'][int(part[1:])]['text']
def secs(ch): return sorted((k for k in DU if re.match(re.escape(ch) + r'\.\d+$', k) and DU[k]['kind'] == 'section'), key=lambda k: int(k.split('.')[-1]))
def chapters(book): return sorted({k.rsplit('.', 1)[0] for k in DU if k.startswith(book + '.') and k.count('.') == 2}, key=lambda c: int(c.split('.')[1]))
HT = {'I.2': 'I.6', 'I.3': 'II.3', 'I.5': 'II.5', 'I.6': 'III.1', 'I.7': 'III.2', 'I.8': 'III.3', 'I.10': 'IV.1', 'I.11': 'IV.2', 'I.13': 'IV.13',
      'I.14': 'V.1', 'I.16': 'V.11', 'I.17': 'V.12', 'II.2': 'VI.1', 'II.3': 'VI.2', 'II.4': 'VI.3', 'II.5': 'VII.1', 'II.6': 'VII.2', 'II.7': 'VII.4',
      'II.8': 'VII.5', 'II.9': 'VII.6', 'II.10': 'VII.7', 'II.11': 'VII.9', 'II.12': 'VIII.1', 'II.13': 'VIII.3', 'II.14': 'VIII.4', 'II.15': 'VIII.5',
      'II.16': 'VIII.6', 'II.17': 'VIII.9'}
# places the patterns cannot read: (unit, part) -> (loci, chapter or None)
OVERRIDE = {('II.1.4', 'n0'): (['II.2.1'], None),            # "ab initio Cap. II. Lib. II. de J. N. & G.": the place stands before the name
            ('II.17.8', 'n3'): ([], 'VIII.10'),              # "aliud Caput de Pactis Regum promiscuis": the chapter named by its title
            ('II.18.15', 'n0'): (['VIII.12.8', 'VIII.12.9'], None)}   # "Cap. ult. §§ 8. & 9.": the last chapter of the work
MENTION = re.compile(r'J\.\s*N\.\s*(?:&|et)\s*G\.|[Dd]e\s+Jure\s+Natur(?:æ|ae)\s*(?:&|et)\s*Gentium|majoris\s+Operis')
N = r'([IVXLC]+|\d+|ult)'
LC = re.compile(r'^\W*(?:Lib|L)\.\s*' + N + r'\.?\s*(?:Cap|C)\.\s*' + N + r'\b\.?')
SECT = re.compile(r'^\s*[.,:;]?\s*§§?\s*' + N + r'\b\.?')
def chap_id(b, c):
    b = roman(num(b)); return chapters(b)[-1] if c == 'ult' else '%s.%d' % (b, num(c))
def citations():
    out = []; last = None
    for u in T:
        for part, t in parts(u):
            for m in MENTION.finditer(t):
                pre = t[max(0, m.start() - 60):m.start()]; win = t[m.end():m.end() + 140]
                rec = {'unit': u['id'], 'part': part, 'at': m.start(), 'end': m.end(), 'name': m.group(0), 'raw': t[m.start():m.end() + 70]}
                if re.search(r'Elem\.\s*$', pre): out.append(dict(rec, skip="another work (Wernher's Elementa)")); continue
                if re.search(r'Epitome', pre): out.append(dict(rec, skip='another work (the English epitome)')); continue
                if re.search(r'Barbeyra', pre[-40:]) and not re.search(r'Puffendorf|Auctor', pre[-40:]) or re.match(r'\W*subjungit\s+Cl\.\s*Barbeyra', win):
                    out.append(dict(rec, skip="Barbeyrac's note or addition on the place")); continue
                loci, chap, end = [], None, None
                if (u['id'], part) in OVERRIDE: loci, chap = OVERRIDE[(u['id'], part)]; end = 0
                elif re.search(r'dicto\s+loco\s*$', pre) or re.match(r'\W*l\.\s*c\.', win):
                    if not last: out.append(dict(rec, skip='no place before "l. c."')); continue
                    loci, chap = list(last[0]), last[1]; end = 0
                else:
                    l = LC.match(win); ht = re.match(r'^\W*[hb]\.\s*t\.', win); dc = re.match(r'^\W*d\.\s*Cap\.', win)
                    if l: c = chap_id(l.group(1), l.group(2)); end = l.end()
                    elif ht:
                        dch = '.'.join(u['id'].split('.')[:2])
                        if dch not in HT: out.append(dict(rec, skip='"h. t." in a chapter of De officio with no single DJN chapter (%s)' % dch)); continue
                        c = HT[dch]; end = ht.end()
                    elif dc and last: c = last[2]; end = dc.end()
                    else: out.append(dict(rec, skip='no place')); continue
                    if c not in TITLES or not secs(c): out.append(dict(rec, skip='no such chapter in the edition: %s' % c)); continue
                    rest = win[end:]; s = SECT.match(rest)
                    if s:
                        ss = secs(c); first = ss[-1] if s.group(1) == 'ult' else '%s.%d' % (c, num(s.group(1))); loci = [first]; rest = rest[s.end():]
                        while True:
                            et = re.match(r'\s*(?:&|,)\s*(\d+|[IVXLC]+)\b\.?(?!\s*(?:Cap|Lib)\.)', rest)
                            if et: loci.append('%s.%d' % (c, num(et.group(1)))); rest = rest[et.end():]; continue
                            if re.match(r'\s*&?\s*seqq?', rest): loci.append('%s.%d' % (c, int(loci[-1].split('.')[-1]) + 1)); break
                            break
                    else: chap = c
                bad = [x for x in loci if x not in DU]
                if bad: out.append(dict(rec, skip='no such § in the edition: %s' % ', '.join(bad))); continue
                if chap is None and not loci: out.append(dict(rec, skip='no place')); continue
                ch = chap or loci[0].rsplit('.', 1)[0]; last = (loci, chap, ch)
                if any(o['unit'] == u['id'] and o['part'] == part and o.get('loci') == loci and o.get('chapter') == chap for o in out):
                    out.append(dict(rec, skip='the same place again in the same part')); continue
                out.append(dict(rec, loci=loci, chapter=chap))
    return out
C = citations()
for i, c in enumerate(C): c['key'] = 'C%03d' % i
def where(c): return c['chapter'] or ', '.join(c['loci'])
if MODE == 'list':
    st = collections.Counter()
    for c in C:
        if 'skip' in c: st['skip: ' + c['skip'].split('(')[0].strip()] += 1; print('SKIP', c['key'], c['unit'], c['part'], '|', c['raw'][:80], '|', c['skip']); continue
        st['chapter' if c['chapter'] else '§'] += 1
        print('READ', c['key'], c['unit'], c['part'], where(c), '|', c['raw'][:80])
    print(dict(st))
    sys.exit()
def cap(t, n): return t if len(t) <= n else t[:n] + ' [... cut]'
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
TITLE = 'Pufendorf, De iure naturae et gentium (Amsterdam 1688)'
if MODE == 'batches':
    D = sys.argv[2]; os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True)
    todo = [c for c in C if 'skip' not in c]
    per = -(-len(todo) // -(-len(todo) // 12))   # batches of 12 or fewer, evenly filled
    for b in range(0, len(todo), per):
        its = todo[b:b + per]; name = 'c%03d' % (b // per); o = []
        for c in its:
            t = part_text(c['unit'], c['part']); a, e = c['at'], c['end']
            ctx = t[max(0, a - 700):a] + '[[' + t[a:e] + ']]' + t[e:e + 300]
            o.append('=============== ITEM %s: Carmichael %s, %s ===============\nCITATION: %s\nCARMICHAEL (the name of the work in [[ ]], with its context):\n%s\n' % (
                c['key'], c['unit'], 'text' if c['part'] == 't' else 'observation %d (%s)' % (int(c['part'][1:]), U[c['unit']]['notes'][int(c['part'][1:])]['mark']),
                c['raw'][:90].strip(), ctx))
            if c['chapter']:
                h = c['chapter'] + '.0'
                o.append('--- CITED CHAPTER %s %s: the heading (%s) and each § (side title, then the text cut at 900 characters) ---\n%s\n' % (
                    TITLE, c['chapter'], h, DU[h]['text'] if h in DU else TITLES.get(c['chapter'], '')))
                for x in secs(c['chapter']):
                    o.append('[%s] (side title: %s) %s\n' % (x, DU[x].get('margin', ''), cap(DU[x].get('text', ''), 900)))
            for x in c['loci']:
                o.append('--- CITED § %s %s (chapter: %s) ---\n(side title: %s) %s\n' % (TITLE, x, TITLES.get(x.rsplit('.', 1)[0], ''), DU[x].get('margin', ''), cap(DU[x].get('text', ''), 6000)))
        open('%s/in/%s.txt' % (D, name), 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (D, name), 'w'), ensure_ascii=False)
    print(len(todo), 'citations;', (len(todo) + per - 1) // per, 'batches;', sum(1 for c in todo if c['chapter']), 'to a chapter')
    sys.exit()
D, DATE = sys.argv[2:4]
ins = {c['key']: c for f in sorted(glob.glob(D + '/in/c*.json')) for c in json.load(open(f))}
V = [v for f in sorted(glob.glob(D + '/out/c*.json')) for v in json.load(open(f)).get('items', [])]
LABELS = {'verbatim', 'close paraphrase', 'loose paraphrase', 'shared argument', 'citation'}
P = json.load(open(PASS)) if os.path.exists(PASS) else None
if P is None and '--write' in sys.argv: sys.exit('no pass %s: run car_merge.py <dir> write <check dir> <date> --src DJN --write first' % PASS)
kept = {(r['unit'], r.get('toUnit')) for r in (P or {'rows': []})['rows'] if r.get('step') != 'C'}
def scan_of(uid, off):
    u = DU[uid]; sc = u['pages'][0]['scan'] if u.get('pages') else None
    for o, vol, scan, printed in u.get('pb', []):
        if o <= off: sc = scan
    return sc
rows, st = [], collections.Counter()
order = {u['id']: i for i, u in enumerate(T)}
for v in V:
    c = ins.get(v.get('key'))
    if not c: st['unknown key'] += 1; continue
    if v.get('verdict') != 'row': st['none'] += 1; continue
    loc = v.get('cited') or (c['loci'] or [c['chapter'] + '.0'])[0]
    ok = loc in c['loci'] or (c['chapter'] and loc in DU and loc.rsplit('.', 1)[0] == c['chapter'])
    if not ok: loc = (c['loci'] or [c['chapter'] + '.0'])[0]
    head = DU[loc]['kind'] == 'heading'
    if head: loc = secs(loc.rsplit('.', 1)[0])[0]   # the chapter as a whole: its first §
    if (c['unit'], loc) in kept: st['covered by an S row'] += 1; continue
    t = part_text(c['unit'], c['part']); a = find(t, v.get('carmichael_passage', ''))
    s = DU[loc]; stext = s.get('text', ''); src = stext
    if head:   # the opening clause of the first § (to the first . ; or : after 40 characters)
        m = re.search(r'^.{40,}?[.;:]', stext, re.S); b = [0, m.end() if m else min(len(stext), 200)]
    else: b = find(stext, v.get('source_passage', ''))
    if not b and s.get('margin'): src = s['margin']; b = find(src, v.get('source_passage', ''))
    if not a: st['Carmichael passage not found'] += 1; print('not found (C):', c['key'], v.get('carmichael_passage', '')[:80]); continue
    if not b: st['source passage not found'] += 1; print('not found (S):', c['key'], loc, v.get('source_passage', '')[:80]); continue
    lab = (v.get('label') or 'citation').lower(); lab = lab if lab in LABELS else 'citation'
    conf = round(min(0.95, max(0.3, float(v.get('confidence', 0.5)))), 2)
    rows.append({'unit': c['unit'], 'at': [[c['part'], a[0], a[1]]], 'family': 'P', 'work': WORKN, 'locus': loc,
                 'page': 'DJN88.s%d' % scan_of(loc, b[0] if src is stext else 0), 'inNote': c['part'] != 't', 'label': lab, 'confidence': conf,
                 'status': 'match' if conf >= 0.5 else 'possible', 'step': 'C', 'passage': t[a[0]:a[1]], 'source': src[b[0]:b[1]], 'toUnit': loc,
                 'reason': ((v.get('reason') or '').strip() + (" The citation names the whole chapter: the row points to its first §, since the viewer does not open a chapter heading." if head else '')).strip(),
                 'links': [], 'citation': c['raw'][:60].strip()})
    st['row'] += 1
print(dict(st), len(rows), dict(collections.Counter(x['label'] for x in rows)))
if '--write' in sys.argv:
    STEP = ("Carmichael's citations of a place (book and chapter, or book, chapter and §) in De iure naturae et gentium that no shared-wording row covers, "
            "each read against the cited place by Claude Sonnet (tools/transcription/car_cite.py, LEAN_CITE_PROMPT_CAR.md): the source passage he cites, "
            "or his wording where he quotes or paraphrases it")
    P['rows'] = [r for r in P['rows'] if r.get('step') != 'C']
    rs = sorted(rows, key=lambda r: (order[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
    P['rows'] += [dict({'id': BASE + i}, **r) for i, r in enumerate(rs)]
    P['table']['steps'] = {s: v for s, v in P['table']['steps'].items() if s != 'C'} | ({'C': STEP} if rs else {})
    if rs and 'citations' not in P['table']['description']:
        P['table']['description'] = P['table']['description'].replace(' De officio abridges', ' Also his citations of a place in it, read against the place. De officio abridges')
    json.dump(P, open(PASS, 'w'), ensure_ascii=False, indent=1)
    print('written')
