# habitu_gaps.py map|prep|apply: the gaps of the EEBO-TCP text of Crull's translation of Pufendorf's De habitu religionis
# (Of the Nature and Qualification of Religion, London 1698; TCP A56257). The keyers marked 262 places they could not read
# (<gap reason="illegible">, mostly a letter or two at a line end) and left out 9 words in Greek or Hebrew (<gap reason="foreign">).
# They worked from the EEBO images; this reads the gaps from another copy, the Google scan archive.org natureandqualif00crulgoog
# (206 images, one page each).
#  map: matches every TCP page to a Google image by letter 5-grams of the TCP text and of the image's OCR (djvu.xml);
#    writes work/habitu/eng/pagemap.json {tcp page index: image index}.
#  prep <out dir> [pages per batch]: numbers the gaps G1 ... in order; for each TCP page with a gap, crops its Google image
#    into three bands and writes reading batches <out>/in/bNNN.txt (prompt: TRANSCRIBE_PROMPT_CULVERWELL_GAPS.md, whose
#    rules serve here) and <out>/gaps.json.
#  apply <out dir> <dest>: merges the readings (out/bNNN.json) into <dest> (texts/pufendorf-de-habitu-1687/crull_gaps.json).
import sys, os, re, json, io, time, urllib.request, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from culverwell_gaps import render
XML = os.path.join(ROOT, 'texts', 'pufendorf-de-habitu-1687', 'A56257.xml')
ITEM = 'natureandqualif00crulgoog'
BIM = 'bim_early-english-books-1641-1700_of-the-nature-and-qualif_pufendorf-samuel_1698'   # the EEBO film, for pages the Google copy lacks
ENG = os.path.join(WORK, 'habitu', 'eng')
def pages():
    s = open(XML).read(); b = s[s.index('<text'):]
    parts = re.split(r'(<pb [^>]*/>)', b); out = []
    for x in parts:
        if x.startswith('<pb '): out.append([x, ''])
        elif out: out[-1][1] += x
    return out
def norm(t):
    t = t.replace('ſ', 's').lower().replace('j', 'i').replace('v', 'u')
    t = t.replace('s', 'f')   # the OCR reads long s as f
    return re.sub(r'[^a-z]', '', t)
def grams(t, n=5):
    t = norm(t); return collections.Counter(t[i:i + n] for i in range(len(t) - n + 1))
def ocr_pages(fn):
    x = open(fn).read()
    return [' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', o)) for o in re.split(r'<OBJECT ', x)[1:]]
