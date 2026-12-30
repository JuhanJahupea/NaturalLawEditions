# dlc_glossfix.py: two corrections to layers/glosses.json of delolme-constitution-1784, run after
#   python3 tools/transcription/sys_gloss.py merge work/delolme/gloss 2026-12-22 --ed delolme-constitution-1784
# 1. The sources the merge drops. sys_gloss.py keeps a reader's source only where the context names the author or work in a form
#    it knows (the first five letters of the source's first word, or the first four of a capitalized word). De Lolme cites in short
#    ("Tit. Liv.", "Cic.", "Tully", "Stat.", "Dig.", "Mag. Char."), so 26 sources were dropped in version 1.0. Here a source is
#    restored where its part (a note, or the paragraph), or for a note the paragraph it hangs on, names it in one of De Lolme's
#    forms (FORMS). The source removed by hand in work/delolme/gloss/out/g001.json ("imperium in imperio") stays removed.
# 2. The French: 10 runs of French in the text and notes (tools/transcription/dlc_1775.py cands, work/delolme/gloss_fr/in/g000.json),
#    read by Claude Sonnet (tools/transcription/GLOSS_FR_PROMPT_DLC.md, work/delolme/gloss_fr/out/g000.json). The reader skipped
#    the runs De Lolme translates himself nearby; the others are added with lang "fr".
# Usage: python3 -I tools/transcription/dlc_glossfix.py
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

ED = 'delolme-constitution-1784'
LAYER = os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json')
GL = os.path.join(ROOT, 'work', 'delolme', 'gloss')
FR = os.path.join(ROOT, 'work', 'delolme', 'gloss_fr')
FORMS = {   # the first word of a reader's source: the forms in which De Lolme names that author or work (folded to lower case)
    'livy': ['tit. liv', 'livy'],
    'cicero': ['cic.', 'tully', 'cicero', 'orat. pro', 'de legib', 'de amicit'],
    'tacitus': ['tac.', 'tacitus'],
    'magna': ['mag. char', 'magna char', 'great charter'],
    'statute': ['stat.'],
    'digest': ['dig.'],
    'institutio': ['inst. orat'],
}

TX = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))
U = {u['id']: u for u in TX['units']}; order = {u['id']: i for i, u in enumerate(TX['units'])}
def part_text(uid, p): return U[uid]['text'] if p == 't' else U[uid]['notes'][int(p[1:])]['text']

L = json.load(open(LAYER, encoding='utf-8'))
assert all(g['lang'] != 'fr' for g in L['items']), 'run sys_gloss.py merge first: the French is in the layer already'
at = {(g['unit'], g['at'][0][0], g['at'][0][1], g['at'][0][2]): g for g in L['items']}
st = collections.Counter(); kept, left = [], []
# 1. the sources
R = {r['id']: r for f in glob.glob(os.path.join(GL, 'in', 'g*.json')) for r in json.load(open(f, encoding='utf-8'))}
for f in sorted(glob.glob(os.path.join(GL, 'out', 'g*.json'))):
    for x in json.load(open(f, encoding='utf-8')).get('glosses', []):
        r = R.get(x.get('id')); src = (x.get('source') or '').strip()
        if not r or not src or x.get('skip'): continue
        g = at.get((r['unit'], r['part'], r['at'][0], r['at'][1]))
        if g is None or 'source' in g: continue
        ctx = part_text(r['unit'], r['part']) + (' ' + U[r['unit']]['text'] if r['part'] != 't' else '')
        forms = FORMS.get(re.sub(r'[^a-z]', '', src.split()[0].lower()), [])
        hit = next((m for m in forms if m in ctx.lower()), None)
        if hit: g['source'] = src; kept.append((x['id'], g['unit'], src, hit)); st['source restored'] += 1
        else: left.append((x['id'], g['unit'], src)); st['source left out'] += 1
# 2. the French
runs = {r['id']: r for r in json.load(open(os.path.join(FR, 'in', 'g000.json'), encoding='utf-8'))}
for x in json.load(open(os.path.join(FR, 'out', 'g000.json'), encoding='utf-8'))['glosses']:
    r = runs[x['id']]
    if x.get('skip') or not (x.get('translation') or '').strip(): st['French skipped (De Lolme translates it)'] += 1; continue
    a, b = r['at']
    assert part_text(r['unit'], r['part'])[a:b] == r['text'], r['id']
    g = {'unit': r['unit'], 'at': [[r['part'], a, b]], 'lang': 'fr', 'text': r['text'], 'translation': x['translation'].strip()}
    if x.get('source'): g['source'] = x['source']
    if x.get('note'): g['note'] = x['note']
    L['items'].append(g); st['French added'] += 1
items = sorted(L['items'], key=lambda g: (order[g['unit']], g['at'][0][0] != 't', g['at'][0][0], g['at'][0][1]))
for i, g in enumerate(items): g.pop('id', None); g['id'] = 'g%d' % (i + 1)
L['items'] = [dict({'id': g.pop('id')}, **g) for g in items]
L['description'] = ('English translations of the Latin, Greek and French in the text and the notes. at: the passage in the unit (part, '
                    'start, end); lang: ISO 639 code; text: the passage; translation: English; source: the author and work, where De Lolme '
                    'names them (in his short forms: "Tit. Liv.", "Cic.", "Tully", "Stat."; tools/transcription/dlc_glossfix.py). Found by '
                    'script (tools/transcription/sys_gloss.py; the French by tools/transcription/dlc_1775.py); translated by Claude Sonnet; '
                    'not checked by hand. The French that De Lolme translates himself is not glossed.')
json.dump(L, open(LAYER, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(dict(st), 'items', len(L['items']))
for k in kept: print('  restored', k)
for k in left: print('  left out', k)
