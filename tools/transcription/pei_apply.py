# pei_apply.py [--checkdir DIR] [--verifydir DIR] [--trdir DIR] [--unverified] [--write]
# Applies the corrections of the second reading to the PEI82 page files (work/pufendorf_einleitung/tr/PEI82/, written by
# pei_dta.py from the DTA text). For each page in the check logs (tr/PEI82_check/<batch>.json, CHECK_PROMPT_PEI82.md):
#   - with a verify log for its batch (tr/PEI82_verify/<batch>.json, VERIFY_PROMPT_PEI82.md): the changes with the verdict
#     accept, amend or added, and the margin list of the verify log;
#   - with --unverified and no verify log: the changes of the check log marked "sure": true, and its margin list.
# Body changes are applied from the last line up, so that inserted and deleted lines do not shift the others; a change whose
# "old" is not on its line is looked for 3 lines up and down, else reported and not applied. Each page read gets
# "checked": "<check log>[ + <verify log>]". Pages already marked are left alone (run pei_dta.py --write to start again).
# The list of applied and missed changes goes to work/pufendorf_einleitung/applied.json with --write.
import os, sys, json, glob, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'pufendorf_einleitung')
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
CD, VD, TD = arg('--checkdir', os.path.join(W, 'tr', 'PEI82_check')), arg('--verifydir', os.path.join(W, 'tr', 'PEI82_verify')), arg('--trdir', os.path.join(W, 'tr', 'PEI82'))
write, unverified = '--write' in sys.argv, '--unverified' in sys.argv
GOOD = ('accept', 'amend', 'added')
def find(L, line, old):
    j = line - 1
    if 0 <= j < len(L) and L[j] == old: return j
    for d in (1, -1, 2, -2, 3, -3):
        if 0 <= j + d < len(L) and L[j + d] == old: return j + d
    return None
pages, applied, missed, kinds, src = {}, [], [], collections.Counter(), {}
for f in sorted(glob.glob(os.path.join(CD, '*.json'))):
    b = os.path.basename(f)[:-5]; log = json.load(open(f))
    vf = os.path.join(VD, b + '.json'); ver = json.load(open(vf)) if os.path.exists(vf) else None
    vpages = {int(p['scan']): p for p in (ver or {}).get('pages', [])}
    for p in log.get('pages', []):
        s = int(p['scan'])
        if ver is not None:
            vp = vpages.get(s, {})
            ch = [c for c in vp.get('changes', []) if c.get('verdict') in GOOD]
            mg = vp.get('margin'); tag = 'PEI82_check/%s + PEI82_verify/%s' % (b, b)
            if (p.get('changes') or isinstance(p.get('margin'), list)) and s not in vpages: missed.append((s, 'page not in the verify log'))
        elif unverified:
            ch = [c for c in p.get('changes', []) if c.get('sure', True) is True]; mg = p.get('margin'); tag = 'PEI82_check/%s (unverified)' % b
        else:
            continue
        pages[s] = (ch, mg, tag)
done = skipped = 0; margins = 0
for s, (ch, mg, tag) in sorted(pages.items()):
    fn = os.path.join(TD, 's%04d.json' % s)
    if not os.path.exists(fn): missed.append((s, 'no page file')); continue
    pg = json.load(open(fn))
    if pg.get('checked'): skipped += 1; continue
    L = pg['body'].split('\n')
    body = sorted([c for c in ch if c.get('zone') == 'body'], key=lambda c: -int(c.get('line', 0)))
    for c in body:
        old, new, ln = c.get('old', ''), c.get('new', ''), int(c.get('line', 0))
        if old == '':
            L.insert(min(max(ln, 0), len(L)), new); ok = True
        else:
            j = find(L, ln, old); ok = j is not None
            if ok:
                if new == '': del L[j]
                else: L[j] = new
        (applied if ok else missed).append((s, 'body', ln, old, new) if ok else (s, 'body', ln, old[:60]))
        if ok: kinds[c.get('kind', 'other')] += 1
    pg['body'] = '\n'.join(L)
    for c in ch:
        z = c.get('zone')
        if z in ('head', 'page', 'catch', 'sig'):
            if (pg.get(z) or '') == c.get('old', ''):
                pg[z] = c.get('new', ''); applied.append((s, z, 0, c.get('old', ''), c.get('new', ''))); kinds[c.get('kind', 'other')] += 1
            else: missed.append((s, z, 0, c.get('old', '')[:40]))
    if isinstance(mg, list):
        pg['margin'] = [{'line': int(m['line']), 'text': m['text']} for m in mg]; margins += 1
    pg['checked'] = tag; done += 1
    if write: json.dump(pg, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
print('PEI82 second reading: %d pages marked, %d already checked; %d changes applied %s; margins replaced on %d pages; not applied %d'
      % (done, skipped, len(applied), dict(kinds), margins, len(missed)))
for m in missed[:20]: print('  not applied', m)
if write:
    json.dump({'applied': applied, 'missed': missed}, open(os.path.join(W, 'applied.json'), 'w'), ensure_ascii=False, indent=0)
