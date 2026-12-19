# Culverwell, An Elegant and Learned Discourse of the Light of Nature (London 1652): the working-edition data for the converter,
# from the EEBO-TCP keyed text (texts/culverwell-light-of-nature-1652/A35416.xml), the readings of its gaps (gaps.json, from
# culverwell_gaps.py and culverwell_zoom.py) and the placed errata (errata.json, TRANSCRIBE_PROMPT_CULVERWELL_ERRATA.md).
# Usage: python tools/transcription/culverwell_data.py <gaps.json> <errata.json> <out data.json>
#
# The selection: the title page, Dillingham's dedication to Anthony Tuckney and the Fellows of Emmanuel, his "To the Reader",
# Richard Culverwell's "Courteous Reader", the text of the Discourse (Proverbs 20.27) and its chapters I-XVIII. The contents and
# the errata pages are left out; the errata of the Discourse are applied.
# Reading text: long s as s, line-end hyphens joined, <hi> as italics, the TCP's uncertain punctuation mark (char:punc) as a full
# stop before a capital, else a comma (no mark where the print runs two words together); spelling and punctuation as keyed.
# A gap of the TCP text takes its reading from the scans. Each reading and each erratum is an item of the corrections layer.
# Units: one per paragraph of the print; a paragraph longer than LONG characters is cut at the first sentence end after a page
# break, where both parts keep at least MIN characters.
import collections, html, json, os, re, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

GAPS, ERRATA, OUT = sys.argv[1:4]
XML = os.path.join(ROOT, 'texts', 'culverwell-light-of-nature-1652', 'A35416.xml')
NS = '{http://www.tei-c.org/ns/1.0}'
VOL = 'LN52'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
LONG, MIN, SHORT = 5000, 1500, 200
LINK = 'https://archive.org/details/bim_early-english-books-1641-1700_an-elegant-and-learned-d_culverwell-nathaniel_1652/page/n{leaf}/mode/1up'
INBLOCK = {'p', 'l', 'salute', 'signed', 'dateline', 'bibl', 'head', 'item', 'q'}
ROMAN = ['', 'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii', 'xiii', 'xiv', 'xv', 'xvi', 'xvii', 'xviii']
G = json.load(open(GAPS))
problems = []

# ---------- the TCP text as a token stream ----------
# ('t', text, italic) | ('pb', k, printed) | ('hy',) | ('gap', n, foreign, italic) | ('punc', italic) | ('open', tag, attrib) | ('close', tag)
toks = []; npb = [0]; ngap = [0]; ntreat = [0]


class Stop(Exception): pass


def walk(el, ital):
    tag = el.tag.replace(NS, '')
    if el.text: el.text = el.text.replace('ſ', 's')
    if el.tail: el.tail = el.tail.replace('ſ', 's')
    if tag == 'pb':
        n = el.get('n', ''); toks.append(('pb', npb[0], n)); npb[0] += 1; return
    if tag == 'gap':
        ngap[0] += 1; toks.append(('gap', ngap[0], 'foreign' in el.get('reason', ''), ital)); return
    if tag == 'g':
        ref = el.get('ref')
        if ref in ('char:EOLhyphen', 'char:EOLunhyphen'): toks.append(('hy',))
        elif ref == 'char:punc': toks.append(('punc', ital))
        elif ref == 'char:V': toks.append(('t', 'V', ital))
        elif ref == 'char:cmbAbbrStroke': toks.append(('t', '\u0304', ital))
        else: raise AssertionError(ref)
        return
    if tag == 'lb': toks.append(('t', ' ', ital)); return
    if tag == 'div' and el.get('type') == 'treatise':
        ntreat[0] += 1
        if ntreat[0] == 2: raise Stop
    it = ital or tag == 'hi'
    toks.append(('open', tag, dict(el.attrib)))
    if el.text: toks.append(('t', el.text, it))
    for c in el:
        walk(c, it)
        if c.tail: toks.append(('t', c.tail, it))
    toks.append(('close', tag))


