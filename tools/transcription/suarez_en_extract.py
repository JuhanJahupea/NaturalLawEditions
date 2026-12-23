# suarez_en_extract.py: the English of Suárez's Selections from Three Works from Liberty Fund's XML (Online Library of Liberty,
# title 2740, Suarez_Selections1639.xml): Francisco Suárez, Selections from Three Works, ed. Thomas Pink (Indianapolis: Liberty
# Fund, 2015), the translation of Gwladys L. Williams, Ammi Brown and John Waldron "with certain revisions by Henry Davis, S.J."
# (Carnegie Endowment, Classics of International Law, 1944), checked by Pink against the Corpus Hispanorum de Pace texts and
# Deuringer's De fide, "where necessary some silent corrections".
# Usage: python3 -I tools/transcription/suarez_en_extract.py [<xml>]   (default work/suarez_en/dl/Suarez_Selections1639.xml)
# Writes work/suarez_en/english.json (all units, with the log of what was taken out) and, for each edition,
# editions/<id>/provenance/english_carnegie.json (its units only), the input of the converters (tools/suarez_convert.py).
#
# Units, with the ids of the Latin (editions/<id>/text.json): the title page (Tit), the dedications (Ded.n, one a paragraph where
# the Latin has more than one), the De legibus preface (Pro.n, one a paragraph), Álvarez to the readers (Lect.n), "To the Gentle
# Reader" (BL.1), the introductions of books and disputations (<div>.0.n, one a paragraph, or cut at their § numbers where they
# have them: Book III), and the numbered paragraphs (§ n of a chapter or section: <div>.<chap>.<n>; Carnegie's numbers, bracketed
# where the Latin print has none). A § runs from its number to the next; the paragraphs inside it are kept as "\n".
# Where the English paragraphs of a preface or introduction do not match the Latin units one to one (the De legibus preface:
# 12 English paragraphs, 7 Latin units; the introductions of Books I, II, VII and of Disputation XVIII), the division is one
# record with "joint": true, the ids of its Latin units in "latin" and its paragraph starts in "paraStarts"; the aligner
# (suarez_en_align.py) divides its sentences among the units. Text before § 1 of a section is the unit <div>.<chap>.0, as in
# the Latin (De triplici virtute XIII.4 and XIII.6); where the Latin has no such unit, it is kept under "apart", not in "units".
# Taken out:
#  - Pink's introduction, the two notes on the translation, the contents, the bibliography and the index (not read).
#  - The page breaks of the Liberty Fund book (<pb>): kept apart as [offset, page] in "pagesLF"; "page" is the page where the
#    unit starts. No page marker stands in the text.
#  - Footnotes: the Carnegie translators' and reviser's notes (in square brackets, "—Tr.", "—Reviser") and Pink's notes (without
#    brackets) are left out. Kept: Suárez's own notes, which Pink marks "(This note was in Suárez's original.—Ed.)" or "(Suárez's
#    note ...—Ed.)", without that mark and without the bracketed comments of the translators (18: Defensio fidei 3, De triplici
#    virtute 15). They stand where their calls stand ("notes" [offset, text]).
#  - Square brackets. The translators set off in brackets what they add to Suárez (their Note on Translation: "Within the
#    parentheses, extensions and corrections have been added in square brackets"). Left out, brackets and words: (a) references
#    and corrections of references (chapter, verse, question, article, law, page numbers; "ibid.", "supra", "et seq."; a work's
#    title with a number), (b) "[. . .]", the marks of words a quotation leaves out, (c) the bracketed § numbers ("[7.]"), used
#    as unit starts. Kept, in their brackets: the words the translators supply for the sense ("so, too, does [the power of] every
#    legislator"). The English sentences are built on them and often do not parse without them; the brackets show that the Latin
#    has no word for them. A bracket of words with a reference after a dash keeps the words and loses the reference.
#    Every bracket is logged in work/suarez_en/brackets.tsv with its verdict.
#  - The italic subheadings that open a § or a paragraph: the translators' rendering of Suárez's side notes (the Latin margins).
#    Taken out of the text and kept as "heads" [offset, text].
#  - Suárez's own references, which the translators set in the text in parentheses (many of them from his side notes), stay in
#    the text.
#  - Two brackets without their pair in the XML ("(Bk. II, Chaps. xxii and xxiii])") are taken out.
#  - The translators' ". . ." stays as printed.
#  - Typography: small capitals in capitals; italics as plain text; the openers (the address) of the dedications and the trailer
#    "praise be to god" (the Latin LAVS DEO, which the edition leaves out) are left out; the dateline of the Defensio dedication
#    is kept (the Latin Ded.2 ends with it).
import collections, hashlib, json, os, re, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WORK, 'suarez_en', 'dl', 'Suarez_Selections1639.xml')
D = os.path.join(WORK, 'suarez_en')
X = open(SRC, encoding='utf-8').read()
X = re.sub(r'<!DOCTYPE[^>]*>', '', X)
X = X.replace('&ad;', 'A.D.').replace('&bc;', 'B.C.').replace('&archival;', '')
R = ET.fromstring(X)
DIVS = {d.get('id'): d for d in R.iter('div')}
NOTES = {n.get('id'): n for n in R.iter('note')}
STATS = collections.Counter(); WARN = []; BLOG = []; PRE = set()   # PRE: the <chapter>.0 units (text before § 1)

