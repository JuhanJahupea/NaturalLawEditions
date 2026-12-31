# Convert Vattel's early essays into the collection format (docs/FORMAT.md): the Essai sur le fondement du droit naturel and
# the Dissertation (Le loisir philosophique, 1747), and the Dialogue entre le Prince de ******* & son Confident (Amusemens,
# 1765). Usage: python tools/convert_vattel_essai_1747.py <data.json>
# data.json is built from the page transcriptions by tools/transcription/essai_data.py (texts/vattel-loisir-1747/LOI47.json,
# texts/vattel-amusemens-1765/AMU65.json).
# The edition has no working-edition reuse rows: every table comes from a pass (editions/vattel-essai-1747/passes/).
import collections, glob, os, sys
from nle import ROOT, Split, apply_row_edits, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
import source_dating

DATA = sys.argv[1]
ED = 'vattel-essai-1747'
MAN = load(os.path.join(ROOT, 'editions', ED, 'edition.json'))
D = load(DATA)
TEXTS = [
    ('PPU1', 'wolff-philosophia-practica-1738', 'Christian Wolff', 'Philosophia practica universalis, methodo scientifica pertractata, pars prior', 'Frankfurt and Leipzig, 1738', '1738', 'la',
     'Vision transcription of the MDZ scans of the Halle 1744 issue, which keeps the setting of 1738 (texts/wolff-philosophia-practica-1738/). Working French by machine.'),
    ('PUF34', 'pufendorf-barbeyrac-1734', 'Samuel Pufendorf', 'Le droit de la nature et des gens, trad. Jean Barbeyrac', 'Amsterdam, 1734. 2 vols', '1734', 'fr',
     "Vision transcription (texts/pufendorf-barbeyrac-1734/). Barbeyrac's notes are credited to Barbeyrac (family Bb)."),
    ('DEV56', 'pufendorf-devoirs-barbeyrac-1756', 'Samuel Pufendorf', "Les devoirs de l'homme et du citoyen, trad. Jean Barbeyrac", 'Amsterdam and Leipzig: Arkstée et Merkus, 1756. 2 vols', '1756', 'fr',
     "Vision transcription (texts/pufendorf-devoirs-barbeyrac-1756/). Stands in for the 4th edition, Amsterdam: de Coup, 1718, which Vattel cites. T. II holds Leibniz's Jugement d'un anonyme (family Lz) with Barbeyrac's Réflexions (family Bb)."),
    ('GRO24', 'grotius-barbeyrac-1724', 'Hugo Grotius', 'Le droit de la guerre et de la paix, trad. Jean Barbeyrac', 'Amsterdam, 1724. 2 vols', '1724', 'fr',
     "Vision transcription (texts/grotius-barbeyrac-1724/). Barbeyrac's notes are credited to Barbeyrac (family Bb)."),
    ('BUR47', 'burlamaqui-1747', 'Jean-Jacques Burlamaqui', 'Principes du droit naturel', 'Genève, 1747', '1747', 'fr',
     'The burlamaqui-1747 edition of this collection.'),
    ('TN1', 'wolff-theologia-naturalis-1739', 'Christian Wolff', 'Theologia naturalis, methodo scientifica pertractata, pars prior', 'Frankfurt and Leipzig: Renger, 1739', '1739', 'la',
     'Vision transcription of the MDZ scans, §§ 948-1006 (texts/wolff-theologia-naturalis-1739/). Working French by machine.'),
    ('LOG40', 'wolff-discursus-praeliminaris-1740', 'Christian Wolff', 'Discursus praeliminaris de philosophia in genere', 'In Philosophia rationalis sive Logica, Frankfurt and Leipzig: Renger, 1740', '1740', 'la',
     'Vision transcription of the MDZ scans (texts/wolff-discursus-praeliminaris-1740/). Working French by machine.'),
    ('VAT73', 'vattel-1773', 'Emer de Vattel', 'Le droit des gens', 'Neuchâtel, 1773', '1773', 'fr', 'The vattel-1773 edition of this collection.'),
]
EXTRA = {'burlamaqui-1747': {'toLayer': "The burlamaqui-1747 edition's transcription (editions/burlamaqui-1747/text.json)."},
         'vattel-1773': {'toLayer': "The vattel-1773 edition's transcription (editions/vattel-1773/text.json)."}}

# the sections of provenance/README.md below the table of inputs (nle.provenance writes the file anew)
PROVENANCE_NOTE = """## Second reading of the translation flags (2026-12-24)

- A second Claude Opus reader read each flag again: 326 flags read, 271 kept, 33 revised, 22 dropped (`tools/transcription/flags_second.py`, `tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/vattel-essai-1747/summary.json`, which git does not track).
- The second reading stands in `layers/english.json` only. `tools/transcription/en_align_essai.py` rebuilds the layer and its description: it writes the layer with no flags and no description. A rebuild would undo the second reading.

## The 1863 reprint (2026-12-30)

- `layers/changes-1863.json`: the differences of Pradier-Fodéré's reprint (Paris: Guillaumin, 1863, t. I, pp. 1–46) from the 1747 text. Liberty Fund's English translates the 1863 text.
- Built by `tools/transcription/essai_1863.py` (streams, collate, judge, batches, write) from the djvu OCR of three archive.org scans (ledroitdesgenso01fodgoog, bub_gb_hz4YI9IV6_QC, bub_gb_2iie98wAuX0C). The places the OCRs leave in doubt were read on crops by Claude Sonnet and a sample by Claude Opus (prompts `tools/transcription/READ_PROMPT_E63.md`, `tools/transcription/PAGES_PROMPT_E63.md`). The downloads, crops and readings are in `work/essai1863/`, which git does not track.
- `tools/transcription/essai_data.py` writes the marks of the layer into data.json (`essai_1863.mark`); this converter reads them back and checks them against the layer. See `PLAN.md`."""

