# Convert Heineccius's Elementa iuris naturae et gentium (Halle 1738) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_heineccius_elementa_1738.py <data.json>
# data.json is built from the page transcription by tools/transcription/hei38_data.py (texts/heineccius-elementa-1738/).
# Every reuse table comes from a pass (editions/heineccius-elementa-1738/passes/).
import collections, html, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'heineccius-elementa-1738'
MAN = load(os.path.join(ROOT, 'editions', ED, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('JBP46', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De iure belli ac pacis libri tres', 'Amstelaedami [Amsterdam]: Ioannes Blaeu, 1646', '1646', 'la',
     'The grotius-de-jure-belli-1646 edition of this collection.'),
    ('OFF73', 'pufendorf-de-officio-1673', 'Samuel Pufendorf', 'De officio hominis et civis juxta legem naturalem libri duo', 'Londini Scanorum [Lund]: Adam Junghans, 1673', '1673', 'la',
     'The pufendorf-de-officio-1673 edition of this collection.'),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('SEN', 'seneca-latin', 'Lucius Annaeus Seneca', 'Tragedies, dialogues, De beneficiis, De clementia, Epistulae, Naturales quaestiones', 'Perseus Digital Library; The Latin Library', '1st c. AD', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); the Dialogi and Naturales quaestiones from The Latin Library (tools/transcription/latin_sources.py).'),
    ('DJN88', 'pufendorf-de-jure-naturae-1688', 'Samuel Pufendorf', 'De jure naturae et gentium libri octo', 'Amstelodami: apud Andream ab Hoogenhuysen, 1688', '1688', 'la',
     'The pufendorf-de-jure-naturae-1688 edition of this collection.'),
]
EXTRA = {t: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t, t)} for t in ('grotius-de-jure-belli-1646', 'pufendorf-de-officio-1673', 'pufendorf-de-jure-naturae-1688')}

titles = {k: html.unescape(re.sub(r'<[^>]+>', '', v)) for k, v in D['titles'].items()}

def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    if s.get('margin'): rec['margin'] = s['margin']
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec

X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'])
write_text(ED, titles, X.units)
# the concordance of printed § numerals and the cross-references that need a word (tools/transcription/hei38_data.py)
XR = D.get('xrefs', [])
odd = [r for r in XR if not r['to'] or r['how'] != 'series' or r['statementFound'] is False]
dump({'edition': ED, 'description': "The § numerals of the 1738 print. id: the unit (the § by place in its book, as in the English of 1741); printed: the numeral "
      "at the head of the §; value: its value; series: the numeral of its run (the printed one, except a lone misprint inside a run). Heineccius's "
      "cross-references cite the printed numerals: a numeral resolves by the series; where two §§ print it, by the statement number after it, if it "
      "stands in one of them. The text marks each reference as a link (xr). xrefs: the references that are not linked, that two §§ print, that "
      "go to the other book, or whose statement number does not stand in the target (a slip of Heineccius or of the transcription). "
      "%d references, %d linked." % (len(XR), sum(1 for r in XR if r['to'])),
      'numerals': D.get('numerals', []),
      'xrefs': odd}, os.path.join(ROOT, 'editions', ED, 'provenance', 'numerals.json'))
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where a source answers the question of a section and Heineccius answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(ROOT, 'editions', ED, 'layers', 'divergences.json'))
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription')); import cg_tables
TX, EXTRA = cg_tables.texts(ED, TX, EXTRA)   # the texts that only the citation rows name (passes/additions.json, step CG)
cat_reuse, replaced = write_tables(ED, {}, TX, {}, cg_tables.DESCRIPTION, EXTRA)   # the description of a table with no pass: the citation rows
provenance(ED, 'texts/heineccius-elementa-1738/HEI38.json and HEI38N.json via tools/transcription/hei38_data.py', [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Heineccius', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Heineccius, Elementa iuris naturae et gentium 1738'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['kind'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