# private-use marks in the rendered strings
IT0, IT1 = '\ue010', '\ue011'          # italics
LB0, LB1 = '\ue020', '\ue021'          # a <label>
PB0, PB1 = '\ue030', '\ue031'          # a Liberty Fund page break
FN0, FN1 = '\ue040', '\ue041'          # a footnote call
KB0, KB1 = '\ue050', '\ue051'          # a bracket kept
PARA = '\ue060'                        # a paragraph break inside a unit
MARKS = re.compile('[\ue010\ue011]')

def tokens(el, out, st=()):
    """the inline content of an element as tokens: ('t', text, styles), ('pb', n), ('fn', id), ('lab', text)"""
    tag = el.tag
    if tag == 'note': return
    if tag == 'ref':
        if el.get('type') == 'footnote': out.append(('fn', el.get('target')))
        return
    if tag == 'pb': out.append(('pb', el.get('n'))); return
    if tag == 'label': out.append(('lab', ''.join(el.itertext()).strip())); return
    if tag == 'br': out.append(('t', ' ', st)); return
    s2 = st + ((el.get('rend'),) if tag == 'hi' else ())
    if el.text: out.append(('t', el.text, s2))
    for c in el:
        tokens(c, out, s2)
        if c.tail: out.append(('t', c.tail, s2))

def render(toks):
    out = []
    for tk in toks:
        if tk[0] == 't':
            t, st = tk[1], tk[2]
            if 'sc' in st: t = t.upper()
            if 'bold' in st and re.fullmatch(r'[ivx]+', t.strip()): t = t.upper()   # "i Corinthians", set in bold italic
            if 'ital' in st and t.strip(): t = IT0 + t + IT1
            out.append(t)
        elif tk[0] == 'pb': out.append(PB0 + tk[1] + PB1)
        elif tk[0] == 'fn': out.append(FN0 + tk[1] + FN1)
        elif tk[0] == 'lab': out.append(LB0 + tk[1] + LB1)
    s = ''.join(out)
    s = s.replace(IT1 + IT0, '')
    return s

# ---- brackets
REFW = (r'chaps?|Chaps?|Bks?|bks?|Book|qu|qq|arts?|Arts?|ad|dists?|Dist|cans?|Can|tits?|Tit|laws?|Law|§§?|nos?|Nos?|vv?|vols?|Vol|pp?|Pts?|pt|'
        r'Sects?|sects?|Disps?|disp|Lect|lect|cols?|Migne|P\.L|P\.G|ibid|Ibid|seq|supra|infra|cit|loc|op|Hom|Homily|Letters?|Ep|Epist|'
        r'Serm|Sermon|Tract|Tr|comment|consil|Dig|Digest|Code|Decretals|Decretum|Sext|Clem|Clementines|Extrav|Novels?|Institutes|'
        r'[Gg]loss|Tom|tom|fol|cap|lib|haeres|Sent|Sentences|Opusc|ch|Prob|q|dub|concl|controvers|par|ed|edition|n|word|nn|Rule|reg|'
        r'Reg|fols?|lines?|ll|note|notes|De|In|Ad|Super|Contra|Bull|bull|const|Constitution|chapter|chapters|section|sections|question|'
        r'questions|article|articles|book|books|Pars|pars|lex|leg|tit|rubr|Quaest|quaest|Summa|sess|Sess|Concil|Council|i\.e|e\.g|cf|Cf|'
        r'see|See|Vide|vide|also|and|or|on|of|the|in|to|at|from|&c|etc|et|sqq|sq|f|ff|cc|c')
