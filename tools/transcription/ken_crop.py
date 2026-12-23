# ken_crop.py [--only leaf,leaf] [--draw DIR]: reading images of the 1749 film (siglum K49) for the English layer of
# Pufendorf's De jure naturae et gentium (Kennett's translation, The Law of Nature and Nations, London 1749; work folder
# work/djng_en, prefix ken_). Reads work/djng_en/pages.json (ken_pages.py) and the leaves archive.org serves as
# page/n<leaf>_w1800.jpg in work/djng_en/raw/K49/n<leaf>.jpg; writes work/djng_en/img/K49/p<NNNN>_<k>.jpg (NNNN = scan =
# leaf + 1; k = 01, 02 ... in reading order) and the boxes in work/djng_en/img/K49/clips.json.
#
# The print is a folio. A page of the text has a running head, the text in two columns, then the author's quotations
# (lettered notes, full width) and, below a black rule, Barbeyrac's notes (numbered, full width, smaller type). A chapter
# that opens on the page puts a full-width heading and the chapter's contents list (two columns) in the column zone.
# Barbeyrac's discourse sets its notes full width or in two columns. The front matter is set full width.
#
# The method. Ink: pixels darker than 110 whose 21-px neighbourhood is paper and whose 61-px neighbourhood is not mostly
# black (the film border). The type area: the widest band of ink columns, joined with bands beside it that are 300 px wide
# or more and less than 90 px away (the facing page's strip at the edge is narrower), and the rows from the first to the
# last block that holds 0.5 % of its ink. The head: the first run of inked rows 20 px tall or more whose ink spreads over
# 40 % of the width, with all above it; where it touches the text, it ends at the first deep dip in the ink below its
# densest row (within 76 px of its top), else at the row of least ink 35 to 85 px below its top. The gutter: rows are taken
# in blocks of 64 px every 20 px; the gutter strip is the 19-px strip, between 35 % and 65 % of the width, that is white
# (within 2 px) in the most runs of 8 or more inked blocks. Column zones are those runs, their ends moved to the whitest
# row within 30 px; the rest is full. A column zone with ink on one side only is full; full zones that touch are joined;
# column zones are cut again where both columns are white for 45 px or more (a chapter's contents list above its text).
# A full zone with 50 rows or more of ink on both sides and a white strip of 14 px within 45 px of the gutter joins the
# column zone it touches or becomes one. A full zone under 20 px above another is dropped. The title, dedication,
# preface and advertisement are set full width and are never cut into columns.
# Pieces in reading order: the head; then each zone from the top: a full zone as strips of at most 760 px (cut at the
# whitest row), a column zone as the left column then the right column, each in pieces of at most 1700 px. Each piece
# keeps 14 px of margin, so a line at a cut can show in two pieces. A page where no gutter is found is cut into full
# strips. Images are kept at the size archive.org serves (about 2100 x 3500 px a leaf).
# Run with python3 -I (the input is downloaded data).
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
from hoc_crop import box_mean, runs
D = os.path.join(WORK, 'djng_en')
RAW = os.path.join(D, 'raw', 'K49')
IMG = os.path.join(D, 'img', 'K49')
FULLMAX, COLMAX, PAD = 760, 1700, 14

def type_area(ink):
    h, w = ink.shape
    col = ink[int(h * 0.12):int(h * 0.88)].sum(0)
    cr = runs(col > 3, 40)
    if not cr: return None
    i = max(range(len(cr)), key=lambda k: cr[k][1] - cr[k][0])
    x0, x1 = cr[i]
    # join the bands beside it that are columns (300 px or wider) less than 90 px away; the facing page's strip is narrower
    for a, b in cr[i + 1:]:
        if a - x1 < 90 and b - a >= 300: x1 = b
        else: break
    for a, b in reversed(cr[:i]):
        if x0 - b < 90 and b - a >= 300: x0 = a
        else: break
    if x1 - x0 < 0.25 * w: return None
    row = ink[:, x0:x1].sum(1); tot = row.sum()
    rr = runs(row > 2, 80)
    keep = [r for r in rr if row[r[0]:r[1]].sum() >= 0.005 * tot and r[1] - r[0] >= 8] or rr
    return x0, x1, min(r[0] for r in keep), max(r[1] for r in keep)

