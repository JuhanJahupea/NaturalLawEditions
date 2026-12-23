# tob_gloss_prep.py: edit the gloss batches of Turnbull's Observations upon Liberal Education after `sys_gloss.py batches
# work/turnbull_obs/gloss --ed turnbull-observations-1742`. Usage: python3 tools/transcription/tob_gloss_prep.py
# sys_gloss.py finds Latin and Greek. It cuts a Latin quotation at words it cannot tell from English ("est", "in", "sunt", "non"),
# and it takes names and titles for Latin. Here:
#  - Runs that are not Latin to translate are dropped: names in English sentences ("Prodicus the Cean, Gorgias Leontinus, and
#    Polus", "Minucius Scaevola the augur"), a speaker's name run on with the next ("Hippias.CAL"), and titles of books
#    ("Sanctii Minerva", "Historiae selectae e profanis scriptoribus", "de causis corruptae eloq.", "pictura veterum").
#  - The quotations the finder cut in pieces or began late are set by hand (SPANS: from the first words to the last ones), from the
#    first word of the quotation to its last; a reference after it ("HOR.", "EP. l. 2.") is left out. The runs they overlap go.
#  - The other runs stand as the finder set them.
# The batch files (<dir>/in/gNNN.json and .txt) are written again in sys_gloss.py's form.
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

D = os.path.join(ROOT, 'work', 'turnbull_obs', 'gloss')
ED = 'turnbull-observations-1742'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
R = [r for f in sorted(glob.glob(D + '/in/g*.json')) for r in json.load(open(f))]
if any(r['id'].startswith('m') for r in R): sys.exit('the batches are already edited: run sys_gloss.py batches first')
DROP = {'Hippias.CAL', 'Alas! Damocles', 'Bacis and Sibylla', 'Prodicus the Cean, Gorgias Leontinus, and Polus', 'Ephorus and Theopompus',
        'Minucius Scaevola the augur', 'Academic, Diodotus the Stoic', 'Pollio, of Messala, of Lollius, of Maecenas', 'amicitia & de senectute',
        'pictura veterum', 'Sanctii Minerva', 'Historiae selectae e profanis scriptoribus', 'causis corruptae', 'circa initium'}


def part_text(u, p): return U[u]['text'] if p == 't' else U[u]['notes'][int(p[1:])]['text']


