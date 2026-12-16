# prep.py: data for the reuse-methods experiment (docs/... report: reports/reuse-methods-vattel.md).
# Query: Vattel, Le droit des gens (edition vattel-1773), Livre II ch. XII-XVII (171 §§, treaties and their interpretation).
# Sources, whole: Barbeyrac's Pufendorf (PUF34) and Grotius (GRO24) by section, with Barbeyrac's notes as separate segments
# (work/pdp_reuse/segments.json); Burlamaqui, Principes du droit politique 1751 (PDP51) and Principes du droit naturel 1747
# (BUR47) by §; Wolff, Jus gentium 1749 (JG49, Latin) by §.
# Reference: the rows of the project's reuse tables reuse/vattel-1773__<source>.json for these §§ (LLM readers on retrieved
# candidates, an Opus full pass, recall checks).
# Writes work/rm/query.json, work/rm/sources.json ({key: {src, lang, text}}), work/rm/gold.json (rows keyed to source keys).
# prep.py rest (with RM_DIR=work/rm2): the query is every other section of the book (the screen of the rest, change 1-2).
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'transcription'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from common import D as OUT
os.makedirs(OUT, exist_ok=True)
CH = ('XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII')
def units(ed): return json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']
def slice_(u): return u['div'] == 'II' and u['chap'] in CH
REST = len(sys.argv) > 1 and sys.argv[1] == 'rest'
Q = {u['id']: u['text'] for u in units('vattel-1773') if (u['kind'] == 'section' and u['text'].strip() and not slice_(u) if REST else slice_(u))}
SRC = {}
for k, s in json.load(open(os.path.join(WORK, 'pdp_reuse', 'segments.json'))).items():
    if s['src'] in ('PUF34', 'GRO24'): SRC[k] = {'src': s['src'], 'lang': 'fr', 'text': s['text']}
for ed, p, lang in (('burlamaqui-droit-politique-1751', 'PDP51', 'fr'), ('burlamaqui-1747', 'BUR47', 'fr'), ('wolff-jus-gentium-1749', 'JG49', 'la')):
    for u in units(ed):
        if u['kind'] == 'section' and u['text'].strip(): SRC['%s:%s' % (p, u['id'])] = {'src': p, 'lang': lang, 'text': u['text']}
TAB = {'pufendorf-barbeyrac-1734': 'PUF34', 'grotius-barbeyrac-1724': 'GRO24', 'burlamaqui-droit-politique-1751': 'PDP51',
       'burlamaqui-1747': 'BUR47', 'wolff-jus-gentium-1749': 'JG49'}
gold, miss = [], 0
for t, p in TAB.items():
    for r in json.load(open(os.path.join(ROOT, 'reuse', 'vattel-1773__%s.json' % t)))['rows']:
        if r['unit'] not in Q or r['status'] == 'rejected': continue
        key = '%s:%s%s' % (p, r['locus'], '|notes' if r.get('inNote') else '') if p in ('PUF34', 'GRO24') else '%s:%s' % (p, r.get('toUnit', ''))
        if key not in SRC: miss += 1; continue
        gold.append({'v': r['unit'], 's': key, 'src': p, 'at': [a[1:] for a in r['at'] if a[0] == 't'], 'label': r['label'],
                     'status': r['status'], 'conf': r.get('confidence'), 'step': str(r['step']), 'passage': r['passage'], 'source': r.get('source', '')})
json.dump(Q, open(os.path.join(OUT, 'query.json'), 'w'), ensure_ascii=False)
json.dump(SRC, open(os.path.join(OUT, 'sources.json'), 'w'), ensure_ascii=False)
json.dump(gold, open(os.path.join(OUT, 'gold.json'), 'w'), ensure_ascii=False)
import collections
print(len(Q), 'query §§,', sum(len(t) for t in Q.values()), 'chars;', len(SRC), 'source segments', dict(collections.Counter(s['src'] for s in SRC.values())))
print(len(gold), 'reference rows,', miss, 'not keyed;', dict(collections.Counter(g['src'] for g in gold)))
