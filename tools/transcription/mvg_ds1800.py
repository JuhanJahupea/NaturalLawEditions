# mvg_ds1800.py: the third edition of the Discourse (London 1800, "corrected and enlarged") against the text of the second
# (mackintosh-discourse-1799). One copy of 1800: the ECCO film (archive.org bim_eighteenth-century_a-discourse-on-the-study_
# mackintosh-james-sir_1800), page images in work/mackintosh/dl_ds1800/, two OCRs of it: archive.org's djvu OCR and Tesseract
# (tools/transcription/mvg_tess.py). Each part of the Discourse of 1799 (a unit's text, a note) is aligned with both.
# Places to read on the 1800 images:
#   change: words of 1799 that neither OCR of 1800 reads (a change of wording, or both OCRs fail), and words that both OCRs read
#           where 1799 has none; places less than three words apart are one place;
#   addition: stretches of the 1800 film that no part of 1799 accounts for (six words or more, mostly words): the notes and
#           passages that 1800 adds. The fifteen that Winch quotes (work/mackintosh/ds/variants.json) are found by their words.
# The places show where to look; the reading is done page by page. The film's leaf n holds p. n-3 (pp. 1-72 on leaves 4-75). For each
# page, the words of 1799 that the OCRs place on it (with the places marked [[...]]) and two crops of the page (top and foot): a
# reader lists every difference of wording between 1799 and the page, and gives in full what 1800 adds. The additions Winch quotes
# (work/mackintosh/ds/variants.json, 17) are given with the page they stand on: the reader gives them as printed.
# Usage: python3 tools/transcription/mvg_ds1800.py         -> work/mackintosh/ds1800/places.json, pages.json, crops/, batch_NN.txt,
#                                                             jobs_read.json (Claude Sonnet, out_NN.json)
#        python3 tools/transcription/mvg_ds1800.py check   -> after the first reading: batch2_NN.txt, jobs_check.json (Claude Opus)
import collections, difflib, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mvg_align import ROOT, W, Stream, align, crop_lines, wspans, norm

ED = 'mackintosh-discourse-1799'; FILM = 'bim_eighteenth-century_a-discourse-on-the-study_mackintosh-james-sir_1800'
OUT = os.path.join(W, 'ds1800'); IMG = os.path.join(W, 'dl_ds1800')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'DS1800_READ_PROMPT_MVG.md')
PROMPT2 = os.path.join(ROOT, 'tools', 'transcription', 'DS1800_CHECK_PROMPT_MVG.md')


def parts(u): return [('t', u['text'], u.get('para', []))] + [('n%d' % i, n['text'], n.get('para', [])) for i, n in enumerate(u.get('notes', []))]


def pages(S):
    """The printed page of each leaf of 1800, from the numbers Tesseract reads in the head line "( 7 )"."""
    off = collections.Counter(); got = {}
    for leaf, ls in S.lines.items():
        top = sorted(ls, key=lambda l: l[1])[:1]
        if not top: continue
        ws = [(S.ws[j], S.pos[j]) for j in range(len(S.ws)) if S.pos[j][0] == leaf and S.pos[j][2] <= top[0][3] + 5]
        nums = [w for w, p in ws if w.isdigit()]
        if len(nums) == 1 and len(ws) <= 3: got[leaf] = int(nums[0]); off[leaf - int(nums[0])] += 1
    return got, off