root = ET.parse(XML).getroot()
try: walk(root.find(NS + 'text'), False)
except Stop: pass
GT = {'G%d' % t[1]: 'foreign' if t[2] else 'illegible' for t in toks if t[0] == 'gap'}

# ---------- blocks: units and titles ----------
# A block is a list of tokens; a unit holds blocks (paragraph starts between them).
units = []; titles = {}; cur = None; page = [0, '']; stack = []; divs = []; capture = None
SKIP = {'table_of_contents', 'errata'}
KEYS = {'title_page': 'Tit', 'dedication': 'Ded'}
nreader = 0


def new_unit(key, kind):
    global cur
    cur = {'key': key, 'kind': kind, 'blocks': [], 'page': tuple(page)}
    units.append(cur)


def div_key():
    for d in reversed(divs):
        if d: return d
    return None


for tk in toks:
    if tk[0] == 'open':
        tag, a = tk[1], tk[2]
        if tag == 'div':
            t = a.get('type')
            if t in SKIP: divs.append('-')
            elif t == 'chapter': divs.append('CH' + a['n'])
            elif t == 'treatise': divs.append('Text')
            elif t == 'to_the_reader':
                nreader += 1; divs.append('Rdr' if nreader == 1 else 'CR')
            else: divs.append(KEYS[t])
            cur = None; stack.append(tag); continue
        stack.append(tag)
        k = div_key()
        if k == '-' or k is None: continue
        if tag == 'head':
            capture = []; continue
        if capture is not None: continue
        if tag in ('p', 'opener', 'closer', 'epigraph', 'lg') and 'p' not in stack[:-1] and 'closer' not in stack[:-1] \
                and 'opener' not in stack[:-1] and 'epigraph' not in stack[:-1] and 'lg' not in stack[:-1]:
            if k in ('Tit', 'Text'):
                if cur is None or cur['key'] != k: new_unit(k, 'title' if k == 'Tit' else 'front')
                cur['blocks'].append([])
            elif tag in ('closer', 'lg') and cur is not None and cur['key'] == k or (tag == 'p' and cur is not None and cur['key'] == k and cur.get('opener')):
                cur['blocks'].append([]); cur['opener'] = False
            else:
                new_unit(k, 'section'); cur['blocks'].append([])
                if tag == 'opener': cur['opener'] = True
        elif tag in ('salute', 'signed', 'dateline', 'l', 'bibl', 'p', 'date') and cur is not None and cur['blocks'] and cur['blocks'][-1]:
            if not (tag == 'date' and 'dateline' in stack[:-1]): cur['blocks'].append([])
        continue
    if tk[0] == 'close':
        tag = stack.pop()
        if tag == 'div': divs.pop(); cur = None; continue
        if tag == 'head' and capture is not None:
            k = div_key(); h = capture; capture = None
            titles.setdefault(k, []).append(h)
        continue
    if tk[0] == 'pb':
        k, n = tk[1], tk[2]
        page[:] = [k, n]
        # a break inside a block stays in the text; one between blocks only moves the page (merge() puts it back where needed)
        if cur is not None and any(b for b in cur['blocks']) and set(stack) & INBLOCK:
            cur['blocks'][-1].append(tk)
        continue
    k = div_key()
    if k == '-' or k is None: continue
    if capture is not None: capture.append(tk); continue
    if cur is None:
        if tk[0] == 't' and not tk[1].strip(): continue
        raise AssertionError(('text outside a unit', k, tk))
    if not cur['blocks']: cur['blocks'].append([])
    cur['blocks'][-1].append(tk)


def printed(k, n): return n if n else '[%s]' % ROMAN[k]


def end_page(u):
    pg = u['page']
    for b in u['blocks']:
        for tk in b:
            if tk[0] == 'pb': pg = (tk[1], tk[2])
    return pg


def plain_len(u):
    t = plain_map(render(u['blocks']))[0]
    return len(t), t


