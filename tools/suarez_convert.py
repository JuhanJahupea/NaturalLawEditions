# Shared conversion of the three Suárez editions (tools/convert_suarez_*.py) into the collection format (docs/FORMAT.md).
# data.json is built from the page transcriptions by tools/transcription/suarez_data.py <VOL> <data.json>.
# Reuse tables and divergences come from passes (editions/<id>/passes/).
import collections, html, os, re
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('STH', 'aquinas-summa-latin', 'Thomas Aquinas', 'Summa theologiae (I-II qq. 90-97; II-II qq. 1-16, 34-43, 57-60)', 'Corpus Thomisticum: the Leonine text, Rome 1891-1892', '1265-1274', 'la',
     'Corpus Thomisticum (corpusthomisticum.org), the Leonine text keyed by Roberto Busa SJ and revised by Enrique Alarcón, cut by article part (tools/transcription/aquinas_sources.py).'),
    ('LEG', 'suarez-de-legibus-1612', 'Francisco Suárez', 'Tractatus de legibus ac Deo legislatore (selections)', 'Coimbra: Diego Gomez de Loureyro, 1612', '1612', 'la',
     "The suarez-de-legibus-1612 edition's transcription (editions/suarez-de-legibus-1612/text.json)."),
    ('DFI', 'suarez-defensio-fidei-1613', 'Francisco Suárez', 'Defensio fidei catholicae et apostolicae (selections)', 'Coimbra: Diego Gomez de Loureyro, 1613', '1613', 'la',
     "The suarez-defensio-fidei-1613 edition's transcription (editions/suarez-defensio-fidei-1613/text.json)."),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('SEN', 'seneca-latin', 'Lucius Annaeus Seneca', 'Tragedies, dialogues, De beneficiis, De clementia, Epistulae, Naturales quaestiones', 'Perseus Digital Library; The Latin Library', '1st c. AD', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); the Dialogi and Naturales quaestiones from The Latin Library (tools/transcription/latin_sources.py).'),
    ('DIG', 'digest-latin', 'Justinian', 'Digesta', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by lex (tools/transcription/justinian_sources.py).'),
    ('INST', 'institutes-latin', 'Justinian', 'Institutiones', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by paragraph (tools/transcription/justinian_sources.py).'),
    ('COD', 'codex-latin', 'Justinian', 'Codex', 'The Latin Library', '534', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by lex (tools/transcription/justinian_sources.py).'),
    # incoming links of the Bellarmine editions (rank 23)
    ('LAI', 'bellarmine-de-laicis-1620', 'Robert Bellarmine', 'De laicis sive saecularibus', 'Paris: Pierre Billaine, 1620 (Disputationes, tom. II)', '1620', 'la',
     "The bellarmine-de-laicis-1620 edition's transcription (editions/bellarmine-de-laicis-1620/text.json)."),
    ('POT', 'bellarmine-de-potestate-1610', 'Robert Bellarmine', 'Tractatus de potestate summi pontificis in rebus temporalibus adversus Gulielmum Barclaium',
     'Rome: Bartholomaeus Zannettus, 1610', '1610', 'la', "The bellarmine-de-potestate-1610 edition's transcription (editions/bellarmine-de-potestate-1610/text.json)."),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if t[1].startswith(('suarez-', 'bellarmine-'))}

def title(v):
    v = re.sub(r'-\n', '', v); v = re.sub(r'\s*\n\s*', ' ', v)
    return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()

def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    if s.get('margin'): rec['margin'] = s['margin']
    return rec

def convert(ED, VOL, DATA, SIGLA, author_short, menu, base_tag):
    TX0 = [t for t in TEXTS if t[0] in SIGLA]
    OUT = os.path.join(ROOT, 'editions', ED)
    MAN = load(os.path.join(OUT, 'edition.json'))
    D = load(DATA)
    titles = {k: title(v) for k, v in D['titles'].items()}
    X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'])
    write_text(ED, titles, X.units)
    div, div_sources = [], []
    for t in TX0:
        P = load_pass(ED, 'divergences-' + t[1])
        if P: div += P['items']; div_sources.append(P['source'])
    if div:
        order = {u['id']: i for i, u in enumerate(X.units)}
        div.sort(key=lambda d: (order[d['unit']], -d['severity']))
        dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
              'description': "Places where a source answers the question of a unit and %s answers it differently. Sources: %s. "
                             "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                             "Machine judgements, not checked by hand." % (base_tag, '; '.join(div_sources)),
              'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))
    TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TX0]
    cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
    provenance(ED, 'texts/%s/%s.json via tools/transcription/suarez_data.py %s' % (ED, VOL, VOL), [('data.json', DATA)])
    entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': author_short, 'title': MAN['title'], 'short': MAN['short'],
             'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': menu}
    used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
    update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
    print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
          'margins', sum(1 for u in X.units if u.get('margin')))
    print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
