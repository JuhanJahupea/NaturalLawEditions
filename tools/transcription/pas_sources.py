# pas_sources.py <date>: the Essay on the Passions' rows on texts the collection holds, found by Hutcheson's own references.
# Writes editions/hutcheson-passions-1728/passes/<text>.json for:
#   hutcheson-inquiry-1726   his references to the Inquiry ("Treat. I", "Treat. II. Sect. 5. Art. 7"; the preface explains the
#                            numbering), linked to the units of the Inquiry edition; "last Parag." goes to the section's last unit;
#   grotius-de-jure-belli-1646  the two notes that name Grotius;
#   grotius-barbeyrac-1724, pufendorf-barbeyrac-1734  the two places that cite Barbeyrac's notes (Grotius I.1.10, note 4;
#                            Pufendorf IV.1.7, note 1), read in the collection's transcriptions (texts/);
#   cicero-latin             De finibus I, Tusculans IV, De natura deorum II.95 (his "lib. 2. cap. 37"), read against Perseus.
# References inside the Essay (to Treatises III and IV) and to works the collection does not hold (Plato, Shaftesbury, King,
# Clarke, Wollaston, Livy, Marcus Aurelius, Epictetus, Simplicius) are not rows.
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
DATE = sys.argv[1]
ED = 'hutcheson-passions-1728'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
INQ = json.load(open(os.path.join(ROOT, 'editions', 'hutcheson-inquiry-1726', 'text.json'), encoding='utf-8'))['units']
INQU = {u['id']: u for u in INQ}
JBP = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', 'grotius-de-jure-belli-1646', 'text.json'), encoding='utf-8'))['units']}
SEG = {(s.get('work'), s['locus']): s for s in json.load(open(os.path.join(ROOT, 'work', 'latlib', 'segments.json'))) if s.get('src') == 'CIC'}


def part_text(u, part): return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


def span(text, a, b=None):
    i = text.find(a); assert i >= 0, (a, text[:200])
    if b is None: return i, i + len(a)
    j = text.find(b, i); assert j >= 0, (b, text[i:i + 300])
    return i, j + len(b)


def opening(t, n=25):
    w = t.split(); return ' '.join(w[:n]) + (' …' if len(w) > n else '')


def plain(t): return re.sub(r'-\n', '', re.sub(r'<[^>]+>', '', t)).replace('ſ', 's').replace('\n', ' ')


ROWS = {}


def row(to, uid, part, a, b=None, **k):
    t = part_text(U[uid], part); i, j = span(t, a, b)
    r = {'id': None, 'unit': uid, 'at': [[part, i, j]], 'page': '', 'inNote': part != 't', 'status': 'match', 'step': 'C', 'passage': t[i:j]}
    r.update(k); ROWS.setdefault(to, []).append(r)


# ---------- the Inquiry ----------
def last_of(sec): return [u['id'] for u in INQ if u['id'].startswith(sec + '.')][-1]


