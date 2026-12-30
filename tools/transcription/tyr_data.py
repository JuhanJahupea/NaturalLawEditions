# tyr_data.py <work dir>: build the data of tyrrell-patriarcha-1681, James Tyrrell, Patriarcha non monarcha. The Patriarch
# Unmonarch'd (London: Richard Janeway, 1681), from the EEBO-TCP keyed text of the 1681 print (A64092, CC0), its gaps read from the
# page images, the slips of its keying corrected (editions/tyrrell-patriarcha-1681/provenance/readings.json).
# Reads <work>/tcp/A64092.xml and the readings file. Writes <work>/data.json (sections, titles), <work>/plain.json (the plain text of
# each unit and note, with page breaks) and <work>/report.json. With --raw: the TCP text as keyed, gaps unfilled and no fixes, to
# <work>/plain_raw.json (with the gap places), which tyr_qc.py and tyr_read.py read. Units are cut and joined on the text as keyed,
# so that both runs give the same units.
# Why the TCP text and not the OLL XML (OLL title 2168): the OLL text is a transcription of the same print with 53 places marked
# "[Editor: illegible character]" or "word", a gap, and slips of its own; the TCP text is the fuller keying and the collection's rule
# (2026-12-29) takes a complete TCP text of the base as the base. The OLL text and the OCR of the archive.org scan of the EEBO film
# are the check witnesses (tyr_qc.py).
# Reading text: long s as s, line-end hyphens joined (char:EOLhyphen), char:V as V, <hi> as italics (in the preface, which the print
# sets in italic, <hi> marks the roman words and is reversed), spelling and punctuation as keyed. Each gap of the TCP text (322:
# 24 Greek, 298 illegible letters or words) takes its reading from readings.json; a slip of the keying is corrected there (fixes).
# The errata of the print are not applied: the text keeps the print, and the errata are a layer (tyr_errata.py).
# Kept: the frontispiece (the motto, caption and engraver of the portrait of Charles II), the title page, the preface (signed
# Philalethes), chapters I-IV, the errata and the addenda, with Tyrrell's side-notes (103) as notes of their unit (mark "marg.",
# or the print's * or †).
# Pages. The print numbers pp. 1-136, then 97-160 (chapter III ends on the first p. 136; chapter IV begins on the second p. 97),
# then 209-260, with pp. 158 and 159 numbered the wrong way round (159, 158); the front matter, the errata and the addenda are not
# numbered. The page numbers are those the TCP gives (the print's); unnumbered pages are named [Fr], [Tit], [Tit v], [Pref. 1]-
# [Pref. 6] and [Err. 1]-[Err. 5]. The k-th page break of the TCP text (k >= 1) is leaf k+1 of the archive.org scan of the EEBO film
# (bim_early-english-books-1641-1700_patriarcha-non-monarchia_tyrrell-sir-james_1681; leaves 0 and 1 are the same frontispiece);
# tyr_qc.py checks each leaf against its OCR.
# Units: Fr, Tit, Pref (the preface), C1-C4 (the chapters), Err (the errata), Add (the addenda), by paragraph; a paragraph under 300
# characters joins the next.
import collections, html, json, os, re, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

