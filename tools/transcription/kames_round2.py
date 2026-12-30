# kames_round2.py: the second, small reading round of the Kames jobs (docs/handoff-open-problems/TRIAGE.md J03, J10, J29): the places
# the first round (kames_screens.py batches) could not read, because the crop missed its place or no crop was made.
#   sample   the items of the samples of the collations with no image (and c51.1302, whose crop fell on another note): the whole
#            page of the first edition (the Edinburgh print of 1774 for the Sketches)
#   passage  Sketches, Harris's items whose place in 1778 was not among the pages: the pages of 1778 the first round names
#   long s   Sketches: five words whose crop fell on another word, located again in the OCR of the ECCO copy of 1788 by their context
#   copies   Sketches: two places whose ECCO crop fell on another word, located again by their context in both copies
# Usage: python3 -I tools/transcription/kames_round2.py
# -> work/open_problems/readers/kames_round2.json (the batch; images in work/open_problems/readers/round2/) and the jobs file
#    work/open_problems/readers/kames_round2_jobs.json. The prompt is tools/transcription/KAMES_READ2_PROMPT.md.
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kames_collate as KC
import kames_screens as KS
from kames_collate import ROOT, CFG, OCR, base_tokens, load, dump

RD = KS.RD; D2 = os.path.join(RD, 'round2')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'KAMES_READ2_PROMPT.md')

# ---------- sample: (item id, the page wanted, the film, the leaf); the leaves were checked on the OCR of each page (its words or head)
SAMPLE = [
    ('kec', 'c62.4795', '1762, vol. II, p. 461', 'bim_eighteenth-century_elements-of-criticism-i_kames-henry-home-lord_1762_2', 460),
    ('kec', 'c62.3834', '1762, vol. II, p. 275', 'bim_eighteenth-century_elements-of-criticism-i_kames-henry-home-lord_1762_2', 274),
    ('klt', 'c58.1946', '1758, vol. II, p. 151', 'bim_eighteenth-century_historical-law-tracts-_home-henry-lord-kames_1758_2', 152),
    ('klt', 'c58.1994', '1758, vol. II, p. 168', 'bim_eighteenth-century_historical-law-tracts-_home-henry-lord-kames_1758_2', 169),
    ('klt', 'c58.2180', '1758, vol. II, Appendix, p. 38', 'bim_eighteenth-century_historical-law-tracts-_home-henry-lord-kames_1758_2', 261),
    ('km', 'c51.0177', '1751, p. 30', 'bim_eighteenth-century_essays-on-the-principles_kames-henry-home-lord_1751', 37),
    ('km', 'c51.0350', '1751, p. 57', 'bim_eighteenth-century_essays-on-the-principles_kames-henry-home-lord_1751', 64),
    ('km', 'c51.0862', '1751, p. 100', 'bim_eighteenth-century_essays-on-the-principles_kames-henry-home-lord_1751', 107),
    ('km', 'c51.1302', '1751, p. 237', 'bim_eighteenth-century_essays-on-the-principles_kames-henry-home-lord_1751', 244),
    ('km', 'c51.1597', '1751, p. 283', 'bim_eighteenth-century_essays-on-the-principles_kames-henry-home-lord_1751', 290),
    ('km', 'c51.1598', '1751, p. 284', 'bim_eighteenth-century_essays-on-the-principles_kames-henry-home-lord_1751', 291),
    ('ksk', 'c74.3078', None, None, None),   # the Edinburgh page: from the OCR of the ECCO film of 1774 (below)
]
BOOKS = {'kec': 'Elements of Criticism, 1762', 'klt': 'Historical Law-Tracts, 1758', 'km': 'Essays on Morality and Natural Religion, 1751',
         'ksk': 'Sketches of the History of Man, Edinburgh 1774'}

