# Convert Kames's Historical Law-Tracts (Edinburgh 1792, the fourth edition) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_kames_tracts.py <data.json>
# data.json is built from Harris's text in the Liberty Fund XML by tools/transcription/klt_data.py; edition.json by
# tools/transcription/klt_edition.py. Reuse tables come from passes (editions/<id>/passes/, tools/transcription/klt_reuse.py).
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
from kames_collation import collation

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
COL, CC = collation(X, DATA, 'c58')   # the readings of 1758 from the keyed text (tools/transcription/kames_collate.py klt)
vids = {v['id'] for v in D['vars']} | {i['id'] for i in COL}
assert set(X.var_at) <= vids and set(X.older) <= vids and set(X.whole) <= vids, (set(X.var_at) | set(X.older) | set(X.whole)) - vids
items += COL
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
VERSION = ('1.3', '2026-12-30')   # CHANGELOG.md
if COL:
    k = CC['kept']; n = CC['counts']
    LAYER['other'] = 'Edinburgh 1758, 1761 and 1776, as Harris reports them; 1758 from the keyed text, 1761 from its OCR'
    LAYER['description'] += (
        " The items c58.0001 to c58.%04d are a collation of the keyed text of 1758 with 1792, unit by unit: every passage where "
        "1758 has other words (changed), more words (dropped, struck through at their place; a passage of more than %d words is "
        "listed under its unit, placed: false) or fewer (added). type says when the change came as far as the OCR of 1761 (the "
        "Boston copy, archive.org historicallawtra00kame) tells: in 1761 (1761 reads as 1792), after 1761 (1761 reads as 1758: "
        "the change is of 1776 or 1792), after 1758 (the OCR does not decide). content names the page of the keyed text; "
        "otherLink opens it on the ECCO film of 1758. Not listed: differences of spelling or word division only (%d), words the "
        "keyed text could not read (%d), and %d places inside a passage that one of Harris's notes reports. %d units of 1792 "
        "(%d words) were not found in 1758: each is one item, added. %d places where the keyed text has \"&\" and 1792 \"and\" or "
        "\"et\" are not differences and are not listed (their ids are left unused). At %s the \"&\" is given in the words of 1758. Claude Opus read a "
        "sample of %d items on the page images of 1758 (ECCO film): at %d the print reads as the keyed text; at %d the words of 1758 "
        "lacked an \"&\" (c58.0196, c58.0418; both are right now). The 14 places where the OCR of 1761 read a third wording were "
        "read on the page images by Claude Sonnet and Claude Opus: at none is there a difference of words. "
        "tools/transcription/kames_readings.py klt (kames_collate.py klt)." % (
            max(int(i['id'][4:]) for i in COL), 40, n.get('spelling', 0), n.get('gap', 0), k.get("inside an editor's item", 0),
            n.get('units not found', 0), n.get('words of units not found', 0), CC['amp']['set aside'],
            '1 item' if CC['amp']['given'] == 1 else '%d items' % CC['amp']['given'], CC['sample']['read'], CC['sample']['ok'], len(CC['sample']['wrong'])))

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
provenance(ED, 'work/kames_tracts/oll/Kames_1676.xml (OLL title 2793) via tools/transcription/klt_data.py',
           [('data.json', DATA)] + ([('collation.json', os.path.join(os.path.dirname(DATA), 'collation.json'))] if COL else []),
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
if TEXTS: MAN['reuse'] = {'baseTag': 'Kames', 'sourceLabel': 'source', 'families': cg_tables.families(ED, FAM)}   # and the families of the citation rows
lay = [l for l in MAN.get('layers', []) if l['id'] not in ('editions', 'glosses')]
lay.insert(0, {'id': 'editions', 'file': 'layers/editions.json', 'kind': 'variants', 'label': '1758, 1761 and 1776 editions', 'default': False,
               'tooltip': "The differences of the earlier editions (1758, 1761, 1776): Harris's notes, and a collation of the keyed text of "
                          "1758 (items c58). Green: the 1792 words a note speaks of; struck through: words of 1758 and 1761 that 1792 drops.",
               'tag': '1792', 'otherTag': '1758 / 1761', 'otherLinkLabel': '1758 page', 'otherTitle': OLD_TITLE})
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')):   # made by sys_gloss.py merge, then klt_glossfix.py
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the Latin and French in the text and the notes. Dotted underline in the text: hover to read; the list follows each section.'})
MAN['layers'] = lay
MAN['version'], MAN['changed'] = VERSION
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'notes', sum(len(u.get('notes', [])) for u in X.units),
      'page breaks', sum(len(u.get('pb', [])) for u in X.units))
print('variants', len(items), 'placed', sum(1 for i in items if i['placed']), 'older readings', sum(len(i.get('otherReadings', [])) for i in items),
      'whole notes', sum(len(i.get('wholeNotes', [])) for i in items), collections.Counter(i['type'] for i in items))
print('tables', [(c['to'], c['rows']) for c in cat_reuse])
