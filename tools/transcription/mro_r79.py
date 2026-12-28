# The readings of London 1779 (the third edition, Millar's last revision) where they differ from the text of millar-ranks-1806.
# Usage: python3 -I tools/transcription/mro_r79.py cands   the collation and the batches for the first reading
#        python3 -I tools/transcription/mro_r79.py check   after the first reading: the batch for the check
#        python3 -I tools/transcription/mro_r79.py write   after the readings: editions/millar-ranks-1806/layers/edition-1779.json
# Witnesses (work/millar_ranks/ia/): A the ECCO film of London 1779; B the film of its reissue of 1781 (the same setting, another
# copy); C and D the two copies of 1806 (Mumbai, Google). Each part of a unit of the Ranks (the Introduction and chapters I-VI; the
# text and each note) is aligned word by word with the body of each witness (mil_collate.py: s and f one letter, accents dropped).
# A place is a candidate where A and B agree against the text in one to three words, or where one of them differs and the other
# is not aligned there (the OCR of these films loses whole lines). A candidate is dropped as an OCR confusion where the readings
# differ only in word division; where the film adds one or two letters that are no word (signatures, marks, specks), or words of a
# note (a note set inside the text); where the OCR word has a figure ("1s" for "is"); where it drops or misreads a long s (one f
# lost, or read as l, i, t: "kill" for "skill"); where it drops an accented letter; where the letters differ by a usual OCR
# confusion (c and e, n and u, h and li, ...) and the film's word is no word of the collection or a rare one; where the film's word
# is the text's word cut short and no word. The other places are read on the films: a crop of the lines of 1779 and of 1781 (and of
# the Mumbai copy of 1806 where its OCR does not have the text's reading), work/millar_ranks/r79/img/, by Claude Sonnet
# (READ79_PROMPT_MRO.md); Claude Opus checks the readings that differ from the OCR and a sample of the others (CHECK79_PROMPT_MRO.md).
import collections, difflib, glob, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc

ROOT = mc.ROOT
W = os.path.join(ROOT, 'work', 'millar_ranks'); R = os.path.join(W, 'r79')
ED = os.path.join(ROOT, 'editions', 'millar-ranks-1806')
IA = os.path.join(W, 'ia')
WIT = {'A': ('bim_eighteenth-century_the-origin-of-the-distin_millar-john_1779', 'r79'),
       'B': ('bim_eighteenth-century_the-origin-of-the-distin_millar-john_1781', 'r81'),
       'C': ('15221', 'm06'), 'D': ('origindistincti00craigoog', 'g06')}
ITEM = {'A': 'bim_eighteenth-century_the-origin-of-the-distin_millar-john_1779', 'B': 'bim_eighteenth-century_the-origin-of-the-distin_millar-john_1781',
        'C': 'india.history.resource.15221', 'D': 'origindistincti00craigoog'}
