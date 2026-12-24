# mvg_tess.py <image dir> <out.json>: Tesseract (eng) on the leaves of an archive.org film saved as <dir>/n<leaf>.jpg; writes the
# words with their boxes, by leaf: {"leaves": {"<leaf>": [[word, left, top, right, bottom, line], ...]}, "size": {"<leaf>": [w, h]}}.
# Used for the Discourse of 1800 and the Letter to Pitt (tools/transcription/mvg_ds1800.py, mvg_lp_check.py): a second OCR beside
# archive.org's. Long s is read as f, as in the djvu OCR.
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

D, OUT = sys.argv[1], sys.argv[2]
files = sorted((int(re.match(r'n(\d+)\.jpg$', f).group(1)), f) for f in os.listdir(D) if re.match(r'n\d+\.jpg$', f))
old = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {'leaves': {}, 'size': {}}


def one(lf):
    leaf, f = lf
    if str(leaf) in old['leaves']: return leaf, old['leaves'][str(leaf)], old['size'][str(leaf)]
    p = os.path.join(D, f)
    r = subprocess.run(['tesseract', p, 'stdout', '-l', 'eng', '--psm', '3', 'tsv'], capture_output=True, text=True,
                       env=dict(os.environ, OMP_THREAD_LIMIT='1'))   # one thread each: four processes side by side
    ws = []
    for row in r.stdout.splitlines()[1:]:
        c = row.split('\t')
        if len(c) < 12 or c[0] != '5' or not c[11].strip(): continue
        l, t, w, h = map(int, c[6:10])
        ws.append([c[11], l, t, l + w, t + h, '%s.%s.%s' % (c[2], c[3], c[4])])
    return leaf, ws, list(Image.open(p).size)


with ThreadPoolExecutor(4) as ex:
    for leaf, ws, sz in ex.map(one, files):
        old['leaves'][str(leaf)] = ws; old['size'][str(leaf)] = sz
json.dump(old, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(old['leaves']), 'leaves', sum(len(v) for v in old['leaves'].values()), 'words')
