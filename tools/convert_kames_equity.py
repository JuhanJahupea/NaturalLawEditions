# Convert Kames's Principles of Equity (Edinburgh 1778, the third edition) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_kames_equity.py <data.json> <variants.json>
# data.json is built from Michael Lobban's text in the Liberty Fund XML by tools/transcription/keq_data.py; variants.json, his notes
# on the first and second editions and the extracts of his appendix, by tools/transcription/keq_variants.py; edition.json by
# tools/transcription/keq_edition.py. Reuse tables come from passes (editions/<id>/passes/).
# The collation of the second edition (1767) with this text, tools/transcription/keq_collate.py write, puts its items beside
# data.json (collation.json) and their marks into data.json; here they are read back (tools/kames_collation.py), checked against the
# marks, and put into the variants layer after Lobban's items.
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
from kames_collation import collation

DATA, VARS = sys.argv[1], sys.argv[2]
ED = 'kames-equity-1778'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts the reuse passes found (tools/transcription/keq_reuse.py)
    ('DIG', 'digest-latin', 'Justinian', 'Digesta', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html): the Digest, cut by lex by tools/transcription/justinian_sources.py; not kept in the repository.'),
    ('COD', 'codex-latin', 'Justinian', 'Codex', 'The Latin Library', '534', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html): the Codex, cut by lex by tools/transcription/justinian_sources.py; not kept in the repository.'),
    ('INST', 'institutes-latin', 'Justinian', 'Institutiones', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html): the Institutes, cut by paragraph by tools/transcription/justinian_sources.py; not kept in the repository.'),
    ('KS', 'kames-sketches-1788', 'Henry Home, Lord Kames', 'Sketches of the History of Man', 'Edinburgh: printed for A. Strahan and T. Cadell, London; and for William Creech, Edinburgh, 1788', '1788', 'en',
     'The kames-sketches-1788 edition of this collection.'),
    ('KE', 'kames-essays-1779', 'Henry Home, Lord Kames', 'Essays on the Principles of Morality and Natural Religion', 'Edinburgh: John Bell; London: John Murray, 1779', '1779', 'en',
     'The kames-essays-1779 edition of this collection.'),
    ('KC', 'kames-criticism-1785', 'Henry Home, Lord Kames', 'Elements of Criticism', 'Edinburgh: John Bell and William Creech; London: T. Cadell and G. Robinson, 1785', '1785', 'en',
     'The kames-criticism-1785 edition of this collection.'),
    ('KL', 'kames-law-tracts-1792', 'Henry Home, Lord Kames', 'Historical Law-Tracts', 'Edinburgh: T. Cadell; Bell & Bradfute; W. Creech, 1792', '1792', 'en',
     'The kames-law-tracts-1792 edition of this collection.'),
]
FAMILIES = [   # the reuse families of the texts in TEXTS (keq_reuse.py); colours as in the Sketches edition
    {'key': 'S', 'label': 'Kames, Sketches of the History of Man', 'color': '#7a3f62', 'dark': '#e0a3c6', 'sourceLabel': 'Sketches'},
    {'key': 'E', 'label': 'Kames, Essays', 'color': '#2f5d7a', 'dark': '#8cc0e3', 'sourceLabel': 'Essays'},
    {'key': 'K', 'label': 'Kames, Elements of Criticism', 'color': '#5b3f8a', 'dark': '#bba3e6', 'sourceLabel': 'Elements of Criticism'},
    {'key': 'L', 'label': 'Kames, Law-Tracts', 'color': '#3f6b3a', 'dark': '#9fd197', 'sourceLabel': 'Law-Tracts'},
    {'key': 'R', 'label': 'Roman law', 'color': '#7a5c1e', 'dark': '#d9b872', 'sourceLabel': 'source (Justinian)'}]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}


def title(v):
    v = re.sub(r'-\n', '', v); v = re.sub(r'\s*\n\s*', ' ', v)
    return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()
titles = {k: title(v) for k, v in D['titles'].items()}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec

VERSION = ('1.3', '2026-12-30')        # the edition's version and date (CHANGELOG.md); keq_edition.py keeps them
OLD_TITLE = 'reading of 1760 or 1767'   # the layer's otherTitle: the title of the struck-through words of 1767 in data.json
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
write_text(ED, titles, X.units)
U = {u['id']: u for u in X.units}

# ---------- variants: Lobban's notes on 1760 and 1767, and the extracts of his appendix ----------
V = load(VARS); EXT = {e['id']: e for e in V['extracts']}
F67 = 'bim_eighteenth-century_principles-of-equity_kames-henry-home-lord_1767'