INQ_REFS = [  # unit, part, the reference as printed, Inquiry unit, what Hutcheson cites
    ('Pref.6', 't', 'in the Inquiry into Moral Good and Evil, in the first and fifth Sections', 'II.1.1', 'Treatise II, sections I and V'),
    ('Pref.6', 't', 'in the Inquiry into Moral Good and Evil, in the first and fifth Sections', 'II.5.1', 'Treatise II, sections I and V'),
    ('III.1.1', 'n0', 'INQUIRY into BEAUTY.', 'I.1.0', 'Treatise I'),
    ('III.1.1', 'n2', 'Treat. II. Sect. 5. Art. 7.', 'II.5.7', None),
    ('III.1.2', 'n0', 'Treat. I.', 'I.1.0', 'Treatise I'),
    ('III.1.2', 'n1', 'Treat. II. Sect. 5. Art. 3–8.', 'II.5.3', 'Treatise II, sect. 5, art. 3–8'),
    ('III.1.2', 'n2', 'Treat. I. Sect. 1. Art. 7.', 'I.1.7', None),
    ('III.1.2', 'n2', 'Treat. II. Sect. 6. Art. 6.', 'II.6.6', None),
    ('III.1.2', 'n3', 'Treat. II. Sect. 3. last Parag.', last_of('II.3'), 'the last paragraph of Treatise II, sect. 3'),
    ('III.2.3', 'n0', 'Treatise II. Sect. 2. Art. 4. p. 143.', 'II.2.4', None),
    ('III.2.3', 'n2', 'Treatise II. Sect. 7. Art. 9, last Parag.', 'II.7.9', 'the last paragraph of Treatise II, sect. 7, art. 9'),
    ('III.3.2', 'n1', 'Treat. I. Sect. 1. Art. 10.', 'I.1.10', None),
    ('III.4.5', 'n0', 'Treat. II. Sect. 5. Art. 7.', 'II.5.7', None),
    ('III.4.5', 'n1', 'Treat. II. Sect. 3. last Paragraph.', last_of('II.3'), 'the last paragraph of Treatise II, sect. 3'),
    ('III.5.3', 'n0', 'Treat. II. Sect. 4. Art. 4. last Paragraph.', 'II.4.4', 'the last paragraph of Treatise II, sect. 4, art. 4'),
    ('III.5.4', 'n0', 'Treat. II. Sect. 6.', 'II.6.1', 'Treatise II, sect. 6'),
    ('III.5.6', 'n0', 'Treat. II. Sect. 7, 9. Cor. 3.', 'II.7.9', 'Treatise II, sect. 7, art. 9, corollary 3'),
    ('III.5.6', 'n1', 'Treat. II. Sect. 6. Art. 1.', 'II.6.1', None),
    ('III.5.8', 'n0', 'Treat. II. Sect. 5. Art. 4.', 'II.5.4', None),
    ('III.5.10', 'n0', 'Treat. 2. Sect. 3. last Paragraph.', last_of('II.3'), 'the last paragraph of Treatise II, sect. 3'),
]
for uid, part, ref, to, what in INQ_REFS:
    assert to in INQU, to
    if what is None:
        m = re.match(r'(I+)\.(\d+)\.(\d+)$', to); what = 'Treatise %s, sect. %s, art. %s' % m.groups()
    row('hutcheson-inquiry-1726', uid, part, ref, family='Hu', work='Hutcheson, Inquiry (1726)', locus=to, toUnit=to, label='citation',
        confidence=0.95, source=opening(INQU[to]['text']), reason="Hutcheson's reference to the Inquiry: %s (the preface calls the Inquiry's two parts Treatises I and II)." % what,
        links=[])

# ---------- Grotius, De iure belli ac pacis ----------
row('grotius-de-jure-belli-1646', 'IV.1.7', 'n0', 'Thus Grotius distinguishes the Reasons of War, into the Justificae, and Suasoriae.', family='G',
    work='Grotius, De iure belli ac pacis (1646)', locus='II.22.1', toUnit='II.22.1', label='citation', confidence=0.9,
    source=JBP['II.22.1']['text'][:JBP['II.22.1']['text'].find('Polybius')].strip(),
    reason="Hutcheson names Grotius's division of the causes of war into justificae and suasoriae, which Grotius states in II.22.1 (first in II.1.1); he gives no place. His justifying and exciting reasons follow it.",
    links=[])
s = JBP['III.1.8']['text']
row('grotius-de-jure-belli-1646', 'IV.3.11', 'n0', 'See Grotius de Jure Bell. Lib. 3. c. 1.', family='G', work='Grotius, De iure belli ac pacis (1646)',
    locus='III.1', toUnit='III.1.8', label='citation', confidence=0.9, source=s[:s.find('res non item.') + len('res non item.')],
    reason="Hutcheson cites the chapter (Lib. 3. c. 1). Its account of signs, speech and lies, which his distinction of signs answers, runs from III.1.8 to III.1.17.",
    links=[])

