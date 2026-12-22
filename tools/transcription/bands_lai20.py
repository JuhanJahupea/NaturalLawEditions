# bands_lai20.py: for each page of LAI20 cut by crop_quarters.py, the band around the cut between the top and bottom halves of
# each column (work/scans/img/LAI20/p<NNNN>_sL.jpg, _sR.jpg), from the full-size leaf in work/scans/full/LAI20, so that a line
# standing whole in neither half can be read whole.
import os, json, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'scans', 'img', 'LAI20'); cuts = json.load(open(os.path.join(D, 'cuts.json')))
for n, c in sorted(cuts.items()):
    im = Image.open(os.path.join(WORK, 'scans', 'full', 'LAI20', 'n%04d.jpg' % int(n))).convert('L'); w, h = im.size
    g = c['gutter']
    for side, (x0, x1), y in (('L', (0, g + 12), c['cutL']), ('R', (g - 12, w), c['cutR'])):
        im.crop((x0, max(0, y - 160), x1, min(h, y + 160))).save(os.path.join(D, 'p%04d_s%s.jpg' % (int(n), side)), quality=88)
print(len(cuts), 'pages')
