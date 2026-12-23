# djn_apply_check.py [--write]: the second reader's corrections (work/djng/tr/DJN88_check/*.json, CHECK_PROMPT_DJN.md) applied to
# the page files of Pufendorf, De jure naturae et gentium (Amsterdam 1688; siglum DJN88; work/djng/tr/DJN88). The first reading
# is kept in work/djng/tr/DJN88_first.
#  - Rules of psi_apply_check.py: a body line is replaced only where it still reads as the reader's "old" (at its line, also with
#    accents aside, or once elsewhere on the page); an empty "new" deletes the line; an empty "old" inserts a line after the
#    given one; head, page, catch, sig and kind are changed where they still read as "old" (catch always).
#  - Dropped: changes that only move a space around punctuation (before , . ; : ? ! or after , ; :). The readers differ on the
#    space the print sets before ; : ? (decision 2026-12-23: the data step removes it everywhere), so these changes do not
#    touch the reading text.
#  - The italic ſs ligature: some readers wrote "ß", some "ſs". The page files get "ſs" everywhere (as fix_suarez.py).
# A page is marked "checked" once done, so a second run changes nothing. Without --write it only counts.
import os, json, glob, sys, collections, unicodedata, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
nfc = lambda x: unicodedata.normalize('NFC', x)
bare = lambda x: ''.join(c for c in unicodedata.normalize('NFD', x) if not unicodedata.combining(c))
D = os.path.join(WORK, 'djng', 'tr')
write = '--write' in sys.argv

def spaced(s):
    """The line with the spaces around punctuation set as the data step sets them."""
    s = re.sub(r'\s+([,.;:?!])', r'\1', s.replace('ß', 'ſs'))
    s = re.sub(r'([,;:])\s*', r'\1 ', s)
    return re.sub(r'\s+', ' ', s).strip()

kinds = collections.Counter(); words = pages = changed = dropped = 0; miss = []; byscan = collections.defaultdict(list)
for f in sorted(glob.glob(os.path.join(D, 'DJN88_check', '*.json'))):
    for pg in json.load(open(f))['pages']:
        pages += 1; words += int(pg.get('words') or 0)
        for c in pg.get('changes', []):
            if c.get('zone') == 'body' and c.get('old') and c.get('new') and spaced(c['old']) == spaced(c['new']): dropped += 1; continue
            byscan[int(pg['scan'])].append(c)

def apply_lines(L, ch, scan):
    n = 0
    for c in sorted(ch, key=lambda c: -int(c.get('line') or 0)):
        i = int(c.get('line') or 0) - 1; old, new = c.get('old', ''), c.get('new', '')
        if old == '': L.insert(i + 1, new)
        else:
            here = 0 <= i < len(L) and (nfc(L[i]) == nfc(old) or bare(L[i]) == bare(old) or spaced(L[i]) == spaced(old))
            if not here and [nfc(x) for x in L].count(nfc(old)) != 1: miss.append((scan, c.get('line'), old[:40])); continue
            j = i if here else [nfc(x) for x in L].index(nfc(old))
            if new == '': del L[j]
            else: L[j] = new
        kinds[c.get('kind', 'other')] += 1; n += 1
    return n

lig = 0
for scan, ch in sorted(byscan.items()):
    fn = os.path.join(D, 'DJN88', 's%04d.json' % scan)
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
# the ſs ligature, on every page
for fn in sorted(glob.glob(os.path.join(D, 'DJN88', 's*.json'))):
    p = json.load(open(fn)); t = json.dumps(p, ensure_ascii=False)
    if 'ß' in t:
        lig += t.count('ß'); p = json.loads(t.replace('ß', 'ſs'))
        if write: json.dump(p, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
print('second reading: %d pages, about %d words, %d changes applied %s; %d spacing-only changes dropped; not applied %d %s; ß -> ſs %d'
      % (pages, words, changed, dict(kinds), dropped, len(miss), miss[:20], lig))