def make():
    os.makedirs(os.path.join(OUT, 'crops'), exist_ok=True)
    T = [u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units'] if u['div'] == 'D']
    S = {'tess': Stream.tess(os.path.join(OUT, 'tess.json')), 'djvu': Stream.djvu(FILM)}
    got, off = pages(S['tess'])
    print('page numbers read', len(got), 'offsets', off.most_common(4))
    used = {k: set() for k in S}
    places = []; counts = collections.Counter(); partinfo = []

    def crop_of(al, i0, i1, name):
        for k in ('tess', 'djvu'):
            v = al.get(k)
            if not v: continue
            js = [x for x in v[2][max(0, i0 - 3):i1 + 3] if x is not None]
            if not js: continue
            s = S[k]; boxes = [s.pos[j] for j in range(min(js), max(js) + 1)]
            out = []
            for leaf in sorted({bx[0] for bx in boxes}):
                bb = [bx for bx in boxes if bx[0] == leaf]
                out.append(crop_lines(s, os.path.join(IMG, 'n%d.jpg' % leaf), leaf, min(bx[2] for bx in bb), max(bx[4] for bx in bb),
                                      os.path.join(OUT, 'crops', '%s_%d.jpg' % (name, leaf))))
            return out, sorted({bx[0] for bx in boxes})
        return [], []

    for u in T:
        for part, t, brk in parts(u):
            W0 = wspans(t, brk); A = [w[0] for w in W0]
            if len(A) < 3: continue
            al = {k: align(A, s) for k, s in S.items()}
            partinfo.append((u['id'], part, t, W0, al)); BRK[(u['id'], part)] = set(brk)
            for k, v in al.items():
                if v: used[k].update(v[2][i] for i in range(len(A)) if v[0][i] and v[2][i] is not None)
            if all(v is None for v in al.values()):
                counts['parts not aligned'] += 1; bad = list(range(len(A)))
            else:
                bad = []
                for i in range(len(A)):
                    n = sum(1 for v in al.values() if v and v[0][i])
                    counts['words read by %d' % n] += 1
                    if n == 0: bad.append(i)
                if all(al.values()):
                    for i in range(len(A) + 1):
                        x = set(al['djvu'][1][i]) & set(al['tess'][1][i])
                        x = {w for w in x if not w.isdigit() and len(w) > 1 and w not in A[max(0, i - 1):i + 1]}
                        if x: bad.append(min(i, len(A) - 1))
            bad = sorted(set(bad)); grp = []
            for i in bad:
                if grp and i - grp[-1][-1] <= 3: grp[-1].append(i)
                else: grp.append([i])
            for g in grp:
                i0, i1 = g[0], g[-1] + 1
                a, b = W0[i0][1], W0[i1 - 1][2]
                pid = 'C%03d' % (sum(1 for p in places if p['kind'] == 'change') + 1)
                crops, leaves = crop_of(al, i0, i1, pid)
                ocr = {}
                for k, v in al.items():
                    js = [x for x in (v[2][i0:i1] if v else []) if x is not None]
                    ocr[k] = ' '.join(S[k].ws[min(js):max(js) + 1]) if js else ''
                places.append({'id': pid, 'kind': 'change', 'unit': u['id'], 'part': part, 'at': [a, b], 'text': t[a:b],
                               'context': t[max(0, a - 120):a] + '[[' + t[a:b] + ']]' + t[b:b + 80], 'ocr': ocr, 'crops': crops,
                               'leaves': leaves, 'pages': [got.get(l) for l in leaves]})
    # the additions: stretches of the Tesseract stream that no part used
    s = S['tess']; V = json.load(open(os.path.join(W, 'ds', 'variants.json'), encoding='utf-8'))
    vw = {v['n']: set(w for w, _, _ in wspans(v['quoted'])) for v in V}
    j = 0; runs = []
    first = min(used['tess']); last = max(used['tess'])
    while j <= last:
        if j in used['tess'] or j < first: j += 1; continue
        k = j
        while k <= last and k not in used['tess']: k += 1
        run = s.ws[j:k]
        good = [w for w in run if len(w) > 2 and not w.isdigit()]
        if len(run) >= 6 and len(good) >= 0.5 * len(run): runs.append((j, k))
        j = k
    for j, k in runs:
        ws = set(s.ws[j:k])
        best = max(((len(ws & vw[n]) / max(1, len(ws)), n) for n in vw), default=(0, None))
        pid = 'A%03d' % (sum(1 for p in places if p['kind'] == 'addition') + 1)
        boxes = s.pos[j:k]; crops = []
        for leaf in sorted({bx[0] for bx in boxes}):
            bb = [bx for bx in boxes if bx[0] == leaf]
            crops.append(crop_lines(s, os.path.join(IMG, 'n%d.jpg' % leaf), leaf, min(bx[2] for bx in bb), max(bx[4] for bx in bb),
                                    os.path.join(OUT, 'crops', '%s_%d.jpg' % (pid, leaf)), margin=0.6))
        # the 1799 words before the stretch: the last used stream word before it
        places.append({'id': pid, 'kind': 'addition', 'ocr': {'tess': ' '.join(s.ws[j:k])}, 'n': k - j, 'winch': best[1] if best[0] >= 0.3 else None,
                       'share': round(best[0], 2), 'crops': crops, 'leaves': sorted({bx[0] for bx in boxes}),
                       'pages': [got.get(l) for l in sorted({bx[0] for bx in boxes})]})
    json.dump({'counts': counts, 'pages': got, 'places': places}, open(os.path.join(OUT, 'places.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    page_batches(S, partinfo, places)
    print(dict(counts)); print(collections.Counter(p['kind'] for p in places), 'without a crop', sum(1 for p in places if not p['crops']))
    for p in places:
        if p['kind'] == 'addition': print(p['id'], p['pages'], p['n'], p['winch'], p['share'], p['ocr']['tess'][:100])


LEAF0 = 3   # leaf = page + 3
BRK = {}    # (unit, part) -> the offsets where a line or paragraph of the text ends with no character between (text.json "para")
# Winch's note 12 (a one-line note): no 4-gram of it in either OCR; its words ("ingenious", "entitled") stand at the foot of leaf 39
WINCH_LEAF = {'12': [39]}


def leaf_of_words(S, W0, al):
    """The film leaf of each word of a part: where an OCR reads it, else the nearest word's; smoothed and made monotone."""
    lv = [None] * len(W0)
    for k in ('tess', 'djvu'):
        v = al.get(k)
        if not v: continue
        for i in range(len(W0)):
            if lv[i] is None and v[0][i] and v[2][i] is not None: lv[i] = S[k].pos[v[2][i]][0]
    known = [i for i in range(len(lv)) if lv[i] is not None]
    if not known: return None
    for i in range(len(lv)):
        if lv[i] is None: lv[i] = lv[min(known, key=lambda j: abs(j - i))]
    sm = [sorted(lv[max(0, i - 4):i + 5])[len(lv[max(0, i - 4):i + 5]) // 2] for i in range(len(lv))]
    out = []
    for x in sm: out.append(max(x, out[-1]) if out else x)
    return out


def page_batches(S, partinfo, places, per_agent=12):
    """pages.json, the page crops, batch_NN.txt and jobs_read.json."""
    from PIL import Image
    s = S['tess']; segs = collections.defaultdict(list); unplaced = []
    for uid, part, t, W0, al in partinfo:
        lv = leaf_of_words(S, W0, al)
        if lv is None:
            unplaced.append((uid, part)); continue
        for leaf in sorted(set(lv)):
            ix = [i for i in range(len(W0)) if lv[i] == leaf]
            segs[leaf].append({'unit': uid, 'part': part, 'a': W0[ix[0]][1] if ix[0] else 0, 'b': W0[ix[-1]][2] if ix[-1] < len(W0) - 1 else len(t)})
    # a part that neither OCR aligns (a short note): the page of the end of its unit's text
    for uid, part in unplaced:
        leaf = max(l for l, ss in segs.items() if any(x['unit'] == uid and x['part'] == 't' for x in ss))
        t = next(t for u2, p2, t, W0, al in partinfo if u2 == uid and p2 == part)
        segs[leaf].append({'unit': uid, 'part': part, 'a': 0, 'b': len(t), 'unaligned': True})
    text = {(u, p): t for u, p, t, W0, al in partinfo}
    # the additions Winch quotes: the leaf where most of the quotation's 4-grams stand
    V = json.load(open(os.path.join(W, 'ds', 'variants.json'), encoding='utf-8')); winch = collections.defaultdict(list)
    for v in V:
        q = [w for w, a, b in wspans(re.sub(r'⟨[^⟩]*⟩', ' ', v['quoted']))]
        hits = collections.Counter(s.pos[j][0] for i in range(len(q) - 3) for j in s.idx.get(tuple(q[i:i + 4]), ()))
        if not hits:
            d = S['djvu']; hits = collections.Counter(d.pos[j][0] for i in range(len(q) - 3) for j in d.idx.get(tuple(q[i:i + 4]), ()))
        lvs = sorted(l for l, c in hits.items() if c >= max(2, 0.2 * max(hits.values()))) if hits else WINCH_LEAF.get(v['n'], [])
        for l in lvs: winch[l].append(v['n'])
        if not lvs: print('Winch addition not found on the film', v['n'])
    VQ = {v['n']: v['quoted'] for v in V}
    pages = []
    for leaf in range(LEAF0 + 1, LEAF0 + 73):
        ls = sorted(s.lines.get(leaf, []), key=lambda l: l[1])
        ls = [l for l in ls if l[2] - l[0] > 0.15 * s.size[leaf][0]]
        mid = len(ls) // 2
        crops = []
        for nm, (a, b) in (('a', (0, mid + 1)), ('b', (max(0, mid - 1), len(ls) - 1))):
            q = os.path.join(OUT, 'crops', 'P%02d%s_%d.jpg' % (leaf - LEAF0, nm, leaf))
            crops.append(crop_lines(s, os.path.join(IMG, 'n%d.jpg' % leaf), leaf, ls[a][1], ls[b][3], q, margin=1.6, width=1600))
        parts = []
        for x in segs.get(leaf, []):
            t = text[(x['unit'], x['part'])]
            a = max(0, x['a'] - 60); b = min(len(t), x['b'] + 60)
            while a > 0 and t[a - 1].isalnum(): a -= 1
            while b < len(t) and t[b].isalnum(): b += 1
            mk = sorted((p['at'][0], p['at'][1]) for p in places if p['kind'] == 'change' and p['unit'] == x['unit'] and p['part'] == x['part']
                        and a <= p['at'][0] and p['at'][1] <= b)
            out, k = [], a; br = BRK.get((x['unit'], x['part']), set())
            sh = lambda i, j: ''.join((' ¶ ' if (n in br and n > i) else '') + t[n] for n in range(i, j))
            for c0, c1 in mk:
                if c0 < k: continue
                out.append(sh(k, c0) + '[[' + sh(c0, c1) + ']]'); k = c1
            out.append(sh(k, b))
            parts.append({'unit': x['unit'], 'part': x['part'], 'a': a, 'b': b, 'text': ('…' if a else '') + ''.join(out) + ('…' if b < len(t) else ''),
                          'unaligned': x.get('unaligned', False)})
        pages.append({'page': leaf - LEAF0, 'leaf': leaf, 'crops': crops, 'parts': parts, 'winch': winch.get(leaf, [])})
    json.dump(pages, open(os.path.join(OUT, 'pages.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for f in os.listdir(OUT):
        if re.match(r'(batch_\d+\.txt|jobs_read\.json)$', f): os.remove(os.path.join(OUT, f))
    jobs = []
    for bi in range(0, len(pages), per_agent):
        grp = pages[bi:bi + per_agent]; n = bi // per_agent + 1
        L = ['BATCH %02d: pages %d to %d of the third edition (London 1800) of Mackintosh\'s Discourse on the Study of the Law of Nature and Nations.' % (n, grp[0]['page'], grp[-1]['page']), '']
        for pg in grp:
            L.append('PAGE %d (film leaf %d)' % (pg['page'], pg['leaf']))
            for x in pg['parts']:
                lab = 'TEXT' if x['part'] == 't' else 'NOTE'
                L.append('1799 %s (%s%s)%s: %s' % (lab, x['unit'], '' if x['part'] == 't' else ', note ' + str(int(x['part'][1:]) + 1),
                                                  ' (placed on this page by guess)' if x['unaligned'] else '', x['text']))
            for wn in pg['winch']:
                L.append('WINCH %s (an addition of 1800 as Winch quotes it, on this page or running over from or onto it): %s' % (wn, VQ[wn]))
            for c in pg['crops']: L.append('IMAGE: ' + c)
            L.append('')
        bf = os.path.join(OUT, 'batch_%02d.txt' % n); open(bf, 'w', encoding='utf-8').write('\n'.join(L))
        jobs.append({'agent': 'ds1800-read-%02d' % n, 'model': 'Claude Sonnet', 'batch': bf, 'pages': len(grp), 'images': sum(len(p['crops']) for p in grp),
                     'output': os.path.join(OUT, 'out_%02d.json' % n),
                     'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (PROMPT, bf, os.path.join(OUT, 'out_%02d.json' % n))})
    json.dump(jobs, open(os.path.join(OUT, 'jobs_read.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(pages), 'pages', len(jobs), 'batches', 'unplaced parts', unplaced, 'Winch on leaves', dict(winch))


def readings():
    """The first reading (out_NN.json), page by page, in order."""
    out = []
    for f in sorted(os.listdir(OUT)):
        if re.fullmatch(r'out_\d+\.json', f): out += json.load(open(os.path.join(OUT, f), encoding='utf-8'))['pages']
    return sorted(out, key=lambda p: p['page'])


def clean(t): return re.sub(r'\s+', ' ', re.sub(r'\[\[|\]\]|¶|…', ' ', t or '')).strip()


def words(t): return [w for w, a, b in wspans(clean(t))]


def locate(change, pg, T, extra=400):
    """The place of a change in the 1799 text: (unit, part, a, b), the stretch of y1799 (a == b: where 1800 adds words). Searched in
    the parts the page holds (pages.json), widened by `extra` characters; the words of `before` (fewer and fewer from the left)
    and of y1799 must follow each other, once."""
    bw, yw = words(change['before']), words(change['y1799'])
    for k in range(min(8, len(bw)), -1, -1):
        want = bw[len(bw) - k:] + yw
        if len(want) < 2 and not (yw and len(want) == 1 and k == 0): continue
        hits = []
        for x in pg['parts']:
            t = T[(x['unit'], x['part'])]; W0 = wspans(t, BRK.get((x['unit'], x['part']), ()))
            A = [w[0] for w in W0]
            for i in range(len(A) - len(want) + 1):
                if A[i:i + len(want)] == want and x['a'] - extra <= W0[i][1] <= x['b'] + extra:
                    j = i + k
                    if yw: a, b = W0[j][1], W0[j + len(yw) - 1][2]
                    else: a = b = W0[j - 1][2] if j else 0
                    hits.append((x['unit'], x['part'], a, b))
        if len(set(hits)) == 1: return hits[0]
        if len(set(hits)) > 1 and k == min(8, len(bw)): return None
    return None


def corroborated(S, leaves, seq, i0, i1):
    """Both OCRs of 1800 read the word sequence (before, the 1800 words seq[i0:i1], after) on these leaves: the best window
    matches the whole at 0.85 or more, and each of the 1800 words exactly (where 1800 leaves words out, the words on either
    side stand next to each other)."""
    if len(seq) < 4: return False
    got = 0
    for k, st in S.items():
        js = [j for j in range(len(st.ws)) if st.pos[j][0] in leaves]
        if not js: return False
        O = st.ws[js[0]:js[-1] + 1]; best = (0, None)
        for i in range(0, max(1, len(O) - len(seq) - 1)):
            sm = difflib.SequenceMatcher(None, seq, O[i:i + len(seq) + 2], autojunk=False)
            r = 2 * sum(b.size for b in sm.get_matching_blocks()) / (2 * len(seq))
            if r > best[0]: best = (r, sm)
        if best[0] < 0.85: continue
        m = {}
        for b in best[1].get_matching_blocks():
            for x in range(b.size): m[b.a + x] = b.b + x
        if i1 > i0: ok = all(x in m for x in range(i0, i1))
        else: ok = (i0 - 1) in m and i0 in m and m[i0] == m[i0 - 1] + 1
        got += ok
    return got == 2


def check():
    """Round 2: the changes that the two OCRs of 1800 do not both confirm, and the additions, for Claude Opus."""
    global BRK
    T = {}
    for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']:
        if u['div'] != 'D': continue
        for part, t, brk in parts(u): T[(u['id'], part)] = t; BRK[(u['id'], part)] = set(brk)
    PG = {p['page']: p for p in json.load(open(os.path.join(OUT, 'pages.json'), encoding='utf-8'))}
    S = {'tess': Stream.tess(os.path.join(OUT, 'tess.json')), 'djvu': Stream.djvu(FILM)}
    V = {v['n']: v for v in json.load(open(os.path.join(W, 'ds', 'variants.json'), encoding='utf-8'))}
    R = readings(); changes = []; adds = []
    for r in R:
        pg = PG[r['page']]
        for c in r['changes']:
            c = dict(c, page=r['page'])
            for fx in BEFORE_FIX:
                if fx[0] == r['page'] and c['y1799'] == fx[1] and c['y1800'] == fx[2]: c['before'] = fx[3]
            c['at'] = locate(c, pg, T) or locate(c, PG.get(r['page'] - 1, pg), T) or locate(c, PG.get(r['page'] + 1, pg), T)
            changes.append(c)
        for a in r['additions']:
            if not a.get('winch') and a['kind'] == 'sentences' and r['page'] in (16, 17): continue   # in the changes of pp. 16-17
            if not a.get('winch') and r['page'] in (2, 12, 34):
                continue   # notes of 1799 (Nolan, the Greek title, Cicero) that the input gave on another page: no change of wording
            adds.append(dict(a, page=r['page']))
    # Winch 13 runs over pp. 36-37, read in two batches: one item
    w13 = [a for a in adds if a.get('winch') == '13' or (a['page'] == 36 and a['text'].startswith('No precept'))]
    if len(w13) > 1:
        main = [a for a in w13 if a['kind'] in ('passage', 'sentences')]
        merged = dict(main[0], winch='13', kind='passage', page=36, text=' '.join(a['text'] for a in main))
        notes = [a for a in w13 if a['kind'] == 'note']
        merged['text'] += ''.join(' ⟨note after “%s”:⟩ %s' % (a['after'].split(' (')[0], a['text']) for a in notes)
        adds = [a for a in adds if a not in w13]; adds.append(merged)
    nf = 0; todo = []
    for c in changes:
        if not c['at']: nf += 1
        u, part, a, b = c['at'] or (None, None, 0, 0)
        if c['at']:
            t = T[(u, part)]; after = [w for w, x, y in wspans(t[b:b + 80])][:3]
            bw = words(c['before'])[-3:]; seq = bw + words(c['y1800']) + after
            c['ok2'] = c.get('sure', True) and corroborated(S, {c['page'] + LEAF0, c['page'] + LEAF0 + 1}, seq, len(bw), len(bw) + len(words(c['y1800'])))
        else: c['ok2'] = False
        if not c['ok2']: todo.append(c)
    print(len(changes), 'changes', nf, 'not found in 1799', sum(1 for c in changes if c['ok2']), 'confirmed by both OCRs', len(todo), 'to check')
    for c in changes:
        if not c['at']: print('  not found', c['page'], c['before'][-40:], '|', c['y1799'][:40])
    json.dump({'changes': changes, 'additions': adds}, open(os.path.join(OUT, 'round1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # crops of the lines of each change (Tesseract boxes of the words around it), else the page's half crops
    for f in os.listdir(OUT):
        if re.match(r'(batch2_\d+\.txt|jobs_check\.json)$', f): os.remove(os.path.join(OUT, f))
    st = S['tess']; items = []
    for n, c in enumerate(todo):
        cid = 'X%03d' % (n + 1); leaves = [c['page'] + LEAF0, c['page'] + LEAF0 + 1]
        seq = words(c['before'])[-4:] + (words(c['y1800']) or words(c['y1799']))[:30]
        js = [j for j in range(len(st.ws)) if st.pos[j][0] in leaves]; O = st.ws[js[0]:js[-1] + 1]
        best = (0, None)
        for i in range(0, max(1, len(O) - len(seq) + 1)):
            r = difflib.SequenceMatcher(None, seq, O[i:i + len(seq)], autojunk=False).ratio()
            if r > best[0]: best = (r, i)
        crops = []
        if best[0] >= 0.5:
            boxes = [st.pos[js[0] + best[1] + x] for x in range(min(len(seq), len(O) - best[1]))]
            for leaf in sorted({bx[0] for bx in boxes}):
                bb = [bx for bx in boxes if bx[0] == leaf]
                crops.append(crop_lines(st, os.path.join(IMG, 'n%d.jpg' % leaf), leaf, min(bx[2] for bx in bb), max(bx[4] for bx in bb),
                                        os.path.join(OUT, 'crops', '%s_%d.jpg' % (cid, leaf)), margin=1.4))
        else: crops = PG[c['page']]['crops']
        items.append({'id': cid, 'change': c, 'crops': crops})
    for a in adds:
        aid = 'Y%s' % (a.get('winch') or 'p%d' % a['page'])
        # a long addition runs on: a note at the foot of the next page, a passage at its head
        nxt = PG.get(a['page'] + 1, {}).get('crops', [])
        crops = PG[a['page']]['crops'] + ((nxt[1:] if a['kind'] == 'note' else nxt[:1]) if nxt and len(a['text']) > 300 else [])
        for k, (leaf, box) in enumerate(GREEK.get(aid, [])):
            from PIL import Image
            q = os.path.join(OUT, 'crops', '%s_greek%d_%d.jpg' % (aid, k + 1, leaf))
            Image.open(os.path.join(IMG, 'n%d.jpg' % leaf)).convert('L').crop(box).save(q, quality=92); crops.append(q)
        items.append({'id': aid, 'addition': a, 'winch': V[a['winch']]['quoted'] if a.get('winch') in V else '', 'crops': crops})
    # readings of 1799 that the first reader of 1800 put in doubt: the lines on the two copies of 1799
    for zid, unit, words99, text99, cps in ONE799:
        crops = []
        for f, leaf, anchor, img in cps:
            d = Stream.djvu(f); j = next(j for j in range(len(d.ws)) if d.pos[j][0] == leaf and d.ws[j] == anchor)
            crops.append(crop_lines(d, os.path.join(W, img), leaf, d.pos[j][2], d.pos[j][4], os.path.join(OUT, 'crops', '%s_%s_%d.jpg' % (zid, f[:8], leaf)), margin=1.4))
        items.append({'id': zid, 'z': {'unit': unit, 'words': words99, 'context': text99}, 'crops': crops})
    json.dump(items, open(os.path.join(OUT, 'check_items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # batches: the changes about 32 an agent; the additions about 16 page crops an agent
    X = [i for i in items if 'change' in i or 'z' in i]; Y = [i for i in items if 'addition' in i]
    groups = []
    n = max(1, -(-len(X) // 32)); size = -(-len(X) // n)
    groups += [X[k * size:(k + 1) * size] for k in range(n)]
    cur = []
    for it in Y:
        if cur and sum(len(i['crops']) for i in cur) + len(it['crops']) > 20: groups.append(cur); cur = []
        cur.append(it)
    if cur: groups.append(cur)
    jobs = []
    for k, B in enumerate(groups):
        bf = os.path.join(OUT, 'batch2_%02d.txt' % (k + 1)); L = []
        for it in B:
            if 'z' in it:
                z = it['z']; L.append('ITEM %s (the 1799 edition, two copies; not 1800)' % it['id'])
                L.append('1799 TEXT: …' + z['context'] + '…')
                L.append('OUR WORDS: ' + z['words'])
            elif 'change' in it:
                c = it['change']; L.append('ITEM %s (page %d of 1800)' % (it['id'], c['page']))
                L.append('1799 WORDS BEFORE: …' + clean(c['before']))
                L.append('1799 READS: ' + (clean(c['y1799']) or '(nothing)'))
                L.append('FIRST READER, 1800 READS: ' + (clean(c['y1800']) or '(nothing)'))
            else:
                a = it['addition']; L.append('ITEM %s (an addition of 1800, page %d%s)' % (it['id'], a['page'], ', Winch ' + a['winch'] if a.get('winch') else ''))
                L.append('AFTER (the words of 1799 it follows): …' + clean(a['after']))
                L.append('FIRST READER: ' + a['text'])
                if it['winch']: L.append('WINCH: ' + it['winch'])
                if it['winch']:
                    d = [(x, y) for x, y in diff_words(it['winch'], a['text'])]
                    if d: L.append('WHERE FIRST READER AND WINCH DIFFER (Winch | first reader): ' + ' ; '.join('%s | %s' % (x or '(nothing)', y or '(nothing)') for x, y in d))
            for c in it['crops']: L.append('IMAGE: ' + c)
            L.append('')
        open(bf, 'w', encoding='utf-8').write('\n'.join(L))
        jobs.append({'agent': 'ds1800-check-%02d' % (k + 1), 'model': 'Claude Opus', 'batch': bf, 'items': len(B), 'images': sum(len(i['crops']) for i in B),
                     'output': os.path.join(OUT, 'out2_%02d.json' % (k + 1)),
                     'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (PROMPT2, bf, os.path.join(OUT, 'out2_%02d.json' % (k + 1)))})
    json.dump(jobs, open(os.path.join(OUT, 'jobs_check.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(X), 'changes', len(Y), 'additions to check;', len(jobs), 'batches', [(j['items'], j['images']) for j in jobs])


def fold_cmp(t):
    t = unicodedata.normalize('NFC', t).replace('ſ', 's').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', t).strip()


def diff_words(a, b):
    A, B = fold_cmp(a).split(' '), fold_cmp(b).split(' ')
    return [(' '.join(A[i1:i2]), ' '.join(B[j1:j2])) for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes() if tag != 'equal']


# readings of our text of 1799 that the reading of 1800 puts in doubt (1800 reads "leges", "leur"): read on the two copies of 1799,
# the Queen's copy (cihm_46536, img/) and the Michigan copy (adiscourseonstu01mackgoog, dl_ds99/): (id, unit, our words, context,
# [(OCR file, leaf, the OCR word of the line, image)])
ONE799 = [('Z1', 'D.39', 'considerandæ legis', 'eaque ab hominis repetenda naturâ; considerandæ legis quibus civitates regi debeant; tum hæc tractanda',
           [('cihm_46536', 64, 'legif', 'img/cihm_46536_64.jpg'), ('adiscourseonstu01mackgoog', 71, 'legif', 'dl_ds99/n71.jpg')]),
          ('Z2', 'D.42', 'leurs prisonniers', 'les Iroquois même qui mangent leurs prisonniers en ont un. Ils envoient & reçoivent',
           [('cihm_46536', 67, 'prifonnierf', 'img/cihm_46536_67.jpg'), ('adiscourseonstu01mackgoog', 74, 'leur', 'dl_ds99/n74.jpg')])]
# the Greek of Winch's note 23 (p. 59, leaf 62, y 2230-2950 of the image): the three quotations at the image's full size, each half
# of the lines apart (left, right, overlapping), for the accents and breathings
GREEK = {'Y23': [(62, (360, 2220, 1480, 2560)), (62, (1250, 2220, 2350, 2560)), (62, (360, 2540, 1480, 2960)), (62, (1250, 2540, 2350, 2960))]}
# the first reader's `before` words that do not stand before the change (page, y1799, y1800, the words that do)
BEFORE_FIX = [(26, 'been', 'in part been', 'seen. The records have')]


if __name__ == '__main__':
    {'make': make, 'check': check}.get(sys.argv[1] if len(sys.argv) > 1 else 'make', make)()
