# fr_readers.py: reader rounds for the sentence alignment of the French translation layers (fr_off.py; later Grotius and
# De jure naturae). The machine aligns by sentence length; readers re-align the doubtful units.
#   python3 -I tools/transcription/fr_readers.py batches off   first reading (Claude Sonnet): work/fr_off/readers/in/r1_NN.json,
#                                                               jobs work/open_problems/readers/fr_off_round1.json
#   python3 -I tools/transcription/fr_readers.py check off     after the first reading: the units a reader changed, for a check
#                                                               (Claude Opus): in/c1_NN.json, jobs fr_off_opus1.json
#   python3 -I tools/transcription/fr_readers.py merge off     the checked readings into editions/<id>/provenance/fr_align_readings.json,
#                                                               which fr_off.py applies; then run fr_off.py again
# Doubtful units (from work/fr_off/report.json): a group with French and no Latin, or Latin and no French, inside the aligned text;
# a group of three or more sentences on a side; a group whose length match costs 4 or more; a unit whose length ratio, against
# the ratio of the whole work, is outside 0.6-1.7. French with no Latin that fr_off.py appends (I.5.2: the §§ Barbeyrac adds) is
# not read. Prompts: tools/transcription/FR_ALIGN_PROMPT.md, FR_ALIGN_CHECK_PROMPT.md.
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
CONF = {'off': {'edition': 'pufendorf-de-officio-1673', 'work': 'fr_off', 'task': 'FROFF',
                'about': "Pufendorf, De officio hominis et civis (Latin, Lund 1673), and Jean Barbeyrac's French translation, "
                         "Les devoirs de l'homme et du citoyen (first 1707; the printing of 1756). Barbeyrac translates a later Latin text."}}
BUDGET = 30000   # characters of Latin and French in a batch
HERE = os.path.dirname(os.path.abspath(__file__))
def paths(key):
    c = CONF[key]; w = os.path.join(WORK, c['work'], 'readers')
    return c, w, os.path.join(WORK, 'open_problems', 'readers')
def load(key):
    c = CONF[key]; ed = os.path.join(ROOT, 'editions', c['edition'])
    rep = json.load(open(os.path.join(WORK, c['work'], 'report.json')))
    fr = json.load(open(os.path.join(ed, 'layers', 'french.json')))['units']
    tx = {u['id']: u for u in json.load(open(os.path.join(ed, 'text.json')))['units']}
    return rep, fr, tx
def aligned(u):
    """The groups of the aligned text: without the French with no Latin that fr_off.py appends after it."""
    return [g for g in u['groups'] if not (not g[0] and g[1] and g[1][0] >= u['french'])]
def why(u):
    gs, w = aligned(u), []
    if any(not g[0] for g in gs): w.append('French with no Latin')
    if any(not g[1] for g in gs): w.append('Latin with no French')
    if any(len(g[0]) >= 3 or len(g[1]) >= 3 for g in gs): w.append('a group of three or more sentences')
    if u['maxcost'] >= 4: w.append('lengths match badly')
    if not 0.6 <= u['ratio'] <= 1.7: w.append('the French is very long or very short for the Latin')
    return w
def valid(groups, n, m):
    """Groups in order that cover the Latin 0..n-1 and the French 0..m-1 once each, no group empty on both sides."""
    try:
        if not all(isinstance(g, list) and len(g) == 2 and (g[0] or g[1]) for g in groups): return False
        return [i for g in groups for i in g[0]] == list(range(n)) and [j for g in groups for j in g[1]] == list(range(m))
    except TypeError:
        return False
def fit(groups, n, m):
    """A reading made for more sentences than the unit now has (sentences dropped at its end since, such as the end matter of a
    volume): the groups without the numbers past the end. Else the groups as they are."""
    try:
        g = [[[i for i in a if i < n], [j for j in b if j < m]] for a, b in groups]
        return [x for x in g if x[0] or x[1]]
    except (TypeError, ValueError):
        return groups
def unit_input(u, fr, tx):
    t = tx[u['unit']]['text']; F = fr[u['unit']]
    return {'unit': u['unit'], 'why': why(u), 'latin': [t[a:b] for a, b in F['fr']], 'french': F['sents'][:u['french']], 'groups': aligned(u)}
def batches(items, size):
    out, cur, n = [], [], 0
    for it in items:
        k = len(json.dumps(it, ensure_ascii=False))
        if cur and n + k > size: out.append(cur); cur, n = [], 0
        cur.append(it); n += k
    if cur: out.append(cur)
    return out
