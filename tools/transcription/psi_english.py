# psi_english.py: Edmund Bohun's English of Pufendorf's De statu imperii Germanici (The Present State of Germany, London 1690,
# reissued 1696), from Liberty Fund's edition by Michael J. Seidler (2007), Online Library of Liberty XML (title 1890,
# work/pufendorf_statu/oll/Pufendorf_1367.xml). Writes work/pufendorf_statu/english.json (all of it) and
# editions/pufendorf-de-statu-imperii-1667/provenance/english_bohun.json (Bohun's units only: without Seidler's translations of
# the e.p. changes, of the Epistola and of the 1706 front matter, which stay in work/), the input of psi_en_align.py.
#
# Seidler's marks in Bohun's text (his Note on the Text, pp. xxxii-xxxiii) and what this script does with them:
#   {...}      e.p. deletion: Bohun's words for text of 1667 that the editio posthuma (1706) drops. Kept; span "ep_deleted".
#   <...>      e.p. insertion: Seidler's translation of text the editio posthuma adds. Out of Bohun's text; kept apart in "ep".
#   |[...]|    e.p. variant: Bohun's words for text the editio posthuma changes; the e.p. reading, in Seidler's English, stands in
#              a lettered note ("E.p.: ..."). Kept; span "ep_variant"; the e.p. reading kept apart in "ep".
#   [...]+     words Bohun adds (pleonasm, periphrasis). Kept; span "bohun_plus".
#   //...\\    Bohun's longer additions (his "continuation"). Kept; span "bohun_addition".
#   [...]      Seidler's corrections, clarifications and Latin words: left out. But a bracket that a lettered note answers with
#              "Rather: ..." holds Bohun's words, with Seidler's alternative in the note: kept (the alternative left out), span
#              "seidler_rather". "Added by Bohun" in the note: kept, span "bohun_added". "Omitted by Bohun": left out (Seidler's
#              translation of words Bohun skipped). Other brackets are tested against the EEBO-TCP text of Bohun's 1690 issue
#              (A55717, work/pufendorf_statu/tcp/A55717.xml): kept when the words stand there in context, else left out.
# Seidler's numbered notes and lettered notes are left out; the e.p. readings in the lettered notes go to "ep". Bohun's own six
# shoulder notes, which Seidler set as footnotes (i)-(vi), are kept as notes; his shoulder headings as margins.
# Kept apart, not Bohun's: Seidler's translation of Pufendorf's 1667 preface (the Epistola to Laelius), which Bohun did not
# translate ("apart.preface_1667"); the editio posthuma's second preface and Mezeray's letter ("apart.ep_front").
# Units: "Reader" (Bohun's own address To the Reader, no Latin counterpart), "Contents" (Bohun's table), then "I.1" ... "VIII.10"
# by Bohun's numbered sections (Seidler numbers the first section of each chapter and corrects Bohun's misnumbering of IV.4-9).
# Paragraphs inside a section are Seidler's; they are kept as "\n". Offsets are in characters of "text".
# Pages: the 1696 page breaks (<2>) as [offset, label]; the Liberty Fund pages as [offset, page].
import collections, difflib, html, json, os, re, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'pufendorf_statu')
X = open(os.path.join(D, 'oll', 'Pufendorf_1367.xml'), encoding='utf-8').read()
TCP = open(os.path.join(D, 'tcp', 'A55717.xml'), encoding='utf-8').read()

# ---- the TCP text, normalized, for the bracket test
def norm(t):
    t = html.unescape(t).replace('∣', '').replace('ſ', 's').replace('’', "'").replace('æ', 'ae').replace('Æ', 'Ae').replace('œ', 'oe').lower()
    t = re.sub(r"[^a-z0-9]+", ' ', t)
    return ' ' + re.sub(r'\s+', ' ', t).strip() + ' '