ROMAN = r'(?:m{0,3}(?:cm|cd|d?c{0,3})(?:xc|xl|l?x{0,3})(?:ix|iv|v?i{0,3}))'
NUM1 = re.compile(r'(?<![\w’])(?:\d+[a-z]?|(?i:%s))(?![\w’])' % ROMAN)              # a number, or a roman numeral of any length
NUMW = re.compile(r'(?<![\w’])(?:\d+[a-z]?|(?i:(?=[mdclxvi]{2})%s))(?![\w’])' % ROMAN)  # a number, or a roman numeral of two letters or more
REFT = re.compile(r'(?<![\w’])(?:%s)\.?(?![\w’])' % REFW)
STRONG = re.compile(r'(?<![\w’])(?:chaps?|Chaps?|Bks?|bks?|qu|qq|arts?|dists?|cans?|tits?|laws?|§§?|nos?|Nos?|vv?|vols?|Vol|pp?|Pts?|pt|Sects?|sects?|'
                    r'Disps?|disp|cols?|Letters?|Hom|Homily|Serm|Sermon|Tract|tract|tom|Tom|fol|lib|Lib|lines?|epist|letter|consil|Consil|'
                    r'causa|membrum|haeres|cap|c|ch|Prob|Qu|n)\.?\s*(?:\d+|(?i:(?=[mdclxvi])%s))(?![\w’])' % ROMAN)
ABBR = re.compile(r'(?<![\w’])(?:chaps?|Chaps?|Bks?|qu|qq|arts?|dists?|cans?|tits?|§§?|nos?|vv?|pp?|Pts?|Sects?|sects?|Disps?|cols?|fol|cap|lib|ibid|Ibid)\.?(?![\w’])')
EVID = re.compile(r'(?<![\w’])(?:ibid|Ibid|supra|infra|loc\.\s*cit|op\.\s*cit|et\s+seq|passim)(?![\w’])')
SPANS = re.compile('%s[^%s]*%s|%s[^%s]*%s' % (PB0, PB1, PB1, FN0, FN1, FN1))
def bare(c): return MARKS.sub('', SPANS.sub(' ', c)).replace(LB0, '').replace(LB1, '')
def is_ref(c, in_ref=False):
    """a bracket that holds a reference, a correction or extension of one, or a page of the edition"""
    plain = bare(c)
    if not plain.strip(' ,.;:'): return False
    t = re.sub(IT0 + '.*?' + IT1, ' TITLE ', SPANS.sub(' ', c))          # titles of works, in italics
    t = MARKS.sub('', t)
    rest = REFT.sub(' ', t); rest = NUMW.sub(' ', rest)
    rest = re.sub(r'TITLE|[\s,.;:()\-–—=&’‘\'"]+', ' ', rest)
    words = [w for w in rest.split() if w and not re.fullmatch(r'(?i:%s)' % ROMAN, w)]
    if not words and (ABBR.search(plain) or NUMW.search(plain) or NUM1.fullmatch(plain.strip(' ,.;:'))): return True   # "[chap.]", "[2]"
    if STRONG.search(plain) or EVID.search(plain): return len(words) <= 6
    if NUMW.search(plain): return len(words) <= 3
    if in_ref: return len(words) <= 3
    return False

def ref_paren(s, a, b):
    """does the bracket s[a:b] stand inside parentheses that hold a reference (Suárez's, with the translators' extension)?"""
    d = 0; i = a - 1
    while i >= 0:
        if s[i] == ')': d += 1
        elif s[i] == '(':
            if d == 0: break
            d -= 1
        elif s[i] == '\ue060': return False
        i -= 1
    if i < 0: return False
    d = 0; j = b
    while j < len(s):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            if d == 0: break
            d -= 1
        elif s[j] == '\ue060': return False
        j += 1
    if j >= len(s): return False
    inner = re.sub(r'\[[^\[\]]*\]|' + KB0 + '[^' + KB1 + ']*' + KB1, ' ', s[i + 1:a] + ' ' + s[b:j])
    inner = bare(inner)
    return bool(STRONG.search(inner) or EVID.search(inner) or NUMW.search(inner))

