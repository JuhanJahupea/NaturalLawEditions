# Convert Kames's Sketches of the History of Man (Edinburgh 1788, the third edition, 4 vols.) into the collection format
# (docs/FORMAT.md). Usage: python tools/convert_kames_sketches.py <data.json> <vars.json>
# data.json and vars.json are built from Harris's text in the Liberty Fund XML by tools/transcription/ksk_data.py (vars.json: his
# textual notes, the variants layer); edition.json by tools/transcription/ksk_edition.py. Reuse tables come from passes
# (editions/<id>/passes/).
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
from kames_collation import collation

DATA, VARS = sys.argv[1], sys.argv[2]
ED = 'kames-sketches-1788'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA); V = load(VARS)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts the reuse passes found (tools/transcription/ksk_reuse.py)
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0); De legibus from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.'),
    ('DIG', 'digest-latin', 'Justinian', 'Digesta', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html): the Digest, cut by lex by tools/transcription/justinian_sources.py; not kept in the repository.'),
    ('COD', 'codex-latin', 'Justinian', 'Codex', 'The Latin Library', '534', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html): the Codex, cut by lex by tools/transcription/justinian_sources.py; not kept in the repository.'),
    ('TAC', 'tacitus-latin', 'Publius Cornelius Tacitus', 'Germania; Annales I', 'The Latin Library', '1st c. AD', 'la',
     'The Latin Library (thelatinlibrary.com/tacitus.html): the Germania and Annals I, cut by chapter by tools/transcription/klt_reuse.py; not kept in the repository.'),
    ('CAES', 'caesar-latin', 'Gaius Julius Caesar', 'De bello Gallico VI', 'The Latin Library', '1st c. BC', 'la',
     'The Latin Library (thelatinlibrary.com/caesar.html): De bello Gallico VI, cut by chapter by tools/transcription/klt_reuse.py; not kept in the repository.'),
    ('KE', 'kames-essays-1779', 'Henry Home, Lord Kames', 'Essays on the Principles of Morality and Natural Religion', 'Edinburgh: John Bell; London: John Murray, 1779', '1779', 'en',
     'The kames-essays-1779 edition of this collection.'),
    ('KC', 'kames-criticism-1785', 'Henry Home, Lord Kames', 'Elements of Criticism', 'Edinburgh: John Bell and William Creech; London: T. Cadell and G. Robinson, 1785', '1785', 'en',
     'The kames-criticism-1785 edition of this collection.'),
    ('KL', 'kames-law-tracts-1792', 'Henry Home, Lord Kames', 'Historical Law-Tracts', 'Edinburgh: T. Cadell; Bell & Bradfute; W. Creech, 1792', '1792', 'en',
     'The kames-law-tracts-1792 edition of this collection.'),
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

X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], V['oldTitle'])
write_text(ED, titles, X.units)
U = {u['id']: u for u in X.units}

# ---------- variants: Harris's notes on the three editions ----------
items = []
for v in V['items']:
    it = {'id': v['id'], 'unit': v['unit'], 'type': v['type'], 'content': v['content']}
    at = X.var_at.get(v['id'], []); whole = X.whole.get(v['id'], []); older = X.older.get(v['id'], [])
    it['placed'] = bool(at or whole or older)
    u = U[v['unit']]
    part = lambda p: u['text'] if p == 't' else u['notes'][int(p[1:])]['text']
    it['passage'] = ' '.join(part(p)[a:b] for p, a, b in at)
    if at: it['at'] = at
    if whole: it['wholeNotes'] = whole
    for k in ('otherPassage', 'otherPages', 'otherLink'):
        if v.get(k): it[k] = v[k]
    if older: it['otherReadings'] = older
    items.append(it)
VERSION = ('1.4', '2026-12-31')   # CHANGELOG.md
HREAD = sum(1 for v in V['items'] if 'Read on the page images: ' in v['content'] and '+' not in v['id'])   # tools/transcription/ksk_data.py HREAD
COL, CC = collation(X, DATA, 'c74')   # the readings of 1774 from the keyed text and the OCR (tools/transcription/kames_collate.py ksk)
known = {v['id'] for v in V['items']} | {i['id'] for i in COL}
assert set(X.var_at) <= known and set(X.older) <= known and set(X.whole) <= known
items += COL
tcp = [v['tcp'] for v in V['items'] if v.get('tcp') is not None]
LAYER = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'editions', 'kind': 'variants',
         'base': 'Edinburgh 1788, the third edition (Harris 2007)', 'other': 'Edinburgh 1774 and 1778, as Harris reports them',
         'description': "The changes between the three editions of Kames's lifetime and after, from the notes of James A. Harris's edition "
                        "(Liberty Fund 2007). The 1st edition is Edinburgh 1774 (2 vols.), the 2nd Edinburgh 1778 (4 vols.), the 3rd "
                        "Edinburgh 1788 (4 vols.), the text of this edition. Harris records the passages added in 1778 and 1788, the "
                        "readings of 1774 and 1778 that were dropped or rewritten, and changes of title and order. He does not record "
                        "every change. An item stands where his note stands. at covers the passage his note names: the words he quotes "
                        "(\u201cX . . . Y\u201d), the paragraph, or the paragraphs before it. A passage that runs over two units has an "
                        "item in each. Notes Kames added entire are wholeNotes. otherReadings are the readings of 1774 (or 1774 and "
                        "1778) that the later text drops, shown at the place of Harris's note. otherPassage is the earlier text he "
                        "quotes, otherPages its page in 1774 with a link to the ECCO film of that edition. Items on a title or on the "
                        "order of the sketches are not placed. %d quotations of 1774 of eight words or more were compared with the "
                        "keyed text of the Dublin reprint of 1774-75 (ECCO-TCP K059867.001-.004): %.2f to %.2f of their words agree "
                        "(tools/transcription/ksk_data.py). Claude Opus read on the page images of 1774 and 1778 the %d items that the OCR of "
                        "those prints did not confirm: what the pages show is in content (Read on the page images). Harris's explanatory notes are left out." % (len(tcp), min(tcp), max(tcp), HREAD)}
