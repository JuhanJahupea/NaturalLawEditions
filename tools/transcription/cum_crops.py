# cum_crops.py <places.json> <out dir>: crops of a few lines of the page images of Cumberland, De legibus naturae (London 1672)
# and of Maxwell's English (London 1727), for a second reading of single places (J17, 2026-12-24): the marks of doubt of the
# transcription, two Greek glosses, and checks found while realigning the English.
#  - Images: archive.org page/n<leaf>.jpg at full resolution (leaf = scan - 1), saved under work/cum_hires/<VOL>/. The copies:
#    CUM72 the Berkeley copy (delegibusnaturae00cumb), CUM72M the Michigan copy (delegibusnatura00cumbgoog; it has the whole book,
#    so it is the second copy for the Berkeley pages), EEBO the British Library copy on the EEBO film
#    (bim_early-english-books-1641-1700_de-legibus-natur_cumberland-richard_1672; the second copy for the Michigan Prolegomena),
#    MAX27 the York copy of Maxwell (treatiseoflawsof00cumbuoft; no second copy is open on archive.org).
#  - Lines: the archive.org OCR with its boxes (hOCR; the Michigan copy: djvu XML), work/scans/ocr/CUM72_hocr.html and
#    work/cum_hires/{max27_hocr,eebo_hocr,cum72m_djvu}/. A place gives words of its line ("anchor"); the OCR line that shares the
#    most letters with them (long s, f and s as one letter, u and v, i and j) is the place; the crop takes the lines around it
#    ("before", "after", default 2) across the width of the text. A place on a page the OCR cannot read gives "box": fractions
#    [y0, y1] of the page height (the OCR page is then the scan). A place on a second copy gives "find": words to find the page by
#    (the first page whose OCR holds most of them, searched from "near" on). Otherwise the image is the one within 12 of the scan
#    whose OCR line best holds the anchor: the archive.org image numbers drift from the PDF pages.
#  - places.json: [{"id", "vol", "scan" (or "find" and "near"), "anchor" or "box", "before", "after"}]. Writes <out>/<id>.jpg and
#    <out>/crops.json (the id, the page, the box, the OCR text of the lines). Run with python3 -I (it reads downloaded files).
import difflib, json, os, re, sys, time, unicodedata, urllib.request
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); W = os.path.join(ROOT, 'work')
IA = {'CUM72': 'delegibusnaturae00cumb', 'CUM72M': 'delegibusnatura00cumbgoog', 'MAX27': 'treatiseoflawsof00cumbuoft',
      'EEBO': 'bim_early-english-books-1641-1700_de-legibus-natur_cumberland-richard_1672'}
OCR = {'CUM72': ('hocr', W + '/scans/ocr/CUM72_hocr.html'), 'MAX27': ('hocr', W + '/cum_hires/max27_hocr/hocr.html'),
       'EEBO': ('hocr', W + '/cum_hires/eebo_hocr/hocr.html'), 'CUM72M': ('djvu', W + '/cum_hires/cum72m_djvu/djvu.xml')}
def norm(s):
    s = unicodedata.normalize('NFD', s.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe'))
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z]', '', s).replace('f', 's').replace('v', 'u').replace('j', 'i')
_cache = {}
def pages(vol):
    """[(width, height, [(x0, y0, x1, y1, text), ...]), ...] by leaf."""
    if vol in _cache: return _cache[vol]
    kind, path = OCR[vol]; src = open(path, encoding='utf-8', errors='replace').read(); out = []
    if kind == 'hocr':
        for pg in src.split('class="ocr_page"')[1:]:
            w, h = map(int, re.search(r'bbox 0 0 (\d+) (\d+)', pg).groups()); lines = []
            for ln in pg.split('class="ocr_line"')[1:]:
                x0, y0, x1, y1 = map(int, re.search(r'bbox (\d+) (\d+) (\d+) (\d+)', ln).groups())
                words = re.findall(r'class="ocrx_word"[^>]*>([^<]*)<', ln)
                lines.append((x0, y0, x1, y1, ' '.join(x.strip() for x in words)))
            out.append((w, h, lines))
    else:
        for pg in src.split('<OBJECT')[1:]:
            w, h = int(re.search(r'width="(\d+)"', pg).group(1)), int(re.search(r'height="(\d+)"', pg).group(1)); lines = []
            for ln in re.findall(r'<LINE>(.*?)</LINE>', pg, re.S):
                ws = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*">([^<]*)</WORD>', ln)
                if not ws: continue
                lines.append((min(int(x[0]) for x in ws), min(int(x[3]) for x in ws), max(int(x[2]) for x in ws), max(int(x[1]) for x in ws),
                              ' '.join(x[4] for x in ws)))
            out.append((w, h, lines))
    _cache[vol] = out; return out
