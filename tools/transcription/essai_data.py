# essai_data.py <texts/vattel-loisir-1747/LOI47.json> <out data.json> [texts/vattel-amusemens-1765/AMU65.json]: Vattel's early
# essays from the page transcriptions to a working-edition data.json, piece by piece:
#  - the Essai sur le fondement du droit naturel (Le loisir philosophique, 1747; LOI47 scans 19-86): one section per numbered
#    paragraph (E.1 ... E.41, as printed; the print has no 28 and no 32) and the title (E.0);
#  - the Dissertation sur cette question: Si la loi naturelle peut porter la société à sa perfection (LOI47 scans 87-110):
#    Diss.1 ... Diss.20 and the title (Diss.0);
#  - with AMU65.json, the Dialogue entre le Prince de ******* & son Confident (Amusemens, 1765; scans 30-58): one unit per
#    printed page (Dial.20 ... Dial.48), the title (Dial.0); each speech (LE PRINCE., LE COMTE.) opens a paragraph. Reading text: long s as s, line-end
# hyphens joined (kept before t-, il, vous, même, ...), running heads, catchwords and signatures dropped, page breaks as
# <span class="pb">. Each footnote goes to the section whose text calls it on that page; "cont" notes join the note before.
import sys, os, re, json, glob, html
TR, OUT = sys.argv[1], sys.argv[2]; AMU = sys.argv[3] if len(sys.argv) > 3 else None
GB = 'https://books.google.com/books?id=130TAAAAQAAJ&pg=PA%s'
GB65 = 'https://books.google.com/books?id=230TAAAAQAAJ&pg=PA%s'
SPEECH = re.compile(r'^((?:<i>)?)(L[Ee] (?:COMTE|PRINCE)\.)', re.M)
PARA = '\x01'
KEEP = {'t', 'il', 'ils', 'elle', 'elles', 'on', 'vous', 'nous', 'je', 'tu', 'moi', 'toi', 'lui', 'leur', 'là', 'ci', 'même', 'mêmes', 'être', 'ce', 'y', 'en', 'dire', 'chose'}
PB = '<span class="pb" data-pg="%d"> p. %s </span>'
AMBIG = {'on', 'ce', 'en', 'y', 'ci', 'je', 'il', 'le'}   # also endings of ordinary words (acti-on, essen-ce)
VOCAB = set()
for pg in json.load(open(TR))['pages'] + (json.load(open(AMU))['pages'] if AMU else []):
    for line in pg['body'].replace('ſ', 's').split('\n'):
        VOCAB |= {w.lower() for w in re.findall(r'[\wÀ-ÿ]+', re.sub(r'<[^>]+>', '', line))[1:-1]}

def join_lines(s):
    """Line breaks of one zone: a hyphen at line end is joined to the next word unless that word is a pronoun or particle
    (dites-\nvous, arrivera-\nt-il); quotation marks at the start of the continuation line go; italics split over the
    break are merged."""
    def rep(m):
        pre, close, opn, word = m.group(1), m.group(2) or '', m.group(4) or '', m.group(5)
        w = re.split(r"[-'’]", word.lower())[0]
        if close and opn: close = opn = ''
        frag = re.search(r'[\wÀ-ÿ]+$', s[:m.start(1) + 1]).group(0).lower()
        keep = w in KEEP and (w not in AMBIG or (frag + w) not in VOCAB)
        return pre + ('-' if keep else '') + close + opn + word
    s = re.sub(r'(\w)-(</i>)?\n((?:„|,,)\s*)?(<i>)?([\wÀ-ÿ]+)', rep, s)
    return re.sub(r'\s*\n\s*', ' ', s)

def reading(s): return join_lines(s.replace('ſ', 's'))

def esc(s):
    """Escape for HTML, keeping <i>…</i>."""
    parts = re.split(r'(</?i>)', s)
    return ''.join(p if p in ('<i>', '</i>') else html.escape(p) for p in parts)

