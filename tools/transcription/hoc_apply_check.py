# hoc_apply_check.py [--write] [VOL ...]: the second reader's corrections (work/hutcheson_occasional/tr/<VOL>_check/*.json,
# CHECK_PROMPT_HOC.md) applied to the page files of rank 41 (Hutcheson's occasional writings; work/hutcheson_occasional/tr/<VOL>,
# sigla HLC29, HDJ25, HBL35, HCP35), by the rules of psi_apply_check.py: a body line is replaced only where it still reads as
# the reader's "old" (at its line, also with accents aside, or once elsewhere on the page); an empty "new" deletes the line; an
# empty "old" inserts a line after the given one; head, page, catch, sig and kind are changed where they still read as "old"
# (catch always); a "notes" list replaces the footnotes, a "margin" list the side notes (the source pages MAN25, INQ25 of
# CHECK_PROMPT_HOC_SRC.md). A page is marked "checked" once done, so a second run changes nothing.
# Without --write it only counts.
import os, json, glob, sys, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
nfc = lambda x: unicodedata.normalize('NFC', x)
bare = lambda x: ''.join(c for c in unicodedata.normalize('NFD', x) if not unicodedata.combining(c))
D = os.path.join(WORK, 'hutcheson_occasional', 'tr')
write = '--write' in sys.argv
VOLS = [a for a in sys.argv[1:] if not a.startswith('--')] or ['HLC29', 'HDJ25', 'HBL35', 'HCP35']

def apply_lines(L, ch, scan, kinds, miss):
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

for vol in VOLS:
    kinds = collections.Counter(); words = pages = changed = 0; miss = []
    byscan = collections.defaultdict(list); notes = {}; margins = {}
    for f in sorted(glob.glob(os.path.join(D, vol + '_check', '*.json'))):
        for pg in json.load(open(f, encoding='utf-8'))['pages']:
            pages += 1; words += int(pg.get('words') or 0); byscan[int(pg['scan'])] += pg.get('changes', [])
            if 'notes' in pg: notes[int(pg['scan'])] = pg['notes']
            if 'margin' in pg: margins[int(pg['scan'])] = pg['margin']
    for scan in sorted(set(byscan) | set(notes) | set(margins)):
        ch = byscan.get(scan, [])
        fn = os.path.join(D, vol, 's%04d.json' % scan)
        if not os.path.exists(fn): miss.append((scan, 'no page file')); continue
        p = json.load(open(fn, encoding='utf-8'))
        if p.get('checked'): continue
        L = p['body'].split('\n')
        changed += apply_lines(L, [c for c in ch if c.get('zone') == 'body'], scan, kinds, miss)
        p['body'] = '\n'.join(L)
        for c in ch:
            z = c.get('zone')
            if z in ('head', 'page', 'catch', 'sig', 'kind'):
                if (p.get(z) or '') == c.get('old', '') or z == 'catch': p[z] = c.get('new', ''); kinds[c.get('kind', 'other')] += 1; changed += 1
                else: miss.append((scan, z, c.get('old', '')[:40]))
        if scan in notes: p['notes'] = notes[scan]; kinds['notes'] += 1
        if scan in margins: p['margin'] = margins[scan]; kinds['margin'] += 1
        p['checked'] = True
        if write: json.dump(p, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
    print('%s second reading: %d pages, about %d words, %d changes %s; not applied %d %s' % (vol, pages, words, changed, dict(kinds), len(miss), miss[:10]))
