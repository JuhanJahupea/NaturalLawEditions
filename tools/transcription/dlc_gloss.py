# dlc_gloss.py: the hand corrections of the gloss runs of De Lolme's The Constitution of England (1784), after
# `sys_gloss.py batches work/delolme/gloss --ed delolme-constitution-1784`. It reads the finder's runs (work/delolme/gloss/raw/,
# a copy of in/ as the finder wrote it), applies the lists below and writes work/delolme/gloss/in/gNNN.json and .txt in the
# finder's format. Prompt: tools/transcription/GLOSS_PROMPT_DLC.md. Usage: python3 tools/transcription/dlc_gloss.py work/delolme/gloss
# - DROP: English, names, titles of laws or books, and the later repeats of a term already glossed (Magna Charta, Habeas Corpus,
#   Aula Regis, Actiones legis).
# - SPAN: a run widened to the whole quotation the finder cut, or narrowed to its Latin (the new text must stand once in the part,
#   over the old run); the other runs it covers go.
# - ADD: Latin the finder missed (italic in the print).
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = sys.argv[1]
T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', 'delolme-constitution-1784', 'text.json')))['units']}
DROP = {'r6', 'r16', 'r19', 'r20', 'r23', 'r27', 'r29', 'r30', 'r31', 'r39', 'r48', 'r50', 'r51', 'r73', 'r75', 'r76', 'r77', 'r78',
        'r79', 'r80', 'r83', 'r105', 'r106', 'r107', 'r109', 'r110', 'r112', 'r126', 'r132', 'r133', 'r134', 'r135', 'r139', 'r140',
        'r144', 'r147', 'r148', 'r149'}
SPAN = {
    'r0': 'novus seclorum nascitur ordo',
    'r2': 'Apud Francos vero, sensim pedetentimque, jure haereditario ad haeredes transierunt feuda; quod labente saeculo nono incipit',
    'r7': 'Nullus liber homo capiatur, vel imprisonetur, vel dissesietur de libero tenemento suo, vel libertatibus vel liberis '
          'consuetudinibus suis; aut utlagetur, aut exuletur, aut aliquo modo destruatur; nec super eum ibimus, nec super eum mittemus, '
          'nisi per legale judicium parium suorum, vel per legem terrae. Nulli vendemus, nulli negabimus, aut differemus, justitiam vel rectum',
    'r15': 'de arduis negotiis regni tractaturi, & consilium impensuri',
    'r18': 'Quanto quis illustrior, tanto magis falsi ac festinantes',
    'r36': 'Ita Ius civile habemus constitutum, ut causâ cadat is qui non quemadmodum oportet egerit',
    'r40': 'Ubi tu es, qui me vadatus es? Ubi tu es qui me citasti? Ecce ego me tibi sisto; tu contra & te mihi siste',
    'r44': 'AIO bovem Maevii servum meum, Stichum, cornu petiisse & occidisse, eoque nomine Maevium, aut servi aestimationem praestare, '
           'aut bovem mihi noxae dare, oportere',
    'r49': 'Actionis postulationes & editiones, their inficiationes, exceptiones, sponsiones, replicationes, duplicationes',
    'r56': 'Quae dolo malo facta esse dicentur, si de his rebus alia actio non erit, & justa causa esse videbitur, JUDICIUM DABO',
    'r58': 'Minoribus xxv annis succurrit Praetor',
    'r69': 'de medietate linguae',
    'r70': 'decem or octo tales',
    'r71': 'Et super totâ materiâ petunt discretionem Justiciariorum',
    'r74': 'Habeas corpus ad subjiciendum',
    'r88': 'Nihil unquam acceptum à plebe tanto gaudio traditur: concursum itaque Curiam esse, prehensatasque exeuntium manus, Patres vere appellatos',
    'r91': 'celebrare domestica facta',
    'r92': 'Tacete, quaeso, Quirites. Plus enim ego quam vos quid reipublicae expediat intelligo. Quâ voce auditâ, omnes pleno '
           'venerationis silentio, majorem ejus autoritatis quam alimentorum suorum curam egerunt',
    'r95': 'Quid enim majus est, si de jure Augurum quaerimus',
    'r97': 'quam posse a summis imperiis & summis potestatibus Comitatus & Concilia, vel instituta dimittere, vel habita rescindere! '
           'Quid gravius, quam rem susceptam dirimi, si unus Augur ALIUM (id est, alium diem) dixerit',
    'r98': 'Videat Consul ne quid detrimenti Respublica capiat',
    'r103': 'Legem si non jure rogata est, tollere possunt; ut Tetiam, decreto Collegii, ut Livias, consilio Philippi, Consulis & Auguris',
    'r108': 'εὖ and τόπος',
    'r113': 'Omnia jura (Regum) omnia insignia, primi Consules tenuere; id modò cautum est ne si ambo fasces haberent, duplicatus terror videretur',
    'r117': 'Quod Populus in se jus dederit, eo Consulem usurum; non ipsos libidinem ac licentiam suam pro lege habituros',
    'r121': 'Ab Tribunis, velut per interregnum, concilio Plebis habito, apparuit quae ex promulgatis Plebi, quae latoribus, gratiora '
            'essent; nam de foenore atque agro rogationes jubebant, de plebeio Consulatu antiquabant (antiquis stabant): & perfecta '
            'utraque res esset, ni Tribuni se in omnia simul consulere Plebem dixissent',
    'r129': 'Legio Campana quae Rhegium occupaverat, obsessa, deditione factâ, securi percussa est',
    'r131': 'I Lictor, colliga manus. Caput obnubito. Arbori infelici suspendito',
    'r136': 'Sed eodem illo tempore, Graeciae morem imitati, (Majores nostri) verberibus animadvertebant in cives, de condemnatis ultimum supplicium sumptum',
    'r141': 'SI QUIS CARMEN OCCENTASSIT, ACTITASSIT, CONDIDISSIT, QUOD ALTERI FLAGITIUM FAXIT, CAPITAL ESTO',
    'r145': 'Nec super eum ibimus, nec super eum mittemus, nisi per legale judicium parium vel per legem terrae',
    'r150': 'Nescis, mî filî, quam parvâ cum sapientiâ regitur mundus',
    'r152': 'Cunctas Nationes & Urbes, Populus, aut Priores, aut Singuli, regunt. Delecta ex his & constituta Reipublicae forma, laudari '
            'facilius quàm evenire; vel si evenit, haud diuturna esse potest',
}
ADD = [('B1.2.8', 't', 'quasi per saltum'), ('B1.2.10', 'n0', 'ad faciendum & consentiendum'), ('B1.2.12', 't', 'de Tallagio non concedendo'),
       ('B1.9.19', 't', 'lex sub lege graviori'), ('B1.10.3', 't', 'ac etiam capias'), ('B1.10.5', 't', 'licet antestari'),
       ('B1.10.14', 'n0', 'Dies Fasti & Nefasti'), ('B1.10.18', 't', 'Officina Justitiae'), ('B1.10.18', 'n0', 'Pone per vadium'),
       ('B1.10.18', 'n0', 'salvos plegios'), ('B1.10.20', 'n0', 'Hanaperium & Parva baga'), ('B1.11.5', 't', 'in albo'),
       ('B1.11.6', 't', 'Unde Liberi'), ('B1.11.6', 't', 'Unde Cognati'), ('B1.11.8', 'n1', 'Ius Praetorium'),
       ('B1.11.8', 'n1', 'Ius Honorarium'), ('B1.11.12', 't', 'non inventus'), ('B1.11.14', 'n0', 'Leges annuae'),
       ('B1.13.6', 't', 'in capita'), ('B1.14.3', 't', 'de odio & atiâ'), ('B1.14.3', 't', 'de homine replegiando'),
       ('B1.14.11', 'n0', 'Execrabile Statutum'), ('B2.8.1', 'n0', 'quae ex imperitissimis constat'), ('B2.14.9', 'n0', 'in Banco Reginae'),
       ('B2.15.12', 't', 'imperium in imperio'), ('B2.16.4', 'n0', 'Magistratus sine provocatione'), ('B2.16.7', 't', 'Lex Calpurnia de repetundis'),
       ('B2.16.49', 'n0', 'cervicem furcae inserere'), ('B2.16.52', 'n0', 'De Haeretico comburendo'), ('B2.18.20', 't', 'principiis obsta')]


