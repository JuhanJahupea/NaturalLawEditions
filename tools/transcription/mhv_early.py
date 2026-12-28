# The readings of the editions of Millar's lifetime, London 1787 and London 1790, where they differ from the text of
# millar-historical-view-1803 in Books I and II (with the dedication to Fox and the introduction).
# Usage: python3 -I tools/transcription/mhv_early.py cands   the collation and the batches for the first reading
#        python3 -I tools/transcription/mhv_early.py round2  the second reading and the check of the first (work/millar_view/earlyn/)
#        python3 -I tools/transcription/mhv_early.py round3  the check of the second reading (work/millar_view/earlyn/round3/)
#        python3 -I tools/transcription/mhv_early.py write   after the readings: editions/millar-historical-view-1803/layers/changes-1787-1790.json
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


# ---------- round 3 (2026-12-28): Claude Opus checks the round 2 readings (Claude Sonnet); the places a print was not found are read
# on whole pages, the leaf and its neighbours (where a print had no crop, the leaves of the other print's page number)
R3 = os.path.join(R2, 'round3')
# round 2: slips its reader reported in its own file
R2FIX = {'e3204': {'reads1787': 'barbarous manners |of that age which occasioned its'},
         'e1828': {'reads1787': 'a regulation of this sort would naturally be'}}


def round2_readings():
    rd = {x['key']: x for f in sorted(glob.glob(os.path.join(R2, 'out', 'b*.json'))) for x in json.load(open(f, encoding='utf-8'))['readings']}
    for k, fx in R2FIX.items():
        rd[k].update(fx); rd[k]['note'] = (rd[k].get('note', '') + ' [corrected from the reader\'s own report]').strip()
    return rd


