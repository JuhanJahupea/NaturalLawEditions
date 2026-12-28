# off_earliest.py: the earliest witness of the source passages of De officio (1673) in Barbeyrac's French of the De jure naturae
# et gentium (editions/pufendorf-de-officio-1673/passes/pufendorf-barbeyrac-1734.json). Barbeyrac translates the Latin of 1688,
# which reprints the second edition (Frankfurt 1684); De officio abridges the first (Lund 1672). A row's passage is earlier than
# De officio only where Lund 1672 has it. Run with python3 -I (it reads the 1672 OCR, downloaded data).
# Method. Each row names the Latin § its French translates (`repeats.unit`, tools/transcription/djn_map.py, in the reuse table).
# The De officio passage is placed in that § by its words (words of five letters or more, cut to six letters, common words left
# out): the run of the § as long as 1.6 times the passage, at least 8 words, that shares the most words with it; a place needs 3
# shared words and a fifth of the passage's words. The place is then held against the 1684 changes layer of the Latin edition
# (layers/additions-1684.json: additions and changed wording) and against the OCR of Lund 1672 (the share of its 12-letter
# sequences, letters folded as in tools/transcription/djn_1672.py, found anywhere in the 1672 OCR):
#   Pufendorf 1672  the § has no 1684 changes; or a quarter of the shared words or fewer stand in them
#   not found       five shared words or more, three quarters of them in a 1684 addition, and under 0.3 of the place in the
#                   1672 OCR: the passage is later than De officio (1684 may have taken it from De officio)
#   none            the rest: the passage could not be placed, or it runs across an addition's edge (counted, no witness)
# Writes `earliest` {witness, locus, latin, reason} into the pass rows (an earlier `earliest` is replaced) and the labels into
# edition.json (reuse.earliest). Then: python3 tools/convert_pufendorf_de_officio_1673.py work/off73_data.json and
# python3 tools/link_editions.py --to pufendorf-barbeyrac-1734.
import collections, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import djn_1672

ROOT = djn_1672.ROOT
ED = 'pufendorf-de-officio-1673'
DJN = 'pufendorf-de-jure-naturae-1688'
PASS = os.path.join(ROOT, 'editions', ED, 'passes', 'pufendorf-barbeyrac-1734.json')
TABLE = os.path.join(ROOT, 'reuse', '%s__pufendorf-barbeyrac-1734.json' % ED)
LAYER = os.path.join(ROOT, 'editions', DJN, 'layers', 'additions-1684.json')
DATE = '2026-12-28'
K = 12
STOP = set('quoque etiam autem tamen enim quidem igitur nempe atque neque sicut sicuti quando quamvis quanquam propter itaque inter '
           'super contra sunt esset essent fuisse fuerit habet habere possit posse potest debet debere alios aliis alium alterius '
           'ipsum ipsius ipsis eorum earum quibus quorum nobis vobis illud illum illis istud istis hujus cujus omnes omnia omnibus '
           'nihil nullus nulla nullum magis minus maxime adeoque deinde praeterea'.split())


def fw(w):
    w = unicodedata.normalize('NFD', w.lower().replace('æ', 'ae').replace('œ', 'oe').replace('ſ', 's'))
    return ''.join(c for c in w if 'a' <= c <= 'z')


def words(t):
    out = []
    for m in re.finditer(r'[^\W\d_]+', t):
        w = fw(m.group())
        if len(w) >= 5 and w not in STOP: out.append((w[:6], m.start(), m.end()))
    return out


def place(passage, text):
    """the span of the § that holds the passage, the shared words in it, and the share of the passage's words"""
    pw = [w for w, _, _ in words(passage)]; P = collections.Counter(pw); uw = words(text)
    n = max(8, int(len(pw) * 1.6)); best = (0, 0, 0)
    for i in range(0, max(1, len(uw) - n + 1)):
        sc = sum((P & collections.Counter(w for w, _, _ in uw[i:i + n])).values())
        if sc > best[0]: best = (sc, i, min(len(uw), i + n))
    sc, i, j = best
    if sc < 3 or sc / max(1, len(set(pw))) < 0.2: return None
    sh = [x for x in uw[i:j] if x[0] in P]
    return sh[0][1], sh[-1][2], sh


