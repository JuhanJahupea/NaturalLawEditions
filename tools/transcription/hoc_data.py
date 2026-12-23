# hoc_data.py [key ...]: the data.json of the four editions of rank 41 (Hutcheson, Correspondence and Occasional Writings; plan:
# editions/hutcheson-laughter-1729/provenance/PLAN.md) from the page transcription (work/hutcheson_occasional/tr/<VOL>/s<NNNN>.json,
# after the second reading). Keys: lau (hutcheson-laughter-1729: HLC29 scan 1 and 85-115), fab (hutcheson-fable-1729: HLC29 scan 1
# and 378-415), bur (hutcheson-burnet-letters-1735: HBL35 1-93), pat (hutcheson-patronages-1735: HCP35 1, 3-24). Writes
# work/hutcheson_occasional/<key>/data.json (sections, titles) for tools/convert_hutcheson_occasional.py, and journal.json for
# lau and fab: the Dublin Weekly Journal's text of the same letters (HDJ25), paragraph by paragraph, for the variants layer
# (tools/transcription/hoc_variants.py). Run with python3 -I.
#  - SETTLE: the marks of doubt the readers left, settled. HLC29 scans 95, 97, 99, 107: the crop of hoc_crop.py had cut off the
#    line ends (a fold of the film split the type into two bands); the readers marked the lost letters [...] or guessed them
#    [word?]. The pages were cut again whole and the lines read on the new images by Claude Opus (2026-12-23); p. 87 (scan 95)
#    also on the 1734 reissue (img/L34/p0089.jpg, the same sheets). HBL35 scans 67, 68, 74, 76: the film loses letters in the
#    gutter; the readers' guesses [word?] all agree with the Glasgow print of 1772 (hoc_collate.py) and are kept. Two stops
#    lost there are supplied (scan 68: "End.'" and "happy.'"). The title page of HBL35 loses the printer's first name and the
#    first letters of "(Price": the name stays lost ([...]), "(Price" is supplied.
#  - Reading text: long s as s (the readers write s); line-end hyphens joined (kept where the second part begins with a capital,
#    as Self-Love, or where the same compound stands with its hyphen inside a line elsewhere in these prints); the quotation
#    marks the print repeats at the line starts of a quotation dropped; no space after an opening or before a closing quotation
#    mark; the space the print sets before ; : ? ! removed (the printer's spacing: the collection's other English texts do not
#    keep it). Spelling, capitals, italics, misprints and the other punctuation as printed. A word divided at a page break is
#    joined and the break follows it.
#  - Units: the paragraphs of each paper, letter or piece; a paragraph under 300 characters joins the next (at the end of a
#    piece, the one before). The heading lines of a paper or letter (number and date, address, motto, salutation) and the
#    subscription and signature at its end are paragraphs of its first and last unit. Footnotes go with the unit that holds
#    their call; the call stays in the text. "FINIS." is left out.
#  - Ids: lau and fab: Tit (the title page of the Collection, vol. I), N.<paper>.<n> (papers 10-12, 45-47); bur: Tit, Pref.<n>
#    (Burnet's preface), L.<letter>.<n> (letters 1-8), PS.<n> (Burnet's postscript); pat: Tit, E.<n>.
import collections, glob, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'hutcheson_occasional')
IA = {'HLC29': 'bim_eighteenth-century_a-collection-of-letters-_arbuckle-james_1729_1',
      'HBL35': 'bim_eighteenth-century_letters-between-the-late_burnet-gilbert_1735',
      'HCP35': 'bim_eighteenth-century_considerations-on-patron_hutcheson-francis_1735',
      'HDJ25': 'dublinweeklyjou00unkngoog'}
LINK = 'https://archive.org/details/%s/page/n%d/mode/1up'
KEYS = {'lau': ('hutcheson-laughter-1729', 'HLC29', [1] + list(range(85, 116)), 'HDJ25', range(311, 415)),
        'fab': ('hutcheson-fable-1729', 'HLC29', [1] + list(range(378, 416)), 'HDJ25', range(1711, 1816)),
        'bur': ('hutcheson-burnet-letters-1735', 'HBL35', list(range(1, 94)), None, None),
        'pat': ('hutcheson-patronages-1735', 'HCP35', [1] + list(range(3, 25)), None, None)}

