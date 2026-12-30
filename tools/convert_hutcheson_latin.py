# Convert Hutcheson's Latin textbooks into the collection format (docs/FORMAT.md): the Logicae compendium (Glasgow 1778, LOG78),
# the Synopsis metaphysicae (Glasgow 1744, MET44) and the oration De naturali hominum socialitate (Glasgow 1756, SOC56).
# Usage: python tools/convert_hutcheson_latin.py <VOL> <data.json>
# data.json is built from the page transcription by tools/transcription/hutlat_data.py (texts/<edition>/<VOL>.json).
# Reuse tables and divergences come from passes (editions/<edition>/passes/).
import collections, html, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

VOL, DATA = sys.argv[1], sys.argv[2]
ED = {'LOG78': 'hutcheson-logicae-compendium-1778', 'MET44': 'hutcheson-synopsis-metaphysicae-1744',
      'SOC56': 'hutcheson-de-socialitate-1756'}[VOL]
MENU = {'LOG78': 'Hutcheson, Logicae compendium 1778', 'MET44': 'Hutcheson, Synopsis metaphysicae 1744',
        'SOC56': 'Hutcheson, De naturali hominum socialitate 1756'}[VOL]
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('INST', 'hutcheson-institutio-1745', 'Francis Hutcheson', 'Philosophiae moralis institutio compendiaria', 'Glasguae [Glasgow]: Robert Foulis, 1745', '1745', 'la',
     'The hutcheson-institutio-1745 edition of this collection.'),
    ('SYS55', 'hutcheson-system-1755', 'Francis Hutcheson', 'A System of Moral Philosophy', 'Glasgow: R. and A. Foulis; London: A. Millar and T. Longman, 1755', '1755', 'en',
     'The hutcheson-system-1755 edition of this collection.'),
    ('OFF73', 'pufendorf-de-officio-1673', 'Samuel Pufendorf', 'De officio hominis et civis juxta legem naturalem libri duo', 'Londini Scanorum [Lund]: Adam Junghans, 1673', '1673', 'la',
     'The pufendorf-de-officio-1673 edition of this collection.'),
    ('CUM72', 'cumberland-de-legibus-1672', 'Richard Cumberland', 'De legibus naturae disquisitio philosophica', 'Londini [London]: E. Flesher, 1672', '1672', 'la',
     'The cumberland-de-legibus-1672 edition of this collection.'),
    ('CAR24', 'carmichael-supplementa-1724', 'Gershom Carmichael', 'S. Puffendorfii De officio hominis et civis ... supplementis et observationibus ... auxit', 'Edinburgi [Edinburgh]: J. Mosman, 1724', '1724', 'la',
     'The carmichael-supplementa-1724 edition of this collection.'),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if t[0] != 'CIC'}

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

# MET44: the changes of 1744 against the first edition (Glasgow 1742), a variants layer written with its marks in data.json by
# tools/transcription/met_1742.py layer; the marks read back here must be the layer's
OLD_TITLE = 'reading of 1742' if VOL == 'MET44' else None
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
_vp = os.path.join(OUT, 'layers', 'changes-1742.json')
if VOL == 'MET44' and os.path.exists(_vp):
    _vi = load(_vp)['items']
    for _it in _vi:
        assert X.var_at.get(_it['id'], []) == _it.get('at', []), _it['id']
        assert X.older.get(_it['id'], []) == _it.get('otherReadings', []), _it['id']
    assert set(X.var_at) | set(X.older) <= {_it['id'] for _it in _vi}
    print('variants layer: %d items, %d marked, %d readings of 1742' % (len(_vi), len(X.var_at), len(X.older)))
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
          'description': "Places where a source answers the question of a unit and Hutcheson answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
# the `dating` header of a table whose source is dated after the edition (tools/source_dating.py), as tools/link_editions.py sets it
import json, source_dating
for c in cat_reuse:
    path = os.path.join(ROOT, c['path']); tb = load(path)
    if source_dating.apply(tb):
        tb = {k: v for k, v in tb.items() if k != 'rows'} | {'rows': tb['rows']}
        with open(path, 'w', encoding='utf-8') as f: json.dump(tb, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
provenance(ED, 'texts/%s/%s.json` via `tools/transcription/hutlat_data.py' % (ED, VOL), [('data.json', DATA)], script='convert_hutcheson_latin')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Hutcheson', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': MENU}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
if VOL == 'MET44':
    p = os.path.join(OUT, 'edition.json'); MAN = load(p)
    lay = [l for l in MAN.get('layers', [])]
    if os.path.exists(_vp) and not any(l['id'] == 'changes-1742' for l in lay):
        lay.append({'id': 'changes-1742', 'file': 'layers/changes-1742.json', 'kind': 'variants', 'label': '1742 edition', 'default': False,
                    'tooltip': 'The changes of the second edition (Glasgow 1744) against the first (Glasgow 1742). Green: words 1744 added or changed. Struck through: the words of 1742 that 1744 changed or dropped.',
                    'tag': '1744', 'otherTag': '1742', 'otherLinkLabel': '1742 page', 'otherTitle': OLD_TITLE})
    MAN['layers'] = lay
    with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'margins', sum(1 for u in X.units if u.get('margin')), 'notes', sum(len(u.get('notes', [])) for u in X.units))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