# ---------- passage: Harris's items (the first round's ids) and the pages of 1778 (vol., page, leaf), from page_numbers.json of the ECCO film
M78 = CFG['ksk']['mids'][0]['film']
HARRIS = [
    ('H04', 'Does 1778 vol. I p. 296 print the sentence of the earlier words ("Winckelman, overlooking the causes mentioned ...")? '
            'The first round read p. 295, which ends "... by plundering it of its finest pieces; and the".', [(0, 296, 307)]),
    ('H11', 'Do 1778 vol. II pp. 163-164 print the paragraph of the 1788 passage ("Society among the more robust animals ...")? '
            'The first round found it not on p. 162, between "external circumstances." and "On some animals".', [(1, 163, 166), (1, 164, 167)]),
    ('H13', 'Does 1778 vol. II p. 205 print the sentences on Bentivoglio ("Bentivoglio having governed Bologna ... whom the Lord '
            'loveth he chasteneth")? The first round found them not in 1774, and in 1778 saw only the inner edge of p. 205.', [(1, 205, 208)]),
    ('H21', 'Does 1778 vol. IV p. 163 print the earlier words ("The Caribbeans, who know no wants ...") after the anecdote of Whidah? '
            'The first round saw only the left edge of p. 163.', [(3, 163, 166)]),
    ('H29', 'Does 1778 vol. IV p. 393 print the beginning of the note of the 1788 passage ("The Baron de Manstein observes ...")? '
            'The first round read its end on p. 394.', [(3, 393, 396)]),
]

LONGS = ['L068', 'L136', 'L198', 'L209', 'L266']   # kames_screens.longs_batch ids: index in screens/longs.json + 1
COPIES = {'C33': ('III2.P2.19', 1917, 'one'), 'C35': ('III3.1.7', 244, 'mode')}   # screens/copies.json: unit, offset, word
# Where the OCR of the ECCO copy of 1788 is too poor to frame the word, the whole page (vol. index, leaf) and where the word stands
# on it (each checked on the page image).
PAGES = {
    'L136': (1, 391, 'the last line of the page, "other family paying 20 s. Every family"; the letter is the s of "20 s."'),
    'L198': (3, 69, 'the first line of the text, "A crime against any primary virtue is"; the word is its last word, "is"'),
    'L209': (3, 169, 'the first line of the text, "tween natives and foreigners : if any par-"; the word is the one after the colon'),
    'L266': (3, 442, 'the line "The former is retiring out" near the top of the page, above the notes; the word is "is"'),
    'C33': (3, 171, 'the first line of the text, "men, makes a preamble in more than one"; the word is its last word'),
    'C35': (3, 207, 'the first line of the text, "in the mode of worship."; the word is its third word'),
}


def sk_units():
    return {u['id']: (u, p, text, B) for u, p, text, B in KS.units_1788() if p == 't'}


def edinburgh_1774(U):
    """c74.3078: the leaf of the ECCO film of 1774 where the OCR has the words of its unit before the note's place."""
    it = next(x for x in load(os.path.join(ROOT, 'work', 'kames_sketches', 'collation.json'))['items'] if x['id'] == 'c74.3078')
    u, p, text, B = U[it['unit']]; pos = it['otherReadings'][0][1]
    spec = CFG['ksk']['firsts'][0]; O = KS.witness(spec); m, sh = O.align(B)
    i = max(k for k, t in enumerate(B) if t[2] <= pos)
    near = [m[k] for k in range(i, max(-1, i - 8), -1) if k in m]
    assert near and sh >= 0.5, (sh, near)
    vol, leaf = O.words[near[0]][1], O.words[near[0]][2]
    return spec['film'][vol], leaf, 'Edinburgh 1774, vol. %s' % ('I' if vol == 0 else 'II')


def located(O, B, i, n=12):
    """The OCR place of the base word B[i], found by the words around it: (vol, leaf, boxes, marked boxes) or None."""
    lo = max(0, i - n); words = [t[0] for t in B[lo:i + n + 1]]
    g = KS.locate(O, words, i - lo, i - lo + 1)
    return g if g and g[3] else None


