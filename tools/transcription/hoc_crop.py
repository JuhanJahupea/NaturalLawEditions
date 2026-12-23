# hoc_crop.py [VOL ...]: page images for the transcription of rank 41 (Hutcheson, Correspondence and Occasional Writings;
# work folder work/hutcheson_occasional, prefix hoc_). Downloads archive.org's page/n<leaf>_w1800.jpg of each leaf a volume
# needs to work/hutcheson_occasional/raw/<VOL>/n<leaf>.jpg and cuts it to work/hutcheson_occasional/img/<VOL>/p<NNNN>.jpg.
#
# Book films (HLC29, HBL35, HCP35; ECCO microfilm, one page a leaf, black ground, a strip of the facing page at one edge):
# scan = leaf + 1. The cut is that of psi_crop.py: ink pixels (darker than 110) whose 21-px neighbourhood is paper (mean above
# 150); the widest band of ink columns (gaps under 40 px joined) is the page's type; the facing page's strip is a narrower band
# apart; then the rows with ink in that band, from the first to the last block (gaps under 80 px joined) that holds 0.5 % of the
# band's ink; 40 px of margin. The result is scaled to at most 1600 px on its long side. A leaf with no clear band is kept whole.
#
# The newspaper (HDJ25; Dublin Weekly Journal, Google scan of the Oxford copy, two columns a page): each page is cut into
# pieces a reader can read: a header piece across both columns where the page has one (date line, address, motto), then the
# left column in two halves and the right column in two halves, cut at the gap between two lines nearest the middle. The pieces
# are numbered in reading order: scan = leaf * 10 + k (k = 1 header or first piece, ...). Boxes in img/<VOL>/clips.json.
# Run with python3 -I (the input is downloaded data).
import json, os, sys, time, urllib.request
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'hutcheson_occasional')

# volume: archive.org id, kind, leaves. Leaves are the 0-based n of page/n<leaf>.
VOLS = {
    # A collection of letters and essays ... lately publish'd in the Dublin Journal (London 1729), vol. I: title (leaf 0),
    # No 10-12 on laughter (pp. 77-107, leaves 84-114), No 45-47 on the Fable of the Bees (pp. 370-407, leaves 377-414).
    'HLC29': ('bim_eighteenth-century_a-collection-of-letters-_arbuckle-james_1729_1', 'book',
              [0] + list(range(84, 115)) + list(range(377, 415))),
    # Letters between the late Mr. Gilbert Burnet, and Mr. Hutchinson (London 1735): the whole film.
    'HBL35': ('bim_eighteenth-century_letters-between-the-late_burnet-gilbert_1735', 'book', list(range(0, 95))),
    # Considerations on patronages (London 1735): the whole film.
    'HCP35': ('bim_eighteenth-century_considerations-on-patron_hutcheson-francis_1735', 'book', list(range(0, 25))),
    # The Dublin Weekly Journal, No 10-12 (5, 12, 19 June 1725) and No 45-47 (4, 12, 19 February 1725/6): the pages that
    # hold the letters.
    'HDJ25': ('dublinweeklyjou00unkngoog', 'paper', [31, 32, 35, 36, 39, 40, 41, 171, 172, 173, 175, 176, 177, 179, 180, 181]),
    # Check images, not transcribed: the reissue of 1734 (the same sheets as 1729), pp. 87, 89, 91 and 99, whose right edge the
    # film of 1729 cuts off (scans 95, 97, 99, 107 of HLC29); image p<leaf + 1>.jpg = p. leaf - 1.
    'L34': ('bim_eighteenth-century_hibernicuss-letters-or_arbuckle-james_1734_1', 'book', [88, 90, 92, 100]),
}

# The newspaper pages where the rule above finds the wrong line (checked by eye): the row where the columns begin.
TOP = {172: 140, 179: 1205}

def fetch(ident, leaf, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 10000: return
    url = 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (ident, leaf)
    for k in range(4):
        try:
            data = urllib.request.urlopen(url, timeout=120).read()
            if len(data) > 10000: open(dest, 'wb').write(data); return
        except Exception as e:
            print('retry', leaf, e)
        time.sleep(5 * (k + 1))
    sys.exit('failed: %s' % url)

def box_mean(g, r):
    c = np.cumsum(np.cumsum(np.pad(g, ((1, 0), (1, 0))), 0), 1)
    h, w = g.shape
    y0 = np.clip(np.arange(h) - r, 0, h); y1 = np.clip(np.arange(h) + r + 1, 0, h)
    x0 = np.clip(np.arange(w) - r, 0, w); x1 = np.clip(np.arange(w) + r + 1, 0, w)
    s = c[y1][:, x1] - c[y0][:, x1] - c[y1][:, x0] + c[y0][:, x0]
    return s / ((y1 - y0)[:, None] * (x1 - x0)[None, :])

def runs(mask, gap):
    idx = np.flatnonzero(mask)
    if not len(idx): return []
    out = [[idx[0], idx[0]]]
    for i in idx[1:]:
        if i - out[-1][1] <= gap: out[-1][1] = i
        else: out.append([i, i])
    return [(int(s), int(e) + 1) for s, e in out]

def save(im, path, longest=1600):
    sc = min(1.0, longest / max(im.size))
    if sc < 1: im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    im.save(path, quality=92)

# Leaves where the rule above cut off the line ends of the page: a fold or a shadow of the film splits the type into two bands
# 40 to 90 px apart, and the narrower band at the right was taken for the facing page (found at the QC of HLC29: scans 95, 97,
# 99, 107; the same with the 1734 check pages). There the bands to the right are joined while the gap is under 120 px.
WIDEN = {'HLC29': {95, 97, 99, 107}, 'L34': {89, 91, 93, 101}}

def cut_book(f, out, widen=False):
    im = Image.open(f).convert('L'); g = np.asarray(im, dtype=np.float32); h, w = g.shape
    ink = (g < 110) & (box_mean(g, 10) > 150)
    col = ink[int(h * 0.12):int(h * 0.88)].sum(0)
    cr = runs(col > 3, 40)
    if not cr: save(im, out); return None
    x0, x1 = max(cr, key=lambda r: r[1] - r[0])
    if widen:   # join the bands to the right while the gap between two is under 120 px
        for a, b in cr:
            if x1 < a < x1 + 120: x1 = b
    if x1 - x0 < 0.25 * w: save(im, out); return None
    row = ink[:, x0:x1].sum(1); tot = row.sum()
    rr = runs(row > 2, 80)
    keep = [r for r in rr if row[r[0]:r[1]].sum() >= 0.005 * tot and r[1] - r[0] >= 8] or rr
    y0, y1 = min(r[0] for r in keep), max(r[1] for r in keep)
    pad = 40
    box = [max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad)]
    save(im.crop(box), out)
    return {'box': box, 'bands': [list(r) for r in cr]}

