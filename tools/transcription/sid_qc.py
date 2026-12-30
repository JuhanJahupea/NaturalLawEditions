# sid_qc.py: check the keyed text of Sidney's Discourses (TCP A60214, work/sidney/data.json from sid_data.py) against two witnesses:
# the Online Library of Liberty text (title 223, West's edition, which modernizes spelling, capitals and names) and the djvu OCR of
# the archive.org film of the 1698 print (bim_early-english-books-1641-1700_discourses-concerning-go_sidney-algernon_1698).
# Usage: python3 -I tools/transcription/sid_qc.py            -> work/sidney/qc/qc.json (the places), qc_report.json (counts)
#        python3 -I tools/transcription/sid_qc.py batches    -> also the crops and reader batches (work/sidney/qc/crops/, batch_NN.txt)
#
# Method. Words are compared folded: lower case, long s as s, apostrophes out, vv as w, accents out. Each section of the TCP text is
# aligned word by word with the same section of the OLL text (notes with notes; West's square brackets left out), and each unit with
# the OCR of the leaves it runs over. A TCP word that differs from the OLL word at its place and from the OCR word at its place is a
# place for the readers. A difference from the OLL text is West's modernization where the OCR reads as the TCP; a pair of words seen
# so (the TCP word and West's) three times or more is a known modernization, and is not sent where the OCR does not read the place.
# Word divisions do not count (West joins "any thing"). Not compared: punctuation, capitals, italics.
# The OCR is noisy (long s read as f, u as a). Where the OCR words at the place are nearer the TCP word than West's (a similarity of
# 0.75 or more, by difflib's ratio), the OCR is taken to read as the TCP, and the place is not sent.
# The TCP's illegible letters (<gap>, 20 in the text) are places for the readers too, with West's reading as a hint.
import collections, difflib, glob, html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

W = os.path.join(ROOT, 'work', 'sidney'); OUT = os.path.join(W, 'qc'); os.makedirs(OUT, exist_ok=True)
IA = 'bim_early-english-books-1641-1700_discourses-concerning-go_sidney-algernon_1698'
D = json.load(open(os.path.join(W, 'data.json')))
ROMAN = {'I': 1, 'II': 2, 'III': 3}


def norm(t):
    t = ''.join(c for c in unicodedata.normalize('NFKD', html.unescape(t)) if not unicodedata.combining(c))
    t = t.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'").replace("'", '').replace('vv', 'w')
    return t


def words(t):
    """[(folded word, start, end)] of a plain text."""
    out = []
    for m in re.finditer(r"[^\W_]+(?:['’][^\W_]+)*|&", t):
        w = re.sub(r'[^a-z0-9&]', '', norm(m.group())); e = m.end()
        if w.endswith('q') and t[e:e + 1] == ';': w += 'ue'; e += 1   # the abbreviation q; of the print
        if w: out.append((w, m.start(), e))
    return out


def plain_map(h):
    out, idx, i = [], [], 0
    pbs = []
    while i < len(h):
        if h.startswith('<span class="pb"', i):
            m = re.match(r'<span class="pb" data-pg="[^:]+:(\d+)"> p\. ([^<]*?) </span>', h[i:]); pbs.append((len(out), int(m.group(1)) - 1))
            i += m.end(); continue
        if h.startswith('<span class="para"></span>', i): out.append(' '); idx.append(i); i += 26; continue
        if h[i] == '<': i = h.index('>', i) + 1; continue
        if h[i] == '&':
            j = h.index(';', i); out.append(html.unescape(h[i:j + 1])); idx.append(i); i = j + 1; continue
        out.append(h[i]); idx.append(i); i += 1
    return ''.join(out), pbs


# ---------- the TCP text ----------
# tokens: (word, unit, part, start, end, leaf)
SEC = collections.OrderedDict()   # (chap, sec) -> {'t': [tokens], 'n': [tokens]}
UNITS = []
for s in D['sections']:
    if s['book'] not in ROMAN: continue
    key = (ROMAN[s['book']], int(s['chap']))
    d = SEC.setdefault(key, {'t': [], 'n': []})
    t, pbs = plain_map(s['html'])
    leaf0 = s['pages'][0]['leaf']; toks = []
    for w, a, b in words(t):
        lf = leaf0
        for off, l in pbs:
            if off <= a: lf = l
        toks.append((w, s['id'], 't', a, b, lf))
    d['t'] += toks
    ntoks = []
    leaves = sorted({p['leaf'] for p in s['pages']})
    for k, n in enumerate(s['notes']):
        nt, _ = plain_map(n['html'])
        ntoks += [(w, s['id'], 'n%d' % k, a, b, None) for w, a, b in words(nt)]
    d['n'] += ntoks
    UNITS.append((s, toks, ntoks, leaves))
