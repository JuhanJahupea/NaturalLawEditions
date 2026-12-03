# pdp_english_layer.py <aligned layer units (en_align_pdp.py)>: editions/burlamaqui-droit-politique-1751/layers/english.json
# with its header. Flags already in the layer (from en_flags.py merge) are kept for units whose sentences did not change.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
new = json.load(open(sys.argv[1]))
p = os.path.join(ROOT, 'editions', 'burlamaqui-droit-politique-1751', 'layers', 'english.json')
old = json.load(open(p))['units'] if os.path.exists(p) else {}
for k, u in new.items():
    o = old.get(k)
    if o and o.get('flags') and o['sents'] == u['sents'] and o['fr'] == u['fr']: u['flags'] = o['flags']
L = {'format': 'nle-layer/1', 'edition': 'burlamaqui-droit-politique-1751', 'layer': 'english', 'kind': 'translation',
     'source': "Jean-Jacques Burlamaqui, The Principles of Politic Law, translated by Thomas Nugent (London 1752; text of the London 1763 "
               "edition), edited by Petter Korkman, in The Principles of Natural and Politic Law (Indianapolis: Liberty Fund, 2006), pp. 261-560. "
               "Nugent prints one § more than the French in Part II ch. VIII (the second half of § XXVI) and none for Part I ch. VIII § XI: "
               "both are given to the French §. The editor's notes and the 1763 page marks are left out.",
     'description': 'page: Liberty Fund page. sents: English sentences. fr: spans of the French sentences in the unit text. align: groups '
                    '[[French sentence indices], [English sentence indices]], by sentence length within each §. flags: translation problems.',
     'units': new}
json.dump(L, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(new), 'units written')
