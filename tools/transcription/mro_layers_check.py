# mro_layers_check.py: after the slips of the XML are corrected and the glosses merged (sys_gloss.py merge work/millar_ranks/gloss
# <date> --ed millar-ranks-1806), check that every gloss and every reuse row of Millar's Ranks still matches its text, and edit the
# gloss notes the corrections made moot. Usage: python3 tools/transcription/mro_layers_check.py
#  - glosses (layers/glosses.json): the item's text must be the slice of its unit part at its offsets.
#  - reuse rows (passes/*.json): the row's passage must be the slice of its unit part at its offsets (words compared, as
#    mro_reuse.py writes it); mro_reuse.py --write writes them again from the text when a correction moves them.
#  - NOTES: the reader's note on a reading that FIX in mro_data.py has since corrected, or on a run that is French and was given to
#    the reader as Latin, is changed or taken away (unit, start of the gloss text, new note or None).
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = os.path.join(ROOT, 'editions', 'millar-ranks-1806')
U = {u['id']: u for u in json.load(open(os.path.join(ED, 'text.json'), encoding='utf-8'))['units']}
NOTES = [('C1.1.21', 'Της γαρ', "The accents and some letters are faulty in the print ('επιθυμὴσει', 'προς της ἁμαξας'); the usual text reads "
          "ἐπιθυμήσῃ, ἀποκρεμάσας, πρὸ τῆς ἁμάξης."),
         ('C1.6.6', 'Helvius Cinna', None),     # "Trib, pleb.": corrected to "Trib. pleb." as 1806 prints it
         ('C3.1.3', 'maladie du pays', None)]   # given to the reader as Latin; it is French, and the layer says so


def part(uid, p): return U[uid]['text'] if p == 't' else U[uid]['notes'][int(p[1:])]['text']


def words(t): return re.findall(r'[^\W_]+', t.lower())


bad = 0
path = os.path.join(ED, 'layers', 'glosses.json')
L = json.load(open(path, encoding='utf-8')); done = 0
for g in L['items']:
    (p, a, b), = g['at']
    if part(g['unit'], p)[a:b] != g['text']: bad += 1; print('gloss does not match', g['id'], g['unit'], g['text'][:60])
    for uid, start, note in NOTES:
        if g['unit'] == uid and g['text'].startswith(start):
            done += 1
            if note: g['note'] = note
            else: g.pop('note', None)
json.dump(L, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
nrows = 0
for f in sorted(glob.glob(os.path.join(ED, 'passes', '*.json'))):
    P = json.load(open(f, encoding='utf-8'))
    for r in P['rows']:
        nrows += 1
        for p, a, b in r['at']:
            if words(part(r['unit'], p)[a:b]) != words(r['passage']): bad += 1; print('row does not match', os.path.basename(f), r['id'], r['unit'])
print(len(L['items']), 'glosses,', nrows, 'reuse rows checked;', bad, 'do not match;', done, 'of', len(NOTES), 'gloss notes edited')
assert done == len(NOTES)