def merge(units):
    """A paragraph shorter than SHORT characters joins the unit before it in its division; it joins the next one where it ends
    with a colon or opens its division."""
    out = []; hold = None
    def join(a, b):   # b's blocks after a's, with the page break between them
        bb = [list(x) for x in b['blocks']]
        if tuple(b['page']) != tuple(end_page(a)): bb[0].insert(0, ('pb',) + tuple(b['page']))
        a['blocks'] += bb
    for u in units:
        if hold is not None and (u['kind'] != 'section' or u['key'] != hold['key']): out.append(hold); hold = None
        if u['kind'] != 'section': out.append(u); continue
        if hold is not None: join(hold, u); u = hold; hold = None
        n, t = plain_len(u)
        if n < SHORT:
            prev = out[-1] if out and out[-1]['kind'] == 'section' and out[-1]['key'] == u['key'] else None
            if t.rstrip().endswith(':') or prev is None: hold = u; continue
            join(prev, u); continue
        out.append(u)
    if hold is not None: out.append(hold)
    return out


# ---------- tokens to HTML ----------
def esc(s): return html.escape(s)


def gap_html(n, foreign, ital):
    g = G.get('G%d' % n)
    r = (g or {}).get('reading', '').strip()
    if not r:   # a blot where the keyers saw a letter, and the scan shows none: nothing is inserted
        problems.append('G%d no reading: nothing inserted' % n); return ''
    sp = '<span class="v73" data-v="G%d">%s</span>' % (n, esc(r))
    return ('</i>%s<i>' % sp) if (foreign and ital) else sp


def render(blocks):
    """HTML of a unit: <i>, page breaks, paragraph starts, gap readings as v73 spans."""
    out = []; ital = False; held = []; hy = False
    for bi, b in enumerate(blocks):
        if bi and out: out.append('\x01')
        for tk in b:
            kind = tk[0]
            if kind in ('t', 'punc', 'gap'):
                it = tk[-1]
                if it != ital: out.append('<i>' if it else '</i>'); ital = it
            if kind == 't':
                s = tk[1]
                if hy:
                    s2 = s.lstrip()
                    if not s2: continue
                    s = s2; hy = False
                    m = re.match(r'[\w\u0304\'’]+', s)
                    w = m.group(0) if m else ''
                    out.append(esc(w)); s = s[len(w):]
                    for h in held: out.append(' \x00%s\x00 ' % h)
                    held = []
                out.append(esc(s))
            elif kind == 'punc': out.append('\x03')
            elif kind == 'gap':
                if hy:
                    hy = False
                    for h in held: out.append(' \x00%s\x00 ' % h)
                    held = []
                out.append(gap_html(tk[1], tk[2], tk[3]))
            elif kind == 'hy': hy = True
            elif kind == 'pb':
                code = '%d|%s' % (tk[1], tk[2])
                if hy: held.append(code)
                else: out.append(' \x00%s\x00 ' % code)
    if ital: out.append('</i>')
    for h in held: out.append(' \x00%s\x00 ' % h)
    h = ''.join(out)
    h = re.sub(r'[ \t\n\r]+', ' ', h)
    h = re.sub(r'<i>(\s*)</i>', r'\1', h)
    h = re.sub(r'\s*(</i>)', r'\1 ', h) if False else h
    # the uncertain punctuation mark: a full stop before a capital, else a comma; nothing where two words run together
    def punc(m):
        after = h[m.end():m.end() + 12]
        a = re.sub(r'^(</?i>|\s)+', '', after)
        if not re.match(r'(</?i>)*\s', after) and a[:1].isalpha(): return ' '
        return '.' if a[:1].isupper() or not a.strip() else ','
    h = re.sub('\x03', lambda m: punc(m), h)
    h = h.strip()
    # page breaks: the HTML of the template, with one space before
    def pb(m):
        k, n = m.group(1).split('|'); k = int(k)
        return ' ' + PB % (VOL, k, printed(k, n))
    h = re.sub(r'\s*\x00([^\x00]+)\x00\s*', lambda m: pb(m) + ' ', h)
    h = re.sub(r'\s*\x01\s*', '\x01', h).strip(' \x01')
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>) \x01', '\x01' + r'\1 ', h)
    h = h.replace('\x01', '<span class="para"></span>')
    h = re.sub(r' (</i>)', r'\1 ', h); h = re.sub(r'(<i>) ', r' \1', h); h = re.sub(r'  +', ' ', h)
    h = re.sub(r'<i></i>', '', h)
    h = re.sub(r'([.,;:])(</span>)(</i>|<i>)?\1', r'\2\3\1', h)   # a reading that took in the stop after the gap
    return h.strip()