def unit_head(s):
    rec = {'id': s['id'], 'div': s['id'].split('.')[0], 'chap': 0, 'n': s['para'], 'kind': 'heading' if s['para'] == 0 else s.get('kind', 'section')}
    if s['margin']: rec['margin'] = s['margin']
    rec['pages'] = [dict({'scan': p['scan'], 'printed': p['printed']}, **({'vol': p['vol']} if p.get('vol') else {})) for p in s['pages']]
    return rec

SECS = D['sections']; ROWS = D['rows']; assert not ROWS
# the variants layer of the 1863 reprint (tools/transcription/essai_1863.py write): essai_data.py writes its marks into data.json (spans
# v73 and d58); they are read back here and must be those of its items; the text holds none of them
OLD_TITLE = '1863 reading'
X = Split(SECS, unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
_vp = os.path.join(ROOT, 'editions', ED, 'layers', 'changes-1863.json')
if os.path.exists(_vp):
    _vi = load(_vp)['items']
    for _it in _vi:
        assert X.var_at.get(_it['id'], []) == _it.get('at', []), _it['id']
        assert X.older.get(_it['id'], []) == _it.get('otherReadings', []), _it['id']
    assert set(X.var_at) | set(X.older) <= {_it['id'] for _it in _vi}
    assert any(l['id'] == 'changes-1863' and l['file'] == 'layers/changes-1863.json' for l in MAN['layers'])
    print('variants layer: %d items, their marks in data.json as the items give them' % len(_vi))
else: assert not X.var_at and not X.older
write_text(ED, D['titles'], X.units)

# ---------- divergences: from passes (editions/<ed>/passes/divergences-<text id>.json) ----------
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where a source answers the question of a section and Vattel answers it differently: he could have used the source "
                         "(and sometimes used part of it) and made a different or opposite point. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "family: the source family whose colour the note takes; author: the author of a part of the source volume (Leibniz, Barbeyrac). "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(ROOT, 'editions', ED, 'layers', 'divergences.json'))
# ---------- reuse tables ----------
# tools/link_editions.py adds fields to these tables after the converters run: toUnits, toUnit and toScore on a table whose source is
# an edition of the collection; repeatsNote and repeats on a table whose source repeats or translates an edition; and "repeats" on
# the catalogue entry of such a table. tools/source_dating.py adds the dating header. write_tables and update_catalogue write the
# tables and entries anew, so the converter carries these fields forward from the files as they stood (a row keeps its fields only
# where its other fields are unchanged), and applies source_dating as convert_millar_view.py does. link_editions.py is not run here.
KEEP_HEAD = ('toUnits', 'repeatsNote', 'dating'); KEEP_ROW = ('toUnit', 'toScore', 'repeats'); KEEP_CAT = ('repeats',)
OLD_TABLES = {os.path.basename(f): load(f) for f in glob.glob(os.path.join(ROOT, 'reuse', ED + '__*.json'))}
OLD_CAT = {c['path']: c for c in load(os.path.join(ROOT, 'catalogue.json'))['reuse'] if c['from'] == ED}
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription')); import cg_tables
TX, EXTRA = cg_tables.texts(ED, TX, EXTRA)   # the texts that only the citation rows name (passes/additions.json, step CG)
cat_reuse, replaced = write_tables(ED, {}, TX, {}, cg_tables.DESCRIPTION, EXTRA)   # the description of a table with no pass: the citation rows
assert replaced == 0
kept = collections.Counter()
for c in cat_reuse:
    f = os.path.join(ROOT, c['path']); T = load(f); old = OLD_TABLES.get(os.path.basename(f), {})
    for k in KEEP_HEAD:
        if k in old and k not in T: T[k] = old[k]
    orow = {r['id']: r for r in old.get('rows', [])}
    for r in T['rows']:
        o = orow.get(r['id'])
        if not o or {k: v for k, v in o.items() if k not in KEEP_ROW} != r: continue
        for k in KEEP_ROW:
            if k in o: r[k] = o[k]; kept[k] += 1
    source_dating.apply(T)
    # the keys in the order the file had them, so that an unchanged table is written byte for byte as it stood
    like = lambda d, o: {**{k: d[k] for k in o if k in d}, **{k: v for k, v in d.items() if k not in o}}
    T = like(T, old); T['rows'] = [like(r, orow.get(r['id'], {})) for r in T['rows']]
    dump(T, f)
    for k in KEEP_CAT:
        if k in OLD_CAT.get(c['path'], {}): c[k] = OLD_CAT[c['path']][k]
provenance(ED, 'texts/vattel-loisir-1747/LOI47.json and texts/vattel-amusemens-1765/AMU65.json via tools/transcription/essai_data.py',
           [('data.json', DATA)], note=PROVENANCE_NOTE)
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Vattel', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Vattel, early essays'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('kept from the tables as they stood', dict(kept))
print('units', len(X.units), dict(collections.Counter(u['kind'] for u in X.units)), 'notes', sum(len(u.get('notes', [])) for u in X.units),
      'pb', sum(len(u.get('pb', [])) for u in X.units), 'tables', [(c['to'], c['rows']) for c in cat_reuse], 'divergences', len(div))
