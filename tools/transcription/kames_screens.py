# kames_screens.py: the screens of the Kames jobs that need readers (docs/OPEN_PROBLEMS.md, Kames sections), and their batches.
# Usage: python3 -I tools/transcription/kames_screens.py <step> ...
#   harris   Sketches: each of Harris's items against the OCR of the Edinburgh print of 1774 (two copies) and of 1778: is the passage
#            there as his type says (added in 1778: not in 1774, in 1778; dropped after 1774: in 1774, not in 1778; ...)?
#            -> work/kames_sketches/screens/harris.json
#   copies   Sketches: the two copies of 1788 (ECCO film, John Carter Brown copy) where both OCRs read words of the time and they
#            differ, one of them as the text -> work/kames_sketches/screens/copies.json
#   longs    Sketches: words where f and long s give two words of the time, and the ECCO OCR of 1788 (which keeps long s) reads
#            the other word -> work/kames_sketches/screens/longs.json
#   third    Law-Tracts and Essays: places where the text and the first edition agree and the OCR of the edition between (1761,
#            1758) reads other words -> work/kames_tracts/screens/third.json, work/kames/screens/third.json
#   sample   the sample of collation items checked on the first edition's film (50 a book) -> work/<dir>/screens/sample.json
#   batches  page images (archive.org, each film in its own folder under work/open_problems/img/), crops, the batch files under
#            work/open_problems/readers/ and the jobs file work/open_problems/readers/kames_jobs.md
import collections, difflib, html, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kames_collate as KC
from kames_collate import ROOT, CFG, OCR, Keyed, base_tokens, fs, norm, load, dump, WORD, collate, share, vocab, spell, lig

DL = os.path.join(ROOT, 'work', 'open_problems', 'dl')
IMG = os.path.join(ROOT, 'work', 'open_problems', 'img')
RD = os.path.join(ROOT, 'work', 'open_problems', 'readers')
KSK = os.path.join(ROOT, 'work', 'kames_sketches')
E74 = KC.CFG['ksk']['firsts']; M78 = KC.CFG['ksk']['mids'][0]
JCB = ['work/kames_sketches/ia/sketchesofhistor%02dkame_djvu.xml' % k for k in (1, 2, 3, 4)]
ECCO88 = ['work/kames_sketches/ia/bim_eighteenth-century_sketches-of-the-history-_kames-henry-home-lord_1788_%d_djvu.xml' % k for k in (1, 2, 3, 4)]


def witness(spec):
    return OCR(spec['kind'], [os.path.join(ROOT, f) if isinstance(f, str) else tuple(os.path.join(ROOT, g) for g in f) for f in spec['files']])


# ---------- harris ----------
def presence(O, m, B, i1, i2, words=None):
    """The share of words found: of B[i1:i2] in the OCR's alignment of the part (m), or of other words (the earlier text) in the
    stretch of the OCR the part stands in. None where it cannot be told (the part not found, too few words)."""
    if words is None:
        if not m or i2 - i1 < 1: return None
        lo = [m[i] for i in range(max(0, i1 - 12), i1) if i in m]; hi = [m[i] for i in range(i2, min(len(B), i2 + 12)) if i in m]
        if not lo and not hi: return None
        return sum(1 for i in range(i1, i2) if i in m) / (i2 - i1)
    w = [fs(x) for x in words]
    if len(w) >= 6: return share(O, words)
    if not m: return None
    span = sorted(m.values()); ow = [x[0] for x in O.words[span[0]:span[-1] + 1]]
    for k in range(len(ow) - len(w) + 1):
        if ow[k:k + len(w)] == w: return 1.0
    return 0.0


def state(x):
    return None if x is None else 'in' if x >= 0.6 else 'out' if x <= 0.3 else None


EXPECT = {   # type: (the 1788 words in 1774, in 1778; the earlier words in 1774, in 1778)
    'added in 1778': ('out', 'in', None, None), 'added in 1788': ('out', 'out', None, None),
    'dropped after 1774': (None, None, 'in', 'out'), 'dropped in 1788': (None, None, 'in', 'in'),
    'rewritten in 1778': ('out', 'in', 'in', 'out'), 'rewritten in 1788': ('out', 'out', 'in', 'in'),
    '1774 reading': ('out', None, 'in', None), '1774 and 1778 reading': ('out', 'out', 'in', 'in')}


