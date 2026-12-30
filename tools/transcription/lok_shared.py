# Shared helpers for the Locke edition (locke-two-treatises-1764): paths, the archive.org copies, OCR word streams with their
# boxes, word folding. Used by lok_data.py, lok_qc.py, lok_1690.py, lok_reuse.py and the reader-batch scripts.
import html, json, os, re, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'locke')
ED = 'locke-two-treatises-1764'
XML = os.path.join(W, 'oll', 'Locke_0057.xml')

# The 1764 copies on archive.org. Body page p is on leaf p + BODY of each copy; the front pages are bound in different orders.
COPIES = {
    'J': {'id': 'twotreatisesofgo00lock_0', 'name': 'John Carter Brown Library copy', 'body': 15,
          'front': {'Tit': 12, 'Adv': 14, 'HT': 4, 'Pref': [6, 7, 8, 9], 'CnI': 10, 'CnII': 11}},
    'E': {'id': 'bim_eighteenth-century_two-treatises-of-governm_locke-john_1764', 'name': 'ECCO film (British Library copy)', 'body': 13,
          'front': {'Tit': 4, 'Adv': 0, 'HT': 7, 'Pref': [8, 9, 10, 11], 'CnI': 12, 'CnII': 13}},
    'Y': {'id': 'ytwotreatisesofg00lockuoft', 'name': 'York University Libraries copy', 'body': 13,
          'front': {'Tit': 6, 'Adv': None, 'HT': 4, 'Pref': [10, 11, 12, 13], 'CnI': 8, 'CnII': 9}},
}
LINK = 'J'   # the copy the page links open
# The OLL PDF (work/locke/oll/0057_Bk.pdf, 429 pages, 600 ppi): the copy the XML was keyed from. Body page p is PDF page p + 13.
PDF = {'body': 13, 'front': {'Tit': 3, 'Adv': 4, 'HT': 6, 'Pref': [8, 9, 10, 11], 'CnI': 12, 'CnII': 13}}

# Other editions
EDS = {
    '1690': 'bim_early-english-books-1641-1700_two-treatises-of-governm_locke-john_1690',
    '1690b': 'twotreatisesofgo00lock_1',
    '1694': 'bim_early-english-books-1641-1700_two-treatises-of-governm_locke-john_1694',
    '1698': 'bim_early-english-books-1641-1700_two-treatises-of-governm_locke-john_1698',
    '1713': 'bim_eighteenth-century_two-treatises-of-governm_locke-john_1713',
}


def url(ident, leaf): return 'https://archive.org/details/%s/page/n%d/mode/1up' % (ident, leaf)


def fold(t):
    """Lower case, long s and f as one letter, ligatures opened, accents dropped, curly apostrophe straight."""
    t = ''.join(c for c in unicodedata.normalize('NFKD', html.unescape(t)) if not unicodedata.combining(c))
    return t.lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")


def words(t):
    t = fold(t)
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t).replace('-', '')
    return re.findall(r"[a-z0-9]+", t)


def word_spans(t):
    """The words of words(t) (without the hyphen joining), each with its span in t."""
    f = []; src = []
    for k, ch in enumerate(t):
        g = fold(ch); f.append(g); src += [k] * len(g)
    f = ''.join(f)
    return [(m.group(), src[m.start()], src[m.end() - 1] + 1) for m in re.finditer(r'[a-z0-9]+', f)]


def plain(h):
    h = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', h)
    h = h.replace('<span class="para"></span>', ' ')
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h))).strip()


_LL = {}


def leaf_lines(ident):
    """Per leaf of a djvu.xml: its size, and per WORD element (in order) its box (l, t, r, b), line number and text."""
    if ident in _LL: return _LL[ident]
    p = os.path.join(W, 'ia', ident, ident + '_djvu.xml')
    x = open(p, encoding='utf-8', errors='replace').read()
    out = []
    for o in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        w, h = (int(v) for v in re.search(r'width="(\d+)" height="(\d+)"', o).groups())
        ws = []; lines = []
        for li, L in enumerate(re.findall(r'<LINE[^>]*>(.*?)</LINE>', o, re.S)):
            box = None; n = 0
            for c, t in re.findall(r'<WORD coords="([\d,]+)"[^>]*>([^<]*)</WORD>', L):
                cs = [int(v) for v in c.split(',')]
                l, b, r, tp = cs[:4]
                ws.append({'box': (l, tp, r, b), 'line': li, 'text': html.unescape(t)})
                box = (l, tp, r, b) if box is None else (min(box[0], l), min(box[1], tp), max(box[2], r), max(box[3], b)); n += 1
            lines.append({'box': box, 'n': n})
        out.append({'w': w, 'h': h, 'words': ws, 'lines': lines})
    _LL[ident] = out
    return out


def stream(ident, leaves=None):
    """The folded words of a copy in reading order, and for each (leaf, word index in the leaf). Words divided at a line end
    are joined (the position is the first part's)."""
    LL = leaf_lines(ident); ws = []; pos = []
    for leaf, lf in enumerate(LL):
        if leaves is not None and leaf not in leaves: continue
        el = lf['words']; i = 0
        while i < len(el):
            t = el[i]['text']; j = i
            while t.endswith(('-', '¬')) and j + 1 < len(el): j += 1; t = t[:-1] + el[j]['text']
            for w in words(t): ws.append(w); pos.append((leaf, i))
            i = j + 1
    return ws, pos


def load(p):
    with open(p, encoding='utf-8') as f: return json.load(f)


def dump(o, p, indent=1):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(o, f, ensure_ascii=False, indent=indent); f.write('\n')
