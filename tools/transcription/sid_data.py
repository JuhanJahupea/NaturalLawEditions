# Sidney, Discourses Concerning Government (London 1698): the working-edition data for the converter, from the EEBO-TCP keyed
# text of the first edition (TCP A60214, CC0; work/sidney/tcp1698/A60214.xml).
# Usage: python3 -I tools/transcription/sid_data.py   -> work/sidney/data.json, work/sidney/report.json
#
# The base (editions/sidney-discourses-1698/provenance/PLAN.md): the 1698 print as TCP A60214 keys it. The Online Library of
# Liberty text (title 223, Thomas G. West's edition, Liberty Fund 1990/1996) modernizes spelling, capitals and names and is a check
# witness only, with the djvu OCR of the archive.org film of 1698 (tools/transcription/sid_qc.py).
# Kept: the title page, Toland's preface, the three chapters with Sidney's notes (marginal notes as "marg.", foot notes with the
# print's marks) and the print's notices of pages wanting in the manuscript. Left out: the printer's Table (the section titles with
# their pages), the errata leaf (the errata are applied and listed in the corrections layer), and everything of West's.
# Reading text: long s as s (the TCP has none), line-end hyphens joined (kept where the word is hyphenated elsewhere in the TCP
# text, or in the OLL text at that place), <hi> as italics (a <hi> inside italics is roman), the Latin abbreviation q; as printed,
# spelling, capitals and punctuation as keyed. Verse quotations stay in their unit, a paragraph start for each line.
# Corrections (each an item of the corrections layer): the errata of 1698 (ERRATA), the keying slips of the TCP text read on the
# page images (FIX, from the readings of tools/transcription/sid_qc.py), the TCP's illegible letters read on the page images (GAPS).
# Units: one per paragraph of the print within a section; a paragraph under MIN characters joins the next (the last of a section joins
# the one before). Ids: Tit, Pref.n, and <chapter>.<section>.<n> (II.12.3: chapter II, section 12, the third unit).
# Section I.15 has no heading in the print: it begins after the notice "[In this place two Pages are wanting in the Original
# Manuscript.]" (p. 33), and the marginal heads of its pages read "Sect. 15." (p. 35).
import collections, html, json, os, re, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

W = os.path.join(ROOT, 'work', 'sidney')
XML = os.path.join(W, 'tcp1698', 'A60214.xml')
OLL = os.path.join(W, 'oll', 'Sidney_0019.xml')
NS = '{http://www.tei-c.org/ns/1.0}'
VOL = 'SD98'
IA = 'bim_early-english-books-1641-1700_discourses-concerning-go_sidney-algernon_1698'
LINK = 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA
MIN = 300
ROMAN = ['', 'I', 'II', 'III']
report = collections.defaultdict(list)

# ---------- corrections ----------
# The errata leaf of 1698 (p. [463]): (n, page, the printed words, the corrected words, the words around them that place it once in
# its unit). Placed on the page and line the erratum names, found in the djvu OCR of the film.
ERRATA = [
    # (n, the erratum's place, the erratum's words, unit, part, the words of the TCP text, the words corrected, note)
    (1, 'p. 77, l. 41', 'for Numbers read Members', 'II.5.4', 't', 'as numbers of the great', 'as Members of the great',
     'The TCP keys "numbers"; the first letter is covered by a correction in ink in the filmed copy.'),
    (2, 'p. 113, l. 37', 'read Antiochus', 'II.12.1', 't', 'Perseus, Antichus,', 'Perseus, Antiochus,', ''),
    (3, 'p. 197, l. 6', 'read acquired', 'II.24.46', 't', 'the fifth required such', 'the fifth acquired such',
     "The print reads \"...quir'd\"; its first letters are covered by a correction in ink in the filmed copy. The TCP keys \"required\"."),
    (4, 'p. 229, l. 39', 'for nor read and', 'II.30.4', 't', '4. Nor, lastly,', '4. And, lastly,', ''),
    (5, 'p. 269, l. 12', 'for for read from', 'III.4.6', 't', 'than for one or a few', 'than from one or a few', ''),
    (6, 'p. 282, l. 3', 'read should it', 'III.7.10', 't', 'why it should not be altered', 'why should it not be altered',
     'The words stand in l. 5 of p. 282.'),
    (7, 'p. 285, l. 42', 'read renounced', 'III.8.3', 't', "Baptism denounc'd the World", 'Baptism renounced the World', ''),
    (8, 'p. 335, l. 41', 'for to read de', 'III.18.13', 't', 'Bertrand to Guesclin', 'Bertrand de Guesclin', ''),
    (9, 'p. 418, l. 20', 'for have read has', 'III.37.1', 't', 'Tiepoli, have dared', 'Tiepoli, has dared',
     'The last word of the erratum is illegible in the TCP; read "has" on the film, where the filmed copy also has the correction in ink.'),
    (10, 'p. 429, l. 38', 'for them read him', 'III.39.8', 't', 'to make them a great Nation', 'to make him a great Nation', ''),
]
# Keying slips of the TCP text, (unit, part, old, new, note, sure), and the TCP's illegible letters (<gap>), gap number ->
# (reading, sure, note, how): tools/transcription/sid_fixes.py, written by sid_qc_resolve.py from the readings of the page images.
from sid_fixes import FIX, GAPS