def harris():
    V = load(os.path.join(KSK, 'vars.json'))['items']
    D = load(os.path.join(KSK, 'data.json'))
    MAN = load(os.path.join(ROOT, 'editions', 'kames-sketches-1788', 'edition.json'))
    X = KC.Split(D['sections'], KC.head, MAN['viewer']['pageBreak'], CFG['ksk']['old']); U = {u['id']: u for u in X.units}
    W = [('1774', witness(E74[0]), E74[0]), ('1774', witness(E74[1]), E74[1]), ('1778', witness(M78), M78)]
    maps = {}; out = []; cnt = collections.Counter()
    for v in V:
        if v['type'] not in EXPECT or '+' in v['id']: continue
        u = U[v['unit']]; ex = EXPECT[v['type']]
        at = X.var_at.get(v['id'], []); whole = X.whole.get(v['id'], [])
        obs = {}
        for k, (year, O, spec) in enumerate(W):
            res = []
            parts = [(p, a, b) for p, a, b in at] + [('n%d' % n, 0, len(u['notes'][n]['text'])) for n in whole]
            for p, a, b in parts:
                text = u['text'] if p == 't' else u['notes'][int(p[1:])]['text']
                B = base_tokens(text, u.get('para', []) if p == 't' else [])
                if (u['id'], p, k) not in maps: maps[(u['id'], p, k)] = O.align(B)
                m, sh = maps[(u['id'], p, k)]
                i1 = next((i for i, t in enumerate(B) if t[2] > a), len(B)); i2 = next((i for i, t in enumerate(B) if t[1] >= b), len(B))
                if p != 't' or (i2 - i1) >= 6: res.append(('new', presence(O, None, B, 0, 0, [t[0] for t in B[i1:i2]]) if i2 - i1 >= 6 else presence(O, m, B, i1, i2)))
                else: res.append(('new', presence(O, m, B, i1, i2)))
            if v.get('otherPassage'):
                B = base_tokens(u['text'], u.get('para', []))
                if (u['id'], 't', k) not in maps: maps[(u['id'], 't', k)] = O.align(B)
                m, sh = maps[(u['id'], 't', k)]
                res.append(('old', presence(O, m, B, 0, 0, [norm(x) for x in WORD.findall(v['otherPassage'])])))
            obs[k] = res
        def agg(kind, ks):
            vals = [x for k in ks for kk, x in obs[k] if kk == kind and x is not None]
            return max(vals) if vals else None
        got = (agg('new', (0, 1)), agg('new', (2,)), agg('old', (0, 1)), agg('old', (2,)))
        st = tuple(state(g) for g in got)
        bad = [i for i in range(4) if ex[i] and st[i] and st[i] != ex[i]]
        unk = [i for i in range(4) if ex[i] and not st[i]]
        verdict = 'disagrees' if bad else 'not decided' if unk else 'agrees'
        cnt[verdict] += 1
        out.append({'id': v['id'], 'unit': v['unit'], 'type': v['type'], 'content': v['content'], 'expect': ex, 'shares': got,
                    'verdict': verdict, 'which': [['1788 words in 1774', '1788 words in 1778', 'earlier words in 1774', 'earlier words in 1778'][i] for i in bad + unk]})
    os.makedirs(os.path.join(KSK, 'screens'), exist_ok=True)
    dump({'counts': dict(cnt), 'items': out}, os.path.join(KSK, 'screens', 'harris.json'))
    print('harris', dict(cnt))
    return out


# ---------- copies and longs: the two copies of 1788 ----------
def units_1788():
    D = load(os.path.join(KSK, 'data.json')); MAN = load(os.path.join(ROOT, 'editions', 'kames-sketches-1788', 'edition.json'))
    X = KC.Split(D['sections'], KC.head, MAN['viewer']['pageBreak'], CFG['ksk']['old'])
    for u in X.units:
        if re.match(CFG['ksk']['skip'], u['id']): continue
        for p, text in [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]:
            yield u, p, text, base_tokens(text, u.get('para', []) if p == 't' else [])


def single(O, m, B, i):
    """The OCR's one word where the base has B[i]: (index, word) when the OCR has the base word or one word in its place."""
    if i in m: return m[i], O.words[m[i]][0]
    got = O.reading(m, B, i, i + 1, reach=2)
    if not got or len(got[0]) != 1 or got[1] or got[2]: return None
    k = O.words.index(got[0][0]) if False else None
    lo = m.get(i - 1); hi = m.get(i + 1)
    if lo is None or hi is None or hi - lo != 2: return None
    return lo + 1, O.words[lo + 1][0]


def wordset():
    """The words of the English editions of the collection, long s resolved (not folded with f)."""
    V = collections.Counter()
    for e in os.listdir(os.path.join(ROOT, 'editions')):
        p = os.path.join(ROOT, 'editions', e, 'text.json')
        try: m = load(os.path.join(ROOT, 'editions', e, 'edition.json'))
        except Exception: continue
        if m.get('lang') != 'en' or not os.path.exists(p): continue
        for u in load(p)['units']:
            for t in [u['text']] + [n['text'] for n in u.get('notes', [])]:
                for w in WORD.finditer(t): V[norm(w.group())] += 1
    return V


