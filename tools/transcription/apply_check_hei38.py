# apply_check_hei38.py [--write]: the second reader's corrections (work/tr/HEI38_check/*.json, CHECK_PROMPT_HEI38.md) applied to the
# page files of Heineccius, Elementa iuris naturae et gentium (Halle 1738; work/tr/HEI38), as apply_check_off73.py does for De officio: a body
# line is replaced only where it still reads as the reader's "old" (at its line, also with accents and breathings aside, or once elsewhere on the page); an empty "new"
# deletes the line; an empty "old" inserts a line after the given one. Margin notes: replaced where the text is the reader's "old";
# an empty "old" adds a note; "new_line" moves a note to the line it stands beside. Margin changes go first, in the file's numbering; then the body changes, from the foot up, moving the
# margin notes below a line inserted or taken out. Prints the counts the README reports.
import os, json, glob, sys, collections, unicodedata
nfc = lambda x: unicodedata.normalize('NFC', x)
bare = lambda x: ''.join(c for c in unicodedata.normalize('NFD', x) if not unicodedata.combining(c))   # accents and breathings off
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
write = '--write' in sys.argv
kinds = collections.Counter(); words = 0; pages = 0; miss = []; byscan = collections.defaultdict(list)
for f in sorted(glob.glob(WORK + '/tr/HEI38_check/*.json')):
    for pg in json.load(open(f))['pages']:
        pages += 1; words += int(pg.get('words') or 0)
        byscan[int(pg['scan'])] += pg['changes']
changed = 0
for scan, ch in sorted(byscan.items()):
    fn = '%s/tr/HEI38/s%04d.json' % (WORK, scan); p = json.load(open(fn)); L = p['body'].split('\n')
    if p.get('checked'): continue   # applied before
    M = p.get('margin', [])
    for c in [c for c in ch if c.get('zone') == 'margin']:
        old, new = c.get('old', ''), c.get('new', '')
        hit = [m for m in M if nfc(m.get('text', '')) == nfc(old)] if old else []
        if old == '': M.append({'line': int(c.get('line') or 1), 'text': new})
        elif hit:
            if new == '': M.remove(hit[0])
            else:
                hit[0]['text'] = new
                if c.get('new_line'): hit[0]['line'] = int(c['new_line'])   # a note set beside the wrong line
        else: miss.append((scan, 'margin', old[:40])); continue
        kinds[c.get('kind', 'other')] += 1; changed += 1
    def shift(after, d):   # body lines inserted (d > 0) or taken out (d < 0) after line `after`: the margin notes below move
        for m in M:
            if (m.get('line') or 0) > after: m['line'] = max(after, m['line'] + d) if d < 0 else m['line'] + d
    for c in sorted([c for c in ch if c.get('zone') == 'body'], key=lambda c: -int(c.get('line') or 0)):
        i = int(c.get('line') or 0) - 1; old, new = c.get('old', ''), c.get('new', '')
        if old == '': L.insert(i + 1, new); shift(i + 1, 1 + new.count('\n'))
        elif 0 <= i < len(L) and nfc(L[i]) == nfc(old) or [nfc(x) for x in L].count(nfc(old)) == 1 or 0 <= i < len(L) and bare(L[i]) == bare(old):
            j = i if 0 <= i < len(L) and (nfc(L[i]) == nfc(old) or bare(L[i]) == bare(old)) else [nfc(x) for x in L].index(nfc(old))
            if new == '': del L[j]; shift(j + 1, -1)
            else: L[j] = new; shift(j + 1, new.count('\n') - old.count('\n')) if new.count('\n') != old.count('\n') else None
        else: miss.append((scan, c.get('line'), old[:40])); continue
        kinds[c.get('kind', 'other')] += 1; changed += 1
    p['margin'] = sorted(M, key=lambda m: m.get('line') or 0)
    for c in ch:
        if c.get('zone') in ('head', 'page', 'catch', 'sig'):
            if (p.get(c['zone']) or '') == c.get('old', '') or c['zone'] == 'catch':
                p[c['zone']] = c.get('new', ''); kinds[c.get('kind', 'other')] += 1; changed += 1
            else: miss.append((scan, c['zone'], c.get('old', '')[:40]))
    p['body'] = '\n'.join(L); p['checked'] = True
    if write: json.dump(p, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
print('second reading: %d pages, about %d words, %d changes %s; not applied %d %s' % (pages, words, changed, dict(kinds), len(miss), miss[:10]))
