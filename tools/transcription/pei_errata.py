# pei_errata.py: the corrections layer of pufendorf-einleitung-1682 (editions/pufendorf-einleitung-1682/layers/corrections.json):
# the Errata printed at the end of the book of 1682 (scan 940, the unit Err), set on the words they correct (item 15.6 of the
# open problems; decided: a corrections layer as Culverwell's, the text is not changed).
#   python3 -I tools/transcription/pei_errata.py         lists each erratum and the words it finds for it
#   pei_1683.py write writes the layer (write()) with the collation of 1683 and 1684, and marks it in data.json
#  - Each erratum gives a page and a line, and the right reading ("bl. 23. l. 15. nun."), sometimes the wrong one too ("vor
#    Mühe/ lese Reiche"); "lin. N." alone keeps the page before. The line is counted on the page file of the transcription
#    (texts/pufendorf-einleitung-1682/PEI82.json), without the lines of the § markers: the line count of the print.
#  - On that line (else one or two lines up or down) the words most like the right reading, as many as it has (one more or one
#    fewer), are the printed words it corrects: letters compared folded (pei_1683.fold), at least 40 per cent alike; where none
#    is 75 per cent alike within two lines, the whole page is searched (p. 92: "Monſtreail" stands on line 14, not 24). Where the
#    wrong reading is given, those words. Where the line prints the right reading (pp. 300, 317, 389), the item is set on it and
#    the reading of the page image decides (pei_1683.py cands sends it to the readers). "blat 92" in the last entry is p. 892 (the words "daß man" and "welche" are on lines 28
#    and 30 there, and the prints of 1683 and 1684 read "wann" at p. 892); FIX gives it.
#  - The printed words and their place in the unit text come from an alignment of the page's words with the unit's words.
#  - An item: type "erratum of 1682"; passage: the words as printed (the text); otherPassage: the reading of the Errata; content:
#    the entry as the Errata print it. Whether 1683 and 1684 read the correction is in the content where the collation of
#    pei_1683.py confirms it (a place where both read alike overlaps the words).
import collections, difflib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pei_1683 as P

ROOT = P.ROOT; ED = P.ED; EDD = P.EDD
PAGES = os.path.join(ROOT, 'texts', ED, 'PEI82.json')
FIX = {'blat 92': 892}
# the printed words, where the closest words on the line are not the ones the erratum corrects (read on the page file):
# p. 81 l. 4 "Reyße" for "Rechte" ("ſelbige Rechte fürzunehmen", Columbus's voyage; not "drey Schiffe" three lines down);
# p. 100 l. 3 "sie" for "ſich" ("daß ſich gleichſam", not "die" of the line above); p. 405 l. 30 "Friede" for "Feind"
# ("ſelbiger Feind Anlaß"; 1683 and 1684 read "Friede").
AT = {(81, 4): 'Rechte', (100, 3): 'ſich', (405, 30): 'Feind'}
OUT = os.path.join(EDD, 'layers', 'corrections.json')


def entries(text):
    """[(page, line, wrong or None, right, entry text)] of the Errata."""
    pat = re.compile(r'(?:(Blat|bl|blat)\.?\s*(\d+)\.?\s*)?(?:l|lin)\.?\s*(\d+)\.?\s*')
    marks = list(pat.finditer(text)); out = []; page = None
    for k, m in enumerate(marks):
        end = marks[k + 1].start() if k + 1 < len(marks) else len(text)
        body = text[m.end():end].strip()
        if m.group(2):
            page = int(m.group(2)); key = '%s %s' % (m.group(1), m.group(2))
            page = FIX.get(key, page)
        line = int(m.group(3))
        body = re.sub(r'[.,]$', '', body).strip()
        w = re.match(r'vor/?\s*(.+?)/?\s*lese\s+(.+)$', body)
        wrong, right = (w.group(1).strip(' /'), w.group(2).strip()) if w else (None, body)
        right = re.sub(r'\s*&c$', '', right).strip()
        out.append((page, line, wrong, right, text[m.start():end].strip()))
    return out


def page_lines(pg):
    """The print lines of a page file: the body without the marker lines."""
    return [ln for ln in pg['body'].split('\n') if not re.fullmatch(r'\s*<<[^>]*>>\s*', ln)]


def page_words(lines):
    """[(folded word, line number from 1)] of the lines, a word divided at a line end joined (on its first line)."""
    out = []; carry = None
    for i, ln in enumerate(lines):
        ws = [m.group() for m in P.TOK.finditer(ln)]
        if carry is not None and ws:
            out[carry] = (out[carry][0] + P.fold(ws[0]), out[carry][1]); ws = ws[1:]
        carry = None
        for w in ws: out.append((P.fold(w), i + 1))
        if ws and re.search(r'[-⸗¬]\s*$', ln): carry = len(out) - 1
    return out


