# ken_pages.py: the map of the 1749 film (siglum K49) for the English layer of Pufendorf's De jure naturae et gentium
# (Kennett's translation, The Law of Nature and Nations, London 1749, the fifth edition; work folder work/djng_en, prefix ken_).
# Reads the OCR by leaf (work/djng_en/ia/<id>/leaves.json, written by ken_ocr.py) and writes work/djng_en/pages.json:
# one record per leaf: leaf (0-based, archive.org page/n<leaf>), scan (= leaf + 1, the image number p<NNNN>.jpg),
# part, page (the printed page, "" where the print has none), keep (false for the worse of two shots of the same opening),
# twin (the other shot), ocrq (share of OCR tokens that look like words), head (the page number the OCR reads in the head).
#
# The film shoots 46 openings twice (leaves k, k+1 and again k+2, k+3). The twins are found by 8-letter sequences
# (overlap > 0.5 of the smaller set within 4 leaves). Of two twins the one with the higher ocrq is kept: a reshot leaf is
# often the sharper, but not always. The parts are set by leaf from contact sheets (checked by eye, 2026-12-23).
# Run with python3 -I (the input is downloaded data).
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'djng_en')
ID = 'bim_eighteenth-century_the-law-of-nature-and-na_pufendorf-samuel-freih_1749'

# part: (first leaf, last leaf, label, first printed page or None, roman?)
PARTS = [
    (0, 0, 'title', None),
    (1, 1, 'blank', None),            # verso of the title, library stamp
    (2, 3, 'dedication', None),       # to Sir William Lee, signed J. Barrow
    (4, 5, 'preface', None),          # Kennett's preface, with Barrow's paragraph at the end
    (6, 7, 'discourse-contents', None),
    (8, 86, 'discourse', 1),          # Barbeyrac's prefatory discourse, pp. 1-75
    (87, 87, 'advertisement', None),  # only the notes below the black line are Barbeyrac's
    (88, 99, 'contents', None),       # THE CONTENTS, 12 pages
    (100, 1062, 'text', 1),           # Books I-VIII, pp. 1-882
    (1063, 1090, 'index', None),      # the two indexes and the end of the film
]

def toks(x):
    return ' '.join(l[0] for l in x['lines']).split()

def ocrq(x):
    t = toks(x)
    if not t: return 0.0
    good = sum(1 for w in t if re.fullmatch(r"[A-Za-zſæœÆŒ'’]{2,}[.,;:?!)]*", w))
    return round(good / len(t), 3)

def shingles(x):
    t = re.sub(r'[^a-z]+', '', ' '.join(toks(x)).replace('ſ', 's').lower())
    return {t[i:i + 8] for i in range(len(t) - 8)}

def head_number(x):
    """The page number in the head: the first line of the leaf (by its top) that has 15 characters or more, in the top
    14 % of the OCR's frame; a number of 1-3 figures at either end of it (I, l, O, S, $ read as figures)."""
    h = x['h'] or 1
    for l in sorted(x['lines'], key=lambda l: l[2]):
        if l[2] > 0.14 * h: break
        if len(l[0]) < 15: continue
        s = l[0].strip(' .,;:|-—*')
        m = re.match(r'^([0-9IlOS$]{1,3})\b', s) or re.search(r'\b([0-9IlOS$]{1,3})$', s)
        if m:
            u = m.group(1).replace('I', '1').replace('l', '1').replace('O', '0').replace('S', '5').replace('$', '8')
            if any(c.isdigit() for c in m.group(1)): return int(u)
        return None
    return None

def build():
    L = json.load(open(os.path.join(D, 'ia', ID, 'leaves.json'), encoding='utf-8'))
    S = [shingles(x) for x in L]
    Q = [ocrq(x) for x in L]
    twin = {}
    for i in range(len(L)):
        for j in range(max(0, i - 4), i):
            a, b = S[i], S[j]
            if len(a) > 200 and len(b) > 200 and len(a & b) / min(len(a), len(b)) > 0.5:
                twin[i], twin[j] = j, i
    # one leaf in 456/458 and 511/513 is a poor shot: its sequences are few, so the overlap test can fail; pair them too
    for a, b in ((456, 458), (511, 513)):
        twin.setdefault(a, b); twin.setdefault(b, a)
    out = []
    for first, last, part, p0 in PARTS:
        page = p0
        for leaf in range(first, last + 1):
            x = L[leaf]
            t = twin.get(leaf)
            keep = True
            if t is not None:
                keep = (Q[leaf], -leaf) > (Q[t], -t) if Q[leaf] != Q[t] else leaf > t
                # the first shot of a pair takes the page; the second repeats it
            rec = {'leaf': leaf, 'scan': leaf + 1, 'part': part, 'page': '', 'keep': keep, 'twin': t, 'ocrq': Q[leaf],
                   'head': head_number(x)}
            out.append(rec)
    # printed pages: the parts with a first page number count the distinct openings in leaf order
    for first, last, part, p0 in PARTS:
        if p0 is None: continue
        page, seen = p0, {}
        for leaf in range(first, last + 1):
            r = out[leaf]; t = r['twin']
            if t is not None and t < leaf:
                r['page'] = out[t]['page']
                continue
            r['page'] = str(page); page += 1
        # fix the order of twin pairs: leaves k, k+1, k+2, k+3 where k+2 repeats k and k+3 repeats k+1
    return out

if __name__ == '__main__':
    P = build()
    json.dump(P, open(os.path.join(D, 'pages.json'), 'w', encoding='utf-8'), indent=0)
    from collections import Counter
    kept = [r for r in P if r['keep']]
    print('leaves', len(P), 'kept', len(kept), 'twins', sum(1 for r in P if r['twin'] is not None))
    for part in Counter(r['part'] for r in P):
        rs = [r for r in kept if r['part'] == part]
        pages = [r['page'] for r in rs if r['page']]
        print(part, len(rs), 'leaves kept;', ('pp. %s-%s' % (pages[0], pages[-1])) if pages else '')
    bad = [(r['leaf'], r['page'], r['head']) for r in P if r['page'] and r['head'] is not None and str(r['head']) != r['page']]
    agree = sum(1 for r in P if r['page'] and r['head'] is not None and str(r['head']) == r['page'])
    print('head numbers agree', agree, 'differ', len(bad))
    print(bad[:80])
