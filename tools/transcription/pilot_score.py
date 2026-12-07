# pilot_score.py: score the lean-format pilot (work/pilot/out/<M>_<batch>.json, M = S Sonnet, H Haiku) against the PDP results
# that Claude Opus checked: divergence screen (dNNN) against the Opus-kept divergences, reuse judge (jNNN) against the Opus
# verdicts on the original J rows, reuse check (kNNN) and divergence verify (vNNN) against the Opus verdicts, and transcription
# (work/pilot/tr) against the final text, beside the first Sonnet reading (work/pilot/gold/<VOL>_first.json).
import sys, os, re, json, glob, difflib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
from merge_find import find
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PI = os.path.join(WORK, 'pilot')
SEG = json.load(open(os.path.join(WORK, 'pdp_reuse', 'segments.json')))
def J(*p): return json.load(open(os.path.join(WORK, *p)))
def arms(b): return [(m, J('pilot', 'out', '%s_%s.json' % (m, b))) for m in ('S', 'H') if os.path.exists(os.path.join(PI, 'out', '%s_%s.json' % (m, b)))]

def flags(items):
    return {(it['burlamaqui_id'], p['key']) for it in items for p in it.get('pairs', []) if p.get('same_question') and p.get('relation') in ('diverges', 'partly')}

def screen(b):
    units = {it['burlamaqui_id'] for it in J('pdp_div', 'in', b + '.json')}
    ver = [x for f in sorted(glob.glob(os.path.join(WORK, 'pdp_divv', 'out', '*.json'))) for x in json.load(open(f))['items'] if x['burlamaqui_sec'] in units]
    keep = {(x['burlamaqui_sec'], x['source_ref']) for x in ver if x['verdict'] == 'keep'}
    rej = {(x['burlamaqui_sec'], x['source_ref']) for x in ver if x['verdict'] != 'keep'}
    orig = flags(J('pdp_div', 'out', b + '.json')['items'])
    print('%s: %d units; Opus kept %d, rejected %d' % (b, len(units), len(keep), len(rej)))
    for m, out in [('orig S', None)] + arms(b):
        f = orig if out is None else flags(out['items'])
        print('  %-6s flagged %2d | kept found %d/%d | rejected flagged %d | new (unverified) %d' % (m, len(f), len(f & keep), len(keep), len(f & rej), len(f - keep - rej)))
        for x in sorted(f - keep - rej): print('           new:', x)
    return keep

def words(t): return set(re.findall(r'\w{4,}', (t or '').lower()))
def judge(b):
    inp = J('pdp_reuse', b + '.json'); orig = J('pdp_reuse', 'out', b + '.json')['rows']
    V = {x['key']: x for f in glob.glob(os.path.join(WORK, 'pdp_check', 'out', '*.json')) for x in json.load(open(f))['verdicts']}
    ov = [V.get('J|%s|%d' % (b, i), {}).get('verdict', '?') for i in range(len(orig))]
    text = {it['unit']: it['text'] + ' ' + ' '.join(n['text'] for n in it.get('notes', [])) for it in inp['items']}
    print('%s: %d units; original J rows %d (Opus %s)' % (b, len(inp['items']), len(orig), dict(collections.Counter(ov))))
    for m, out in arms(b):
        rows = out['rows']; used = set(); hit = collections.Counter(); bad = 0
        for r in rows:
            ok = find(text.get(r.get('unit'), ''), r.get('passage', '')) and r.get('seg') in SEG and find(SEG[r['seg']]['text'], r.get('source_passage', ''))
            bad += not ok
            best, bi = 0, None
            for i, o in enumerate(orig):
                if i in used or o['unit'] != r.get('unit') or o['seg'] != r.get('seg'): continue
                a, c = words(o['passage']), words(r.get('passage'))
                s = len(a & c) / max(1, len(a | c))
                if s > best: best, bi = s, i
            if bi is not None and best >= 0.2: used.add(bi); hit[ov[bi]] += 1
            else: hit['new'] += 1
        kept = sum(1 for v in ov if v == 'keep'); kf = sum(1 for i in used if ov[i] == 'keep')
        print('  %s rows %2d | match keep %d, weak %d, drop %d, new %d | Opus-kept rows found %d/%d | passages not placed %d' % (
            m, len(rows), hit['keep'], hit['weak'], hit['drop'], hit['new'], kf, kept, bad))

def agree(gold, out, key, fields):
    G = {x[key]: x for x in gold}; n = len(G); same = collections.Counter(); conf = collections.Counter()
    for x in out:
        g = G.get(x[key])
        if not g: continue
        for f in fields: same[f] += g.get(f) == x.get(f)
        conf[(g[fields[0]], x.get(fields[0]))] += 1
    return n, same, conf

def check(b):
    gold = J('pdp_check', 'out', b + '.json')['verdicts']
    print('%s: %d items; Opus %s' % (b, len(gold), dict(collections.Counter(x['verdict'] for x in gold))))
    for m, out in arms(b):
        n, same, conf = agree(gold, out['verdicts'], 'key', ['verdict', 'label'])
        print('  %s verdict agrees %d/%d, label %d/%d | Opus->%s: %s' % (m, same['verdict'], n, same['label'], n, m, dict(sorted((a + '>' + str(c), k) for (a, c), k in conf.items() if a != c))))

def verify(b):
    gold = J('pdp_divv', 'out', b + '.json')['items']
    for x in gold: x['k'] = x['burlamaqui_sec'] + ' ' + x['source_ref']
    print('%s: %d items; Opus %s' % (b, len(gold), dict(collections.Counter(x['verdict'] for x in gold))))
    for m, out in arms(b):
        for x in out['items']: x['k'] = x['burlamaqui_sec'] + ' ' + x['source_ref']
        n, same, conf = agree(gold, out['items'], 'k', ['verdict', 'relation', 'severity'])
        print('  %s verdict agrees %d/%d, relation %d/%d, severity %d/%d | disagreements %s' % (m, same['verdict'], n, same['relation'], n, same['severity'], n, dict((a + '>' + str(c), k) for (a, c), k in conf.items() if a != c)))

def toks(t): return re.findall(r'\S+', t or '')
def diff(a, b):
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return len(b) - sum(x.size for x in sm.get_matching_blocks())
def transcription():
    print('transcription: tokens of the final text that the reading gets wrong')
    for f in sorted(glob.glob(os.path.join(PI, 'tr', '*', 's*.json'))):
        h = json.load(open(f)); vol, sc = h['vol'], h['scan']
        fin = {p['scan']: p for p in json.load(open(os.path.join(ROOT, 'texts', 'burlamaqui-droit-politique-1751', vol + '.json')))['pages']}[sc]
        first = {p['scan']: p for p in J('pilot', 'gold', vol + '_first.json')['pages']}[sc]
        T = lambda p: toks(p['body'] + ' ' + ' '.join(n['text'] for n in p.get('notes', [])))
        ft = T(fin)
        print('  %s %4d: first Sonnet %3d/%d | Haiku %3d/%d' % (vol, sc, diff(ft, T(first)), len(ft), diff(ft, T(h)), len(ft)))

for f in sorted(glob.glob(os.path.join(PI, 'out', 'S_*.json')) + glob.glob(os.path.join(PI, 'out', 'H_*.json'))): pass
B = sorted({os.path.basename(f)[2:-5] for f in glob.glob(os.path.join(PI, 'out', '*.json'))})
for b in B: {'d': screen, 'j': judge, 'k': check, 'v': verify}[b[0]](b)
if glob.glob(os.path.join(PI, 'tr', '*', '*.json')): transcription()
