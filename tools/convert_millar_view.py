# Convert Millar's An Historical View of the English Government (London 1803, four volumes) into the collection format
# (docs/FORMAT.md). Usage: python tools/convert_millar_view.py <data.json>
# data.json is built from Phillips and Smith's text in the Liberty Fund XML by tools/transcription/mhv_data.py; edition.json by
# tools/transcription/mhv_edition.py. Reuse tables come from passes (editions/<id>/passes/), found by tools/transcription/mhv_reuse.py.
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'millar-historical-view-1803'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts the reuse passes found (tools/transcription/mhv_reuse.py)
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('MRK', 'millar-ranks-1806', 'John Millar', 'The Origin of the Distinction of Ranks', 'Edinburgh: William Blackwood; London: Longman, Hurst, Rees, & Orme, 1806. 4th ed.', '1806', 'en',
     'The millar-ranks-1806 edition of this collection.'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}
FAMILIES = [   # reuse families, one per source text found
    {'key': 'M', 'label': 'Millar, Ranks', 'color': '#2f5d7c', 'dark': '#8fc1e3', 'sourceLabel': 'source (Ranks)'},
    {'key': 'C', 'label': 'Cicero', 'color': '#8a3b2e', 'dark': '#e39a8c'}]


def title(v):
    v = re.sub(r'-\n', '', v); v = re.sub(r'\s*\n\s*', ' ', v)
    return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()
titles = {k: title(v) for k, v in D['titles'].items()}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf', 'item') if k in p} for p in s['pages']]
    return rec

# the variants layer (tools/transcription/mhv_early.py write): its marks in data.json (spans v73 and d58) are read back and must be those of
# its items; the text holds none of them
OLD_TITLE = 'reading of 1787 or 1790 (the card names the print)'
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
_vp = os.path.join(OUT, 'layers', 'changes-1787-1790.json')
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
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription')); import cg_tables
TX, EXTRA = cg_tables.texts(ED, TX, EXTRA)   # the texts that only the citation rows name (passes/additions.json, step CG)
cat_reuse, replaced = write_tables(ED, {}, TX, {}, cg_tables.DESCRIPTION, EXTRA)   # the description of a table with no pass: the citation rows
import source_dating   # the dating header of this edition's own tables (tools/link_editions.py is not run: docs/OPEN_PROBLEMS.md)
for c in cat_reuse:
    f = os.path.join(ROOT, c['path']); T = load(f)
    if source_dating.apply(T): dump(T, f)
provenance(ED, 'work/millar_view/oll/Millar_1365.xml (OLL title 1886) via tools/transcription/mhv_data.py',
           [('data.json', DATA)], script='convert_millar_view')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Millar', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'Millar, Historical View of the English Government 1803'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
if FAMILIES: MAN['reuse'] = {'baseTag': 'Millar', 'sourceLabel': 'source', 'families': cg_tables.families(ED, FAMILIES)}   # and the families of the citation rows
lay = [l for l in MAN.get('layers', []) if l['id'] != 'glosses']
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')):
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the Latin and Greek in the text and the notes. Dotted underline in the text: hover to read; the list follows each section.'})
lay = [l for l in lay if l['id'] != 'changes-1787-1790']
if os.path.exists(os.path.join(OUT, 'layers', 'changes-1787-1790.json')):
    # the readings of 1787 and 1790, from tools/transcription/mhv_early.py write (a variants layer, as Vattel's changes-1773)
    lay.append({'id': 'changes-1787-1790', 'file': 'layers/changes-1787-1790.json', 'kind': 'variants', 'label': '1787 and 1790 editions', 'default': False,
                'tooltip': 'The readings of the editions of Millar\'s lifetime (London 1787 and 1790) in the dedication, the introduction and Books I and II, read on the page images. Green: the 1803 words that 1787 or 1790 has otherwise or has not; struck through: words of 1787 or 1790 that 1803 drops. The card names the print.',
                'tag': '1803', 'otherTag': '1787/1790', 'otherLinkLabel': 'page of the earlier print', 'otherTitle': 'reading of 1787 or 1790 (the card names the print)'})
MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'notes', sum(len(u.get('notes', [])) for u in X.units))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