LINK79 = 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % ITEM['A']
RANKS = ('Int', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6')
HEADS = {'origin', 'rankf'}   # words of the running heads of 1779 (THE ORIGIN, OF RANKS)
PER = 40   # items per reader


def load_witnesses(V):
    return {k: mc.Witness(os.path.join(IA, f + '_djvu.xml'), ITEM[k], os.path.join(W, 'img' + p[1:]), p, vocab=V) for k, (f, p) in WIT.items()}


def collate():
    V = mc.vocabulary()
    Ws = load_witnesses(V)
    TX = json.load(open(os.path.join(ED, 'text.json'), encoding='utf-8'))
    units = [u for u in TX['units'] if u['div'] in RANKS]
    cands = []; big = []; share = collections.defaultdict(list)
    for ui, u in enumerate(units):
        near = units[max(0, ui - 2):ui + 3]
        notewords = ' | '.join(' '.join(t[0] for t in mc.tokens(n['text'])) for x in near for n in x.get('notes', []))
        parts = [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
        for part, text in parts:
            tk = mc.tokens(text); T = [t[0] for t in tk]
            if len(T) < 6: continue
            al = {k: mc.align(T, Ws[k]) for k in Ws}
            for k in al: share[(part == 't', k)].append(al[k][0] if al[k] else 0)
            found = {}
            for k, o in (('A', 'B'), ('B', 'A')):
                if not al[k]: continue
                for tag, i1, i2, j1, j2 in al[k][1]:
                    if (i1, i2) in found: continue
                    r = mc.reading(al[o], i1, i2)
                    if r == '=': continue   # the other film reads the text: an OCR slip of one
                    if r == '?': found[(i1, i2)] = (k, j1, j2, None)
                    elif Ws[k].words[j1:j2] == Ws[o].words[r[1]:r[2]]: found[(i1, i2)] = (k, j1, j2, (o, r[1], r[2]))
            for (i1, i2), (k, j1, j2, other) in sorted(found.items()):
                if k == 'B' and other: continue   # an agreement is taken from A
                Wk = Ws[k]
                tt = T[i1:i2]; wt = Wk.words[j1:j2]
                if len(tt) > 3 or len(wt) > 3:
                    big.append({'unit': u['id'], 'part': part, 'text': text[tk[i1][1]:tk[i2 - 1][2]] if i2 > i1 else '', 'ocr': Wk.original(j1, j2), 'films': 'AB' if other else k})
                    continue
                if i2 > i1: a, b = tk[i1][1], tk[i2 - 1][2]
                else: a = b = tk[i1 - 1][2] if i1 > 0 else 0
                rd = {}
                for kk in 'CD':
                    r = mc.reading(al[kk], i1, i2)
                    rd[kk] = r if isinstance(r, str) else ' '.join(Ws[kk].words[r[1]:r[2]])
                same06 = any(rd[kk] == ' '.join(wt) for kk in 'CD')
                c = {'unit': u['id'], 'part': part, 'i1': i1, 'i2': i2, 'at': [a, b], 'text': text[a:b],
                     'before': text[tk[max(0, i1 - 3)][1]:tk[i1 - 1][2]] if i1 > 0 else '',
                     'after': text[tk[i2][1]:tk[min(len(tk), i2 + 3) - 1][2]] if i2 < len(tk) else '',
                     'films': 'AB' if other else k, 'ocr': Wk.original(j1, j2), 'tt': tt, 'wt': wt, 'C': rd['C'], 'D': rd['D'],
                     'j': {k: [j1, j2]}}
                if other: c['j'][other[0]] = [other[1], other[2]]
                c['class'] = mc.classify(tt, wt, V, text[a:b], c['ocr'], part, i1, notewords, same06, not other, HEADS)
                c['_al'] = (part, T)
                cands.append(c)
    for key in sorted(share): print('text' if key[0] else 'notes', key[1], 'mean share', round(sum(share[key]) / len(share[key]), 3), len(share[key]))
    return cands, big, Ws, units


CTX = 3   # words of context on either side in a crop (5 from the second round)
OFF = {}  # leaf of 1779 - leaf of 1781 for one page (set in round 2)


def spans_for(c, Ws, ctx=CTX):
    """The lines to crop for a candidate: [(witness, label, [(leaf, first line, last line)])]. From the second round, where
    1779 is not aligned at the place, its lines are those that match the lines of 1781 (the same setting)."""
    out = []
    part, T = c['_al']
    for k, lab in (('A', '1779'), ('B', '1781'), ('C', '1806')):
        if k == 'C' and c['C'] == '=': continue
        if k in c['j']: j1, j2 = c['j'][k]
        else:
            al = mc.align(T, Ws[k])
            r = mc.reading(al, c['i1'], c['i2']) if al else '?'
            if isinstance(r, tuple): j1, j2 = r[1], r[2]
            else:
                got = mc.near(al, c['i1'], c['i2'], 3) if al else None
                if not got: out.append((k, lab, None)); continue
                j1, j2 = got
        lo = max(0, j1 - ctx); hi = min(len(Ws[k].toks), max(j2, j1 + 1) + ctx)
        out.append((k, lab, Ws[k].lines_of(range(lo, hi))))
    if ctx > CTX:
        sp = {k: v for k, _, v in out}
        if sp.get('A') is None and sp.get('B'):
            m = mc.match_lines(Ws['B'], sp['B'], Ws['A'], OFF.get('BA', 0))
            out = [(k, lab, m if k == 'A' and m else v) for k, lab, v in out]
    return [(k, lab, v) for k, lab, v in out if v]


def crops_for(c, Ws, units, ctx=CTX, pages=False):
    """The crops of a candidate: the lines of each film (and of the Mumbai copy where its OCR lacks the text's reading); with
    pages, also the whole pages of 1779 (or of 1781 where 1779 has none) where the place stands."""
    parts = []
    sp = spans_for(c, Ws, ctx)
    c.pop('_al')
    for k, lab, spans in sp:
        for lf, im in Ws[k].crop(None, spans=spans):
            parts.append(('%s   %s   leaf %d' % (c['key'], lab, lf), im))
    c['crop'] = {k: spans for k, _, spans in sp}
    if pages:   # whole pages, one image each (work/millar_ranks/r79n/pages/)
        k = 'A' if 'A' in c['crop'] else ('B' if 'B' in c['crop'] else None)
        if k:
            lab = {'A': '1779', 'B': '1781'}[k]
            c['pages'] = []
            for lf in sorted({x[0] for x in c['crop'][k]}):
                fn = os.path.join(R2, 'pages', '%s_n%d.jpg' % (lab, lf))
                if not os.path.exists(fn): mc.stack([('%s   whole page, leaf %d' % (lab, lf), Ws[k].page(lf))], fn)
                c['pages'].append(fn)
    return parts


def cmd_cands():
    for d in ('img', 'in', 'out', 'in2', 'out2'): os.makedirs(os.path.join(R, d), exist_ok=True)
    cands, big, Ws, units = collate()
    for n, c in enumerate(cands): c['key'] = 'r%03d' % n
    print('candidates', len(cands), collections.Counter(c['class'] for c in cands), collections.Counter(c['films'] for c in cands))
    print('longer differences (not read)', len(big))
    pn = Ws['A'].page_numbers()
    toread = [c for c in cands if c['class'] == 'read']
    need = set()
    for c in toread:
        for k, (j1, j2) in c['j'].items():
            for i in range(max(0, j1 - 3), min(len(Ws[k].toks), max(j2, j1 + 1) + 3)): need.update((k, lf) for lf, _ in Ws[k].place(i))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda kl: Ws[kl[0]].image(kl[1]), sorted(need)))
    print('page images', len(need))
    for c in cands:
        if c['class'] != 'read': c.pop('_al', None); continue
        parts = crops_for(c, Ws, units)
        c['image'] = os.path.join(R, 'img', c['key'] + '.jpg')
        mc.stack(parts, c['image'])
        k = 'A' if 'A' in c['j'] else None
        if k:
            c['leaf79'] = Ws['A'].place(c['j']['A'][0] if c['j']['A'][1] > c['j']['A'][0] else max(0, c['j']['A'][0] - 1))[0][0]
            c['page79'] = pn.get(c['leaf79'])
    json.dump({'cands': cands, 'big': big}, open(os.path.join(R, 'cands.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs = []
    for b in range(0, len(toread), PER):
        n = b // PER
        items = [{'key': c['key'], 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'note', 'image': c['image'],
                  'before': c['before'], 'words': c['text'], 'after': c['after']} for c in toread[b:b + PER]]
        fin = os.path.join(R, 'in', 'b%02d.json' % n); fout = os.path.join(R, 'out', 'b%02d.json' % n)
        json.dump({'items': items}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'agent': n + 1, 'model': 'Claude Sonnet', 'items': len(items), 'in': fin, 'out': fout,
                     'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(ROOT, 'tools', 'transcription', 'READ79_PROMPT_MRO.md'), fin, fout)})
    json.dump(jobs, open(os.path.join(R, 'jobs_read.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('to read', len(toread), 'batches', len(jobs))


# ---------- round 2 (2026-12-24): the collation again with the lines the OCR marks as captions (most notes), work/millar_ranks/r79n/
R2 = os.path.join(W, 'r79n')
# round 1: places whose crop showed another passage, was cut, or lacked 1779 (the readers' notes); they are read again, with the
# whole page
R1FLAG = {'r002', 'r215', 'r223', 'r227', 'r267', 'r270', 'r271', 'r272', 'r273', 'r274', 'r388', 'r425', 'r477', 'r479', 'r501',
          'r101', 'r119', 'r178'}
# round 1: slips the readers reported in their own readings
R1FIX = {'r128': 'the | comforts and conveniences of life, and', 'r163': 'for all her houshold are cloathed | “ with'}
SAMPLE = 30


def round1():
    C = {c['key']: c for c in json.load(open(os.path.join(R, 'cands.json'), encoding='utf-8'))['cands']}
    rd = {}
    for f in sorted(glob.glob(os.path.join(R, 'out', 'b*.json'))):
        for x in json.load(open(f, encoding='utf-8'))['readings']: rd[x['key']] = x
    for k, t in R1FIX.items(): rd[k]['reads'] = t; rd[k]['note'] = (rd[k].get('note', '') + ' [reads corrected from the reader\'s own report]').strip()
    return C, rd


def valid(c, x):
    """A first reading that stands: the reader found the stretch on a right crop."""
    if c['key'] in R1FLAG or not x or not x.get('reads') or x.get('same') not in ('yes', 'no'): return None
    return mc.place_tokens(x['reads'], c['before'], c['text'], c['after'])


def cmd_round2():
    for d in ('img', 'pages', 'in', 'out', 'check_in', 'check_out'): os.makedirs(os.path.join(R2, d), exist_ok=True)
    C1, rd1 = round1()
    cands, big, Ws, units = collate()
    OFF['BA'] = mc.leaf_offset(Ws['B'], Ws['A'])
    for n, c in enumerate(cands): c['key'] = 'n%03d' % n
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
    # places of round 1 flagged and no longer candidates: read again where the collation now stands
    U = {u['id']: u for u in units}
    for k in sorted(R1FLAG - used):
        o = C1[k]; u = U[o['unit']]
        text = u['text'] if o['part'] == 't' else u['notes'][int(o['part'][1:])]['text']
        T = [t[0] for t in mc.tokens(text)]
        c = {x: o[x] for x in ('unit', 'part', 'i1', 'i2', 'at', 'text', 'before', 'after', 'films', 'ocr', 'tt', 'wt', 'C', 'D')}
        c.update({'key': 'n%03d' % len(cands), 'class': 'read', 'redo': k, 'j': {}, '_al': (o['part'], T)})
        cands.append(c); toread.append(c)
    print('round 1 readings kept', sum(1 for c in cands if c.get('round1')), 'to read', len(toread), '(again', sum(1 for c in toread if c.get('redo')), ')')
    for c in toread:
        c['image'] = os.path.join(R2, 'img', c['key'] + '.jpg')
        mc.stack(crops_for(c, Ws, units, ctx=5, pages=bool(c.get('redo') in R1FLAG or not c['j'].get('A'))), c['image'])
    pn = Ws['A'].page_numbers()
    for c in toread:
        if c['crop'].get('A'): c['leaf79'] = c['crop']['A'][0][0]; c['page79'] = pn.get(c['leaf79'])
    # the check of round 1 (Claude Opus): the readings whose words at the place differ from the OCR of the films, the corrected
    # slips, and a sample of the others
    chk = []; agree = []
    for k, x in sorted(rd1.items()):
        o = C1[k]; pt = valid(o, x)
        if pt is None: continue
        o['round2'] = 'kept' if k in used else 'round 1 only'
        if ''.join(pt) != ''.join(o['wt']) or k in R1FIX: chk.append(k)
        else: agree.append(k)
    random.seed(79); chk += random.sample(agree, min(SAMPLE, len(agree)))
    items = [{'key': k, 'unit': C1[k]['unit'], 'where': 'text' if C1[k]['part'] == 't' else 'note', 'image': C1[k]['image'],
              'before': C1[k]['before'], 'words': C1[k]['text'], 'after': C1[k]['after'], 'reading': rd1[k]['reads'],
              'reader_note': rd1[k].get('note', '')} for k in sorted(chk)]
    json.dump({'cands': cands, 'big': big, 'round1_checked': sorted(chk)}, open(os.path.join(R2, 'cands.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs = []
    P = os.path.join(ROOT, 'tools', 'transcription')
    for b in range(0, len(toread), PER):
        n = b // PER
        its = [dict({'key': c['key'], 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'note', 'image': c['image'],
                     'before': c['before'], 'words': c['text'], 'after': c['after']}, **({'pages': c['pages']} if c.get('pages') else {}))
               for c in toread[b:b + PER]]
        fin = os.path.join(R2, 'in', 'b%02d.json' % n); fout = os.path.join(R2, 'out', 'b%02d.json' % n)
        json.dump({'items': its}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'job': 'ranks 1779, read (round 2)', 'model': 'Claude Sonnet', 'items': len(its), 'in': fin, 'out': fout,
                     'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(P, 'READ79_PROMPT_MRO.md'), fin, fout)})
    for b in range(0, len(items), PER):
        n = b // PER
        fin = os.path.join(R2, 'check_in', 'c%02d.json' % n); fout = os.path.join(R2, 'check_out', 'c%02d.json' % n)
        json.dump({'items': items[b:b + PER]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'job': 'ranks 1779, check of round 1', 'model': 'Claude Opus', 'items': len(items[b:b + PER]), 'in': fin, 'out': fout,
                     'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(P, 'CHECK79_PROMPT_MRO.md'), fin, fout)})
    json.dump(jobs, open(os.path.join(R2, 'jobs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('round 1 to check', len(items), 'jobs', [(j['model'], j['items']) for j in jobs])


# ---------- round 3 (2026-12-28): Claude Opus checks the round 2 readings (Claude Sonnet), and reads on whole pages (the leaf
# and its neighbours, 1779 and 1781) the places not found and the one place the round 1 check left unsure (r509)
R3 = os.path.join(R2, 'round3')


def page_file(Wk, lab, lf):
    fn = os.path.join(R2, 'pages', '%s_n%d.jpg' % (lab, lf))
    if not os.path.exists(fn): mc.stack([('%s   whole page, leaf %d' % (lab, lf), Wk.page(lf))], fn)
    return fn


def cmd_round3():
    for d in ('in', 'out'): os.makedirs(os.path.join(R3, d), exist_ok=True)
    C1, rd1 = round1()
    C2 = {c['key']: c for c in json.load(open(os.path.join(R2, 'cands.json'), encoding='utf-8'))['cands']}
    rd2 = {x['key']: x for f in sorted(glob.glob(os.path.join(R2, 'out', 'b*.json'))) for x in json.load(open(f, encoding='utf-8'))['readings']}
    chk1 = {x['key']: x for f in sorted(glob.glob(os.path.join(R2, 'check_out', 'c*.json'))) for x in json.load(open(f, encoding='utf-8'))['checks']}
    V = mc.vocabulary(); Ws = load_witnesses(V)
    off = mc.leaf_offset(Ws['A'], Ws['B'])
    items = []

    def whole(lf):
        out = []
        for d in (-1, 0, 1):
            if 0 <= lf + d < len(Ws['A'].leaves): out.append(page_file(Ws['A'], '1779', lf + d))
        if 0 <= lf + off < len(Ws['B'].leaves): out.append(page_file(Ws['B'], '1781', lf + off))
        return out
    for k, x in sorted(rd2.items()):
        c = C2[k]
        it = {'key': k, 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'note', 'image': c['image'], 'before': c['before'],
              'words': c['text'], 'after': c['after'], 'reading': x.get('reads', ''), 'reader_note': x.get('note', '')}
        pages = list(c.get('pages', []))
        if not x.get('reads') or x.get('same') not in ('yes', 'no'):
            lf = c.get('leaf79') or (c['crop']['A'][0][0] if c.get('crop', {}).get('A') else None)
            if lf is not None: pages = [p for p in whole(lf) if p not in pages] + pages
        if pages: it['pages'] = pages
        items.append(it)
    for k, x in sorted(chk1.items()):
        if x['verdict'] != 'unsure': continue
        c = C1[k]
        it = {'key': k, 'unit': c['unit'], 'where': 'text' if c['part'] == 't' else 'note', 'image': c['image'], 'before': c['before'],
              'words': c['text'], 'after': c['after'], 'reading': rd1[k]['reads'], 'reader_note': (rd1[k].get('note', '') + ' / check: ' + x.get('note', '')).strip(' /')}
        if c.get('leaf79') is not None: it['pages'] = whole(c['leaf79'])
        items.append(it)
    fin = os.path.join(R3, 'in', 'c00.json'); fout = os.path.join(R3, 'out', 'c00.json')
    json.dump({'items': items}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs = [{'job': 'ranks 1779, check of round 2 and the places not found', 'model': 'Claude Opus', 'items': len(items), 'in': fin, 'out': fout,
             'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(ROOT, 'tools', 'transcription', 'CHECK79_PROMPT_MRO.md'), fin, fout)}]
    json.dump(jobs, open(os.path.join(R3, 'jobs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('round 3 items', len(items), 'with pages', sum(1 for i in items if i.get('pages')))


# ---------- the layer: editions/millar-ranks-1806/layers/changes-1779.json (2026-12-28)
# The final reading of each place: round 1 (r79/out, with R1FIX), as its check corrected it (r79n/check_out); round 2 (r79n/out)
# for the places read again or new, as round 3 corrected it (r79n/round3/out; r509 of round 1 too). A reading the check left
# unsure gives nothing. Where the letters of 1779 at the place differ from the text (capitals, accents, long s, punctuation and word
# division aside), one item: "changed after 1779" (other words), "added after 1779" (1779 has not the words of 1806), "dropped
# after 1779" (1779 has words more, struck through at their place). The page of 1779 is that of the leaf the place stands on.
OLD_TITLE = 'reading of 1779'   # the otherTitle of the layer (tools/convert_millar_ranks.py), the title of its spans d58 in data.json
LEAF_FIX = {'n407': 343}   # round 3: the note stands on leaf 343, not on the leaf of the crop
DIVIDED = {'r261'}         # the reader's note: "en|creased", the word divided at the line end with no hyphen visible
# Places of the classes not sent to the readers (no word, letters, unrelated, note in the text, cut short) that may hold a reading:
# read by Claude Opus on the 1779 images (2026-12-28), key -> the words of 1779 where the text has the place's words. Seen and
# the same as the text: n088 (e-|conomy), n320 (no "be"). Left unread, the type broken: n015 (pudicitia), n019 (inter).
SELF = {'n017': 'irritationibus', 'n020': 'hoc', 'n047': 'faeta', 'n093': 'pastorage', 'n140': 'Divitiis',
        'n310': 'inferiour military', 'n399': 'the'}


def checks(folder):
    return {x['key']: x for f in sorted(glob.glob(os.path.join(folder, 'c*.json'))) for x in json.load(open(f, encoding='utf-8'))['checks']}


def final_places():
    C1, rd1 = round1()
    C2 = {c['key']: c for c in json.load(open(os.path.join(R2, 'cands.json'), encoding='utf-8'))['cands']}
    rd2 = {x['key']: dict(x) for f in sorted(glob.glob(os.path.join(R2, 'out', 'b*.json'))) for x in json.load(open(f, encoding='utf-8'))['readings']}
    for rd, chk in ((rd1, checks(os.path.join(R2, 'check_out'))), (rd1, {k: v for k, v in checks(os.path.join(R3, 'out')).items() if k in rd1}),
                    (rd2, {k: v for k, v in checks(os.path.join(R3, 'out')).items() if k in rd2})):
        for k, x in chk.items():
            if x['verdict'] == 'corrected': rd[k] = dict(rd[k], reads=x['reads'], checked='corrected')
            elif x['verdict'] == 'absent': rd[k] = dict(rd[k], reads=None, absent=True, checked='absent')
            elif x['verdict'] == 'unsure': rd[k] = dict(rd[k], reads='', checked='unsure')
            else: rd[k] = dict(rd[k], checked='right')
    for k, w in SELF.items():
        c = C2[k]; rd2[k] = {'key': k, 'reads': ' '.join(x for x in (c['before'], w, c['after']) if x), 'checked': 'self'}
    redone = {c['redo'] for c in C2.values() if c.get('redo')}
    out = []; lost = []
    for src, C, rd in (('r1', C1, rd1), ('r2', C2, rd2)):
        for k, x in sorted(rd.items()):
            if src == 'r1' and k in redone: continue
            c = C[k]
            if x.get('absent'): out.append((c, '', x)); continue
            pt = mc.place_text(x['reads'], c['before'], c['text'], c['after'], k in DIVIDED) if x.get('reads') else None
            if pt is None: lost.append(k); continue
            out.append((c, pt, x))
    return out, lost


def cmd_write():
    places, lost = final_places()
    TX = json.load(open(os.path.join(ED, 'text.json'), encoding='utf-8'))
    U = {u['id']: u for u in TX['units']}
    V = mc.vocabulary(); Ws = load_witnesses(V)
    pn = Ws['A'].page_numbers(); off = mc.leaf_offset(Ws['A'], Ws['B'])
    als = {}

    def leaf(c):
        if c['key'] in LEAF_FIX: return LEAF_FIX[c['key']]
        if c.get('leaf79') is not None: return c['leaf79']
        u = U[c['unit']]; text = u['text'] if c['part'] == 't' else u['notes'][int(c['part'][1:])]['text']
        for k in ('A', 'B'):
            key = (c['unit'], c['part'], k)
            if key not in als: als[key] = mc.align([t[0] for t in mc.tokens(text)], Ws[k])
            got = mc.near(als[key], c['i1'], c['i2'], 6)
            if got: return Ws[k].place(got[0])[0][0] - (off if k == 'B' else 0)
        return None
    items = []; bad = []; seen = set()
    for c, pt, x in places:
        u = U[c['unit']]; text = u['text'] if c['part'] == 't' else u['notes'][int(c['part'][1:])]['text']
        a, b = c['at']
        if text[a:b] != c['text']: bad.append(c['key']); continue
        if mc.letters(pt) == mc.letters(c['text']): continue
        key = (c['unit'], c['part'], a, b, mc.letters(pt))
        if key in seen: continue
        seen.add(key)
        lf = leaf(c); pg = pn.get(lf) if lf is not None else None
        where = '1779, p. %s' % pg if pg else ('1779, leaf %s of the film' % lf if lf is not None else '1779')
        it = {'id': '', 'unit': c['unit'], 'placed': True, '_k': c['key'], '_order': (c['unit'], c['part'], a)}
        if b > a and pt:
            it.update({'type': 'changed after 1779', 'content': '1779: %s (%s).' % (pt, where), 'passage': c['text'], 'at': [[c['part'], a, b]], 'otherPassage': pt})
        elif b > a:
            if x.get('absent'): a, b = mc.sentence(text, a, b)
            it.update({'type': 'added after 1779', 'content': 'Not in 1779 (%s).' % where, 'passage': text[a:b], 'at': [[c['part'], a, b]]})
        else:
            it.update({'type': 'dropped after 1779', 'content': '1779 has these words here (%s).' % where, 'otherPassage': pt,
                       'otherReadings': [[c['part'], a, ' ' + pt]]})
        it['otherPages'] = where
        if lf is not None: it['otherLink'] = LINK79.format(leaf=lf)
        items.append(it)
    # two places of one reading (a candidate of two words and one of a word in it): the item of the longer stretch goes where its
    # reading is the shorter item's change and nothing more
    def text_of(i):
        u = U[i['unit']]; part = i['at'][0][0]; return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']
    drop = set()
    for x in items:
        for y in items:
            if x is y or not x.get('at') or not y.get('at') or x['unit'] != y['unit'] or x['at'][0][0] != y['at'][0][0]: continue
            (_, a1, b1), (_, a2, b2) = x['at'][0], y['at'][0]
            if a1 <= a2 and b2 <= b1 and (a1, b1) != (a2, b2):   # y inside x
                t = text_of(x)
                if mc.letters(t[a1:a2] + y['otherPassage'] + t[b2:b1]) == mc.letters(x['otherPassage']): drop.add(id(x))
    items = [i for i in items if id(i) not in drop]
    order = {u['id']: n for n, u in enumerate(TX['units'])}
    items.sort(key=lambda i: (order[i['_order'][0]], i['_order'][1], i['_order'][2]))
    sp = collections.defaultdict(list)
    for i in items:
        for p, a, b in i.get('at', []): sp[(i['unit'], p)].append((a, b))
    over = [(k, x, y) for k, v in sp.items() for x, y in zip(sorted(v), sorted(v)[1:]) if y[0] < x[1]]
    assert not over, over
    for n, it in enumerate(items, 1):
        it['id'] = 'c79.%04d' % n; it.pop('_order'); it.pop('_k')
    import collections as co
    L = {'format': 'nle-layer/1', 'edition': 'millar-ranks-1806', 'layer': 'changes-1779', 'kind': 'variants',
         'base': 'Edinburgh 1806, the fourth edition (Garrett 2006)',
         'other': 'London 1779, the third edition, read on the ECCO film (archive.org %s) and its reissue of 1781 (%s)' % (ITEM['A'], ITEM['B']),
         'description': ('The readings of London 1779, Millar\'s last revision, where its words or letters differ from this text: the 1806 printer '
                         'made the spelling modern (superiour, houshold, cloathing, connexion, intitled) and changed some words. Found by a collation '
                         'of the OCR of the 1779 film and of its 1781 reissue (the same setting) with this text, unit by unit and note by note; '
                         'places where the OCR differs by one to three words and the difference is not an OCR confusion by rule were read on the page '
                         'images by Claude Sonnet and checked by Claude Opus (every reading that differs from the OCR, a sample of the others); '
                         'nine places the rules had set aside as OCR noise were read on the images by Claude Opus, and seven of them hold a reading. '
                         'Not compared: capitals, accents, punctuation, italics and word division. Not found: differences of more than three words, '
                         'and places where neither film\'s OCR differs from the text. Misprints of either print stay as printed. '
                         'tools/transcription/mro_r79.py.'),
         'items': items}
    os.makedirs(os.path.join(ED, 'layers'), exist_ok=True)
    with open(os.path.join(ED, 'layers', 'changes-1779.json'), 'w', encoding='utf-8') as f:
        json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')
    # the marks in work/millar_ranks/data.json, for tools/check_edition.js (run after mro_data.py, before convert_millar_ranks.py)
    PBT = json.load(open(os.path.join(ED, 'edition.json'), encoding='utf-8'))['viewer']['pageBreak']
    mc.mark_data(os.path.join(W, 'data.json'), items, OLD_TITLE, PBT)
    print('places', len(places), 'readings not usable', len(lost), lost[:20], 'offsets moved', bad)
    print('items', len(items), co.Counter(i['type'] for i in items), 'without a page', sum(1 for i in items if 'p.' not in i['otherPages']))


if __name__ == '__main__':
    {'cands': cmd_cands, 'round2': cmd_round2, 'round3': cmd_round3, 'write': cmd_write}[sys.argv[1]]()