W = sys.argv[1]
ED = 'tyrrell-patriarcha-1681'
XML = os.path.join(W, 'tcp', 'A64092.xml')
NS = '{http://www.tei-c.org/ns/1.0}'
IA = 'bim_early-english-books-1641-1700_patriarcha-non-monarchia_tyrrell-sir-james_1681'
VOL = 'T81'
MIN = 300
GAPMARK = '\u25ca'   # a gap with no reading yet
report = collections.defaultdict(list)
RF = os.path.join(ROOT, 'editions', ED, 'provenance', 'readings.json')
# readings.json: {"gaps": {"g12": {"text", "by", "note"}}, "fixes": [{"unit", "old", "new", "why", "by"}]}. A gap reading may mark
# italics with <i> and </i>; without them it takes the italics of the gap's place. A fix: the old string occurs once in the text and
# notes of the whole edition (after the gaps are filled); the unit is checked; the new string may mark italics with <i> and </i>,
# else each new letter takes the italics of the old letter it stands for. Written by tyr_fix.py from the QC and the readings.
R = json.load(open(RF, encoding='utf-8')) if os.path.exists(RF) else {'gaps': {}, 'fixes': []}
# the errata and addenda of the print, placed by tools/transcription/tyr_errata.py (each by a stretch of text that stands once in its
# unit): marked in data.json as spans of the errata layer, after the corrections (a mark of the errata covers one of the corrections)
EF = os.path.join(ROOT, 'editions', ED, 'provenance', 'errata.json')
ERR = collections.defaultdict(list)
if os.path.exists(EF):
    for e in json.load(open(EF, encoding='utf-8')):
        if e.get('unit'):
            uid, _, part = e['unit'].partition(':'); ERR[(uid, part or 't')].append(e)
ERRSPAN = collections.defaultdict(dict)
RAW = '--raw' in sys.argv   # the TCP text as keyed: no gap readings, no fixes; writes plain_raw.json only (for tyr_qc.py)
if RAW: R = {'gaps': {}, 'fixes': []}
TITLES = {'Fr': 'Frontispiece', 'Tit': 'Title page', 'Pref': 'The Preface to the Reader',
          'C1': 'Observations upon a Treatise called Patriarcha, and several other Miscellanies, lately published under the name of '
                'Sir Robert Filmer Baronet. Chap. I.',
          'C2': 'Chap. II. Observations on the Directions for Obedience in doubtful times, and other places of his Patriarcha, and other '
                'Treatises.',
          'C3': 'Chap. III.', 'C4': 'Chap. IV.', 'Err': 'Errata', 'Add': 'Addenda'}
SINGLE = {'Fr', 'Tit'}
KIND = {'Fr': 'front', 'Tit': 'front'}
DIVKEY = {'frontispiece': 'Fr', 'title_page': 'Tit', 'preface': 'Pref', 'errata': 'Err', 'addenda': 'Add'}


class Para:
    def __init__(self, div, page):
        self.div = div; self.items = []; self.notes = []; self.start = page

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


# ---------- the TCP text ----------
paras = []; PB = []; GAPS = []
st = {'div': None, 'cur': None, 'note': None, 'page': None, 'head': 0}


def newpara():
    p = Para(st['div'], st['page']); paras.append(p); st['cur'] = p; return p


def sink():
    if st['note'] is not None: return st['note']['items']
    if st['head'] or st['div'] is None: return None
    if st['cur'] is None: newpara()
    return st['cur'].items


def put(txt, ital):
    if not txt: return
    txt = txt.replace('ſ', 's')
    txt = re.sub(r'\s+', ' ', txt)
    if st['note'] is None and (st['cur'] is None) and not txt.strip(): return
    s = sink()
    if s is None: return
    for ch in txt: s.append(('c', ch, ital))


def brk():
    if st['note'] is None and st['cur'] is not None and st['cur'].text().strip(): st['cur'].items.append(('br',))


