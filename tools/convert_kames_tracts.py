# Convert Kames's Historical Law-Tracts (Edinburgh 1792, the fourth edition) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_kames_tracts.py <data.json>
# data.json is built from Harris's text in the Liberty Fund XML by tools/transcription/klt_data.py; edition.json by
# tools/transcription/klt_edition.py. Reuse tables come from passes (editions/<id>/passes/, tools/transcription/klt_reuse.py).
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'kames-law-tracts-1792'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
OLD_TITLE = 'reading of 1758 and 1761'   # the title of the older readings (span.d58) in data.json
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts the reuse passes found (tools/transcription/klt_reuse.py)
    ('DIG', 'digest-latin', 'Justinian', 'Digesta', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html): the Digest, cut by lex by tools/transcription/justinian_sources.py; not kept in the repository.'),
    ('COD', 'codex-latin', 'Justinian', 'Codex', 'The Latin Library', '534', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html): the Codex, cut by lex by tools/transcription/justinian_sources.py; not kept in the repository.'),
    ('TAC', 'tacitus-latin', 'Publius Cornelius Tacitus', 'Germania; Annales I', 'The Latin Library', '1st c. AD', 'la',
     'The Latin Library (thelatinlibrary.com/tacitus.html): the Germania and Annals I, cut by chapter by tools/transcription/klt_reuse.py; not kept in the repository.'),
    ('CAES', 'caesar-latin', 'Gaius Julius Caesar', 'De bello Gallico VI', 'The Latin Library', '1st c. BC', 'la',
     'The Latin Library (thelatinlibrary.com/caesar.html): De bello Gallico VI, cut by chapter by tools/transcription/klt_reuse.py; not kept in the repository.'),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0); De legibus from The Latin Library. Fetched and cut into sections by tools/transcription/latin_sources.py; not kept in the repository.'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}
titles = {k: html.unescape(re.sub(r'<[^>]+>', '', v)).strip() for k, v in D['titles'].items()}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec


X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
write_text(ED, titles, X.units)
U = {u['id']: u for u in X.units}


# ---------- variants: Harris's notes on the readings of 1758, 1761 and 1776 ----------
def part_text(u, part): return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV']


def vtype(v):
    eds = v['eds'].replace(', ', ' and ')
    return {'add': 'in %s only' % eds, 'continues': 'in %s only' % eds, 'read': 'other reading in %s' % eds,
            'note': 'note in %s only' % eds, 'paragraph': 'added in %s' % eds, 'added': 'added in %s' % eds,
            'number added': 'added in %s' % eds, 'quotation added': 'added in %s' % eds, 'note added': 'note added in %s' % eds}[v['kind']]


def content(v):
    book = v['id'].split('~')[0]
    if v['kind'] == 'number added': return v['note']
    if v['kind'] in ('note added', 'quotation added'):
        return '%s (Harris, in brackets in the note.)' % v['note']
    return '%s (Harris, note %s to Tract %s.)' % (v['note'], v['n'], ROMAN[int(book[1:])])


items = []
for v in D['vars']:
    u = U[v['unit']]; at = X.var_at.get(v['id'], [])
    it = {'id': v['id'], 'unit': v['unit'], 'type': vtype(v), 'content': content(v), 'placed': bool(v['placed'])}
    if at:
        it['at'] = at
        it['passage'] = ' … '.join(part_text(u, p)[a:b].strip() for p, a, b in at)
    if X.whole.get(v['id']): it['wholeNotes'] = X.whole[v['id']]
    if X.older.get(v['id']): it['otherReadings'] = X.older[v['id']]
    if v.get('other'): it['otherPassage'] = v['other']
    assert it['placed'] == bool(at or it.get('otherReadings')), v['id']
    items.append(it)
