#!/usr/bin/env python3
"""Hutcheson, A System of Moral Philosophy (Glasgow 1755; sigla SYS55I, SYS55II): reading images.

Usage: python3 -I tools/transcription/sys55_crop.py [VOL [first last]] [--draw DIR]
       python3 -I tools/transcription/sys55_crop.py VOL --wide s1,s2,... [--draw DIR]

Source: the University of California copy on archive.org, systemmoralphilo01hutc (vol. I) and systemmoralphilo02hutc
(vol. II), colour photographs at 400 ppi, cropped to the page (about 2380 x 3730 px in vol. I, 2520 x 3900 px in vol. II).
The item's jp2 files (work/sys/ia/<id>/<id>_jp2/<id>_<NNNN>.jp2) are numbered by archive.org leaf: scan = that number (the
BookReader page index is scan - 1). The scans to cut are listed in work/sys/sys55/pagemap.json (sys55_pagemap.py).

The print is a quarto: a running head with the page number; the text in one column (about 26 lines); Hutcheson's marginal
titles in small italic in the outer margin (right on a recto, left on a verso), with "Chap. n." or "Book n." and an
ornament at the top of the margin; footnotes in smaller type under the text, full width when short, in two columns divided
by a vertical rule when long; at the foot the signature, and "Vol. I." on the first leaf of a gathering. The list of
subscribers is set in two columns divided by a rule.

The method. Gray image; ink = pixels darker than INK. Black edges of the photograph (columns or rows more than half dark)
are taken out.
Type area: the widest band of ink columns over the middle 80 % of the rows (gaps under 130 px joined); joined with the
bands beside it less than 170 px away that hold ink on at least 40 rows (the marginal titles); then carried on over
columns with any ink, in steps under 40 px, up to 150 px (the thin strokes at the outer edge of a marginal title). Rows:
from the first to the last block of ink rows in that band (gaps under 60 px joined) that is 15 px tall or more and holds
0.05 % of the band's ink (the signature line is kept).
Two-column zones: windows of 40 rows, each tested over the 160 rows round it. A window is in a zone when a column between
35 % and 65 % of the text band (the widest band, without the margins) is a vertical rule (dark on 75 % of the rows, after joining each column with two
neighbours on each side) or white (12 columns with no ink), with ink on both sides. Rule windows more than 20 px from the
median rule x are strokes of type and are dropped. Runs of such windows less than 120 px apart are joined; a zone is 220
rows or more; zones with the same gutter less than 200 px apart are joined. A zone with a rule ends where the rule ends
(runs of 100 rows or more within 7 px of its x, interpolated between the windows that found it); each end is moved out to
the nearest blank row within 80 px, else to the row of least ink. On the pages of the subscribers (kind "subscribers" in
the page map) the zone runs from the first to the last window with the rule.
Pieces in reading order: each zone from the top. A full-width zone is cut into strips at the blank row (no ink across the
whole width) nearest each ideal cut, no strip taller than FMAX; where there is no blank row, two strips overlap by OVER px
(flag "overlap"). A full zone under 45 px or with little ink is left out. A column zone gives its left column, then its
right column, each cut again if taller than CMAX (blank rows found without the rule). Each piece keeps PAD px of margin
and is scaled by SCALE to a grayscale JPEG: work/sys/sys55/img/<VOL>/p<NNNN>_<k>.jpg, k = 1, 2, ... The boxes are in
work/sys/sys55/img/<VOL>/clips.json ({scan: {pieces, sizes, flags, area, zones}}).
--wide: the listed scans of VOL are cut again with the type area carried to 10 px from both edges of the photograph, so
the outer margin is kept whole, in strips of at most FMAX_WIDE px (flag "wide"). The first cut lost the outer margin (page
number, the "Chap."/"Book" mark and marginal titles) on pages whose marginal titles stand far from the text or are few.
A scan's old pieces are removed before it is cut again.
Run with python3 -I (the input is downloaded data).
"""
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK  # noqa: E402

D = os.path.join(WORK, 'sys', 'sys55')
IA = {'SYS55I': 'systemmoralphilo01hutc', 'SYS55II': 'systemmoralphilo02hutc'}
SCALE, PAD = 0.55, 16
FMAX, CMAX, OVER = 1700, 2840, 60
FMAX_WIDE = 1450
INK = 135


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


def load(vol, scan):
    ia = IA[vol]
    im = Image.open(os.path.join(WORK, 'sys', 'ia', ia, ia + '_jp2', '%s_%04d.jp2' % (ia, scan))).convert('L')
    return np.asarray(im)