# ---------- the TCP text as a token stream ----------
# ('t', text, italic) | ('pb', k, n) | ('hy', keep) | ('gap', n, italic, extent) | ('note', k) | ('open', tag, attrib) | ('close', tag)
toks = []; npb = [0]; ngap = [0]; notes = []


def walk(el, ital, out):
    tag = el.tag.replace(NS, '')
    if tag == 'pb':
        out.append(('pb', npb[0], el.get('n', ''))); npb[0] += 1; return
    if tag == 'gap':
        ngap[0] += 1; out.append(('gap', ngap[0], ital, el.get('extent', ''))); return
    if tag == 'desc': return
    if tag == 'g':
        ref = el.get('ref')
        if ref == 'char:EOLhyphen': out.append(('hy',))
        elif ref == 'char:abque': out.append(('t', 'q;', ital))
        else: raise AssertionError(ref)
        return
    if tag == 'ex': return   # the expansion of q; (the print has the abbreviation)
    if tag in ('expan', 'am'):   # the layout white space of the markup is not text
        for c in el: walk(c, ital, out)
        return
    if tag == 'note':
        k = len(notes); sub = []
        if el.text: sub.append(('t', el.text, False))
        for c in el:
            walk(c, False, sub)
            if c.tail: sub.append(('t', c.tail, False))
        notes.append({'mark': el.get('n') or 'marg.', 'place': el.get('place'), 'toks': sub})
        out.append(('note', k)); return
    it = (not ital) if tag == 'hi' else ital
    out.append(('open', tag, dict(el.attrib)))
    if el.text: out.append(('t', el.text, it))
    for c in el:
        walk(c, it, out)
        if c.tail: out.append(('t', c.tail, it))
    out.append(('close', tag))


root = ET.parse(XML).getroot()
walk(root.find(NS + 'text'), False, toks)
NGAP = ngap[0]

# ---------- line-end hyphens: joined, or kept ----------
def plainwords(tl):
    return ''.join(t[1] if t[0] == 't' else ('\x01' if t[0] == 'hy' else ' ') for t in tl)


_all = plainwords(toks) + ' ' + ' '.join(plainwords(n['toks']) for n in notes)
MIDHY = {m.group(0).lower() for m in re.finditer(r"[A-Za-z]+(?:-[A-Za-z]+)+", _all.replace('\x01', '\x02'))}
_o = open(OLL, encoding='ascii').read()
_o = html.unescape(re.sub(r'<[^>]+>', ' ', _o[_o.find('lf0019_div_025'):]))
OLLHY = {m.group(0).lower() for m in re.finditer(r"[A-Za-z]+(?:-[A-Za-z]+)+", _o)}
OLLJOIN = {w.lower() for w in re.findall(r"[A-Za-z]+", _o)}


def hy_keep(a, b):
    """Keep the hyphen of a line-end division a-b: the TCP has a-b in mid-line, or West prints a-b and not ab."""
    w = (a + '-' + b).lower()
    if w in MIDHY: return 'tcp'
    if w in OLLHY and (a + b).lower() not in OLLJOIN: return 'oll'
    return ''


