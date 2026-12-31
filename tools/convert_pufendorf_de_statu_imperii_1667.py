# Convert Pufendorf's De statu imperii Germanici ("Veronae, apud Franciscum Giulium" 1667) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_pufendorf_de_statu_imperii_1667.py <data.json>
# data.json is built from the page transcription by tools/transcription/psi_data.py (texts/pufendorf-de-statu-imperii-1667/).
# The English layer is written by tools/transcription/psi_en_align.py, after this script. Reuse tables come from passes
# (editions/pufendorf-de-statu-imperii-1667/passes/), written by tools/transcription/psi_reuse.py.
import collections, html, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'pufendorf-de-statu-imperii-1667'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse passes
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if t[0] not in ('CIC', 'SEN')}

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

TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription')); import cg_tables
TX, EXTRA = cg_tables.texts(ED, TX, EXTRA)   # the texts that only the citation rows name (passes/additions.json, step CG)
cat_reuse, replaced = write_tables(ED, {}, TX, {}, cg_tables.DESCRIPTION, EXTRA)   # the description of a table with no pass: the citation rows
provenance(ED, 'texts/pufendorf-de-statu-imperii-1667/PSI67.json via tools/transcription/psi_data.py', [('data.json', DATA)],
           note="`english_bohun.json`: Bohun's English (The Present State of Germany, 1696) from the Online Library of Liberty XML, "
                "written by `tools/transcription/psi_english.py`; the input of `tools/transcription/psi_en_align.py` (`layers/english.json`). "
                "`PLAN.md`: the choice of base and witnesses.")
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Pufendorf', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Pufendorf, De statu imperii 1667'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'paras', sum(len(u.get('para', [])) for u in X.units))
print('tables', [(c['to'], c['rows']) for c in cat_reuse])
