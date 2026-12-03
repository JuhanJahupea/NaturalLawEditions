# Convert Wolff's Jus gentium methodo scientifica pertractatum (Halle 1749) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_wolff_jus_gentium_1749.py <data.json>
# data.json is built from the page transcriptions by tools/transcription/jg_data.py (texts/wolff-jus-gentium-1749/).
# The edition has no working-edition reuse rows: every table comes from a pass (editions/wolff-jus-gentium-1749/passes/).
import collections, os, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'wolff-jus-gentium-1749'
MAN = load(os.path.join(ROOT, 'editions', ED, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse passes
    ('GRO24', 'grotius-barbeyrac-1724', 'Hugo Grotius', 'Le droit de la guerre et de la paix, trad. Jean Barbeyrac', 'Amsterdam, 1724. 2 vols', '1724', 'fr',
     "Vision transcription (texts/grotius-barbeyrac-1724/). Barbeyrac's notes are credited to Barbeyrac (family Bb)."),
    ('INST', 'wolff-institutiones-1750', 'Christian Wolff', 'Institutiones juris naturae et gentium', 'Halle, 1750', '1750', 'la',
     'Vision transcription of the Google Books scans (texts/wolff-institutiones-1750/INST.json).'),
]
EXTRA = {'wolff-institutiones-1750': {'direction': 'derivative'}}   # the Institutiones (1750) condense the Jus gentium

def unit_head(s):
    rec = {'id': s['id'], 'div': s['div'], 'chap': s['chap'], 'n': str(s['para']) if s['div'] != 'Praef' else '0', 'kind': s.get('kind', 'section')}
    if s['margin']: rec['margin'] = s['margin']
    rec['pages'] = [dict({'scan': p['scan'], 'printed': p['printed']}, **{k: p[k] for k in ('vol', 'mdz') if k in p}) for p in s['pages']]
    return rec

X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'])
write_text(ED, D['titles'], X.units)
# divergences: from passes (editions/<ed>/passes/divergences-<text id>.json)
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where Grotius answers the question of a section and Wolff answers it differently: he could have used Grotius "
                         "(and sometimes used part of him) and made a different or opposite point. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(ROOT, 'editions', ED, 'layers', 'divergences.json'))
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
provenance(ED, 'texts/wolff-jus-gentium-1749/JG.json and WJG_praef_prol.json via tools/transcription/jg_data.py', [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Wolff', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Wolff, Jus gentium 1749'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['kind'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'xr', sum(len(u.get('xr', [])) for u in X.units), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