def plain_map(h):
    """The text of an HTML string without tags and page-break labels, and the HTML index of each character."""
    out, idx, i = [], [], 0
    while i < len(h):
        if h.startswith('<span class="pb"', i): i = h.index('</span>', i) + 7; continue
        if h[i] == '<': i = h.index('>', i) + 1; continue
        if h[i] == '&':
            j = h.index(';', i); out.append(html.unescape(h[i:j + 1])); idx.append(i); i = j + 1; continue
        out.append(h[i]); idx.append(i); i += 1
    return ''.join(out), idx


# ---------- errata ----------
ER = json.load(open(ERRATA))['errata']
def nplain(s):   # the agent's notation (render() of culverwell_gaps.py) as reading text: * out, long s as s; gaps by their reading
    s = s.replace('*', '').replace('ſ', 's')
    return re.sub(r'⟦G(\d+)[^⟧]*⟧', lambda m: '\x02%s\x02' % m.group(1), s)


def word_bounds(t, a, b):
    while a > 0 and (t[a - 1].isalnum() or t[a - 1] in "'’\u0304"): a -= 1
    while b < len(t) and (t[b].isalnum() or t[b] in "'’\u0304"): b += 1
    return a, b


def to_rx(s):   # a plain string as a regex: line-end hyphens optional, spaces flexible, gaps by their reading
    out = []
    for part in re.split(r'(\x02\d+\x02)', s):
        if part.startswith('\x02'):
            r = G.get('G' + part.strip('\x02'), {}).get('reading', '…'); out.append(re.escape(r.strip())); continue
        for ch in part:
            out.append(r'\s+' if ch == ' ' else '-?' if ch == '-' else re.escape(ch) + '-?')
    return ''.join(out)


TITLE_ERRATA = []; applied = []; corr = []


def apply_errata(sec_list):
    for e in ER:
        if not e['old'] or e['old'] == e['new']: continue
        o, n = nplain(e['old']), nplain(e['new'])
        p = 0
        while p < min(len(o), len(n)) and o[p] == n[p]: p += 1
        q = 0
        while q < min(len(o), len(n)) - p and o[-1 - q] == n[-1 - q]: q += 1
        rx = re.compile('(%s)(%s)(%s)' % (to_rx(o[:p]), to_rx(o[p:len(o) - q]), to_rx(o[len(o) - q:])))
        hits = []
        for s in sec_list:
            t, idx = plain_map(s['html'])
            for m in rx.finditer(t): hits.append((s, t, idx, m))
        if not hits:
            TITLE_ERRATA.append(e); continue
        assert len(hits) == 1, (e['n'], len(hits))
        s, t, idx, m = hits[0]
        a, b = m.start(2), m.end(2)
        a, b = word_bounds(t, a, b)
        newmid = n[p:len(n) - q].replace('-', '-') if True else ''
        # the corrected words: the old words with the changed stretch replaced
        new_words = t[a:m.start(2)] + re.sub(r'\x02\d+\x02', '', newmid) + t[m.end(2):b]
        if n[p:len(n) - q].find('-') >= 0 and '-' not in o[p:len(o) - q]: pass
        new_words = new_words.replace('-', '-')
        hs = idx[a]; he = idx[b - 1] + 1
        frag = s['html'][hs:he]
        while frag.count('<span class="v73"') > frag.count('</span>'):   # a gap reading the erratum takes in: its whole span
            assert s['html'].startswith('</span>', he); he += 7; frag = s['html'][hs:he]
        gone = re.findall(r'data-v="(G\d+)"', frag)
        bare = re.sub(r'<span class="v73" data-v="G\d+">|</span>', '', frag)
        assert '<' not in bare, (e['n'], frag)
        old_words = html.unescape(bare)
        if not new_words.strip():
            problems.append('erratum %d deletes whole words: not marked' % e['n'])
        lead = re.match(r'\s*', new_words).group(0); trail = new_words[len(new_words.rstrip()):]
        vid = 'E%d' % e['n']
        s['html'] = s['html'][:hs] + lead + '<span class="v73" data-v="%s">%s</span>' % (vid, esc(new_words.strip())) + trail + s['html'][he:]
        corr.append({'id': vid, 'unit': None, 'type': 'erratum', 'erratum': e['erratum'], 'old': old_words, 'gaps': gone, 'sure': e['sure'], 'note': e.get('note', '')})
        applied.append(e['n'])
        # an erratum on the last word of a gap reading (E18 in G512): the reading's span closes before it, as the viewer has it
        s['html'] = re.sub(r'(<span class="v73" data-v="G\d+">[^<]*)(<span class="v73" data-v="E\d+">[^<]*</span>)</span>', r'\1</span>\2', s['html'])
        assert not re.search(r'<span class="v73"[^>]*>[^<]*<span class="v73"', s['html']), (e['n'], 'nested spans')