def ink_of(a):
    ink = a < INK
    h, w = ink.shape
    # black edges of the photograph
    dc = ink.mean(0) > 0.5
    dr = ink.mean(1) > 0.5
    ink[:, dc] = False
    ink[dr, :] = False
    return ink


def type_area(ink, wide=False):
    h, w = ink.shape
    col = ink[int(h * .1):int(h * .9)].sum(0)
    cr = runs(col > 2, 130)
    if not cr:
        return None
    i = max(range(len(cr)), key=lambda k: col[cr[k][0]:cr[k][1]].sum())
    x0, x1 = cr[i]
    rows_with = lambda a, b: int((ink[:, a:b].sum(1) > 0).sum())
    for a, b in cr[i + 1:]:
        if a - x1 < 170 and rows_with(a, b) >= 40 and b < w - 8:
            x1 = b
        else:
            break
    for a, b in reversed(cr[:i]):
        if x0 - b < 170 and rows_with(a, b) >= 40 and a > 8:
            x0 = a
        else:
            break
    # thin strokes at the outer edge of a marginal title: on over columns with any ink, gaps under 40 px, up to 150 px
    allc = ink[int(h * .1):int(h * .9)].sum(0)
    k = x0
    while k - 1 >= max(0, x0 - 150) and allc[max(0, k - 40):k].any():
        k = max(0, k - 40) + int(np.flatnonzero(allc[max(0, k - 40):k])[0])
        if k <= 8:
            break
    x0 = max(k, 0)
    k = x1
    while k < min(w, x1 + 150) and allc[k:k + 40].any():
        k = k + int(np.flatnonzero(allc[k:k + 40])[-1]) + 1
        if k >= w - 8:
            break
    x1 = min(k, w)
    if wide:
        x0, x1 = min(x0, 10), max(x1, w - 10)
    row = ink[:, x0:x1].sum(1)
    tot = row.sum()
    rr = runs(row > 1, 60)
    keep = [r for r in rr if row[r[0]:r[1]].sum() >= 0.0005 * tot and r[1] - r[0] >= 15] or rr
    return x0, x1, min(r[0] for r in keep), max(r[1] for r in keep), (cr[i][0], cr[i][1])


