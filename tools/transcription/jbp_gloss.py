# jbp_gloss.py batches <dir> | merge <dir> <date> [--ed <edition id>]: English glosses of the Greek in Grotius, De iure belli ac pacis (1646),
#  or in another Latin edition of the collection (--ed heineccius-elementa-1738, prompt GLOSS_PROMPT_HEI.md; --ed cumberland-de-legibus-1672,
#  GLOSS_PROMPT_CUM.md; --ed carmichael-supplementa-1724, GLOSS_PROMPT_CAR.md; --ed pufendorf-elementorum-1672, GLOSS_PROMPT_ELE.md;
#  --ed hutcheson-institutio-1745, GLOSS_PROMPT_HUT.md; --ed thomasius-institutiones-1688, GLOSS_PROMPT_THO.md; --ed grotius-de-jure-praedae-1605
#  and --ed grotius-mare-liberum-1609, GLOSS_PROMPT_PRAEDAE.md; --ed pufendorf-de-habitu-1687, GLOSS_PROMPT_HAB.md; --ed pufendorf-jus-feciale-1695, GLOSS_PROMPT_JFD.md;
#  --ed hutcheson-logicae-compendium-1778, hutcheson-synopsis-metaphysicae-1744 and hutcheson-de-socialitate-1756, GLOSS_PROMPT_HUTLAT.md;
#  --ed one of the six Thomasius essays (thomasius-an-haeresis-1697 and others), GLOSS_PROMPT_THOESS.md; --ed grotius-de-veritate-1724,
#  GLOSS_PROMPT_VER.md).
#  - batches: every run of Greek (three Greek letters or more; spaces, accents and punctuation inside) in the text and the notes of
#    each unit, with the 300 characters after it (where Grotius usually gives his own Latin version), in batches of about 100 runs:
#    <dir>/in/gNNN.txt and <dir>/in/gNNN.json (the runs). Prompt: GLOSS_PROMPT_JBP.md.
#  - merge: the translations (<dir>/out/gNNN.json) into editions/grotius-de-jure-belli-1646/layers/glosses.json, placed by the
#    run's offsets. A source is kept only if the first five letters of its first word stand in the run's context.
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = sys.argv[sys.argv.index('--ed') + 1] if '--ed' in sys.argv else 'grotius-de-jure-belli-1646'
LEAD = {'grotius-de-jure-belli-1646': 'Grotius gives his own Latin version after most Greek passages. ',
        'heineccius-elementa-1738': 'Heineccius often gives a Latin version after the Greek. ',
        'cumberland-de-legibus-1672': 'Cumberland sometimes gives a Latin version after the Greek. ',
        'carmichael-supplementa-1724': 'Pufendorf and Carmichael sometimes give a Latin version after the Greek. ',
        'pufendorf-elementorum-1672': 'Pufendorf sometimes gives a Latin version after the Greek. ',
        'hutcheson-institutio-1745': 'Hutcheson sometimes gives a Latin version after the Greek. ',
        'thomasius-institutiones-1688': 'Thomasius sometimes gives a Latin version after the Greek. ',
        'grotius-de-jure-praedae-1605': 'Grotius often gives his own Latin version after the Greek. ',
        'grotius-mare-liberum-1609': 'Grotius often gives his own Latin version after the Greek. ',
        'pufendorf-de-habitu-1687': 'Pufendorf usually explains the Greek words of the New Testament he discusses. ',
        'pufendorf-jus-feciale-1695': 'Pufendorf usually explains the Greek words of the New Testament he discusses. ',
        'hutcheson-logicae-compendium-1778': 'Hutcheson usually gives the Latin term beside the Greek. ',
        'hutcheson-synopsis-metaphysicae-1744': 'Hutcheson usually gives the Latin term beside the Greek. ',
        'hutcheson-de-socialitate-1756': 'Hutcheson usually gives the Latin term beside the Greek. ',
        'thomasius-historie-naturrecht-1707': 'Thomasius sometimes gives a German version after the Greek. ',
        'thomasius-mitteldingen-1705': 'Thomasius sometimes gives a German version after the Greek. ',
        'thomasius-kirchengehen-1725': 'Thomasius sometimes gives a German version after the Greek. ',
        'thomasius-religionssachen-1724': 'Thomasius sometimes gives a German version after the Greek. ',
        'thomasius-an-haeresis-1697': 'Thomasius sometimes gives a Latin version after the Greek. ',
        'thomasius-de-crimine-magiae-1701': 'Thomasius sometimes gives a Latin version after the Greek. ',
        'grotius-de-veritate-1724': 'Grotius and Le Clerc often give a Latin version after the Greek. '}