def piece(pages, pre, first, last, gb, vol=None, by_page=False, strip=None):
    """The sections of one piece: by the <<§ n>> markers, or (by_page) one unit per printed page; the title before the
    first marker (or before the italic opening) is the unit <pre>.0."""
    pages = [p for p in pages if first <= p['scan'] <= last]
    assert [p['scan'] for p in pages] == list(range(first, last + 1))
    secs = []; cur = None
    pg_ = lambda scan, printed: dict({'scan': scan, 'printed': printed, 'z': gb % printed}, **({'vol': vol} if vol else {}))
    for p in pages:
        body = p['body']
        # a catchword the reader wrote as the last body line
        lines = body.rstrip().split('\n'); norm = lambda x: re.sub(r'<[^>]+>|„|,,|\s', '', x).replace('ſ', 's')
        if len(lines) > 1 and p.get('catch') and norm(lines[-1]) == norm(p['catch']): body = '\n'.join(lines[:-1])
        if by_page: body = SPEECH.sub(lambda m: m.group(1) + PARA + m.group(2), body)
        if p['scan'] == first:
            if by_page:
                k = body.index('<i>'); pre_t, body = body[:k], body[k:]
            else:
                pre_t, body = body.split('<<§ 1>>', 1)
            if strip: pre_t = re.sub(strip, '', pre_t.replace('ſ', 's'))
            title = re.sub(r'\s+', ' ', reading(pre_t)).strip()
            printed = p['page'] or str(int(re.sub(r'\D', '', pages[1]['page'])) - 1)
            secs.append(dict({'id': '%s.0' % pre, 'chap': 0, 'para': 0, 'margin': '', 'html': esc(title), 'notes': [], 'pages': [pg_(first, printed)], 'citedBy': []}))
            if not by_page: body = '<<§ 1>>' + body
        else:
            printed = p['page']
        if by_page:
            cur = {'id': '%s.%s' % (pre, printed), 'chap': 0, 'para': int(printed), 'margin': '', 'raw': [], 'notes': [], 'pages': [pg_(p['scan'], printed)], 'citedBy': [], 'kind': 'page'}
            secs.append(cur); cur['raw'].append(('t', body.rstrip('\n'), p['scan']))
            for nt in p['notes']:
                mk = nt['mark'].strip()
                if mk == 'cont': cur['notes'][-1]['raw'] += '\n' + nt['text']; continue
                cur['notes'].append({'mark': mk, 'raw': nt['text']})
            continue
        segs = re.split(r'<<§ (\d+)>>\n?', body)
        # text before the first marker continues the current section
        chunks = [(None, segs[0])] + [(int(segs[i]), segs[i + 1]) for i in range(1, len(segs), 2)]
        for n, raw in chunks:
            if n is not None:
                cur = {'id': '%s.%d' % (pre, n), 'chap': 0, 'para': n, 'margin': '', 'raw': [], 'notes': [], 'pages': [], 'citedBy': []}
                secs.append(cur)
            if cur is None or cur['id'] == '%s.0' % pre: continue
            if not raw.strip(): continue
            if not cur['pages'] or cur['pages'][-1]['scan'] != p['scan']:
                if cur['raw'] and p['scan'] != first:
                    cur['raw'].append(('pb', p['scan'], printed))
                cur['pages'].append(pg_(p['scan'], printed))
            cur['raw'].append(('t', raw.rstrip('\n'), p['scan']))
        # notes of this page: to the section that calls them on this page
        for nt in p['notes']:
            mk = nt['mark'].strip()
            if mk == 'cont':
                last_ = next(s for s in reversed(secs) if s['notes'])
                last_['notes'][-1]['raw'] += '\n' + nt['text']; continue
            host = None
            for s in reversed(secs):
                if s['id'] == '%s.0' % pre: continue
                txt = ''.join(x[1] for x in s.get('raw', []) if x[0] == 't' and x[2] == p['scan'])
                if mk in txt.replace(' ', '') or mk.replace('(', '( ').replace(')', ' )') in txt or re.sub(r'[()]', '', mk) and re.search(r'\(\s*(<i>)?%s(</i>)?\s*\)' % re.escape(re.sub(r'[()]', '', mk)), txt):
                    host = s; break
            if host is None: host = cur; print('note without call on its page', p['scan'], mk)
            host['notes'].append({'mark': mk, 'raw': nt['text']})
    return secs, title

L47 = json.load(open(TR))['pages']
secs, title = piece(L47, 'E', 19, 86, GB, strip=r'^\s*PIECES\s*\n?\s*DIVERSES\.\s*')
TITLES = {'E': title}
s2, TITLES['Diss'] = piece(L47, 'Diss', 87, 110, GB); secs += s2
if AMU:
    s3, TITLES['Dial'] = piece(json.load(open(AMU))['pages'], 'Dial', 30, 58, GB65, vol='AMU65', by_page=True); secs += s3

# assemble html: join text pieces. A page break keeps the space between the words around it ("de" | "régler" -> "de régler");
# a word hyphenated over a page break is joined (the hyphen kept before t-, il, vous, ...) and the break goes after it.
MARK = '\x00%d\x00'
for s in secs:
    if s['id'].endswith('.0'): continue
    out = ''; pbs = []
    for x in s.pop('raw'):
        if x[0] == 'pb':
            pbs.append(PB % (x[1], x[2]))
            m = re.search(r'(\w)-\s*(</i>)?\s*$', out)
            if m: s['_hold'] = (MARK % (len(pbs) - 1), m)
            else: out = out.rstrip() + ' ' + MARK % (len(pbs) - 1) + ' '
            continue
        t = esc(reading(x[1]))
        if s.get('_hold'):
            mk, m = s.pop('_hold')
            t = re.sub(r'^\s*(?:„|,,)\s*', '', t)
            if m.group(2) and t.startswith('<i>'): t = t[3:]; ital = True
            else: ital = False
            w = re.match(r'[\wÀ-ÿ]+', t); w = w.group(0).lower() if w else ''
            frag = re.search(r'[\wÀ-ÿ]+$', out[:m.start(1) + 1]).group(0).lower()
            keep = w in KEEP and (w not in AMBIG or (frag + w) not in VOCAB)
            out = out[:m.start(1) + 1] + ('-' if keep else '') + ('' if ital else (m.group(2) or ''))
            m2 = re.match(r'(\S*)(.*)', t, re.S)
            # an italic word split over the break: the italics close before the break and open again after it
            if ital and '</i>' not in m2.group(1): out += m2.group(1) + '</i>' + mk + '<i>' + m2.group(2).lstrip()
            else: out += m2.group(1) + mk + m2.group(2)
        else:
            out += t if out.endswith(' ') or not out else ' ' + t
    out = re.sub(r'\s+', ' ', out).strip()
    s['html'] = re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out).replace(PARA, '<span class="para"></span>')
    s['notes'] = [{'mark': n['mark'], 'html': re.sub(r'\s+', ' ', esc(reading(n['raw']))).strip()} for n in s['notes']]
json.dump({'sections': secs, 'rows': [], 'titles': TITLES}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'sections', sum(len(s['notes']) for s in secs), 'notes', sum(len(s['html']) for s in secs), 'chars')
# the marks of the changes layer of 1863 (tools/transcription/essai_1863.py write), once the layer is built
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'editions', 'vattel-essai-1747', 'layers', 'changes-1863.json')):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import essai_1863
    print(essai_1863.mark(OUT))