def column_zones(ink, x0, x1, y0, y1, band, force=False):
    """Row runs where the text band splits into two columns at a rule or a white gutter. force: the page is set in two
    columns (the list of subscribers): one zone, from the first to the last run of the rule."""
    bx0, bx1 = band
    bw = bx1 - bx0
    lo, hi = bx0 + int(bw * .35), bx0 + int(bw * .65)
    sub = ink[y0:y1, lo:hi]
    # a rule may lean by a pixel or two: each column is joined with its two neighbours on each side
    dil = sub.copy()
    for d in (1, 2):
        dil[:, d:] |= sub[:, :-d]
        dil[:, :-d] |= sub[:, d:]
    win = 40
    n = (y1 - y0) // win
    good = np.zeros(n, bool)
    isrule = np.zeros(n, bool)
    gx = np.zeros(n, int)
    for k in range(n):
        # the test reads 160 rows round the window: longer than a line of the notes, so letters do not pass for a rule
        ra, rb = max(0, k * win - 60), min(len(sub), k * win + 100)
        blk, bd = sub[ra:rb], dil[ra:rb]
        if blk.sum() == 0:
            continue
        left = ink[y0 + ra:y0 + rb, bx0:lo].sum()
        right = ink[y0 + ra:y0 + rb, hi:bx1].sum()
        if left < 100 or right < 100:
            continue
        # a rule: a column dark on 75 % of the rows; a gutter: 12 white columns in a row
        frac = bd.mean(0)
        rule = np.flatnonzero(frac > 0.75)
        white = [r for r in runs(blk.mean(0) == 0, 0) if r[1] - r[0] >= 12]
        if len(rule) and rule[-1] - rule[0] <= 20:
            good[k] = isrule[k] = True
            gx[k] = lo + int(np.median(rule))
        elif white:
            r = max(white, key=lambda r: r[1] - r[0])
            good[k] = True
            gx[k] = lo + (r[0] + r[1]) // 2
    zones = []
    # a rule window far from the median rule x is a stroke of type, not the rule
    if isrule.sum():
        med = np.median(gx[isrule])
        isrule &= np.abs(gx - med) <= 20
    if force and isrule.sum() >= 3:
        good[:] = False
        ks = np.flatnonzero(isrule)
        good[ks[0]:ks[-1] + 1] = True
    for a, b in runs(good, 3):
        if (b - a) * win >= 220:
            g = int(np.median(gx[a:b][good[a:b]]))
            za, zb = y0 + a * win, y0 + b * win
            # the rule leans with the page: its x at each row is interpolated between the windows that found it
            ks = [k for k in range(a, b) if isrule[k]]
            if len(ks) >= 3:
                cy = [y0 + k * win + win // 2 for k in ks]
                ys = np.arange(ink.shape[0])
                xs = np.round(np.interp(ys, cy, [gx[k] for k in ks])).astype(int)
                xs = np.clip(xs, 8, ink.shape[1] - 9)
                # the zone's ends: where the rule begins and ends (runs of 100 rows or more, 7 px either side of that x)
                rm = np.array([ink[y, x - 7:x + 8].any() for y, x in zip(ys, xs)])
                rr = [r for r in runs(rm, 30) if r[1] - r[0] >= 100 and (force or (r[1] > za - 200 and r[0] < zb + 200))]
                rr = [r for r in rr if r[0] >= y0 - 10 and r[1] <= y1 + 10]
                if rr:
                    za, zb = min(r[0] for r in rr), max(r[1] for r in rr)
            # then up (down) to the nearest blank row within 80 px, else the row of least ink there
            rowink = ink[:, x0:x1].sum(1)
            za = snap(rowink, za, -1, max(y0, za - 80))
            zb = snap(rowink, zb, 1, min(y1, zb + 80))
            ends = [gx[k] for k in ks] if len(ks) >= 3 else [g]
            gl, gr = int(min(ends)), int(max(ends))
            g = (gl, gr)
            if zones and abs(g[0] - zones[-1][2][0]) <= 40 and za - zones[-1][1] <= 200:
                zones[-1] = (zones[-1][0], zb, zones[-1][2])
            else:
                zones.append((za, zb, g))
    return zones


def snap(rowink, y, d, lim):
    """The blank row nearest y between y and lim (d = -1 upward, 1 downward); else the row of least ink there."""
    a, b = (lim, y + 1) if d < 0 else (y, lim + 1)
    seg = rowink[a:b]
    if not len(seg):
        return y
    z = np.flatnonzero(seg == 0)
    if len(z):
        k = z[-1] if d < 0 else z[0]
    else:
        k = int(np.argmin(seg))
    return a + int(k)


def blank_cut(ink, x0, x1, ya, yb, target):
    """The row nearest target, between ya and yb, with no ink across x0:x1 (the middle of the blank run); else None."""
    row = ink[ya:yb, x0:x1].sum(1)
    rr = runs(row == 0, 0)
    if not rr:
        return None
    r = min(rr, key=lambda r: abs((r[0] + r[1]) // 2 + ya - target))
    return ya + (r[0] + r[1]) // 2


def strips(ink, x0, x1, ya, yb, cmax, bx=None):
    """Cut [ya, yb) into pieces no taller than cmax at blank rows (blank between bx, default x0:x1); overlap where there
    is none."""
    n = max(1, math.ceil((yb - ya) / cmax))
    cuts = [ya]
    flags = []
    for k in range(1, n):
        ideal = ya + (yb - ya) * k // n
        win = (yb - ya) // n // 4
        c = blank_cut(ink, *(bx or (x0, x1)), max(cuts[-1] + 200, ideal - win), min(yb - 200, ideal + win), ideal)
        if c is None:
            cuts.append(-ideal)
            flags.append('overlap')
        else:
            cuts.append(c)
    cuts.append(yb)
    out = []
    for k in range(n):
        a, b = cuts[k], cuts[k + 1]
        if a < 0:
            a = -a - OVER
        if b < 0:
            b = -b + OVER
        out.append((a, b))
    return out, flags


def pieces(ink, ta, force=False, fmax=None):
    x0, x1, y0, y1, band = ta
    fmax = fmax or FMAX
    zones = column_zones(ink, x0, x1, y0, y1, band, force)
    out, flags = [], []
    y = y0
    seq = []
    for za, zb, g in zones:
        za2, zb2 = max(y, za), zb
        if za2 - y > 30:
            seq.append(('full', y, za2, None))
        seq.append(('cols', za2, zb2, g))
        y = zb2
    if y1 - y > 30:
        seq.append(('full', y, y1, None))
    for kind, a, b, g in seq:
        if kind == 'full':
            if b - a < 45 or ink[a:b, x0:x1].sum() < 300:
                continue    # a speck or the foot of a rule: no line
            ss, fl = strips(ink, x0, x1, a, b, fmax)
            flags += fl
            out += [('full', x0, s0, x1, s1) for s0, s1 in ss]
        else:
            for cx0, cx1, bx in ((x0, g[1] + 3, (x0, g[0] - 10)), (g[0] - 3, x1, (g[1] + 10, x1))):
                ss, fl = strips(ink, cx0, cx1, a, b, CMAX, bx)
                flags += fl
                out += [('col', cx0, s0, cx1, s1) for s0, s1 in ss]
    return out, flags, zones


def save(a, box, path):
    _, x0, y0, x1, y1 = box
    h, w = a.shape
    x0, y0 = max(0, x0 - PAD), max(0, y0 - PAD)
    x1, y1 = min(w, x1 + PAD), min(h, y1 + PAD)
    im = Image.fromarray(a[y0:y1, x0:x1])
    im = im.resize((max(1, round(im.width * SCALE)), max(1, round(im.height * SCALE))), Image.LANCZOS)
    im.save(path, quality=88)
    return im.size


def cut_scan(vol, scan, draw=None, cols=False, wide=False):
    a = load(vol, scan)
    ink = ink_of(a)
    ta = type_area(ink, wide)
    out_dir = os.path.join(D, 'img', vol)
    if ta is None:
        h, w = a.shape
        ps, flags, zones = [('full', 0, 0, w, h)], ['no type area'], []
    else:
        ps, flags, zones = pieces(ink, ta, cols, FMAX_WIDE if wide else FMAX)
    if wide:
        flags.append('wide')
    for f in os.listdir(out_dir):
        if f.startswith('p%04d_' % scan):
            os.remove(os.path.join(out_dir, f))
    sizes = []
    for k, p in enumerate(ps, 1):
        sizes.append(save(a, p, os.path.join(out_dir, 'p%04d_%d.jpg' % (scan, k))))
    if draw:
        im = Image.fromarray(a).convert('RGB')
        dr = ImageDraw.Draw(im)
        for k, p in enumerate(ps, 1):
            dr.rectangle(p[1:], outline=(255, 0, 0) if p[0] == 'full' else (0, 0, 255), width=6)
            dr.text((p[1] + 10, p[2] + 10), str(k), fill=(255, 0, 0))
        im.thumbnail((900, 1400))
        im.save(os.path.join(draw, '%s_%04d.jpg' % (vol, scan)), quality=80)
    return {'pieces': [list(p) for p in ps], 'sizes': sizes, 'flags': flags,
            'area': list(ta[:4]) if ta else None, 'zones': [list(z) for z in zones]}


def main():
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    draw = sys.argv[sys.argv.index('--draw') + 1] if '--draw' in sys.argv else None
    if draw:
        args = [x for x in args if x != draw]
        os.makedirs(draw, exist_ok=True)
    wide = set()
    if '--wide' in sys.argv:
        w = sys.argv[sys.argv.index('--wide') + 1]
        args = [x for x in args if x != w]
        wide = {int(x) for x in w.split(',')}
    pm = json.load(open(os.path.join(D, 'pagemap.json'), encoding='utf-8'))
    for vol in IA:
        if args and args[0] != vol:
            continue
        cols = {p['scan'] for p in pm['pages'] if p['vol'] == vol and p['kind'] == 'subscribers'}
        scans = [p['scan'] for p in pm['pages'] if p['vol'] == vol and p['read']]
        if len(args) == 3:
            scans = [s for s in scans if int(args[1]) <= s <= int(args[2])]
        if wide:
            scans = [s for s in scans if s in wide]
        out_dir = os.path.join(D, 'img', vol)
        os.makedirs(out_dir, exist_ok=True)
        cj = os.path.join(out_dir, 'clips.json')
        clips = json.load(open(cj)) if os.path.exists(cj) else {}
        with Pool(4) as pool:
            res = pool.starmap(cut_scan, [(vol, s, draw, s in cols, s in wide) for s in scans])
        for s, r in zip(scans, res):
            clips[str(s)] = r
        json.dump(clips, open(cj, 'w'), indent=0)
        n = [len(clips[str(s)]['pieces']) for s in scans]
        print(vol, len(scans), 'scans,', sum(n), 'pieces;', 'two-column zones on',
              sum(1 for s in scans if clips[str(s)]['zones']), 'scans; flags',
              {str(s): clips[str(s)]['flags'] for s in scans if clips[str(s)]['flags']})


if __name__ == '__main__':
    main()
