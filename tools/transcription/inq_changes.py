# inq_changes.py: the editions of Hutcheson's lifetime (London 1725, the Alterations and Additions of 1726, London 1729 and
# London 1738) against the text of hutcheson-inquiry-1726 (London 1726, Leidhold's text): Leidhold's textual notes checked on
# the prints, and the changes he does not record.
# Usage: python3 -I tools/transcription/inq_changes.py parse    Leidhold's notes as claims (work/inquiry/changes/claims.json)
#        python3 -I tools/transcription/inq_changes.py stats    the collation only: counts (work/inquiry/changes/stats.json)
#        python3 -I tools/transcription/inq_changes.py tess     the second OCR (tesseract) of the open places (changes/tess.json)
#        python3 -I tools/transcription/inq_changes.py lists    the claims on the errata, the Alterations, the Corrigenda: counts
#        python3 -I tools/transcription/inq_changes.py streams  the claims a script settles on the whole stream: counts
#        python3 -I tools/transcription/inq_changes.py margins  the marginal titles of 1729 and 1738 the OCR finds: counts
#        python3 -I tools/transcription/inq_changes.py round1   all the checks, the places to read, their crops and the batches
#                                                               of round 1 (work/inquiry/changes/places.json, settled.json, img/,
#                                                               pages/, in/; jobs: work/open_problems/readers/
#                                                               inquiry_editions_round1.json)
#        python3 -I tools/transcription/inq_changes.py write    after the readings: the items of the layer, written into
#                                                               work/inquiry/data.json (key "varsEd" and their marks). Run it on
#                                                               a fresh build of tools/transcription/inq_data.py. (Not yet written.)
# Witnesses (archive.org djvu OCR in work/inquiry/films/, one folder a copy):
#   1725 (A): the ECCO film, bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1725 (British Library 526.k.22,
#             Leidhold's A1 (b)).
#   Alterations and Additions (1726): the ECCO film, bim_eighteenth-century_alterations-and-addition_hutcheson-francis_1726.
#   1729 (C): the ECCO film, bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1729 (British Library 526.k.23,
#             Leidhold's C (a)), and the Michigan copy scanned by Google, aninquiryintoor00hutcgoog.
#   1738 (D): the ECCO film, bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1738 (British Library 8411.m.57,
#             Leidhold's D4: pp. 1-28 and 39-304 as D3, pp. 29-38 as D1); the Toronto copy, aninquiryintothe00hutcuoft (D3: the
#             new article II.3.6, "Maultiplicity" on p. 220, the appendix); the Boston copy, inquiryintoorigi00hutc (D1: no new
#             article, no appendix).
#   1726 (B): the Boston copy, inquiryintoorigi1726hutc (work/inquiry/ia/), for the errata of p. xxvi.
# Method (as tools/transcription/pas_1742.py for the Passions). Leidhold's notes (the "vars" of work/inquiry/data.json, from
# tools/transcription/inq_data.py) are read as claims: which editions (sigla A, C, D1, D2, D3; the errata of B; the
# Alterations; the Corrigenda of D2 and D3), which page, and what they print (a reading for the 1726 words, an omission, a
# paragraph, a footnote); special_claims gives those of 22 notes the parser does not take apart. For each copy, each part of a
# unit (the text, each note) becomes the text Leidhold's notes give for that copy's version, and is aligned word by word with
# the body of the copy (mil_collate.py: s and f one letter, accents and capitals aside). A claim is confirmed where a copy's
# OCR reads Leidhold's words at their place and no copy of the print reads the 1726 words there, or where a second OCR
# (tesseract on the lines of the place) reads them and none reads the 1726 words. Claims on the three lists are matched with
# the OCR of the list's entry for the page; long passages and whole articles by their share of words in the copy's stream.
# A place where the OCR of a print reads other words than the text Leidhold gives is a candidate change he does not record,
# unless it is spelling, a running head, a catchword, a reference of the margin, or plain OCR noise, or the second OCR reads
# the 1726 words there. Every claim and candidate not settled goes to Claude Sonnet on a crop of the page; Claude Opus reads
# samples (claims confirmed by script, candidates set aside, and a share of Claude Sonnet's places) to measure the error.
# The marginal titles of 1726 the OCR of the 1729 and 1738 films does not find are read on strips of the page.

import collections, difflib, glob, html, json, os, random, re, statistics, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc
import pas_1742 as pas

ROOT = mc.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from nle import Split

ED = 'hutcheson-inquiry-1726'
EDD = os.path.join(ROOT, 'editions', ED)
IW = os.path.join(ROOT, 'work', 'inquiry')
DATA = os.path.join(IW, 'data.json')
R = os.path.join(IW, 'changes')
IMG = os.path.join(IW, 'changes_img')
FILMS = os.path.join(IW, 'films')
PROMPTS = os.path.join(ROOT, 'tools', 'transcription')
PB = '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>'   # edition.json viewer.pageBreak
TITLE = 'reading of another edition'   # the layer's otherTitle: the title of the d58 spans
# key: (archive.org item, folder under work/inquiry/films, image prefix, print, version, label)
WIT = {'A': ('bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1725', 'f1725', 'a25', '1725', 'A1', 'the ECCO film'),
       'C': ('bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1729', 'f1729', 'c29', '1729', 'C', 'the ECCO film'),
       'Cm': ('aninquiryintoor00hutcgoog', 'aninquiryintoor00hutcgoog', 'm29', '1729', 'C', 'the Michigan copy'),
       'D': ('bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1738', 'f1738', 'd38', '1738', 'D4', 'the ECCO film'),
       'Dt': ('aninquiryintothe00hutcuoft', 'aninquiryintothe00hutcuoft', 't38', '1738', 'D3', 'the Toronto copy'),
       'Db': ('inquiryintoorigi00hutc', 'inquiryintoorigi00hutc', 'b38', '1738', 'D1', 'the Boston copy')}
ALT = ('bim_eighteenth-century_alterations-and-addition_hutcheson-francis_1726', 'alt1726', 'alt', 'Alterations', 'Alt', 'the ECCO film')
FILM = {'1725': 'A', '1729': 'C', '1738': 'D'}   # the copy each item links to


def version(key, dpage=None):
    """The version of a copy (Leidhold's sigla) at a page of 1738: the ECCO film of 1738 is D4, D1 on pp. 29-38, else D3."""
    v = WIT[key][4]
    if v != 'D4': return v
    try: p = int(re.sub(r'[^\d].*$', '', str(dpage)))
    except ValueError: p = None
    return 'D1' if p is not None and 29 <= p <= 38 else 'D3'


# ---------- Leidhold's notes as claims ----------
SIG = r'(?:A\d?|B|C|D\d?)'
LOC = r'(?:\((?:pp?\.)\s*[^)]*\)|\[(?:Errata|Corrigenda),?\s*pp?\.\s*[^\]]*\])'
GROUP = re.compile(r'(?<![\w’])(%s(?:, %s)* %s(?:, %s(?:, %s)* %s)*)' % (SIG, SIG, LOC, SIG, SIG, LOC))
ALTRE = re.compile(r'Alterations and Additions\s*(\((?:pp?\.)\s*[^)]*\))')
VERS = {'A': ['A1', 'A2', 'A3'], 'A1': ['A1'], 'A2': ['A2'], 'A3': ['A3'], 'B': ['B'], 'C': ['C'], 'D': ['D1', 'D2', 'D3'], 'D1': ['D1'],
        'D2': ['D2'], 'D3': ['D3']}
PRINT_OF = {'A1': '1725', 'A2': '1725', 'A3': '1725', 'C': '1729', 'D1': '1738', 'D2': '1738', 'D3': '1738', 'B': '1726', 'Be': '1726 errata',
            'Dc': '1738 Corrigenda', 'Alt': 'Alterations'}


def body(v):
    return re.sub(r'^Leidhold, textual note \S+( \(continued from the unit before\))?: ', '', v['content'])


def strip_ed(r):
    """A reading without Leidhold's own words in square brackets (page marks, notes, translations) and the instructions on the
    Alterations that he gives in brackets."""
    r = re.sub(r'\s*\[[^\[\]]*\]', '', r)
    return re.sub(r'\s+', ' ', r).strip()


def groups(s):
    """[(start, end, [(versions, loc)])] of the sigla groups in a note."""
    out = []
    for m in GROUP.finditer(s):
        g = []
        for mm in re.finditer(r'(%s(?:, %s)*) (%s)' % (SIG, SIG, LOC), m.group(1)):
            vs = []
            for sg in mm.group(1).split(', '): vs += VERS[sg]
            g.append((vs, mm.group(2)))
        out.append((m.start(), m.end(), g))
    return out


PREFIXES = ['No new paragraph in', 'New paragraph added in', 'New paragraph in', 'Not numbered, no new article in', 'Not numbered in', 'Not in',
            'Omitted in', 'Deleted in', 'Printed again in', 'New footnote in', 'Footnote not in', 'Footnote in', 'Without footnote in',
            'Inserted here in', 'Paragraph omitted in', 'Paragraph not in', 'Entire paragraph not in', 'Entire article not in',
            'Article not in', 'Wrongly corrected in', 'In']
OMIT = {'Not in', 'Omitted in', 'Deleted in', 'Footnote not in', 'Without footnote in', 'Paragraph omitted in', 'Paragraph not in',
        'Entire paragraph not in', 'Entire article not in', 'Article not in'}
PREFIX_END = re.compile(r'(?:^|(?<=[\s.;:\]]))(%s|The following (?:two |three |five )?paragraphs (?:are )?not in|Entire article [IVXL]+ omitted in)\s*$'
                        % '|'.join(re.escape(x) for x in PREFIXES))
COMPLEX = re.compile(r'\((?:%s)(?:, %s)*, p\.|\[(?:%s)(?:, %s)* \(p|\[new article\]|\[Margin heading|\[(?:Omitted|Not) in |\((?:\d+)\)' % (SIG, SIG, SIG, SIG))


def claims_of(v):
    """The claims of one of Leidhold's notes: [{'vs': versions, 'loc': page or [Errata ...], 'kind', 'reading'}]. kind: read (the
    edition has the reading for the 1726 words; at a place without bars, after the word before), omit (it has not the 1726
    words), insert (it adds the reading after the 1726 words), nopara / newpara (paragraphing), footnote (it adds a footnote:
    the reading), alt-add (the Alterations already have the 1726 words), alt-read (the Alterations have the reading), alt-omit
    (they have not the 1726 words), alt-note (they add a footnote), special (article numbers, headings: read on the page), note (a
    note this reading does not take apart: read on the page, with the note as the question). Versions: A1-A3, C, D1-D3; Be the
    errata of 1726 (p. xxvi); Dc the Corrigenda of D2 and D3 (the appendix); Alt the Alterations and Additions."""
    s = body(v); out = []
    note = {'vs': [], 'loc': '', 'kind': 'note', 'reading': s}
    # the Alterations: instructions and readings, also inside Leidhold's brackets
    for m in re.finditer(r'(?:Instructions? for (?:addition|alteration)[^.()\[\]]*?|Addition) already in Alterations and Additions\s*(\((?:pp?\.)\s*[^)]*\))', s):
        out.append({'vs': ['Alt'], 'loc': m.group(1), 'kind': 'alt-add', 'reading': ''})
    for m in re.finditer(r'(?:^|(?<=[.\]] ))(Footnote not in |Not in )?Alterations and Additions\s*(\((?:pp?\.)\s*[^)]*\))( adds footnote)?(?::\s*(.*?))?(?=\s+(?:%s|Alterations and Additions)|\.?$)'
                         % GROUP.pattern, s):
        if m.group(1): out.append({'vs': ['Alt'], 'loc': m.group(2), 'kind': 'alt-omit' if 'Footnote' not in m.group(1) else 'alt-omitnote', 'reading': ''})
        elif m.group(3): out.append({'vs': ['Alt'], 'loc': m.group(2), 'kind': 'alt-note', 'reading': strip_ed(m.group(4) or '')})
        elif m.group(4) is not None: out.append({'vs': ['Alt'], 'loc': m.group(2), 'kind': 'alt-read', 'reading': strip_ed(m.group(4))})
    s2 = re.sub(r'\[[^\[\]]*Alterations and Additions[^\[\]]*\]', '', s)
    s2 = re.sub(r'(?:Instructions? for (?:addition|alteration)[^.()\[\]]*?|Addition) already in Alterations and Additions\s*\([^)]*\)\.?', '', s2)
    s2 = re.sub(r'(?:(?:Footnote not in |Not in )?Alterations and Additions\s*\([^)]*\)(?: adds footnote)?(?::\s*.*?)?)(?=\s+%s|\.?$)' % GROUP.pattern, '', s2).strip()
    s2 = re.sub(r'^[.\s]+', '', s2)
    if not s2: return out
    if COMPLEX.search(s2): return out + [dict(note, reading=s2)]
    gs = groups(s2)
    if not gs:
        m = re.match(r'^(Not in|Omitted in) ((?:A|C|D)(?: and (?:A|C|D))*)\.$', s2)
        m2 = re.match(r'^((?:A|C|D)(?: and (?:A|C|D))*): (.*)$', s2)
        if m:
            for sg in m.group(2).split(' and '): out.append({'vs': VERS[sg], 'loc': '', 'kind': 'omit', 'reading': ''})
        elif m2:
            for sg in m2.group(1).split(' and '): out.append({'vs': VERS[sg], 'loc': '', 'kind': 'read', 'reading': strip_ed(m2.group(2))})
        else: out.append(dict(note, reading=s2))
        return out
    pre = s2[:gs[0][0]]
    for k, (a, b, g) in enumerate(gs):
        nxt = gs[k + 1][0] if k + 1 < len(gs) else len(s2)
        tail = s2[b:nxt]; npre = ''
        if k + 1 < len(gs):   # the words before the next group that belong to it ("No new paragraph in", "Printed again in")
            m = PREFIX_END.search(tail)
            if m: npre = m.group(1); tail = tail[:m.start(1)]
        pre = pre.strip().rstrip('.').strip()
        if re.search(r'[.:]', pre): pre = re.split(r'(?<=[.:\]])\s+', pre)[-1]
        t = tail.strip()
        for vs, loc in g:
            c = {'vs': ['Be'] if loc.startswith('[Errata') else (['Dc'] if loc.startswith('[Corrigenda') else vs), 'loc': loc, 'sig': vs}
            kind = None; rd = ''
            if pre in OMIT or re.match(r'^(?:The following|Entire article [IVXL]+ omitted)', pre): kind = 'omit'
            elif pre == 'No new paragraph in': kind = 'nopara'
            elif pre == 'New paragraph in': kind = 'newpara'
            elif pre in ('New footnote in', 'Footnote in') and t.startswith(':'): kind = 'footnote'; rd = t[1:]
            elif pre in ('New paragraph added in', 'Inserted here in') and t.startswith(':'): kind = 'insert'; rd = t[1:]
            elif pre == 'Printed again in' and t.startswith(':'): kind = 'read'; rd = t[1:]
            elif pre in ('Not numbered in', 'Not numbered, no new article in'): kind = 'special'; rd = pre.replace(' in', '')
            elif pre and pre != 'In': kind = 'note'
            elif re.match(r'^\s*add note:', t): kind = 'footnote'; rd = t.split(':', 1)[1]
            elif re.match(r'^\s*(?:adds?|inserts?|insert):', t): kind = 'insert'; rd = t.split(':', 1)[1]
            elif re.match(r'^:\s*(?:not numbered|(?:wrongly )?numbered (?:[IVXL]+|\d+))\b', t): kind = 'special'; rd = t[1:].strip()
            elif re.match(r'^\s*\[no new paragraph\]:', t): kind = 'read'; rd = t.split(':', 1)[1]; c['nopara'] = True
            elif t.startswith(':'): kind = 'read'; rd = t[1:]
            elif re.match(r'^\s*(?:introduce|instruct)', t): kind = 'special'; rd = t
            else: kind = 'note'
            c.update(kind=kind, reading=strip_ed(rd) if kind in ('read', 'insert', 'footnote') else rd.strip())
            if kind == 'read' and not c['reading'] and not re.match(r'^:\s*[.,;:]', t): kind = c['kind'] = 'note'
            if kind == 'read' and re.match(r'^:\s*[.,;:]', t): c['reading'] = t[1:].strip()   # a reading that begins with a stop ("A (p. 94):. This")
            if kind == 'note': out.append(dict(note, reading=s2)); break
            out.append(c)
        else:
            pre = npre; continue
        break
    # one 'note' claim at most a note
    seen = False; res = []
    for c in out:
        if c['kind'] == 'note':
            if seen: continue
            seen = True
        res.append(c)
    return res


# ---------- the witnesses ----------
HEADS = ['an inquiry concerning', 'an inquiry concerning beauty', 'beauty order', 'order harmony and design', 'moral good and evil',
         'the preface', 'preface', 'dedication', 'the contents', 'contents', 'additions and corrections', 'to this edition']


def head_line(t):
    t = re.sub(r'[^a-z ]+', ' ', html.unescape(t).lower().replace('ſ', 's')); t = re.sub(r'\s+', ' ', t).strip()
    return bool(t) and len(t) <= 40 and any(difflib.SequenceMatcher(None, t, h).ratio() >= 0.75 or (h in t and len(t) <= len(h) + 8) for h in HEADS)


def xml_path(key):
    item, d = (WIT[key][0], WIT[key][1]) if key in WIT else (ALT[0], ALT[1])
    return os.path.join(FILMS, d, item + '_djvu.xml')