def write_round(key, name, units, prompt, model, tag):
    c, w, jd = paths(key); os.makedirs(os.path.join(w, 'in'), exist_ok=True); os.makedirs(os.path.join(w, 'out'), exist_ok=True); os.makedirs(jd, exist_ok=True)
    for f in glob.glob(os.path.join(w, 'in', name + '_*.json')): os.remove(f)
    jobs = []
    for i, b in enumerate(batches(units, BUDGET), 1):
        fi, fo = os.path.join(w, 'in', '%s_%02d.json' % (name, i)), os.path.join(w, 'out', '%s_%02d.json' % (name, i))
        json.dump({'about': c['about'], 'units': b}, open(fi, 'w'), ensure_ascii=False, indent=1)
        jobs.append({'task': '%s-%s%02d' % (c['task'], tag, i), 'model': model,
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (os.path.join(HERE, prompt), fi, fo)})
    jf = os.path.join(jd, '%s_%s.json' % (c['work'], {'r1': 'round1', 'c1': 'opus1'}[name]))
    json.dump(jobs, open(jf, 'w'), ensure_ascii=False, indent=1)
    print(len(units), 'units,', len(jobs), 'batches,', sum(len(json.dumps(u, ensure_ascii=False)) for u in units), 'characters ->', jf)
def outputs(key, name):
    c, w, _ = paths(key); res = {}
    for fi in sorted(glob.glob(os.path.join(w, 'in', name + '_*.json'))):
        fo = fi.replace(os.sep + 'in' + os.sep, os.sep + 'out' + os.sep)
        if not os.path.exists(fo): print('missing', fo); continue
        for x in json.load(open(fo)).get('units', []): res[x.get('unit')] = x
    return res
def cmd_batches(key):
    rep, fr, tx = load(key)
    units = [unit_input(u, fr, tx) for u in rep['units'] if why(u)]
    write_round(key, 'r1', units, 'FR_ALIGN_PROMPT.md', 'Claude Sonnet', 'R')
def cmd_check(key):
    rep, fr, tx = load(key); R = outputs(key, 'r1'); todo, bad = [], []
    for u in rep['units']:   # every unit read, doubtful or not under the present report
        x = R.get(u['unit'])
        if x is None: continue
        if x and not valid(x.get('groups'), u['latin'], u['french']): x = dict(x, groups=fit(x.get('groups'), u['latin'], u['french']))
        if not x or not valid(x.get('groups'), u['latin'], u['french']): bad.append(u['unit']); continue
        if x['groups'] != aligned(u):
            it = unit_input(u, fr, tx); it['machine'] = it.pop('groups'); it['reader'] = x['groups']; it['readerNote'] = x.get('note', '')
            todo.append(it)
    print('first reading: %d units changed, %d missing or invalid %s' % (len(todo), len(bad), bad[:20]))
    write_round(key, 'c1', todo, 'FR_ALIGN_CHECK_PROMPT.md', 'Claude Opus', 'C')
def cmd_merge(key):
    c, w, _ = paths(key); rep, fr, tx = load(key); R1, C1 = outputs(key, 'r1'), outputs(key, 'c1'); out, skip = {}, []
    for u in rep['units']:
        x, y = R1.get(u['unit']), C1.get(u['unit'])
        if x and not valid(x.get('groups'), u['latin'], u['french']): x = dict(x, groups=fit(x.get('groups'), u['latin'], u['french']))
        if not x or not valid(x.get('groups'), u['latin'], u['french']) or x['groups'] == aligned(u): continue
        if not y or not valid(y.get('groups'), u['latin'], u['french']): skip.append(u['unit']); continue
        if y['groups'] == aligned(u): continue
        by = 'Claude Sonnet, checked by Claude Opus' if y['groups'] == x['groups'] else 'Claude Opus, after a reading by Claude Sonnet'
        out[u['unit']] = {'latin': u['latin'], 'french': u['french'], 'align': y['groups'], 'by': by, 'note': y.get('note') or x.get('note') or ''}
    f = os.path.join(ROOT, 'editions', c['edition'], 'provenance', 'fr_align_readings.json')
    about = ('Sentence alignment of the French layer re-read by readers (tools/transcription/fr_readers.py); applied by '
             'tools/transcription/%s.py where the unit still has the same numbers of Latin and French sentences.' % c['work'])
    with open(f, 'w') as fh:   # one unit a line
        fh.write('{"about": %s,\n "units": {\n%s\n }\n}\n' % (json.dumps(about, ensure_ascii=False),
                 ',\n'.join('  %s: %s' % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in out.items())))
    print(len(out), 'units ->', f, '; not checked:', skip[:20])
if __name__ == '__main__':
    {'batches': cmd_batches, 'check': cmd_check, 'merge': cmd_merge}[sys.argv[1]](sys.argv[2])
