# Convert Turnbull's Principles of Moral and Christian Philosophy (London 1740, 2 vols.) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_turnbull.py <data.json>
# data.json is built from Broadie's text in the Liberty Fund XML by tools/transcription/tur_data.py; edition.json by
# tools/transcription/tur_edition.py. Reuse tables and divergences come from passes (editions/<id>/passes/).
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'turnbull-principles-1740'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer)
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('SEN', 'seneca-latin', 'Lucius Annaeus Seneca', 'Tragedies, dialogues, De beneficiis, De clementia, Epistulae, Naturales quaestiones', 'Perseus Digital Library; The Latin Library', '1st c. AD', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); the Dialogi and Naturales quaestiones from The Latin Library (tools/transcription/latin_sources.py).'),
    ('HUT26', 'hutcheson-inquiry-1726', 'Francis Hutcheson', 'An Inquiry into the Original of our Ideas of Beauty and Virtue', '1726. 2nd ed.', '1726', 'en',
     'The hutcheson-inquiry-1726 edition of this collection.'),
    ('HUT28', 'hutcheson-passions-1728', 'Francis Hutcheson', 'An Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense', 'London 1728', '1728', 'en',
     'The hutcheson-passions-1728 edition of this collection.'),
    # Turnbull's own earlier books (1.1, TRIAGE J31): passes of tools/transcription/tur_turnbull_rows.py
    ('MIR39', 'turnbull-miracles-1739', 'George Turnbull', 'A Philosophical Enquiry concerning the Connexion betwixt the Doctrines and Miracles of Jesus Christ',
     'London 1739, 3rd ed.', '1739', 'en', 'The turnbull-miracles-1739 edition of this collection.', {'first': '1731'}),
    ('PAI40', 'turnbull-ancient-painting-1740', 'George Turnbull', 'A Treatise on Ancient Painting', 'London 1740', '1740', 'en',
     'The turnbull-ancient-painting-1740 edition of this collection.'),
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

X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'])
write_text(ED, titles, X.units)

# ---------- divergences ----------
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
fdiv = os.path.join(OUT, 'layers', 'divergences.json')
if div:   # 1.2 (TRIAGE J33): the divergences from Hutcheson's Inquiry and Essay (tools/transcription/tur_div.py)
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where Hutcheson answers the question of a paragraph and Turnbull answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, fdiv)
elif os.path.exists(fdiv): os.remove(fdiv)

# ---------- reuse tables, provenance, catalogue ----------
TX = [dict({'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]}, **(t[8] if len(t) > 8 else {}))
      for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
import source_dating   # the dating header of this edition's own tables (tools/link_editions.py is not run: docs/OPEN_PROBLEMS.md)
for c in cat_reuse:
    f = os.path.join(ROOT, c['path']); T = load(f)
    if source_dating.apply(T): dump(T, f)
provenance(ED, 'work/turnbull/oll/Turnbull_0968-01.xml and Turnbull_0968-02.xml (OLL titles 1342, 1822) via tools/transcription/tur_data.py', [('data.json', DATA)], script='convert_turnbull')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Turnbull', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'Turnbull, Principles of Moral and Christian Philosophy 1740'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
MAN['reuse'] = {'baseTag': 'Turnbull', 'sourceLabel': 'source', 'families': [
    {'key': 'H', 'label': 'Hutcheson', 'color': '#7a5c1e', 'dark': '#d9b871', 'sourceLabel': 'source (Hutcheson)'},
    {'key': 'C', 'label': 'Cicero', 'color': '#8a3b2e', 'dark': '#e39a8c'}, {'key': 'S', 'label': 'Seneca', 'color': '#2f6b4f', 'dark': '#7cc4a0'},
    {'key': 'T', 'label': 'Turnbull', 'color': '#5b4a8a', 'dark': '#b9a8e8', 'sourceLabel': 'source (Turnbull)'}]}
lay = [l for l in MAN.get('layers', []) if l['id'] != 'divergences']
if div:
    lay.append({'id': 'divergences', 'file': 'layers/divergences.json', 'kind': 'comments', 'label': 'Divergences', 'default': True,
                'tooltip': "Places where Turnbull answers a question of Hutcheson's Inquiry or Essay on the Passions differently. Shown as notes under the paragraph.",
                'chip': '≠', 'chipTitle': 'Turnbull answers this differently from Hutcheson', 'sourceTag': 'Hutcheson', 'baseTag': 'Turnbull', 'family': 'H'})
MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