def cmd_round3():
    for d in ('in', 'out'): os.makedirs(os.path.join(R3, d), exist_ok=True)
    os.makedirs(os.path.join(R2, 'pages'), exist_ok=True)
    C2 = {c['key']: c for c in json.load(open(os.path.join(R2, 'cands.json'), encoding='utf-8'))['cands']}
    rd2 = round2_readings()
    V = mc.vocabulary(); Ws = witnesses(V)
    pn = {k: Ws[k].page_numbers() for k in PRINTS}
    inv = {k: collections.defaultdict(list) for k in PRINTS}
    for k in PRINTS:
        for lf, n in pn[k].items(): inv[k][n].append(lf)

    def page_file(k, lf):
        lab = PRINTS[k]; fn = os.path.join(R2, 'pages', '%s_n%d.jpg' % (lab, lf))
        if not os.path.exists(fn): mc.stack([('%s   whole page, leaf %d' % (lab, lf), Ws[k].page(lf))], fn)
        return fn
    items = []
    for k, x in sorted(rd2.items()):
        c = C2[k]
        it = {'key': k, 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'note', 'image': c['image'], 'before': c['before'],
              'words': c['text'], 'after': c['after'], 'reading1787': x.get('reads1787', ''), 'reading1790': x.get('reads1790', ''),
              'reader_note': x.get('note', '')}
        pages = list(c.get('pages_img', []))
        for p, y in PRINTS.items():
            if x.get('reads' + y) and x.get('same' + y) in ('yes', 'no'): continue
            lf = c.get('leaf', {}).get(p)
            if lf is None:
                o = 'E90' if p == 'E87' else 'E87'
                lo = c.get('leaf', {}).get(o)
                lf = None
                for d in (0, -1, 1, -2, 2, -3, 3):   # the leaf of the same page number, from the nearest leaf with a number
                    cand = inv[p].get(pn[o].get(lo + d), []) if lo is not None else []
                    if len(cand) == 1: lf = cand[0] - d; break
            if lf is None: continue
            for d in (-1, 0, 1):
                if 0 <= lf + d < len(Ws[p].leaves):
                    f = page_file(p, lf + d)
                    if f not in pages: pages.append(f)
        if pages: it['pages'] = pages
        items.append(it)
    jobs = []
    P = os.path.join(ROOT, 'tools', 'transcription', 'CHECK_EARLY_PROMPT_MHV.md')
    for b in range(0, len(items), PER):
        n = b // PER
        fin = os.path.join(R3, 'in', 'c%02d.json' % n); fout = os.path.join(R3, 'out', 'c%02d.json' % n)
        json.dump({'items': items[b:b + PER]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'job': 'historical view 1787 and 1790, check of round 2 and the places not found', 'model': 'Claude Opus',
                     'items': len(items[b:b + PER]), 'in': fin, 'out': fout, 'prompt': 'Read %s and follow it. Read %s and write %s.' % (P, fin, fout)})
    json.dump(jobs, open(os.path.join(R3, 'jobs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('round 3 items', len(items), 'with pages', sum(1 for i in items if i.get('pages')), [(j['model'], j['items']) for j in jobs])


# ---------- the layer: editions/millar-historical-view-1803/layers/changes-1787-1790.json (2026-12-28)
# The final reading of each print at each place: round 1 (early/out) where round 2 kept it, as the check of round 1 corrected it
# (earlyn/check_out); round 2 (earlyn/out, with R2FIX) as round 3 corrected it (earlyn/round3/out). A verdict "unsure" gives that print
# no reading; "absent" means the print lacks the sentence that holds the place. Four places round 3 could not see, read by Claude Opus
# on the leaves named (SELF). Each print's words at the place are compared with the text by their letters (capitals, accents,
# punctuation and word division aside).
SELF = {   # key: {print: (reading, leaf)}; None: the print lacks the sentence
    'e7341': {'E90': ('of the crown are invested, that of prosecuting public offences.', 472)},   # 1790 p. 451, as 1803
    'e9261': {'E87': (None, 573)}, 'e9264': {'E87': (None, 573)}, 'e9265': {'E87': (None, 573)},   # 1787 p. 558: the note ends at "Common Pleas."
}
LINK = 'https://archive.org/details/{item}/page/n{leaf}/mode/1up'
OLD_TITLE = 'reading of 1787 or 1790 (the card names the print)'   # the otherTitle of the layer (tools/convert_millar_view.py)


def final_places():
    C1, rd1 = round1()
    C2 = {c['key']: c for c in json.load(open(os.path.join(R2, 'cands.json'), encoding='utf-8'))['cands']}
    rd2 = round2_readings()
    chk1 = {x['key']: x for f in sorted(glob.glob(os.path.join(R2, 'check_out', 'c*.json'))) for x in json.load(open(f, encoding='utf-8'))['checks']}
    chk3 = {x['key']: x for f in sorted(glob.glob(os.path.join(R3, 'out', 'c*.json'))) for x in json.load(open(f, encoding='utf-8'))['checks']}
    redone = {c['redo'] for c in C2.values() if c.get('redo')}
    places = []; lost = []
    for src, C, rd, chk in (('r1', C1, rd1, chk1), ('r2', C2, rd2, chk3)):
        for k, x in sorted(rd.items()):
            c = C[k]
            if src == 'r1' and (k in redone or k in R1FLAG or valid(c, x) is None): continue
            got = {}
            for p, y in PRINTS.items():
                r = x.get('reads' + y) or ''; leaf = None; how = 'read'
                if not r or x.get('same' + y) not in ('yes', 'no'): r = None
                v = chk.get(k)
                if v:
                    vd = v.get('verdict' + y)
                    if vd == 'right' and x.get('reads' + y): r = x['reads' + y]   # the check confirms a reading its reader marked unsure
                    elif vd == 'corrected': r = v['reads' + y]; how = 'corrected'
                    elif vd == 'absent': r = ''; how = 'absent'
                    elif vd in ('unsure', 'none'): r = None
                if k in SELF and p in SELF[k]:
                    r, leaf = SELF[k][p]; how = 'self'
                    if r is None: r = ''; how = 'absent'
                if r is None: got[p] = None; continue
                if how == 'absent': got[p] = ('', 'absent', leaf); continue
                pt = mc.place_text(r, c['before'], c['text'], c['after'])
                if pt is None:   # the print words the stretch otherwise: the reading stands for the whole stretch
                    lost.append((k, y)); got[p] = (mc.join_lines(r), 'whole', leaf); continue
                got[p] = (pt, how, leaf)
            places.append((c, got))
    return places, lost


def cmd_write():
    places, lost = final_places()
    TX = json.load(open(os.path.join(ED, 'text.json'), encoding='utf-8'))
    U = {u['id']: u for u in TX['units']}
    V = mc.vocabulary(); Ws = witnesses(V)
    pn = {k: Ws[k].page_numbers() for k in PRINTS}
    als = {}

    def leaf_of(c, p):
        u = U[c['unit']]; text = u['text'] if c['part'] == 't' else u['notes'][int(c['part'][1:])]['text']
        key = (c['unit'], c['part'], p)
        if key not in als: als[key] = mc.align([t[0] for t in mc.tokens(text)], Ws[p])
        for w in (6, 20, 60):
            got = mc.near(als[key], c['i1'], c['i2'], w)
            if got: return Ws[p].place(got[0])[0][0]
        return (c.get('leaf') or {}).get(p)

    def where(p, lf):
        y = PRINTS[p]
        if lf is None: return y
        n = pn[p].get(lf)
        return '%s, p. %s' % (y, n) if n else '%s, leaf %d of the scan' % (y, lf)
    items = []; seen = set(); bad = []; stats = collections.Counter(); whole = []
    for c, got in places:
        u = U[c['unit']]; text = u['text'] if c['part'] == 't' else u['notes'][int(c['part'][1:])]['text']
        a, b = c['at']
        if text[a:b] != c['text']: bad.append(c['key']); continue
        diff = {}
        for p, g in got.items():
            if g is None: continue
            pt, how, lf = g
            if how not in ('absent', 'whole') and mc.letters(pt) == mc.letters(c['text']): continue
            diff[p] = (pt, how, lf if lf is not None else leaf_of(c, p))
        if not diff: continue
        nor = [PRINTS[p] for p in PRINTS if got.get(p) is None]
        # group the prints that read alike
        groups = collections.defaultdict(list)
        kind = lambda h: h if h in ('absent', 'whole') else 'words'
        for p, (pt, how, lf) in diff.items(): groups[(kind(how), mc.letters(pt) if how != 'absent' else '')].append(p)
        for (how, lt), ps in groups.items():
            absent = how == 'absent'
            ps = sorted(ps); pt = diff[ps[0]][0]; yy = ' and '.join(PRINTS[p] for p in ps)
            others = [PRINTS[p] for p in PRINTS if p not in ps and got.get(p) is not None and p not in diff]
            last = PRINTS[ps[-1]]
            if len(ps) == 2: when = 'after 1790'
            elif ps == ['E87'] and 'E90' in [p for p in PRINTS if p not in diff and got.get(p) is not None]: when = 'after 1787'
            elif ps == ['E87']: when = 'after 1787'
            else: when = 'in 1790 only'
            pages = '; '.join(where(p, diff[p][2]) for p in ps)
            has = 'have' if len(ps) > 1 else 'has'
            tail = ''
            if others: tail += ' %s reads as 1803.' % ' and '.join(others)
            if nor: tail += ' %s not read here.' % ' and '.join(nor)
            it = {'id': '', 'unit': c['unit'], 'placed': True}
            a2, b2 = a, b
            if how == 'whole':   # merged below with the stretches that overlap it
                T = mc.tokens(text); nb = len(mc.tokens(c['before'])); na = len(mc.tokens(c['after']))
                s0 = T[max(0, c['i1'] - nb)][1]; e0 = T[min(len(T), c['i2'] + na) - 1][2]
                whole.append({'unit': c['unit'], 'part': c['part'], 'a': s0, 'b': e0, 'ps': tuple(ps), 'reads': pt, 'pages': pages, 'tail': tail,
                              'when': when, 'yy': yy, 'link': LINK.format(item=EARLY[ps[0]][1], leaf=diff[ps[0]][2]) if diff[ps[0]][2] is not None else None})
                continue
            if absent:
                a2, b2 = mc.sentence(text, a, b)
                if when == 'in 1790 only': typ = 'not in 1790'
                else: typ = 'added ' + when
                it.update({'type': typ, 'content': 'Not in %s: the sentence is wanting (%s).%s' % (yy, pages, tail), 'passage': text[a2:b2], 'at': [[c['part'], a2, b2]]})
            elif b > a and pt:
                typ = 'changed ' + when if when != 'in 1790 only' else '1790 reads otherwise'
                it.update({'type': typ, 'content': '%s: %s (%s).%s' % (yy, pt, pages, tail), 'passage': c['text'], 'at': [[c['part'], a, b]], 'otherPassage': pt})
            elif b > a and re.fullmatch(r'\w{1,2}', c['text']) and a > 0 and text[a - 1] in "’'":   # Pasquier’s: the print has the bare word
                w0 = a - 1
                while w0 > 0 and text[w0 - 1].isalpha(): w0 -= 1
                typ = 'changed ' + when if when != 'in 1790 only' else '1790 reads otherwise'
                a2 = w0
                it.update({'type': typ, 'content': '%s: %s (%s).%s' % (yy, text[w0:a - 1], pages, tail), 'passage': text[w0:b], 'at': [[c['part'], w0, b]], 'otherPassage': text[w0:a - 1]})
            elif b > a:
                typ = 'added ' + when if when != 'in 1790 only' else 'not in 1790'
                it.update({'type': typ, 'content': 'Not in %s (%s).%s' % (yy, pages, tail), 'passage': c['text'], 'at': [[c['part'], a, b]]})
            else:
                typ = 'dropped ' + when if when != 'in 1790 only' else 'only in 1790'
                it.update({'type': typ, 'content': '%s %s these words here (%s).%s' % (yy, has, pages, tail), 'otherPassage': pt, 'otherReadings': [[c['part'], a, ' ' + pt]]})
            it['otherPages'] = pages
            p0 = ps[0]; lf = diff[p0][2]
            if lf is not None: it['otherLink'] = LINK.format(item=EARLY[p0][1], leaf=lf)
            key = (c['unit'], c['part'], a2, b2, typ, it.get('otherPassage'))
            if key in seen: continue
            seen.add(key); it['_o'] = (c['unit'], c['part'], a2); items.append(it); stats[typ] += 1
    # stretches a print words otherwise, beyond the place: one item for the stretches that overlap, the longest reading
    whole.sort(key=lambda w: (w['unit'], w['part'], w['ps'], w['a']))
    merged = []
    for w in whole:
        m = merged[-1] if merged else None
        same = m and (m['unit'], m['part'], m['ps']) == (w['unit'], w['part'], w['ps'])
        lm, lw = (mc.letters(m['reads']), mc.letters(w['reads'])) if same else ('', '')
        if same and (w['a'] < m['b'] or lw in lm or lm in lw):   # overlapping, or one reading holds the other: one passage
            m['b'] = max(m['b'], w['b'])
            if len(w['reads']) > len(m['reads']): m.update(reads=w['reads'], pages=w['pages'], link=w['link'], tail=w['tail'])
        else: merged.append(dict(w))
    for w in merged:
        u = U[w['unit']]; text = u['text'] if w['part'] == 't' else u['notes'][int(w['part'][1:])]['text']
        typ = 'changed ' + w['when'] if w['when'] != 'in 1790 only' else '1790 reads otherwise'
        it = {'id': '', 'unit': w['unit'], 'placed': True, 'type': typ,
              'content': '%s words this passage otherwise: %s (%s).%s' % (w['yy'], w['reads'], w['pages'], w['tail']),
              'passage': text[w['a']:w['b']], 'at': [[w['part'], w['a'], w['b']]], 'otherPassage': w['reads'], 'otherPages': w['pages']}
        if w['link']: it['otherLink'] = w['link']
        it['_o'] = (w['unit'], w['part'], w['a']); items.append(it); stats[typ + ' (a passage)'] += 1
    order = {u['id']: n for n, u in enumerate(TX['units'])}
    items.sort(key=lambda i: (order[i['_o'][0]], i['_o'][1], i['_o'][2]))
    # an item inside the stretch of a passage item of the same print says the same thing: dropped
    spans = [(i['unit'], i['at'][0][0], i['at'][0][1], i['at'][0][2], i['otherPages'].split(',')[0]) for i in items if i['content'].find(' words this passage otherwise') > 0]
    def inside(i):
        if ' words this passage otherwise' in i['content']: return False
        if i.get('at'): part, a, b = i['at'][0]
        else: part, a, _ = i['otherReadings'][0]; b = a
        return any(i['unit'] == s[0] and part == s[1] and s[2] <= a and b <= s[3] and i['otherPages'].split(',')[0] == s[4] for s in spans)
    # a passage item that overlaps a sentence the same print lacks (a verdict "absent" of the check) says less: dropped
    wanting = [(i['unit'], i['at'][0][0], i['at'][0][1], i['at'][0][2], i['otherPages'].split(',')[0]) for i in items if 'the sentence is wanting' in i['content']]
    def over(i):
        if ' words this passage otherwise' not in i['content']: return False
        part, a, b = i['at'][0]
        return any(i['unit'] == s[0] and part == s[1] and a < s[3] and s[2] < b and i['otherPages'].split(',')[0] == s[4] for s in wanting)
    gone = [i for i in items if inside(i) or over(i)]
    items = [i for i in items if not (inside(i) or over(i))]
    # an item of words that a passage item of the same print overlaps in part: an addition keeps the words outside the passage;
    # another item joins the passage, which then covers both
    def text_of(i):
        u = U[i['unit']]; part = i['at'][0][0]; return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']
    for P_ in [i for i in items if ' words this passage otherwise' in i['content']]:
        for W_ in [i for i in items if i.get('at') and i is not P_ and ' words this passage otherwise' not in i['content']]:
            if W_ in gone or (W_['unit'], W_['at'][0][0], W_['otherPages'].split(',')[0]) != (P_['unit'], P_['at'][0][0], P_['otherPages'].split(',')[0]): continue
            (_, pa, pb), (_, wa, wb) = P_['at'][0], W_['at'][0]
            if not (wa < pb and pa < wb): continue
            t = text_of(W_)
            if W_['type'].startswith('added'):
                a2, b2 = (pb, wb) if wb > pb else (wa, pa)
                while a2 < b2 and not t[a2].isalnum(): a2 += 1
                while b2 > a2 and not t[b2 - 1].isalnum(): b2 -= 1
                W_['at'] = [[W_['at'][0][0], a2, b2]]; W_['passage'] = t[a2:b2]
            else:
                a2, b2 = min(pa, wa), max(pb, wb)
                P_['at'] = [[P_['at'][0][0], a2, b2]]; P_['passage'] = t[a2:b2]; gone.append(W_)
    items = [i for i in items if i not in gone]
    sp = collections.defaultdict(list)
    for i in items:
        for p, a, b in i.get('at', []): sp[(i['unit'], p)].append((a, b))
    overlap = [(k, x, y) for k, v in sp.items() for x, y in zip(sorted(v), sorted(v)[1:]) if y[0] < x[1]]
    assert not overlap, overlap
    for n, it in enumerate(items, 1): it['id'] = 'c87.%04d' % n; it.pop('_o')
    L = {'format': 'nle-layer/1', 'edition': 'millar-historical-view-1803', 'layer': 'changes-1787-1790', 'kind': 'variants',
         'base': 'London 1803, the posthumous edition in four volumes (Phillips and Smith, Liberty Fund 2006)',
         'other': 'London 1787, the first edition, read on the ECCO film (archive.org %s), and London 1790, the second (%s)' % (EARLY['E87'][1], EARLY['E90'][1]),
         'description': ('The readings of the two editions of Millar\'s lifetime, London 1787 and London 1790, where their words or letters differ '
                         'from this text in the parts they share: the dedication to Fox, the introduction and Books I and II (volumes I and II of 1803). '
                         'Volumes III and IV were first printed in 1803. Found by a collation of the OCR of each print with this text, unit by unit and '
                         'note by note; places where the OCR of a print differs by one to three words and the difference is not an OCR confusion by '
                         'rule, and differences of four to twelve words that look like a revision (words of the collection, on one page of the print), '
                         'were read on the page images of both prints by Claude Sonnet '
                         'and checked by Claude Opus (every reading of the second round; of the first, every reading that differs from the OCR and a '
                         'sample of the others). The card names the prints that differ; a print the readers could not see at the place is named as '
                         'not read. Not compared: capitals, accents, punctuation, italics and word division. Not found: places where neither print\'s '
                         'OCR differs from the text, differences the OCR rules set aside as noise, and differences of more than twelve words. '
                         'Misprints of any print stay as printed. '
                         'tools/transcription/mhv_early.py.'),
         'items': items}
    with open(os.path.join(ED, 'layers', 'changes-1787-1790.json'), 'w', encoding='utf-8') as f:
        json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')
    # the marks in work/millar_view/data.json, for tools/check_edition.js (run after mhv_data.py, before convert_millar_view.py)
    PBT = json.load(open(os.path.join(ED, 'edition.json'), encoding='utf-8'))['viewer']['pageBreak']
    mc.mark_data(os.path.join(W, 'data.json'), items, OLD_TITLE, PBT)
    print('places', len(places), 'readings not usable', len(lost), lost[:20], 'offsets moved', bad)
    final = collections.Counter(i['type'] + (' (a passage)' if ' words this passage otherwise' in i['content'] else '') for i in items)
    print('items', len(items), dict(final), 'inside a passage item, dropped', len(gone))


if __name__ == '__main__':
    {'cands': cmd_cands, 'round2': cmd_round2, 'round3': cmd_round3, 'write': cmd_write}[sys.argv[1]]()
