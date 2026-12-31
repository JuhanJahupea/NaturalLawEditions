# cg_extract.py [edition id ...] [--defense]: the citations of the collection's editions, one file an edition,
# work/cite_graph/<edition id>.json (nle-citations/1). With no id, every edition of the catalogue at HEAD; --defense also reads
# Vattel's Défense (work/cite_graph/def41/data.json, built by def41_data.py) for the measure against its gold set.
#  - A reference: an author or a work named with a place ("Grot. de J. B. ac P. l. 2. c. 3. § 4", "Cic. de Off. I. 7",
#    "Mr. Locke on Government, § 27"). The lexicon (cg_lex.py) gives the authors, their works and the titles that name an
#    author. After the name: an optional title, then the place: a run of numbered parts (book, chapter, §, question, page, verse;
#    a bare run "II, 8, 1" right after the name). "Ibid.", "l. c.", "d. l.", "eod." take the work, and the upper parts of the
#    place, of the citation before (of the same author where one is named); "Id.", "Idem", "ejusd." the author. A place right
#    after a citation, joined by "&", "et", "," or ";", continues it. Roman law: "l. 3. ff. de just. et jur.", "§. 1. Inst. de jure
#    nat.", "l. 7. Cod. de ..." (the title named by its words), "D. 1.1.3", "Dig. lib. 1. tit. 1. l. 3." The Bible: a book with a
#    chapter. A place after a name the lexicon does not know (a capitalized word or abbreviation within 30 characters before the
#    place) is a reference with that name as author ("lexicon": false). A place with no name before it is the edition's own
#    cross-reference and is left out.
#  - A mention: a name of the lexicon with no place.
#  - Each reference is resolved where its work is a text of the collection (cg_targets.py): the unit or units of the place.
#  - Output: {format, edition, date, lang, method, counts, citations: [{id, unit, part, where, at, raw, kind, author, authorKey,
#    work, workKey, title, locus, loc, via, target, lexicon}]}.
import sys, os, re, json, collections, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import cg_lex as LX

OUT = os.path.join(WORK, 'cite_graph')
LETTER = 'a-zà-ÿæœſ'
def nob(form):  # a form ends at a word end
    return '(?:' + form + ')(?![' + LETTER + '])'

# ---- the head: every name the lexicon knows, one named group each
groups, gmap = [], {}
def addg(name, forms, info):
    groups.append('(?P<%s>%s)' % (name, '|'.join(nob(f) for f in forms))); gmap[name] = info
addg('IBID', [LX.IBID], ('ibid',))
addg('IDEM', [LX.IDEM], ('idem',))
for i, (f, a, w, *fl) in enumerate(LX.TITLES): addg('t%d' % i, [f], ('title', a, w, bool(fl)))
for i, (name, f, strong) in enumerate(LX.BIBLE): addg('b%d' % i, [f], ('bible', name, strong))
for a in LX.AUTHORS: addg('a_' + a['key'], a['forms'], ('author', a['key']))
HEAD = re.compile(r'(?<![' + LETTER + r'\d])(?:' + '|'.join(groups) + ')', re.I)
# where a head can start: a capital or a figure, or the first letters of Ibid., Idem and their kind (the scan tries HEAD only there)
CAND = re.compile(r'(?<![A-Za-zÀ-ÿæœſÆŒ\d])(?:(?=[A-ZÀ-ÝÆŒ\d])|(?=(?:de\s+[A-Za-zÆŒ]|l[\'’]|ib|eod|ubi|loc|l\.\s*c|d\.|dicto|cit|supra|au\s+m|in\s+the\s+same|id|eund|ejusd|eiusd|the\s+same|le\s+m|même)))')
def heads_in(t):
    end = 0
    for c in CAND.finditer(t):
        if c.start() < end: continue
        m = HEAD.match(t, c.start())
        if m: end = m.end(); yield m
WORKF = {a['key']: [(k, re.compile(r'\s*[.,:]?\s*(?:in\s+(?:his\s+|sa\s+|seinem\s+)?|dans\s+(?:son|sa)\s+|en\s+(?:son|sa)\s+)?' + nob('|'.join(v[1])), re.I)) for k, v in a['works'].items()] for a in LX.AUTHORS}

# ---- the place
NUMV = r'(?:[IVXLCDM]+|[ivxlcdm]+|\d+(?:[a-z](?![a-z]))?|ult(?:im[oa])?\.?|penult\.?|fin\.?|pr\.?|princ\.?|unic\.?|un\.?)'
KW = {
 'book': r'lib(?:r(?:o|i|um)?|er)?|liv(?:r(?:e|\.)?)?|book|bk|buch|b(?=\.)|l(?=\.|\s+\d|\s+[IVXivx]+\b)',
 'tome': r'tom(?:e|us|o|i)?|vol(?:ume|\.)?|t(?=\.)|theil|th(?=\.)|bd',
 'part': r'part(?:ie|is|e|\.)?|pars|pt',
 'chap': r'cap(?:ut|ite|it|itulo|\.)?|c(?=\.|\s+\d)|ch(?:ap(?:ter|itre|t)?)?|kap(?:itel)?|capvt',
 'sect': r'§§?|sect(?:io|ion|ione|\.)?|sec|(?-i:s)(?=\.)|¶|para(?:gr(?:aph)?)?|art(?:ic(?:le|ulo|ulus)?)?|(?-i:a)(?=\.)|n(?:um(?:er(?:o|us)|b)?|o|º|r)?|num',
 'quaest': r'q(?:u(?:aest(?:io|ione)?|æst(?:io|ione)?|est)?|v|q)?',
 'dist': r'dist(?:inct(?:io|ione)?)?|disp(?:ut(?:at(?:io|ione)?)?)?|dub(?:ium|io)?|concl(?:us(?:io|ione))?|membr(?:o|um)?|tract(?:at(?:us|u))?|tr(?=\.)|lect(?:io|ione)?|(?-i:d)(?=\.)',
 'page': r'pag(?:e|ina|\.)?|pp|p(?=\.)|bl(?:at(?:t)?)?|fol(?:io)?|(?-i:f)(?=\.)|col(?:umn)?|seite|(?-i:s)(?=\.)',
 'verse': r'(?-i:v)(?:ers(?:e|u|us|ic\w*)?|s)?|ŷ|y(?=\.)|line',
 'note': r'not(?:e|a|\.)?|rem(?:arque)?|obs(?:erv)?|annot(?:at(?:io|ione))?',
 'ep': r'ep(?:ist(?:ola|olae|le|\.)?)?|letter|lett(?:re)?|ode|od(?=\.)|sat(?:yr(?:a|e))?|carm(?:en)?|serm(?:o|on)?|hom(?:il(?:ia)?)?|orat(?:io)?|prop(?:os(?:itio|ition))?|def(?:in(?:itio|ition))?|schol(?:ion)?|coroll?|exerc(?:it(?:atio)?)?|diss(?:ert(?:atio)?)?|ax(?:iom(?:a)?)?',
 'tit': r'tit(?:ul(?:us|o|um)|re)?',
 'lex': r'leg(?:e|is)?|lex|l(?=\.)',
}
KWRE = '|'.join('(?P<k_%s>%s)' % (k, v) for k, v in KW.items())
KWAFTER = r'(?:\.\s*|\s+|(?<=[§¶])|(?=\d))'   # a keyword ends in a stop, a space or a figure ("vix" is no verse)
NOL = r'(?<![' + LETTER + r'])'
ELEM = re.compile(r'(?:' + NOL + r'(?:' + KWRE + r')' + KWAFTER + r')?(?P<num>' + NUMV + r')(?![' + LETTER + r'\d])(?P<rng>\s*(?:-|–|—|ad|to|à|bis|usque\s+ad)\s*' + NUMV + r'(?![' + LETTER + r'\d]))?', re.I)
KWNUM = NOL + r'(?:' + KWRE + r')' + KWAFTER + NUMV + r'(?![' + LETTER + r'\d])'
KWNUM_U = NOL + r'(?:' + '|'.join('(?:%s)' % v for v in KW.values()) + r')' + KWAFTER + NUMV + r'(?![' + LETTER + r'\d])'   # the same, no named groups
SEP = re.compile(r'[\s,.:»«“”"]*')
AND = re.compile(r'\s*[,.]?\s*(?:&|et|and|und|ou|or)\s+(?=\d|[IVXLC]+(?![' + LETTER + r'])|[ivxlc]+\.)', re.I)
COMMA = re.compile(r'\s*,\s*(?=\d|[IVXLC]+(?![' + LETTER + r']))')
SEQ = re.compile(r'\s*[,.]?\s*(?:&\s*|et\s*)?(?:seqq?u?\.?|sqq?\.?|seq\.|suiv(?:ans|antes|\.)?|fol(?:l)?\.?|ff\.|&c\.?|sq\.)', re.I)
INTITLE = re.compile(r'\s*[,.]?\s*(?:de|du|des|of|on|in|ad|contra|pro|sur|vom|von)\s+[^;:()\d§]{2,45}?(?=\s*[,.]?\s*' + KWNUM + ')', re.I)
ROMAN = re.compile(r'^(?=[MDCLXVI])M{0,4}(?:CM|CD|D?C{0,4})(?:XC|XL|L?X{0,5})(?:IX|IV|V?I{0,5})$')
LOW = ('sect', 'page', 'verse', 'note', 'lex')

