#!/usr/bin/env python3
"""Pufendorf, De statu imperii Germanici, editio posthuma (Berlin 1706; siglum PSI06): the reading images.

Usage: python3 -I tools/transcription/psi06_crop.py [first_leaf last_leaf]

Source: archive.org bub_gb_AksQ4N0BfhYC (Google scan of the copy of the Biblioteca Nazionale Centrale di Firenze,
265 leaves, 0-264), the item's JP2 images (bub_gb_AksQ4N0BfhYC_jp2.zip, unpacked to bub_gb_AksQ4N0BfhYC_jp2/), about 1460 x 2500 px, near bitonal, one page
each, with a grey "Digitized by Google" mark in the lower right corner. Downloaded to
work/pufendorf_statu/ia/bub_gb_AksQ4N0BfhYC/.

For each leaf: ink = pixels darker than 128 whose 21-px neighbourhood is paper (mean above 150), so that the black
edges of the scan drop out; the watermark (grey, above 180) is never ink. The type area: the widest band of columns
with ink in the middle 70 % of the rows (gaps under 40 px joined), then the rows with ink in that band, from the first
to the last block (gaps under 70 px joined) that holds 0.5 % of the band's ink. 30 px of margin all round; no scaling.
Out: work/pufendorf_statu/psi06/img/p<NNNN>.jpg (grayscale, NNNN = the archive.org leaf, 4 digits) and
img/clips.json ({leaf: {box, edge}}); `edge` names an image edge that the type touches (within 6 px): letters may be
lost there in the scan.

Leaf 22 (p. [3], "LECTORI BENEVOLO SALUTEM") loses the first letters of its lines in the gutter. The only such leaf: the
OCR of the Florence copy, compared line by line with the OCR of the Naples copy (bub_gb_isCqvsZmPLkC), shows letters lost
at the gutter on no other page. The Naples copy's image of the same page (page/n22.jpg, in
work/pufendorf_statu/ia/bub_gb_isCqvsZmPLkC/n0022.jpg) is cut the same way to p0022n.jpg, a second image for the readers.
Leaves 79 and 80 are a second photograph of pp. 58-59 (leaves 77 and 78): no image is made for them.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK  # noqa: E402

D = os.path.join(WORK, 'pufendorf_statu')
SRC = os.path.join(D, 'ia', 'bub_gb_AksQ4N0BfhYC', 'bub_gb_AksQ4N0BfhYC_jp2', 'bub_gb_AksQ4N0BfhYC_%04d.jp2')
OUT = os.path.join(D, 'psi06', 'img')
PAD = 30
DUP = {79, 80}   # a second photograph of pp. 58-59 (leaves 77-78): no image
EXTRA = {'p0022n': os.path.join(D, 'ia', 'bub_gb_isCqvsZmPLkC', 'n0022.jpg')}


def box_mean(g, r):
    c = np.cumsum(np.cumsum(np.pad(g, ((1, 0), (1, 0))), 0), 1)
    h, w = g.shape
    y0 = np.clip(np.arange(h) - r, 0, h); y1 = np.clip(np.arange(h) + r + 1, 0, h)
    x0 = np.clip(np.arange(w) - r, 0, w); x1 = np.clip(np.arange(w) + r + 1, 0, w)
    s = c[y1][:, x1] - c[y0][:, x1] - c[y1][:, x0] + c[y0][:, x0]
    return s / ((y1 - y0)[:, None] * (x1 - x0)[None, :])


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


def main():
    a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 264)
    os.makedirs(OUT, exist_ok=True)
    cj = os.path.join(OUT, 'clips.json')
    clips = json.load(open(cj)) if os.path.exists(cj) else {}
    todo = [('p%04d' % n, SRC % n) for n in range(a, b + 1) if n not in DUP]
    todo += [(k, f) for k, f in EXTRA.items() if a <= int(k[1:5]) <= b]
    for key, f in todo:
        if not os.path.exists(f):
            continue
        im = Image.open(f).convert('L')
        g = np.asarray(im, dtype=np.float32)
        h, w = g.shape
        ink = (g < 128) & (box_mean(g, 10) > 150)
        col = ink[int(h * 0.15):int(h * 0.85)].sum(0)
        cr = runs(col > 3, 40)
        if not cr:
            clips[key] = None
            im.save(os.path.join(OUT, key + '.jpg'), quality=90)
            continue
        x0, x1 = max(cr, key=lambda r: r[1] - r[0])
        row = ink[:, x0:x1].sum(1)
        rr = runs(row > 2, 70)
        tot = row.sum()
        keep = [r for r in rr if row[r[0]:r[1]].sum() >= 0.005 * tot and r[1] - r[0] >= 8] or rr
        y0, y1 = min(r[0] for r in keep), max(r[1] for r in keep)
        edge = [e for e, t in (('left', x0 <= 6), ('right', x1 >= w - 6), ('top', y0 <= 6), ('bottom', y1 >= h - 6)) if t]
        box = [max(0, x0 - PAD), max(0, y0 - PAD), min(w, x1 + PAD), min(h, y1 + PAD)]
        clips[key] = {'box': box, 'edge': edge}
        im.crop(box).save(os.path.join(OUT, key + '.jpg'), quality=90)
    json.dump(clips, open(cj, 'w'), indent=0)
    print(len([k for k in clips if clips[k]]), 'pages cut;', 'edge:', {k: v['edge'] for k, v in clips.items() if v and v['edge']})


if __name__ == '__main__':
    main()
