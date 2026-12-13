# render_mf.py <pdf> <outdir> [first last]: render2.py for microfilm scans (a light page inside a black frame, with a strip of the
# facing page). Finds the longest run of light columns and rows (the page), trims it to the printed area inside it and scales it to
# fit 1300 x 1560 px (grayscale JPEG). Writes clips.json like render2.py, for crop2.py.
import sys, os, json
import pymupdf as fitz
pdf, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True); d = fitz.open(pdf); clips = {}
cj = os.path.join(out, 'clips.json')
if os.path.exists(cj): clips = json.load(open(cj))
lo, hi = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1, d.page_count)


def fill(flags, gap):
    """Close runs of False shorter than gap between two True (a dark ornament or blot inside the page)."""
    f = list(flags); idx = [i for i, v in enumerate(f) if v]
    for a, b in zip(idx, idx[1:]):
        if 1 < b - a <= gap: f[a:b] = [True] * (b - a)
    return f


def longest(flags):
    best, cur, start = (0, 0), 0, 0
    for i, f in enumerate(flags + [False]):
        if f:
            if not cur: start = i
            cur += 1
        else:
            if cur > best[1] - best[0]: best = (start, start + cur)
            cur = 0
    return best


for i, pg in enumerate(d, 1):
    if not lo <= i <= hi: continue
    p = os.path.join(out, 'p%04d.jpg' % i)
    if os.path.exists(p) and str(i) in clips: continue
    r = pg.rect; z = 600 / r.width
    pm = pg.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csGRAY, annots=False)
    w, h, s, st = pm.width, pm.height, pm.samples, pm.stride
    px = lambda x, y: s[y * st + x]
    # the page: columns, then rows, that are mostly light
    colf = [sum(px(x, y) > 120 for y in range(0, h, 2)) / (h / 2) > 0.3 for x in range(w)]
    x0, x1 = longest(fill(colf, int(0.04 * w)))
    rowf = [sum(px(x, y) > 120 for x in range(x0, x1)) / max(1, x1 - x0) > 0.15 for y in range(h)]
    y0, y1 = longest(fill(rowf, int(0.08 * h)))
    # inside it, the printed area (dark pixels), away from the page edges
    ix0, ix1 = x0 + int(0.02 * (x1 - x0)), x1 - int(0.02 * (x1 - x0))
    iy0, iy1 = y0 + int(0.01 * (y1 - y0)), y1 - int(0.01 * (y1 - y0))
    cols = [0] * w; rows = [0] * h
    for y in range(iy0, iy1):
        for x in range(ix0, ix1):
            if px(x, y) < 110: cols[x] += 1; rows[y] += 1
    xs = [x for x in range(w) if cols[x] > 2]; ys = [y for y in range(h) if rows[y] > 2]
    if xs and ys and x1 - x0 > 0.2 * w:
        pad = 0.015 * (x1 - x0)
        a0, a1 = max(x0, xs[0] - pad), min(x1, xs[-1] + 1 + pad)
        b0, b1 = max(y0, ys[0] - pad), min(y1, ys[-1] + 1 + pad)
        clip = fitz.Rect(r.x0 + a0 / z, r.y0 + b0 / z, r.x0 + a1 / z, r.y0 + b1 / z)
    else:
        clip = r
    sc = min(1300 / clip.width, 1560 / clip.height)
    pg.get_pixmap(matrix=fitz.Matrix(sc, sc), clip=clip, colorspace=fitz.csGRAY, annots=False).save(p, jpg_quality=82)
    clips[str(i)] = [clip.x0, clip.y0, clip.x1, clip.y1]
    if i % 50 == 0: json.dump(clips, open(cj, 'w'))
json.dump(clips, open(cj, 'w'))
print(pdf, d.page_count)
