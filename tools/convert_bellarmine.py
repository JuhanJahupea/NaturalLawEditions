# Convert Bellarmine's De laicis (Paris 1620; LAI20) or his Tractatus de potestate summi pontificis (Rome 1610; POT10) into the
# collection format (docs/FORMAT.md).
# Usage: python tools/convert_bellarmine.py <VOL> <data.json>
# data.json is built from the page transcription by tools/transcription/bel_data.py (texts/<id>/<VOL>.json); edition.json by
# tools/transcription/bel_edition.py. The English layer is written by tools/transcription/en_align_bel.py, after this script.
# Reuse tables and divergences come from passes (editions/<id>/passes/).
import collections, html, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

VOL, DATA = sys.argv[1], sys.argv[2]
ED = {'LAI20': 'bellarmine-de-laicis-1620', 'POT10': 'bellarmine-de-potestate-1610'}[VOL]
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
OTHER = {'LAI20': 'bellarmine-de-potestate-1610', 'POT10': 'bellarmine-de-laicis-1620'}[VOL]
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('LAI20', 'bellarmine-de-laicis-1620', 'Robert Bellarmine', 'De laicis sive saecularibus', 'Parisiis [Paris]: Petrus Billaine, 1620 (Disputationes, tom. II)', '1620', 'la',
     'The bellarmine-de-laicis-1620 edition of this collection.'),
    ('POT10', 'bellarmine-de-potestate-1610', 'Robert Bellarmine', 'Tractatus de potestate summi pontificis in rebus temporalibus adversus Gulielmum Barclaium',
     'Romae [Rome]: ex typographia Bartholomaei Zannetti, 1610', '1610', 'la', 'The bellarmine-de-potestate-1610 edition of this collection.'),
    ('DFI13', 'suarez-defensio-fidei-1613', 'Francisco Suárez', 'Defensio fidei catholicae et apostolicae adversus anglicanae sectae errores',
     'Conimbricae [Coimbra]: apud Didacum Gomez de Loureyro, 1613', '1613', 'la', 'The suarez-defensio-fidei-1613 edition of this collection.'),
    ('LEG12', 'suarez-de-legibus-1612', 'Francisco Suárez', 'Tractatus de legibus ac Deo legislatore', 'Conimbricae [Coimbra]: apud Didacum Gomez de Loureyro, 1612', '1612', 'la',
     'The suarez-de-legibus-1612 edition of this collection.'),
    ('JBP', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De iure belli ac pacis libri tres', 'Amstelaedami [Amsterdam]: Ioannes Blaeu, 1646', '1646', 'la',
     'The grotius-de-jure-belli-1646 edition of this collection.')]
TEXTS = [t for t in TEXTS if t[1] != ED]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}

def title(v):
    v = re.sub(r'-\n', '', v); v = re.sub(r'\s*\n\s*', ' ', v)
    return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()
titles = {k: title(v) for k, v in D['titles'].items()}

def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    if s.get('margin'): rec['margin'] = s['margin']
    return rec

X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'])
write_text(ED, titles, X.units)

# ---------- divergences ----------
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where a source answers the question of a unit and Bellarmine answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
import source_dating   # the dating header of this edition's own tables (tools/link_editions.py is not run: docs/OPEN_PROBLEMS.md)
for c in cat_reuse:
    f = os.path.join(ROOT, c['path']); T = load(f)
    if source_dating.apply(T): dump(T, f)
provenance(ED, 'texts/%s/%s.json via tools/transcription/bel_data.py' % (ED, VOL), [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Bellarmine', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': {'LAI20': 'Bellarmine, De laicis 1620', 'POT10': 'Bellarmine, De potestate 1610'}[VOL]}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