def is_num(v):
    if re.match(r'^\d', v): return True
    if ROMAN.match(v): return True
    return v.islower() and bool(ROMAN.match(v.upper())) and len(v) <= 6 and v not in ('d', 'l', 'm', 'c', 'cd', 'dc', 'cl', 'li', 'di', 'mi', 'lx')
def parse_locus(t, p, bare_ok, strong_bare=False):
    """The place starting at t[p:]: [[kind, value, range end, flags...]], end offset, embedded title text.
    kind '' for a bare number; flag 'seq' for "sq.", 'and' for a further place of the same kind ("§. 4. & 6")."""
    els, q, title = [], p, ''
    nxt_and = False
    while True:
        if nxt_and is None: break
        m0 = SEP.match(t, q); q2 = m0.end()
        if els and t[q:q2].count('.') > 1 and '\n' in t[q:q2]: break
        if els and not nxt_and:
            ti = INTITLE.match(t, q)
            if ti and not title and not HEAD.search(t, ti.start(), ti.end()): title = t[ti.start():ti.end()].strip(' ,.'); q2 = ti.end(); q2 = SEP.match(t, q2).end()
        m = ELEM.match(t, q2)
        if not m: break
        kind = next((k[2:] for k, v in m.groupdict().items() if k.startswith('k_') and v), '')
        num = m.group('num')
        if nxt_and and kind: break
        if not kind:
            if not els and not bare_ok: break
            if not is_num(num): break
            if len(num) == 1 and num in 'CDLMcdlm': break   # C. D. L. M.: names and words, not numbers
            if re.match(r'\d{4}$', num) and int(num) > 1000: break   # a year
        if kind and not is_num(num) and not re.match(r'(?:ult|penult|fin|pr|princ|unic|un)', num, re.I): break
        if kind == 'sect' and m.group('k_sect') and m.group('k_sect').lower() in ('a', 'n', 'no', 'nr', 'art') and not els and not bare_ok: break
        rng = re.sub(r'^\s*(?:-|–|—|ad|to|à|bis|usque\s+ad)\s*', '', m.group('rng') or '', flags=re.I)
        nform = kind == 'sect' and (m.group('k_sect') or '').lower().rstrip('.') in ('n', 'no', 'nr', 'num', 'numero', 'numerus', 'numb', 'nº')
        if nform and (any(x[0] == 'sect' for x in els) or sum(x[0] == '' for x in els) >= 3): kind = 'num'   # "§. 4. n. 1", "I, 4, 7. n. 2": a number inside the §
        if not kind and els and not nxt_and and els[-1][0] == 'sect' and is_num(num) and not re.match(r'\d{4}$', num): nxt_and = True   # "§. 7. 8": a second §
        if nxt_and: els.append([els[-1][0], num.rstrip('.'), rng, 'and'])
        else: els.append([kind, num.rstrip('.'), rng] + (['n'] if nform and kind == 'sect' else []))
        q = m.end(); nxt_and = False
        s = SEQ.match(t, q)
        if s: els[-1].append('seq'); q = s.end()
        a = AND.match(t, q)
        if a: q = a.end(); nxt_and = True; continue
        c = COMMA.match(t, q)
        if c:
            q = c.end()
            if els[-1][0] in LOW: nxt_and = True
            continue
    if not els: return None
    for i, e in enumerate(els[:-1]):
        if e[0] == 'page' and els[i + 1][0] in ('chap', 'sect', 'quaest') and 'and' not in els[i + 1][3:] and re.match(r'\d{1,2}$|[IVX]{1,4}$', e[1]): e[0] = 'part'   # "p. 1. c. 10": a part
    if all(k == '' for k, *_ in els) and not strong_bare and len(els) < 2: return None
    return els, q, title

KIND_SHORT = {'book': 'lib.', 'tome': 'vol.', 'part': 'p.', 'chap': 'c.', 'sect': '§', 'num': 'n.', 'quaest': 'q.', 'dist': 'd.', 'page': 'p.', 'verse': 'v.', 'note': 'not.', 'ep': 'ep.', 'tit': 'tit.', 'lex': 'l.', '': ''}
def locus_str(els): return ' '.join(('&' if 'and' in e[3:] else (KIND_SHORT[k] + ' ' if k else '')) + (' ' if 'and' in e[3:] else '') + v + ('-' + r if r else '') + (' sq.' if 'seq' in e[3:] else '') for e in els for k, v, r in [e[:3]])

# ---- Roman law
RUB_TOK = re.compile(r"\s*(?:&|(?:de|ad|et|vel|aut|in|qui|quae|quod|quib(?:us)?|ut|si|ne|pro|sive|seu|ex|a|ab|cum|per|sine|non|quando|quemadmodum|ubi)\b|[a-zæœ][a-zæœ]*\.?|[A-Z][a-zæœ]*\.|S\.?\s*C\.|SC\.|[A-Z][a-zæœ]+(?=\s+[a-z]))", re.I)
LAWSIG = re.compile(r'(?<![' + LETTER + r'])(?:(?P<ff>ff)\.?|(?P<D>D|Dig(?:est(?:a|is|\.)?)?|Pand(?:ect(?:is|ae|\.)?)?)\.?|(?P<C>C|Cod(?:ic(?:e|is))?)\.?|(?P<I>Inst(?:it(?:ut(?:ionibus|iones|\.))?)?|Instit)\.?|(?P<N>Nov(?:ell(?:a|ae|æ|is)?)?|Auth(?:ent(?:ica)?)?)\.?)(?![' + LETTER + r'])', re.I)
LEX = re.compile(r'(?<![' + LETTER + r'])(?:[Ll](?:eg(?:e|\.)?|ex|\.)?|Loi)\s*\.?\s*(?P<lex>\d+|[IVXL]+(?![a-z])|ult\.?|fin\.?|unic\.?|[A-Z][a-zæœ]+(?:\s+[a-zæœ]+){0,2}\.?)\s*(?:e\.?|er|me)?\s*[.,]?\s*(?:(?:§+|¶)\.?\s*(?P<par>\d+|[IVXL]+|ult\.?|fin\.?|[A-Z][a-zæœ]+(?:\s+[a-zæœ]+)?\.?)\s*[.,]?\s*)?(?:(?:in\s+)?(?:pr(?:inc)?\.?|fin\.?)\s*[.,]?\s*)?')
PARONLY = re.compile(r'(?<![' + LETTER + r'])(?:§+|¶)\.?\s*(?P<par>\d+|[IVXL]+|ult\.?|fin\.?|[A-Z][a-zæœ]+\.?|[a-z][a-zæœ]+(?:\s+[a-zæœ]+){0,2}\.?)\s*[.,]?\s*(?:(?:vs|vers|verb|v)\.\s*[a-zæœ]+\.?\s*)?')
NUMERIC = re.compile(r'(?<![' + LETTER + r'\d])(?P<sig>D|Dig|C|Cod|Inst|ff)\.?\s*(?P<a>\d+)\s*[.,]\s*(?P<b>\d+)\s*(?:[.,]\s*(?P<c>\d+))?(?:\s*[.,]\s*(?P<d>\d+))?(?![\d])')
TITFORM = re.compile(r'(?<![' + LETTER + r'])(?P<sig>Dig(?:est(?:a|is|\.)?)?|D|ff|Cod(?:ic(?:e|is))?|C|Inst(?:it(?:ut(?:ionibus|iones|\.))?)?)\.?\s*,?\s*(?:lib(?:ro)?|L|Liv)\.?\s*(?P<a>\d+|[IVXL]+)\s*[.,]?\s*(?:tit(?:ulo)?|t)\.?\s*(?P<b>\d+|[IVXL]+)\s*[.,]?\s*(?:(?:leg(?:e)?|l|lex|loi)\.?\s*(?P<c>\d+|[IVXL]+))?\s*[.,]?\s*(?:§\.?\s*(?P<d>\d+|[IVXL]+))?', re.I)
def rubric(t, p):
    """Words of a title of the Corpus iuris from t[p:] ("de adqu. rer. dom."): (text, end)."""
    q = p; out = []; ends = [p]
    while len(out) < 9:
        m = RUB_TOK.match(t, q)
        if not m or not m.group(0).strip(): break
        w = m.group(0).strip()
        if out and re.match(r'[A-Z]', w) and not w.endswith('.') and w.lower() not in ('de', 'ad'): break
        if re.match(r'(?:L|l|leg|Cod|C|D|ff|Inst|vid|vide|conf|add|adde|item|it|et\s+l)\.?$', w) and out: break
        if w == '&' and not re.match(r'\s*[a-zæœ]+\.|\s*[a-zæœ]+\s+[a-zæœ]+\.', t[m.end():m.end() + 30]): break   # "& demonstrat.", "& post lim.": not "& Grot.", "& ita"
        out.append(w); q = m.end(); ends.append(q)
        if re.match(r'\s*[;:()]', t[q:q + 2]): break
        cm = re.match(r',\s*(?=(?:qu[aeæ]|qui|quod|quib(?:us)?|ut|ne|si|et)\s)', t[q:q + 8], re.I)   # "de bonis, quae liberis adquir."
        if cm: q += cm.end()
    while len(out) > 1 and out[-1].lower() in ('&', 'et', 'ac', 'in', 'ad', 'vel', 'aut', 'de'):   # "de Sacros. Eccles. & in l. Si quis": not the title's words
        out.pop(); ends.pop(); q = ends[-1]
    txt = t[p:q].strip()
    return (txt, q) if out and len(txt) >= 3 else (None, p)
