# Convert Pufendorf's Jus feciale divinum sive de consensu et dissensu Protestantium (Lübeck 1695) into the collection format
# (docs/FORMAT.md).
# Usage: python tools/convert_pufendorf_jus_feciale_1695.py <data.json>
# data.json is built from the page transcription by tools/transcription/jfd95_data.py (texts/pufendorf-jus-feciale-1695/).
# Reuse tables and divergences come from passes (editions/pufendorf-jus-feciale-1695/passes/).
# The English layer (layers/english.json): Dorrington's translation (London 1703) as Liberty Fund prints it, from
# provenance/english_dorrington.json (tools/transcription/jfd_english.py), aligned by tools/transcription/jfd_en_align.py. The
# translation flags (tools/transcription/jfd_flags.py) stay with a unit while its English, Latin spans and groups are unchanged.
import collections, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'transcription'))
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
from jfd_en_align import build_layer

DATA = sys.argv[1]
ED = 'pufendorf-jus-feciale-1695'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('HAB87', 'pufendorf-de-habitu-1687', 'Samuel Pufendorf', 'De habitu religionis christianae ad vitam civilem', 'Bremae [Bremen]: sumptibus Anthonii Guntheri Schwerdfegeri, 1687', '1687', 'la',
     'The pufendorf-de-habitu-1687 edition of this collection.'),
    ('OFF73', 'pufendorf-de-officio-1673', 'Samuel Pufendorf', 'De officio hominis et civis juxta legem naturalem libri duo', 'Londini Scanorum [Lund]: Adam Junghans, 1673', '1673', 'la',
     'The pufendorf-de-officio-1673 edition of this collection.'),
    ('ELE72', 'pufendorf-elementorum-1672', 'Samuel Pufendorf', 'Elementorum jurisprudentiae universalis libri II', 'Cantabrigiae [Cambridge]: ex officina Joann. Hayes, 1672', '1672', 'la',
     'The pufendorf-elementorum-1672 edition of this collection.'),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('JBP46', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De iure belli ac pacis libri tres', 'Amstelaedami [Amsterdam]: Ioannes Blaeu, 1646', '1646', 'la',
     'The grotius-de-jure-belli-1646 edition of this collection.'),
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
          'description': "Places where a source answers the question of a unit and Pufendorf answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))

# ---------- English layer ----------
EN_LAYER = os.path.join(OUT, 'layers', 'english.json')
old = load(EN_LAYER)['units'] if os.path.exists(EN_LAYER) else {}
en_stats = collections.Counter()
EN = build_layer(load(os.path.join(OUT, 'text.json')), load(os.path.join(OUT, 'provenance', 'english_dorrington.json')), old, en_stats)
with open(EN_LAYER, 'w', encoding='utf-8') as f: json.dump(EN, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
EN_ENTRY = {'id': 'english', 'file': 'layers/english.json', 'kind': 'translation', 'label': 'English',
            'panelNote': "The Divine Feudal Law, translated by Theophilus Dorrington (London, 1703), the text Liberty Fund prints (ed. Simone "
                         "Zurbuchen, 2002), p. {page} of the 1703 print. Zurbuchen's notes are left out; eight slips of the XML are set right "
                         "on the 1703 print. The 1703 page breaks are placed from an OCR of the ECCO film; pages are counted in order, where "
                         "the print misnumbers pp. 255, 308 and 338-351. The heirs' address to the reader has no English; Dorrington's own "
                         "Advertisement stands in its place and is left out. Sentence alignment by machine.",
            'toggle': False}
MAN['layers'] = [EN_ENTRY] + [l for l in MAN['layers'] if l['id'] != 'english']
with open(os.path.join(OUT, 'edition.json'), 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription')); import cg_tables
TX, EXTRA = cg_tables.texts(ED, TX, EXTRA)   # the texts that only the citation rows name (passes/additions.json, step CG)
cat_reuse, replaced = write_tables(ED, {}, TX, {}, cg_tables.DESCRIPTION, EXTRA)   # the description of a table with no pass: the citation rows
provenance(ED, 'texts/pufendorf-jus-feciale-1695/JFD95.json via tools/transcription/jfd95_data.py', [('data.json', DATA)],
           note="`english_dorrington.json`: Dorrington's English (The Divine Feudal Law, 1703) from the Online Library of Liberty XML, "
                "with the slips set right on the 1703 print and the 1703 page breaks, written by `tools/transcription/jfd_english.py`; "
                "the input of the English layer (`layers/english.json`, `tools/transcription/jfd_en_align.py`). `PLAN.md`: the choice of "
                "base and witnesses.")
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Pufendorf', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Pufendorf, Jus feciale divinum 1695'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'margins', sum(1 for u in X.units if u.get('margin')))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
print('english', dict(en_stats))
