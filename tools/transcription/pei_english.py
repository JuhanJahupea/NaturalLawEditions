# pei_english.py: Crull's English of Pufendorf's Einleitung (An Introduction to the History of the Principal Kingdoms and States
# of Europe, London 1695) from the Online Library of Liberty XML of Liberty Fund's edition (ed. Michael J. Seidler, 2013;
# titles/2594/Pufendorf_1618.xml in work/pufendorf_einleitung/oll/), to work/pufendorf_einleitung/english.json, checked
# against the EEBO-TCP text of the 1695 print (A56253, work/pufendorf_einleitung/tcp/).
# Kept: the 1695 title page, Crull's dedication to the Duke of Shrewsbury, Pufendorf's preface, chapters I-XIII by section (§),
# Crull's shoulder notes (margin), his marginal dates (dates; Seidler moved them into the text between backslashes, \A. 1453\),
# his paragraph divisions (Seidler's "+" after the first word), the 1695 page numbers (Seidler's <n>; "r275" for the
# repeated sequence 273-292).
# Left out: Seidler's introduction, note on the text, list of chapters, footnotes (all 902 are his), appendices, bibliography,
# the index, and his marks in the text:
#   {...}   text Crull omitted, supplied by Seidler from the German: dropped with its content (also {A. ...} dates);
#   [...]   Seidler's substitutions, clarifications, insertions and corrections: dropped with the content;
#   '...'   Crull's words that a following [...] corrects: the words kept, the quotation marks dropped;
#   |[...]| text Crull changed from the original: the words kept, the marks dropped;
#   <...>   text Crull added: the words kept, the marks dropped;
#   his paragraph breaks without "+": joined.
# Chapter XIII (Sweden) is not in the German editions of 1682-1684: kept, with "german": null.
import os, re, sys, json, html, difflib, collections, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'pufendorf_einleitung')
XML = os.path.join(W, 'oll', 'Pufendorf_1618.xml'); TCP = os.path.join(W, 'tcp', 'A56253.xml'); OUT = os.path.join(W, 'english.json')
x = open(XML, encoding='utf-8').read()
x = x.replace('&ad;', 'A.D.').replace('&bc;', 'B.C.').replace('&archival;', '')
x = re.sub(r'<note type="footnote".*?</note>', '', x, flags=re.S)
x = re.sub(r'<ref type="footnote"[^>]*>.*?</ref>', '', x, flags=re.S)
x = re.sub(r'<pb ed="current"[^>]*/>', '', x)
ROMAN = {r: i for i, r in enumerate('I II III IV V VI VII VIII IX X XI XII XIII'.split(), 1)}
GERMAN = {i: i for i in range(1, 13)}  # chapter i of Crull = Capitel i of 1682; XIII has none
PH = 0xE000; TOK = {}
def tok(kind, val):
    global PH
    c = chr(PH); PH += 1; TOK[c] = (kind, val); return c
IT0, IT1, PARA, CUT = '\x01', '\x02', '\x03', '\x04'
def plain(s):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s))).strip()
def mclean(t):  # Seidler's marks inside a shoulder note: [insertion] out, 'word' [correction] -> word, {omission} out
    t = re.sub('\u2018([^\u2018\u2019]*)\u2019\\s*\\[[^\\]]*\\]', r'\1', t)
    return re.sub(r' +([,.;:])', r'\1', re.sub(r' +', ' ', re.sub(r'\{[^{}]*\}|\[[^\[\]]*\]|[<>|]', '', t))).strip()
def stream(s):
    """XML of a part to a string: text, italics as IT0/IT1, Seidler's paragraphs as PARA, tokens as private-use chars."""
    s = re.sub(r'<note type="margin">(.*?)</note>', lambda m: tok('margin', mclean(plain(m.group(1)))), s, flags=re.S)
    s = re.sub(r'<pb ed="orig" n="([^"]*)">.*?</pb>', lambda m: tok('page', m.group(1)), s, flags=re.S)
    s = re.sub(r'<pb ed="orig" n="([^"]*)"\s*/>', lambda m: tok('page', m.group(1)), s)
    s = re.sub(r'&lt;(r?\d+)&gt;', lambda m: tok('page', m.group(1)), s)  # the repeated pages r273-r292 stand in the text
    s = re.sub(r'<label[^>]*>&#x00A7;\s*(\d+)\.?\s*</label>', lambda m: tok('sec', m.group(1)), s)
    s = re.sub(r'<hi rend="sup">&#x002B;</hi>', lambda m: tok('plus', ''), s)
    s = re.sub(r'</p>|<br\s*/>', lambda m: PARA if m.group(0) == '</p>' else ' ', s)
    out = []; stack = []
    for m in re.finditer(r'<(/?)(\w+)([^>]*)>|([^<]+)', s):
        if m.group(4) is not None: out.append(m.group(4).upper() if 'sc' in stack else m.group(4)); continue
        close, tag, attrs = m.group(1), m.group(2), m.group(3)
        if tag != 'hi': continue
        if not close:
            r = re.search(r'rend="([^"]+)"', attrs); r = r.group(1) if r else ''
            stack.append(r)
            if r == 'ital': out.append(IT0)
        elif stack:
            r = stack.pop()
            if r == 'ital': out.append(IT1)
    return html.unescape(''.join(out))