# ---------- the marks of doubt settled: (VOL, scan) -> {line index, counted from 0: the line as read} ----------
SETTLE = {
    ('HLC29', 95): {6: '<i>Jungere si velit, & varias inducere plumas</i>', 7: '<i>Undique collatis membris, ut turpiter atrum</i>',
                    10: 'HOR.', 13: 'IN my former Letter, I attempted', 14: "to shew that Mr. <i>Hobbes</i>'s Account",
                    15: 'of <i>Laughter</i> was not just. I shall', 16: 'now endeavour to discover some',
                    17: 'other Ground of that <i>Sensation</i>,', 18: '<i>Action</i>, <i>Passion</i>, or <i>Affection</i>, I know not',
                    19: 'which of them a Philosopher would call it.', 21: 'THE ingenious Mr. <i>Addison</i>, in his Trea-',
                    22: 'tise of <i>The Pleasures of the Imagination</i>, has', 23: "justly observ'd many sublimer Sensations than",
                    24: "those commonly mention'd among Philoso-", 25: 'phers: He observes particularly, that we re-',
                    26: 'ceive Sensations of Pleasure from those Objects', 27: 'which are <i>great</i>, <i>new</i>, or <i>beautiful</i>; and on',
                    28: 'the contrary, that Objects which are more', 29: '<i>narrow</i> and <i>confined</i>, or <i>deformed</i>, and <i>irre-</i>'},
    ('HLC29', 97): {0: 'the common Emblem of <i>Stupidity</i> and <i>Sloth</i>,', 1: 'a Swine of <i>selfish Luxury</i>; an Eagle of a',
                    2: '<i>great Genius</i> ; a Lion of <i>Intrepidity</i> ; an', 3: 'Ant or Bee of <i>low Industry</i>, and <i>prudent Oe-</i>',
                    4: '<i>conomy</i>. Some inanimate Objects have in', 5: 'like manner some accessary Ideas of <i>Mean-</i>',
                    6: '<i>ness</i>, either for some natural Reason, or oftner', 9: 'NOW, the same ingenious Author observes,',
                    10: 'in the <i>Spectator</i> Vol. I. No 62. that what we', 11: 'call a <i>great Genius</i>, such as becomes a he-',
                    12: 'roick Poet, gives us Pleasure by filling the', 13: 'Mind with <i>great</i> Conceptions ; and therefore',
                    14: 'they bring most of their Similitudes and Me-', 15: 'taphors from Objects of Dignity and Gran-',
                    16: 'deur, where the Resemblance is generally', 17: 'very obvious. This is not usually called',
                    18: '<i>Wit</i>, but something nobler. What we call', 19: 'grave <i>Wit</i>, consists in bringing such resembling',
                    20: 'Ideas together, as one could scarce have', 21: 'imagined had so exact a Relation to each o-',
                    22: "ther ; or when the Resemblance is carry'd on", 23: "thro' many more Particulars than we could",
                    24: 'have at first expected: And this therefore', 25: 'gives the Pleasure of <i>Surprize</i>. In this <i>se-</i>',
                    26: '<i>rious Wit</i>, tho we are not solicitous about', 27: 'the <i>Grandeur</i> of the Images, we must still',
                    28: 'beware of bringing in Ideas of <i>Baseness</i> or', 29: '<i>Deformity</i>, unless we are studying to repre-',
                    30: 'sent an Object as base and deformed. Now', 31: 'this sort of <i>Wit</i> is seldom apt to move <i>Laugh-</i>'},
    ('HLC29', 99): {0: '<i>genes Laertius</i> supply abundance of Instan-', 1: 'ces. Our late <i>Burlesque</i> Writers derive a',
                    2: 'great part of their Pleasantry from their in-', 3: 'troducing, on the most trifling Occasions,',
                    4: '<i>Allusions</i> to some of the bold Schemes, or', 5: 'Figures, or Sentences of the great Poets, up-',
                    6: 'on the most solemn Subjects. <i>Hudibras</i> and', 7: '<i>Don Quixote</i> will supply one with Instances',
                    8: 'of this in almost every Page. It were to be', 9: 'wished that the Boldness of our Age had ne-',
                    10: "ver carry'd their ludicrous Allusions to yet", 11: 'more venerable Writings. We know that',
                    12: 'Allusions to the Phrases of <i>holy Writ</i> have', 13: 'obtained to some Gentlemen a Character of',
                    14: "<i>Wit</i>, and often furnish'd <i>Laughter</i> to their", 15: 'Hearers, when their Imaginations have been',
                    16: 'too barren to give any other Entertainment.', 17: 'But I appeal to the Religious themselves, if',
                    18: 'these Allusions are not apt to move <i>Laughter</i>,', 19: 'unless a more strong Affection of the Mind,',
                    20: 'a <i>religious Horror</i> at the Profanity of such', 21: 'Allusions, prevents their allowing themselves',
                    22: 'the Liberty of <i>laughing</i> at them. Now in', 23: 'this Affair I fansy any one will acknowledge',
                    24: 'that an Opinion of Superiority is not at all', 27: 'AGAIN, any little Accident to which we',
                    28: 'have joined the Idea of <i>Meanness</i>, befalling', 29: 'a Person of great Gravity, Ability, Dignity,',
                    30: 'is a matter of <i>Laughter</i>, for the very same', 31: 'reason ; thus the strange Contortions of the',
                    32: 'Body in a Fall, the dirtying of a decent Dress,', 33: 'the natural Functions which we study to con-'},
    ('HLC29', 107): {2: 'accompanied with <i>Wisdom</i>. All their Art', 19: 'WHEN any Object either good or evil is',
                     21: 'our Passions, or an <i>Enthusiastick Admiration</i>,'},
    ('HBL35', 1): {23: 'Printed by [...] WILKINS in <i>Lombard-Street</i>, 1735.', 24: '(Price One Shilling.)'},
    ('HBL35', 68): {26: "upon is, ‘ Because the <i>End is a reasonable End</i>.’", 29: "is, ‘ <i>That it is best, that all should be happy</i>.’"},
    # not a doubt: the print repeats the quotation mark at the line start after the quotation has closed ("End?' In which I agree
    # with him / ' and ARISTOTLE"); the reading text drops it, as it drops the marks inside a quotation
    ('HBL35', 67): {1: 'and ARISTOTLE: * But the very Point in'},
    # a type that did not print: the image shows "Sco land" with the space of a t (checked 2026-12-23)
    ('HCP35', 18): {23: 'Where one makes more in <i>Scotland</i>, I believe'},
}
GUESS = re.compile(r'\[([^\[\]]*?)\?\]')   # [word?]: the reader's guess, kept


