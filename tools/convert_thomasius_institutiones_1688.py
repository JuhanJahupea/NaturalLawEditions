# Convert Thomasius's Institutiones jurisprudentiae divinae (Frankfurt and Leipzig 1688) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_thomasius_institutiones_1688.py <data.json>
# data.json is built from the page transcription by tools/transcription/tho88_data.py (texts/thomasius-institutiones-1688/).
# The English layer was written by tools/transcription/en_align_tho.py and is now edited in place (tho_ahnert.py apply; do not
# run en_align_tho.py: provenance/PLAN.md). Reuse tables and divergences come from passes (editions/thomasius-institutiones-1688/
# passes/; passes/additions.json holds the rows of step M, tools/transcription/tho_mentions.py write). The variants layer
# changes-1730 comes from tools/transcription/tho_changes.py layer, which also writes its marks into data.json; they are read back
# here and must be those of its items. Build order: tho88_data.py, tho_changes.py layer --write, this script, tho_ahnert.py apply.
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'thomasius-institutiones-1688'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('OFF73', 'pufendorf-de-officio-1673', 'Samuel Pufendorf', 'De officio hominis et civis juxta legem naturalem libri duo', 'Londini Scanorum [Lund]: Adam Junghans, 1673', '1673', 'la',
     'The pufendorf-de-officio-1673 edition of this collection.'),
    ('DJN88', 'pufendorf-de-jure-naturae-1688', 'Samuel Pufendorf', 'De jure naturae et gentium libri octo', 'Amstelodami: apud Andream ab Hoogenhuysen, 1688', '1688', 'la',
     'The pufendorf-de-jure-naturae-1688 edition of this collection.'),
    ('ELE72', 'pufendorf-elementorum-1672', 'Samuel Pufendorf', 'Elementorum jurisprudentiae universalis libri II', 'Cantabrigiae [Cambridge]: Joann. Hayes, impensis Joann. Creed, 1672', '1672', 'la',
     'The pufendorf-elementorum-1672 edition of this collection.'),
    ('JBP46', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De iure belli ac pacis libri tres', 'Amstelaedami [Amsterdam]: Ioannes Blaeu, 1646', '1646', 'la',
     'The grotius-de-jure-belli-1646 edition of this collection.'),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('SEN', 'seneca-latin', 'Lucius Annaeus Seneca', 'Tragedies, dialogues, De beneficiis, De clementia, Epistulae, Naturales quaestiones', 'Perseus Digital Library; The Latin Library', '1st c. AD', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); the Dialogi and Naturales quaestiones from The Latin Library (tools/transcription/latin_sources.py).'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if t[0] not in ('CIC', 'SEN')}

titles = {k: html.unescape(re.sub(r'<[^>]+>', '', v)) for k, v in D['titles'].items()}

def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed') if k in p} for p in s['pages']]
    return rec

# the variants layer (tools/transcription/tho_changes.py layer): its marks in data.json (spans v73 and d58) are read back and must be
# those of its items; the text holds none of them
OLD_TITLE = 'reading of 1730'
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
_vp = os.path.join(OUT, 'layers', 'changes-1730.json')
if os.path.exists(_vp):
    _vi = load(_vp)['items']
    for _it in _vi:
        assert X.var_at.get(_it['id'], []) == _it.get('at', []), _it['id']
        assert X.older.get(_it['id'], []) == _it.get('otherReadings', []), _it['id']
    assert set(X.var_at) | set(X.older) <= {_it['id'] for _it in _vi}
    print('variants layer: %d items, their marks in data.json as the items give them' % len(_vi))
else: assert not X.var_at and not X.older
write_text(ED, titles, X.units)

# ---------- divergences ----------
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where a source answers the question of a section and Thomasius answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
provenance(ED, 'texts/thomasius-institutiones-1688/THO88.json via tools/transcription/tho88_data.py', [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Thomasius', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Thomasius, Institutiones jurisprudentiae divinae 1688'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)

# ---------- the manifest's layers ----------
p = os.path.join(OUT, 'edition.json'); MAN = load(p); lay = MAN.get('layers', [])
for l in lay:
    if l['id'] == 'divergences':
        l['tooltip'] = ("Places where Thomasius answers a question of Pufendorf's De officio or De jure naturae, or of Grotius's De iure belli "
                        "ac pacis, differently. Shown as notes under the section.")
lay = [l for l in lay if l['id'] != 'changes-1730']
if os.path.exists(_vp):
    lay.append({'id': 'changes-1730', 'file': 'layers/changes-1730.json', 'kind': 'variants', 'label': '1730 edition', 'default': False,
                'tooltip': ('The seventh edition (Halle 1730) against this text: its changes of wording, read on the page images, each dated '
                            'by the second edition (Halle 1694) where it can be. Red: 1688 words that 1730 drops or changes. Underlined: the '
                            '1730 words. The notes, summaries and Quaestio that the later editions add are not in the layer.'),
                'tag': '1730', 'otherTag': '1730', 'baseTag': '1688', 'otherLinkLabel': '1730 page', 'otherTitle': OLD_TITLE, 'otherLater': True})
MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['kind'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'para', sum(len(u.get('para', [])) for u in X.units))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
