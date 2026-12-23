# ken_measure.py: how much of Kennett's Pufendorf (1749, siglum K49) is text and how much is notes. For each kept page of
# the work and of Barbeyrac's discourse (work/djng_en/pages.json), reads the leaf (work/djng_en/raw/K49/n<leaf>.jpg), the
# zones of work/djng_en/img/K49/clips.json (ken_crop.py) and the OCR lines of the 1749 item (work/djng_en/ia/<id>/
# leaves.json, ken_ocr.py), and splits the type area into three bands:
#   text: from the head to the end of the last two-column zone (headings and the chapters' contents lists included);
#   author's notes: from there to the long black rule (the work) or to the foot;
#   notes below the rule: Barbeyrac's notes (the work), or the discourse's notes (Barbeyrac's own).
# The rule is the first band of 7 rows below the end of the last column zone (less 60 px) that holds an unbroken run of
# pixels darker than 150 over half the type width. Where no rule is found, all notes count as the author's. Heights are
# in pixels of the leaf; a page-equivalent is the share of a band in the summed heights, times the pages. Words: the OCR
# tokens with a letter on each page; the words per pixel of height of each band are fitted over all pages (least
# squares), and each band's words are its height times that rate. The catchword and signature line is left out of the
# heights.
# Writes work/djng_en/measure.json (one record per page and the totals) and prints the totals. Run with python3 -I.
import json, os, sys, re
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'djng_en')
ID = 'bim_eighteenth-century_the-law-of-nature-and-na_pufendorf-samuel-freih_1749'
WORD = re.compile(r'[A-Za-zſ]')

def longest(b):
    """Longest run of True in a 1-D bool array."""
    if not b.any(): return 0
    d = np.diff(np.concatenate(([0], b.astype(np.int8), [0])))
    return int((np.flatnonzero(d == -1) - np.flatnonzero(d == 1)).max())

def rule_row(g, area, start):
    """The first row from start where a band of 7 rows holds an unbroken dark run over half the type width (the rule
    can be tilted across several rows; a line of type has gaps between its letters)."""
    x0, x1, y0, y1 = area
    dark = g[:, x0:x1] < 150
    for y in range(max(y0, start), y1 - 7):
        if dark[y:y + 7].any(0).sum() < 0.5 * (x1 - x0): continue
        if longest(dark[y:y + 7].any(0)) >= 0.5 * (x1 - x0): return y + 3
    return None

def main():
    pages = [r for r in json.load(open(os.path.join(D, 'pages.json'))) if r['keep'] and r['part'] in ('text', 'discourse')]
    clips = json.load(open(os.path.join(D, 'img', 'K49', 'clips.json')))
    ocr = {x['leaf']: x for x in json.load(open(os.path.join(D, 'ia', ID, 'leaves.json')))}
    out = []
    for r in pages:
        c = clips.get(str(r['scan']))
        if not c or not c.get('area'): continue
        x0, x1, y0, y1 = c['area']
        cols = [z for z in c['zones'] if z[0] == 'cols']
        g = np.asarray(Image.open(os.path.join(D, 'raw', 'K49', 'n%d.jpg' % r['leaf'])).convert('L'), dtype=np.float32)
        colend = cols[-1][2] if cols else None
        rule = rule_row(g, c['area'], (colend or y0) - 60) if colend else None
        # the foot line (catchword, signature): the last ink run of the type area if it is under 60 px and stands apart
        foot = y1
        rows = ((g[y0:y1, x0:x1] < 110).sum(1) > 3)
        idx = np.flatnonzero(rows)
        if len(idx):
            gaps = np.flatnonzero(np.diff(idx) > 25)
            if len(gaps) and idx[-1] - idx[gaps[-1] + 1] < 60: foot = y0 + idx[gaps[-1]] + 1
        t_end = colend if colend else foot
        a_end = max(rule, t_end) if rule else foot
        h = {'text': max(0, t_end - y0), 'author': max(0, a_end - t_end) if colend else 0,
             'below': max(0, foot - max(rule, t_end)) if rule else 0}
        h = {k: int(v) for k, v in h.items()}; foot = int(foot)
        # words on the page: OCR tokens with a letter, all lines
        x = ocr.get(r['leaf'])
        nw = sum(1 for l in x['lines'] for t in l[0].split() if WORD.search(t)) if x else 0
        out.append({'leaf': r['leaf'], 'scan': r['scan'], 'part': r['part'], 'page': r['page'], 'cols': bool(cols),
                    'rule': int(rule) if rule else None, 'height': h, 'ocr_words': nw})
    tot = {}
    K = ('text', 'author', 'below')
    for part in ('text', 'discourse'):
        rs = [o for o in out if o['part'] == part]
        H = {k: sum(o['height'][k] for o in rs) for k in K}
        full = sum(H.values())
        # words per pixel of height in each band, fitted over the pages (least squares, no intercept)
        X = np.array([[o['height'][k] for k in K] for o in rs], float); y = np.array([o['ocr_words'] for o in rs], float)
        cols = [i for i in range(3) if X[:, i].sum() > 0]
        coef = np.zeros(3); coef[cols] = np.linalg.lstsq(X[:, cols], y, rcond=None)[0]
        tot[part] = {'pages': len(rs), 'no_columns': sum(1 for o in rs if not o['cols']),
                     'with_rule': sum(1 for o in rs if o['rule']), 'height': H, 'ocr_words': int(y.sum()),
                     'words_per_px': {k: round(float(coef[i]), 3) for i, k in enumerate(K)},
                     'words': {k: int(round(coef[i] * H[k], -3)) for i, k in enumerate(K)},
                     'page_equivalents': {k: round(len(rs) * v / max(1, full), 1) for k, v in H.items()}}
    json.dump({'pages': out, 'totals': tot}, open(os.path.join(D, 'measure.json'), 'w'), indent=0)
    print(json.dumps(tot, indent=1))

if __name__ == '__main__':
    main()
