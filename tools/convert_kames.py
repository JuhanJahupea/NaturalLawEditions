# Convert Kames's Essays on the Principles of Morality and Natural Religion (Edinburgh 1779, the third edition) into the collection
# format (docs/FORMAT.md). Usage: python tools/convert_kames.py <data.json> <variants.json>
# data.json is built from Moran's text in the Liberty Fund XML by tools/transcription/km_data.py; variants.json, her appendix of
# variant readings, by tools/transcription/km_variants.py; edition.json by tools/transcription/km_edition.py. Reuse tables and
# divergences come from passes (editions/<id>/passes/).
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
from kames_collation import collation

DATA, VARS = sys.argv[1], sys.argv[2]
ED = 'kames-essays-1779'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts the reuse passes found (tools/transcription/km_reuse.py)
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('HUT26', 'hutcheson-inquiry-1726', 'Francis Hutcheson', 'An Inquiry into the Original of our Ideas of Beauty and Virtue', '1726. 2nd ed.', '1726', 'en',
     'The hutcheson-inquiry-1726 edition of this collection.'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}


def title(v):
    v = re.sub(r'-\n', '', v); v = re.sub(r'\s*\n\s*', ' ', v)
    return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()
titles = {k: title(v) for k, v in D['titles'].items()}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    rec['pages'] = []
    return rec

OLD_TITLE = 'reading of 1751 or 1758'   # the title of the older readings (span.d58) in data.json: the collation's (kames_collate.py km)
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
write_text(ED, titles, X.units)
U = {u['id']: u for u in X.units}

# ---------- variants: Moran's appendix ----------
SIG = {'A': '1751', 'B': '1758', 'C': '1779'}


def sigla(t):
    """Moran's sigla read as years in her statements: A 1751, B 1758, C 1779."""
    return re.sub(r'\b([ABC])\b(?=[ ,.;:)]|$)', lambda m: SIG[m.group(1)], t)


def kind(st):
    st = sigla(st)
    if re.search(r'(added|new) (to|in) 1779|added to 1758 and 1779|added to 1758', st):
        return '1779 adds' if '1758' not in st or 'added to 1758' not in st else '1758 adds'
    yrs = [y for y in ('1751', '1758') if y in st]
    return ' and '.join(yrs) if yrs else 'variant'


V = load(VARS); items = []
for v in V:
    it = {'id': v['id'], 'unit': v['mark'], 'type': kind(v['statement']),
          'content': '%s (Moran, appendix, %s, note %s.)' % (sigla(v['statement']), {'I': 'Part I', 'II': 'Part II'}[v['id'].split('.')[0]] + ', '
                     + ('the Appendix' if 'appendix' in v['id'] else 'Essay ' + v['id'].split('.')[1].split('~')[0].upper()), v['id'].split('~')[1])}
    at = X.var_at.get(v['id'], [])
    if at and not v['head']:
        it['placed'] = True; it['at'] = at
        it['passage'] = ' '.join(U[v['mark']]['text'][a:b] for p, a, b in at if p == 't')
    else:
        it['placed'] = False
    if v['quoted']:
        it['otherPassage'] = re.sub(r'\[([^\[\]]{0,200})\]', lambda m: '[' + sigla(m.group(1)) + ']', v['quoted'])
    items.append(it)
COL, CC = collation(X, DATA, 'c51')   # the readings of 1751 from the keyed text (tools/transcription/kames_collate.py km)
known = {v['id'] for v in V} | {i['id'] for i in COL}
assert set(X.var_at) <= known and set(X.older) <= known and set(X.whole) <= known, (set(X.var_at) | set(X.older) | set(X.whole)) - known
items += COL
LAYER = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'editions', 'kind': 'variants',
         'base': 'Edinburgh 1779, the third edition (Moran 2005)', 'other': 'Edinburgh 1751 and London 1758, as Moran reports them',
         'description': "The significant variant readings of the first two editions (Edinburgh 1751, London 1758), from the appendix of "
                        "Mary Catherine Moran's edition (Liberty Fund 2005, pp. 237–64). Moran records where Kames retracts or qualifies "
                        "an argument and where he reorganizes; she does not record every change. Her sigla A, B, C are given as 1751, "
                        "1758, 1779. An item stands where her mark stands in the text; at covers the paragraph that ends at the mark. A mark "
                        "on a title (an essay or a section new in 1779, a changed title) is not placed (placed: false) and shows under the "
                        "first paragraph. otherPassage gives the earlier text she quotes, with Kames's notes in parentheses; her own notes "
                        "are left out. The eleven quotations of 1751 were compared with the keyed text of ECCO-TCP (K059833.000): 0.93 to 1.0 "
                        "of their words agree (tools/transcription/km_variants.py)."}
