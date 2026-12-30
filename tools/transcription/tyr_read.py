# tyr_read.py auto|fetch|prep|apply <work dir>: the readings of tyrrell-patriarcha-1681 (James Tyrrell, Patriarcha non monarcha,
# London 1681) that settle the places of tyr_qc.py (<work>/qc/collation.json), written to
# editions/tyrrell-patriarcha-1681/provenance/readings.json, which tyr_data.py reads.
#  auto   the places the collation settles by itself: a TCP gap whose letters the OLL text fills, agreeing with the OCR or making a
#         word found elsewhere (class gap-auto), and a long s keyed as f or f as long s whose TCP form occurs nowhere else in the TCP
#         text while the other form does (class sf-auto). Keeps the readings already in readings.json that came from readers.
#  fetch  downloads the archive.org page images (leaf n<k>, 1800 px wide) of the leaves with places to read into <work>/img/, and
#         the leaves with Greek at full size into <work>/imgfull/.
#  prep   crops each place to read (classes read and gap-read) from its leaf: the text block, with its margins for the side-notes,
#         a band of about seven lines around the place (located by the OCR words around it, else by its share of the page's text),
#         bands of one leaf that overlap joined; writes <work>/read/crops/*.jpg, batches <work>/read/in/rNN.txt and
#         <work>/read/items.json. Every batch is read twice, independently: by Claude Sonnet (out_s/rNN.json) and by Claude Opus
#         (out_o/rNN.json). Prompt: tools/transcription/READ_PROMPT_TYR.md.
#  apply  merges the two readings: where they agree, the reading stands; where they differ, or either is not sure, the place goes to
#         <work>/read/doubts.json for a check. Each reading becomes a gap reading or a fix in readings.json (by: "readers"); a reading
#         equal to the TCP text changes nothing.
import collections, html, io, json, os, re, sys, time, unicodedata, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

CMD, W = sys.argv[1], sys.argv[2]
ED = 'tyrrell-patriarcha-1681'
IA = 'bim_early-english-books-1641-1700_patriarcha-non-monarchia_tyrrell-sir-james_1681'
RF = os.path.join(ROOT, 'editions', ED, 'provenance', 'readings.json')
GAPMARK = '\u25ca'
P = json.load(open(os.path.join(W, 'plain_raw.json'), encoding='utf-8'))
U = {u['id']: u for u in P['units']}
GAPS = {g['id']: g for g in P['gaps']}
C = json.load(open(os.path.join(W, 'qc', 'collation.json'), encoding='utf-8'))
R = json.load(open(RF, encoding='utf-8')) if os.path.exists(RF) else {'gaps': {}, 'fixes': []}
RD = os.path.join(W, 'read')


def texts():
    for u in P['units']:
        yield u['id'], 't', u['text']
        for i, n in enumerate(u['notes']): yield u['id'], 'n%d' % i, n


ALL = [t for _, _, t in texts()]


def count(s): return sum(t.count(s) for t in ALL)


def unique_old(text, a, b):
    """The shortest stretch of text around [a, b) that occurs once in the edition and holds no gap mark."""
    for pad in range(0, 60):
        for lo, hi in ((a - pad, b + pad), (a - pad, b), (a, b + pad)):
            lo = max(0, lo); hi = min(len(text), hi)
            s = text[lo:hi]
            if GAPMARK in s or '\n' in s or not s.strip(): continue
            if s[0] == ' ' or s[-1] == ' ': continue
            if count(s) == 1: return s, lo, hi
    return None, None, None


def part_text(p):
    u = U[p['unit']]
    return u['text'] if p['part'] == 't' else u['notes'][int(p['part'][1:])]


def gaps_in(p):
    u = U[p['unit']]
    gl = u['gaps'] if p['part'] == 't' else u['noteGaps'][int(p['part'][1:])]
    return [g for g, o in gl if p['at'][0] <= o < p['at'][1]]


