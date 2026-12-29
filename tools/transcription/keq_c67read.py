# keq_c67read.py: the readings on the page images of the ECCO films of places of the collation of 1767 with 1778
# (tools/transcription/keq_collate.py), for the variants layer of kames-equity-1778.
# Usage: python3 -I tools/transcription/keq_c67read.py prepare
#   prepare  the crops (page images from archive.org, in work/kames_equity/c67/img/), the batch files and the jobs file
#            work/open_problems/readers/keq_c67.json:
#            - doubts: every item where the OCR of the 1767 film reads as 1778 against the keyed text (the keyers may have
#              slipped), or the OCR of the 1778 films reads as the keyed text of 1767 against this edition's text: a first
#              reading by Claude Sonnet, on a crop of the 1767 film (and of the 1778 film, for the second kind);
#            - sample: 50 items drawn at random by type (seed 2026), with the 1767 words at their place, checked by Claude Opus
#              on a crop of the 1767 film; and a third of the doubts, checked by Claude Opus as well.
# READINGS holds what the readers found (filled in by hand from their outputs, work/open_problems/readers/out/keq_c67_*.json);
# verdict() gives an item's line in the layer, or 'keyed slip' where the item is a slip of the keyers and is left out.
import collections, difflib, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

RD = os.path.join(ROOT, 'work', 'open_problems', 'readers')
CD = os.path.join(ROOT, 'work', 'kames_equity', 'c67')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'KEQ_C67_READ_PROMPT.md')
FRAME = 12   # the 1767 words framed at most: the start of a long passage

