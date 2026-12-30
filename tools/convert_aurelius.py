# Convert Hutcheson and Moor's translation of The Meditations of the Emperor Marcus Aurelius Antoninus (Glasgow 1742) into the
# collection format (docs/FORMAT.md).
# Usage: python tools/convert_aurelius.py <data.json>
# data.json is built from Moore and Silverthorne's text in the Liberty Fund XML by tools/transcription/mam_data.py, and the marks of
# the 1749 layer are written into it by tools/transcription/mam_1749.py write; edition.json by tools/transcription/mam_edition.py.
# Reuse tables come from passes (editions/<id>/passes/, written by tools/transcription/mam_reuse.py).
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'aurelius-meditations-1742'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer)
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('SEN', 'seneca-latin', 'Lucius Annaeus Seneca', 'Tragedies, dialogues, De beneficiis, De clementia, Epistulae, Naturales quaestiones', 'Perseus Digital Library; The Latin Library', '1st c. AD', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); the Dialogi and Naturales quaestiones from The Latin Library (tools/transcription/latin_sources.py).'),
    ('HUT26', 'hutcheson-inquiry-1726', 'Francis Hutcheson', 'An Inquiry into the Original of our Ideas of Beauty and Virtue', '1726. 2nd ed.', '1726', 'en',
     'The hutcheson-inquiry-1726 edition of this collection.'),
    ('HUT28', 'hutcheson-passions-1728', 'Francis Hutcheson', 'An Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense', 'London 1728', '1728', 'en',
     'The hutcheson-passions-1728 edition of this collection.'),
    ('HUT45', 'hutcheson-institutio-1745', 'Francis Hutcheson', 'Philosophiae moralis institutio compendiaria', 'Glasgow 1745', '1745', 'la',
     'The hutcheson-institutio-1745 edition of this collection.'),
    ('HUT55', 'hutcheson-system-1755', 'Francis Hutcheson', 'A System of Moral Philosophy', 'Glasgow 1755', '1755', 'en',
     'The hutcheson-system-1755 edition of this collection.'),
]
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

# the variants layer of 1749 (tools/transcription/mam_1749.py write): its marks in data.json (spans v73 and d58) are read back and
# must be those of its items; the text holds none of them
OLD_TITLE = 'reading of 1749'
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
_vp = os.path.join(OUT, 'layers', 'changes-1749.json')
if os.path.exists(_vp):
    _vi = load(_vp)['items']
    for _it in _vi:
        assert X.var_at.get(_it['id'], []) == _it.get('at', []), _it['id']
        assert X.older.get(_it['id'], []) == _it.get('otherReadings', []), _it['id']
    assert set(X.var_at) | set(X.older) <= {_it['id'] for _it in _vi}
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
provenance(ED, 'work/aurelius/oll/Aurelius_1464.xml (OLL title 2133) via tools/transcription/mam_data.py', [('data.json', DATA)], script='convert_aurelius')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Marcus Aurelius', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'Marcus Aurelius, Meditations, tr. Hutcheson and Moor 1742'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
MAN['reuse'] = {'baseTag': 'Aurelius', 'sourceLabel': 'source', 'families': [   # the families of the rows kept (mam_reuse.py)
    {'key': 'C', 'label': 'Cicero', 'color': '#8a3b2e', 'dark': '#e39a8c'}]}
lay = MAN.get('layers', [])
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')) and not any(l['id'] == 'glosses' for l in lay):   # after sys_gloss.py merge
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the Latin and Greek in the notes. Dotted underline in the text: hover to read; the list follows each section.'})
lay = [l for l in lay if l['id'] != 'changes-1749']
if os.path.exists(_vp):
    # the changes of the second edition (Glasgow 1749), from tools/transcription/mam_1749.py write (a variants layer, as Filmer's edition-1685)
    lay.insert(0, {'id': 'changes-1749', 'file': 'layers/changes-1749.json', 'kind': 'variants', 'label': '1749 edition', 'default': False,
                   'tooltip': 'The changes of the second edition (Glasgow 1749), revised by the translators, dated by the third (1752): words changed or dropped, and the contractions 1749 writes out. In the colour of a deletion: the 1742 words that 1749 changes or drops; underlined: the words of 1749. Spelling, stops and capitals are not listed.',
                   'tag': '1749', 'otherTag': '1749', 'baseTag': '1742', 'otherLinkLabel': '1749 page', 'otherTitle': OLD_TITLE, 'otherLater': True})
if lay: MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units))
print('tables', [(c['to'], c['rows']) for c in cat_reuse])
