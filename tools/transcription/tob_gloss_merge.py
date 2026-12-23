# tob_gloss_merge.py: merge the gloss translations of Turnbull's Observations upon Liberal Education after the Part C corrections.
# Usage: python3 tools/transcription/tob_gloss_merge.py <date>
# The batch (work/turnbull_obs/gloss/in/g000.json) was cut from the text before the slips of Part C were corrected, so some runs
# stand a few characters off, and three runs changed their wording. Steps:
#  1. Each run is found again in editions/turnbull-observations-1742/text.json: its text, with the corrections below, at the
#     occurrence nearest its old place. The batch file is written again with the new offsets.
#  2. `sys_gloss.py merge work/turnbull_obs/gloss <date> --ed turnbull-observations-1742` writes layers/glosses.json.
#  3. Two translations are set by hand where the correction changed the passage (OVERRIDE), and every item is checked against
#     the text at its offsets.
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

DATE = sys.argv[1]
ED = 'turnbull-observations-1742'
D = os.path.join(ROOT, 'work', 'turnbull_obs', 'gloss')
TX = os.path.join(ROOT, 'editions', ED, 'text.json')
U = {u['id']: u for u in json.load(open(TX, encoding='utf-8'))['units']}


def part_text(uid, p): return U[uid]['text'] if p == 't' else U[uid]['notes'][int(p[1:])]['text']


# the runs whose wording a correction changed: (unit, part, old text) -> new text
CHANGED = {('P2.6', 't', 'τα εφ ημιν', 7614): 'τα ουκ εφ ημιν',   # the second "τα εφ ημιν" of P2.6: 1742 "τα ȣκ εφ ημιν"
           ('P2.6', 'n1', 'πα ουκ', 43): 'τα ουκ'}                 # 1742 "τα ȣκ, &c."
WORD = [('Scetani', 'Sectani')]
OVERRIDE = {('P2.6', 't', 'τα ουκ εφ ημιν'): {'translation': 'the things not in our power', 'note': None},
            ('P3.1.11', 't', 'Insuevit pater optimus'): {'note': None}}   # the reader's note on "Scetani" no longer applies
f = os.path.join(D, 'in', 'g000.json')
R = json.load(open(f, encoding='utf-8'))
moved = changed = 0
for r in R:
    t = part_text(r['unit'], r['part']); old = r['text']
    new = CHANGED.get((r['unit'], r['part'], old, r['at'][0]), old)
    for a, b in WORD: new = new.replace(a, b)
    hits = [i for i in range(len(t)) if t.startswith(new, i)]
    assert hits, (r['id'], new)
    a = min(hits, key=lambda i: abs(i - r['at'][0])); b = a + len(new)
    if new != old: changed += 1
    if [a, b] != r['at']: moved += 1
    r['at'] = [a, b]; r['text'] = new; r['before'] = t[max(0, a - 150):a]; r['after'] = t[b:b + 300]
json.dump(R, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(R), 'runs;', moved, 'moved;', changed, 'with new wording')
os.makedirs(os.path.join(ROOT, 'editions', ED, 'layers'), exist_ok=True)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'transcription', 'sys_gloss.py'), 'merge', D, DATE, '--ed', ED], check=True)
gf = os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json')
L = json.load(open(gf, encoding='utf-8'))
done = 0
for g in L['items']:
    part, a, b = g['at'][0]
    assert part_text(g['unit'], part)[a:b] == g['text'], (g['id'], g['text'])
    for (uid, p, start), ch in OVERRIDE.items():
        if g['unit'] == uid and part == p and g['text'].startswith(start):
            for k, v in ch.items():
                if v is None: g.pop(k, None)
                else: g[k] = v
            done += 1
assert done == len(OVERRIDE), done
json.dump(L, open(gf, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(L['items']), 'glosses; all match the text;', done, 'set by hand')
