# djn_slipcheck.py prepare | apply [--write]: the slips proposed by the two readings of Pufendorf, De jure naturae et gentium (1688)
# (work/djng/slips/out_NN.json, Claude Sonnet; out2_NN.json, Claude Opus; SLIPS_PROMPT_DJN.md), settled against the print.
#  - prepare: each proposal is placed in the unit's text, then on its page line (the page files with SETTLE of djn_data.py applied).
#    (a) by machine: the OCR of the 1688 scan (work/djng/ocr/dli88506.json) is read between the letters before and after the change
#        (16 letters each, matched with up to a quarter of the letters wrong). Where it reads the proposed word exactly (long s and f,
#        j and i, v and u, accents aside) and not the transcribed one, the slip is a transcription error ("ocr-new"). Where it reads
#        the transcribed word and not the proposed one, the print has it ("ocr-old"): kept as printed. Where the Carnegie "Errata in
#        the Edition of 1688" (leaves 1018-1035) list the transcribed word as printed and the proposed word as the correction, on a
#        leaf whose pages cover the place, the slip is a misprint of 1688, kept ("errata"). The OCR does not decide spacing in favour
#        of the print, stops, Greek, accents, long s or f, a pair of letters that worn type, the OCR and the transcription all
#        confuse (c e, u n, rn m, li h, in m, ri n, cl d, i l, ii u, t r, e o, ae e), or a proposal that the OCR matches by dropping
#        letters.
#    (b) the rest go to image-check batches: per proposal a crop of the printed line with the line above and below (two where the
#        number of lines found on the page differs from the transcription; the whole block for a chapter summary, which the print
#        sets in two columns), from the 600 ppi page scaled 0.6, with the transcription of those lines and the two readings, 40
#        items a batch: work/djng/slipcheck/in/cNNN.txt and cNNN.json, images work/djng/slipcheck/img/<key>.jpg. Prompt
#        SLIPCHECK_PROMPT_DJN.md; outputs work/djng/slipcheck/out/cNNN.json.
#    Writes work/djng/slipcheck/proposals.json (every proposal with its place and its status).
#  - apply (written once the verdicts are in): the transcription errors (ocr-new, and the image verdicts "new" or "neither") as
#    SETTLE entries in the page form; the readings kept as printed listed for PLAN.md.
import sys, os, re, json, glob, ast, difflib, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
MODE = sys.argv[1]
ED = 'pufendorf-de-jure-naturae-1688'
W = os.path.join(WORK, 'djng'); OUT = os.path.join(W, 'slipcheck')
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
ORDER = {uid: i for i, uid in enumerate(U)}
SETTLE = ast.literal_eval(re.search(r'^SETTLE = (\[.*?^\])', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'djn_data.py')).read(), re.S | re.M).group(1))
GREEKCH = re.compile(r'[\u0370-\u03ff\u1f00-\u1fff]')

def nfc(x): return unicodedata.normalize('NFC', x)
def fold(w):   # for the OCR: long s and f, j and i, v and u, æ, accents aside
    w = unicodedata.normalize('NFD', w.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('ß', 'ss'))
    return ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u').replace('f', 's')
def words(t): return [m for m in re.finditer(r'[^\W_]+', t)]

# --- the page files, SETTLE applied, as a stream of characters each with its (scan, line, column)
PAGES = {}
for f in sorted(glob.glob(os.path.join(W, 'tr', 'DJN88', 's*.json'))):
    p = json.load(open(f)); s = int(p['scan']); body = p.get('body', '')
    for sc, old, new, why in SETTLE:
        if sc == s: assert body.count(old) == 1, (s, old); body = body.replace(old, new)
    lines = body.rstrip().split('\n')
    if len(lines) > 1 and p.get('catch') and re.sub(r'<[^>]+>|[\s\-]', '', lines[-1]).replace('ſ', 's') == re.sub(r'<[^>]+>|[\s\-]', '', p['catch']).replace('ſ', 's'):
        lines = lines[:-1]
    PAGES[s] = {'lines': lines, 'head': bool(p.get('head') or p.get('page'))}
_mode = None
for s in sorted(PAGES):   # which body lines belong to a chapter summary (two columns in the print, one item a line in the transcription)
    summ = []
    for li, ln in enumerate(PAGES[s]['lines']):
        m = re.match(r'\s*<<([A-Z§]+)', ln)
        if m: _mode = 'SUM' if m.group(1) == 'SUMMARIUM' else 'X'; continue
        if _mode == 'SUM' and ln.strip(): summ.append(li)
    PAGES[s]['summ'] = summ
GFIX = [('ȣ̓', 'οὐ'), ('ȣ͂', 'οῦ'), ('ȣ', 'ου')]
def stream(scans):
    """squeezed text of the scans (no spaces, no hyphens, no tags, long s as s) and, per character, (scan, line index, column)"""
    out, idx = [], []
    for s in scans:
        for li, ln in enumerate(PAGES.get(s, {}).get('lines', [])):
            if re.match(r'\s*<<.*>>\s*$', ln): continue
            col = 0
            for m in re.finditer(r'<[^>]+>|.', ln, re.S):
                c = m.group(0)
                if len(c) == 1 and not c.isspace() and c not in '-­':
                    out.append(c); idx.append((s, li, m.start()))
    t = nfc(''.join(out).replace('ſ', 's'))
    if len(t) != len(idx):   # composed characters: rebuild the index character by character
        t2, idx2 = [], []
        for c, ix in zip(out, idx):
            c = nfc(c.replace('ſ', 's'))
            if t2 and unicodedata.combining(c): t2[-1] = nfc(t2[-1] + c); continue
            t2.append(c); idx2.append(ix)
        t, idx = ''.join(t2), idx2
    for a, b in GFIX:
        while a in t:
            k = t.index(a); t = t[:k] + b + t[k + len(a):]; idx = idx[:k] + [idx[k]] * len(b) + idx[k + len(a):]
    return t, idx
def squeeze(x): return nfc(re.sub(r'[\s\-­]', '', x).replace('ſ', 's'))

