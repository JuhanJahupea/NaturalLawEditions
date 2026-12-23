# psi_crop.py [first last]: the page images of Pufendorf, De statu imperii Germanici ("Veronae, apud Franciscum Giulium" 1667;
# Staatsbibliothek zu Berlin, PPN575569220; siglum PSI67), cut to the page that each photograph is of.
# The SBB photographs show the open book in its cradle (1275 x 1910 px): the page, a strip of the facing page across the gutter,
# the binding and a black ground. The crop: ink pixels (darker than 110) whose 21-px neighbourhood is paper (mean above 150);
# the widest band of ink columns (gaps under 30 px joined) is the page's type, the facing page's strip a narrower band apart;
# a band wider than 790 px (the facing page's strip joined to the type) is cut to the 760 px from its outer edge; then the rows with ink in that band, from the
# first to the last block (gaps under 70 px joined) that holds 0.5 % of the band's ink; 28 px of margin all round.
# In: work/pufendorf_statu/sbb/raw/p<NNNN>.jpg. Out: work/pufendorf_statu/img/p<NNNN>.jpg (grayscale) and clips.json.
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'pufendorf_statu')
RAW, OUT = os.path.join(D, 'sbb', 'raw'), os.path.join(D, 'img')
os.makedirs(OUT, exist_ok=True)
a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1, 271)
CJ = os.path.join(OUT, 'clips.json')
clips = json.load(open(CJ)) if os.path.exists(CJ) else {}

def box_mean(g, r):
    c = np.cumsum(np.cumsum(np.pad(g, ((1, 0), (1, 0))), 0), 1)
    h, w = g.shape
    y0 = np.clip(np.arange(h) - r, 0, h); y1 = np.clip(np.arange(h) + r + 1, 0, h)
    x0 = np.clip(np.arange(w) - r, 0, w); x1 = np.clip(np.arange(w) + r + 1, 0, w)
    s = c[y1][:, x1] - c[y0][:, x1] - c[y1][:, x0] + c[y0][:, x0]
    return s / ((y1 - y0)[:, None] * (x1 - x0)[None, :])

def runs(mask, gap):
    """Runs of True, gaps up to `gap` joined: [(start, end)]."""
    idx = np.flatnonzero(mask)
    if not len(idx): return []
    out = [[idx[0], idx[0]]]
    for i in idx[1:]:
        if i - out[-1][1] <= gap: out[-1][1] = i
        else: out.append([i, i])
    return [(s, e + 1) for s, e in out]

for n in range(a, b + 1):
    f = os.path.join(RAW, 'p%04d.jpg' % n)
    if not os.path.exists(f): continue
    im = Image.open(f).convert('L'); g = np.asarray(im, dtype=np.float32)
    h, w = g.shape
    m = box_mean(g, 10)
    ink = (g < 110) & (m > 150)
    mid = ink[int(h * 0.15):int(h * 0.85)]
    col = mid.sum(0)
    cr = runs(col > 3, 30)
    rr = runs(ink[:, max(cr, key=lambda r: r[1] - r[0])[0]:max(cr, key=lambda r: r[1] - r[0])[1]].sum(1) > 2, 70) if cr else []
    if not cr or not rr:
        clips[str(n)] = None; im.save(os.path.join(OUT, 'p%04d.jpg' % n), quality=90); continue
    x0, x1 = max(cr, key=lambda r: r[1] - r[0])
    padl = padr = 28
    if x1 - x0 > 790:
        # the facing page's strip runs into the type with no clear gap: the type is 740-750 px wide, so the page is the
        # 760 px from its outer edge (right on a recto, left on a verso; page = image - 30, rectos odd), 10 px margin
        if (n - 30) % 2: x0 = x1 - 760; padl = 10
        else: x1 = x0 + 760; padr = 10
    row = ink[:, x0:x1].sum(1)
    rr = runs(row > 2, 70)
    # every block of rows with a real share of the ink: running head, chapter heading and text can stand far apart
    tot = row.sum()
    keep = [r for r in rr if row[r[0]:r[1]].sum() >= 0.005 * tot and r[1] - r[0] >= 8] or rr
    y0, y1 = min(r[0] for r in keep), max(r[1] for r in keep)
    pad = 28
    box = [int(max(0, x0 - padl)), int(max(0, y0 - pad)), int(min(w, x1 + padr)), int(min(h, y1 + pad))]
    clips[str(n)] = {'box': box, 'bands': [[int(s), int(e)] for s, e in cr]}
    im.crop(box).save(os.path.join(OUT, 'p%04d.jpg' % n), quality=92)
json.dump(clips, open(CJ, 'w'), indent=0)
print(len([k for k in clips if clips[k]]), 'pages cut')
