# hoc_srcpages.py crop | wide | batches [read|check] | qc | align: page images and readings of two source texts of the reuse tables of
# rank 41 (Hutcheson, Correspondence and Occasional Writings; plans: editions/hutcheson-fable-1729/provenance/PLAN.md and
# editions/hutcheson-burnet-letters-1735/provenance/PLAN.md, Step 8).
# Work folder work/hutcheson_occasional. Run with python3 -I (the inputs are downloads).
#  MAN25: Mandeville, The Fable of the Bees, 4th ed. (London: J. Tonson, 1725), ECCO film on archive.org
#         bim_eighteenth-century_the-fable-of-the-bees-o_mandeville-bernard_1725. The leaves of the 29 pages Hutcheson's footnotes in
#         hutcheson-fable-1729 cite, and the first two leaves of the Preface (the text quotes "the first Paragraph of his Preface").
#         Whole pages, cut as the book films of hoc_crop.py (scan = leaf + 1). The transcription replaces archive.org's OCR of these
#         leaves in work/hutcheson_occasional/sources/MAN25.json (tools/transcription/hoc_sources.py).
#  INQ25: Hutcheson, An Inquiry into the Original of our Ideas of Beauty and Virtue (London 1725, the first edition), ECCO film
#         bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1725. The places of the 19 rows of
#         hutcheson-burnet-letters-1735 against hutcheson-inquiry-1726 (the second edition, 1726), found in archive.org's OCR of the
#         1725 film (leaves.json of hoc_ocr.py): a band of the lines that hold the source passage, two lines more on each side, cut
#         at the gaps between lines; a band that covers 40 % of the page or more is the whole page. scan = leaf * 10 + k.
#  crop: downloads page/n<leaf>_w1800.jpg to raw/<VOL>/ and writes img/<VOL>/p<NNNN>.jpg; INQ25 also writes inq25/places.json.
#  batches: writes work/hutcheson_occasional/j06/jobs_<read|check>.json, the lean-reader agents (TRANSCRIBE_PROMPT_HOC_SRC.md,
#         Claude Sonnet; CHECK_PROMPT_HOC_SRC.md, Claude Opus).
#  qc: every scan has a file; the printed page number against the leaf.
#  align: the 1725 words of each Inquiry row (tr/INQ25), word by word against the 1726 source passage and the letter's passage;
#         writes inq25/readings.json for tools/transcription/hoc_reuse.py.
import json, os, re, sys, difflib, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK, ROOT
D = os.path.join(WORK, 'hutcheson_occasional')
IA = {'MAN25': 'bim_eighteenth-century_the-fable-of-the-bees-o_mandeville-bernard_1725',
      'INQ25': 'bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1725'}
# MAN25: page -> leaf (archive.org's page numbers; the pages from 132 on are the leaf less 17, before it the leaf less 15)
CITED = [34, 36, 37, 43, 55, 56, 68, 73, 76, 77, 89, 108, 132, 140, 145, 146, 149, 153, 162, 163, 221, 232, 234, 246, 267, 366, 367, 467, 472]
MAN_LEAVES = [2, 3] + [p + (15 if p < 132 else 17) for p in CITED]
INQ_PASS = os.path.join(ROOT, 'editions', 'hutcheson-burnet-letters-1735', 'passes', 'hutcheson-inquiry-1726.json')
INQ_TEXT = os.path.join(ROOT, 'editions', 'hutcheson-inquiry-1726', 'text.json')
PLACES = os.path.join(D, 'inq25', 'places.json')
READINGS = os.path.join(D, 'inq25', 'readings.json')
TP = os.path.join(ROOT, 'tools', 'transcription', 'TRANSCRIBE_PROMPT_HOC_SRC.md')
CP = os.path.join(ROOT, 'tools', 'transcription', 'CHECK_PROMPT_HOC_SRC.md')
JOBS = os.path.join(D, 'j06')


def norm(w):
    w = unicodedata.normalize('NFD', w.replace('ſ', 's'))
    return ''.join(c for c in w if not unicodedata.combining(c)).lower().replace('j', 'i').replace('v', 'u')


def words(t): return [(norm(m.group()), m.start(), m.end()) for m in re.finditer(r'[^\W\d_]+', t)]


def ocr_words():
    """The 1725 OCR as one word list: (word, leaf, line)."""
    L = json.load(open(os.path.join(D, 'ia', IA['INQ25'], 'leaves.json'), encoding='utf-8'))
    W = [(w, lf['leaf'], li) for lf in L for li, ln in enumerate(lf['lines']) for w, a, b in words(ln[0])]
    return L, W