def copies():
    A = OCR('djvu', [os.path.join(ROOT, f) for f in ECCO88]); Bo = OCR('djvu', [os.path.join(ROOT, f) for f in JCB])
    VOC = vocab('ksk'); out = []; cnt = collections.Counter()
    for u, p, text, B in units_1788():
        ma, sa = A.align(B); mb, sb = Bo.align(B)
        if sa < 0.5 or sb < 0.5: cnt['part not aligned in both'] += 1; continue
        for i, t in enumerate(B):
            ra, rb = single(A, ma, B, i), single(Bo, mb, B, i)
            if not ra or not rb: continue
            a, b = ra[1], rb[1]; w = fs(t[0])
            if a == b or (a != w and b != w): continue
            other = a if a != w else b
            if other not in VOC or lig(other) == lig(w) or len(w) < 2: continue
            cnt['candidates'] += 1
            out.append({'unit': u['id'], 'part': p, 'at': [t[1], t[2]], 'word': text[t[1]:t[2]], 'context': text[max(0, t[1] - 60):t[2] + 60],
                        'ecco': [A.raw[ra[0]], A.words[ra[0]][1], A.words[ra[0]][2], A.words[ra[0]][3]],
                        'jcb': [Bo.raw[rb[0]], Bo.words[rb[0]][1], Bo.words[rb[0]][2], Bo.words[rb[0]][3]]})
    os.makedirs(os.path.join(KSK, 'screens'), exist_ok=True)
    dump({'counts': dict(cnt), 'items': out}, os.path.join(KSK, 'screens', 'copies.json')); print('copies', dict(cnt))


def swaps(w, V):
    """The words of the time that w becomes when one s is read as f, or one f as s."""
    out = []
    for k, c in enumerate(w):
        if c in 'sf':
            x = w[:k] + ('f' if c == 's' else 's') + w[k + 1:]
            if V.get(x, 0) >= 3: out.append((k, x))
    return out


def longs():
    A = OCR('djvu', [os.path.join(ROOT, f) for f in ECCO88]); V = wordset(); out = []; cnt = collections.Counter()
    for u, p, text, B in units_1788():
        ma, sa = A.align(B)
        if sa < 0.5: cnt['part not aligned'] += 1; continue
        for i, t in enumerate(B):
            w = t[0]; sw = swaps(w, V)
            if not sw or i not in ma: continue
            r = A.raw[ma[i]].lower()
            if len(r) != len(w): continue
            for k, x in sw:
                c = r[k]; want = w[k]
                read = 's' if c in 'sſ' else 'f' if c == 'f' else None
                if read is None or read == want: continue
                cnt['candidates'] += 1
                out.append({'unit': u['id'], 'part': p, 'at': [t[1], t[2]], 'word': text[t[1]:t[2]], 'other': x,
                            'context': text[max(0, t[1] - 60):t[2] + 60], 'ecco': [A.raw[ma[i]]] + list(A.words[ma[i]][1:])})
    dump({'counts': dict(cnt), 'items': out}, os.path.join(KSK, 'screens', 'longs.json')); print('longs', dict(cnt))


# ---------- page images and crops ----------
import subprocess


def fetch(film, leaf, half=True):
    """The page image of a leaf (archive.org /page/n<leaf>), half size by default, in its film's folder under work/open_problems/img/."""
    d = os.path.join(IMG, film); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, 'n%d%s.jpg' % (leaf, '_w1500' if half else ''))
    if not os.path.exists(f) or os.path.getsize(f) < 1000:
        url = 'https://archive.org/download/%s/page/n%d%s.jpg' % (film, leaf, '_w1500' if half else '')
        subprocess.run(['curl', '-sL', '--fail', '--retry', '3', '-o', f, url], check=True)
    return f


DIMS = {}


def dims(path):
    """The page sizes of a djvu OCR, by leaf."""
    if path not in DIMS:
        x = open(path, encoding='utf-8', errors='replace').read()
        DIMS[path] = [tuple(int(v) for v in re.search(r'width="(\d+)" height="(\d+)"', o).groups()) if re.search(r'width="(\d+)" height="(\d+)"', o) else
                      (0, 0) for o in re.findall(r'<OBJECT[^>]*>', x)]
    return DIMS[path]


def crop(film, djvu, leaf, boxes, mark=(), lines=1.5, width=1500):
    """A crop of a leaf around the word boxes (x0, y1, x1, y0: left, bottom, right, top in the OCR's page), a margin of about
    lines lines above and below, the marked boxes framed in red."""
    from PIL import Image, ImageDraw
    pw, ph = dims(djvu)[leaf]; im = Image.open(fetch(film, leaf)); sc = im.size[0] / pw if pw else 1
    bs = [b for b in boxes if b]
    x0 = min(b[0] for b in bs); x1 = max(b[2] for b in bs); top = min(b[3] for b in bs); bot = max(b[1] for b in bs)
    lh = max(40, max(b[1] - b[3] for b in bs))
    L = max(0, int((x0 - 6 * lh) * sc)); R = min(im.size[0], int((x1 + 6 * lh) * sc))
    T = max(0, int((top - lines * lh) * sc)); Bm = min(im.size[1], int((bot + lines * lh) * sc))
    c = im.crop((L, T, R, Bm)).convert('RGB'); dr = ImageDraw.Draw(c)
    for b in mark:
        if b: dr.rectangle([int(b[0] * sc) - L - 4, int(b[3] * sc) - T - 4, int(b[2] * sc) - L + 4, int(b[1] * sc) - T + 4], outline=(220, 0, 0), width=3)
    if c.size[0] > width: c = c.resize((width, int(c.size[1] * width / c.size[0])))
    return c


