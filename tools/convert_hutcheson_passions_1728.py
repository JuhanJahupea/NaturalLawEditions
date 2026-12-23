# Convert Hutcheson's An Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense
# (London 1728), in Aaron Garrett's text (Liberty Fund 2002), into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_hutcheson_passions_1728.py <data.json>
# data.json is built from the Online Library of Liberty XML by tools/transcription/pas_data.py. The variants layer comes from
# Garrett's textual notes (the readings of 1742). Reuse tables and divergences come from passes (editions/<id>/passes/).
import collections, html, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
import source_dating

DATA = sys.argv[1]
ED = 'hutcheson-passions-1728'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
LV = next(l for l in MAN['layers'] if l['kind'] == 'variants')
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('HUT26', 'hutcheson-inquiry-1726', 'Francis Hutcheson', 'An Inquiry into the Original of our Ideas of Beauty and Virtue', '1726. 2nd ed.', '1726', 'en',
     'The hutcheson-inquiry-1726 edition of this collection.'),
    ('JBP46', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De iure belli ac pacis libri tres', 'Amstelaedami [Amsterdam]: Ioannes Blaeu, 1646', '1646', 'la',
     'The grotius-de-jure-belli-1646 edition of this collection.'),
    ('GRO24', 'grotius-barbeyrac-1724', 'Hugo Grotius', 'Le droit de la guerre et de la paix, trad. Jean Barbeyrac', 'Amsterdam, 1724. 2 vols', '1724', 'fr',
     "Vision transcription (texts/grotius-barbeyrac-1724/). Barbeyrac's notes are credited to Barbeyrac (family Bb)."),
    ('PUF34', 'pufendorf-barbeyrac-1734', 'Samuel Pufendorf', 'Le droit de la nature et des gens, trad. Jean Barbeyrac', 'Amsterdam, 1734. 2 vols', '1734', 'fr',
     "Vision transcription (texts/pufendorf-barbeyrac-1734/). Stands in for the edition Hutcheson read. Barbeyrac's notes are credited to Barbeyrac (family Bb)."),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('OFF73', 'pufendorf-de-officio-1673', 'Samuel Pufendorf', 'De officio hominis et civis juxta legem naturalem libri duo', 'Londini Scanorum [Lund]: Adam Junghans, 1673', '1673', 'la',
     'The pufendorf-de-officio-1673 edition of this collection.'),
    ('CUM72', 'cumberland-de-legibus-1672', 'Richard Cumberland', 'De legibus naturae disquisitio philosophica', 'Londini [London]: E. Flesher, 1672', '1672', 'la',
     'The cumberland-de-legibus-1672 edition of this collection.'),
    ('BUR35', 'hutcheson-burnet-letters-1735', 'Francis Hutcheson and Gilbert Burnet', 'Letters between the Late Mr. Gilbert Burnet, and Mr. Hutchinson',
     'London 1735', '1735', 'en', 'The hutcheson-burnet-letters-1735 edition of this collection (tools/transcription/hoc_passions.py).'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if t[0] in ('HUT26', 'JBP46', 'OFF73', 'CUM72', 'BUR35')}

titles = {k: html.unescape(re.sub(r'<[^>]+>', '', v)) for k, v in D['titles'].items()}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    if s.get('margin'): rec['margin'] = s['margin']
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec


X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], LV['otherTitle'])
write_text(ED, titles, X.units)
U = {u['id']: u for u in X.units}


# ---------- the readings of 1742 ----------
def part_text(u, part): return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


items = []
for v in D['vars']:
    u = U[v['unit']]; at = X.var_at.get(v.get('same', v['id']), [])
    placed = v.get('placed', True)
    it = {'id': v['id'], 'unit': v['unit'], 'type': v['type'], 'content': v['content'], 'placed': placed}
    if placed:
        assert at, v['id']
        it['passage'] = ' … '.join(part_text(u, p)[a:b].strip() for p, a, b in at)
        it['at'] = at
    else: assert not at, v['id']
    items.append(it)
vids = {v['id'] for v in D['vars']}
assert set(X.var_at) <= vids and not X.older and not X.whole, (set(X.var_at) - vids)
dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'editions', 'kind': 'variants',
      'base': 'London 1728, the first edition (Garrett 2002)', 'other': "London 1742, the third edition, as Garrett reports it",
      'description': "The readings of the third edition (London 1742, 'with Additions'), from Aaron Garrett's textual notes (Liberty Fund 2002). "
                     "content gives the 1742 reading and the 1728 words it replaces, or 'omits' where 1742 leaves them out, with Garrett's page and line. "
                     "at marks the 1728 words of his lemma, found in his page and line; where his lemma gives the first and last words (…), the span runs between them. "
                     "Two notes on the same words share their span (same). A note on a marginal title, a note whose lemma could not be found, and Garrett's remarks without a lemma are not placed (placed: false). "
                     "The footnotes 1742 adds, which Garrett prints in his text marked as added, are unplaced items (ids add01-add12) in the unit where he prints them. "
                     "A note whose words run on into the next unit has a second item there (id .2). The readings are Garrett's; they were not checked against 1742.",
      'items': items}, os.path.join(OUT, 'layers', 'editions.json'))

# ---------- divergences ----------
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where a source answers the question of an article and Hutcheson answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
for c in cat_reuse:   # the dating header (tools/source_dating.py): the letter of 1725 on the Burnet table
    f = os.path.join(ROOT, c['path']); TB = load(f)
    if source_dating.apply(TB): dump(TB, f)
provenance(ED, "the Online Library of Liberty XML (Hutcheson_0150.xml) via tools/transcription/pas_data.py", [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Hutcheson', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Hutcheson, Passions 1728'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['kind'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units), 'para', sum(len(u.get('para', [])) for u in X.units),
      'margins', sum(1 for u in X.units if u.get('margin')))
print('variants', len(items), dict(collections.Counter(i['type'] for i in items).most_common(6)), 'spans', sum(len(i.get('at', [])) for i in items),
      'unplaced', sum(1 for i in items if not i['placed']))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
