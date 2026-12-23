# ken_common.py: shared helpers of the ken_* scripts (Kennett's Pufendorf, The Law of Nature and Nations, 5th ed. London 1749,
# siglum K49; work folder work/djng_en). Pages: work/djng_en/pages.json (ken_pages.py) and the checked page files
# work/djng_en/tr/K49c/s<NNNN>.json (ken_apply_check.py).
import json, os, re, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'djng_en')
TR = os.path.join(W, 'tr', 'K49c')
IA = os.path.join(W, 'ia')
ED = 'pufendorf-de-jure-naturae-1688'
EDDIR = os.path.join(ROOT, 'editions', ED)
I49 = 'bim_eighteenth-century_the-law-of-nature-and-na_pufendorf-samuel-freih_1749'
I29 = ['bim_eighteenth-century_of-the-law-of-nature-and_pufendorf-samuel-freih_1729', 'oflawofnaturenat00pufe']
I17 = 'bim_eighteenth-century_of-the-law-of-nature-and_pufendorf-samuel-freih_1717'
PARTS = ('title', 'dedication', 'preface', 'discourse-contents', 'discourse', 'advertisement', 'text')

def printed(counted):
    """The page number printed on a counted page of the work: 232 is "232[240]", 233-520 run 8 ahead, 521-528 are bracketed
    "[521]"-"[528]", 529-667 as counted, 668-879 run 4 ahead (667 is followed by 672)."""
    c = int(counted)
    if c == 232: return '232[240]'
    if 233 <= c <= 520: return str(c + 8)
    if 521 <= c <= 528: return '[%d]' % c
    if 668 <= c: return str(c + 4)
    return str(c)

def pages(parts=PARTS):
    """The kept pages of the given parts, in reading order (front matter by scan, discourse and work by counted page),
    each the record of pages.json with the page file under 'p'."""
    P = [r for r in json.load(open(os.path.join(W, 'pages.json'))) if r['keep'] and r['part'] in parts]
    rank = {x: i for i, x in enumerate(PARTS)}
    P.sort(key=lambda r: (rank[r['part']], int(r['page']) if r['page'] and r['part'] in ('discourse', 'text') else r['scan']))
    for r in P:
        fn = os.path.join(TR, 's%04d.json' % r['scan'])
        r['p'] = json.load(open(fn, encoding='utf-8')) if os.path.exists(fn) else None
    return P

def nfc(s): return unicodedata.normalize('NFC', s)

def fold(w):
    """a word folded for comparison with OCR: lower case, long s and f as s, u and v, i and j, æ and œ as e, letters only"""
    w = nfc(w).lower().replace('ſ', 's').replace('f', 's').replace('v', 'u').replace('j', 'i')
    w = w.replace('æ', 'e').replace('œ', 'e')
    return ''.join(c for c in unicodedata.normalize('NFD', w) if 'a' <= c <= 'z')

def strip_markup(s):
    """page-file text to plain text: markers, italics and note calls out, line-end hyphens joined, lines joined by a space"""
    s = re.sub(r'<<[^>\n]*>>', '\n', s)
    s = re.sub(r'\[\^[^\]\n]{1,4}\]', ' ', s)
    s = re.sub(r'</?i>', '', s)
    s = re.sub(r'(\w)-\n(\w)', r'\1\2', s)
    return re.sub(r'\s+', ' ', s).strip()

def words(s):
    return [w for w in re.findall(r"[^\s—–]+", s)]
