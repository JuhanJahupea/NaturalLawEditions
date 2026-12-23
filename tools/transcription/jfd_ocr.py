# jfd_ocr.py: OCR of the ECCO film of Dorrington's The Divine Feudal Law (London 1703), archive.org
# bim_eighteenth-century_the-divine-feudal-law-o_pufendorf-samuel-freih_1703 (389 images, one page each). The film's own OCR
# (_djvu.txt) is unreadable on many pages; Tesseract (eng) reads the same images well. The images are downloaded to
# work/jus_feciale_en/ia/img/nNNN.jpg (page/n<leaf>_w1800.jpg). Four readings:
#   ocr/nNNN.txt   the image as it is (page segmentation 3);
#   flat/nNNN.txt  the film's black frame cut off and the background flattened (the image divided by a blurred copy of itself,
#                  then stretched): better on the grey, low-contrast frames;
#   head/nNNN.txt  the band of the running head (9-16 % of the height), where the page number stands (segmentation 6);
#   top/nNNN.txt   the top of the flattened page (6-26 % of its height): the running head and the first lines, where the full
#                  readings often lose the first lines (segmentation 6). jfd_qc.py places the page breaks with it.
# jfd_qc.py takes, leaf by leaf, the reading of the text that matches the XML better.
# Usage: python3 -I tools/transcription/jfd_ocr.py [jobs]
import concurrent.futures, glob, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'jus_feciale_en', 'ia')
for sub in ('ocr', 'flat', 'head', 'top'): os.makedirs(os.path.join(D, sub), exist_ok=True)
ENV = dict(os.environ, OMP_THREAD_LIMIT='1')
def tess(img, out, psm):
    r = subprocess.run(['tesseract', img, '-', '-l', 'eng', '--psm', str(psm)], check=True, capture_output=True, text=True, env=ENV)
    open(out, 'w', encoding='utf-8').write(r.stdout)
def flat(path, out, band=None):
    a = np.asarray(Image.open(path).convert('L'), dtype=np.float32); h, w = a.shape
    xs = np.where(a[int(h * 0.2):int(h * 0.8)].mean(axis=0) > 40)[0]; ys = np.where(a[:, int(w * 0.2):int(w * 0.8)].mean(axis=1) > 40)[0]
    a = a[ys[0]:ys[-1], xs[0]:xs[-1]]
    bg = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(25)), dtype=np.float32)
    r = np.clip(a / np.maximum(bg, 1) * 255, 0, 255)
    lo, hi = np.percentile(r, 1), np.percentile(r, 60)
    im = Image.fromarray(np.clip((r - lo) / max(1, hi - lo) * 255, 0, 255).astype(np.uint8))
    if band: im = im.crop((0, int(im.size[1] * band[0]), im.size[0], int(im.size[1] * band[1])))
    im.save(out)
def one(img):
    name = os.path.basename(img)[:-4]; n = 0
    o = os.path.join(D, 'ocr', name + '.txt')
    if not os.path.exists(o): tess(img, o, 3); n += 1
    o = os.path.join(D, 'flat', name + '.txt')
    if not os.path.exists(o):
        p = os.path.join(D, 'flat', name + '.png'); flat(img, p); tess(p, o, 3); os.remove(p); n += 1
    o = os.path.join(D, 'head', name + '.txt')
    if not os.path.exists(o):
        im = Image.open(img); w, h = im.size; p = os.path.join(D, 'head', name + '.png')
        im.crop((0, int(h * 0.09), w, int(h * 0.16))).save(p); tess(p, o, 6); os.remove(p); n += 1
    o = os.path.join(D, 'top', name + '.txt')
    if not os.path.exists(o):
        p = os.path.join(D, 'top', name + '.png'); flat(img, p, (0.06, 0.26)); tess(p, o, 6); os.remove(p); n += 1
    return n
imgs = sorted(glob.glob(os.path.join(D, 'img', 'n*.jpg')))
with concurrent.futures.ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as ex:
    n = sum(ex.map(one, imgs))
print('images', len(imgs), 'readings made now', n)
