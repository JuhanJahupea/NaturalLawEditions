# psi06_ep_english.py: the English of the letter to Laelius (unit Ep) in editions/pufendorf-de-statu-imperii-1667/layers/english.json,
# from Michael J. Seidler's translation (Liberty Fund 2007, pp. 1-8; Online Library of Liberty XML, title 1890), which
# tools/transcription/psi_english.py keeps apart in work/pufendorf_statu/english.json ("apart.preface_1667"; his notes and note
# calls left out, his bracketed words kept). Bohun does not translate the letter.
# Run after psi_en_align.py, which writes the layer without Ep. Changes only units.Ep and the layer's source sentence about the
# letter; the other units and their flags stay as they are.
#  - The greeting ("To Laelius of Monzambano ... sends many greetings!") renders the letter's heading, which is a title in
#    text.json, not unit text: it is the first English sentence, in a group with no Latin.
#  - Sentences aligned by length (praedae_align.align, Gale-Church costs) with the layer's fixed ratio C = 1.33996.
#  - No page: the 1696 print has no letter. Seidler's paragraphs are kept as the sentence breaks fall.
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from praedae_align import align, tidy, la_sentences, en_sentences
ED = 'pufendorf-de-statu-imperii-1667'
C = 1.33996
P = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
L = json.load(open(P))
T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
A = json.load(open(os.path.join(WORK, 'pufendorf_statu', 'english.json')))['apart']['preface_1667']['paras']
greet, body = A[0].strip(), A[1:]
S = []
for para in body:
    for x, y in en_sentences(para):
        s = para[x:y].strip()
        if s: S.append(s)
F = la_sentences(T['Ep']['text'])
g = tidy(align([y - x for x, y in F], [len(s) for s in S], C))
g = [[[], [0]]] + [[a, [j + 1 for j in b]] for a, b in g]
S = [greet] + S
assert sorted(i for x in g for i in x[0]) == list(range(len(F))) and sorted(j for x in g for j in x[1]) == list(range(len(S)))
L['units']['Ep'] = {'sents': S, 'notes': [], 'fr': [[x, y] for x, y in F], 'align': g, 'flags': []}
old = "Bohun does not translate the letter to Laelius; his address To the Reader and his contents are left out."
new = ("Bohun does not translate the letter to Laelius: its English (unit Ep) is Seidler's translation (Liberty Fund 2007, pp. 1-8), "
       "his notes left out, aligned by sentence length (tools/transcription/psi06_ep_english.py); it has no page. Bohun's address "
       "To the Reader and his contents are left out.")
if old in L['source']: L['source'] = L['source'].replace(old, new)
assert new in L['source']
# keep the other units first, Ep in the order of text.json
order = [u for u in T if u in L['units']]
L['units'] = {k: L['units'][k] for k in order}
with open(P, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
print('Ep:', len(F), 'Latin sentences,', len(S), 'English sentences,', len(g), 'groups,',
      sum(1 for a, b in g if len(a) == 1 and len(b) == 1), 'one to one,', sum(1 for a, b in g if not a), 'with no Latin,', sum(1 for a, b in g if not b), 'with no English')