def law_spans(t):
    """Citations of the Corpus iuris: [(start, end, part, lex, par, rubric or None, numeric loc or None)]."""
    out = []
    for m in NUMERIC.finditer(t):
        sig = {'ff': 'D', 'Dig': 'D'}.get(m.group('sig'), m.group('sig')[0])
        if sig == 'C' and not m.group('c'): continue
        out.append((m.start(), m.end(), {'I': 'Inst', 'D': 'D', 'C': 'C'}[sig], None, None, None, [m.group(x) for x in 'abcd' if m.group(x)]))
    for m in TITFORM.finditer(t):
        sig = m.group('sig')[0].upper(); sig = {'F': 'D'}.get(sig, sig)
        out.append((m.start(), m.end(), {'I': 'Inst', 'D': 'D', 'C': 'C'}[sig], None, None, None, [m.group(x) for x in 'abcd' if m.group(x)]))
    for m in LAWSIG.finditer(t):
        part = 'D' if (m.group('ff') or m.group('D')) else 'C' if m.group('C') else 'Inst' if m.group('I') else 'Nov'
        if any(a <= m.start() < b for a, b, *_ in out): continue
        pre = t[max(0, m.start() - 60):m.start()]; base = m.start() - len(pre)
        lx = None
        for x in LEX.finditer(pre):
            if x.end() == len(pre) or not pre[x.end():].strip(' ,.'): lx = x
        pr = None
        if not lx:
            for x in PARONLY.finditer(pre):
                if x.end() == len(pre) or not pre[x.end():].strip(' ,.'): pr = x
        rb, e = rubric(t, m.end())
        if part == 'Nov':
            nm = re.match(r'\s*(\d+|[IVXLC]+)', t[m.end():])
            if not nm: continue
            out.append((m.start(), m.end() + nm.end(), 'Nov', None, None, None, [nm.group(1)])); continue
        if rb and re.fullmatch(r'[IVXLC]+\.?', rb.split()[0]): rb = None   # "L. VIII. C. VII.": a book and a chapter
        if rb and re.match(r'(?:orat|diuin|divin|book|l\.|lib|c\.|cap|ult|fin|tit\.|tom|vol|p\.|pag)', rb, re.I) and not re.match(r'h\.\s*t', rb, re.I): rb = None   # Quintilian, Lactantius, a book's place
        if part == 'Inst' and rb and not re.match(r'(?:de|ad|quib|qui|quod|si|per|in|pro|ex|ut|uti|unde|a|ab|h\.\s*t|eod)\b', rb, re.I): rb = None
        if not rb and not (part == 'Inst' and pr): continue
        if part == 'D' and m.group('D') and m.group('D') == 'D' and not (lx or pr): continue   # "D." alone: a name, not the Digest
        if part == 'C' and m.group('C') and m.group('C') == 'C' and not lx: continue
        if part == 'Inst' and not (lx or pr or rb): continue
        if not (lx or pr) and part != 'Inst': continue
        s = base + (lx or pr).start() if (lx or pr) else m.start()
        out.append((s, e, part, lx.group('lex') if lx else None, (lx.group('par') if lx else None) or (pr.group('par') if pr else None), rb, None))
    # Kames and the moderns: "l. 7. § 7. De pactis." with no part named: the Digest
    for m in re.finditer(r'(?<![' + LETTER + r'])[Ll]\.\s*(\d+)\.\s*(?:§\s*\.?\s*(\d+)\.?\s*)?(?:(?:in\s+)?pr\.?\s*)?(De|Ad|de|ad)\s+(?=[a-z])', t):
        if any(a <= m.start() < b for a, b, *_ in out): continue
        rb, e = rubric(t, m.start(3))
        if rb and re.match(r'de\s+(?:leg(?:ibus|ib\.)|off(?:iciis|ic\.|\.)|fin(?:ibus|\.)|rep(?:ublica|\.)|benef\w*|ira|nat(?:ura|\.)\s*deor|orat(?:ore|\.)|clem\w*|cive|civitate|regno|rege|jure|iure)\b', rb, re.I): rb = None   # a book's title: Plato, Cicero, Seneca
        if rb: out.append((m.start(), e, 'D?', m.group(1), m.group(2), rb, None))
    out.sort()
    keep = []
    for x in out:
        if keep and x[0] < keep[-1][1]: continue
        keep.append(x)
    return keep

