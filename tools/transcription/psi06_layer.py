# psi06_layer.py: the variants layer editions/pufendorf-de-statu-imperii-1667/layers/changes-1706.json: the editio posthuma of
# De statu imperii Germanici (Berlin 1706, PSI06) against the 1667 text, with Michael J. Seidler's English of the 1706 changes.
# Inputs: work/pufendorf_statu/psi06/collation.json (psi06_collate.py), work/pufendorf_statu/psi06/data.json (psi06_data.py),
# work/pufendorf_statu/english.json (psi_english.py: "ep", Seidler's English of the changes, keyed to Bohun's English; "apart",
# his English of the 1706 front matter), and the edition's text.json and layers/english.json (read only).
# Also writes work/pufendorf_statu/psi06/seidler_match.json: each of Seidler's items and the collation item it went to.
#  - One item per collation item. Types: "added in 1706", "dropped in 1706", "changed in 1706", "one letter otherwise in 1706".
#    at: the 1667 words; otherReadings: the 1706 words, after the 1667 words they replace or after the word before them.
#    otherPages: the 1706 page; otherLink: the archive.org page of that leaf.
#  - Not placed (shown under Tit): the 1706 preface "Lectori benevolo salutem" (pp. [3]-5) and Mézeray's letter (pp. 6-8). Rüdiger's
#    dedication and Gundling's preface stay in texts/pufendorf-de-statu-imperii-1706 only.
#  - en: {base, other, by}. base: Bohun's English of the 1667 words (Seidler's span marks); other: Seidler's English of the 1706
#    reading; by: who translated other. Seidler's items (256: 108 variants, 79 insertions, 69 deletions) go to collation items by
#    the sentence alignment of the English layer: the Bohun words of the item -> their English sentences -> the aligned Latin
#    sentences -> a position in proportion inside them; the collation item of a fitting type nearest that position, of a length
#    that fits the English, and sharing word stems with it, is taken (score). MANUAL: the items read by hand where the score was
#    low or close (each checked against the Latin of both prints). Two items whose English is Seidler's own for 1667 words Bohun
#    did not translate (I.13, VII.3) give no English. Several of Seidler's items can go to one collation item: their English is
#    joined with " … ".
import sys, os, re, json, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'pufendorf-de-statu-imperii-1667'
EDD = os.path.join(ROOT, 'editions', ED)
PS = os.path.join(WORK, 'pufendorf_statu')
BY = 'Seidler 2007'
LINK = 'https://archive.org/details/bub_gb_AksQ4N0BfhYC/page/n{leaf}/mode/1up'
TYPES = {'added': 'added in 1706', 'dropped': 'dropped in 1706', 'changed': 'changed in 1706', 'letter': 'one letter otherwise in 1706'}
CONTENT = {'added': 'Added in 1706.', 'dropped': 'Not in 1706.', 'changed': '1706 reads otherwise.',
           'letter': 'One letter differs in 1706: a spelling, a misprint or another word.'}
WHOLE = {'Ep': 'Not in 1706: the letter to Laelius.', 'Index': 'Not in 1706: the Index capitum.'}

# MANUAL: Seidler's item (index in english.json "ep") -> (unit, offset of the collation item: its start, or its place for an addition)
MANUAL = {7: ('I.6', 353), 11: ('I.6', 1708), 27: ('I.12', 2683), 29: ('I.13', 1006), 39: ('II.1', 1091), 42: ('II.2', 745),
          53: ('II.4', 2055), 54: ('II.4', 2055), 62: ('II.8', 194), 64: ('II.8', 680), 68: ('II.9', 1024), 72: ('II.9', 1405),
          75: ('II.10', 2135), 76: ('II.10', 2135), 79: ('II.11', 532), 83: ('II.13', 368), 86: ('II.13', 911), 91: ('III.1', 508),
          96: ('III.3', 2524), 100: ('III.6', 1850), 108: ('IV.2', 998), 112: ('IV.5', 161), 117: ('IV.6', 91), 124: ('V.4', 1291),
          126: ('V.5', 774), 127: ('V.5', 998), 153: ('V.20', 873), 155: ('V.21', 507), 160: ('V.23', 307), 174: ('V.28', 1344),
          185: ('VI.3', 83), 188: ('VI.5', 585), 191: ('VI.5', 1271), 192: ('VI.5', 1339), 199: ('VI.7', 4462),
          203: ('VI.8', 3042),   # Seidler sets this addition at the head of VI.9; the 1706 print has it at the end of § 8
          211: ('VII.1', 1896), 214: ('VII.3', 903), 215: ('VII.3', 953), 219: ('VII.4', 1671), 226: ('VII.5', 3131),
          227: ('VII.5', 3496), 228: ('VII.5', 3593),   # Seidler: head of VII.6; 1706: end of § 5
          229: ('VII.6', 514)}

