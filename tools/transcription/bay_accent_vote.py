# bay_accent_vote.py [--write] VOL...: a vote on the second reader's accent changes in the Bayle volumes (work/tr/<VOL>_check/*.json).
# A change that differs from the line it replaces only in accents is set against the Internet Archive OCR of the same scan
# (work/scans/ocr/<VOL>_hocr_*.txt.gz; the OCR has extra leaves that drift through a volume, so the OCR page is the one of OCR
# pages scan - 3 to scan + 6 that shares most words with the page file). Where the OCR has the first reading's form of a changed word and not the second
# reader's, the first reading and the OCR agree against the second reader: the change is moved from "changes" to "rejected"
# with the OCR forms, and the page file keeps its first reading. Run before apply_check_praedae.py. Prints the counts.
import os, sys, re, json, gzip, glob, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
write = '--write' in sys.argv
bare = lambda x: ''.join(c for c in unicodedata.normalize('NFD', x) if not unicodedata.combining(c))
norm = lambda w: unicodedata.normalize('NFC', w).replace('ſ', 's').replace('f', 's').lower()
words = lambda s: re.findall(r'\w+', re.sub(r'<[^>]+>', '', s))
for VOL in [a for a in sys.argv[1:] if not a.startswith('--')]:
    text = gzip.open('%s/scans/ocr/%s_hocr_searchtext.txt.gz' % (WORK, VOL), 'rt').read()
    idx = json.load(gzip.open('%s/scans/ocr/%s_hocr_pageindex.json.gz' % (WORK, VOL), 'rt'))
    pages = [text[a:b] for a, b, *_ in idx]
    def best(scan, body):
        g = {norm(w) for w in words(body) if len(w) >= 5}
        cand = [i for i in range(scan - 3, scan + 7) if 0 <= i < len(pages)]
        return max(cand, key=lambda i: len(g & {norm(w) for w in words(pages[i])}))
    kept = rej = 0
    for f in sorted(glob.glob('%s/tr/%s_check/*.json' % (WORK, VOL))):
        log = json.load(open(f))
        for pg in log['pages']:
            scan = int(pg['scan'])
            body = json.load(open('%s/tr/%s/s%04d.json' % (WORK, VOL, scan))).get('body', '')
            ocr = [norm(w) for w in words(pages[best(scan, body)])]
            keep = []
            for c in pg.get('changes', []):
                o, n = c.get('old', ''), c.get('new', '')
                if c.get('zone') != 'body' or not o or not n or o == n or bare(o) != bare(n):
                    keep.append(c); continue
                ow, nw = words(o), words(n)
                diff = [(x, y) for x, y in zip(ow, nw) if x != y]
                against = [(x, y) for x, y in diff if norm(x) in ocr and norm(y) not in ocr and norm(x) != norm(y)]
                if diff and len(against) == len(diff):
                    c = dict(c, vote='OCR has ' + ', '.join(x for x, y in against))
                    pg.setdefault('rejected', []).append(c); rej += 1
                else:
                    keep.append(c); kept += 1
            pg['changes'] = keep
        if write: json.dump(log, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%s accent changes kept %d, rejected %d' % (VOL, kept, rej))
