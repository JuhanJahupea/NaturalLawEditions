# Convert Bellarmine's De laicis (Paris 1620; LAI20) or his Tractatus de potestate summi pontificis (Rome 1610; POT10) into the
# collection format (docs/FORMAT.md).
# Usage: python tools/convert_bellarmine.py <VOL> <data.json>
# data.json is built from the page transcription by tools/transcription/bel_data.py (texts/<id>/<VOL>.json); edition.json by
# tools/transcription/bel_edition.py. The English layer is written by tools/transcription/en_align_bel.py, after this script.
# Reuse tables and divergences come from passes (editions/<id>/passes/).
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

VOL, DATA = sys.argv[1], sys.argv[2]
ED = {'LAI20': 'bellarmine-de-laicis-1620', 'POT10': 'bellarmine-de-potestate-1610'}[VOL]
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
from suarez_convert import TEXTS as _ST   # the classical and legal sources and Aquinas, as in the Suárez editions
TEXTS = [t for t in _ST if t[0] in ('STH', 'CIC', 'SEN', 'DIG', 'INST', 'COD')] + [
    ('LAI', 'bellarmine-de-laicis-1620', 'Robert Bellarmine', 'De laicis sive saecularibus', 'Paris: Pierre Billaine, 1620 (Disputationes, tom. II)', '1620', 'la',
     "The bellarmine-de-laicis-1620 edition's transcription (editions/bellarmine-de-laicis-1620/text.json).")]
TEXTS = [t for t in TEXTS if t[1] != ED]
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
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where a source answers the question of a unit and Bellarmine answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
import source_dating   # the dating header of this edition's own tables (tools/link_editions.py is not run: docs/OPEN_PROBLEMS.md)
for c in cat_reuse:
    f = os.path.join(ROOT, c['path']); T = load(f)
    if source_dating.apply(T): dump(T, f)
provenance(ED, 'texts/%s/%s.json via tools/transcription/bel_data.py' % (ED, VOL), [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Bellarmine', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': {'LAI20': 'Bellarmine, De laicis 1620', 'POT10': 'Bellarmine, De potestate 1610'}[VOL]}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
# ---------- the manifest: source families and the divergences layer ----------
FAMS = {'B': ('Bellarmine', '#9b1b4b', '#ec8db0'), 'T': ('Aquinas', '#6a4c93', '#b9a3e0'), 'C': ('Cicero', '#8a3b2e', '#e39a8c'),
        'S': ('Seneca', '#2c4f86', '#8fb0ea'), 'R': ('Roman law', '#7a5c1e', '#d9b872')}
FAM = {'aquinas-summa-latin': 'T', 'cicero-latin': 'C', 'seneca-latin': 'S', 'digest-latin': 'R', 'institutes-latin': 'R', 'codex-latin': 'R',
       'bellarmine-de-laicis-1620': 'B'}
used_f = [k for k in FAMS if k == 'B' or k in {FAM[c['to']] for c in cat_reuse} | {FAM[d['text']] for d in div}]
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
MAN['reuse'] = {'baseTag': 'Bellarmine', 'sourceLabel': 'source',
                'families': [{'key': k, 'label': FAMS[k][0], 'color': FAMS[k][1], 'dark': FAMS[k][2]} for k in used_f]}
MAN['layers'] = [l for l in MAN['layers'] if l['id'] != 'divergences']
if div:
    for d in div: d['family'] = FAM[d['text']]
    dump({**load(os.path.join(OUT, 'layers', 'divergences.json')), 'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))
    srcs = sorted({d['text'] for d in div})
    what = {('aquinas-summa-latin',): ("Aquinas's Summa theologiae", 'Aquinas', 'T'),
            ('aquinas-summa-latin', 'bellarmine-de-laicis-1620'): ("Aquinas's Summa theologiae, or of his own De laicis", 'Aquinas or De laicis', 'B')}[tuple(srcs)]
    MAN['layers'].append({'id': 'divergences', 'file': 'layers/divergences.json', 'kind': 'comments', 'label': 'Divergences', 'default': True,
        'tooltip': 'Places where Bellarmine answers a question of %s differently. Shown as notes under the section.' % what[0],
        'chip': '≠', 'chipTitle': 'Bellarmine answers this differently from %s' % what[1], 'sourceTag': 'source', 'baseTag': 'Bellarmine', 'family': what[2]})
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