def unit_words(T, scan):
    """[(folded word, unit, start, end)] of the unit text that stands on the page (scan)."""
    out = []
    for u in T:
        if not any(p['scan'] == scan for p in u.get('pages', [])) or not u.get('text'): continue
        pbs = sorted(u.get('pb', []))
        first = u['pages'][0]['scan']
        a = 0 if first == scan else next((x[0] for x in pbs if x[2] == scan), None)
        if a is None: continue
        b = next((x[0] for x in pbs if x[2] > scan), len(u['text']))
        for m in P.TOK.finditer(u['text'], a, b): out.append((P.fold(m.group()), u['id'], m.start(), m.end()))
    return out


def locate(T, pages, page, line, wrong, right):
    scan = page + 30; pg = pages.get(scan)
    if not pg: return None, 'no page'
    PW = page_words(page_lines(pg)); UW = unit_words(T, scan)
    sm = difflib.SequenceMatcher(None, [w for w, _ in PW], [w for w, *_ in UW], autojunk=False)
    m = {}
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal' or (op == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): m[i1 + k] = j1 + k
    target = [P.fold(x) for x in P.TOK.findall(AT.get((page, line)) or wrong or right)]
    n = len(target); best = None
    if (page, line) in AT: wrong = AT[(page, line)]
    exact = [i for i, (w, ln) in enumerate(PW) if abs(ln - line) <= 1 and wrong is None
             and ''.join(x for x, _ in PW[i:i + n]) == ''.join(target)]
    for d in (0, 1, -1, 2, -2) + tuple(x for k in range(3, 40) for x in (k, -k)):
        if abs(d) > 2 and best and best[1] >= 0.75: break
        L = line + d
        idx = [i for i, (_, ln) in enumerate(PW) if ln == L]
        for i in idx:
            for k in {n, n + 1, max(1, n - 1)}:
                if i + k > len(PW): continue
                cand = ''.join(w for w, _ in PW[i:i + k]); r = difflib.SequenceMatcher(None, cand, ''.join(target), autojunk=False).ratio()
                if wrong is None and cand == ''.join(target): r = -1   # the line reads the correction already
                sc = r - (0.05 * abs(d) if abs(d) <= 2 else 0.12) - 0.02 * abs(k - n)
                if best is None or sc > best[0]: best = (sc, r, i, k, d)
        if best and best[1] >= 0.75 and d == 0: break
    if exact:   # the line prints the right reading: a copy corrected in the press, or no misprint there
        i = exact[0]; k = n; js = [m.get(x) for x in range(i, i + k)]
        if None not in js and len({UW[j][1] for j in js}) == 1:
            return (UW[js[0]][1], UW[js[0]][2], UW[js[-1]][3], 1.0, PW[i][1] - line), 'reads the correction'
    if not best or best[1] < 0.4: return None, 'not found (best %.2f)' % (best[1] if best else 0)
    sc, r, i, k, d = best
    js = [m.get(x) for x in range(i, i + k)]
    if None in js: return None, 'not aligned with the unit text'
    us = {UW[j][1] for j in js}
    if len(us) != 1: return None, 'two units'
    a, b = UW[js[0]][2], UW[js[-1]][3]
    return (UW[js[0]][1], a, b, r, d), 'ok'


def line_of(T, pages, unit, a):
    """(scan, print line) of the offset a of a unit's text."""
    u = next(x for x in T if x['id'] == unit); scan = P.page_of(u, a)[0]
    PW = page_words(page_lines(pages[scan])); UW = unit_words(T, scan)
    sm = difflib.SequenceMatcher(None, [w for w, _ in PW], [w for w, *_ in UW], autojunk=False)
    inv = {}
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        for k in range(j2 - j1): inv[j1 + k] = i1 + min(k, max(0, i2 - i1 - 1))
    j = next((k for k, x in enumerate(UW) if x[1] == unit and x[3] > a), len(UW) - 1)
    return scan, PW[inv.get(j, 0)][1]


def dta_rows(fn):
    """The rows of text lines on a DTA page image: runs of rows with ink in the middle of the page."""
    import numpy as np
    from PIL import Image
    im = np.asarray(Image.open(fn).convert('L'), dtype=float); h, w = im.shape
    ink = (im[:, int(w * 0.25):int(w * 0.70)] < 110).mean(axis=1)
    sm = np.convolve(ink, np.ones(9) / 9, mode='same'); thr = max(0.03, sm.max() * 0.18)
    runs = []; i = 0
    while i < h:
        if sm[i] > thr:
            j = i
            while j < h and sm[j] > thr: j += 1
            if j - i >= 12: runs.append((i, j))
            i = j
        else: i += 1
    return runs


