# pei_dta.py [--write]: Pufendorf, Einleitung zu der Historie der vornehmsten Reiche und Staaten (Frankfurt am Main 1682), the
# Deutsches Textarchiv's double-keyed TEI text of the SLUB Dresden copy (Hist.univ.A.951-1; pufendorf_einleitung_1682.TEI-P5.xml
# from dta_kernkorpus_1600-1699_2026-02-10.zip, CC BY-SA 4.0) into the collection's page files, one per DTA image:
# work/pufendorf_einleitung/tr/PEI82/s<NNNN>.json (NNNN = DTA facs = scan of tools/transcription/pei_fetch.py), in the format and
# with the rules of tools/transcription/TRANSCRIBE_PROMPT_PEI82.md, so that a second reader checks them against the images with
# CHECK_PROMPT_PEI82.md.
#  - Zones: head (fw header), page (pb n), body, margin (notes, each on the body line where DTA anchors it, marker lines counted),
#    catch, sig; notes [] (the book has no footnotes).
#  - Body markers: <<TITULUS>> (title page), <<DEDICATIO>> (the publisher's dedication to Ernst Ludwig of Hessen), <<VORREDE>>,
#    <<UEBERSCHRIFT>> (the heading on p. 1), <<CAP n>> (chapters 1-12), <<§ n>> (the number of each §; the three numbers printed
#    out of sequence, scans 139, 638, 795, get the number of the sequence, noted in notes_scan), <<P>> (a further paragraph in a §
#    or in the front matter), <<REGISTER>>, <<ERRATA>>.
#  - Page numbers printed wrongly (DTA pb n="578[575]"): page as printed, the right number in notes_scan.
#  - Letters: long s as printed (ſ); the small e over a vowel (DTA "uͤ") and the diaeresis both as ä ö ü; r rotunda as r, except
#    in "ꝛc."; tildes (m̃, ñ, ẽ) kept; line-end hyphens as DTA has them ("-"). Antiqua among Fraktur: plain; italic: <i>…</i>
#    (per line); small capitals as capitals.
#  - DTA's editorial marks: <gap> one letter "[?]", more "[...]"; <supplied>x</supplied> "[x?]" (a letter DTA supplied).
# Without --write it only prints the counts and checks.
import os, sys, re, json, collections, unicodedata
import xml.etree.ElementTree as ET
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'pufendorf_einleitung')
SRC = os.path.join(W, 'dta', 'pufendorf_einleitung_1682.TEI-P5.xml')
OUT = os.path.join(W, 'tr', 'PEI82')
NS = '{http://www.tei-c.org/ns/1.0}'
WRITE = '--write' in sys.argv
UML = {'a': 'ä', 'o': 'ö', 'u': 'ü', 'A': 'Ä', 'O': 'Ö', 'U': 'Ü'}
def norm(s):
    s = re.sub('([aouAOU])\u0364', lambda m: UML[m.group(1)], s)
    s = re.sub('ꝛ(?!c\\.)', 'r', s)
    return unicodedata.normalize('NFC', s)
IT0, IT1 = '\x01', '\x02'
def line_text(pieces):
    s = ''.join((IT0 + t + IT1) if it else t for t, it in pieces)
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(IT1 + IT0, '', s); s = re.sub(IT0 + IT1, '', s)
    s = re.sub(IT0 + r'(\s+)', r'\1' + IT0, s); s = re.sub(r'(\s+)' + IT1, IT1 + r'\1', s)
    s = s.strip()
    s = re.sub(IT0 + IT1, '', s)
    return norm(s.replace(IT0, '<i>').replace(IT1, '</i>'))
pages = collections.OrderedDict(); cur = None; buf = []; pend = []; problems = []
section = ['blank']; capn = [0]
def newpage(scan, n):
    global cur
    cur = pages.setdefault(scan, {'vol': 'PEI82', 'scan': scan, 'kind': 'blank', 'page': n or '', 'head': '', 'lines': [],
                                  'margin': [], 'notes': [], 'catch': '', 'sig': '', 'notes_scan': [], 'secs': []})
def flush():
    global buf
    t = line_text(buf); buf = []
    if not t: return
    cur['lines'].append(t)
    if section[0] not in cur['secs']: cur['secs'].append(section[0])
    for m in pend: cur['margin'].append({'line': len(cur['lines']), 'text': m})
    pend.clear()
def marker(m):
    if buf and line_text(buf): problems.append((cur['scan'], 'marker %s inside a line: %s' % (m, line_text(buf)[:40])))
    cur['lines'].append(m)