def walk(el, ital):
    tag = el.tag.replace(NS, '')
    if tag == 'pb':
        k = len(PB); PB.append(el.get('n', '')); st['page'] = k
        if st['note'] is not None: report['page break inside a side-note'].append(k); return
        c = st['cur']
        if c is not None and c.text().strip(): c.items.append(('pb', k))
        elif c is not None: c.start = k
        return
    if tag == 'gap':
        g = 'g%d' % (len(GAPS) + 1)
        GAPS.append({'id': g, 'reason': el.get('reason'), 'extent': el.get('extent'), 'ital': ital})
        s = sink()
        if s is not None: s.append(('gap', g, ital))
        return
    if tag == 'g':
        ref = el.get('ref')
        if ref == 'char:EOLhyphen': pass
        elif ref == 'char:V': put('V', ital)
        else: raise AssertionError(ref)
        return
    if tag in ('figDesc', 'desc'): return
    if tag == 'div':
        t = el.get('type')
        if t in DIVKEY: st['div'] = DIVKEY[t]; st['cur'] = None
        elif t == 'chapter': st['div'] = 'C' + el.get('n'); st['cur'] = None
        elif t == 'text': st['div'] = None; st['cur'] = None
    it = ital
    if tag == 'hi': it = not ital
    if tag == 'head' and st['div'] in ('Pref', 'Err', 'Add', None) or tag == 'head' and st['div'] and st['div'].startswith('C'):
        st['head'] += 1
    if tag == 'note':
        n = {'items': [], 'mark': el.get('n')}
        if st['cur'] is None: newpara()
        st['cur'].notes.append(n); st['cur'].items.append(('note', len(st['cur'].notes) - 1)); st['note'] = n
    if tag in ('p', 'lg') and st['note'] is None and st['div'] not in ('Fr', 'Tit') or tag == 'q' and el.get('rend') != 'inline' and st['div'] != 'Fr':
        st['cur'] = None
    if tag in ('l', 'bibl', 'signed', 'trailer') and st['note'] is None:
        if st['cur'] is None and tag in ('signed', 'trailer'): st['cur'] = paras[-1]
        brk()
    if tag in ('q', 'head', 'byline', 'p') and st['div'] in ('Fr', 'Tit'):
        if st['cur'] is None: newpara()
        else: brk()
    if tag == 'p' and st['note'] is not None and ''.join(x[1] for x in st['note']['items'] if x[0] == 'c').strip():
        st['note']['items'].append(('c', ' ', it))
    # the preface is set in italic: there <hi> marks roman
    base = it
    if tag == 'p' and st['div'] == 'Pref' and st['note'] is None: base = not it
    put(el.text, base)
    for c in el:
        walk(c, base)
        put(c.tail, base)
    if tag == 'note': st['note'] = None
    if tag == 'head' and st['head']: st['head'] -= 1
    if tag in ('p', 'lg') and st['note'] is None and st['div'] not in ('Fr', 'Tit') or tag == 'q' and el.get('rend') != 'inline' and st['div'] != 'Fr':
        st['cur'] = None


root = ET.parse(XML).getroot()
walk(root.find(NS + 'text'), False)
assert len(PB) == 266 and len(GAPS) == 322, (len(PB), len(GAPS))
GAPI = {g['id']: g for g in GAPS}
FRONT = {0: '[Fr]', 1: '[Tit]', 2: '[Tit v]', 3: '[Pref. 1]', 4: '[Pref. 2]', 5: '[Pref. 3]', 6: '[Pref. 4]', 7: '[Pref. 5]',
         8: '[Pref. 6]'}


def printed(k):
    if PB[k]: return PB[k]
    if k in FRONT: return FRONT[k]
    return '[Err. %d]' % (k - 260)


def leaf_of(k): return 0 if k == 0 else k + 1



# ---------- long paragraphs ----------
# A paragraph longer than LONG characters is cut at the first sentence end after a page break (a full stop, colon or question
# mark after a word of three letters or more, then a capital), where both parts keep at least CUT characters (as Culverwell's).
LONG, CUT = 5000, 1500


