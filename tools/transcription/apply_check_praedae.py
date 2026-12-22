# apply_check_praedae.py [--write] --vol HAM68|MLB09|LEG12|DFI13|TRV21|VER24: the second reader's corrections (work/tr/<VOL>_check/*.json,
# CHECK_PROMPT_HAM68.md, CHECK_PROMPT_MLB09.md, CHECK_PROMPT_SUAREZ.md) applied to the page files of Hamaker's De jure praedae (1868), of Mare liberum
# (1609) or of Suárez, as apply_check_car24.py does for Carmichael: a body line is replaced only where it still reads as the reader's "old"
# (at its line, also with accents aside, or once elsewhere on the page); an empty "new" deletes the line; an empty "old" inserts a
# line after the given one; head, page, catch, sig and kind are replaced where they still read as "old"; a page entry with "notes"
# or "margin" replaces the page's whole list. A page is marked "checked" and is not done twice. Prints the counts.
import os, json, glob, sys, collections, unicodedata
nfc = lambda x: unicodedata.normalize('NFC', x)
bare = lambda x: ''.join(c for c in unicodedata.normalize('NFD', x) if not unicodedata.combining(c))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
write = '--write' in sys.argv
VOL = sys.argv[sys.argv.index('--vol') + 1]
kinds = collections.Counter(); words = 0; pages = 0; miss = []; byscan = {}; remarks = []
for f in sorted(glob.glob(WORK + '/tr/%s_check/*.json' % VOL)):
    for pg in json.load(open(f))['pages']:
        pages += 1; words += int(pg.get('words') or 0); byscan[int(pg['scan'])] = pg
        if pg.get('remark'): remarks.append((int(pg['scan']), pg['remark']))


def apply_lines(L, ch, scan):
    n = 0
    for c in sorted(ch, key=lambda c: -int(c.get('line') or 0)):
        i = int(c.get('line') or 0) - 1; old, new = c.get('old', ''), c.get('new', '')
        here = 0 <= i < len(L) and (nfc(L[i]) == nfc(old) or bare(L[i]) == bare(old))
        if old == '': L.insert(i + 1, new)
        elif here or [nfc(x) for x in L].count(nfc(old)) == 1:
            j = i if here else [nfc(x) for x in L].index(nfc(old))
            if new == '': del L[j]
            else: L[j] = new
        else: miss.append((scan, c.get('line'), old[:50])); continue
        kinds[c.get('kind', 'other')] += 1; n += 1
    return n


changed = notes = margins = 0
for scan, pg in sorted(byscan.items()):
    fn = '%s/tr/%s/s%04d.json' % (WORK, VOL, scan); p = json.load(open(fn))
    if p.get('checked'): continue
    ch = pg.get('changes', [])
    L = p['body'].split('\n'); changed += apply_lines(L, [c for c in ch if c.get('zone') == 'body'], scan); p['body'] = '\n'.join(L)
    for c in ch:
        z = c.get('zone')
        if z in ('head', 'page', 'sect', 'catch', 'sig', 'kind'):
            if (p.get(z) or '') == c.get('old', '') or z == 'catch':
                p[z] = c.get('new', ''); kinds[c.get('kind', 'other')] += 1; changed += 1
            else: miss.append((scan, z, c.get('old', '')[:40]))
    if isinstance(pg.get('notes'), list): p['notes'] = pg['notes']; notes += 1
    if isinstance(pg.get('margin'), list): p['margin'] = pg['margin']; margins += 1
    p['checked'] = True
    if write: json.dump(p, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
print('%s second reading: %d pages, about %d words, %d changes %s; notes replaced %d, margins replaced %d; not applied %d %s'
      % (VOL, pages, words, changed, dict(kinds), notes, margins, len(miss), miss[:12]))
for r in remarks: print('  remark', r)
