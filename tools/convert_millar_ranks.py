# Convert John Millar's The Origin of the Distinction of Ranks (Edinburgh 1806, the fourth edition) into the collection format
# (docs/FORMAT.md). Usage: python tools/convert_millar_ranks.py <data.json>
# data.json is built from Garrett's text in the Liberty Fund XML by tools/transcription/mro_data.py; edition.json by
# tools/transcription/mro_edition.py. Reuse tables and divergences come from passes (editions/<id>/passes/), kept by
# tools/transcription/mro_reuse.py.
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'millar-ranks-1806'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts the reuse passes found (tools/transcription/mro_reuse.py)
    ('MHV', 'millar-historical-view-1803', 'John Millar', 'An Historical View of the English Government', 'London: J. Mawman, 1803', '1803', 'en',
     'The millar-historical-view-1803 edition of this collection.'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}


def title(v):
    v = re.sub(r'-\n', '', v); v = re.sub(r'\s*\n\s*', ' ', v)
    return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()
titles = {k: title(v) for k, v in D['titles'].items()}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec

# the variants layer (tools/transcription/mro_r71.py write, with the 1779 items of mro_r79.py): its marks in data.json (spans v73
# and d58) are read back and must be those of its items; the text holds none of them
OLD_TITLE = 'reading of 1771, 1773 or 1779 (the card names the print)'
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
_vp = os.path.join(OUT, 'layers', 'changes-1771-1779.json')
if os.path.exists(_vp):
    _vi = load(_vp)['items']
    for _it in _vi:
        assert X.var_at.get(_it['id'], []) == _it.get('at', []), _it['id']
        assert X.older.get(_it['id'], []) == _it.get('otherReadings', []), _it['id']
    assert set(X.var_at) | set(X.older) <= {_it['id'] for _it in _vi}
    print('variants layer: %d items, their marks in data.json as the items give them' % len(_vi))
else: assert not X.var_at and not X.older
write_text(ED, titles, X.units)

# ---------- divergences ----------
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
import source_dating   # the dating header of this edition's own tables (tools/link_editions.py is not run: docs/OPEN_PROBLEMS.md)
for c in cat_reuse:
    f = os.path.join(ROOT, c['path']); T = load(f)
    if source_dating.apply(T): dump(T, f)
provenance(ED, 'work/millar_ranks/oll/Millar_1342.xml (OLL title 287) via tools/transcription/mro_data.py', [('data.json', DATA)],
           script='convert_millar_ranks')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Millar', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'Millar, Origin of the Distinction of Ranks 1806'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
MAN['reuse'] = {'baseTag': 'Ranks', 'sourceLabel': 'source', 'families': [
    {'key': 'M', 'label': 'Millar, Historical View', 'color': '#2f5d7a', 'dark': '#8cc0e3', 'sourceLabel': 'Historical View'}]}
lay = [l for l in MAN.get('layers', [])]
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')) and not any(l['id'] == 'glosses' for l in lay):
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the Latin, French and Greek in the text and the notes. Dotted underline in the text: hover to read; the list follows each section.'})
lay = [l for l in lay if l['id'] != 'changes-1779']   # 1.1: the 1779 items are in changes-1771-1779 now
if os.path.exists(os.path.join(OUT, 'layers', 'changes-1771-1779.json')) and not any(l['id'] == 'changes-1771-1779' for l in lay):
    # the readings of 1771, 1773 and 1779, from tools/transcription/mro_r71.py write (a variants layer, as the Historical View's
    # changes-1787-1790)
    lay.append({'id': 'changes-1771-1779', 'file': 'layers/changes-1771-1779.json', 'kind': 'variants', 'label': '1771, 1773 and 1779 editions',
                'default': False,
                'tooltip': 'The readings of the first three editions (London 1771, 1773 and 1779), where they differ from 1806; each card names the print and its page. Green: the 1806 words that an earlier print has otherwise or has not; struck through: words of an earlier print that 1806 drops.',
                'tag': '1806', 'otherTag': '1771/1773/1779', 'otherLinkLabel': 'page of the earlier print',
                'otherTitle': OLD_TITLE})
MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