def dta_strip(pages, scan, line, pad=2):
    """A crop of the DTA image of a page: the print line and pad lines above and below. The first row of text is the running
    head; where the rows found are not the page's lines and one or two more, the place is estimated by proportion."""
    from PIL import Image
    fn = P.DTAIMG % scan; n = len(page_lines(pages[scan])); runs = dta_rows(fn)
    im = Image.open(fn).convert('L')
    if len(runs) in (n + 1, n + 2):
        lo = runs[max(1, line - pad)][0]; hi = runs[min(len(runs) - 1, line + pad)][1]
    else:
        top, bot = (runs[0][0], runs[-1][1]) if runs else (0, im.height); lh = (bot - top) / (n + 2)
        lo = top + (line - pad) * lh; hi = top + (line + pad + 1.2) * lh
    lh = (hi - lo) / (2 * pad + 1)
    c = im.crop((int(im.width * 0.04), max(0, int(lo - 0.3 * lh)), int(im.width * 0.96), min(im.height, int(hi + 0.3 * lh))))
    return c.resize((900, int(c.height * 900 / c.width))) if c.width > 900 else c


def later_reading(places, unit, a, b):
    """The place of the collation of 1683 and 1684 (pei_1683.collate) that overlaps the words, where both read alike."""
    for c in places:
        if c['unit'] == unit and c['at'][0] < max(b, a + 1) and a < max(c['at'][1], c['at'][0] + 1) and c['class'] == 'both':
            return c
    return None


def build(places=None):
    T = json.load(open(os.path.join(EDD, 'text.json'), encoding='utf-8'))['units']
    pages = {p['scan']: p for p in json.load(open(PAGES, encoding='utf-8'))['pages']}
    err = next(u for u in T if u['id'] == 'Err')['text']
    E = entries(err)
    texts = {u['id']: u['text'] for u in T}
    rows = []
    for page, line, wrong, right, raw in E:
        got, why = locate(T, pages, page, line, wrong, right)
        row = {'page': page, 'line': line, 'wrong': wrong, 'right': right, 'entry': raw, 'status': why}
        if got:
            uid, a, b, r, d = got
            row.update(unit=uid, at=[a, b], printed=texts[uid][a:b], ratio=round(r, 2), off=d)
            c = later_reading(places or [], uid, a, b)
            if c: row['later'] = c
        rows.append(row)
    return rows


def items(rows):
    """The layer items: every erratum found, set on the printed words."""
    out = []
    for k, r in enumerate(rows):
        if r['status'] not in ('ok', 'reads the correction'): continue
        c = 'The Errata of 1682 (p. [940]): “%s”.' % r['entry'].rstrip(',. ')
        if r['status'] == 'reads the correction':
            c += (' The line prints “%s” in the copy of this edition (SLUB Dresden, the DTA images): the erratum may concern another '
                  'copy, or another place.' % r['printed'])
            if r['page'] == 300: c += ' The OCR of the BSB copy of 1682 (11343463bsb) reads “Pomingo” there.'
        elif r.get('off'): c += ' The words stand on line %d, not %d.' % (r['line'] + r['off'], r['line'])
        if r.get('later') is not None:
            c += ' 1683 and 1684 read the correction (layer “1683 and 1684 editions”).'
        out.append({'id': 'E%d' % (k + 1), 'unit': r['unit'], 'type': 'erratum of 1682', 'content': c, 'placed': True,
                    'passage': r['printed'], 'otherPassage': r['right'], 'at': [['t', r['at'][0], r['at'][1]]]})
    return out


def write(EI, rows):
    n = collections.Counter(r['status'] for r in rows)
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'corrections', 'kind': 'variants',
         'base': 'Frankfurt am Main 1682, as printed', 'other': 'the Errata printed at the end of the book (p. [940], the unit Err)',
         'description': ('The Errata of 1682, set on the words they correct; the text keeps the print. Each erratum gives a page and a '
                         'line and the right reading, a few the wrong words too. The words were found by tools/transcription/'
                         'pei_errata.py on the line the erratum names (else up to two lines up or down, else on the page), as the '
                         'words most like the right reading, and three by hand (p. 81 “Rechte”, p. 100 “ſich”, p. 405 “Feind”). '
                         '“blat 92” in the last entry is p. 892. %d errata, %d set on their words; at %d the line prints the right '
                         'reading in this copy (pp. 300, 317, 389), and the item stands on those words. passage: the words as printed; '
                         'otherPassage: the reading of the Errata (for an addition, the words with the added one). Where the prints of '
                         '1683 and 1684 read the correction, the item says so.') % (len(rows), n['ok'], n['reads the correction']),
         'items': EI}
    with open(OUT, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')


if __name__ == '__main__':
    rows = build()
    for r in rows:
        print('%3s l.%-2s %-28s -> %-30s %s %s %s' % (r['page'], r['line'], repr(r.get('printed')), r['right'], r['status'],
                                                     r.get('ratio', ''), ('off %d' % r['off']) if r.get('off') else ''))
    print(len(rows), 'errata', collections.Counter(r['status'] for r in rows))