def settled(vol, p):
    L = p.get('body', '').split('\n'); fix = SETTLE.get((vol, p['scan']), {})
    for k, v in fix.items(): L[k] = v
    if vol in ('HLC29', 'HBL35') and (vol != 'HBL35' or p['scan'] in (67, 68, 74, 76)):
        L = [GUESS.sub(r'\1', x) for x in L]
    if vol == 'HLC29': L = [x.replace('172 5/6', '1725/6') for x in L]   # the year of Nos 45-47: 172 and a small 5 over 6
    return '\n'.join(L)


def pages(vol, scans=None):
    out = []
    for f in sorted(glob.glob(os.path.join(D, 'tr', vol, 's*.json'))):
        p = json.load(open(f, encoding='utf-8'))
        if scans is not None and p['scan'] not in scans: continue
        p = dict(p); p['body'] = settled(vol, p); out.append(p)
    if vol == 'HDJ25':   # clip 1801 spans both columns of p. 188: lines 1-25 head the left column (then 1802, 1803), the rest heads
        # the right one (then 1804, 1805), as the transcriber's note on the scan says; the second part is read after 1803, as scan 1806
        for i, p in enumerate(out):
            if p['scan'] != 1801: continue
            L = p['body'].split('\n'); k = next(j for j, l in enumerate(L) if 'first Sentence is,' in l) + 1
            assert next(l for l in L[k:] if not l.startswith('<<')).startswith('Presently')
            out[i] = dict(p, body='\n'.join(L[:k]))
            j = next(j for j, q in enumerate(out) if q['scan'] == 1803) + 1
            out.insert(j, dict(p, body='\n'.join(L[k:]), scan=1806, notes=[]))
            break
    return out