def body_xml(key):
    """A copy of the djvu XML of a copy without the words that stand outside the column of the text (marginal titles), the
    running head kept as one word "0" (pas_1742.body_xml): work/inquiry/changes/<key>_body.xml."""
    out_path = os.path.join(R, '%s_body.xml' % key)
    if os.path.exists(out_path): return out_path
    x = open(xml_path(key), encoding='utf-8', errors='replace').read()
    out = ['<DjVuXML><BODY>']; pages = []
    for obj in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        wd = re.search(r'width="(\d+)"', obj).group(1); ht = re.search(r'height="(\d+)"', obj).group(1)
        lines = []
        for l in re.findall(r'<LINE[^>]*>(.*?)</LINE>', obj, re.S):
            ws = []
            for c, t in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', l):
                a = list(map(int, c.split(',')[:4])); ws.append((t, c, min(a[0], a[2]), max(a[0], a[2])))
            if ws: lines.append(ws)
        pages.append((wd, ht, lines))
    def letters(t): return re.sub(r'[^a-z]', '', html.unescape(t).lower().replace('ſ', 's'))
    for i, (wd, ht, lines) in enumerate(pages):   # the last line, a signature and a catchword: set aside
        nxt = next((p[2] for p in pages[i + 1:i + 3] if len(p[2]) > 2), None)
        if not lines or not nxt or len(lines[-1]) > 4: continue
        first = [letters(w[0]) for w in nxt[1] if letters(w[0])][:1] if len(nxt) > 1 else []
        last = [letters(w[0]) for w in lines[-1] if letters(w[0])]
        if first and last and difflib.SequenceMatcher(None, last[-1], first[0]).ratio() >= 0.7: lines.pop()
    for wd, ht, lines in pages:
        full = [l for l in lines[1:] if len(l) >= 4]
        if len(full) >= 5: lft = statistics.median(l[0][2] for l in full); rgt = statistics.median(l[-1][3] for l in full)
        else: lft, rgt = -1, 10 ** 9
        w = rgt - lft
        out.append('<OBJECT width="%s" height="%s">' % (wd, ht))
        for k, l in enumerate(lines):
            # a word that stands left of the column and ends where it begins (the OCR's boxes run on across the space), or the same
            # on the right: a marginal title
            keep = l if k == 0 else [x for x in l if not ((x[2] > rgt + 0.02 * w) or (x[3] < lft - 0.02 * w)
                                                          or (x[2] < lft - 0.04 * w and x[3] <= lft + 0.01 * w)
                                                          or (x[3] > rgt + 0.04 * w and x[2] >= rgt - 0.01 * w))]
            if k <= 1 and head_line(' '.join(x[0] for x in l)): keep = [(('0',) + l[-1][1:])]
            if keep: out.append('<LINE>' + ''.join('<WORD coords="%s">%s</WORD>' % (x[1], x[0]) for x in keep) + '</LINE>')
        out.append('</OBJECT>')
    out.append('</BODY></DjVuXML>')
    os.makedirs(R, exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f: f.write('\n'.join(out))
    return out_path


def page_numbers(key):
    item, d = (WIT[key][0], WIT[key][1]) if key in WIT else (ALT[0], ALT[1])
    f = os.path.join(FILMS, d, item + '_page_numbers.json')
    if not os.path.exists(f): return {}
    return {i: p['pageNumber'] for i, p in enumerate(json.load(open(f, encoding='utf-8'))['pages']) if p['pageNumber']}


def witnesses(V):
    Ws = {}
    for k in list(WIT) + ['Alt']:
        item, d, pre = (WIT[k][:3]) if k in WIT else ALT[:3]
        Ws[k] = mc.Witness(body_xml(k), item, IMG, pre, vocab=V)
        Ws[k].key = k
        pn = page_numbers(k)
        if not pn: pn = {lf: str(n) for lf, n in Ws[k].page_numbers().items()}   # the Michigan copy has none: the running heads
        Ws[k].pn = pn
    return Ws


# ---------- the 1726 text and the texts Leidhold gives for each copy ----------
def units_of(D):
    return Split(D['sections'], lambda s: {'id': s['id'], 'page0': s['pages'][0]['printed'] if s.get('pages') else None,
                                           'margin': s.get('margin') or ''}, PB, TITLE)


def b_page(u, off):
    """The 1726 page at a letter of a unit's text."""
    pg = u.get('page0')
    for k, vol, scan, printed in u.get('pb', []):
        if k <= off: pg = printed
    return pg


def part_text(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


def page_no(loc):
    m = re.search(r'pp?\.\s*([0-9ivxlc]+)', loc or '')
    return m.group(1) if m else None


def items_of(D, X, CL):
    """Leidhold's items with their spans and claims: [{id, unit, at, ext {part: (a, b)}, point, claims}]."""
    out = []
    for v in D['vars']:
        at = X.var_at.get(v.get('same', v['id']), []) if v.get('placed', True) else []
        ext = {}
        for p, a, b in at:
            e = ext.get(p); ext[p] = (min(a, e[0]), max(b, e[1])) if e else (a, b)
        out.append({'id': v['id'], 'unit': v['unit'], 'at': at, 'ext': ext, 'point': bool(v.get('point')), 'claims': CL[v['id']],
                    'content': v['content'], 'placed': bool(at)})
    return out


TEXT_KINDS = ('read', 'omit', 'insert')


def CLAIM_V(I, k): return I[k[0]]['claims'][k[1]]['vs'][0]


def applies(c, key):
    """The claim speaks of the version of this copy at its page."""
    if key not in WIT: return False
    return version(key, page_no(c['loc'])) in c['vs']


def subs_for(items, key, U):
    """{(unit, part): [(a, b, text, (item id, claim index))]}: the changes of the text Leidhold gives for a copy (its version),
    the outermost where two overlap; and the claims set aside as covered by an outer one."""
    S = collections.defaultdict(list); covered = {}
    for it in items:
        for ci, c in enumerate(it['claims']):
            if c['kind'] not in TEXT_KINDS or not applies(c, key) or not it['ext']: continue
            for p, (a, b) in it['ext'].items():
                text = part_text(U[it['unit']], p)
                if p != 't' and (a, b) == (0, len(text)) and 't' in it['ext']:   # a whole note under a variant of the text
                    if c['kind'] in ('omit', 'read'): S[(it['unit'], p)].append((0, len(text), '', (it['id'], ci)))
                    continue
                rd = c['reading']
                if it['point'] or c['kind'] == 'insert':
                    pos = b if re.search(r'\w', text[:a + 1]) or c['kind'] == 'insert' else a
                    if c['kind'] == 'omit': continue   # an article or footnote at a place without bars: read on the page
                    S[(it['unit'], p)].append((pos, pos, (' ' + rd + ' ') if pos == b else (rd + ' '), (it['id'], ci)))
                elif c['kind'] == 'omit': S[(it['unit'], p)].append((a, b, ' ', (it['id'], ci)))
                else: S[(it['unit'], p)].append((a, b, rd, (it['id'], ci)))
                break   # the first part of the span (the text) carries the claim
    out = {}
    for k, L in S.items():
        L.sort(key=lambda x: (x[0], -(x[1] - x[0])))
        keep = []
        for x in L:
            if keep and (x[0] < keep[-1][1] or (x[0] == x[1] and keep[-1][0] < x[0] < keep[-1][1])):
                covered[x[3]] = keep[-1][3]; continue
            keep.append(x)
        out[k] = keep
    return out, covered


def expected(text, subs):
    """The tokens of a part with the changes put in: [(folded, kind, a, b)], kind 'b' (a 1726 word at a..b of the part) or the
    (item, claim) of a change (a word of its reading); and {(item, claim): (first token, end token)}."""
    tk = mc.tokens(text); out = []; span = {}; pos = 0
    for a, b, rd, key in subs:
        out += [(f, 'b', s_, e_) for f, s_, e_ in tk if s_ >= pos and e_ <= a]
        k = len(out)
        out += [(f, key, s_, e_) for f, s_, e_ in mc.tokens(rd)]
        span[key] = (k, len(out)); pos = max(pos, b)
    out += [(f, 'b', s_, e_) for f, s_, e_ in tk if s_ >= pos]
    return out, span


# ---------- the collation ----------
COPIES = ['A', 'C', 'Cm', 'D', 'Dt', 'Db']
SKIP = {'Tit', 'Cont'}   # the title page and the contents: read on the page


def check_claim(T, toks, al, span, Wk, V, bwords, reading, lemma):
    """What a copy's OCR reads at a claim: ('ok' | 'base' | 'other' | 'unsure' | 'na', OCR words, (j1, j2))."""
    n = len(T); g1, g2 = span; eq, m = al[2], al[3]
    E0 = T[g1:g2]
    if E0 != bwords:   # the reading's own words matched by the alignment, one after another in the OCR: it reads them
        if g2 > g1 and all(i in eq for i in range(g1, g2)) and all(m[i + 1] == m[i] + 1 for i in range(g1, g2 - 1)):
            return 'ok', Wk.words[m[g1]:m[g2 - 1] + 1], (m[g1], m[g2 - 1] + 1)
        if g2 == g1 and g1 - 1 in eq and g1 in eq and m[g1] == m[g1 - 1] + 1:
            return 'ok', [], (m[g1], m[g1])
    for reach in (6, 12):
        bt = pas.between(al, g1, g2, n, reach)
        if bt and bt[0] >= 0 and bt[1] < n and bt[0] in m and bt[1] in m: break
    else: return 'na', [], None
    lo, hi = bt
    j1, j2 = m[lo] + 1, m[hi]
    if j2 < j1 - 1: return 'na', [], None
    w = Wk.words[j1:j2]; E = T[lo + 1:hi]; Eb = T[lo + 1:g1] + bwords + T[g2:hi]
    if E == Eb:   # the claim is on stops only: the OCR must show them
        if not w == E: return 'other', w, (j1, j2)
        ok = g2 > g1 and pas.punct_ok(Wk, al, toks, span, reading, lemma)
        return ('ok' if ok else 'unsure'), w, (j1, j2)
    if w == E: return 'ok', w, (j1, j2)
    if w == Eb: return 'base', w, (j1, j2)
    return judge_letters(w, E, Eb), w, (j1, j2)


def judge_letters(w, E, Eb):
    """Which of two texts (Leidhold's E, the 1726 Eb) the OCR words w are nearer to, by their letters: 'ok' where the OCR is
    within its usual noise of E (a quarter of the letters) and has gone at least half the way from Eb to E; 'base' the other way;
    else 'unsure'."""
    x, e, eb = ''.join(w), ''.join(E), ''.join(Eb)
    d1, d2, d0 = mc.lev(x, e), mc.lev(x, eb), mc.lev(e, eb)
    if d1 <= 0.25 * max(len(e), 4) and d2 - d1 >= max(1, 0.5 * d0): return 'ok'
    if d2 <= 0.25 * max(len(eb), 4) and d1 - d2 >= max(1, 0.5 * d0): return 'base'
    return 'unsure'


def passage_check(rd, Wk, lf0, lf1):
    """A long reading (a passage of its own) found in a copy near the leaves of its unit: its share of words matched, or 0."""
    T = [t[0] for t in mc.tokens(rd)]
    if len(T) < 12: return 0
    lo, hi = pas.stream_range(Wk, max(0, lf0 - 2), lf1 + 3)
    if hi <= lo: return 0
    sm = difflib.SequenceMatcher(None, T, Wk.words[lo:hi], autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks() if b.size >= 2) / len(T)


def collate(keys=None):
    V = pas.vocabulary_en()
    Ws = witnesses(V)
    D = json.load(open(DATA, encoding='utf-8'))
    X = units_of(D); U = {u['id']: u for u in X.units}
    CL = {k: v for k, v in json.load(open(os.path.join(R, 'claims.json'), encoding='utf-8')).items()}
    items = items_of(D, X, CL); I = {it['id']: it for it in items}
    res = collections.defaultdict(dict)   # (item, claim) -> {copy: (status, words, j)}
    PA = {}; cands = []; share = collections.defaultdict(list); COV = {}
    for k in keys or COPIES:
        Wk = Ws[k]
        S, covered = subs_for(items, k, U); COV[k] = covered
        for u in X.units:
            if u['id'] in SKIP: continue
            lfr = None
            parts = [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
            for p, text in parts:
                subs = S.get((u['id'], p), [])
                toks, span = expected(text, subs)
                T = [t[0] for t in toks]; n = len(T)
                a = mc.align(T, Wk) if n >= 8 else None
                if a is None and p != 't' and lfr: a = pas.align_near(T, Wk, *pas.stream_range(Wk, lfr[0] - 1, lfr[1] + 2))
                if a and p == 't': lfr = pas.leaves_of(Wk, a)
                share[(p == 't', k)].append((a[0] if a else 0, n))
                PA[(k, u['id'], p)] = (T, toks, a, span)
                if not a: continue
                for (a0, b0, rd, key) in subs:
                    it = I[key[0]]; c = it['claims'][key[1]]
                    bw = [t[0] for t in mc.tokens(text[a0:b0])] if a0 < b0 else []
                    r_ = check_claim(T, toks, a, span[key], Wk, V, bw, rd, text[a0:b0])
                    if r_[0] in ('na', 'unsure', 'other') and c['kind'] in ('read', 'insert') and len(mc.tokens(rd)) >= 12 and lfr:
                        sh = passage_check(rd, Wk, *lfr)
                        if sh >= 0.75: r_ = ('ok', ['passage %.2f' % sh], None)
                    g1, g2 = span[key]
                    res[key][k] = tuple(r_) + ({'win': mc.near(a, g1, g2, 8), 'before': T[max(0, g1 - 3):g1], 'after': T[g2:g2 + 3],
                                                'E': T[g1:g2], 'Eb': bw},)
                # candidates: places where the OCR reads other words than the text Leidhold gives
                eq = a[2]
                for tag, i1, i2, j1, j2 in a[1]:
                    lo = next((i for i in range(i1 - 1, max(-1, i1 - 8), -1) if i in eq), None)
                    hi = next((i for i in range(i2, min(n, i2 + 8)) if i in eq), None)
                    if lo is None or hi is None: continue
                    if any(toks[i][1] != 'b' for i in range(lo + 1, hi)): continue
                    if any(lo < sp[0] <= hi and sp[0] == sp[1] for sp in span.values()): continue
                    w1, w2 = a[3][lo] + 1, a[3][hi]
                    cands.append({'copy': k, 'unit': u['id'], 'part': p, 'lo': lo, 'hi': hi, 'tt': T[lo + 1:hi], 'w': Wk.words[w1:w2],
                                  'ocr': Wk.original(w1, w2) if w2 > w1 else '', 'j': [w1, w2],
                                  'b': [toks[lo][3] if toks[lo][1] == 'b' else None, toks[hi][2] if toks[hi][1] == 'b' else None]})
        print(k, 'aligned', {tp: round(sum(x * y for x, y in v) / max(1, sum(y for _, y in v)), 3) for (tp, kk), v in share.items() if kk == k}, file=sys.stderr)
    return items, I, res, PA, cands, Ws, X, U, V, COV


GROUPS = {'1725': ['A'], '1729': ['C', 'Cm'], '1738': ['D', 'Dt', 'Db']}
RAWJUNK = re.compile(r'[^\w\s’\'.,;:!?()\-¬"“”‘&*]')


def base_ops(cd, PA, Ws, V):
    """The differences of a candidate place as base places: [(start, end, words, real)], start..end the 1726 letters (start ==
    end: the copy adds words there)."""
    T, toks, a, span = PA[(cd['copy'], cd['unit'], cd['part'])]
    Wk = Ws[cd['copy']]; lo, hi = cd['lo'], cd['hi']
    tt = T[lo + 1:hi]; w = Wk.words[cd['j'][0]:cd['j'][1]]
    out = []
    for i1, i2, ws, j1, j2 in pas.subops(tt, w):
        if i2 > i1: b0, b1 = toks[lo + 1 + i1][2], toks[lo + i2][3]
        else: b0 = b1 = toks[lo + i1][3]
        raws = [Wk.original(cd['j'][0] + j, cd['j'][0] + j + 1) for j in range(j1, j2)]
        rl = bool(ws) and pas.real(tt[i1:i2], list(ws), raws, V) and not any(RAWJUNK.search(r) for r in raws)
        out.append((b0, b1, tuple(ws), rl, tuple(tt[i1:i2])))
    return out


# spellings the later editions change that Leidhold does not record (his note n0007: farther for further), and the OCR's
# readings of the margin, the head and the signature that come into the text
SPELL = [('farther', 'further'), ('connexion', 'connection'), ('ballanc', 'balanc'), ('inconveniencie', 'inconvenience'),
         ('enquir', 'inquir'), ('shew', 'show'), ('chuse', 'choose'), ('compleat', 'complete'), ('beleiv', 'believ'), ('tho', 'though')]
MARGINAL = {'fect', 'fecr', 'fecrt', 'sect', 'art', 'par', 'see', 'above', 'below', 'treatife', 'treatise'}


def spell_inq(tt, ws):
    if pas.spell(list(tt), list(ws)): return True
    def n(x):
        x = ''.join(x).replace('ſ', 's')
        for p_, q in SPELL: x = x.replace(p_, q)
        x = re.sub(r"(?<=[a-z])e?d$", 'd', x); x = re.sub(r'[\'’ ]', '', x)
        return x
    a, b_ = n(tt), n(ws)
    if a == b_: return True
    # an elided e ("oppress'd", "cou'd") and a doubled consonant: the same word
    return re.sub(r'(.)\1', r'\1', a.replace('e', '')) == re.sub(r'(.)\1', r'\1', b_.replace('e', ''))


REFS = re.compile(r'\bfee (?:above|below|the fame|homer|fect|art|treatife)\b|\b(?:above|below) (?:fect|art)\b|\bart of thif fection\b')
HEADW = [[t[0] for t in mc.tokens(h)] for h in ('an inquiry concerning', 'beauty order', 'moral good and evil', 'order harmony and design')]


def strip_heads(ws):
    """The words of a place without a running head the OCR runs into the line."""
    ws = list(ws)
    for h in HEADW:
        for i in range(len(ws) - len(h) + 1):
            if ws[i:i + len(h)] == h: return tuple(ws[:i] + ws[i + len(h):])
    return tuple(ws)


def reads_base(PA, x, unit, part, b0, b1):
    """True where copy x reads the 1726 words at letters b0..b1 of a part (its alignment matches them one after another), None
    where it is not aligned there, False where it reads otherwise."""
    r = PA.get((x, unit, part))
    if not r or not r[2]: return None
    T, toks, a, span = r; eq, m = a[2], a[3]
    if b1 > b0:
        idx = [i for i, t in enumerate(toks) if t[1] == 'b' and t[2] >= b0 and t[3] <= b1]
        if not idx: return None
        idx = [idx[0] - 1] + idx + [idx[-1] + 1]
    else:
        prev = [i for i, t in enumerate(toks) if t[3] <= b0]
        if not prev: return None
        idx = [prev[-1], prev[-1] + 1]
    idx = [i for i in idx if 0 <= i < len(T)]
    if not all(i in eq for i in idx): return None if not any(i in eq for i in idx) else False
    return all(m[idx[k + 1]] == m[idx[k]] + 1 for k in range(len(idx) - 1))


def leidhold_spans(items, prt):
    """{(unit, part): [(a, b)]}: the spans of Leidhold's items that speak of a print (or of no print, his remarks), widened by
    a few letters."""
    out = collections.defaultdict(list)
    for it in items:
        if not any((not c['vs']) or any(PRINT_OF.get(v) == prt for v in c['vs']) or c['kind'] == 'note' for c in it['claims']): continue
        for p, (a, b) in it['ext'].items(): out[(it['unit'], p)].append((a - 3, b + 3))
    return out


def unrecorded(cands, PA, Ws, V, items, U):
    """Places where the copies of a print read other words than the text Leidhold gives for it (the 1726 text with his readings):
    {print: [place]}, a place {unit, part, b0, b1, words, tt, copies, strength}. Two OCRs that agree on real words make a place
    'agree'; one OCR of real words where the other copies are not aligned (or the print has one copy: 1725) a place 'one'.
    Places inside Leidhold's items, spellings, and words of the margin and the head are set aside."""
    MW = {u['id']: {t[0] for t in mc.tokens(html.unescape(re.sub('<[^>]+>', ' ', u.get('margin') or '')))} for u in U.values()}
    P = collections.defaultdict(list)
    for cd in cands:
        prt = next(p for p, ks in GROUPS.items() if cd['copy'] in ks)
        T = PA[(cd['copy'], cd['unit'], cd['part'])][0]
        win = {'j': cd['j'], 'before': T[max(0, cd['lo'] - 2):cd['lo'] + 1], 'after': T[cd['hi']:cd['hi'] + 3], 'tt': cd['tt'], 'w': cd['w']}
        for b0, b1, ws, rl, tt in base_ops(cd, PA, Ws, V):
            P[(prt, cd['unit'], cd['part'])].append((b0, b1, ws, rl, tt, cd['copy'], win))
    out = collections.defaultdict(list)
    for prt in GROUPS:
        LS = leidhold_spans(items, prt)
        for (prt_, unit, part), L in P.items():
            if prt_ != prt: continue
            L.sort(); used = set()
            for i, x in enumerate(L):
                if i in used: continue
                b0, b1, ws, rl, tt, k, win = x
                if any(a <= b1 and b0 <= b for a, b in LS.get((unit, part), [])): continue
                ws = strip_heads(ws)
                wsx = [w for w in ws if not (w in MARGINAL or w in MW.get(unit, ()) or (len(w) == 1 and w not in ('a', 'i', 'o')) or re.fullmatch(r'[ivxlc]+|\d+', w))]
                if not tt and not wsx: continue
                if ws and spell_inq(tt, ws): continue
                if not tt and (list(ws) == list(win['after'][:len(ws)]) or list(ws) == list(win['before'][-len(ws):])): continue   # a catchword
                if REFS.search(' '.join(ws)): continue   # a reference of the margin run into the line
                same = [j for j, y in enumerate(L) if j != i and y[5] != k and y[0] <= b1 + 1 and b0 <= y[1] + 1 and y[2] == ws]
                for j in same: used.add(j)
                ks = sorted({k} | {L[j][5] for j in same})
                if not ws and len(tt) > 6: continue   # a run of words that the OCR of both copies lacks: a line lost, or a note of the copy
                place = {'unit': unit, 'part': part, 'b0': b0, 'b1': b1, 'words': ' '.join(ws), 'tt': ' '.join(tt), 'copies': ks,
                         'at': dict([(k, win)] + [(L[j][5], L[j][6]) for j in same])}
                if len(ks) >= 2 and (rl or not ws):
                    out[prt].append(dict(place, strength='agree')); continue
                if not rl: continue
                others = [reads_base(PA, y, unit, part, b0, b1) for y in GROUPS[prt] if y not in ks]
                if any(o is True for o in others): continue
                out[prt].append(dict(place, strength='one'))
    return out


# ---------- a second OCR: tesseract on the lines of a place ----------
TESS = os.path.join(R, 'tess')
TENV = dict(os.environ, OMP_THREAD_LIMIT='1')


def tess_tokens(Wk, j1, j2, pad=3):
    """The folded words tesseract (5.3.4, eng, --psm 6) reads on the full lines of a copy that hold its stream tokens j1-pad ..
    j2+pad (from the page image of archive.org, 2000 pixels wide): cached in work/inquiry/changes/tess/."""
    a, b = max(0, j1 - pad), min(len(Wk.toks), max(j2, j1 + 1) + pad)
    fn = os.path.join(TESS, '%s_%d_%d.txt' % (Wk.key, a, b))
    if not os.path.exists(fn):
        os.makedirs(TESS, exist_ok=True); txt = []
        for lf, im in Wk.crop(list(range(a, b)), pad_lines=0, maxw=2200):
            png = fn[:-4] + '_%d_%d.png' % (lf, threading.get_ident())
            im.save(png)
            r = subprocess.run(['tesseract', png, '-', '-l', 'eng', '--psm', '6'], capture_output=True, text=True, env=TENV)
            txt.append(r.stdout); os.remove(png)
        with open(fn + '.%d' % threading.get_ident(), 'w', encoding='utf-8') as f: f.write('\n'.join(txt))
        os.replace(fn + '.%d' % threading.get_ident(), fn)
    t = open(fn, encoding='utf-8').read()
    t = re.sub(r'-\s*\n\s*', '', t)   # a word divided at a line end
    return [x[0] for x in mc.tokens(t)]


def contains(tk, seq):
    n = len(seq)
    return n > 0 and any(tk[i:i + n] == seq for i in range(len(tk) - n + 1))


def tess_judge(tk, before, after, X, Y):
    """What tesseract reads between the words before and after: 'X' (nearer the words X), 'Y' (nearer the words Y), or None.
    The anchors are the words before and after as tesseract reads them (a word with three quarters of their letters)."""
    before, after, X, Y = list(before), list(after), list(X), list(Y)
    bx, by = before + X + after, before + Y + after
    cx, cy = contains(tk, bx), contains(tk, by)
    if cx and not cy: return 'X'
    if cy and not cx: return 'Y'
    vocab = set(bx) | set(by)
    def near(w):
        if w in vocab: return w
        best = max(vocab, key=lambda v: difflib.SequenceMatcher(None, w, v).ratio(), default=None)
        return best if best and len(w) >= 3 and difflib.SequenceMatcher(None, w, best).ratio() >= 0.75 else w
    tn = [near(w) for w in tk]
    nb = len(before); best = None
    for E, inner in ((bx, X), (by, Y)):
        m = {}
        for bl in difflib.SequenceMatcher(None, E, tn, autojunk=False).get_matching_blocks():
            for q in range(bl.size): m[bl.a + q] = bl.b + q
        lo = next((i for i in range(nb - 1, -1, -1) if i in m), None)
        hi = next((i for i in range(nb + len(inner), len(E)) if i in m), None)
        if lo is None or hi is None or m[hi] <= m[lo]: continue
        miss = (nb - 1 - lo) + (hi - nb - len(inner))
        if best is None or miss < best[0]: best = (miss, lo, hi - nb - len(inner), m[lo], m[hi])
    if best is None or best[0] > 3: return None
    _, lo, ha, j1, j2 = best
    seg = tk[j1 + 1:j2]
    X2, Y2 = before[lo + 1:] + X + after[:ha], before[lo + 1:] + Y + after[:ha]
    if seg == X2: return 'X'
    if seg == Y2: return 'Y'
    return {'ok': 'X', 'base': 'Y'}.get(judge_letters(seg, X2, Y2))


def claim_status(it, ci, res):
    """'ok' where the OCR of a copy of the print reads Leidhold's words at their place and none reads the 1726 words; 'base' where
    one reads the 1726 words and none Leidhold's; else 'open'."""
    c = it['claims'][ci]; r = res.get((it['id'], ci), {})
    st = [r[k][0] for k in COPIES if applies(c, k) and k in r]
    if 'ok' in st and 'base' not in st: return 'ok'
    if 'base' in st and 'ok' not in st: return 'base'
    return 'open'


def second_ocr(items, res, UR, Ws):
    """Tesseract on the lines of every open claim and every candidate place, in each copy: {('c', item, claim, copy) | ('u',
    print, n, copy): 'X' | 'Y' | None}; X Leidhold's words (or the OCR's words of a candidate), Y the 1726 words."""
    jobs = []
    for it in items:
        for ci, c in enumerate(it['claims']):
            if c['kind'] not in TEXT_KINDS or claim_status(it, ci, res) == 'ok': continue
            for k, r in res.get((it['id'], ci), {}).items():
                if r[3]['win'] and applies(c, k): jobs.append((('c', it['id'], ci, k), k, r[3]['win'], r[3]['before'], r[3]['after'], r[3]['E'], r[3]['Eb']))
    for prt, L in UR.items():
        for n, pl in enumerate(L):
            for k, w in pl['at'].items():
                j1, j2 = w['j']
                jobs.append((('u', prt, n, k), k, (j1, j2), w['before'], w['after'], w['w'], w['tt']))
    need = sorted({(k, lf) for _, k, (j1, j2), *_ in jobs for j in range(max(0, j1 - 3), min(len(Ws[k].toks), max(j2, j1 + 1) + 3)) for lf, _ in Ws[k].place(j)})
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda kl: Ws[kl[0]].image(kl[1]), need))
    def one(job):
        key, k, (j1, j2), before, after, X, Y = job
        tk = tess_tokens(Ws[k], j1, j2)
        return key, tess_judge(tk, before, after, X, Y)
    with ThreadPoolExecutor(6) as ex: out = dict(ex.map(one, jobs))
    print('second OCR: %d places, %d page images' % (len(jobs), len(need)), collections.Counter(v for v in out.values()), file=sys.stderr)
    return out


# ---------- the claims a script checks on the whole stream: long passages, absences, the order of articles ----------
def unit_leaves(PA, Ws, X, k):
    """{unit: (first leaf, last leaf)} of a copy, from the alignment of each unit's text; a unit not aligned takes the last leaf
    of the unit before and the first of the unit after."""
    ids = [u['id'] for u in X.units]
    got = {}
    for uid in ids:
        r = PA.get((k, uid, 't'))
        if r and r[2]: got[uid] = pas.leaves_of(Ws[k], r[2])
    out = {}
    for n, uid in enumerate(ids):
        if uid in got: out[uid] = got[uid]; continue
        prev = next((got[x][1] for x in reversed(ids[:n]) if x in got), 0)
        nxt = next((got[x][0] for x in ids[n + 1:] if x in got), len(Ws[k].leaves) - 1)
        out[uid] = (prev, max(prev, nxt))
    return out


def share_in(R, Wk, lf0, lf1):
    lo, hi = pas.stream_range(Wk, max(0, lf0), min(len(Wk.leaves) - 1, lf1))
    return pas_share(R, Wk.words[lo:hi]) if hi > lo else 0


def margin_count(Ws, k):
    """The words a copy's OCR has beside the column of the text (left or right of it by a twentieth of its width), pages of the
    text only (leaves with twenty lines or more)."""
    x = open(xml_path(k), encoding='utf-8', errors='replace').read(); n = 0
    for obj in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        lines = []
        for l in re.findall(r'<LINE[^>]*>(.*?)</LINE>', obj, re.S):
            ws = [list(map(int, c.split(',')[:4])) for c in re.findall(r'<WORD coords="([^"]*)"', l)]
            if ws: lines.append([(min(a[0], a[2]), max(a[0], a[2])) for a in ws])
        full = [l for l in lines[1:] if len(l) >= 4]
        if len(lines) < 20 or len(full) < 10: continue
        lft = statistics.median(l[0][0] for l in full); rgt = statistics.median(l[-1][1] for l in full); w = rgt - lft
        n += sum(1 for l in lines[1:] for a, b in l if (a < lft - 0.05 * w and b <= lft + 0.01 * w) or (b > rgt + 0.05 * w and a >= rgt - 0.01 * w))
    return n


def margin_words(k):
    """{leaf: [folded words beside the column, in reading order]} of a copy (as margin_count finds them)."""
    x = open(xml_path(k), encoding='utf-8', errors='replace').read(); out = {}
    for lf, obj in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
        lines = []
        for l in re.findall(r'<LINE[^>]*>(.*?)</LINE>', obj, re.S):
            ws = [(t, list(map(int, c.split(',')[:4]))) for c, t in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', l)]
            if ws: lines.append([(t, min(a[0], a[2]), max(a[0], a[2])) for t, a in ws])
        full = [l for l in lines[1:] if len(l) >= 4]
        if len(full) < 5: continue
        lft = statistics.median(l[0][1] for l in full); rgt = statistics.median(l[-1][2] for l in full); w = rgt - lft
        mw = [t for l in lines[1:] for t, a, b in l if (a < lft - 0.04 * w and b <= lft + 0.01 * w) or (b > rgt + 0.04 * w and a >= rgt - 0.01 * w)]
        out[lf] = [x[0] for x in mc.tokens(html.unescape(' '.join(mw)))]
    return out


def margin_checks(LV, U):
    """{(unit, print): (status, best share)}: B's marginal title of a unit found among the words beside the column of the leaves
    where the unit begins in a copy of the print (letters, a run of at least nine tenths)."""
    MW = {k: margin_words(k) for k in COPIES if k != 'A'}
    out = {}
    for uid, u in U.items():
        if not u.get('margin'): continue
        tl = ''.join(t[0] for t in mc.tokens(html.unescape(re.sub('<[^>]+>', ' ', u['margin']))))
        for prt, ks in (('1729', ['C', 'Cm']), ('1738', ['D', 'Dt', 'Db'])):
            best = 0
            for k in ks:
                lf0, lf1 = LV[k][uid]
                ml = ''.join(w for lf in range(lf0, min(lf0 + 2, lf1 + 1) + 1) for w in MW[k].get(lf, []))
                if not ml: continue
                sm = difflib.SequenceMatcher(None, tl, ml, autojunk=False)
                best = max(best, sum(b.size for b in sm.get_matching_blocks() if b.size >= 3) / max(1, len(tl)))
            out[(uid, prt)] = ('ok' if best >= 0.9 else 'open', round(best, 2))
    return out


def stream_checks(items, PA, Ws, X, U):
    """{(item, claim): (status, why)} for the claims a script settles on a copy's whole stream: a long passage a version adds
    ('passage': nine tenths of its words in runs; 'nopassage': hardly any), the 1726 words a version lacks ('absent'), the
    place of two articles in 1725 ('order'), farther for further, the numbers and the margins of 1725."""
    LV = {k: unit_leaves(PA, Ws, X, k) for k in COPIES}
    out = {}
    for it in items:
        for ci, c in enumerate(it['claims']):
            kd = c['kind']
            if kd not in ('passage', 'nopassage', 'absent', 'order', 'farther', 'arabic', 'nomargins'): continue
            ks = [k for k in COPIES if applies(c, k)]
            st, why = 'open', ''
            if kd in ('passage', 'nopassage'):
                R = [t[0] for t in mc.tokens(c['reading'])]
                sh = {k: share_in(R, Ws[k], LV[k][it['unit']][0] - 3, LV[k][it['unit']][1] + 20) for k in ks}
                if kd == 'passage' and sh and (max(sh.values()) >= 0.85 or sum(v >= 0.75 for v in sh.values()) >= 2):
                    st, why = 'ok', 'the OCR has %d%% of its words (copy %s)' % (round(100 * max(sh.values())), max(sh, key=sh.get))
                if kd == 'nopassage' and sh and max(sh.values()) <= 0.2: st, why = 'ok', 'the OCR has not its words'
                if st == 'open': why = 'shares %s' % {k: round(v, 2) for k, v in sh.items()} if sh else 'no copy of the version'
            elif kd == 'absent':
                u = U[it['unit']]
                Bw = [t[0] for p, (a, b) in it['ext'].items() for t in mc.tokens(part_text(u, p)[a:b])] if it['ext'] else \
                    [t[0] for t in mc.tokens(u['text'])]
                sh = {k: share_in(Bw, Ws[k], LV[k][it['unit']][0] - 2, LV[k][it['unit']][1] + 2) for k in ks}
                if sh and max(sh.values()) <= 0.3: st, why = 'ok', 'the OCR has not the 1726 words (at most %d%%)' % round(100 * max(sh.values()))
                elif sh: why = 'shares %s' % {k: round(v, 2) for k, v in sh.items()}
            elif kd == 'order':
                pa = [copy_page(PA, Ws, 'A', uid, 't', 0) for uid in ('II.7.3', 'II.7.4')]
                pn = [int(p) for p in pa if p and str(p).isdigit()]
                if len(pn) == 2 and all(244 <= p <= 248 for p in pn): st, why = 'ok', 'the 1725 film has the two articles on pp. %d and %d' % tuple(pn)
            elif kd == 'farther':
                n = collections.Counter()
                for k in ks:
                    for u in X.units:
                        r = PA.get((k, u['id'], 't'))
                        if not r or not r[2]: continue
                        T, toks, al, span = r
                        for i, t in enumerate(T):
                            if t != 'further' or toks[i][1] != 'b': continue
                            if i in al[2]: n[(k, 'further')] += 1
                            elif any(a <= i < b and 'farther' in Ws[k].words[j1:j2] for tag, a, b, j1, j2 in al[1]): n[(k, 'farther')] += 1
                far = sum(v for (k, w), v in n.items() if w == 'farther'); fur = sum(v for (k, w), v in n.items() if w == 'further')
                if far >= 10 * max(1, fur - 4 * len(ks)): st, why = 'ok', 'the OCR reads farther %d times, further %d times' % (far, fur)
                else: why = 'the OCR reads farther %d times, further %d times' % (far, fur)
            elif kd == 'arabic':
                n = collections.Counter()
                for u in X.units:
                    if not u['id'].startswith('I.') or not re.match(r'[IVXL]+\.', u['text']): continue
                    r = PA.get(('A', u['id'], 't'))
                    if not r or not r[2] or 0 not in r[2][3] and 1 not in r[2][3]: continue
                    j = r[2][3].get(0, r[2][3].get(1)); t = Ws['A'].toks[j]
                    line = ' '.join(w for w, _ in Ws['A'].leaves[t[1]][2][t[2]])
                    n['arabic' if re.match(r'\W{0,3}\d{1,2}\s*[.,]', line) else ('roman' if re.match(r'\W{0,3}[IVXLl1]+\s*[.,]', line) else 'other')] += 1
                if n['arabic'] >= 5 * max(1, n['roman']): st, why = 'ok', 'the article numbers of Treatise I in the 1725 film: %d arabic, %d roman' % (n['arabic'], n['roman'])
                else: why = str(dict(n))
            elif kd == 'nomargins':
                m = margin_count(Ws, 'A'); mc_ = margin_count(Ws, 'C')
                if m <= 5 and mc_ >= 50: st, why = 'ok', 'words beside the column: %d in the 1725 film, %d in the 1729 film' % (m, mc_)
                else: why = 'words beside the column: %d (1725), %d (1729)' % (m, mc_)
            out[(it['id'], ci)] = (st, why)
    return out, LV


# ---------- the lists: the errata of 1726, the Alterations and Additions, the Corrigenda of 1738 ----------
ERRATA = ('inquiryintoorigi1726hutc', os.path.join(IW, 'ia', 'djvu.xml'))   # the Boston copy of 1726, the edition's own scans


def list_entries(Wk, leaves):
    """The entries of a list of corrections on the given leaves of a copy: [(page, folded words)], an entry from "P. <n>." to the
    next."""
    raw = []
    for lf in leaves:
        for li in Wk.body.get(lf, range(len(Wk.leaves[lf][2]))):
            raw.append(' '.join(w for w, _ in Wk.leaves[lf][2][li]))
    t = re.sub(r'-\s*\n', '', '\n'.join(raw))
    parts = re.split(r'(?:^|(?<=[\s.;,]))(?:P|p|Page|PAge)\s*[.,;:]?\s*(\d{1,3})\s*[.,]', t)
    out = []
    for k in range(1, len(parts) - 1, 2):
        out.append((parts[k], [x[0] for x in mc.tokens(parts[k + 1])]))
    return out, [x[0] for x in mc.tokens(t)]


def in_entry(R, ents, page):
    """The words R stand in an entry of the page (or, for a long reading, anywhere in the list)."""
    for pg, ws in ents:
        if len(R) < 3 and page is not None and not (str(pg) == str(page) or (str(pg).isdigit() and str(page).isdigit() and abs(int(pg) - int(page)) <= 1)):
            continue
        if contains(ws, R): return True
        if len(R) >= 3:
            sm = difflib.SequenceMatcher(None, ''.join(R), ''.join(ws), autojunk=False)
            if sum(b.size for b in sm.get_matching_blocks() if b.size >= 4) >= 0.85 * len(''.join(R)): return True
    return False


def copy_page(PA, Ws, k, unit, part, a):
    """The printed page of copy k at letter a of a part, from its alignment."""
    r = PA.get((k, unit, part))
    if not r or not r[2]: return None
    T, toks, al, span = r; m = al[3]
    i = next((i for i, t in enumerate(toks) if t[1] == 'b' and t[3] > a), None)
    if i is None: return None
    js = [m[x] for x in range(i, min(len(T), i + 20)) if x in m] or [m[x] for x in range(i, max(-1, i - 20), -1) if x in m]
    if not js: return None
    return Ws[k].pn.get(Ws[k].toks[js[0]][1])


def list_checks(items, PA, Ws, U, V):
    """The claims on the three lists checked against their OCR: {(item, claim): (status, why)}; status 'ok' or 'open'. A reading
    is confirmed where the entry for its page has its words (a long one: where the list has nine tenths of them); "not in the
    Alterations" where the booklet has hardly any of the 1726 words."""
    Wa = Ws['Alt']
    alt_ents, alt_all = list_entries(Wa, range(len(Wa.leaves)))
    We = mc.Witness(ERRATA[1], ERRATA[0], IMG, 'b26', vocab=V); We.key = 'B26'
    e_leaf = next(lf for lf in range(60) if any('ERRATA' in w for l in We.leaves[lf][2] for w, _ in l))
    err_ents, err_all = list_entries(We, [e_leaf])
    ap = {}
    for k in ('D', 'Dt'):
        Wk = Ws[k]
        last = max(lf for lf, p in Wk.pn.items() if str(p).isdigit() and int(p) <= 304 and lf > 100)
        lvs = [lf for lf in range(last + 1, len(Wk.leaves)) if Wk.body.get(lf)]
        ap[k] = list_entries(Wk, lvs) + (lvs,)
    out = {}
    for it in items:
        u = U[it['unit']]
        for ci, c in enumerate(it['claims']):
            v = c['vs'][0] if c['vs'] else None
            if v not in ('Alt', 'Be', 'Dc'): continue
            R = [t[0] for t in mc.tokens(c['reading'])]
            p, (a, b) = next(iter(it['ext'].items())) if it['ext'] else ('t', (0, 0))
            Bw = [t[0] for t in mc.tokens(part_text(u, p)[a:b])] if it['ext'] else []
            st, why = 'open', ''
            if v == 'Be':
                pg = b_page(u, a)
                if c['kind'] == 'read' and R and in_entry(R, err_ents, pg): st, why = 'ok', 'the errata list has it under p. %s' % pg
                elif c['kind'] == 'omit' and Bw and in_entry(['dele'] + Bw, err_ents, pg): st, why = 'ok', 'the errata list deletes it under p. %s' % pg
            elif v == 'Alt':
                pg = copy_page(PA, Ws, 'A', it['unit'], p, a)
                if c['kind'] == 'alt-read' and R and (in_entry(R, alt_ents, pg) or (len(R) >= 12 and pas_share(R, alt_all) >= 0.9)):
                    st, why = 'ok', 'the booklet has it' + (' under p. %s' % pg if pg else '')
                elif c['kind'] == 'alt-add' and len(Bw) >= 4 and pas_share(Bw, alt_all) >= 0.85: st, why = 'ok', 'the booklet has the 1726 words'
                elif c['kind'] == 'alt-note' and R and pas_share(R, alt_all) >= 0.85: st, why = 'ok', 'the booklet has the note'
                elif c['kind'] in ('alt-omit', 'alt-omitnote') and len(Bw) >= 6 and pas_share(Bw, alt_all) <= 0.3: st, why = 'ok', 'the booklet has not the 1726 words'
            else:
                for k in ('Dt', 'D'):
                    ents, allw, lvs = ap[k]
                    pg = copy_page(PA, Ws, k, it['unit'], p, a)
                    if c['kind'] in ('read', 'insert', 'footnote') and R and (in_entry(R, ents, pg) or (len(R) >= 12 and pas_share(R, allw) >= 0.9)):
                        st, why = 'ok', 'the appendix (copy %s) has it' % k + (' under p. %s' % pg if pg else ''); break
                    if c['kind'] == 'omit' and Bw and in_entry(['dele'] + Bw, ents, pg): st, why = 'ok', 'the appendix (copy %s) deletes it under p. %s' % (k, pg); break
            out[(it['id'], ci)] = (st, why)
    return out, {'alt': (Wa, alt_ents), 'errata': (We, e_leaf), 'appendix': ap}


def pas_share(R, S):
    """The share of the words R found in the stream S in runs of two or more."""
    if not R: return 0
    sm = difflib.SequenceMatcher(None, R, S, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks() if b.size >= 2) / len(R)


def cmd_stats():
    items, I, res, PA, cands, Ws, X, U, V, COV = collate()
    C = collections.Counter()
    for it in items:
        for ci, c in enumerate(it['claims']):
            r = res.get((it['id'], ci), {})
            sts = tuple(sorted({v[0] for v in r.values()}))
            C[(c['kind'], tuple(c['vs'])[:1], sts)] += 1
    for k, n in sorted(C.items(), key=lambda x: -x[1])[:80]: print(n, k)
    print('cands', len(cands), collections.Counter(c['copy'] for c in cands))
    UR = unrecorded(cands, PA, Ws, V, items, U)
    for prt, L in sorted(UR.items()): print(prt, collections.Counter(x['strength'] for x in L))
    json.dump(UR, open(os.path.join(R, 'unrecorded.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump({'res': {'%s|%d' % k: v for k, v in res.items()}, 'cands': cands}, open(os.path.join(R, 'stats.json'), 'w', encoding='utf-8'), ensure_ascii=False)


# ---------- the notes the parser does not take apart: their claims by hand ----------
def expand(t, ver):
    """Leidhold's text of a long reading for one version: of adjacent alternatives "[C (p. xxi): this third Edition] [D1 (p. xxi):
    this Edition]" the one of the version (none: the group is dropped); "word (D1, p. 221: towards)": the word, or for the
    version the alternative."""
    def alt(m):
        for g in re.finditer(r'\[((?:%s)(?:, %s)*) \([^)]*\):\s*([^\]]*)\]' % (SIG, SIG), m.group(0)):
            if any(ver in VERS[x] for x in g.group(1).split(', ')): return g.group(2)
        return ''
    t = re.sub(r'(?:\[(?:%s)(?:, %s)* \([^)]*\):[^\]]*\]\s*)+' % (SIG, SIG), lambda m: alt(m) + ' ', t)
    def word(m):
        sig = [x.strip() for x in re.findall(SIG, m.group(2))]
        return (m.group(3) if any(ver in VERS[x] for x in sig) else m.group(1))
    t = re.sub(r'([\w’]+) \(((?:%s)(?:, (?:%s))*), p\. \d+: ([^)]*)\)' % (SIG, SIG), word, t)
    return re.sub(r'\s+([,.;:])', r'\1', re.sub(r'\s+', ' ', t)).strip()


def special_claims(v):
    """The claims of the notes that claims_of does not take apart, or None."""
    s = body(v); k = v['id']
    def c(vs, loc, kind, reading=''): return {'vs': VERS[vs] if vs in VERS else [vs], 'loc': loc, 'kind': kind, 'reading': reading, 'sig': [vs]}
    if k == 'n0038':
        t = s.split('D2, D3 (p. xxi): ', 1)[1]
        return [c('A', '(p. xi)', 'omit')] + [dict(c(x, '(p. xxi)', 'read', strip_ed(expand(t, x))), vs=[x]) for x in ('C', 'D1', 'D2', 'D3')]
    if k == 'n0940':
        t = s.split('D (p. 221): ', 1)[1]
        return [c('C', '(p. 221)', 'read', expand(t, 'C'))] + [dict(c(x, '(p. 221)', 'read', expand(t, x)), vs=[x]) for x in ('D1', 'D2', 'D3')]
    if k == 'n0185':
        return [c('A', '(p. 28)', 'read', 'which we are in'), c('D2', '(p. 31)', 'note', 'Omitted in D2, D3 (p. 31)'), c('D3', '(p. 31)', 'note', 'Omitted in D2, D3 (p. 31)')]
    if k == 'n0197':
        return [c('A', '(p. 29)', 'read', 'which cannot be omitted; which is this'), c('C', '(p. 34)', 'note', s), c('D1', '(p. 34)', 'note', s), c('D2', '(p. 33)', 'note', s)]
    if k == 'n0592':
        return [c('A', '(p. 135)', 'omit'), c('C', '(p. 154)', 'read', ', and especially toward ourselves'), c('D', '(p. 155)', 'read', ', and especially toward ourselves')]
    if k == 'n0435':
        return [c('C', '(p. 100)', 'omit'), c('D', '(p. 100)', 'omit'), c('Dc', '[Corrigenda, p. 310]', 'footnote', '*See Cic. de Nat. Deor. Lib. I. c. 27.')]
    if k in ('n0574', 'n0574.2'):   # two paragraphs not in C and D; fourteen new pages
        t = strip_ed(re.sub(r'^.*?pages are added:\s*', '', s))
        return [c('C', '(p. 137)', 'absent'), c('D', '(p. 138)', 'absent')] + ([c('C', '(p. 137)', 'passage', t), c('D', '(p. 138)', 'passage', t)] if k == 'n0574' else [])
    if k == 'n0722':
        t = strip_ed(re.sub(r'^.*?renumbered accordingly\.\s*', '', s))
        return [c('D3', '(pp. 177–78)', 'passage', t), c('D1', '(pp. 177–78)', 'nopassage', t)]
    if k == 'n0773':
        t = strip_ed(re.sub(r'^.*?read as follows:\s*', '', s))
        return [c('D2', '(pp. 187–88)', 'passage', t), c('D3', '(pp. 187–88)', 'passage', t)]
    if k == 'n0754':
        t = strip_ed(re.sub(r'^.*?instruct to delete the number\.\)\s*', '', s))
        return [c('C', '(pp. 182–83)', 'passage', t), c('D', '(pp. 183–84)', 'passage', t), c('Dc', '[Corrigenda, p. 310]', 'special', 'instruct to delete the number.')]
    if k == 'n0003': return [c('A', '', 'absent')]
    if k == 'n0450': return [c('C', '', 'between', s), c('D', '', 'between', s)]
    if k == 'n0040': return [c('C', '', 'between', s), c('D', '', 'between', s)]
    if k == 'n0001': return [c('A1', '', 'title', s)]
    if k == 'n0112': return [c('A', '', 'note', s), c('C', '', 'note', s), c('D', '', 'note', s)]
    if k == 'n0680': return [c('D', '(p. 167)', 'margin', 'No marginal heading')]
    if k == 'n0735': return [c('Dc', '[Corrigenda, p. 310]', 'special', s)]
    if k in ('n1080', 'n1095', 'n1095.2'): return [c('A', '(pp. 244–48)', 'order', s)] + ([c('Alt', '(p. 21)', 'alt-add')] if k == 'n1080' else [])
    if k == 'n1172': return [c('C', '(p. 292)', 'note', s), c('D1', '(p. 292)', 'note', s), c('D3', '(p. 292)', 'note', s)]
    if k == 'n0007': return [c('C', '', 'farther', s), c('D', '', 'farther', s)]
    if k == 'n0042': return [c('A', '', 'arabic', s)]
    if k == 'n0044': return [c('A', '', 'nomargins', s)]
    return None


def cmd_parse():
    D = json.load(open(DATA, encoding='utf-8'))
    C = collections.Counter(); out = {}
    for v in D['vars']:
        cl = special_claims(v) or claims_of(v); out[v['id']] = cl
        for c in cl: C[(c['kind'], tuple(sorted(set(c['vs']))))] += 1
    os.makedirs(R, exist_ok=True)
    json.dump(out, open(os.path.join(R, 'claims.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, n in sorted(C.items(), key=lambda x: -x[1]): print(n, k)
    print('claims', sum(C.values()), 'notes', len(out))


if __name__ == '__main__' and sys.argv[1:] == ['parse']:
    cmd_parse()

if __name__ == '__main__' and sys.argv[1:] == ['stats']:
    cmd_stats()

if __name__ == '__main__' and sys.argv[1:] == ['tess']:
    items, I, res, PA, cands, Ws, X, U, V, COV = collate()
    UR = unrecorded(cands, PA, Ws, V, items, U)
    T2 = second_ocr(items, res, UR, Ws)
    json.dump(UR, open(os.path.join(R, 'unrecorded.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump({'|'.join(map(str, k)): v for k, v in T2.items()}, open(os.path.join(R, 'tess.json'), 'w'), indent=0)

if __name__ == '__main__' and sys.argv[1:] == ['lists']:
    items, I, res, PA, cands, Ws, X, U, V, COV = collate()
    LC, _ = list_checks(items, PA, Ws, U, V)
    print(collections.Counter((CLAIM_V(I, k), v[0]) for k, v in LC.items()))
    for k, v in LC.items():
        if v[0] != 'ok': c = I[k[0]]['claims'][k[1]]; print(k, c['vs'][0], c['kind'], c['loc'], c['reading'][:60])

if __name__ == '__main__' and sys.argv[1:] == ['streams']:
    items, I, res, PA, cands, Ws, X, U, V, COV = collate()
    SC, LV = stream_checks(items, PA, Ws, X, U)
    for k, v in sorted(SC.items()): print(k, I[k[0]]['claims'][k[1]]['kind'], I[k[0]]['claims'][k[1]]['vs'], v)

if __name__ == '__main__' and sys.argv[1:] == ['margins']:
    items, I, res, PA, cands, Ws, X, U, V, COV = collate()
    LV = {k: unit_leaves(PA, Ws, X, k) for k in COPIES}
    M = margin_checks(LV, U)
    print(collections.Counter((k[1], v[0]) for k, v in M.items()))
    for k, v in sorted(M.items()):
        if v[0] == 'open': print(k, v, U[k[0]]['margin'][:60])


# ---------- the places to read (round 1) ----------
SMALLW = {'a', 'i', 'o'} | {mc.fold(w) for w in 'an as at be by do he if in is it me my no of on or so to up us we ye'.split()}
PER = 22   # images an agent reads at most
SAMPLE = {'confirmed': 25, 'dropped': 20, 'double': 25, 'margins': 10}


def plausible(tt, ws, V):
    """OCR words that may be a reading of the print: common words (thirty uses or more in the English texts of the collection),
    no letters alone, and more than one letter from the 1726 words."""
    tt, ws = list(tt), list(ws)
    if any((len(w) <= 2 and w not in SMALLW) or V.get(w, 0) < 30 for w in ws): return False
    if ws and tt and mc.lev(''.join(tt), ''.join(ws)) <= 1: return False
    return True


def best_copy(prt, ver, have):
    """The copy a reader sees for a print (and version): the ECCO film where it is aligned, else another copy of that version."""
    order = {'1725': ['A'], '1729': ['C', 'Cm'], '1738': {'D1': ['Db', 'D'], 'D2': ['D', 'Dt'], 'D3': ['D', 'Dt']}.get(ver, ['D', 'Dt', 'Db'])}[prt]
    return next((k for k in order if k in have), None)


def jwin(PA, k, unit, p, a, b, reach=40):
    """The stream window (j1, j2) of a copy around letters a..b of a part, from its alignment, or None."""
    r = PA.get((k, unit, p))
    if not r or not r[2]: return None
    T, toks, al, span = r
    ks = [i for i, t in enumerate(toks) if t[1] == 'b' and t[3] > a and t[2] < max(b, a + 1)]
    if not ks:
        k0 = next((i for i, t in enumerate(toks) if t[1] == 'b' and t[2] >= a), len(toks) - 1); ks = [k0]
    return pas.jrange(al, ks[0], ks[-1] + 1, reach)


def label(Ws, k, lf):
    return '%s (%s), leaf %d, p. %s' % (WIT[k][3], WIT[k][5], lf, Ws[k].pn.get(lf) or '?')


def crop_img(Ws, k, j, fn, ctx=4):
    Wk = Ws[k]; j1, j2 = j
    lo = max(0, j1 - ctx); hi = min(len(Wk.toks), max(j2, j1 + 1) + ctx)
    mc.stack([(label(Ws, k, lf), im) for lf, im in Wk.crop(range(lo, hi), pad_lines=1)], fn, width=1000)
    return [Wk.toks[lo][1]]


def page_img(Ws, k, lf, width=1100):
    fn = os.path.join(R, 'pages', '%s_n%d.jpg' % (k, lf))
    if not os.path.exists(fn): mc.stack([(label(Ws, k, lf) + ', whole page', Ws[k].page(lf, width=width))], fn, width=width)
    return fn


def strip_img(Ws, k, lf, li, fn, n=10):
    """The lines li..li+n of a leaf across the whole width of the page (the text and both margins)."""
    from PIL import Image
    Wk = Ws[k]; wd, ht, lines = Wk.leaves[lf]
    l1 = min(len(lines) - 1, li + n)
    ys = [b for l in lines[li:l1 + 1] for _, b in l]
    y0 = min(b[1] for b in ys); y1 = max(b[3] for b in ys)
    im = Image.open(Wk.image(lf)); f = im.width / wd
    c = im.crop((0, max(0, int((y0 - 40) * f)), im.width, min(im.height, int((y1 + 30) * f)))).convert('L')
    mc.stack([(label(Ws, k, lf) + ', the lines and both margins', c)], fn, width=1100)


def places():
    """The places to read and the claims the scripts settle."""
    items, I, res, PA, cands, Ws, X, U, V, COV = collate()
    UR = unrecorded(cands, PA, Ws, V, items, U)
    T2 = second_ocr(items, res, UR, Ws)
    LC, LS = list_checks(items, PA, Ws, U, V)
    SC, LV = stream_checks(items, PA, Ws, X, U)
    MG = margin_checks(LV, U)
    rnd = random.Random(1726)
    settled = {}   # (item, claim) -> (how, why)
    out = []

    def add(key, kind, unit, where, prt, k=None, j=None, text=None, a=0, b=0, pages=(), **kw):
        it = {'key': key, 'kind': kind, 'unit': unit, 'where': where, 'edition': prt}
        if text is not None: it['before'], it['words'], it['after'] = pas.context(text, a, b)
        it.update(kw); it['_crop'] = (k, j); it['_pages'] = list(pages)
        out.append(it); return it

    # 1. Leidhold's claims on the text
    want = collections.defaultdict(list)   # (item, print, version) -> claims to read
    for it in items:
        for ci, c in enumerate(it['claims']):
            kd = c['kind']; key = (it['id'], ci)
            if key in LC:
                if LC[key][0] == 'ok': settled[key] = ('list', LC[key][1])
                continue
            if key in SC:
                if SC[key][0] == 'ok': settled[key] = ('stream', SC[key][1])
                else: settled[key] = ('open', SC[key][1])
                continue
            if kd == 'omit' and it['ext']:
                p0, (a0, b0) = next(iter(it['ext'].items())); txt = part_text(U[it['unit']], p0)
                whole = re.match(r'(?:Entire article|Article not in|Entire paragraph|Paragraph (?:not in|omitted))', body({'content': it['content']}))
                if whole or sum(b_ - a_ for p_, (a_, b_) in it['ext'].items() if p_ == p0) >= 0.8 * len(txt):
                    Bw = [t[0] for t in mc.tokens(txt if whole else txt[a0:b0])]
                    ks = [k for k in COPIES if applies(c, k)]
                    sh = {k: share_in(Bw, Ws[k], LV[k][it['unit']][0] - 2, LV[k][it['unit']][1] + 2) for k in ks}
                    if len(Bw) >= 12 and sh and max(sh.values()) <= 0.3:
                        settled[key] = ('stream', 'the OCR has not the 1726 words (at most %d%%)' % round(100 * max(sh.values()))); continue
            if kd in TEXT_KINDS:
                st = claim_status(it, ci, res)
                tv = [T2.get(('c', it['id'], ci, k)) for k in COPIES if applies(c, k)]
                if st == 'ok': settled[key] = ('ocr', 'the OCR reads it'); continue
                if st == 'open' and 'X' in tv and 'Y' not in tv and 'base' not in [res[key][k][0] for k in res.get(key, {})]:
                    settled[key] = ('tess', 'a second OCR reads it'); continue
            if kd in ('title', 'between', 'margin', 'nomargins') or not c['vs'] or c['vs'][0] in ('Alt', 'Be', 'Dc', 'B') or it['unit'] == 'Tit': continue
            prt = PRINT_OF[c['vs'][0]]
            ver = '' if prt != '1738' else ('D' if len(c['vs']) == 3 else ('D1' if c['vs'] == ['D1'] else 'D3'))
            want[(it['id'], prt, ver)].append(ci)
    # one reading for each print (and version of 1738 where Leidhold gives them apart)
    byid = collections.defaultdict(list)
    for (iid, prt, v), cis in want.items(): byid[(iid, prt)].append((v, cis))
    n = 0
    for (iid, prt), vs in sorted(byid.items()):
        it = I[iid]; u = U[it['unit']]
        for v, cis in vs:
            kinds = {it['claims'][ci]['kind'] for ci in cis}
            p, (a, b) = (next(iter(it['ext'].items())) if it['ext'] else ('t', (0, 0)))
            text = part_text(u, p)
            have = [k for k in COPIES if any(applies(it['claims'][ci], k) for ci in cis) and PA.get((k, it['unit'], p)) and PA[(k, it['unit'], p)][2]]
            k = best_copy(prt, v, have)
            j = None
            if k:
                r = PA[(k, it['unit'], p)]; sp = [r[3][(iid, ci)] for ci in cis if (iid, ci) in r[3]]
                j = pas.jrange(r[2], min(x[0] for x in sp), max(x[1] for x in sp)) if sp else jwin(PA, k, it['unit'], p, a, b)
            rd = max((it['claims'][ci]['reading'] for ci in cis), key=len)
            where = 'footnote' if 'footnote' in kinds else ('text' if p == 't' else 'note')
            pages = []
            if k and (where == 'footnote' or len(rd.split()) > 25 or (b - a) > 200 or j is None):
                lf0, lf1 = LV[k][it['unit']]
                pages = [(k, lf) for lf in ([Ws[k].toks[j[0]][1]] if j else range(lf0, min(lf1, lf0 + 1) + 1))]
            if not k:   # no copy of the print aligned with the unit: its pages from the units around
                k = best_copy(prt, v, [x for x in COPIES if x in GROUPS[prt]])
                lf0, lf1 = LV[k][it['unit']]; pages = [(k, lf) for lf in range(lf0, min(lf1, lf0 + 1) + 1)]
            extra = {'footnote': rd} if where == 'footnote' else {}
            add('t%03d' % n, 'claim', it['unit'], where, prt, k, j if not (where == 'footnote') else None, text, a, b, pages,
                _item=iid, _claims=cis, _version=v, **extra)
            n += 1
    # 2. the changes Leidhold does not record: the candidates both OCRs leave open
    n = 0; dropped = []
    for prt, L in sorted(UR.items()):
        for m_, pl in enumerate(L):
            tt, ws = pl['tt'].split(), pl['words'].split()
            vs = [T2.get(('u', prt, m_, k)) for k in pl['at']]
            if re.search(r'[\u0370-\u03ff\u1f00-\u1fff]', pl['tt']) or any(w in ('fect', 'fectf') for w in tt): continue   # Greek; references
            if ('d' in tt or 'd' in ws) and mc.lev(''.join(tt), ''.join(ws)) <= 2: continue   # an elided e ("wou'd", "opprest"): spelling
            if 'Y' in vs and 'X' not in vs: dropped.append((prt, pl, 'a second OCR reads the 1726 words')); continue
            if ws and not plausible(tt, ws, V): dropped.append((prt, pl, 'OCR noise')); continue
            if not ws and not (pl['strength'] == 'agree' or 'X' in vs): dropped.append((prt, pl, 'OCR noise')); continue
            u = U[pl['unit']]; text = part_text(u, pl['part'])
            k = next(x for x in ('A', 'C', 'D', 'Dt', 'Db', 'Cm') if x in pl['at'])
            add('c%03d' % n, 'candidate', pl['unit'], 'text' if pl['part'] == 't' else 'note', prt, k, tuple(pl['at'][k]['j']), text,
                pl['b0'], pl['b1'], _place=pl, _tess=vs)
            n += 1
    # 3. the lists: the pages a reader copies whole
    Wa, alt_ents = LS['alt']; We, e_leaf = LS['errata']; ap = LS['appendix']
    Ws['B26'] = We; WIT['B26'] = (ERRATA[0], '', 'b26', '1726', 'B', 'the Boston copy'); We.pn = {}
    WIT['Alt'] = ALT
    lp = set()
    for key, (st, why) in LC.items():
        if st == 'ok': continue
        c = I[key[0]]['claims'][key[1]]
        pg = page_no(c['loc'])
        if c['vs'][0] == 'Be': lp.add(('B26', e_leaf))
        elif c['vs'][0] == 'Alt':
            for q in re.findall(r'\d+', c['loc']): lp.add(('Alt', next((lf for lf, x in Wa.pn.items() if str(x) == q), int(q) - 1)))
        else:
            last = ap['Dt'][2][0] - 1
            for q in re.findall(r'\d+', c['loc']): lp.add(('Dt', last + int(q) - 304))
    for n, (k, lf) in enumerate(sorted(lp)):
        nm = {'B26': 'the errata list of 1726', 'Alt': 'the Alterations and Additions (1726)', 'Dt': 'the appendix of 1738'}[k]
        add('l%02d' % n, 'list', '', 'list page', {'B26': '1726', 'Alt': 'Alterations', 'Dt': '1738'}[k], pages=[(k, lf)], list=nm)
    # 4. title pages, the pages between the parts, margins Leidhold speaks of
    def find_leaf(k, word, rng):
        return next((lf for lf in rng if any(word in mc.fold(w) for l in Ws[k].leaves[lf][2] for w, _ in l)), rng[0])
    add('x01', 'title', 'Tit', 'title page', '1725', pages=[('A', find_leaf('A', 'fhaftefbury', range(0, 8)))], text1726=U['Tit']['text'], _item='n0001')
    add('x02', 'title', 'Tit', 'title page', '1729', pages=[('C', find_leaf('C', 'inquiry', range(0, 8)))], text1726=U['Tit']['text'])
    add('x03', 'title', 'Tit', 'title page', '1738', pages=[('D', find_leaf('D', 'inquiry', range(0, 8)))], text1726=U['Tit']['text'])
    for xk, (u0, u1, iid) in (('x04', ('Cont', 'I.1.1', 'n0040')), ('x06', ('I.8.3', 'II.0.0', 'n0450'))):
        for k, prt in (('C', '1729'), ('D', '1738')):
            lf1 = LV[k][u1][0]
            add(xk + k, 'between', u1, 'between', prt, pages=[(k, lf) for lf in range(lf1 - 2, lf1 + 1)],
                before=' '.join(U[u0]['text'].split()[-8:]), after=' '.join(U[u1]['text'].split()[:8]), _item=iid)
    # the margins: the 1729 and 1738 marginal titles the script does not find, n0680, and 1725 (n0044: none)
    n = 0
    for (uid, prt), (st, sh) in sorted(MG.items()):
        if st == 'ok': continue
        k = {'1729': 'C', '1738': 'D'}[prt]
        r = PA.get((k, uid, 't'))
        if not r or not r[2]: k = {'1729': 'Cm', '1738': 'Dt'}[prt]; r = PA.get((k, uid, 't'))
        if not r or not r[2]: continue
        j = min(r[2][3].values()); t = Ws[k].toks[j]
        add('m%03d' % n, 'margin', uid, 'margin', prt, margin1726=html.unescape(U[uid]['margin']), first=' '.join(U[uid]['text'].split()[:8]),
            _strip=(k, t[1], t[2]))
        n += 1
    it680 = I['n0680']; r = PA.get(('D', it680['unit'], 't'))
    if r and r[2]:
        j = min(r[2][3].values()); t = Ws['D'].toks[j]
        add('m%03d' % n, 'margin', it680['unit'], 'margin', '1738', margin1726=html.unescape(U[it680['unit']]['margin']),
            first=' '.join(U[it680['unit']]['text'].split()[:8]), _strip=('D', t[1], t[2]), _item='n0680'); n += 1
    for uid in ('I.2.3', 'II.1.3'):
        r = PA.get(('A', uid, 't'))
        if r and r[2]:
            j = min(r[2][3].values()); t = Ws['A'].toks[j]
            add('m%03d' % n, 'margin', uid, 'margin', '1725', margin1726=html.unescape(U[uid]['margin']), first=' '.join(U[uid]['text'].split()[:8]),
                _strip=('A', t[1], t[2]), _item='n0044'); n += 1
    # 5. the samples Claude Opus reads: script-confirmed claims, dropped candidates (the double readings are drawn from the batches)
    conf = sorted(k for k, v in settled.items() if v[0] in ('ocr', 'tess') and I[k[0]]['ext'])
    for n, key in enumerate(sorted(rnd.sample(conf, SAMPLE['confirmed']))):
        it = I[key[0]]; c = it['claims'][key[1]]; u = U[it['unit']]
        p, (a, b) = next(iter(it['ext'].items())); prt = PRINT_OF[c['vs'][0]]
        have = [k for k in COPIES if applies(c, k) and key in res and k in res[key] and res[key][k][3]['win']]
        k = best_copy(prt, c['vs'][0], have) or (have[0] if have else None)
        if not k: continue
        j = jwin(PA, k, it['unit'], p, a, b)
        if j: add('s%03d' % n, 'sample-confirmed', it['unit'], 'text' if p == 't' else 'note', prt, k, j, part_text(u, p), a, b, _item=key[0], _claims=[key[1]], _how=settled[key][0])
    for n, (prt, pl, why) in enumerate(rnd.sample(dropped, SAMPLE['dropped'])):
        u = U[pl['unit']]; k = next(x for x in ('A', 'C', 'D', 'Dt', 'Db', 'Cm') if x in pl['at'])
        add('d%03d' % n, 'sample-dropped', pl['unit'], 'text' if pl['part'] == 't' else 'note', prt, k, tuple(pl['at'][k]['j']),
            part_text(u, pl['part']), pl['b0'], pl['b1'], _place=pl, _why=why)
    return out, Ws, settled, dict(items=items, I=I, res=res, PA=PA, UR=UR, T2=T2, LC=LC, SC=SC, MG=MG, LV=LV, U=U, dropped=dropped)


SHOW = ('key', 'edition', 'unit', 'where', 'image', 'pages', 'before', 'words', 'after', 'footnote', 'margin1726', 'first', 'text1726', 'list')


def cmd_round1():
    for d in ('img', 'pages', 'in', 'out'): os.makedirs(os.path.join(R, d), exist_ok=True)
    its, Ws, settled, ctx = places()
    need = set()
    for it in its:
        k, j = it['_crop']
        if k and j:
            for i in range(max(0, j[0] - 4), min(len(Ws[k].toks), j[1] + 4)): need.update((k, lf) for lf, _ in Ws[k].place(i))
        need.update(it['_pages'])
        if it.get('_strip'): need.add(it['_strip'][:2])
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda kl: Ws[kl[0]].image(kl[1]), sorted(need)))
    print('page images', len(need), file=sys.stderr)
    for it in its:
        k, j = it.pop('_crop')
        if k and j:
            it['image'] = os.path.join(R, 'img', it['key'] + '.jpg'); it['leaf'] = {k: crop_img(Ws, k, j, it['image'])[0]}
        if it.get('_strip'):
            k, lf, li = it.pop('_strip'); it['image'] = os.path.join(R, 'img', it['key'] + '.jpg'); strip_img(Ws, k, lf, li, it['image'])
            it['leaf'] = {k: lf}
        pages = it.pop('_pages')
        if pages:
            it['pages'] = [page_img(Ws, k, lf) for k, lf in pages]
            it.setdefault('leaf', {}).setdefault(pages[0][0], pages[0][1])
    json.dump(its, open(os.path.join(R, 'places.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=list)
    json.dump({'%s|%d' % k: v for k, v in settled.items()}, open(os.path.join(R, 'settled.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('places', len(its), collections.Counter(i['kind'] for i in its))
    print('settled', collections.Counter(v[0] for v in settled.values()))
    # batches: Claude Sonnet reads every place but the samples; Claude Opus the samples and a double reading of some of Claude Sonnet's
    rnd = random.Random(17260)
    son = [i for i in its if not i['kind'].startswith('sample')]
    dbl = rnd.sample([i for i in son if i['kind'] in ('claim', 'candidate')], SAMPLE['double']) + \
          rnd.sample([i for i in son if i['kind'] == 'margin'], min(SAMPLE['margins'], sum(i['kind'] == 'margin' for i in son)))
    opus = [i for i in its if i['kind'].startswith('sample')] + dbl
    jobs = []
    for model, lst, tag in (('Claude Sonnet', son, 'r'), ('Claude Opus', opus, 'o')):
        batches = []; cur = []; w = 0; last = None
        for it in sorted(lst, key=lambda i: (i['kind'] == 'margin', i['kind'] == 'list', i['key'])):
            nimg = (1 if it.get('image') else 0) + len(it.get('pages', []))
            if cur and (w + nimg > PER or last != (it['kind'] == 'margin')): batches.append(cur); cur = []; w = 0
            cur.append({k: it[k] for k in SHOW if k in it}); w += nimg; last = it['kind'] == 'margin'
        if cur: batches.append(cur)
        P = os.path.join(PROMPTS, 'READ_PROMPT_INQ.md')
        for n, b in enumerate(batches):
            fin = os.path.join(R, 'in', '%s%02d.json' % (tag, n)); fout = os.path.join(R, 'out', '%s%02d.json' % (tag, n))
            json.dump({'items': b}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            jobs.append({'task': 'INQ %s%02d: the Inquiry, the editions of 1725, 1729 and 1738, read on the page, %d places' % (tag, n, len(b)),
                         'model': model, 'prompt': 'Read %s and follow it. Read %s and write %s.' % (P, fin, fout)})
        print(model, 'batches', len(batches), [len(b) for b in batches])
    jf = os.path.join(ROOT, 'work', 'open_problems', 'readers', 'inquiry_editions_round1.json')
    json.dump(jobs, open(jf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('jobs', len(jobs), collections.Counter(j['model'] for j in jobs), jf)


if __name__ == '__main__' and sys.argv[1:] == ['round1']:
    cmd_round1()


# ---------- the rows of other editions that stand on Inquiry words the other editions change ----------
ROW_PASSES = {'hutcheson-system-1755': 'editions/hutcheson-system-1755/passes/hutcheson-inquiry-1726.json',
              'hutcheson-burnet-letters-1735': 'editions/hutcheson-burnet-letters-1735/passes/hutcheson-inquiry-1726.json'}


def find_source(text, src):
    """The letters of a row's source words in a unit's text (letters and spaces only compared), or None."""
    def norm(t): return [(m.group().lower().replace('ſ', 's'), m.start(), m.end()) for m in re.finditer(r"[^\W\d_]+", t)]
    T, S = norm(text), [w for w, _, _ in norm(html.unescape(src))]
    if not S: return None
    tw = [w for w, _, _ in T]
    sm = difflib.SequenceMatcher(None, tw, S, autojunk=False)
    bl = [b for b in sm.get_matching_blocks() if b.size >= 2]
    if not bl or sum(b.size for b in bl) < 0.6 * len(S): return None
    return T[bl[0].a][1], T[bl[-1].a + bl[-1].size - 1][2]


def cmd_rows():
    """The rows of the System and of the Burnet letters whose 1726 words a variants item marks, by print (the item's type), with the
    items' check results. Run after write: it reads the layer from data.json (varsEd)."""
    D = json.load(open(DATA, encoding='utf-8'))
    X = units_of(D); U = {u['id']: u for u in X.units}
    VI = D['varsEd']
    for ed, f in ROW_PASSES.items():
        rows = json.load(open(os.path.join(ROOT, f), encoding='utf-8'))['rows']
        hit = collections.defaultdict(set); res = collections.defaultdict(set); unplaced = []
        for r in rows:
            u = U.get(r.get('toUnit') or r.get('locus'))
            sp = find_source(u['text'], r['source']) if u else None
            if not sp: unplaced.append(r['id']); continue
            for it in VI:
                if it['unit'] != u['id'] or it['checkResult'] == 'not compared': continue
                if any(p == 't' and a < sp[1] and sp[0] < b for p, a, b in it.get('at', [])):
                    for prt in re.findall(r'1725|1729|1738|Alterations|errata', it['type']): hit[prt].add(r['id'])
                    res[r['id']].add('%s %s' % (it['id'], it['checkResult']))
        allr = set().union(*hit.values()) if hit else set()
        print(ed, 'rows', len(rows), 'on changed words', len(allr), sorted(allr), 'not found in the unit', unplaced)
        for prt, L in sorted(hit.items()): print('  ', prt, len(L), sorted(L))
        for r_ in sorted(res): print('    ', r_, sorted(res[r_]))


if __name__ == '__main__' and sys.argv[1:] == ['rows']:
    cmd_rows()


# ---------- the readings of round 1: judged against Leidhold and against 1726 ----------
def readings(tag, rnd=1):
    """{key: reading} of the outputs of a round whose files begin with tag ('r' Claude Sonnet, 'o' Claude Opus)."""
    out = {}
    d = os.path.join(R, 'out' if rnd == 1 else 'out%d' % rnd)
    for f in sorted(glob.glob(os.path.join(d, tag + '*.json'))):
        dd = json.load(open(f, encoding='utf-8'))
        for r in dd.get('readings', dd.get('checks', [])): out[r['key']] = r
    return out


ROMAN_V = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}
ROMANRE = re.compile(r'^(?=[ivxlc]+$)c{0,3}(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})$')
GREEKV = str.maketrans({'ϕ': 'φ', 'ϱ': 'ρ', 'ϑ': 'θ', 'ς': 'σ', 'ϐ': 'β'})


def num(t):
    """A number in roman or arabic figures as arabic (1725 numbers its articles 1., 2., 1726 I., II.); other words as they are.
    'i' alone stays a word unless the reading shows it as a figure."""
    if t.isdigit(): return str(int(t))
    if ROMANRE.match(t) and t not in ('i', 'l', 'c', 'li', 'lic'):
        n = 0; vals = [ROMAN_V[ch] for ch in t]
        for k, v in enumerate(vals): n += -v if k + 1 < len(vals) and vals[k + 1] > v else v
        return str(n)
    return t


def strip_acc(t):
    import unicodedata
    return ''.join(ch for ch in unicodedata.normalize('NFD', t.translate(GREEKV)) if not unicodedata.combining(ch))


def rtoks(s):
    """The folded words of a reading, numbers as arabic figures, Greek without accents; line ends and paragraph marks out."""
    s = re.sub(r'&frac(\d)over(\d);', r'\1/\2', s).replace('⅓', '1/3').replace('½', '1/2').replace('¼', '1/4')
    return [num(strip_acc(mc.fold(w) if not w.isdigit() else w)) for w in re.findall(r'[^\W\d_]+|\d+', pas.norm(s))]


def rdiff(a, b):
    """Word differences of b from a, spelling, contraction and word division aside: [(a words, b words, i1, i2)]."""
    ta, tb = rtoks(a), rtoks(b); out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        if tag == 'equal': continue
        x, y = ta[i1:i2], tb[j1:j2]
        if x and y and spell_inq(x, y): continue
        out.append((x, y, i1, i2))
    return out


class Judge:
    """The text a place should read by Leidhold (the 1726 stretch with his readings for the print put in) and the verdict on a
    reading of it."""
    def __init__(self):
        D = json.load(open(DATA, encoding='utf-8'))
        self.X = units_of(D); self.U = {u['id']: u for u in self.X.units}
        CL = json.load(open(os.path.join(R, 'claims.json'), encoding='utf-8'))
        self.items = items_of(D, self.X, CL); self.I = {it['id']: it for it in self.items}
        self.S = {k: subs_for(self.items, k, self.U)[0] for k in COPIES}

    def part_of(self, p):
        if p.get('_place'): return p['_place']['part']
        it = self.I.get(p.get('_item'))
        if it and it['ext']: return next(iter(it['ext']))
        return 't'

    def stretch(self, p):
        """(part, s0, e0) of the place's stretch in its unit, or None."""
        u = self.U.get(p['unit'])
        if not u or 'before' not in p: return None
        part = self.part_of(p); text = part_text(u, part)
        base = p['before'] + p['words'] + p['after']
        hits = [m.start() for m in re.finditer(re.escape(base), text)]
        if not hits: return None
        it = self.I.get(p.get('_item'))
        a = it['ext'][part][0] if it and part in it['ext'] else (p['_place']['b0'] if p.get('_place') else 0)
        s0 = min(hits, key=lambda h: abs(h + len(p['before']) - a))
        return part, s0, s0 + len(base)

    def expected(self, p, base_only=False, region=False):
        """The stretch as Leidhold gives it for the place's copy (base_only: the 1726 words). region: also the token range of the
        place's own words in it (Leidhold's reading put in), as (text, w0, w1)."""
        st = self.stretch(p)
        if not st:
            out = p.get('before', '') + p.get('words', '') + p.get('after', '')
            w0 = len(rtoks(p.get('before', ''))); w1 = w0 + len(rtoks(p.get('words', '')))
            return (out, w0, w1) if region else out
        part, s0, e0 = st; text = part_text(self.U[p['unit']], part)
        out = text[s0:e0]; sw = s0 + len(p['before']); ew = sw + len(p['words'])
        k = next(iter(p.get('leaf', {'D': 0})))
        if not base_only and k in self.S:
            subs = [x for x in self.S[k].get((p['unit'], part), []) if s0 <= x[0] and x[1] <= e0]
            for a, b, rd, key in sorted(subs, reverse=True):
                out = out[:a - s0] + rd + out[b - s0:]; dl = len(rd) - (b - a)
                if b <= sw: sw += dl; ew += dl
                elif a >= ew: pass
                else: sw = min(sw, a); ew = max(ew, b) + dl
        if not region: return re.sub(r'\s+', ' ', out)
        return out, len(rtoks(out[:sw - s0])), len(rtoks(out[:ew - s0]))

    def compare(self, p, rd):
        """(verdict, differences) of a reading of a text place against what Leidhold gives: 'edge' when the reading does not take in
        the words on both sides of the place; 'differs' when a difference touches the place; 'other' when the only differences lie
        beside it; 'agrees'."""
        exp, w0, w1 = self.expected(p, region=True)
        ta, tb = rtoks(exp), rtoks(rd)
        sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
        bl = [m for m in sm.get_matching_blocks() if m.size]
        if not bl: return 'edge', 'nothing matches'
        lo, hi = bl[0].a, bl[-1].a + bl[-1].size
        if (w0 > 0 and lo >= w0 and not (lo == w0 and w0 == w1 and False)) or (w1 < len(ta) and hi <= w1):
            if not (w0 > 0 and lo <= w0 - 1) and w0 > 0: return 'edge', (lo, hi, w0, w1)
            if not (w1 < len(ta) and hi >= w1 + 1) and w1 < len(ta): return 'edge', (lo, hi, w0, w1)
        diffs = []
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal': continue
            if i2 <= lo and i1 < lo or i1 >= hi: continue   # before or after what the reading covers
            if i1 < lo: i1 = lo
            x, y = ta[i1:i2], tb[j1:j2]
            if (i1 == lo and j1 == 0 and not x) or (i1 == hi and not x): continue
            if x and y and spell_inq(x, y): continue
            diffs.append((x, y, i1, i2))
        if not diffs: return 'agrees', ''
        touch = [d for d in diffs if d[2] <= w1 and d[3] >= w0]
        return ('differs', touch) if touch else ('other', diffs)

    def verdict(self, p, r):
        """'unread'; 'special' (margins, lists, title pages, notes Leidhold words as remarks); 'agrees' (with Leidhold, at a candidate
        with 1726); 'differs' (from Leidhold at the place, at a candidate from 1726); 'other' (a difference beside the place only);
        'edge' (the reading does not take in the place)."""
        rd = (r or {}).get('reads', '')
        if not r or r.get('same') == 'unsure' or not rd.strip():
            if r and p['kind'] == 'between' and r.get('note'): return 'special', ''
            return 'unread', (r or {}).get('note', '')
        if p['kind'] in ('margin', 'list', 'title', 'between'): return 'special', ''
        cl = [self.I[p['_item']]['claims'][ci] for ci in p.get('_claims', [])] if p.get('_item') in self.I else []
        kinds = {c['kind'] for c in cl}
        if p['where'] == 'footnote':
            d = rdiff(p.get('footnote', ''), rd)
            return ('agrees', '') if not d else ('differs', d)
        if kinds & {'nopara', 'newpara'} and not kinds & set(TEXT_KINDS):
            has = '¶' in rd
            return ('agrees', '') if has == ('newpara' in kinds) else ('differs', 'paragraph %s' % ('yes' if has else 'no'))
        if 'special' in kinds and not kinds & set(TEXT_KINDS):
            m = re.search(r'(?:^|¶)\W*([IVXL]+|\d+)\s*\.', rd.replace('|', ' '))
            want = next((c['reading'] for c in cl if c['kind'] == 'special'), '')
            w = re.search(r'numbered ([IVXL]+|\d+)', want)
            if 'not numbered' in want.lower(): ok = m is None
            elif w: ok = bool(m) and num(m.group(1).lower()) == num(w.group(1).lower())
            else: return 'special', want
            return ('agrees', '') if ok else ('differs', 'number %s' % (m.group(1) if m else 'none'))
        if 'note' in kinds: return 'special', 'note'
        return self.compare(p, rd)


def cmd_qc1():
    """Claude Sonnet against Claude Opus on the places both read; Claude Opus on the samples of the script's classes."""
    P = {p['key']: p for p in json.load(open(os.path.join(R, 'places.json'), encoding='utf-8'))}
    S1, O1 = readings('r'), readings('o'); J = Judge()
    both = [k for k in O1 if k in S1]
    res = collections.Counter(); notes = []
    for k in both:
        a, b = S1[k], O1[k]
        if a.get('same') == 'unsure' or b.get('same') == 'unsure' or not a['reads'].strip() or not b['reads'].strip():
            res['unsure'] += 1; notes.append((k, 'unsure', a['reads'][:60], b['reads'][:60])); continue
        wd = rdiff(b['reads'], a['reads']); pd = pas.pdiff(b['reads'], a['reads'])
        cap = [(x, y) for x, y in zip(pas.norm(a['reads']).split(), pas.norm(b['reads']).split()) if x != y and x.lower() == y.lower()]
        par = ('¶' in a['reads']) != ('¶' in b['reads'])
        if wd: res['words'] += 1; notes.append((k, 'words', wd))
        elif pd: res['stops'] += 1; notes.append((k, 'stops', pd))
        elif par: res['paragraph'] += 1; notes.append((k, 'paragraph', ''))
        elif cap: res['capitals'] += 1; notes.append((k, 'capitals', cap))
        else: res['same'] += 1
    print('double readings', len(both), dict(res))
    for x in notes: print('  ', x)
    for kind in ('sample-confirmed', 'sample-dropped'):
        c = collections.Counter(); bad = []
        for k, p in P.items():
            if p['kind'] != kind or k not in O1: continue
            v, d = J.verdict(p, O1[k])
            c[v] += 1
            if v not in ('agrees',): bad.append((k, v, d, O1[k]['reads'][:80], J.expected(p)[:80]))
        print(kind, dict(c))
        for x in bad: print('  ', x)


if __name__ == '__main__' and sys.argv[1:] == ['qc1']:
    cmd_qc1()


# ---------- round 2: Claude Opus reads the places round 1 left unread, the readings that differ from Leidhold, the new items ----------
# Round-1 readings settled by hand: the judge's word test fails at them (the place stands at an end of the stretch, Leidhold's span
# takes in a word more or less than the change, a description stands for a reading), but the reading and the note show the print.
HAND1 = {
    't011': ('agrees', 'the words Leidhold gives as omitted are not printed; another change follows (n0063)'),
    't022': ('agrees', 'the words stand in round brackets, as Leidhold says'),
    't023': ('agrees', 'the words stand in round brackets, as Leidhold says'),
    't025': ('agrees', 'the sentence is not printed; the next article follows'),
    't029': ('agrees', 'the passage is not printed; the next article follows'),
    't064': ('agrees', 'the passage is not printed ("Bcauty" is a broken letter)'),
    't069': ('agrees', 'the words are not printed; the page ends with "from their Charge." and the catchword'),
    't074': ('agrees', 'the words are not printed'),
    't085': ('agrees', 'the sentence is not printed; the next article follows'),
    't086': ('agrees', 'the sentence is not printed; the next article follows'),
    't121': ('agrees', 'the formulas are not printed'),
    't128': ('agrees', 'the sentence is not printed'),
    't140': ('agrees', 'the words are not printed ("occasion Esteem")'),
    't141': ('agrees', 'the words are not printed ("occasion Esteem")'),
    't146': ('agrees', 'the words are not printed ("Multitudes, whose")'),
    't150': ('agrees', 'the note ends "Art. XV."'),
    't155': ('agrees', 'the print reads "Misery and Distress immediately appear", Leidhold\'s reading of A1'),
    't087': ('agrees', 'the article is numbered VII.'),
    't088': ('agrees', 'the article is numbered VII.'),
    't118': ('agrees', 'the article is numbered X.'),
    'c095': ('agrees', '"oppress\'d" and "opprest" are one word; the comma after "Tyrant" is the only difference'),
}
# leaves given by hand where the OCR words do not find the place: 1729 II.3.11 (its formulas defeat the OCR), the article's first
# pages; the Contents of 1729 and 1738 (round 1 showed the Preface); 1725 II.5.5 (the round-1 reader saw "V. But" as the catchword
# of p. 205); 1738 I.5.2 (the passage on the regular Forms stands on pp. 50-51)
PAGES2 = {'c062': [202, 203], 'c063': [202, 203], 'c064': [203, 204], 't007': [22, 23], 't008': [22, 23], 'c031': [219], 'c085': [73, 74]}
PER2 = 20          # images an agent reads at most in round 2
RATE = {'crop': 0.008, 'page': 0.015}   # Claude Opus, dollars an image (twice the Claude Sonnet rate of $0.004 a crop; a page twice a crop)
CAP2 = 1.5


def margin_class(p, r):
    """'same', 'fewer' (the first titles only), 'differs' or 'unread' for a margin reading."""
    def titles(x): return [t.strip() for t in re.split(r'\s*·\s*', pas.norm(x)) if t.strip()]
    b = titles(p['margin1726']); a = titles((r or {}).get('reads', ''))
    if not r or r.get('same') == 'unsure' or not a: return 'unread'
    ta = [rtoks(x) for x in a]; tb = [rtoks(x) for x in b]
    if ta == tb: return 'same'
    if ta == tb[:len(ta)]: return 'fewer'
    return 'differs'


def round1_verdicts(P, S1, J):
    """{key: (verdict, detail)} of the round-1 readings (Claude Sonnet), hand verdicts first."""
    out = {}
    for k, p in P.items():
        if p['kind'].startswith('sample'): continue
        if k in HAND1: out[k] = HAND1[k]; continue
        if p['kind'] == 'margin': out[k] = (margin_class(p, S1.get(k)), ''); continue
        out[k] = J.verdict(p, S1.get(k))
    return out


def est_pages(LV, k, u, part, a, shown=(), n=2):
    """The leaves on which letters a.. of a part of a unit stand in a copy, by their share of the unit: n leaves, those shown
    in round 1 left out where others remain."""
    lf0, lf1 = LV[k][u['id']]
    if part != 't':
        lv = list(range(lf0, lf1 + 1))
    else:
        fr = a / max(1, len(u['text'])); x = lf0 + fr * (lf1 - lf0 + 1)
        e = min(lf1, int(x)); nb = e + 1 if x - e > 0.5 else e - 1
        lv = [e] + ([nb] if lf0 - 1 <= nb <= lf1 + 1 else [])
    rest = [lf for lf in lv if lf not in shown]
    return sorted((rest or lv)[:max(n, 3 if part != 't' else n)])


def leaf_words(Wk, lf):
    return {mc.fold(w) for l in Wk.leaves[lf][2] for w, _ in l}


def share_on(Wk, lf, txt):
    ws = [w for w in rtoks(txt) if len(w) > 3 and not w.isdigit()]
    if not ws or not (0 <= lf < len(Wk.leaves)): return 0.0
    pw = leaf_words(Wk, lf)
    return sum(w in pw for w in ws) / len(ws)


_DF = {}


def df(Wk):
    """{word: the number of leaves of a copy it stands on}."""
    if id(Wk) not in _DF:
        c = collections.Counter()
        for lf in range(len(Wk.leaves)): c.update(leaf_words(Wk, lf))
        _DF[id(Wk)] = c
    return _DF[id(Wk)]


def wshare(Wk, lf, txt):
    """The share of a text's words on a leaf, each word weighted by its rarity in the copy."""
    import math
    D = df(Wk); n = len(Wk.leaves)
    ws = [w for w in set(rtoks(txt)) if len(w) > 2 and not w.isdigit()]
    if not ws or not (0 <= lf < n): return 0.0
    wt = {w: math.log((n + 1) / (1 + D.get(w, 0))) for w in ws}
    pw = leaf_words(Wk, lf)
    return sum(wt[w] for w in ws if w in pw) / max(1e-9, sum(wt.values()))


def locate(Ws, LV, k, u, before, after, a, part='t', reach=3):
    """The leaves of a copy that show a place: the leaf with most of the (rare) words before it and the leaf with most of the
    words after it, over the unit's leaves and three either side; by the share of the unit where the words are not found."""
    lf0, lf1 = LV[k][u['id']]
    rng = range(max(0, lf0 - reach), min(len(Ws[k].leaves), lf1 + reach + 1))
    sb = max(((wshare(Ws[k], lf, before), lf) for lf in rng), default=(0, lf0))
    sa = max(((wshare(Ws[k], lf, after), lf) for lf in rng), default=(0, lf0))
    if max(sb[0], sa[0]) < 0.45: return None
    got = sorted({x[1] for x in (sb, sa) if x[0] >= 0.45})
    return list(range(got[0], got[-1] + 1))[:3]


def first_line(Wk, lf, first):
    """Where on a leaf (0 top, 1 foot) the line stands that begins with the first words of a paragraph, or None."""
    ws = [w for w in rtoks(first) if not w.isdigit()][:4]
    lines = Wk.leaves[lf][2]
    for n, l in enumerate(lines):
        lw = [mc.fold(w) for w, _ in l]
        if len(ws) >= 3 and sum(w in lw for w in ws[:3]) >= 2 and lw and any(w == lw[i] for i in range(min(3, len(lw))) for w in ws[:2]):
            return n / max(1, len(lines) - 1)
    return None


def cmd_round2():
    for d in ('in2', 'out2'): os.makedirs(os.path.join(R, d), exist_ok=True)
    P = {p['key']: p for p in json.load(open(os.path.join(R, 'places.json'), encoding='utf-8'))}
    S1 = readings('r'); J = Judge()
    V1 = round1_verdicts(P, S1, J)
    items, I, res, PA, cands, Ws, X, U, V, COV = collate()
    LV = {k: unit_leaves(PA, Ws, X, k) for k in COPIES}
    leaf_of = {}   # page image file -> (copy, leaf)
    for k in COPIES:
        for f_ in glob.glob(os.path.join(R, 'pages', '%s_n*.jpg' % k)): leaf_of[f_] = (k, int(re.search(r'_n(\d+)\.jpg$', f_).group(1)))
    out = []

    def add(p, kind, pages=(), image=None, why=''):
        it = {x: p[x] for x in SHOW if x in p and x not in ('image', 'pages')}
        it['key'] = p['key']; it['_class'] = kind; it['_why'] = why
        if image: it['image'] = image
        if pages: it['_pages'] = list(pages)
        out.append(it)

    for key, p in sorted(P.items()):
        v = V1.get(key, ('', ''))[0]; r = S1.get(key, {})
        shown = {leaf_of[x][1] for x in p.get('pages', []) if x in leaf_of} | set((p.get('leaf') or {}).values())
        k = next(iter(p.get('leaf') or {'': 0}))
        if p['kind'] == 'margin':
            if v in ('unread', 'fewer', 'differs'):
                if k not in LV: continue
                lf = p['leaf'][k]   # one whole page a paragraph: the page on which it begins (the strip's leaf, or a leaf beside it)
                lf = max((share_on(Ws[k], x, p['first']), -abs(x - lf), x) for x in (lf - 1, lf, lf + 1))[2] if share_on(Ws[k], lf, p['first']) < 0.6 else lf
                pages = [(k, lf)]
                # a paragraph that begins in the lower third of its page, runs on, and has more titles than round 1 read: the
                # next page too (its later titles stand there)
                n1726 = len([t for t in p['margin1726'].split('·') if t.strip()])
                fr = first_line(Ws[k], lf, p['first'])
                if fr is not None and fr > 0.65 and LV[k][p['unit']][1] > lf and (n1726 > 1 or v == 'fewer'): pages.append((k, lf + 1))
                add(p, 'margin', pages, why=v)
            continue
        if p['kind'] == 'claim' and p['where'] == 'note' and v == 'unread' and k in LV and not r.get('reads', '').strip():
            cl = [I[p['_item']]['claims'][ci] for ci in p['_claims']]
            lf0, lf1 = LV[k][p['unit']]
            if all(c['kind'] == 'omit' for c in cl) and set(range(lf0, lf1 + 1)) <= shown:
                V1[key] = ('agrees', 'the note is not printed on the pages of the paragraph'); continue
        if p['kind'] in ('claim', 'candidate'):
            if v in ('unread', 'edge') or key in ('t004', 't005', 't009', 't185', 't156', 't165', 't166'):
                it = I.get(p.get('_item')) if p.get('_item') else None
                if p.get('_place'): part, a = p['_place']['part'], p['_place']['b0']
                elif it and it['ext']: part, (a, _) = next(iter(it['ext'].items()))
                else: part, a = 't', 0
                ks = [k] if k in LV else [x for x in COPIES if x in GROUPS[{'Alterations': '1725'}.get(p['edition'], p['edition'])]][:1]
                if not ks: continue
                u = U[p['unit']]
                if part != 't' or p['where'] == 'footnote':
                    lf0, lf1 = LV[ks[0]][u['id']]; lv = [lf for lf in range(lf0, lf1 + 1) if lf not in shown] or list(range(lf0, lf1 + 1))
                    note = p.get('footnote') or p.get('words', '')
                    hit = [lf for lf in range(lf0, lf1 + 2) if len(rtoks(note)) >= 4 and share_on(Ws[ks[0]], lf, note) >= 0.6]
                    lv = hit[:2] or lv[:3]
                elif key in PAGES2: lv = PAGES2[key]
                else:
                    lv = locate(Ws, LV, ks[0], u, p.get('before', '') + p.get('words', ''), p.get('words', '') + p.get('after', ''), a)
                    if not lv:   # the words are not found in the OCR: the leaf of the round-1 crop and the one after it
                        lf = (p.get('leaf') or {}).get(ks[0], LV[ks[0]][u['id']][0]); lv = [lf, lf + 1]
                add(p, 'unread', [(ks[0], lf) for lf in lv], why=v or 'whole page')
            elif v in ('differs', 'other'):
                extra = [leaf_of[x] for x in p.get('pages', []) if x in leaf_of] if not p.get('image') else []
                ok = {'t143': 'Dt', 't144': 'Dt', 't027': 'Db'}   # the Toronto copy (D3), the Boston copy (D1) beside the BL film
                if key in ok:   # the same printed page in the other copy
                    k0, lf0 = next(iter(p['leaf'].items())); pg = Ws[k0].pn.get(lf0)
                    extra += [(ok[key], lf) for lf, x in Ws[ok[key]].pn.items() if pg and str(x) == str(pg)][:1]
                add(p, 'differs' if p['kind'] == 'claim' else 'new', extra, image=p.get('image'), why=v)
            continue
        if p['kind'] == 'between' and key == 'x06C':
            # p. 103 (leaf 126) ends Treatise I; leaf 127 begins Treatise II (its Introduction): the two pages side by side
            add(p, 'unread', [('C', 126), ('C', 127)], why='the pages after p. 103')
    # the 1738 appendix: pp. 305-311 are leaves 338-344 of the Toronto copy (running head "Additions and Corrections"); round 1
    # had them by a wrong count. The leaves of the corrections Leidhold cites that round 1 did not show:
    have = {leaf_of[x][1] for p in P.values() if p['kind'] == 'list' for x in p.get('pages', []) if x in leaf_of and leaf_of[x][0] == 'Dt'}
    n = 0
    for pg in (305, 306, 309, 310, 311):
        lf = 338 + pg - 305
        if lf in have: continue
        add({'key': 'l2%d' % pg, 'edition': '1738', 'unit': '', 'where': 'list page', 'list': 'the appendix of 1738 (Additions and Corrections)'},
            'list', [('Dt', lf)], why='p. %d' % pg)
    # images
    need = sorted({x for it in out for x in it.get('_pages', [])})
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda kl: Ws[kl[0]].image(kl[1]), need))
    for it in out:
        it['pages'] = [page_img(Ws, k, lf) for k, lf in it.pop('_pages', [])]
        if not it['pages']: it.pop('pages')
    # the same page in one batch costs once: margins sorted by page
    def imgs(lst): return {x for it in lst for x in ([it['image']] if it.get('image') else []) + it.get('pages', [])}
    def total(lst): return sum(RATE['crop'] if '/img/' in x else RATE['page'] for x in imgs(lst))
    mg = [it for it in out if it['_class'] == 'margin']; rest = [it for it in out if it['_class'] != 'margin']
    full = total(out)
    print('round 2 places', len(out), collections.Counter(it['_class'] for it in out), 'images', len(imgs(out)), 'cost $%.2f' % full)
    print('  margins', len(mg), 'pages', len(imgs(mg)), '$%.2f' % total(mg), '; rest', len(rest), 'images', len(imgs(rest)), '$%.2f' % total(rest))
    unread = []
    if full > CAP2:
        rnd = random.Random(17262)
        by = collections.defaultdict(list)
        for it in rest: by[it['_class']].append(it)
        keep = []
        for c, lst in sorted(by.items()):
            m = max(1, round(len(lst) / 3)); ks = rnd.sample(lst, m); keep += ks
            unread += [it for it in lst if it not in ks]
        rest = sorted(keep, key=lambda i: i['key'])
        print('  a third of the rest:', len(rest), collections.Counter(it['_class'] for it in rest), '$%.2f' % total(rest), '; not read', len(unread))
    final = sorted(mg, key=lambda i: (i['pages'][0], i['key'])) + sorted(rest, key=lambda i: (i['_class'], i['key']))
    json.dump({'read': [it['key'] for it in final], 'not_read': [(it['key'], it['_class'], it['_why']) for it in unread],
               'verdicts1': V1, 'cost': round(total(final), 2), 'cost_all': round(full, 2)},
              open(os.path.join(R, 'round2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=list)
    # batches of at most PER2 images, margins apart
    batches = []; cur = []; seen = set(); last = None
    for it in final:
        im = ([it['image']] if it.get('image') else []) + it.get('pages', [])
        new = [x for x in im if x not in seen]
        if cur and (len(seen) + len(new) > PER2 or last != (it['_class'] == 'margin')): batches.append(cur); cur = []; seen = set(); new = im
        cur.append(it); seen.update(im); last = it['_class'] == 'margin'
    if cur: batches.append(cur)
    for old in glob.glob(os.path.join(R, 'in2', '*.json')): os.remove(old)
    jobs = []; PR = os.path.join(PROMPTS, 'READ_PROMPT_INQ.md')
    for n, b in enumerate(batches):
        fin = os.path.join(R, 'in2', 'q%02d.json' % n); fout = os.path.join(R, 'out2', 'q%02d.json' % n)
        json.dump({'items': [{x: it[x] for x in SHOW if x in it} for it in b]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        nimg = len(imgs(b))
        jobs.append({'task': 'INQ q%02d: the Inquiry, the editions of 1725, 1729 and 1738, read on the page (round 2), %d places, %d images' % (n, len(b), nimg),
                     'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (PR, fin, fout)})
    jf = os.path.join(ROOT, 'work', 'open_problems', 'readers', 'inquiry_editions_round2.json')
    json.dump(jobs, open(jf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('jobs', len(jobs), [len(b) for b in batches], 'cost $%.2f' % total(final), jf)
    # beside the rule: one agent for the appendix pages and the 1729 pages before Treatise II that the third leaves out (they
    # settle 20 of Leidhold's corrections of 1738 and n0450), for the coordinator to run or not
    ex = [it for it in unread if it['_class'] == 'list' or it['key'] == 'x06C']
    jx = os.path.join(ROOT, 'work', 'open_problems', 'readers', 'inquiry_editions_round2_extra.json')
    if ex:
        fin = os.path.join(R, 'in2', 'q90.json'); fout = os.path.join(R, 'out2', 'q90.json')
        json.dump({'items': [{x: it[x] for x in SHOW if x in it} for it in ex]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        json.dump([{'task': 'INQ q90: the Inquiry, the 1738 appendix and the 1729 pages before Treatise II (round 2, extra), %d places, %d images' % (len(ex), len(imgs(ex))),
                    'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (PR, fin, fout)}],
                  open(jx, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('extra', [it['key'] for it in ex], 'images', len(imgs(ex)), 'cost $%.2f' % total(ex), jx)


if __name__ == '__main__' and sys.argv[1:] == ['round2']:
    cmd_round2()


# ---------- the page table: the leaves on which each unit begins and ends in each copy ----------
# unit_leaves takes them from the alignment of the whole unit, which goes astray where 1729 and 1738 recast a paragraph (Treatise II,
# Sect. 2-3: round 2 found six paragraphs of 1729 off their pages). The table looks up the unit's first and last words in the stream
# of the copy; where the words are not found (the paragraph recast or dropped), the leaf of its first marginal title in the OCR beside
# the column, else the alignment's leaves.
PT_FILE = os.path.join(R, 'page_table.json')


def find_words(Wk, ws, lo, hi):
    """(share of the words found in order, stream index) of the best place of a word list in a copy between two leaves."""
    toks = Wk.toks; js = [j for j, t in enumerate(toks) if lo <= t[1] <= hi]
    if not js or not ws: return 0.0, None
    seq = [t[0] for t in toks[js[0]:js[-1] + 1]]; first = set(ws[:4]); best = (0, None)
    for i, w in enumerate(seq):
        if w not in first: continue
        m = sum(b.size for b in difflib.SequenceMatcher(None, ws, seq[i:i + int(len(ws) * 1.4) + 2], autojunk=False).get_matching_blocks())
        if m > best[0]: best = (m, js[0] + i)
    return best[0] / len(ws), best[1]


def page_table(Ws, X, LV, force=False):
    """{copy: {unit: [first leaf, last leaf, how]}}. Each stretch of 20 words of the unit (every 25th word) is looked up in the copy's
    stream near the alignment's leaves; a stretch found (three fifths of its words in order) gives its leaf. how: 'words' (the
    first and last stretches found), 'start' (the first found, the end from the last stretch found), 'after' (the first stretch
    not found: the paragraph is recast at its opening, which stands after the end of the unit before), 'align' (no stretch found:
    the alignment's leaves)."""
    if os.path.exists(PT_FILE) and not force: return json.load(open(PT_FILE, encoding='utf-8'))
    def words(t): return [mc.fold(w) for w in re.findall(r'[^\W\d_]+', pas.norm(t)) if len(w) > 1]
    out = {}
    for k in COPIES:
        out[k] = {}; prev_end = None
        for u in X.units:
            uid = u['id']; lf0, lf1 = LV[k][uid]
            w = words(re.sub(r'^\W*[IVXL]+\.\s*', '', html.unescape(u['text'])))
            starts = list(range(0, max(1, len(w) - 20), 25))
            if len(w) > 20 and starts[-1] != len(w) - 20: starts.append(len(w) - 20)
            wins = []
            for i in starts:
                sc, j = find_words(Ws[k], w[i:i + 20], lf0 - 8, lf1 + 8)
                if j is not None and sc >= 0.6: wins.append((i, Ws[k].toks[j][1]))
            # a stray hit far from the others is dropped: a window's leaf must lie within two leaves of the median
            if wins:
                med = statistics.median(x[1] for x in wins); wins = [x for x in wins if abs(x[1] - med) <= max(2, (lf1 - lf0 + 1))]
            if not wins:
                out[k][uid] = [lf0, lf1, 'align']
            else:
                first, last = wins[0], wins[-1]
                if first[0] == 0: a, how = first[1], 'start'
                else: a, how = (max(prev_end, min(first[1], lf0)) if prev_end is not None and prev_end <= first[1] else first[1]), 'after'
                b = last[1]
                if how == 'start' and last[0] == starts[-1]: how = 'words'
                out[k][uid] = [a, max(a, b), how]
            prev_end = out[k][uid][1]
    json.dump(out, open(PT_FILE, 'w', encoding='utf-8'), indent=0)
    return out


def cmd_pages():
    items, I, res, PA, cands, Ws, X, U, V, COV = collate()
    LV = {k: unit_leaves(PA, Ws, X, k) for k in COPIES}
    PT = page_table(Ws, X, LV, force=True)
    for k in COPIES:
        c = collections.Counter(v[2] for v in PT[k].values())
        moved = [(uid, LV[k][uid], v[:2], v[2]) for uid, v in PT[k].items() if v[0] != LV[k][uid][0]]
        print(k, dict(c), 'first leaf moved', len(moved))
        if k == 'C':
            for uid, v in PT[k].items():
                if uid.startswith(('II.0', 'II.2', 'II.3')) and (v[0] != LV[k][uid][0] or v[1] != LV[k][uid][1] or v[2] != 'words'):
                    print('   ', uid, 'alignment', LV[k][uid], 'table', v, 'pp. %s-%s' % (Ws[k].pn.get(v[0]), Ws[k].pn.get(v[1])))


if __name__ == '__main__' and sys.argv[1:] == ['pages']:
    cmd_pages()


# ---------- the readings of all rounds put together ----------
ROUNDS = [('r', 1, 'Claude Sonnet'), ('o', 1, 'Claude Opus'), ('q', 2, 'Claude Opus'), ('s', 3, 'Claude Opus')]


def all_readings():
    """{key: [(round tag, model, reading)]} in the order of the rounds."""
    out = collections.defaultdict(list)
    for tag, rnd, model in ROUNDS:
        if rnd > 1 and not os.path.isdir(os.path.join(R, 'out%d' % rnd)): continue
        for k, r in readings(tag, rnd).items(): out[k].append((tag, model, r))
    return out


def titles_of(x): return [t.strip() for t in re.split(r'\s*·\s*', pas.norm(x or '')) if t.strip()]


RUNON = re.compile(r'runs? on|not shown|not seen|not supplied|not visible|next page|not in (?:the )?image|not on (?:p|this|these|either)|is not on', re.I)


def final_reading(p, rs):
    """(reading, model, all read): the reading a place's verdict stands on. Text: the last reading that is not unsure (Claude Opus
    over Claude Sonnet). Margins: the reading with most titles; all read when its titles are as many as 1726's or a reader saw the
    whole paragraph and says nothing runs on."""
    ok = [(t, m, r) for t, m, r in rs if r.get('same') != 'unsure' and (r.get('reads', '').strip() or p['kind'] in ('margin', 'list', 'between'))]
    if p['kind'] != 'margin':
        if not ok: return None, None, False
        t, m, r = ok[-1]
        return r, m, True
    n = len(titles_of(p['margin1726']))
    best = None
    for t, m, r in rs:
        tl = titles_of(r.get('reads', ''))
        if best is None or len(tl) > len(titles_of(best[1].get('reads', ''))) or (len(tl) == len(titles_of(best[1].get('reads', ''))) and t in ('q', 's')):
            best = (m, r)
    if best is None: return None, None, False
    m, r = best
    tl = titles_of(r.get('reads', ''))
    whole = any(t in ('q', 's') and x.get('same') != 'unsure' and not RUNON.search(x.get('note', '')) for t, _, x in rs)
    return r, m, len(tl) >= n or whole


def cmd_round3():
    """Claude Opus reads again the round-2 places that ran on past the page given or stood on another page, with the pages of the
    page table (every page of the paragraph, three at most)."""
    for d in ('in3', 'out3'): os.makedirs(os.path.join(R, d), exist_ok=True)
    P = {p['key']: p for p in json.load(open(os.path.join(R, 'places.json'), encoding='utf-8'))}
    R2 = {}
    for f_ in glob.glob(os.path.join(R, 'in2', '*.json')):
        for it in json.load(open(f_, encoding='utf-8'))['items']: R2[it['key']] = it
    A = all_readings()
    items, I, res, PA, cands, Ws, X, U, V, COV = collate()
    LV = {k: unit_leaves(PA, Ws, X, k) for k in COPIES}
    PT = page_table(Ws, X, LV)
    leaf_of = lambda x: (re.search(r'/(\w+)_n(\d+)\.jpg$', x).group(1), int(re.search(r'_n(\d+)\.jpg$', x).group(1)))
    out = []
    for key, it in sorted(R2.items()):
        p = P.get(key)
        if not p: continue
        rs = A.get(key, []); r2 = next((r for t, m, r in rs if t == 'q'), None)
        if r2 is None: continue
        if p['kind'] == 'margin':
            r, m, done = final_reading(p, rs)
            if done: continue
            k = leaf_of(it['pages'][0])[0]
            a, b, how = PT[k][p['unit']]
            if p['unit'] == 'II.0.0': a = max(a, b - 5)   # 1729, 1738: no motto; the Introduction's first page
            pages = list(range(a, b + 1))[:3]
            new = it.copy(); new['pages'] = [page_img(Ws, k, lf) for lf in pages]
            new['_why'] = r2.get('note', '')[:80]
            out.append(new)
        elif r2.get('same') == 'unsure' and RUNON.search(r2.get('note', '') + ' not found'):
            k = leaf_of(it['pages'][0])[0] if it.get('pages') else next(iter(p['leaf']))
            a, b, how = PT[k][p['unit']]
            shown = {leaf_of(x)[1] for x in it.get('pages', [])}
            pages = [lf for lf in range(a, b + 1) if lf not in shown][:3] or list(range(a, b + 1))[:3]
            new = it.copy(); new['pages'] = [page_img(Ws, k, lf) for lf in pages]; new.pop('image', None)
            out.append(new)
    def imgs(lst): return {x for it in lst for x in it.get('pages', [])}
    out.sort(key=lambda i: (i['where'] != 'margin', i['pages'][0], i['key']))
    batches = []; cur = []; seen = set()
    for it in out:
        new = [x for x in it['pages'] if x not in seen]
        if cur and len(seen) + len(new) > PER2: batches.append(cur); cur = []; seen = set()
        cur.append(it); seen.update(it['pages'])
    if cur: batches.append(cur)
    cost = sum(RATE['page'] * len(imgs(b)) for b in batches)
    print('round 3 places', len(out), collections.Counter(i['where'] for i in out), 'images', sum(len(imgs(b)) for b in batches), 'cost $%.2f' % cost)
    for old in glob.glob(os.path.join(R, 'in3', '*.json')): os.remove(old)
    jobs = []; PR = os.path.join(PROMPTS, 'READ_PROMPT_INQ.md')
    for n, b in enumerate(batches):
        fin = os.path.join(R, 'in3', 's%02d.json' % n); fout = os.path.join(R, 'out3', 's%02d.json' % n)
        json.dump({'items': [{x: i[x] for x in SHOW if x in i} for i in b]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'INQ s%02d: the Inquiry, the editions of 1729 and 1738, read on the page (round 3), %d places, %d images' % (n, len(b), len(imgs(b))),
                     'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (PR, fin, fout)})
    jf = os.path.join(ROOT, 'work', 'open_problems', 'readers', 'inquiry_editions_round3.json')
    json.dump(jobs, open(jf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump({'read': [i['key'] for i in out], 'cost': round(cost, 2)}, open(os.path.join(R, 'round3.json'), 'w', encoding='utf-8'), indent=1)
    print('jobs', len(jobs), [len(b) for b in batches], jf)


if __name__ == '__main__' and sys.argv[1:] == ['round3']:
    cmd_round3()


# ---------- the verdicts of all rounds ----------
def final_verdicts(P=None, J=None):
    """{key: (verdict, detail, reading, models)} for every place but the samples: the reading of final_reading judged by the Judge
    (margins by margin_class), the round-1 hand verdicts where no later round read the place. models: the models whose readings
    were not unsure, in the order of the rounds."""
    P = P or {p['key']: p for p in json.load(open(os.path.join(R, 'places.json'), encoding='utf-8'))}
    J = J or Judge(); A = all_readings(); out = {}
    for k, p in P.items():
        if p['kind'].startswith('sample'): continue
        rs = A.get(k, [])
        r, m, done = final_reading(p, rs)
        models = []
        for t, mm, x in rs:
            if x.get('same') != 'unsure' and mm not in models and (x.get('reads', '').strip() or p['kind'] in ('margin', 'list', 'between')): models.append(mm)
        later = any(t in ('q', 's') for t, _, x in rs)
        if k in HAND1 and not later: out[k] = HAND1[k] + (r, models); continue
        if p['kind'] == 'margin':
            v = margin_class(p, r)
            if v == 'fewer' and done: v = 'differs'
            if v in ('same', 'fewer') and not done: v = 'part'
            out[k] = (v, '', r, models); continue
        v, d = J.verdict(p, r)
        out[k] = (v, d, r, models)
    return out


def cmd_verdicts():
    P = {p['key']: p for p in json.load(open(os.path.join(R, 'places.json'), encoding='utf-8'))}
    FV = final_verdicts(P)
    c = collections.Counter((P[k]['kind'], v[0]) for k, v in FV.items())
    for x in sorted(c): print(x, c[x])
    want = sys.argv[2:]
    for k, (v, d, r, ms) in sorted(FV.items()):
        p = P[k]
        if (not want and v not in ('agrees', 'same', 'special')) or k in want or v in want:
            print(k, p['kind'], p['edition'], p['unit'], v, ms, str(d)[:200])
            if p['kind'] == 'margin': print('    1726:', p['margin1726'], '\n    read:', (r or {}).get('reads'), '|', (r or {}).get('note', '')[:200])
            else: print('    1726:', p.get('before', ''), '[', p.get('words', '')[:150], ']', p.get('after', ''), '\n    read:', (r or {}).get('reads', '')[:300], '|', (r or {}).get('note', '')[:300])


if __name__ == '__main__' and sys.argv[1:2] == ['verdicts']:
    cmd_verdicts()


# ---------- the lists of corrections as the readers copied them ----------
LIST_PAGES = {'Alt': ['l%02d' % n for n in range(17)], 'Be': ['l17'], 'Dc': ['l20', 'l21', 'l22', 'l2305', 'l2309', 'l2310', 'l2311']}


def text_entries(txt):
    """list_entries on a reader's copy of a list page: lines joined, words divided at line ends made whole."""
    t = re.sub(r'-\|\s*', '', pas.norm(txt)).replace('|', ' ').replace(' / ', '\n')
    parts = re.split(r'(?:^|(?<=[\s.;,]))(?:P|p|Page|PAge|Pages)\s*[.,;:]?\s*(\d{1,3})\s*[.,]?', t)
    out = [(parts[k], [x[0] for x in mc.tokens(parts[k + 1])]) for k in range(1, len(parts) - 1, 2)]
    return out, [x[0] for x in mc.tokens(t)]


def list_read_checks(items, PA, Ws, U, LC, A):
    """{(item, claim): (status, why, models)} for the claims on the lists the OCR left open, tested as list_checks tests them, on the
    readers' copies of the pages. status 'ok' or 'open'."""
    have = {}
    for lst, keys in LIST_PAGES.items():
        txt = []; ms = []
        for k in keys:
            rs = [(m, r) for t, m, r in A.get(k, []) if r.get('reads', '').strip()]
            if rs: txt.append(rs[-1][1]['reads']); ms.append(rs[-1][0])
        ents, allw = text_entries('\n / '.join(txt))
        have[lst] = (ents, allw, sorted(set(ms)))
    out = {}
    for it in items:
        u = U[it['unit']]
        for ci, c in enumerate(it['claims']):
            key = (it['id'], ci)
            if key not in LC or LC[key][0] == 'ok': continue
            v = c['vs'][0]; ents, allw, ms = have[v]
            R_ = [t[0] for t in mc.tokens(c['reading'])]
            p, (a, b) = next(iter(it['ext'].items())) if it['ext'] else ('t', (0, 0))
            Bw = [t[0] for t in mc.tokens(part_text(u, p)[a:b])] if it['ext'] else []
            st, why = 'open', ''
            if v == 'Be':
                pg = b_page(u, a)
                if c['kind'] == 'read' and R_ and in_entry(R_, ents, pg): st, why = 'ok', 'the errata list has it under p. %s' % pg
                elif c['kind'] == 'omit' and Bw and in_entry(['dele'] + Bw, ents, pg): st, why = 'ok', 'the errata list deletes it under p. %s' % pg
            elif v == 'Alt':
                pg = copy_page(PA, Ws, 'A', it['unit'], p, a)
                if c['kind'] == 'alt-read' and R_ and (in_entry(R_, ents, pg) or (len(R_) >= 12 and pas_share(R_, allw) >= 0.9)):
                    st, why = 'ok', 'the booklet has it' + (' under p. %s' % pg if pg else '')
                elif c['kind'] == 'alt-add' and len(Bw) >= 4 and pas_share(Bw, allw) >= 0.85: st, why = 'ok', 'the booklet has the 1726 words'
                elif c['kind'] == 'alt-note' and R_ and pas_share(R_, allw) >= 0.85: st, why = 'ok', 'the booklet has the note'
                elif c['kind'] in ('alt-omit', 'alt-omitnote') and len(Bw) >= 6 and pas_share(Bw, allw) <= 0.3: st, why = 'ok', 'the booklet has not the 1726 words'
            else:
                pg = copy_page(PA, Ws, 'Dt', it['unit'], p, a)
                if c['kind'] in ('read', 'insert', 'footnote') and R_ and (in_entry(R_, ents, pg) or (len(R_) >= 12 and pas_share(R_, allw) >= 0.9)):
                    st, why = 'ok', 'the appendix has it' + (' under p. %s' % pg if pg else '')
                elif c['kind'] == 'omit' and Bw and in_entry(['dele'] + Bw, ents, pg): st, why = 'ok', 'the appendix deletes it under p. %s' % pg
            if st == 'open' and it['ext'] and c['kind'] in ('alt-read', 'alt-omit', 'alt-omitnote', 'read', 'omit', 'insert'):
                # the booklet's or the list's words between the 1726 words before and after the place
                tx = part_text(u, p); bt = [t[0] for t in mc.tokens(tx[:a])][-4:]; at_ = [t[0] for t in mc.tokens(tx[b:])][:3]
                got = local_between(allw, bt, at_, 40)
                if got is not None:
                    if c['kind'] in ('alt-omit', 'alt-omitnote', 'omit') and not contains(got, Bw[:3]) and len(got) <= max(3, len(Bw) // 2):
                        st, why = 'ok', 'the %s has the words around them, not them' % {'Alt': 'booklet', 'Be': 'errata list', 'Dc': 'appendix'}[v]
                    elif c['kind'] in ('alt-read', 'read', 'insert') and R_ and contains(got, R_):
                        st, why = 'ok', 'the %s has it' % {'Alt': 'booklet', 'Be': 'errata list', 'Dc': 'appendix'}[v]
            out[key] = (st, why, ms)
    return out


def local_between(allw, before, after, reach):
    """The words of a stream between the last place of a run of words and the first place of another within reach, or None."""
    if len(before) < 3 or len(after) < 2: return None
    n = len(before); hits = [i + n for i in range(len(allw) - n + 1) if allw[i:i + n] == before]
    for h in hits:
        for j in range(h, min(len(allw) - len(after) + 1, h + reach)):
            if allw[j:j + len(after)] == after: return allw[h:j]
    return None


# ---------- write: Leidhold's items checked against the prints, and the changes his notes do not record ----------
LABEL = {'A1': '1725', 'A2': '1725', 'A3': '1725', 'C': '1729', 'D1': '1738', 'D2': '1738', 'D3': '1738', 'B': '1726',
         'Be': 'the errata of 1726', 'Dc': 'the Corrigenda of 1738', 'Alt': 'the Alterations'}
SON, OPU = 'Claude Sonnet', 'Claude Opus'
# the readings settled by hand: (state, what the print shows). state: ok (as Leidhold), corr (the print has otherwise; read by Claude
# Opus or by both models), unconf (Claude Sonnet reads otherwise; Claude Opus did not check it), info (a print the note gives no
# reading for), nc (not compared). A key with /n is one claim of a place that reads several.
HAND2 = {
    't004': ('unconf', 'Claude Sonnet reads this paragraph with "first" for "former", and after it a paragraph that begins "In this Third Edition"; the reading stops there'),
    't005': ('unconf', 'Claude Sonnet reads on the ECCO film this paragraph with "first" for "former", and after it a paragraph that begins "In this Edition", Leidhold\'s reading of D1; the reading stops there'),
    't007': ('ok', 'the Contents read "Of relative or comparative Beauty."'),
    't008': ('nc', 'the pages shown were of the Preface'),
    't009': ('ok', 'the article "Hence it follows" is numbered 6'),
    't010': ('unconf', 'Claude Sonnet reads "Wines to which"'),
    't018': ('info', 'the article is numbered 17'),
    't019': ('info', 'the article is numbered XVII., as in 1726'),
    't020': ('ok', 'the article is numbered XVI.'),
    't024': ('corr', 'the print has "In all Trees and most smaller Plants": it drops "of the" only'),
    't027': ('corr', 'the ECCO film and the Boston copy, both D1 on this page, print "all which Infinitys of Infinites"; D2 and D3 were not compared'),
    't028': ('ok', ''),
    't030': ('ok', ''),
    't031': ('ok', ''),
    't032': ('ok', ''),
    't035': ('ok', 'the print has the sentence; whether it has the footnote was not read'),
    't036': ('corr', 'the note reads "Ethic. Nicom. l. 10. c. 3." where Leidhold has "I. ro."; the rest agrees'),
    't039': ('nc', 'the place is not on the crop'),
    't073': ('ok', 'pp. 109-110 have no such footnote'),
    't080': ('nc', 'the reading does not give the margin'),
    't081': ('nc', 'the reading does not give the margin'),
    't098': ('ok', 'after "Virtuous." the print goes on "Had we no other ultimate Desire but that of private Advantage, we must imagine"'),
    't099': ('ok', 'after "Virtuous." the print goes on "Had we no other ultimate Desire but that of private Advantage, we must imagine"'),
    't101': ('ok', 'the print reads "Had we no other ultimate Desire but that of private Advantage, we must imagine" (the page read for note 71)'),
    't105': ('nc', 'the place is not on the crop'),
    't119': ('ok', 'the sentence is not printed and the next axiom is numbered 2'),
    't120': ('ok', 'the Boston copy (D1) prints "M = B × I."'),
    't125': ('unconf', 'Claude Sonnet reads "a natural Instinct" where Leidhold has "natural Instinct"; the end of the note on p. 198 was not read'),
    't126': ('nc', 'the note is not on the pages shown'),
    't127': ('ok', 'the pages of the paragraph have no such footnote'),
    't131': ('nc', 'the place is not on the crop'),
    't143': ('unconf', 'Claude Sonnet reads "a Multiplicity" in the Boston copy (D1)'),
    't144/1': ('nc', 'no copy of D2 was available'),
    't144/3': ('corr', 'the Toronto copy (D3) and the ECCO film print "a Multiplicity", Leidhold\'s reading of D2'),
    't145': ('unconf', 'Claude Sonnet reads "whose Interests we could not understand"'),
    't147': ('ok', ''),
    't156': ('nc', 'the note is not on the pages shown'),
    't157': ('nc', 'the note is not on the pages shown'),
    't162': ('unconf', 'Claude Sonnet reads "See Sect. 5. Art. VIII. Par. 2."'),
    't166': ('nc', 'the note is not on the pages shown'),
    't181': ('ok', 'a footnote mark stands after "Sense"; the footnote was not read'),
    't182': ('ok', 'a footnote mark stands after "Sense"; the footnote was not read'),
    't183': ('ok', 'a footnote mark stands after "Sense"; the footnote was not read'),
    't185': ('ok', 'the pages of the paragraph have no such footnote'),
    'x01': ('ok', 'the title page has the subtitle "In which the Principles of the late Earl of Shaftesbury are Explain\'d and Defended"'),
    'x04C': ('ok', 'the page after the Contents begins with the head title and Sect. I.'),
    'x04D': ('ok', 'the page after the Contents begins with the head title, "Treatise I." and Sect. I.'),
    'x06C': ('ok', 'p. 103 ends Treatise I; p. 104 begins with the head title "An Inquiry concerning Moral Good and Evil" and the Introduction'),
    'x06D': ('ok', 'p. 104 is blank; p. 105 has "Treatise II." above the head title and the Introduction'),
    'm209': ('ok', 'no marginal title stands beside the paragraph on p. 167; p. 168 was not seen'),
    'm210': ('ok', 'no marginal titles stand on pp. 15, 16 and 112'),
    'm211': ('ok', 'no marginal titles stand on pp. 15, 16 and 112'),
    'c056': ('ok', 'the article is numbered X.'),
}
PLACE_OF = {'c056': ('n0641', [0])}   # a candidate whose reading settles one of Leidhold's claims
# the claims on the lists that neither the OCR nor the test on the readers' copies settles: (state, what the list has, models)
HANDL = {
    ('n0052', 0): ('ok', 'the booklet has "Pages 3d and 4th, the sixth Article is plac\'d before the fifth of the first Edition."', [SON]),
    ('n0055', 0): ('ok', 'the booklet has "Art. vii. Page 4. is limited to simple Ideas: to the end of this Paragraph is added what follows."', [SON]),
    ('n0169', 0): ('ok', 'the booklet has "P. 26. l. 1st and 2d, read, coincide in Time with two Vibrations of its Octave."', [SON]),
    ('n0172', 0): ('corr', 'the booklet has "an inartificial change"; Leidhold\'s "an artificial" drops "in"', ['OCR', SON]),
    ('n0174', 0): ('ok', 'the booklet reads "There is, indeed, in the best Compositions"', [SON]),
    ('n1080', 1): ('ok', 'the booklet has "The last two Articles of this Section, from the bottom of P. 244. to P. 249. are remov\'d to Sect. VII."', [SON]),
    ('n1126', 0): ('ok', 'the booklet reads "by Consent of the injur\'d Party"', ['OCR']),
    ('n1176', 0): ('ok', 'the booklet has "P. 270, 271. instead of the first Paragraph of Art. viii. insert what follows."', [SON]),
    ('n1187', 0): ('ok', 'the booklet has "intirely", divided across pp. 27-28', [SON]),
    ('n0239', 0): ('ok', 'the errata list has "P. 43. l. 4. r. even of, and dele would."', [SON]),
    ('n0614', 0): ('ok', 'the errata list has "P. 149. in the Reference, r. Par. 5."', [SON]),
    ('n0901', 1): ('ok', 'the errata list has "P. 210. in the Reference, r. Par. 2."', [SON]),
    ('n0167', 0): ('ok', 'the Corrigenda have "p. 26. l. 19. frequently a perfect"', [OPU]),
    ('n0247', 0): ('ok', 'the appendix has the note under p. 45 (pp. 305-306)', [SON, OPU]),
    ('n0735', 0): ('part', 'the Corrigenda of the Toronto copy (D3) have "p. 179. l. 26. for VII. r. VIII.", as Leidhold gives D3; no copy of D2 was available', [OPU]),
    ('n0739', 0): ('ok', 'the Corrigenda have "p. 180. l. 23. dele VIII."', [OPU]),
    ('n0754', 2): ('ok', 'the Corrigenda have "p. 183. l. 8. dele IX."', [OPU]),
    ('n0755', 0): ('ok', 'the Corrigenda have "p. 184. l. 5. for X. read IX."', [OPU]),
    ('n0932', 0): ('ok', 'the Corrigenda have "l. 22. left it more to Reflection" under p. 219', [OPU]),
    ('n0937', 4): ('ok', 'the Corrigenda have "p. 220. l. penult. read a Multiplicity"', [OPU]),
    ('n0991', 0): ('ok', 'the Corrigenda have "p. 237. l. 14. Associations of the Disaffected or Factious"', [OPU]),
    ('n1000', 0): ('ok', 'the Corrigenda have "p. 239. l. 10. imagined morally evil"', [OPU]),
    ('n1011', 0): ('ok', 'the Corrigenda have "p. 242. l. 15. Compassion or Curiosity might"', [OPU]),
}
# corrected readings for the text: the print's words for a claim Leidhold gives a reading or an omission for
PRINT2 = {('n0154', 0): 'most', ('n0172', 0): 'an inartificial', ('n0937', 3): 'a Multiplicity'}
# sentences added to an item: a change the readers found on the same letters as Leidhold's note, which another item cannot mark
EXTRA2 = {
    'n0112': 'The note gives no sigla; its reading is that of 1738.',
    'n0349': '1738 also prints "towards" (read on the page by Claude Sonnet and checked by Claude Opus); Leidhold\'s note does not say so.',
    'n0725': '1738 drops "when it has no such Tendency" (read on the page by Claude Sonnet); Leidhold\'s note does not say so.',
}
# the changes Leidhold does not record: (id, places, unit, part, words before, 1726 words, the print's words, type, note)
NEW2 = [
    ('nx01', ['c007'], 'I.5.4', 't', 'Dimension and Form, we ', 'should', 'would', '1725', ''),
    ('nx02', ['c008'], 'I.5.7', 't', 'all the Powers of undirected Force ', 'should', 'could', '1725', ''),
    ('nx03', ['c014'], 'I.8.3', 't', 'for the Reason, ', 'Counsel', 'and Counsel', '1725', ''),
    ('nx04', ['c015'], 'II.0.0', 't', 'antecedent to Advantage ', 'or', 'and', '1725', ''),
    ('nx05', ['c026'], 'II.2.8', 't', 'being ', 'affected', None, '1725',
     '1725 reads "being in such a manner affected on such an Occasion": "affected" stands after "manner". The order is not in Leidhold\'s notes; his notes 91 and 92 give "such a" and "such an Occasion".'),
    ('nx06', ['c029'], 'II.3.1', 't', 'benevolent Purposes. Nay, as ', 'was', 'it was', '1725', ''),
    ('nx07', ['c033'], 'II.5.8', 't', 'absurd Means to promote it; and ', 'is', 'it is', '1725', 'Leidhold\'s note 86 gives "to promote it" as not in 1725.'),
    ('nx08', ['c037'], 'II.6.1', 't', 'Distress is over; and if we ', 'continue', 'do continue', '1725', ''),
    ('nx09', ['c039'], 'II.7.5', 't', 'by a Metaphor, tho many own ', 'they', 'that they', '1725', 'Leidhold\'s note 31 gives "altho".'),
    ('nx10', ['c049', 'c094'], 'II.0.1', 't', 'without any View of ', 'further', '', '1729, 1738', ''),
    ('nx11', ['c058', 'c101'], 'II.2.10', 't', 'inconsistent with his own, than ', 'with', '', '1729, 1738', 'Both print "Ruin?" for "Ruin;".'),
    ('nx12', ['c091'], 'I.8.1', 't', 'either to themselves or ', 'their', 'to their', '1738', ''),
    ('nx13', ['c107'], 'II.4.7', 't', 'even tho there ', 'has', 'have', '1738', ''),
]
OTHER2 = {'nx05': 'being in such a manner affected on such an Occasion'}
NOREAD2 = {('n0052', 1), ('n0148', 0), ('n0148', 1)}   # readings that describe the print ("articles V and VI are interchanged", "in brackets."), not its words
NEW_MARGIN2 = [   # (id, places, unit, the print's title, the 1726 title, type, note)
    ('nx14', ['m062'], 'I.6.2', 'Approbation and Dislike from Associations of Ideas.', 'Approbation and Dislike from Association of Ideas.', '1738, marginal title', ''),
    ('nx15', ['m111', 'm112'], 'II.2.3', 'Benevolence disinterested.', 'Benevolence and Malice, disinterested.', '1729, 1738, marginal title',
     'The article runs on to the next page, which was not seen; the other titles of 1726 may stand there.'),
]
NEW_TITLE2 = [('nx16', 'x02', '1729', 'The Third Edition, Corrected.'), ('nx17', 'x03', '1738', 'The Fourth Edition, Corrected.')]


def models_how(ms):
    s, o = SON in ms, OPU in ms
    if s and o: return 'read on the page by Claude Sonnet and checked by Claude Opus'
    return 'read on the page by ' + (OPU if o else SON)


def by_label2(by):
    xs = [x for x in ('OCR', 'second OCR', SON, OPU) if x in by]
    return ', '.join(xs[:-1]) + ' and ' + xs[-1] if len(xs) > 1 else (xs[0] if xs else '')


def claim_label(c):
    v = c['vs'][0] if c['vs'] else ''
    if v == 'Dc':
        sig = c.get('sig') or []
        return 'the Corrigenda of 1738' + (' (D2)' if sig == ['D2'] else ' (D3)' if sig == ['D3'] else '')
    lab = LABEL.get(v, v)
    full = {'1725': ['A1', 'A2', 'A3'], '1738': ['D1', 'D2', 'D3']}.get(lab)
    if full and sorted(c['vs']) != full: lab += ' (%s)' % ', '.join(c['vs'])
    return lab


def copy_leaf(PA, Ws, k, unit, part, a):
    """The leaf of copy k at letter a of a part, from its alignment."""
    r = PA.get((k, unit, part))
    if not r or not r[2]: return None
    T, toks, al, span = r; m = al[3]
    i = next((i for i, t in enumerate(toks) if t[1] == 'b' and t[3] > a), None)
    if i is None: return None
    js = [m[x] for x in range(i, min(len(T), i + 20)) if x in m] or [m[x] for x in range(i, max(-1, i - 20), -1) if x in m]
    return Ws[k].toks[js[0]][1] if js else None


def find_span2(text, before, words):
    sp = lambda s: r'\s+'.join(re.escape(x) for x in s.split())
    ms = list(re.finditer(sp(before) + r'\s*(' + sp(words) + ')', text))
    assert len(ms) == 1, (before, words, len(ms))
    return ms[0].start(1), ms[0].end(1)


def clean_reading(s):
    return re.sub(r'\s+', ' ', re.sub(r'-\|\s*', '', pas.norm(s)).replace('|', ' ').replace('¶', ' ')).strip()


def cmd_write():
    D0 = json.load(open(DATA, encoding='utf-8'))
    assert 'varsEd' not in D0, 'data.json already carries the layer: build it again with tools/transcription/inq_data.py first'
    items, I, res, PA, cands, Ws, X, U, V, COV = collate()
    order = {u['id']: i for i, u in enumerate(X.units)}
    LV = {k: unit_leaves(PA, Ws, X, k) for k in COPIES}
    PT = page_table(Ws, X, LV)
    P = {p['key']: p for p in json.load(open(os.path.join(R, 'places.json'), encoding='utf-8'))}
    S = {(k.split('|')[0], int(k.split('|')[1])): v for k, v in json.load(open(os.path.join(R, 'settled.json'), encoding='utf-8')).items()}
    J = Judge(); FV = final_verdicts(P, J); A = all_readings(); O1 = readings('o')
    LC, LS = list_checks(items, PA, Ws, U, V)
    LR = list_read_checks(items, PA, Ws, U, LC, A)
    Wa = LS['alt'][0]; We, e_leaf = LS['errata']
    GV = {v['id']: v for v in D0['vars']}
    C = collections.Counter()
    # the places that read each claim
    of = collections.defaultdict(list)
    for k, p in sorted(P.items()):
        if p['kind'].startswith('sample'): continue
        if k in PLACE_OF: iid, cis = PLACE_OF[k]
        elif p.get('_item') and p.get('_claims') is not None: iid, cis = p['_item'], p['_claims']
        elif p.get('_item'):
            iid = p['_item']; cis = [ci for ci, c in enumerate(I[iid]['claims']) if LABEL.get(c['vs'][0], '').startswith(p['edition'])]
        else: continue
        for ci in cis: of[(iid, ci)].append(k)
    samp = {}   # the script-confirmed claims Claude Opus read in the sample
    for k, p in P.items():
        if p['kind'] == 'sample-confirmed' and k in O1:
            for ci in p['_claims']: samp[(p['_item'], ci)] = J.verdict(p, O1[k])[0]
    assert set(samp.values()) <= {'agrees', 'unread', 'edge'}, collections.Counter(samp.values())   # s014: the crop does not take in the place

    def how_ms(ms):
        if ms == ['OCR']: return 'in the OCR'
        if 'OCR' in ms: return 'in the OCR, and ' + models_how([m for m in ms if m != 'OCR'])
        return models_how(ms)

    def state(it, ci):
        """(label, state, clause, checked by) of one claim."""
        c = it['claims'][ci]; key = (it['id'], ci); lab = claim_label(c)
        if c['vs'] == ['Dc'] and c.get('sig') == ['D2']: return lab, 'nc', 'not compared (no copy of D2 was available)', set()
        if key in HANDL:
            st, txt, ms = HANDL[key]
            return lab, st, ('as Leidhold; ' + txt if st == 'ok' else txt) + ' (%s)' % how_ms(ms), set(ms)
        if key in S and S[key][0] != 'open':
            kind, why = S[key]
            if kind == 'ocr': h = 'the OCR reads his words'
            elif kind == 'tess': h = 'a second OCR reads his words'
            elif kind == 'stream': h = re.sub(r' \((?:copy \w+|at most \d+%)\)', '', why)
            else: h = 'in the OCR, ' + why.replace(' (copy D)', '').replace(' (copy Dt)', '')
            by = {'OCR'}
            if samp.get(key) == 'agrees': h += ', and Claude Opus read them on the page'; by.add(OPU)
            return lab, 'ok', 'as Leidhold (%s)' % h, by
        if key in LR and LR[key][0] == 'ok':
            v0 = c['vs'][0]
            if v0 == 'Dc':
                pg = page_no(c['loc']); ms = [SON] if pg and pg.isdigit() and 306 <= int(pg) <= 308 else [OPU]
            else: ms = [SON]
            return lab, 'ok', 'as Leidhold; %s (%s)' % (LR[key][1], models_how(ms)), set(ms)
        ks = of.get(key, [])
        if ks:
            ms = []
            for k in ks:
                for m in FV.get(k, ('', '', None, []))[3]:
                    if m not in ms: ms.append(m)
            hk = [h for h in ['%s/%d' % (k, ci) for k in ks] + ks if h in HAND2]
            if hk:
                st, txt = HAND2[hk[0]]
                if st == 'nc': return lab, 'nc', 'not compared (%s)' % txt, set()
                if st == 'unconf': return lab, 'unconf', txt + '; Claude Opus did not check it', {SON}
                if st == 'ok': return lab, 'ok', 'as Leidhold' + ('; ' + txt if txt else '') + ' (%s)' % models_how(ms), set(ms)
                return lab, st, txt + ' (%s)' % models_how(ms), set(ms)
            vs = [FV[k][0] for k in ks if k in FV]
            if 'agrees' in vs and not set(vs) & {'differs', 'other', 'special', 'edge'}:
                return lab, 'ok', 'as Leidhold (%s)' % models_how(ms), set(ms)
            if not set(vs) <= {'unread'}: bad.append((key, ks, vs))
            return lab, 'nc', 'not compared (not read on the page)', set()
        if key in S and S[key][1] == 'no copy of the version': return lab, 'nc', 'not compared (no copy of this version was available)', set()
        if c['vs'] == ['B']: return lab, 'nc', 'not compared (a note on the 1726 print)', set()
        return lab, 'nc', 'not compared', set()

    _state = state

    def state(it, ci):   # the same, counted by the way the claim was settled
        r = _state(it, ci); key = (it['id'], ci)
        via = ('list, by hand' if key in HANDL else 'script' if key in S and S[key][0] != 'open' else
               'list, readers\' copies' if key in LR and LR[key][0] == 'ok' else 'place' if of.get(key) else 'none')
        C['via %s: %s' % (via, r[1])] += 1
        return r

    def link_of(c, it, ci):
        """(print, copy, leaf) of the page a claim speaks of."""
        v0 = c['vs'][0] if c['vs'] else ''; key = (it['id'], ci)
        if v0 == 'B': return None
        if v0 == 'Alt':
            q = re.findall(r'\d+', c['loc'] or '')
            if not q: return None
            lf = next((lf for lf, x in Wa.pn.items() if str(x) == q[0]), int(q[0]) - 1)
            return ('Alterations', 'Alt', lf)
        if v0 == 'Be': return ('1726 errata', 'B26', e_leaf)
        if v0 == 'Dc':
            q = re.findall(r'\d+', c['loc'] or '')
            return ('1738 Corrigenda', 'Dt', 338 + int(q[0]) - 305) if q else None
        prt = PRINT_OF.get(v0)
        if prt not in FILM: return None
        for k in of.get(key, []):
            lf = P[k].get('leaf') or {}
            if lf: (k_, l_), = list(lf.items())[:1]; return (prt, k_, l_)
        k = FILM[prt]
        if it['ext']:
            p, (a, b) = next(iter(it['ext'].items()))
            lf = copy_leaf(PA, Ws, k, it['unit'], p, a)
            if lf is not None: return (prt, k, lf)
        return (prt, k, PT[k][it['unit']][0]) if it['unit'] in PT[k] else None

    def page_label(k, lf):
        if k == 'B26': return 'p. xxvi'
        Wk = Wa if k == 'Alt' else Ws[k]
        pg = Wk.pn.get(lf)
        if k == 'Dt' and lf >= 338: pg = str(305 + lf - 338)
        return ('p. %s' % pg) if pg else ('scan n%d' % lf)

    def url(k, lf):
        base = ALT[0] if k == 'Alt' else ERRATA[0] if k == 'B26' else WIT[k][0]
        return 'https://archive.org/details/%s/page/n%d/mode/1up' % (base, lf)

    def set_links(it, links):
        seen = {}; first = None
        for x in links:
            if not x or x[0] in seen: continue
            seen[x[0]] = '%s, %s' % (x[0], page_label(x[1], x[2])); first = first or x
        if first:
            it['otherPages'] = '; '.join(seen.values()); it['otherLink'] = url(first[1], first[2])

    def sentences(cs):
        groups = collections.OrderedDict()
        for lab, st, cl, by in cs:
            groups.setdefault(cl, [])
            if lab not in groups[cl]: groups[cl].append(lab)
        out = []
        for cl, labs in groups.items():
            ls = labs[0] if len(labs) == 1 else ', '.join(labs[:-1]) + ' and ' + labs[-1]
            out.append('%s: %s.' % (ls[0].upper() + ls[1:], cl))
        return ' '.join(out)

    out = []; bad = []
    for it in items:
        v = GV[it['id']]
        cs = [state(it, ci) for ci in range(len(it['claims']))]
        sts = [s for _, s, _, _ in cs if s != 'info']
        if 'corr' in sts: result = 'corrected'
        elif 'unconf' in sts: result = 'unconfirmed'
        elif sts and all(s == 'ok' for s in sts): result = 'as Leidhold'
        elif any(s in ('ok', 'part') for s in sts): result = 'in part'
        else: result = 'not compared'
        by = set().union(*[b for _, _, _, b in cs]) if cs else set()
        for _, s, _, _ in cs: C['claim ' + s] += 1
        new = {'id': it['id'], 'unit': it['unit'], 'type': v['type'], 'placed': bool(it['at'])}
        if v.get('same'): new['same'] = v['same']
        chk = 'Checked against the prints. ' + sentences(cs) + ((' ' + EXTRA2[it['id']]) if it['id'] in EXTRA2 else '')
        new['content'] = v['content'] + (' ' if v['content'][-1:] in '.?!)]”' else '. ') + re.sub(r'\s+', ' ', chk).strip()
        if it['at']: new['at'] = [list(x) for x in it['at']]
        # the other side: the print's words (Leidhold's reading, or the print's where it has otherwise)
        rds = []
        for ci, c in enumerate(it['claims']):
            key = (it['id'], ci); r_ = None
            if key in NOREAD2: continue
            if key in PRINT2: r_ = PRINT2[key]
            elif c['kind'] in ('read', 'insert', 'alt-read') and c['reading']: r_ = c['reading']
            elif c['kind'] in ('footnote', 'alt-note') and c['reading']:
                r_ = c['reading'].replace('I. ro.', 'l. 10.') if key == ('n0220', 0) else c['reading']
            if r_: rds.append((cs[ci][0], r_, c['kind']))
        texts = list(dict.fromkeys(r for _, r, _ in rds))
        if len(texts) == 1:
            new['otherPassage'] = texts[0]
            if it['at'] and all(k_ not in ('footnote', 'alt-note') for _, _, k_ in rds):
                p_, a_, b_ = new['at'][-1]; new['otherReadings'] = [[p_, b_, ' ' + texts[0]]]
        elif texts:
            new['otherPassage'] = '; '.join('%s: %s' % (', '.join(dict.fromkeys(l for l, r, _ in rds if r == t)), t) for t in texts)
        if by: new['checkedBy'] = by_label2(by)
        new['checkResult'] = result
        set_links(new, [link_of(c, it, ci) for ci, c in enumerate(it['claims'])])
        C[result] += 1
        out.append(new)
    assert not bad, bad
    # the changes Leidhold does not record

    def carve(unit, p, a, b, nid):
        """A new item's letters out of a Leidhold item that marks a whole article or paragraph there."""
        for x in out:
            if x['unit'] != unit or not x.get('at'): continue
            segs = []
            for q, s, e in x['at']:
                if q != p or e <= a or s >= b: segs.append([q, s, e]); continue
                assert sum(e_ - s_ for _, s_, e_ in x['at']) > 400, (nid, x['id'])
                if s < a: segs.append([q, s, a])
                if b < e: segs.append([q, b, e])
                C['carved from ' + x['id']] += 1
            x['at'] = segs
            if x.get('otherReadings') and x['otherReadings'][0][1] != segs[-1][2]: x['otherReadings'][0][1] = segs[-1][2]

    def how_new(keys):
        hs = [(P[k]['edition'], models_how(FV[k][3])) for k in keys]
        if len({h for _, h in hs}) == 1: return hs[0][1][0].upper() + hs[0][1][1:] + ('.' if len(hs) == 1 else ' in both prints.')
        return 'Checked: ' + '; '.join('%s %s' % h for h in hs) + '.'

    for nid, keys, unit, part, before, w26, wpr, typ, rem in NEW2:
        for k in keys: assert FV[k][0] in ('differs', 'other'), (k, FV[k][:2])
        text = part_text(U[unit], part); a, b = find_span2(text, before, w26)
        prints = ' and '.join(P[k]['edition'] for k in keys)
        if wpr is None: head, rem = rem, ''
        elif wpr: head = '%s %s "%s" for "%s".' % (prints, 'have' if len(keys) > 1 else 'has', wpr, w26)
        else: head = '%s %s "%s".' % (prints, 'omit' if len(keys) > 1 else 'omits', w26)
        ms = set(m for k in keys for m in FV[k][3])
        carve(unit, part, a, b, nid)
        x = {'id': nid, 'unit': unit, 'type': typ, 'placed': True, 'at': [[part, a, b]],
             'content': re.sub(r'\s+', ' ', '%s%s %s %s' % (head, '' if wpr is None else ' Not in Leidhold\'s notes.', rem, how_new(keys))).strip()}
        if wpr: x['otherPassage'] = wpr; x['otherReadings'] = [[part, b, ' ' + wpr]]
        elif wpr is None: x['otherPassage'] = OTHER2[nid]
        x['checkedBy'] = by_label2(ms); x['checkResult'] = 'not in Leidhold'
        set_links(x, [(P[k]['edition'], *next(iter(P[k]['leaf'].items()))) for k in keys])
        C['new text'] += 1; out.append(x)
    for nid, keys, unit, t, t26, typ, rem in NEW_MARGIN2:
        for k in keys: assert FV[k][0] == 'differs' and titles_of(FV[k][2]['reads'])[0] == t, (k, FV[k])
        assert titles_of(P[keys[0]]['margin1726'])[0] == t26
        prints = ' and '.join(P[k]['edition'] for k in keys)
        ms = set(m for k in keys for m in FV[k][3])
        x = {'id': nid, 'unit': unit, 'type': typ, 'placed': False, 'otherPassage': t,
             'content': re.sub(r'\s+', ' ', 'Marginal title: %s %s "%s" for "%s"%s Not in Leidhold\'s notes. %s %s' % (prints, 'have' if len(keys) > 1 else 'has', t, t26, '' if t26.endswith('.') else '.', rem, how_new(keys))).strip(),
             'checkedBy': by_label2(ms), 'checkResult': 'not in Leidhold'}
        set_links(x, [(P[k]['edition'], *next(iter(P[k]['leaf'].items()))) for k in keys])
        C['new margin'] += 1; out.append(x)
    for nid, k, prt, ed in NEW_TITLE2:
        r = FV[k][2]; assert ed in r['reads'], (k, r['reads'])
        x = {'id': nid, 'unit': 'Tit', 'type': prt + ', title page', 'placed': False, 'otherPassage': clean_reading(r['reads']),
             'content': 'The title page of %s has "%s" where 1726 has "The Second Edition, Corrected and Enlarg\'d." It keeps the motto from Cicero. Imprint: "%s" Not in Leidhold\'s notes. %s'
                        % (prt, ed, clean_reading(r['reads'].split('LONDON:')[1]).replace(' / ', ' ').strip(' /'), how_new([k])), 'checkedBy': by_label2(FV[k][3]), 'checkResult': 'not in Leidhold'}
        set_links(x, [(prt, *next(iter(P[k]['leaf'].items())))])
        C['new title page'] += 1; out.append(x)
    # the order of the book; no two items mark the same letters (an item that shares its span with another, same, marks none)
    def key(x):
        pos = x['at'][0] if x.get('at') else ['z', 10 ** 9]
        return (order[x['unit']], 0 if pos[0] == 't' else 1, pos[0], pos[1], x['id'])
    out.sort(key=key)
    ids = [x['id'] for x in out]; assert len(ids) == len(set(ids))
    occ = collections.defaultdict(dict)
    for x in out:
        if x.get('same'): continue
        for p, a, b in x.get('at', []):
            for q in range(a, b):
                assert q not in occ[(x['unit'], p)], (x['id'], occ[(x['unit'], p)][q]); occ[(x['unit'], p)][q] = x['id']
    marks = [dict((k, v) for k, v in x.items() if not (x.get('same') and k == 'at')) for x in out]
    D = mc.mark_data(DATA, marks, TITLE, PB)
    D['varsEd'] = out
    with open(DATA, 'w', encoding='utf-8') as f: json.dump(D, f, ensure_ascii=False, indent=1)
    print('items', len(out), 'Leidhold', sum(1 for x in out if x['checkResult'] != 'not in Leidhold'), 'new', sum(1 for x in out if x['checkResult'] == 'not in Leidhold'))
    print(collections.Counter(x['checkResult'] for x in out))
    print(collections.Counter(x.get('checkedBy', '') for x in out))
    for k, n in sorted(C.items(), key=str): print(n, k)
    json.dump({'results': collections.Counter(x['checkResult'] for x in out), 'claims': {k[6:]: n for k, n in C.items() if k.startswith('claim ')},
               'checkedBy': collections.Counter(x.get('checkedBy', '') for x in out)},
              open(os.path.join(R, 'write.json'), 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__' and sys.argv[1:] == ['write']:
    cmd_write()
