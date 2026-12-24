# The readings of the editions of Millar's lifetime, London 1787 and London 1790, where they differ from the text of
# millar-historical-view-1803 in Books I and II (with the dedication to Fox and the introduction).
# Usage: python3 -I tools/transcription/mhv_early.py cands   the collation and the batches for the first reading
#        python3 -I tools/transcription/mhv_early.py check   after the first reading: the batch for the check
#        python3 -I tools/transcription/mhv_early.py write   after the readings: editions/millar-historical-view-1803/layers/editions.json
# Witnesses (work/millar_view/ia/): E87 the ECCO film of London 1787; E90 the Toronto copy of London 1790, "The Second Edition"
# (another setting); for 1803, the BSB copy and the second copy of vols. I and II. Each part of a unit (the text and each note)
# is aligned word by word with the body of each witness (mil_collate.py: s and f one letter, accents dropped). A place is a
# candidate where 1787 or 1790 differs from the text in one to three words and the other early edition reads the same, reads the
# text, or is not aligned there. Candidates are sorted as in mro_r79.py (mil_collate.classify): OCR confusions are dropped; where
# only one early edition differs, its words must be words of the collection or period spellings. The other places are read on
# crops of the lines of 1787 and 1790 (and of the BSB copy of 1803 where its OCR lacks the text's reading),
# work/millar_view/early/img/, by Claude Sonnet (READ_EARLY_PROMPT_MHV.md); Claude Opus checks the readings that differ from the
# OCR and a sample of the others.
import collections, glob, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc

ROOT = mc.ROOT
W = os.path.join(ROOT, 'work', 'millar_view'); R = os.path.join(W, 'early')
ED = os.path.join(ROOT, 'editions', 'millar-historical-view-1803')
IA = os.path.join(W, 'ia')
EARLY = {'E87': ('bim_eighteenth-century_an-historical-view-of-th_millar-john_1787', 'bim_eighteenth-century_an-historical-view-of-th_millar-john_1787', 'img87', 'e87'),
         'E90': ('historicalviewof00milluoft', 'historicalviewof00milluoft', 'img90', 'e90')}
V03 = {('A', 'I'): ('10280980bsb', '10280980bsb'), ('A', 'II'): ('10280981bsb', '10280981bsb'),
       ('B', 'I'): ('dli41277', 'in.ernet.dli.2015.41277'), ('B', 'II'): ('historicalviewof02milluoft', 'historicalviewof02milluoft')}
DIVS = ('Ded', 'Int', 'I', 'Ic5', 'Ic14', 'II', 'IIc6', 'IIc7', 'IIc11')
PER = 40


OCRBAD = 'fltijbhrdmkcn'   # what the OCR of these films makes of a long s or of a ligature with it


def noise(a, b):
    """b (film, folded) differs from a (text, folded) only where a has an s, f, c or t (long s, ligatures ss, sh, st, si, ct) and b
    has one or two letters that the OCR makes of them, or lacks them."""
    ops = mc.ops_of(a, b)
    if not ops: return False
    for tag, i1, i2, j1, j2 in ops:
        x, y = a[i1:i2], b[j1:j2]
        if not (set(x) & set('fct')) or len(x) > 3: return False
        if len(y) > 3 or any(c not in OCRBAD for c in y): return False
    return True


LOOK = set('ceonuarilthbfjvyk')   # letters the OCR of these films takes for one another