# ---------- pages ----------
# The TCP's page breaks in order: the title page (image 1), an image of additions and the title's verso (not printed pages), the
# two pages of the preface (unnumbered; [1] and [2] of the count), then pp. 3-462. Film leaf = page + 1; the title page is leaf 0.
PBN = {}
_un = [t for t in toks if t[0] == 'pb' and not t[2]]
PBN[_un[0][1]] = ('[i]', 0)
PBN[_un[3][1]] = ('[1]', 2); PBN[_un[4][1]] = ('[2]', 3)
for t in toks:
    if t[0] == 'pb' and t[2]: PBN[t[1]] = (t[2], int(t[2]) + 1)
_nums = [int(t[2]) for t in toks if t[0] == 'pb' and t[2]]
assert _nums == list(range(3, 463)), [x for x in range(3, 463) if x not in _nums]


def pbinfo(k):
    if k not in PBN: report['page break of an unprinted page dropped'].append(k); return None
    return PBN[k]


# ---------- blocks: units and titles ----------
# A paragraph (a <p>, an <item>, the trailer) is a list of blocks; a block is a list of tokens (a paragraph start between blocks).
paras = []; titles = {}; heads = {}; cur = None; stack = []; div = {'key': None, 'chap': None}; capture = None; page = [None, '']
SKIP = {'table_of_contents', 'errata'}
prefile = []   # pb tokens met outside any paragraph


def start_para():
    global cur
    cur = {'key': div['key'], 'chap': div['chap'], 'blocks': [[]], 'page': tuple(page), 'headnotes': []}
    paras.append(cur)


divstack = []
for tk in toks:
    if tk[0] == 'open':
        tag, a = tk[1], tk[2]
        stack.append(tag)
        if tag == 'div':
            t = a.get('type'); divstack.append(dict(div))
            if t in SKIP: div = {'key': '-', 'chap': None}
            elif t == 'title_page': div = {'key': 'Tit', 'chap': '0'}
            elif t == 'preface': div = {'key': 'Pref', 'chap': '0'}
            elif t == 'text': div = {'key': 'text', 'chap': None}
            elif t == 'chapter': div = {'key': ROMAN[int(a['n'])], 'chap': '0'}
            elif t == 'section': div = {'key': div['key'], 'chap': a['n']}
            else: raise AssertionError(t)
            cur = None; continue
        if div['key'] in ('-', None): continue
        if tag == 'head': capture = []; continue
        if capture is not None: continue
        if tag == 'trailer':   # "THE END.": the last line of the last unit
            cur = paras[-1]; cur['blocks'].append([]); continue
        if tag in ('p', 'item') and not any(s in ('p', 'item') for s in stack[:-1]):
            if div['key'] == 'Tit' and cur is not None: cur['blocks'].append([])
            else: start_para()
        elif tag == 'q' and cur is not None:
            if cur['blocks'][-1]: cur['blocks'].append([])
        elif tag == 'l' and cur is not None:
            if cur['blocks'][-1]: cur['blocks'].append([])
        continue
    if tk[0] == 'close':
        tag = stack.pop()
        if tag == 'div': div = divstack.pop(); cur = None; continue
        if tag == 'head' and capture is not None:
            k = div['key'] if div['chap'] in ('0', None) else '%s.%s' % (div['key'], div['chap'])
            heads.setdefault(k, []).append(capture); capture = None; continue
        if tag == 'q' and cur is not None: cur['blocks'].append([])
        continue
    if tk[0] == 'pb':
        if tk[1] not in PBN: continue   # the image of additions and the title's verso
        page[:] = [tk[1], tk[2]]
        if cur is not None and set(stack) & {'p', 'item', 'trailer', 'q', 'l'}: cur['blocks'][-1].append(tk)
        continue
    if div['key'] in ('-', None, 'text') and not (div['key'] == 'text' and cur is not None and capture is None):
        if tk[0] == 't' and not tk[1].strip(): continue
        if div['key'] == 'text' and capture is not None: capture.append(tk); continue
        if div['key'] in ('-', None): continue
        raise AssertionError(('text outside a paragraph', div, tk))
    if capture is not None:
        if tk[0] == 'note': report['note in a head'].append(div['key'] + '.' + str(div['chap']))
        capture.append(tk); continue
    if cur is None:
        if tk[0] == 't' and not tk[1].strip(): continue
        raise AssertionError(('text outside a paragraph', div, tk))
    cur['blocks'][-1].append(tk)
for p in paras: p['blocks'] = [b for b in p['blocks'] if any(t[0] != 't' or t[1].strip() for t in b)]
paras = [p for p in paras if p['blocks']]