# ---------- Barbeyrac's notes ----------
def page(f, scan):
    d = json.load(open(os.path.join(ROOT, 'texts', f), encoding='utf-8'))
    return next(p for p in d['pages'] if p['scan'] == scan)


p = page('grotius-barbeyrac-1724/GRO24T1.json', 102)
n = plain(next(x for x in p['notes'] if x['mark'] == '(4)' and x['sec'] == '§. X')['text'])
a = n.find('Et il ne faut'); src = n[:a].strip() if a > 0 else opening(n, 40)
row('grotius-barbeyrac-1724', 'IV.1.28', 't', 'Mr. Barbeyrac, in his Annotations upon Grotius,', 'to act in a certain manner.', family='Bb',
    work="Barbeyrac's notes on Grotius, Droit de la guerre et de la paix (1724)", locus='Liv. I ch. I § 10 note 4', page='GRO24T1.p102',
    label='citation', confidence=0.85, source=src,
    reason="Hutcheson cites Barbeyrac's note on Grotius I.1.10 (his note: Lib. I. Chap. 1. Sect. 10), which runs over pp. 48-50: law and obligation impose an "
           "'indispensable necessity' only through the will of a superior. Hutcheson reads it as the obligation of interest.",
    links=[['archive.org, p. 48', 'https://archive.org/details/le-droit-de-la-guerre-t-1-grotius/page/n101/mode/1up']])
p = page('pufendorf-barbeyrac-1734/PUF34T1.json', 658)
n = plain(next(x for x in p['notes'] if x['mark'] == '(1)' and x['sec'] == '§. VII')['text'])
row('pufendorf-barbeyrac-1734', 'IV.3.8', 'n0', 'Barberack’s Notes on Puffendorf, Lib. iv. c. 1, 7.', family='Bb',
    work="Barbeyrac's notes on Pufendorf, Droit de la nature et des gens (1734)", locus='Liv. IV ch. I § 7 note 1', page='PUF34T1.p658',
    label='citation', confidence=0.85, source=n[:n.find('I. Quand on parle')].strip(),
    reason="Hutcheson cites Barbeyrac's note on Pufendorf IV.1.7 for the 'Moralists of late' who judge speech by its public use: Barbeyrac rules truth, silence "
           "and feigning by religion, self-love and sociability. The edition of 1734 stands in for the one Hutcheson read.",
    links=[['archive.org, p. 504', 'https://archive.org/details/ledroitdelanatur01pufe/page/n657/mode/1up']])

# ---------- Cicero ----------
def cic(uid, part, a, b, work, loc, label, reason, sa=None, sb=None):
    s = SEG[(work, loc)]
    src = s['text'] if sa is None else s['text'][span(s['text'], sa, sb)[0]:span(s['text'], sa, sb)[1]]
    row('cicero-latin', uid, part, a, b, family='C', work='Cicero, ' + work, locus=loc, label=label, confidence=0.9, source=src, reason=reason,
        links=[['Perseus', s['url']]])


cic('III.1.3', 'n0', 'See Cicero de finib. lib. 1.', None, 'De finibus', '1.30', 'citation',
    "Hutcheson cites the first book of De finibus, Torquatus' account of Epicurus, for the view that all desires are selfish. The account begins at I.30.",
    'omne animal', 'summum malum')
cic('IV.0.7', 't', 'The one that of the old Epicureans, as it is beautifully explained in the first Book of Cicero, De', 'finibus;', 'De finibus', '1.30', 'citation',
    "Hutcheson names the first book of De finibus for the Epicurean opinion that all desires reduce to self-love.", 'omne animal', 'summum malum')
cic('III.3.1', 't', 'Cicero, in the Fourth Book of Tusculan Questions, gives from the Stoicks', 'Fear and Sorrow.', 'Tusculanae disputationes', '4.11', 'loose paraphrase',
    "Hutcheson gives Cicero's Stoic division of the passions: two from opinions of good, libido and laetitia, two from opinions of evil, metus and aegritudo, "
    "each as its object is present or future.", 'partes autem perturbationum', 'aegritudine instantia.')
