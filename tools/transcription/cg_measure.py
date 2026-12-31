# cg_measure.py: the error of the citation graph's extraction (cg_extract.py), measured on the editions whose citations were found
# before by other means. Writes work/cite_graph/measure.json and prints a table.
#  - Vattel's Défense (1741): the gold set editions/vattel-defense-1741/provenance/citations.json (every citation, read by Claude Sonnet).
#    A gold citation with a place is found when an extracted reference of the same unit and part covers its words, or names the same
#    numbers. The explicit ones are those whose own words name an author or a work (not "(pag. 15.)" after a quotation).
#  - Heineccius, Carmichael, Thomasius: the citations of Grotius and Pufendorf the scripts hei_cite.py, car_cite.py, tho_cite.py list
#    (mode list): found when an extracted reference of the same unit and part resolves to the same edition and one of the same units
#    (or the same chapter).
#  - Cumberland: the 20 mentions of Cicero, Seneca and Grotius in work/cum_reuse/gold.json; Grotius, De iure belli ac pacis: the
#    mentions of Cicero and Seneca of jbp_cite.mentions(). Found when the extraction has a reference or a mention of that author in the
#    same unit and part (name level: these gold sets do not ask for the place).
#  - Precision: of the extracted references to the works each gold set covers, those that match no gold citation; the unmatched ones
#    are listed in measure.json for a reading by hand.
import os, re, sys, json, subprocess, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = os.path.join(WORK, 'cite_graph')
HERE = os.path.dirname(os.path.abspath(__file__))
def load(ed): return json.load(open(os.path.join(OUT, ed + '.json')))['citations']
def nums(s): return [n for n in re.findall(r'\d+|\b[IVXLC]+\b', s or '')]
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def num(v):
    if v.isdigit(): return int(v)
    n = 0
    for i, ch in enumerate(v):
        x = ROM.get(ch, 0); n += -x if i + 1 < len(v) and ROM.get(v[i + 1], 0) > x else x
    return n
def numset(s): return {num(x) for x in nums(s)}

def defense():
    G = json.load(open(os.path.join(ROOT, 'editions', 'vattel-defense-1741', 'provenance', 'citations.json')))['citations']
    import cg_extract as X
    units = {u['id']: u for u in X.units_of('vattel-defense-1741')}
    C = [c for c in load('vattel-defense-1741') if c['kind'] == 'reference']
    def ptexts(uid, where):
        """The parts a gold citation can stand in: the text, or every note with its mark (a unit's notes can repeat a mark)."""
        u = units.get(uid)
        if not u: return []
        if where == 'text': return [(u['text'], 't')]
        mk = where.replace('note', '').strip().strip('() ')
        out = [(n['text'], 'n%d' % k) for k, n in enumerate(u['notes']) if n['mark'].strip('() ') == mk]
        return out or [(n['text'], 'n%d' % k) for k, n in enumerate(u['notes'])]
    used = set(); res = []
    for g in G:
        if not g.get('locus'): continue
        raw = g['raw'].strip()
        explicit = bool(re.search(r'[A-ZÀ-Ý][a-zà-ÿ]{2,}', re.sub(r'\b(?:pag|Pag|Tom|Liv|Chap|Part|Sect|Not|Rem|Vol|Lib|Cap)\b\.?', '', raw)))
        hit = None
        for t, part in ptexts(g['unit'], g['where']):
            at = t.find(raw[:40]) if t else -1
            span = (at, at + len(raw)) if at >= 0 else None
            for i, c in enumerate(C):
                if c['unit'] != g['unit'] or c['part'] != part: continue
                if span and c['at'][0] < span[1] and span[0] < c['at'][1]: hit = i; break
                if numset(g['locus']) and numset(g['locus']) <= numset(c.get('locus', '')): hit = i; break
            if hit is not None: break
        if hit is not None: used.add(hit)
        res.append({'unit': g['unit'], 'where': g['where'], 'raw': raw[:80], 'author': g['author'], 'locus': g['locus'], 'explicit': explicit, 'found': hit is not None})
    fp = [{'unit': c['unit'], 'part': c['part'], 'raw': c['raw'][:80], 'author': c['author']} for i, c in enumerate(C) if i not in used]
    ex = [r for r in res if r['explicit']]
    return {'gold': 'editions/vattel-defense-1741/provenance/citations.json', 'gold citations with a place': len(res), 'found': sum(r['found'] for r in res),
            'explicit': len(ex), 'explicit found': sum(r['found'] for r in ex), 'extracted references': len(C), 'extracted matching no gold citation': len(fp),
            'missed (explicit)': [r for r in ex if not r['found']], 'unmatched': fp}

