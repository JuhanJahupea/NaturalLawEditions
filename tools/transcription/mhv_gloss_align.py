# mhv_gloss_align.py <old text.json> <gloss dir>: carry the offsets of the gloss runs (<gloss dir>/in/gNNN.json) from the text
# they were found in (a copy of editions/millar-historical-view-1803/text.json made before the corrections of the slips) to the
# current text.json. Each part (text, note) is compared character by character with its new form; a run's start and end are
# moved with it and its text is taken again from the new part. Run it once after the corrections, before
# "sys_gloss.py merge work/millar_view/gloss <date> --ed millar-historical-view-1803". A copy of each batch file is kept as
# <gloss dir>/in/gNNN.json.orig.
# mhv_gloss_align.py --notes: after the merge, drop from editions/millar-historical-view-1803/layers/glosses.json a translator's
# note that names a misprint ("'x' is a misprint for 'y'") no longer in the unit's part: the slip was corrected in the text.
import difflib, glob, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if sys.argv[1] == '--notes':
    T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', 'millar-historical-view-1803', 'text.json'), encoding='utf-8'))['units']}
    fn = os.path.join(ROOT, 'editions', 'millar-historical-view-1803', 'layers', 'glosses.json')
    L = json.load(open(fn, encoding='utf-8')); n = 0
    for g in L['items']:
        m = re.match(r"'([^']+)' is a misprint for '[^']+'\.?$", g.get('note', ''))
        p, a, b = g['at'][0]
        txt = T[g['unit']]['text'] if p == 't' else T[g['unit']]['notes'][int(p[1:])]['text']
        assert txt[a:b] == g['text'], g['id']
        if m and m.group(1) not in txt: print('note dropped', g['id'], g['note']); del g['note']; n += 1
    json.dump(L, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(L['items']), 'glosses; every one matches its text;', n, 'notes dropped'); sys.exit()
OLD = {u['id']: u for u in json.load(open(sys.argv[1], encoding='utf-8'))['units']}
NEW = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', 'millar-historical-view-1803', 'text.json'), encoding='utf-8'))['units']}
D = sys.argv[2]


def part(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


def shift(old, new):
    """Offset map old -> new (len(old) + 1 entries)."""
    m = [None] * (len(old) + 1)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        for i in range(i1, i2): m[i] = j1 + (i - i1) if tag == 'equal' else j1
        m[i2] = j2
    return m


moved = changed = same = 0
for f in sorted(glob.glob(os.path.join(D, 'in', 'g[0-9][0-9][0-9].json'))):
    if not os.path.exists(f + '.orig'): shutil.copy(f, f + '.orig')
    runs = json.load(open(f + '.orig', encoding='utf-8'))
    for r in runs:
        o, n = part(OLD[r['unit']], r['part']), part(NEW[r['unit']], r['part'])
        a, b = r['at']
        assert o[a:b] == r['text'], (r['id'], o[a:b], r['text'])
        if o == n: same += 1; continue
        m = shift(o, n); na, nb = m[a], m[b]
        if [na, nb] != [a, b]: moved += 1
        if n[na:nb] != r['text']: changed += 1; print('text changed', r['id'], r['unit'], repr(r['text'][:60]), '->', repr(n[na:nb][:60]))
        r['at'] = [na, nb]; r['text'] = n[na:nb]
    json.dump(runs, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
print('runs unchanged', same, 'moved', moved, 'text changed', changed)