# ---------- sections ----------
def pages_of(h, first):
    pg = [first]
    for m in re.finditer(r'data-pg="%s:(\d+)"> p\. ([^<]*?) </span>' % VOL, h): pg.append((int(m.group(1)), m.group(2)))
    return pg


def cut_long(h):
    """Cut points (HTML offsets) in a long paragraph: the first sentence end after each page break."""
    t, idx = plain_map(h)
    if len(t) <= LONG: return []
    cuts = []; last = 0
    for m in re.finditer(r'<span class="pb"', h):
        pos = m.start()
        # the plain offset of the page break
        po = next((j for j, x in enumerate(idx) if x >= pos), len(t))
        for sm in re.finditer(r'[.?!][\'’)]*( )(?=["‘“(]?[A-Z])', t[po:]):
            c = po + sm.start(1)
            if c - last < MIN or len(t) - c < MIN: break
            hc = idx[c]
            pre = h[:hc]
            if pre.count('<i>') != pre.count('</i>') or pre.count('<span class="v73"') != pre.count('</span>') - pre.count('<span class="pb"') - pre.count('<span class="para">'):
                continue
            cuts.append(hc); last = c; break
    return cuts


units = merge(units)
secs = []
for u in units:
    if not any(u['blocks']): continue
    h = render(u['blocks'])
    secs.append({'key': u['key'], 'kind': u['kind'], 'html': h, 'first': (u['page'][0], printed(*u['page']))})

apply_errata(secs)

out = []; count = collections.Counter()
for s in secs:
    k = s['key']; div = k.replace('CH', '') if k.startswith('CH') else k
    if k.startswith('CH'):
        n = int(k[2:]); div = ROMAN[n].upper()
    h = s['html']
    parts = [h]
    if s['kind'] == 'section':
        cuts = cut_long(h)
        if cuts:
            bounds = [0] + cuts + [len(h)]
            parts = [h[bounds[i]:bounds[i + 1]].strip() for i in range(len(bounds) - 1)]
    first = s['first']
    for ph in parts:
        if s['kind'] in ('title', 'front') and div in ('Tit', 'Text'): uid, n = div, '0'
        else:
            count[div] += 1; uid, n = '%s.%d' % (div, count[div]), str(count[div])
        pg = pages_of(ph, first)
        if ph.startswith('<span class="pb"'):
            pg = pg[1:]; ph = re.sub(r'^<span class="pb"[^>]*>[^<]*</span>\s*', '', ph)
        out.append({'id': uid, 'book': div, 'chap': '0', 'para': n, 'kind': s['kind'] if s['kind'] != 'section' else 'section',
                    'html': ph, 'pages': [{'vol': VOL, 'scan': p[0], 'printed': p[1], 'leaf': p[0] - 1, 'z': LINK.format(leaf=p[0] - 1)} for p in pg],
                    'notes': [], 'margin': '', 'citedBy': []})
        first = pg[-1]
    for c in corr:
        pass
