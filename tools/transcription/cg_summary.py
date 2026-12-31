# cg_summary.py: the counts of the citation graph and the works it cites that the collection lacks, from the extraction
# (work/cite_graph/<edition>.json, cg_extract.py). Writes work/cite_graph/summary.json; prints the counts by edition and the
# 40 missing works cited most.
#  - By edition: references, mentions, references outside the lexicon, and the references by target status (resolved: the place is
#    a unit of an edition or a locus of a source text; unresolved: the work is in the collection, the place not found; missing).
#  - Missing works: references (with a place) and mentions (a name with no place) of works not in the collection, by author and
#    work (the lexicon's keys; a head outside the lexicon by its name), with the citing editions and the decades of the citing
#    editions (catalogue `first`, else `date`). Groups: the Bible, Roman law, Church Fathers, scholastics, classical authors,
#    jurists, modern authors, journals. A work a builder of wave 1 is adding (Filmer, Locke, Sidney, Tyrrell, Hobbes) is marked.
#  - The Défense (vattel-defense-1741) is not an edition of the catalogue: it is counted apart, for the measure only.
import os, sys, json, glob, re, collections, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import cg_lex as LX
OUT = os.path.join(WORK, 'cite_graph')
GROUP = {'classical': 'classical authors', 'patristic': 'Church Fathers', 'scholastic': 'scholastics', 'law': 'jurists and law', 'modern': 'modern authors', 'journal': 'journals'}
WAVE1 = {'hobbes': 'Hobbes (wave 1)', 'filmer': 'Filmer (wave 1)', 'sidney': 'Sidney (wave 1)', 'tyrrell': 'Tyrrell (wave 1)', 'locke.tt': 'Locke (wave 1)'}

