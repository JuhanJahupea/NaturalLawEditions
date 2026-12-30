# Convert Hutcheson's An Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense
# (London 1728), in Aaron Garrett's text (Liberty Fund 2002), into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_hutcheson_passions_1728.py <data.json>
# data.json is built from the Online Library of Liberty XML by tools/transcription/pas_data.py, then
# tools/transcription/pas_1742.py write adds the items of the variants layer ("vars1742": Garrett's textual notes on the third
# edition, London 1742, checked against the print, and the changes he does not record) and marks them in its HTML (spans v73 and
# d58). The converter reads the marks back and asserts that they are those of the items. Reuse tables and divergences come from
# passes (editions/<id>/passes/).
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


VI = D['vars1742']
# the marks the items give, as the viewer composes them (a later item takes the letters it shares with an earlier one; none do)
pos = collections.defaultdict(lambda: collections.defaultdict(list))
owner = collections.defaultdict(dict)
for it in VI:
    for p, a, b in it.get('at', []):
        for q in range(a, b): owner[(it['unit'], p)][q] = it['id']
for (uid, p), m in owner.items():
    for q, vid in sorted(m.items()): pos[vid][(uid, p)].append(q)
def segments(qs):
    out = []
    for q in qs:
        if out and out[-1][1] == q: out[-1][1] = q + 1
        else: out.append([q, q + 1])
    return out
items = []
for v in VI:
    want = [[p, a, b] for (uid, p) in sorted(pos[v['id']], key=lambda k: (k[1] != 't', k[1])) for a, b in segments(pos[v['id']][(uid, p)])]
    assert X.var_at.get(v['id'], []) == want == v.get('at', []), v['id']
    assert X.older.get(v['id'], []) == v.get('otherReadings', []), v['id']
    assert bool(v.get('at') or v.get('otherReadings')) == v['placed'], v['id']
    u = U[v['unit']]
    it = {'id': v['id'], 'unit': v['unit'], 'type': v['type'], 'content': v['content'], 'placed': v['placed']}
    if v.get('at'):
        it['passage'] = ' … '.join(part_text(u, p)[a:b].strip() for p, a, b in v['at']); it['at'] = v['at']
    for k in ('otherPassage', 'otherReadings', 'otherPages', 'otherLink', 'checkedBy', 'checkResult'):
        if k in v: it[k] = v[k]
    items.append(it)
assert set(X.var_at) | set(X.older) <= {v['id'] for v in VI} and not X.whole
NG = sum(1 for i in items if i['checkResult'] != 'not in Garrett')
dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'editions', 'kind': 'variants',
      'base': 'London 1728, the first edition (Garrett 2002)',
      'other': "London 1742, the third edition ('with Additions'), on the page images of two copies: the ECCO film (archive.org "
               "bim_eighteenth-century_an-essay-on-the-nature-a_hutcheson-francis_1742), to which the items link, and a facsimile reprint "
               "(archive.org essayonnaturecon0000hutc)",
      'description': "The readings of the third edition (London 1742, 'with Additions'): Aaron Garrett's textual notes (Liberty Fund 2002), "
                     "each checked against the print, and the changes his notes do not record (tools/transcription/pas_1742.py). "
                     "content begins with Garrett's words (his reading, the 1728 words, his page and line) and says how the item was checked "
                     "and what the print has. checkedBy: both OCRs (the djvu OCR of both copies reads Garrett's words at their place), "
                     "Claude Sonnet (read on a crop of the page), Claude Opus (checked the reading on the crop or the page). checkResult: "
                     "'as Garrett'; 'corrected' (the print has otherwise; otherPassage gives what it has; where it has the 1728 words, the "
                     "type is 'no change in 1742' and the item is not marked in the text); 'moved' (Garrett's words stand, but on other 1728 words than the first build marked, or in a "
                     "marginal title; the content says why); 'not in Garrett' (a change his notes do not record). at: the 1728 words; "
                     "otherReadings: the 1742 words, after them. A paragraph or footnote 1742 adds stands where 1742 prints it. Footnotes, "
                     "marginal titles, the heading of III.4 and the title page are not placed (placed: false). Each item links to its page of the ECCO "
                     "film (otherLink). Garrett's scope is kept: wording and punctuation that matters; spelling, contractions, word division, "
                     "capitals, italics, figures and the running quotation marks are not listed. 1742's misprints are given as printed "
                     "('Not' for 'Nor', III.6.4). %d of Garrett's items (with the paragraph of tn303 at its 1742 place), %d new items." % (NG, len(items) - NG),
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
      'unplaced', sum(1 for i in items if not i['placed']), dict(collections.Counter(i['checkResult'] for i in items)))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