# The readings of work/open_problems/readers/out/keq_c67_doubts_{1,2}_sonnet.json (Claude Sonnet: the 33 doubts) and
# keq_c67_check_{1,2,3}_opus.json (Claude Opus: the sample of 50 and 11 of the doubts; the two models agree on all 11).
# id: (unit, the first 30 letters of the 1767 words, batch: readers (S Claude Sonnet, O Claude Opus), verdict). Verdicts:
#   ('ok',): the print reads as the keyed text (for an addition of 1778: the 1767 print does not have the words);
#   ('keyed slip', what the print reads): the keyed text is wrong and the print reads as 1778: no change, the item is left out;
#   ('fix', keyed, printed): the item stands, but the keyed text has a slip in its 1767 words, which are given as printed;
#   ('base', what the 1778 print reads): the 1778 print reads as 1767; the difference is this edition's text (Lobban's), not 1778.
READINGS = {
    'c67.0006': ('Pref2.1', 'upon his performance;', 'sample:O', ('ok',)),
    'c67.0080': ('In.16', 'of', 'sample:O', ('ok',)),
    'c67.0088': ('In.18', 'no more. Let us', 'sample:O', ('ok',)),
    'c67.0094': ('In.20', 'the', 'sample:O', ('ok',)),
    'c67.0154': ('I1c1.0.1', 'by a moral principle', 'sample:O', ('ok',)),
    'c67.0162': ('I1c1.0.3', "employ'd to make others act un", 'sample:O', ('ok',)),
    'c67.0207': ('I1c1.1.11', 'in', 'doubt:S', ('keyed slip', 'is')),
    'c67.0283': ('I1c1.3a2.11', 'curatois.', 'doubt:SO', ('keyed slip', 'curators.')),
    'c67.0288': ('I1c1.4.2', 'missed,', 'doubt:S', ('keyed slip', 'misled,')),
    'c67.0315': ('I1c2.1', 'without the intervention of an', 'sample:O', ('ok',)),
    'c67.0335': ('I1c3.0.1', 'than', 'sample:O', ('ok',)),
    'c67.0358': ('I1c3.1.6', 'case', 'doubt:S', ('base', 'case')),
    'c67.0401': ('I1c3.1.20', 'Decreed,', 'doubt:S', ('ok',)),
    'c67.0404': ('I1c3.1.22', 'areen.', 'doubt:S', ('keyed slip', 'arcen.')),
    'c67.0406': ('I1c3.1.23', 'at the same time', 'sample:O', ('ok',)),
    'c67.0407': ('I1c3.1.23', 'Eghnton.', 'doubt:S', ('keyed slip', 'Eglinton.')),
    'c67.0409': ('I1c3.2.1', 'our', 'sample:O', ('ok',)),
    'c67.0457': ('I1c3.2a1.4', '', 'doubt:S', ('base', 'by such mistake')),
    'c67.0482': ('I1c3.2a1.10', 'I have one case to quote which', 'sample:O', ('ok',)),
    'c67.0505': ('I1c3.2a1.16', 'Lessie.', 'doubt:SO', ('keyed slip', 'Leslie.')),
    'c67.0536': ('I1c3.2a2.6', 'Quod', 'sample:O', ('ok',)),
    'c67.0568': ('I1c3.2a3.7', 'in strict justice', 'sample:O', ('ok',)),
    'c67.0587': ('I1c3.2a3.9', 'Haleraig.', 'doubt:SO', ('keyed slip', 'Halcraig.')),
    'c67.0644': ('I1c4.0.9', '', 'sample:O', ('ok',)),
    'c67.0679': ('I1c4.1.1', 'and', 'sample:O', ('ok',)),
    'c67.0692': ('I1c4.1.1', 'distinguished', 'sample:O', ('ok',)),
    'c67.0781': ('I1c4.1a2.2', 'But in the enumeration of the ', 'sample:O', ('ok',)),
    'c67.0865': ('I1c4.1a3.1', 'this heir-male a process was b', 'sample:O', ('ok',)),
    'c67.0900': ('I1c4.1a3.2', 'Haddington, March 4. 1607, Inc', 'sample:O', ('fix', 'Inchassray', 'Inchaffray')),
    'c67.0945': ('I1c4.1a3.5', 'weight ought to be laid upon t', 'sample:O', ('ok',)),
    'c67.0959': ('I1c4.1a3.6', 'One having three daughters, de', 'sample:O', ('ok',)),
    'c67.0960': ('I1c4.1a3.6', 'Ibid.', 'doubt:SO', ('ok',)),
    'c67.0966': ('I1c4.1a3.7', 'difficulties of recovering his', 'sample:O', ('ok',)),
    'c67.0989': ('I1c4.2.2', 'Haddington, 14th February 1612', 'sample:O', ('fix', 'Nilbet', 'Nisbet')),
    'c67.1020': ('I1c4.2.6', 'devise', 'sample:O', ('ok',)),
    'c67.1031': ('I1c4.2.6', 'N. B.', 'doubt:S', ('ok',)),
    'c67.1041': ('I1c4.3.3', 'Feb. 9.', 'sample:O', ('ok',)),
    'c67.1047': ('I1c4.3.4', 'the predeceasing', 'sample:O', ('ok',)),
    'c67.1232': ('I1c4.6.2', '31. Instit. de legatis.', 'sample:O', ('fix', '31. Instit.', '§ 31. Instit.')),
    'c67.1237': ('I1c4.6.3', 'l. 2. C. De rescind. vend.', 'sample:O', ('ok',)),
    'c67.1244': ('I1c4.6.3', 'an error of this kind will und', 'sample:O', ('ok',)),
    'c67.1381': ('I1c4.7.5', 'Stair, February 1. 1671, Pring', 'sample:O', ('ok',)),
    'c67.1431': ('I1c4.8.1', 'deed or covenant,', 'sample:O', ('ok',)),
    'c67.1512': ('I1c4.8.6', 'equity.', 'sample:O', ('ok',)),
    'c67.1534': ('I1c4.8.9', '', 'sample:O', ('ok',)),
    'c67.1607': ('I1c4.8.13', 'their disputes determined than', 'sample:O', ('ok',)),
    'c67.1649': ('I1c5.0.5', 'infilled', 'doubt:SO', ('keyed slip', 'insisted')),
    'c67.1682': ('I1c5.0.9', 'in this case,', 'sample:O', ('ok',)),
    'c67.1690': ('I1c5.0.12', 'It is still enforcing justice ', 'sample:O', ('ok',)),
    'c67.1772': ('I1c5.3.2', '1', 'doubt:S', ('keyed slip', '*')),
    'c67.1775': ('I1c5.3.5', 'Ibid.', 'doubt:S', ('ok',)),
    'c67.1826': ('I1c6.1.6', 'transterring', 'doubt:S', ('keyed slip', 'transferring')),
    'c67.1827': ('I1c6.1.7', 'a court of', 'doubt:SO', ('ok',)),
    'c67.1935': ('I1c8.1a2.1', 'A', 'sample:O', ('ok',)),
    'c67.2027': ('I1c9.6', 'Ibid.', 'doubt:S', ('ok',)),
    'c67.2037': ('I1c9.9', 'by', 'doubt:SO', ('keyed slip', 'be')),
    'c67.2048': ('I1c9.12', 'nee', 'doubt:SO', ('keyed slip', 'nec')),
    'c67.2080': ('I2c1.3', 'L. 100 to B.', 'doubt:S', ('ok',)),
    'c67.2147': ('I2c2.2', 'properly in it.', 'sample:O', ('ok',)),
    'c67.2184': ('IIc1.1', 'may sometimes be extortion, of', 'sample:O', ('ok',)),
    'c67.2226': ('IIc1.2', 'cap.', 'doubt:S', ('ok',)),
    'c67.2231': ('IIc2.1', 'as other masters were under a ', 'sample:O', ('ok',)),
    'c67.2232': ('IIc2.1', 'master;', 'doubt:SO', ('keyed slip', 'masters;')),
    'c67.2253': ('IIc3.4', 'bailic', 'doubt:S', ('keyed slip', 'bailie-court')),
    'c67.2298': ('IIc7.2', 'De augmentis scientiarum, l. 8', 'sample:O', ('ok',)),
    'c67.2333': ('IIc7.10', '', 'sample:O', ('ok',)),
    'c67.2389': ('IIIc1.7', 'on', 'sample:O', ('ok',)),
    'c67.2446': ('IIIc2.3', 'abridg.', 'doubt:S', ('ok',)),
    'c67.2478': ('IIIc3.2', 'in equity: with respect to the', 'sample:O', ('ok',)),
    'c67.2487': ('IIIc3.3', 'cause', 'sample:O', ('ok',)),
    'c67.2570': ('IIIc4.6', 'be raised. If it hold true, th', 'doubt:SO', ('ok',)),
    'c67.2599': ('IIIc4.14', 'farther', 'doubt:S', ('base', 'farther')),
    'c67.2613': ('IIIc4.15', 'by the', 'sample:O', ('ok',)),
    'c67.2642': ('IIIc5.4', 'it is not unjust to pay one cr', 'sample:O', ('ok',)),
    'c67.2783': ('IIIc5.36', 'cosdem.', 'doubt:S', ('keyed slip', 'eosdem.')),
    'c67.2784': ('IIIc5.37', 'cosdem.', 'doubt:S', ('keyed slip', 'eosdem.')),
    'c67.2808': ('IIIc5.43', 'father:', 'doubt:S', ('keyed slip', 'farther:')),
    'c67.2812': ('IIIc5.44', 'Scrymzcour', 'doubt:S', ('keyed slip', 'Scrymzeour')),
    'c67.2886': ('IIIc6.7', 'simple', 'sample:O', ('ok',)),
    'c67.2898': ('IIIc6.8', 'person who granted the bond. T', 'sample:O', ('ok',)),
    'c67.2942': ('IIIc6.22', '"For were it otherwise, the mo', 'sample:O', ('ok',)),
    'c67.2978': ('IIIc7.6', 'o', 'doubt:S', ('ok',)),
    'c67.3010': ('IIIc8.0.5', 'june', 'doubt:SO', ('keyed slip', 'jure')),
}