def whitest(rows, a, b):
    """The row between a and b (relative to rows) with the least ink, smoothed over 5 rows; the middle of the white run."""
    seg = np.convolve(rows[a:b], np.ones(5) / 5, 'same')
    m = seg.min(); idx = np.flatnonzero(seg <= m)
    # the run of minimal rows nearest the middle
    best = min(runs(seg <= m, 1), key=lambda r: abs((r[0] + r[1]) / 2 - (b - a) / 2))
    return a + (best[0] + best[1]) // 2

def split(rows, a, b, maxh):
    """Cut [a, b) into pieces of at most maxh at the whitest rows."""
    if b - a <= maxh: return [(a, b)]
    n = int(np.ceil((b - a) / maxh))
    cuts = [a]
    for k in range(1, n):
        t = a + (b - a) * k // n
        c = whitest(rows, max(cuts[-1] + 40, t - 120), min(b - 40, t + 120))
        cuts.append(c)
    cuts.append(b)
    return list(zip(cuts, cuts[1:]))

BS, BH, GW, RUN = 20, 64, 19, 8   # block step, block height, gutter strip width, blocks in a run

def channel(A):
    """white[i, x]: rows ys[i]..ys[i]+BH hold ink, and the strip of GW px from x is white in them."""
    H, W = A.shape
    cs = np.cumsum(np.pad(A.astype(np.int32), ((1, 0), (0, 0))), 0)
    ys = np.arange(0, max(1, H - BH), BS)
    B = cs[np.minimum(ys + BH, H)] - cs[ys]
    has = B.sum(1) > 30
    cx = np.cumsum(np.pad(B, ((0, 0), (1, 0))), 1)
    S = cx[:, GW:] - cx[:, :-GW]
    return ys, (S == 0) & has[:, None]

def long_runs(col):
    """Runs of True of RUN blocks or more: [(i0, i1)] inclusive."""
    return [(a, b - 1) for a, b in runs(col, 1) if b - a >= RUN]

