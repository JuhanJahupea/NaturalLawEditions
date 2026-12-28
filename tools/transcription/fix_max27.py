# fix_max27.py [--write]: rule fixes for the transcription of Maxwell's English Cumberland (London 1727; MAX27; work/tr/MAX27).
# Without --write it lists the changes. Run once after the readers; a second run finds nothing to change.
#  - a word broken at the foot of a page is joined on the page where it begins (the reader of the next page sometimes wrote it whole)
#  - the printer repeats an opening quotation mark at the start of every line of a quotation: a mark inside an open quotation goes when
#    a lower-case letter follows it, and on scans 560-575, whose reader kept them all, every one goes; a hyphen before one is a line break
#  - italics left open at the foot of a page are closed there and opened again on the next page
#  - single fixes listed in FIXES
#  - a catchword the reader also set at the end of the last body line, when the next page begins with it: the word goes from the body
#    (added 2026-12-24: 23 pages, each checked against the archive.org OCR of the page, whose last text line ends before the word)
import os, re, sys, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK, ROOT
WRITE = '--write' in sys.argv
P = {int(os.path.basename(f)[1:5]): json.load(open(f)) for f in sorted(glob.glob(WORK + '/tr/MAX27/s*.json'))}
OLD = {n: d['body'] for n, d in P.items()}
V = collections.Counter()
for f in glob.glob(ROOT + '/editions/*/layers/english.json'):
    V.update(re.findall(r"[A-Za-z]+", re.sub(r'<[^>]+>', '', open(f).read())))
for d in P.values(): V.update(re.findall(r"[A-Za-z]+", re.sub(r'<[^>]+>', '', d['body'])))
FIXES = [(429, '\n§. XX. I chuse', '\n<<§ 20>>\n§. XX. I chuse'), (441, 'affiliance', 'alliance'),
         (352, 'brisknefs', 'briskness'),   # long s read as f (2026-12-24)
         # the marks of doubt read again by Claude Opus on full-resolution crops (2026-12-28; tools/transcription/cum_doubt_batch.py,
         # DOUBT_CHECK_PROMPT_CUM.md), with misreadings next to them that the reader reported and the main loop checked on the crops;
         # the marks on pp. 155-156 (scans 363-364), lost in a tear across the leaf, stay, except 'Know-[...]' (p. 156, 'ledge')
         (243, 'direct our [voluntary?] Actions', 'direct our voluntary Actions'),
         (243, 'our said [Adversaries?] as expresly [deny?].', 'our said Adversaries as expressly deny.'),
         (245, 'Cause of all [necessary?] Effects', 'Cause of all necessary Effects'),
         (260, 'arising from [...] Contemplations', 'arising from such Contemplations'),
         (260, 'the [Truth of?] <i>Moral', 'the Truth of <i>Moral'),
         (262, 'by a [like?] Necessity', 'by a like Necessity'),
         (263, 'Effects is [laid?] out', 'Effects is laid out'),
         (310, 'in [the same?] Circumstances [...] may', 'in like Circumstances justly may'),
         (310, 'at a great distance the [Costs?] thereof', 'at a great distance, the Causes thereof'),
         (331, "miserably afflict'd with", 'miserably afflicted with'),   # Maxwell's pp. 127-128, read again whole
         (331, 'to the Cherisher of the Passion', 'to the Cherisher of the Passion.'),
         (352, '<i>more [quickly?]</i>', '<i>more quickly</i>'),
         (364, '<i>Know-</i>[...] of the Laws', '<i>Knowledge</i> of the Laws'),
         (383, 'and [...] proper to [...] to the Perceptions', 'and they are proportionable to the Perceptions'),
         (383, 'give six of the former [...] and one.', 'give six of the former net and true.'),
         (416, 'endeavours to [their?] own', 'endeavours to their own'),
         (416, 'the [pro?]<i>ductive', 'the <i>productive'),
         (420, 'But the [prosecution?] of', 'But the prosecution of'),
         (425, '<i>§.</i> 1[?].)', '<i>§.</i> 10.)'),
         (426, 'Benevolence, that by arrogating', 'Benevolence, than by arrogating'),
         (426, 'to [iterate?] the consequence', 'to foresee the consequence'),
         (426, "compar'd,</i> than in a <i>few", "compar'd,</i> than if a <i>few"),
         (427, "more safety [claim'd?], because", "more safety injoin'd, because"),
         (470, 'the very [laws?] and <i>regular Truths</i>', 'the very long and <i>regular Train</i>'),
         (528, 'particular Manner [...] and [...] him upon', 'particular Manner serve and represent him upon'),
         (536, 'Title of [Honestas?] laudable', 'Title of [Honestas] laudable'),   # the brackets are printed
         (550, 'they are [evident?] from', 'they are evident from'),
         (555, 'Men;” and [word?] “The Welfare', 'Men;” and because “The Welfare'),
         (574, 'That they are [most?] harmless</i>', 'That they are wholly lawless</i>')]
