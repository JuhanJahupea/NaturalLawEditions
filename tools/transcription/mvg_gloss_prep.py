# mvg_gloss_prep.py <key>: edit the gloss batches of a Mackintosh edition (key vg, lp, ds, sf) after
# `sys_gloss.py batches work/mackintosh/<key>/gloss --ed <id>`. Usage: python3 tools/transcription/mvg_gloss_prep.py <key>
# sys_gloss.py finds Latin and Greek. It cuts a Latin quotation at words it cannot tell from English ("est", "non", "in"), and it
# takes French words for Latin ("commune la personne & les"). Here:
#  - Latin runs of one unit and part are joined where the text between them is short, holds no quotation mark and no English word;
#    a run is carried to the quotation marks it stands between over words that are not English.
#  - French: Mackintosh quotes the French debates and pamphlets of 1789-1790 (Calonne, Lally Tolendahl, Mounier, the Bishop of
#    Autun) in the Vindiciae, and Montesquieu and Rousseau in the Discourse. A stretch between quotation marks or dashes of four words
#    or more, with two marked French words or more ("les", "des", "une", "dans", an elided "l'", "d'", "qu'") and no English ones, is
#    a French run (lang "fr"). Latin runs inside it go.
#  - Runs that are not to be translated go (DROP): names, titles of books and their references ("Histoire de la Revolution en 1789,
#    &c. tom. i.", "Miltoni Defensio Populi Anglicani apud Opera, tom", "apud Lactant"), "Magna Charta".
#  - Quotations the finder cut in pieces or began late are set by hand (SPANS: the first words and the last ones).
# The batch files (<dir>/in/gNNN.json and .txt) are written again in sys_gloss.py's form, with "French" and "FRENCH:" for French runs.
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

KEY = sys.argv[1]
ED = {'vg': 'mackintosh-vindiciae-1791', 'lp': 'mackintosh-letter-pitt-1792', 'ds': 'mackintosh-discourse-1799',
      'sf': 'mackintosh-state-of-france-1815'}[KEY]
D = os.path.join(ROOT, 'work', 'mackintosh', KEY, 'gloss')
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
R = [r for f in sorted(glob.glob(D + '/in/g*.json')) for r in json.load(open(f))]
if any(r['lang'] == 'fr' for r in R): sys.exit('the batches are already edited: run sys_gloss.py batches first')
ENG = set('the of and to is was says which that see by as he it his her their this these those or are be been with from an also ibid '
          'called who whom said but we our they them have has had not thus may shall would could should us me my mr lord his book vol '
          'page p tom ed lond'.split())
FRMARK = {'les', 'des', 'dans', 'leur', 'leurs', 'une', 'avec', 'cette', 'sont', 'ont', 'été', 'aux', 'du', 'je', 'vous', 'nous',
          'pour', 'sur', 'ce', 'ces', 'il', 'ils', 'elle', 'pas', 'même', 'tous', 'toutes', 'peut', 'où', 'qu', 'c', 'n', 'l', 'd', 's', 'j'}
DROP = {'vg': ['Magna Charta', 'ardor of juvenile', 'Discours de M.', 'Adresse aux François par', 'Miltoni Defensio Populi Anglicani apud Opera, tom', 'apud opera, tom', 'Histoire de la Revolution',
               'Lettre du Roi pour la convocation', 'Discours de M. Lally', 'Rapport fait au Roi', 'Considerations sur le Gouvernement'],
        'lp': [], 'ds': ['apud Lactant', 'De Jure Feciali, sive', 'Temperamentum circa Captivos', 'Cujacius, Brissonius', 'De l’Esprit des Loix',
               'Cic. Orat.'], 'sf': []}[KEY]
# (unit, part, first words, last words, lang): a quotation set by hand
SPANS = {'vg': [('Intr.14', 'n0', 'Un nouveau modèle', 'Chevalerie Françoise', 'fr'),
                ('S4.26', 'n1', 'On ordonne que', 'citoyens actifs', 'fr'),
                ('S5.22', 't', 'Summum otium forense', 'senescentis civitatis', 'la'),
                ('S5.29', 't', 'Redituraque nunquam', 'quaesita negatur', 'la'),
                ('S5.22', 'n0', 'Soli quippe', 'lugere genus', 'la'),
                ('S1.50', 'n0', 'damnum absque', 'injuria', 'la'), ('S3.12', 't', 'Je sais', 'Je sais', 'fr'),
                ('S3.20', 't', 'J’avoue', 'J’avoue', 'fr'), ('S3.20', 't', 'que je ne vois', 'de Mirabeau.', 'fr'),
                ('S2.20', 't', 'Addidit invalidae', 'causae', 'la'),
                ('S6.1', 'n2', 'Libertate GENTI', 'accibior', 'la'),
                ('S6.1', 'n2', 'TOTAQUE', 'SCOTIAE', 'la')],
         'lp': [('L.1', 'n0', 'Ergo referens', 'Pelidae genitori', 'la'), ('L.4', 't', 'Ut ita cuique', 'mereatur', 'la'),
                ('L.24', 't', 'Tibi summum', 'relicta est', 'la')],
         'ds': [('D.4', 'n0', 'jus naturæ', 'jus naturæ', 'la'), ('D.4', 'n0', 'jus gentium', 'jus gentium', 'la'),
                ('D.4', 'n0', 'Jus naturale', 'Jus naturale', 'la'), ('D.4', 'n0', 'Jure naturali', 'jus gentium', 'la'), ('D.4', 'n0', 'Belli quidem', 'perscripta est', 'la'),
                ('D.4', 'n0', 'Droit entre les Gens', 'Droit entre les Gens', 'fr'),
                ('D.24', 't', 'Oppida cœperunt', 'neu quis adulter', 'la'),
                ('D.25', 't', 'Et leges sanctas', 'condidit urbes', 'la'),
                ('D.27', 'n1', 'Mulier conjuncta', 'MISERIER OMNIUM', 'la'),
                ('D.21', 'n0', 'Natura enim', 'naturâ', 'la'), ('D.21', 'n1', 'Est autem virtus', 'perducta natura', 'la'),
                ('Lec.3', 'n0', 'Jus naturae et', 'evertere conantur', 'la')],
         'sf': []}[KEY]