def verdict(it):
    """None for an item not read; else 'keyed slip', or the changes to the item: content added, type, otherPassage."""
    r = READINGS.get(it['id'])
    if not r: return None
    assert r[0] == it['unit'] and r[1] == (it.get('otherPassage') or '')[:30], (it['id'], r[:2])
    v = r[3]; add = it['type'].startswith(('added', 'note added'))
    if v[0] == 'keyed slip': return 'keyed slip'
    if v[0] == 'ok':
        return {'content': 'The 1767 film, read on the page image, does not have these words.' if add else
                           'The 1767 film, read on the page image, has these words.'}
    if v[0] == 'fix':
        assert v[1] in it['otherPassage'], it['id']
        return {'otherPassage': it['otherPassage'].replace(v[1], v[2]), 'fix': (v[1], v[2]),
                'content': 'The 1767 film, read on the page image, has these words; it prints "%s" where the keyed text has "%s".' % (v[2], v[1])}
    if v[0] == 'base':
        return {'type': 'this edition, not the 1778 print',
                'content': 'The 1778 film, read on the page image, reads "%s" here, as 1767 does. The difference is in this edition\'s text '
                           '(Lobban\'s), not in the 1778 print; the text is left as it is.' % v[1]}
    raise ValueError(r)


def sample_rate():
    """The readings of the random sample: (items read, items that stand, items whose 1767 words have a slip of the keyers)."""
    S = [r for r in READINGS.values() if r[2].startswith('sample')]
    return len(S), sum(1 for r in S if r[3][0] in ('ok', 'fix')), sum(1 for r in S if r[3][0] == 'fix')


