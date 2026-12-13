# car_collate.py [--write]: collation of Pufendorf's text as Carmichael printed it (Edinburgh 1724, edition carmichael-supplementa-1724)
# against the first edition (Lund 1673, edition pufendorf-de-officio-1673). Carmichael says he followed the first edition.
#  - Aligns each chapter as a whole (the 1724 print numbers some §§ otherwise: I.13 has 5 §§ against 11), and Pufendorf's preface
#    (AP.0-AP.9 against Praef). The chapter headings are left out: the 1724 print adds a summary to each.
#  - Words are compared folded: case, accents, ſ, æ/œ, j/v, quum/cum; roman numerals and call marks are left out.
#  - The 1673 print abbreviates: -que as q;, m or n as a tilde, "i. e.", "b. f.", "tam" for "tamen". These are expanded or
#    counted as spelling. A difference is "spelling" when the words differ only by an abbreviation, a doubled letter, ae/e, oe/e,
#    ti/ci, y/i, h or auct/aut; otherwise a "reading". With --write: editions/carmichael-supplementa-1724/provenance/collation-1673.json.
import sys, os, re, json, difflib, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = 'carmichael-supplementa-1724'
A = [u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']]
B = [u for u in json.load(open(os.path.join(ROOT, 'editions', 'pufendorf-de-officio-1673', 'text.json')))['units']]
TILDE = {'ã': 'am', 'ẽ': 'em', 'ĩ': 'im', 'õ': 'om', 'ũ': 'um'}
def fold(w):
    w = ''.join(TILDE.get(c, c) for c in w.lower())
    if re.match(r'.+q$', w): w += 'ue'                      # the 1673 print abbreviates -que as q;
    w = unicodedata.normalize('NFD', w.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('{', '').replace('}', ''))
    w = ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')
    return 'cum' if w == 'quum' else w
def norm2(w): return re.sub(r'(.)\1', r'\1', w.replace('auct', 'aut').replace('ae', 'e').replace('oe', 'e').replace('y', 'i').replace('h', '').replace('ti', 'ci'))
ROMAN = re.compile(r'^[iuxlc]{1,6}$')
def words(units):
    out = []
    for u in units:
        t = re.sub(r'\(\d+\)|\(\+\)', ' ', u.get('text', ''))
        for m in re.finditer(r'[{}]*[A-Za-zÀ-ÿſæœÆŒ][A-Za-zÀ-ÿſæœÆŒ{}]*', t):
            f = fold(m.group(0))
            if ROMAN.match(f) and m.group(0)[0].isupper(): continue
            out.append((f, m.group(0), u['id']))
    return out
def groups(pred, units): 
    g = collections.OrderedDict()
    for u in units:
        k = pred(u)
        if k: g.setdefault(k, []).append(u)
    return g
def key(u):
    if u['id'].startswith('AP.') or u['id'] == 'Praef' and u in B: return 'Praef'
    m = re.match(r'(I|II)\.(\d+)\.(\d+)$', u['id'])
    return '%s.%s' % (m.group(1), m.group(2)) if m and m.group(3) != '0' else None
GA, GB = groups(key, A), groups(key, B)
readings, summary = [], []
for k in GA:
    a, b = words(GA[k]), words(GB.get(k, []))
    sm = difflib.SequenceMatcher(None, [x[0] for x in a], [x[0] for x in b], autojunk=False)
    c = collections.Counter()
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == 'equal': c['same'] += a1 - a0; continue
        wa, wb = a[a0:a1], b[b0:b1]
        kind = 'spelling' if op == 'replace' and a1 - a0 == b1 - b0 and all(norm2(x[0]) == norm2(y[0]) for x, y in zip(wa, wb)) else 'reading'
        if kind == 'reading' and op == 'replace' and ''.join(norm2(x[0]) for x in wa) == ''.join(norm2(y[0]) for y in wb): kind = 'spelling'
        # an abbreviation of either print: "i. e." for "id est", "b. f." for "bonae fidei", "potissim" for "potissimum"
        if kind == 'reading' and op == 'replace':
            la, lb = [x[0] for x in wa], [y[0] for y in wb]
            for p, q in ((la, lb), (lb, la)):
                if len(p) == len(q) and all(len(x) == 1 for x in p) and all(y.startswith(x) for x, y in zip(p, q)): kind = 'spelling'
                if len(p) == len(q) == 1 and len(p[0]) >= 3 and q[0].startswith(p[0]) and len(q[0]) - len(p[0]) <= 3: kind = 'spelling'
        c[kind] += 1
        readings.append({'chapter': k, 'unit': (wa or a[max(a0 - 1, 0):a0] or [('', '', '')])[0][2], 'unit1673': (wb or b[max(b0 - 1, 0):b0] or [('', '', '')])[0][2],
                         'kind': kind, 'op': op, '1724': ' '.join(x[1] for x in wa), '1673': ' '.join(y[1] for y in wb)})
    summary.append({'chapter': k, 'units1724': len(GA[k]), 'units1673': len(GB.get(k, [])), 'words1724': len(a), 'words1673': len(b),
                    'same': c['same'], 'spelling': c['spelling'], 'reading': c['reading']})
tot = collections.Counter()
for s in summary:
    for f in ('words1724', 'words1673', 'same', 'spelling', 'reading'): tot[f] += s[f]
print('chapters', len(summary), dict(tot), 'share of 1724 words the same: %.3f' % (tot['same'] / tot['words1724']))
print('numbered otherwise:', [(s['chapter'], s['units1724'], s['units1673']) for s in summary if s['units1724'] != s['units1673'] and s['chapter'] != 'Praef'])
R = [r for r in readings if r['kind'] == 'reading']
print('readings by size:', collections.Counter(min(len(r['1724'].split()) + len(r['1673'].split()), 9) for r in R))
for s in sorted(summary, key=lambda s: -s['reading'])[:8]: print(' ', s)
if '--write' in sys.argv:
    json.dump({'format': 'nle-collation/1', 'edition': ED, 'against': 'pufendorf-de-officio-1673',
               'method': 'tools/transcription/car_collate.py: each chapter aligned as a whole, words folded (case, accents, long s, ae/oe, j/v, quum/cum); '
                         'spelling = differs only by an abbreviation, a doubled letter, ae/e, oe/e, ti/ci, y/i, h or auct/aut; reading = any other difference. Headings left out.',
               'total': dict(tot), 'chapters': summary, 'readings': readings},
              open(os.path.join(ROOT, 'editions', ED, 'provenance', 'collation-1673.json'), 'w'), ensure_ascii=False, indent=0)
    print('written')
