# mvg_sf_read.py: a second reading of the passage of the Edinburgh Review (pp. 519-522) that the Works leave out and that
# mackintosh-state-of-france-1815 puts back from the page images (SF_INSERT in tools/transcription/mvg_data.py).
# Writes work/mackintosh/sfread/batch.txt (the passage as the edition has it, paragraph by paragraph) and the crops of the
# passage from both copies of the Review: the Toronto copy (work/mackintosh/img/eviewo24londuoft_530-533.jpg) and the microfilm
# (archive.org sim_edinburgh-review-critical-journal_1815-02_24_48, leaves 246-249, saved in work/mackintosh/dl_sf/), and the
# jobs file for one Claude Opus reader (prompt tools/transcription/SF_READ_PROMPT_MVG.md).
import importlib.util, json, os, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'mackintosh'); OUT = os.path.join(W, 'sfread'); os.makedirs(os.path.join(OUT, 'crops'), exist_ok=True)
src = open(os.path.join(ROOT, 'tools', 'transcription', 'mvg_data.py'), encoding='utf-8').read()
a = src.index('SF_INSERT = ('); b = src.index('\n])\n', a) + 4
ns = {}; exec(src[a:b], ns)
end, texts, notes = ns['SF_INSERT']
# (page, Toronto leaf, film leaf, the parts of the page that hold the passage, as fractions of its height)
PAGES = [(519, 530, 246, [(0.55, 1.0)]), (520, 531, 247, [(0.0, 0.38), (0.33, 0.70), (0.65, 1.0)]),
         (521, 532, 248, [(0.0, 0.38), (0.33, 0.70), (0.65, 1.0)]), (522, 533, 249, [(0.0, 0.20)])]
crops = []
for pg, tl, fl, cuts in PAGES:
    for name, path in (('copy1', os.path.join(W, 'img', 'eviewo24londuoft_%d.jpg' % tl)), ('copy2', os.path.join(W, 'dl_sf', 'sim_%d.jpg' % fl))):
        im = Image.open(path).convert('L')
        for k, (y0, y1) in enumerate(cuts):
            c = im.crop((0, int(y0 * im.size[1]), im.size[0], int(y1 * im.size[1])))
            if c.size[0] > 1500: c = c.resize((1500, int(c.size[1] * 1500 / c.size[0])), Image.LANCZOS)
            p = os.path.join(OUT, 'crops', 'p%d_%s_%d.jpg' % (pg, name, k + 1)); c.save(p, quality=90)
            crops.append((pg, name, k + 1, p))
with open(os.path.join(OUT, 'batch.txt'), 'w', encoding='utf-8') as f:
    f.write('THE PASSAGE AS THE EDITION HAS IT. <i>…</i> marks italics, <br> a new line, [0] and [1] the calls of the two notes '
            '(the print marks both *). It follows the words "%s" on p. 519 and ends before "But to return" on p. 522.\n\n' % end)
    for i, t in enumerate(texts): f.write('P%d: %s\n\n' % (i + 1, t))
    for i, t in enumerate(notes): f.write('NOTE [%d]: %s\n\n' % (i, t))
    f.write('IMAGES (copy 1 is the Toronto copy, copy 2 the microfilm of another copy of the same printing; each page cut into parts from the top):\n')
    for pg, name, k, p in crops: f.write('p. %d, %s, part %d: %s\n' % (pg, name, k, p))
jobs = [{'agent': 1, 'model': 'Claude Opus', 'batch': 'sf-r1', 'items': len(texts) + len(notes), 'images': len(crops),
         'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (os.path.join(ROOT, 'tools', 'transcription', 'SF_READ_PROMPT_MVG.md'),
                                                                      os.path.join(OUT, 'batch.txt'), os.path.join(OUT, 'out.json'))}]
json.dump(jobs, open(os.path.join(OUT, 'jobs_read.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(texts), 'paragraphs', len(notes), 'notes', len(crops), 'crops')