def brackets(s, where):
    """take out the brackets of references, quotation gaps and § numbers; keep the brackets of supplied words (as KB0..KB1).
    Page breaks and note calls inside a bracket that is taken out stay where the bracket stood."""
    while True:
        m = re.search(r'\[([^\[\]]*)\]', s)
        if not m: break
        c = m.group(1); plain = bare(c); keep = ''.join(SPANS.findall(c))
        before = bare(s[max(0, m.start() - 40):m.start()]); after = bare(s[m.end():m.end() + 30])
        if LB0 in c: verdict, new = 'number', c       # [<label>7.</label>]: a § number
        elif re.fullmatch(r'\s*\d+\.\s*', plain): verdict, new = 'number', LB0 + plain.strip() + LB1 + keep
        elif re.fullmatch(r'[\s.…,;:]*', plain): verdict, new = 'gap', keep
        elif re.match(r'\s*\.\s\.\s\.', plain):          # "[ . . . And]": the gap goes, the word stays
            rest = re.sub(r'^\s*\.\s\.\s\.\s*,?\s*', '', MARKS.sub('', c))
            verdict, new = 'gap+words', (KB0 + rest + KB1 if bare(rest).strip(' ,') else keep)
        elif re.fullmatch(r'[a-z]{1,3}', plain) and re.search(r'[A-Za-z]$', before):
            verdict, new = 'letters', KB0 + c + KB1      # "measure[s]"
        elif is_ref(c, ref_paren(s, m.start(), m.end())): verdict, new = 'reference', keep
        else:
            k = c.find('—')
            if k > 0 and is_ref(c[k + 1:]) and not is_ref(c[:k]): verdict, new = 'words+reference', KB0 + c[:k].rstrip() + KB1 + ''.join(SPANS.findall(c[k:]))
            else: verdict, new = 'words', KB0 + c + KB1
        STATS['bracket: ' + verdict] += 1; STATS[where.split()[0] + ' bracket: ' + verdict] += 1
        BLOG.append('\t'.join([where, verdict, before, plain, after]))
        s = s[:m.start()] + new + s[m.end():]
    for m in re.finditer(r'[\[\]]', s):            # a bracket without its pair in the XML ("(Bk. II, Chaps. xxii and xxiii])")
        STATS['bracket: unpaired, taken out'] += 1
        BLOG.append('\t'.join([where, 'unpaired', bare(s[max(0, m.start() - 40):m.start()]), m.group(0), bare(s[m.end():m.end() + 30])]))
    return re.sub(r'[\[\]]', '', s)

