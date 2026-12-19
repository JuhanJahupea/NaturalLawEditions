# culverwell_gloss.py batches <dir> | merge <dir> <date>: English glosses of the Latin, Greek and Hebrew in Culverwell's Discourse of the
# Light of Nature (1652), as tools/transcription/sys_gloss.py does for Hutcheson's System. Prompt: GLOSS_PROMPT_CULVERWELL.md.
#  - Greek: every run of three Greek letters or more (spaces, accents and punctuation inside). Hebrew: every run of Hebrew letters
#    (one gap, G66, is Arabic in Hebrew letters).
#  - Latin: as sys_gloss.py, with Culverwell's own roman (not italic) words counted as English, since he sets his Latin in italics.
#  - batches: the runs, each with 150 characters before and 300 after, in batches of about 100 runs: <dir>/in/gNNN.txt and .json.
#  - merge: the translations (<dir>/out/gNNN.json) -> editions/culverwell-light-of-nature-1652/layers/glosses.json, placed by offsets.
import sys, os, re, json, glob, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'culverwell-light-of-nature-1652'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
G = r'[Ͱ-Ͽἀ-῿]'
GRUN = re.compile(r'(?:' + G + r'[Ͱ-Ͽἀ-῿̀-ͯ’᾽\'·;:,.\s]*)+')
H = r'[\u0590-\u05ff]'
HRUN = re.compile(r'(?:' + H + r'[\u0590-\u05ff\'׳״,.:\s]*)+')
def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('æ', 'ae').replace('œ', 'oe'))
    return ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')
def words(t): return [fold(w) for w in re.findall(r'[A-Za-zÀ-ÿæœ]+', t)]
def vocab():
    lat, en = collections.Counter(), collections.Counter()
    for s in json.load(open(os.path.join(WORK, 'latlib', 'segments.json'))): lat.update(words(s['text']))
    for ed in ('pufendorf-de-officio-1673', 'carmichael-supplementa-1724', 'hutcheson-institutio-1745', 'grotius-de-jure-belli-1646',
               'heineccius-elementa-1738', 'suarez-de-legibus-1612'):
        for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']:
            lat.update(words(u.get('text', ''))); [lat.update(words(n['text'])) for n in u.get('notes', [])]
        p = os.path.join(ROOT, 'editions', ed, 'layers', 'english.json')
        if os.path.exists(p):
            for v in json.load(open(p))['units'].values():
                en.update(words(' '.join(v.get('sents', [])))); en.update(words(' '.join(n for n in v.get('notes', []) if isinstance(n, str))))
    for u in T['units']:
        t = u['text']; it = u.get('i', []); last = 0
        for a, b in it: en.update(words(t[last:a])); last = b
        en.update(words(t[last:]))
    return lat, en
def runs():
    lat, en = vocab(); out = []
    def kind(w):
        f = fold(w)
        if lat[f] >= 2 and en[f] < 2: return 'L'
        if lat[f] >= 2: return 'A'
        if en[f] < 2: return 'U'
        return 'E'
    def add(u, a, b, lang, t):
        out.append({'id': 'r%d' % len(out), 'unit': u['id'], 'part': 't', 'at': [a, b], 'lang': lang, 'text': t[a:b], 'before': t[max(0, a - 150):a], 'after': t[b:b + 300]})
    for u in T['units']:
        t = u['text']
        for rx, lang, need in ((GRUN, 'grc', 3), (HRUN, 'he', 1)):
            for m in rx.finditer(t):
                s = m.group(); a = m.start() + len(s) - len(s.lstrip()); s = s.strip().rstrip(',:;·.').strip(); b = a + len(s)
                if len(re.findall(G if lang == 'grc' else H, s)) >= need: add(u, a, b, lang, t)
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
                f0 = k
                while f0 > 0 and kind(toks[f0 - 1][0]) in 'AU' and not re.search(r'[“”"()\[\]—;:]|\.\s', t[toks[f0 - 1][2]:toks[f0][1]]) and \
                        not re.fullmatch(r'[a-z]{1,3}', toks[f0 - 1][0]) and toks[f0 - 1][0].lower() not in ('see', 'and', 'the', 'or', 'of'): f0 -= 1
                add(u, toks[f0][1], toks[lastL][2], 'la', t)
            k = max(j, k + 1)
    return out
