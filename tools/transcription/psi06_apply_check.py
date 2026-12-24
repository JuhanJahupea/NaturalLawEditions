# psi06_apply_check.py [--write]: the second reader's corrections (work/pufendorf_statu/psi06/tr/PSI06_check/*.json,
# CHECK_PROMPT_PSI06.md) applied to the page files of Pufendorf, De statu imperii Germanici, editio posthuma (Berlin 1706;
# work/pufendorf_statu/psi06/tr/PSI06; the first reading is kept in tr/PSI06_first), by the rules of
# apply_check_car24.py: a body line is replaced only where it still reads as the reader's "old" (at its line, also with
# accents aside, or once elsewhere on the page); an empty "new" deletes the line; an empty "old" inserts a line after the
# given one; head, page, catch, sig and kind are changed where they still read as "old" (catch always). A page is marked
# "checked" once done, so a second run changes nothing. Without --write it only counts.
import os, json, glob, sys, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
nfc = lambda x: unicodedata.normalize('NFC', x)
bare = lambda x: ''.join(c for c in unicodedata.normalize('NFD', x) if not unicodedata.combining(c))
D = os.path.join(WORK, 'pufendorf_statu', 'psi06', 'tr')
write = '--write' in sys.argv
kinds = collections.Counter(); words = pages = changed = 0; miss = []; byscan = collections.defaultdict(list)
for f in sorted(glob.glob(os.path.join(D, 'PSI06_check', '*.json'))):
    for pg in json.load(open(f))['pages']:
        pages += 1; words += int(pg.get('words') or 0); byscan[int(pg['scan'])] += pg.get('changes', [])

def apply_lines(L, ch, scan):
    n = 0
    for c in sorted(ch, key=lambda c: -int(c.get('line') or 0)):
        i = int(c.get('line') or 0) - 1; old, new = c.get('old', ''), c.get('new', '')
        if old == '': L.insert(i + 1, new)
        else:
            here = 0 <= i < len(L) and (nfc(L[i]) == nfc(old) or bare(L[i]) == bare(old))
            if not here and [nfc(x) for x in L].count(nfc(old)) != 1: miss.append((scan, c.get('line'), old[:40])); continue
            j = i if here else [nfc(x) for x in L].index(nfc(old))
            if new == '': del L[j]
            else: L[j] = new
        kinds[c.get('kind', 'other')] += 1; n += 1
    return n

for scan, ch in sorted(byscan.items()):
    fn = os.path.join(D, 'PSI06', 's%04d.json' % scan)
    if not os.path.exists(fn): miss.append((scan, 'no page file')); continue
    p = json.load(open(fn))
    if p.get('checked'): continue
    L = p['body'].split('\n')
    changed += apply_lines(L, [c for c in ch if c.get('zone') == 'body'], scan)
    p['body'] = '\n'.join(L)
    for c in ch:
        z = c.get('zone')
        if z in ('head', 'page', 'catch', 'sig', 'kind'):
            if (p.get(z) or '') == c.get('old', '') or z == 'catch': p[z] = c.get('new', ''); kinds[c.get('kind', 'other')] += 1; changed += 1
            else: miss.append((scan, z, c.get('old', '')[:40]))
    p['checked'] = True
    if write: json.dump(p, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
print('second reading: %d pages, about %d words, %d changes %s; not applied %d %s' % (pages, words, changed, dict(kinds), len(miss), miss[:10]))