def split(p):
    out = [p]
    while len(out[-1].text()) > LONG:
        q = out[-1]; its = q.items; total = len(q.text())
        pos = 0; best = None; seen_pb = False
        for i, x in enumerate(its):
            if x[0] == 'pb' and pos >= CUT: seen_pb = True
            if x[0] != 'c': continue
            pos += 1
            if seen_pb and x[1] in '.:?' and total - pos >= CUT:
                prev = ''.join(y[1] for y in its[max(0, i - 4):i] if y[0] == 'c')
                nxt = [y for y in its[i + 1:i + 4] if y[0] == 'c']
                if re.search(r'[a-z]{3}$', prev) and len(nxt) >= 2 and nxt[0][1] == ' ' and nxt[1][1].isupper():
                    best = i; break
        if best is None: break
        a = Para(q.div, q.start); b = Para(q.div, None)
        a.items = its[:best + 1]; rest = its[best + 1:]
        while rest and rest[0][0] == 'c' and rest[0][1] == ' ': rest = rest[1:]
        b.items = rest
        pbs = [x[1] for x in a.items if x[0] == 'pb']; b.start = pbs[-1] if pbs else q.start
        for part in (a, b):
            idx = [x[1] for x in part.items if x[0] == 'note']
            part.notes = [q.notes[k] for k in idx]
            ren = {k: j for j, k in enumerate(idx)}
            part.items = [('note', ren[x[1]]) if x[0] == 'note' else x for x in part.items]
        b.cut = True
        out[-1:] = [a, b]
    return out


paras = [x for p in paras for x in split(p)]
report['paragraphs cut'] = sum(1 for p in paras if getattr(p, 'cut', False))

# ---------- units ----------
bydiv = collections.OrderedDict()
for p in paras:
    if not p.text().strip() and not p.notes: continue
    bydiv.setdefault(p.div, []).append(p)
units = []
for div, ps in bydiv.items():
    if div in SINGLE: groups = [ps]
    else:
        groups = []; pend = []
        for p in ps:
            pend.append(p)
            if sum(len(q.text().strip()) for q in pend) >= MIN: groups.append(pend); pend = []
        if pend:
            if groups: groups[-1] += pend
            else: groups.append(pend)
    for n, g in enumerate(groups, 1):
        units.append({'id': div if div in SINGLE else '%s.%d' % (div, n), 'div': div, 'n': 0 if div in SINGLE else n, 'paras': g})
UID = {id(p): u['id'] for u in units for p in u['paras']}

# ---------- the gaps ----------
for p in paras:
    for seq in [p.items] + [n['items'] for n in p.notes]:
        out = []
        for x in seq:
            if x[0] != 'gap': out.append(x); continue
            r = R['gaps'].get(x[1])
            if r is None:
                report['gap without a reading'].append(x[1]); out.append(('gapid', x[1])); out.append(('c', GAPMARK, x[2])); continue
            t = r['text']
            if r.get('joinPrev') and out and out[-1][0] == 'c' and out[-1][1] == ' ': out.pop()
            out.append(('gapid', x[1])); out.append(('vs', x[1]))
            if '<i>' in t or '</i>' in t:
                it = False
                for tk in re.findall(r'</?i>|.', t, re.S):
                    if tk == '<i>': it = True
                    elif tk == '</i>': it = False
                    else: out.append(('c', tk, it))
            else:
                out += [('c', ch, x[2]) for ch in t]
            out.append(('ve', x[1]))
            if r.get('joinNext'): out.append(('join',))
            if r.get('dropNext'): out.append(('drop', r['dropNext']))   # letters the keyers read in place of the print's
        # a space the TCP file sets after a gap that the reading closes goes
        res = []; skip = False; drop = 0
        for x in out:
            if x[0] == 'drop': drop = x[1]; continue
            if drop and x[0] == 'c': drop -= 1; continue
            if x[0] == 'join': skip = True; continue
            if skip and x[0] == 'c' and x[1] == ' ': skip = False; continue
            if skip and x[0] == 'c': skip = False
            res.append(x)
        seq[:] = res