def main():
    T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', DJN, 'text.json')))['units']}
    L = json.load(open(LAYER))['items']
    mask = {}
    for it in L:
        if not it.get('at'): continue
        m = mask.setdefault(it['unit'], bytearray(len(T[it['unit']]['text'])))
        for p, s, e in it['at']: m[s:e] = b'\x01' * (e - s)
    B = djn_1672.stream('1672')[0]
    grams = {B[j:j + K] for j in range(len(B) - K + 1)}
    unit_of = {r['id']: r['repeats']['unit'] for r in json.load(open(TABLE))['rows'] if r.get('repeats')}
    P = json.load(open(PASS))
    st = collections.Counter()
    for r in P['rows']:
        r.pop('earliest', None)
        u = unit_of.get(r['id'])
        if not u: st['no Latin §'] += 1; continue
        text = T[u]['text']; loc = 'De iure naturae et gentium %s' % u
        pl = place(r['passage'], text)
        latin = text[pl[0]:pl[1]] if pl else ''
        if u not in mask:
            r['earliest'] = {'witness': 'Pufendorf 1672', 'locus': loc, 'latin': latin,
                             'reason': 'The collation with Lund 1672 found no addition of 1684 in the Latin § (the 1684 changes layer of the Latin edition).'}
            st['Pufendorf 1672: § unchanged'] += 1; continue
        if not pl: st['none: not placed in a changed §'] += 1; continue
        s, e, sh = pl
        a = sum(1 for x in sh if mask[u][x[1]]) / len(sh)
        f = djn_1672.fold(latin)[0]; g = [f[j:j + K] for j in range(len(f) - K + 1)]
        o = sum(1 for x in g if x in grams) / len(g) if g else 0
        if a <= 0.25:
            r['earliest'] = {'witness': 'Pufendorf 1672', 'locus': loc, 'latin': latin,
                             'reason': 'The Latin the passage translates stands outside the 1684 additions found in the § (%d of the %d words it shares '
                                       'with De officio); %d%% of it is found in the OCR of Lund 1672.' % (len(sh) - round(a * len(sh)), len(sh), round(100 * o))}
            st['Pufendorf 1672: placed outside the changes'] += 1
        elif a >= 0.75 and len(sh) >= 5 and o < 0.3:
            r['earliest'] = {'witness': 'not found', 'locus': loc, 'latin': latin,
                             'reason': 'The Latin the passage translates is a 1684 addition (%d of the %d words it shares with De officio stand '
                                       'in it; %d%% of it is found in the OCR of Lund 1672): later than De officio, which 1684 may have drawn '
                                       'on.' % (round(a * len(sh)), len(sh), round(100 * o))}
            st['not found: a 1684 addition'] += 1
        else: st['none: across an edge or in the 1672 OCR'] += 1; print('none', r['id'], u, round(a, 2), round(o, 2), latin[:80])
    P['date'] = DATE
    with open(PASS, 'w', encoding='utf-8') as fh: json.dump(P, fh, ensure_ascii=False, indent=1); fh.write('\n')
    fn = os.path.join(ROOT, 'editions', ED, 'edition.json'); M = json.load(open(fn))
    M['reuse']['earliest'] = {'witnessLabels': {'not found': 'none: an addition of 1684, later than De officio'},
                              'latinLabel': 'Latin of 1688', 'showReason': True}
    with open(fn, 'w', encoding='utf-8') as fh: json.dump(M, fh, ensure_ascii=False, indent=1)   # as the file stands: no final newline
    print(dict(st))


if __name__ == '__main__':
    main()
