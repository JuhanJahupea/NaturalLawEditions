# Convert Cumberland's De legibus naturae (London 1672) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_cumberland_de_legibus_1672.py <data.json>
# data.json is built from the page transcription by tools/transcription/cum72_data.py (texts/cumberland-de-legibus-1672/).
# Every reuse table comes from a pass (editions/cumberland-de-legibus-1672/passes/).
import collections, html, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'cumberland-de-legibus-1672'
MAN = load(os.path.join(ROOT, 'editions', ED, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('JBP46', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De iure belli ac pacis libri tres', 'Amstelaedami [Amsterdam]: Ioannes Blaeu, 1646', '1646', 'la',
     'The grotius-de-jure-belli-1646 edition of this collection.'),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('SEN', 'seneca-latin', 'Lucius Annaeus Seneca', 'Tragedies, dialogues, De beneficiis, De clementia, Epistulae, Naturales quaestiones', 'Perseus Digital Library; The Latin Library', '1st c. AD', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); the Dialogi and Naturales quaestiones from The Latin Library (tools/transcription/latin_sources.py).'),
]
EXTRA = {t: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t, t)} for t in ('grotius-de-jure-belli-1646',)}

titles = {k: html.unescape(re.sub(r'<[^>]+>', '', v)) for k, v in D['titles'].items()}

def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    if s.get('margin'): rec['margin'] = s['margin']
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec

X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'])
write_text(ED, titles, X.units)
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where Grotius answers the question of a section and Cumberland answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(ROOT, 'editions', ED, 'layers', 'divergences.json'))
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
provenance(ED, 'texts/cumberland-de-legibus-1672/CUM72.json and CUM72M.json via tools/transcription/cum72_data.py', [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Cumberland', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Cumberland, De legibus naturae 1672'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['kind'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
