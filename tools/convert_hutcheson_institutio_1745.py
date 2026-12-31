# Convert Hutcheson's Philosophiae moralis institutio compendiaria (Glasgow 1745), in Turco's text with the 1742 readings marked,
# into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_hutcheson_institutio_1745.py <data.json>
# data.json is built from the OLL PDF by tools/transcription/hut_data.py. The English layer is written by
# tools/transcription/en_align_hut.py, after this script. Reuse tables and divergences come from passes (editions/<id>/passes/).
import collections, html, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'hutcheson-institutio-1745'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
LV = next(l for l in MAN['layers'] if l['kind'] == 'variants')
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('CAR24', 'carmichael-supplementa-1724', 'Gershom Carmichael', "S. Puffendorfii De officio hominis et civis, with Carmichael's Supplementa and Observationes", 'Edinburgi [Edinburgh]: Mosman, 1724', '1724', 'la',
     'The carmichael-supplementa-1724 edition of this collection.'),
    ('OFF73', 'pufendorf-de-officio-1673', 'Samuel Pufendorf', 'De officio hominis et civis juxta legem naturalem libri duo', 'Londini Scanorum [Lund]: Adam Junghans, 1673', '1673', 'la',
     'The pufendorf-de-officio-1673 edition of this collection.'),
    ('JBP46', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De iure belli ac pacis libri tres', 'Amstelaedami [Amsterdam]: Ioannes Blaeu, 1646', '1646', 'la',
     'The grotius-de-jure-belli-1646 edition of this collection.'),
    ('CUM72', 'cumberland-de-legibus-1672', 'Richard Cumberland', 'De legibus naturae disquisitio philosophica', 'Londini [London]: Typis E. Flesher, prostat verò apud Nathanaelem Hooke, 1672', '1672', 'la',
     'The cumberland-de-legibus-1672 edition of this collection.'),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if t[0] != 'CIC'}

def sentence_case(t):
    """OLL prints the chapter titles in title case: 'Caput I. De Hominis Natura Ejusque Partibus.' -> 'Caput I. De hominis natura ejusque partibus.'"""
    m = re.match(r'((?:Liber|Caput) [IVXL]+\. )(.*)', t)
    if not m: return t
    body = re.sub(r'(?<=[\w,;.])(\s+)(\w)', lambda x: x.group(1) + x.group(2).lower(), m.group(2))
    body = re.sub(r'(\. )(\w)', lambda x: x.group(1) + x.group(2).upper(), body)
    return m.group(1) + re.sub(r'\bde(um|i|o)\b', r'De\1', body)

titles = {k: sentence_case(html.unescape(re.sub(r'<[^>]+>', '', v))) for k, v in D['titles'].items()}

def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed') if k in p} for p in s['pages']]
    return rec

X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], LV['otherTitle'])
write_text(ED, titles, X.units)
U = {u['id']: u for u in X.units}

# ---------- 1742 readings ----------
def part_text(u, part): return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']
items = []
for v in D['vars']:
    u = U[v['unit']]; at = X.var_at.get(v['id'], [])
    it = {'id': v['id'], 'unit': v['unit'], 'type': v['type'], 'content': v['content'], 'placed': True,
          'passage': ' … '.join(part_text(u, p)[a:b].strip() for p, a, b in at)}
    if v.get('otherPassage'): it['otherPassage'] = v['otherPassage']
    if at: it['at'] = at
    if X.whole.get(v['id']): it['wholeNotes'] = X.whole[v['id']]
    if X.older.get(v['id']): it['otherReadings'] = X.older[v['id']]
    assert at or X.older.get(v['id']), v['id']
    items.append(it)
vids = {v['id'] for v in D['vars']}
assert set(X.var_at) <= vids and set(X.older) <= vids and set(X.whole) <= vids
dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'changes-1745', 'kind': 'variants',
      'base': 'Glasgow 1745 (Turco 2007)', 'other': 'Glasgow 1742, as Turco reports it',
      'description': "Changes between the first edition (1742) and the second (1745), from Luigi Turco's marks in the Liberty Fund text: "
                     "{braces} added in 1745, <angle brackets> 1742 text dropped in 1745, [1745] [1742] a change. Turco marks the substantive "
                     "changes; he leaves many changes of style unmarked. otherReadings are the 1742 readings, placed where 1745 drops them. "
                     "The 1742 readings were not checked against a 1742 copy.",
      'items': items}, os.path.join(OUT, 'layers', 'changes-1745.json'))

# ---------- divergences ----------
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
lpath = os.path.join(OUT, 'layers', 'divergences.json')
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where a source answers the question of a section and Hutcheson answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, lpath)

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription')); import cg_tables
TX, EXTRA = cg_tables.texts(ED, TX, EXTRA)   # the texts that only the citation rows name (passes/additions.json, step CG)
cat_reuse, replaced = write_tables(ED, {}, TX, {}, cg_tables.DESCRIPTION, EXTRA)   # the description of a table with no pass: the citation rows
provenance(ED, 'the OLL PDF (title 2059) via tools/transcription/hut_data.py', [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Hutcheson', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Hutcheson, Philosophiae moralis institutio 1745'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['kind'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units), 'para', sum(len(u.get('para', [])) for u in X.units))
print('variants', len(items), dict(collections.Counter(i['type'] for i in items)), 'spans', sum(len(i.get('at', [])) for i in items),
      'whole notes', sum(len(i.get('wholeNotes', [])) for i in items), '1742 readings', sum(len(i.get('otherReadings', [])) for i in items))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