# --- the OCR of the 1688 scan, per leaf, as words
OCR = {x['leaf']: x['lines'] for x in json.load(open(os.path.join(W, 'ocr', 'dli88506.json')))['leaves']}
def ocr_words(leaf): return [m.group(0) for ln in OCR.get(leaf, []) for m in words(ln)]
def between(ow, before, after):
    """the OCR words between the best match of the folded words `before` and `after` (each up to three), within 12 words"""
    fw = [fold(w) for w in ow]; best = None
    def score(seq, pat): return sum(difflib.SequenceMatcher(None, a, b).ratio() for a, b in zip(seq, pat)) / max(1, len(pat))
    starts = range(len(fw) - len(before) + 1) if before else [None]
    for i in starts:
        sb = score(fw[i:i + len(before)], before) if before else 1.0
        if sb < 0.75: continue
        a0 = (i + len(before)) if before else 0
        rng = range(a0, min(len(fw) - len(after) + 1, a0 + 12)) if after else [min(len(fw), a0 + 3)]
        for j in rng:
            sa = score(fw[j:j + len(after)], after) if after else 1.0
            if sa < 0.75: continue
            tot = sb + sa - 0.02 * (j - a0)
            if not best or tot > best[0]: best = (tot, a0, j)
        if before and best and best[0] > 1.9: break
    return (ow[best[1]:best[2]], round(best[0], 2)) if best else (None, 0)
import regex
def fsq(x): return re.sub(r'[\W_]', '', fold(x))
def ocr_chars(leaf, l0=None):
    """the folded OCR of the leaf as one string without spaces or stops; with l0, only the lines round body line l0"""
    ls = OCR.get(leaf, [])
    if l0 is not None: ls = ls[max(0, l0 - 4):l0 + 8]
    return fsq(' '.join(ls))
