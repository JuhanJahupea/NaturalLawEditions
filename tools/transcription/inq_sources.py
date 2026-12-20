# inq_sources.py <date>: the Inquiry's rows on texts the collection holds. Hutcheson quotes no source the collection holds in
# the body of the text; the motto of the title page is Cicero, De officiis I.14-15 (his citation: "Cic. de Off. lib. I. c. 4"),
# quoted with cuts. Written as editions/hutcheson-inquiry-1726/passes/cicero-latin.json, read against the Perseus text.
# His other quotations are Horace (the motto of Treatise II, and others), Virgil and Juvenal, which the collection does not hold.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
DATE = sys.argv[1]
ED, TO = 'hutcheson-inquiry-1726', 'cicero-latin'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
SEG = {s['locus']: s for s in json.load(open(os.path.join(ROOT, 'work', 'latlib', 'segments.json'))) if s.get('work') == 'De officiis'}
ROWS = [  # unit, passage start, passage end, locus, source start, source end, reason
    ('Tit', 'Itaque eorum ipsorum', 'naturâ est laudabile.', '1.14', 'Itaque eorum ipsorum', 'natura esse laudabile',
     "The motto of the title page: De officiis I.14. Hutcheson cuts 'cavetque, ne quid ... aut cogitet' and 'vere dicimus'; "
     "he prints 'conservandum' for 'conservandam' and 'est' for 'esse'. His citation: Cic. de Off. lib. I. c. 4."),
    ('Tit', 'Formam quidem ipsam', 'excitaret sapientiae.', '1.15', 'Formam quidem ipsam', 'excitaret sapientiae',
     "The motto continues with De officiis I.15, without 'Marce fili' and 'ut ait Plato'."),
]
def span(text, a, b):
    i = text.find(a); j = text.find(b, i)
    assert i >= 0 and j >= 0, (a, b, text[:200])
    return i, j + len(b)
rows = []
for k, (uid, pa, pb, loc, sa, sb, reason) in enumerate(ROWS):
    t = U[uid]['text']; i, j = span(t, pa, pb)
    s = SEG[loc]['text']; x, y = span(s, sa, sb)
    rows.append({'id': 5000 + k, 'unit': uid, 'at': [['t', i, j]], 'family': 'C', 'work': 'Cicero, De officiis', 'locus': loc, 'page': '',
                 'inNote': False, 'label': 'verbatim', 'confidence': 0.95, 'status': 'match', 'step': 'C', 'passage': t[i:j], 'source': s[x:y],
                 'reason': reason, 'links': [['Perseus', SEG[loc]['url']]]})
P = {'format': 'nle-pass/1', 'edition': ED, 'text': TO, 'date': DATE,
     'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TO),
               'steps': {'C': "Hutcheson's quotations of Cicero, found by his citations and read against the Perseus text (tools/transcription/inq_sources.py)"},
               'description': "Hutcheson's quotations of Cicero in the Inquiry (1726). status match: confidence >= 0.5.",
               'sourceLabel': 'source (Cicero)'},
     'rows': rows}
os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', TO + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for r in rows: print(r['id'], r['locus'], r['passage'][:60], '|', r['source'][:60])