SRC = {'grotius-de-jure-belli-1646': 'Grotius', 'heineccius-elementa-1738': 'Heineccius', 'cumberland-de-legibus-1672': 'Cumberland', 'carmichael-supplementa-1724': 'Carmichael', 'pufendorf-elementorum-1672': 'Pufendorf', 'hutcheson-institutio-1745': 'Hutcheson', 'thomasius-institutiones-1688': 'Thomasius', 'grotius-de-jure-praedae-1605': 'Grotius', 'grotius-mare-liberum-1609': 'Grotius', 'pufendorf-de-habitu-1687': 'Pufendorf', 'pufendorf-jus-feciale-1695': 'Pufendorf', 'hutcheson-logicae-compendium-1778': 'Hutcheson', 'hutcheson-synopsis-metaphysicae-1744': 'Hutcheson', 'hutcheson-de-socialitate-1756': 'Hutcheson', 'grotius-de-veritate-1724': 'Grotius'}
SRC.update({e: 'Thomasius' for e in LEAD if e.startswith('thomasius-') and e != 'thomasius-institutiones-1688'})
LANGNAME = {'de': 'German'}.get(json.load(open(os.path.join(ROOT, 'editions', ED, 'edition.json'))).get('lang'), 'Latin')
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
G = r'[Ͱ-Ͽἀ-῿]'
RUN = re.compile(r'(?:' + G + r'[Ͱ-Ͽἀ-῿̀-ͯ’᾽\'·;:,.\s{}]*)+')   # braces: supplied letters inside a word
def runs():
    out = []
    for u in T['units']:
        parts = [('t', u.get('text', ''))] + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]
        for part, t in parts:
            for m in RUN.finditer(t):
                s = m.group(); a = m.start() + len(s) - len(s.lstrip()); s = s.strip().rstrip(',:;·.').strip(); b = a + len(s)
                if len(re.findall(G, s)) < 3: continue
                assert t[a:b] == s
                out.append({'id': 'r%d' % len(out), 'unit': u['id'], 'part': part, 'at': [a, b], 'text': s, 'before': t[max(0, a - 150):a], 'after': t[b:b + 300]})
    return out
mode, D = sys.argv[1], sys.argv[2]
if mode == 'batches':
    R = runs(); os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True); B = [[]]; size = 0
    for r in R:
        if len(B[-1]) >= 100 or size > 45000: B.append([]); size = 0
        B[-1].append(r); size += len(r['text']) + 450
    for k, part in enumerate(B):
        txt = ['RUN %s | %s %s\nBEFORE: ...%s\nGREEK: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', r['before'], r['text'], r['after']) for r in part]
        open('%s/in/g%03d.txt' % (D, k), 'w').write('\n'.join(txt)); json.dump(part, open('%s/in/g%03d.json' % (D, k), 'w'), ensure_ascii=False)
    print(len(R), 'runs', len(B), 'batches')
else:
    DATE = sys.argv[3]; R = {r['id']: r for f in glob.glob(D + '/in/g*.json') for r in json.load(open(f))}
    order = {u['id']: i for i, u in enumerate(T['units'])}; items = []; st = collections.Counter()
    for f in sorted(glob.glob(D + '/out/g*.json')):
        for x in json.load(open(f)).get('glosses', []):
            r = R.get(x.get('id'))
            if not r or not (x.get('translation') or '').strip(): st['dropped'] += 1; continue
            g = {'unit': r['unit'], 'at': [[r['part'], r['at'][0], r['at'][1]]], 'lang': 'grc', 'text': r['text'], 'translation': x['translation'].strip()}
            src = (x.get('source') or '').strip()
            w = re.findall(r'[a-z]+', src.lower())   # the first word with letters; after a book number ("1 Timothy") its first 3 letters
            key = (w[0][:3] if re.match(r'\d', src) else w[0][:5]) if w else ''
            if src and key and key in (r['before'] + r['after']).lower(): g['source'] = src
            elif src: st['source not in context'] += 1
            if x.get('note'): g['note'] = x['note']
            items.append(g); st['kept'] += 1
    items.sort(key=lambda g: (order[g['unit']], g['at'][0][0] != 't', g['at'][0][0], g['at'][0][1]))
    for i, g in enumerate(items): g['id'] = 'g%d' % (i + 1)
    items = [dict({'id': g.pop('id')}, **g) for g in items]
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'glosses', 'kind': 'glosses', 'date': DATE,
         'description': "English translations of the Greek in the %s, in the text and the notes. " % LANGNAME + LEAD[ED] +
                        'at: the passage in the unit (part, start, end); lang: ISO 639 code; text: the passage; translation: English; source: the author and work, '
                        'where %s names them; note: a doubtful reading. Found by script; translated by Claude Sonnet; not checked by hand.' % SRC[ED], 'items': items}
    json.dump(L, open(os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(dict(st), 'missing', len(set(R) - {x.get('id') for f in glob.glob(D + '/out/g*.json') for x in json.load(open(f)).get('glosses', [])}))
