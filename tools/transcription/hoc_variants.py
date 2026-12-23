# hoc_variants.py [key ...]: the readings of the first print for hutcheson-laughter-1729 (lau) and hutcheson-fable-1729 (fab):
# where Arbuckle's Dublin Weekly Journal (Nos X-XII, 1725; XLV-XLVII, 1725/6; Oxford copy, archive.org dublinweeklyjou00unkngoog)
# differs from the Collection of 1729, the edition's text. Run after tools/transcription/hoc_data.py and before
# tools/convert_hutcheson_occasional.py. It marks work/hutcheson_occasional/<key>/data.json in the collection's way (as the
# Institutio and Vattel builds do): a span class "v73" data-v=<id> on the 1729 words of an item, a span class "d58" (title
# OLD_TITLE) holding the journal's words where 1729 drops them, notes added in 1729 flagged "added", and the items in "vars".
# The converter makes layers/journal.json from them. Running it again gives the same file (the marks are recomputed).
# The journal's text: work/hutcheson_occasional/<key>/journal.json (hoc_data.py, from the page transcription HDJ25, read and
# checked as the base was). Each paper is cut into words in both texts (letters and digits, with apostrophes inside a word;
# case, long s, stops and italics set aside) and aligned by difflib. Every difference is an item:
#  - "word": other words; "spelling": the same words spelt or divided otherwise (kind());
#  - "added in 1729": words of 1729 the journal does not have (at: the words);
#  - "not in 1729": words of the journal 1729 drops (no at; otherReadings: the journal's words, after the word before);
#  - "note added in 1729": the journal has no footnotes; each footnote of 1729 is an item (at: the whole note);
#  - "moved": a passage of the journal (one or more sentences) that 1729 prints in another place (found by its word trigrams:
#    reorder()); its words are compared where 1729 has them. None is found in these six papers.
# A difference that touches words lost in the journal's copy (a [...] or [?] of the transcription, a part word next to one, a
# line-end hyphen whose other half is lost) is not reported: the copy is blotted and cut, the 1729 text is not.
# An item whose words overlap an earlier item's is kept unplaced (placed false).
import collections, difflib, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoc_common import EDS, BYKEY, ROOT, W
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from nle import Split, dump, load
OLD_TITLE = 'Dublin Weekly Journal reading'
DJ = 'dublinweeklyjou00unkngoog'
DJPAGE = {31: 37, 32: 38, 35: 41, 36: 42, 39: 45, 40: 46, 41: 47, 171: 179, 172: 180, 173: 181, 175: 183, 176: 184, 177: 185, 179: 187, 180: 188, 181: 189}
ISSUE = {'10': 'No X, 5 June 1725', '11': 'No XI, 12 June 1725', '12': 'No XII, 19 June 1725', '45': 'No XLV, 4 February 1725/6',
         '46': 'No XLVI, 12 February 1725/6', '47': 'No XLVII, 19 February 1725/6'}
WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*")
WILD = '\x00'


def norm(w):
    return w.lower().replace('’', "'").replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe')


def base_tokens(units, chap):
    out = []
    for u in units:
        if u['div'] != 'N' or u['chap'] != chap: continue
        for m in WORD.finditer(u['text']): out.append((norm(m.group()), u['id'], 't', m.start(), m.end()))
    return out


def journal_tokens(paras):
    """[(norm, paragraph, start, end, scan, sentence)] and the paragraph texts. Sentences end at . ? ! or : before a capital."""
    out = []; texts = []; seg = 0
    for k, p in enumerate(paras):
        h = p['html']; scan = p['scans'][0]; t = ''; segs = []
        for part in re.split(r'(<span class="pb" data-pg="[^"]*">[^<]*</span>)', h):
            m = re.match(r'<span class="pb" data-pg="HDJ25:(\d+)">', part)
            if m: scan = int(m.group(1)); continue
            x = html.unescape(re.sub(r'<[^>]+>', '', part)); segs.append((len(t), scan)); t += x
        texts.append(t)
        def scan_at(i): return [s for a, s in segs if a <= i][-1]
        ends = {m.end() for m in re.finditer(r'[.?!:][’”]?(?=\s+[“‘]?[A-Z])', t)}
        seg += 1
        for m in re.finditer(r'\S+', t):
            ch = m.group()
            if '[' in ch or ']' in ch or re.search(r'\w-$', ch):
                out.append((WILD, k, m.start(), m.end(), scan_at(m.start()), seg))
            else:
                for w in WORD.finditer(ch):
                    out.append((norm(w.group()), k, m.start() + w.start(), m.start() + w.end(), scan_at(m.start()), seg))
            if m.end() in ends: seg += 1
    return out, texts