def stack(images, labels, out):
    """Crops one above another, each with its label on the left; written as a jpg."""
    from PIL import Image, ImageDraw
    W_ = max(i.size[0] for i in images) + 90; H = sum(i.size[1] + 24 for i in images)
    sheet = Image.new('RGB', (W_, H), 'white'); dr = ImageDraw.Draw(sheet); y = 0
    for im, lb in zip(images, labels):
        dr.text((6, y + 8), lb, fill=(0, 0, 160)); sheet.paste(im, (90, y + 12)); y += im.size[1] + 24
        dr.line([0, y - 6, W_, y - 6], fill=(120, 120, 120), width=2)
    os.makedirs(os.path.dirname(out), exist_ok=True); sheet.save(out, quality=88)
    return out


def page(film, leaf, out_dir, name):
    """A whole page (half size) copied to the batch folder under its name."""
    import shutil
    os.makedirs(out_dir, exist_ok=True); f = os.path.join(out_dir, name + '.jpg'); shutil.copyfile(fetch(film, leaf), f); return f


# ---------- the batches ----------
BOOK = {'kec': 'Elements of Criticism', 'klt': 'Historical Law-Tracts', 'km': 'Essays on the Principles of Morality and Natural Religion',
        'ksk': 'Sketches of the History of Man'}


def first_films(key):
    C = CFG[key]; ids = C['firsts'][0]['film'] if key == 'ksk' else C['films']
    return ids, [os.path.join(DL, f, f + '_djvu.xml') for f in ids]


def locate(O, words, mark_lo, mark_hi):
    """The OCR words of a stretch of words (norms), and the leaf most of them stand on: (vol, leaf, boxes on it, marked boxes),
    the marked words being words[mark_lo:mark_hi] (or the two words either side, where that is empty)."""
    w = [fs(x) for x in words]
    r = O.ix.region(w, len(O.words)) if len(w) >= 5 else None
    if not r or r[2] < 1: return None
    pos = {}
    for a, b, n in difflib.SequenceMatcher(None, w, [x[0] for x in O.words[r[0]:r[1]]], autojunk=False).get_matching_blocks():
        for t in range(n): pos[a + t] = r[0] + b + t
    if len(pos) < 3: return None
    lv = collections.Counter((O.words[k][1], O.words[k][2]) for k in pos.values()).most_common(1)[0][0]
    ks = sorted(pos.values()); lo, hi = ks[0], ks[-1]
    boxes = [O.words[k][3] for k in range(lo, hi + 1) if (O.words[k][1], O.words[k][2]) == lv]
    left = max([pos[i] for i in pos if i < mark_lo] or [lo]); right = min([pos[i] for i in pos if i >= max(mark_hi, mark_lo + 1)] or [hi])
    if mark_hi > mark_lo: ks2 = range(left + 1, right) if right - left > 1 else [left, right]
    else: ks2 = range(left, right + 1)   # the two words either side, and any OCR words between them that did not match
    marked = [O.words[k][3] for k in ks2 if (O.words[k][1], O.words[k][2]) == lv]
    return lv[0], lv[1], boxes, marked