def kind(st):
    a = re.search(r'\b(first|1760)\b', st); b = re.search(r'\b(second|1767)\b', st)
    return '1760 and 1767' if a and b else '1760' if a else '1767' if b else 'earlier editions'


def part_text(u, part):
    return U[u]['text'] if part == 't' else U[u]['notes'][int(part[1:])]['text']


items = []
for v in V['items']:
    st = v['statement']
    if v['label']: st += ' (Lobban, note %s, p. %s of his edition.)' % (v['label'], v['lfPage'])
    it = {'id': v['id'], 'unit': v['unit'], 'type': kind(v['statement']), 'content': st}
    at = X.var_at.get(v['id'], [])
    if at:
        it['placed'] = True; it['at'] = at
        it['passage'] = ' … '.join(part_text(v['unit'], p)[a:b] for p, a, b in at)
    else:
        it['placed'] = False
    ex = [EXT[e] for e in v['extracts']]
    if ex:
        if len(ex) == 1 and v['id'] == ex[0]['id']: it['otherPassage'] = ex[0]['quoted']
        else: it['otherPassage'] = '\n\n'.join('%s%s:\n\n%s' % (e['label'], (', ' + e['desc']) if e['desc'] else '', e['quoted']) for e in ex)
        it['otherPages'] = '; '.join('%s, p%s %s' % (e['edition'], 'p.' if re.search(r'[–-]', e['pages']) else '.', e['pages']) for e in ex)
        e67 = [e for e in ex if e['edition'] == '1767' and e.get('leaf') is not None]
        if e67: it['otherLink'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (F67, e67[0]['leaf'])
        if v['id'] == ex[0]['id']: it['type'] = ex[0]['edition']
    items.append(it)
COL, CC = collation(X, DATA, 'c67')   # the readings of 1767 from the keyed text (tools/transcription/keq_collate.py write)
known = {i['id'] for i in items} | {i['id'] for i in COL}
assert set(X.var_at) <= known and set(X.older) <= known and set(X.whole) <= known, (set(X.var_at) | set(X.older)) - known
assert not [v for v in list(X.older) + list(X.whole) if not v.startswith('c67.')]
LAYER = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'editions', 'kind': 'variants',
         'base': 'Edinburgh 1778, the third edition (Lobban 2014)', 'other': 'Edinburgh 1760 and 1767, as Lobban reports them',
         'description': "The readings of the first two editions (Edinburgh 1760, 1767) that Michael Lobban reports in his notes "
                        "(Liberty Fund 2014) and the passages of his appendix, Extracts from the First and Second Editions. An item "
                        "of a note stands on the sentence its note is called from (at); a note on a heading stands on the heading "
                        "(the heading units NB.0, I1c4.3.0, I1c4.6.0, IIIc8.3.0). An extract is given with the note that sends the "
                        "reader to it (otherPassage); an extract only his essay names stands under the paragraph that shares most "
                        "words with it, or under the first paragraph of the chapter of 1778 that answers to the one he names. The "
                        "page after his note number is the page of his edition; where a note refers to a page of his edition or of "
                        "the third edition, the unit of this edition follows in brackets. Extracts of 1767 link to the page of the "
                        "1767 film (ECCO, archive.org). Lobban does not record every change (tools/transcription/keq_variants.py)."}