ALLQ = set(range(560, 576))
log = []
for n, a, b in FIXES:
    if a in P[n]['body'] and b not in P[n]['body']: P[n]['body'] = P[n]['body'].replace(a, b); log.append((n, 'fix', a.strip()))
for n in P: P[n]['body'] = P[n]['body'].replace('&amp;', '&')
# words broken at the foot of a page
for n in sorted(P):
    if n + 1 not in P: continue
    b = P[n]['body'].rstrip(); m = re.search(r'([A-Za-z]+)-(</i>)?$', b)
    if not m: continue
    nb = P[n + 1]['body']; nm = re.match(r"(<i>)?([A-Za-z][A-Za-z']*)(</i>)?", nb)
    if not nm: log.append((n, 'hyphen left', m.group(0))); continue
    frag, tok = m.group(1), nm.group(2)
    if frag in ('Self',): word = frag + '-' + tok
    elif tok.lower().startswith(frag.lower()) and (frag + tok).lower() not in V: word = tok
    else:
        k = max([k for k in range(1, min(len(frag), len(tok)) + 1) if frag[-k:].lower() == tok[:k].lower()] or [0])
        word = frag[:-k] + tok if k and (frag + tok) not in V else frag + tok
    it = bool(m.group(2)) or bool(nm.group(1) and nm.group(3))
    P[n]['body'] = b[:m.start(1)] + word + ('</i>' if m.group(2) or (nm.group(1) and nm.group(3) and '<i>' in b[m.start(1) - 3:m.start(1)]) else '')
    rest = nb[nm.end():]
    P[n + 1]['body'] = rest.lstrip() if not (nm.group(1) and not nm.group(3)) else '<i>' + rest.lstrip()
    log.append((n, 'join', frag + '-|' + tok + ' -> ' + word))
# repeated opening quotation marks
depth = 0
for n in sorted(P):
    b = P[n]['body']; out = []; i = 0
    for m in re.finditer(r'[“”]', b):
        out.append(b[i:m.start()]); i = m.end()
        if m.group() == '”': depth = 0; out.append('”'); continue
        nxt = b[m.end():m.end() + 6]
        if depth and (n in ALLQ or re.match(r'\s*(<i>)?[a-z]', nxt)):
            prev = ''.join(out)
            h = re.search(r'([A-Za-z]+)-(</i>)?$', prev); w = re.match(r'(<i>)?([a-z]+)', b[m.end():])
            if h and w:
                if (h.group(1) + w.group(2)) in V and h.group(1) != 'Self':
                    out = [prev[:h.end(1)] + (h.group(2) or '')]
                    if w.group(1): i += 3
                    if h.group(2) and w.group(1): out = [prev[:h.end(1)]]
            elif b[m.end():m.end() + 1] == ' ': i += 1
            log.append((n, 'quote', b[max(0, m.start() - 12):m.end() + 8].replace('\n', '/')))
            continue
        depth = 1; out.append('“')
    out.append(b[i:]); P[n]['body'] = ''.join(out)
# italics open at the foot of a page, or closed at the head of the next
for n in sorted(P):
    b = P[n]['body']; d = 0; lead = False
    for t in re.findall(r'</?i>', b):
        if t == '<i>': d += 1
        elif d: d -= 1
        else: lead = True
    if lead and not re.match(r'(<<[^>]+>>\n)*<i>', b):
        P[n]['body'] = '<i>' + b; log.append((n, 'italic opened', b[:20]))
    if d > 0: P[n]['body'] = P[n]['body'].rstrip() + '</i>'; log.append((n, 'italic closed', b[-20:]))
# a catchword also set at the end of the last body line
plain = lambda x: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x)).strip()
for n in sorted(P):
    c = plain(P[n].get('catch') or '')
    if not c or n + 1 not in P or not plain(P[n + 1]['body']).startswith(c): continue
    b = P[n]['body'].rstrip(); last = b.split('\n')[-1]
    if plain(last) == c or not plain(last).endswith(' ' + c): continue
    k = len(b)          # cut the catchword's letters from the end, with the tags around them
    for ch_ in reversed(c.replace(' ', '')):
        while b[k - 1] in ' \n' or b[k - 1] == '>':
            if b[k - 1] == '>': k = b.rindex('<', 0, k)
            else: k -= 1
        assert b[k - 1] == ch_, (n, c, b[-40:]); k -= 1
    head, tail = b[:k].rstrip(), b[k:]
    tags = ''.join(re.findall(r'</i>', tail)) if head.count('<i>') > head.count('</i>') else ''
    P[n]['body'] = head + tags; log.append((n, 'catchword in body', c))
ch = [n for n in P if P[n]['body'] != OLD[n]]
for x in log: print(*x)
print(len(ch), 'pages changed')
if WRITE:
    for n in ch: json.dump(P[n], open(WORK + '/tr/MAX27/s%04d.json' % n, 'w'), ensure_ascii=False, indent=1)