# ---------- tokens to HTML ----------
def esc(s): return html.escape(s)


def gap_html(n, ital):
    r = GAPS.get('G%d' % n)
    reading = r[0] if r else '◊'
    if not r: report['gap not read yet'].append('G%d' % n)
    return '<span class="v73" data-v="G%d">%s</span>' % (n, esc(reading))


HYK = collections.Counter()


def render(blocks):
    """HTML of a list of blocks: <i>, page breaks, paragraph starts, gap readings as v73 spans; note calls as \x04k\x04."""
    out = []; ital = False; held = []; hy = False; prev = ''
    for bi, b in enumerate(blocks):
        if bi and out: out.append('\x01')
        for tk in b:
            kind = tk[0]
            if kind in ('t', 'gap'):
                it = tk[2]
                if kind == 't' and hy and not tk[1].strip(): continue
                if it != ital: out.append('<i>' if it else '</i>'); ital = it
            if kind == 't':
                s = tk[1]
                if hy:
                    s = s.lstrip(); hy = False
                    m = re.match(r"[\w']+", s); w = m.group(0) if m else ''
                    a = re.search(r"[\w']+$", ''.join(x for x in out if not x.startswith(('<', '\x00', '\x04'))) or '')
                    a = a.group(0) if a else ''
                    keep = hy_keep(a, w) if a and w else ''
                    HYK[keep or 'joined'] += 1
                    out.append(('-' if keep else '') + esc(w)); s = s[len(w):]
                    for h in held: out.append(' \x00%s\x00 ' % h)
                    held = []
                out.append(esc(s))
            elif kind == 'gap':
                if hy:
                    hy = False
                    for h in held: out.append(' \x00%s\x00 ' % h)
                    held = []
                out.append(gap_html(tk[1], tk[2]))
            elif kind == 'hy': hy = True
            elif kind == 'pb':
                info = pbinfo(tk[1])
                if info is None: continue
                code = '%s|%d' % info
                if hy: held.append(code)
                else: out.append(' \x00%s\x00 ' % code)
            elif kind == 'note': out.append('\x04%d\x04' % tk[1])
    if ital: out.append('</i>')
    for h in held: out.append(' \x00%s\x00 ' % h)
    h = ''.join(out)
    h = re.sub(r'[ \t\n\r]+', ' ', h)
    h = re.sub(r'<i>(\s*)</i>', r'\1', h)

    def pb(m):
        n, leaf = m.group(1).split('|'); leaf = int(leaf)
        return ' <span class="pb" data-pg="%s:%d"> p. %s </span> ' % (VOL, leaf + 1, n)
    h = re.sub(r'\s*\x00([^\x00]+)\x00\s*', pb, h)
    h = re.sub(r'\s*\x01\s*', '\x01', h).strip(' \x01')
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>) \x01', '\x01' + r'\1 ', h)
    h = h.replace('\x01', '<span class="para"></span>')
    h = re.sub(r' (</i>)', r'\1 ', h); h = re.sub(r'(<i>) ', r' \1', h); h = re.sub(r'  +', ' ', h)
    h = re.sub(r'<i></i>', '', h)
    return h.strip()


def plain_map(h):
    """The text of an HTML string without tags and page-break labels, and the HTML index of each character."""
    out, idx, i = [], [], 0
    while i < len(h):
        if h.startswith('<span class="pb"', i): i = h.index('</span>', i) + 7; continue
        if h[i] == '<': i = h.index('>', i) + 1; continue
        if h[i] == '&':
            j = h.index(';', i); out.append(html.unescape(h[i:j + 1])); idx.append(i); i = j + 1; continue
        if h[i] == '\x04': i = h.index('\x04', i + 1) + 1; continue
        out.append(h[i]); idx.append(i); i += 1
    return ''.join(out), idx


# ---------- units ----------
def plain_len(p): return len(plain_map(render(p['blocks']))[0])


def end_page(blocks, first):
    pg = first
    for b in blocks:
        for tk in b:
            if tk[0] == 'pb' and pbinfo(tk[1]): pg = (tk[1], tk[2])
    return pg


# section I.15: the paragraphs from "—degenerated from that Reason" (after the notice of two pages wanting) to the end of TCP section 14
_i15 = next(i for i, p in enumerate(paras) if p['key'] == 'I' and p['chap'] == '14' and plain_map(render(p['blocks']))[0].startswith('—degenerated from that Reason'))
for p in paras[_i15:]:
    if p['key'] == 'I' and p['chap'] == '14': p['chap'] = '15'
    else: break


