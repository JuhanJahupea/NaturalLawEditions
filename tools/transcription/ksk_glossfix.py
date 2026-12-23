# Keeps the glosses layer of Kames's Sketches (1788) on its text after corrections of the text (FIX in ksk_data.py).
# Usage: python3 tools/transcription/ksk_glossfix.py   (after sys_gloss.py merge and after any rebuild that changes the text)
# Each item whose passage no longer stands at its offsets is placed again: at the occurrence of its passage nearest the old offsets,
# or, where a correction changed the passage itself, at the stretch of the new text that matches it (difflib, share 0.9 or more),
# whose text it then takes. Prints the items moved and the items whose passage changed; fails if one cannot be placed.
# Also sets the notes in NOTES (notes of the translator on readings since corrected in the text) and drops the items in DROP.
import difflib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = os.path.join(ROOT, 'editions', 'kames-sketches-1788')
T = {u['id']: u for u in json.load(open(os.path.join(ED, 'text.json'), encoding='utf-8'))['units']}
P = os.path.join(ED, 'layers', 'glosses.json')
L = json.load(open(P, encoding='utf-8'))
moved, changed, lost = [], [], []
for g in L['items']:
    (part, a, b), = g['at']; u = T[g['unit']]
    t = u['text'] if part == 't' else u['notes'][int(part[1:])]['text']
    s = g['text']
    if t[a:b] == s: continue
    occ = [i for i in range(len(t)) if t.startswith(s, i)]
    if occ:
        i = min(occ, key=lambda i: abs(i - a)); g['at'] = [[part, i, i + len(s)]]; moved.append((g['id'], g['unit'], i - a)); continue
    lo = max(0, a - 60); w = t[lo:b + 60]
    sm = difflib.SequenceMatcher(None, s, w, autojunk=False); bl = [x for x in sm.get_matching_blocks() if x.size]
    st = lo + bl[0].b - bl[0].a; en = lo + bl[-1].b + bl[-1].size + (len(s) - bl[-1].a - bl[-1].size)
    new = t[st:en]
    if difflib.SequenceMatcher(None, s, new, autojunk=False).ratio() < 0.9: lost.append((g['id'], g['unit'], s[:40])); continue
    g['at'] = [[part, st, en]]; g['text'] = new; changed.append((g['id'], g['unit'], s, new))
assert not lost, lost
# notes of the translator on readings the slips reading corrected in the text (FIX): the note goes or keeps its other part.
# Key: (unit, the start of the passage).
NOTES = {('I6.61', 'Pour aimer la vie'): None,
         ('II1.38', 'O felix Lapo'): "'delunt' is evidently a misprint for 'delent' (destroy).",
         ('II1.41', 'L’homme qui ne peut'): None,
         ('II9.16', 'Les levées qui se'): "'Ne voudroit-il pas mieux établer' is read as 'Ne vaudroit-il pas mieux établir'.",
         ('III3.3s1.34', 'Credo quia'): None}
nn = 0
for g in L['items']:
    for (u, st), note in NOTES.items():
        if g['unit'] == u and g['text'].startswith(st):
            if note is None: g.pop('note', None)
            else: g['note'] = note
            nn += 1
assert nn == len(NOTES), nn
# items that are not quotations: the title of a work cited, which the French finder of ksk_gloss.py took; ids are renumbered
DROP = {('II9.10', 'L’esprit des loix.')}
n0 = len(L['items'])
L['items'] = [g for g in L['items'] if (g['unit'], g['text']) not in DROP]
assert len(L['items']) in (n0, n0 - len(DROP)), n0
for i, g in enumerate(L['items']): g['id'] = 'g%d' % (i + 1)
L['description'] = L['description'].replace('Found by script (tools/transcription/sys_gloss.py); translated by Claude Sonnet;',
    'Found by script (tools/transcription/sys_gloss.py and ksk_gloss.py; 15 passages set by hand); translated by Claude Sonnet; '
    'placed on the corrected text by ksk_glossfix.py;')
json.dump(L, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('moved', len(moved), moved)
print('passage changed', len(changed), 'items', len(L['items']))
for x in changed:
    d = [(o, x[2][i1:i2], x[3][j1:j2]) for o, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x[2], x[3], autojunk=False).get_opcodes() if o != 'equal']
    print('  ', x[0], x[1], d)