S0 = lambda c: c.get('a', c.get('pos'))
S1 = lambda c: c.get('b', c.get('pos'))


def load():
    g = lambda *p: json.load(open(os.path.join(*p)))
    W = g(PS, 'english.json')
    return (g(PS, 'psi06', 'collation.json')['items'], g(PS, 'psi06', 'data.json'), W,
            {u['id']: u for u in g(EDD, 'text.json')['units']}, g(EDD, 'layers', 'english.json')['units'])


class Proj:
    """Bohun offsets (work/english.json text) -> positions in the 1667 Latin, by the English layer's sentence alignment."""
    def __init__(self, W, L):
        self.W = {u['id']: u for u in W['units']}; self.L = L; self.cache = {}

    def spans(self, uid):
        if uid not in self.cache:
            t = self.W[uid]['text']; pos = 0; out = []
            for s in self.L[uid]['sents']:
                s2 = re.sub(r'\s+', ' ', re.sub(r' ?<\d+> ?', ' ', s)).strip()
                i = t.find(s2[:30], pos)
                if i < 0:
                    i = t.find(s2[-30:], pos); i = i - len(s2) + 30 if i >= 0 else -1
                out.append([i, i + len(s2)] if i >= 0 else None)
                if i >= 0: pos = i + 1
            self.cache[uid] = out
        return self.cache[uid]

    def __call__(self, uid, x):
        sp = self.spans(uid); fr = self.L[uid]['fr']
        k = next((j for j, s in enumerate(sp) if s and s[0] <= x <= s[1] + 1), None)
        if k is None: k = max([j for j, s in enumerate(sp) if s and s[0] <= x] or [0])
        g = next(g for g in self.L[uid]['align'] if k in g[1])
        if not g[0]: return None, None
        e0 = min(sp[j][0] for j in g[1] if sp[j]); e1 = max(sp[j][1] for j in g[1] if sp[j])
        f0 = min(fr[i][0] for i in g[0]); f1 = max(fr[i][1] for i in g[0])
        return round(f0 + (x - e0) * (f1 - f0) / max(1, e1 - e0)), (f0, f1)