def tidy_after(s):
    """spacing and punctuation where a bracket or a note call came out"""
    s = re.sub(r'\.\s\.\s\.(?:\s\.)?', lambda m: '\ue080' * (len(m.group(0)) // 2 + 1), s)   # the translators' ". . ." stays as printed
    s = re.sub(r'\(\s*\)', '', s)                         # parentheses left empty
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r' +([,;:.)\]’”?!])', r'\1', s)
    s = re.sub(r'([(\[‘“]) +', r'\1', s)
    s = re.sub(r',([,;:.)])', r'\1', s)
    s = re.sub(r'\(,\s*', '(', s)
    return re.sub('\ue080+', lambda m: ' '.join('.' * len(m.group(0))), s)

# ---- Suárez's own notes
SUAREZ_NOTE = re.compile(r'\s*\((?:This note was in Suárez’s original|This material was in Suárez’s original|Suárez’s note)[^)]*—Ed\.\)', re.I)
def note_text(nid):
    n = NOTES[nid]; toks = []
    for c in n:
        if c.tag == 'label': continue
        if c.tag == 'p': tokens(c, toks); toks.append(('t', ' ', ()))
    s = render(toks)
    s = re.sub(FN0 + '.*?' + FN1, '', s)
    return s
def suarez_note(nid):
    s = note_text(nid)
    if not SUAREZ_NOTE.search(MARKS.sub('', s)): return None
    s = MARKS.sub('', s)
    s = SUAREZ_NOTE.sub('', s)
    s = re.sub(r'\s*\[(?:Of these chapters|This work is not included)[^\]]*\]', '', s)   # the translators' comments
    s = re.sub(r'\s*\[[^\]]*—\s*(?:Tr|TR|Reviser|REVISER)\.?\]', '', s)
    s = brackets(s, 'note ' + nid)
    s = s.replace(KB0, '[').replace(KB1, ']')
    return tidy_after(s).strip()

# ---- paragraphs
def paras_of(div, skip=('head', 'label', 'opener')):
    """the paragraphs of a division (div type="para" or a dateline), each as a rendered string; nested divisions are not read"""
    out = []
    for c in div:
        if c.tag in skip: continue
        if c.tag == 'pb': out.append(('pb', c.get('n'))); continue
        if c.tag == 'div' and c.get('type') == 'para':
            toks = []
            for i, p in enumerate(c):
                if p.tag == 'pb': toks.append(('pb', p.get('n'))); continue
                if p.tag != 'p': WARN.append('para child %s' % p.tag); continue
                if i: toks.append(('t', ' ', ()))
                tokens(p, toks)
            out.append(('p', render(toks)))
        elif c.tag == 'closer':
            for d in c:
                if d.tag == 'dateline': toks = []; tokens(d, toks); out.append(('close', render(toks)))
                elif d.tag == 'trailer': STATS['trailer left out'] += 1
        elif c.tag == 'div': pass
        else: WARN.append('child %s in %s' % (c.tag, div.get('id')))
    return out

HEAD = re.compile('^' + IT0 + r'(.*?)' + IT1)
def split_head(s):
    """an italic subheading at the start of a paragraph: italic runs, with roman words between them of up to three words
    (Latin terms set in roman: "The definition of lex, according to St. Thomas."), up to a run that ends a sentence"""
    m = re.match(r'(?:\s*(?:%s[^%s]*%s|%s[^%s]*%s))+\s*' % (FN0, FN1, FN1, PB0, PB1, PB1), s)
    if m and s[m.end():].startswith(IT0):       # a note call or a page break before the subheading
        h, rest = split_head(s[m.end():])
        return (h, ''.join(SPANS.findall(m.group(0))) + rest) if h else (None, s)
    if not s.startswith(IT0): return None, s
    k = 0; parts = re.split('(%s.*?%s)' % (IT0, IT1), s)
    acc = ''
    for j, p in enumerate(parts):
        if not p: continue
        if p.startswith(IT0):
            acc += p
            inner = MARKS.sub('', p).rstrip()
            if re.search(r'[.?!][’”]?$', inner) or (re.search(r'[.?!][’”]?\s*$', MARKS.sub('', acc)) ):
                rest = ''.join(parts[j + 1:])
                if not rest.strip() or re.match(r'\s+\S', rest) or rest[:1] in '\ue020\ue030\ue040':
                    return MARKS.sub('', acc).strip(), rest.lstrip()
        else:
            plain = MARKS.sub('', p)
            if len(plain.split()) > 3 or '\ue060' in plain:
                # roman text: the heading may end in a roman word ("... ipso facto, may be abrogated through custom.")
                m = re.match(r'([^.?!]{0,40}?[.?!][’”]?)(\s+\S.*)$', p, re.S)
                if m and len(m.group(1).split()) <= 3:
                    return MARKS.sub('', acc + m.group(1)).strip(), (m.group(2) + ''.join(parts[j + 1:])).lstrip()
                return None, s
            acc += p
            if re.search(r'[.?!][’”]?\s*$', plain) and len(MARKS.sub('', acc).split()) >= 2:
                rest = ''.join(parts[j + 1:])
                if re.match(r'\s*\S', rest): return MARKS.sub('', acc).strip(), rest.lstrip()
    return None, s

class Unit:
    def __init__(s, uid, page):
        s.id = uid; s.page = page; s.parts = []
    def add(s, txt): s.parts.append(txt)

def finish(u, where):
    """unit text, headings, page breaks, Suárez's notes; offsets in the text"""
    s = PARA.join(u.parts)
    s = brackets(s, where)
    s = tidy_after(s)
    heads, pages, notes = [], [], []
    out = []; n = 0; i = 0
    while i < len(s):
        ch = s[i]
        if ch == PB0:
            j = s.index(PB1, i); pages.append([n, s[i + 1:j]]); i = j + 1; continue
        if ch == FN0:
            j = s.index(FN1, i); nid = s[i + 1:j]; i = j + 1
            t = suarez_note(nid)
            if t: notes.append({'at': n, 'text': t, 'xml': nid}); STATS['note of Suárez kept'] += 1; STATS[where.split()[0] + ': note of Suárez kept'] += 1
            else: STATS['editor\'s note left out'] += 1; STATS[where.split()[0] + ': translators\' or editor\'s note left out'] += 1
            continue
        if ch == '\ue070':
            j = s.index('\ue071', i); h = s[i + 1:j]; i = j + 1
            for x in re.findall('%s([^%s]*)%s' % (PB0, PB1, PB1), h): pages.append([n, x])
            h = SPANS.sub('', h).replace(KB0, '[').replace(KB1, ']')
            heads.append([n, re.sub(r'\s+', ' ', MARKS.sub('', h).replace(LB0, '').replace(LB1, '')).strip()]); continue
        if ch in (IT0, IT1, LB0, LB1): i += 1; continue
        if ch == KB0: out.append('['); n += 1; i += 1; continue
        if ch == KB1: out.append(']'); n += 1; i += 1; continue
        if ch == PARA: ch = '\n'
        out.append(ch); n += 1; i += 1
    t = ''.join(out)
    # spaces at paragraph edges and around taken-out marks, with the offsets kept in step
    keep = []; m2 = []; prev = '\n'
    for k, ch in enumerate(t):
        drop = (ch == ' ' and (prev in ' \n' or t[k + 1:k + 2] in ('\n', ''))) or (ch == '\n' and prev == '\n')
        m2.append(len(keep))
        if not drop: keep.append(ch); prev = ch
    m2.append(len(keep))
    T = ''.join(keep).strip('\n ')
    lead = len(''.join(keep)) - len(''.join(keep).lstrip('\n '))
    M = lambda o: max(0, min(len(T), m2[min(o, len(m2) - 1)] - lead))
    return {'id': u.id, 'page': u.page, 'text': T, 'heads': [[M(o), h] for o, h in heads], 'pagesLF': [[M(o), p] for o, p in pages],
            'notes': [dict(x, at=M(x['at'])) for x in notes]}

ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(r):
    v = 0
    for i, c in enumerate(r):
        a = ROM[c]; v += -a if i + 1 < len(r) and ROM[r[i + 1]] > a else a
    return v

def heading_mark(s):
    """a paragraph's subheading as a mark that finish() turns into a head"""
    h, rest = split_head(s)
    if h is None: return s
    STATS['subheading'] += 1
    return '\ue070' + h + '\ue071' + rest

def last_pb(s, page):
    """the page in effect after the text s: its last page break, or page"""
    x = re.findall(PB0 + '([^' + PB1 + ']*)' + PB1, s)
    return x[-1] if x else page

def front(prefix, div, page, one=False, keep_head_mark=False):
    """a division of front matter: one unit a paragraph (Pro.1 ...), or one unit (one=True)"""
    units = []; cur = None; page = PAGE_AT.get(div) or page
    for kind, v in paras_of(div):
        if kind == 'pb': page = v; (cur.add(PB0 + v + PB1) if cur else None); continue
        if (one or kind == 'close') and cur: cur.add(v); page = last_pb(v, page); continue
        cur = Unit('%s.%d' % (prefix, len(units) + 1) if not one else prefix, page); cur.add(v); units.append(cur)
        page = last_pb(v, page)
    return units, page

LABEL = re.compile(r'\[?\s*' + LB0 + r'\[?(\d+)\.?\]?' + LB1 + r'\s*\]?\s*\.?\s*')
def chapter(prefix, div, page, intro=False):
    """a chapter or section: § n from its label to the next; an introduction: one unit a paragraph, or cut at its § numbers"""
    units = []; cur = None; expect = 1; page = PAGE_AT.get(div) or page
    P = paras_of(div)
    if intro and any(kind != 'pb' and LABEL.search(brackets_numbers(v)) for kind, v in P):
        intro = False; prefix += '.0'          # an introduction with § numbers (Book III): cut at the numbers
    for kind, v in P:
        if kind == 'pb':
            page = v
            if cur: cur.add(PB0 + v + PB1)
            continue
        v = brackets_numbers(v)
        if intro:
            cur = Unit('%s.0.%d' % (prefix, len(units) + 1), page); units.append(cur); cur.add(heading_mark(v)); page = last_pb(v, page); continue
        # the paragraph cut at each § number (a label inside a paragraph starts a § too)
        cuts = list(LABEL.finditer(v))
        if cuts and MARKS.sub('', v[:cuts[0].start()]).strip():
            if cur is None: STATS['text before § 1 (unit <chapter>.0)'] += 1; cur = Unit('%s.0' % prefix, page); units.append(cur); PRE.add(cur.id)
            cur.add(heading_mark(v[:cuts[0].start()])); page = last_pb(v[:cuts[0].start()], page)
        elif not cuts:
            if cur is None: STATS['text before § 1 (unit <chapter>.0)'] += 1; cur = Unit('%s.0' % prefix, page); units.append(cur); PRE.add(cur.id)
            cur.add(heading_mark(v)); page = last_pb(v, page); continue
        for j, m in enumerate(cuts):
            if m.start() and MARKS.sub('', v[:m.start()]).strip(): STATS['§ number inside a paragraph'] += 1; WARN.append('%s: § %s inside a paragraph' % (prefix, m.group(1)))
            n = int(m.group(1))
            if n != expect: WARN.append('%s: § %d after § %d' % (prefix, n, expect - 1))
            expect = n + 1
            # a page break that follows the number belongs to this unit
            cur = Unit('%s.%d' % (prefix, n), page); units.append(cur)
            body = v[m.end():cuts[j + 1].start() if j + 1 < len(cuts) else len(v)]
            pb = re.match(r'\s*((?:' + PB0 + r'[^' + PB1 + ']*' + PB1 + r'\s*)+)', body)
            if pb:
                for x in re.findall(PB0 + r'([^' + PB1 + ']*)' + PB1, pb.group(1)): cur.page = x
                body = body[pb.end():]
            cur.add(heading_mark(body.lstrip())); page = last_pb(body, cur.page)
    return units, page

def brackets_numbers(v):
    """"[6.] Thirdly" and "[1.] The first opinion": a bracketed § number without a <label>, at a paragraph start"""
    m = re.match(r'^(\s*)\[(\d+)\.\]', v)
    if m: STATS['bracket: number'] += 1; return m.group(1) + LB0 + m.group(2) + '.' + LB1 + v[m.end():]
    return v

def title_page(uid, div, page):
    lines = []
    for c in div.iter('p'):
        toks = []; tokens(c, toks); t = MARKS.sub('', render(toks)).strip()
        if t: lines.append(t)
    u = Unit(uid, page); u.add(PARA.join(lines)); return u

def pages_before(div_id):
    """the Liberty Fund page where a division begins: the last <pb> before it in document order"""
    last = None
    for el in R.iter():
        if el.tag == 'pb': last = el.get('n')
        if el is DIVS[div_id]: return last
    return None

PAGE_AT = {}; _last = None       # each element: the Liberty Fund page in effect where it begins
for _el in R.iter():
    if _el.tag == 'pb': _last = _el.get('n')
    PAGE_AT[_el] = _last

WORKS = {}
def leg():
    U = []
    U.append(title_page('Tit', DIVS['lf1639_div_011'], pages_before('lf1639_div_011')))
    us, page = front('Ded.1', DIVS['lf1639_div_012'], pages_before('lf1639_div_012'), one=True); U += us
    us, page = front('Pro', DIVS['lf1639_div_013'], pages_before('lf1639_div_013')); U += us
    for bid in ('lf1639_div_014', 'lf1639_div_025', 'lf1639_div_047', 'lf1639_div_055', 'lf1639_div_057'):
        b = DIVS[bid]; bk = b.find('label').text.split()[1]
        # Book I: the paragraphs before chapter 1 are the introduction
        intro = [c for c in b if c.tag == 'div' and c.get('type') == 'introduction']
        if not intro and any(c.tag == 'div' and c.get('type') == 'para' for c in b):
            us, page = chapter(bk, b, page, intro=True); U += us
        for c in b:
            if c.tag == 'pb': page = c.get('n')
            if c.tag != 'div': continue
            if c.get('type') == 'introduction': us, page = chapter(bk, c, page, intro=True); U += us
            elif c.get('type') == 'chapter':
                cn = rom(c.find('label').text.split()[1]); us, page = chapter('%s.%d' % (bk, cn), c, page); U += us
    return U
def dfi():
    U = [title_page('Tit', DIVS['lf1639_div_080'], pages_before('lf1639_div_080'))]
    us, page = front('Ded', DIVS['lf1639_div_081'], pages_before('lf1639_div_081')); U += us
    for bid in ('lf1639_div_082', 'lf1639_div_085'):
        b = DIVS[bid]; bk = b.find('label').text.split()[1]
        for c in b:
            if c.tag == 'pb': page = c.get('n')
            if c.tag == 'div' and c.get('type') == 'chapter':
                cn = rom(c.find('label').text.split()[1]); us, page = chapter('%s.%d' % (bk, cn), c, page); U += us
    return U
def trv():
    U = [title_page('Tit', DIVS['lf1639_div_088'], pages_before('lf1639_div_088'))]
    us, page = front('Ded.1', DIVS['lf1639_div_089'], pages_before('lf1639_div_089'), one=True); U += us
    us, page = front('Lect', DIVS['lf1639_div_090'], page); U += us
    for did, key in (('lf1639_div_092', 'XVIII'), ('lf1639_div_102', 'XIII')):
        if key == 'XIII':
            us, page = front('BL.1', DIVS['lf1639_div_101'], page, one=True); U += us
        d = DIVS[did]
        for c in d:
            if c.tag == 'pb': page = c.get('n')
            if c.tag != 'div': continue
            if c.get('type') == 'introduction': us, page = chapter(key, c, page, intro=True); U += us
            elif c.get('type') == 'section':
                lab = ''.join(c.find('label').itertext())
                m = re.search(r'SECTION ([IVX]+)', lab); sn = rom(m.group(1))
                us, page = chapter('%s.%d' % (key, sn), c, page); U += us
    return U

OUT = {}
SIG = {'suarez-de-legibus-1612': 'LEG', 'suarez-defensio-fidei-1613': 'DFI', 'suarez-de-triplici-virtute-1621': 'TRV'}
for ed, fn, first in (('suarez-de-legibus-1612', leg, None), ('suarez-defensio-fidei-1613', dfi, None), ('suarez-de-triplici-virtute-1621', trv, None)):
    us = fn()
    OUT[ed] = [finish(u, '%s %s' % (SIG[ed], u.id)) for u in us]
# ---- English paragraphs of front matter and introductions that do not pair one to one with the Latin units (Pro: 12 English
# paragraphs, 7 Latin; I.0, II.0, III.0, XVIII.0): one joint record for the division, with the ids of its Latin units in
# "latin"; the aligner divides its sentences among them. English text before § 1 of a section (TRV XIII.4, XIII.6): the unit
# <chapter>.0 where the Latin has it, else kept apart.
APART = {}
def prefix(uid): return uid.rsplit('.', 1)[0] if uid.count('.') else uid
for ed, us in OUT.items():
    T = json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))
    la = [u['id'] for u in T['units']]
    APART[ed] = [dict(u, reason='Text before § 1 of the section, and the Latin edition has no unit %s.' % u['id']) for u in us if u['id'] in PRE and u['id'] not in la]
    if APART[ed]: WARN.append('%s: English without a Latin unit, kept apart: %s' % (ed, [u['id'] for u in APART[ed]]))
    us = [u for u in us if u['id'] not in PRE or u['id'] in la]
    out = []; k = 0
    while k < len(us):
        pf = prefix(us[k]['id']); run = [u for u in us[k:] if prefix(u['id']) == pf]
        j = k
        while j < len(us) and prefix(us[j]['id']) == pf: j += 1
        run = us[k:j]; lat = [i for i in la if prefix(i) == pf]
        if pf != us[k]['id'] and [u['id'] for u in run] != lat:
            text = ''; heads = []; pages = []; notes = []; starts = []
            for u in run:
                if text: text += '\n'
                o = len(text); starts.append(o); text += u['text']
                heads += [[a + o, h] for a, h in u['heads']]; pages += [[a + o, p] for a, p in u['pagesLF']]
                notes += [dict(x, at=x['at'] + o) for x in u['notes']]
            out.append({'id': pf, 'joint': True, 'latin': lat, 'page': run[0]['page'], 'text': text, 'paraStarts': starts,
                        'heads': heads, 'pagesLF': pages, 'notes': notes})
            STATS['joint record %s: %d English paragraphs, %d Latin units' % (SIG[ed] + ' ' + pf, len(run), len(lat))] += 1
        else: out += run
        k = j
    OUT[ed] = out