def locate(src, ctx, W):
    """The first and last OCR word of the source passage: anchored by the 3-grams of the passage with 150 letters of context."""
    ws = [w[0] for w in W]; cw = [w for w, a, b in words(ctx)]; core = [w for w, a, b in words(src)]
    grams = {' '.join(cw[i:i + 3]) for i in range(len(cw) - 2)}
    idx = [i for i in range(len(ws) - 2) if ' '.join(ws[i:i + 3]) in grams]
    best = max(idx, key=lambda i: sum(1 for j in idx if i <= j < i + len(cw) + 10))
    a0, b0 = max(0, best - 5), min(len(ws), best + len(cw) + 15)
    bl = [m for m in difflib.SequenceMatcher(None, core, ws[a0:b0], autojunk=False).get_matching_blocks() if m.size]
    return a0 + bl[0].b, a0 + bl[-1].b + bl[-1].size - 1


def places():
    P = json.load(open(INQ_PASS, encoding='utf-8')); T = {u['id']: u for u in json.load(open(INQ_TEXT, encoding='utf-8'))['units']}
    L, W = ocr_words(); out = []
    for r in P['rows']:
        u = T[r['toUnit']]['text']; a = u.find(r['source']); assert a >= 0, r['id']
        s0, s1 = locate(r['source'], u[max(0, a - 150):a + len(r['source']) + 150], W)
        out.append({'row': r['id'], 'unit': r['unit'], 'toUnit': r['toUnit'], 'from': [W[s0][1], W[s0][2]], 'to': [W[s1][1], W[s1][2]]})
    return L, out


def bands(L, pl, margin=2):
    """Per leaf, the line ranges to cut: the rows' places with `margin` lines on each side, joined where they touch."""
    per = {}
    for p in pl:
        (fa, la), (fb, lb) = p['from'], p['to']
        for leaf in range(fa, fb + 1):
            n = len(L[leaf]['lines'])
            a = la - margin if leaf == fa else 0; b = lb + margin if leaf == fb else n - 1
            if leaf == fa and la - margin < 0 and leaf > 0:   # the passage starts at the head of the page: the foot of the page before
                m = len(L[leaf - 1]['lines']); per.setdefault(leaf - 1, []).append([m - 1 + la - margin, m - 1])
            per.setdefault(leaf, []).append([max(0, a), min(n - 1, b)])
    out = {}
    for leaf, rr in per.items():
        rr.sort(); j = [rr[0]]
        for a, b in rr[1:]:
            if a <= j[-1][1] + 1: j[-1][1] = max(j[-1][1], b)
            else: j.append([a, b])
        n = len(L[leaf]['lines'])
        out[leaf] = [[0, n - 1]] if sum(b - a + 1 for a, b in j) >= 0.4 * n else j
    return out


