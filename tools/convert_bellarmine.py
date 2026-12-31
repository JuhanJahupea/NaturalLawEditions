# Convert Bellarmine's De laicis (Paris 1620; LAI20) or his Tractatus de potestate summi pontificis (Rome 1610; POT10) into the
# collection format (docs/FORMAT.md).
# Usage: python tools/convert_bellarmine.py <VOL> <data.json>
# data.json is built from the page transcription by tools/transcription/bel_data.py (texts/<id>/<VOL>.json); edition.json by
# tools/transcription/bel_edition.py. The English layer is written by tools/transcription/en_align_bel.py, after this script.
# Reuse tables and divergences come from passes (editions/<id>/passes/). The changes layers (layers/changes-1588.json,
# layers/changes-1870.json) are written by tools/transcription/bel_changes.py layer --write, with their marks in data.json; this
# script reads the marks back and checks them against the layers, and lists the layers in the manifest.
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

# ---------- the changes layers (tools/transcription/bel_changes.py layer --write, which writes their marks into data.json) ----------
# De laicis: Ingolstadt 1588 and Vivès 1870 (t. III); the Tractatus: Vivès 1870 (t. XII). The marks of all items stand under the
# first layer's title; the second layer's spans are then retitled. Here they are set back to the first title for the split.
CH = {'LAI20': [('changes-1588', 'reading of 1588'), ('changes-1870', 'reading of Vivès 1870')],
      'POT10': [('changes-1870', 'reading of Vivès 1870')]}[VOL]   # as bel_changes.LAY
CL = [(lid, t, load(os.path.join(OUT, 'layers', lid + '.json'))) for lid, t in CH if os.path.exists(os.path.join(OUT, 'layers', lid + '.json'))]
SEC = D['sections']
# a data.json just written by bel_data.py has no marks yet: this run writes text.json only, for bel_changes.py to collate, and
# leaves the changes layers out of the manifest; bel_changes.py layer --write and a second run put them back
if CL and not any('class="d58"' in o['html'] for s in SEC for o in [s] + s['notes']):
    print('no changes marks in data.json: changes layers left out (run bel_changes.py layer --write, then this again)'); CL = []
if len(CL) > 1:
    SEC = json.loads(json.dumps(SEC))
    for lid, t, L in CL:
        ids_l = {it['id'] for it in L['items']}
        for s in SEC:
            for o in [s] + s['notes']:
                for m in re.finditer(r'<span class="d58" data-v="([^"]*)" title="%s"' % re.escape(t), o['html']): assert m.group(1) in ids_l, m.group(0)
    for s in SEC:
        for o in [s] + s['notes']:
            for lid, t, L in CL[1:]: o['html'] = o['html'].replace('title="%s"' % t, 'title="%s"' % CL[0][1])
X = Split(SEC, unit_head, MAN['viewer']['pageBreak'], CL[0][1] if CL else None)
write_text(ED, titles, X.units)
inputs = [('data.json', DATA)]
chars = lambda segs: sorted((p, q) for p, a, b in segs for q in range(a, b))
cover = collections.defaultdict(set)   # where two layers mark the same words, the later layer's mark stands (as the viewer shows it)
ids_all = set()
for lid, t, L in reversed(CL):
    inputs.append((lid + '.json', os.path.join(OUT, 'layers', lid + '.json')))
    for it in L['items']:
        ids_all.add(it['id'])
        assert chars(X.var_at.get(it['id'], [])) == [c for c in chars(it.get('at', [])) if c[1] not in cover[(it['unit'], c[0])]], (it['id'], X.var_at.get(it['id']), it.get('at'))
        assert X.older.get(it['id'], []) == it.get('otherReadings', []), (it['id'], X.older.get(it['id']), it.get('otherReadings'))
    for it in L['items']:
        for p_, a, b in it.get('at', []): cover[(it['unit'], p_)].update(range(a, b))
assert set(X.var_at) <= ids_all and set(X.older) <= ids_all and not X.whole, (set(X.var_at) | set(X.older)) - ids_all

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
provenance(ED, 'texts/%s/%s.json via tools/transcription/bel_data.py' % (ED, VOL), inputs, script='convert_bellarmine')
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
MAN['layers'] = [l for l in MAN['layers'] if l['id'] not in ('divergences', 'changes-1588', 'changes-1870')]
BASE = {'LAI20': '1620', 'POT10': '1610'}[VOL]
ENTRY = {
    'changes-1588': {'label': '1588 edition', 'tag': '1620', 'otherTag': '1588', 'otherLinkLabel': '1588 column', 'otherTitle': 'reading of 1588',
                     'tooltip': 'Ingolstadt 1588 (\u201cEditio secunda\u201d), against this text (Paris 1620, which follows Bellarmine\u2019s revision for Venice '
                                '1599): the words changed, added or dropped after 1588, read on the page images. Green: words of 1620 that 1588 '
                                'has otherwise or has not. Struck through: 1588 words that 1620 drops or changes.'},
    'changes-1870': {'label': 'Vivès 1870', 'tag': 'Vivès', 'otherTag': 'Vivès', 'otherLinkLabel': 'Vivès page', 'otherTitle': 'reading of Vivès 1870',
                     'otherLater': True,
                     'tooltip': 'The Opera omnia (Paris: Vivès, 1870), the text the English translation follows, against this text: its other '
                                'words, the words it lacks and the passages it has more, read on the page images. Red: words of this text that '
                                'Vivès lacks or changes. Underlined: the Vivès words.'}}
k0 = sum(1 for l in MAN['layers'] if l.get('kind') == 'translation')   # after the English layer
for k, (lid, t, L) in enumerate(CL):
    e = ENTRY[lid]
    MAN['layers'].insert(k0 + k, {'id': lid, 'file': 'layers/%s.json' % lid, 'kind': 'variants', 'label': e['label'], 'default': False,
                             'tooltip': e['tooltip'], 'tag': e['tag'], 'otherTag': e['otherTag'], 'baseTag': BASE,
                             'otherLinkLabel': e['otherLinkLabel'], 'otherTitle': e['otherTitle'], **({'otherLater': True} if e.get('otherLater') else {})})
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
print('changes layers', [(lid, len(L['items'])) for lid, t, L in CL])