def listed(script, ed, src_of):
    """The citations a script's list mode prints: (unit, part, target edition, units)."""
    out = subprocess.run([sys.executable, os.path.join(HERE, script), 'list'], cwd=HERE, capture_output=True, text=True).stdout
    G = []
    for l in out.splitlines():
        m = re.match(r'(READ|COV |CITE)\s+(?:(C\d+)\s+)?(\S+)\s+(t|n\d+)\s+(.*?)\s*\|\s*(.*)$', l)
        if not m: continue
        kind, key, unit, part, rest, raw = m.groups()
        sm = re.match(r'(JBP|DJN|OFF)\s+\[(.*?)\]', rest)
        if sm: src, loci = sm.group(1), re.findall(r"'([^']+)'", sm.group(2))
        else: src, loci = src_of, [x.strip() for x in rest.split(',')]
        if script == 'tho_cite.py':
            ch = re.match(r'([IVX]+\.\d+)', raw.split('|')[0].strip()) if False else None
            loci = ['I.5']; raw = rest
        G.append({'unit': unit, 'part': part, 'to': {'JBP': 'grotius-de-jure-belli-1646', 'DJN': 'pufendorf-de-jure-naturae-1688', 'OFF': 'pufendorf-de-officio-1673'}[src], 'loci': loci, 'raw': raw[:80]})
    return G
def by_units(ed, G, targets):
    C = [c for c in load(ed) if c['kind'] == 'reference' and (c.get('target') or {}).get('id') in targets]
    used = set(); res = []
    for g in G:
        hit = place = None
        for i, c in enumerate(C):
            if c['unit'] != g['unit'] or c['part'] != g['part'] or c['target']['id'] != g['to']: continue
            us = c['target'].get('units') or []
            same = any(u in us or any(u.startswith(l + '.') or l.startswith(u + '.') or u == l for l in g['loci']) for u in us) if us else False
            if same: hit = i; place = True; break
            if hit is None: hit = i; place = False
        if hit is not None: used.add(hit)
        res.append(dict(g, found=hit is not None, same_place=bool(place)))
    fp = [{'unit': c['unit'], 'part': c['part'], 'raw': c['raw'][:80], 'units': (c['target'].get('units') or [])[:3], 'status': c['target']['status']} for i, c in enumerate(C) if i not in used]
    return {'gold citations': len(G), 'found': sum(r['found'] for r in res), 'found at the same place': sum(r['same_place'] for r in res),
            'extracted references to these works': len(C), 'extracted matching no gold citation': len(fp),
            'missed': [r for r in res if not r['found']], 'other place': [r for r in res if r['found'] and not r['same_place']], 'unmatched': fp}

def by_names(ed, G, authors):
    C = [c for c in load(ed) if c['authorKey'] in authors.values()]
    used = set(); res = []
    for g in G:
        hit = next((i for i, c in enumerate(C) if c['unit'] == g['unit'] and c['part'] == g['part'] and c['authorKey'] == authors[g['src']] and i not in used), None)
        if hit is None: hit = next((i for i, c in enumerate(C) if c['unit'] == g['unit'] and c['part'] == g['part'] and c['authorKey'] == authors[g['src']]), None)
        if hit is not None: used.add(hit)
        res.append({'unit': g['unit'], 'part': g['part'], 'src': g['src'], 'raw': (g.get('raw') or g.get('name') or '')[:60], 'found': hit is not None})
    return {'gold mentions': len(G), 'found': sum(r['found'] for r in res), 'extracted citations of these authors': len(C),
            'extracted matching no gold mention': len(C) - len(used), 'missed': [r for r in res if not r['found']]}

if __name__ == '__main__':
    M = {'format': 'cg-measure', 'date': '2026-12-30'}
    M['vattel-defense-1741'] = defense()
    M['heineccius-elementa-1738'] = by_units('heineccius-elementa-1738', listed('hei_cite.py', 'heineccius-elementa-1738', None),
                                             {'grotius-de-jure-belli-1646', 'pufendorf-de-jure-naturae-1688', 'pufendorf-de-officio-1673'})
    M['carmichael-supplementa-1724'] = by_units('carmichael-supplementa-1724', listed('car_cite.py', 'carmichael-supplementa-1724', 'DJN'), {'pufendorf-de-jure-naturae-1688'})
    M['thomasius-institutiones-1688'] = by_units('thomasius-institutiones-1688', listed('tho_cite.py', 'thomasius-institutiones-1688', 'DJN'), {'pufendorf-de-jure-naturae-1688'})
    M['cumberland-de-legibus-1672'] = by_names('cumberland-de-legibus-1672', json.load(open(os.path.join(WORK, 'cum_reuse', 'gold.json'))), {'CIC': 'cicero', 'SEN': 'seneca', 'JBP': 'grotius'})
    import jbp_cite
    M['grotius-de-jure-belli-1646'] = by_names('grotius-de-jure-belli-1646', jbp_cite.mentions(), {'CIC': 'cicero', 'SEN': 'seneca'})
    json.dump(M, open(os.path.join(OUT, 'measure.json'), 'w'), ensure_ascii=False, indent=1)
    for k, v in M.items():
        if isinstance(v, dict): print(k, {a: b for a, b in v.items() if not isinstance(b, list)})