def place(K, it, words_of):
    """(sequence of keyed words, first framed, number framed) for an item: the words of 1767 at its place."""
    r = it['_raw']; k = r['kind']
    if k == 'moved' and 'pos67' in r: return K.main, r['pos67'], FRAME
    if k in ('note moved', 'note dropped') or (k == 'moved' and 'tnote' in r): return K.notes[r['tnote']]['toks'], 0, FRAME
    if 'jj' not in r: return None
    seq = K.notes[r['note']]['toks'] if 'note' in r else K.main
    j1, j2 = r['jj']
    return seq, j1, min(j2 - j1, FRAME)


def frame(O, pos, mark_lo, mark_hi):
    """(leaf, boxes of the crop, boxes framed) from a map of the words' indexes to the OCR's (pos). The framed words are the OCR's
    words between the nearest matched words either side; for words that 1778 adds (mark_lo == mark_hi), those two words."""
    lv = collections.Counter((O.words[k][1], O.words[k][2]) for k in pos.values()).most_common(1)[0][0]
    on = lambda k: 0 <= k < len(O.words) and (O.words[k][1], O.words[k][2]) == lv
    left = max([pos[i] for i in pos if i < mark_lo] or [None], key=lambda x: -1 if x is None else x)
    right = min([pos[i] for i in pos if i >= mark_hi and (mark_hi > mark_lo or i >= mark_lo)] or [None], key=lambda x: float('inf') if x is None else x)
    if left is None and right is None: return None
    if left is None: left = right - (mark_hi - mark_lo) - 1
    if right is None: right = left + (mark_hi - mark_lo) + 1
    ks2 = list(range(left + 1, right)) if mark_hi > mark_lo and right - left > 1 else [left, right]
    ks2 = [k for k in ks2 if on(k)]
    if not ks2: return None
    vals = sorted(pos.values())
    boxes = [O.words[k][3] for k in range(min(vals[0], ks2[0]), max(vals[-1], ks2[-1]) + 1) if on(k)]
    return lv[0], lv[1], boxes, [O.words[k][3] for k in ks2]


def locate(O, words, mark_lo, mark_hi):
    """kames_screens.locate, with the framing of frame(): the stretch of the OCR the words stand in, by their 5-grams."""
    import kames_collate as kc
    w = [kc.fs(x) for x in words]
    r = O.ix.region(w, len(O.words)) if len(w) >= 5 else None
    if not r or r[2] < 1: return None
    pos = {}
    for a, b, n in difflib.SequenceMatcher(None, w, [x[0] for x in O.words[r[0]:r[1]]], autojunk=False).get_matching_blocks():
        for t in range(n): pos[a + t] = r[0] + b + t
    return frame(O, pos, mark_lo, mark_hi) if len(pos) >= 3 else None


