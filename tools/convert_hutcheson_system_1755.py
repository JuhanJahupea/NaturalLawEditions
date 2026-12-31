# Convert Hutcheson's A System of Moral Philosophy (Glasgow 1755), in the text of Haakonssen and Maurer (Liberty Fund 2025),
# into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_hutcheson_system_1755.py <data.json>
# data.json is built from the Liberty Fund PDF text by tools/transcription/sys_data.py. The manuscript layer comes from the editors'
# notes that report the manuscript (GUL MS Gen. 110). Reuse tables and divergences come from passes (editions/<id>/passes/).
import collections, html, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'hutcheson-system-1755'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
LV = next(l for l in MAN['layers'] if l['kind'] == 'variants')
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('INST', 'hutcheson-institutio-1745', 'Francis Hutcheson', 'Philosophiae moralis institutio compendiaria', 'Glasguae [Glasgow]: Robert Foulis, 1745', '1745', 'la',
     'The hutcheson-institutio-1745 edition of this collection.'),
    ('HUT26', 'hutcheson-inquiry-1726', 'Francis Hutcheson', 'An Inquiry into the Original of our Ideas of Beauty and Virtue', '1726. 2nd ed.', '1726', 'en',
     'The hutcheson-inquiry-1726 edition of this collection.'),
    ('HUT28', 'hutcheson-passions-1728', 'Francis Hutcheson', 'An Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense', 'London 1728', '1728', 'en',
     'The hutcheson-passions-1728 edition of this collection.'),
    ('CAR24', 'carmichael-supplementa-1724', 'Gershom Carmichael', "S. Puffendorfii De officio hominis et civis, with Carmichael's Supplementa and Observationes", 'Edinburgi [Edinburgh]: Mosman, 1724', '1724', 'la',
     'The carmichael-supplementa-1724 edition of this collection.'),
    ('OFF73', 'pufendorf-de-officio-1673', 'Samuel Pufendorf', 'De officio hominis et civis juxta legem naturalem libri duo', 'Londini Scanorum [Lund]: Adam Junghans, 1673', '1673', 'la',
     'The pufendorf-de-officio-1673 edition of this collection.'),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if t[0] in ('INST', 'CAR24', 'OFF73', 'HUT26', 'HUT28')}

titles = {k: html.unescape(re.sub(r'<[^>]+>', '', v)) for k, v in D['titles'].items()}
titles['Pref'] = 'The Preface, ' + titles['Pref'][:1].lower() + titles['Pref'][1:]


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    if s.get('margin'): rec['margin'] = s['margin']
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec


X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], LV['otherTitle'])
write_text(ED, titles, X.units)
U = {u['id']: u for u in X.units}


# ---------- manuscript readings ----------
def part_text(u, part): return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


items = []
for v in D['vars']:
    u = U[v['unit']]; at = X.var_at.get(v['id'], [])
    placed = v.get('placed', True)
    it = {'id': v['id'], 'unit': v['unit'], 'type': v['type'], 'content': v['content'], 'placed': placed}
    if placed:
        assert at, v['id']
        it['passage'] = ' … '.join(part_text(u, p)[a:b].strip() for p, a, b in at)
        it['at'] = at
    else: assert not at, v['id']
    items.append(it)
vids = {v['id'] for v in D['vars']}
assert set(X.var_at) <= vids and not X.older and not X.whole
dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'manuscript', 'kind': 'variants',
      'base': 'Glasgow 1755 (Haakonssen and Maurer 2025)', 'other': 'Glasgow University Library, MS Gen. 110, as the editors report it',
      'description': "Readings of Hutcheson's manuscript, from the notes of Knud Haakonssen and Christian Maurer that report it (\"GUL Ms., p. n\"). "
                     "content is the editors' note. at marks the 1755 words the note quotes, else the word before the note's call; "
                     "items from the editors' additions to Hutcheson's notes mark the note's first word. Two notes stand on marginal titles "
                     "(placed: false). type follows the note's wording: added, replaced, deleted in the manuscript, or manuscript. "
                     "The readings are the editors'; they were not checked against the manuscript.",
      'items': items}, os.path.join(OUT, 'layers', 'manuscript.json'))

# ---------- divergences ----------
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where a source answers the question of a section and Hutcheson answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription')); import cg_tables
TX, EXTRA = cg_tables.texts(ED, TX, EXTRA)   # the texts that only the citation rows name (passes/additions.json, step CG)
cat_reuse, replaced = write_tables(ED, {}, TX, {}, cg_tables.DESCRIPTION, EXTRA)   # the description of a table with no pass: the citation rows
provenance(ED, "the Liberty Fund PDF text (Hutcheson_System_web.pdf) via tools/transcription/sys_data.py", [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Hutcheson', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Hutcheson, A System of Moral Philosophy 1755'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['kind'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units), 'para', sum(len(u.get('para', [])) for u in X.units),
      'margins', sum(1 for u in X.units if u.get('margin')))
print('manuscript', len(items), dict(collections.Counter(i['type'] for i in items)), 'spans', sum(len(i.get('at', [])) for i in items),
      'unplaced', sum(1 for i in items if not i['placed']))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