VERSION = ('1.3', '2026-12-30')   # CHANGELOG.md
if COL:
    k = CC['kept']; n = CC['counts']
    DATED = sum(1 for i in COL if '(1758, p. ' in i['content'] and 'read on the page image' in i['content'] and not i['id'].startswith('c51.t'))
    LAYER['other'] = 'Edinburgh 1751 and London 1758, as Moran reports them; 1751 from the keyed text, 1758 from its OCR'
    LAYER['description'] += (
        " The items c51.0001 to c51.%04d are a collation of the keyed text of 1751 with 1779, unit by unit: every passage where "
        "1751 has other words (changed), more words (dropped, struck through at their place; a passage of more than %d words is "
        "listed under its unit, placed: false) or fewer (added). type says when the change came as far as the OCR of 1758 (the ECCO "
        "film, archive.org) tells: in 1758 (1758 reads as 1779), in 1779 (1758 reads as 1751, or has a third wording), after 1751 "
        "(the OCR does not decide). content names the page of the keyed text; otherLink opens it on the ECCO film of 1751. The %d "
        "places where the OCR of 1758 read a third wording were read on the page images by Claude Sonnet and Claude Opus. At %d "
        "there is no difference of words: the OCR misread the print, or its words were set against other words of the page. At the "
        "other %d, 1758 has its own words. They are given in content (read on the page image), with "
        "the page of 1758, at %d items, which are dated by them, and at %d new items, c51.t01 to c51.t04, type 1758 only: words of "
        "1758 where 1751 and 1779 agree (otherLink opens the page of 1758). Claude Opus read a sample of %d items on the page images of 1751 (ECCO film): at "
        "all %d the print reads as the keyed text. An item inside a paragraph that one of Moran's notes marks is listed under its "
        "unit (%d). Not listed: differences of spelling or word division only (%d). %d units of 1779 (%d words) were not found in "
        "1751: each is one item, added; and 1751 has %d words between units that 1779 does not keep, listed as dropped. In the "
        "units 1751 has not, 1758 and 1779 were not compared. tools/transcription/kames_readings.py km (kames_collate.py km)." % (
            max(int(i['id'][4:]) for i in COL if i['id'][4:].isdigit()), 40, 38, 20, 18, DATED, sum(1 for i in COL if i['id'].startswith('c51.t')), CC['sample']['read'],
            CC['sample']['ok'], k.get("unplaced on an editor's item", 0), n.get('spelling', 0), n.get('units not found', 0),
            n.get('words of units not found', 0), n.get('words dropped between units', 0)))
LAYER['items'] = items
dump(LAYER, os.path.join(OUT, 'layers', 'editions.json'))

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
provenance(ED, 'work/kames/oll/Home_0995.xml (OLL title 1352) via tools/transcription/km_data.py and km_variants.py',
           [('data.json', DATA), ('variants.json', VARS)] + ([('collation.json', os.path.join(os.path.dirname(DATA), 'collation.json'))] if COL else []),
           script='convert_kames')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Kames', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'Kames, Essays on Morality and Natural Religion 1779'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
MAN['reuse'] = {'baseTag': 'Kames', 'sourceLabel': 'source', 'families': cg_tables.families(ED, [   # and the families of the citation rows
    {'key': 'H', 'label': 'Hutcheson', 'color': '#7a5c1e', 'dark': '#d9b871', 'sourceLabel': 'source (Hutcheson)'},
    {'key': 'C', 'label': 'Cicero', 'color': '#8a3b2e', 'dark': '#e39a8c'}])}
lay = [l for l in MAN.get('layers', []) if l['id'] != 'editions']
lay.insert(0, {'id': 'editions', 'file': 'layers/editions.json', 'kind': 'variants', 'label': '1751 and 1758 editions', 'default': False,
               'tooltip': "Readings of the first two editions (1751, 1758): Moran's appendix, and a collation of the keyed text of 1751 "
                          "(items c51). Green: the 1779 paragraph a note speaks of, or the 1779 words a collation item reports; struck "
                          "through: words of 1751 that 1779 drops.",
               'tag': '1779', 'otherTag': '1751 / 1758', 'otherLinkLabel': 'page of the earlier print', 'otherTitle': OLD_TITLE})
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')) and not any(l['id'] == 'glosses' for l in lay):
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the Latin in the text and the notes. Dotted underline in the text: hover to read; the list follows each section.'})
MAN['layers'] = lay
MAN['version'], MAN['changed'] = VERSION
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'notes', sum(len(u.get('notes', [])) for u in X.units))
print('variants', len(items), 'placed', sum(1 for i in items if i['placed']), collections.Counter(i['type'] for i in items))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
