# Convert Culverwell's Discourse of the Light of Nature (London 1652) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_culverwell_light_of_nature_1652.py <data.json>
# data.json is built from the EEBO-TCP text by tools/transcription/culverwell_data.py (texts/culverwell-light-of-nature-1652/).
# The corrections layer lists the errata of 1652 and the readings of the TCP's gaps. Reuse tables and divergences come from
# passes (editions/culverwell-light-of-nature-1652/passes/).
import collections, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'culverwell-light-of-nature-1652'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
LV = next(l for l in MAN['layers'] if l['kind'] == 'variants')
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('LEG', 'suarez-de-legibus-1612', 'Francisco Suárez', 'Tractatus de legibus ac Deo legislatore (selections)', 'Coimbra: Diego Gomez de Loureyro, 1612', '1612', 'la',
     "The suarez-de-legibus-1612 edition's transcription (editions/suarez-de-legibus-1612/text.json)."),
    ('JBP', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De iure belli ac pacis libri tres', 'Amstelaedami [Amsterdam]: Ioannes Blaeu, 1646', '1646', 'la',
     "The grotius-de-jure-belli-1646 edition's transcription (editions/grotius-de-jure-belli-1646/text.json)."),
    ('STH', 'aquinas-summa-latin', 'Thomas Aquinas', 'Summa theologiae (I-II qq. 90-97; II-II qq. 1-16, 34-43, 57-60)', 'Corpus Thomisticum: the Leonine text, Rome 1891-1892', '1265-1274', 'la',
     'Corpus Thomisticum (corpusthomisticum.org), the Leonine text keyed by Roberto Busa SJ and revised by Enrique Alarcón, cut by article part (tools/transcription/aquinas_sources.py).'),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('SEN', 'seneca-latin', 'Lucius Annaeus Seneca', 'Tragedies, dialogues, De beneficiis, De clementia, Epistulae, Naturales quaestiones', 'Perseus Digital Library; The Latin Library', '1st c. AD', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); the Dialogi and Naturales quaestiones from The Latin Library (tools/transcription/latin_sources.py).'),
    ('DIG', 'digest-latin', 'Justinian', 'Digesta', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by lex (tools/transcription/justinian_sources.py).'),
    ('INST', 'institutes-latin', 'Justinian', 'Institutiones', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by paragraph (tools/transcription/justinian_sources.py).'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if t[1].startswith(('suarez-', 'grotius-'))}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind'], 'unnumbered': True}
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec


X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], LV['otherTitle'])
write_text(ED, D['titles'], X.units)
U = {u['id']: u for u in X.units}

# ---------- corrections ----------
LANG = {'grc': 'Greek', 'heb': 'Hebrew', 'ara': 'Arabic', 'la': 'Latin', 'en': 'English', 'eng': 'English', 'lat': 'Latin'}
items = []
for v in D['vars']:
    u = U[v['unit']]; at = X.var_at.get(v['id'], [])
    assert len(at) == 1 and at[0][0] == 't', (v['id'], at)
    it = {'id': v['id'], 'unit': v['unit']}
    if v['type'] == 'erratum':
        it.update({'type': 'erratum of 1652', 'content': 'Errata of the print: %s.%s' % (v['erratum'].rstrip('.'), '' if v['sure'] else ' Placed by sense; not sure.'),
                   'placed': True, 'otherPassage': v['old']})
    else:
        lang = LANG.get(v['lang'], v['lang'] or 'letters')
        illeg = v['tcp'] == 'illegible'
        kind = 'letters' if illeg else lang
        c = '%s not in the TCP text, read from the scan of the 1652 print.' % ('Illegible letters' if illeg else lang)
        c += ' Read again on a close crop.' if v.get('second') else ''
        if not v['sure']: c += ' Not sure%s' % (': ' + v['note'].rstrip('.') + '.' if v.get('note') else '.')
        it.update({'type': ('%s read from the scan' % kind) + ('' if v['sure'] else ' (not sure)'), 'content': c, 'placed': True,
                   'otherPassage': '〈illegible〉' if illeg else '〈in non-Latin alphabet〉'})
    a, b = at[0][1], at[0][2]
    it['passage'] = u['text'][a:b]; it['at'] = at
    items.append(it)
assert set(X.var_at) == {v['id'] for v in D['vars']} and not X.older and not X.whole
dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'corrections', 'kind': 'variants', 'base': 'London 1652 as this edition reads it',
      'other': 'the EEBO-TCP keyed text (A35416)',
      'description': "What this edition changes in the EEBO-TCP keyed text of the 1652 print. type 'erratum of 1652': a correction from the "
                     "list of errata printed with the book, applied (otherPassage: the words as printed). type '... read from the scan': a word "
                     "in Greek or Hebrew, or letters, that the TCP keyers left out; read from the archive.org scan of the EEBO microfilm by "
                     "Claude Sonnet, and the unsure and longer ones again on close crops by Claude Opus. Not checked by hand. The erratum to "
                     "the chapter title of VIII is in the changelog.",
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
          'description': "Places where a source answers the question of a unit and Culverwell answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
provenance(ED, 'texts/culverwell-light-of-nature-1652/A35416.xml and gaps.json via tools/transcription/culverwell_data.py', [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Culverwell', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Culverwell, Light of Nature 1652'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units))
print('corrections', len(items), dict(collections.Counter(i['type'] for i in items)))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
