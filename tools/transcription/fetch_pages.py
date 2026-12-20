# fetch_pages.py <archive.org id> <VOL> <first scan> <last scan> [--trim]: page images from archive.org's page service
# (https://archive.org/download/<id>/page/n<scan - 1>.jpg, the full-size image of each leaf), as grayscale JPEG scaled to fit
# 1300 x 1560 px, written to work/scans/img/<VOL>/p<NNNN>.jpg (NNNN = scan = leaf + 1, as tools/transcription/render2.py numbers
# the pages of a PDF). For items whose PDF is too large to fetch whole. --trim crops a white scan to its printed area first
# (rows and columns with more than 2 dark pixels, a 1.5% margin), for scans of a small page on a large white sheet.
import sys, os, io, time, urllib.request
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
IA, VOL, LO, HI = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); TRIM = '--trim' in sys.argv
out = os.path.join(WORK, 'scans', 'img', VOL); os.makedirs(out, exist_ok=True)
for s in range(LO, HI + 1):
    p = os.path.join(out, 'p%04d.jpg' % s)
    if os.path.exists(p): continue
    for k in range(4):
        try:
            data = urllib.request.urlopen('https://archive.org/download/%s/page/n%d.jpg' % (IA, s - 1), timeout=120).read(); break
        except Exception as e:
            print('retry', s, e); time.sleep(5 * (k + 1))
    else: sys.exit('failed at scan %d' % s)
    im = Image.open(io.BytesIO(data)).convert('L')
    if TRIM:
        a = np.asarray(im) < 150
        xs = np.where(a.sum(0) > 2)[0]; ys = np.where(a.sum(1) > 2)[0]
        if len(xs) and len(ys):
            pad = int(0.015 * im.width)
            im = im.crop((max(0, xs[0] - pad), max(0, ys[0] - pad), min(im.width, xs[-1] + 1 + pad), min(im.height, ys[-1] + 1 + pad)))
    sc = min(1300 / im.width, 1560 / im.height, 1.0)
    if sc < 1: im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    im.save(p, quality=88)
print(VOL, LO, HI, 'done')
