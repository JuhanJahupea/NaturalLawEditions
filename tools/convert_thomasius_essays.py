# Convert six essays of Christian Thomasius into the collection format (docs/FORMAT.md): the Vorrede to the German Grotius
# (Leipzig 1707, HNR07), the Abhandlung vom Recht Evangelischer Fürsten in Mittel-Dingen (Halle 1705, MIT05), the III. Handel
# on church attendance (Gemischte Händel III, Halle 1725, KIR25), the I. Handel on a Christian prince in religious matters
# (Gemischte Händel II, Halle 1724, REL24), An haeresis sit crimen? (Halle 1697, HAE97) and De crimine magiae (Halle 1701, MAG01).
# Usage: python tools/convert_thomasius_essays.py <VOL> <data.json>
# data.json is built from the page transcription by tools/transcription/thoess_data.py (texts/<edition>/<VOL>.json).
# Reuse tables and divergences come from passes (editions/<edition>/passes/).
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
import source_dating

VOL, DATA = sys.argv[1], sys.argv[2]
ED = {'HNR07': 'thomasius-historie-naturrecht-1707', 'MIT05': 'thomasius-mitteldingen-1705', 'KIR25': 'thomasius-kirchengehen-1725',
      'REL24': 'thomasius-religionssachen-1724', 'HAE97': 'thomasius-an-haeresis-1697', 'MAG01': 'thomasius-de-crimine-magiae-1701'}[VOL]
MENU = {'HNR07': 'Thomasius, Historie des Rechts der Natur 1707', 'MIT05': 'Thomasius, Recht in Mittel-Dingen 1705',
        'KIR25': 'Thomasius, Kirchen-Gehen 1725', 'REL24': 'Thomasius, Religions-Sachen 1724',
        'HAE97': 'Thomasius, An haeresis sit crimen 1697', 'MAG01': 'Thomasius, De crimine magiae 1701'}[VOL]
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('HAB87', 'pufendorf-de-habitu-1687', 'Samuel Pufendorf', 'De habitu religionis christianae ad vitam civilem', 'Bremae [Bremen]: sumptibus Anthonii Guntheri Schwerdfegeri, 1687', '1687', 'la',
     'The pufendorf-de-habitu-1687 edition of this collection.'),
    ('THO88', 'thomasius-institutiones-1688', 'Christian Thomasius', 'Institutiones jurisprudentiae divinae', 'Francofurti & Lipsiae [Frankfurt and Leipzig]: sumptib. Mauritii Georgii Weidmanni, 1688', '1688', 'la',
     'The thomasius-institutiones-1688 edition of this collection.'),
    ('JBP46', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De jure belli ac pacis libri tres', 'Amstelaedami [Amsterdam]: Ioannes Blaeu, 1646', '1646', 'la',
     'The grotius-de-jure-belli-1646 edition of this collection.'),
    ('OFF73', 'pufendorf-de-officio-1673', 'Samuel Pufendorf', 'De officio hominis et civis juxta legem naturalem libri duo', 'Londini Scanorum [Lund]: Adam Junghans, 1673', '1673', 'la',
     'The pufendorf-de-officio-1673 edition of this collection.'),
    ('MIT05', 'thomasius-mitteldingen-1705', 'Christian Thomasius', 'Abhandlung vom Recht Evangelischer Fürsten in Mittel-Dingen oder Kirchen-Ceremonien', 'Halle, 1705', '1705', 'de',
     'The thomasius-mitteldingen-1705 edition of this collection.'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS}

titles = dict(D['titles'])

def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    if s.get('margin'): rec['margin'] = s['margin']
    return rec

X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'])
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
          'description': "Places where a source answers the question of a unit and Thomasius answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription')); import cg_tables
TX, EXTRA = cg_tables.texts(ED, TX, EXTRA)   # the texts that only the citation rows name (passes/additions.json, step CG)
cat_reuse, replaced = write_tables(ED, {}, TX, {}, cg_tables.DESCRIPTION, EXTRA)   # the description of a table with no pass: the citation rows
for c in cat_reuse:   # the `dating` header of a table whose source is dated after the edition (tools/source_dating.py)
    path = os.path.join(ROOT, c['path']); tb = load(path)
    if source_dating.apply(tb):
        tb = {k: v for k, v in tb.items() if k != 'rows'} | {'rows': tb['rows']}
        with open(path, 'w', encoding='utf-8') as f: json.dump(tb, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
provenance(ED, 'texts/%s/%s.json` via `tools/transcription/thoess_data.py' % (ED, VOL), [('data.json', DATA)], script='convert_thomasius_essays')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Thomasius', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': MENU}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'margins', sum(1 for u in X.units if u.get('margin')), 'notes', sum(len(u.get('notes', [])) for u in X.units))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
