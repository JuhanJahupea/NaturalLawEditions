# The gloss runs of Kames's Elements of Criticism (1785) after the corrections of the reading for slips (docs/HANDOFF_ENGLISH_OLL.md,
# step 7). The runs in <dir>/in/gNNN.json were cut from the text before the corrections; a correction inside or before a run changes
# its text or its offsets.
# Usage:
#   python3 -I tools/transcription/kec_gloss_shift.py work/kames_criticism/gloss <text.json of the batches>
#     each run's offsets are carried over to the present text.json (difflib on the part); its text, before and after are read again.
#   python3 -I tools/transcription/kec_gloss_shift.py work/kames_criticism/gloss --notes      (after sys_gloss.py merge)
#     a translator's note "'x' read as 'y'" goes from the glosses layer when the text no longer has x (the slip is corrected); the
#     layer's description names kec_gloss.py and the passages added by hand.
import difflib, glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = sys.argv[1]
ED = 'kames-criticism-1785'
NEW = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}


def part(units, uid, p):
    u = units[uid]
    return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


if sys.argv[2] == '--notes':
    f = os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json')
    L = json.load(open(f, encoding='utf-8')); n = 0
    for g in L['items']:
        m = re.match(r'''(['"])(.*?)\1 read as''', g.get('note', ''))
        if m and m.group(2).replace("'", '’') not in g['text'].replace("'", '’'):
            print(g['id'], g['unit'], 'note dropped:', g['note']); del g['note']; n += 1
    old = 'Found by script (tools/transcription/sys_gloss.py);'
    if old in L['description']:
        L['description'] = L['description'].replace(old, 'Found by script (tools/transcription/sys_gloss.py, and tools/transcription/kec_gloss.py '
                                                    'for the quotations set off in lines) and by hand (18 passages in the prose and the notes);')
    json.dump(L, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(n, 'notes dropped of', len(L['items']), 'glosses')
    sys.exit()

OLD = {u['id']: u for u in json.load(open(sys.argv[2], encoding='utf-8'))['units']}
moved = changed = 0
for f in sorted(glob.glob(os.path.join(D, 'in', 'g*.json'))):
    runs = json.load(open(f, encoding='utf-8'))
    for r in runs:
        a, b = part(OLD, r['unit'], r['part']), part(NEW, r['unit'], r['part'])
        assert a[r['at'][0]:r['at'][1]] == r['text'], r['id']
        if a == b: continue
        ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
        def at(i, end):
            for tag, i1, i2, j1, j2 in ops:
                if i1 <= i < i2 or (end and i == i2 and i1 < i2):
                    return j1 + (i - i1) if tag == 'equal' else (j2 if end else j1)
            return len(b)
        s, e = at(r['at'][0], False), at(r['at'][1], True)
        if [s, e] != r['at']: moved += 1
        if b[s:e] != r['text']:
            changed += 1; print(r['id'], r['unit'], r['part'], repr(r['text'][:70]), '->', repr(b[s:e][:70]))
        r['at'] = [s, e]; r['text'] = b[s:e]
        r['before'] = b[max(0, s - len(r['before'])):s]; r['after'] = b[e:e + len(r['after'])]
    json.dump(runs, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
print('runs moved', moved, 'runs with a corrected text', changed)
