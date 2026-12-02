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
TEXTS = []   # (siglum, text id, author, title, imprint, date, lang, layer): the sources of the reuse passes, when there are any
EXTRA = {}

def unit_head(s):
    rec = {'id': s['id'], 'div': s['div'], 'chap': s['chap'], 'n': str(s['para']) if s['div'] != 'Praef' else '0', 'kind': s.get('kind', 'section')}
    if s['margin']: rec['margin'] = s['margin']
    rec['pages'] = [dict({'scan': p['scan'], 'printed': p['printed']}, **{k: p[k] for k in ('vol', 'mdz') if k in p}) for p in s['pages']]
    return rec

X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'])
write_text(ED, D['titles'], X.units)
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
provenance(ED, 'texts/wolff-jus-gentium-1749/JG.json and WJG_praef_prol.json via tools/transcription/jg_data.py', [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Wolff', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Wolff, Jus gentium 1749'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['kind'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'xr', sum(len(u.get('xr', [])) for u in X.units), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
