# mvg_1800.py: the third edition of the Discourse (London 1800, "corrected and enlarged") against the second (1799), the base of
# mackintosh-discourse-1799: its changes of wording and the notes and passages it adds, read on the page images of the ECCO film
# (archive.org bim_eighteenth-century_a-discourse-on-the-study_mackintosh-james-sir_1800) by tools/transcription/mvg_ds1800.py:
# a first reading of every page by Claude Sonnet (work/mackintosh/ds1800/out_NN.json, gathered in round1.json); each change then
# confirmed where both OCRs of the film (archive.org's and Tesseract's) read the 1800 words at that place, or else checked by
# Claude Opus on a crop of its lines (check_items.json, out2_NN.json); each addition checked by Claude Opus on its pages.
#   make: -> work/mackintosh/ds/changes1800.json, the items of the "1800 edition" layer. Changes no more than two words apart
#         are one item, and changes up to six words apart when both have ten words or more (as psi06_collate.py). The additions
#         stand at the place of their mark (a note) or after the sentence they follow (a passage).
#   mark(sections): used by mvg_data.py ds: each item marked in data.json as the viewer composes a unit (viewer/compose.js): a
#         span v73 on the 1799 words it changes or drops, a span d58 with the 1800 words after them or at the place of an addition.
# Usage: python3 tools/transcription/mvg_1800.py make
import collections, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from nle import Split

ED = 'mackintosh-discourse-1799'; FILM = 'bim_eighteenth-century_a-discourse-on-the-study_mackintosh-james-sir_1800'
R1 = os.path.join(WORK, 'mackintosh', 'ds1800'); OUTF = os.path.join(WORK, 'mackintosh', 'ds', 'changes1800.json')
LEAF0 = 3   # the film's leaf n holds p. n-3
TITLE = '1800 reading'   # the title of the d58 spans, and the layer's otherTitle
PB = '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>'   # the edition's viewer.pageBreak (mvg_edition.py)

# changes of the first reading left out, with the reason
DROP = [(('D.42', 'leurs', 'leur'), '1799 also reads "leur prisonniers" (both copies, read by Claude Opus): FIX_DS of mvg_data.py'),
        (('D.32', '', 'to'), '"scarce to to be perceived": the second "to" opens a line of 1800, a misprint, not a change of wording')]
# words that 1800 adds after the mark that ends the 1799 words before them (the first reading gives the place before the mark)
AFTER = {('D.5', 345), ('D.8', 937), ('D.22', 1392), ('D.23', 466), ('D.28', 1170)}
# a check that narrows a change: only these words change
NARROW = {'X081': ('legis', 'leges')}
# checks whose crop stops inside the change (Claude Opus "unsure"): the first reading stands; its words past the edge of the crop
# are read by both OCRs of the film (mvg_align.Stream on leaves 20, 29 and 35)
OCR_TAIL = {'X027': 'honest to be provoked to violence by injustice. Amidst', 'X042': 'amiable dispositions and spotless purity of life.',
            'X051': 'acquitted'}
# the additions: their kind, the pages they run over, and what is unsure
KIND = {'13': 'a passage with two notes', '15a': 'a paragraph', '15b': 'a paragraph', '22': 'two sentences'}
LAST = {'7': 27, '13': 37, '15b': 44, '19': 55}
UNSURE = {'13': ' The two notes stand at the foot of p. 37, which the check did not see: their words are the first reading, and agree '
                'with Winch and with the Tesseract OCR of the film; their punctuation was not checked.',
          '19': ' The mark after “Works” looks like a semicolon; it may be a comma.',
          '23': ' The Greek is as printed, with the accents and breathings the readers saw; not sure: a comma after “ουν”, the grave of '
                '“τὼν”, no breathing on “ετι”. Mackintosh’s note † on “Metaphys. lib. ii. cap. ult.” is given at its place.'}
NOTE_IN = re.compile(r'\s*⟨note after [“"](.+?)[”"]:⟩\s*(.*?)(?=\s*⟨note after|\s*$)', re.S)


def words(t): return re.findall(r'[^\W_]+', t)


def tidy(t):
    t = re.sub(r'\s+', ' ', t).strip()
    return re.sub(r' ([,;:.!?”’)])', r'\1', t)


def link(page): return 'https://archive.org/details/%s/page/n%d/mode/1up' % (FILM, page + LEAF0)


def text_units():   # the units of work/mackintosh/ds/data.json as the converter splits them (text.json)
    D = json.load(open(os.path.join(WORK, 'mackintosh', 'ds', 'data.json'), encoding='utf-8'))
    return {u['id']: u for u in Split(D['sections'], lambda s: {'id': s['id']}, PB, TITLE).units}


