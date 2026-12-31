# Convert Grotius's De iure belli ac pacis (Amsterdam: Blaeu 1646) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_grotius_de_jure_belli_1646.py <data.json>
# data.json is built from the page transcription by tools/transcription/jbp46_data.py (texts/grotius-de-jure-belli-1646/).
# Every reuse table comes from a pass (editions/grotius-de-jure-belli-1646/passes/).
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'grotius-de-jure-belli-1646'
MAN = load(os.path.join(ROOT, 'editions', ED, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse passes
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('SEN', 'seneca-latin', 'Lucius Annaeus Seneca', 'Tragedies, dialogues, De beneficiis, De clementia, Epistulae, Naturales quaestiones', 'Perseus Digital Library; The Latin Library', '1st c. AD', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); the Dialogi and Naturales quaestiones from The Latin Library (tools/transcription/latin_sources.py).'),
    ('HAM68', 'grotius-de-jure-praedae-1605', 'Hugo Grotius', 'De jure praedae commentarius', 'Hagae Comitum [The Hague]: apud Martinum Nijhoff, 1868 (ed. H. G. Hamaker)', '1605', 'la',
     'The grotius-de-jure-praedae-1605 edition of this collection.'),
    ('MLB09', 'grotius-mare-liberum-1609', 'Hugo Grotius', 'Mare liberum sive de jure quod Batavis competit ad Indicana commercia dissertatio', 'Lugduni Batavorum [Leiden]: ex officina Ludovici Elzevirij, 1609', '1609', 'la',
     'The grotius-mare-liberum-1609 edition of this collection.'),
    ('LAI20', 'bellarmine-de-laicis-1620', 'Robert Bellarmine', 'De laicis sive saecularibus', 'Parisiis [Paris]: Petrus Billaine, 1620 (Disputationes, tom. II)', '1620', 'la',
     'The bellarmine-de-laicis-1620 edition of this collection.'),
    ('POT10', 'bellarmine-de-potestate-1610', 'Robert Bellarmine', 'Tractatus de potestate summi pontificis in rebus temporalibus adversus Gulielmum Barclaium',
     'Romae [Rome]: ex typographia Bartholomaei Zannetti, 1610', '1610', 'la', 'The bellarmine-de-potestate-1610 edition of this collection.'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if t[1].startswith(('grotius-', 'bellarmine-'))}

titles = {k: html.unescape(re.sub(r'<[^>]+>', '', v)) for k, v in D['titles'].items()}

def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    if s.get('margin'): rec['margin'] = s['margin']
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec

# the variants layer (tools/transcription/jbp_1631.py write): its marks in data.json (spans v73 and d58, notes flagged "added") are read
# back and must be those of its items; the text holds none of them
OLD_TITLE = 'reading of 1631 or 1632 (the card names the print)'
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
_vp = os.path.join(ROOT, 'editions', ED, 'layers', 'changes-1631-1632.json')
if os.path.exists(_vp):
    _vi = load(_vp)['items']
    for _it in _vi:
        assert X.var_at.get(_it['id'], []) == _it.get('at', []), _it['id']
        assert X.older.get(_it['id'], []) == _it.get('otherReadings', []), _it['id']
        assert X.whole.get(_it['id'], []) == _it.get('wholeNotes', []), _it['id']
    assert set(X.var_at) | set(X.older) | set(X.whole) <= {_it['id'] for _it in _vi}
    print('variants layer: %d items, their marks in data.json as the items give them' % len(_vi))
else: assert not X.var_at and not X.older
write_text(ED, titles, X.units)
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where a source answers the question of a section and Grotius answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(ROOT, 'editions', ED, 'layers', 'divergences.json'))
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
provenance(ED, 'texts/grotius-de-jure-belli-1646/JBP46.json via tools/transcription/jbp46_data.py', [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Grotius', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Grotius, De iure belli ac pacis 1646'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(ROOT, 'editions', ED, 'edition.json'); MAN = load(p)
lay = [l for l in MAN.get('layers', []) if l['id'] != 'changes-1631-1632']
if os.path.exists(_vp):
    # the readings of Amsterdam 1631 and 1632, from tools/transcription/jbp_1631.py write (a variants layer, as Vattel's changes-1773)
    lay.append({'id': 'changes-1631-1632', 'file': 'layers/changes-1631-1632.json', 'kind': 'variants', 'label': '1631 and 1632 editions', 'default': False,
                'tooltip': 'The readings of the editions of 1631 and 1632 where their words differ from 1646, read on the page images, and the annotations '
                           'Grotius added in 1642, which they lack. Green: the 1646 words that 1631 or 1632 has otherwise or has not; struck through: '
                           'words of 1631 or 1632 that 1646 drops.',
                'tag': '1646', 'otherTag': '1631/1632', 'otherLinkLabel': 'page of the earlier print', 'otherTitle': OLD_TITLE})
MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['kind'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