# ---------- slips of the keying ----------
def apply_fixes():
    def seqs():
        for p in paras:
            yield p, p.items
            for n in p.notes: yield p, n['items']
    done = []
    for fi, f in enumerate(R['fixes'], 1):
        old, new = f['old'], f['new']; hits = []
        for p, items in seqs():
            cs = [(i, x) for i, x in enumerate(items) if x[0] in ('c', 'br')]
            txt = ''.join(x[1] if x[0] == 'c' else '\n' for i, x in cs)
            a = txt.find(old)
            while a >= 0: hits.append((p, items, cs, a)); a = txt.find(old, a + 1)
        if len(hits) != 1: report['fix not found once'].append((f['unit'], old, len(hits))); continue
        p, items, cs, a = hits[0]
        span = cs[a:a + len(old)]; lo, hi = span[0][0], span[-1][0]
        if '<i>' in new or '</i>' in new:
            out = []; it = False
            for tk in re.findall(r'</?i>|.', new, re.S):
                if tk == '<i>': it = True
                elif tk == '</i>': it = False
                else: out.append(('br',) if tk == '\n' else ('c', tk, it))
        else:
            def itl(j):
                x = span[min(j, len(span) - 1)][1]
                return x[2] if x[0] == 'c' else False
            out = [('br',) if ch == '\n' else ('c', ch, itl(j)) for j, ch in enumerate(new)]
        keep = [x for x in items[lo:hi + 1] if x[0] not in ('c', 'br')]
        items[lo:hi + 1] = [('vs', 'f%d' % fi)] + out + [('ve', 'f%d' % fi)] + keep
        done.append((f['unit'], p))
    return done


FIXED = apply_fixes()
for unit, p in FIXED:
    if UID.get(id(p)) != unit: report['fix in another unit than its entry names'].append((unit, UID.get(id(p))))

# ---------- render ----------
ESC = {'&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#x27;', '"': '&quot;'}   # as the viewer escapes them


def build(items):
    out = []; run = None

    def flush():
        if run:
            h = ''.join(ESC.get(c, c) for c in run[1])
            out.append('<i>%s</i>' % h if run[0] else h)
    for x in items:
        if x[0] == 'c':
            if run and run[0] == x[2]: run[1].append(x[1])
            else: flush(); run = [x[2], [x[1]]]
        elif x[0] == 'gapid': flush(); run = None; out.append('\x00G%s\x00' % x[1][1:])
        elif x[0] in ('vs', 've'): flush(); run = None; out.append('\x01%s%s\x01' % ('S' if x[0] == 'vs' else 'E', x[1]))
        elif x[0] == 'note': flush(); run = None; out.append('\x00N%d\x00' % x[1])
        else:
            flush(); run = None
            if x[0] == 'pb': out.append('\x00PB%d\x00' % x[1])
            elif x[0] in ('br', 'para'): out.append('\x00P\x00')
    flush()
    return ''.join(out)


def url(leaf): return 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA, leaf)


def pg(k): return {'vol': VOL, 'scan': leaf_of(k) + 1, 'printed': printed(k), 'leaf': leaf_of(k), 'z': url(leaf_of(k))}


def tidy_italics(h):
    # a space or punctuation run between two italic runs stays as keyed; empty runs go
    h = h.replace('<i></i>', '')
    return h


# The final HTML: the correction marks become v73 spans, and the HTML is written as the viewer composes a unit from its plain
# text and marks (viewer/compose.js: runs of characters with the same marks, <i> inside the span; paragraph and page-break spans
# between runs), so that the viewer's rebuild matches data.json. A gap filled in a word marks the whole word (as the corrections
# layer does, tools/convert_tyrrell.py); a Greek gap marks the reading only.
TOKEN = re.compile(r'(<i>|</i>|<span class="para"></span>|<span class="pb"[^>]*>[^<]*</span>|\x01[SE][gf]\d+\x01|&[#\w]+;)')