def part_text(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


def make():
    R = json.load(open(os.path.join(R1, 'round1.json'), encoding='utf-8'))
    C = json.load(open(os.path.join(R1, 'check_items.json'), encoding='utf-8'))
    O = {}
    for f in sorted(os.listdir(R1)):
        if re.fullmatch(r'out2_\d+\.json', f):
            for it in json.load(open(os.path.join(R1, f), encoding='utf-8'))['items']: O[it['id']] = it
    xid = {json.dumps(c['change'], sort_keys=True): c['id'] for c in C if 'change' in c}
    U = text_units(); count = collections.Counter(); dropped = []
    # ---- changes ----
    ch = []
    for c in R['changes']:
        cid = xid.get(json.dumps(c, sort_keys=True)); u, p, a, b = c['at']
        y99, y00 = c['y1799'], c['y1800']
        if any((u, y99, y00) == k for k, why in DROP):
            dropped.append((u, y99, y00)); continue
        if cid:
            o = O[cid]; assert o['agrees'] or cid == 'X059', cid
            assert not o['same_as_1799'], cid
            if cid in OCR_TAIL:
                assert not o['sure'] and y00.endswith(OCR_TAIL[cid]) and y00.startswith(o['y1800']), cid; how = 'opus+ocr'
            else:
                assert o['sure'], cid; y00 = o['y1800']; how = 'opus'
            if cid in NARROW:
                old, new = NARROW[cid]; k = y99.index(old); a += k; b = a + len(old); y99, y00 = old, new
        else:
            assert c['ok2'], c; how = 'ocr'
        t = part_text(U[u], p)
        if a == b and (u, a) in AFTER:
            while t[a] in ',;:.!?”’': a += 1
            b = a
        if t[a:b] != y99:   # an offset moved by a later FIX: the same words nearest the old place
            ks = [m.start() for m in re.finditer(re.escape(y99), t)] if y99 else []
            assert ks, (u, p, a, b, y99, t[a:b]); k = min(ks, key=lambda k: abs(k - a)); b, a = k + len(y99), k
        ch.append({'unit': u, 'part': p, 'a': a, 'b': b, 'y1799': y99, 'y1800': y00, 'page': c['page'], 'how': how})
        count[how] += 1
    assert len(dropped) == len(DROP), dropped
    # ---- groups ----
    by = collections.defaultdict(list)
    for c in ch: by[(c['unit'], c['part'])].append(c)
    items = []
    for (u, p), cs in by.items():
        cs.sort(key=lambda c: (c['a'], c['b'])); t = part_text(U[u], p); paras = set(U[u].get('para', [])) if p == 't' else set()
        groups = [[cs[0]]]
        for c in cs[1:]:
            g = groups[-1]; gap = t[g[-1]['b']:c['a']]; n = len(words(gap))
            size = lambda x: max(len(words(x['y1799'])), len(words(x['y1800'])))
            near = n <= 2 or (n <= 6 and size(g[-1]) >= 10 and size(c) >= 10)
            if c['a'] >= g[-1]['b'] and near and not any(g[-1]['b'] < q < c['a'] for q in paras): g.append(c)
            else: groups.append([c])
        for g in groups:
            A, B = g[0]['a'], max(c['b'] for c in g)
            while A < B and t[A] == ' ': A += 1
            if A < B and not t[A].isalnum():   # words added before a mark: the item starts at the word before them
                while A > 0 and not t[A - 1].isalnum(): A -= 1
                while A > 0 and t[A - 1].isalnum(): A -= 1
            other = ''; pos = A
            for c in g:
                other += t[pos:c['a']] + ((' %s ' % c['y1800']) if c['a'] == c['b'] else c['y1800']); pos = c['b']
            other = tidy(other)
            while A < B and t[A] == ' ': A += 1
            while B > A and t[B - 1] == ' ': B -= 1
            hows = {c['how'] for c in g}
            it = {'unit': u, 'part': p, 'page': min(c['page'] for c in g), 'how': sorted(hows), 'changes': len(g)}
            if A == B:   # words that 1800 adds
                q = A
                if 0 < q and t[q - 1] == ' ': q -= 1
                it.update({'type': 'added in 1800', 'at': None, 'pos': q, 'reading': ' ' + other, 'passage': '', 'otherPassage': other})
            elif not other:
                it.update({'type': 'dropped in 1800', 'at': [A, B], 'pos': None, 'reading': None, 'passage': t[A:B], 'otherPassage': ''})
            else:
                it.update({'type': 'changed in 1800', 'at': [A, B], 'pos': B, 'reading': ' ' + other, 'passage': t[A:B], 'otherPassage': other})
            items.append(it)
    # ---- additions ----
    add = {}
    for a in R['additions']:
        if a['winch']: add[a['winch']] = a
    inner = [a for a in R['additions'] if not a['winch']]
    assert len(inner) == 1 and inner[0]['after'].startswith('Metaphys. lib. ii. cap. ult.')   # Mackintosh's note † in note 23
    for w, a in add.items():
        o = O['Y' + w]; txt = o['text'].strip()
        # the notes inside an addition, at their marks
        ins = NOTE_IN.findall(txt); txt = NOTE_IN.sub('', txt) if ins else txt
        if w == '23':   # the check gives Mackintosh's note † inside the addition; the first reading gave it apart (Yp59)
            assert [(x, tidy(n)) for x, n in ins] == [('Metaphys. lib. ii. cap. ult.', tidy(O['Yp59']['text']))], ins
        txt = tidy(txt)
        for after, note in ins:
            k = txt.index(after) + len(after); assert txt.count(after) == 1, after
            txt = txt[:k] + ' (note: %s)' % tidy(note) + txt[k:]
        hits = []
        for uid, x in U.items():
            for p in ['t'] + ['n%d' % i for i in range(len(x.get('notes', [])))]:
                t = part_text(x, p); k = t.find(a['after'])
                while k >= 0: hits.append((uid, p, k + len(a['after']))); k = t.find(a['after'], k + 1)
        assert len(hits) == 1, (w, hits)
        uid, p, q = hits[0]; t = part_text(U[uid], p)
        kind = KIND.get(w, 'a note')
        if kind == 'a note': reading = ' (note: %s)' % txt
        elif q in set(U[uid].get('para', [])): reading = txt + ' '   # a paragraph of its own, at the start of the next
        else: reading = ' ' + txt
        last = LAST.get(w)
        items.append({'unit': uid, 'part': p, 'page': a['page'], 'last': last, 'how': ['opus'], 'winch': w, 'kind': kind,
                      'type': ('note added in 1800' if kind == 'a note' else 'passage added in 1800'), 'at': None, 'pos': q,
                      'reading': reading, 'passage': '', 'otherPassage': txt, 'unsure': UNSURE.get(w, '')})
    # ---- ids, content ----
    order = {uid: i for i, uid in enumerate(U)}
    items.sort(key=lambda i: (order[i['unit']], i['part'] != 't', i['part'], i['at'][0] if i['at'] else i['pos'], i['at'] is None))
    HOW = {('ocr',): ' Read on the page image by Claude Sonnet; both OCRs of the film read the same words.',
           ('opus',): ' Read on the page image by Claude Sonnet and checked by Claude Opus.',
           ('opus+ocr',): ' Read on the page image by Claude Sonnet and checked by Claude Opus; the words past the edge of the crop '
                          'read by both OCRs of the film.'}
    WHAT = {'changed in 1800': 'Other words in 1800.', 'added in 1800': '1800 adds these words.',
            'dropped in 1800': '1800 leaves these words out.'}
    for k, it in enumerate(items):
        it['id'] = 'D1800~%03d' % (k + 1)
        if 'winch' in it:
            it['content'] = 'The third edition adds %s here (Winch, note %s).' % (it['kind'], re.sub(r'[ab]$', '', it['winch'])) + HOW[('opus',)] + it['unsure']
        else:
            h = tuple(it['how'])
            it['content'] = WHAT[it['type']] + (HOW[h] if h in HOW else ' Read on the page image by Claude Sonnet; checked by Claude '
                                                 'Opus, or both OCRs of the film read the same words.')
        it['otherPages'] = ('1800, p. %d' % it['page']) if not it.get('last') else ('1800, pp. %d–%d' % (it['page'], it['last']))
        it['otherLink'] = link(it['page'])
    # no reading inside the words of another item, no two items on the same words
    cover = collections.defaultdict(set)
    for it in items:
        if it['at']:
            for q in range(*it['at']):
                assert q not in cover[(it['unit'], it['part'])], it['id']; cover[(it['unit'], it['part'])].add(q)
    for it in items:
        if it['at'] is None: assert it['pos'] not in cover[(it['unit'], it['part'])] or it['pos'] - 1 not in cover[(it['unit'], it['part'])], it['id']
    stat = collections.Counter(i['type'] for i in items)
    out = {'title': TITLE, 'film': FILM, 'leaf0': LEAF0, 'items': items,
           'counts': {'changes read': len(R['changes']), 'changes left out': [list(k) + [why] for k, why in DROP],
                      'changes kept': len(ch), 'confirmed by both OCRs': count['ocr'], 'checked by Claude Opus': count['opus'] + count['opus+ocr'],
                      'items': dict(stat), 'additions': len(add)}}
    os.makedirs(os.path.dirname(OUTF), exist_ok=True)
    json.dump(out, open(OUTF, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(OUTF, out['counts'])


# ---------- the marks in data.json, composed as viewer/compose.js composes a unit ----------
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#x27;')


def render(part, vars_, breaks):
    t = part['text']; n = len(t); ital = [0] * n; ref = [''] * n; addv = [''] * n
    for a, b in part.get('i', []):
        for q in range(a, min(b, n)): ital[q] = 1
    for a, b, x in part.get('xr', []):
        for q in range(a, min(b, n)): ref[q] = x
    for a, b, v in vars_:
        for q in range(a, min(b, n)): addv[q] = v
    out = []; i = 0
    while i < n:
        if i in breaks: out.append(breaks[i])
        j = i + 1
        while j < n and j not in breaks and (addv[j], ref[j], ital[j]) == (addv[i], ref[i], ital[i]): j += 1
        h = esc(t[i:j])
        if ital[i]: h = '<i>' + h + '</i>'
        if ref[i]: h = '<a class="xr" href="#%s">%s</a>' % (ref[i], h)
        if addv[i]: h = '<span class="v73" data-v="%s">%s</span>' % (addv[i], h)
        out.append(h); i = j
    if n in breaks: out.append(breaks[n])
    return ''.join(out)


def compose(u, vars_, old):
    """vars_: part -> [[a, b, id]]; old: part -> pos -> [(id, text)] in the layer's order."""
    tb = {}
    def add(b, pos, h): b[pos] = b.get(pos, '') + h
    for q in u.get('para', []):
        if 0 < q < len(u['text']): add(tb, q, '<span class="para"></span>')
    pbat = {at: PB.replace('{vol}', vol).replace('{scan}', str(scan)).replace('{printed}', esc(pr)) for at, vol, scan, pr in u.get('pb', [])}
    span = lambda vid, txt: '<span class="d58" data-v="%s" title="%s">%s</span>' % (vid, esc(TITLE), esc(txt))
    for q in sorted(set(old.get('t', {})) | set(pbat)):
        for vid, txt in old.get('t', {}).get(q, []): add(tb, q, span(vid, txt))
        if q in pbat: add(tb, q, pbat[q])
    h = render(u, vars_.get('t', []), tb)
    notes = []
    for ni, nt in enumerate(u.get('notes', [])):
        nb = {}
        for q, xs in old.get('n%d' % ni, {}).items():
            for vid, txt in xs: add(nb, q, span(vid, txt))
        notes.append(render(nt, vars_.get('n%d' % ni, []), nb))
    return h, notes


def mark(sections, report):
    V = json.load(open(OUTF, encoding='utf-8'))
    assert V['title'] == TITLE
    X = Split(sections, lambda s: {'id': s['id']}, PB, TITLE)
    U = {u['id']: u for u in X.units}
    vars_ = collections.defaultdict(lambda: collections.defaultdict(list))
    old = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    for it in V['items']:
        u = U[it['unit']]; t = u['text'] if it['part'] == 't' else u['notes'][int(it['part'][1:])]['text']
        if it['at']:
            a, b = it['at']; assert t[a:b] == it['passage'], (it['id'], t[a:b], it['passage'])
            vars_[it['unit']][it['part']].append([a, b, it['id']])
        if it['reading'] is not None: old[it['unit']][it['part']][it['pos']].append((it['id'], it['reading']))
    n = 0
    for s in sections:
        u = U[s['id']]
        h, notes = compose(u, {}, {})
        assert h == s['html'] and notes == [x['html'] for x in s['notes']], s['id']   # the composer rebuilds the unmarked text
        if s['id'] not in vars_ and s['id'] not in old: continue
        h, notes = compose(u, vars_[s['id']], old[s['id']])
        s['html'] = h
        for x, nh in zip(s['notes'], notes): x['html'] = nh
        n += 1
    report['1800 items marked'] = len(V['items']); report['units with 1800 items'] = n


if __name__ == '__main__':
    if sys.argv[1:] == ['make']: make()
    else: sys.exit('usage: mvg_1800.py make')