KEEP = re.compile('[\x01\x02\x03\ue000-\uf8ff]')
def drop(m): return CUT + ''.join(KEEP.findall(m.group(0)))
def clean(s, log):
    n0 = s.count('{')
    s = s.replace('|[', '').replace(']|', '')
    while True:
        s2 = re.sub(r'\{[^{}]*\}', drop, s)
        if s2 == s: break
        s = s2
    s = re.sub('\u2018((?:(?!\u2018)[^\\[\\]])*?)\u2019([\\s\\x01\\x02]*)\\[[^\\[\\]]*\\]', lambda m: m.group(1) + CUT + ''.join(KEEP.findall(m.group(0)[len(m.group(1)) + 1:])), s, flags=re.S)
    while True:
        s2 = re.sub(r'\[[^\[\]]*\]', drop, s)
        if s2 == s: break
        s = s2
    s = re.sub(r'\\([^\\]{1,60})\\', lambda m: tok('date', plain(m.group(1).replace(IT0, '').replace(IT1, ''))), s)
    s = s.replace('<', '').replace('>', '')
    for ch, what in (('{', 'brace'), ('}', 'brace'), ('[', 'bracket'), (']', 'bracket'), ('\u2018', 'open quote'), ('\\', 'backslash'), ('|', 'bar')):
        if ch in s: log.append('%s left: %d' % (what, s.count(ch)))
    # whitespace at the cuts and around the invisible tokens (italic marks, notes, pages): one space at most, none before punctuation
    s = re.sub(r'[ \t\n]+', ' ', s)
    T = '[\x01\x02\x04\ue000-\uf8ff]'
    def ws(m):
        a, run, b, n = m.groups()
        vis = run.replace(CUT, '')
        if not (a or b) and CUT not in run: return m.group(0)
        if not (a or b) or not n or n in ',.;:?!)': return vis + n
        k = vis.find(IT0)
        return (vis[:k] + ' ' + vis[k:] if k >= 0 else vis + ' ') + n
    s = re.sub('( ?)(' + T + '+)( ?)(.?)', ws, s, flags=re.S)
    s = re.sub(' +', ' ', s)
    # a word broken across a 1695 page ("con-<3>cluded", "Spani-<60>ards" between italics): the hyphen goes, the page mark stays
    s = re.sub('(\\w)([\x01\x02]*)-([\x01\x02\ue000-\uf8ff]+)(?=[a-z])', lambda m: m.group(1) + m.group(2) + m.group(3)
               if any(c in TOK for c in m.group(3)) and all(TOK[c][0] == 'page' for c in m.group(3) if c in TOK) else m.group(0), s)
    return s
def render(s):
    """A cleaned stream to (text, html, margin, dates, pages, paragraphs): offsets in text."""
    text, htm, margin, dates, pages = [], [], [], [], []
    it = False; pos = 0
    for ch in s:
        if ch in TOK:
            k, v = TOK[ch]
            if k == 'margin': margin.append({'at': pos, 'text': v})
            elif k == 'date': dates.append({'at': pos, 'text': v})
            elif k == 'page': pages.append({'at': pos, 'page': v})
            continue
        if ch == IT0: it = True; htm.append('<i>'); continue
        if ch == IT1: it = False; htm.append('</i>'); continue
        if ch == PARA:
            text.append('\n\n'); htm.append('</p><p>'); pos += 2; continue
        text.append(ch); htm.append(html.escape(ch, quote=False)); pos += 1
    t = ''.join(text); h = '<p>' + ''.join(htm) + '</p>'
    h = re.sub(r'<i>(\s*)</i>', r'\1', h); h = re.sub(r'</i>(\s*)<i>', r'\1', h)
    h = re.sub(r'<p>\s*', '<p>', h); h = re.sub(r'\s*</p>', '</p>', h); h = h.replace('<p></p>', '')
    # strip: shift offsets for leading whitespace
    lead = len(t) - len(t.lstrip())
    for L in (margin, dates, pages):
        for d in L: d['at'] = max(0, min(len(t.strip()), d['at'] - lead))
    return t.strip(), h, margin, dates, pages