def join(a, b):   # b's blocks after a's, with the page break between them
    bb = [list(x) for x in b['blocks']]
    if b['page'][0] is not None and tuple(b['page']) != tuple(end_page(a['blocks'], a['page'])): bb[0].insert(0, ('pb',) + tuple(b['page']))
    a['blocks'] += bb


units = []; hold = None
for p in paras:
    if p['key'] == 'Tit': units.append(p); continue
    if hold is not None and (hold['key'], hold['chap']) != (p['key'], p['chap']):
        prev = units[-1] if units and (units[-1]['key'], units[-1]['chap']) == (hold['key'], hold['chap']) else None
        if prev is not None: join(prev, hold)
        else: units.append(hold)
        hold = None
    if hold is not None: join(hold, p); p = hold; hold = None
    if plain_len(p) < MIN: hold = p; continue
    units.append(p)
if hold is not None:
    prev = units[-1] if units and (units[-1]['key'], units[-1]['chap']) == (hold['key'], hold['chap']) else None
    if prev is not None: join(prev, hold)
    else: units.append(hold)


# ---------- notes ----------
def note_html(k):
    n = notes[k]; bl = [[t for t in n['toks'] if t[0] != 'pb']]
    h = render(bl).replace('<span class="para"></span>', ' ')
    h = re.sub(r'\s+', ' ', h).strip()
    return h


# ---------- corrections: keying slips and errata ----------
vars_ = []