def ptext(u, a, b):
    """The unit's text from a to b, with ' ¶ ' where a paragraph begins inside it."""
    cut = [p for p in u.get('para', []) if a < p < b]; out = []; last = a
    for p in cut: out += [u['text'][last:p].rstrip(), ' ¶ ']; last = p
    return ''.join(out) + u['text'][last:b]


FUNC = {'the', 'this', 'that', 'these', 'those', 'then', 'than', 'they', 'there', 'their', 'who', 'which', 'whom', 'his', 'is', 'it',
        'in', 'on', 'an', 'a', 'of', 'to', 'at', 'as', 'or', 'and', 'but', 'by', 'for', 'from', 'with', 'be', 'he', 'we', 'me'}


def skel(w):
    """The consonants of a word, doubled letters single: two spellings of one word mostly share it (Stroaks, Strokes)."""
    return re.sub(r'(.)\1+', r'\1', re.sub(r'[aeiouy]', '', w)) if len(w) >= 4 else w


ABBR = {'thro': 'through', 'tho': 'though', 'thorow': 'thorough', "'tis": 'it is', "tis": 'it is'}


def kind(B, J):
    """'spelling' or 'word'. Spelling: the same letters once spaces, apostrophes and the abbreviations thro, tho, thorow are set
    aside, or, word for word, two forms close in letters (difflib ratio 0.75, words of four letters or more) or with the same
    consonants; a difference in a short function word (the, these, his, on ...) is a word. Words divided otherwise: spelling if
    the letters agree to 0.9."""
    b = [ABBR.get(x[0], x[0]) for x in B]; j = [ABBR.get(x[0], x[0]) for x in J]
    bj, jj = re.sub(r"[' ]", '', ''.join(b)), re.sub(r"[' ]", '', ''.join(j))
    if bj == jj: return 'spelling'
    if len(b) != len(j): return 'spelling' if difflib.SequenceMatcher(None, bj, jj).ratio() >= 0.9 else 'word'
    for x, y in zip(b, j):
        if x == y: continue
        if x in FUNC or y in FUNC: return 'word'
        if not ((difflib.SequenceMatcher(None, x, y).ratio() >= 0.75 and min(len(x), len(y)) >= 4) or skel(x) == skel(y)): return 'word'
    return 'spelling'


def split(op, i1, i2, j1, j2, B, J):
    """A replacement whose two sides differ in length by three words or more: the shorter side is set against the stretch of the
    longer side its words resemble most; the rest of the longer side is an addition or an omission of its own."""
    if op != 'replace' or abs((i2 - i1) - (j2 - j1)) < 3: return [(op, i1, i2, j1, j2)]
    short_b = (i2 - i1) < (j2 - j1)
    S = [x[0] for x in (B[i1:i2] if short_b else J[j1:j2])]; L = [x[0] for x in (J[j1:j2] if short_b else B[i1:i2])]
    best = max(range(len(L) - len(S) + 1), key=lambda o: sum(difflib.SequenceMatcher(None, a, b).ratio() for a, b in zip(S, L[o:o + len(S)])))
    if sum(difflib.SequenceMatcher(None, a, b).ratio() for a, b in zip(S, L[best:best + len(S)])) < 0.5 * len(S):
        return [(op, i1, i2, j1, j2)]
    if short_b:
        out = [('insert', i1, i1, j1, j1 + best), ('replace', i1, i2, j1 + best, j1 + best + len(S)), ('insert', i2, i2, j1 + best + len(S), j2)]
    else:
        out = [('delete', i1, i1 + best, j1, j1), ('replace', i1 + best, i1 + best + len(S), j1, j2), ('delete', i1 + best + len(S), i2, j2, j2)]
    return [o for o in out if o[2] > o[1] or o[4] > o[3]]