def build():
    os.makedirs(D2, exist_ok=True); out = []
    col = {}
    for key, d in (('kec', 'kames_criticism'), ('klt', 'kames_tracts'), ('km', 'kames'), ('ksk', 'kames_sketches')):
        for it in load(os.path.join(ROOT, 'work', d, 'collation.json'))['items']: col[it['id']] = (key, it)
    first = {}
    for k in (1, 2):
        for key in ('kec', 'klt', 'km', 'ksk'):
            for r in load(os.path.join(RD, 'sample_%s_%d.json' % (key, k))): first[r['id']] = r
    U = sk_units()
    for key, iid, where, film, leaf in SAMPLE:
        r = first[iid]
        if film is None: film, leaf, where = edinburgh_1774(U); where += ' (the Dublin reprint\'s vol. IV, p. 5)'
        img = KS.page(film, leaf, D2, 'S_%s_n%d' % (iid, leaf))
        out.append({'id': 'S-' + iid, 'task': 'sample page', 'book': BOOKS[key], 'page': where, 'type': r['type'],
                    'first edition (keyed text)': r['first edition (keyed text)'], 'keyed text around': r['keyed text around'],
                    'later text': r['later text'], 'images': [img],
                    'leaf': 'https://archive.org/details/%s/page/n%d/mode/1up' % (film, leaf)})
    H = {}
    for k in range(1, 6):
        for b in load(os.path.join(RD, 'harris_%d.json' % k)): H[b['id']] = b
    for hid, q, pages in HARRIS:
        b = H[hid]; imgs = [KS.page(M78[v], lf, D2, '%s_1778_v%d_p%d_n%d' % (hid, v + 1, pg, lf)) for v, pg, lf in pages]
        out.append({'id': hid, 'task': 'passage', 'item': b['item'], 'unit': b['unit'], 'type': b['type'], 'harris': b['harris'],
                    '1788 passage': b['1788 passage'], 'earlier words (Harris)': b['earlier words (Harris)'], 'question': q,
                    'images': imgs})
    E = OCR('djvu', [os.path.join(ROOT, f) for f in KS.ECCO88]); J = OCR('djvu', [os.path.join(ROOT, f) for f in KS.JCB])
    ide = [os.path.basename(f)[:-9] for f in KS.ECCO88]; idj = [os.path.basename(f)[:-9] for f in KS.JCB]
    L = load(os.path.join(KS.KSK, 'screens', 'longs.json'))['items']; crops = []
    for lid in LONGS:
        x = L[int(lid[1:]) - 1]; u, p, text, B = U[x['unit']]
        rec = {'id': lid, 'task': 'long s', 'unit': x['unit'], 'text': x['word'], 'other': x['other'], 'context': x['context']}
        if lid in PAGES:
            vol, leaf, rec['where'] = PAGES[lid]; f = KS.page(ide[vol], leaf, D2, '%s_page_n%d' % (lid, leaf))
        else:
            i = next(k for k, t in enumerate(B) if t[1] == x['at'][0])
            g = located(E, B, i); assert g, lid
            vol, leaf, boxes, marked = g
            im = KS.crop(ide[vol], os.path.join(ROOT, KS.ECCO88[vol]), leaf, boxes, marked, lines=1.2)
            f = os.path.join(D2, '%s.jpg' % lid); im.save(f, quality=88)
        rec.update(images=[f], leaf='https://archive.org/details/%s/page/n%d/mode/1up' % (ide[vol], leaf)); out.append(rec)
    for cid, (unit, at, word) in COPIES.items():
        u, p, text, B = U[unit]
        i = next(k for k, t in enumerate(B) if t[1] == at); assert text[B[i][1]:B[i][2]] == word, cid
        imgs = []; leaves = []; where = None
        for O, ids, files, lab in ((E, ide, KS.ECCO88, 'ECCO'), (J, idj, KS.JCB, 'JCB')):
            if lab == 'ECCO' and cid in PAGES:
                vol, leaf, where = PAGES[cid]; imgs.append(KS.page(ids[vol], leaf, D2, '%s_%s_page_n%d' % (cid, lab, leaf)))
                leaves.append('https://archive.org/details/%s/page/n%d/mode/1up' % (ids[vol], leaf)); continue
            g = located(O, B, i); assert g, (cid, lab)
            vol, leaf, boxes, marked = g
            im = KS.crop(ids[vol], os.path.join(ROOT, files[vol]), leaf, boxes, marked, lines=1.2)
            f = os.path.join(D2, '%s_%s.jpg' % (cid, lab)); im.save(f, quality=88); imgs.append(f)
            leaves.append('https://archive.org/details/%s/page/n%d/mode/1up' % (ids[vol], leaf))
        out.append({'id': cid, 'task': 'copies', 'unit': unit, 'text': word, 'context': text[max(0, B[i][1] - 60):B[i][2] + 60],
                    'images': imgs, 'labels': ['ECCO', 'JCB'], 'leaves': leaves, **({'where (ECCO page)': where} if where else {})})
    dump(out, os.path.join(RD, 'kames_round2.json'))
    n = sum(len(x['images']) for x in out)
    jobs = [{'task': 'kames_round2: %d items, %d images' % (len(out), n), 'model': 'Claude Opus',
             'prompt': 'Read %s and follow it. Batch: %s. Output: %s.' % (PROMPT, os.path.join(RD, 'kames_round2.json'),
                                                                        os.path.join(RD, 'out', 'kames_round2_opus.json'))}]
    dump(jobs, os.path.join(RD, 'kames_round2_jobs.json'))
    print(len(out), 'items', n, 'images', collections.Counter(x['task'] for x in out))


if __name__ == '__main__':
    build()