def paragraphs(s):
    """Seidler's paragraphs joined unless the next one carries Crull's '+' (or opens a section)."""
    parts = s.split(PARA); out = [parts[0]]
    for p in parts[1:]:
        crull = any(TOK.get(c, ('',))[0] in ('plus', 'sec') for c in p[:200] if c in TOK) and any(
            TOK.get(c, ('',))[0] in ('plus', 'sec') for c in p if c in TOK)
        has_plus = any(TOK.get(c, ('',))[0] == 'plus' for c in p if c in TOK)
        if has_plus: out.append(PARA + p)
        elif re.sub(r'[\s\x01\x02]|[\ue000-\uf8ff]', '', p) == '': out.append(p)
        else: out.append(' ' + p)
    return ''.join(out)
units = []; log = []
def part(uid, title, xml, kind, chapter=None, german=None):
    s = clean(paragraphs(stream(xml)), log)
    t, h, mg, dt, pg = render(s)
    units.append({'id': uid, 'kind': kind, 'chapter': chapter, 'section': None, 'printed': None, 'title': title, 'german': german,
                  'text': t, 'html': h, 'margin': mg, 'dates': dt, 'pages': pg})
def span(start_pat, end_pat):
    i = re.search(start_pat, x).start(); j = re.search(end_pat, x[i + 1:]).start() + i + 1
    return x[i:j]
tit = span(r'<div type="originalcontent"[^>]*original_titlepage', r'<div type="dedication"')
part('Tit', 'Title page (London 1695)', tit, 'title')
ded = span(r'<div type="dedication"', r'<div type="preface"')
part('Ded', 'Crull\'s dedication to Charles, Duke of Shrewsbury', ded, 'dedication')
pre = span(r'<div type="preface"', r'id="lf1618_head_018"')
pre = pre[:pre.rfind('<div')]
part('Pref', 'The Preface to the Reader', re.sub(r'<head[^>]*>.*?</head>', '', pre, flags=re.S), 'preface', german='Vorrede')
chs = [m.start() for m in re.finditer(r'<div type="chapter"', x)]
end = x.index('<label id="lf1618_label_1137"')
chapters = []
for k, a in enumerate(chs):
    b = chs[k + 1] if k + 1 < len(chs) else end
    c = x[a:b]
    num = ROMAN[re.search(r'CHAPTER ([IVX]+)', c).group(1)]
    head = plain(re.search(r'<head[^>]*>(.*?)</head>', c, flags=re.S).group(1))
    head = re.sub('\u2018([^\u2018\u2019]*)\u2019\\s*\\[[^\\]]*\\]', r'\1', head)  # Seidler's 'Provinces' [Netherlands]
    head = re.sub(r' +([,.;:])', r'\1', re.sub(r'\s+', ' ', re.sub(r'\{[^{}]*\}|\[[^\[\]]*\]|[<>|]', '', head))).strip()
    chapters.append({'n': num, 'title': head, 'german': GERMAN.get(num)})
    c = re.sub(r'<label[^>]*>CHAPTER [IVX]+</label>|<head[^>]*>.*?</head>', '', c, flags=re.S)
    s = clean(paragraphs(stream(c)), log)
    secs = re.split('([\ue000-\uf8ff])', s)
    cur = {'printed': None, 'buf': ''}; out = []
    for piece in secs:
        if piece in TOK and TOK[piece][0] == 'sec':
            out.append(cur); cur = {'printed': TOK[piece][1], 'buf': ''}
        else: cur['buf'] += piece
    out.append(cur)
    for a, b in zip(out, out[1:]):  # notes, dates and page breaks after the last word of a section open the next one
        m = re.search('[\\s\x03\ue000-\uf8ff]*$', a['buf']); tail = m.group(0)
        if any(c in TOK for c in tail): a['buf'] = a['buf'][:m.start()]; b['buf'] = tail + b['buf']
    seen = collections.Counter()
    for sct in out:
        if not re.sub(r'[\s\x01\x02\x03]', '', ''.join(c for c in sct['buf'] if c not in TOK)):
            if any(c in TOK for c in sct['buf']): log.append('tokens before the first section of chapter %d dropped' % num)
            continue
        n = sct['printed'] or '0'
        seen[n] += 1
        uid = '%d.%s%s' % (num, n, '' if seen[n] == 1 else 'abcdef'[seen[n] - 1])
        t, h, mg, dt, pg = render(sct['buf'])
        units.append({'id': uid, 'kind': 'section', 'chapter': num, 'section': int(n), 'printed': sct['printed'],
                      'title': None, 'german': GERMAN.get(num), 'text': t, 'html': h, 'margin': mg, 'dates': dt, 'pages': pg})