if COL:
    k = CC['kept']; n = CC['counts']; ty = collections.Counter(i['type'] for i in COL)
    LAYER['other'] = ('Edinburgh 1760 and 1767, as Lobban reports them; Edinburgh 1767 from the keyed text of ECCO-TCP, collated with '
                      '1778 and checked on the OCR of the ECCO films')
    LAYER['description'] += (
        " The items c67.0001 to c67.%04d are a collation of the second edition (Edinburgh 1767) with this text, from the keyed text of "
        "ECCO-TCP (K057664.000), unit by unit, by the method of the other Kames editions (tools/transcription/kames_collate.py). Each "
        "unit is found in the keyed text by its 5-grams and aligned word by word. An item is a passage where 1767 has other words "
        "(changed), words that 1778 drops (dropped: struck through at their place; a passage of more than 40 words is listed under its "
        "unit, placed: false) or fewer words (added); a note added, dropped or moved; or a heading with other words (title changed, not "
        "placed). type gives the change as made in 1778: no edition stands between. content names the page of the keyed text; "
        "otherLink opens it on the ECCO film of 1767 (archive.org). Not items: differences of spelling or word division only (%d), a "
        "long s keyed for f or the reverse (%d), words the keyers could not read (%d), the L. (pounds) of the print where this text "
        "has \u00a3 (%d), and the page numbers of the 1767 list of principles. The order: a unit's place in 1767 is where its words "
        "stand in the keyed text. The units whose places run in the order of 1778 make the longest chain, weighted by words. Each unit "
        "off that chain stands elsewhere in 1767 and has an item moved, not placed (%d): it names the 1767 page, the division of 1767 "
        "it stands in, and the unit of this edition that has the 1767 words before it. Where two passages changed places, the shorter "
        "is the one called moved. A passage of 1767 that 1778 drops here but has in another place is moved as well, and names the "
        "unit that has it (%d); a note that stands elsewhere in 1767 is note moved (%d). %d units of 1778 (%d words) were not found in "
        "1767: each is one item, added. A unit out of the order of 1778 must have 30 per cent of its words in order in its stretch of "
        "1767, or 12 words in runs of five or more; %d units had phrases only in common and count as not found. 1767 has %d words "
        "between units that 1778 does not keep, listed as dropped. Each item was looked up in the OCR of the 1767 film and of the 1778 "
        "films; content says where the OCR confirms the reading. %s An item that falls on the words of one of Lobban's items is listed "
        "under its unit (%d). The Preliminary Discourse and the Notandum Bene are the text of 1767 itself and are not compared. The "
        "1767 index and its list of the decisions of the Court of Session quoted are left out, as the index of 1778 is. The first "
        "edition (Edinburgh 1760) is not compared: no scan or keyed text of it was found. tools/transcription/keq_collate.py." % (
            len(COL), n.get('spelling', 0), n.get('long s and f', 0), n.get('gap', 0), k.get("L. of the print for the edition's \u00a3", 0),
            ty.get('moved in 1778', 0) - k.get('dropped words found in another place', 0), k.get('dropped words found in another place', 0),
            ty.get('note moved in 1778', 0), n.get('units not found', 0), n.get('words of units not found', 0),
            n.get('units out of order sharing phrases only', 0), n.get('words dropped between units', 0), CC.get('reading', ''),
            k.get("unplaced on Lobban's items", 0)))
LAYER['items'] = items + COL
dump(LAYER, os.path.join(OUT, 'layers', 'editions.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription')); import cg_tables
TX, EXTRA = cg_tables.texts(ED, TX, EXTRA)   # the texts that only the citation rows name (passes/additions.json, step CG)
cat_reuse, replaced = write_tables(ED, {}, TX, {}, cg_tables.DESCRIPTION, EXTRA)   # the description of a table with no pass: the citation rows
import source_dating   # the dating header of this edition's own tables (tools/link_editions.py is not run: docs/OPEN_PROBLEMS.md)
for c in cat_reuse:
    f = os.path.join(ROOT, c['path']); T = load(f)
    if source_dating.apply(T): dump(T, f)
provenance(ED, 'work/kames_equity/oll/Kames_1635.xml (OLL title 2644) via tools/transcription/keq_data.py, keq_variants.py and keq_collate.py',
           [('data.json', DATA), ('variants.json', VARS)] + ([('collation.json', os.path.join(os.path.dirname(DATA), 'collation.json'))] if COL else []),
           script='convert_kames_equity')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Kames', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'Kames, Principles of Equity 1778'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
MAN['reuse'] = {'baseTag': 'Kames', 'sourceLabel': 'source', 'families': cg_tables.families(ED, FAMILIES)}   # and the families of the citation rows
lay = [l for l in MAN.get('layers', []) if l['id'] != 'editions']
lay.insert(0, {'id': 'editions', 'file': 'layers/editions.json', 'kind': 'variants', 'label': '1760 and 1767 editions', 'default': False,
               'tooltip': "Readings of the first two editions (1760, 1767): Lobban's notes and the extracts of his appendix, and a "
                          "collation of the keyed text of 1767 (items c67). Green: the 1778 sentence a note speaks of, or the 1778 words "
                          "a collation item reports. Struck through: words of 1767 that 1778 drops. Moved: a passage that stands "
                          "elsewhere in 1767, listed under its paragraph.",
               'tag': '1778', 'otherTag': '1760 / 1767', 'otherLinkLabel': 'scan of 1767', 'otherTitle': 'reading of 1760 or 1767'})
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')) and not any(l['id'] == 'glosses' for l in lay):
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the Latin in the text and the notes. Dotted underline in the text: hover to read; the list follows each section.'})
MAN['layers'] = lay
MAN['version'], MAN['changed'] = VERSION   # CHANGELOG.md
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'notes', sum(len(u.get('notes', [])) for u in X.units))
print('variants', len(items), 'placed', sum(1 for i in items if i['placed']), collections.Counter(i['type'] for i in items))
print('collation', len(COL), 'placed', sum(1 for i in COL if i['placed']), collections.Counter(i['type'] for i in COL))
print('tables', [(c['to'], c['rows']) for c in cat_reuse])
