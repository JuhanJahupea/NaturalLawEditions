# hei_migrate.py OLD_TEXT [--write]: carry the spans of the layers and passes of Heineccius, Elementa iuris naturae et gentium (1738)
# over a change of the Latin text (the corrections of tools/transcription/fix_hei38.py; J16, 2026-12-29). OLD_TEXT is a copy of
# editions/heineccius-elementa-1738/text.json kept before converting; the new text is the one the converter wrote.
#  - Each span is mapped through a character diff of the old and the new part (the unit text, or note k: "t", "nK"), as
#    tools/transcription/djn_fr_remap.py does for Pufendorf: a start inside a changed stretch goes to its start, an end to its end.
#  - Moved: the `at` spans of the reuse rows of every pass (passes/*.json); the `at` spans of layers/glosses.json, whose `text`
#    becomes the new wording of the span; the Latin sentence spans (`fr`) of layers/english.json. The sentences, groups and flags
#    stay as they are. A reuse row whose passage changed takes the new wording; a divergence item whose passage is no longer in
#    its § is listed.
#  - Without --write it lists what it would change.
import sys, os, json, glob, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = 'heineccius-elementa-1738'; E = os.path.join(ROOT, 'editions', ED)
WRITE = '--write' in sys.argv
def parts(path):
    out = {}
    for u in json.load(open(path))['units']:
        out[(u['id'], 't')] = u.get('text', '')
        for k, n in enumerate(u.get('notes', [])): out[(u['id'], 'n%d' % k)] = n['text']
    return out
A, B = parts(sys.argv[1]), parts(os.path.join(E, 'text.json'))
assert set(A) == set(B), 'the units or notes differ: %s' % sorted(set(A) ^ set(B))[:5]
CH = {k for k in B if A[k] != B[k]}
OPS = {k: difflib.SequenceMatcher(None, A[k], B[k], autojunk=False).get_opcodes() for k in CH}
def m(k, p, end):
    if k not in CH: return p
    for op, i1, i2, j1, j2 in OPS[k]:
        if i1 <= p < i2 or (p == i2 and op == 'equal' and end):
            return j1 + (p - i1) if op == 'equal' else (j2 if end else j1)
    return len(B[k])
def span(uid, s):
    k = (uid, s[0]); return [s[0], m(k, s[1], False), m(k, s[2], True)]
print('parts changed:', sorted(CH))
log = []
# passes: reuse rows
for f in sorted(glob.glob(os.path.join(E, 'passes', '*.json'))):
    P = json.load(open(f)); n = 0
    for r in P.get('rows', []):
        if not any((r['unit'], s[0]) in CH for s in r.get('at', [])): continue
        at = [span(r['unit'], s) for s in r['at']]
        new = B[(r['unit'], at[0][0])][at[0][1]:at[0][2]] if len(at) == 1 else r['passage']
        if at != r['at'] or new != r['passage']:
            log.append((os.path.basename(f), r['id'], r['unit'], r['at'], '->', at, 'passage changed' if new != r['passage'] else ''))
            r['at'] = at; r['passage'] = new; n += 1
    for d in P.get('items', []):   # divergence items: the passage quotes the § and its notes
        full = B[(d['unit'], 't')] + ''.join('\n[note] ' + B[(d['unit'], 'n%d' % k)] for k in range(100) if (d['unit'], 'n%d' % k) in B)
        if d['passage'] not in full and any(k[0] == d['unit'] for k in CH): log.append((os.path.basename(f), d['unit'], 'divergence passage not in its § now'))
    if n and WRITE: json.dump(P, open(f, 'w'), ensure_ascii=False, indent=1)
# glosses
fg = os.path.join(E, 'layers', 'glosses.json'); G = json.load(open(fg)); ng = 0
for g in G['items']:
    if not any((g['unit'], s[0]) in CH for s in g['at']): continue
    at = [span(g['unit'], s) for s in g['at']]; text = B[(g['unit'], at[0][0])][at[0][1]:at[0][2]]
    if at != g['at'] or text != g['text']:
        log.append(('glosses', g['id'], g['unit'], g['at'], '->', at, repr(g['text'][:50]), '->', repr(text[:50]))); g['at'] = at; g['text'] = text; ng += 1
# English: the Latin sentence spans of the unit text
fe = os.path.join(E, 'layers', 'english.json'); EN = json.load(open(fe)); ne = 0
for uid, e in EN['units'].items():
    if (uid, 't') not in CH: continue
    fr = [[m((uid, 't'), x, False), m((uid, 't'), y, True)] for x, y in e['fr']]
    if fr != e['fr']: log.append(('english', uid, 'fr spans moved')); e['fr'] = fr; ne += 1
for x in log: print(*x)
print('glosses changed', ng, '| English units changed', ne, '' if WRITE else '(not written)')
if WRITE:
    for path, D in ((fg, G), (fe, EN)):   # each layer in its own layout: one line or indented, with or without a final newline
        raw = open(path).read()
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(D, f, ensure_ascii=False, **({'indent': 1} if raw.startswith('{\n') else {'separators': (',', ':')}))
            if raw.endswith('\n'): f.write('\n')
    print('written')