# corrections after the readers: r840 is the Greek of gap G512, whose last word the errata of 1652 correct (ποκοὶ r. ἀσκοί, erratum 18)
FIX = {'r840': {'text': 'κενέης οἰήσιος ἔμπλεοὶ ἀσκοί', 'translation': 'wineskins full of empty conceit',
                'note': "Timon of Phlius on the dogmatic philosophers (κενεῆς οἰήσιος ἔμπλεοι ἀσκοί). The print has ποκοὶ; the errata of 1652 read ἀσκοί."}}
NAME = {'la': ('Latin', 'LATIN'), 'grc': ('Greek', 'GREEK'), 'he': ('Hebrew', 'HEBREW')}
mode, D = sys.argv[1], sys.argv[2]
if mode == 'batches':
    R = runs(); os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True); B = [[]]; size = 0
    for r in R:
        if len(B[-1]) >= 100 or size > 45000: B.append([]); size = 0
        B[-1].append(r); size += len(r['text']) + 450
    for k, part in enumerate(B):
        txt = ['RUN %s | %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], NAME[r['lang']][0], r['before'], NAME[r['lang']][1], r['text'], r['after']) for r in part]
        open('%s/in/g%03d.txt' % (D, k), 'w').write('\n'.join(txt)); json.dump(part, open('%s/in/g%03d.json' % (D, k), 'w'), ensure_ascii=False)
    print(len(R), 'runs', dict(collections.Counter(r['lang'] for r in R)), len(B), 'batches')
else:
    DATE = sys.argv[3]; R = {r['id']: r for f in glob.glob(D + '/in/g*.json') for r in json.load(open(f))}
    order = {u['id']: i for i, u in enumerate(T['units'])}; items = []; st = collections.Counter()
    for f in sorted(glob.glob(D + '/out/g*.json')):
        for x in json.load(open(f)).get('glosses', []):
            r = R.get(x.get('id'))
            if r and r['id'] in FIX: r = dict(r, text=FIX[r['id']]['text']); x = dict(x, **{k: v for k, v in FIX[r['id']].items() if k != 'text'})
            if not r or not (x.get('translation') or '').strip() or x.get('skip'): st['dropped'] += 1; continue
            g = {'unit': r['unit'], 'at': [[r['part'], r['at'][0], r['at'][1]]], 'lang': x.get('lang') or r['lang'], 'text': r['text'], 'translation': x['translation'].strip()}
            src = (x.get('source') or '').strip()
            if src and re.sub(r'[^a-z]', '', src.split()[0].lower())[:5] in (r['before'] + r['after']).lower(): g['source'] = src
            elif src: st['source not in context'] += 1
            if x.get('note'): g['note'] = x['note']
            items.append(g); st['kept ' + g['lang']] += 1
    items.sort(key=lambda g: (order[g['unit']], g['at'][0][1], -g['at'][0][2]))
    keep = []
    for g in items:
        if keep and keep[-1]['unit'] == g['unit'] and g['at'][0][1] < keep[-1]['at'][0][2]: st['overlap'] += 1; continue
        keep.append(g)
    items = [dict({'id': 'g%d' % (i + 1)}, **g) for i, g in enumerate(keep)]
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'glosses', 'kind': 'glosses', 'date': DATE,
         'description': 'English translations of the Latin, Greek and Hebrew in the text. '
                        'at: the passage in the unit (part, start, end); lang: ISO 639 code; text: the passage; translation: English; source: the author and work, '
                        'where Culverwell names them; note: a doubtful reading. Found by script (tools/transcription/culverwell_gloss.py); translated by Claude Sonnet; not checked by hand.', 'items': items}
    json.dump(L, open(os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    p = os.path.join(ROOT, 'editions', ED, 'edition.json'); E = json.load(open(p))
    E['layers'] = [l for l in E['layers'] if l['id'] != 'glosses'] + [{'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations',
        'default': True, 'tooltip': 'English translations of the Latin, Greek and Hebrew, by Claude Sonnet. Dotted underline in the text: hover to read; the list follows each section.'}]
    json.dump(E, open(p, 'w'), ensure_ascii=False, indent=1)
    print(dict(st), 'missing', len(set(R) - {x.get('id') for f in glob.glob(D + '/out/g*.json') for x in json.load(open(f)).get('glosses', [])}))