def crop():
    import hoc_crop
    from PIL import Image
    for vol in ('MAN25', 'INQ25'):
        raw, img = os.path.join(D, 'raw', vol), os.path.join(D, 'img', vol)
        os.makedirs(raw, exist_ok=True); os.makedirs(img, exist_ok=True)
        clips = {}
        if vol == 'MAN25':
            for leaf in MAN_LEAVES:
                f = os.path.join(raw, 'n%d.jpg' % leaf); hoc_crop.fetch(IA[vol], leaf, f)
                clips[str(leaf + 1)] = hoc_crop.cut_book(f, os.path.join(img, 'p%04d.jpg' % (leaf + 1)))
        else:
            L, pl = places(); B = bands(L, pl)
            for leaf in sorted(B):
                f = os.path.join(raw, 'n%d.jpg' % leaf); hoc_crop.fetch(IA[vol], leaf, f)
                page = os.path.join(raw, 'page%d.jpg' % leaf); box = hoc_crop.cut_book(f, page)
                im = Image.open(f).convert('L'); sc = im.width / L[leaf]['w']; lines = L[leaf]['lines']
                for k, (a, b) in enumerate(B[leaf], 1):
                    scan = leaf * 10 + k
                    if [a, b] == [0, len(lines) - 1]:
                        Image.open(page).save(os.path.join(img, 'p%04d.jpg' % scan), quality=92); clips[str(scan)] = {'leaf': leaf, 'lines': [a, b], 'whole': True, 'box': box and box['box']}; continue
                    top = (lines[a - 1][4] + lines[a][2]) / 2 if a > 0 else lines[a][2] - 30
                    bot = (lines[b][4] + lines[b + 1][2]) / 2 if b + 1 < len(lines) else lines[b][4] + 30
                    x0, x1 = (box['box'][0], box['box'][2]) if box else (0, im.width)
                    bx = [int(x0), max(0, int(top * sc)), int(x1), min(im.height, int(bot * sc))]
                    hoc_crop.save(im.crop(bx), os.path.join(img, 'p%04d.jpg' % scan))
                    clips[str(scan)] = {'leaf': leaf, 'lines': [a, b], 'whole': False, 'box': bx}
            os.makedirs(os.path.dirname(PLACES), exist_ok=True)
            json.dump({'note': 'The places of the rows of hutcheson-burnet-letters-1735 against hutcheson-inquiry-1726 in the OCR of the '
                               '1725 film (leaf, line; 0-based), and the crops (scan = leaf * 10 + k).', 'rows': pl, 'crops': clips},
                      open(PLACES, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        json.dump(clips, open(os.path.join(img, 'clips.json'), 'w'), indent=0)
        print(vol, len(clips), 'images in', img)


# wide: images for the second reading where the first cut is tight: the first readers found the page numbers and side notes of
# INQ25 cut by the image edge (scans 1401, 1421, 1441, 1611, 2181) and the right edge of MAN25 scan 164 tight. The box of the
# first cut widened by WIDE px on each side (and 80 px at the top and foot of a whole page), from the same download:
# img/<VOL>/w<NNNN>.jpg. INQ25: every scan; MAN25: WIDE_MAN.
WIDE, WIDE_MAN = 260, [164]


def wide():
    from PIL import Image
    import hoc_crop
    for vol in ('MAN25', 'INQ25'):
        clips = json.load(open(os.path.join(D, 'img', vol, 'clips.json')))
        for s in (WIDE_MAN if vol == 'MAN25' else scans(vol)):
            c = clips[str(s)]; leaf = s - 1 if vol == 'MAN25' else s // 10
            im = Image.open(os.path.join(D, 'raw', vol, 'n%d.jpg' % leaf)).convert('L')
            x0, y0, x1, y1 = c['box']; dy = 80 if vol == 'MAN25' or c.get('whole') else 0
            bx = [max(0, x0 - WIDE), max(0, y0 - dy), min(im.width, x1 + WIDE), min(im.height, y1 + dy)]
            hoc_crop.save(im.crop(bx), os.path.join(D, 'img', vol, 'w%04d.jpg' % s))
        print(vol, 'wide images', len(WIDE_MAN) if vol == 'MAN25' else len(scans(vol)))


def scans(vol):
    if vol == 'MAN25': return [l + 1 for l in MAN_LEAVES]
    return sorted(int(s) for s in json.load(open(PLACES, encoding='utf-8'))['crops'])


def batches(which):
    os.makedirs(JOBS, exist_ok=True)
    m, i = scans('MAN25'), scans('INQ25')
    groups = [('MAN25', m[:16]), ('MAN25', m[16:]), ('INQ25', i)]
    prompt, model, out = (TP, 'Claude Sonnet', 'tr/<VOL>/s<NNNN>.json') if which == 'read' else (CP, 'Claude Opus', 'tr/<VOL>_check/<batch>.json')
    jobs = []
    for k, (vol, sc) in enumerate(groups, 1):
        b = '%s-%s%d' % (vol, 'r' if which == 'read' else 'c', k)
        img = os.path.join(D, 'img', vol, 'p<NNNN>.jpg')
        if which == 'read':
            line = ('Read %s and follow it. Your range: SIGLUM %s, scans %s. Images %s; write %s.'
                    % (prompt, vol, ', '.join(map(str, sc)), img, os.path.join(D, 'tr', vol, 's<NNNN>.json')))
        else:   # the second reader sees the wider images (wide()) where there are some
            img = os.path.join(D, 'img', vol, ('w' if vol == 'INQ25' else 'p') + '<NNNN>.jpg')
            extra = ''.join(' (scan %d: %s)' % (s, os.path.join(D, 'img', vol, 'w%04d.jpg' % s)) for s in sc if vol == 'MAN25' and s in WIDE_MAN)
            line = ('Read %s and follow it. Your batch: %s, SIGLUM %s, scans %s. Images %s%s; page files %s; write %s.'
                    % (prompt, b, vol, ', '.join(map(str, sc)), img, extra, os.path.join(D, 'tr', vol, 's<NNNN>.json'),
                       os.path.join(D, 'tr', vol + '_check', b + '.json')))
        jobs.append({'agent': k, 'model': model, 'batch': b, 'siglum': vol, 'scans': sc, 'images': len(sc), 'prompt': line})
    f = os.path.join(JOBS, 'jobs_%s.json' % which)
    json.dump(jobs, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f, [(j['batch'], j['images']) for j in jobs])


def qc():
    bad = []
    for vol in ('MAN25', 'INQ25'):
        n = 0
        for s in scans(vol):
            fn = os.path.join(D, 'tr', vol, 's%04d.json' % s)
            if not os.path.exists(fn): bad.append((vol, s, 'no file')); continue
            p = json.load(open(fn, encoding='utf-8')); n += 1
            leaf = s - 1 if vol == 'MAN25' else s // 10
            want = {'MAN25': {l: str(p_) for p_, l in zip(CITED, MAN_LEAVES[2:])}, 'INQ25': {}}[vol].get(leaf)
            if vol == 'MAN25' and want and p.get('page') != want: bad.append((vol, s, 'page %r, expected %s' % (p.get('page'), want)))
            if vol == 'INQ25' and p.get('page') and leaf >= 17 and p['page'] != str(leaf - 13): bad.append((vol, s, 'page %r, leaf %d' % (p['page'], leaf)))
        print(vol, n, 'files')
    print('problems', len(bad)); [print('  ', b) for b in bad]


def plain(body):
    """A page file's body as running text: markers, italic tags, the quotation marks at line starts and long s out; line-end
    hyphens joined, kept where the second part begins with a capital (Self-Love), and the space the print sets before ; : ? !
    removed, as tools/transcription/hoc_data.py does."""
    t = re.sub(r'<<[^>]*>>\n?', '', body); t = re.sub(r'</?i>', '', t).replace('ſ', 's')
    t = re.sub(r'(?m)^[“"‘]\s?', '', t)
    t = re.sub(r'(\w)-\n(\w)', lambda m: m.group(1) + ('-' if m.group(2).isupper() else '') + m.group(2), t)
    return re.sub(r'\s+([;:?!])', r'\1', re.sub(r'\s+', ' ', t)).strip()


def spelling(a, b):
    """The same word spelt otherwise: equal once e, apostrophes, hyphens and spaces are dropped and y is read as i
    ("suppos'd" and "supposed", "human" and "humane", "Qualitys" and "Qualities")."""
    k = lambda x: re.sub(r'[^a-z]', '', norm(x)).replace('e', '').replace('y', 'i')
    return bool(a) and bool(b) and k(a) == k(b)


def page_of(leaf, printed):
    """The 1725 page of a leaf: the reader's page number, else from the leaf (body: leaf - 13; preface leaves 5-7: vi-viii;
    leaf 12: the contents)."""
    if printed: return printed
    if leaf >= 17: return str(leaf - 13)
    return {5: 'vi', 6: 'vii', 7: 'viii', 12: 'contents'}.get(leaf, '')


def align():
    """For each row, the 1725 words that stand for the 1726 source passage, and where 1725, 1726 and the letter differ."""
    P = json.load(open(INQ_PASS, encoding='utf-8'))
    X = json.load(open(PLACES, encoding='utf-8')); crops = X['crops']
    seg = []   # (scan, running text, page)
    for s in sorted(int(k) for k in crops):
        p = json.load(open(os.path.join(D, 'tr', 'INQ25', 's%04d.json' % s), encoding='utf-8'))
        assert p.get('checked'), s
        seg.append((s, plain(p['body']), page_of(s // 10, p.get('page', ''))))
    W = lambda t: [w for w, _, _ in words(t)]
    out = []
    for r in P['rows']:
        pl = next(x for x in X['rows'] if x['row'] == r['id'])
        leaves = range(pl['from'][0] - 1, pl['to'][0] + 1)
        txt = ''; starts = []
        for s, t, pg in seg:
            if s // 10 not in leaves: continue
            if txt.endswith('-') and t[:1].isalpha(): txt = txt[:-1] if not t[0].isupper() else txt   # a word divided at a page end
            elif txt: txt += ' '
            starts.append((len(txt), s, pg)); txt += t
        A, B = words(txt), words(r['source'])
        bl = [m for m in difflib.SequenceMatcher(None, W(r['source']), [w for w, _, _ in A], autojunk=False).get_matching_blocks() if m.size]
        # the 1725 span: from the 1725 word that stands for the source's first word to the one for its last
        j0 = bl[0].b - bl[0].a; j1 = bl[-1].b + bl[-1].size - 1 + (len(B) - bl[-1].a - bl[-1].size)
        j0, j1 = max(0, j0), min(len(A) - 1, j1)
        a0, a1 = A[j0][1], A[j1][2]
        old = txt[a0:a1]
        sc = [s for o, s, pg in starts if o < a1 and not any(o2 <= a0 for o2, s2, _ in starts if o2 > o)]
        sc = [s for k, (o, s, pg) in enumerate(starts) if o < a1 and (k + 1 == len(starts) or starts[k + 1][0] > a0)]
        pages = [pg for o, s, pg in starts if s in sc]
        Aw, Bw, Lw = W(old), W(r['source']), W(r['passage'])
        # the letter against 1726: the letter's word for each 1726 word that the two share
        BL = {}
        for m in difflib.SequenceMatcher(None, Bw, Lw, autojunk=False).get_matching_blocks():
            for k in range(m.size): BL[m.a + k] = m.b + k
        ops = [o for o in difflib.SequenceMatcher(None, Bw, Aw, autojunk=False).get_opcodes() if o[0] != 'equal']
        groups = []   # differences two words apart or closer are one place
        for o in ops:
            if groups and o[1] - groups[-1][2] <= 2 and o[3] - groups[-1][4] <= 2: groups[-1] = ('replace', groups[-1][1], o[2], groups[-1][3], o[4])
            else: groups.append(o)
        Bt, At = words(r['source']), words(old)
        diffs = []
        for op, i1, i2, j1_, j2 in groups:
            # widen an insertion or deletion by the word before, so that each side has words to show
            if i1 == i2 or j1_ == j2:
                if i1 > 0 and j1_ > 0: i1 -= 1; j1_ -= 1
                else: i2 += 1; j2 += 1
            b_ = r['source'][Bt[i1][1]:Bt[i2 - 1][2]]; a_ = old[At[j1_][1]:At[j2 - 1][2]]
            before, after = BL.get(i1 - 1, -1 if i1 == 0 else None), BL.get(i2, len(Lw) if i2 == len(Bw) else None)
            if before is None or after is None: lw = None
            else: lw = Lw[before + 1:after]
            if lw is None: who = 'unknown'
            elif lw == W(a_) and lw != W(b_): who = '1725'
            elif lw == W(b_) and lw != W(a_): who = '1726'
            elif lw == W(a_): who = 'both'
            else: who = 'neither'
            kind = 'spelling' if spelling(a_, b_) else 'words'
            d = {'kind': kind, '1726': b_, '1725': a_, 'letter': who}
            if who == 'neither':
                Lt = words(r['passage']); d['letterWords'] = r['passage'][Lt[before + 1][1]:Lt[after - 1][2]] if after - 1 >= before + 1 else ''
            diffs.append(d)
        out.append({'row': r['id'], 'unit': r['unit'], 'toUnit': r['toUnit'], 'source': r['source'], 'scans': sc, 'leaves': sorted({s // 10 for s in sc}),
                    'pages': pages, 'passage1725': old, 'diffs': diffs})
    json.dump({'note': "The 1725 words of the source passages of the rows of hutcheson-burnet-letters-1735 against hutcheson-inquiry-1726, "
                       "from the reading of the 1725 film (work/hutcheson_occasional/tr/INQ25; tools/transcription/hoc_srcpages.py align). "
                       "diffs: the places where the words of 1725 and 1726 differ (long s as s, j as i, v as u; capitals, stops and "
                       "italics set aside); kind: spelling (the same word spelt otherwise) or words; letter: whose words the letter has "
                       "there (1725, 1726, both, neither).", 'rows': out},
              open(READINGS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for o in out:
        print(o['row'], o['toUnit'], o['scans'], o['pages'], [(d['kind'], d['1726'], d['1725'], d['letter'], d.get('letterWords', '')) for d in o['diffs']])


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'crop': crop()
    elif cmd == 'batches': batches(sys.argv[2] if len(sys.argv) > 2 else 'read')
    elif cmd == 'qc': qc()
    elif cmd == 'wide': wide()
    elif cmd == 'align': align()
    elif cmd == 'places':
        L, pl = places(); print(json.dumps(pl)); print(bands(L, pl))
    else: sys.exit(__doc__ or 'usage: hoc_srcpages.py crop | batches read|check | qc | align')
