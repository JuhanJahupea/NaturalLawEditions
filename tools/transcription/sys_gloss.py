# sys_gloss.py batches <dir> | merge <dir> <date>: English glosses of the Latin and Greek in Hutcheson's A System of Moral Philosophy (1755),
# in the text and the notes, as tools/transcription/jbp_gloss.py does for the Greek in the Latin editions. Prompt: GLOSS_PROMPT_SYS.md.
#  - Greek: every run of three Greek letters or more (spaces, accents and punctuation inside).
#  - Latin: a run of words that stand in the Latin texts of the collection (Cicero and Seneca, work/latlib/segments.json; the Latin
#    editions) and not in its English texts (the English layers of the Latin editions), with ambiguous short words ("in", "a")
#    inside; at least two such Latin words of three letters or more. Capitalized words and book citations ("l. iii. c. 10") do not
#    start a run.
#  - batches: the runs, each with 150 characters before and 300 after, in batches of about 100 runs: <dir>/in/gNNN.txt and .json.
#  - merge: the translations (<dir>/out/gNNN.json) -> editions/hutcheson-system-1755/layers/glosses.json, placed by the run's offsets.
import sys, os, re, json, glob, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = sys.argv[sys.argv.index('--ed') + 1] if '--ed' in sys.argv else 'hutcheson-system-1755'   # --ed hutcheson-inquiry-1726: the Inquiry (1726), prompt GLOSS_PROMPT_INQ.md; --ed turnbull-principles-1740: Turnbull (1740), GLOSS_PROMPT_TUR.md; --ed fordyce-elements-1754: Fordyce (1754), GLOSS_PROMPT_FOR.md; --ed kames-essays-1779: Kames (1779), GLOSS_PROMPT_KAM.md; any other edition id: its prompt is named in editions/<id>/provenance/PLAN.md
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
G = r'[Ͱ-Ͽἀ-῿]'
GRUN = re.compile(r'(?:' + G + r'[Ͱ-Ͽἀ-῿̀-ͯ’᾽\'·;:,.\sòóàáèéìíùú]*)+')   # Latin letters with accents: misread Greek ones
def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('æ', 'ae').replace('œ', 'oe'))
    return ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')
def words(t): return [fold(w) for w in re.findall(r'[A-Za-zÀ-ÿæœ]+', t)]
def vocab():
    lat, en = collections.Counter(), collections.Counter()
    for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))): lat.update(words(s['text']))
    for ed in ('pufendorf-de-officio-1673', 'carmichael-supplementa-1724', 'hutcheson-institutio-1745', 'grotius-de-jure-belli-1646', 'heineccius-elementa-1738'):
        for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
            lat.update(words(u.get('text', ''))); [lat.update(words(n['text'])) for n in u.get('notes', [])]
        e = json.load(open(os.path.join(ROOT, 'editions', ed, 'layers', 'english.json')))['units']
        for v in e.values():
            en.update(words(' '.join(v.get('sents', [])))); en.update(words(' '.join(n for n in v.get('notes', []) if isinstance(n, str))))
    return lat, en
def runs():
    lat, en = vocab(); out = []
    def kind(w):
        f = fold(w)
        if lat[f] >= 2 and en[f] < 2: return 'L'
        if lat[f] >= 2: return 'A'
        if en[f] < 2: return 'U'    # in neither: kept inside a run, like an ambiguous word
        return 'E'
    for u in T['units']:
        if u['id'] in ('Subs', 'Tit', 'Cn'): continue
        parts = [('t', u.get('text', ''))] + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]
        for part, t in parts:
            for m in GRUN.finditer(t):
                s = m.group(); a = m.start() + len(s) - len(s.lstrip()); s = s.strip().rstrip(',:;·.').strip(); b = a + len(s)
                if len(re.findall(G, s)) < 3: continue
                out.append({'id': 'r%d' % len(out), 'unit': u['id'], 'part': part, 'at': [a, b], 'lang': 'grc', 'text': s, 'before': t[max(0, a - 150):a], 'after': t[b:b + 300]})
            toks = [(m.group(), m.start(), m.end()) for m in re.finditer(r'[A-Za-zÀ-ÿæœ]+', t)]
            k = 0
            while k < len(toks):
                w = toks[k][0]
                if kind(w) != 'L' or len(w) < 3 or w[0].isupper() and k > 0 and t[toks[k - 1][2]:toks[k][1]].strip() not in ('', '.', ','): k += 1; continue
                j = k; lastL = k; nL = 0
                while j < len(toks):
                    gap = t[toks[j - 1][2]:toks[j][1]] if j > k else ''
                    if j > k and re.search(r'[“”"()\[\]—;:]|\.\s', gap): break
                    kd = kind(toks[j][0])
                    if kd == 'E' and not (j > k and re.fullmatch(r'[a-z]{1,3}', toks[j][0]) and j + 1 < len(toks) and kind(toks[j + 1][0]) == 'L'): break
                    if kd == 'L': lastL = j; nL += len(toks[j][0]) >= 3
                    elif j - lastL > 2: break
                    j += 1
                if nL >= 2:
                    # back over ambiguous words before the first Latin one ("Bonum hoc, de quo")
                    f0 = k
                    while f0 > 0 and kind(toks[f0 - 1][0]) in 'AU' and not re.search(r'[“”"()\[\]—;:]|\.\s', t[toks[f0 - 1][2]:toks[f0][1]]) and \
                            not re.fullmatch(r'[a-z]{1,3}', toks[f0 - 1][0]) and toks[f0 - 1][0].lower() not in ('see', 'and', 'the', 'or', 'of'): f0 -= 1
                    a, b = toks[f0][1], toks[lastL][2]
                    out.append({'id': 'r%d' % len(out), 'unit': u['id'], 'part': part, 'at': [a, b], 'lang': 'la', 'text': t[a:b], 'before': t[max(0, a - 150):a], 'after': t[b:b + 300]})
                k = max(j, k + 1)
    # one run per stretch: Latin runs that overlap a Greek run go
    return out
