# seams_suarez.py: for each two-column page cut by crop_quarters.py (work/scans/img/<VOL>/cuts.json), two band images around the
# cut between top and bottom halves, p<NNNN>_sL.jpg (left column) and p<NNNN>_sR.jpg (right column), 240 px above and below the
# cut at full resolution (a one-column page: p<NNNN>_s.jpg, the full width), for the second reader (CHECK_PROMPT_SUAREZ.md): a line that stands whole in neither half is whole here.
import os, sys, json
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
H = 240
for vol in ('LEG12', 'DFI13', 'TRV21'):
    d = WORK + '/scans/img/' + vol; cuts = json.load(open(d + '/cuts.json')); n = 0
    for s, c in cuts.items():
        im = Image.open('%s/full/n%04d.jpg' % (d, int(s))); w, h = im.size
        if c.get('single'):
            im.crop((0, c['cut'] - H, w, c['cut'] + H)).save('%s/p%04d_s.jpg' % (d, int(s)), quality=88); n += 1; continue
        g = c['gutter']
        for side, box in (('L', (0, c['cutL'] - H, g + 12, c['cutL'] + H)), ('R', (g - 12, c['cutR'] - H, w, c['cutR'] + H))):
            im.crop(box).save('%s/p%04d_s%s.jpg' % (d, int(s), side), quality=88); n += 1
    print(vol, n)
