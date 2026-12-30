# Convert Kames's Elements of Criticism (Edinburgh 1785, the sixth edition, 2 vols.) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_kames_criticism.py <data.json>
# data.json is built from Peter Jones's text in the Liberty Fund XML by tools/transcription/kec_data.py, its variant marks and
# collation.json by tools/transcription/kec_dating.py write; edition.json by tools/transcription/kec_edition.py. Reuse tables come from passes (editions/<id>/passes/), written by tools/transcription/kec_reuse.py.
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
from kames_collation import collation, editor_ids

DATA = sys.argv[1]
ED = 'kames-criticism-1785'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer)
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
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

OLD_TITLE = 'reading of 1762'   # the title of the older readings (span.d58) in data.json: the collation's (kames_collate.py kec, run by kec_dating.py)
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
write_text(ED, titles, X.units)

# ---------- variants: the readings of 1762 from the keyed text, dated by 1765 and 1769 (tools/transcription/kec_dating.py write) ----------
VERSION = ('1.3', '2026-12-30')   # CHANGELOG.md
COL, CC = collation(X, DATA, 'c62')
editor_ids(X, [], 'c62')
if COL:
    k = CC['kept']; n = CC['counts']
    when = collections.Counter(re.sub(r'^(note |title )?\w+ ', '', i['type']) for i in COL)
    LAYER = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'editions', 'kind': 'variants',
             'base': 'Edinburgh 1785, the sixth edition (Jones 2005)', 'other': 'Edinburgh 1762, the first edition, from the keyed text',
             'description': "The readings of the first edition (Edinburgh 1762, 3 vols.), from a collation of the keyed text of ECCO-TCP "
                            "(K035616.001-.003) with 1785, unit by unit: every passage where 1762 has other words (changed), more words "
                            "(dropped, struck through at their place; a passage of more than %d words is listed under its unit, placed: "
                            "false) or fewer (added), the notes 1762 has not or 1785 drops, and the headings 1762 words otherwise (not "
                            "placed). Each item is dated by the OCR of the Edinburgh editions of 1765 (the ECCO film and the Google "
                            "copy) and 1769 (the ECCO film): in 1763 or 1765 (%d), where 1765 has the words of 1785; in 1769 (%d), where "
                            "1765 has the words of 1762 or a third reading and 1769 those of 1785; after 1769 (%d), where 1769 has not "
                            "the words of 1785; after 1765 (%d), where 1765 has not the words of 1785 and the OCR of 1769 does not "
                            "decide; in 1763, 1765 or 1769 (%d), where only 1769 decides; after 1762 (%d), where neither decides or "
                            "where the OCR of a copy of 1762 or 1785 reads otherwise than its print at the place. 1763 and 1774 were not "
                            "read: no scan. content says what each print reads. Claude Opus read a sample of 56 items on crops of 1765 and "
                            "1769: at 68 of the 71 crops where the script decided, the print reads as it found; at 3 the print has a third "
                            "wording; none reads the reverse. Their readings are in content (read on the page image). otherLink opens the item's page in the earliest print "
                            "read that has the words of 1785 (otherPages), else the page of 1762 on the ECCO film. %d differences where "
                            "two OCRs of 1762 read as 1785 are not changes (slips of the keyed text, or headings it sets apart from the "
                            "text) and are not listed. %d places where the keyed text has \"&\" and 1785 \"and\" are not differences "
                            "and are not listed (their ids are left unused). Claude Opus read a sample of %d items of the collation on the page images of 1762 "
                            "(ECCO film): at all %d seen the print reads as the keyed text (%s not seen). Not listed: differences of "
                            "spelling or word division only (%d) and words the keyed text could not read (%d). %d units of 1785 (%d words) "
                            "were not found in 1762: each is one item, added. The title pages, the contents and the index were not "
                            "compared. Jones's notes on the first edition are not taken in; each place they name has items of the "
                            "collation (tools/transcription/kames_collate.py --jones). tools/transcription/kames_readings.py kec (kec_dating.py write)." % (
                                40, when['in 1763 or 1765'], when['in 1769'], when['after 1769'], when['after 1765'],
                                when['in 1763, 1765 or 1769'], when['after 1762'], len(CC.get('slips', [])),
                                CC['amp']['set aside'], CC['sample']['read'], CC['sample']['seen'],
                                ', '.join(sorted(CC['sample']['not seen'])),
                                n.get('spelling', 0), n.get('gap', 0), n.get('units not found', 0), n.get('words of units not found', 0)),
             'items': COL}
    dump(LAYER, os.path.join(OUT, 'layers', 'editions.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
import source_dating   # the dating header of this edition's own tables (tools/link_editions.py is not run: docs/OPEN_PROBLEMS.md)
for c in cat_reuse:
    f = os.path.join(ROOT, c['path']); T = load(f)
    if source_dating.apply(T): dump(T, f)
provenance(ED, 'work/kames_criticism/oll/Home_1252-01.xml and Home_1252-02.xml (OLL titles 1430, 1431) via tools/transcription/kec_data.py',
           [('data.json', DATA)] + ([('collation.json', os.path.join(os.path.dirname(DATA), 'collation.json'))] if COL else []),
           script='convert_kames_criticism')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Kames', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'Kames, Elements of Criticism 1785'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
MAN['reuse'] = {'baseTag': 'Kames', 'sourceLabel': 'source', 'families': [{'key': 'C', 'label': 'Cicero', 'color': '#8a3b2e', 'dark': '#e39a8c'}]}
lay = [l for l in MAN.get('layers', []) if l['id'] not in ('editions', 'glosses')]
if COL:
    lay.insert(0, {'id': 'editions', 'file': 'layers/editions.json', 'kind': 'variants', 'label': 'Editions 1762, 1765, 1769', 'default': False,
                   'tooltip': "The readings of the first edition (1762), from a collation of its keyed text, each change dated by the "
                              "editions of 1765 and 1769. Green: the 1785 words that 1762 has otherwise or has not; struck through: "
                              "words of 1762 that 1785 drops.",
                   'tag': '1785', 'otherTag': '1762', 'otherLinkLabel': 'scan', 'otherTitle': OLD_TITLE})
    MAN['version'], MAN['changed'] = VERSION
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')):   # tools/transcription/sys_gloss.py merge, then kec_gloss_shift.py --notes
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the Latin, French and Italian in the text and the notes. Dotted underline in the text: '
                           'hover to read; the list follows each section.'})
MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units))
print('variants', len(COL), 'placed', sum(1 for i in COL if i['placed']), collections.Counter(i['type'] for i in COL))
print('tables', [(c['to'], c['rows']) for c in cat_reuse])