def on_leaf(O, words, leaf, mark_lo, mark_hi):
    """A short passage (a note of a few words) found on the leaf the keyed text gives, or the leaf before or after: the run of the
    OCR's words there that shares most words with it, in order (at least half of them)."""
    import kames_collate as kc
    w = [kc.fs(x) for x in words]; best = None
    for lf in (leaf, leaf - 1, leaf + 1):
        ks_ = [k for k, x in enumerate(O.words) if x[2] == lf and x[1] == 0]
        if not ks_: continue
        ow = [O.words[k][0] for k in ks_]
        for st in range(0, max(1, len(ow) - len(w) + 1)):
            m = difflib.SequenceMatcher(None, w, ow[st:st + 2 * len(w) + 4], autojunk=False)
            sc = sum(b.size for b in m.get_matching_blocks())
            if not best or sc > best[0]: best = (sc, lf, ks_, st, m)
    if not best or best[0] < max(2, len(w) / 2): return None
    sc, lf, ks_, st, m = best
    pos = {a + t: ks_[st + b + t] for a, b, nn in m.get_matching_blocks() for t in range(nn)}
    if mark_lo == 0 and mark_hi >= len(w):   # the whole note
        lo, hi = min(pos.values()), max(pos.values()); bx = [O.words[k][3] for k in range(lo, hi + 1)]
        return 0, lf, bx, bx
    return frame(O, pos, mark_lo, mark_hi)


def crop67(ks, W67, K, it, d, name):
    p = place(K, it, None)
    if not p: return None, None
    seq, i, n = p; lo = max(0, i - 10); hi = min(len(seq), i + n + 10)
    words = [t[0] for t in seq[lo:hi]]
    img = seq[i][7] if i < len(seq) else seq[-1][7]
    got = locate(W67.O, words, i - lo, i - lo + n)
    if not got or abs(got[1] - (img + 2)) > 1:   # not found, or found in the index of the end of the film: on the keyed text's leaf
        got = on_leaf(W67.O, words, img + 2, i - lo, i - lo + n)
    if not got: return None, None
    vol, leaf, boxes, marked = got
    im = ks.crop(W67.spec['film'][vol], os.path.join(ROOT, W67.spec['files'][vol]), leaf, boxes, marked, lines=1.2)
    f = os.path.join(d, name + '.jpg'); os.makedirs(d, exist_ok=True); im.save(f, quality=88)
    return f, (leaf, img + 2, K.surface(seq[lo:hi]), K.surface(seq[i:i + n]) + (' …' if p[2] == FRAME and len(seq) > i + n else ''))


def crop78(ks, kc, W78, X, it, d, name):
    """A crop of the 1778 film at the item's place in this edition's text."""
    r = it['_raw']; U = {u['id']: u for u in X.units}; u = U[it['unit']]
    text = u['text'] if r['part'] == 't' else u['notes'][int(r['part'][1:])]['text']
    B = kc.base_tokens(text, u.get('para', []) if r['part'] == 't' else [])
    i1, i2 = r['bi']; lo = max(0, i1 - 10); hi = min(len(B), i2 + 10)
    got = locate(W78.O, [b[0] for b in B[lo:hi]], i1 - lo, i2 - lo)
    if not got: return None
    vol, leaf, boxes, marked = got
    im = ks.crop(W78.spec['film'][vol], os.path.join(ROOT, W78.spec['files'][vol]), leaf, boxes, marked, lines=1.2)
    f = os.path.join(d, name + '_1778.jpg'); im.save(f, quality=88)
    return f, text[B[lo][1]:B[hi - 1][2]], text[B[i1][1]:B[i2 - 1][2]] if i2 > i1 else ''