def parts(u): return dict([('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))])


def words(s): return [w.lower() for w in re.findall(r"[A-Za-zÀ-ÿæœÆŒ]+", s)]


def english(s): return any(w in ENG for w in words(s))


def grow(t, a, b):
    """Carry the run [a, b) to the quotation marks it stands between, if the words it crosses are not English."""
    i = t.rfind('“', 0, a); j = t.find('”', b)
    if i < 0 or j < 0 or '”' in t[i:a] or '“' in t[b:j]: return a, b
    if english(t[i + 1:a]) or english(t[b:j]) or j - i > 1500: return a, b
    a, b = i + 1, j
    while b > a and t[b - 1] in ',;:. ': b -= 1
    return a, b


out = []
lat = [r for r in R if r['lang'] == 'la']; grc = [r for r in R if r['lang'] == 'grc']
# join
lat.sort(key=lambda r: (r['unit'], r['part'], r['at'][0])); J = []
for r in lat:
    t = parts(U[r['unit']])[r['part']]
    if J and (J[-1]['unit'], J[-1]['part']) == (r['unit'], r['part']):
        gap = t[J[-1]['at'][1]:r['at'][0]]
        if len(gap) < 60 and not re.search(r'[“”"]', gap) and not english(gap):
            J[-1]['at'][1] = r['at'][1]; continue
    J.append(dict(r, at=list(r['at'])))
for r in J:
    t = parts(U[r['unit']])[r['part']]
    r['at'] = list(grow(t, *r['at']))
# French
FR = []
for uid, u in U.items():
    for part, t in parts(u).items():
        for m in re.finditer(r'[^“”"—]+', t):
            s = m.group(); w = words(s)
            el = len(re.findall(r"\b[lLdDqQcCnNsSjJ]u?’", s))
            if len(w) >= 4 and sum(x in FRMARK for x in w) + el >= 2 and not english(s):
                a = m.start() + len(s) - len(s.lstrip()); b = m.end() - (len(s) - len(s.rstrip()))
                while b > a and t[b - 1] in ',;:': b -= 1
                FR.append({'unit': uid, 'part': part, 'at': [a, b], 'lang': 'fr'})
for uid, part, x, y, lang in SPANS:
    t = parts(U[uid])[part]; a = t.index(x); b = t.index(y, a) + len(y)
    FR.append({'unit': uid, 'part': part, 'at': [a, b], 'lang': lang, 'hand': True})
# hand spans and French runs take the place of the Latin runs they overlap; a French run inside a hand span goes
def over(p, q): return (p['unit'], p['part']) == (q['unit'], q['part']) and p['at'][0] < q['at'][1] and q['at'][0] < p['at'][1]
hand = [r for r in FR if r.get('hand')]
FR = [r for r in FR if r.get('hand') or not any(over(r, h) for h in hand)]
keep = [r for r in J + grc if not any(over(r, f) for f in FR)] + FR
res = []
for r in keep:
    t = parts(U[r['unit']])[r['part']]; a, b = r['at']
    s = t[a:b].strip()
    if not s or any(s.startswith(d) or d in s for d in DROP) and not r.get('hand'): continue
    res.append({'unit': r['unit'], 'part': r['part'], 'at': [a, b], 'lang': r['lang'], 'text': t[a:b], 'before': t[max(0, a - 150):a], 'after': t[b:b + 300]})
order = {u: i for i, u in enumerate(U)}
res.sort(key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][0]))
for i, r in enumerate(res): r['id'] = 'r%d' % i
res = [dict({'id': r.pop('id')}, **r) for r in res]
for f in glob.glob(D + '/in/g*'): os.remove(f)
B = [res[i:i + 100] for i in range(0, len(res), 100)] or [[]]
LN = {'la': ('Latin', 'LATIN'), 'fr': ('French', 'FRENCH'), 'grc': ('Greek', 'GREEK')}
def slash(r, t, off):
    # a paragraph, verse-line or letter break joins two words with no space in `text`: show it as " / " in the batch (as sys_gloss.py)
    u = U[r['unit']]; pp = u.get('para') if r['part'] == 't' else u['notes'][int(r['part'][1:])].get('para')
    for p in sorted((p for p in pp or [] if off < p < off + len(t)), reverse=True): t = t[:p - off] + ' / ' + t[p - off:]
    return t
for k, part in enumerate(B):
    txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note',
           LN[r['lang']][0], slash(r, r['before'], r['at'][0] - len(r['before'])), LN[r['lang']][1], slash(r, r['text'], r['at'][0]),
           slash(r, r['after'], r['at'][1])) for r in part]
    open('%s/in/g%03d.txt' % (D, k), 'w', encoding='utf-8').write('\n'.join(txt))
    json.dump(part, open('%s/in/g%03d.json' % (D, k), 'w', encoding='utf-8'), ensure_ascii=False)
import collections
print(KEY, len(res), 'runs', dict(collections.Counter(r['lang'] for r in res)), len(B), 'batches')
for r in res: print(' ', r['id'], r['unit'], r['part'], r['lang'], '|', r['text'][:150])
