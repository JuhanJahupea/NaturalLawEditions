# After `sys_gloss.py merge` and the converter: checks that every gloss (editions/<id>/layers/glosses.json) and every reuse row
# (editions/<id>/passes/*.json) of a Mackintosh edition still stands on its words in text.json. The runs were cut before the
# slips corrections (tools/transcription/mvg_data.py, FIX), which can shift offsets or change a word inside a run: a gloss whose
# offsets miss is moved to its words (the run as corrected, if a FIX of the unit changes it), nearest the old place. Writes the
# layer back with the description naming tools/transcription/mvg_gloss_prep.py, which edited the runs.
# Usage: python3 tools/transcription/mvg_gloss_check.py <key>   (key: vg, lp, ds, sf)
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
import importlib.util

KEY = sys.argv[1]
ED = {'vg': 'mackintosh-vindiciae-1791', 'lp': 'mackintosh-letter-pitt-1792', 'ds': 'mackintosh-discourse-1799',
      'sf': 'mackintosh-state-of-france-1815'}[KEY]
T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}


def part(uid, p):
    u = T[uid]
    return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


def fixes():   # the FIX list of the key, read from mvg_data.py without running it
    src = open(os.path.join(ROOT, 'tools', 'transcription', 'mvg_data.py'), encoding='utf-8').read()
    name = {'vg': 'FIX_VG', 'lp': 'FIX_LP', 'ds': 'FIX_DS', 'sf': 'FIX_SF'}[KEY]
    a = src.index(name + ' = ['); b = src.index('\n]\n', a) + 2
    env = {}; exec(src[a:b], env)
    return [(u, o.replace('<i>', '').replace('</i>', ''), n.replace('<i>', '').replace('</i>', '')) for u, o, n in env[name]]


bad = 0
# ---- glosses ----
p = os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json')
if os.path.exists(p):
    L = json.load(open(p, encoding='utf-8')); FX = fixes(); moved = []
    for g in L['items']:
        (pt, a, b), = g['at']; t = part(g['unit'], pt)
        if t[a:b] == g['text']: continue
        cands = [g['text']] + [g['text'].replace(o, n) for u, o, n in FX if u == g['unit'] and o in g['text']]
        # a FIX whose string runs past the gloss's run (a quotation mark, the words after): its changed words alone
        for u, o, n in FX:
            if u != g['unit']: continue
            ow, nw = re.findall(r'\w+', o), re.findall(r'\w+', n)
            if len(ow) != len(nw): continue
            c = g['text']
            for x, y in zip(ow, nw):
                if x != y: c = re.sub(r'\b%s\b' % re.escape(x), y, c)
            if c != g['text']: cands.append(c)
        hits = [(abs(t.find(c) - a), t.find(c), c) for c in cands if c in t]
        if not hits:
            print('GLOSS LOST', g['id'], g['unit'], pt, a, b, repr(g['text'][:60]), '| text there:', repr(t[a:b][:60])); bad += 1; continue
        _, k, c = min(hits)
        moved.append((g['id'], g['unit'], pt, (a, b), (k, k + len(c)), g['text'] != c))
        g['at'] = [[pt, k, k + len(c)]]; g['text'] = c
    L['description'] = L['description'].replace(
        'Found by script (tools/transcription/sys_gloss.py);',
        'Found by script (tools/transcription/sys_gloss.py), then joined, extended to their quotation marks, set by hand where the '
        'script cut them, and French added (tools/transcription/mvg_gloss_prep.py);')
    json.dump(L, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(ED, 'glosses', len(L['items']), 'moved', len(moved), moved)
# ---- reuse rows ----
n = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'editions', ED, 'passes', '*.json'))):
    for r in json.load(open(f, encoding='utf-8'))['rows']:
        n += 1
        got = ' … '.join(part(r['unit'], pt)[a:b] for pt, a, b in r['at'])
        if ' '.join(got.split()) != ' '.join(r['passage'].split()):
            print('ROW', os.path.basename(f), r['id'], r['unit'], r['at'], repr(r['passage'][:50]), '| text:', repr(got[:50])); bad += 1
print(ED, 'reuse rows', n, 'bad', bad)
sys.exit(1 if bad else 0)
