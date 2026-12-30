# Convert Sidney's Discourses Concerning Government (London 1698) into the collection format (docs/FORMAT.md).
# Usage: python3 tools/convert_sidney.py <data.json>
# data.json is built from the EEBO-TCP text (TCP A60214, work/sidney/tcp1698/) by tools/transcription/sid_data.py; edition.json by
# tools/transcription/sid_edition.py. The corrections layer lists the errata of 1698, the keying slips of the TCP text corrected on
# the page images and the TCP's illegible letters read there. Reuse tables, citations and divergences come from passes
# (editions/sidney-discourses-1698/passes/).
import collections, os, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'sidney-discourses-1698'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
LV = next(l for l in MAN['layers'] if l['id'] == 'corrections')
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('PAT', 'filmer-patriarcha-1680', 'Robert Filmer', 'Patriarcha: or the Natural Power of Kings', 'London: Walter Davis, 1680', '1680', 'en',
     "The filmer-patriarcha-1680 edition's transcription (editions/filmer-patriarcha-1680/text.json)."),
    ('FT79', 'filmer-tracts-1679', 'Sir Robert Filmer', 'The Free-holders Grand Inquest ... with Observations upon Forms of Government', 'London, 1679', '1679', 'en',
     'The source text texts/filmer-tracts-1679/ (EEBO-TCP A41303, gaps filled from A41307).'),
    ('HOO88', 'hooker-laws-1888', 'Richard Hooker', 'Of the Laws of Ecclesiastical Polity, Books I and III', 'Oxford: Clarendon Press, 1888 (ed. Keble, Church and Paget)', '1888', 'en',
     'The source text texts/hooker-laws-1888/ (Online Library of Liberty, title 921).'),
    ('JBP', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De iure belli ac pacis libri tres', 'Amstelaedami [Amsterdam]: Ioannes Blaeu, 1646', '1646', 'la',
     "The grotius-de-jure-belli-1646 edition's transcription (editions/grotius-de-jure-belli-1646/text.json)."),
    ('LAI', 'bellarmine-de-laicis-1620', 'Robert Bellarmine', 'De laicis sive saecularibus', 'Disputationes de controversiis christianae fidei, Ingolstadt 1601 (ed. Cologne 1620)', '1620', 'la',
     "The bellarmine-de-laicis-1620 edition's transcription (editions/bellarmine-de-laicis-1620/text.json)."),
    ('POT', 'bellarmine-de-potestate-1610', 'Robert Bellarmine', 'Tractatus de potestate summi pontificis in rebus temporalibus', 'Rome 1610', '1610', 'la',
     "The bellarmine-de-potestate-1610 edition's transcription (editions/bellarmine-de-potestate-1610/text.json)."),
    ('LEG', 'suarez-de-legibus-1612', 'Francisco Suárez', 'Tractatus de legibus ac Deo legislatore (selections)', 'Coimbra: Diego Gomez de Loureyro, 1612', '1612', 'la',
     "The suarez-de-legibus-1612 edition's transcription (editions/suarez-de-legibus-1612/text.json)."),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('SEN', 'seneca-latin', 'Lucius Annaeus Seneca', 'Tragedies, dialogues, De beneficiis, De clementia, Epistulae, Naturales quaestiones', 'Perseus Digital Library; The Latin Library', '1st c. AD', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0) (tools/transcription/latin_sources.py).'),
    ('DIG', 'digest-latin', 'Justinian', 'Digesta', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by lex (tools/transcription/justinian_sources.py).'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])}
         for t in TEXTS if os.path.exists(os.path.join(ROOT, 'editions', t[1], 'text.json'))}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind'], 'unnumbered': True}
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec


X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], LV['otherTitle'])
write_text(ED, D['titles'], X.units)
U = {u['id']: u for u in X.units}

# ---------- corrections ----------
items = []
for v in D['vars']:
    u = U[v['unit']]; at = X.var_at.get(v['id'], [])
    assert len(at) == 1, (v['id'], at)
    it = {'id': v['id'], 'unit': v['unit']}
    if v['type'] == 'erratum':
        c = 'Errata of the print: %s, %s.' % (v['erratum'], v['errataText'])
        if v.get('note'): c += ' ' + v['note']
        it.update({'type': 'erratum of 1698', 'content': c, 'placed': True, 'otherPassage': v['old']})
    elif v['type'] == 'keying slip':
        c = 'The TCP keys "%s"; the print reads "%s" (page image).' % (v['old'].replace('◊', '〈illegible〉'), v['new'])
        if v.get('note'): c += ' ' + v['note']
        it.update({'type': 'keying slip' + ('' if v.get('sure', True) else ' (not sure)'), 'content': c, 'placed': True,
                   'otherPassage': v['old'].replace('◊', '〈illegible〉')})
    elif v.get('how') == 'oll':
        c = ('Letters illegible in the TCP text. The place is not on the crops the readers had; the letters are those of the '
             'Online Library of Liberty text.') + (' ' + v['note'] if v.get('note') else '')
        it.update({'type': 'letters supplied from the OLL text', 'content': c, 'placed': True, 'otherPassage': '〈illegible〉'})
    else:
        c = 'Letters illegible in the TCP text, read from the scan of the 1698 print.'
        if not v['sure']: c += ' Not sure%s' % (': ' + v['note'].rstrip('.') + '.' if v.get('note') else '.')
        it.update({'type': 'letters read from the scan' + ('' if v['sure'] else ' (not sure)'), 'content': c, 'placed': True,
                   'otherPassage': '〈illegible〉'})
    part, a, b = at[0]
    if part == 't': it['passage'] = u['text'][a:b]
    else: it['passage'] = u['notes'][int(part[1:])]['text'][a:b]
    it['at'] = at
    items.append(it)
assert set(X.var_at) == {v['id'] for v in D['vars']} and not X.older and not X.whole
dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'corrections', 'kind': 'variants', 'base': 'London 1698 as this edition reads it',
      'other': 'the EEBO-TCP keyed text (A60214)',
      'description': "What this edition changes in the EEBO-TCP keyed text of the 1698 print (A60214, CC0). type 'erratum of 1698': a "
                     "correction from the list of errata printed at the end of the book, applied (otherPassage: the words as keyed). "
                     "type 'keying slip': a word the TCP keyers misread (often long s for f), corrected to the print on the archive.org "
                     "scan of the EEBO film. type 'letters read from the scan': letters the TCP marks illegible. type 'letters supplied from "
                     "the OLL text': illegible letters in a note the readers' crops did not show, taken from the Online Library of Liberty "
                     "text. '(not sure)': a reading one reader or both gave as unsure. The places were found "
                     "where the keyed text disagrees with both the Online Library of Liberty text and the OCR of the film, and read on "
                     "the page images by Claude Sonnet and Claude Opus. Not checked by hand.",
      'items': items}, os.path.join(OUT, 'layers', 'corrections.json'))

# ---------- divergences ----------
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where Sidney answers a passage of a source and the two answer the question differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
provenance(ED, 'work/sidney/tcp1698/A60214.xml (EEBO-TCP A60214, CC0) via tools/transcription/sid_data.py', [('data.json', DATA)],
           script='convert_sidney')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Sidney', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Sidney, Discourses 1698'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units))
print('corrections', len(items), dict(collections.Counter(i['type'] for i in items)))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
