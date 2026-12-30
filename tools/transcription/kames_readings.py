# kames_readings.py: the collations of the four Kames editions (kames_collate.py) with the readings of the page images of the Kames
# jobs (docs/handoff-open-problems/TRIAGE.md J03, J10, J29; the reader rounds of kames_screens.py batches and kames_round2.py) and
# the "&" of the keyed texts.
# Usage: python3 -I tools/transcription/kames_readings.py kec klt km ksk
#   kec runs tools/transcription/kec_dating.py write; klt, km and ksk run kames_collate.write; each with build() wrapped here. The
#   changes come after kames_collate has numbered its items, so the ids of the items stay; an item set aside leaves its id unused.
#   AMP     kames_collate reads no token for a standalone "&" of the keyed text (its WORD is letters and digits), so the "&" fell out
#           of the words of the first edition. An item "added" whose words are "and" or "et" where the keyed text has "&" between
#           the words either side is not a difference: set aside. otherPassage and otherReadings are given with the "&".
#   THIRD   Essays: the readings of 1758 on the page images where the OCR of 1758 had a third wording (kames_screens.py third;
#           Claude Sonnet and Claude Opus read each place): the date of the item, and what 1758 prints, in content.
#   NEW     Essays: readings of 1758 where 1751 and 1779 agree: new items c51.t01 to c51.t04, type "1758 only".
#   SAMPLE  the sample of 50 items a book, read on the first edition's page images by Claude Opus: in collation.json ("sample"), for
#           the description of the layer.
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kames_collate as kc
from kames_collate import ROOT, CFG, WORD, load, dump

FILM58 = 'bim_eighteenth-century_essays-on-the-principles_kames-henry-home-lord_1758'

# (item id, unit, type of kames_collate, type now, how: 'replace' the sentence on the OCR of 1758 or 'add' to it, the reading of
# 1758, its leaf on the ECCO film). An item is dated by the first edition that reads as 1779; a third wording of 1758 gives 1779.
THIRD = [
    ('c51.0237', 'I2.2.1', 'dropped in 1758', 'dropped in 1779', 'replace',
     '1758 reads "it will be necessary, with all possible accuracy, to trace out human nature", neither as 1751 nor as 1779', 36),
    ('c51.0454', 'I2.4.4', 'changed in 1758', 'changed in 1779', 'replace',
     '1758 reads "The contrary is the case of the secondary virtues", neither as 1751 nor as 1779', 58),
    ('c51.1190', 'I3.36', 'changed after 1751', 'changed in 1779', 'replace',
     '1758 reads "the time and manner of the death of each individual is determined", neither as 1751 nor as 1779', 157),
    ('c51.1253', 'I3.39', 'changed in 1758', 'changed in 1779', 'replace',
     '1758 prints this passage, lightly reworded: "formed our senses, not for the discovery of the intimate nature and essences '
     'of things, but for the uses and conveniencies of life" and "for the benefit of man; so he hath exhibited the intellectual '
     'world to us in a like artificial view"', 165),
    ('c51.1535', 'II2.4.16', 'changed after 1751', 'changed in 1779', 'replace',
     '1758 reads "Whether our perception of the reality of external objects correspond to", neither as 1751 nor as 1779', 224),
    ('c51.1755', 'II7.9', 'dropped in 1758', 'dropped in 1779', 'replace',
     '1758 reads as 1751, "entirely owing to the operations of the imagination"', 257),
    ('c51.1790', 'II8.0.5', 'changed in 1779', 'changed in 1779', 'add',
     'At the next words 1758 reads "the limited capacity merely of", where 1751 and 1779 read "the limited capacity of"', 260),
    ('c51.1958', 'II8.0.24', 'dropped in 1758', 'dropped in 1758', 'add',
     '1758 reads "In this state he naturally multiplies", with "naturally", which 1751 and 1779 have not', 281),
    ('c51.2080', 'II8.3.14', 'dropped in 1758', 'dropped in 1779', 'replace',
     '1758 reads as 1751, "this will appear still in a stronger light"', 299),
    ('c51.1322', 'IA.12', 'added in 1758', 'added in 1758', 'add',
     '1758 reads "the very nature of the thing", where 1779 reads "the nature of the thing"', 183),
]
OCR58 = re.compile(r' (?:1758 reads as (?:1779|1751) \(OCR of the ECCO film\)\.|The OCR of 1758 \(the ECCO film\) does not decide\.)$')
# (id, unit, the words of 1779 (once in the unit), the word of them 1758 has otherwise, the word of 1758, its leaf on the ECCO film)
NEW = [
    ('c51.t01', 'I2.2.2', 'in some instances, goes', 'instances', 'cases', 36),
    ('c51.t02', 'I2.4.3', 'a more pregnant instance of', 'instance', 'example', 58),
    ('c51.t03', 'II2.4.14', 'fact, that we cannot', 'we', 'he', 223),
    ('c51.t04', 'II8.0.2', 'whether this world has existed', 'has', 'have', 260),
]
# The sample (kames_screens.py sample; round 2 for the items without an image): per book the items read, those the print reads
# otherwise, those that differ in stops or spelling only (the Dublin reprint against the Edinburgh print), and those not seen.
SAMPLE = {
    'kec': {'read': 50, 'not seen': {'c62.4795': 'the page image given was p. 459, not p. 461'}, 'wrong': {}, 'form': {}},
    'klt': {'read': 50, 'not seen': {}, 'form': {},
            'wrong': {'c58.0196': 'the keyed text has "&" where 1792 has "et": not a difference (set aside: AMP)',
                      'c58.0418': 'the print reads "dei; & multos": the "&" was missing from the words of 1758 (given now: AMP)'}},
    'km': {'read': 50, 'not seen': {}, 'wrong': {}, 'form': {}},
    'ksk': {'read': 50, 'not seen': {}, 'wrong': {},
            'form': {'c74.2247': 'commas of the Dublin reprint', 'c74.1072': 'commas of the Dublin reprint',
                     'c74.3078': 'the Edinburgh print has "tho\'" for "though"'}},
}