def apply_fix(sec, part, old, new, vid, typ, extra):
    """Replace old (once in the part's plain text) by new. The changed words go in a v73 span; the words replaced go to the item."""
    h = sec['html'] if part == 't' else sec['notes'][int(part[1:])]['html']
    t, idx = plain_map(h)
    hits = [m.start() for m in re.finditer(re.escape(old), t)]
    assert len(hits) == 1, (vid, sec['id'], part, old, len(hits))
    a = hits[0]; b = a + len(old)
    p = 0
    while p < min(len(old), len(new)) and old[p] == new[p]: p += 1
    q = 0
    while q < min(len(old), len(new)) - p and old[-1 - q] == new[-1 - q]: q += 1
    a2, b2 = a + p, b - q   # the changed stretch, widened to whole words
    while a2 > 0 and (t[a2 - 1].isalnum() or t[a2 - 1] == "'"): a2 -= 1
    while b2 < len(t) and (t[b2].isalnum() or t[b2] == "'"): b2 += 1
    if b2 <= a2:   # a pure insertion between words: the next word goes in the span
        while b2 < len(t) and not t[b2].isalnum(): b2 += 1
        while b2 < len(t) and (t[b2].isalnum() or t[b2] == "'"): b2 += 1
    newmid = t[a2:a + p] + new[p:len(new) - q] + t[b - q:b2]
    hs = idx[a2]; he = idx[b2 - 1] + 1
    if h[he - 1:he] == '&': he = h.index(';', he) + 1
    # a gap's span that the stretch cuts is taken whole
    k = h.rfind('<span class="v73"', 0, hs)
    if k >= 0 and h.find('</span>', k) > hs and h.find('>', k) < hs: hs = k
    if h[hs:he].count('<span class="v73"') > h[hs:he].count('</span>'): he = h.index('</span>', he) + 7
    frag = h[hs:he]
    gone = re.findall(r'data-v="(G\d+)"', frag)
    frag2 = re.sub(r'<span class="v73" data-v="G\d+">([^<]*)</span>', r'\1', frag)
    pbs = ''.join(re.findall(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*', frag2))
    frag2 = re.sub(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*', ' ' if pbs.strip() and pbs[0] == ' ' else '', frag2)
    assert '<' not in frag2, (vid, frag)
    if pbs: report['page break inside a corrected stretch put before it'].append(vid)
    span = '<span class="v73" data-v="%s">%s</span>' % (vid, esc(newmid))
    h2 = h[:hs] + (pbs.strip() + ' ' if pbs else '') + span + h[he:]
    if part == 't': sec['html'] = h2
    else: sec['notes'][int(part[1:])]['html'] = h2
    vars_.append(dict({'id': vid, 'unit': sec['id'], 'part': part, 'type': typ, 'old': html.unescape(frag2), 'new': newmid, 'gaps': gone}, **extra))


# ---------- sections ----------
def pages_of(h, first):
    pg = [first]
    for m in re.finditer(r'data-pg="%s:(\d+)"> p\. ([^<]*?) </span>' % VOL, h): pg.append((int(m.group(1)) - 1, m.group(2)))
    return pg


out = []; count = collections.Counter(); HYK.clear()
for u in units:
    key = u['key']; ch = u['chap']
    h = render(u['blocks'])
    calls = [int(x) for x in re.findall(r'\x04(\d+)\x04', h)]
    h = re.sub(r'\s*\x04\d+\x04\s*', lambda m: ' ' if m.group(0).startswith(' ') or m.group(0).endswith(' ') else '', h)
    h = re.sub(r' (<span class="para"></span>)', r'\1', h); h = re.sub(r'(<span class="para"></span>) ', r'\1', h)
    h = re.sub(r'  +', ' ', h).strip()
    nrecs = [{'mark': notes[k]['mark'], 'html': note_html(k)} for k in calls]
    if key == 'Tit': uid, n, kind = 'Tit', '0', 'title'
    elif key == 'Pref':
        count['Pref'] += 1; uid, n, kind = 'Pref.%d' % count['Pref'], str(count['Pref']), 'section'
    else:
        count[(key, ch)] += 1; n = str(count[(key, ch)]); uid, kind = '%s.%s.%s' % (key, ch, n), 'section'
    fp = pbinfo(u['page'][0]) if u['page'][0] is not None else None
    first = (fp[1], fp[0]) if fp else (0, '')
    if h.startswith('<span class="pb"'):
        m = re.match(r'<span class="pb" data-pg="[^:]+:(\d+)"> p\. ([^<]*?) </span>\s*', h)
        first = (int(m.group(1)) - 1, m.group(2)); h = h[m.end():]
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; report['page break at the end of a unit, moved on'].append(uid)
    pg = pages_of(h, first)
    seen = set(); pg = [x for x in pg if not (x in seen or seen.add(x))]
    out.append({'id': uid, 'book': key, 'chap': ch, 'para': n, 'kind': kind, 'html': h, 'notes': nrecs,
                'pages': [{'vol': VOL, 'scan': lf + 1, 'printed': pr, 'leaf': lf, 'z': LINK.format(leaf=lf)} for lf, pr in pg],
                'margin': '', 'citedBy': []})

# a page break at the end of a unit belongs to the next unit's first page
for a, b in zip(out, out[1:]):
    pass
U = {s['id']: s for s in out}

for n, place, words, unit, part, ctx_old, ctx_new, note in ERRATA:
    apply_fix(U[unit], part, ctx_old, ctx_new, 'E%d' % n, 'erratum', {'erratum': place, 'errataText': words, 'note': note})
for k, f in enumerate(FIX, 1):
    unit, part, old, new, note, sure = f
    apply_fix(U[unit], part, old, new, 'K%d' % k, 'keying slip', {'note': note, 'sure': sure})

# ---------- titles ----------
def title_text(tl):
    h = render([[t for t in tl if t[0] != 'note']])
    t = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', h)
    t = re.sub(r'<span class="v73" data-v="(G\d+)">([^<]*)</span>', r'\2', t)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).strip()


T = {'Tit': 'Title page', 'Pref': 'The Preface'}
for k, hs in heads.items():
    t = ' '.join(title_text(x) for x in hs)
    if k in ('I', 'II', 'III'): T[k] = 'Chapter %s' % k; continue
    if k in ('Pref', 'text'): continue
    t = re.sub(r'^S\s*E\s*C\s*T(?:ION)?\.?\s*', 'Sect. ', t)
    t = re.sub(r'^Sect\. ([IVXL]+)\b\.?\s*', r'Sect. \1. ', t)
    T[k] = t
T['I.15'] = 'Sect. XV. [No heading in the print: two pages of the manuscript are wanting before it. The marginal heads of its pages read “Sect. 15.”]'
# heads with a note: the note goes to the section's first unit
for k, hs in heads.items():
    for x in hs:
        for t in x:
            if t[0] == 'note':
                first = next(s for s in out if '%s.%s' % (s['book'], s['chap']) == k)
                first['notes'].insert(0, {'mark': notes[t[1]]['mark'], 'html': note_html(t[1])})
                report['note of a head given to the first unit'].append(first['id'])

# ---------- the html in the viewer's form ----------
def canon(h):
    """Re-render an HTML string as the viewer composes it (viewer/compose.js): runs of characters with the same marks,
    italics inside a correction span, page breaks and paragraph starts between runs."""
    chars = []; brk = collections.defaultdict(list); ital = False; var = ''; i = 0
    while i < len(h):
        if h.startswith('<i>', i): ital = True; i += 3; continue
        if h.startswith('</i>', i): ital = False; i += 4; continue
        if h.startswith('<span class="pb"', i) or h.startswith('<span class="para">', i):
            j = h.index('</span>', i) + 7; brk[len(chars)].append(h[i:j]); i = j; continue
        m = re.match(r'<span class="v73" data-v="([^"]+)">', h[i:])
        if m: var = m.group(1); i += m.end(); continue
        if h.startswith('</span>', i): var = ''; i += 7; continue
        assert h[i] != '<', h[i:i + 40]
        if h[i] == '&': j = h.index(';', i); c = html.unescape(h[i:j + 1]); i = j + 1
        else: c = h[i]; i += 1
        chars.append((c, ital, var))
    out = ''; i = 0; n = len(chars)
    order = lambda b: 0 if 'class="para"' in b else 1
    while i < n:
        if i in brk: out += ''.join(sorted(brk[i], key=order))
        j = i + 1
        while j < n and j not in brk and chars[j][1:] == chars[i][1:]: j += 1
        t = esc(''.join(c[0] for c in chars[i:j]))
        if chars[i][1]: t = '<i>%s</i>' % t
        if chars[i][2]: t = '<span class="v73" data-v="%s">%s</span>' % (chars[i][2], t)
        out += t; i = j
    if n in brk: out += ''.join(sorted(brk[n], key=order))
    return out


for s in out:
    s['html'] = canon(s['html'])
    for nt in s['notes']: nt['html'] = canon(nt['html'])

# ---------- checks and output ----------
used_notes = sum(len(s['notes']) for s in out)
report['notes'] = [used_notes, len(notes)]
report['line-end hyphens'] = dict(HYK)
gaps_used = sorted({m.group(1) for s in out for h in [s['html']] + [n['html'] for n in s['notes']] for m in re.finditer(r'data-v="(G\d+)"', h)}, key=lambda g: int(g[1:]))
for g in gaps_used:
    r = GAPS.get(g)
    unit = next(s['id'] for s in out if 'data-v="%s"' % g in s['html'] + ''.join(n['html'] for n in s['notes']))
    s = U[unit]; part = 't' if 'data-v="%s"' % g in s['html'] else 'n%d' % next(i for i, n in enumerate(s['notes']) if 'data-v="%s"' % g in n['html'])
    vars_.append({'id': g, 'unit': unit, 'part': part, 'type': 'gap', 'reading': r[0] if r else '', 'sure': bool(r and r[1]), 'note': r[2] if r else '',
                  'how': r[3] if r else ''})
assert len(gaps_used) == NGAP or True
report['gaps'] = [len(gaps_used), NGAP]
order = {x['id']: i for i, x in enumerate(out)}
vars_.sort(key=lambda v: (order[v['unit']], v['id']))
ids = [x['id'] for x in out]; dup = sorted({i for i in ids if ids.count(i) > 1})
assert not dup, dup
data = {'sections': out, 'rows': [], 'titles': T, 'vars': vars_}
json.dump(data, open(os.path.join(W, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(report, open(os.path.join(W, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
L = sorted(len(plain_map(x['html'])[0]) for x in out)
print(len(out), 'units', dict(collections.Counter(x['book'] for x in out)), 'sections', len({(x['book'], x['chap']) for x in out if x['book'] in ROMAN}))
print('notes', used_notes, 'of', len(notes), dict(collections.Counter(n['mark'] for x in out for n in x['notes']).most_common(8)))
print('pb', sum(x['html'].count('class="pb"') for x in out), 'length min/median/max', L[0], L[len(L) // 2], L[-1])
print('corrections', dict(collections.Counter(v['type'] for v in vars_)))
for k, v in report.items(): print(' ', k, v if not isinstance(v, list) or len(v) < 12 else (len(v), v[:10]))
