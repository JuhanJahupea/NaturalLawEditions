# halves.py <SIGLUM> <scan> [<scan> ...]: the upper (0-0.55) and lower (0.45-1) part of each page at the scan's full resolution,
# for a second reading of small type (Greek, annotations): work/scans/img/<SIGLUM>h/p<NNNN>a.jpg and p<NNNN>b.jpg. Uses clips.json of render2.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
import pymupdf as fitz
sig = sys.argv[1]; B = WORK + '/scans'; out = '%s/img/%sh' % (B, sig); os.makedirs(out, exist_ok=True)
C = json.load(open('%s/img/%s/clips.json' % (B, sig))); d = fitz.open('%s/pdf/%s.pdf' % (B, sig))
for s in map(int, sys.argv[2:]):
    c = C[str(s)]; W, H = c[2] - c[0], c[3] - c[1]
    for tag, y0, y1 in (('a', 0, 0.55), ('b', 0.45, 1)):
        clip = fitz.Rect(c[0], c[1] + y0 * H, c[2], c[1] + y1 * H); sc = min(1560 / clip.width, 1560 / clip.height)
        d[s - 1].get_pixmap(matrix=fitz.Matrix(sc, sc), clip=clip, colorspace=fitz.csGRAY, annots=False).save('%s/p%04d%s.jpg' % (out, s, tag), jpg_quality=85)
print(out, len(sys.argv) - 2, 'pages')
