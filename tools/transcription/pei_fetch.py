# pei_fetch.py [first last] [--jobs N]: page images of Pufendorf, Einleitung zu der Historie (Frankfurt am Main 1682), the
# SLUB Dresden copy Hist.univ.A.951-1 as the Deutsches Textarchiv serves it
# (https://www.deutschestextarchiv.de/media/images/pufendorf_einleitung_1682/pufendorf_einleitung_1682_<NNNN>_1600px.jpg,
# NNNN = DTA image = scan, 1-944; the same numbering as the facs of DTA's TEI text). Writes, under
# work/pufendorf_einleitung/scans (NLE_WORK for the shared tools):
#   full/PEI82/p<NNNN>.jpg   the 1600 px image in grayscale (for crops);
#   img/PEI82/p<NNNN>.jpg    the page scaled to fit 1300 x 1560 px (as render2.py and fetch_pages.py);
#   img/PEI82h/p<NNNN>a.jpg and p<NNNN>b.jpg  the upper (0-0.55) and lower (0.45-1) part, each to fit 1560 x 1560 px
#                            (as halves.py), for the readers of the Fraktur.
# Skips files already written. Default range: scans 1-944.
import sys, os, io, time, urllib.request, concurrent.futures
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = os.path.join(ROOT, 'work', 'pufendorf_einleitung', 'scans')
URL = 'https://www.deutschestextarchiv.de/media/images/pufendorf_einleitung_1682/pufendorf_einleitung_1682_%04d_1600px.jpg'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
LO, HI = (int(args[0]), int(args[1])) if len(args) == 2 else (1, 944)
JOBS = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 6
D = {k: os.path.join(B, k) for k in ('full/PEI82', 'img/PEI82', 'img/PEI82h')}
for d in D.values(): os.makedirs(d, exist_ok=True)
def fit(im, w, h):
    sc = min(w / im.width, h / im.height, 1.0)
    return im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS) if sc < 1 else im
def one(s):
    f = os.path.join(D['full/PEI82'], 'p%04d.jpg' % s)
    if not os.path.exists(f):
        for k in range(5):
            try:
                data = urllib.request.urlopen(URL % s, timeout=120).read()
                if data[:2] != b'\xff\xd8': raise ValueError('not a JPEG')
                break
            except Exception as e:
                time.sleep(5 * (k + 1))
        else: return s, 'failed'
        Image.open(io.BytesIO(data)).convert('L').save(f, quality=88)
    im = Image.open(f)
    p = os.path.join(D['img/PEI82'], 'p%04d.jpg' % s)
    if not os.path.exists(p): fit(im, 1300, 1560).save(p, quality=88)
    for tag, y0, y1 in (('a', 0, 0.55), ('b', 0.45, 1)):
        h = os.path.join(D['img/PEI82h'], 'p%04d%s.jpg' % (s, tag))
        if not os.path.exists(h): fit(im.crop((0, round(y0 * im.height), im.width, round(y1 * im.height))), 1560, 1560).save(h, quality=85)
    return s, 'ok'
with concurrent.futures.ThreadPoolExecutor(JOBS) as ex:
    res = list(ex.map(one, range(LO, HI + 1)))
bad = [s for s, r in res if r != 'ok']
print('PEI82 scans %d-%d: %d ok, failed %s' % (LO, HI, len(res) - len(bad), bad))
