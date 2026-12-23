# Moves the gloss runs of Kames's Principles of Equity (1778) onto the corrected text (docs/HANDOFF_ENGLISH_OLL.md, step 7).
# Usage: python3 -I tools/transcription/keq_gloss_remap.py work/kames_equity/gloss [--merged]
# The runs (<dir>/in/gNNN.json) were cut from the text in <dir>/base_text.json. The slips reading corrected the text after that
# (FIX in keq_data.py), and a correction that changes the length shifts the offsets after it. For each unit part that changed,
# the old and new strings are aligned (difflib), and each run's start and end are carried over: a start inside a changed stretch
# goes to the start of the new stretch, an end to its end, so a run that held a correction holds the corrected words. The run's
# text and its context (150 characters before, 300 after) are taken again from the new text. Then <dir>/base_text.json becomes
# the current text, so a second run changes nothing. Run before sys_gloss.py merge.
# --merged, after the merge: the translation of the Labeo quotation in I1c1.5.2 was made on the text with the words lost by the XML
# ("navis impulsa ... si nullo"); the translator supplied them in brackets with a note. The words are restored now, so its
# rendering of the same quotation in PD.2.5 takes the place of the first sentence, and the note goes.
import difflib, glob, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = sys.argv[1]
ED = 'kames-equity-1778'
if '--merged' in sys.argv:
    p = os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json')
    L = json.load(open(p, encoding='utf-8'))
    pd = next(g for g in L['items'] if g['unit'] == 'PD.2.5' and g['text'].startswith('Item Labeo scribit, si cum vi ventorum navis'))
    g = next(g for g in L['items'] if g['unit'] == 'I1c1.5.2' and g['text'].startswith('Item Labeo scribit, si cum vi ventorum'))
    assert g['text'].startswith('Item Labeo scribit, si cum vi ventorum navis'), 'run the remap and the merge first'
    if 'note' in g:
        head, rest = g['translation'].split('no action should be given.', 1)
        assert head.startswith('Likewise Labeo writes') and pd['translation'].endswith('no action should be given'), (head, pd['translation'])
        g['translation'] = pd['translation'] + '.' + rest
        del g['note']
        json.dump(L, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(g['id'], g['translation'][:200])
    sys.exit()
OLD = {u['id']: u for u in json.load(open(os.path.join(D, 'base_text.json'), encoding='utf-8'))['units']}
NEWT = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))
NEW = {u['id']: u for u in NEWT['units']}


def part(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


def mapper(a, b):
    ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()

    def m(x, end):
        for tag, i1, i2, j1, j2 in ops:
            if tag == 'equal' and i1 <= x <= i2: return j1 + x - i1
            if tag != 'equal' and i1 <= x <= i2 and (i1 < x < i2 or (end and x == i2) or (not end and x == i1)):
                return j2 if end else j1
        raise ValueError(x)
    return m


changed = []
for f in sorted(glob.glob(os.path.join(D, 'in', 'g*.json'))):
    runs = json.load(open(f, encoding='utf-8'))
    for r in runs:
        o, n = part(OLD[r['unit']], r['part']), part(NEW[r['unit']], r['part'])
        assert o[r['at'][0]:r['at'][1]] == r['text'], r['id']
        if o == n: continue
        m = mapper(o, n)
        a, b = m(r['at'][0], False), m(r['at'][1], True)
        if [a, b] == r['at'] and n[a:b] == r['text']: continue
        changed.append((r['id'], r['unit'], r['at'], [a, b], r['text'] != n[a:b]))
        r['at'], r['text'], r['before'], r['after'] = [a, b], n[a:b], n[max(0, a - 150):a], n[b:b + 300]
    json.dump(runs, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(NEWT, open(os.path.join(D, 'base_text.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(changed), 'runs moved;', sum(c[4] for c in changed), 'with a corrected text')
for c in changed: print(' ', *c)
