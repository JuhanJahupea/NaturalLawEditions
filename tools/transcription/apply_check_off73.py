# apply_check_off73.py [--write]: (1) the second reader's corrections (work/tr/OFF73_check/k*.json, CHECK_PROMPT_OFF73.md) applied to
# the page files: a body line is replaced only where it still reads as the reader's "old"; an empty "new" deletes the line; an empty
# "old" inserts a line after the given one. (2) On every page, a last body line that repeats the catchword or the signature (the
# first readers often wrote them there) is removed. Prints the counts the README reports.
import os, json, glob, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
write = '--write' in sys.argv
kinds = collections.Counter(); words = 0; pages = 0; miss = []; byscan = collections.defaultdict(list)
for f in sorted(glob.glob(WORK + '/tr/OFF73_check/k*.json')):
    for pg in json.load(open(f))['pages']:
        pages += 1; words += int(pg.get('words') or 0)
        byscan[int(pg['scan'])] += pg['changes']
norm = lambda x: re.sub(r'<[^>]+>|[\s.,;:]', '', x).replace('ſ', 's').lower()
changed = 0
for scan, ch in sorted(byscan.items()):
    fn = '%s/tr/OFF73/s%04d.json' % (WORK, scan); p = json.load(open(fn)); L = p['body'].split('\n')
    body = [c for c in ch if c.get('zone') == 'body']
    for c in sorted(body, key=lambda c: -int(c.get('line') or 0)):
        i = int(c.get('line') or 0) - 1; old, new = c.get('old', ''), c.get('new', '')
        if old == '':
            L.insert(i + 1, new)
        elif 0 <= i < len(L) and L[i] == old:
            if new == '': del L[i]
            else: L[i] = new
        elif old in L:
            j = L.index(old)
            if new == '': del L[j]
            else: L[j] = new
        else:
            miss.append((scan, c.get('line'), old[:40])); continue
        kinds[c.get('kind', 'other')] += 1; changed += 1
    for c in ch:
        if c.get('zone') in ('head', 'page', 'catch', 'sig'):
            if (p.get(c['zone']) or '') == c.get('old', '') or c['zone'] == 'catch':
                p[c['zone']] = c.get('new', ''); kinds[c.get('kind', 'other')] += 1; changed += 1
            else: miss.append((scan, c['zone'], c.get('old', '')[:40]))
    p['body'] = '\n'.join(L)
    if write: json.dump(p, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
print('second reading: %d pages, about %d words, %d changes %s; not applied %d %s' % (pages, words, changed, dict(kinds), len(miss), miss[:10]))
# (2) catchword or signature repeated as the last body line
cut = []
for fn in sorted(glob.glob(WORK + '/tr/OFF73/s*.json')):
    p = json.load(open(fn)); L = p.get('body', '').rstrip('\n').split('\n')
    if len(L) < 2: continue
    last = norm(L[-1]); c = norm(p.get('catch') or ''); s = norm(p.get('sig') or '')
    if last and (c or s) and last in {c, s, s + c, c + s}:
        cut.append((p['scan'], L[-1])); p['body'] = '\n'.join(L[:-1])
        if write: json.dump(p, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
print('catchword or signature lines removed from the body: %d' % len(cut), cut[:8])
print('(written)' if write else '(not written)')
