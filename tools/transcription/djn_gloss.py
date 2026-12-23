# djn_gloss.py batches <dir> | merge <dir> <date>: English glosses of the Greek in Pufendorf, De jure naturae et gentium (Amsterdam 1688),
# as tools/transcription/jbp_gloss.py does for the Greek in the other Latin editions of the collection. Prompt: GLOSS_PROMPT_DJN.md.
#  - batches: every run of Greek (three Greek letters or more; spaces, accents and punctuation inside) in the text of each unit, with the
#    150 characters before it and the 300 after it (where Pufendorf often gives a Latin version), in batches of about 100 runs:
#    <dir>/in/gNNN.txt and <dir>/in/gNNN.json (the runs).
#  - merge: the translations (<dir>/out/gNNN.json) into editions/pufendorf-de-jure-naturae-1688/layers/glosses.json, placed by the
#    run found again in the current text (nearest its old offset; where the Greek was corrected since, the most similar run). A source is kept only if the first five letters of its first word stand in the run's context.
import sys, os, re, json, glob, collections, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = 'pufendorf-de-jure-naturae-1688'
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
G = r'[Ͱ-Ͽἀ-῿]'
RUN = re.compile(r'(?:' + G + r'[Ͱ-Ͽἀ-῿̀-ͯ’᾽\'·;:,.\s]*)+')
def runs():
    out = []
    for u in T['units']:
        t = u.get('text', '')
        for m in RUN.finditer(t):
            s = m.group(); a = m.start() + len(s) - len(s.lstrip()); s = s.strip().rstrip(',:;·.').strip(); b = a + len(s)
            if len(re.findall(G, s)) < 3: continue
            assert t[a:b] == s
            out.append({'id': 'r%d' % len(out), 'unit': u['id'], 'part': 't', 'at': [a, b], 'text': s, 'before': t[max(0, a - 150):a], 'after': t[b:b + 300]})
    return out
mode, D = sys.argv[1], sys.argv[2]
if mode == 'batches':
    R = runs(); os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True); B = [[]]; size = 0
    for r in R:
        if len(B[-1]) >= 100 or size > 45000: B.append([]); size = 0
        B[-1].append(r); size += len(r['text']) + 450
    for f in glob.glob(D + '/in/g*'): os.remove(f)
    for k, part in enumerate(B):
        txt = ['RUN %s | %s\nBEFORE: ...%s\nGREEK: %s\nAFTER: %s...\n' % (r['id'], r['unit'], r['before'], r['text'], r['after']) for r in part]
        open('%s/in/g%03d.txt' % (D, k), 'w').write('\n'.join(txt)); json.dump(part, open('%s/in/g%03d.json' % (D, k), 'w'), ensure_ascii=False)
    print(len(R), 'runs', len(B), 'batches', 'Greek letters', sum(len(re.findall(G, r['text'])) for r in R))
else:
    DATE = sys.argv[3]; R = {r['id']: r for f in glob.glob(D + '/in/g*.json') for r in json.load(open(f))}
    CUR = collections.defaultdict(list)
    for c in runs(): CUR[c['unit']].append(c)
    order = {u['id']: i for i, u in enumerate(T['units'])}; items = []; st = collections.Counter(); TXT = {u['id']: u.get('text', '') for u in T['units']}
    for f in sorted(glob.glob(D + '/out/g*.json')):
        for x in json.load(open(f)).get('glosses', []):
            r = R.get(x.get('id'))
            if not r or not (x.get('translation') or '').strip(): st['dropped'] += 1; continue
            t = TXT.get(r['unit'], '')   # the run found again in the current text, nearest its old place (the text may have changed since)
            hits = [m.start() for m in re.finditer(re.escape(r['text']), t)]; text = r['text']
            if hits: a = min(hits, key=lambda h: abs(h - r['at'][0]))
            else:   # the Greek was corrected since (djn_slipcheck.py apply): the run of the current text most like it, near its old place
                cand = [(c, difflib.SequenceMatcher(None, r['text'], c['text'], autojunk=False).ratio()) for c in CUR.get(r['unit'], [])]
                cand = [(c, q) for c, q in cand if q >= 0.75]
                if not cand: st['run not in the text'] += 1; continue
                c = max(cand, key=lambda cq: (cq[1], -abs(cq[0]['at'][0] - r['at'][0])))[0]; a = c['at'][0]; text = c['text']; st['run found again, corrected'] += 1
            g = {'unit': r['unit'], 'at': [[r['part'], a, a + len(text)]], 'lang': 'grc', 'text': text, 'translation': x['translation'].strip()}
            src = (x.get('source') or '').strip()
            w = re.findall(r'[a-z]+', src.lower())
            key = (w[0][:3] if re.match(r'\d', src) else w[0][:5]) if w else ''
            if src and key and key in (r['before'] + r['after']).lower(): g['source'] = src
            elif src: st['source not in context'] += 1
            if x.get('note'): g['note'] = x['note']
            items.append(g); st['kept'] += 1
    items.sort(key=lambda g: (order[g['unit']], g['at'][0][1]))
    items = [dict({'id': 'g%d' % (i + 1)}, **g) for i, g in enumerate(items)]
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'glosses', 'kind': 'glosses', 'date': DATE,
         'description': "English translations of the Greek in the Latin text. Pufendorf often gives a Latin version after the Greek. "
                        'at: the passage in the unit (part, start, end); lang: ISO 639 code; text: the passage; translation: English; source: the author and work, '
                        'where Pufendorf names them; note: a doubtful reading. Found by script; translated by a reader model; not checked by hand.', 'items': items}
    os.makedirs(os.path.join(ROOT, 'editions', ED, 'layers'), exist_ok=True)
    json.dump(L, open(os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(dict(st), 'missing', len(set(R) - {x.get('id') for f in glob.glob(D + '/out/g*.json') for x in json.load(open(f)).get('glosses', [])}))