tb = TCP[TCP.index('<text'):]
tb = re.sub(r'<note\b.*?</note>', ' ', tb, flags=re.S)          # TCP keys the shoulder notes as notes
tb = re.sub(r'<pb[^>]*/>', '', tb)
tb = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', tb)
TCPN = norm(re.sub(r'<[^>]+>', ' ', tb))
VOCAB = None
TCPM = norm(re.sub(r'<[^>]+>', ' ', re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', ' '.join(re.findall(r'<note\b[^>]*>(.*?)</note>', TCP[TCP.index('<text'):], flags=re.S)))))

VOCAB = set(TCPN.split()) | set(TCPM.split())

# ---- the XML: entities, Bohun's 1696 page breaks, Seidler's marks as private-use characters
X = re.sub(r'<!DOCTYPE[^>]*>', '', X)
X = re.sub(r'<table-wrap\b.*?</table-wrap>', '', X, flags=re.S)   # the table of Seidler's marks (x: namespace) in the Note on the Text
X = X.replace('&ad;', 'AD').replace('&bc;', 'BC').replace('&archival;', '')
X = re.sub(r'<pb ed="1696ed" n="[^"]*">&lt;([^&]*)&gt;</pb>', r'<pb ed="1696ed" n="\1"/>', X)
MARKS = [('&#x005D;<hi rend="sup">&#x002B;</hi>', '\ue001'), ('&#x007C;&#x005B;', '\ue002'), ('&#x005D;&#x007C;', '\ue003'),
         ('&#x007B;', '\ue004'), ('&#x007D;', '\ue005'), ('&#x002F;&#x002F;', '\ue006'), ('&#x005C;&#x005C;', '\ue007'),
         ('&#x005B;', '\ue008'), ('&#x005D;', '\ue009'), ('&lt;', '\ue00a'), ('&gt;', '\ue00b')]
for a, b in MARKS: X = X.replace(a, b)
# III.6: the XML has a stray "EPV>" where the opening |[ of an e.p. variant should stand (its close ]| and note follow)
assert X.count('</note>EPV>;') == 1
X = X.replace('</note>EPV>;', '</note>\ue002;')
BACK = {'\ue001': ']+', '\ue002': '|[', '\ue003': ']|', '\ue004': '{', '\ue005': '}', '\ue006': '//', '\ue007': '\\\\',
        '\ue008': '[', '\ue009': ']', '\ue00a': '<', '\ue00b': '>'}
def back(t): return ''.join(BACK.get(c, c) for c in t)
ROOT = ET.fromstring(X)

def plain(el):
    """An element's text, Seidler's marks as printed, spaces collapsed."""
    return re.sub(r'\s+', ' ', back(''.join(el.itertext()))).strip()

NOTES = {}
for n in ROOT.iter('note'):
    if n.get('type') == 'footnote':
        lab = n.find('label')
        lt = (lab.text or '').strip() if lab is not None else ''
        body = re.sub(r'\s+', ' ', back(''.join(n.itertext()))).strip()
        if lt and body.startswith(lt): body = body[len(lt):].strip()
        NOTES[n.get('id')] = {'label': lt, 'text': body}

# ---- tokens: ('s', text), ('P',), ('m', margin), ('f', note id), ('pb', label), ('lf', page)
def walk(el, out, top=True):
    tag = el.tag
    if tag == 'note':
        if el.get('type') == 'margin': out.append(('m', plain(el)))
        if el.tail: out.append(('s', el.tail))
        return
    if tag == 'ref' and el.get('type') == 'footnote':
        out.append(('f', el.get('target')))
        if el.tail: out.append(('s', el.tail))
        return
    if tag == 'pb':
        out.append(('pb', el.get('n')) if el.get('ed') == '1696ed' else ('lf', el.get('n')))
        if el.tail: out.append(('s', el.tail))
        return
    if tag == 'p': out.append(('P',))
    if tag == 'br': out.append(('s', ' '))
    if el.text: out.append(('s', el.text))
    for c in el: walk(c, out, False)
    if not top and el.tail: out.append(('s', el.tail))

# ---- the tree of Seidler's marks
OPEN = {'\ue002': 'var', '\ue004': 'del', '\ue006': 'add', '\ue008': 'br', '\ue00a': 'ins'}
CLOSE = {'\ue003': ('var',), '\ue005': ('del',), '\ue007': ('add',), '\ue009': ('br',), '\ue001': ('br',), '\ue00b': ('ins',)}
WARN = []
def tree(tokens, where):
    root = {'k': 'root', 'c': []}; st = [root]
    for tk in tokens:
        if tk[0] != 's': st[-1]['c'].append(tk); continue
        buf = ''
        for ch in tk[1]:
            if ch in OPEN or ch in CLOSE:
                if buf: st[-1]['c'].append(('s', buf)); buf = ''
                if ch in OPEN:
                    node = {'k': OPEN[ch], 'c': []}; st[-1]['c'].append(node); st.append(node)
                else:
                    want = CLOSE[ch][0]
                    if st[-1]['k'] == want:
                        if ch == '\ue001': st[-1]['k'] = 'plus'
                        st.pop()
                    else:
                        # a var closing "]|" that ends a nested bracket first: "...[x]]|" is read as "]" then "]|"
                        WARN.append('%s: close %s inside %s' % (where, back(ch), st[-1]['k']))
                        if want == 'var' and st[-1]['k'] == 'br' and len(st) > 2 and st[-2]['k'] == 'var':
                            st.pop(); st.pop()
                        elif any(n['k'] == want for n in st[1:]):
                            while st[-1]['k'] != want: st.pop()
                            st.pop()
            else: buf += ch
        if buf: st[-1]['c'].append(('s', buf))
    if len(st) > 1: WARN.append('%s: %d marks left open (%s)' % (where, len(st) - 1, ','.join(n['k'] for n in st[1:])))
    return root

def flat(node):
    """Text of a node with all brackets, for the TCP test and for e.p. insertions (Seidler's own words)."""
    out = []
    for c in node['c']:
        if isinstance(c, dict):
            o, e = {'var': ('[', ']'), 'del': ('', ''), 'add': ('', ''), 'br': ('[', ']'), 'plus': ('[', ']'), 'ins': ('<', '>')}[c['k']]
            out.append(o + flat(c) + e)
        elif c[0] == 's': out.append(c[1])
        elif c[0] == 'P': out.append(' ')
    return ''.join(out)

def next_note(siblings, i):
    """The footnote a mark is answered by: the next sibling, past punctuation and spaces."""
    for c in siblings[i + 1:]:
        if isinstance(c, dict): return None
        if c[0] == 's':
            if re.fullmatch(r'[\s,.;:!?’”)]*', c[1]): continue
            return None
        if c[0] == 'f': return c[1]
        if c[0] in ('pb', 'lf'): continue
        return None
    return None

def ep_reading(nid):
    """The e.p. reading in a lettered note: the words after "E.p.:" up to the next " / " part."""
    if not nid: return None
    t = NOTES[nid]['text']
    m = re.search(r'(?:^|/\s*)[Ee]\.\s?p\.\s*:\s*(.*?)(?=\s/\s|$)', t)
    return m.group(1).strip() if m else None

STATS = collections.Counter(); LOG = []
def words(t): return norm(t).split()
def in_tcp(seq):
    s = ' ' + ' '.join(seq) + ' '
    return len(seq) >= 3 and (s in TCPN or s in TCPM)
def tcp_decide(prev, inner, nxt):
    """Is a bracket Bohun's? The words around it with it (A) and without it (B), three words a side, then two; a long
    bracket whose first six words stand in TCP is Bohun's."""
    if not inner: return 'drop', 'empty'
    for k in (3, 2):
        A = in_tcp(prev[-k:] + inner + nxt[:k]) if len(inner) <= 12 else (in_tcp(prev[-k:] + inner[:6]) or in_tcp(inner[-6:] + nxt[:k]))
        B = in_tcp(prev[-k:] + nxt[:k])
        if A and not B: return 'keep', 'context%d' % k
        if B and not A: return 'drop', 'context%d' % k
    if len(inner) >= 8 and in_tcp(inner[:6]) and in_tcp(inner[-6:]): return 'keep', 'long'
    return None, 'no context'

USED = set()
class Render:
    def __init__(s): s.out = []; s.n = 0; s.spans = []; s.ep = []; s.notes = []; s.marg = []; s.pb = []; s.lf = []; s.paras = []; s.gap = s.lfgap = False
    def trim(s):
        while s.out and s.out[-1][-1:] in (' ', '\n'):
            s.out[-1] = s.out[-1][:-1]; s.n -= 1
            if not s.out[-1]: s.out.pop()
    def put(s, t):
        if not t: return
        if s.gap:
            # a note dropped between two words or after punctuation took the space with it
            if t.strip() and re.search(r'[\w,;:.!?)’”]$', ''.join(s.out[-2:])) and re.match(r'[A-Za-z(“]', t):
                t = ' ' + t; STATS['space restored after a dropped note'] += 1
            if t.strip(): s.gap = False
        s.out.append(t); s.n += len(t)
    def text(s): return ''.join(s.out)
    def run(s, node, depth=0):
        cs = node['c']
        for i, c in enumerate(cs):
            if isinstance(c, dict):
                k = c['k']; nid = next_note(cs, i)
                if nid: USED.add(nid)
                lab = NOTES[nid]['label'] if nid else ''
                ntext = NOTES[nid]['text'] if nid else ''
                lettered = bool(re.fullmatch(r'[a-z]{1,2}', lab))
                if k == 'ins':
                    s.ep.append({'kind': 'insertion', 'at': s.n, 'text': re.sub(r'\s+', ' ', back(flat(c))).strip()}); STATS['ep insertion'] += 1
                    continue
                keep = True; kind = {'var': 'ep_variant', 'del': 'ep_deleted', 'add': 'bohun_addition', 'plus': 'bohun_plus'}.get(k)
                if k == 'br':
                    prev = words(s.text()[-300:])
                    inner = words(flat(c))
                    nxt = words(flat({'c': cs[i + 1:]})[:300])
                    verdict, how = tcp_decide(prev, inner, nxt)
                    if lettered and ntext.startswith('Rather'):
                        kind = 'seidler_rather'; STATS['bracket: Rather note, kept'] += 1
                        if verdict == 'drop': STATS['bracket: Rather note, kept, but TCP has the context without it'] += 1
                    elif lettered and re.match(r'Added by Bohun', ntext): kind = 'bohun_added'; STATS['bracket: Added by Bohun, kept'] += 1
                    elif lettered and re.match(r'Omitted by Bohun', ntext): keep = False; STATS['bracket: Omitted by Bohun, left out'] += 1
                    elif verdict == 'keep': kind = 'bohun_tcp'; STATS['bracket: in TCP in context, kept'] += 1
                    else:
                        keep = False; STATS['bracket: editorial, left out (%s)' % how] += 1
                    LOG.append('\t'.join([str(len(LOG)), 'keep' if keep else 'drop', kind or '', how, lab, ' '.join(prev[-4:]), back(flat(c)).replace('\n', ' '), ' '.join(nxt[:4]), ntext[:60]]))
                elif k in ('del', 'plus', 'add'):
                    # Seidler also uses {...} for his own translation of 1667 words that Bohun skipped and the e.p. drops, and
                    # once [...]+ for a gloss: tested against TCP like the brackets
                    prev = words(s.text()[-300:]); inner = words(flat(c)); nxt = words(flat({'c': cs[i + 1:]})[:300])
                    verdict, how = tcp_decide(prev, inner, nxt)
                    LOG.append('\t'.join([str(len(LOG)), 'keep' if verdict != 'drop' or k == 'add' else 'drop', k, how, lab, ' '.join(prev[-4:]), back(flat(c)).replace('\n', ' '), ' '.join(nxt[:4]), ntext[:60]]))
                    if verdict == 'drop' and k != 'add':
                        STATS['%s: not in TCP, left out (Seidler\'s words)' % k] += 1
                        if k == 'del': s.ep.append({'kind': 'deletion', 'at': s.n, 'bohun': '', 'seidler': re.sub(r'\s+', ' ', back(flat(c))).strip(), 'note': 'Bohun did not translate these words of 1667; Seidler did. The e.p. drops them.'})
                        continue
                    if verdict == 'drop': WARN.append('Bohun addition not found in TCP: %s' % back(flat(c))[:80])
                if not keep: continue
                a = s.n; s.run(c, depth + 1); b = s.n
                if kind and b > a: s.spans.append({'kind': kind, 'start': a, 'end': b})
                rd = ep_reading(nid) if lettered else None
                if k == 'var' or rd:
                    s.ep.append({'kind': 'variant', 'start': a, 'end': b, 'bohun': s.text()[a:b], 'ep': rd}); STATS['ep variant'] += 1
                if k == 'del': s.ep.append({'kind': 'deletion', 'start': a, 'end': b, 'bohun': s.text()[a:b]}); STATS['ep deletion'] += 1
                continue
            t = c[0]
            if t == 's': s.put(c[1])
            elif t == 'P': s.paras.append(s.n)
            elif t == 'm': s.marg.append([s.n, c[1]]); s.gap = True
            elif t == 'pb': s.pb.append([s.n, c[1]])
            elif t == 'lf': s.lf.append([s.n, c[1]])
            elif t == 'f':
                s.gap = True
                lab = NOTES[c[1]]['label']
                m = re.match(r'//\s*(.*?)\\\\', NOTES[c[1]]['text'])
                if m:   # Bohun's words that Seidler moved from the text to a note (VII.8)
                    a = s.n; s.put(' ' + re.sub(r'\s*\[[^\]]*\]', '', m.group(1)).strip()); s.spans.append({'kind': 'bohun_addition', 'start': a + 1, 'end': s.n}); STATS['Bohun addition moved back from a note'] += 1
                    continue
                if re.fullmatch(r'\([ivx]+\)', lab): s.notes.append({'mark': lab, 'at': s.n, 'text': NOTES[c[1]]['text']}); STATS['Bohun note'] += 1
                elif re.fullmatch(r'[a-z]{1,2}', lab):
                    rd = ep_reading(c[1])
                    if rd and c[1] not in USED:
                        s.ep.append({'kind': 'variant', 'start': s.n, 'end': s.n, 'bohun': '', 'ep': rd}); STATS['ep variant (note only)'] += 1

def chapter_units(div, cn):
    tokens = []
    head = div.find('head'); label = div.find('label')
    for c in div:
        if c.tag in ('label', 'head'): continue
        walk(c, tokens)
    # the title
    tt = []; walk(head, tt)
    tr = Render(); tr.run(tree(tt, 'title %s' % cn))
    title = re.sub(r'\s+', ' ', tr.text()).strip()
    r = Render(); r.run(tree(tokens, 'chapter %s' % cn))
    text = r.text()
    # sections: a paragraph that opens with "N." (after margins and page breaks)
    starts = []
    for p in r.paras:
        m = re.match(r'\s*(\d+)\.\s*', text[p:p + 12])
        if m and int(m.group(1)) == len(starts) + 1: starts.append((p, int(m.group(1)), m.end()))
    # words split in the XML: a hyphen at a 1696 page break ("nume-<53>rous"), a space inside a word ("de termined",
    # "Con <pb/> ringius", Liberty Fund's page breaks): joined where TCP has the whole word and not both halves
    DEL = set(); pbset = {o for o, l in r.pb}
    for m in re.finditer(r'([A-Za-z]+)(-?)(\s+)([a-z]+)|([A-Za-z]+)(-)([a-z]+)', text):
        if m.group(5):
            if m.end(6) in pbset: DEL.add(m.start(6)); STATS['hyphen at a 1696 page break, joined'] += 1
            continue
        w1, w2 = m.group(1).lower(), m.group(4)
        if (w1 + w2) in VOCAB and not (w1 in VOCAB and w2 in VOCAB) and not m.group(2):
            DEL.update(range(m.start(3), m.end(3))); STATS['word split by a space, joined'] += 1
        elif m.group(2) and m.start(3) in pbset | {x for x in pbset} and (w1 + w2) in VOCAB:
            DEL.update(range(m.start(2), m.end(3))); STATS['hyphen at a 1696 page break, joined'] += 1
    # Seidler's unmarked changes to Bohun's words, set back to EEBO-TCP A55717 (Bohun's 1690 issue): deleted (DEL) and inserted (INS)
    INS = {}
    for old, new in RESTORE.get(cn, []):
        hits = list(re.finditer(r'\s+'.join(re.escape(w) for w in old.split()), text))   # the XML's spacing varies
        assert len(hits) == 1, (cn, old, len(hits))
        i0 = hits[0].start(); got = hits[0].group()
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, got, new, autojunk=False).get_opcodes():
            if tag in ('delete', 'replace'): DEL.update(range(i0 + i1, i0 + i2))
            if tag in ('insert', 'replace'): INS[i0 + i1] = INS.get(i0 + i1, '') + new[j1:j2]
        STATS['Seidler change set back to TCP'] += 1
    units = []
    for j, (p, n, skip) in enumerate(starts):
        e = starts[j + 1][0] if j + 1 < len(starts) else len(text)
        a = p + skip
        raw = text[a:e]
        # normalise whitespace with an offset map
        out = []; omap = []
        prevc = '\n'
        for ci, ch in enumerate(raw):
            if a + ci in INS: out.extend(INS[a + ci]); prevc = INS[a + ci][-1]
            if a + ci in DEL:
                omap.append(len(out)); continue
            if ch in ' \t' and (prevc in ' \n' or raw[ci + 1:ci + 2] in (',', ';', ':', '.', ')', '?', '!')):
                omap.append(len(out)); continue
            if ch == ',' and out and out[-1] in '.;:':   # ".," where a note call stood between them in the XML
                omap.append(len(out)); STATS['comma after a stop, left out'] += 1; continue
            if ch == '\n':
                while out and out[-1] == ' ': out.pop()
                if prevc == '\n': omap.append(len(out)); continue
            omap.append(len(out)); out.append(ch); prevc = ch
        while out and out[-1] in ' \n': out.pop()
        omap.append(len(out))
        T = ''.join(out)
        def M(o): return min(omap[max(0, min(o - a, len(omap) - 1))], len(T))
        u = {'id': '%s.%d' % (ROM[cn - 1], n), 'chapter': cn, 'section': n, 'text': T,
             'margins': [[M(max(o, a)), t] for o, t in r.marg if p <= o < e],
             'notes': [dict(x, at=M(x['at'])) for x in r.notes if a <= x['at'] <= e],
             'pages1696': [[M(o), l] for o, l in r.pb if a <= o < e],
             'pagesLF': [[M(o), l] for o, l in r.lf if a <= o < e],
             'paras': sorted({M(o) for o in r.paras if a < o < e}),
             'spans': [{'kind': x['kind'], 'start': M(max(x['start'], a)), 'end': M(min(x['end'], e))} for x in r.spans if x['end'] > a and x['start'] < e and M(min(x['end'], e)) > M(max(x['start'], a))],
             'ep': []}
        for x in r.ep:
            o = x.get('at', x.get('start'))
            if p <= o < e or (o == e and j + 1 == len(starts)):   # one that opens the paragraph, before its number, goes to 0
                y = dict(x)
                if 'at' in y: y['at'] = M(y['at'])
                else: y['start'] = M(y['start']); y['end'] = M(min(y['end'], e))
                u['ep'].append(y)
        if j == 0:
            u['chapterTitle'] = title; u['chapterLabel'] = (label.text or '').strip().upper()
            for x in tr.ep: y = dict(x); y['in'] = 'chapterTitle'; u['ep'].append(y)   # offsets in the title
        units.append(u)
    placed = sum(1 for u in units for y in u['ep'] if not y.get('in'))
    if placed != len(r.ep):
        lost = [x for x in r.ep if not any(a0 - st_skip <= x.get('at', x.get('start')) < e0 or x.get('at', x.get('start')) == len(text) for a0, e0 in
                [(st[0] + st[2], (starts[k + 1][0] if k + 1 < len(starts) else len(text))) for k, st in enumerate(starts)] for st_skip in [0])]
        WARN.append('chapter %d: %d e.p. items outside the sections: %s' % (cn, len(r.ep) - placed, [(x['kind'], x.get('text', x.get('bohun', ''))[:60]) for x in lost]))
    pre = text[:starts[0][0]].strip() if starts else text.strip()
    if pre: WARN.append('chapter %d: text before § 1: %r' % (cn, pre[:80]))
    return units, title

ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
# Words of Seidler's in Bohun's text that no mark of his shows, found where the text differs from EEBO-TCP A55717: set back to
# Bohun's words (chapter: [(text, Bohun's text)]). II.10 "for that reason alone"; IV.1 Bohun's "by the Pope and the People of Rome,
# as the principal Members" (Seidler: "by the [consent of] the People of Rome, and by the Pope, as the principal Member"); IV.1 the
# sentence "And from that time on hereditary succession gradually ceased", which Bohun does not have; VII.1 "according to Hagec".
RESTORE = {2: [('Chain of Church-Lands, has for that reason alone, I perswade', 'Chain of Church-Lands, has, I perswade')],
           4: [('by the the People of Rome', 'by the Pope and the People of Rome'), ('People of Rome, and by the Pope, as the', 'People of Rome, as the'),
               ('principal Member of that Empire', 'principal Members of that Empire'),
               ('Constitution run. And from that time on hereditary succession gradually ceased.', 'Constitution run.')],
           7: [('in which, according to Hagec, in the Reign', 'in which, in the Reign')]}
divs = {d.get('id'): d for d in ROOT.iter('div')}
chapters = [d for d in ROOT.iter('div') if d.get('type') == 'chapter']
assert len(chapters) == 8, len(chapters)

def simple_unit(div, uid, title):
    tokens = []
    for c in div:
        if c.tag == 'head': continue
        walk(c, tokens)
    r = Render(); r.run(tree(tokens, uid))
    T = re.sub(r'[ \t]+', ' ', r.text()); T = re.sub(r' ?\n ?', '\n', T).strip()
    return {'id': uid, 'title': title, 'text': T, 'ep': r.ep}

units = []
rd = simple_unit(divs['lfPufendorf_div_018'], 'Reader', 'TO THE READER')
rd['bohunOwn'] = True; rd['date'] = 'January the 24th. 1689'; rd['text'] = rd['text'].replace('January the 24th. 1689.', '').strip()
units.append(rd)
toc = divs['lfPufendorf_div_019']
lines = []
for it in toc.iter('item'):
    lab = it.find('label'); lt = (lab.text or '').strip() if lab is not None else ''
    head = ''.join(x for x in [it.text or ''] + [''.join(ch.itertext()) + (ch.tail or '') for ch in it if ch.tag not in ('label', 'list', 'ref')])
    head = re.sub(r'\s+', ' ', back(head)).strip()
    lines.append((lt + ' ' + head).strip())
units.append({'id': 'Contents', 'title': 'THE CONTENTS', 'text': '\n'.join(lines), 'note': 'Bohun\'s table: chapters and his section summaries; Liberty Fund page numbers left out.'})
for cn, d in enumerate(chapters, 1):
    us, title = chapter_units(d, cn)
    units.extend(us)

# ---- kept apart
def prose(div):
    out = []
    for p in div.iter('p'):
        t = ''.join(x for x in p.itertext())
        out.append(re.sub(r'\s+', ' ', back(t)).strip())
    return out
def clean_div(div):
    tokens = []
    for c in div:
        if c.tag in ('head', 'div-meta'): continue
        walk(c, tokens)
    paras = []; cur = []
    for tk in tokens:
        if tk[0] == 'P':
            if cur: paras.append(''.join(cur)); cur = []
        elif tk[0] == 's': cur.append(tk[1])
    if cur: paras.append(''.join(cur))
    return [re.sub(r'\s+', ' ', back(p)).strip() for p in paras if back(p).strip()]
apart = {
    'preface_1667': {'source': "Seidler's translation of Pufendorf's preface to the first edition (the Epistola to Laelius), from Salomon's no. 4 printing of 1667. Bohun did not translate it. Not Bohun's text; Seidler's notes and note calls left out.",
                     'paras': clean_div(divs['lfPufendorf_div_014'])},
    'ep_front': {'preface_1706': {'source': "Seidler's translation of the second preface of the editio posthuma (1706).", 'paras': clean_div(divs['lfPufendorf_div_015'])},
                 'mezeray': {'source': "Seidler's translation of Mezeray's letter (19 August 1666), printed in the editio posthuma.", 'paras': clean_div(divs['lfPufendorf_div_016'])}},
}
# ---- the check against EEBO-TCP A55717 (Bohun's 1690 issue, keyed): per chapter, word by word (normalized), every place
# where the two differ is listed on its unit as `tcp`: [start, end, OLL words, TCP words]. Section numbers that TCP keeps in
# the text and the OLL text drops are not listed.
import difflib
TCPCH = re.split(r'<div n="\d+" type="chapter">', TCP[TCP.index('<div type="text"'):])[1:]
assert len(TCPCH) == 8, len(TCPCH)
TCPSTAT = collections.Counter()
for cn, c in enumerate(TCPCH, 1):
    c = re.sub(r'<note\b.*?</note>', ' ', c, flags=re.S); c = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', c)
    c = re.sub(r'<head>.*?</head>', ' ', c, flags=re.S)
    tw = norm(re.sub(r'<[^>]+>', ' ', c)).split()
    ow = []   # (unit, start, end, word)
    for u in units:
        if u.get('chapter') != cn: continue
        u['tcp'] = []
        for m in re.finditer(r'[A-Za-z0-9æÆœŒſ]+', u['text']):
            for w in norm(m.group()).split(): ow.append((u, m.start(), m.end(), w))
    sm = difflib.SequenceMatcher(None, tw, [x[3] for x in ow], autojunk=False)
    for t, i1, i2, j1, j2 in sm.get_opcodes():
        if t == 'equal': continue
        if t == 'delete' and i2 - i1 == 1 and re.fullmatch(r'\d+', tw[i1]) and j1 < len(ow) and ow[j1][1] == 0: TCPSTAT['section number in TCP'] += 1; continue
        if j2 > j1: u, a, b = ow[j1][0], ow[j1][1], ow[j2 - 1][2]
        elif j1 < len(ow): u, a, b = ow[j1][0], ow[j1][1], ow[j1][1]
        else: u, a, b = ow[-1][0], ow[-1][2], ow[-1][2]
        u['tcp'].append([a, b, u['text'][a:b], ' '.join(tw[i1:i2])])
        TCPSTAT['%s %s' % (t, 'one word' if max(i2 - i1, j2 - j1) == 1 else 'more words')] += 1
    TCPSTAT['ratio ch. %d' % cn] = round(sm.ratio(), 4)
for u in units:
    if 'tcp' in u and not u['tcp']: del u['tcp']
STATS.update({'tcp: ' + k: v for k, v in TCPSTAT.items()})

ep = []
for u in units:
    for x in u.pop('ep', []):
        y = {'unit': u['id']}; y.update(x); ep.append(y)
out = {'format': 'psi-english/1',
       'source': 'Edmund Bohun, The Present State of Germany (London: Chiswell, 1696; first issued 1690), as Liberty Fund prints it: Samuel Pufendorf, The Present State of Germany, ed. Michael J. Seidler (Indianapolis 2007). Online Library of Liberty XML, title 1890 (Pufendorf_1367.xml).',
       'method': open(__file__, encoding='utf-8').read().split('\nimport ')[0].replace('# ', '').replace('#', ''),
       'counts': {'units': len(units), 'sections': sum(1 for u in units if 'section' in u), 'ep': collections.Counter(x['kind'] for x in ep),
                  'notes': sum(len(u.get('notes', [])) for u in units), 'margins': sum(len(u.get('margins', [])) for u in units),
                  'pages1696': sum(len(u.get('pages1696', [])) for u in units), 'stats': STATS},
       'warnings': WARN, 'units': units, 'ep': ep, 'apart': apart}
json.dump(out, open(os.path.join(D, 'english.json'), 'w'), ensure_ascii=False, indent=1)
ED_OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'editions', 'pufendorf-de-statu-imperii-1667', 'provenance', 'english_bohun.json')
if os.path.isdir(os.path.dirname(ED_OUT)):
    bo = {k: out[k] for k in ('source', 'method', 'warnings', 'units')}
    bo['format'] = 'psi-english-bohun/1'; bo['counts'] = {k: v for k, v in out['counts'].items() if k != 'ep'}
    bo['note'] = ("Bohun's text only. Seidler's translations of the editio posthuma's changes (ep), of the Epistola and of the 1706 front "
                  "matter are not here (work/pufendorf_statu/english.json). spans of kind ep_variant and ep_deleted mark Bohun's words where the "
                  "editio posthuma (1706) changes or drops the Latin; tcp lists the places where the text differs from EEBO-TCP A55717.")
    json.dump(bo, open(ED_OUT, 'w'), ensure_ascii=False, indent=1)
open(os.path.join(D, 'english_brackets.tsv'), 'w').write('n\tverdict\tkind\ttest\tnote\tbefore\tbracket\tafter\tnote text\n' + '\n'.join(LOG) + '\n')
print(json.dumps(out['counts'], indent=1)); print('warnings', len(WARN)); [print(' ', w) for w in WARN[:30]]
print('sections per chapter', collections.Counter(u['chapter'] for u in units if 'chapter' in u))
