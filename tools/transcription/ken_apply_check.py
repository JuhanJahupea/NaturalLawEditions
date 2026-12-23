# ken_apply_check.py: the second reader's corrections (work/djng_en/tr/K49_check/<batch>-check.json, Claude Opus,
# tools/transcription/CHECK_PROMPT_KEN.md) applied to the first reader's pages of Kennett's Pufendorf, 1749 (siglum K49;
# work/djng_en/tr/K49/s<NNNN>.json, Claude Sonnet). The first reader's files are left as they are; the checked pages are written
# to work/djng_en/tr/K49c/s<NNNN>.json, so a rerun starts again from the first reading.
# Rules (as hoc_apply_check.py): a body line is replaced only where it still reads as the reader's "old" (at its line, also with
# accents aside, or once elsewhere on the page); an empty "new" deletes the line; an empty "old" inserts a line after the given
# one; head, page, sig and kind are changed where they still read as "old" (catch always); a "notes" or "bnotes" list replaces
# that field. The changes of a page are applied from its last line up, so the line numbers of the log hold.
# Prints the counts and the changes that could not be applied. Run with python3 -I.
import collections, glob, json, os, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = os.path.join(ROOT, 'work', 'djng_en', 'tr')
SRC, CHK, OUT = (os.path.join(D, x) for x in ('K49', 'K49_check', 'K49c'))
nfc = lambda x: unicodedata.normalize('NFC', x)
bare = lambda x: ''.join(c for c in unicodedata.normalize('NFD', x) if not unicodedata.combining(c))

def apply_lines(L, ch, scan, kinds, miss):
    n = 0
    for c in sorted(ch, key=lambda c: -int(c.get('line') or 0)):
        i = int(c.get('line') or 0) - 1; old, new = c.get('old', ''), c.get('new', '')
        if old == '':
            L.insert(i + 1, new)
        else:
            here = 0 <= i < len(L) and (nfc(L[i]) == nfc(old) or bare(L[i]) == bare(old))
            if not here and [nfc(x) for x in L].count(nfc(old)) != 1:
                miss.append((scan, c.get('line'), old[:50])); continue
            j = i if here else [nfc(x) for x in L].index(nfc(old))
            if new == '': del L[j]
            else: L[j] = new
        kinds[c.get('kind', 'other')] += 1; n += 1
    return n

def main():
    os.makedirs(OUT, exist_ok=True)
    kinds = collections.Counter(); miss = []; pages = changed = words = 0; lists = collections.Counter()
    byscan = collections.defaultdict(list); full = collections.defaultdict(dict); remark = {}
    for f in sorted(glob.glob(os.path.join(CHK, '*.json'))):
        for pg in json.load(open(f, encoding='utf-8'))['pages']:
            s = int(pg['scan']); pages += 1; words += int(pg.get('words') or 0)
            byscan[s] += pg.get('changes', [])
            for k in ('notes', 'bnotes'):
                if k in pg: full[s][k] = pg[k]
            if pg.get('remark'): remark[s] = pg['remark']
    done = 0
    for fn in sorted(glob.glob(os.path.join(SRC, 's*.json'))):
        p = json.load(open(fn, encoding='utf-8')); s = int(p['scan'])
        ch = byscan.get(s, [])
        L = p['body'].split('\n')
        changed += apply_lines(L, [c for c in ch if c.get('zone') == 'body'], s, kinds, miss)
        p['body'] = '\n'.join(L)
        for c in ch:
            z = c.get('zone')
            if z in ('head', 'page', 'catch', 'sig', 'kind'):
                if nfc(p.get(z) or '') == nfc(c.get('old', '')) or z == 'catch':
                    p[z] = c.get('new', ''); kinds[c.get('kind', 'other')] += 1; changed += 1
                else: miss.append((s, z, (c.get('old') or '')[:50]))
            elif z not in ('body',): miss.append((s, z, 'unknown zone'))
        for k, v in full.get(s, {}).items():
            p[k] = v; lists[k] += 1
        p['checked'] = s in byscan or s in full
        if s in remark: p['check_remark'] = remark[s]
        with open(os.path.join(OUT, os.path.basename(fn)), 'w', encoding='utf-8') as f: json.dump(p, f, ensure_ascii=False)
        done += 1
    print('K49 second reading: %d pages logged, %d page files, about %d words; %d changes %s; lists replaced %s; not applied %d'
          % (pages, done, words, changed, dict(kinds), dict(lists), len(miss)))
    for m in miss: print('  not applied:', m)

if __name__ == '__main__':
    main()