# ---- the citing editions
def head_catalogue():
    return json.loads(subprocess.run(['git', 'show', 'HEAD:catalogue.json'], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
SELF = {   # forms that name the citing author's other works, or the work itself (left out)
    'wolff-jus-gentium-1749': [(r'(?:part\.?\s*\d+\.?\s*)?[IJ]ur\.\s*nat\.', 'wolff', 'jn'), (r'Phil\.\s*pract\.\s*(?:univ\.)?', 'wolff', 'ppu'), (r'Psych(?:ol)?\.\s*empir\.', 'wolff', 'psem'),
                               (r'Psych(?:ol)?\.\s*rat(?:ion)?\.', 'wolff', 'psra'), (r'Ontol\.', 'wolff', 'ont'), (r'Theol\.\s*nat\.', 'wolff', 'tn'), (r'Cosmol\.', 'wolff', 'cosm'),
                               (r'Log\.', 'wolff', 'log'), (r'Oecon\.', 'wolff', 'oec'), (r'Disc(?:urs)?\.\s*prael\.', 'wolff', 'disc'), (r'Polit\.', 'wolff', 'pol'), (r'Instit\.\s*(?:jur\.)?', 'wolff', 'inst')],
    'heineccius-elementa-1738': [(r'Elem\.\s*phil\w*\.?\s*(?:mor\w*\.?|rat\w*\.?)?', 'heineccius', 'phil')],
    'carmichael-supplementa-1724': [(r'majoris\s+Operis', 'pufendorf', 'djn'), (r'Suppl(?:ement(?:um|o)|\.)', 'carmichael', 'sup')],
    'vattel-1773': [(r'Pr[ée]lim(?:inaires|\.)', 'vattel', 'dg')],
    'hutcheson-passions-1728': [(r'Treat(?:ise)?\.?\s*(?:I|II|1|2)\b\.?', 'hutcheson', 'inq'), (r'Treat(?:ise)?\.?\s*(?:III|IV|3|4)\b\.?', 'hutcheson', 'pas')],
}
OWN = {   # the citing edition's own work: (author key, work key)
    'grotius-de-jure-belli-1646': ('grotius', 'jbp'), 'pufendorf-de-jure-naturae-1688': ('pufendorf', 'djn'), 'pufendorf-de-officio-1673': ('pufendorf', 'off'),
    'pufendorf-elementorum-1672': ('pufendorf', 'elem'), 'pufendorf-de-statu-imperii-1667': ('pufendorf', 'sti'), 'pufendorf-einleitung-1682': ('pufendorf', 'einl'),
    'pufendorf-de-habitu-1687': ('pufendorf', 'hab'), 'pufendorf-jus-feciale-1695': ('pufendorf', 'jfd'), 'cumberland-de-legibus-1672': ('cumberland', 'dln'),
    'heineccius-elementa-1738': ('heineccius', 'elem'), 'carmichael-supplementa-1724': ('carmichael', 'sup'), 'thomasius-institutiones-1688': ('thomasius', 'inst'),
    'hutcheson-inquiry-1726': ('hutcheson', 'inq'), 'hutcheson-passions-1728': ('hutcheson', 'pas'), 'hutcheson-system-1755': ('hutcheson', 'sys'),
    'hutcheson-institutio-1745': ('hutcheson', 'inst'), 'hutcheson-synopsis-metaphysicae-1744': ('hutcheson', 'syn'), 'hutcheson-logicae-compendium-1778': ('hutcheson', 'log'),
    'kames-criticism-1785': ('kames', 'crit'), 'kames-sketches-1788': ('kames', 'sk'), 'kames-equity-1778': ('kames', 'eq'), 'kames-law-tracts-1792': ('kames', 'lt'),
    'kames-essays-1779': ('kames', 'ess'), 'millar-ranks-1806': ('millar', 'ranks'), 'millar-historical-view-1803': ('millar', 'hv'), 'vattel-1773': ('vattel', 'dg'),
    'vattel-essai-1747': ('vattel', 'essai'), 'burlamaqui-1747': ('burlamaqui', 'pdn'), 'burlamaqui-droit-politique-1751': ('burlamaqui', 'pdp'), 'wolff-jus-gentium-1749': ('wolff', 'jg'),
    'suarez-de-legibus-1612': ('suarez', 'leg'), 'suarez-defensio-fidei-1613': ('suarez', 'def'), 'suarez-de-triplici-virtute-1621': ('suarez', 'tv'),
    'bellarmine-de-laicis-1620': ('bellarmine', 'laic'), 'bellarmine-de-potestate-1610': ('bellarmine', 'pot'), 'bayle-commentaire-1686': ('bayle', 'comm'),
    'grotius-de-veritate-1724': ('grotius', 'ver'), 'grotius-mare-liberum-1609': ('grotius', 'ml'), 'turnbull-principles-1740': ('turnbull', 'princ'),
    'turnbull-ancient-painting-1740': ('turnbull', 'paint'), 'turnbull-observations-1742': ('turnbull', 'obs'), 'fordyce-elements-1754': ('fordyce', 'elem'),
    'delolme-constitution-1784': ('delolme', 'const'), 'culverwell-light-of-nature-1652': ('culverwell', 'lon'), 'aurelius-meditations-1742': ('aurelius', 'med'),
    'mackintosh-vindiciae-1791': ('mackintosh', 'vind'),
}
def units_of(ed):
    if ed == 'vattel-defense-1741':
        import html as H
        d = json.load(open(os.path.join(OUT, 'def41', 'data.json')))
        def tx(h): return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<span class="pb"[^>]*>[^<]*</span>', '', re.sub(r'<(?!span class="pb")[^>]+>', '', h or '')).replace('</span>', ''))).strip()
        us = []
        for u in d['units']:
            us.append({'id': u['id'], 'text': tx(u.get('html', '')), 'notes': [{'mark': n.get('mark', ''), 'text': tx(n.get('html') or n.get('text', ''))} for n in u.get('notes', [])]})
        return us
    return json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']

def parts(u):
    yield 't', u.get('text', ''), 'text'
    for k, n in enumerate(u.get('notes', [])): yield 'n%d' % k, n.get('text', ''), 'note %s' % (n.get('mark') or k)

SENT_END = re.compile(r'[.!?;]\s+(?=[A-ZÀ-Ý][a-zà-ÿ]{3,}(?![a-zà-ÿ]*\.))')
def extract(ed, lang):
    import cg_targets as TG
    out, stats = [], collections.Counter()
    selfp = [(re.compile(nob(f)), a, w) for f, a, w in SELF.get(ed, [])]
    own = OWN.get(ed)
    last = None; last_by = {}; last_law = {}; hist_by = collections.defaultdict(list)
    for ui, u in enumerate(units_of(ed)):
        for part, t, where in parts(u):
            if not t: continue
            taken = []   # spans used by a reference
            cits = []
            # Roman law first
            for s, e, lpart, lex, par, rb, num in law_spans(t):
                if rb and re.match(r'(?:h\.\s*t|eod(?:em)?\.?\s*tit|d(?:ict)?[.o]?\s*tit)', rb, re.I):   # hoc titulo, eodem titulo, dicto titulo: the title cited last
                    rb = last_law.get(lpart.rstrip('?'))
                    if not rb: stats['h. t. with no title before'] += 1; continue
                elif rb: last_law[lpart.rstrip('?')] = rb
                c = {'unit': u['id'], 'part': part, 'where': where, 'at': [s, e], 'raw': t[s:e], 'kind': 'reference', 'author': 'Corpus iuris civilis',
                     'authorKey': 'corpus', 'workKey': 'corpus.' + lpart.rstrip('?'), 'work': {'D': 'Digest', 'D?': 'Digest', 'C': 'Codex', 'Inst': 'Institutes', 'Nov': 'Novels'}[lpart],
                     'law': {'part': lpart, 'lex': lex, 'par': par, 'rubric': rb, 'num': num}, 'lexicon': True}
                cm = commentary(t, s, e, cits[-1] if cits and cits[-1].get('law') else None)
                if cm: c['annotation'] = cm; stats["a commentator's commentary on a law"] += 1
                cits.append(c); taken.append((s, e))
            # names
            heads = []
            for m in heads_in(t):
                g = m.lastgroup; info = gmap[g]; txt = m.group(0)
                if info[0] not in ('ibid', 'idem', 'title') and not (txt[0].isupper() or txt[0].isdigit()): continue
                if info[0] == 'title' and txt.isupper() and re.search(r'[A-ZÀ-Ý]{4,}', txt): continue   # a heading in capitals ("CAPUT XIII. DE OFFICIIS")
                if any(a <= m.start() < b for a, b in taken): continue
                heads.append((m.start(), m.end(), info, txt))
            for rx, a, w in selfp:
                for m in rx.finditer(t):
                    if not any(a0 <= m.start() < b0 for a0, b0 in taken): heads.append((m.start(), m.end(), ('self', a, w), m.group(0)))
            heads.sort(key=lambda h: (h[0], -h[1]))
            hs = []
            for h in heads:
                if hs and h[0] < hs[-1][1]: continue
                if h[2][0] == 'title' and hs and hs[-1][2][0] == 'author' and hs[-1][2][1] != h[2][1] and h[0] - hs[-1][1] <= 3 \
                        and any(rx.match(t, hs[-1][1]) for _, rx in WORKF.get(hs[-1][2][1], [])):
                    stats["a title after another author's name: that author's work"] += 1; continue   # "Ambrosius de Offic. l. 3": not Cicero
                hs.append(h)
            i = 0
            while i < len(hs):
                s, e, info, txt = hs[i]
                nxt = hs[i + 1][0] if i + 1 < len(hs) else len(t)
                rec = {'unit': u['id'], 'part': part, 'where': where, 'raw': txt, 'lexicon': True, '_ui': ui}
                akey = wkey = None; title = ''; via = ''; ibhead = txt if info[0] == 'ibid' else ''
                if info[0] == 'author':
                    akey = info[1]
                elif info[0] in ('title', 'self'):
                    akey, wkey = info[1], info[2] or None
                elif info[0] == 'bible':
                    akey, wkey = 'bible', info[1]
                elif info[0] == 'ibid':
                    via = 'ibid'
                elif info[0] == 'idem':
                    via = 'idem'
                p = e
                # an author's title after the name
                if akey and akey in WORKF and not wkey:
                    for k, rx in WORKF[akey]:
                        m = rx.match(t, p)
                        if m and m.end() <= nxt + 2: wkey = k; title = m.group(0).strip(' ,:'); p = m.end(); break
                    if not wkey:
                        for j, (f, a2, w2, *_) in enumerate(LX.TITLES):
                            m = re.compile(r'\s*[,:]?\s*' + nob(f), re.I).match(t, p)
                            if m and a2 == akey: wkey = w2; title = m.group(0).strip(' ,:'); p = m.end(); break
                if via and i + 1 < len(hs) and hs[i + 1][2][0] == 'ibid' and hs[i + 1][0] - e < 4:   # "Idem ibid."
                    via = 'idem ibid'; p = hs[i + 1][1]; i += 1; ibhead = hs[i][3]
                if akey and i + 1 < len(hs) and hs[i + 1][2][0] == 'ibid' and hs[i + 1][0] - p < 4:   # "Grot. d. l."
                    via = 'ibid'; p = hs[i + 1][1]; i += 1; ibhead = hs[i][3]
                nxt = hs[i + 1][0] if i + 1 < len(hs) else len(t)
                # the place: right after, or after a title of up to 50 characters; it stops at the next name or a citation of the law
                lim = min([nxt] + [a for a, b in taken if a >= p])
                tt = t[:lim] if lim < len(t) else t
                gap = re.match(r'\s*[.,:(]?\s*', t[p:]).end()
                if akey and LX.BYKEY.get(akey, {}).get('kind') == 'journal':   # a journal: its year and month before the page
                    gap += JOURNAL_DATE.match(t, p + gap).end() - (p + gap)
                loc = None; before = None
                strong = info[0] in ('bible', 'ibid', 'idem') or (info[0] == 'author' and LX.BYKEY[akey]['kind'] in ('classical', 'patristic', 'scholastic')) or akey in ('grotius', 'pufendorf')
                if info[0] == 'bible' and not info[2]:
                    loc = parse_locus(tt, p + gap, True, False)   # an ambiguous book: chapter and verse both
                else:
                    loc = parse_locus(tt, p + gap, True, strong)
                if not loc and not via:
                    tm = re.match(r'\s*[,:]?\s*((?:(?:de|du|des|of|on|in|ad|sur|contra|pro|the|his|la|le|les|l\')\s+)?[^;:()\d§]{2,50}?)\s*[,.]?\s*(?=' + KWNUM + r'|(?:[IVXLC]+|\d+)\s*[,.]\s*\d)', t[p:p + 70], re.I)
                    if tm and not SENT_END.search(tm.group(1)) and not HEAD.search(tm.group(1)):
                        loc = parse_locus(tt, p + tm.end(), strong, False)
                        if loc: title = title or clean_title(tm.group(1))
                if not loc and not via and info[0] == 'title' and akey:   # the place before the title: "§. 6. de la Théodicée", "Lib. II. de Natura Deorum"
                    b0 = max(0, s - 50); mb = PLACE_BEFORE.search(t[b0:s])
                    if mb and not any(a < s and b > b0 + mb.start(1) for a, b in taken):
                        l2 = parse_locus(t[:s], b0 + mb.start(1), False, False)
                        if l2 and l2[1] >= b0 + mb.end(1) - 1: loc = (l2[0], p, l2[2]); before = b0 + mb.start(1)
                if loc:
                    els, q, ttl = loc
                    if ttl and not title: title = ttl
                    if info[0] == 'bible' and not info[2] and len([x for x in els if x[0] in ('', 'chap', 'verse')]) < 2 and not any(x[0] in ('chap', 'verse') for x in els): loc = None
                    if info[0] == 'bible' and any(x[0] not in ('', 'chap', 'verse') for x in els): loc = None   # "Mal. §. 16": no book of the Bible
                if loc:
                    els, q, _ = loc
                    s0 = before if before is not None else s
                    if akey == 'aquinas':
                        am = AQ_TAIL.match(t, q)
                        if am and (am.group('a') or am.group('ad')): q = am.end(); stats['Aquinas: the article or reply after the place'] += 1
                    rec.update(at=[s0, q], raw=t[s0:q], kind='reference', loc=els, locus=locus_str(els))
                    if before is not None: rec['placeBefore'] = True
                    fix = CORRECT.get((ed, u['id'], rec['raw']))
                    if fix: rec['loc'] = els = fix[0]; rec['locus'] = locus_str(els); rec['corrected'] = fix[1]
                    # Id., Ibid.
                    if via in ('ibid', 'idem ibid') and re.match(r'd\.?\s*l\b', ibhead, re.I) and els and els[0][0] == '':
                        stats['"d. l." with a number: a law of the title cited before'] += 1; i += 1; continue
                    if via in ('ibid', 'idem ibid') and not akey:
                        if not last or last.get('_ui', -9) < ui - 3: stats['ibid with no citation in this unit or the three before'] += 1; i += 1; continue
                        bl = ibid_blocked(t, s, last, u['id'], part, taken)
                        if bl:
                            stats['ibid after ' + bl[0]] += 1
                            if bl[1]:   # "Exam. pag. 64 ... Ibid. pag. 167": the work the lexicon does not know
                                rec.update(at=[s0, q], kind='reference', raw=t[s0:q], loc=els, locus=locus_str(els), author=bl[1], authorKey='?' + norm_name(bl[1]), work='', workKey='', lexicon=False, via='ibid')
                                cits.append(rec); taken.append((s0, q))
                            i += 1; continue
                        akey, wkey = last['authorKey'], last.get('workKey', '').split('.', 1)[-1] if last.get('workKey') else None
                        prev = same_chap(hist_by[akey], els) or last
                        rec['loc'] = fill(prev.get('loc', []), els); rec['locus'] = locus_str(rec['loc']); rec['base'] = prev.get('base') or prev['raw']
                    elif via == 'ibid' and akey:
                        prev = same_chap(hist_by[akey], els) or last_by.get(akey)
                        if prev:
                            wkey = wkey or (prev.get('workKey') or '').split('.', 1)[-1] or None
                            rec['loc'] = fill(prev.get('loc', []), els); rec['locus'] = locus_str(rec['loc']); rec['base'] = prev.get('base') or prev['raw']
                    elif via == 'idem':
                        if not last or last.get('_ui', -9) < ui - 3: stats['idem with no citation in this unit or the three before'] += 1; i += 1; continue
                        akey = last['authorKey']
                        if not wkey and LX.BYKEY.get(akey) and title:
                            for k, rx in WORKF.get(akey, []):
                                if rx.match(' ' + title): wkey = k; break
                        if not wkey and not title and last.get('workKey'): wkey = last['workKey'].split('.', 1)[-1]
                    set_work(rec, akey, wkey, title, ed, lang)
                    if via: rec['via'] = via
                    cits.append(rec); taken.append((s, q))
                    if rec['authorKey'] != 'corpus': last = rec; last_by[rec['authorKey']] = rec; hist_by[rec['authorKey']].append(rec)
                    an = annotation(t, s0, q)
                    if an: rec['annotation'] = an
                    # places that continue it: "& lib. 3. c. 5.", "; III, 2, 4."
                    while True:
                        cm = re.match(r'\s*[,;]?\s*(?:&|et|and|und|item|ac|atque|;)\s*(?:(?:in\s+)?(?:lib(?:ro)?|l)\.?\s*(?=\d|[IVX]))?', t[q:q + 12], re.I)
                        cm2 = re.match(r'\s*;\s*', t[q:q + 4])
                        st = q + (cm.end() if cm else (cm2.end() if cm2 else 0))
                        if st == q: break
                        if any(h[0] == st or (h[0] > q and h[0] <= st + 1) for h in hs[i + 1:i + 2]): break
                        l2 = parse_locus(t, st, rec['authorKey'] != 'bible' and akey in ('grotius', 'pufendorf') or info[0] == 'bible', strong)
                        if not l2 and re.match(r'\s*' + KWNUM, t[st:st + 14], re.I): l2 = parse_locus(t, st, False, False)
                        if not l2 or l2[1] - st < 2: break
                        if all(k == '' for k, *_ in l2[0]) and len(l2[0]) < 2 and info[0] != 'bible': break
                        c2 = dict(rec, at=[st, l2[1]], raw=t[st:l2[1]], loc=fill(rec['loc'], l2[0]), via='continued')
                        c2['locus'] = locus_str(c2['loc']); c2.pop('target', None)
                        set_work(c2, c2['authorKey'], (c2.get('workKey') or '').split('.', 1)[-1] or None, c2.get('title', ''), ed, lang)
                        cits.append(c2); taken.append((st, l2[1])); q = l2[1]; last = c2; last_by[c2['authorKey']] = c2; hist_by[c2['authorKey']].append(c2)
                        while i + 1 < len(hs) and hs[i + 1][0] < q: i += 1
                    while i + 1 < len(hs) and hs[i + 1][0] < q: i += 1
                elif info[0] in ('author', 'title') and akey and not (info[0] == 'title' and info[3]):
                    rec.update(at=[s, p], raw=t[s:p], kind='mention')
                    set_work(rec, akey, wkey, title, ed, lang, mention=True)
                    cits.append(rec)
                i += 1
            # places after a name the lexicon does not know
            for m in re.finditer(KWNUM, t, re.I):
                if any(a <= m.start() < b for a, b in taken): continue
                kinds = [k[2:] for k, v in m.groupdict().items() if k.startswith('k_') and v]
                pre = t[max(0, m.start() - 40):m.start()]
                hm = re.search(r'(?<![' + LETTER + r'])((?:[A-ZÀ-Ý][' + LETTER + r'\'’-]*\.?\s*){1,3})((?:[,]?\s*(?:de|du|des|of|on|in|ad|sur)\s+[^;:()§\d]{2,30}?)?)\s*[,.]?\s*$', pre)
                if not hm: continue
                name = hm.group(1).strip()
                w0 = re.sub(r'[.\s]+$', '', name.split()[0]).lower() if name.split() else ''
                if not w0 or w0 in LX.STOP_HEAD or w0 in LX.CUE or ROMAN.match(w0.upper()) or len(w0) < 2: continue
                if re.fullmatch(r'(?:' + KWRE + r')', w0, re.I) or re.match(r'(?:' + KWRE + r')\.?(?:[IVXLC]+|\d+)?\.?$', name.split()[0], re.I):
                    stats['a place in the work itself'] += 1; taken.append((m.start(), m.end())); continue
                if not re.search(r'[a-zà-ÿ]', name.split()[0]): continue   # capitals of a heading
                if SENT_END.search(pre[hm.start():]): continue
                if any(a <= m.start() - len(pre) + hm.start() < b for a, b in taken): continue
                if HEAD.search(name): continue
                lim2 = min([len(t)] + [a for a, b in taken if a > m.start()])
                loc = parse_locus(t[:lim2], m.start(), False, False)   # it stops at a citation already taken (a law)
                if not loc: continue
                els, q, ttl = loc
                if kinds and kinds[0] in ('sect',) and len(els) == 1 and not name.endswith('.'): continue
                s = m.start() - len(pre) + hm.start()
                rec = {'unit': u['id'], 'part': part, 'where': where, 'at': [s, q], 'raw': t[s:q], 'kind': 'reference', 'author': name.rstrip(', '),
                       'authorKey': '?' + norm_name(name), 'work': (hm.group(2) or ttl or '').strip(' ,.'), 'workKey': '', 'loc': els, 'locus': locus_str(els), 'lexicon': False}
                cits.append(rec); taken.append((s, q))
            cits.sort(key=lambda c: c['at'][0])
            out += cits
    # resolve and drop the edition's own work
    res = []
    KIND = {u['id']: u.get('kind') for u in units_of(ed)}
    for c in out:
        if own and c['kind'] == 'reference' and (c['authorKey'], (c.get('workKey') or '').split('.', 1)[-1]) == own: stats['own work'] += 1; continue
        if c['kind'] == 'reference' and (KIND.get(c['unit']) in ('contents', 'index') or re.match(INDEX_UNITS.get(ed, r'$^'), c['unit'])) and all(e[0] in ('page', '') for e in c.get('loc') or [['page']]) and not c.get('law'):
            stats['a page of the book itself, in its contents or index'] += 1; continue
        if c['kind'] == 'reference':
            TG.resolve(c, ed)
            T = c.get('target') or {}
            nt = next((e[1] for e in c.get('loc', []) if e[0] == 'note'), None)
            if nt and not c.get('annotation') and T.get('id') in TG.BARB and lang == 'fr':   # "Liv. II. Ch. III. § 3. note 10" in French: a note of Barbeyrac's translation
                c['annotation'] = {'by': ['Barbeyrac'] if T['id'] != 'grotius-de-jure-belli-1646' else ['Barbeyrac, or Grotius in Barbeyrac\'s translation'], 'how': 'note %s of the French translation' % nt, 'note': nt}
            TG.annot_target(c)
        res.append(c)
    for k, c in enumerate(res): c['id'] = 'c%05d' % k; c.pop('_ui', None)
    return res, stats

TITLE_START = re.compile(r'(?:de|du|des|of|on|in|ad|sur|contra|pro|the|his|la|le|les|l\'|[A-ZÀ-Ý]\S*|\S+\.)$', re.I)
def clean_title(x):
    """A work's title between a name and a place: from its first word that is capitalized, abbreviated or a preposition."""
    w = x.strip(' ,.').split()
    while w and not (TITLE_START.match(w[0]) and (w[0][0].isupper() or w[0].endswith('.') or w[0].lower() in ('de', 'du', 'des', 'of', 'on', 'in', 'ad', 'sur', 'contra', 'pro'))): w.pop(0)
    return ' '.join(w).strip(' ,.')
JOURNAL_DATE = re.compile(r'(?:\s*[,.]?\s*(?:(?:A\.|An(?:no|n?\.)|ann\.)\s*)?1[5-8]\d\d\b\.?|\s*[,.]?\s*(?:Mens(?:e|is|\.)?\s*)?(?:Janv|Jan|F[ée]vr|F[ée]v|Febr?|Mars|Mart|Avr|Apr|Mai|May|Juin|Jun|Juil|Jul|Ao[uû]t|Aug|Sept|Sep|Oct|Nov|D[ée]c)\w*\.?)*', re.I)
PLACE_BEFORE = re.compile(r'(' + KWNUM_U + r'(?:[\s.,]*(?:&|et|and|-|–)?[\s.,]*(?:' + KWNUM_U + r'|' + NUMV + r'(?![' + LETTER + r'])))*)[\s.,]*(?:(?:&\s*)?suiv\w*\s+|(?:&\s*)?seqq?\.?\s*|sqq?\.?\s*)?(?:de\s+la\s+|de\s+l[\'’]\s*|du\s+|des\s+|de\s+|in\s+|dans\s+(?:la\s+|le\s+|les\s+|sa\s+|son\s+)?|of\s+(?:the\s+|his\s+)?|en\s+)?$', re.I)
def norm_name(s): return re.sub(r'[^a-z]', '', s.lower().replace('æ', 'ae').replace('œ', 'oe'))[:14]
# A misprint the readers of round 1 found, which the "d. l." after it repeat: (edition, unit, citation) -> (place, note)
CORRECT = {('pufendorf-de-jure-naturae-1688', 'IV.2.3', 'Grot. l. 2. c 3. §. 10'):
           ([['book', '2', ''], ['chap', '13', ''], ['sect', '10', '']], 'the text reads "c 3"; the readers of round 1 take it as c. 13 (Grotius II.13, on oaths), as the "d. l." after it in IV.2.3-8 require')}

INDEX_UNITS = {'kames-criticism-1785': r'Ix\.'}   # the index of the Elements ("Cicero pro Archia poeta censured ii. 80": volume and page of the book)

def same_chap(hist, new):
    """"d. Cap. XI. § 12": the latest citation of the work at that chapter, for its book."""
    ch = next((e[1] for e in new if e[0] == 'chap'), None)
    if ch is None or any(e[0] == 'book' for e in new): return None
    import cg_targets as TG
    n = TG.num(ch)
    for r in reversed(hist[-40:]):
        if any(e[0] == 'chap' and TG.num(e[1]) == n for e in r.get('loc', [])) and any(e[0] == 'book' for e in r.get('loc', [])): return r
    return None

# ---- a citation of an annotator's note on the place ("Ziegler. ad Grot. l. 2. c. 1. §. 3"), or of the place with the notes
ANNOT = (r'(?:Barbey?ra(?:c|qu)\w*|Barberack\w*|Barbeirac\w*|Hert(?:ius|ii|io|ium)?|Ziegl(?:er(?:us|i)?|\.)|B(?:œ|oe|ö|o)c?k?l(?:er(?:us|i)?)?|Felden(?:us|i)?|'
         r'Gronov(?:ius|ii)?|Gronou|Obrecht\w*|Henniges\w*|Osiander\w*|Textor\w*|Tesmar\w*|Vitriar\w*|Kulpis\w*|Mascov\w*|Carmichael\w*|Titi(?:us|i)|Cocce[ij]\w*)(?![a-zæœ])\.?')
AN_NAME = {'barb': 'Barbeyrac', 'bare': 'Barbeyrac', 'bœcl': 'Boecler', 'gron': 'Gronovius', 'hert': 'Hertius', 'zieg': 'Ziegler', 'boec': 'Boecler', 'bœcl': 'Boecler', 'böcl': 'Boecler', 'bocl': 'Boecler', 'boek': 'Boecler',
           'feld': 'Felden', 'gron': 'Gronovius', 'obre': 'Obrecht', 'henn': 'Henniges', 'osia': 'Osiander', 'text': 'Textor', 'tesm': 'Tesmar', 'vitr': 'Vitriarius',
           'kulp': 'Kulpis', 'masc': 'Mascov', 'carm': 'Carmichael', 'titi': 'Titius', 'cocc': 'Cocceji'}
AN_BEFORE = re.compile(r'(?:(?P<n>(?:' + ANNOT + r')(?:\s*(?:&|et|,)\s*(?:' + ANNOT + r'))*)[’\'s]*\s*,?\s*(?:(?:notes?|Notes?|notas?|annot\w*\.?)\s+)?(?:ad\.?|in|on|upon|sur|zum|über|ibid\.?|ibidem)\s*(?:d\.\s*l\.\s*)?'
                       r'|(?P<t>(?:' + ANNOT + r'),?\s+(?:dans\s+ses|in\s+his)\s+notes?\s+(?:sur|on)|traducteur\s+sur|Note\s+\d+\s*,?\s*sur|Anmerckungen\s+zum|annot\.\s*\w+\.?\s+in|notes?\s+\d*\.?\s*de\s+(?:Mr\.|Monsr\.|M\.)?\s*Barbeyrac\w*\s+sur\s+le\s+§\.?\s*\d+\.?\s*du\s+grand\s+Ouvrage\s+de))\s*$', re.I)
AN_AFTER = re.compile(r'\W{0,3}\s*(?:(?:(?:avec|with|&|et|und)\s+(?:les\s+)?|ajoutez-y\s+les\s+)(?:notes?|Notes?|remarques)\s+(?:de\s+)?(?:Mr\.|Monsr\.|M\.)?\s*|(?:&|et)\s+ibi\s+)(?P<n>(?:' + ANNOT + r')(?:\s*(?:&|et|,)\s*(?:' + ANNOT + r'))*)', re.I)
def an_names(s): return sorted({AN_NAME.get(re.sub(r'[^a-zœö]', '', x.lower())[:4], x) for x in re.findall(ANNOT, s, re.I)})
def annotation(t, s, q):
    b = AN_BEFORE.search(t[max(0, s - 90):s])
    if b and (b.group('n') or b.group('t')):
        if b.group('t'):
            w = b.group('t').lower()
            by = ['Thomasius'] if 'anmerck' in w else (an_names(w) or ['Barbeyrac'] if ('traducteur' in w or 'barbey' in w or w.startswith('note')) else an_names(w))
            if 'annot' in w: by = an_names(b.group('t')) or ['an annotator']
        else: by = an_names(b.group('n'))
        A = {'by': by, 'how': 'the note on the place', 'words': b.group(0).strip()}
        ms = re.search(r'§\.?\s*(\d+)', b.group(0))
        if ms: A['sect'] = ms.group(1)   # "la note 1. de Mr. Barbeyrac sur le §. 9. du grand Ouvrage de Puf. Liv. I. Ch. VI."
        return A
    a = AN_AFTER.match(t, q)
    if a: return {'by': an_names(a.group('n')), 'how': 'the place and the notes on it', 'words': a.group(0).strip()}
    b = COM_BEFORE.search(t[max(0, s - 45):s])   # "Cajet. ad. Thom. 2. 2. q. 40": Cajetan's commentary on the Summa
    if b and re.search(r'(?:ad|in|super|sup)\.?\s*(?:d(?:ict)?[.ao]?\s*)?$', b.group(0)):
        return {'by': [com_name(b.group('n'))], 'how': 'the commentary on the place', 'words': b.group(0).strip()}
    b = EXPOS.search(t[max(0, s - 40):s])
    if b and (b.group('p') != '.' or GEN_NAME.match(t, s)):
        return {'by': ['the commentators'], 'how': 'the commentary on the place', 'words': b.group(0).strip()}
    return None

AQ_TAIL = re.compile(r'\s*[.,]?\s*(?:ar(?:t(?:ic(?:ul(?:o|us|um)|\.)?|\.)?)?\.?\s*(?P<a>\d+|[IVX]+)\b\s*[.,]?\s*)?(?:(?:in\s+)?(?:resp(?:ons\w*)?\.?\s*)?ad\s*(?P<ad>\d+|[IVX]+\b|prim\w*|secund\w*|terti\w*|quart\w*|quint\w*|sext\w*)(?:\s*m\b)?\.?)?', re.I)
# a commentator on the Corpus iuris or on Aquinas, named before the place with "in" or "ad" ("Bald. in l. 1. C. unde vi", "Cajet. ad Thom.")
COMMENT = (r'(?:Bald(?:us|i|o)?|Bal|Bart(?:h)?(?:ol(?:us|i|o|um)?)?|Barthol\w*|Iason|Jason|Iaso|Cyn(?:us|i)?|Angel(?:us|i)?|(?:Joh?\.\s*|Io\.\s*)?Fab(?:er|ri|ro)?|Panorm\w*|Abb(?:as)?|'
           r'Caiet\w*|Cajet\w*|Salic\w*|Accurs\w*|Gl(?:oss(?:a|\.)?)?|Otto|Vinn(?:ius|ii)?|Cuiac\w*|Cujac\w*|Donell\w*|Duaren\w*|Hotom\w*|Gothofred\w*|Covarr\w*|Felin(?:us)?|'
           r'Imol(?:a)?|Ripa|Zas(?:ius)?|Hostiens\w*|Dd|Doct(?:ores)?|Theophil\w*|Alciat\w*|Paul(?:us)?\.?\s+de\s+Castro|Castrens\w*|Decius)(?![a-zæœ])\.?')
COM_NAME = {'bald': 'Baldus', 'bal': 'Baldus', 'bart': 'Bartolus', 'bar': 'Bartolus', 'iaso': 'Jason de Mayno', 'jaso': 'Jason de Mayno', 'cyn': 'Cynus', 'cynu': 'Cynus', 'ange': 'Angelus',
            'fab': 'Faber', 'fabe': 'Faber', 'fabr': 'Faber', 'joh': 'Faber', 'jo': 'Faber', 'io': 'Faber', 'pano': 'Panormitanus', 'abb': 'Panormitanus', 'abba': 'Panormitanus', 'caie': 'Cajetan', 'caje': 'Cajetan',
            'sali': 'Salicetus', 'accu': 'Accursius', 'gl': 'the Gloss', 'glos': 'the Gloss', 'otto': 'Otto', 'vinn': 'Vinnius', 'cuia': 'Cujas', 'cuja': 'Cujas', 'done': 'Donellus',
            'duar': 'Duarenus', 'hoto': 'Hotman', 'goth': 'Godefroy', 'cova': 'Covarruvias', 'feli': 'Felinus', 'imol': 'Imola', 'ripa': 'Ripa', 'zas': 'Zasius', 'zasi': 'Zasius',
            'host': 'Hostiensis', 'dd': 'the doctors', 'doct': 'the doctors', 'theo': 'Theophilus', 'alci': 'Alciato', 'paul': 'Paulus de Castro', 'cast': 'Paulus de Castro', 'deci': 'Decius'}
COM_WITH = r'(?:(?:cum|&|et)\s+al(?:ii|ij|iis|ijs|ios|ijs|ys)\s*,?\s*(?:not(?:antur|ant|at)\s+)?)?'   # "Bald. cum alijs in l. 2.", "Bart. & alios notantur in l. 2."
COM_BEFORE = re.compile(r'(?<![' + LETTER + r'])(?P<n>' + COMMENT + r')\s*,?\s*' + COM_WITH + r'(?:ver[oò]\s+)?(?:(?:ad\.?|in|super|sup\.)\s*(?:d(?:ict)?[.ao]?\s*)?)?(?:§\.?\s*[A-Za-z][^,;§]{0,30}?,?\s*)?$')
# "Barth. in dicta l. De quibus, & dicta l. 2. C. Quae sit long. consuet.": a law named by its first words, joined by "&" to this one
COM_PAIR = re.compile(r'(?<![' + LETTER + r'])(?P<n>' + COMMENT + r')\s*,?\s*' + COM_WITH + r'(?:ad\.?|in)\s*(?:d(?:ict)?[.ao]?\s*)?(?:l(?:eg)?\.|lege)\s*[A-Z][^;.§]{0,25}?,?\s*(?:et|&|ac)\s*(?:(?:in|ad)\s+)?(?:d(?:ict)?[.ao]?\s*)?$')
# "plures ex modernis expositoribus D. Thomae sequuntur in 1. 2. q. 97": the commentators on an author, not the author
EXPOS = re.compile(r'(?<![' + LETTER + r'])(?:expositor(?:es|um|ibus|is)?|interpret(?:es|um|ibus)|commentator(?:es|um|ibus|is|s)?|scholiast(?:es|a|ae|æ)?)(?![' + LETTER + r'])\s*(?P<p>[.,])?\s*$', re.I)
GEN_NAME = re.compile(r'(?:(?:D|S|Div|Sanct)\w*\.?\s*)?[A-Z][' + LETTER + r']*(?:æ|ae|i|is)(?![' + LETTER + r'])')
def com_name(n): return COM_NAME.get(re.sub(r'[^a-z]', '', n.lower())[:4], COM_NAME.get(re.sub(r'[^a-z]', '', n.lower())[:3], n))
def commentary(t, s, e, prev):
    """A citation of a commentary on a law: the commentator named before it ("Bal. ad l. 2. C. de serv.", "Barthol. in leg. 1. C."),
    a number of the commentary after it ("l. 1. C. unde vi n. 24"), or a law joined by "et in" to one cited so."""
    b = COM_BEFORE.search(t[max(0, s - 45):s])
    if b and (re.search(r'(?:ad|in|super|sup)\.?\s*(?:d(?:ict)?[.ao]?\s*)?(?:§[^;]*)?$', b.group(0)) or re.match(r'(?:Joh?|Io)\.', b.group('n'))):
        return {'by': [com_name(b.group('n'))], 'how': "the commentary on the law", 'words': b.group(0).strip()}
    b = COM_PAIR.search(t[max(0, s - 75):s])
    if b: return {'by': [com_name(b.group('n'))], 'how': "the commentary on the law", 'words': b.group(0).strip()}
    if (re.search(r'(?<![a-z])n(?:um)?\.?\s*$', t[s:e]) and re.match(r'\s*\d', t[e:e + 5])) or re.match(r'\s*n(?:um)?\.\s*\d', t[e:e + 10]):
        if prev and prev.get('annotation') and re.fullmatch(r'[\s\d.,&;]*(?:et|&|ac)?\s*(?:in|ad)\s*(?:d(?:ict)?[.ao]?\s*)?(?:leg\.?|l\.)?\s*', t[prev['at'][1]:s][-40:] or ''):
            return dict(prev['annotation'], words='')
        return {'by': [(prev or {}).get('annotation', {}).get('by', ['a commentator'])[0]] if prev and prev.get('annotation') else ['a commentator'], 'how': 'a number ("n.") of a commentary on the law'}
    if prev and prev.get('annotation') and prev['annotation'].get('how', '').startswith(('the commentary', 'a number')) and re.fullmatch(r'\s*(?:n(?:um)?\.?\s*\d+[\d\s,.&]*)?[.,;]?\s*(?:et|&|ac)\s*(?:in|ad)\s*(?:d(?:ict)?[.ao]?\s*)?', t[prev['at'][1]:s]):
        return dict(prev['annotation'], words='')   # "Bald. ad l. non ideo minus. C. de acc. et in l. 2. C. de servit."
    return None
# "ibid." refers to the citation just before: not past a law, another work's place or a place in the work itself
OTHER_PLACE = re.compile(r'(?<![' + LETTER + r'])([A-ZÀ-Ý][' + LETTER + r']{3,})\b[^;:()]{0,60}?(?<![' + LETTER + r'])(?:lib|cap|c|l|tom|vol|p|pag|sect)\.?\s*(?:\d|[IVXLC]+\b)')
SELF_PLACE = re.compile(r'\(\s*(?:Lib\.?\s*[IVXL]+\.?\s*,?\s*)?§+\.?\s*[IVXLC\d]+')
def ibid_blocked(t, s, last, uid, part, taken):
    a = last['at'][1] if last.get('unit') == uid and last.get('part') == part else 0
    if any(a <= x < s for x, y in taken): return 'a citation of the law between', None
    w = re.sub(r'<span class="pb"[^>]*>\s*(?:p\.\s*\d+)?|<[^>]*>', lambda m: ' ' * len(m.group(0)), t[a:s])   # no page markers
    if SELF_PLACE.search(w): return 'a place in the work itself', None
    found = None
    for m in OTHER_PLACE.finditer(w):
        if m.group(1).lower() not in LX.STOP_HEAD and not re.fullmatch(r'(?:' + KWRE + r')', m.group(1), re.I) and m.group(1) not in ('Ibid', 'Idem', 'Vide', 'Voyez', 'Conf', 'Adde', 'Item', 'See'):
            found = m.group(1)
    return ("another work's place between", found) if found else None

def fill(prev, new):
    """The upper parts of the place before, where the new place gives only the lower ones ("ibid. §. 4")."""
    if not prev: return new
    order = ['tome', 'part', 'book', 'chap', 'quaest', 'dist', 'sect', 'num', 'note', 'verse', 'page']
    kinds = [k for k, *_ in new]
    if '' in kinds or not kinds: return new
    if new[0][0] == 'sect' and 'n' in new[0][3:] and any(e[0] == 'sect' or e[0] == '' for e in prev): new = [['num'] + list(new[0][1:3])] + new[1:]; kinds[0] = 'num'   # "ibid. n. 5"
    top = min(order.index(k) if k in order else 99 for k in kinds)
    main = [e for e in prev if 'and' not in e[3:]]
    bare = [e for e in main if e[0] == '']
    pos = {2: ['book', 'chap'], 3: ['book', 'chap', 'sect']}.get(len(bare), [])
    named = [([pos[bare.index(e)]] + list(e[1:3])) if e[0] == '' and pos else e for e in main]
    keep = [e for e in named if e[0] in order and order.index(e[0]) < top]
    return keep + new
def set_work(rec, akey, wkey, title, ed, lang, mention=False):
    if akey == 'pliny' and re.search(r'Paneg|Epist|\bEp\.', rec.get('raw', '') + ' ' + (title or '')):   # the Younger
        akey, wkey = 'pliny_younger', 'pan' if re.search(r'Paneg', rec.get('raw', '') + ' ' + (title or '')) else 'ep'
    a = LX.BYKEY.get(akey)
    if akey == 'bible':
        rec.update(author='Bible', authorKey='bible', work=wkey or '', workKey='bible.' + (wkey or '?')); return
    if not a: rec.update(author=akey, authorKey=akey, work=title, workKey=''); return
    if not wkey and not mention:
        wkey = default_work(a, rec.get('loc', []), title, lang, ed)
    rec.update(author=a['name'], authorKey=akey, work=a['works'][wkey][0] if wkey in a['works'] else (title or ''), workKey=(akey + '.' + wkey) if wkey in a['works'] else '')
    if title: rec['title'] = title
OWN_DEFAULT = {('grotius-de-veritate-1724', 'grotius'): 'ver'}   # Le Clerc's notes on De veritate: "Grotius Lib. II, 10" is the work itself
def default_work(a, els, title, lang, ed=None):
    k = a['key']
    if (ed, k) in OWN_DEFAULT and not title: return OWN_DEFAULT[(ed, k)]
    nums = [e for e in els if e[0] in ('', 'book', 'chap', 'sect')]
    if k == 'pufendorf':
        b = next((v for kk, v, *_ in els if kk in ('book', '')), None)
        return 'djn'
    if k == 'aquinas':
        return 'st' if any(kk == 'quaest' for kk, *_ in els) else None
    return a['default']

def run(eds, defense=False):
    cat = head_catalogue()
    info = {e['id']: e for e in cat['editions']}
    todo = eds or [e['id'] for e in cat['editions']]
    os.makedirs(OUT, exist_ok=True)
    if defense: todo = list(todo) + ['vattel-defense-1741']
    for ed in todo:
        e = info.get(ed, {'id': ed, 'lang': 'fr', 'date': '1741', 'author': 'Emer de Vattel', 'title': 'Défense du système leibnitien'})
        cits, st = extract(ed, e.get('lang'))
        n = collections.Counter(c['kind'] for c in cits)
        tg = collections.Counter((c.get('target') or {}).get('status', 'none') for c in cits if c['kind'] == 'reference')
        doc = {'format': 'nle-citations/1', 'edition': ed, 'date': e.get('first') or e.get('date'), 'lang': e.get('lang'),
               'method': 'tools/transcription/cg_extract.py (lexicon cg_lex.py, places resolved by cg_targets.py)',
               'counts': {'references': n['reference'], 'mentions': n['mention'], 'outside the lexicon': sum(1 for c in cits if not c['lexicon']), 'targets': dict(tg), 'left out': dict(st)},
               'citations': cits}
        json.dump(doc, open(os.path.join(OUT, ed + '.json'), 'w'), ensure_ascii=False, indent=0)
        print('%-40s %6d references %6d mentions  %s' % (ed, n['reference'], n['mention'], dict(tg)))

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    run(args, '--defense' in sys.argv)