TEXT = {s['id']: s for s in D['sections']}
UORDER = {s['id']: i for i, s in enumerate(D['sections'])}
PLAIN = {}
for s in D['sections']:
    PLAIN[(s['id'], 't')] = plain_map(s['html'])[0]
    for k, n in enumerate(s['notes']): PLAIN[(s['id'], 'n%d' % k)] = plain_map(n['html'])[0]

# ---------- the OLL text ----------
X = open(os.path.join(W, 'oll', 'Sidney_0019.xml'), encoding='ascii').read()
i0 = X.find('lf0019_div_025'); X = X[X.rfind('<div', 0, i0):X.find('<back')]


def strip_br(t):
    prev = None
    while prev != t:
        prev = t; t = re.sub(r'\[[^\[\]]*\]', ' ', t)
    return t


OSEC = {}; chap = 0
for part in re.split(r'(?=<div id="[^"]+" type="(?:chapter|section)">)', X):
    m = re.match(r'<div id="[^"]+" type="(chapter|section)">', part)
    if not m: continue
    if m.group(1) == 'chapter': chap += 1; continue
    lab = re.search(r'SECTION (\d+|I)\b', html.unescape(part[:2000]))
    key = (chap, 1 if lab.group(1) == 'I' else int(lab.group(1)))
    ns = re.findall(r'<note [^>]*>(.*?)</note>', part, re.S)
    body = re.sub(r'<note [^>]*>.*?</note>', ' ', part, flags=re.S)
    body = re.sub(r'<ref [^>]*>.*?</ref>', '', body, flags=re.S)
    body = re.sub(r'<label[^>]*>.*?</label>', ' ', body, flags=re.S)
    body = re.sub(r'<head[^>]*>.*?</head>', ' ', body, count=1, flags=re.S)
    body = strip_br(html.unescape(re.sub(r'<[^>]+>', ' ', body)))
    nt = ' '.join(strip_br(html.unescape(re.sub(r'<label[^>]*>.*?</label>', '', re.sub(r'<[^>]+(?<!label)>', ' ', n)))) for n in ns)
    nt = strip_br(html.unescape(re.sub(r'<[^>]+>', ' ', ' '.join(re.sub(r'<label[^>]*>.*?</label>', '', n) for n in ns))))
    OSEC[key] = {'t': [w for w, a, b in words(body)], 'n': [w for w, a, b in words(nt)], 'traw': body}

# ---------- the OCR of the film ----------
XO = open(os.path.join(W, 'ia1698', 'djvu.xml'), encoding='utf-8', errors='replace').read()
LEAF = []   # per leaf: [(word, raw, box, line)]; box (left, top, right, bottom) in the djvu page's own size
LSIZE = []
for o in re.findall(r'<OBJECT.*?</OBJECT>', XO, re.S):
    ws = []
    m = re.match(r'<OBJECT[^>]*width="(\d+)" height="(\d+)"', o); LSIZE.append((int(m.group(1)), int(m.group(2))))
    for ln_i, ln in enumerate(re.findall(r'<LINE[^>]*>(.*?)</LINE>', o, re.S)):
        if ln_i == 0 and re.search(r'(?i)discourses|concerning|govern', ln): continue   # the running head
        for e in re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)</WORD>', ln):
            raw = html.unescape(e[4])
            for w in re.findall(r'[a-z0-9&]+', norm(raw)):
                ws.append((w, raw, (int(e[0]), int(e[3]), int(e[2]), int(e[1])), ln_i))
    LEAF.append(ws)


def align(a, b):
    """{index in a: index in b} for words of a and b in matching runs, and the replace opcodes."""
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return sm.get_opcodes()


# per TCP token: the OLL reading and the OCR reading at its place ('=' same, None not aligned, else the other words)
oll_at = {}; ocr_at = {}; ocr_box = {}


DIVS = {}


def mark(tokens, other, store, boxes=None, ocrws=None):
    a = [t[0] for t in tokens]
    for op, i1, i2, j1, j2 in align(a, other):
        if op == 'equal':
            for k in range(i1, i2):
                store[id_(tokens[k])] = '='
                if boxes is not None: boxes[id_(tokens[k])] = (j1 + k - i1,)
            continue
        if op in ('replace',):
            x, y = a[i1:i2], other[j1:j2]
            same = ''.join(x) == ''.join(y)
            if max(i2 - i1, j2 - j1) > 6: continue   # a stretch out of step: not read
            for k in range(i1, i2):
                store[id_(tokens[k])] = '=' if same else ' '.join(y)
                if same: DIVS[(id(store), id_(tokens[k]))] = (len(x), len(y))   # the same letters, divided otherwise
                if boxes is not None: boxes[id_(tokens[k])] = tuple(range(j1, j2))


