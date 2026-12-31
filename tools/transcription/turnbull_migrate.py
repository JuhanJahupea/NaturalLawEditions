# turnbull_migrate.py <edition id> OLD_TEXT [--write]: carry the spans of the layers and passes of a Turnbull edition
# (turnbull-observations-1742, turnbull-principles-1740) over a change of its text (TRIAGE J13: Moore's quotation marks dropped;
# J33: the heads of the contents as 1740 prints them). OLD_TEXT is a copy of the edition's text.json kept before converting; the new
# text is the one the converter wrote. Model: tools/transcription/hei_migrate.py.
#  - Each span is mapped through a character diff of the old and the new part (the unit text, or note k: "t", "nK"): a start inside
#    a changed stretch goes to its start, an end to its end.
#  - Moved: the `at` spans of the reuse rows of every pass (passes/*.json), which take the new wording of their passage; the `at`
#    spans of layers/glosses.json, whose `text` becomes the new wording of the span. A divergence item whose passage is no longer
#    in its unit is listed.
#  - Without --write it lists what it would change.
import sys, os, json, glob, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = sys.argv[1]; assert ED in ('turnbull-observations-1742', 'turnbull-principles-1740'), ED
E = os.path.join(ROOT, 'editions', ED)
WRITE = '--write' in sys.argv


def parts(path):
    out = {}
    for u in json.load(open(path, encoding='utf-8'))['units']:
        out[(u['id'], 't')] = u.get('text', '')
        for k, n in enumerate(u.get('notes', [])): out[(u['id'], 'n%d' % k)] = n['text']
    return out


A, B = parts(sys.argv[2]), parts(os.path.join(E, 'text.json'))
assert set(A) == set(B), 'the units or notes differ: %s' % sorted(set(A) ^ set(B))[:5]
CH = {k for k in B if A[k] != B[k]}
OPS = {k: difflib.SequenceMatcher(None, A[k], B[k], autojunk=False).get_opcodes() for k in CH}


def m(k, p, end):
    if k not in CH: return p
    for op, i1, i2, j1, j2 in OPS[k]:
        if i1 <= p < i2 or (p == i2 and op == 'equal' and end):
            return j1 + (p - i1) if op == 'equal' else (j2 if end else j1)
    return len(B[k])


def span(uid, s):
    k = (uid, s[0]); return [s[0], m(k, s[1], False), m(k, s[2], True)]


print('parts changed:', len(CH), sorted(CH)[:40])
log = []
for f in sorted(glob.glob(os.path.join(E, 'passes', '*.json'))):
    raw = open(f, encoding='utf-8').read(); P = json.loads(raw); n = 0
    for r in P.get('rows', []):
        if not any((r['unit'], s[0]) in CH for s in r.get('at', [])): continue
        at = [span(r['unit'], s) for s in r['at']]
        new = B[(r['unit'], at[0][0])][at[0][1]:at[0][2]] if len(at) == 1 else r['passage']
        if at != r['at'] or new != r['passage']:
            log.append((os.path.basename(f), r['id'], r['unit'], r['at'], '->', at, 'passage changed' if new != r['passage'] else ''))
            r['at'] = at; r['passage'] = new; n += 1
    for d in P.get('items', []):   # divergence items: the passage quotes the unit and its notes
        full = B[(d['unit'], 't')] + ''.join('\n[note] ' + B[(d['unit'], 'n%d' % k)] for k in range(200) if (d['unit'], 'n%d' % k) in B)
        if d['passage'].split('\n[note')[0][:60] not in full and any(k[0] == d['unit'] for k in CH):
            log.append((os.path.basename(f), d['unit'], 'divergence passage not in its unit now'))
    if n and WRITE:
        with open(f, 'w', encoding='utf-8') as fh:
            json.dump(P, fh, ensure_ascii=False, indent=1)
            if raw.endswith('\n'): fh.write('\n')
fg = os.path.join(E, 'layers', 'glosses.json'); G = json.load(open(fg, encoding='utf-8')); ng = 0
for g in G['items']:
    if not any((g['unit'], s[0]) in CH for s in g['at']): continue
    at = [span(g['unit'], s) for s in g['at']]; text = B[(g['unit'], at[0][0])][at[0][1]:at[0][2]]
    if at != g['at'] or text != g['text']:
        log.append(('glosses', g['id'], g['unit'], g['at'], '->', at, repr(g['text'][:50]), '->', repr(text[:50]))); g['at'] = at; g['text'] = text; ng += 1
for x in log: print(*x)
print('rows and items changed', sum(1 for x in log if x[0] != 'glosses'), '| glosses changed', ng, '' if WRITE else '(not written)')
if WRITE:
    raw = open(fg, encoding='utf-8').read()
    with open(fg, 'w', encoding='utf-8') as f:
        json.dump(G, f, ensure_ascii=False, **({'indent': 1} if raw.startswith('{\n') else {'separators': (',', ':')}))
        if raw.endswith('\n'): f.write('\n')
    print('written')