def fold(t):
    t = unicodedata.normalize('NFD', t.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe'))
    return ''.join(c for c in t if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')


def stems(t): return {w[:4] for w in re.findall(r'[a-z]{5,}', fold(t))} | set(re.findall(r'\d{3,4}', t))


def fit(x, y): return min(x, y) / max(x, y, 1)


KIND = {'variant': ('changed', 'letter', 'dropped', 'added'), 'insertion': ('added', 'changed'), 'deletion': ('dropped', 'changed')}


def score(e, c, pa, pb, width):
    """position (overlap and distance), length, shared stems"""
    d = max(40, 0.15 * width); A = len(c.get('passage', '')); B = len(c.get('other', ''))
    x0, x1 = S0(c) - 1, S1(c) + 1
    ov = max(0, min(x1, pb + d) - max(x0, pa - d)) / max(1, min(x1 - x0, pb - pa + 2 * d))
    dist = 0 if x0 <= pb + d and x1 >= pa - d else min(abs(x0 - pb), abs(x1 - pa))
    prox = 0.5 * ov + 0.5 * (1 - min(1, dist / max(200, width)))
    eng = e.get('bohun') or e.get('seidler') or ''
    if e['kind'] == 'variant':
        size = (fit(A * 1.25, max(1, len(e['bohun']))) + fit(B * 1.25, max(1, len(e['ep'])))) / 2; pairs = [(e['bohun'], c.get('passage', '')), (e['ep'], c.get('other', ''))]
    elif e['kind'] == 'insertion':
        size = fit(B * 1.25, max(1, len(e['text']))) * (1 if c['kind'] == 'added' else 0.85); pairs = [(e['text'], c.get('other', ''))]
    else:
        n = max(1, len(eng)); size = min(1, A * 1.25 / n) * (1 if c['kind'] == 'dropped' else 0.8) * fit(A * 1.25, n) ** 0.25
        pairs = [(eng, c.get('passage', ''))]
    cog = 0
    for E, La in pairs:
        a, b = stems(E), stems(La)
        cog += len(a & b) / max(1, min(len(a), len(b))) if a and b else 0
    cog /= len(pairs)
    return 1.5 * prox + 1.5 * size + 0.5 * cog * min(1, 3 * size)


def match(C, W, L):
    P = Proj(W, L); out = []
    for n, e in enumerate(W['ep']):
        u = e['unit']
        if n in MANUAL:
            mu, mo = MANUAL[n]
            c = [x for x in C if x['unit'] == mu and S0(x) == mo]
            assert len(c) == 1, (n, MANUAL[n], len(c)); out.append((n, e, c[0], 'by hand')); continue
        a, b = (e['at'], e['at']) if 'at' in e else (e['start'], e['end'])
        pa, ga = P(u, a); pb, gb = P(u, b)
        if pa is None: out.append((n, e, None, 'no Latin sentence')); continue
        lo, hi = min(ga[0], gb[0]), max(ga[1], gb[1])
        cand = [c for c in C if c['unit'] == u and c['kind'] in KIND[e['kind']] and S0(c) <= hi + 200 and S1(c) >= lo - 200]
        sc = sorted(((score(e, c, pa, pb, hi - lo), k) for k, c in enumerate(cand)), reverse=True)
        out.append((n, e, cand[sc[0][1]] if sc else None, 'score %.2f, next %.2f' % (sc[0][0], sc[1][0] if len(sc) > 1 else 0) if sc else 'no candidate'))
    return out


def en_text(L, uid):
    """the unit's English as the viewer joins it: sentences with a space, the 1696 page marks out"""
    return ' '.join(re.sub(r'( ?)<\d+>( ?)', lambda m: ' ' if m.group(1) or m.group(2) else '', x) for x in L[uid]['sents'])


def exact(L, uid, base, st):
    """Bohun's words as the English layer has them: each line of the base found with any spacing (Seidler's text sets spaces
    before stops and commas) and hyphens optional (joined at 1696 page breaks); a line not found is left out (IV.1: a sentence
    that is Seidler's, which the layer drops; II.10: the layer drops Seidler's "for that reason alone")."""
    t = en_text(L, uid); out = []
    for part in [x.strip() for x in base.split('\n') if x.strip()]:
        toks = re.findall(r"\w+|[^\w\s]", part)
        m = re.search(r'\s*'.join('-?' if x == '-' else re.escape(x) for x in toks), t) if toks else None   # a hyphen may go at a page break
        if m: out.append(m.group(0)); st['English base lines found'] += 1
        else: st['English base lines not in the layer, left out'] += 1
    return out


def main():
    C, D, W, T, L = load()
    S = {s['id']: s for s in D['sections']}
    M = match(C, W, L)
    en = collections.defaultdict(lambda: {'base': [], 'other': []}); st = collections.Counter(); rep = []
    for n, e, c, how in M:
        st['seidler ' + e['kind']] += 1
        rep.append({'n': n, 'unit': e['unit'], 'kind': e['kind'], 'bohun': e.get('bohun', ''), 'seidler': e.get('ep') or e.get('text') or e.get('seidler', ''),
                    'how': how, 'to': None if c is None else {'unit': c['unit'], 'at': S0(c), 'kind': c['kind'], 'la1667': c.get('passage', '')[:300], 'la1706': c.get('other', '')[:300]}})
        if c is None: st['seidler unmatched'] += 1; continue
        if e['kind'] == 'deletion' and not e.get('bohun'): st['seidler: 1667 words Bohun skipped, no English'] += 1; continue
        k = (c['unit'], S0(c), c['kind']); x = en[k]
        if e.get('bohun'): x['base'].append((e.get('start', e.get('at', 0)), e['bohun'].strip()))
        if e['kind'] in ('variant', 'insertion'): x['other'].append((e.get('start', e.get('at', 0)), (e.get('ep') or e['text']).strip()))
        st['seidler matched by hand' if how == 'by hand' else 'seidler matched by score'] += 1
    items = []; per = collections.Counter()
    for c in C:
        u = c['unit']; k = per[u]; per[u] += 1
        it = {'id': '%s~%d' % (u, k), 'unit': u}
        if c.get('whole'):
            it.update(type=TYPES['dropped'], content=WHOLE.get(u, 'Not in 1706: the whole section.'), placed=True, passage=c['passage'],
                      at=[['t', c['a'], c['b']]])
            items.append(it); st['items dropped whole'] += 1; continue
        it.update(type=TYPES[c['kind']], content='Rewritten in 1706.' if c.get('rewritten') else CONTENT[c['kind']], placed=True,
                  passage=c.get('passage', ''))
        if 'a' in c: it['at'] = [['t', c['a'], c['b']]]
        if c.get('other'):
            it['otherPassage'] = c['other'].strip()
            it['otherReadings'] = [['t', c['pos'], c['other'] if c['other'].startswith(' ') else ' ' + c['other']]]
        it['otherPages'] = c['pages']; it['otherLink'] = LINK.format(leaf=c['leaf'])
        x = en.get((u, S0(c), c['kind']))
        if x:
            e = {}
            b = [y for _, t in sorted(x['base']) for y in exact(L, u, t, st)]
            if b: e['base'] = ' … '.join(b)
            if x['other']: e['other'] = ' … '.join(t for _, t in sorted(x['other'])); e['by'] = BY
            if e: it['en'] = e; st['items with English'] += 1
        items.append(it); st['items ' + c['kind']] += 1
    # the 1706 front matter that has an English: not placed, under Tit
    FRONT = [('Lect', 'preface_1706', 'pp. [3]-5', 'In 1706 only: the preface "Lectori benevolo salutem", unsigned (pp. [3]-5).'),
             ('Mez', 'mezeray', 'pp. 6-8', 'In 1706 only: Mézeray\'s letter to a Paris bookseller about the manuscript, dated 19 August 1666 (pp. 6-8).')]
    for k, (sid, key, pages, content) in enumerate(FRONT):   # pages: p. [3] is unnumbered (scan 22)
        s = S[sid]; paras = W['apart']['ep_front'][key]['paras']
        items.append({'id': 'Tit~f%d' % k, 'unit': 'Tit', 'type': TYPES['added'], 'content': content, 'placed': False, 'passage': '',
                      'otherPassage': (D['titles'].get(sid, '') + ' ' + s['text']).strip(), 'otherPages': pages,
                      'otherLink': LINK.format(leaf=s['pages'][0]['scan']), 'en': {'other': '\n'.join(p.strip() for p in paras), 'by': BY}})
        st['items not placed'] += 1
    orth = json.load(open(os.path.join(PS, 'psi06', 'collation.json')))['stats']
    desc = ("Changes of the editio posthuma (Berlin: Rüdiger, 1706; archive.org bub_gb_AksQ4N0BfhYC) against this 1667 text, from a word "
            "collation of the two (tools/transcription/psi06_collate.py). Words are compared with spelling folded (long s, u/v/w, i/j/y, "
            "æ/ae/e, accents, \"q;\", doubled letters, tildes, ad-/as- and similar); %d differences of spelling and %d of word division or "
            "abbreviation are counted and not listed. at: the 1667 words; otherReadings: the 1706 words, shown after the 1667 words they "
            "replace. Changes no more than two words apart are one item, and changes up to six words apart when both have ten words or more. Tit, VIII.1 and VIII.4 are rewritten whole; Ep, Index and VIII.5-10 are "
            "not in 1706. Under Tit, not placed: the 1706 preface and Mézeray's letter. en: base, Bohun's English of the 1667 words; "
            "other, Michael J. Seidler's English of the 1706 reading (Liberty Fund 2007), where he translates the change; by, its "
            "translator. Seidler's 256 changes were put on the items by the sentence alignment of the English layer, %d of them read "
            "by hand (tools/transcription/psi06_layer.py, MANUAL)." % (orth['orthographic'], orth['spacing or abbreviation'], len(MANUAL)))
    out = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'changes-1706', 'kind': 'variants',
           'base': 'the 1667 printing "Veronae, apud Franciscum Giulium" (Staatsbibliothek zu Berlin)',
           'other': 'the editio posthuma, Berlin 1706 (Biblioteca Nazionale Centrale di Firenze copy, archive.org bub_gb_AksQ4N0BfhYC)',
           'description': desc, 'items': items}
    with open(os.path.join(EDD, 'layers', 'changes-1706.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
    with open(os.path.join(PS, 'psi06', 'seidler_match.json'), 'w', encoding='utf-8') as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print(len(items), 'items;', dict(st))
    print('Seidler items unmatched:', [(r['n'], r['unit'], r['kind']) for r in rep if r['to'] is None])


if __name__ == '__main__':
    main()