def inline(el, it=False, sc=False):
    """An element's content as one string (fw, note lines): lb as newline."""
    out = []
    def rec(e, it, sc):
        tag = e.tag.replace(NS, '')
        r = e.get('rendition', '')
        if tag == 'lb': out.append(('\n', False))
        elif tag == 'gap':
            q = int(e.get('quantity') or 1); out.append(('[?]' * q if q <= 2 else '[...]', it))
        elif tag == 'supplied': out.append(('[' + ''.join(e.itertext()) + '?]', it))
        elif tag == 'space': out.append((' ', it))
        else:
            it2 = it or '#i' in r.split(); sc2 = sc or '#k' in r.split()
            if e.text: out.append((e.text.upper() if sc2 else e.text, it2))
            for c in e: rec(c, it2, sc2)
        if e.tail and e is not el: out.append((e.tail.upper() if sc else e.tail, it))
    rec(el, it, sc)
    lines, cur_l = [], []
    for t, i in out:
        if t == '\n': lines.append(line_text(cur_l)); cur_l = []
        else: cur_l.append((t, i))
    lines.append(line_text(cur_l))
    return '\n'.join(l for l in lines if l)
def walk(e, it=False, sc=False, div=None):
    tag = e.tag.replace(NS, '')
    r = e.get('rendition', '').split()
    it2 = it or '#i' in r; sc2 = sc or '#k' in r
    def txt(s, i=it2, k=sc2):
        if s: buf.append((s.upper() if k else s, i))
    if tag == 'pb':
        if buf and line_text(buf): flush()
        buf.clear()
        if pend and cur is not None:
            for m in pend: cur['margin'].append({'line': max(1, len(cur['lines'])), 'text': m})
            problems.append((cur['scan'], 'side note after the last line')); pend.clear()
        newpage(int(e.get('facs')[2:]), e.get('n'))
    elif tag == 'lb': flush()
    elif tag == 'fw':
        v = inline(e).replace('\n', ' ')
        k = e.get('type')
        if k == 'header': cur['head'] = v
        elif k in ('catch', 'sig'): cur[k] = (cur[k] + ' ' + v).strip()
    elif tag == 'note': pend.append(inline(e))
    elif tag == 'gap':
        q = int(e.get('quantity') or 1); txt('[?]' * q if q <= 2 else '[...]')
    elif tag == 'supplied': txt('[' + ''.join(e.itertext()) + '?]')
    elif tag == 'space': txt(' ')
    elif tag == 'figure': cur['notes_scan'].append('figure (printer\'s device or ornament)')
    elif tag == 'milestone': pass
    else:
        mk = None
        if tag == 'titlePage': section[0] = 'title'; mk = '<<TITULUS>>'
        elif tag == 'div':
            t, n = e.get('type'), e.get('n')
            if t == 'dedication': section[0] = 'dedication'; mk = '<<DEDICATIO>>'
            elif t == 'index': section[0] = 'index'; mk = '<<REGISTER>>'
            elif t == 'corrigenda': section[0] = 'errata'; mk = '<<ERRATA>>'
            elif section[0] == 'dedication' and n == '1': section[0] = 'preface'; mk = '<<VORREDE>>'
            elif section[0] in ('preface', 'title', 'dedication') or (section[0] == 'blank' and n == '1'):
                section[0] = 'text'; mk = '<<UEBERSCHRIFT>>'
            elif section[0] == 'text' and n == '2': capn[0] += 1; mk = '<<CAP %d>>' % capn[0]
            elif section[0] == 'text' and n == '3':
                h = e.find(NS + 'head'); ht = ''.join(h.itertext()) if h is not None else ''
                m = re.search(r'§\.?\s*(\d+)', ht)
                mk = '<<§ %s>>' % (m.group(1) if m else '?')
                if not m: problems.append((cur['scan'], 'no number in § head: %r' % ht))
            div = {'p': 0}
        elif tag == 'p' and div is not None:
            div['p'] += 1
            if div['p'] > 1 and section[0] in ('text', 'preface', 'dedication'): mk = '<<P>>'
        if mk: marker(mk)
        txt(e.text)
        for c in e:
            walk(c, it2, sc2, div)
            txt(c.tail)
        return
root = ET.parse(SRC).getroot()
walk(root.find(NS + 'text'))
if buf: flush()
for s, p in pages.items():
    p['kind'] = (p['secs'] or ['blank'])[0]
    L = p['lines']
    for i in range(len(L) - 1):  # a § that DTA keyed inside a paragraph (no div): its <<P>> becomes the § marker
        m = re.match(r'§\.\s*(\d+)\.', L[i + 1])
        if L[i] == '<<P>>' and m: L[i] = '<<§ %s>>' % m.group(1); p['notes_scan'].append('§ %s keyed inside a paragraph by DTA' % m.group(1))
    for i, l in enumerate(L):
        if re.match(r'§\.\s*\d+\.', l) and (i == 0 or not L[i - 1].startswith('<<§')): problems.append((s, 'line opens with a § and has no marker: ' + l[:30]))
    m = re.fullmatch(r'(\d+)\[(\d+)\]', p['page'])
    if m: p['page'] = m.group(1); p['notes_scan'].append('page number printed %s for %s (DTA)' % m.groups())
    p['body'] = '\n'.join(p['lines'])
    p['notes_scan'] = '; '.join(p['notes_scan'])