def cut_paper(f, outdir, leaf):
    """Header piece (if any), then left column top and bottom, right column top and bottom."""
    im = Image.open(f).convert('L'); g = np.asarray(im, dtype=np.float32); h, w = g.shape
    ink = g < 128
    # the type area: columns and rows with ink
    cols = ink.sum(0); rows = ink.sum(1)
    xs = np.flatnonzero(cols > 0.01 * h); ys = np.flatnonzero(rows > 0.004 * w)
    X0, X1, Y0, Y1 = int(xs[0]), int(xs[-1]) + 1, int(ys[0]), int(ys[-1]) + 1
    # the gutter: the column of least ink in the middle fifth, over the lower two thirds (below any header)
    lo, hi = X0 + int(0.4 * (X1 - X0)), X0 + int(0.6 * (X1 - X0))
    band = ink[Y0 + int(0.35 * (Y1 - Y0)):Y1, lo:hi].sum(0)
    sm = np.convolve(band, np.ones(9) / 9, 'same')
    gx = lo + int(np.argmin(sm))
    # where the two columns begin: below the last line that crosses the gutter (gx +- 6 px) in the upper 45 % of the type
    # area. Rows with ink in the strip are joined into runs (gaps up to 10 px); a run with fewer than 30 ink pixels is a speck.
    s = ink[:, max(0, gx - 6):gx + 7].sum(1)
    rr = []
    for y in np.flatnonzero(s[:Y1] > 0):
        if rr and y - rr[-1][1] <= 10: rr[-1][1] = int(y); rr[-1][2] += int(s[y])
        else: rr.append([int(y), int(y), int(s[y])])
    hd = [r for r in rr if r[2] >= 30 and r[0] < Y0 + 0.45 * (Y1 - Y0)]
    top = hd[-1][1] + 6 if hd else Y0
    top = TOP.get(leaf, top)
    pieces = []
    if top - Y0 > 0.015 * (Y1 - Y0):
        pieces.append(('header', [X0, Y0, X1, top]))
    for side, (a, b) in (('left', (X0, gx)), ('right', (gx, X1))):
        r = ink[top:Y1, a:b].sum(1)
        mid = (Y1 - top) // 2
        win = r[mid - int(0.08 * (Y1 - top)):mid + int(0.08 * (Y1 - top))]
        cut = top + mid - int(0.08 * (Y1 - top)) + int(np.argmin(np.convolve(win, np.ones(5) / 5, 'same')))
        pieces.append((side + ' top', [a, top, b, cut]))
        pieces.append((side + ' bottom', [a, cut, b, Y1]))
    out = []
    for k, (name, bx) in enumerate(pieces, 1):
        pad = 14
        box = [max(0, bx[0] - pad), max(0, bx[1] - pad), min(w, bx[2] + pad), min(h, bx[3] + pad)]
        scan = leaf * 10 + k
        save(im.crop(box), os.path.join(outdir, 'p%04d.jpg' % scan))
        out.append({'scan': scan, 'piece': name, 'box': box})
    return {'gutter': gx, 'top': top, 'area': [X0, Y0, X1, Y1], 'pieces': out}

if __name__ == '__main__':
    for vol in (sys.argv[1:] or list(VOLS)):
        ident, kind, leaves = VOLS[vol]
        raw = os.path.join(D, 'raw', vol); img = os.path.join(D, 'img', vol)
        os.makedirs(raw, exist_ok=True); os.makedirs(img, exist_ok=True)
        clips = {}
        for leaf in leaves:
            f = os.path.join(raw, 'n%d.jpg' % leaf)
            fetch(ident, leaf, f)
            if kind == 'book': clips[str(leaf + 1)] = cut_book(f, os.path.join(img, 'p%04d.jpg' % (leaf + 1)), leaf + 1 in WIDEN.get(vol, ()))
            else: clips[str(leaf)] = cut_paper(f, img, leaf)
        json.dump(clips, open(os.path.join(img, 'clips.json'), 'w'), indent=0)
        print(vol, len(leaves), 'leaves;', len(os.listdir(img)) - 1, 'images in', img)
