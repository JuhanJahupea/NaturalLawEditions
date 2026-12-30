# Convert De Lolme's The Constitution of England (the fourth edition, London 1784) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_delolme.py <data.json>
# data.json is built from Lieberman's text in the Liberty Fund XML by tools/transcription/dlc_data.py; edition.json by
# tools/transcription/dlc_edition.py. Reuse tables come from passes (editions/<id>/passes/, tools/transcription/dlc_reuse.py); the
# glosses layer from tools/transcription/sys_gloss.py merge (runs corrected by tools/transcription/dlc_gloss.py; sources and the
# French added by tools/transcription/dlc_glossfix.py); the variants layer changes-1775 from tools/transcription/dlc_1775.py write.
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'delolme-constitution-1784'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts the reuse passes found (tools/transcription/dlc_reuse.py)
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}
FAMILIES = [{'key': 'C', 'label': 'Cicero', 'color': '#8a3b2e', 'dark': '#e39a8c'}]


def title(v):
    v = re.sub(r'-\n', '', v); v = re.sub(r'\s*\n\s*', ' ', v)
    return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()
titles = {k: title(v) for k, v in D['titles'].items()}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec

# the variants layer (tools/transcription/dlc_1775.py write): its marks in data.json (spans v73 and d58) are read back and must be those of
# its items; the text holds none of them
OLD_TITLE = 'reading of 1775'
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
_vp = os.path.join(OUT, 'layers', 'changes-1775.json')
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

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
import source_dating   # the dating header of this edition's own tables (tools/link_editions.py is not run: docs/OPEN_PROBLEMS.md)
for c in cat_reuse:
    f = os.path.join(ROOT, c['path']); T = load(f)
    if source_dating.apply(T): dump(T, f)
provenance(ED, 'work/delolme/oll/DeLolme_1449.xml (OLL title 2089) via tools/transcription/dlc_data.py', [('data.json', DATA)], script='convert_delolme')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'De Lolme', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'De Lolme, Constitution of England 1784'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
if FAMILIES: MAN['reuse'] = {'baseTag': 'De Lolme', 'sourceLabel': 'source', 'families': FAMILIES}
lay = [l for l in MAN.get('layers', []) if l['id'] != 'glosses']
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')):   # sys_gloss.py merge work/delolme/gloss <date> --ed delolme-constitution-1784
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the Latin, Greek and French in the text and the notes. Dotted underline in the text: hover to read; '
                           'the list follows each section.'})
lay = [l for l in lay if l['id'] != 'changes-1775']
if os.path.exists(_vp):
    # the readings of London 1775, from tools/transcription/dlc_1775.py write (a variants layer, as Vattel's changes-1773)
    lay.append({'id': 'changes-1775', 'file': 'layers/changes-1775.json', 'kind': 'variants', 'label': '1775 edition', 'default': False,
                'tooltip': 'The readings of the first English edition (London 1775), read on the page images, each dated by the editions of 1777 '
                           'and 1781. Green: the 1784 words that 1775 has otherwise or has not; struck through: words of 1775 that 1784 drops. '
                           'Passages and the dedication of 1775 that 1784 drops are listed under their paragraph.',
                'tag': '1784', 'otherTag': '1775', 'otherLinkLabel': 'page of 1775', 'otherTitle': OLD_TITLE})
MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units))
print('tables', [(c['to'], c['rows']) for c in cat_reuse])