if COL:
    k = CC['kept']; n = CC['counts']
    LAYER['other'] = 'Edinburgh 1774 and 1778, as Harris reports them; 1774 from the keyed text of the Dublin reprint and the OCR of two Edinburgh copies, 1778 from its OCR'
    LAYER['description'] += (
        " The items c74.0001 to c74.%04d are a collation of the keyed text of the Dublin reprint of 1774-75 with 1788, unit by unit: "
        "every passage where it has other words (changed), more words (dropped, struck through at their place; a passage of more "
        "than %d words is listed under its unit, placed: false) or fewer (added). Each was looked up in the OCR of two copies of the "
        "Edinburgh print of 1774 (the ECCO film and the Wellcome copy, archive.org): %d places where the Edinburgh print reads as 1788 "
        "are readings of the Dublin reprint only and are left out; content says whether the Edinburgh OCR confirms the reading. type "
        "says when the change came as far as the OCR of 1778 (the ECCO film) tells: in 1778 (1778 reads as 1788), in 1788 (1778 "
        "reads as 1774), after 1774 (the OCR does not decide). content names the page of the keyed text; otherLink opens the "
        "Edinburgh page where the OCR places the words, else the Dublin page. Not listed: differences of spelling or word division "
        "only (%d), words the keyed text could not read (%d), and %d places inside a passage that one of Harris's notes reports. %d "
        "units of 1788 (%d words) were not found in 1774: each is one item, added.%s Claude Opus read a sample of %d items on the page images of the Edinburgh print of 1774 (ECCO film): "
        "at all %d the words are as the keyed text; at %d of them the Dublin reprint has other stops or spelling (commas; \"though\" "
        "for \"tho'\"). tools/transcription/kames_readings.py ksk (kames_collate.py ksk)." % (
            len(COL), 40, k.get('the reprint only', 0), n.get('spelling', 0), n.get('gap', 0), k.get("inside an editor's item", 0),
            n.get('units not found', 0), n.get('words of units not found', 0),
            ' At %d items the "&" of the keyed text is given in the words of 1774.' % CC['amp']['given'] if CC['amp']['given'] else '',
            CC['sample']['read'],
            CC['sample']['ok'], len(CC['sample']['form'])))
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
provenance(ED, 'work/kames_sketches/oll/Home_1400.01.xml, .02.xml, .03.xml (OLL titles 2032, 2033, 2034) via tools/transcription/ksk_data.py',
           [('data.json', DATA), ('vars.json', VARS)] + ([('collation.json', os.path.join(os.path.dirname(DATA), 'collation.json'))] if COL else []),
           script='convert_kames_sketches')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Kames', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'Kames, Sketches of the History of Man 1788'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
FAM = [{'key': 'E', 'label': 'Kames, Essays', 'color': '#2f5d7a', 'dark': '#8cc0e3', 'sourceLabel': 'Essays'},
       {'key': 'K', 'label': 'Kames, Elements of Criticism', 'color': '#5b3f8a', 'dark': '#bba3e6', 'sourceLabel': 'Elements of Criticism'},
       {'key': 'L', 'label': 'Kames, Law-Tracts', 'color': '#3f6b3a', 'dark': '#9fd197', 'sourceLabel': 'Law-Tracts'},
       {'key': 'R', 'label': 'Roman law', 'color': '#7a5c1e', 'dark': '#d9b872', 'sourceLabel': 'source (Justinian)'},
       {'key': 'A', 'label': 'Tacitus and Caesar', 'color': '#2c4f86', 'dark': '#8fb0ea'},
       {'key': 'C', 'label': 'Cicero', 'color': '#8a3b2e', 'dark': '#e39a8c'}]   # the reuse families of the texts in TEXTS (ksk_reuse.py)
MAN['reuse'] = {'baseTag': 'Kames', 'sourceLabel': 'source', 'families': cg_tables.families(ED, FAM)}   # and the families of the citation rows
lay = [l for l in MAN.get('layers', []) if l['id'] != 'editions']
lay.insert(0, {'id': 'editions', 'file': 'layers/editions.json', 'kind': 'variants', 'label': '1774 and 1778 editions', 'default': False,
               'tooltip': "Changes between the editions of 1774, 1778 and 1788: Harris's notes, and a collation of the keyed text of 1774 "
                          "(items c74). Green: a passage added in 1778 or 1788, or rewritten. Struck through: a reading of 1774 or 1778 "
                          "that 1788 drops.",
               'tag': '1788', 'otherTag': '1774 / 1778', 'otherLinkLabel': '1774 page', 'otherTitle': V['oldTitle']})
lay = [l for l in lay if l['id'] != 'glosses']
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')):
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the Latin, French and Italian in the text and the notes. Dotted underline in the text: hover to read; the list follows each section.'})
MAN['layers'] = lay
MAN['version'], MAN['changed'] = VERSION
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units))
print('variants', len(items), 'placed', sum(1 for i in items if i['placed']), dict(collections.Counter(i['type'] for i in items)))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