def part(u, p): return T[u]['text'] if p == 't' else T[u]['notes'][int(p[1:])]['text']


def ctx(r):
    t = part(r['unit'], r['part']); a, b = r['at']
    assert t[a:b] == r['text'], (r['id'], t[a:b], r['text'])
    r['before'] = t[max(0, a - 150):a]; r['after'] = t[b:b + 300]
    return r


R = [r for f in sorted(glob.glob(os.path.join(D, 'raw', 'g*.json'))) for r in json.load(open(f))]
ids = {r['id'] for r in R}
assert DROP <= ids and set(SPAN) <= ids, (DROP - ids, set(SPAN) - ids)
out, gone = [], set(DROP)
for r in R:
    if r['id'] in SPAN:
        t = part(r['unit'], r['part']); s = SPAN[r['id']]
        hits = [m.start() for m in re.finditer(re.escape(s), t) if m.start() < r['at'][1] and m.start() + len(s) > r['at'][0]]
        assert len(hits) == 1, (r['id'], s, hits)
        r['at'] = [hits[0], hits[0] + len(s)]; r['text'] = s
        for q in R:   # the runs the wider span covers
            if q is not r and q['unit'] == r['unit'] and q['part'] == r['part'] and r['at'][0] <= q['at'][0] and q['at'][1] <= r['at'][1]: gone.add(q['id'])
for r in R:
    if r['id'] not in gone: out.append(ctx(r))
for k, (u, p, s) in enumerate(ADD, 1):
    t = part(u, p); hits = [m.start() for m in re.finditer(re.escape(s), t)]
    assert len(hits) == 1, (u, p, s, hits)
    assert not any(q['unit'] == u and q['part'] == p and not (q['at'][1] <= hits[0] or q['at'][0] >= hits[0] + len(s)) for q in out), (u, s)
    out.append(ctx({'id': 'a%d' % k, 'unit': u, 'part': p, 'at': [hits[0], hits[0] + len(s)], 'lang': 'la', 'text': s}))
order = {u: i for i, u in enumerate(T)}
out.sort(key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][0]))
for f in glob.glob(os.path.join(D, 'in', 'g*')): os.remove(f)
B = [out[i:i + 70] for i in range(0, len(out), 70)]
for k, b in enumerate(B):
    txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', 'Latin' if r['lang'] == 'la' else 'Greek',
           r['before'], 'LATIN' if r['lang'] == 'la' else 'GREEK', r['text'], r['after']) for r in b]
    open(os.path.join(D, 'in', 'g%03d.txt' % k), 'w').write('\n'.join(txt))
    json.dump(b, open(os.path.join(D, 'in', 'g%03d.json' % k), 'w'), ensure_ascii=False)
print(len(R), 'runs found;', len(gone & ids), 'dropped or joined;', len(SPAN), 'widened;', len(ADD), 'added;', len(out), 'runs in', len(B), 'batches')