def surface(K, toks):
    """Keyed.surface, with a standalone "&" between two words given."""
    out = []; i = 0; last = None
    while i < len(toks):
        j = i
        while j + 1 < len(toks) and toks[j + 1][4] == toks[i][4]: j += 1
        if last is not None:
            mid = K.pieces[last + 1:toks[i][4]]
            if '&' in mid and not any(WORD.search(p) for p in mid): out += [p for p in mid if p == '&']
        pc = K.pieces[toks[i][4]]
        a = 0 if id(toks[i]) in K.first else toks[i][5]
        b = len(pc) if id(toks[j]) in K.last else toks[j][6]
        out.append(pc[a:b]); last = toks[j][4]; i = j + 1
    return ' '.join(out)


def part_text(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


AMPN = collections.Counter()


def amp(K, X, items, stat):
    U = {u['id']: u for u in X.units}; keep = []
    for it in items:
        t = it.get('tcp')
        if not t: keep.append(it); continue
        seq = K.main if t[0] == 'm' else K.notes[t[1]]['toks']; i = t[1] if t[0] == 'm' else t[2]; n = t[-1]
        if it['type'].startswith('added') and n == 0 and len(it.get('at') or []) == 1 and i + 1 < len(seq):
            p, a, b = it['at'][0]
            ws = [w.lower() for w in WORD.findall(part_text(U[it['unit']], p)[a:b])]
            mid = K.pieces[seq[i][4] + 1:seq[i + 1][4]]
            if ws and all(w in ('and', 'et') for w in ws) and '&' in mid and not any(WORD.search(q) for q in mid):
                stat[it['type']] -= 1; stat['"&" of the keyed text (set aside)'] += 1; AMPN['set aside'] += 1; continue
        if n and it.get('otherPassage'):
            old = it['otherPassage']; new = surface(K, seq[i:i + n])
            if new != old:
                assert old == K.surface(seq[i:i + n]), it['id']
                for r in it.get('otherReadings', []):
                    assert r[2].count(old) == 1, it['id']; r[2] = r[2].replace(old, new)
                it['otherPassage'] = new; stat['"&" given in the words of the first edition'] += 1; AMPN['given'] += 1
        keep.append(it)
    return keep


def page58(leaf):
    import kec_dating
    return kec_dating.printed(FILM58, leaf)


def essays(K, X, items, stat, ed_unit):
    """THIRD and NEW."""
    byid = {it['id']: it for it in items}
    for iid, unit, t0, t1, how, txt, leaf in THIRD:
        it = byid[iid]; assert it['unit'] == unit and it['type'] == t0, (iid, it['unit'], it['type'])
        s = ' %s (1758, p. %s, read on the page image).' % (txt, page58(leaf))
        if how == 'replace':
            assert len(OCR58.findall(it['content'])) == 1, iid
            it['content'] = OCR58.sub(s, it['content'])
        else: it['content'] += s
        if t1 != t0: stat[t0] -= 1; stat[t1] += 1
        it['type'] = t1; stat['read on the page image of 1758'] += 1
    # the editor's paragraphs (Moran): an item inside one is listed under its unit, as kames_collate.build does (overlap 'unplace')
    cover = collections.defaultdict(set)
    for vid, ats in X.var_at.items():
        if vid in ed_unit:
            for p, a, b in ats: cover[(ed_unit[vid], p)] |= set(range(a, b))
    for vid, ats in X.older.items():
        if vid in ed_unit:
            for p, q, t in ats: cover[(ed_unit[vid], p)] |= {q}
    U = {u['id']: u for u in X.units}; order = {u['id']: k for k, u in enumerate(X.units)}
    for iid, unit, words, w, w58, leaf in NEW:
        t = U[unit]['text']; assert t.count(words) == 1, iid
        a = t.index(words) + words.index(w); b = a + len(w)
        pg = page58(leaf)
        it = {'placed': True, 'otherPages': '1758, p. %s' % pg, 'otherLink': 'https://archive.org/details/%s/page/n%d/mode/1up' % (FILM58, leaf),
              'at': [['t', a, b]], 'otherPassage': w58, 'type': '1758 only',
              'content': '1758 reads "%s" (p. %s, read on the page image), where 1751 (keyed text) and 1779 read "%s".' % (w58, pg, w),
              'unit': unit, 'id': iid}
        if cover[(unit, 't')] & set(range(a, b)): it['placed'] = False; it.pop('at'); stat["unplaced on an editor's item"] += 1
        stat['1758 only'] += 1; items.append(it)
    def where(it):
        x = it.get('at') or it.get('otherReadings') or [['t', 0, 0]]
        return (order[it['unit']], x[0][0] != 't', int(x[0][0][1:]) if x[0][0] != 't' else 0, x[0][1])
    items.sort(key=where)
    return items


def wrap(key):
    build0 = kc.build
    def build(k, *a, **kw):
        K, X, items, cnt, stat, ed = build0(k, *a, **kw)
        if k == key:
            items = amp(K, X, items, stat)
            if k == 'km': items = essays(K, X, items, stat, ed)
        return K, X, items, cnt, +stat, ed
    return build0, build


def run(key):
    build0, build = wrap(key); kc.build = build; AMPN.clear()
    try:
        if key == 'kec':
            import kec_dating
            kec_dating.run(True)
        else: kc.write(key)
    finally: kc.build = build0
    p = os.path.join(ROOT, CFG[key]['dir'], 'collation.json'); CJ = load(p)
    S = SAMPLE[key]; bad = len(S['wrong']); seen = S['read'] - len(S['not seen'])
    CJ['sample'] = dict(S, seen=seen, ok=seen - bad)
    CJ['readings'] = 'tools/transcription/kames_readings.py %s' % key
    CJ['amp'] = {'set aside': AMPN['set aside'], 'given': AMPN['given']}
    CJ['description'] += (' Run by tools/transcription/kames_readings.py %s, which sets aside the "&" of the keyed text read as a '
                          'missing word%s and records the sample read on the page images ("sample").'
                          % (key, ', adds the readings of 1758 on the page images (THIRD, NEW),' if key == 'km' else ''))
    dump(CJ, p)
    print(key, 'sample', CJ['sample']['ok'], 'of', seen, 'seen;', {k: v for k, v in CJ['kept'].items() if '&' in k or 'read' in k or '1758 only' in k})


if __name__ == '__main__':
    for key in sys.argv[1:]: run(key)
