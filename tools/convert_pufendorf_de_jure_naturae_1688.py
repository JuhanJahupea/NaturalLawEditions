# Convert Pufendorf's De jure naturae et gentium libri octo (Amsterdam: Andreas ab Hoogenhuysen 1688) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_pufendorf_de_jure_naturae_1688.py <data.json>
# data.json is built from the page transcription by tools/transcription/djn_data.py (texts/pufendorf-de-jure-naturae-1688/DJN88.json);
# edition.json by tools/transcription/djn_edition.py. Every reuse table comes from a pass (editions/pufendorf-de-jure-naturae-1688/passes/),
# written by tools/transcription/djn_reuse.py. The English layer (Kennett) is written by the second builder's ken_ scripts.
import collections, html, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'pufendorf-de-jure-naturae-1688'
MAN = load(os.path.join(ROOT, 'editions', ED, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('JBP46', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De iure belli ac pacis libri tres', 'Amstelaedami [Amsterdam]: Ioannes Blaeu, 1646', '1646', 'la',
     'The grotius-de-jure-belli-1646 edition of this collection.'),
    ('CUM72', 'cumberland-de-legibus-1672', 'Richard Cumberland', 'De legibus naturae disquisitio philosophica', 'Londini [London]: Typis E. Flesher, prostat verò apud Nathanaelem Hooke, 1672', '1672', 'la',
     'The cumberland-de-legibus-1672 edition of this collection.'),
    ('ELE72', 'pufendorf-elementorum-1672', 'Samuel Pufendorf', 'Elementorum jurisprudentiae universalis libri II', 'Cantabrigiae [Cambridge]: ex officina Joann. Hayes, impensis Joann. Creed, 1672', '1672', 'la',
     'The pufendorf-elementorum-1672 edition of this collection.'),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('SEN', 'seneca-latin', 'Lucius Annaeus Seneca', 'Tragedies, dialogues, De beneficiis, De clementia, Epistulae, Naturales quaestiones', 'Perseus Digital Library; The Latin Library', '1st c. AD', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); the Dialogi and Naturales quaestiones from The Latin Library (tools/transcription/latin_sources.py).'),
    ('DIG', 'digest-latin', 'Justinian', 'Digesta', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by lex (tools/transcription/justinian_sources.py).'),
    ('INST', 'institutes-latin', 'Justinian', 'Institutiones', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by paragraph (tools/transcription/justinian_sources.py).'),
    ('COD', 'codex-latin', 'Justinian', 'Codex', 'The Latin Library', '534', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by lex (tools/transcription/justinian_sources.py).'),
    ('STH', 'aquinas-summa-latin', 'Thomas Aquinas', 'Summa theologiae (I-II qq. 90-97; II-II qq. 1-16, 34-43, 57-60)', 'Corpus Thomisticum: the Leonine text, Rome 1891-1892', '1265-1274', 'la',
     'Corpus Thomisticum (corpusthomisticum.org), the Leonine text keyed by Roberto Busa SJ and revised by Enrique Alarcón, cut by article part (tools/transcription/aquinas_sources.py).'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if os.path.exists(os.path.join(ROOT, 'editions', t[1], 'text.json'))}

def title(v):
    v = re.sub(r'-\n', '', v); v = re.sub(r'\s*\n\s*', ' ', v)
    return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()
titles = {k: title(v) for k, v in D['titles'].items()}

def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    if s.get('margin'): rec['margin'] = s['margin']
    return rec

# the 1684 changes layer (tools/transcription/djn_1672.py layer --write): its marks in data.json (spans v73 and d58) are read back
# and must be those of its items; the text holds none of them
OLD_TITLE = 'Lund 1672'
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
_vp = os.path.join(ROOT, 'editions', ED, 'layers', 'additions-1684.json')
if os.path.exists(_vp) and (X.var_at or X.older):
    _vi = load(_vp)['items']
    for _it in _vi:
        assert X.var_at.get(_it['id'], []) == _it.get('at', []), _it['id']
        assert X.older.get(_it['id'], []) == _it.get('otherReadings', []), _it['id']
    assert set(X.var_at) | set(X.older) <= {_it['id'] for _it in _vi}
    print('variants layer: %d items, their marks in data.json as the items give them' % len(_vi))
else: assert not X.var_at and not X.older
write_text(ED, titles, X.units)
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where a source answers the question of a section and Pufendorf answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(ROOT, 'editions', ED, 'layers', 'divergences.json'))
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription')); import cg_tables
TX, EXTRA = cg_tables.texts(ED, TX, EXTRA)   # the texts that only the citation rows name (passes/additions.json, step CG)
cat_reuse, replaced = write_tables(ED, {}, TX, {}, cg_tables.DESCRIPTION, EXTRA)   # the description of a table with no pass: the citation rows
provenance(ED, 'texts/pufendorf-de-jure-naturae-1688/DJN88.json via tools/transcription/djn_data.py', [('data.json', DATA)],
           note="`PLAN.md`: the choice of base and witnesses, the units, the steps. `kept_as_printed.json`: the readings of 1688 kept as printed "
                "after the slip check (`tools/transcription/djn_slipcheck.py`). The English layer and `english_*` are the Kennett builder's "
                "(`tools/transcription/ken_*`).")
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Pufendorf', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Pufendorf, De jure naturae et gentium 1688'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['kind'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'paras', sum(len(u.get('para', [])) for u in X.units), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