def id_(t): return (t[1], t[2], t[3])


for key, d in SEC.items():
    o = OSEC.get(key)
    if not o: print('no OLL section', key); continue
    mark(d['t'], o['t'], oll_at)
    mark(d['n'], o['n'], oll_at)

for s, toks, ntoks, leaves in UNITS:
    lo, hi = min(leaves), max(leaves)
    stream = []; src = []
    for lf in range(max(0, lo), min(len(LEAF), hi + 1)):
        for k, x in enumerate(LEAF[lf]): stream.append(x[0]); src.append((lf, k))
    if not stream: continue
    for tl in (toks, ntoks):
        if not tl: continue
        st = {}; bx = {}
        mark(tl, stream, st, bx)
        for k, v in st.items():
            ocr_at[k] = v
            if (id(st), k) in DIVS: DIVS[(id(ocr_at), k)] = DIVS.pop((id(st), k))
        for k, v in bx.items(): ocr_box[k] = [src[j] for j in v]

# ---------- the places ----------
pairs_conf = collections.Counter(); pairs_all = collections.Counter()
for key, d in SEC.items():
    for t in d['t'] + d['n']:
        o = oll_at.get(id_(t)); c = ocr_at.get(id_(t))
        if o not in (None, '='):
            pairs_all[(t[0], o)] += 1
            if c == '=': pairs_conf[(t[0], o)] += 1
MODERN = {p for p, n in pairs_conf.items() if n >= 3}
places = []; stats = collections.Counter()
for key, d in SEC.items():
    for t in d['t'] + d['n']:
        o = oll_at.get(id_(t)); c = ocr_at.get(id_(t))
        stats['words'] += 1
        if o == '=' or (o is None and (c == '=' or t[0].isdigit())):
            stats['TCP = OLL' if o == '=' else 'OLL not aligned, OCR = TCP or a number'] += 1
            continue
        if o is None:
            stats['OLL not aligned, OCR differs: sent'] += 1
            places.append({'unit': t[1], 'part': t[2], 'start': t[3], 'end': t[4], 'tcp': PLAIN[(t[1], t[2])][t[3]:t[4]], 'oll': None, 'ocr': c,
                           'box': ocr_box.get(id_(t))})
            continue
        if c == '=': stats['West changed, OCR = TCP'] += 1; continue
        if (t[0], o) in MODERN: stats['known modernization, OCR differs or not read'] += 1; continue
        if c is not None:
            cj = c.replace(' ', ''); oj = o.replace(' ', '')
            r_t = difflib.SequenceMatcher(None, t[0], cj).ratio(); r_o = difflib.SequenceMatcher(None, oj, cj).ratio()
            if r_t >= 0.75 and r_t > r_o: stats['OCR near the TCP, West changed: not sent'] += 1; continue
        if c is None: stats['OCR not aligned: sent'] += 1
        else: stats['OLL and OCR differ from TCP: sent'] += 1
        places.append({'unit': t[1], 'part': t[2], 'start': t[3], 'end': t[4], 'tcp': PLAIN[(t[1], t[2])][t[3]:t[4]], 'oll': o, 'ocr': c,
                       'box': ocr_box.get(id_(t))})
# word divisions: the TCP divides a word otherwise than both the OLL text and the OCR, which agree ("Potentior a" for "Potentiora")
for key, d in SEC.items():
    for t in d['t'] + d['n']:
        a = DIVS.get((id(oll_at), id_(t))); b = DIVS.get((id(ocr_at), id_(t)))
        if a and b and a == b and a[0] != a[1]:
            stats['word division: OLL and OCR agree against TCP: sent'] += 1
            places.append({'unit': t[1], 'part': t[2], 'start': t[3], 'end': t[4], 'tcp': PLAIN[(t[1], t[2])][t[3]:t[4]], 'oll': '(divided otherwise)',
                           'ocr': '(divided otherwise)', 'box': ocr_box.get(id_(t))})
places.sort(key=lambda p: (UORDER[p['unit']], p['part'], p['start']))
# neighbouring words of one part make one place
merged = []
for p in places:
    q = merged[-1] if merged else None
    if q and q['unit'] == p['unit'] and q['part'] == p['part'] and p['start'] - q['end'] <= 12:
        q['end'] = p['end']; q['tcp'] = PLAIN[(p['unit'], p['part'])][q['start']:q['end']]
        q['oll'] = (q['oll'] or '') + ' | ' + (p['oll'] or ''); q['ocr'] = (q['ocr'] or '—') + ' | ' + (p['ocr'] or '—')
        q['box'] = (q['box'] or []) + (p['box'] or [])
        continue
    merged.append(dict(p))