def printed(vol, p):
    s = p['scan']; pg = (p.get('page') or '').strip()
    if vol == 'HDJ25': return pg
    if pg: return pg
    if vol == 'HCP35': return '[%d]' % s if s < 3 else str(s)
    if s == 1: return '[i]'
    if vol == 'HBL35' and 3 <= s <= 8: return ['iii', 'iv', 'v', 'vi', 'vii', 'viii'][s - 3]
    return str(s - 8)


DJPAGE = {31: 37, 32: 38, 35: 41, 36: 42, 39: 45, 40: 46, 41: 47, 171: 179, 172: 180, 173: 181, 175: 183, 176: 184, 177: 185, 179: 187, 180: 188, 181: 189}


def leaf(vol, scan): return scan // 10 if vol == 'HDJ25' else scan - 1


def page_rec(vol, scan, pr):
    if vol == 'HDJ25': pr = str(DJPAGE[scan // 10])
    return {'vol': vol, 'scan': scan, 'printed': pr, 'leaf': leaf(vol, scan), 'z': LINK % (IA[vol], leaf(vol, scan))}


# ---------- the reading text ----------
SUBSCR = re.compile(r'^(?:<i>)?\s*(?:I am(?=[,\s]*(?:$|<|his\b|your\b|Sir\b|SIR\b))|Your\b|Yours\b|SIR, Your|His and Your)')
SIGN = re.compile(r'^(?:<i>)?[A-Z][A-Z. ]{2,}(?:</i>)?$')
SALUT = re.compile(r'^(?:<i>)?\s*S\s*I\s*R\s*,\s*(?:</i>)?$')
MARK = re.compile(r'\*+|†+|‡+|§+|\|\|')
HYPH = set()   # compounds the prints hyphenate inside a line
HYPH_LINE_END = {'other-hand'}   # a line-end hyphen kept: HBL35 scan 91 "other-/hand", which joined would give a non-word


def collect_hyph():
    for vol in ('HLC29', 'HBL35', 'HCP35', 'HDJ25'):
        for p in pages(vol):
            for ln in p['body'].split('\n'):
                for m in re.finditer(r'([A-Za-z]+)-([A-Za-z]+)', re.sub(r'</?i>', '', ln)):
                    if m.end() < len(re.sub(r'</?i>', '', ln)): HYPH.add((m.group(1) + '-' + m.group(2)).lower())


class Quotes:
    """The quotation marks the print repeats at the start of each line of a quotation."""
    total = 0

    def __init__(self): self.s = False; self.d = False

    def line(self, ln):
        m = re.match(r'^((?:<i>)?)\s*([‘“])\s*', ln)
        if m and ((m.group(2) == '‘' and self.s) or (m.group(2) == '“' and self.d)):
            ln = m.group(1) + ln[m.end():]; Quotes.total += 1
        t = re.sub(r'</?i>', '', ln)
        for k, c in enumerate(t):
            if c == '‘': self.s = True
            elif c == '“': self.d = True
            elif c == '”': self.d = False
            elif c == '’' and k and (t[k - 1] in '.,;:?!—-)' or k + 1 == len(t) or t[k + 1] in ' .,;:?!)'):
                if t[k - 1] in '.,;:?!—-)' or not re.search(r'(?:\bthro|\btho|\bo|\bne|\bt)$', t[:k]): self.s = False
        return ln


def pb_out_of_italics(h):
    out = []; d = 0
    for tok in re.split(r'(</?i>|<span class="pb"[^>]*>[^<]*</span>)', h):
        if tok == '<i>': d = 1
        elif tok == '</i>': d = 0
        elif tok.startswith('<span') and d: tok = '</i>' + tok + '<i>'
        out.append(tok)
    return ''.join(out)


def tidy(h):
    h = pb_out_of_italics(h)
    h = re.sub(r'\s+', ' ', h)
    h = re.sub(r'\s+([;:?!])', r'\1', h)                    # the printer's space before ; : ? !
    h = re.sub(r'([‘“])\s+', r'\1', h); h = re.sub(r'\s+([’”])(?=[\s.,;:?!)<]|$)', r'\1', h)
    h = re.sub(r'([‘“])(</i>)', r'\2\1', h)
    h = re.sub(r'<i>\s*</i>', '', h); h = re.sub(r'</i><i>', '', h); h = re.sub(r'</i>(\s+)<i>', r'\1', h)
    h = re.sub(r'<i>(\s+)', r'\1<i>', h); h = re.sub(r'(\s+)</i>', r'</i>\1', h)
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)((?:</?i>)*) +', r'\1\2', h)   # the break is followed by no space
    return h.strip()


def esc(s):
    parts = re.split(r'(</?i>)', s)
    return ''.join(p if p in ('<i>', '</i>') else html.escape(p) for p in parts)   # as the viewer's build escapes (' as &#x27;)


def flat_i(t):
    out, d, k = [], 0, 0
    for m in re.finditer(r'</?i>', t):
        out.append(t[k:m.start()]); k = m.end()
        if m.group() == '<i>' and d == 0: out.append('<i>'); d = 1
        elif m.group() == '</i>' and d == 1: out.append('</i>'); d = 0
    return ''.join(out) + t[k:] + ('</i>' if d else '')


PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'


def join(lines, vol):
    """lines: [(text, scan, printed)] of one paragraph -> html with the page breaks; a word divided at a line end is joined."""
    out = ''; pend = None; prev_scan = None
    for text, scan, pr in lines:
        text = text.strip()
        brk = PB % (vol, scan, pr) if prev_scan is not None and scan != prev_scan else None
        prev_scan = scan
        m = re.search(r'([A-Za-zæœÆŒ]+)-(</i>)?$', out)
        w = re.match(r'^(<i>)?([A-Za-zæœÆŒ]+)(.*)$', text)
        if m and w:
            left, right = m.group(1), w.group(2)
            if (right[0].isupper() and not (left.isupper() and right.isupper())) or (left + '-' + right).lower() in HYPH | HYPH_LINE_END: word = left + '-' + right
            else: word = left + right
            lt, rt = m.group(2), w.group(1)   # italics either side of the break
            if lt and rt: joined = word
            elif lt: joined = word + '</i>'       # the italic part ends after the word
            elif rt: joined = word + '<i>'
            else: joined = word
            rest = w.group(3)
            if rest.startswith('</i>') and lt and rt: joined += '</i>'; rest = rest[4:]
            mp = re.match(r"^(?:</i>)?[.,;:?!)’”']+", rest)   # the stops after the word go before the break
            if brk and mp and not (mp.group(0).startswith('</i>') and not (lt and rt)): joined += mp.group(0); rest = rest[mp.end():]
            if brk and rest[:1].isspace(): out = out[:m.start()] + joined + ' ' + brk + rest.lstrip()   # the break after the word
            else: out = out[:m.start()] + joined + (brk or '') + rest
            continue
        if brk: out = out.rstrip() + ' ' + brk
        out = (out + ' ' + text) if out and not out.endswith(' ') and not out.endswith('</span>') else out + text
    return out


def finish(h):
    h = flat_i(esc(h)) if '<span' not in h else flat_pb(h)
    return tidy(h)


def flat_pb(h):   # escape the text but keep the page-break spans
    parts = re.split(r'(<span class="pb"[^>]*>[^<]*</span>)', h)
    return flat_i(''.join(p if p.startswith('<span') else esc(p) for p in parts))


# ---------- a volume to paragraphs ----------
def paragraphs(vol, scans, quotes_reset=True):
    """[(piece, kind, [(text, scan, printed)], [notes])]: kind 'head' (heading lines of a piece), 'text', 'sub' (subscription),
    'title' (the title page), 'divhead' (a heading that names a division: PREFACE, POSTSCRIPT, the half-title, TEXT)."""
    P = pages(vol, set(scans))
    out = []; piece = None; kind = None; cur = None; Q = Quotes(); notes_page = {}; problems = []

    def new(k):
        nonlocal cur
        cur = [piece, k, [], []]; out.append(cur)
    # the text lines left before the end of each piece (the next <<NO>>, <<LETTER>> or <<POSTSCRIPT>>, or the end): a subscription
    # or a signature stands in the last four lines
    flat = [(p['scan'], k) for p in P if p.get('kind') not in ('blank', 'other', 'title') for k, ln in enumerate(p['body'].split('\n'))]
    body = {p['scan']: p['body'].split('\n') for p in P}
    left = {}; n = 0
    for sc, k in reversed(flat):
        st = body[sc][k].strip()
        if re.match(r'<<(NO|LETTER|POSTSCRIPT|TEXT)\b', st): n = 0
        elif st and not st.startswith('<<') and not re.fullmatch(r'(?:<i>)?FINIS\.?(?:</i>)?', st): n += 1
        left[(sc, k)] = n
    for p in P:
        if p.get('kind') in ('blank', 'other'): continue
        s = p['scan']; pr = printed(vol, p)
        notes = list(p.get('notes') or []); used = [False] * len(notes)
        lines = p['body'].split('\n')
        if p.get('kind') == 'title':
            piece = 'Tit'; new('title')
            for ln in lines:
                if ln.startswith('<<'):
                    continue
                cur[2].append((ln, s, pr)); new('title')
            out[:] = [x for x in out if x[2]]
            continue
        for li, ln in enumerate(lines):
            st = ln.strip()
            m = re.match(r'^<<([A-Z]+)(?: (\d+))?>>$', st)
            if m:
                k, n = m.group(1), m.group(2)
                if k == 'NO': piece = 'N.%s' % n; Q = Quotes(); new('head')
                elif k == 'LETTER': piece = 'L.%s' % n; Q = Quotes(); new('head')
                elif k == 'PREFACE': piece = 'Pref'; Q = Quotes(); new('divhead')
                elif k == 'POSTSCRIPT': piece = 'PS'; Q = Quotes(); new('divhead')
                elif k == 'TEXT': piece = 'E'; Q = Quotes(); new('divhead')
                elif k == 'H':
                    if piece is None or (vol == 'HBL35' and s == 9 and piece == 'Pref'): piece = 'Lhead'; new('divhead')
                    elif cur and cur[1] in ('head', 'divhead') and not cur[2]: pass
                    else: new('head')
                elif k == 'P': new('text')
                continue
            if not st: continue
            if re.fullmatch(r'(?:<i>)?FINIS\.?(?:</i>)?', st): continue
            if piece is None: piece = 'Lhead'; new('divhead')
            ln = Q.line(st); end = left[(s, li)] <= 4
            if SALUT.match(ln) and cur[1] == 'head': new('head')
            elif end and cur[1] in ('text', 'sub') and (SUBSCR.match(ln) or SIGN.match(ln)): new('sub')
            elif end and cur[1] == 'text':
                mm = re.search(r'(?<=[.!?] )I am,\s*$', ln)
                if mm: cur[2].append((ln[:mm.start()].rstrip(), s, pr)); new('sub'); ln = ln[mm.start():]
            cur[2].append((ln, s, pr))
            for i, nt in enumerate(notes):
                if used[i] or not nt.get('mark'): continue
                if nt['mark'] in MARK.findall(re.sub(r'</?i>', '', ln)):
                    cur[3].append(nt); used[i] = True
        for i, nt in enumerate(notes):
            if used[i]: continue
            if not nt.get('mark'):   # continued from the page before
                last = next((x for x in reversed(out) if x[3]), None)
                if last: last[3][-1] = dict(last[3][-1], text=last[3][-1]['text'] + '\n' + nt['text']); continue
            problems.append('%s scan %d: note %r without its call' % (vol, s, nt.get('mark')))
    out = [x for x in out if x[2]]
    return out, problems


def note_html(t):
    lines = t.split('\n'); Q = Quotes()
    return finish(join([(Q.line(l), 0, '') for l in lines], ''))


# the titles of the divisions, papers and letters; the writer of each piece of the Burnet print (the title page names Burnet and
# "Mr. Hutchinson"; Burnet's preface says the letters signed PHILARETUS are his; the first letter, signed PHILOPATRIS, names
# no writer)
TITLES = {
    'lau': {'N.10': 'No 10. Saturday, June 5, 1725. To Hibernicus', 'N.11': 'No 11. Saturday, June 12, 1725. To the Author of the Dublin Journal',
            'N.12': 'No 12. Saturday, June 19, 1725. To the Author of the Dublin Journal'},
    'fab': {'N.45': 'No 45. Saturday, February 4, 1725/6. To Hibernicus', 'N.46': 'No 46. Saturday, February 12, 1725/6. To Hibernicus',
            'N.47': 'No 47. Saturday, February 19, 1725/6. To Hibernicus'},
    'bur': {'Pref': 'Preface (Burnet)', 'L': 'Letters between the late Mr. Gilbert Burnet, and Mr. Hutchinson',
            'L.1': '1. Philopatris to Britannicus (the writer is not named)', 'L.2': '2. Burnet (Philaretus) to Britannicus',
            'L.3': '3. Hutcheson (Philanthropus) to Britannicus', 'L.4': '4. Burnet (Philaretus) to Britannicus',
            'L.5': '5. Burnet (Philaretus) to Britannicus', 'L.6': '6. Hutcheson (Philanthropus) to Britannicus',
            'L.7': '7. Burnet (Philaretus) to Britannicus', 'L.8': '8. Burnet (Philaretus) to Britannicus',
            'PS': 'Postscript concerning the Meaning, and different Acceptations of the Words Good and Evil (Burnet)'},
    'pat': {'E': 'Considerations on Patronages, &c.'},
}
SIGNED = {'L.1': 'PHILOPATRIS', 'L.2': 'PHILARETUS', 'L.3': 'PHILANTHROPUS', 'L.4': 'PHILARETUS', 'L.5': 'PHILARETUS', 'L.6': 'PHILANTHROPUS',
          'L.7': 'PHILARETUS', 'L.8': 'PHILARETUS'}


def build(key):
    ed, vol, scans, jvol, jscans = KEYS[key]
    Quotes.total = 0
    paras, problems = paragraphs(vol, scans); dropped = Quotes.total
    titles = {'Tit': 'Title page'}
    # headings that name a division: the text is the title; the lines are left out of the text
    sections = []; units = collections.OrderedDict()
    for piece, kind, lines, notes in paras:
        if kind == 'divhead':
            t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', html.unescape(finish(join(lines, vol))))).strip().rstrip('.')
            div = {'Lhead': 'L', 'Pref': 'Pref', 'PS': 'PS', 'E': 'E'}[piece]
            titles[div] = t; continue
        units.setdefault(piece, []).append((kind, lines, notes))
    for piece, plist in units.items():
        div = piece.split('.')[0]
        if piece == 'Tit':
            h = '<span class="para"></span>'.join(finish(join(l, vol)) for _, l, _ in plist)
            pg = []
            for _, l, _ in plist:
                for _, s, pr in l:
                    if not pg or pg[-1]['scan'] != s: pg.append(page_rec(vol, s, pr))
            sections.append({'id': 'Tit', 'book': 'Tit', 'chap': '0', 'para': '0', 'kind': 'title', 'html': h, 'notes': [], 'pages': pg, 'margin': '', 'citedBy': []})
            continue
        # group the paragraphs into units: under 300 characters joins the next
        groups = []; cur = []
        for kind, lines, notes in plist:
            cur.append((kind, lines, notes))
            plain = sum(len(re.sub(r'<[^>]+>', '', ' '.join(x[0] for x in l))) for _, l, _ in cur)
            if plain >= 300: groups.append(cur); cur = []
        if cur:
            if groups and sum(len(re.sub(r'<[^>]+>', '', ' '.join(x[0] for x in l))) for _, l, _ in cur) < 300: groups[-1].extend(cur)
            else: groups.append(cur)
        chap = piece.split('.')[1] if '.' in piece else '0'
        for n, g in enumerate(groups, 1):
            uid = '%s.%s.%d' % (div, chap, n) if '.' in piece else '%s.%d' % (div, n)
            hs = []; pg = []; nts = []; last = None
            for kind, lines, notes in g:
                first = lines[0][1]
                h = finish(join(lines, vol))
                if last is not None and first != last:   # the paragraph begins on a new page
                    h = PB % (vol, first, lines[0][2]) + h
                hs.append(h)
                for _, s, pr in lines:
                    if not pg or pg[-1]['scan'] != s: pg.append(page_rec(vol, s, pr))
                last = lines[-1][1]
                nts += [{'mark': nt['mark'], 'html': note_html(nt['text'])} for nt in notes]
            h = '<span class="para"></span>'.join(hs)
            sections.append({'id': uid, 'book': div, 'chap': chap, 'para': str(n), 'kind': 'section', 'html': h, 'notes': nts,
                             'pages': pg, 'margin': '', 'citedBy': []})
        if '.' in piece:   # the title of a paper or letter: its first heading lines
            head = [l for k, l, _ in plist if k == 'head']
            titles[piece] = '; '.join(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', html.unescape(finish(join(l, vol))))).strip() for l in head[:3])
    titles.update(TITLES[key])
    if key == 'bur':   # each letter's title names its writer: check it against the signature at the end of the letter
        for k, name in SIGNED.items():
            last = [x for x in sections if x['book'] == 'L' and x['chap'] == k.split('.')[1]][-1]
            assert last['html'].rstrip('.').endswith(name), (k, last['html'][-60:])
    return ed, sections, titles, problems, dropped


# The close of No XII stands at the head of clip 413 (the left column's lower half, p. 47), which the transcription did not take in
# (its other lines are news); read from the image work/hutcheson_occasional/img/HDJ25/p0413.jpg.
JOURNAL_TAIL = {'N.12': [('sub', ['<i>I am, Sir,</i>', '<i>Your very humble Servant,</i>', 'PHILOMEIDES.'], 413)]}


def journal(key):
    """The journal's text of the letters: [(paper, [paragraph html])], with the pages."""
    ed, vol, scans, jvol, jscans = KEYS[key]
    paras, problems = paragraphs(jvol, jscans)
    out = collections.OrderedDict()
    for piece, kind, lines, notes in paras:
        h = finish(join(lines, jvol))
        out.setdefault(piece, []).append({'kind': kind, 'html': h, 'scans': sorted({s for _, s, _ in lines}),
                                          'pages': sorted({DJPAGE[s // 10] for _, s, _ in lines}),
                                          'notes': [{'mark': nt['mark'], 'html': note_html(nt['text'])} for nt in notes]})
    for piece, add in JOURNAL_TAIL.items():
        if piece not in out: continue
        for kind, lines, scan in add:
            for l in lines: out[piece].append({'kind': kind, 'html': l, 'scans': [scan], 'pages': [DJPAGE[scan // 10]], 'notes': []})
    return out, problems


if __name__ == '__main__':
    collect_hyph()
    for key in (sys.argv[1:] or list(KEYS)):
        ed, S, T, problems, dropped = build(key)
        os.makedirs(os.path.join(D, key), exist_ok=True)
        json.dump({'sections': S, 'titles': T, 'rows': []}, open(os.path.join(D, key, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in S)
        left = sum(len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]<]*\?\]', x['html'])) for x in S)
        print('%-32s %3d units, %2d notes, length min/median/max %d/%d/%d; line-start quotation marks dropped %d; marks of doubt left %d'
              % (ed, len(S), sum(len(x['notes']) for x in S), LN[0], LN[len(LN) // 2], LN[-1], dropped, left), dict(collections.Counter(x['book'] for x in S)))
        for p in problems: print('  problem:', p)
        for k, v in T.items(): print('   ', k, '|', v[:120])
        if KEYS[key][3]:
            J, jp = journal(key)
            json.dump(J, open(os.path.join(D, key, 'journal.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('  journal:', {k: len(v) for k, v in J.items()}, jp)