def prepare():
    import keq_collate as q, kames_collate as kc, kames_screens as ks
    ks.IMG = os.path.join(CD, 'img')   # the page images of this job, in their own folder (read by kames_screens.fetch at run time)
    K, X, items, cnt, stat, ed = q.build()
    L = {it['id']: it for it in items}
    W67 = kc.Witness(q.W67); W78 = kc.Witness(q.W78)
    U = {u['id']: u for u in X.units}

    def base_words(it):
        out = []
        for p, a, b in it.get('at', []):
            u = U[it['unit']]; t = u['text'] if p == 't' else u['notes'][int(p[1:])]['text']; out.append(t[a:b].strip())
        return ' … '.join(out)

    def record(it, task, d):
        f, info = crop67(ks, W67, K, it, d, it['id'])
        if not f: return None
        leaf, want, around, framed = info
        rec = {'id': it['id'], 'task': task, 'type': it['type'], '1767 keyed text': framed,
               '1778 text': base_words(it) if it['_raw']['kind'] in ('changed', 'added') else '',
               'keyed text around': around, 'page': it.get('otherPages', ''),
               'leaf': 'https://archive.org/details/%s/page/n%d/mode/1up' % (q.F67, leaf), 'images': [f]}
        if abs(leaf - want) > 1: rec['note'] = 'leaf %d, keyed image gives %d' % (leaf, want)
        return rec

    doubt = [it for it in items if it['_check']['v67'] == 'last' or it['_check']['v78'] == 'first']
    D = []
    for it in doubt:
        rec = record(it, 'doubt', os.path.join(CD, 'doubts'))
        if not rec: print('no crop', it['id']); continue
        if it['_check']['v78'] == 'first' and 'bi' in it['_raw']:
            g = crop78(ks, kc, W78, X, it, os.path.join(CD, 'doubts'), it['id'])
            if g: rec['images'].append(g[0]); rec['1778 text around'] = g[1]
        D.append(rec)
    # the sample: by type, at least three a type, 50 in all, of the items that have 1767 words or a place in the keyed text
    pool = collections.defaultdict(list); dids = {it['id'] for it in doubt}
    for it in items:
        if it['id'] in dids or not place(K, it, None): continue
        pool[it['type']].append(it)
    R = random.Random(2026); tot = sum(len(v) for v in pool.values()); n = 50
    want = {k: max(3, round(n * len(v) / tot)) for k, v in pool.items()}
    while sum(want.values()) > n: want[max(want, key=lambda k: want[k])] -= 1
    S = []
    for k, v in sorted(pool.items()):
        for it in R.sample(v, len(v)):
            if sum(1 for s in S if s['type'] == k) >= want[k]: break
            rec = record(it, 'sample', os.path.join(CD, 'sample'))
            if rec: S.append(rec)
    third = R.sample(D, round(len(D) / 3))
    check = [dict(r, task='doubt') for r in third]
    jobs = []

    def job(name, part, model):
        f = os.path.join(RD, name + '.json')
        with open(f, 'w', encoding='utf-8') as fh: json.dump(part, fh, ensure_ascii=False, indent=1)
        o = os.path.join(RD, 'out', '%s_%s.json' % (name, model.split()[-1].lower()))
        jobs.append({'task': '%s: %d items, %d images' % (name, len(part), sum(len(p['images']) for p in part)), 'model': model,
                     'prompt': 'Read %s and follow it. Batch: %s. Output: %s.' % (PROMPT, f, o)})
    os.makedirs(os.path.join(RD, 'out'), exist_ok=True)
    h = -(-len(D) // 2)
    job('keq_c67_doubts_1', D[:h], 'Claude Sonnet'); job('keq_c67_doubts_2', D[h:], 'Claude Sonnet')
    O = S + check; R.shuffle(O); k3 = -(-len(O) // 3)
    for k in range(3): job('keq_c67_check_%d' % (k + 1), O[k * k3:(k + 1) * k3], 'Claude Opus')
    with open(os.path.join(RD, 'keq_c67.json'), 'w', encoding='utf-8') as fh: json.dump(jobs, fh, ensure_ascii=False, indent=1)
    print('doubts', len(D), 'sample', len(S), collections.Counter(s['type'] for s in S), 'checked doubts', len(check))
    for j in jobs: print(' ', j['model'], j['task'])


if __name__ == '__main__':
    if sys.argv[1:] == ['prepare']: prepare()