last = None  # the 1695 page on which each section begins
for u in units:
    if u['kind'] != 'section': continue
    if u['pages'] and u['pages'][0]['at'] == 0: last = u['pages'][0]['page']
    u['page_start'] = last if last else '1'
    if u['pages']: last = u['pages'][-1]['page']
# --- check against EEBO-TCP A56253 (Crull 1695)
def words(s):
    s = unicodedata.normalize('NFD', s.replace('ſ', 's').lower())
    return re.findall(r'[a-z]+', ''.join(c for c in s if not unicodedata.combining(c)))
T = open(TCP, encoding='utf-8').read()
T = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', T)
T = re.sub(r'<note[^>]*>.*?</note>', ' ', T, flags=re.S)
T = re.sub(r'<gap[^>]*>.*?</gap>|<gap[^>]*/>', ' \u25a1 ', T, flags=re.S)
tdivs = {}
for m in re.finditer(r'<div n="(\d+)" type="chapter">(.*?)(?=<div n="\d+" type="chapter">|<div[^>]*type="index"|</body>)', T, flags=re.S):
    body = re.sub(r'<head[^>]*>.*?</head>', ' ', m.group(2), flags=re.S)
    tdivs[int(m.group(1))] = words(html.unescape(re.sub(r'<[^>]+>', ' ', body)))
diffs = []; stats = {}
for ch in chapters:
    ol = []
    for u in units:
        if u['chapter'] == ch['n']: ol += words(u['text'])
    tw = tdivs.get(ch['n'], [])
    sm = difflib.SequenceMatcher(None, ol, tw, autojunk=False)
    same = sum(b.size for b in sm.get_matching_blocks())
    stats[ch['n']] = {'oll_words': len(ol), 'tcp_words': len(tw), 'shared': same}
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == 'equal': continue
        diffs.append({'chapter': ch['n'], 'op': op, 'oll': ' '.join(ol[a1:a2]), 'tcp': ' '.join(tw[b1:b2]),
                      'context': ' '.join(ol[max(0, a1 - 6):a1])})
real = [d for d in diffs if not (d['op'] == 'replace' and set(d['tcp'].split()) <= {'\u25a1'}) and d['tcp'] != '\u25a1']
res = {'source': {'oll': 'https://oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/2594/Pufendorf_1618.xml',
                  'edition': 'Samuel Pufendorf, An Introduction to the History of the Principal Kingdoms and States of Europe, translated by '
                             'Jodocus Crull (1695), edited by Michael J. Seidler (Indianapolis: Liberty Fund, 2013)',
                  'copy_text': 'London: M. Gilliflower and T. Newborough, 1695', 'check': 'EEBO-TCP A56253 (Wing P4177)',
                  'script': 'tools/transcription/pei_english.py'},
       'notes': ['Offsets (margin, dates, pages) count characters of "text"; paragraphs are separated by a blank line.',
                 'margin: Crull\'s shoulder notes; dates: his marginal dates, which Seidler set into the text; pages: the 1695 page that begins there ("r275" = the second p. 275 of the repeated sequence).',
                 'Seidler\'s footnotes, bracketed insertions and {omissions} are left out; Crull\'s <additions> and |changes| are kept without the marks.',
                 'Chapter XIII (Sweden) has no counterpart in the German editions of 1682-1684.'],
       'chapters': chapters, 'units': units,
       'check_tcp': {'by_chapter': stats, 'differences': len(diffs), 'differences_not_gaps': len(real)}}
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
json.dump(real, open(os.path.join(W, 'english_tcp_diff.json'), 'w'), ensure_ascii=False, indent=0)
print('units', len(units), collections.Counter(u['kind'] for u in units))
print('sections by chapter', {c['n']: sum(1 for u in units if u['chapter'] == c['n']) for c in chapters})
print('margin', sum(len(u['margin']) for u in units), 'dates', sum(len(u['dates']) for u in units), 'pages', sum(len(u['pages']) for u in units),
      'paragraphs', sum(u['text'].count('\n\n') + 1 for u in units))
print('cleanup log', collections.Counter(log))
print('TCP check', stats)
print('differences', len(diffs), 'not TCP gaps', len(real))