def fetch(src, dest):
    if os.path.exists(dest): return
    item, k = (ITEM if src[0] == 'g' else BIM), src[1]
    url = 'https://archive.org/download/%s/page/n%d.jpg' % (item, k)
    for a in range(4):
        try:
            data = urllib.request.urlopen(url, timeout=120).read(); break
        except Exception:
            time.sleep(5 * (a + 1))
    else: raise SystemExit('fetch failed ' + url)
    from PIL import Image
    im = Image.open(io.BytesIO(data)).convert('L')
    small = im.resize((im.width // 8, im.height // 8))
    W, H = small.size; px = small.load()
    # the text block: columns and rows darker than the page's mean
    cm = [sum(px[x, y] for y in range(H)) / H for x in range(W)]; rm = [sum(px[x, y] for x in range(W)) / W for y in range(H)]
    mc, mr = sum(cm) / W, sum(rm) / H
    cols = [x for x in range(W) if cm[x] < mc - 4]; rows = [y for y in range(H) if rm[y] < mr - 4]
    x0, x1 = (max(cols[0] - 6, 0) * 8, min(cols[-1] + 6, W) * 8) if cols else (0, im.width)
    y0, y1 = (max(rows[0] - 6, 0) * 8, min(rows[-1] + 6, H) * 8) if rows else (0, im.height)
    page = im.crop((x0, y0, x1, y1)); h = page.height; ov = int(h * 0.04)
    for n, (a, b) in enumerate([(0, h // 3 + ov), (h // 3 - ov, 2 * h // 3 + ov), (2 * h // 3 - ov, h)]):
        band = page.crop((0, a, page.width, b)); sc = 1500 / band.width
        band.resize((1500, int(band.height * sc))).save(dest.replace('.jpg', '_%s.jpg' % 'abc'[n]), quality=88)
    open(dest, 'w').write('ok')
if __name__ == "__main__" and sys.argv[1] == "map":
    # the OCR of each image (eng_djvu.xml, bim_djvu.xml: the items' _djvu.xml files). The Google copy lacks pages and repeats
    # some (images 140-165 hold pp. 122-147 twice, in disorder), so a page goes to its best Google image if that scores
    # 0.35 or more, else to its best EEBO image.
    OG = [grams(o) for o in ocr_pages(os.path.join(ENG, 'eng_djvu.xml'))]
    OB = [grams(o) for o in ocr_pages(os.path.join(ENG, 'bim_djvu.xml'))]
    PM = {}; low = []
    for k, (pb, xml) in enumerate(pages()):
        g = grams(render(xml, [0])); n = sum(g.values())
        if n < 40: continue
        sg, ig = max((sum((g & O).values()) / n, i) for i, O in enumerate(OG))
        sb, ib = max((sum((g & O).values()) / n, i) for i, O in enumerate(OB))
        if sg >= 0.35: PM[k] = ['g', ig]
        elif sb >= 0.35: PM[k] = ['b', ib]; low.append((k, 'bim', round(sb, 2)))
        elif PM.get(k - 1, [''])[0] == 'b': PM[k] = ['b', PM[k - 1][1] + 1]; low.append((k, 'bim, next image', round(sb, 2)))   # italic OCR
        else: low.append((k, 'none', round(sg, 2), round(sb, 2)))
    json.dump(PM, open(os.path.join(ENG, 'pagemap.json'), 'w'))
    print(len(PM), 'pages mapped; from the EEBO film or none:', low)
elif __name__ == "__main__" and sys.argv[1] == "prep":
    out = sys.argv[2]; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    img = os.path.join(ENG, 'crops'); os.makedirs(img, exist_ok=True)
    PM = json.load(open(os.path.join(ENG, 'pagemap.json'))); gid = [0]; todo = []; gaps = {}
    for k, (pb, xml) in enumerate(pages()):
        before = gid[0]; t = render(xml, gid)
        if gid[0] > before:
            todo.append((k, t))
            for g in range(before + 1, gid[0] + 1): gaps['G%d' % g] = {'page': k}
    per = int(sys.argv[3]) if len(sys.argv) > 3 else 14
    for b in range(0, len(todo), per):
        name = 'b%03d' % (b // per); o = []
        for k, t in todo[b:b + per]:
            stem = os.path.join(img, 'p%03d.jpg' % k); fetch(PM[str(k)], stem)
            o.append('=============== PAGE %d ===============\nimages: %s\n\n%s\n' % (k, ', '.join(stem.replace('.jpg', '_%s.jpg' % c) for c in 'abc'), t))
        open('%s/in/%s.txt' % (out, name), 'w').write('\n'.join(o))
        print(name, len(todo[b:b + per]), 'pages', flush=True)
    json.dump(gaps, open(out + '/gaps.json', 'w'))
    print(len(todo), 'pages,', gid[0], 'gaps')
elif __name__ == "__main__" and sys.argv[1] == "apply":
    out, dest = sys.argv[2], sys.argv[3]; G = json.load(open(out + '/gaps.json')); R = {}
    for f in sorted(os.listdir(out + '/out')):
        for r in json.load(open(os.path.join(out, 'out', f))).get('gaps', []): R[r['id']] = r
    s = open(XML).read(); b = s[s.index('<text'):]
    kinds = ['foreign' if 'foreign' in m.group(1) else 'illegible' for m in re.finditer(r'<gap ([^>]*)>', b)]
    miss = [g for g in G if g not in R]
    print(len(R), 'read;', len(miss), 'missing', miss[:20], ';', sum(1 for r in R.values() if not r.get('sure')), 'not sure')
    json.dump({g: {**G[g], 'tcp': kinds[int(g[1:]) - 1], **{k: v for k, v in R[g].items() if k != 'id'}} for g in G if g in R},
              open(dest, 'w'), ensure_ascii=False, indent=0)