# ---- checks against the Latin units
LOG = {}
for ed, us in OUT.items():
    T = json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))
    la = [u['id'] for u in T['units']]
    en = [i for u in us for i in (u['latin'] if u.get('joint') else [u['id']])]
    LOG[ed] = {'latin without English': [i for i in la if i not in en], 'English without Latin': [i for i in en if i not in la],
               'order differs': [a for a, b in zip([i for i in la if i in en], [i for i in en if i in la]) if a != b][:5]}
    dup = [k for k, v in collections.Counter(en).items() if v > 1]
    if dup: WARN.append('%s: duplicate ids %s' % (ed, dup))
for u in (u for us in OUT.values() for u in us):
    for m in re.finditer(r'[\[\]]', u['text']): pass
    if re.search('[\ue000-\ue0ff]', u['text']): WARN.append('%s: mark left in the text' % u['id'])
    if re.search(r'\d{1,3}\.\s*$', u['text'][:6]): WARN.append('%s: number at the start: %r' % (u['id'], u['text'][:20]))

meta = {'source': 'Francisco Suárez, Selections from Three Works, ed. Thomas Pink (Indianapolis: Liberty Fund, 2015), Online Library of Liberty XML '
                  '(title 2740, Suarez_Selections1639.xml): the translation of Gwladys L. Williams, Ammi Brown and John Waldron, with certain '
                  'revisions by Henry Davis, S.J. (Carnegie Endowment for International Peace, Classics of International Law, 1944).',
        'method': open(__file__, encoding='utf-8').read().split('\nimport ')[0].replace('# ', '').replace('#', ''),
        'xml': {'url': 'https://oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/2740/Suarez_Selections1639.xml',
                'bytes': os.path.getsize(SRC), 'sha256': hashlib.sha256(open(SRC, 'rb').read()).hexdigest()}}
counts = {ed: {'units': len(us), 'heads': sum(len(u['heads']) for u in us), 'notes of Suárez': sum(len(u['notes']) for u in us),
               'chars': sum(len(u['text']) for u in us)} for ed, us in OUT.items()}
json.dump(dict(meta, counts=counts, stats=STATS, warnings=WARN, check=LOG, units=OUT, apart=APART), open(os.path.join(D, 'english.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for ed, us in OUT.items():
    p = os.path.join(ROOT, 'editions', ed, 'provenance', 'english_carnegie.json')
    json.dump(dict(meta, format='suarez-english/1', edition=ed, counts=counts[ed], units=us, apart=APART[ed]), open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(D, 'brackets.tsv'), 'w', encoding='utf-8').write('where\tverdict\tbefore\tbracket\tafter\n' + '\n'.join(BLOG) + '\n')
print(json.dumps(counts, indent=1)); print(dict(STATS))
print('warnings', len(WARN)); [print(' ', w) for w in WARN[:40]]
for ed, v in LOG.items(): print(ed, {k: (len(x), x[:12]) for k, x in v.items()})
