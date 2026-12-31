# Convert Pufendorf's Einleitung zu der Historie der vornehmsten Reiche und Staaten (Frankfurt am Main 1682) into the collection
# format (docs/FORMAT.md).
# Usage: python tools/convert_pufendorf_einleitung_1682.py <data.json> [--unmarked]
# --unmarked: the first pass of the build, on a data.json that pei_1683.py write has not marked yet (provenance/PLAN.md, step 9).
# data.json is built from the page transcription by tools/transcription/pei_data.py (texts/pufendorf-einleitung-1682/PEI82.json,
# the Deutsches Textarchiv's text of the SLUB Dresden copy, CC BY-SA 4.0, read again against the images). edition.json is written
# by tools/transcription/pei_edition.py (with the entries of both layers), the English layer by tools/transcription/pei_en.py and
# the glosses by tools/transcription/pei_gloss.py merge, after this script. tools/transcription/pei_1683.py write marks the two
# variants layers in data.json before this script (see provenance/PLAN.md for the order). Reuse tables would come from passes
# (editions/pufendorf-einleitung-1682/passes/, tools/transcription/pei_reuse.py); none was kept.
import collections, os, sys
from nle import ROOT, Split, load, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'pufendorf-einleitung-1682'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse passes
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS}

def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'facs') if k in p} for p in s['pages']]
    if s.get('margin'): rec['margin'] = s['margin']
    return rec

# the variants layers (tools/transcription/pei_1683.py write: the changes of 1683 and 1684, and the Errata of 1682 from
# tools/transcription/pei_errata.py): their marks in data.json (spans v73 and d58) are read back and must be those of their items;
# the text holds none of them
OLD_TITLE = 'reading of 1683 and 1684'
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD_TITLE)
_ids = set()
if '--unmarked' in sys.argv:   # the first pass of the build, before pei_1683.py write marks data.json: no marks at all
    assert not X.var_at and not X.older
    print('variants layers: data.json not marked yet (first pass); run pei_1683.py write and this script again')
for _l in ('changes-1683', 'corrections') if '--unmarked' not in sys.argv else ():
    _vp = os.path.join(OUT, 'layers', _l + '.json')
    if not os.path.exists(_vp): continue
    _vi = load(_vp)['items']; _ids |= {_it['id'] for _it in _vi}
    for _it in _vi:
        assert X.var_at.get(_it['id'], []) == _it.get('at', []), _it['id']
        assert X.older.get(_it['id'], []) == _it.get('otherReadings', []), _it['id']
    print('variants layer %s: %d items, their marks in data.json as the items give them' % (_l, len(_vi)))
assert set(X.var_at) | set(X.older) <= _ids
write_text(ED, D['titles'], X.units)

TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
provenance(ED, 'texts/pufendorf-einleitung-1682/PEI82.json via tools/transcription/pei_data.py', [('data.json', DATA)],
           note='The text derives from the transcription of the Deutsches Textarchiv (Berlin-Brandenburgische Akademie der Wissenschaften), '
                '`pufendorf_einleitung_1682`, https://www.deutschestextarchiv.de/pufendorf_einleitung_1682 (DTAID 20463, '
                'urn:nbn:de:kobv:b4-20463-5), a double-keyed transcription of the copy SLUB Dresden, Hist.univ.A.951-1. The TEI header '
                '(2025-02-28) distributes it under the Creative Commons Attribution-ShareAlike 4.0 licence '
                '(https://creativecommons.org/licenses/by-sa/4.0/). The page transcription in `texts/pufendorf-einleitung-1682/` '
                'and this text (`text.json`) are distributed under the same licence.\n\n'
                'Changes to the DTA text: converted to page files by `tools/transcription/pei_dta.py`; read again against the DTA '
                'images of the copy (Claude Sonnet, then Claude Opus on each proposed change), 226 corrections and 137 pages of side '
                'notes applied by `tools/transcription/pei_apply.py`, one correction by hand (scan 32). See '
                '`texts/pufendorf-einleitung-1682/README.md` and `provenance/PLAN.md`.\n\n'
                'The English layer: Jodocus Crull\'s translation (London 1695) in the text of Michael J. Seidler\'s edition '
                '(Liberty Fund, 2013), Online Library of Liberty title 2594, extracted by `tools/transcription/pei_english.py` and '
                'aligned by `tools/transcription/pei_en.py`. Crull\'s text of 1695 is in the public domain; the DTA licence does not '
                'cover the English layer.')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Pufendorf', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Pufendorf, Einleitung 1682'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'margins', sum(1 for u in X.units if u.get('margin')), 'para', sum(len(u.get('para', [])) for u in X.units))
print('tables', [(c['to'], c['rows']) for c in cat_reuse])