def analyse(ink, area, nocols=False):
    x0, x1, y0, y1 = area
    A = ink[y0:y1, x0:x1]; H, W = A.shape
    rows = A.sum(1)
    # the head: the first line of the type area, the first run of inked rows (gaps of 6 px joined) 20 px tall or more
    # whose ink spreads over 40 % of the width (specks and the film's edge above it are not); everything above it goes
    # with it. If the run ends within 90 px, the head ends there. If it touches the text (descenders, a skewed film), it
    # ends in the first run of rows, 12 to 140 px below its densest row, with under a quarter of that row's ink, if that
    # is within 76 px of its top; else at the row of least ink 35 to 85 px below its top
    sm = np.convolve(rows, np.ones(3) / 3, 'same')
    head = (0, 0)
    for a, b in runs(sm > 8, 6):
        if a > 400: break
        if b - a < 20: continue
        xs = np.flatnonzero(A[a:b].sum(0) > 0)
        cover = len(np.unique(xs // 50)) / max(1, int(np.ceil(W / 50)))
        if cover < 0.4: continue
        if b - a <= 90:
            head = (0, min(H, b + 2)); break
        pk = a + int(np.argmax(sm[a:a + 80]))
        seg = sm[pk + 12:pk + 140]
        lowr = runs(seg <= 0.25 * sm[pk], 1)
        ym = pk + 12 + lowr[0][0] + int(np.argmin(seg[lowr[0][0]:lowr[0][1]])) if lowr else None
        if ym is None or ym - a > 76:
            sm5 = np.convolve(rows, np.ones(5) / 5, 'same')
            ym = a + 35 + int(np.argmin(sm5[a + 35:a + 85]))
        head = (0, ym); break
    body0 = head[1]
    ys, white = channel(A)
    white[ys < body0] = False
    # the gutter: the strip between 35 % and 65 % of the width that is white in the most blocks of long runs; a drift of
    # 2 px either way is allowed
    lo, hi = int(0.35 * W), int(0.65 * W)
    score = np.array([sum(b - a + 1 for a, b in long_runs(white[:, x])) for x in range(lo, hi)])
    gs = lo + int(np.argmax(score))           # left edge of the strip
    gx = gs + GW // 2
    tol = white[:, max(0, gs - 2):gs + 3].any(1)
    col_runs = long_runs(tol)
    gutter = sum(b - a + 1 for a, b in col_runs) >= 8 and not nocols
    zones = []
    if not gutter:
        zones = [('full', body0, H)]
    else:
        # column zones: the rows of the runs; their ends move to the whitest row within 30 px
        cz = []
        for i0, i1 in col_runs:
            a, b = int(ys[i0]), int(min(H, ys[i1] + BH))
            if a > body0 + 30: a = whitest(rows, max(body0, a - 30), min(H, a + 30))
            else: a = body0
            if b < H - 30: b = whitest(rows, max(0, b - 30), min(H, b + 30))
            else: b = H
            if cz and a <= cz[-1][1] + 10: cz[-1][1] = b
            else: cz.append([a, b])
        y = body0
        for a, b in cz:
            if a > y: zones.append(['full', y, a])
            zones.append(['cols', a, b]); y = b
        if y < H: zones.append(['full', y, H])
        # a column zone with ink on one side only is full; join neighbouring full zones; cut column zones at a white band
        # of 45 px across both columns (a chapter's contents list above its text)
        L = A[:, :max(1, gx - 20)].sum(1); R = A[:, gx + 20:].sum(1)
        z2 = []
        for kind, a, b in zones:
            if kind == 'cols':
                L1, R1 = L[a:b].sum(), R[a:b].sum()
                if not (L1 > 200 and R1 > 200 and min(L1, R1) > 0.05 * max(L1, R1)): kind = 'full'
            if z2 and kind == 'full' and z2[-1][0] == 'full': z2[-1][2] = b; continue
            if kind == 'cols':
                wr = [r for r in runs(rows[a:b] == 0, 1) if r[1] - r[0] >= 45 and r[0] > 0 and r[1] < b - a]
                s0 = a
                for r in wr:
                    z2.append(['cols', s0, a + (r[0] + r[1]) // 2]); s0 = a + (r[0] + r[1]) // 2
                z2.append(['cols', s0, b])
            else:
                z2.append([kind, a, b])
        zones = [list(z) for z in z2 if z[2] - z[1] > 8]
        # a full zone with 50 rows or more of ink on both sides and a white strip of 14 px within 45 px of the gutter (all but
        # a trace of ink) is two columns
        # whose white gutter run was too short (the first lines under the head, a few lines above the notes): it joins
        # the column zone it touches, or becomes one
        for z in zones:
            if z[0] != 'full': continue
            seg = A[z[1]:z[2]]
            both = (seg[:, :max(1, gx - 50)].sum(1) > 2) & (seg[:, gx + 50:].sum(1) > 2)
            if both.sum() < 50: continue
            near = seg[both, max(0, gx - 45):gx + 45].sum(0)       # the gutter drifts with the skew of the film
            if any(q - p >= 14 for p, q in runs(near <= 0.03 * both.sum() / 10, 1)): z[0] = 'cols*'
        z3 = []
        for z in zones:
            if z3 and ('cols*' in (z[0], z3[-1][0])) and z[0].startswith('cols') and z3[-1][0].startswith('cols') and z[1] <= z3[-1][2] + 10:
                z3[-1] = ['cols', z3[-1][1], z[2]]
            else:
                z3.append(z)
        zones = [('cols' if z[0] == 'cols*' else z[0], z[1], z[2]) for z in z3]
        # a full zone under 20 px with a zone below it is a sliver: the margins of the head and the zones cover it
        zones = [z for i, z in enumerate(zones) if not (z[0] == 'full' and z[2] - z[1] < 20 and i < len(zones) - 1)]
    L = A[:, :max(1, gx - 20)].sum(1); R = A[:, gx + 20:].sum(1)
    return {'gx': gx, 'gutter': bool(gutter), 'head': list(head), 'zones': zones, 'rows': rows, 'L': L, 'R': R}

def pieces(an, area, wh):
    """Boxes in image coordinates, in reading order: [(role, [x0, y0, x1, y1])]."""
    x0, x1, y0, y1 = area; w, h = wh; gx = an['gx']
    out = []
    hd = an['head']
    if hd[1] > hd[0]: out.append(('head', [x0, y0 + hd[0], x1, y0 + hd[1]]))
    for kind, a, b in an['zones']:
        if kind == 'full':
            for p, q in split(an['rows'], a, b, FULLMAX): out.append(('full', [x0, y0 + p, x1, y0 + q]))
        else:
            for side, xa, xb, prof in (('left', x0, x0 + gx, an['L']), ('right', x0 + gx, x1, an['R'])):
                for p, q in split(prof, a, b, COLMAX): out.append((side, [xa, y0 + p, xb, y0 + q]))
    # with no head found, a first full zone of one line at the top of the type area is the head
    if out and out[0][0] == 'full' and out[0][1][1] == y0 and out[0][1][3] - out[0][1][1] < 140: out[0] = ('head', out[0][1])
    res = []
    for role, (a, b, c, d) in out:
        res.append((role, [max(0, a - PAD), max(0, b - PAD), min(w, c + PAD), min(h, d + PAD)]))
    return res

NOCOLS = {'title', 'dedication', 'preface', 'advertisement'}   # set full width: never cut into columns

def cut(leaf, draw=None, part=''):
    f = os.path.join(RAW, 'n%d.jpg' % leaf)
    im = Image.open(f).convert('L'); g = np.asarray(im, dtype=np.float32)
    ink = (g < 110) & (box_mean(g, 10) > 150) & (box_mean((g < 60).astype(np.float32), 30) < 0.4)
    area = type_area(ink)
    scan = leaf + 1
    if area is None:
        im.save(os.path.join(IMG, 'p%04d_01.jpg' % scan), quality=90)
        return {'area': None, 'pieces': [{'k': 1, 'role': 'whole', 'box': [0, 0, im.width, im.height]}]}
    an = analyse(ink, area, part in NOCOLS)
    ps = pieces(an, area, im.size)
    rec = {'area': list(map(int, area)), 'gutter': int(area[0] + an['gx']) if an['gutter'] else None,
           'zones': [[k, int(a + area[2]), int(b + area[2])] for k, a, b in an['zones']], 'pieces': []}
    for k, (role, box) in enumerate(ps, 1):
        im.crop(box).save(os.path.join(IMG, 'p%04d_%02d.jpg' % (scan, k)), quality=90)
        rec['pieces'].append({'k': k, 'role': role, 'box': box})
    if draw:
        rgb = im.convert('RGB'); dr = ImageDraw.Draw(rgb)
        colors = {'head': (0, 160, 0), 'full': (220, 0, 0), 'left': (0, 0, 230), 'right': (200, 0, 200)}
        for p in rec['pieces']:
            dr.rectangle(p['box'], outline=colors[p['role']], width=6); dr.text((p['box'][0] + 10, p['box'][1] + 10), str(p['k']), fill=colors[p['role']])
        rgb.thumbnail((700, 1200)); rgb.save(os.path.join(draw, 'd%04d.jpg' % scan), quality=80)
    return rec

if __name__ == '__main__':
    args = sys.argv[1:]
    only = None; draw = None
    if '--only' in args: only = [int(x) for x in args[args.index('--only') + 1].split(',')]
    if '--draw' in args: draw = args[args.index('--draw') + 1]; os.makedirs(draw, exist_ok=True)
    os.makedirs(IMG, exist_ok=True)
    P = json.load(open(os.path.join(D, 'pages.json')))
    todo = [r for r in P if r['keep'] and r['part'] not in ('blank', 'index')]
    if only: todo = [r for r in P if r['leaf'] in only]
    cp = os.path.join(IMG, 'clips.json')
    clips = json.load(open(cp)) if os.path.exists(cp) else {}
    for r in todo:
        if not os.path.exists(os.path.join(RAW, 'n%d.jpg' % r['leaf'])): print('missing leaf', r['leaf']); continue
        for old in [x for x in os.listdir(IMG) if x.startswith('p%04d_' % r['scan'])]: os.remove(os.path.join(IMG, old))
        clips[str(r['scan'])] = cut(r['leaf'], draw, r['part'])
    json.dump(dict(sorted(clips.items(), key=lambda kv: int(kv[0]))), open(cp, 'w'), indent=0)
    n = sum(len(v['pieces']) for v in clips.values())
    print(len(todo), 'leaves cut;', len(clips), 'in clips.json;', n, 'pieces')
