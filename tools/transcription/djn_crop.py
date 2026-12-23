#!/usr/bin/env python3
"""Pufendorf, De jure naturae et gentium (Amsterdam 1688; siglum DJN88): reading images.

Usage: python3 -I tools/transcription/djn_crop.py [first_leaf last_leaf]

Source: the Carnegie facsimile of 1934 (vol. I, the 1688 edition photographed from the British Museum copy),
Digital Library of India scan of the Kansas City Public Library copy, archive.org in.ernet.dli.2015.88506.
The item's PDF holds one bitonal page image per leaf (3418 x 5256 px, 600 ppi, CCITT); PDF page = leaf + 1.

For each leaf: the type area is found from the ink (columns with ink in the middle 70 % of the rows, gaps
under 60 px joined, the widest band; then the rows with ink in that band, gaps under 90 px joined, blocks that
hold at least 0.3 % of the band's ink). The type area is cut in two at the blank row band nearest its middle,
so that no printed line is split. Each half is scaled by 0.55 (Lanczos, to grayscale) and saved as
work/djng/img/p<NNNN>a.jpg (upper half) and p<NNNN>b.jpg (lower half); NNNN = the leaf, 4 digits.
The boxes are kept in work/djng/img/clips.json.
"""
import json
import os
import sys

import numpy as np
import pymupdf
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK  # noqa: E402

D = os.path.join(WORK, 'djng')
PDF = os.path.join(D, 'ia', 'in.ernet.dli.2015.88506', 'dli88506.pdf')
OUT = os.path.join(D, 'img')
SCALE = 0.55
PAD = 24


def runs(mask, gap):
    idx = np.flatnonzero(mask)
    if not len(idx):
        return []
    out = [[idx[0], idx[0]]]
    for i in idx[1:]:
        if i - out[-1][1] <= gap:
            out[-1][1] = i
        else:
            out.append([i, i])
    return [(int(s), int(e) + 1) for s, e in out]


def leaf_image(doc, leaf):
    page = doc[leaf]
    xref = page.get_images()[0][0]
    pix = pymupdf.Pixmap(doc, xref)
    if pix.n != 1:
        pix = pymupdf.Pixmap(pymupdf.csGRAY, pix)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    return a


def cut(a):
    ink = a < 128
    h, w = ink.shape
    col = ink[int(h * .15):int(h * .85)].sum(0)
    cr = runs(col > 3, 60)
    if not cr:
        return None
    x0, x1 = max(cr, key=lambda r: r[1] - r[0])
    row = ink[:, x0:x1].sum(1)
    rr = runs(row > 2, 90)
    tot = row.sum()
    keep = [r for r in rr if row[r[0]:r[1]].sum() >= 0.003 * tot and r[1] - r[0] >= 8] or rr
    y0, y1 = min(r[0] for r in keep), max(r[1] for r in keep)
    # the gap between two lines nearest the middle of the type area: the lines are set close, so ascenders and
    # descenders leave no blank row; the gap is a local minimum of the row profile (smoothed over 9 rows, lowest
    # within 35 rows either way) under 15 % of the profile's 90th percentile
    sm = np.convolve(row.astype(float), np.ones(9) / 9, mode='same')
    thr = 0.15 * np.percentile(sm[y0:y1], 90)
    mid = (y0 + y1) / 2
    lo, hi = int(mid - (y1 - y0) * 0.18), int(mid + (y1 - y0) * 0.18)
    cand = [r for r in range(lo, hi) if sm[r] < thr and sm[r] == sm[max(0, r - 35):r + 36].min()]
    split = int(min(cand, key=lambda r: abs(r - mid))) if cand else None
    return {'box': [int(x0), int(y0), int(x1), int(y1)], 'split': split}


def save(a, box, path):
    x0, y0, x1, y1 = box
    h, w = a.shape
    x0, y0 = max(0, x0 - PAD), max(0, y0 - PAD)
    x1, y1 = min(w, x1 + PAD), min(h, y1 + PAD)
    im = Image.fromarray(a[y0:y1, x0:x1]).convert('L')
    im = im.resize((max(1, int(im.width * SCALE)), max(1, int(im.height * SCALE))), Image.LANCZOS)
    im.save(path, quality=88)


def main():
    a_, b_ = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (74, 1011)
    os.makedirs(OUT, exist_ok=True)
    cj = os.path.join(OUT, 'clips.json')
    clips = json.load(open(cj)) if os.path.exists(cj) else {}
    doc = pymupdf.open(PDF)
    for leaf in range(a_, b_ + 1):
        a = leaf_image(doc, leaf)
        c = cut(a)
        if c is None:
            clips[str(leaf)] = None
            continue
        x0, y0, x1, y1 = c['box']
        if c['split']:
            sp, ov = c['split'], 10
        else:
            # no clear gap near the middle (skewed lines): the halves overlap by about one line
            sp, ov = (y0 + y1) // 2, 70
            c['overlap'] = True
        save(a, [x0, y0, x1, sp - PAD + ov], os.path.join(OUT, 'p%04da.jpg' % leaf))
        save(a, [x0, sp + PAD - ov, x1, y1], os.path.join(OUT, 'p%04db.jpg' % leaf))
        clips[str(leaf)] = c
    json.dump(clips, open(cj, 'w'), indent=0)
    print(len([k for k in clips if clips[k]]), 'leaves cut;',
          len([k for k in clips if clips[k] and clips[k]['split'] is None]), 'without a blank band near the middle')


if __name__ == '__main__':
    main()