out = [dict(r, at=list(r['at'])) for r in R if r['text'] not in DROP]
dropped = len(R) - len(out)
SPANS = [('HT1', 't', 'Nunquam aliud natura', 'sapientia dicit'), ('HT2', 't', 'Discite o miseri', 'Quis datus'),
         ('HT3', 't', 'Doctrina sed vim', 'pectora roborant'), ('Int.11', 't', 'Quasi enim ipsos', 'videtur habere gravitatis'),
         ('P1.76', 'n0', 'Quid non adultus', 'licentius dixerint'), ('P2.71', 't', 'Nocet empta', 'dolore voluptas'),
         ('P3.1.3', 't', 'Discite, o miseri', 'In locuplete penu'), ('P3.1.4', 't', 'Cumque iter ambiguum', 'Et tecum'),
         ('P3.1.8', 't', 'Non ego te meis', 'timidus perire'), ('P3.1.9', 't', 'Qui didicit patriae', 'missi ducis'),
         ('P3.1.11', 't', 'Insuevit pater optimus', 'Scetani dissimilis sis'), ('P3.1.12', 't', 'Neque enim, cum lectulus', 'Occurram'),
         ('P3.1.29', 't', 'Laudis amore tumes', 'morbi deponere partem'), ('P3.1.29', 't', 'Vitae Dux', 'virtutis indagatrix'),
         ('P3.1.29', 't', 'Tu inventrix legum', 'immortalitati anteponendus'), ('P3.2.22', 't', 'Sunt verba & voces', 'Possis'),
         ('P3.2.23', 't', 'Invidus, iracundus', 'commodet aurem'), ('P3.3.3', 't', 'Docte sermones', 'utriusque linguae'),
         ('P3.3.3', 't', 'Ut ipse ad meam', 'orationis facultate'), ('P3.3.8', 't', 'Quid leges sine', 'vanae proficiunt'),
         ('P3.3.10', 't', 'Frangas enim citius', 'in pravum induruerunt'), ('P3.3.14', 't', 'Adeo in teneris', 'consuescere multum est'),
         ('P3.3.19', 't', 'Quo saepius monuerit', 'rarius castigabit'), ('P3.3.19', 't', 'Molles aditus', 'fandi tempora'),
         ('P3.3.19', 't', 'Quibus rebus dexter', 'dexter modus'), ('P3.3.19', 't', 'Longum iter est', 'efficax per exempla'),
         ('P3.3.20', 't', 'Studium discendi', 'non potest, constat'), ('P3.3.34', 't', 'Neque enim gestum', 'traditus prosequatur'),
         ('P3.3.35', 't', 'Illam quicquid agit', 'mille decenter habet'), ('P3.3.37', 't', 'Dandum etiam', 'aliquid Comoedo'),
         ('P3.3.38', 't', 'Causa fuit pater', 'doctores aderat'), ('P3.3.39', 't', 'Adjecere bonae', 'artis Athenae'),
         ('P3.3.40', 't', 'Sit bona librorum', 'annumCopia'), ('P3.3.40', 't', 'Neque te ut miretur', 'paucis lectoribus'),
         ('P3.3.41', 't', 'Qui, quid sit pulchrum', 'Crantore dicit'), ('P3.4.2', 't', 'Ingenium illustre', 'malis annumerant'),
         ('P3.4.3', 't', 'Hi mores, haec duri', 'sibi nata voluptas'), ('P3.4.4', 't', 'Nocet empta', 'dolore voluptas'),
         ('P3.4.15', 't', 'Sed jam serpentum', 'Produxisse parum est'), ('P3.4.17', 't', 'Mollissima corda', 'portarum clave teneri'),
         ('P3.4.20', 't', 'Es modicus voti', 'Haec miscere nefas'), ('P3.5.7', 't', 'Cui lecta potenter', 'nec lucidus ordo'),
         ('P3.5.8', 't', 'Decipimur specie', 'Obscurus fio'), ('P3.5.18', 't', 'Nunquam veri species', 'ab utilitate dividitur'),
         ('P3.5.18', 't', 'Sed in plerisque rebus', 'ac lepos consequatur'), ('P3.5.19', 't', 'Denique sit quodvis', 'duntaxat & unum'),
         ('P3.5.26', 't', 'Quis inter haec literis', 'laudem curae putamus'), ('P3.5.27', 't', 'Nullum vitium tetrius', 'opulentis populis praedixisse'),
         ('P3.5.27', 't', 'Secundae res sapientium', 'animos fatigant'), ('P3.5.29', 't', 'Insani sapiens nomen', 'Tyrios mirare colores'),
         ('P3.5.29', 't', 'Elegans non magnificus', 'partem conspici possit'), ('Concl.5', 't', 'Rursus quid virtus', 'Circes pocula nosti'),
         ('Concl.6', 't', 'Dic mihi, Musa', 'multorum vidit, & urbes')]
for k, (uid, part, s0, s1) in enumerate(SPANS):
    t = part_text(uid, part); assert t.count(s0) == 1 and t.count(s1) == 1, (uid, s0, s1)
    a = t.index(s0); b = t.index(s1) + len(s1); assert a < b, (uid, s0)
    out = [r for r in out if not (r['unit'] == uid and r['part'] == part and r['at'][0] < b and a < r['at'][1])]
    out.append({'id': 'm%d' % k, 'unit': uid, 'part': part, 'at': [a, b], 'lang': 'la', 'text': t[a:b]})
order = {u: i for i, u in enumerate(U)}
out.sort(key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][0]))
for r in out:
    t = part_text(r['unit'], r['part']); a, b = r['at']
    r['text'] = t[a:b]; r['before'] = t[max(0, a - 150):a]; r['after'] = t[b:b + 300]
for f in glob.glob(D + '/in/g*'): os.remove(f)
B = [[]]; size = 0
for r in out:
    if len(B[-1]) >= 100 or size > 45000: B.append([]); size = 0
    B[-1].append(r); size += len(r['text']) + 450
LANG = {'la': ('Latin', 'LATIN'), 'grc': ('Greek', 'GREEK')}
for k, part in enumerate(B):
    txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', LANG[r['lang']][0],
           r['before'], LANG[r['lang']][1], r['text'], r['after']) for r in part]
    open('%s/in/g%03d.txt' % (D, k), 'w').write('\n'.join(txt)); json.dump(part, open('%s/in/g%03d.json' % (D, k), 'w'), ensure_ascii=False)
print(len(R), 'runs found;', dropped, 'dropped;', len(SPANS), 'set by hand;', len(out), 'runs', dict(collections.Counter(r['lang'] for r in out)),
      'in', len(B), 'batches', [len(b) for b in B])