vids = {v['id'] for v in D['vars']}
assert set(X.var_at) <= vids and set(X.older) <= vids and set(X.whole) <= vids, (set(X.var_at) | set(X.older) | set(X.whole)) - vids
QC = load(os.path.join(os.path.dirname(DATA), 'qc.json')) if os.path.exists(os.path.join(os.path.dirname(DATA), 'qc.json')) else {}
older_qc = QC.get('older', {})
LAYER = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'editions', 'kind': 'variants',
         'base': 'Edinburgh 1792, the fourth edition (Harris 2019)', 'other': 'Edinburgh 1758, 1761 and 1776, as Harris reports them',
         'description': "The major differences of the earlier editions (Edinburgh 1758, 1761, 1776), from James A. Harris's notes (Liberty "
                        "Fund 2019), and his statements in brackets that a note of Kames was added in 1776 or 1792. Harris does not record "
                        "every change. type: other reading in 1758 and 1761 (at marks the 1792 words his note quotes; otherPassage gives "
                        "the earlier words); in 1758 and 1761 only (words dropped in 1776: they stand struck through at his note call, "
                        "otherReadings); added in 1776 (at, or wholeNotes for a whole note); note in 1758 and 1761 only (not placed). A "
                        "reading that runs over two units has a second item there (id .2). Number I of the appendix, the letter of slains, "
                        "was added in 1776 (Harris on Kames's note to Tract I; the appendix of 1758 in ECCO-TCP begins with the seisin). "
                        "Harris's quotations of 1758 and 1761 were compared with the keyed text of 1758 (ECCO-TCP K057665.001-.002): "
                        "%d quotations, mean share of words found %.2f (tools/transcription/klt_qc.py). His readings of 1776 were not "
                        "checked: no copy of 1776 was found on archive.org." % (len(older_qc), sum(older_qc.values()) / max(1, len(older_qc))),
         'items': items}
dump(LAYER, os.path.join(OUT, 'layers', 'editions.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
import source_dating   # the dating header of this edition's own tables (tools/link_editions.py is not run: docs/OPEN_PROBLEMS.md)
for c in cat_reuse:
    f = os.path.join(ROOT, c['path']); T = load(f)
    if source_dating.apply(T): dump(T, f)
provenance(ED, 'work/kames_tracts/oll/Kames_1676.xml (OLL title 2793) via tools/transcription/klt_data.py', [('data.json', DATA)],
           script='convert_kames_tracts')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Kames', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'Kames, Historical Law-Tracts 1792'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
FAM = [{'key': 'R', 'label': 'Roman law', 'color': '#7a5c1e', 'dark': '#d9b872', 'sourceLabel': 'source (Justinian)'},
       {'key': 'A', 'label': 'Tacitus and Caesar', 'color': '#2c4f86', 'dark': '#8fb0ea'},
       {'key': 'C', 'label': 'Cicero', 'color': '#8a3b2e', 'dark': '#e39a8c'}]   # the reuse families of the texts in TEXTS (klt_reuse.py)
if TEXTS: MAN['reuse'] = {'baseTag': 'Kames', 'sourceLabel': 'source', 'families': FAM}
lay = [l for l in MAN.get('layers', []) if l['id'] not in ('editions', 'glosses')]
lay.insert(0, {'id': 'editions', 'file': 'layers/editions.json', 'kind': 'variants', 'label': '1758, 1761 and 1776 editions', 'default': False,
               'tooltip': "The major differences of the earlier editions (1758, 1761, 1776), from Harris's notes. Green: the 1792 words a note "
                          "speaks of; struck through: words of 1758 and 1761 that 1792 drops. Harris does not record every change.",
               'tag': '1792', 'otherTag': '1758 / 1761', 'otherLinkLabel': '', 'otherTitle': OLD_TITLE})
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')):   # made by sys_gloss.py merge, then klt_glossfix.py
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the Latin and French in the text and the notes. Dotted underline in the text: hover to read; the list follows each section.'})
MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'notes', sum(len(u.get('notes', [])) for u in X.units),
      'page breaks', sum(len(u.get('pb', [])) for u in X.units))
print('variants', len(items), 'placed', sum(1 for i in items if i['placed']), 'older readings', sum(len(i.get('otherReadings', [])) for i in items),
      'whole notes', sum(len(i.get('wholeNotes', [])) for i in items), collections.Counter(i['type'] for i in items))
print('tables', [(c['to'], c['rows']) for c in cat_reuse])