mode, D = sys.argv[1], sys.argv[2]
if mode == 'batches':
    R = runs(); os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True); B = [[]]; size = 0
    for r in R:
        if len(B[-1]) >= 100 or size > 45000: B.append([]); size = 0
        B[-1].append(r); size += len(r['text']) + 450
    U = {u['id']: u for u in T['units']}
    def slash(r, t, off):
        # a paragraph, verse-line or letter break joins two words with no space in `text`: show it as " / " in the batch
        u = U[r['unit']]; pp = u.get('para') if r['part'] == 't' else u['notes'][int(r['part'][1:])].get('para')
        for p in sorted((p for p in pp or [] if off < p < off + len(t)), reverse=True): t = t[:p - off] + ' / ' + t[p - off:]
        return t
    for k, part in enumerate(B):
        txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', 'Latin' if r['lang'] == 'la' else 'Greek',
               slash(r, r['before'], r['at'][0] - len(r['before'])), 'LATIN' if r['lang'] == 'la' else 'GREEK', slash(r, r['text'], r['at'][0]), slash(r, r['after'], r['at'][1])) for r in part]
        open('%s/in/g%03d.txt' % (D, k), 'w').write('\n'.join(txt)); json.dump(part, open('%s/in/g%03d.json' % (D, k), 'w'), ensure_ascii=False)
    print(len(R), 'runs', dict(collections.Counter(r['lang'] for r in R)), len(B), 'batches')
else:
    DATE = sys.argv[3]; R = {r['id']: r for f in glob.glob(D + '/in/g*.json') for r in json.load(open(f))}
    order = {u['id']: i for i, u in enumerate(T['units'])}; items = []; st = collections.Counter()
    for f in sorted(glob.glob(D + '/out/g*.json')):
        for x in json.load(open(f)).get('glosses', []):
            r = R.get(x.get('id'))
            if not r or not (x.get('translation') or '').strip() or x.get('skip'): st['dropped'] += 1; continue
            g = {'unit': r['unit'], 'at': [[r['part'], r['at'][0], r['at'][1]]], 'lang': r['lang'], 'text': r['text'], 'translation': x['translation'].strip()}
            src = (x.get('source') or '').strip()
            ctx = (r['before'] + r['after']).lower()
            # kept when the context names it: the first word cut to five letters, or any capitalized word cut to four
            # ("Virg.", "Horat.", "Aeneid. iv. 158" are how the authors cite)
            keys = [re.sub(r'[^a-z]', '', src.split()[0].lower())[:5]] + [w.lower()[:4] for w in re.findall(r'[A-Z][a-z]{3,}', src) if w not in ('Book', 'Books', 'Chapter', 'Line', 'Lines', 'Letter', 'Epistle', 'Part')] if src else []
            if src and any(k and k in ctx for k in keys): g['source'] = src
            elif src: st['source not in context'] += 1
            if x.get('note'): g['note'] = x['note']
            items.append(g); st['kept ' + r['lang']] += 1
    items.sort(key=lambda g: (order[g['unit']], g['at'][0][0] != 't', g['at'][0][0], g['at'][0][1]))
    for i, g in enumerate(items): g['id'] = 'g%d' % (i + 1)
    items = [dict({'id': g.pop('id')}, **g) for g in items]
    def langs(items):
        N = {'la': 'Latin', 'grc': 'Greek', 'fr': 'French', 'it': 'Italian', 'de': 'German', 'es': 'Spanish', 'he': 'Hebrew'}
        ls = [N.get(c, c) for c in sorted({g['lang'] for g in items}, key=lambda c: ('la', 'fr', 'it', 'es', 'de', 'grc', 'he').index(c) if c in N else 99)]
        return ' and '.join(ls) if len(ls) < 3 else ', '.join(ls[:-1]) + ' and ' + ls[-1]
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'glosses', 'kind': 'glosses', 'date': DATE,
         'description': 'English translations of the %s in the text and the notes. ' % langs(items) +
                        'at: the passage in the unit (part, start, end); lang: ISO 639 code; text: the passage; translation: English; source: the author and work, '
                        'where %s names them; note: a doubtful reading. Found by script (tools/transcription/sys_gloss.py); translated by Claude Sonnet; not checked by hand.' % {'turnbull': 'Turnbull', 'fordyce': 'Fordyce', 'kames': 'Kames', 'millar': 'Millar', 'delolme': 'De Lolme', 'mackintosh': 'Mackintosh', 'aurelius': 'the translators', 'pufendorf': 'Pufendorf'}.get(ED.split('-')[0], 'Hutcheson'), 'items': items}
    os.makedirs(os.path.join(ROOT, 'editions', ED, 'layers'), exist_ok=True)
    json.dump(L, open(os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(dict(st), 'missing', len(set(R) - {x.get('id') for f in glob.glob(D + '/out/g*.json') for x in json.load(open(f)).get('glosses', [])}))