def main():
    cat = json.loads(subprocess.run(['git', 'show', 'HEAD:catalogue.json'], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    eds = {e['id']: e for e in cat['editions']}
    HEAD_EDS.update(eds)
    texts = {t['id'] for t in cat['texts']}
    by_ed, miss, miss_m, unres, res = {}, {}, {}, collections.Counter(), collections.Counter()
    defense = None
    for ed in sorted(eds) + ['vattel-defense-1741']:
        p = os.path.join(OUT, ed + '.json')
        if not os.path.exists(p): continue
        d = json.load(open(p))
        C = d['citations']
        refs = [c for c in C if c['kind'] == 'reference']
        st = collections.Counter(c['target']['status'] for c in refs)
        row = {'date': d.get('date'), 'references': len(refs), 'mentions': sum(c['kind'] == 'mention' for c in C),
               'outside the lexicon': sum(not c['lexicon'] for c in refs), 'resolved': st['resolved'], 'in the collection, unresolved': st['unresolved'],
               'missing': st['missing'], 'own work left out': d['counts']['left out'].get('own work', 0)}
        if ed == 'vattel-defense-1741': defense = row; continue
        by_ed[ed] = row
        dec = '%s0s' % str(d.get('date') or '')[:3]
        for c in C:
            T = c.get('target') or {}
            if c['kind'] == 'reference' and T.get('status') == 'resolved': res[T['id']] += 1; continue
            if c['kind'] == 'reference' and T.get('status') == 'unresolved': unres[T['id']] += 1; continue
            if c['kind'] == 'reference' and T.get('status') != 'missing': continue
            if c['kind'] == 'mention' and in_collection(c): continue   # a name of a work, or of an author, the collection has
            key, author, work, group = entry(c)
            if c['kind'] == 'mention' and c['authorKey'] in ('corpus',): continue
            D = miss if c['kind'] == 'reference' else miss_m
            e = D.setdefault(key, {'author': author, 'work': work, 'group': group, 'n': 0, 'editions': collections.Counter(), 'decades': collections.Counter()})
            e['n'] += 1; e['editions'][ed] += 1; e['decades'][dec] += 1
    def ranked(D):
        out = []
        for k, e in sorted(D.items(), key=lambda kv: -kv[1]['n']):
            out.append({'key': k, 'author': e['author'], 'work': e['work'], 'group': e['group'], 'n': e['n'], 'editions': len(e['editions']),
                        'by edition': dict(e['editions'].most_common()), 'by decade': dict(sorted(e['decades'].items())),
                        **({'note': WAVE1[k.split('|')[0]] if k.split('|')[0] in WAVE1 else WAVE1[k.split('|')[0] + '.' + k.split('|')[1]]} if k.split('|')[0] in WAVE1 or '.'.join(k.split('|')[:2]) in WAVE1 else {})})
        return out
    def by_author(D):
        A = {}
        for k, e in D.items():
            a = k.split('|')[0]
            x = A.setdefault(a, {'author': e['author'], 'group': e['group'], 'n': 0, 'works': 0, 'editions': collections.Counter()})
            x['n'] += e['n']; x['works'] += 1; x['editions'].update(e['editions'])
        return [{'key': a, 'author': x['author'], 'group': x['group'], 'n': x['n'], 'works': x['works'], 'editions': len(x['editions'])} for a, x in sorted(A.items(), key=lambda kv: -kv[1]['n'])]
    bible = collections.Counter()
    for ed in by_ed:
        for c in json.load(open(os.path.join(OUT, ed + '.json')))['citations']:
            if c['kind'] == 'reference' and c['authorKey'] == 'bible': bible[c.get('work') or '?'] += 1
    groups = collections.Counter()
    for e in miss.values(): groups[e['group']] += e['n']
    decades = collections.defaultdict(collections.Counter)
    for e in miss.values():
        for d, n in e['decades'].items(): decades[d][e['group']] += n
    tot = {k: sum(r[k] for r in by_ed.values()) for k in ('references', 'mentions', 'outside the lexicon', 'resolved', 'in the collection, unresolved', 'missing')}
    S = {'format': 'cg-summary', 'date': '2026-12-30', 'editions': len(by_ed), 'totals': tot, 'by edition': by_ed,
         'resolved by target': dict(res.most_common()), 'unresolved by target': dict(unres.most_common()),
         'missing references by group': dict(groups.most_common()), 'missing references by decade and group': {d: dict(v.most_common()) for d, v in sorted(decades.items())},
         'missing works (references)': ranked(miss), 'Bible by book': dict(bible.most_common()), 'missing authors (references)': by_author(miss),
         'missing works (mentions without a place)': ranked(miss_m)[:300], 'defense (measure only)': defense}
    json.dump(S, open(os.path.join(OUT, 'summary.json'), 'w'), ensure_ascii=False, indent=1)
    print('totals', tot)
    for ed, r in sorted(by_ed.items(), key=lambda kv: -kv[1]['references']):
        print('%-40s %5d refs %5d mentions %4d outside  %4d resolved %4d unresolved %5d missing' % (ed, r['references'], r['mentions'], r['outside the lexicon'], r['resolved'], r['in the collection, unresolved'], r['missing']))
    print(dict(groups.most_common()))
    for i, e in enumerate(ranked(miss)[:40]):
        print('%2d %5d %3d eds  %-30s %-45s %s %s' % (i + 1, e['n'], e['editions'], e['author'][:30], e['work'][:45], e['group'], e.get('note', '')))

def in_collection(c):
    A = LX.BYKEY.get(c['authorKey'], {})
    W = A.get('works', {})
    if c.get('workKey'): return bool(W.get(c['workKey'].split('.', 1)[1], (0, 0, None))[2])
    # an author with an edition in the collection, or with half of the works the lexicon lists
    return bool(W) and (any(w[2] in HEAD_EDS for w in W.values()) or 2 * sum(bool(w[2]) for w in W.values()) >= len(W))
HEAD_EDS = set()
def entry(c):
    a = c['authorKey']
    if a == 'bible': return 'bible|', 'Bible', 'the books of the Bible (by book in "Bible by book")', 'the Bible'
    if a == 'corpus': return 'corpus|' + c.get('work', ''), 'Corpus iuris civilis', c.get('work', ''), 'Roman law'
    if a.startswith('?'): return a, c['author'], c.get('work') or '', 'outside the lexicon'
    A = LX.BYKEY.get(a)
    wk = (c.get('workKey') or '').split('.', 1)[1] if c.get('workKey') else ''
    group = GROUP.get(A['kind'], A['kind']) if A else 'modern authors'
    if a == 'barbeyrac': group = "Barbeyrac's notes"
    return '%s|%s' % (a, wk), c['author'], (A['works'][wk][0] if A and wk in A['works'] else '(no work named)'), group

if __name__ == '__main__':
    main()