def reorder(B, JT):
    """Passages the 1729 text moves: each sentence of the journal is placed by the median position in the 1729 text of its word
    trigrams that occur once there (a sentence with fewer than three goes with the one before); the sentences outside the longest
    run in order are moved. Returns the journal's tokens in the 1729 order and the runs of moved sentences."""
    bw = [x[0] for x in B]; idx = collections.defaultdict(list)
    for i in range(len(bw) - 2): idx[tuple(bw[i:i + 3])].append(i)
    segs = sorted({x[5] for x in JT}); pos = {}
    for g in segs:
        w = [x[0] for x in JT if x[5] == g and x[0] != WILD]
        hits = sorted(idx[t][0] for t in (tuple(w[i:i + 3]) for i in range(len(w) - 2)) if len(idx.get(t, ())) == 1)
        if len(hits) >= 3: pos[g] = hits[len(hits) // 2]
    seq = [g for g in segs if g in pos]   # the longest increasing run of positions
    best = {}; prev = {}
    for g in seq:
        c = [q for q in best if pos[q] < pos[g]]
        q = max(c, key=lambda q: best[q]) if c else None
        best[g] = best[q] + 1 if q is not None else 1; prev[g] = q
    g = max(best, key=lambda q: best[q]) if best else None; keep = set()
    while g is not None: keep.add(g); g = prev[g]
    key = {}; last = -1; moved = []
    for g in segs:
        if g in pos and g not in keep:
            key[g] = pos[g]
            if moved and moved[-1][-1] == g - 1: moved[-1].append(g)
            else: moved.append([g])
        elif g in pos: last = key[g] = pos[g]
        else:   # with the sentence before
            key[g] = key[g - 1] if g - 1 in key else last
            if moved and moved[-1][-1] == g - 1: moved[-1].append(g)
    order = sorted(segs, key=lambda g: (key[g], g))
    return [x for g in order for x in JT if x[5] == g], moved


def compute(ed, units):
    """The items, with their places (at, otherReadings, wholeNotes) in the units' text; and the number of places left out as lost."""
    key = EDS[ed]['key']; U = {u['id']: u for u in units}
    J = json.load(open(os.path.join(W, key, 'journal.json'), encoding='utf-8'))
    items = []; lost = 0
    for piece, paras in J.items():
        chap = piece.split('.')[1]
        B = base_tokens(units, chap); JT, jtexts = journal_tokens(paras)
        J0 = JT; JT, moved = reorder(B, JT)
        sm = difflib.SequenceMatcher(None, [x[0] for x in B], [x[0] for x in JT], autojunk=False)
        k = 0
        ops = [o for oc in sm.get_opcodes() for o in split(*oc, B, JT)]

        def where(scan):
            return {'otherPages': 'Dublin Weekly Journal, %s, p. %d' % (ISSUE[chap], DJPAGE[scan // 10]),
                    'otherLink': 'https://archive.org/details/%s/page/n%d/mode/1up' % (DJ, scan // 10)}
        # the moved passages: one item on the 1729 words they align with, unit by unit
        for run in moved:
            got = sorted(i1 + t for op, i1, i2, j1, j2 in ops if op == 'equal' for t in range(i2 - i1) if JT[j1 + t][5] in run)
            if not got: continue
            f = next(i for i, x in enumerate(J0) if x[5] == run[0])
            w = ' '.join(jtexts[x[1]][x[2]:x[3]] for x in J0[max(0, f - 6):f] if x[0] != WILD)
            byunit = collections.OrderedDict()
            for i in range(got[0], got[-1] + 1): byunit.setdefault(B[i][1], []).append(B[i])
            for q, (uid, xs) in enumerate(byunit.items()):
                k += 1
                items.append(dict({'id': 'dwj.%s.%03d' % (chap, k), 'unit': uid, 'type': 'moved', 'placed': True,
                                   'content': ('The journal prints this passage in another place, after “… %s”. Its words are compared '
                                               'where 1729 has them.' % w) if q == 0 else 'Moved: continued from the previous section.',
                                   'passage': ptext(U[uid], xs[0][3], xs[-1][4]), 'at': [['t', xs[0][3], xs[-1][4]]]}, **where(J0[f][4])))
        for op, i1, i2, j1, j2 in ops:
            if op == 'equal': continue
            if op == 'replace' and [x[0] for x in B[i1:i2]] == [x[0] for x in JT[j1:j2]]: continue
            if any(x[0] == WILD for x in JT[j1:j2]) or (j1 > 0 and JT[j1 - 1][0] == WILD and op == 'delete') or \
                    (j2 < len(JT) and JT[j2][0] == WILD and op == 'delete'):
                lost += 1; continue
            jt = JT[j1:j2]
            other = ' ¶ '.join(jtexts[p][min(x[2] for x in jt if x[1] == p):max(x[3] for x in jt if x[1] == p)]
                               for p in sorted({x[1] for x in jt})) if jt else ''
            scan = jt[0][4] if jt else (JT[j1 - 1][4] if j1 else JT[0][4])
            if op == 'insert':   # the journal's words, after the word before (or before the first word of the paper)
                a = B[i1 - 1] if i1 else B[0]
                k += 1
                items.append(dict({'id': 'dwj.%s.%03d' % (chap, k), 'unit': a[1], 'type': 'not in 1729',
                                   'content': 'In the journal only.', 'placed': True, 'passage': '', 'otherPassage': other,
                                   'otherReadings': [['t', a[4] if i1 else a[3], (' ' + other) if i1 else (other + ' ')]]}, **where(scan)))
                continue
            byunit = collections.OrderedDict()
            for x in B[i1:i2]: byunit.setdefault(x[1], []).append(x)
            typ = 'added in 1729' if op == 'delete' else kind(B[i1:i2], jt)
            for q, (uid, xs) in enumerate(byunit.items()):
                a, b = xs[0][3], xs[-1][4]; k += 1
                it = {'id': 'dwj.%s.%03d' % (chap, k), 'unit': uid, 'type': typ, 'placed': True,
                      'content': {'added in 1729': 'Not in the journal.', 'spelling': 'Spelt or divided otherwise in the journal.',
                                  'word': 'Other words in the journal.'}[typ] if q == 0 or typ == 'added in 1729' else
                                 'Continued from the previous section, where the journal\'s reading is given.',
                      'passage': ptext(U[uid], a, b), 'at': [['t', a, b]]}
                if typ != 'added in 1729' and q == 0: it['otherPassage'] = other
                it.update(where(scan)); items.append(it)
        for u in units:   # the footnotes of 1729
            if u['div'] != 'N' or u['chap'] != chap: continue
            for i, nt in enumerate(u.get('notes', [])):
                k += 1
                items.append({'id': 'dwj.%s.%03d' % (chap, k), 'unit': u['id'], 'type': 'note added in 1729',
                              'content': 'Footnote %s: added in 1729; the journal has no footnotes.' % nt['mark'], 'placed': True,
                              'passage': nt['text'], 'at': [['n%d' % i, 0, len(nt['text'])]], 'wholeNotes': [i]})
    order = {u['id']: i for i, u in enumerate(units)}
    items.sort(key=lambda it: (order[it['unit']], (it.get('at') or it['otherReadings'])[0][0] != 't', (it.get('at') or it['otherReadings'])[0][1]))
    claimed = collections.defaultdict(set)   # one item a character: a later overlapping item is not placed
    for it in items:
        for p, a, b in it.get('at', []):
            c = claimed[(it['unit'], p)]
            if c & set(range(a, b)):
                it['placed'] = False; it.pop('at'); it.pop('wholeNotes', None); break
            c |= set(range(a, b))
    return items, lost


# ---------- the marks in data.json, composed as the viewer composes a unit (viewer/compose.js) ----------
def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#x27;')


def render(part, vars_, breaks):
    t = part['text']; n = len(t); ital = [0] * n; addv = [''] * n
    for a, b in part.get('i', []):
        for q in range(a, min(b, n)): ital[q] = 1
    for a, b, v in vars_:
        for q in range(a, min(b, n)): addv[q] = v
    out = []; i = 0
    while i < n:
        if i in breaks: out.append(breaks[i])
        j = i + 1
        while j < n and j not in breaks and (addv[j], ital[j]) == (addv[i], ital[i]): j += 1
        h = esc(t[i:j])
        if ital[i]: h = '<i>' + h + '</i>'
        if addv[i]: h = '<span class="v73" data-v="%s">%s</span>' % (addv[i], h)
        out.append(h); i = j
    if n in breaks: out.append(breaks[n])
    return ''.join(out)


def compose(u, its, page_break):
    vars_ = collections.defaultdict(list); old = collections.defaultdict(lambda: collections.defaultdict(list))
    for it in its:
        for p, a, b in it.get('at', []): vars_[p].append([a, b, it['id']])
        for p, pos, txt in it.get('otherReadings', []):
            old[p][pos].append('<span class="d58" data-v="%s" title="%s">%s</span>' % (it['id'], esc(OLD_TITLE), esc(txt)))
    tb = {}
    def add(pos, h): tb[pos] = tb.get(pos, '') + h
    for q in u.get('para', []):
        if 0 < q < len(u['text']): add(q, '<span class="para"></span>')
    pbat = {at: page_break.replace('{vol}', vol).replace('{scan}', str(scan)).replace('{printed}', esc(pr)) for at, vol, scan, pr in u.get('pb', [])}
    for q in sorted(set(old['t']) | set(pbat)):
        for h in old['t'].get(q, []): add(q, h)
        if q in pbat: add(q, pbat[q])
    h = render(u, vars_['t'], tb)
    notes = []
    for ni, nt in enumerate(u.get('notes', [])):
        nb = {}
        for q, hs in old['n%d' % ni].items(): nb[q] = ''.join(hs)
        notes.append(render(nt, vars_['n%d' % ni], nb))
    return h, notes


def head(s):
    return {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind'], 'pages': []}


def mark(key):
    ed = BYKEY[key]; path = os.path.join(W, key, 'data.json'); D = load(path)
    PB = load(os.path.join(ROOT, 'editions', ed, 'edition.json'))['viewer']['pageBreak']
    X = Split(D['sections'], head, PB, OLD_TITLE)   # the text, with any earlier marks set aside
    items, lost = compute(ed, X.units)
    by = collections.defaultdict(list)
    for it in items: by[it['unit']].append(it)
    for s, u in zip(D['sections'], X.units):
        h, notes = compose(u, by.get(u['id'], []), PB)
        s['html'] = h
        whole = {i for it in by.get(u['id'], []) for i in it.get('wholeNotes', [])}
        for i, nt in enumerate(s['notes']):
            nt['html'] = notes[i]; nt.pop('added', None)
            if i in whole: nt['added'] = True
    D['vars'] = [{k: v for k, v in it.items() if k not in ('at', 'otherReadings', 'wholeNotes')} for it in items]
    D['varsLost'] = lost
    dump(D, path)
    # the marks read back as they were placed
    Y = Split(D['sections'], head, PB, OLD_TITLE)
    assert [u['text'] for u in Y.units] == [u['text'] for u in X.units]
    for it in items:
        assert Y.var_at.get(it['id'], []) == it.get('at', []), (it['id'], Y.var_at.get(it['id']), it.get('at'))
        assert Y.older.get(it['id'], []) == it.get('otherReadings', []), it['id']
        assert Y.whole.get(it['id'], []) == it.get('wholeNotes', []), it['id']
    n = collections.Counter(it['type'] for it in items)
    print('%s: %d items %s, unplaced %d, lost places %d' % (key, len(items), dict(n), sum(not it['placed'] for it in items), lost))


if __name__ == '__main__':
    for key in sys.argv[1:] or ['lau', 'fab']: mark(key)
