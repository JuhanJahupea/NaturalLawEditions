# klt_glossfix.py: moves the glosses of Kames's Historical Law-Tracts (1792) from the text they were found in to the text as it stands.
# The glosses were found (klt_gloss.py) and translated before the slips of step 7 were corrected (provenance/PLAN.md, step 7), so
# sys_gloss.py merge places them by the offsets of that earlier text (work/kames_tracts/text_at_batches.json). This script maps each
# gloss's start and end through a character alignment of the old part to the new one (difflib), takes the passage from the new text,
# and lists every gloss whose passage changed. It stops if a gloss cannot be mapped or its new passage differs by more than spaces
# and single letters. It also mends the note of a gloss that spoke of a slip corrected since (NOTE_FIX). It rewrites
# editions/kames-law-tracts-1792/layers/glosses.json, so run it once after each sys_gloss.py merge.
# Usage: python3 -I tools/transcription/sys_gloss.py merge work/kames_tracts/gloss 2026-12-22 --ed kames-law-tracts-1792
#        python3 -I tools/transcription/klt_glossfix.py
import os, sys, json, difflib, bisect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'kames-law-tracts-1792'
OLD = {u['id']: u for u in json.load(open(os.path.join(WORK, 'kames_tracts', 'text_at_batches.json')))['units']}
NEW = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
F = os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json')
L = json.load(open(F))
def part(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text'] if p[0] == 'n' else u.get('margin', '')
MAPS = {}
def mapper(uid, p):
    k = (uid, p)
    if k not in MAPS:
        a, b = part(OLD[uid], p), part(NEW[uid], p)
        if a == b: MAPS[k] = None
        else:
            sm = difflib.SequenceMatcher(None, a, b, autojunk=False); blocks = sm.get_matching_blocks()
            MAPS[k] = (blocks, [x.a for x in blocks])
    return MAPS[k]
def move(uid, p, i, end):
    m = mapper(uid, p)
    if m is None: return i
    blocks, starts = m; j = bisect.bisect_right(starts, i) - 1
    if j >= 0 and blocks[j].a <= i < blocks[j].a + blocks[j].size: return blocks[j].b + i - blocks[j].a
    if end and j >= 0 and i == blocks[j].a + blocks[j].size: return blocks[j].b + blocks[j].size
    return None
# (unit, start of the passage): (old, new) in the note. App.5.1 "ant" is now "aut" (FIX), so the note no longer names it.
NOTE_FIX = {('App.5.1', 'Hoc est transcriptum'): ("'ex tam', 'poterint', 'per hujusmodi solutione' and 'ant' are read as 'et tam', 'poterit', "
                                                 "'pro hujusmodi solutione' and 'aut'.", "'ex tam', 'poterint' and 'per hujusmodi solutione' "
                                                 "are read as 'et tam', 'poterit' and 'pro hujusmodi solutione'.")}
for g in L['items']:
    for (uid, start), (o, n) in NOTE_FIX.items():
        if g['unit'] == uid and g['text'].startswith(start):
            assert g.get('note', '').count(o) == 1, (g['id'], 'note'); g['note'] = g['note'].replace(o, n); print('note mended', g['id'])
changed, moved = [], 0
for g in L['items']:
    (p, a, b), = g['at']
    assert part(OLD[g['unit']], p)[a:b] == g['text'], (g['id'], 'not the text of the batches')
    a2, b2 = move(g['unit'], p, a, False), move(g['unit'], p, b - 1, False)
    assert a2 is not None and b2 is not None, (g['id'], 'cannot be mapped')
    b2 += 1; t2 = part(NEW[g['unit']], p)[a2:b2]
    if (a2, b2) != (a, b): moved += 1
    if t2 != g['text']:
        sm = difflib.SequenceMatcher(None, g['text'], t2, autojunk=False)
        assert all(op[0] == 'equal' or (op[2] - op[1] <= 1 and op[4] - op[3] <= 1) for op in sm.get_opcodes()), (g['id'], g['text'], t2)
        changed.append((g['id'], g['unit'], p, g['text'], t2))
    g['at'] = [[p, a2, b2]]; g['text'] = t2
for c in changed: print('passage changed', c[0], c[1], c[2], '|', c[3][:80], '|', c[4][:80])
for g in L['items']:
    (p, a, b), = g['at']; assert part(NEW[g['unit']], p)[a:b] == g['text']
json.dump(L, open(F, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(L['items']), 'glosses;', moved, 'moved;', len(changed), 'with a changed passage; all match text.json')