def access(vol):
    """The leaves (scandata leafNum) that are in the access formats, in order: page/n<i>.jpg is the i-th of them, while the hOCR
    has a page for every leaf (MAX27: leaf 0 and leaves 728-729 are not in the PDF or the page images)."""
    d = os.path.join(W, 'cum_hires', 'scandata'); os.makedirs(d, exist_ok=True); f = os.path.join(d, vol.lower() + '.xml')
    if not os.path.exists(f): urllib.request.urlretrieve('https://archive.org/download/%s/%s_scandata.xml' % (IA[vol], IA[vol]), f)
    pg = re.findall(r'<page leafNum="(\d+)">(.*?)</page>', open(f, encoding='utf-8').read(), re.S)
    return [int(n) for n, b in pg if '<addToAccessFormats>false' not in b]
def image(vol, leaf):
    n = access(vol).index(leaf) if OCR[vol][0] == 'hocr' else leaf    # the djvu XML has the access pages only
    d = os.path.join(W, 'cum_hires', vol); os.makedirs(d, exist_ok=True); f = os.path.join(d, 'n%d.jpg' % n)
    if not os.path.exists(f):
        for k in range(4):
            try:
                urllib.request.urlretrieve('https://archive.org/download/%s/page/n%d.jpg' % (IA[vol], n), f); break
            except Exception as e:
                print('retry', vol, leaf, e); time.sleep(5)
    return Image.open(f).convert('L')
def find_page(vol, words, near):
    ks = [norm(w) for w in words]; best = None
    for leaf, (w, h, lines) in enumerate(pages(vol)):
        if leaf < near: continue
        t = norm(' '.join(l[4] for l in lines)); n = sum(1 for k in ks if k and k in t)
        if n and (best is None or n > best[0]): best = (n, leaf)
        if n == len(ks): break
    return best[1]
def locate(lines, anchor):
    a = norm(anchor); score = []
    for i in range(len(lines)):
        t = norm(lines[i][4]); sm = difflib.SequenceMatcher(None, a, t, autojunk=False)
        score.append(sum(b.size for b in sm.get_matching_blocks() if b.size >= 3))
    return max(range(len(lines)), key=lambda i: score[i])
places, out = json.load(open(sys.argv[1])), sys.argv[2]; os.makedirs(out, exist_ok=True); log = []
for p in places:
    vol = p['vol']
    if 'find' in p: leaf = find_page(vol, p['find'], p.get('near', 0))
    elif 'anchor' in p:   # the image numbers drift from the PDF's (MAX27: 820 images, 812 PDF pages): the leaf near the scan whose line best holds the anchor
        a = norm(p['anchor']); P_ = pages(vol); best = None
        for lf in range(max(0, p['scan'] - 12), min(len(P_), p['scan'] + 12)):
            for l in P_[lf][2]:
                sm = difflib.SequenceMatcher(None, a, norm(l[4]), autojunk=False); sc = sum(b.size for b in sm.get_matching_blocks() if b.size >= 3)
                if best is None or sc > best[0]: best = (sc, lf)
        leaf = best[1]
    else: leaf = p['scan'] if OCR[vol][0] == 'hocr' else p['scan'] - 1   # hOCR page = leafNum = PDF page up to the first leaf the PDF leaves out
    w, h, lines = pages(vol)[leaf]; im = image(vol, leaf); sx, sy = im.size[0] / w, im.size[1] / h
    body = [l for l in lines if (l[2] - l[0]) > 0.25 * w]           # the lines of the text block, not the running head or a margin note
    if 'box' in p:
        y0, y1 = p['box'][0] * h, p['box'][1] * h; x0 = min(l[0] for l in body); x1 = max(l[2] for l in body); sel = [l for l in lines if y0 <= l[1] <= y1]
    else:
        i = locate(lines, p['anchor']); sel = lines[max(0, i - p.get('before', 2)):i + p.get('after', 2) + 1]
        y0 = min(l[1] for l in sel); y1 = max(l[3] for l in sel)
        x0 = min([l[0] for l in body] + [l[0] for l in sel]); x1 = max([l[2] for l in body] + [l[2] for l in sel])
    m = 0.012 * w; box = (max(0, (x0 - m) * sx), max(0, (y0 - m) * sy), min(im.size[0], (x1 + m) * sx), min(im.size[1], (y1 + m) * sy))
    c = im.crop(tuple(int(v) for v in box))
    if c.size[0] > 1800: c = c.resize((1800, int(c.size[1] * 1800 / c.size[0])), Image.LANCZOS)
    c.save(os.path.join(out, p['id'] + '.jpg'), quality=88)
    log.append({'id': p['id'], 'vol': vol, 'scan': p.get('scan'), 'ocr_page': leaf, 'box': [int(v) for v in box], 'size': list(c.size), 'ocr': [l[4] for l in sel]})
    print(p['id'], vol, 'scan', p.get('scan'), 'OCR page %d' % leaf, c.size, '|', ' / '.join(l[4] for l in sel)[:160])
json.dump(log, open(os.path.join(out, 'crops.json'), 'w'), ensure_ascii=False, indent=1)