# the gaps
for v in D['vars']:
    if v['type'] != 'gap': continue
    s = TEXT[v['unit']]; h = s['html'] if v['part'] == 't' else s['notes'][int(v['part'][1:])]['html']
    t = plain_map(h)[0]; a = t.index('◊') if '◊' in t else None
    merged.append({'unit': v['unit'], 'part': v['part'], 'gap': v['id'], 'start': a, 'end': a + 1 if a is not None else None, 'tcp': '◊', 'oll': None, 'ocr': None, 'box': None})
# places found otherwise: (unit, part, the TCP words)
EXTRA = [('I.5.1', 't', 'Potentior a erant')]   # the 1704 TCP and the OLL text read "Potentiora erant"; the OCR does not read the line
for uid, part, w in EXTRA:
    t = PLAIN[(uid, part)]; a = t.index(w)
    merged.append({'unit': uid, 'part': part, 'start': a, 'end': a + len(w), 'tcp': w, 'oll': None, 'ocr': None, 'box': None})
for k, p in enumerate(merged, 1):
    p['id'] = 'Q%03d' % k
    t = PLAIN[(p['unit'], p['part'])]
    if p['start'] is not None: p['context'] = t[max(0, p['start'] - 80):p['start']] + '⟦' + t[p['start']:p['end']] + '⟧' + t[p['end']:p['end'] + 80]
json.dump(merged, open(os.path.join(OUT, 'qc.json'), 'w'), ensure_ascii=False, indent=1)
rep = {'stats': dict(stats), 'places': len(merged), 'modernizations known': len(MODERN),
       'top pairs West': [(a, b, n) for (a, b), n in pairs_all.most_common(60)]}
json.dump(rep, open(os.path.join(OUT, 'qc_report.json'), 'w'), ensure_ascii=False, indent=1)
print(dict(stats)); print('places', len(merged), 'known modernizations', len(MODERN))

