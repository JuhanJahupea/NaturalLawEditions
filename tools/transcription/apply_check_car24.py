# apply_check_car24.py [--write] [--vol CAR24|ELE72|HAB87|JFD95] [--dir CAR24_supply]: the second reader's corrections (work/tr/CAR24_check/*.json, CHECK_PROMPT_CAR24.md;
# with --dir, the logs of another pass, such as the Basel supply pass of SUPPLY_PROMPT_CAR24.md) applied to the
# page files of Carmichael's Pufendorf (Edinburgh 1724; work/tr/CAR24), as apply_check_cum72.py does for Cumberland: a body line
# or a line of an observation is replaced only where it still reads as the reader's "old" (at its line, also with accents aside,
# or once elsewhere in the same text); an empty "new" deletes the line; an empty "old" inserts a line after the given one; a
# whole observation left out is inserted at its index; a mark is changed where it still reads as "old". Prints the counts.
import os, json, glob, sys, collections, unicodedata
nfc = lambda x: unicodedata.normalize('NFC', x)
bare = lambda x: ''.join(c for c in unicodedata.normalize('NFD', x) if not unicodedata.combining(c))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
write = '--write' in sys.argv
kinds = collections.Counter(); words = 0; pages = 0; miss = []; byscan = collections.defaultdict(list); margins = {}
VOL = sys.argv[sys.argv.index('--vol') + 1] if '--vol' in sys.argv else 'CAR24'   # also ELE72, HAB87, JFD95 (CHECK_PROMPT_ELE72.md, CHECK_PROMPT_HAB87.md, CHECK_PROMPT_JFD95.md)
LOGDIR = sys.argv[sys.argv.index('--dir') + 1] if '--dir' in sys.argv else VOL + '_check'
FLAG = 'checked' if LOGDIR == VOL + '_check' else 'checked_' + LOGDIR.split('_')[-1]   # a page is marked once per pass
for f in sorted(glob.glob(WORK + '/tr/%s/*.json' % LOGDIR)):
    for pg in json.load(open(f))['pages']:
        pages += 1; words += int(pg.get('words') or 0)
        byscan[int(pg['scan'])] += pg['changes']
        if 'margin' in pg: margins[int(pg['scan'])] = pg['margin']; byscan[int(pg['scan'])]   # a whole corrected list of side notes (HAB87)


def apply_lines(L, ch, scan, where):
    """Line changes, from the last line up, to the list L. Returns the number applied."""
    n = 0
    for c in sorted(ch, key=lambda c: -int(c.get('line') or 0)):
        i = int(c.get('line') or 0) - 1; old, new = c.get('old', ''), c.get('new', '')
        if old == '': L.insert(i + 1, new)
        elif 0 <= i < len(L) and (nfc(L[i]) == nfc(old) or bare(L[i]) == bare(old)) or [nfc(x) for x in L].count(nfc(old)) == 1:
            j = i if 0 <= i < len(L) and (nfc(L[i]) == nfc(old) or bare(L[i]) == bare(old)) else [nfc(x) for x in L].index(nfc(old))
            if new == '': del L[j]
            else: L[j] = new
        else: miss.append((scan, where, c.get('line'), old[:40])); continue
        kinds[c.get('kind', 'other')] += 1; n += 1
    return n


changed = 0
for scan, ch in sorted(byscan.items()):
    fn = '%s/tr/%s/s%04d.json' % (WORK, VOL, scan); p = json.load(open(fn))
    if p.get(FLAG): continue   # applied before
    N = p.get('notes', [])
    # whole observations left out, then marks, then lines of observations
    for c in sorted([c for c in ch if c.get('zone') == 'notes' and not int(c.get('line') or 0) and c.get('field') != 'mark' and not c.get('old')],
                    key=lambda c: int(c.get('note') or 0)):
        N.insert(min(int(c.get('note') or 0), len(N)), {'mark': c.get('mark', ''), 'text': c.get('new', '')}); kinds[c.get('kind', 'other')] += 1; changed += 1
    for c in [c for c in ch if c.get('zone') == 'notes' and c.get('field') == 'mark']:
        k = int(c.get('note') or 0)
        if k < len(N) and N[k].get('mark', '') == c.get('old', ''): N[k]['mark'] = c.get('new', ''); kinds[c.get('kind', 'other')] += 1; changed += 1
        else: miss.append((scan, 'mark', k, c.get('old')))
    for k in sorted({int(c.get('note') or 0) for c in ch if c.get('zone') == 'notes' and int(c.get('line') or 0)}):
        if k >= len(N): miss.append((scan, 'note', k, 'no such note')); continue
        L = N[k]['text'].split('\n')
        changed += apply_lines(L, [c for c in ch if c.get('zone') == 'notes' and int(c.get('note') or 0) == k and int(c.get('line') or 0)], scan, 'note %d' % k)
        N[k]['text'] = '\n'.join(L)
    L = p['body'].split('\n')
    changed += apply_lines(L, [c for c in ch if c.get('zone') == 'body'], scan, 'body')
    p['body'] = '\n'.join(L); p['notes'] = N
    for c in ch:
        if c.get('zone') in ('head', 'page', 'catch', 'sig', 'kind'):
            if (p.get(c['zone']) or '') == c.get('old', '') or c['zone'] == 'catch':
                p[c['zone']] = c.get('new', ''); kinds[c.get('kind', 'other')] += 1; changed += 1
            else: miss.append((scan, c['zone'], c.get('old', '')[:40]))
    if scan in margins and margins[scan] != p.get('margin'): p['margin'] = margins[scan]; kinds['margin'] += 1; changed += 1
    p[FLAG] = True
    if write: json.dump(p, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
print('second reading: %d pages, about %d words, %d changes %s; not applied %d %s' % (pages, words, changed, dict(kinds), len(miss), miss[:10]))
