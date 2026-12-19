# culverwell_gaps.py prep|apply: the gaps of the EEBO-TCP text of Culverwell's Discourse of the Light of Nature (London 1652, TCP A35416).
# The TCP keyers left out every word in a non-Latin alphabet (<gap reason="foreign">) and marked letters they could not read
# (<gap reason="illegible">). The Discourse with its front matter (TCP pages 0-233) has 586 and 65.
#  prep <out dir>: numbers the gaps G1 ... in order; for each page with a gap, crops the archive.org scan of the 1652 print
#    (bim_early-english-books-1641-1700_an-elegant-and-learned-d_culverwell-nathaniel_1652, image n<k-1> = TCP page k:
#    work/culverwell/pagemap.json, culverwell_map.py) into three
#    bands and writes reading batches <out>/in/bNNN.txt (prompt: TRANSCRIBE_PROMPT_CULVERWELL_GAPS.md) and <out>/gaps.json.
#  apply <out dir> <gaps file>: merges the readings (out/bNNN.json) into texts/culverwell-light-of-nature-1652/gaps.json.
import sys, os, re, json, io, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
XML = os.path.join(ROOT, 'texts', 'culverwell-light-of-nature-1652', 'A35416.xml')
ITEM = 'bim_early-english-books-1641-1700_an-elegant-and-learned-d_culverwell-nathaniel_1652'
END = 'THE Schiſme'   # the first treatise after the Discourse
def pages():
    s = open(XML).read(); b = s[s.index('<text'):]; b = b[:b.index(END)]
    parts = re.split(r'(<pb [^>]*/>)', b); out = []
    for x in parts:
        if x.startswith('<pb '): out.append([x, ''])
        elif out: out[-1][1] += x
    return out
def render(xml, gid):   # the page as plain text; gaps as ⟦G12 Greek or Hebrew⟧ / ⟦G13 1 letter illegible⟧
    def gap(m):
        gid[0] += 1; a = m.group(1)
        if 'foreign' in a: return '⟦G%d non-Latin⟧' % gid[0]
        ext = re.search(r'extent="([^"]+)"', a)
        return '⟦G%d %s illegible⟧' % (gid[0], ext.group(1) if ext else '')
    t = re.sub(r'<gap ([^>]*)>.*?</gap>|<gap ([^>]*)/>', lambda m: gap(re.match(r'(.*)', m.group(1) or m.group(2))), xml, flags=re.S)
    t = t.replace('<g ref="char:EOLhyphen"/>', '-').replace('<lb/>', '\n')
    t = re.sub(r'<note[^>]*>', ' [margin: ', t).replace('</note>', '] ')
    t = re.sub(r'</?hi[^>]*>', '*', t)
    t = re.sub(r'<head[^>]*>', '\n# ', t); t = re.sub(r'</p>|</head>|</l>', '\n', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'[ \t]+', ' ', t); t = re.sub(r'\n\s*', '\n', t)
    return t.replace('&amp;', '&').strip()
def fetch(k, dest):
    if os.path.exists(dest): return
    url = 'https://archive.org/download/%s/page/n%d.jpg' % (ITEM, k)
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
    cols = [x for x in range(W) if sum(px[x, y] for y in range(H)) / H > 110]
    rows = [y for y in range(H) if sum(px[x, y] for x in range(W)) / W > 110]
    x0, x1 = (cols[0] * 8, cols[-1] * 8) if cols else (0, im.width); y0, y1 = (rows[0] * 8, rows[-1] * 8) if rows else (0, im.height)
    page = im.crop((x0, y0, x1, y1)); h = page.height; ov = int(h * 0.04)
    for n, (a, b) in enumerate([(0, h // 3 + ov), (h // 3 - ov, 2 * h // 3 + ov), (2 * h // 3 - ov, h)]):
        band = page.crop((0, a, page.width, b)); sc = 1500 / band.width
        band.resize((1500, int(band.height * sc))).save(dest.replace('.jpg', '_%s.jpg' % 'abc'[n]), quality=88)
    open(dest, 'w').write('ok')
if __name__ == "__main__" and sys.argv[1] == "prep":
    out = sys.argv[2]; os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    img = os.path.join(WORK, 'culverwell', 'crops'); os.makedirs(img, exist_ok=True)
    PM = json.load(open(os.path.join(WORK, 'culverwell', 'pagemap.json'))); gid = [0]; todo = []; gaps = {}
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
    miss = [g for g in G if g not in R]
    print(len(R), 'read;', len(miss), 'missing', miss[:20])
    json.dump({g: {**G[g], **{k: v for k, v in R[g].items() if k != 'id'}} for g in G if g in R}, open(dest, 'w'), ensure_ascii=False, indent=0)
elif __name__ == "__main__" and sys.argv[1] == "final":
    # final <gaps dir> <zoom dir> <dest>: the first readings, replaced by the second (culverwell_zoom.py) where there is one
    gd, zd, dest = sys.argv[2], sys.argv[3], sys.argv[4]; G = json.load(open(gd + '/gaps.json')); R = {}; Z = {}
    for f in sorted(os.listdir(gd + '/out')):
        for r in json.load(open(os.path.join(gd, 'out', f))).get('gaps', []): R[r['id']] = r
    for f in sorted(os.listdir(zd + '/out')):
        for r in json.load(open(os.path.join(zd, 'out', f))).get('gaps', []): Z[r['id']] = r
    s = open(XML).read(); b = s[s.index('<text'):]; b = b[:b.index(END)]
    kinds = ['foreign' if 'foreign' in m.group(1) else 'illegible' for m in re.finditer(r'<gap ([^>]*)>', b)]
    out = {}
    FIX = {   # readings set by hand
        'G22': {'reading': 'that', 'word': 'that', 'sure': True, 'note': 'a blot in the scan; the errata name the word ("for there that read their")'},
        'G554': {'reading': 'αἱ πύλαι φωτὸς', 'lang': 'grc', 'sure': False, 'note': 'read from the page crop by hand (the first reader left it out); the accent on φωτὸς is not clear'},
    }
    for n, g in enumerate(G, 1):
        assert g == 'G%d' % n
        rec = {'page': G[g]['page'], 'tcp': kinds[n - 1]}
        r1 = R.get(g); r2 = Z.get(g)
        if r2:
            rec.update({k: v for k, v in r2.items() if k not in ('id', 'changed')}); rec['second'] = True
            if r1 and r1.get('reading') != r2.get('reading'): rec['first'] = r1.get('reading')
        elif r1: rec.update({k: v for k, v in r1.items() if k != 'id'})
        out[g] = rec
    for g, fix in FIX.items(): out[g].update(fix)
    miss = [g for g in out if not out[g].get('reading')]
    json.dump(out, open(dest, 'w'), ensure_ascii=False, indent=0)
    print(len(out), 'gaps;', sum(1 for g in out if out[g].get('second')), 'read twice;', sum(1 for g in out if 'first' in out[g]), 'changed;',
          sum(1 for g in out if not out[g].get('sure')), 'not sure; no reading', miss)