# ---------- crops and reader batches ----------
# Each place gets a crop of the page image (archive.org, 1800 px wide) of its lines, with the words boxed in red where the OCR
# placed them; where the OCR did not place them, the crop covers the lines of the nearest placed words before and after.
# The places are read twice: by Claude Sonnet (all) and by Claude Opus (those where the OLL text and the OCR do not agree with each
# other, and the gaps). Batches of PER places and IMG images at most.
if 'batches' in sys.argv:
    import subprocess
    from PIL import Image, ImageDraw
    PER = 25; IMG = 25
    LV = os.path.join(OUT, 'leaves'); CR = os.path.join(OUT, 'crops'); BT = os.path.join(OUT, 'batches'); RO = os.path.join(OUT, 'out')
    for d_ in (LV, CR, BT, RO): os.makedirs(d_, exist_ok=True)
    TOK = collections.defaultdict(list)
    for key, d in SEC.items():
        for t in d['t'] + d['n']: TOK[(t[1], t[2])].append((t[3], t[4], ocr_box.get(id_(t)) or []))

    def boxes_of(p):
        tl = TOK[(p['unit'], p['part'])]
        own = [bx for a, b, bb in tl if a < p['end'] and b > p['start'] for bx in bb]
        if own: return own, own
        before = [bb for a, b, bb in tl if b <= p['start'] and bb and p['start'] - b < 300]
        after = [bb for a, b, bb in tl if a >= p['end'] and bb and a - p['end'] < 300]
        near = (before[-1] if before else []) + (after[0] if after else [])
        return [], near

    def leaf_img(lf):
        f = os.path.join(LV, 'n%d.jpg' % lf)
        if not os.path.exists(f):
            subprocess.run(['curl', '-sL', '--fail', '-o', f, 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (IA, lf)], check=True)
        return f

    def crop(p):
        own, near = boxes_of(p)
        if not near: return []
        out = []
        for lf in sorted({lf for lf, k in near}):
            bx = [LEAF[lf][k][2] for l2, k in near if l2 == lf]
            hi = [LEAF[lf][k][2] for l2, k in own if l2 == lf]
            im = Image.open(leaf_img(lf)).convert('RGB'); W_, H_ = im.size; sx = W_ / LSIZE[lf][0]; sy = H_ / LSIZE[lf][1]
            y0 = min(b[1] for b in bx) - 300; y1 = max(b[3] for b in bx) + 300
            dr = ImageDraw.Draw(im)
            for b in hi: dr.rectangle((b[0] * sx - 6, b[1] * sy - 6, b[2] * sx + 6, b[3] * sy + 6), outline=(220, 0, 0), width=4)
            c = im.crop((int(W_ * 0.02), max(0, int(y0 * sy)), int(W_ * 0.98), min(H_, int(y1 * sy))))
            f = os.path.join(CR, '%s%s.jpg' % (p['id'], '' if len(out) == 0 else chr(98 + len(out) - 1)))
            c.save(f, quality=85); out.append(f)
        return out

    def agree(p):   # the OLL text and the OCR agree with each other at the place
        if p.get('gap') or p['oll'] is None or p['ocr'] is None: return False
        return [x.replace(' ', '') for x in p['oll'].split(' | ')] == [x.replace(' ', '') for x in p['ocr'].split(' | ')]

    items = []
    for p in merged:
        if p['start'] is None: continue
        p['crops'] = crop(p)
        if not p['crops']:   # no placed word near: the page of the place (for a note, each page of the unit), in thirds
            s_ = TEXT[p['unit']]; leaves = [x['leaf'] for x in s_['pages']]
            if p['part'] == 't':
                t_, pbs_ = plain_map(s_['html']); lf_ = leaves[0]
                for off, l in pbs_:
                    if off <= p['start']: lf_ = l
                leaves = [lf_]
            for lf_ in leaves:
                im = Image.open(leaf_img(lf_)).convert('RGB'); W_, H_ = im.size
                for k3, (y0, y1) in enumerate(((0, 0.4), (0.3, 0.7), (0.6, 1.0))):
                    f = os.path.join(CR, '%s_n%d%s.jpg' % (p['id'], lf_, 'abc'[k3]))
                    im.crop((0, int(H_ * y0), W_, int(H_ * y1))).save(f, quality=85); p['crops'].append(f)
        p['class'] = 'A' if agree(p) else 'B'
        items.append(p)
    json.dump(merged, open(os.path.join(OUT, 'qc.json'), 'w'), ensure_ascii=False, indent=1)

    def batch_text(name, its):
        L = ['# Batch %s: %d places' % (name, len(its)), '']
        for p in its:
            where = 'text' if p['part'] == 't' else 'a note of the unit (marginal or foot note)'
            L.append('## %s' % p['id'])
            L.append('where: %s, %s; page %s' % (p['unit'], where, ', '.join(sorted({str(TEXT[p['unit']]['pages'][0]['printed'])}))))
            for f in p['crops']: L.append('image: %s' % f)
            if not p['crops']: L.append('image: none (find the place on the page image given below)')
            L.append('boxed: %s' % ('yes' if any(1 for _ in boxes_of(p)[0]) else 'no, find the words by the text around them'))
            ctx = p['context'].replace('\n', ' ')
            L.append('keyed: %s' % ctx)
            if p.get('gap'): L.append('question: the keyers could not read the letters marked ◊; read them.')
            L.append('')
        return '\n'.join(L)

    jobs = []
    groups = [('s', 'Claude Sonnet', items), ('o', 'Claude Opus', [p for p in items if p['class'] == 'B'])]
    for f_ in glob.glob(os.path.join(BT, 'qc*.txt')): os.remove(f_)
    for tag, model, its in groups:
        parts = [[]]   # PER places or IMG images a batch at most
        for p in its:
            if parts[-1] and (len(parts[-1]) >= PER or sum(len(q['crops']) for q in parts[-1]) + len(p['crops']) > IMG): parts.append([])
            parts[-1].append(p)
        for k, part in enumerate(parts):
            name = 'qc%s%02d' % (tag, k + 1)
            fin = os.path.join(BT, name + '.txt'); fout = os.path.join(RO, name + '.json')
            open(fin, 'w').write(batch_text(name, part))
            jobs.append({'task': 'Sidney 1698: read the places where the keyed text disagrees with both check witnesses (%s, %d places)' % (name, len(part)),
                         'model': model, 'batch': name, 'items': len(part), 'images': sum(len(p['crops']) for p in part),
                         'in': fin, 'out': fout,
                         'prompt': 'Read %s/tools/transcription/READ_PROMPT_SID.md and follow it. Input: %s. Output: %s.' % (ROOT, fin, fout)})
    json.dump(jobs, open(os.path.join(OUT, 'jobs_qc.json'), 'w'), ensure_ascii=False, indent=1)
    print('batches', len(jobs), collections.Counter(j['model'] for j in jobs), 'class', collections.Counter(p['class'] for p in items))
