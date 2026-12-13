# render_mf.py <pdf> <outdir> [first last] [--check]: render2.py for microfilm scans (a page inside a black film frame, with a
# strip of the facing page). The page is the longest run of columns, then of rows, that are mostly not black (a dark ornament,
# blot or gutter shadow inside it does not break the run); the image is trimmed to the printed area inside the page and scaled
# to fit 1300 x 1560 px (grayscale JPEG). Writes clips.json like render2.py, for crop2.py. With --check, only computes the clips
# and lists the pages whose clip differs from the one in clips.json by more than 5% of the page at any edge.
import sys, os, json
import numpy as np
import pymupdf as fitz
args = [a for a in sys.argv[1:] if not a.startswith('--')]
pdf, out = args[0], args[1]
CHECK = '--check' in sys.argv
os.makedirs(out, exist_ok=True); d = fitz.open(pdf); clips = {}
cj = os.path.join(out, 'clips.json')
if os.path.exists(cj): clips = json.load(open(cj))
lo, hi = (int(args[2]), int(args[3])) if len(args) > 3 else (1, d.page_count)


def fill(f, gap):
    """Close runs of False shorter than gap between two True."""
    f = list(f); idx = [i for i, v in enumerate(f) if v]
    for a, b in zip(idx, idx[1:]):
        if 1 < b - a <= gap: f[a:b] = [True] * (b - a)
    return f


def longest(flags):
    best, cur, start = (0, 0), 0, 0
    for i, f in enumerate(list(flags) + [False]):
        if f:
            if not cur: start = i
            cur += 1
        else:
            if cur > best[1] - best[0]: best = (start, start + cur)
            cur = 0
    return best


def clip_of(pg):
    r = pg.rect; z = 600 / r.width
    pm = pg.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csGRAY, annots=False)
    a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.stride)[:, :pm.width]
    h, w = a.shape
    x0, x1 = longest(fill((a > 40).mean(axis=0) > 0.5, int(0.04 * w)))
    y0, y1 = longest(fill((a[:, x0:x1] > 40).mean(axis=1) > 0.5, int(0.08 * h)))
    if x1 - x0 < 0.2 * w or y1 - y0 < 0.2 * h: return r
    ix0, ix1 = x0 + int(0.02 * (x1 - x0)), x1 - int(0.02 * (x1 - x0))
    iy0, iy1 = y0 + int(0.01 * (y1 - y0)), y1 - int(0.01 * (y1 - y0))
    dark = a[iy0:iy1, ix0:ix1] < 110
    xs = np.nonzero(dark.sum(axis=0) > 2)[0]; ys = np.nonzero(dark.sum(axis=1) > 2)[0]
    if not len(xs) or not len(ys): return r
    pad = 0.015 * (x1 - x0)
    a0, a1 = max(x0, ix0 + xs[0] - pad), min(x1, ix0 + xs[-1] + 1 + pad)
    b0, b1 = max(y0, iy0 + ys[0] - pad), min(y1, iy0 + ys[-1] + 1 + pad)
    return fitz.Rect(r.x0 + a0 / z, r.y0 + b0 / z, r.x0 + a1 / z, r.y0 + b1 / z)


diff = []
for i, pg in enumerate(d, 1):
    if not lo <= i <= hi: continue
    p = os.path.join(out, 'p%04d.jpg' % i)
    if CHECK:
        o = clips.get(str(i)); c = clip_of(pg); W, H = pg.rect.width, pg.rect.height
        if o and (max(abs(c.x0 - o[0]), abs(c.x1 - o[2])) > 0.05 * W or max(abs(c.y0 - o[1]), abs(c.y1 - o[3])) > 0.05 * H):
            diff.append((i, [round(v) for v in o], [round(c.x0), round(c.y0), round(c.x1), round(c.y1)]))
        continue
    if os.path.exists(p) and str(i) in clips: continue
    clip = clip_of(pg)
    sc = min(1300 / clip.width, 1560 / clip.height)
    pg.get_pixmap(matrix=fitz.Matrix(sc, sc), clip=clip, colorspace=fitz.csGRAY, annots=False).save(p, jpg_quality=82)
    clips[str(i)] = [clip.x0, clip.y0, clip.x1, clip.y1]
    if i % 50 == 0: json.dump(clips, open(cj, 'w'))
if CHECK:
    print(len(diff), 'pages differ'); [print(*x) for x in diff]
else:
    json.dump(clips, open(cj, 'w'))
    print(pdf, d.page_count)