def fix_for(p, new, why, by):
    t = part_text(p); a, b = p['at']
    old, lo, hi = unique_old(t, a, b)
    if old is None: return None
    return {'unit': p['unit'], 'old': old, 'new': t[lo:a] + new + t[b:hi], 'why': why, 'by': by, 'place': p['key']}


for i, p in enumerate(C): p['key'] = 'q%d' % i

if CMD == 'auto':
    gaps = {g: r for g, r in R['gaps'].items() if r.get('by') != 'auto'}
    fixes = [f for f in R['fixes'] if f.get('by') != 'auto']
    n = collections.Counter()
    for p in C:
        if p['class'] == 'gap-auto':
            for f in p['fill']:
                if f['gap'] in gaps: continue
                rec = {'text': f['text'], 'by': 'auto', 'note': 'OLL text "%s"%s' % (p['oll'], '; OCR "%s"' % ' '.join(p['ocr']['words']) if p.get('ocr') and p['ocr']['words'] else '')}
                if f['joinNext']: rec['joinNext'] = True
                if f['joinPrev']: rec['joinPrev'] = True
                gaps[f['gap']] = rec; n['gap'] += 1
        elif p['class'] == 'sf-auto':
            fx = fix_for(p, p['oll'], 'long s keyed as f, or f as long s: the TCP form "%s" occurs nowhere else in the TCP text, "%s" does; the OLL text reads "%s"' % (p['tcp'], p['oll'], p['oll']), 'auto')
            if fx: fixes.append(fx); n['fix'] += 1
            else: n['fix not unique'] += 1
    json.dump({'gaps': dict(sorted(gaps.items(), key=lambda x: int(x[0][1:]))), 'fixes': fixes}, open(RF, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(dict(n), 'gaps', len(gaps), 'fixes', len(fixes))
    sys.exit()

TODO = [p for p in C if p['class'] in ('read', 'gap-read')]


def leaf_of(p): return p['ocr']['leaf'] if p.get('ocr') else p['leaf']


IMG = os.path.join(W, 'img')
if CMD == 'fetch':
    os.makedirs(IMG, exist_ok=True)
    for lf in sorted({leaf_of(p) for p in TODO}):
        dest = os.path.join(IMG, 'n%d.jpg' % lf)
        if os.path.exists(dest) and os.path.getsize(dest) > 10000: continue
        url = 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (IA, lf)
        for a in range(4):
            try:
                data = urllib.request.urlopen(url, timeout=120).read(); break
            except Exception as e:
                time.sleep(5 * (a + 1))
        else: print('failed', lf); continue
        open(dest, 'wb').write(data); print('n%d' % lf, len(data), flush=True)
    # the leaves with Greek also at full size (about 5200 px wide), into <work>/imgfull/
    FULL = os.path.join(W, 'imgfull'); os.makedirs(FULL, exist_ok=True)
    for lf in sorted({leaf_of(p) for p in TODO if any(GAPS[g]['reason'] == 'foreign' for g in gaps_in(p))}):
        dest = os.path.join(FULL, 'n%d.jpg' % lf)
        if os.path.exists(dest) and os.path.getsize(dest) > 10000: continue
        url = 'https://archive.org/download/%s/page/n%d.jpg' % (IA, lf)
        for a in range(4):
            try:
                data = urllib.request.urlopen(url, timeout=180).read(); break
            except Exception as e:
                time.sleep(5 * (a + 1))
        else: print('failed full', lf); continue
        open(dest, 'wb').write(data); print('full n%d' % lf, len(data), flush=True)
    sys.exit()


def djvu():
    s = open(os.path.join(W, 'ia', 'T81_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for o in re.findall(r'<OBJECT.*?</OBJECT>', s, re.S):
        wd = int(re.search(r'width="(\d+)"', o).group(1)); ht = int(re.search(r'height="(\d+)"', o).group(1))
        lines = []
        for l in re.findall(r'<LINE>(.*?)</LINE>', o, re.S):
            cs = [tuple(int(c) for c in co.split(',')) for co in re.findall(r'<WORD coords="([^"]+)"', l)]
            if len(cs) >= 4: lines.append((min(c[0] for c in cs), min(c[3] for c in cs), max(c[2] for c in cs), max(c[1] for c in cs)))
        out.append({'w': wd, 'h': ht, 'lines': lines})
    return out


def pct(xs, q):
    xs = sorted(xs); return xs[min(len(xs) - 1, max(0, int(q * len(xs))))] if xs else None


if CMD == 'prep':
    from PIL import Image
    D = djvu()
    os.makedirs(os.path.join(RD, 'in'), exist_ok=True); os.makedirs(os.path.join(RD, 'crops'), exist_ok=True)
    for d in ('out_s', 'out_o'): os.makedirs(os.path.join(RD, d), exist_ok=True)
    byleaf = collections.defaultdict(list)
    for p in TODO:
        lf = leaf_of(p); dj = D[lf]; ls = dj['lines']
        top = pct([l[1] for l in ls], 0.03) or int(dj['h'] * 0.08); bot = pct([l[3] for l in ls], 0.97) or int(dj['h'] * 0.92)
        if p.get('ocr') and p['ocr'].get('box'):
            b = p['ocr']['box']; y0, y1 = b[1] - 420, b[3] + 420
        else:
            u = U[p['unit']]
            if p['part'] == 't':
                off = p['at'][0]; starts = [0] + [o for o, s in u['pb']] + [len(u['text'])]
                a = max(s for s in starts if s <= off); b2 = min([s for s in starts if s > off] or [len(u['text'])])
                # a unit that starts mid-page: its first page text is only the end of the page
                frac = (off - a) / max(1, b2 - a)
                if a == 0 and u['pb']: frac = 1 - (b2 - off) / 2600
                if a == 0 and not u['pb']: frac = 0.5
                frac = min(1, max(0, frac))
            else:
                frac = 0.5
            span = (bot - top) * (0.22 if p['part'] == 't' else 0.5)
            y = top + frac * (bot - top); y0, y1 = y - span, y + span
        byleaf[lf].append((max(0, int(y0)), min(dj['h'], int(y1)), p))
    crops = []
    for lf, xs in sorted(byleaf.items()):
        xs.sort(key=lambda x: x[0]); groups = []
        for y0, y1, p in xs:
            if groups and y0 <= groups[-1][1] + 100: groups[-1][1] = max(groups[-1][1], y1); groups[-1][2].append(p)
            else: groups.append([y0, y1, [p]])
        dj = D[lf]; ls = dj['lines']
        x0 = pct([l[0] for l in ls], 0.1) or 0; x1 = pct([l[2] for l in ls], 0.9) or dj['w']
        wd = x1 - x0; x0 = max(0, int(x0 - 0.32 * wd)); x1 = min(dj['w'], int(x1 + 0.32 * wd))
        im = Image.open(os.path.join(IMG, 'n%d.jpg' % lf)).convert('L'); sc = im.width / dj['w']
        for k, (y0, y1, ps) in enumerate(groups):
            box = (int(x0 * sc), int(y0 * sc), int(x1 * sc), int(y1 * sc))
            c = im.crop(box)
            if c.width > 1600: c = c.resize((1600, int(c.height * 1600 / c.width)))
            name = os.path.join(RD, 'crops', 'n%d_%d.jpg' % (lf, k)); c.save(name, quality=88)
            zooms = {}
            for p in ps:
                # the Greek, small in the print, gets a second crop: the text block only, about three lines, 2400 px wide
                if not any(GAPS[g]['reason'] == 'foreign' for g in gaps_in(p)): continue
                xx0 = pct([l[0] for l in ls], 0.1) or 0; xx1 = pct([l[2] for l in ls], 0.9) or dj['w']
                yy = next(((y0b + y1b) / 2 for y0b, y1b, q in xs if q is p), (y0 + y1) / 2)
                hh = 260 if p.get('ocr') and p['ocr'].get('box') else 700
                if p.get('ocr') and p['ocr'].get('box'): yy = (p['ocr']['box'][1] + p['ocr']['box'][3]) / 2
                fp = os.path.join(W, 'imgfull', 'n%d.jpg' % lf)
                zi = Image.open(fp).convert('L') if os.path.exists(fp) else im; zs = zi.width / dj['w']
                z = zi.crop((int((xx0 - 60) * zs), int((yy - hh) * zs), int((xx1 + 60) * zs), int((yy + hh) * zs)))
                z = z.resize((2400, int(z.height * 2400 / z.width)), Image.LANCZOS)
                zn = os.path.join(os.path.abspath(RD), 'crops', 'n%d_%d_%s.jpg' % (lf, k, p['key'])); z.save(zn, quality=90); zooms[p['key']] = zn
            crops.append({'leaf': lf, 'path': name, 'items': ps, 'zooms': zooms})
    # batches: about 28 places, whole crops
    batches = []; cur = []
    for c in crops:
        if cur and (sum(len(x['items']) for x in cur) + len(c['items']) > 28 or len(cur) >= 22): batches.append(cur); cur = []
        cur.append(c)
    if cur: batches.append(cur)
    items = {}
    for bi, b in enumerate(batches):
        out = ['BATCH r%02d: %d places on %d crops.' % (bi, sum(len(c['items']) for c in b), len(b)), '']
        for c in b:
            out.append('=============== CROP %s (leaf %d of the 1681 print) ===============' % (os.path.abspath(c['path']), c['leaf']))
            for p in c['items']:
                g = gaps_in(p); kind = 'gap' if p['class'] == 'gap-read' else 'differ'
                greek = any(GAPS[x]['reason'] == 'foreign' for x in g)
                where = 'side-note' if p['part'] != 't' else 'text'
                out.append('ITEM %s  [%s, %s%s]' % (p['key'], where, kind, ', Greek' if greek else ''))
                if p['key'] in c['zooms']: out.append('  zoom: ' + c['zooms'][p['key']])
                out.append('  context: ' + p['context'].replace('\n', ' / '))
                out.append('  A (keyed text): ' + p['tcp'])
                out.append('  B (other transcription): ' + (p['oll'] or '(nothing)'))
                items[p['key']] = {'batch': 'r%02d' % bi, 'unit': p['unit'], 'part': p['part'], 'at': p['at'], 'tcp': p['tcp'], 'oll': p['oll'],
                                   'gaps': g, 'greek': greek, 'class': p['class'], 'crop': c['path']}
            out.append('')
        open(os.path.join(RD, 'in', 'r%02d.txt' % bi), 'w', encoding='utf-8').write('\n'.join(out))
    json.dump(items, open(os.path.join(RD, 'items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('places', len(items), 'crops', len(crops), 'batches', len(batches), [sum(len(c['items']) for c in b) for b in batches])
    sys.exit()


def norm(s): return unicodedata.normalize('NFC', re.sub(r'\s+', ' ', s or '').strip().replace('ſ', 's'))


def readings():
    items = json.load(open(os.path.join(RD, 'items.json'), encoding='utf-8'))
    got = {}
    for who in ('s', 'o'):
        d = os.path.join(RD, 'out_' + who)
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            for r in json.load(open(os.path.join(d, f), encoding='utf-8')).get('items', []):
                got.setdefault(r['id'], {})[who] = r
    return items, got


GUT = re.compile(r'gutter|edge|cut off|cut at|lost', re.I)


def sort_place(k, it, s, o):
    """A: the two readings stand (they agree, both saw the place, and one is sure or the reading is the OLL's or the TCP's).
    B: they differ, neither is sure, and the gutter or the edge of the film hides the letters: the TCP reading stays, marked.
    C: a check by Claude Opus on the full-size image (the rest; and the Greek always, where they differ)."""
    S, O = norm(s['print']), norm(o['print']); T, L = norm(it['tcp']), norm(it['oll'])
    seen = s.get('seen', True) and o.get('seen', True); anys = s.get('sure', True) or o.get('sure', True)
    if S == O and seen and (anys or S == L or S == T): return 'A'
    if S != O and seen and not it['greek'] and not s.get('sure') and not o.get('sure') and GUT.search(s.get('note', '') + o.get('note', '')): return 'B'
    return 'C'


# Misprints of the print that the TCP keyers corrected without a mark, found on the page images by the editor while placing the
# errata (2026-12-30): the print's reading stands (the errata of the print correct them; layers/errata.json).
EDITOR = [{'unit': 'Pref.2', 'old': 'but by creating', 'new': 'but hy creating', 'kind': 'misprint', 'by': 'editor', 'place': 'Pref. p. 2, l. 18',
           'why': 'the print reads "hy", a misprint, which stays (the errata: "Preface Page 2 ... l. 18. hy r. by"); the TCP keyers set "by"'},
          {'unit': 'C4.81', 'old': 'degrees of Liberty', 'new': 'degrees bf Liberty', 'kind': 'misprint', 'by': 'editor', 'place': 'p. 243, penult.',
           'why': 'the print reads "bf", a misprint, which stays (the errata: "243 ... l. penult. if r. of"); the TCP keyers set "of"'}]

# Places decided by the editor on the two readings (2026-12-30): the print's own reading, a misprint, stays; the note gives it.
DECIDED = {'q449': ('ἀβύστατα', 'the print reads β for σ, a misprint for ἀσύστατα (Claude Opus); Claude Sonnet read ἀσύστατα by sense; '
                                'the end of the word is at the gutter, the final α supplied'),
           'q817': ('223', 'the print reads 223; the order of the errata (p. 232, p. 234) expects 233; a misprint, kept'),
           'q273': ('αὕτη γὰρ ἐν πλήθει', 'read by the editor on the full-size leaf 137, where the check\'s crop missed the place: the print '
                                       'has the ligatures for γὰρ and ἐν, expanded; both readers read the same (Aristotle, Politics III.7, 1279b)')}


def djvu_words():
    s = open(os.path.join(W, 'ia', 'T81_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for o in re.findall(r'<OBJECT.*?</OBJECT>', s, re.S):
        ws = [(tuple(int(c) for c in m.group(1).split(',')), m.group(2)) for m in re.finditer(r'<WORD coords="([^"]+)"[^>]*>([^<]*)</WORD>', o)]
        out.append({'w': int(re.search(r'width="(\d+)"', o).group(1)), 'h': int(re.search(r'height="(\d+)"', o).group(1)), 'words': ws})
    return out


def fold(w): return re.sub(r'[^a-z]', '', w.lower().replace('ſ', 's').replace('f', 's').replace('v', 'u').replace('j', 'i'))


def locate(p, DW):
    """The leaf and box of a place, from the OCR words of the leaf and the leaves on either side that match the words of its context."""
    ctx = p['context']; i = ctx.find('[['); j = ctx.find(']]')
    before = [fold(w) for w in ctx[:i].split()][-6:]; after = [fold(w) for w in ctx[j + 2:].split()][:6]
    best = None
    for lf in (p['leaf'] - 1, p['leaf'], p['leaf'] + 1) if p.get('leaf') is not None else ():
        if not 0 <= lf < len(DW): continue
        ws = DW[lf]['words']; fw = [fold(w[1]) for w in ws]
        for k in range(len(ws)):
            sc = sum(1 for d, w in enumerate(reversed(before)) if k - 1 - d >= 0 and fw[k - 1 - d] == w and len(w) > 1) + \
                 sum(1 for d, w in enumerate(after) if k + 1 + d < len(fw) and fw[k + 1 + d] == w and len(w) > 1)
            if best is None or sc > best[0]: best = (sc, lf, k)
    if not best or best[0] < 3: return None
    sc, lf, k = best; ws = DW[lf]['words'][max(0, k - 6):k + 7]
    return lf, (min(w[0][0] for w in ws), min(w[0][3] for w in ws), max(w[0][2] for w in ws), max(w[0][1] for w in ws)), sc


if CMD == 'check':
    # the places of class C, and those not seen, for Claude Opus: crops of the full-size leaf (about 5,200 px wide) across the whole
    # width of the image, gutter and margins included; a band of about twelve lines around the place found by the OCR words of its
    # context, or the whole page in three bands; the Greek also in a band of about four lines at 2,400 px.
    from PIL import Image
    items, got = readings()
    DW = djvu_words()
    FULL2 = os.path.join(W, 'imgfull2'); os.makedirs(FULL2, exist_ok=True)
    CD = os.path.join(RD, 'check_crops'); os.makedirs(CD, exist_ok=True)
    os.makedirs(os.path.join(RD, 'check_in'), exist_ok=True); os.makedirs(os.path.join(RD, 'check_out'), exist_ok=True)
    todo = [k for k, it in items.items() if k not in DECIDED and sort_place(k, it, got[k]['s'], got[k]['o']) == 'C']
    Cx = {p['key']: p for p in C}
    def full(lf):
        for d in (os.path.join(W, 'imgfull'), FULL2):
            f = os.path.join(d, 'n%d.jpg' % lf)
            if os.path.exists(f) and os.path.getsize(f) > 10000: return f
        dest = os.path.join(FULL2, 'n%d.jpg' % lf)
        url = 'https://archive.org/download/%s/page/n%d.jpg' % (IA, lf)
        for a in range(4):
            try:
                data = urllib.request.urlopen(url, timeout=180).read(); break
            except Exception as e:
                time.sleep(5 * (a + 1))
        else: raise SystemExit('failed full %d' % lf)
        open(dest, 'wb').write(data); print('full n%d' % lf, len(data), flush=True); return dest
    out = []; meta = {}
    for k in todo:
        it = items[k]; p = Cx[k]; loc = locate(p, DW)
        lf = loc[0] if loc else (p['ocr']['leaf'] if p.get('ocr') else p['leaf'])
        im = Image.open(full(lf)).convert('L'); dj = DW[lf]; sc = im.width / dj['w']
        paths = []
        if loc:
            b = loc[1]; y0, y1 = max(0, b[1] - 650), min(dj['h'], b[3] + 650)
            bands = [(y0, y1)]
        else:
            h = dj['h']; bands = [(0, int(h * 0.4)), (int(h * 0.3), int(h * 0.7)), (int(h * 0.6), h)]
        for bi, (y0, y1) in enumerate(bands):
            c = im.crop((0, int(y0 * sc), im.width, int(y1 * sc)))
            c = c.resize((2000, int(c.height * 2000 / c.width)), Image.LANCZOS)
            f = os.path.join(os.path.abspath(CD), '%s_n%d_%d.jpg' % (k, lf, bi)); c.save(f, quality=90); paths.append(f)
        if it['greek'] and loc:
            b = loc[1]; yy = (b[1] + b[3]) / 2
            xs = [w[0][0] for w in dj['words']]; xe = [w[0][2] for w in dj['words']]
            x0 = max(0, pct(xs, 0.05) - 250); x1 = min(dj['w'], pct(xe, 0.95) + 250)
            z = im.crop((int(x0 * sc), int((yy - 330) * sc), int(x1 * sc), int((yy + 330) * sc)))
            z = z.resize((2400, int(z.height * 2400 / z.width)), Image.LANCZOS)
            f = os.path.join(os.path.abspath(CD), '%s_n%d_zoom.jpg' % (k, lf)); z.save(f, quality=92); paths.append(f)
        s_, o_ = got[k]['s'], got[k]['o']
        meta[k] = {'leaf': lf, 'located': bool(loc), 'crops': paths}
        out.append('=============== ITEM %s | %s %s | leaf %d of the 1681 print%s ===============' % (
            k, it['unit'], 'side-note' if it['part'] != 't' else 'text', lf, '' if loc else ' | the place was not found by the OCR: the whole page is given in three bands'))
        out.append('  images: ' + ' ; '.join(paths))
        out.append('  context: ' + p['context'].replace('\n', ' / '))
        out.append('  A (keyed text): ' + it['tcp'])
        out.append('  B (other transcription): ' + (it['oll'] or '(nothing)'))
        out.append('  READER 1: %s | sure %s | seen %s | %s' % (s_['print'] or '(nothing)', s_.get('sure'), s_.get('seen'), s_.get('note', '')))
        out.append('  READER 2: %s | sure %s | seen %s | %s' % (o_['print'] or '(nothing)', o_.get('sure'), o_.get('seen'), o_.get('note', '')))
        out.append('')
    # two batches
    half = (len(todo) + 1) // 2; blocks = '\n'.join(out).split('\n\n')
    blocks = [b for b in blocks if b.strip()]
    for bi, part in enumerate((blocks[:half], blocks[half:])):
        open(os.path.join(RD, 'check_in', 'k%02d.txt' % bi), 'w', encoding='utf-8').write(
            'CHECK BATCH k%02d: %d places.\n\n' % (bi, len(part)) + '\n\n'.join(part) + '\n')
    json.dump(meta, open(os.path.join(RD, 'check_meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('check places', len(todo), 'located', sum(m['located'] for m in meta.values()), 'crops', sum(len(m['crops']) for m in meta.values()),
          'batches', 2, [len(blocks[:half]), len(blocks[half:])])
    sys.exit()


if CMD == 'apply':
    # A and DECIDED: the reading stands. B: the TCP reading stays, marked with the readers' readings. C: the check of Claude Opus
    # (<work>/read/check_out/) decides: a sure reading stands; a reading two of the three readers give stands; where the check says
    # the gutter or a blot hides the letters, or the three disagree, the TCP reading stays, marked with the readings.
    items, got = readings()
    CH = {}
    chk = os.path.join(RD, 'check_out')
    for f in sorted(os.listdir(chk)) if os.path.isdir(chk) else []:
        for r in json.load(open(os.path.join(chk, f), encoding='utf-8')).get('items', []): CH[r['id']] = r
    gaps = {g: r for g, r in R['gaps'].items() if r.get('by') != 'readers'}
    fixes = [f for f in R['fixes'] if f.get('by') not in ('readers', 'editor')] + EDITOR
    open_ = []; n = collections.Counter()
    MIS = re.compile(r'misprint|turned|dittography', re.I)
    for k, it in items.items():
        s_, o_ = got[k]['s'], got[k]['o']; S, O = norm(s_['print']), norm(o_['print'])
        cls = sort_place(k, it, s_, o_); notes = [x for x in (s_.get('note'), o_.get('note')) if x]
        sugg = None
        if k in DECIDED: final, src = DECIDED[k][0], 'decided'; notes = [DECIDED[k][1]]
        elif cls == 'A': final, src = S, 'both readers'
        elif cls == 'B': final, src = None, 'kept'; sugg = ' or '.join(dict.fromkeys(x for x in (S, O) if x)) or '(nothing)'
        elif k in CH:
            c = CH[k]; K = norm(c['print'])
            if (c.get('hidden') or not c.get('seen', True)) and K and K == S == O == norm(it['oll']) and not it['greek']:
                # the letters are hidden, but the three readers and the OLL text give the same reading (the coordinator's rule, 2026-12-30)
                final, src = K, 'check, by sense; the three readers and the OLL text agree'
            elif c.get('hidden') or not c.get('seen', True):
                final, src = None, 'kept'; sugg = ' or '.join(dict.fromkeys(x for x in (K, S, O) if x)) or '(nothing)'
            elif c.get('sure') or K in (S, O): final, src = K, 'check'
            elif it['greek'] and K and GAPMARK not in K:
                # the Greek: the check's reading of the full-size leaf stands, where it saw the place (a long passage seldom comes out
                # letter for letter the same three times); its doubts go in the note
                final, src = K, 'check of the Greek'
            else: final, src = None, 'kept'; sugg = ' or '.join(dict.fromkeys(x for x in (K, S, O) if x)) or '(nothing)'
            if c.get('note'): notes.append(c['note'])
        else:
            open_.append({'id': k, **it, 'sonnet': s_, 'opus': o_}); n['no check yet'] += 1; continue
        n[src] += 1
        p = next(x for x in C if x['key'] == k)
        note = '; '.join(notes)
        if final is None:
            # the TCP reading stays; the place is marked with the readings
            why = 'not legible on the film (%s): the TCP reading stays; the readers read %s; the OLL text reads "%s"' % (
                'gutter, blot or edge' if GUT.search(note) else 'the readers disagree', sugg, it['oll'])
            if it['gaps']:
                for g in it['gaps']: gaps[g] = {'text': GAPMARK, 'by': 'readers', 'kept': True, 'note': why}
            else:
                fx = fix_for(p, norm(it['tcp']), why, 'readers')
                if fx: fx['kept'] = True; fixes.append(fx)
                else: n['kept, not unique'] += 1
            continue
        if it['gaps']:
            # pair the reading with the gaps: the keyed letters around each gap must stand in the reading
            seg = part_text(p)[p['at'][0]:p['at'][1]]
            # first with the gaps inside words and the keyed spaces kept; else a gap may hold spaces and a keyed space may go
            m = re.fullmatch(''.join('([^ ]*)' if ch == GAPMARK else ('( )' if ch == ' ' else re.escape(ch)) for ch in seg), final)
            if not m: m = re.fullmatch(''.join('(.*?)' if ch == GAPMARK else ('( ?)' if ch == ' ' else re.escape(ch)) for ch in seg), final)
            drop = 0
            if not m and seg.count(GAPMARK) == 1:
                # the keyers read one letter of the print as a gap and a letter ("◊nend" for "mend"): the letters after the gap go
                g0 = seg.index(GAPMARK)
                for drop in (1, 2):
                    seg2 = seg[:g0 + 1] + seg[g0 + 1 + drop:]
                    rx2 = ''.join('(.*?)' if ch == GAPMARK else ('( ?)' if ch == ' ' else re.escape(ch)) for ch in seg2)
                    m = re.fullmatch(rx2, final)
                    if m: seg = seg2; break
                else: drop = 0
            if not m:
                open_.append({'id': k, **it, 'final': final, 'why': 'the reading does not fit the keyed letters'}); n['misfit'] += 1; continue
            gi = iter(m.groups()); ids = iter(it['gaps'])
            seq = []
            for ch in seg:
                if ch == GAPMARK: seq.append(('g', next(ids), next(gi)))
                elif ch == ' ': seq.append(('s', next(gi)))
            for j, x in enumerate(seq):
                if x[0] != 'g': continue
                rec = {'text': x[2], 'by': 'readers', 'note': 'read on the page image (%s); the OLL text reads "%s"%s' % (src, it['oll'], ('; ' + note) if note and (src != 'both readers' or MIS.search(note)) else '')}
                if j + 1 < len(seq) and seq[j + 1][0] == 's' and seq[j + 1][1] == '': rec['joinNext'] = True
                if j > 0 and seq[j - 1][0] == 's' and seq[j - 1][1] == '': rec['joinPrev'] = True
                if drop: rec['dropNext'] = drop; rec['keyed'] = it['tcp']
                gaps[x[1]] = rec
        elif final != norm(it['tcp']):
            if MIS.search(note):
                why = 'the print reads "%s" (%s), a misprint, which stays; the TCP keyers corrected it; the OLL text reads "%s"; %s' % (final, src, it['oll'], note)
                kind = 'misprint'
            else:
                why = 'a slip of the keying: the page image reads "%s" (%s); the OLL text reads "%s"' % (final, src, it['oll']); kind = 'slip'
            fx = fix_for(p, final, why, 'readers')
            if fx: fx['kind'] = kind; fixes.append(fx)
            else: n['fix not unique'] += 1
        else: n['tcp stands'] += 1
    json.dump({'gaps': dict(sorted(gaps.items(), key=lambda x: int(x[0][1:]))), 'fixes': fixes}, open(RF, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(open_, open(os.path.join(RD, 'doubts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(dict(n), 'gaps', len(gaps), 'fixes', len(fixes), 'kept', sum(1 for g in gaps.values() if g.get('kept')), '+', sum(1 for f in fixes if f.get('kept')))