def sample_batch(key, n=50, seed=2026):
    C = CFG[key]; col = load(os.path.join(ROOT, C['dir'], 'collation.json'))['items']
    lay = {it['id']: it for it in load(os.path.join(ROOT, 'editions', C['ed'], 'layers', 'editions.json'))['items']}
    K = Keyed([os.path.join(ROOT, C['dir'], 'tcp', t + '.xml') for t in C['tcp']], C['vols'])
    ids, djvus = first_films(key); O = OCR('djvu', djvus)
    pool = collections.defaultdict(list)
    for it in col:
        if not it.get('tcp') or it['content'].startswith('Not found in'): continue
        pool[it['type'].split(' ')[0] + (' note' if it['type'].startswith('note') else '')].append(it)
    R = random.Random(seed); tot = sum(len(v) for v in pool.values())
    want = {k: max(3, round(n * len(v) / tot)) for k, v in pool.items()}
    while sum(want.values()) > n: want[max(want, key=lambda k: want[k])] -= 1
    picked = [it for k, v in sorted(pool.items()) for it in R.sample(v, min(len(v), want[k]))]
    out = []; d = os.path.join(RD, 'sample_' + key)
    for it in picked:
        t = it['tcp']; seq = K.main if t[0] == 'm' else K.notes[t[1]]['toks']; i = t[1] if t[0] == 'm' else t[2]; nn = t[-1]
        lo = max(0, i - 10); words = [x[0] for x in seq[lo:i + nn + 10]]
        got = locate(O, words, i - lo, i - lo + nn)
        rec = {'id': it['id'], 'unit': it['unit'], 'type': it['type'], 'first edition (keyed text)': it.get('otherPassage', ''),
               'later text': lay[it['id']].get('passage', ''), 'keyed text around': K.surface(seq[lo:i + nn + 10]), 'page': it.get('otherPages', '')}
        if got:
            vol, leaf, boxes, marked = got
            im = crop(ids[vol], djvus[vol], leaf, boxes, marked, lines=1.2)
            f = os.path.join(d, it['id'] + '.jpg'); os.makedirs(d, exist_ok=True); im.save(f, quality=88)
            rec['image'] = f; rec['leaf'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (ids[vol], leaf)
        else: rec['image'] = None
        out.append(rec)
    return out


def third_batch(key):
    spec = CFG[key]['mids'][0]; film = spec['film'][0]; djvu = os.path.join(ROOT, spec['files'][0])
    path = os.path.join(ROOT, CFG[key]['dir'], 'screens', 'third.json')
    if os.path.exists(path): T = load(path)
    else:
        T = KC.third(key, 'djvu', [djvu]); os.makedirs(os.path.dirname(path), exist_ok=True); dump(T, path)
    out = []
    for k, t in enumerate(T):
        im = crop(film, djvu, t['leaf'], t['boxes'], t['boxes'][1:-1] or t['boxes'], lines=1.2)
        rid = '%s-%s-%02d' % ('t', key, k + 1)
        f = os.path.join(RD, 'third', rid + '.jpg'); os.makedirs(os.path.dirname(f), exist_ok=True); im.save(f, quality=88)
        out.append({'id': rid, 'unit': t['unit'], 'year': spec['year'], 'text': t['base'], 'ocr': t['ocr'], 'image': f,
                    'leaf': 'https://archive.org/details/%s/page/n%d/mode/1up' % (film, t['leaf'])})
    return out


def word_sheets(items, name, per=6):
    """Line crops of single words, several to a sheet."""
    out = []
    for s0 in range(0, len(items), per):
        part = items[s0:s0 + per]; ims = []; labels = []
        for it in part:
            for film, djvu, leaf, box, lab in it['crops']:
                ims.append(crop(film, djvu, leaf, [box], [box], lines=1.0, width=1300)); labels.append(lab)
        f = stack(ims, labels, os.path.join(RD, name, '%s_%02d.jpg' % (name, s0 // per + 1)))
        for it in part: it['image'] = f
        out += part
    return out


def longs_batch():
    L = load(os.path.join(KSK, 'screens', 'longs.json'))['items']; ids = [os.path.basename(f)[:-9] for f in ECCO88]
    items = []
    for k, x in enumerate(L):
        rid = 'L%03d' % (k + 1); raw, vol, leaf, box = x['ecco']
        items.append({'id': rid, 'unit': x['unit'], 'text': x['word'], 'other': x['other'], 'context': x['context'],
                      'crops': [(ids[vol], os.path.join(ROOT, ECCO88[vol]), leaf, box, rid)]})
    out = word_sheets(items, 'longs', per=6)
    for it in out: it.pop('crops')
    return out


def copies_batch(top=(90, 80, 70, 80)):
    C = load(os.path.join(KSK, 'screens', 'copies.json'))['items']; ide = [os.path.basename(f)[:-9] for f in ECCO88]
    idj = [os.path.basename(f)[:-9] for f in JCB]
    pc = collections.Counter(); rows = []
    for x in C:
        w = fs(norm(x['word'])); e = fs(norm(x['ecco'][0])); j = fs(norm(x['jcb'][0]))
        dv = 'ecco' if e != w else 'jcb'; o = e if dv == 'ecco' else j; pc[(w, o)] += 1
        rows.append((x, dv, w, o, (x[dv][3] or [0] * 5)[4], (x['jcb' if dv == 'ecco' else 'ecco'][3] or [0] * 5)[4]))
    keep = [r for r in rows if pc[(r[2], r[3])] <= 2 and ((r[1] == 'ecco' and r[4] >= top[0] and r[5] >= top[1]) or
                                                           (r[1] == 'jcb' and r[4] >= top[2] and r[5] >= top[3]))]
    items = []
    for k, (x, dv, w, o, c1, c2) in enumerate(keep):
        rid = 'C%02d' % (k + 1)
        items.append({'id': rid, 'unit': x['unit'], 'text': x['word'], 'context': x['context'], 'ocr ECCO': x['ecco'][0], 'ocr JCB': x['jcb'][0],
                      'crops': [(ide[x['ecco'][1]], os.path.join(ROOT, ECCO88[x['ecco'][1]]), x['ecco'][2], x['ecco'][3], rid + ' ECCO'),
                                (idj[x['jcb'][1]], os.path.join(ROOT, JCB[x['jcb'][1]]), x['jcb'][2], x['jcb'][3], rid + ' JCB')]})
    out = word_sheets(items, 'copies', per=4)
    for it in out: it.pop('crops')
    return out, len(rows)


def span_ocr(O, m, B, i1, i2, reach=12):
    """The OCR indices from the nearest shared word before B[i1] to the nearest after B[i2 - 1]."""
    lo = next((m[i] for i in range(i1 - 1, max(-1, i1 - reach - 1), -1) if i in m), None)
    hi = next((m[i] for i in range(i2, min(len(B), i2 + reach)) if i in m), None)
    if lo is None and hi is None: return None
    if lo is None: lo = max(0, hi - (i2 - i1) - 2)
    if hi is None: hi = lo + (i2 - i1) + 2
    return lo, hi


def harris_batch():
    H = [h for h in load(os.path.join(KSK, 'screens', 'harris.json'))['items'] if h['verdict'] != 'agrees']
    D = load(os.path.join(KSK, 'data.json')); MAN = load(os.path.join(ROOT, 'editions', 'kames-sketches-1788', 'edition.json'))
    X = KC.Split(D['sections'], KC.head, MAN['viewer']['pageBreak'], CFG['ksk']['old']); U = {u['id']: u for u in X.units}
    V = {v['id']: v for v in load(os.path.join(KSK, 'vars.json'))['items']}
    W = [('1774', witness(E74[0]), E74[0]['film']), ('1778', witness(M78), M78['film'])]
    out = []; d = os.path.join(RD, 'harris')
    for k, h in enumerate(H):
        v = V[h['id']]; u = U[v['unit']]; rid = 'H%02d' % (k + 1)
        at = X.var_at.get(v['id'], []); whole = X.whole.get(v['id'], [])
        parts = [(p, a, b) for p, a, b in at] + [('n%d' % n, 0, len(u['notes'][n]['text'])) for n in whole]
        passage = ' … '.join((u['text'] if p == 't' else u['notes'][int(p[1:])]['text'])[a:b] for p, a, b in parts)
        rec = {'id': rid, 'item': v['id'], 'unit': v['unit'], 'type': v['type'], 'harris': v['content'],
               '1788 passage': passage[:1500], 'earlier words (Harris)': v.get('otherPassage', ''), 'pages': {}}
        for year, O, films in W:
            leaves = collections.Counter()
            for p, a, b in parts or [('t', 0, min(len(u['text']), 400))]:
                text = u['text'] if p == 't' else u['notes'][int(p[1:])]['text']
                B = base_tokens(text, u.get('para', []) if p == 't' else []); m, sh = O.align(B)
                i1 = next((i for i, t in enumerate(B) if t[2] > a), len(B)); i2 = next((i for i, t in enumerate(B) if t[1] >= b), len(B))
                inside = [m[i] for i in range(i1, i2) if i in m]
                if len(inside) >= max(3, 0.3 * (i2 - i1)):   # the words are there: their pages
                    for q in inside: leaves[(O.words[q][1], O.words[q][2])] += 1
                    continue
                sp = span_ocr(O, m, B, i1, i2)
                if sp:
                    for q in range(sp[0], min(sp[1] + 1, len(O.words))): leaves[(O.words[q][1], O.words[q][2])] += 1
            if not leaves:   # the place: the unit's own text, else the end of the unit before and the start of the next
                k_ = next(i for i, x in enumerate(X.units) if x['id'] == u['id'])
                near = [(u, 0, 10 ** 6)] if any(p[0] == 'n' for p, a, b in parts) else []
                near += [(X.units[k_ - 1], -40, None)] if k_ > 0 else []
                near += [(X.units[k_ + 1], 0, 40)] if k_ + 1 < len(X.units) else []
                for x, s0, s1 in near:
                    B = base_tokens(x['text'], x.get('para', [])); m, sh = O.align(B)
                    ks_ = sorted(m[i] for i in range(len(B))[s0:s1] if i in m)
                    if len(ks_) >= 3:
                        for q in (ks_[-3:] if s0 < 0 else ks_[:3] if x is not u else ks_): leaves[(O.words[q][1], O.words[q][2])] += 1
            if v.get('otherPassage'):
                w = [fs(norm(x)) for x in WORD.findall(v['otherPassage'])]
                r = O.ix.region(w, len(O.words)) if len(w) >= 5 else None
                if r and r[2] >= 2:
                    for q in range(r[0], r[1]): leaves[(O.words[q][1], O.words[q][2])] += 1
            B = base_tokens(u['text'], u.get('para', [])); m, sh = O.align(B)   # the unit's own pages: a check on short passages
            own = collections.Counter((O.words[q][1], O.words[q][2]) for q in m.values()) if sh >= 0.3 else collections.Counter()
            if own:
                keep = collections.Counter({lv: c for lv, c in leaves.items() if any(lv[0] == o[0] and abs(lv[1] - o[1]) <= 3 for o in own)})
                leaves = keep or own
            imgs = []
            for (vol, leaf), c in sorted(leaves.most_common(2), key=lambda x: x[0]):
                imgs.append(page(films[vol], leaf, d, '%s_%s_v%d_n%d' % (rid, year, vol + 1, leaf)))
            rec['pages'][year] = imgs
        out.append(rec)
    return out


def misc_batch():
    """Criticism: five readings of 1785 decided on the page image (open problems 8.4), in the ECCO copy and the BSB copy;
    Law-Tracts p. 318 and Sketches vol. II p. 439 and vol. IV p. 446: the leaf placed between its neighbours and the two beside it."""
    d = os.path.join(RD, 'misc'); out = []
    T = {u['id']: u for u in load(os.path.join(ROOT, 'editions', 'kames-criticism-1785', 'text.json'))['units']}
    CR = [('C16.19', 't', 'inefficabil'), ('C13.15', 't', 'tuorum'), ('C2.p4.10', 't', 'male sit'), ('C20.s1.18', 't', 'fou'),
          ('C17.9', 'n', 'scar')]
    copies_ = [('ECCO', ['bim_eighteenth-century_elements-of-criticism-t_home-henry-lord-kames_1785_%d' % k for k in (1, 2)]),
               ('BSB', ['10574056bsb', '10574057bsb'])]
    for name, films in copies_:
        djvus = [os.path.join(ROOT, 'work', 'kames_criticism', 'ia', f + '_djvu.xml') for f in films]
        O = OCR('djvu', djvus)
        for k, (uid, pk, word) in enumerate(CR):
            u = T[uid]
            if pk == 'n': pk = 'n%d' % next(i for i, n in enumerate(u['notes']) if word in n['text'])
            text = u['text'] if pk == 't' else u['notes'][int(pk[1:])]['text']
            a = text.index(word); b = a + len(word)
            B = base_tokens(text, u.get('para', []) if pk == 't' else []); m, sh = O.align(B)
            i1 = next((i for i, t in enumerate(B) if t[2] > a), len(B)); i2 = next((i for i, t in enumerate(B) if t[1] >= b), len(B))
            sp = span_ocr(O, m, B, i1, i2, reach=6)
            rid = 'M%d' % (k + 1)
            rec = next((r for r in out if r['id'] == rid), None)
            if rec is None:
                rec = {'id': rid, 'book': 'Elements of Criticism, Edinburgh 1785', 'unit': uid, 'part': pk,
                       'text': text[max(0, a - 120):b + 120], 'word': word, 'images': {}}; out.append(rec)
            if not sp: rec['images'][name] = None; continue
            lo, hi = sp; lv = collections.Counter((O.words[q][1], O.words[q][2]) for q in range(lo, hi + 1)).most_common(1)[0][0]
            ks = [q for q in range(max(0, lo - 6), min(len(O.words), hi + 7)) if (O.words[q][1], O.words[q][2]) == lv]
            mk = [O.words[q][3] for q in range(lo + 1, hi) if (O.words[q][1], O.words[q][2]) == lv] or [O.words[lo][3], O.words[hi][3]]
            im = crop(films[lv[0]], djvus[lv[0]], lv[1], [O.words[q][3] for q in ks], mk, lines=1.5)
            f = os.path.join(d, '%s_%s.jpg' % (rid, name)); os.makedirs(d, exist_ok=True); im.save(f, quality=90)
            rec['images'][name] = f
    # Law-Tracts T14.23: 1792 divides "land-rent" at a line end (Harris "landrent"); the 1761 OCR reads "land rent" in mid-line.
    f61 = os.path.join(ROOT, 'work', 'kames_tracts', 'ia', 'historicallawtra00kame_djvu.xml'); O = OCR('djvu', [f61])
    w = [fs(norm(x)) for x in 'there passed but fifty years and the land rent of Scotland must have increased remarkably'.split()]
    got = locate(O, w, 7, 9)
    rec = {'id': 'M9', 'book': 'Historical Law-Tracts, Edinburgh 1761 (Boston copy)', 'unit': 'T14.23', 'part': 't',
           'text': 'From the valuation 1424, till the said act, there passed but fifty years; and the landrent of Scotland must have '
                   'increased remarkably during that period.', 'word': 'landrent (1792 divides it at a line end: land- | rent)', 'images': {}}
    if got:
        vol, leaf, boxes, marked = got
        im = crop('historicallawtra00kame', f61, leaf, boxes, marked, lines=1.5)
        f = os.path.join(d, 'M9_1761.jpg'); im.save(f, quality=90); rec['images']['1761'] = f
    out.append(rec)
    for rid, book, film, leaf, pg in [('M6', 'Historical Law-Tracts, Edinburgh 1792', 'bim_eighteenth-century_historical-law-tracts_kames-henry-home-lord_1792', 335, '318'),
                                      ('M7', 'Sketches of the History of Man, Edinburgh 1788, vol. II (John Carter Brown copy)', 'sketchesofhistor02kame', 454, '439'),
                                      ('M8', 'Sketches of the History of Man, Edinburgh 1788, vol. IV (John Carter Brown copy)', 'sketchesofhistor04kame', 461, '446')]:
        out.append({'id': rid, 'book': book, 'page wanted': pg, 'images': {'leaf %d' % l: page(film, l, d, '%s_n%d' % (rid, l)) for l in (leaf - 1, leaf, leaf + 1)}})
    return out


PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'KAMES_READ_PROMPT.md')


def split(items, n):
    k = -(-len(items) // n); return [items[i:i + k] for i in range(0, len(items), k)]


def by_images(items, per):
    """Batches of items with at most per images each, items that share an image kept together."""
    out = []; cur = []; seen = set()
    for it in items:
        new = [f for f in it['images'] if f not in seen]
        if cur and len(seen) + len(new) > per: out.append(cur); cur = []; seen = set(); new = it['images']
        cur.append(it); seen |= set(new)
    if cur: out.append(cur)
    return out


def batches():
    os.makedirs(os.path.join(RD, 'out'), exist_ok=True); jobs = []
    def job(name, items, models):
        f = os.path.join(RD, name + '.json'); dump(items, f)
        for mdl in models:
            o = os.path.join(RD, 'out', '%s_%s.json' % (name, mdl.split()[-1].lower()))
            jobs.append((name, mdl, len(items), len({x for it in items for x in it['images']}),
                         'Read %s and follow it. Batch: %s. Output: %s.' % (PROMPT, f, o)))
    # J03: the readings of 1761 and 1758 that differ from both neighbours
    T = third_batch('klt') + third_batch('km')
    for it in T: it['task'] = 'words'; it['images'] = [it.pop('image')]
    for k, part in enumerate(split(T, 2), 1): job('third_%d' % k, part, ['Claude Sonnet', 'Claude Opus'])
    # J03: the sample of collation items, 50 a book
    for key in ('kec', 'klt', 'km', 'ksk'):
        S = sample_batch(key)
        for it in S: it['task'] = 'sample'; it['images'] = [it.pop('image')] if it.get('image') else []
        for k, part in enumerate(split(S, 2), 1): job('sample_%s_%d' % (key, k), part, ['Claude Opus'])
    # J10: Harris's items against 1774 and 1778
    H = harris_batch()
    for it in H: it['task'] = 'passage'; it['images'] = [f for y in ('1774', '1778') for f in it['pages'].get(y, [])]
    for k, part in enumerate(by_images(H, 22), 1): job('harris_%d' % k, part, ['Claude Opus'])
    # J10: long s and f; the two copies of 1788
    L = longs_batch()
    for it in L: it['task'] = 'long s'; it['images'] = [it.pop('image')]
    for k, part in enumerate(by_images(L, 23), 1): job('longs_%d' % k, part, ['Claude Sonnet', 'Claude Opus'])
    Cp, n = copies_batch()
    for it in Cp: it['task'] = 'copies'; it['images'] = [it.pop('image')]
    job('copies', Cp, ['Claude Opus'])
    # J29 and J10: five readings of Criticism 1785; three pages placed between their neighbours
    M = misc_batch()
    for it in M:
        it['task'] = 'words' if 'word' in it else 'page'; it['images'] = [f for f in it['images'].values() if f]
    job('misc', M, ['Claude Opus'])
    with open(os.path.join(RD, 'kames_jobs.md'), 'w', encoding='utf-8') as f:
        f.write('# Kames reader jobs (J03, J10, J29)\n\nWritten by tools/transcription/kames_screens.py batches. One agent a line; '
                'each has Read and Write only. The outputs go to %s.\n\n| batch | model | items | images | prompt line |\n|---|---|---|---|---|\n'
                % os.path.join(RD, 'out'))
        for name, mdl, n_, ni, line in jobs: f.write('| %s | %s | %d | %d | %s |\n' % (name, mdl, n_, ni, line))
    print('jobs', len(jobs), collections.Counter(j[1] for j in jobs))
    for j in jobs: print(' ', j[0], j[1], j[2], j[3])


if __name__ == '__main__':
    step = sys.argv[1]
    if step == 'harris': harris()
    elif step == 'copies': copies()
    elif step == 'longs': longs()
    elif step == 'batches': batches()