def compose(h, uid=None, part=None):
    text = []; ital = []; brk = collections.defaultdict(str); var = {}; it = 0
    for tk in TOKEN.split(h):
        if not tk: continue
        if tk == '<i>': it = 1
        elif tk == '</i>': it = 0
        elif tk.startswith('<span'): brk[len(text)] += tk
        elif tk.startswith('\x01S'): var[tk[2:-1]] = [len(text), None]
        elif tk.startswith('\x01E'): var[tk[2:-1]][1] = len(text)
        else:
            for c in (html.unescape(tk) if tk.startswith('&') else tk): text.append(c); ital.append(it)
    t = ''.join(text); n = len(t); addv = [''] * n
    for vid, (a, b) in var.items():
        if vid.startswith('g') and GAPI[vid]['reason'] != 'foreign':
            while a > 0 and t[a - 1].isalpha(): a -= 1
            while b < n and t[b].isalpha(): b += 1
        for k in range(a, b): addv[k] = vid
    spans = []
    for e in [] if RAW else ERR.get((uid, part), []):
        c = e['ctx'].replace('\n', ''); at = e['ctxAt'] - e['ctx'][:e['ctxAt']].count('\n')
        if t.count(c) != 1: report['erratum not found in its unit'].append(e['key']); continue
        a = t.index(c) + at; b = a + len(e['oldText']); spans.append((a, b, e['key']))
    # the longer marks first, so that a mark inside another stays visible (tools/convert_tyrrell.py orders the layer's items so)
    for a, b, key in sorted(spans, key=lambda x: (-(x[1] - x[0]), x[0])):
        ERRSPAN[uid][key] = [part, a, b]
        for k in range(a, b): addv[k] = key
    out = []; i = 0
    while i < n:
        if i in brk: out.append(brk[i])
        j = i + 1
        while j < n and j not in brk and (addv[j], ital[j]) == (addv[i], ital[i]): j += 1
        x = ''.join(ESC.get(c, c) for c in t[i:j])
        if ital[i]: x = '<i>%s</i>' % x
        if addv[i]: x = '<span class="v73" data-v="%s">%s</span>' % (addv[i], x)
        out.append(x); i = j
    if n in brk: out.append(brk[n])
    return ''.join(out)