def ocr_mid(leaf, l0, bstr, astr, width):
    """what the OCR reads between the fuzzy matches of bstr (the letters before the change) and astr (after it)"""
    for region in ((ocr_chars(leaf, l0) if l0 is not None else None), ocr_chars(leaf)):
        if not region: continue
        mb = regex.search('(?:%s){e<=%d}' % (regex.escape(bstr), max(1, len(bstr) // 4)), region, regex.BESTMATCH) if bstr else None
        if bstr and not mb: continue
        start = mb.end() if mb else 0
        sub = region[start:start + width + len(astr) + 12]
        ma = regex.search('(?:%s){e<=%d}' % (regex.escape(astr), max(1, len(astr) // 4)), sub, regex.BESTMATCH) if astr else None
        if astr and not ma: continue
        return sub[:ma.start()] if ma else sub[:width]
    return None
# --- the Carnegie errata: (for, read) pairs and the pages each leaf covers
def errata():
    pairs, med = [], {}
    for leaf in range(1018, 1036):
        ls = [l.strip() for l in OCR.get(leaf, [])]
        if 'For' in ls and 'Read' in ls:   # columns: the Page column (numbers before "For"), the For block, then the Read block
            fa = ls.index('For'); ra = ls.index('Read')
            nums = [int(x) for x in ls[:fa] if re.fullmatch(r'\d{1,3}', x) and 0 < int(x) <= 928]
            F = [x for x in ls[fa + 1:ra] if x not in ('Line', 'Lane', 'Page')]; R = ls[ra + 1:]
            cand = [(f, r) for f in F for r in R if difflib.SequenceMatcher(None, fold(f), fold(r)).ratio() >= 0.6]
        else:   # rows: page, line, for, read
            nums = [int(m.group(1)) for l in ls for m in [re.match(r'(\d{2,3})\s+(?:\d|last|next|same)', l)] if m and int(m.group(1)) <= 928]
            cand = []
            for l in ls:
                ws = re.sub(r'^\d+\s+(?:\d+(?:-\d+)?|last line|next to last line|same line)?\s*', '', l).split()
                cand += [(' '.join(ws[:k]), ' '.join(ws[k:])) for k in range(1, len(ws))]
        if nums: nums.sort(); med[leaf] = nums[len(nums) // 2]
        pairs.append((leaf, [(fold(f), fold(r)) for f, r in cand]))
    med[1017] = 0; med[1036] = 928
    keys = sorted(med)
    def m(leaf):   # the median page of a leaf, or of its nearest neighbours
        if leaf in med: return med[leaf]
        lo = max(k for k in keys if k < leaf); hi = min(k for k in keys if k > leaf); return (med[lo] + med[hi]) // 2
    return [(leaf, m(leaf - 1) if leaf > 1018 else 0, m(leaf + 1) if leaf < 1035 else 928, f, r) for leaf, cs in pairs for f, r in cs]
ERR = errata()
def in_errata(page, w_old, w_new):
    fo, fn = fold(w_old), fold(w_new)
    for leaf, lo, hi, f, r in ERR:
        if lo - 3 <= page <= hi + 3 and difflib.SequenceMatcher(None, fo, f.replace(' ', '')).ratio() >= 0.85 \
                and difflib.SequenceMatcher(None, fn, r.replace(' ', '')).ratio() >= 0.85 and fo != fn:
            return leaf
    return None

def proposals():
    P = []
    for f in sorted(glob.glob(os.path.join(W, 'slips', 'out_*.json'))) + sorted(glob.glob(os.path.join(W, 'slips', 'out2_*.json'))):
        x = json.load(open(f)); x = x.get('slips', x.get('items', [])) if isinstance(x, dict) else x
        for s in x:
            if isinstance(s, dict) and s.get('unit') and s.get('old') is not None and s.get('new') is not None:
                P.append(dict(s, reader=1 if os.path.basename(f).startswith('out_') else 2))
    seen = {}
    for p in P:
        k = (p['unit'], p.get('where', 't'), p['old'], p['new'])
        if k in seen: seen[k]['readers'] = sorted(set(seen[k]['readers'] + [p['reader']])); seen[k]['sure'] = seen[k]['sure'] or p.get('sure', False)
        else: seen[k] = {'unit': p['unit'], 'where': p.get('where', 't'), 'old': p['old'], 'new': p['new'], 'kind': p.get('kind', ''), 'sure': bool(p.get('sure')), 'readers': [p['reader']]}
    return list(seen.values()), len(P)

def place(p):
    """the change in the unit text, its words, the context, the scan and the page lines"""
    u = U.get(p['unit'])
    if not u: return 'unit unknown'
    t = (u.get('margin') or '') if p['where'] == 'side' else u.get('text', '')
    k = t.find(p['old'])
    if k < 0: return 'old not in the text'
    old, new = p['old'], p['new']
    if old == new: return 'no change'
    a = 0
    while a < min(len(old), len(new)) and old[a] == new[a]: a += 1
    b = 0
    while b < min(len(old), len(new)) - a and old[-1 - b] == new[-1 - b]: b += 1
    # widen to whole words
    oa, ob = a, len(old) - b
    na, nb = a, len(new) - b
    while oa > 0 and re.match(r'[^\W_]', old[oa - 1]): oa -= 1; na -= 1
    while ob < len(old) and re.match(r'[^\W_]', old[ob]): ob += 1; nb += 1
    while nb < len(new) and re.match(r'[^\W_]', new[nb]) and nb - na < ob - oa + 40: nb += 1
    w_old, w_new = old[oa:ob].strip(), new[na:nb].strip()
    ta, tb = k + oa, k + ob   # in the unit text
    before = [fold(m.group(0)) for m in words(t[max(0, ta - 80):ta])][-3:]
    after = [fold(m.group(0)) for m in words(t[tb:tb + 80])][:3]
    if p['where'] == 'side':
        head = U.get(p['unit'].rsplit('.', 1)[0] + '.0'); scans = [pg['scan'] for pg in (head or u)['pages']]
        scans = sorted(set(scans + [scans[-1] + 1]))
        sc = scans[0]
    else:
        sc = u['pages'][0]['scan']
        for off, vol, s2, pr in u.get('pb', []):
            if off <= ta: sc = s2
        scans = sorted({x for x in (sc - 1, sc, sc + 1) if x in PAGES})
    # the page lines: find the squeezed window round the change in the stream of the scans
    st, idx = stream(scans)
    for lo, hi in ((30, 30), (15, 15), (0, 0)):
        win = squeeze(t[max(0, ta - lo):tb + hi]); core = squeeze(t[ta:tb])
        hits = [m.start() for m in re.finditer(re.escape(win), st)] if win else []
        if hits: break
    base = dict(w_old=w_old, w_new=w_new, before=before, after=after, text=t, ta=ta, tb=tb)
    if not hits: return dict(base, scan=sc, lines=None)
    h = hits[0]; pre = len(squeeze(t[max(0, ta - lo):ta])); c0 = h + pre; c1 = c0 + max(1, len(core)) - 1
    s0, l0, col0 = idx[min(c0, len(idx) - 1)]; s1, l1, col1 = idx[min(c1, len(idx) - 1)]
    return dict(base, scan=s0, line0=l0, col0=col0, scan1=s1, line1=l1, col1=col1,
                ambiguous=len(hits) > 1, page_lines=PAGES[s0]['lines'][l0:(l1 + 1 if s1 == s0 else l0 + 1)])

def decide(p, pl):
    kind = p['kind']; w_old, w_new = pl['w_old'], pl['w_new']
    page = pl['scan'] - 81
    leaf = in_errata(page, w_old, w_new) if pl['scan'] >= 74 else None
    if leaf: return 'errata', 'the Carnegie errata (leaf %d) list "%s" for "%s"' % (leaf, w_old, w_new)
    if GREEKCH.search(w_old + w_new) or kind == 'greek': return 'image', 'Greek'
    fo, fn = fold(w_old), fold(w_new)
    if fo.replace(' ', '') == fn.replace(' ', '') and kind not in ('split', 'joined', 'shifted'): return 'image', 'the OCR cannot tell (accent, long s or f, j or v)'
    t = pl['text']; ta, tb = pl['ta'], pl['tb']
    bstr = fsq(t[max(0, ta - 50):ta])[-16:]; astr = fsq(t[tb:tb + 50])[:16]
    width = max(len(fsq(w_old)), len(fsq(w_new)))
    mid = ocr_mid(pl['scan'], pl.get('line0'), bstr, astr, width)
    if mid is None and pl.get('scan1', pl['scan']) != pl['scan']: mid = ocr_mid(pl['scan1'], None, bstr, astr, width)
    if mid is None: return 'image', 'context not found in the OCR'
    pl['ocr'] = mid
    so, sn = fsq(w_old), fsq(w_new)
    if kind in ('split', 'joined', 'shifted') or so == sn:
        ws, _ = between(ocr_words(pl['scan']), pl['before'], pl['after'])
        wo, wn = (' '.join(m.group(0) for m in words(x)) for x in (w_old, w_new))
        if ws is not None and fold(wo) != fold(wn) and fold(' '.join(ws)) == fold(wn): return 'ocr-new', 'the OCR reads "%s"' % ' '.join(ws)
        return 'image', 'spacing or stops: the OCR reads "%s"' % mid
    if mid == sn and mid != so:
        if confusable(w_old, w_new) or all(o[0] in ('equal', 'delete') for o in difflib.SequenceMatcher(None, so, sn, autojunk=False).get_opcodes()): return 'image', 'the OCR reads "%s", but the OCR often confuses or drops these letters' % mid
        return 'ocr-new', 'the OCR reads "%s"' % mid
    if mid == so and mid != sn:
        if '[' in w_old: return 'image', 'the OCR reads "%s"' % mid
        if confusable(w_old, w_new): return 'image', 'the OCR reads "%s", but the letters are easily confused' % mid
        return 'ocr-old', 'the OCR reads "%s"' % mid
    return 'image', 'the OCR reads "%s"' % mid

CONF = [('ae', 'e'), ('ae', 'a'), ('c', 'e'), ('u', 'n'), ('rn', 'm'), ('li', 'h'), ('in', 'm'), ('ri', 'n'), ('cl', 'd'), ('i', 'l'), ('ii', 'u'), ('t', 'r'), ('e', 'o')]
def confusable(a, b):
    """a and b differ by one pair of letters that the print's worn type, the OCR and the transcription all confuse"""
    a, b = fold(a), fold(b)
    if a.replace('ae', 'e') == b.replace('ae', 'e') or a.replace('ae', 'a') == b.replace('ae', 'a'): return True
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False); ops = [o for o in sm.get_opcodes() if o[0] != 'equal']
    if len(ops) != 1: return False
    x, y = a[ops[0][1]:ops[0][2]], b[ops[0][3]:ops[0][4]]
    return (x, y) in CONF or (y, x) in CONF

if MODE == 'prepare':
    os.makedirs(os.path.join(OUT, 'in'), exist_ok=True); os.makedirs(os.path.join(OUT, 'img'), exist_ok=True); os.makedirs(os.path.join(OUT, 'out'), exist_ok=True)
    props, nraw = proposals(); st = collections.Counter(); items = []
    props.sort(key=lambda p: (ORDER.get(p['unit'], 1e9), p['where'], U.get(p['unit'], {}).get('text', '').find(p['old'])))
    for i, p in enumerate(props):
        p['key'] = 'p%04d' % i
        pl = place(p)
        if isinstance(pl, str): p['status'] = 'unplaced'; p['why'] = pl; st['unplaced: ' + pl] += 1; continue
        p.update({k: v for k, v in pl.items() if k != 'text'})
        if pl.get('lines', 1) is None: p['status'] = 'image'; p['why'] = 'not found on the page lines'; st['no page line'] += 1
        else: p['status'], p['why'] = decide(p, pl)
        st[p['status']] += 1
    # a place with a confirmed reading: the other proposals there give way
    done = collections.defaultdict(list)
    for p in props:
        if p.get('status') in ('ocr-new', 'errata', 'ocr-old') and 'line0' in p: done[(p['scan'], p['line0'], p['col0'])].append(p['key'])
    for p in props:
        if p.get('status') == 'image' and 'line0' in p and done.get((p['scan'], p['line0'], p['col0'])):
            p['status'] = 'superseded'; p['why'] = 'another proposal at this place is settled (%s)' % done[(p['scan'], p['line0'], p['col0'])][0]; st['image'] -= 1; st['superseded'] += 1
    json.dump({'raw': nraw, 'unique': len(props), 'status': dict(st), 'proposals': props}, open(os.path.join(OUT, 'proposals.json'), 'w'), ensure_ascii=False, indent=0)
    print(nraw, 'proposals,', len(props), 'unique;', dict(st))
    if '--no-images' in sys.argv: sys.exit()
    # (b) the image batches
    import numpy as np, pymupdf
    from PIL import Image
    clips = json.load(open(os.path.join(W, 'img', 'clips.json')))
    doc = pymupdf.open(os.path.join(W, 'ia', 'in.ernet.dli.2015.88506', 'dli88506.pdf'))
    cache = {}
    def img(leaf):
        if leaf not in cache:
            page = doc[leaf]; xref = page.get_images()[0][0]; pix = pymupdf.Pixmap(doc, xref)
            if pix.n != 1: pix = pymupdf.Pixmap(pymupdf.csGRAY, pix)
            a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
            cache.clear(); cache[leaf] = (a, lines_of(a, clips[str(leaf)]['box']))
        return cache[leaf]
    def lines_of(a, box):   # as the doubt crops (look.py): line bands from the row profile of the type area
        x0, y0, x1, y1 = box; row = (a[:, x0:x1] < 128).sum(1).astype(float)
        sm = np.convolve(row, np.ones(15) / 15, mode='same'); thr = 0.2 * np.percentile(sm[y0:y1], 90)
        mins = [r for r in range(y0 + 20, y1 - 20) if sm[r] < thr and sm[r] == sm[max(0, r - 30):r + 31].min()]
        cuts = [y0 - 10]
        for m in mins:
            if m - cuts[-1] > 50: cuts.append(m)
        cuts.append(y1 + 10)
        return list(zip(cuts, cuts[1:]))
    def band(s, li):   # the image line of body line li (0-based): head line first, marker lines not printed; a summary takes half its lines
        lines = PAGES[s]['lines']; k = sum(1 for x in lines[:li + 1] if not re.match(r'\s*<<.*>>\s*$', x))
        sm = [x for x in PAGES[s]['summ'] if x < li]
        if li not in PAGES[s]['summ']: k -= len(sm) - (len(sm) + 1) // 2
        return k if PAGES[s]['head'] else k - 1
    def summ_rows(s):   # the image lines of the page's summary block: its first line and the number of rows
        sm = PAGES[s]['summ']; return (band(s, sm[0]), (len(sm) + 1) // 2) if sm else None
    todo = [p for p in props if p.get('status') == 'image']
    todo.sort(key=lambda p: (p.get('scan', 0), p.get('line0', 0)))
    for f in glob.glob(os.path.join(OUT, 'in', 'c*')) + glob.glob(os.path.join(OUT, 'img', '*.jpg')): os.remove(f)
    N = 40; nb = 0; st2 = collections.Counter()
    for b in range(0, len(todo), N):
        part = todo[b:b + N]; name = 'c%03d' % (b // N); txt = []; nb += 1
        for j, p in enumerate(part, 1):
            s = p['scan']; a, L = img(s)
            if 'line0' in p:
                i0 = band(s, p['line0']); i1 = band(s, p['line1']) if p.get('scan1') == s else i0
                l_end = p['line1'] if p.get('scan1') == s else p['line0']
                nprint = sum(1 for x in PAGES[s]['lines'] if not re.match(r'\s*<<.*>>\s*$', x)) + (1 if PAGES[s]['head'] else 0)
                nprint -= len(PAGES[s]['summ']) - (len(PAGES[s]['summ']) + 1) // 2
                off = abs(nprint - len(L)) > 1; span = 2 if off else 1   # the image lines found differ in number: a wider crop
                i0 = min(i0, len(L) - 1); i1 = max(i0, min(i1, len(L) - 1)); lo_i, hi_i = max(0, i0 - span), min(len(L) - 1, i1 + span)
                ctx = range(max(0, p['line0'] - span), min(len(PAGES[s]['lines']), l_end + span + 1))
                if p['line0'] in PAGES[s]['summ']:   # in a summary: the whole summary block, printed in two columns
                    r0, nr = summ_rows(s); lo_i, hi_i = max(0, min(r0, len(L) - 1) - 1), min(len(L) - 1, r0 + nr + 1)
                    sm = PAGES[s]['summ']; ctx = range(sm[0], sm[-1] + 1)
                    where = 'scan %d, the chapter summary (two columns in the print)' % s; off = False
                if p['line0'] not in PAGES[s]['summ']: where = 'scan %d, line %d' % (s, p['line0'] + 1)
                if off: where += ' (wider crop: look for the words in the image)'; st2['wider crop'] += 1
            else:
                lo_i, hi_i = 0, len(L) - 1; ctx = []; where = 'scan %d (line not found: the whole page)' % s
            box = clips[str(s)]['box']; lo, hi = L[lo_i][0], L[hi_i][1]
            c = Image.fromarray(a[max(0, lo - 10):hi + 10, max(0, box[0] - 30):box[2] + 30])
            sc = 0.6 if 'line0' in p else 0.3
            c = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
            fn = os.path.join(OUT, 'img', '%s.jpg' % p['key']); c.save(fn, quality=85)
            lines = '\n'.join('   %s %s' % ('>' if (li >= p.get('line0', -9) and li <= (p['line1'] if p.get('scan1') == s else p.get('line0', -9))) else ' ', PAGES[s]['lines'][li]) for li in ctx)
            txt.append('ITEM %s | %s | %s | kind %s\nIMAGE: work/djng/slipcheck/img/%s.jpg\nTRANSCRIPTION of the lines in the image (> marks the line with the place):\n%s\n'
                       'OLD (as transcribed): %s\nNEW (proposed): %s\nTHE WORD IN QUESTION: "%s" or "%s"\n' % (
                p['key'], p['unit'], where, p['kind'], p['key'], lines, p['old'], p['new'], p['w_old'], p['w_new']))
        open(os.path.join(OUT, 'in', name + '.txt'), 'w').write('\n'.join(txt))
        json.dump([p['key'] for p in part], open(os.path.join(OUT, 'in', name + '.json'), 'w'))
    print(len(todo), 'for the image check;', nb, 'batches;', dict(st2))
    sys.exit()

if MODE == 'recrop':
    # the second image round: the items the first round could not settle, with larger crops. Chosen: "not found"; "neither" whose
    # note says the reading is uncertain; "old" or "new" whose note says the place was judged from another item's crop or that the
    # crop misses the other side of a page end. Crop: 55 % of the type area round the place, or, where the place is within two lines
    # of a page end (or crosses it), the foot of the one page and the head of the next, stacked. Writes work/djng/slipcheck/in2/eNNN.txt
    # and eNNN.json, images img2/<key>.jpg; outputs out2/eNNN.json (prompt SLIPCHECK_PROMPT_DJN.md).
    import numpy as np, pymupdf
    from PIL import Image, ImageDraw
    D = json.load(open(os.path.join(OUT, 'proposals.json'))); P = {p['key']: p for p in D['proposals']}
    V = {v['key']: v for f in sorted(glob.glob(os.path.join(OUT, 'out', 'c*.json'))) for v in json.load(open(f))['verdicts']}
    UNSURE = re.compile(r'appear|may be|seem|not clear|faint|not ruled out|looks? like|damaged|crowded|at this scale|probably|uncertain|not clearly|broken', re.I)
    ELSEWHERE = re.compile(r'not in (?:this|the) crop|outside the crop|in the crop of p\d|crop of p\d|different page|previous page is not|first line of the next page|'
                           r'crop shows only|lower lines|instead, where|cannot be checked', re.I)
    pick = []
    for k, v in V.items():
        n = v.get('note') or ''
        if v['print'] == 'not found': pick.append((k, 'not found'))
        elif v['print'] == 'neither' and UNSURE.search(n): pick.append((k, 'neither, uncertain'))
        elif v['print'] in ('old', 'new') and ELSEWHERE.search(n): pick.append((k, '%s, judged from another crop' % v['print']))
    clips = json.load(open(os.path.join(W, 'img', 'clips.json')))
    doc = pymupdf.open(os.path.join(W, 'ia', 'in.ernet.dli.2015.88506', 'dli88506.pdf'))
    def page(leaf):
        pg = doc[leaf]; xref = pg.get_images()[0][0]; pix = pymupdf.Pixmap(doc, xref)
        if pix.n != 1: pix = pymupdf.Pixmap(pymupdf.csGRAY, pix)
        return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    def printed(s, li):   # (printed line of body line li, printed lines of the page): marker lines not printed, a summary in half its lines
        lines = PAGES[s]['lines']; sm = PAGES[s]['summ']
        k = sum(1 for j, x in enumerate(lines[:li + 1]) if not re.match(r'\s*<<.*>>\s*$', x))
        n = sum(1 for x in lines if not re.match(r'\s*<<.*>>\s*$', x))
        k -= len([x for x in sm if x < li]) - (len([x for x in sm if x < li]) + 1) // 2; n -= len(sm) - (len(sm) + 1) // 2
        return k, n
    def part(s, f0, f1):   # the type area of scan s from fraction f0 to f1 of its height
        a = page(s); x0, y0, x1, y1 = clips[str(s)]['box']; h = y1 - y0
        return Image.fromarray(a[max(0, y0 - 60 + int(f0 * h)):min(a.shape[0], y0 + int(f1 * h) + 40), max(0, x0 - 30):x1 + 30])
    def label(text, w):
        im = Image.new('L', (w, 30), 210); ImageDraw.Draw(im).text((8, 8), text, fill=0); return im
    for d in ('in2', 'img2', 'out2'): os.makedirs(os.path.join(OUT, d), exist_ok=True)
    for f in glob.glob(os.path.join(OUT, 'in2', 'e*')) + glob.glob(os.path.join(OUT, 'img2', '*.jpg')): os.remove(f)
    items = sorted(pick, key=lambda x: (P[x[0]].get('scan', 0), P[x[0]].get('line0', 0)))
    N = 30; st = collections.Counter()
    for b in range(0, len(items), N):
        name = 'e%03d' % (b // N); txt = []
        for key, why in items[b:b + N]:
            p = P[key]; v = V[key]; s = p['scan']; li = p.get('line0', 0); k, n = printed(s, li); n = max(n, 1)
            last = len(PAGES[s]['lines']) - 1
            nxt = p.get('scan1') if p.get('scan1') and p['scan1'] != s else None
            if p.get('line0') in PAGES[s]['summ']: k, _ = printed(s, PAGES[s]['summ'][0])
            if nxt or li >= last - 1:   # the foot of this page and the head of the next
                s2 = nxt or s + 1; pieces = [(s, 0.62, 1.0), (s2, 0.0, 0.38)]; how = 'the foot of scan %d and the head of scan %d' % (s, s2)
            elif li <= 1:   # the foot of the page before and the head of this page
                pieces = [(s - 1, 0.62, 1.0), (s, 0.0, 0.38)]; how = 'the foot of scan %d and the head of scan %d' % (s - 1, s)
            else:
                c = k / n; f0 = min(max(0.0, c - 0.28), 0.45); pieces = [(s, f0, f0 + 0.55)]; how = 'scan %d, about %d %% of the page from line %d to line %d' % (s, 55, int(f0 * n) + 1, int((f0 + 0.55) * n) + 1)
            ims = []
            for sc, f0, f1 in pieces:
                if str(sc) not in clips: continue
                im = part(sc, f0, f1); ims += [label('scan %d' % sc, im.width), im]
            Wd = max(x.width for x in ims); H = sum(x.height for x in ims); S = Image.new('L', (Wd, H), 255); y = 0
            for x in ims: S.paste(x, (0, y)); y += x.height
            S = S.resize((int(S.width * 0.55), int(S.height * 0.55)), Image.LANCZOS)
            S.save(os.path.join(OUT, 'img2', key + '.jpg'), quality=85); st[why.split(',')[0]] += 1
            ctx_lines = PAGES[s]['lines'][max(0, li - 3):li + 4]
            more = ('\n   [scan %d] ' % (s + 1) + '\n   '.join(PAGES.get(s + 1, {}).get('lines', [])[:3])) if (nxt or li >= last - 1) else ''
            prev = ('   [scan %d] ' % (s - 1) + '\n   '.join(PAGES.get(s - 1, {}).get('lines', [])[-3:]) + '\n') if (li <= 1 and not nxt and li < last - 1) else ''
            txt.append('ITEM %s | %s | scan %d, line %d | kind %s\nIMAGE: work/djng/slipcheck/img2/%s.jpg (%s)\n'
                       'TRANSCRIPTION round the place (the line with the place is marked >):\n%s%s%s\n'
                       'OLD (as transcribed): %s\nNEW (proposed): %s\nTHE WORD IN QUESTION: "%s" or "%s"\n'
                       'FIRST IMAGE READER (check it; do not trust it): %s%s%s\n' % (
                key, p['unit'], s, li + 1, p['kind'], key, how, prev,
                '\n'.join(('   > ' if j == li else '     ') + x for j, x in enumerate(PAGES[s]['lines'][max(0, li - 3):li + 4], max(0, li - 3))), more,
                p['old'], p['new'], p['w_old'], p['w_new'], v['print'], (' | reads: %s' % v['reads']) if v.get('reads') else '', (' | note: %s' % v['note']) if v.get('note') else ''))
        open(os.path.join(OUT, 'in2', name + '.txt'), 'w').write('\n'.join(txt))
        json.dump([key for key, _ in items[b:b + N]], open(os.path.join(OUT, 'in2', name + '.json'), 'w'))
    print(len(items), 'items', dict(st), (len(items) + N - 1) // N, 'batches')
    sys.exit()

if MODE == 'apply':
    # The verdicts: work/djng/slipcheck/out/cNNN.json (first round), out2/eNNN.json (second round, the re-cropped items; it replaces
    # the first). Transcription errors: "ocr-new", the image verdict "new", and "neither" where the reader's reading is sure (MANUAL).
    # Stops set at the head of a page (kind "shifted": "accusatur , quod") are joined by the page join of djn_data.py, not here.
    # With --write: the SLIPS block of djn_data.py (after SETTLE) and provenance/kept_as_printed.json.
    MANUAL = {   # key: (scan, page text as transcribed, page text as read, reason): "neither" readings and readings the auto form cannot place
     'p0311': (188, 'ſapidiſsimam-\nquamque', 'ſapidiſsimam,\nquamque', 'a comma stands at the line end, not a hyphen'),
     'p0343': (197, 'ἐπεὶ γὰρ κατὰ φύσιν ἡδὺ', 'ἐπεὶ τὸ κατὰ φύσιν ἡδὺ', 'one abbreviated word stands between ἐπεὶ and κατὰ: τὸ, not γὰρ'),
     'p0354': (198, '<i>Cic. Off.</i> [?] <i>injurias</i>', '<i>Cic. Off.</i> <i>injurias</i>', 'no book figure is printed'),
     'p0388': (214, '6. ἅ, τι γὰρ', '6. ἕ, τι γὰρ', 'the print reads ἕ (for ὅ)'),
     'p0399': (217, 'Strateg</i> l. [...] an', 'Strateg</i> l. .. an', 'only stops are printed after l.'),
     'p0473': (251, 'Laért.', 'Laert.', 'no mark stands over the e'),
     'p0994': (415, 'prælect.</i> [?]. §. 6.', 'prælect.</i> . §. 6.', 'no figure is printed'),
     'p1019': (422, 'Interviſſet enim', 'Interviiſſet enim', 'two i-strokes stand between v and ſſ; no e is printed'),
     'p1171': (479, 'l. [?]. c. 15.', 'l. 2. c. 15.', 'the faint figure reads 2'),
     'p1205': (491, '10. l. 1[?]. l. 12.', '10. l. 1. l. 12.', 'a blank gap follows the 1: the second figure did not print'),
     'p1498': (574, 'Add §. [?] <i>Inſt.', 'Add §. . <i>Inſt.', 'no figure is printed'),
     'p1674': (660, 'Ὅς τις ἅπαξ', 'Ὅ στις ἅπαξ', 'the print sets Ὅ, a space, then the στ ligature'),
     'p2143': (827, 'l. [?] c. 3.', 'l. . c. 3.', 'no figure is printed'),
     'p2316': (877, 'caluminæ', 'caluminę', 'the word ends in ę, not æ'),
     'p2370': (892, 'l [?]. cap. 6.', 'l . cap. 6.', 'no figure is visible'),
     'p2447': (910, 'occidi oportet.</i>', 'occidi oporteret.</i>', 'the print reads oporteret; no non'),
     'p2528': (928, 'levior miſeria Arria-', 'levior miſeriæ Arria-', 'the print reads miſeriæ, with no stop'),
     'p2800': (1004, '<i>terfugere, aut', '<i>terfugerè, aut', 'a grave stands over the last e'),
     'p2224': (853, 'pœna eo-\nrum', 'pœna co-\nrum', 'the print reads co-rum (no crossbar of e)'),
     'p0097': None,   # set below from the page line
     'p0272': (169, 'cæde perdu-\nellum', 'cæde per du-\nellum', 'a word space stands between per and du-'),
     'p1536': (592, 'ſint admo-\ndum', 'ſint ad mo-\ndum', 'a word space stands between ad and mo-'),
     'p1130': (466, 'præ ſe', 'præciſe', 'the print reads præciſe; the c is plain, the i faint'),
     'p0953': (401, '[<i>ſublata?</i>] <i>ſit omnis</i> [<i>ſimulatio?</i>]', '<i>ſublata ſit omnis ſimulatio</i>', 'faintly inked; the strokes support the reading'),
    }
    SEEN = {'p2311': 'the print reads deterere (crop looked at, 2026-12-23)'}   # unplaced proposals settled on the image: kept as printed
    MOOT = {'p2340': 'the text reads reliquiis already'}
    FORM = [   # the στ ligature transcribed as a final sigma inside a word, not proposed by the slip readers (crops looked at once, 2026-12-23)
     (128, 'αὐτοπώρῳ ἐςὶ', 'αὐτοπώρῳ ἐστὶ'), (131, 'ἀκούσιόν ἐςιν', 'ἀκούσιόν ἐστιν'), (133, 'προςτάττοι', 'προστάττοι'),
     (415, 'προςάπτετε', 'προσάπτετε'), (698, 'τέ ἐςι', 'τέ ἐστι'), (699, 'ἀθεμιςίαν', 'ἀθεμιστίαν'), (702, 'ςῆναι', 'στῆναι'),
     (702, 'ὑποςάσης', 'ὑποστάσης'), (703, 'ὅςις', 'ὅστις'), (790, 'τούτων ἐςίν', 'τούτων ἐστίν'), (790, 'ἕκαςοι', 'ἕκαστοι'),
     (790, 'ςάναι', 'στάναι'), (790, 'ὀνήϊςος ἔςω', 'ὀνήϊστος ἔστω'), (986, 'προςάγματα', 'προσάγματα')]
    D = json.load(open(os.path.join(OUT, 'proposals.json'))); P = {p['key']: p for p in D['proposals']}
    V = {}
    for rnd, pat in ((1, os.path.join('out', 'c*.json')), (2, os.path.join('out2', 'e*.json'))):
        for f in sorted(glob.glob(os.path.join(OUT, pat))):
            for v in json.load(open(f))['verdicts']: V[v['key']] = dict(v, round=rnd)
    BODY = {}
    for f in sorted(glob.glob(os.path.join(W, 'tr', 'DJN88', 's*.json'))):
        p = json.load(open(f)); s = int(p['scan']); body = p.get('body', '')
        for sc, old, new, why in SETTLE:
            if sc == s: body = body.replace(old, new)
        BODY[s] = body
    l97 = PAGES[P['p0097']['scan']]['lines'][P['p0097']['line0']]; m97 = re.search(r'c\.? ?4\[\?\]', l97)
    MANUAL['p0097'] = (P['p0097']['scan'], m97.group(0), m97.group(0).replace('4[?]', '42'), 'the OCR reads c42')

    def units(x):   # a letter with its combining marks; whitespace as one space
        x = unicodedata.normalize('NFD', x); out = []
        for c in x:
            if unicodedata.combining(c) and out: out[-1] += c
            else: out.append(c)
        return out
    def same(a, b): return nfc(a.replace('ſ', 's')) == nfc(b.replace('ſ', 's'))
    def auto(p, w_new):
        """the page form of w_old -> w_new, or a reason why it cannot be made"""
        s = p['scan']
        if p.get('scan1', s) != s: return 'crosses a page'
        body = BODY[s]; L = body.split('\n'); off = [0]
        for ln in L: off.append(off[-1] + len(ln) + 1)
        a = off[p['line0']] + p['col0']; b = off[p['line1']] + p['col1'] + 1
        while b < len(body) and unicodedata.combining(unicodedata.normalize('NFD', body[b])[0]): b += 1
        seg = body[a:b]
        # the visible units of seg, each with its span in seg
        vis = []; i = 0
        while i < len(seg):
            if seg[i] == '<': i = seg.index('>', i) + 1; continue
            if seg[i] in '-­' and seg[i + 1:i + 2] == '\n': i += 1; continue
            if seg[i] in ' \n': i += 1; continue
            j = i + 1
            while j < len(seg) and unicodedata.combining(unicodedata.normalize('NFD', seg[j])[0]): j += 1
            vis.append((seg[i:j], i, j)); i = j
        uo = [u for u in units(p['w_old']) if not u.isspace()]; un = units(w_new)
        if len(uo) != len(vis) or not all(same(u, v[0]) for u, v in zip(uo, vis)): return 'the page text does not match'
        # spaces of w_new: kept as units so that "perduellum" -> "per duellum" inserts one
        unn = [u for u in un]; ns = [u for u in unn if not u.isspace()]
        sm = difflib.SequenceMatcher(None, [nfc(u) for u in uo], [nfc(u) for u in ns], autojunk=False)
        out = ''; pos = 0; spaces = {}
        k = 0
        for u in unn:   # where w_new has a space: before which non-space unit of ns
            if u.isspace(): spaces[k] = True
            else: k += 1
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'equal':
                end = vis[i2 - 1][2]; out += seg[pos:end]; pos = end
                for j in range(j1 + 1, j2):
                    if spaces.get(j) and not re.search(r'\s', seg[vis[i1 + j - j1 - 1][2]:vis[i1 + j - j1][1]]): return 'a space inside an equal stretch'
                continue
            start = vis[i1][1] if i1 < len(vis) else (vis[i1 - 1][2] if i1 else 0)
            end = vis[i2 - 1][2] if i2 > i1 else start
            if re.search(r'[<\n]', seg[start:end]): return 'the change crosses a tag or a line'
            new = ''
            for j in range(j1, j2):
                c = ns[j]
                if c == 's' and j + 1 < len(ns) and re.match(r'[^\W\d_]', ns[j + 1]) and not spaces.get(j + 1): c = 'ſ'
                new += (' ' if spaces.get(j) and j > j1 else '') + c
            if spaces.get(j1) and j1 > 0 and not re.search(r'\s$', out + seg[pos:start]): new = ' ' + new
            if spaces.get(j2) and j2 < len(ns) and op != 'delete' and not re.match(r'\s', seg[end:end + 1]): new = new + ' '
            out += seg[pos:start] + nfc(new); pos = end
        out += seg[pos:]
        if out == seg: return 'no change in the page form'
        # widen to a unique stretch of the page
        lo, hi = a, b
        while body.count(body[lo:hi]) > 1 or hi - lo < 4:
            if lo > 0 and body[lo - 1] != '\n': lo -= 1
            if hi < len(body) and body[hi] != '\n': hi += 1
            elif lo == 0 or body[lo - 1] == '\n': break
        return (s, body[lo:hi], body[lo:a] + out + body[b:hi])

    slips = []; join = []; kept = []; open_ = []; fails = []
    for k in sorted(P):
        p = P[k]; st = p['status']; v = V.get(k, {}); verdict = v.get('print') if st == 'image' else None
        rec = {'key': k, 'unit': p['unit'], 'printed': p.get('w_old', p['old']), 'proposed': p.get('w_new', p['new']), 'kind': p['kind']}
        if st == 'image' and not v: open_.append(dict(rec, why='no verdict')); continue
        why = (v.get('note') or '').strip()
        if k in MANUAL and (st == 'ocr-new' or verdict in ('new', 'neither')):
            s, o, n, r = MANUAL[k]; slips.append((s, o, n, '%s (%s, %s)' % (r, p['unit'], k))); continue
        if p['kind'] == 'shifted' and (st == 'ocr-new' or verdict in ('new', 'neither')):
            join.append(dict(rec, why='a stop at the head of the page: joined by djn_data.py')); continue
        if k in MOOT: continue
        if k in SEEN: kept.append(dict(rec, basis='image', why=SEEN[k])); continue
        if st == 'ocr-new' or verdict == 'new':
            r = auto(p, p['w_new'].replace('ϛ', 'στ'))   # the edition writes the στ ligature as στ
            if isinstance(r, str): fails.append((k, r)); continue
            reason = ('the OCR reads it' if st == 'ocr-new' else 'image: %s' % (why or 'as proposed'))
            slips.append((r[0], r[1], r[2], '%s (%s, %s)' % (reason[:160], p['unit'], k))); continue
        if verdict == 'neither': open_.append(dict(rec, reads=v.get('reads'), why=why or 'neither')); continue
        if st == 'unplaced': open_.append(dict(rec, why=p.get('why'))); continue
        if st == 'superseded': continue
        basis = {'errata': 'errata', 'ocr-old': 'ocr'}.get(st, 'image')
        kept.append(dict(rec, basis=basis, why=(p.get('why') if basis != 'image' else why) or ''))
    for s, o, n in FORM: slips.append((s, o, n, 'the στ ligature, transcribed as ς'))
    # check: each entry once in its page, in order, after SETTLE
    B2 = dict(BODY); bad = []
    for s, o, n, r in sorted(slips, key=lambda x: x[0]):
        if B2[s].count(o) != 1: bad.append((s, o, B2[s].count(o), r)); continue
        B2[s] = B2[s].replace(o, n)
    slips.sort(key=lambda x: x[0])
    for x in slips: print(' ', x)
    print(len(slips), 'slips settled;', len(join), 'stops joined at a page head;', len(kept), 'kept as printed', dict(collections.Counter(x['basis'] for x in kept)), ';', len(open_), 'open')
    print('auto form failed:', fails); print('not once in the page:', bad)
    for x in open_: print('  open', x['key'], x['unit'], x['printed'], '->', x['proposed'], '|', x.get('reads'), '|', (x.get('why') or '')[:100])
    if '--write' in sys.argv and not bad and not fails:
        fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'djn_data.py'); src = open(fn).read()
        block = ('SLIPS = [   # written by djn_slipcheck.py apply (%d): slips of the transcription settled on the 1688 images, after the two slip readings\n' % len(slips)
                 + ''.join(' %r,\n' % (x,) for x in slips) + ']\nSETTLE = SETTLE + SLIPS\n')
        if '\nSLIPS = [' in src: src = re.sub(r'\nSLIPS = \[.*?\nSETTLE = SETTLE \+ SLIPS\n', '\n' + block, src, flags=re.S)
        else: src = re.sub(r'(\nSETTLE = \[.*?\n\]\n)', lambda m: m.group(1) + block, src, count=1, flags=re.S)
        open(fn, 'w').write(src)
        kp = os.path.join(ROOT, 'editions', ED, 'provenance', 'kept_as_printed.json')
        json.dump({'edition': ED, 'note': 'Readings of the 1688 print kept as printed: the slip readers proposed a change; the print has the transcribed reading. basis: errata = the Carnegie errata of 1688 list it; ocr = the OCR of the scan reads it; image = a reader looked at the page image (Claude Opus). open = no sure reading. Built by tools/transcription/djn_slipcheck.py apply.',
                   'kept': kept, 'open': open_, 'joined': join}, open(kp, 'w'), ensure_ascii=False, indent=0)
        print('->', fn, kp)