def canon(h):
    """The viewer's order of marks: a correction span outside the italics, the italics inside it; page breaks and paragraph starts outside the italics."""
    out = []; ital = False; i = 0
    for m in re.finditer(r'<i>|</i>|<span class="v73" data-v="[^"]+">[^<]*</span>|<span class="(?:pb|para)"[^>]*>[^<]*</span>', h):
        out.append(h[i:m.start()]); t = m.group(0); i = m.end()
        if t == '<i>': ital = True; out.append(t)
        elif t == '</i>': ital = False; out.append(t)
        elif 'v73' not in t: out.append('</i>%s<i>' % t if ital else t)
        elif ital:
            o, body = re.match(r'(<span[^>]*>)([^<]*)</span>', t).groups()
            out.append('</i>%s<i>%s</i></span><i>' % (o, body) if body.strip() else t)
        else: out.append(t)
    out.append(h[i:])
    return re.sub(r'<i></i>', '', ''.join(out))


for x in out: x['html'] = canon(x['html'])
# the corrections: the unit each span ended in
where = {}
for x in out:
    for m in re.finditer(r'data-v="([GE]\d+)"', x['html']): where[m.group(1)] = x['id']

# ---------- titles ----------
def title_text(toklist):
    h = render([toklist]); t = re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', h)
    t = re.sub(r'<span class="v73" data-v="(G\d+)">([^<]*)</span>', r'\2', t)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).strip()


T = {}
for k, hs in titles.items():
    div = ROMAN[int(k[2:])].upper() if k.startswith('CH') else k
    T[div] = ' '.join(title_text(x) for x in hs)
for e in TITLE_ERRATA:
    o, n = re.sub(r'\s+', ' ', nplain(e['old'])), re.sub(r'\s+', ' ', nplain(e['new']))
    hit = [k for k, v in T.items() if o in v]
    if len(hit) == 1:
        T[hit[0]] = T[hit[0]].replace(o, n); applied.append(e['n'])
        corr.append({'id': 'E%d' % e['n'], 'unit': None, 'title': hit[0], 'type': 'erratum', 'erratum': e['erratum'], 'old': o, 'new': n, 'sure': e['sure'], 'note': e.get('note', '')})
    else: problems.append('erratum %d not placed: %s' % (e['n'], e.get('note', '')[:120]))

vars_ = []
for c in corr:
    if c.get('title'): continue
    c['unit'] = where[c['id']]; vars_.append(c)
gaps_used = sorted({m.group(1) for x in out for m in re.finditer(r'data-v="(G\d+)"', x['html'])}, key=lambda g: int(g[1:]))
for g in gaps_used:
    r = G.get(g, {})
    vars_.append({'id': g, 'unit': where[g], 'type': 'read from the scan', 'lang': r.get('lang', ''), 'reading': r.get('reading', ''),
                  'sure': r.get('sure', False), 'second': r.get('second', False), 'note': r.get('note', ''), 'tcp': GT[g]})
order = {x['id']: i for i, x in enumerate(out)}
vars_.sort(key=lambda v: (order[v['unit']], v['id']))
ids = [x['id'] for x in out]; dup = sorted({i for i in ids if ids.count(i) > 1})
json.dump({'sections': out, 'rows': [], 'titles': T, 'vars': vars_, 'titleErrata': [c for c in corr if c.get('title')], 'problems': problems},
          open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(out), 'units', dict(collections.Counter(x['book'] for x in out)), 'duplicates', dup)
print('gaps', ngap[0], 'used', len(gaps_used), 'errata applied', sorted(applied), 'pb', npb[0])
L = sorted(len(plain_map(x['html'])[0]) for x in out); print('length min/median/max', L[0], L[len(L) // 2], L[-1])
print('titles', T)
problems = sorted(set(problems)); print('problems:', len(problems)); [print(' ', m) for m in problems]