sections = []; plain = []
for u in units:
    items = []; notes = []
    for i, p in enumerate(u['paras']):
        if i:
            items.append(('para',))
            q = u['paras'][i - 1]; last = [x[1] for x in q.items if x[0] == 'pb']
            pe = last[-1] if last else q.start
            if p.start is not None and p.start != pe: items.append(('pb', p.start))
        base = len(notes)
        items += [('note', x[1] + base) if x[0] == 'note' else x for x in p.items]; notes += p.notes
    while items and items[-1][0] == 'c' and not items[-1][1].strip(): items.pop()
    while items and items[0][0] == 'c' and not items[0][1].strip(): items.pop(0)
    h = build(items)
    h = re.sub(r' *\x00P\x00 *', '\x00P\x00', h); h = re.sub(r'(\x00P\x00)+', '\x00P\x00', h)
    h = re.sub(r'  +', ' ', h)
    nrecs = []; nplain = []
    for n in notes:
        nh = build([x for x in n['items'] if x[0] in ('c', 'gapid', 'vs', 've')])
        nh = re.sub(r'\s+', ' ', nh).strip()
        nh = re.sub(r'^(<i>)\s+', r'\1', re.sub(r'\s+(</i>)$', r'\1', nh))
        nh = tidy_italics(nh)
        mark = n['mark'] or 'marg.'
        nrecs.append({'mark': mark, 'html': nh})
    h = tidy_italics(h)
    pages = [pg(u['paras'][0].start)]

    def pbsub(m):
        q = pg(int(m.group(1))); pages.append(q)
        return '<span class="pb" data-pg="%s:%d"> p. %s </span>' % (VOL, q['scan'], q['printed'])
    h = re.sub(r'\x00PB(\d+)\x00', pbsub, h)
    h = re.sub(r' +', ' ', h)
    h = re.sub(r'( ?)(<span class="pb"[^>]*>[^<]*</span>)( ?)', lambda m: (' ' if m.group(1) or m.group(3) else '') + m.group(2), h)
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*(<span class="para"></span>)', r'\2\1', h).strip()
    h = re.sub(r'^(<span class="para"></span>)+|(<span class="para"></span>)+$', '', h)
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; pages.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    seen = set(); pages[:] = [q for q in pages if not (q['leaf'] in seen or seen.add(q['leaf']))]

    # the plain text with page breaks and gap places (offsets as nle.Split will count them)
    def plainof(x):
        x = re.sub(r'<span class="pb" data-pg="[^"]*"> p. [^<]* </span>', lambda m: '\x00P%s\x00' % re.search(r':(\d+)"', m.group()).group(1), x)
        x = x.replace('<span class="para"></span>', '\n')   # a paragraph or line break: a newline in the plain text
        x = html.unescape(re.sub(r'<[^>]+>', '', x))
        pbs = []; gaps = []; out = ''; anchors = []; corr = {}
        for tk in re.split(r'(\x00[PGN]\d+\x00|\x01[SE][gf]\d+\x01)', x):
            if tk.startswith('\x01S'): corr[tk[2:-1]] = [len(out), None]
            elif tk.startswith('\x01E'): corr[tk[2:-1]][1] = len(out)
            elif tk.startswith('\x00P'): pbs.append([len(out), int(tk[2:-1])])
            elif tk.startswith('\x00G'): gaps.append(['g' + tk[2:-1], len(out)])
            elif tk.startswith('\x00N'): anchors.append(len(out))
            else: out += tk
        return out, pbs, gaps, anchors, corr
    t, pbs, gaps, anchors, corr = plainof(h); nps = [plainof(n['html']) for n in nrecs]
    allcorr = {k: ['t'] + v for k, v in corr.items()}
    for i, x in enumerate(nps): allcorr.update({k: ['n%d' % i] + v for k, v in x[4].items()})
    plain.append({'id': u['id'], 'text': t, 'pb': pbs, 'gaps': gaps, 'noteAt': anchors, 'first': pages[0]['scan'] - 1,
                  'notes': [x[0] for x in nps], 'noteGaps': [x[2] for x in nps], 'marks': [n['mark'] for n in nrecs], 'corr': allcorr})
    h = compose(re.sub(r'\x00[GN]\d+\x00', '', h).replace('</i><i>', ''), u['id'], 't')
    for ni, n in enumerate(nrecs): n['html'] = compose(re.sub(r'\x00G\d+\x00', '', n['html']).replace('</i><i>', ''), u['id'], 'n%d' % ni)
    plain[-1]['errata'] = ERRSPAN.get(u['id'], {})
    rec = {'id': u['id'], 'book': u['div'], 'chap': '0', 'para': str(u['n']), 'kind': KIND.get(u['div'], 'section'),
           'html': h, 'notes': nrecs, 'pages': pages, 'margin': '', 'citedBy': []}
    if u['div'] in SINGLE: rec['unnumbered'] = True
    sections.append(rec)

for div in bydiv: report['units per division'].append((div, sum(1 for s in sections if s['book'] == div)))
report['gaps'] = len(GAPS); report['gap readings'] = len(R['gaps']); report['fixes applied'] = len(FIXED); report['fixes listed'] = len(R['fixes'])
if not RAW:
    with open(os.path.join(W, 'data.json'), 'w', encoding='utf-8') as f:
        json.dump({'sections': sections, 'titles': TITLES, 'rows': []}, f, ensure_ascii=False, indent=1)
with open(os.path.join(W, 'plain_raw.json' if RAW else 'plain.json'), 'w', encoding='utf-8') as f:
    json.dump({'units': plain, 'gaps': GAPS, 'pages': [[k, printed(k), leaf_of(k)] for k in range(len(PB))]}, f, ensure_ascii=False, indent=1)
if not RAW:
    with open(os.path.join(W, 'report.json'), 'w', encoding='utf-8') as f: json.dump(report, f, ensure_ascii=False, indent=1)
print('units', len(sections), dict(collections.Counter(s['book'] for s in sections)), 'notes', sum(len(s['notes']) for s in sections),
      'pb', sum(s['html'].count('class="pb"') for s in sections), 'gaps', len(GAPS), 'readings', len(R['gaps']),
      'fixes', len(FIXED), '/', len(R['fixes']))
for k, v in report.items():
    if k == 'units per division': print(k, v); continue
    print(k, v if isinstance(v, int) else (len(v), v[:6]))