cic('III.3.1', 't', 'To this general Division he subjoins many', 'four Passions;', 'Tusculanae disputationes', '4.16', 'citation',
    "The subdivisions of the four passions begin at Tusculans IV.16.", 'Sed singulis perturbationibus', 'et si quae sunt de genere eodem')
cic('IV.6.5', 'n0', 'De Nat. Deor. Lib. 2. cap. 37. Ex Aristotele.', None, 'De natura deorum', '2.95', 'citation',
    "Hutcheson's note gives the place of the supposition he borrows from Cicero: Aristotle's men who have always lived under the earth (De natura deorum II.95, "
    "chapter 37 in the old numbering).", 'Praeclare ergo Aristoteles', 'vim deorum')

DESC = {
    'hutcheson-inquiry-1726': ("Hutcheson's references to his Inquiry (Treatises I and II) in the Essay on the Passions (1728), linked to the Inquiry edition.", 'source (Inquiry)'),
    'grotius-de-jure-belli-1646': ("Hutcheson's references to Grotius, De iure belli ac pacis, in the Essay on the Passions (1728).", 'source (Grotius)'),
    'grotius-barbeyrac-1724': ("Hutcheson's reference to Barbeyrac's notes on Grotius in the Essay on the Passions (1728).", 'source (Barbeyrac)'),
    'pufendorf-barbeyrac-1734': ("Hutcheson's reference to Barbeyrac's notes on Pufendorf in the Essay on the Passions (1728).", 'source (Barbeyrac)'),
    'cicero-latin': ("Hutcheson's references to Cicero in the Essay on the Passions (1728), read against the Perseus text.", 'source (Cicero)'),
}
LAYER = {
    'hutcheson-inquiry-1726': "The collection's edition hutcheson-inquiry-1726: Leidhold's text of London 1726 (Liberty Fund 2008) from the OLL XML (editions/hutcheson-inquiry-1726/).",
    'grotius-de-jure-belli-1646': "The collection's edition grotius-de-jure-belli-1646 (editions/grotius-de-jure-belli-1646/).",
    'grotius-barbeyrac-1724': "Vision transcription of the archive.org scans (texts/grotius-barbeyrac-1724/). Barbeyrac's notes are credited to Barbeyrac (family Bb).",
    'pufendorf-barbeyrac-1734': "Vision transcription of the archive.org scans (texts/pufendorf-barbeyrac-1734/). Stands in for the edition Hutcheson read (Amsterdam 1706 or 1712). Barbeyrac's notes are credited to Barbeyrac (family Bb).",
    'cicero-latin': "Perseus Digital Library (TEI, CC BY-SA 4.0) (tools/transcription/latin_sources.py).",
}
BASE = {'hutcheson-inquiry-1726': 1000, 'grotius-de-jure-belli-1646': 2000, 'grotius-barbeyrac-1724': 3000, 'pufendorf-barbeyrac-1734': 4000, 'cicero-latin': 5000}
os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
for to, rows in ROWS.items():
    for k, r in enumerate(rows): r['id'] = BASE[to] + k
    P = {'format': 'nle-pass/1', 'edition': ED, 'text': to, 'date': DATE, 'textLayer': LAYER[to],
         'table': {'pass': 'editions/%s/passes/%s.json' % (ED, to),
                   'steps': {'C': "Hutcheson's references, found by hand in his notes and text and read against the source (tools/transcription/pas_sources.py)"},
                   'description': DESC[to][0] + " status match: confidence >= 0.5.", 'sourceLabel': DESC[to][1]},
         'rows': rows}
    json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', to + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    for r in rows: print(to, r['id'], r['unit'], r['locus'], '|', r['passage'][:50], '|', r['source'][:60])
