#!/usr/bin/env python3
"""Cut two-column folio page images into four reading images.

For each page: find the gutter (the emptiest vertical band between 38% and
62% of the width), split the page there into a left and a right column
(each with its outer margin and side notes), and cut each column at the
emptiest row between 44% and 56% of its height, so that no text line is
cut. Writes <out>/p<NNNN>_<c>.jpg with c = a (left, top), b (left, bottom),
c (right, top), d (right, bottom), greyscale, and <out>/cuts.json.

Pages set in one column (title pages, dedications, prefaces) are cut
into two images only: a (top) and b (bottom), full width, at the emptiest
row between 44% and 56%. --single takes their numbers. --fix n:g:c sets
the gutter and the cut by hand, as fractions of the width and height.

Usage: crop_quarters.py <in dir with nNNNN.jpg> <out dir>
                        [--single n,n,...] [--fix n:g:c ...] [--only n,n,...]
"""
import json
import os
import sys

from PIL import Image


def smooth(v, k):
    out = []
    s = sum(v[:k])
    for i in range(len(v)):
        out.append(s)
        if i + k < len(v):
            s += v[i + k] - v[i]
    return out


def ink_cols(im, y0, y1):
    w, h = im.size
    px = im.load()
    cols = [0] * w
    for x in range(w):
        c = 0
        for y in range(y0, y1, 4):
            if px[x, y] < 128:
                c += 1
        cols[x] = c
    return cols


def ink_rows(im, x0, x1):
    w, h = im.size
    px = im.load()
    rows = [0] * h
    for y in range(h):
        c = 0
        for x in range(x0, x1, 3):
            if px[x, y] < 128:
                c += 1
        rows[y] = c
    return rows


def cut_single(path):
    im = Image.open(path).convert('L')
    w, h = im.size
    small = im.resize((w // 2, h // 2))
    sw, sh = small.size
    rows = smooth(ink_rows(small, 0, sw), 4)
    a, b = int(sh * 0.44), int(sh * 0.56)
    gy = min(range(a, b), key=lambda y: rows[y]) + 2
    return im, gy * 2


def cut_page(path, fix=None):
    im = Image.open(path).convert('L')
    w, h = im.size
    if fix:
        g, c = fix
        return im, int(w * g), {'L': int(h * c), 'R': int(h * c)}
    small = im.resize((w // 2, h // 2))
    sw, sh = small.size
    cols = smooth(ink_cols(small, int(sh * 0.08), int(sh * 0.95)), 12)
    lo, hi = int(sw * 0.38), int(sw * 0.62)
    gx = min(range(lo, hi), key=lambda x: cols[x])
    med = sorted(cols[lo:hi])[(hi - lo) // 2]
    lim = cols[gx] + 0.15 * (med - cols[gx])
    a = b = gx
    while a > lo and cols[a - 1] <= lim:
        a -= 1
    while b < hi - 1 and cols[b + 1] <= lim:
        b += 1
    gutter = ((a + b) // 2 + 6) * 2
    cuts = {}
    for side, (x0, x1) in (('L', (0, gutter)), ('R', (gutter, w))):
        rows = smooth(ink_rows(small, x0 // 2, x1 // 2), 4)
        a, b = int(sh * 0.44), int(sh * 0.56)
        gy = min(range(a, b), key=lambda y: rows[y]) + 2
        cuts[side] = gy * 2
    return im, gutter, cuts


def main():
    src, out = sys.argv[1], sys.argv[2]
    single, fixes, only = set(), {}, None
    args = sys.argv[3:]
    while args:
        k = args.pop(0)
        if k == '--single':
            single = {int(x) for x in args.pop(0).split(',')}
        elif k == '--fix':
            n, g, c = args.pop(0).split(':')
            fixes[int(n)] = (float(g), float(c))
        elif k == '--only':
            only = {int(x) for x in args.pop(0).split(',')}
    os.makedirs(out, exist_ok=True)
    logf = os.path.join(out, 'cuts.json')
    log = json.load(open(logf)) if os.path.exists(logf) else {}
    pad = 12
    for f in sorted(os.listdir(src)):
        if not f.endswith('.jpg'):
            continue
        n = int(f[1:5])
        if only is not None and n not in only:
            continue
        for k in 'abcd':
            q = os.path.join(out, f'p{n:04d}_{k}.jpg')
            if os.path.exists(q):
                os.remove(q)
        if n in single:
            im, cut = cut_single(os.path.join(src, f))
            w, h = im.size
            im.crop((0, 0, w, cut + pad)).save(os.path.join(out, f'p{n:04d}_a.jpg'), quality=85)
            im.crop((0, cut - pad, w, h)).save(os.path.join(out, f'p{n:04d}_b.jpg'), quality=85)
            log[str(n)] = {'size': [w, h], 'single': True, 'cut': cut}
            continue
        im, gutter, cuts = cut_page(os.path.join(src, f), fixes.get(n))
        w, h = im.size
        boxes = {
            'a': (0, 0, gutter + pad, cuts['L'] + pad),
            'b': (0, cuts['L'] - pad, gutter + pad, h),
            'c': (gutter - pad, 0, w, cuts['R'] + pad),
            'd': (gutter - pad, cuts['R'] - pad, w, h),
        }
        for k, box in boxes.items():
            im.crop(box).save(os.path.join(out, f'p{n:04d}_{k}.jpg'), quality=85)
        log[str(n)] = {'size': [w, h], 'gutter': gutter, 'cutL': cuts['L'], 'cutR': cuts['R']}
    json.dump(log, open(logf, 'w'), indent=0)


if __name__ == '__main__':
    main()
