# fetch_halves.py <archive.org id> <VOL> <first scan> <last scan>: the full-size page image of each leaf from archive.org's
# page service, cropped to the printed area and cut into an upper part (top 55%) and a lower part (bottom 55%), as grayscale
# JPEG in work/scans/img/<VOL>H/p<NNNN>_a.jpg and _b.jpg. For books whose notes or Greek are too small to read in the whole-page
# image of fetch_pages.py: each part is read at about one and a half times the scale.
import sys, os, io, time, urllib.request
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
IA, VOL, LO, HI = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
out = os.path.join(WORK, 'scans', 'img', VOL + 'H'); os.makedirs(out, exist_ok=True)
for s in range(LO, HI + 1):
    pa, pb = (os.path.join(out, 'p%04d_%s.jpg' % (s, x)) for x in 'ab')
    if os.path.exists(pb): continue
    for k in range(4):
        try:
            data = urllib.request.urlopen('https://archive.org/download/%s/page/n%d.jpg' % (IA, s - 1), timeout=120).read(); break
        except Exception as e:
            print('retry', s, e); time.sleep(5 * (k + 1))
    else: sys.exit('failed at scan %d' % s)
    im = Image.open(io.BytesIO(data)).convert('L')
    a = np.asarray(im) < 150
    # the printed area: columns and rows with more than 1% dark pixels, ignoring the outer 3% (scanner edges)
    w, h = im.size; m = int(0.03 * w)
    cols = np.where(a[:, m:w - m].sum(0) > 0.01 * h)[0] + m; rows = np.where(a[m:h - m, :].sum(1) > 0.01 * w)[0] + m
    if len(cols) and len(rows):
        pad = int(0.02 * w)
        im = im.crop((max(0, cols[0] - pad), max(0, rows[0] - pad), min(w, cols[-1] + 1 + pad), min(h, rows[-1] + 1 + pad)))
    W, H = im.size
    im.crop((0, 0, W, int(0.55 * H))).save(pa, quality=90)
    im.crop((0, int(0.45 * H), W, H)).save(pb, quality=90)
print(VOL, LO, HI, 'done')
