# hob_base.py: which of the three editions dated 1651 (the Head, the Bear, the Ornaments) the Oxford reprint of 1909 (the OLL text)
# follows, from the OCR of the three EEBO films (archive.org; hob_shared.IA: H1 Head, B Bear, O Ornaments). Run with python3 -I.
# Two tests: (1) the places the errata of the Head correct: a later edition that took the errata in reads the corrected words;
# (2) spellings the Ornaments modernizes (forme/form, kingdome/kingdom, onely/only, selfe/self, warre/war, Common-wealth/Commonwealth).
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hob_shared import *

ERR = [('signied', 'signified'), ('are involved', 'are not involved'), ('those bodies', 'these bodies'), ('but of humane', 'but by mediation of humane'),
       ('contrary the command', 'contrary to the command'), ('if shall hear', 'if he shall hear'), ('loosed in haven', 'loosed in heaven'),
       ('out of church', 'out of the church'), ('by putting it out', 'by pulling it out'), ('lay their hands', 'lay their lands')]
SP = [('forme', 'form'), ('kingdome', 'kingdom'), ('onely', 'only'), ('selfe', 'self'), ('warre', 'war'), ('beleeve', 'believe'), ('doe', 'do')]


def text_of(key):
    return ' '.join(fold(w) or ' ' for lf in leaves(key) for ln in lf for w in ln)


def oll_text():
    O, _ = oll_units()
    return ' '.join(fold(w) for o in O for w in plain(o['items']).split())


out = {}
for key in ('H1', 'B', 'O', 'OLL'):
    t = ' ' + (oll_text() if key == 'OLL' else text_of(key)) + ' '
    e = {a: [t.count(' ' + fold_phrase + ' ') for fold_phrase in (' '.join(fold(w) for w in a.split()), ' '.join(fold(w) for w in b.split()))] for a, b in ERR}
    s = {a: [len(re.findall(r' %s ' % fold(a), t)), len(re.findall(r' %s ' % fold(b), t))] for a, b in SP}
    out[key] = {'errata (printed, corrected)': e, 'spelling (old, new)': s}
    print(key, json.dumps(out[key]))
json.dump(out, open(os.path.join(W, 'base_test.json'), 'w'), indent=1)