def gap_ok(Wk, j1):
    """Where the film has no word for a word of the text: True if the OCR words on either side are neighbours on one line with
    the space of a word space between them (no word is printed there)."""
    if j1 <= 0 or j1 >= len(Wk.toks): return False
    a, b = Wk.toks[j1 - 1], Wk.toks[j1]
    la = (a[4], a[5], a[6]) if len(a) > 4 else (a[1], a[2], a[3])
    if (la[0], la[1]) != (b[1], b[2]) or b[3] - la[2] != 1: return False
    line = Wk.leaves[b[1]][2][b[2]]
    ba, bb = line[la[2]][1], line[b[3]][1]
    lh = max(1, sorted(w[1][3] - w[1][1] for w in line)[len(line) // 2])
    return bb[0] - ba[2] < 0.8 * lh


def weak(tt, wt, V, Wx, x1, x2):
    """A reading of one film only that is likely a fault of its OCR."""
    if not wt: return not gap_ok(Wx, x1)
    o = Wx.original(x1, x2)
    if re.search(r'[&@/\\*><%$|\]\[{}^~_]|[^\W\d_][\'’][^\W\d_]', o): return True
    if any(V.get(w, 0) == 0 for w in wt): return True
    if not tt: return len(wt[0]) == 1 and wt[0] not in mc.SMALL
    a, b = ''.join(tt), ''.join(wt)
    if mc.spelling(a, b): return False
    if noise(a, b): return True
    if (b in a or a in b) and abs(len(a) - len(b)) <= 2: return True
    ops = mc.ops_of(a, b)
    if len(ops) <= 2 and all(o[0] == 'replace' and set(a[o[1]:o[2]] + b[o[3]:o[4]]) <= LOOK and o[2] - o[1] <= 2 and o[4] - o[3] <= 2 for o in ops): return True
    return False


def lines_lost(Wk, j1, j2):
    """True if the OCR lost a line between the film words j1-1 and j2: two words that follow in the stream stand on lines of one
    leaf further apart than one line and a half."""
    pitch = getattr(Wk, 'pitch', None)
    if pitch is None:
        pitch = Wk.pitch = {}
        for lf, (_, _, lines) in enumerate(Wk.leaves):
            ys = [min(b[1] for _, b in l) for l in lines]
            d = sorted(y2 - y1 for y1, y2 in zip(ys, ys[1:]) if y2 > y1)
            if d: pitch[lf] = d[len(d) // 2]
    for j in range(max(1, j1), min(len(Wk.toks), j2 + 1)):
        a, b = Wk.toks[j - 1], Wk.toks[j]
        la = (a[4], a[5]) if len(a) > 4 else (a[1], a[2])
        if la[0] != b[1] or la[1] == b[2] or b[1] not in pitch: continue
        lines = Wk.leaves[b[1]][2]
        if min(x[1][1] for x in lines[b[2]]) - min(x[1][1] for x in lines[la[1]]) > 1.6 * pitch[b[1]]: return True
    return False


def long_ok(tt, wt, Wk, j1, j2, V, notewords):
    """A difference of four to twelve words that may be a revision: the film's words stand on one page, are words of the
    collection, hold no figure, and are not words of a nearby note (the notes of the film run into its text at the page foot)."""
    if len(tt) > 12 or len(wt) > 12: return False
    if len(tt) > len(wt) and lines_lost(Wk, j1, j2): return False
    if not wt: return gap_ok(Wk, j1)
    lv = {Wk.toks[j][1] for j in range(max(0, j1 - 1), min(len(Wk.toks), j2 + 1))}
    if len(lv) > 1: return False
    if re.search(r'\d', Wk.original(j1, j2)): return False
    if sum(V.get(w, 0) > 0 for w in wt) < 0.9 * len(wt): return False
    if any(' '.join(wt[i:i + 3]) in notewords for i in range(len(wt) - 2)): return False
    return True


def gap_lost(Wk, j1):
    """Where the film has no word for a word of the text: True if the OCR words on either side stand on one line with a gap of a
    word between them (the word is printed but the OCR lost it)."""
    if j1 <= 0 or j1 >= len(Wk.toks): return False
    a, b = Wk.toks[j1 - 1], Wk.toks[j1]
    la = (a[4], a[5], a[6]) if len(a) > 4 else (a[1], a[2], a[3])
    if (la[0], la[1]) != (b[1], b[2]) or b[3] - la[2] > 1: return False
    line = Wk.leaves[b[1]][2][b[2]]
    ba, bb = line[la[2]][1], line[b[3]][1]
    lh = max(1, sorted(w[1][3] - w[1][1] for w in line)[len(line) // 2])
    return bb[0] - ba[2] > 1.1 * lh


def witnesses(V):
    Ws = {k: mc.Witness(os.path.join(IA, f + '_djvu.xml'), item, os.path.join(W, d), p, vocab=V) for k, (f, item, d, p) in EARLY.items()}
    for (k, v), (f, item) in V03.items():
        Ws[k + v] = mc.Witness(os.path.join(IA, f + '_djvu.xml'), item, os.path.join(W, 'img'), f, vocab=V)
    return Ws


def collate():
    V = mc.vocabulary()
    Ws = witnesses(V)
    TX = json.load(open(os.path.join(ED, 'text.json'), encoding='utf-8'))
    units = [u for u in TX['units'] if u['div'] in DIVS]
    cands = []; big = []; share = collections.defaultdict(list)
    for ui, u in enumerate(units):
        vol = u['pages'][0]['vol']
        near = units[max(0, ui - 2):ui + 3]
        notewords = ' | '.join(' '.join(t[0] for t in mc.tokens(n['text'])) for x in near for n in x.get('notes', []))
        parts = [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
        for part, text in parts:
            tk = mc.tokens(text); T = [t[0] for t in tk]
            if len(T) < 6: continue
            al = {'E87': mc.align(T, Ws['E87']), 'E90': mc.align(T, Ws['E90']), 'A': mc.align(T, Ws['A' + vol]), 'B': mc.align(T, Ws['B' + vol])}
            for k in al: share[(part == 't', k)].append(al[k][0] if al[k] else 0)
            found = {}
            for k, o in (('E87', 'E90'), ('E90', 'E87')):
                if not al[k]: continue
                for tag, i1, i2, j1, j2 in al[k][1]:
                    if (i1, i2) in found: continue
                    r = mc.reading(al[o], i1, i2)
                    if r == '=': found[(i1, i2)] = (k, j1, j2, None, '=')
                    elif r == '?': found[(i1, i2)] = (k, j1, j2, None, '?')
                    elif Ws[k].words[j1:j2] == Ws[o].words[r[1]:r[2]]: found[(i1, i2)] = (k, j1, j2, (o, r[1], r[2]), 'same')
                    else: found[(i1, i2)] = (k, j1, j2, (o, r[1], r[2]), 'other')
            for (i1, i2), (k, j1, j2, other, how) in sorted(found.items()):
                Wk = Ws[k]
                tt = T[i1:i2]; wt = Wk.words[j1:j2]
                longer = len(tt) > 3 or len(wt) > 3
                if longer and not long_ok(tt, wt, Wk, j1, j2, V, notewords):
                    big.append({'unit': u['id'], 'part': part, 'text': text[tk[i1][1]:tk[i2 - 1][2]] if i2 > i1 else '', 'ocr': Wk.original(j1, j2), 'wit': k, 'other': how})
                    continue
                if i2 > i1: a, b = tk[i1][1], tk[i2 - 1][2]
                else: a = b = tk[i1 - 1][2] if i1 > 0 else 0
                rd = {}
                for kk in 'AB':
                    r = mc.reading(al[kk], i1, i2)
                    rd[kk] = r if isinstance(r, str) else ' '.join(Ws[kk + vol].words[r[1]:r[2]])
                same03 = any(rd[kk] == ' '.join(wt) for kk in 'AB')
                c = {'unit': u['id'], 'vol': vol, 'part': part, 'i1': i1, 'i2': i2, 'at': [a, b], 'text': text[a:b],
                     'before': text[tk[max(0, i1 - 3)][1]:tk[i1 - 1][2]] if i1 > 0 else '',
                     'after': text[tk[i2][1]:tk[min(len(tk), i2 + 3) - 1][2]] if i2 < len(tk) else '',
                     'wit': k, 'other': how, 'ocr': Wk.original(j1, j2), 'tt': tt, 'wt': wt, 'A03': rd['A'], 'B03': rd['B'], 'j': {k: [j1, j2]}}
                if other: c['j'][other[0]] = [other[1], other[2]]; c['ocr_other'] = Ws[other[0]].original(other[1], other[2])
                c['class'] = 'read' if longer else mc.classify(tt, wt, V, text[a:b], c['ocr'], part, i1, notewords, False, how != 'same')
                # the OCR of the 1803 copies has the same faults: it confirms a reading only where the reading is not a fault
                if same03 and c['class'] in ('no word', 'unrelated'): c['class'] = 'read'
                if c['class'] == 'read' and len(tt) > len(wt) and lines_lost(Wk, j1, j2) and (not other or lines_lost(Ws[other[0]], other[1], other[2])):
                    c['class'] = 'ocr (line lost)'
                if c['class'] == 'read' and how != 'same' and not same03 and not longer:
                    ws = [(Wk, j1, j2)] + ([(Ws[other[0]], other[1], other[2])] if other else [])
                    if all(weak(tt, Wx.words[x1:x2], V, Wx, x1, x2) for Wx, x1, x2 in ws): c['class'] = 'weak (one film)'
                if c['class'] == 'read' and how != 'same':
                    ws = [(Wk, j1, j2)] + ([(Ws[other[0]], other[1], other[2])] if other else [])
                    def bad(Wx, x1, x2):
                        o = Wx.original(x1, x2)
                        if not Wx.words[x1:x2]: return gap_lost(Wx, x1)
                        return noise(''.join(tt), ''.join(Wx.words[x1:x2])) or re.search(r'[^\W\d_][&@/\\*><%$|][^\W\d_]', o)
                    if all(bad(*w) for w in ws): c['class'] = 'ocr (s, ligatures, lost word)'
                c['_al'] = (part, T)
                cands.append(c)
    for key in sorted(share): print('text' if key[0] else 'notes', key[1], 'mean share', round(sum(share[key]) / len(share[key]), 3), len(share[key]))
    return cands, big, Ws, units


def crops_for(c, Ws, ctx=3, pages=False):
    """The crops of a candidate: the lines of 1787 and 1790 (and of the BSB copy of 1803 where its OCR lacks the text's reading);
    with pages, also the whole pages of 1787 and 1790 where the place stands (found from the nearest aligned words)."""
    parts = []; whole = []
    part, T = c.pop('_al')
    for k, lab in (('E87', '1787'), ('E90', '1790'), ('A', '1803')):
        if k == 'A' and c['A03'] in ('=', '?'): continue
        Wk = Ws[k + c['vol']] if k == 'A' else Ws[k]
        al = None
        if k in c['j']: j1, j2 = c['j'][k]
        else:
            al = mc.align(T, Wk)
            if not al: continue
            r = mc.reading(al, c['i1'], c['i2'])
            if isinstance(r, tuple): j1, j2 = r[1], r[2]
            else:
                got = mc.near(al, c['i1'], c['i2'], 3)
                if not got:
                    got = mc.near(al, c['i1'], c['i2'], 40)
                    if pages and got and k != 'A': whole.append((k, lab, Wk, Wk.place(got[0])[0][0]))
                    continue
                j1, j2 = got
        lo = max(0, j1 - ctx); hi = min(len(Wk.toks), max(j2, j1 + 1) + ctx)
        for lf, im in Wk.crop(range(lo, hi)):
            parts.append(('%s   %s   leaf %d' % (c['key'], lab, lf), im))
        c.setdefault('leaf', {})[k] = Wk.place(lo)[0][0]
        if pages and k != 'A': whole.append((k, lab, Wk, c['leaf'][k]))
    for k, lab, Wk, lf in whole:   # whole pages, one image each (work/millar_view/earlyn/pages/)
        fn = os.path.join(R2, 'pages', '%s_n%d.jpg' % (lab, lf))
        if not os.path.exists(fn): mc.stack([('%s   whole page, leaf %d' % (lab, lf), Wk.page(lf))], fn)
        c.setdefault('pages_img', []).append(fn)
        c.setdefault('leaf', {}).setdefault(k, lf)
    return parts


def cmd_cands():
    for d in ('img', 'in', 'out', 'in2', 'out2'): os.makedirs(os.path.join(R, d), exist_ok=True)
    cands, big, Ws, units = collate()
    for n, c in enumerate(cands): c['key'] = 'h%04d' % n
    print('candidates', len(cands), collections.Counter(c['class'] for c in cands))
    print(collections.Counter((c['wit'], c['other'], c['class'] == 'read') for c in cands))
    print('longer differences (not read)', len(big))
    toread = [c for c in cands if c['class'] == 'read']
    need = set()
    for c in toread:
        for k, (j1, j2) in c['j'].items():
            if k not in Ws: continue
            for i in range(max(0, j1 - 3), min(len(Ws[k].toks), max(j2, j1 + 1) + 3)): need.update((k, lf) for lf, _ in Ws[k].place(i))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda kl: Ws[kl[0]].image(kl[1]), sorted(need)))
    print('page images', len(need))
    for c in cands:
        if c['class'] != 'read': c.pop('_al', None); continue
        c['image'] = os.path.join(R, 'img', c['key'] + '.jpg')
        mc.stack(crops_for(c, Ws), c['image'])
    pn = {k: Ws[k].page_numbers() for k in EARLY}
    for c in toread:
        c['pages'] = {k: pn[k].get(c['leaf'][k]) for k in EARLY if k in c.get('leaf', {})}
    json.dump({'cands': cands, 'big': big}, open(os.path.join(R, 'cands.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs = []
    P = os.path.join(ROOT, 'tools', 'transcription', 'READ_EARLY_PROMPT_MHV.md')
    for b in range(0, len(toread), PER):
        n = b // PER
        items = [{'key': c['key'], 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'note', 'image': c['image'],
                  'before': c['before'], 'words': c['text'], 'after': c['after']} for c in toread[b:b + PER]]
        fin = os.path.join(R, 'in', 'b%02d.json' % n); fout = os.path.join(R, 'out', 'b%02d.json' % n)
        json.dump({'items': items}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'agent': n + 1, 'model': 'Claude Sonnet', 'items': len(items), 'in': fin, 'out': fout,
                     'prompt': 'Read %s and follow it. Read %s and write %s.' % (P, fin, fout)})
    json.dump(jobs, open(os.path.join(R, 'jobs_read.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('to read', len(toread), 'batches', len(jobs))


# ---------- round 2 (2026-12-24): the collation again with the lines the OCR marks as captions (most notes of 1787),
# work/millar_view/earlyn/
R2 = os.path.join(W, 'earlyn')
# round 1: places whose crop showed another passage, was cut, or lacked a print (the readers' notes); read again, with whole pages
R1FLAG = {'h0046', 'h0047', 'h0440', 'h0580', 'h1171', 'h1817', 'h2146', 'h2347', 'h2560', 'h2781', 'h3152', 'h3223', 'h3271', 'h3470',
          'h3910', 'h4317', 'h4533', 'h4539', 'h4779', 'h4780', 'h4781', 'h4784', 'h4896', 'h5237', 'h5238', 'h5239', 'h5475', 'h6305',
          'h6306', 'h6321', 'h7056', 'h7890', 'h7929', 'h8898', 'h8900', 'h9236', 'h9239', 'h9240'}
SAMPLE = 30
PRINTS = {'E87': '1787', 'E90': '1790'}


def round1():
    C = {c['key']: c for c in json.load(open(os.path.join(R, 'cands.json'), encoding='utf-8'))['cands']}
    rd = {}
    for f in sorted(glob.glob(os.path.join(R, 'out', 'b*.json'))):
        for x in json.load(open(f, encoding='utf-8'))['readings']: rd[x['key']] = x
    return C, rd


def valid(c, x):
    """The words at the place of each print, where the first reading stands: {E87: [...], E90: [...]}, or None."""
    if c['key'] in R1FLAG or not x: return None
    out = {}
    for k, y in PRINTS.items():
        if x.get('same' + y) not in ('yes', 'no') or not x.get('reads' + y): return None
        pt = mc.place_tokens(x['reads' + y], c['before'], c['text'], c['after'])
        if pt is None: return None
        out[k] = pt
    return out


def ocr_place(c, k):
    """The OCR words of print k at the place (folded), or None where its OCR is not aligned there."""
    if k == c['wit']: return c['wt']
    if c['other'] == '=': return c['tt']
    if c['other'] == 'same': return c['wt']
    if c['other'] == 'other': return [t[0] for t in mc.tokens(c.get('ocr_other', ''))]
    return None


def cmd_round2():
    for d in ('img', 'pages', 'in', 'out', 'check_in', 'check_out'): os.makedirs(os.path.join(R2, d), exist_ok=True)
    C1, rd1 = round1()
    cands, big, Ws, units = collate()
    for n, c in enumerate(cands): c['key'] = 'e%04d' % n
    print('candidates', len(cands), collections.Counter(c['class'] for c in cands))
    ix1 = {(c['unit'], c['part'], tuple(c['at']), c['text']): c for c in C1.values() if c['class'] == 'read'}
    used = set(); toread = []
    for c in cands:
        if c['class'] != 'read': c.pop('_al', None); continue
        o = ix1.get((c['unit'], c['part'], tuple(c['at']), c['text']))
        if o and o['before'] == c['before'] and o['after'] == c['after'] and valid(o, rd1.get(o['key'])) is not None:
            c['round1'] = o['key']; used.add(o['key']); c.pop('_al', None); continue
        if o: c['redo'] = o['key']; used.add(o['key'])
        toread.append(c)
    U = {u['id']: u for u in units}
    for k in sorted(R1FLAG - used):
        o = C1[k]; u = U[o['unit']]
        text = u['text'] if o['part'] == 't' else u['notes'][int(o['part'][1:])]['text']
        T = [t[0] for t in mc.tokens(text)]
        c = {x: o[x] for x in ('unit', 'vol', 'part', 'i1', 'i2', 'at', 'text', 'before', 'after', 'wit', 'other', 'ocr', 'tt', 'wt', 'A03', 'B03')}
        c.update({'key': 'e%04d' % len(cands), 'class': 'read', 'redo': k, 'j': {}, '_al': (o['part'], T)})
        cands.append(c); toread.append(c)
    print('round 1 readings kept', sum(1 for c in cands if c.get('round1')), 'to read', len(toread), '(again', sum(1 for c in toread if c.get('redo')), ')')
    need = set()
    for c in toread:
        for k, (j1, j2) in c['j'].items():
            if k not in Ws: continue
            for i in range(max(0, j1 - 5), min(len(Ws[k].toks), max(j2, j1 + 1) + 5)): need.update((k, lf) for lf, _ in Ws[k].place(i))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda kl: Ws[kl[0]].image(kl[1]), sorted(need)))
    for c in toread:
        c['image'] = os.path.join(R2, 'img', c['key'] + '.jpg')
        mc.stack(crops_for(c, Ws, ctx=5, pages=bool(c.get('redo')) or any(k not in c['j'] for k in PRINTS)), c['image'])
    pn = {k: Ws[k].page_numbers() for k in PRINTS}
    for c in toread: c['pages'] = {k: pn[k].get(c['leaf'][k]) for k in PRINTS if k in c.get('leaf', {})}
    # the check of round 1 (Claude Opus): every reading that gives a print other words than the text where its OCR does not
    # read them too, or that reads the text where both early prints' OCR agree on other words; a sample of 40 of the readings
    # that read the text where the OCR of one print alone differs (the reader may have followed the text), and of 30 of those
    # that the OCR confirms
    chk = []; totext = []; agree = []
    for k, x in sorted(rd1.items()):
        o = C1[k]; v = valid(o, x)
        if v is None: continue
        o['round2'] = 'kept' if k in used else 'round 1 only'
        t = ''.join(o['tt']); kind = 'agree'
        for p in PRINTS:
            r = ''.join(v[p]); q = ocr_place(o, p); q = None if q is None else ''.join(q)
            if r != t and r != q: kind = 'check'; break
            if r == t and q is not None and q != t: kind = 'check' if o['other'] in ('same', 'other') else ('to text' if kind == 'agree' else kind)
        {'check': chk, 'to text': totext, 'agree': agree}[kind].append(k)
    print('round 1: check', len(chk), 'read as the text against one OCR', len(totext), 'confirmed by the OCR', len(agree))
    random.seed(87); chk += random.sample(totext, min(40, len(totext))) + random.sample(agree, min(SAMPLE, len(agree)))
    items = [{'key': k, 'unit': C1[k]['unit'], 'where': 'text' if C1[k]['part'] == 't' else 'note', 'image': C1[k]['image'],
              'before': C1[k]['before'], 'words': C1[k]['text'], 'after': C1[k]['after'], 'reading1787': rd1[k]['reads1787'],
              'reading1790': rd1[k]['reads1790'], 'reader_note': rd1[k].get('note', '')} for k in sorted(chk)]
    json.dump({'cands': cands, 'big': big, 'round1_checked': sorted(chk)}, open(os.path.join(R2, 'cands.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs = []
    P = os.path.join(ROOT, 'tools', 'transcription')
    for b in range(0, len(toread), PER):
        n = b // PER
        its = [dict({'key': c['key'], 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'note', 'image': c['image'],
                     'before': c['before'], 'words': c['text'], 'after': c['after']}, **({'pages': c['pages_img']} if c.get('pages_img') else {}))
               for c in toread[b:b + PER]]
        fin = os.path.join(R2, 'in', 'b%02d.json' % n); fout = os.path.join(R2, 'out', 'b%02d.json' % n)
        json.dump({'items': its}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'job': 'historical view 1787 and 1790, read (round 2)', 'model': 'Claude Sonnet', 'items': len(its), 'in': fin, 'out': fout,
                     'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(P, 'READ_EARLY_PROMPT_MHV.md'), fin, fout)})
    for b in range(0, len(items), PER):
        n = b // PER
        fin = os.path.join(R2, 'check_in', 'c%02d.json' % n); fout = os.path.join(R2, 'check_out', 'c%02d.json' % n)
        json.dump({'items': items[b:b + PER]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'job': 'historical view 1787 and 1790, check of round 1', 'model': 'Claude Opus', 'items': len(items[b:b + PER]), 'in': fin, 'out': fout,
                     'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(P, 'CHECK_EARLY_PROMPT_MHV.md'), fin, fout)})
    json.dump(jobs, open(os.path.join(R2, 'jobs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('round 1 to check', len(items), 'jobs', [(j['model'], j['items']) for j in jobs])


if __name__ == '__main__':
    {'cands': cmd_cands, 'round2': cmd_round2}[sys.argv[1]]()