# checks
P = list(pages.values())
print(len(P), 'pages; kinds', dict(collections.Counter(p['kind'] for p in P)))
print('scans', P[0]['scan'], '-', P[-1]['scan'], '; missing', sorted(set(range(1, 945)) - set(pages)))
off = collections.Counter(p['scan'] - int(p['page']) for p in P if p['page'].isdigit())
print('scan - page:', dict(off))
marks = [(m, p['scan']) for p in P for m in re.findall(r'<<([A-Z]+|CAP \d+)>>', p['body'])]
print('markers:', marks)
# § markers: a number printed out of sequence (the next § continues the sequence) takes the number the sequence requires,
# as TRANSCRIBE_PROMPT_PEI82.md asks; the printed number stays in the text and the page notes it.
seq = []  # (chapter, n, scan, index of the marker line)
capc = 0
for p in P:
    L = p['body'].split('\n')
    for i, l in enumerate(L):
        m = re.fullmatch(r'<<(?:CAP (\d+)|§ (\d+))>>', l)
        if m and m.group(1): capc = int(m.group(1))
        elif m: seq.append([capc, int(m.group(2)), p['scan'], i])
renum = []
for k, x in enumerate(seq):
    prev = seq[k - 1] if k and seq[k - 1][0] == x[0] else None
    nxt = seq[k + 1] if k + 1 < len(seq) and seq[k + 1][0] == x[0] else None
    want = prev[1] + 1 if prev else 1
    if x[1] != want and (nxt is None or nxt[1] == want + 1):
        pg = pages[x[2]]; L = pg['body'].split('\n'); L[x[3]] = '<<§ %d>>' % want; pg['body'] = '\n'.join(L)
        pg['notes_scan'] = '; '.join(y for y in (pg['notes_scan'], '§. %d. printed for § %d' % (x[1], want)) if y)
        renum.append((x[2], x[1], want)); x[1] = want
print('§ numbers printed out of sequence (scan, printed, marker):', renum)
secs = [(x[1], x[2]) for x in seq]
br = [(a, b) for a, b in zip(seq, seq[1:]) if a[0] == b[0] and b[1] != a[1] + 1]
starts = [b for a, b in zip(secs, secs[1:]) if b[0] == 1]
print('§ markers', len(secs), '; series restarting at 1 on scans', [s for n, s in starts], '; breaks left', br)
cw = []
for a, b in zip(P, P[1:]):
    c = re.sub(r'<[^>]+>|\[[^\]]*\?\]', '', a['catch']).strip()
    if not c: continue
    nb = re.sub(r'<<[^>]+>>|<[^>]+>|[\W_]', '', b['body']).lower()
    cc = re.sub(r'[\W_]', '', c).lower()
    if nb and not nb.startswith(cc): cw.append((a['scan'], c, re.sub(r'<<[^>]+>>\n', '', b['body'])[:25]))
print('catchwords that differ from the next first word:', len(cw), cw[:20])
print('margin notes', sum(len(p['margin']) for p in P), '; DTA gaps/supplied:',
      [(p['scan'], re.findall(r'\[[^\]]*\]', p['body'] + ' ' + ' '.join(m['text'] for m in p['margin']) + ' ' + p['catch'])) for p in P
       if re.search(r'\[[^\]]*\]', p['body'] + ' '.join(m['text'] for m in p['margin']) + p['catch'])])
left = collections.Counter(ch for p in P for ch in p['body'] if unicodedata.combining(ch) or ch in 'ꝛꝟď')
print('combining and special letters left:', dict(left))
print('problems:', problems[:30])
if WRITE:
    os.makedirs(OUT, exist_ok=True)
    for p in P:
        o = {k: p[k] for k in ('vol', 'scan', 'kind', 'page', 'head', 'body', 'margin', 'notes', 'catch', 'sig', 'notes_scan')}
        o['source'] = 'DTA pufendorf_einleitung_1682 (double-keyed), facs %04d; pei_dta.py' % p['scan']
        json.dump(o, open(os.path.join(OUT, 's%04d.json' % p['scan']), 'w'), ensure_ascii=False, indent=0)
    print('written', len(P), 'files to', OUT)
