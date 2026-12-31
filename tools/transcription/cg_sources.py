# cg_sources.py: the places of the citation graph in the collection's source texts (catalogue.json `texts`, outside editions/).
# resolve(c, tid) -> (loci, scope, note): loci are the text's own loci, as its reuse rows write them ("D. 41.1.3", "De officiis 1.20",
# "ST I-II q. 94 a. 2", "Liv. II ch. III § 4", "§ 534"). passage(tid, locus) -> the words of that locus, for the readers.
# Texts read: work/latlib/segments.json (Cicero, Seneca), work/latlib/justinian.json and the Latin Library pages in
# work/latlib/raw/justinian/ (titles and their rubrics), work/latlib/aquinas.json, the Latin Library pages of Tacitus and
# Caesar in work/kames_tracts/latin/, Barbeyrac's translations and Wolff's works in texts/ (page transcriptions with
# <<LIVRE n>>, <<CHAP n>>, <<§ n>> markers), the units of Locke's Two Treatises (the edition locke-two-treatises-1764) and Hobbes's
# Humane Nature (work/hutcheson_occasional/sources/HOB84.json).
import os, re, json, html, glob, unicodedata, collections
from paths import ROOT, WORK
import cg_lex as LX

LAT = os.path.join(WORK, 'latlib')
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
def num(v):
    if v is None: return None
    v = str(v).strip().rstrip('.')
    m = re.match(r'^\d+', v)
    if m: return int(m.group(0))
    u = v.upper()
    if not re.fullmatch(r'[IVXLCDM]+', u): return None
    n = 0
    for i, ch in enumerate(u):
        x = ROM[ch]; n += -x if i + 1 < len(u) and ROM[u[i + 1]] > x else x
    return n
def roman(n):
    out = ''
    for v, r in ((1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += r; n -= v
    return out
def fold(s):
    s = unicodedata.normalize('NFD', s.lower().replace('æ', 'ae').replace('œ', 'oe').replace('ſ', 's'))
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
    return s.replace('j', 'i').replace('v', 'u')

def main_els(els): return [e for e in els if 'and' not in e[3:]]
def nums(els, kinds):
    """The numbers of the place: by kind, and the bare ones in order."""
    r = collections.defaultdict(list)
    for e in main_els(els): r[e[0]].append(num(e[1]))
    return r

TEXT = {}   # tid -> {locus: text}
ORDER = {}  # tid -> [locus] in order
def put(tid, loc, text):
    TEXT.setdefault(tid, {}); ORDER.setdefault(tid, [])
    if loc not in TEXT[tid]: ORDER[tid].append(loc); TEXT[tid][loc] = text
    else: TEXT[tid][loc] += ' ' + text
def passage(tid, loc):
    load(tid)
    return TEXT.get(tid, {}).get(loc, '')

LOADED = set()
def load(tid):
    if tid in LOADED: return
    LOADED.add(tid)
    f = LOADERS.get(tid)
    if f: f(tid)

# ---- Cicero and Seneca
CHAP = {}   # (src, work) -> {(book, chapter): [loci]}
WORKNAME = {'De amicitia (Laelius)': 'De amicitia', 'De senectute (Cato maior)': 'De senectute', 'De imperio Cn. Pompei (pro lege Manilia)': 'De imperio Cn. Pompei',
            'Pro Rabirio': 'Pro Rabirio perduellionis reo', 'Epistulae': 'Epistulae ad familiares'}
def load_latin(tid):
    src = {'cicero-latin': 'CIC', 'seneca-latin': 'SEN'}[tid]
    for s in json.load(open(os.path.join(LAT, 'segments.json'))):
        if s['src'] == src: put(tid, s['work'] + ' ' + s['locus'], s['text'])
    # chapters of the Perseus texts: <milestone unit="chapter" n=".."/> inside the sections
    import latin_sources as LS
    auth = 'phi0474' if src == 'CIC' else 'phi1017'
    names = LS.CIC if src == 'CIC' else LS.SEN
    for w, title in names.items():
        p = os.path.join(LAT, 'xml', '%s.phi%03d.xml' % (auth, w))
        if not os.path.exists(p): continue
        h = open(p, encoding='utf-8').read()
        h = h[h.find('<body'):]
        stack, cur, m = [], None, {}
        for t in re.finditer(r'<div\b[^>]*>|</div>|<milestone\b[^>]*>', h):
            g = t.group(0)
            if g.startswith('</div'):
                if stack: stack.pop()
                continue
            n = re.search(r'\bn="([^"]*)"', g); n = n.group(1) if n else ''
            if g.startswith('<milestone'):
                if 'unit="chapter"' not in g: continue
                cur = n
                if stack and stack[-1][0] == 'section': m.setdefault((stack_book(stack), cur), []).append(stack[-1][2])
                continue
            st = re.search(r'subtype="([^"]*)"', g); st = st.group(1) if st else ''
            loc = None
            if st == 'section':
                loc = '.'.join([x[1] for x in stack if x[0] in ('book', 'letter')] + [n])
                if cur: m.setdefault((stack_book(stack), cur), []).append(loc)
            elif st == 'book': cur = None
            stack.append((st, n, loc))
        CHAP[(src, title)] = {k: list(dict.fromkeys(v)) for k, v in m.items()}
    # chapters of the Latin Library dialogues: a paragraph "<b>IV.</b>" opens a chapter
    for k, title in LS.LL.items():
        p = os.path.join(LAT, 'll', k.replace('/', '_') + '.html')
        if not os.path.exists(p) or (src == 'CIC') != k.startswith('cicero/'): continue
        h = open(p, encoding='utf-8', errors='replace').read()
        h = re.sub(r'(?is)<(script|style|head)[^>]*>.*?</\1>', '', h)
        ch, n, m = None, 0, {}
        for para in re.split(r'(?i)<p[^>]*>', h)[1:]:
            t = html.unescape(re.sub(r'<[^>]+>', ' ', para)); t = re.sub(r'\s+', ' ', t).strip()
            hm = re.fullmatch(r'([IVXLC]+)\.?', t)
            if hm: ch = num(hm.group(1)); continue
            if len(t) < 40 or 'Latin Library' in t: continue
            n += 1
            sm = re.match(r'\[(\d+)\]', t)
            if ch: m.setdefault((None, str(ch)), []).append('§ %d' % n)
            if sm: m.setdefault(('sect', sm.group(1)), []).append('§ %d' % n)
        CHAP[(src, title)] = m
def in_text(T, seg, work, loci):
    """The units of the text for the sections of a chapter map: the section as named, else the one unit of the work that ends
    with it (the map of In Verrem has no actio: "4.96" is "2.4.96"); a section the text lacks is left out (De officiis 1.40)."""
    out = []
    for x in loci:
        l = '%s %s' % (work, x)
        if l not in T:
            e = [u for u in seg if u.endswith('.' + x) and u[len(work) + 1:].count('.') == x.count('.') + 1]
            l = e[0] if len(e) == 1 else None
        if l and l not in out: out.append(l)
    return out
def stack_book(stack):
    b = [x[1] for x in stack if x[0] == 'book']
    return b[-1] if b else None

SENBOOKS = {'ira': ('De ira %d', 3), 'nq': ('Naturales quaestiones %d', 7)}
SENONE = {'vb': 'De vita beata', 'prov': 'De providentia', 'const': 'De constantia sapientis', 'tranq': 'De tranquillitate animi', 'brev': 'De brevitate vitae', 'otio': 'De otio'}
def res_latin(c, tid):
    load(tid)
    src = {'cicero-latin': 'CIC', 'seneca-latin': 'SEN'}[tid]
    a, wk = c['workKey'].split('.', 1)
    title = LX.BYKEY[a]['works'][wk][0]
    els = main_els(c.get('loc', []))
    vals = [(e[0], num(e[1])) for e in els if num(e[1]) is not None and e[0] in ('', 'book', 'chap', 'sect', 'ep', 'verse')]
    if not vals: return None, None, 'no numbers in the place'
    if src == 'CIC' and re.search(r'(?<![A-Za-z])N[o°º]\.?\s*\d', c.get('raw', '')):   # Turnbull's "lib. 2. No 33": the old chapters, not the sections
        vals = [('chap', v) if k == 'sect' else (k, v) for k, v in vals]
    T = TEXT[tid]
    if src == 'SEN' and wk == 'ep':
        letter = next((v for k, v in vals if k in ('ep', '', 'book')), None)
        if any(k == 'book' for k, _ in vals) and len(vals) > 1: letter = vals[1][1]   # "lib. 11. ep. 87"
        sec = next((v for k, v in vals if k == 'sect'), None)
        loci = [l for l in ORDER[tid] if l.startswith('Epistulae morales ') and l.split(' ')[-1].split('.')[1:2] == [str(letter)]]
        if sec: loci = [l for l in loci if l.endswith('.%d' % sec)] or loci
        return (loci, 'letter' if not sec else 'unit', '') if loci else (None, None, 'no letter %s' % letter)
    if src == 'SEN' and wk in SENBOOKS:
        fmt, nb = SENBOOKS[wk]
        b = next((v for k, v in vals if k in ('book', '')), None)
        rest = vals[1:]
        if not b or b > nb: return None, None, 'no book'
        work = fmt % b; ch = next((v for k, v in rest if k in ('chap', '')), None)
        m = CHAP.get((src, work), {})
        loci = m.get((None, str(ch)), []) if ch else []
        return ([work + ' ' + l for l in loci], 'chapter', '') if loci else (None, None, 'no chapter %s in %s' % (ch, work))
    if src == 'SEN' and wk in SENONE:
        work = SENONE[wk]; ch = vals[0][1]; m = CHAP.get((src, work), {})
        loci = m.get((None, str(ch)), [])
        return ([work + ' ' + l for l in loci], 'chapter', '') if loci else (None, None, 'no chapter %s' % ch)
    if src == 'CIC' and wk == 'leg':
        b = vals[0][1]; work = 'De legibus %d' % b
        sec = next((v for k, v in vals[1:] if k == 'sect'), None)
        if sec:
            loci = CHAP.get((src, work), {}).get(('sect', str(sec)), [])
            return ([work + ' ' + l for l in loci], 'unit', '') if loci else (None, None, 'no § %s' % sec)
        return None, None, 'De legibus: the text marks sections, not chapters'
    if src == 'CIC' and wk == 'somn': work = 'De re publica'; vals = [('book', 6)] + vals
    elif src == 'SEN' and wk == 'cons':
        rw = fold(c.get('raw', '') + ' ' + c.get('title', ''))
        work = 'Ad Marciam de consolatione' if 'marc' in rw else 'Ad Helviam matrem de consolatione' if 'helu' in rw else 'Ad Polybium de consolatione' if 'polyb' in rw else None
        if not work: return None, None, 'which Consolatio is not said'
        m = CHAP.get((src, work), {}); loci = m.get((None, str(vals[0][1])), [])
        return ([work + ' ' + l for l in loci], 'chapter', '') if loci else (None, None, 'no chapter')
    elif src == 'SEN' and wk == 'trag' or (src == 'SEN' and any(k == 'verse' for k, _ in vals)):
        rw = fold(c.get('raw', '') + ' ' + c.get('title', ''))
        TR = [('hippol', 'Phaedra'), ('phaedr', 'Phaedra'), ('thyest', 'Thyestes'), ('troad', 'Troades'), ('medea', 'Medea'), ('oedip', 'Oedipus'), ('agam', 'Agamemnon'),
              ('oeta', 'Hercules Oetaeus'), ('furen', 'Hercules furens'), ('theba', 'Phoenissae'), ('phoen', 'Phoenissae'), ('octau', 'Octavia')]
        work = next((w for k, w in TR if k in rw), None)
        v = next((n for k, n in vals if k == 'verse'), vals[-1][1])
        if not work: return None, None, 'which tragedy is not said'
        for l in ORDER[tid]:
            if l.startswith(work + ' '):
                r = re.match(r'(\d+)\w*-(\d+)', l[len(work) + 1:])
                if r and int(r.group(1)) <= v <= int(r.group(2)): return [l], 'unit', ''
        return None, None, 'no verse %s in %s' % (v, work)
    else: work = WORKNAME.get(title, title)
    seg = [l for l in ORDER[tid] if l.startswith(work + ' ')]
    if not seg: return None, None, 'no %s in the text' % work
    multi = any('.' in l[len(work) + 1:] for l in seg)
    m = CHAP.get((src, work), {})
    if src == 'CIC' and wk in ('fam', 'att', 'qfr', 'ep'):
        if len(vals) < 2: return None, None, 'no book and letter'
        pre = '%s %d.%d.' % (work, vals[0][1], vals[1][1])
        loci = [l for l in seg if l.startswith(pre)]
        return (loci, 'letter', '') if loci else (None, None, 'no letter')
    if multi:
        b = vals[0][1]; rest = vals[1:]
        if not rest:
            return None, None, 'a book, no chapter'
        k, n = rest[0]
        if k == 'sect':
            l = '%s %d.%d' % (work, b, n)
            return ([l], 'unit', '') if l in T else (None, None, 'no § %d.%d' % (b, n))
        three = [l for l in seg if l.startswith('%s %d.%d.' % (work, b, n))]   # book.chapter.section (De beneficiis, De clementia)
        if three:
            sec = next((v for kk, v in rest[1:] if kk in ('sect', '')), None)
            one = '%s %d.%d.%d' % (work, b, n, sec) if sec else None
            return ([one], 'unit', '') if one in T else (three, 'chapter', '')
        loci = in_text(T, seg, work, m.get((str(b), str(n)), []))
        if loci: return (loci, 'chapter', '' if k == 'chap' else 'the number read as a chapter')
        if src == 'CIC' and not m: return None, None, 'the text of %s marks sections, not chapters: chapter %d.%d is not placed' % (work, b, n)
        l = '%s %d.%d' % (work, b, n)
        return ([l], 'unit', 'the number read as a section') if l in T else (None, None, 'no chapter %d.%d' % (b, n))
    k, n = vals[0]
    if k == 'sect':
        l = '%s %d' % (work, n)
        return ([l], 'unit', '') if l in T else (None, None, 'no § %d' % n)
    loci = in_text(T, seg, work, m.get((None, str(n)), []))
    if loci: return (loci, 'chapter', '' if k == 'chap' else 'the number read as a chapter')
    if src == 'CIC' and not m: return None, None, 'the text of %s marks sections, not chapters: chapter %d is not placed' % (work, n)
    l = '%s %d' % (work, n)
    return ([l], 'unit', 'the number read as a section') if l in T else (None, None, 'no chapter %d' % n)

# ---- the Corpus iuris civilis
TITLES = {}   # part -> {(book, title): rubric}
def load_justinian(tid):
    part = {'digest-latin': 'D', 'codex-latin': 'C', 'institutes-latin': 'Inst'}[tid]
    src = {'D': 'DIG', 'C': 'COD', 'Inst': 'INST'}[part]
    for s in json.load(open(os.path.join(LAT, 'justinian.json'))):
        if s['src'] == src: put(tid, s['locus'], s['text'])
    R = {}
    raw = os.path.join(LAT, 'raw', 'justinian')
    if part == 'D':
        for f in glob.glob(os.path.join(raw, 'digest*.shtml')):
            for m in re.finditer(r'<b>\s*Dig\.\s*(\d+)\.(\d+)\.0\.\s*([^<]+?)\s*</b>', open(f, encoding='utf-8', errors='replace').read(), re.I):
                R[(int(m.group(1)), int(m.group(2)))] = html.unescape(m.group(3)).strip(' .')
    elif part == 'C':
        for f in glob.glob(os.path.join(raw, 'codex*.shtml')):
            for m in re.finditer(r'CJ\.(\d+)\.(\d+)\.0\.\s*([^<\n]+)', open(f, encoding='utf-8', errors='replace').read()):
                R[(int(m.group(1)), int(m.group(2)))] = html.unescape(m.group(3)).strip(' .')
    else:
        for f in glob.glob(os.path.join(raw, 'institutes[1-4].shtml')):
            for m in re.finditer(r'>([IVX]+):([IVXL]+)</a>(?:&nbsp;|\s)*([^<]+)', open(f, encoding='utf-8', errors='replace').read(), re.I):
                R[(num(m.group(1)), num(m.group(2)))] = html.unescape(m.group(3)).strip(' .')
    TITLES[part] = R

ABBR = {'D': {'de i i': (1, 1), 'de u s': (50, 16), 'de r i': (50, 17), 'de reg i': (50, 17), 'de uerb sig': (50, 16), 'de u o': (45, 1),
             'de leg': (1, 3)},   # "l. 2. ff. de leg.": de legibus (not de legationibus)
         'C': {'de repud': (5, 17)}}   # "l. 2. C. de repud.": de repudiis (not de repudianda bonorum possessione)
STOPW = {'et', 'ac', 'atque', 'uel', 'seu', 'siue', 'aut', 'que'}
def rtoks(s):
    s = fold(s).replace('&', ' ')
    s = re.sub(r'acq', 'adq', s); s = re.sub(r'mpt', 'mt', s); s = s.replace('ff', 'f')
    s = s.replace('ae', 'e').replace('oe', 'e'); s = s.replace('t', 'c'); s = re.sub(r'\bh(?=[aeiou])', '', s)
    return [w for w in re.findall(r'[a-z]+', s) if w not in STOPW]
def match_rubric(cited, part):
    ct = rtoks(cited)
    if ' '.join(ct) in ABBR.get(part, {}): return ABBR[part][' '.join(ct)]
    while ct and ct[-1] == 'n' and len(ct) > 2: ct = ct[:-1]   # "unde vi. n.": the mark of a note
    if not ct: return None
    k = match_tokens(ct, part)
    if k is None: k = match_tokens(ct, part, any_order=True)
    n = len(ct)
    while k is None and n > 2:   # words of the text after the title ("de Paganis. & ita intelligendus")
        n -= 1; k = match_tokens(ct[:n], part)
    return k
def match_tokens(ct, part, any_order=False):
    best = []
    for key, rb in TITLES[part].items():
        rt = rtoks(rb)
        if any_order:
            used = set(); ok = True
            for w in ct:
                j = next((j for j, x in enumerate(rt) if j not in used and x.startswith(w)), None)
                if j is None: ok = False; break
                used.add(j)
            if ok: best.append((len(rt) - len(used) + 2, key))
            continue
        i = skip = 0; ok = True
        for w in ct:
            while i < len(rt) and not rt[i].startswith(w): i += 1; skip += 1
            if i >= len(rt): ok = False; break
            i += 1
        if ok: best.append((skip + (len(rt) - i) * 0.5, key))
    if not best: return None
    best.sort()   # where two titles fit as well, the first in the order of the books
    return best[0][1]

INST_NUM = 'the text of the Institutes numbers the paragraphs of a title its own way: § %s is not placed, the whole title is given'
def res_law(c, tid):
    load(tid)
    L = c.get('law') or {}
    part = {'digest-latin': 'D', 'codex-latin': 'C', 'institutes-latin': 'Inst'}[tid]
    T = TEXT[tid]
    if L.get('num'):
        ns = [num(x) for x in L['num']]
        if part == 'Inst':
            note = ''
            if ns[0] == 3 and ns[1] >= 8:   # the old editions give "de servili cognatione" a title of its own (III.7): their III.8 and after are one lower
                ns[1] -= 1; note = 'book III, title %d of the old editions is title %d of the text' % (ns[1] + 1, ns[1])
            pre = 'Inst. %d.%d.' % (ns[0], ns[1])
            tit = [l for l in ORDER[tid] if l.startswith(pre)]
            if not tit: return None, None, 'no title Inst. %d.%d in the text' % (ns[0], ns[1])
            if len(ns) > 2: return tit, 'title', (note + '; ' if note else '') + INST_NUM % ns[2]
            return tit[:1], 'title', note
        else:
            if len(ns) < 3: return None, None, 'a title, no lex'
            l = '%s. %d.%d.%d' % (part, ns[0], ns[1], ns[2])
        return ([l], 'unit', '') if l in T else (None, None, 'no %s in the text' % l)
    if not L.get('rubric'): return None, None, 'no title'
    key = match_rubric(L['rubric'], part)
    if not key: return None, None, 'title "%s" not found' % L['rubric']
    b, t = key
    pre = '%s. %d.%d.' % (part, b, t)
    leges = [l for l in ORDER[tid] if l.startswith(pre)]
    if part == 'Inst':
        par = (L.get('par') or '').strip(' .')
        if not leges: return None, None, 'no title %s in the text' % pre
        if not par or re.match(r'pr(?:inc)?$', par, re.I): return leges[:1], 'title' if not par else 'unit', 'title %s' % TITLES[part][key]
        if num(par) is not None: return leges, 'title', 'title %s; ' % TITLES[part][key] + INST_NUM % num(par)
        w = rtoks(par)   # a paragraph by its first words: "§. per traditionem", "§. Sed naturalia"
        hit = [x for x in leges if rtoks(T[x][:60])[:len(w)] == w] or [x for x in leges if re.search(r'(?<![a-z])' + r'\W+'.join(w), ' '.join(rtoks(T[x])))]
        if hit: return hit[:1], 'unit', 'title %s; the paragraph "%s" by its first words' % (TITLES[part][key], par)
        return leges, 'title', 'title %s; the paragraph "%s" is not found: the whole title' % (TITLES[part][key], par)
    lex = L.get('lex')
    if not lex: return None, None, 'a title, no lex'
    if re.match(r'(?:ult|fin)', lex, re.I): l = leges[-1] if leges else None
    elif num(lex) is not None: l = pre + str(num(lex))
    else:   # a lex by its first words: "l. Si quis"
        w = rtoks(lex)
        l = next((x for x in leges if rtoks(T[x][:80])[:len(w)] == w), None)
        if not l: l = next((x for x in leges if all(a.startswith(b) for a, b in zip(rtoks(T[x][:80]), w))), None)
    if l and l in T: return [l], 'unit', 'title %s' % TITLES[part][key]
    if not leges: return None, None, 'the text lacks %s%d (Digest 22-23 and Codex 4 are not in it)' % (part + '. ', b)
    return None, None, 'no lex %s in %s%d.%d' % (lex, part + '. ', b, t)

# ---- Aquinas
def load_aquinas(tid):
    for s in json.load(open(os.path.join(LAT, 'aquinas.json'))): put(tid, s['locus'], s['text'])
PART = [(r'(?:\b(?:2|II)\s*(?:a|æ|ae|ª)?\s*[.,]?\s*(?:2|II)\s*(?:ae|æ|e)?\b|II-II|secunda\s+secund(?:ae|æ))', 'II-II'),
        (r'(?:\b(?:1|I)\s*(?:a|æ|ae|ª)?\s*[.,]?\s*(?:2|II)\s*(?:ae|æ|e)?\b|I-II|prima\s+secund(?:ae|æ))', 'I-II'),
        (r'(?:tertia|3\.?)\s*p(?:art\w*|\.)|\bIII\.?\s*p\.', 'III'), (r'(?:prima|1\.?)\s*p(?:art\w*|\.)|\bp(?:art\w*|\.)\s*(?:1|I)\b', 'I')]
def res_aquinas(c, tid):
    load(tid)
    raw = c.get('raw', '')
    part = next((p for rx, p in PART if re.search(rx, raw, re.I)), None)
    qm = re.search(r'q(?:u(?:aest|æst)\w*)?\.?\s*(\d+|[IVXLC]+)\b', raw, re.I)
    q = num(qm.group(1)) if qm else None
    am = re.search(r'\ba(?:r(?:t(?:ic\w*)?)?)?\.?\s*(\d+|[IVX]+)\b', raw[qm.end():], re.I) if qm else None
    a = num(am.group(1)) if am else None
    note = ''
    if not part and q and 90 <= q <= 108: part, note = 'I-II', 'the part taken from the question (the treatise on law)'
    if not part or not q: return None, None, 'no part and question'
    if part in ('I', 'III'): return None, None, 'the text has only I-II and II-II'
    pre = 'ST %s q. %d' % (part, q) + (' a. %d ' % a if a else ' ')
    loci = [l for l in ORDER[tid] if (l + ' ').startswith(pre)]
    if not loci: return None, None, 'the text has not %s' % pre.strip()
    co = [l for l in loci if l.endswith(' co.')]
    adm = re.search(r'\bad\s*(\d+|[IVX]+\b|prim|secund|terti|quart|quint|sext)', raw[am.end():] if am else '', re.I) if a else None
    if adm:
        w = adm.group(1).lower(); k = {'pri': 1, 'sec': 2, 'ter': 3, 'qua': 4, 'qui': 5, 'sex': 6}.get(w[:3]) or num(adm.group(1))
        ad = '%sad %s' % (pre, k)
        if ad in TEXT[tid]: return [ad] + co, 'unit', (note + '; ' if note else '') + 'the reply to objection %s, and the body of the article' % k
    if not a: note = (note + '; ' if note else '') + 'a question, no article: the body of each article'
    return (loci if len(loci) <= 3 else (co or loci[:3])), 'unit' if a else 'question', note

# ---- Tacitus and Caesar (the Latin Library pages)
def load_ll_chapters(tid):
    files = {'tacitus-latin': [('Germania', 'tacitus_tac.ger.shtml'), ('Annales 1', 'tacitus_tac.ann1.shtml')], 'caesar-latin': [('De bello Gallico 6', 'caesar_gall6.shtml')]}[tid]
    for work, f in files:
        p = os.path.join(WORK, 'kames_tracts', 'latin', f)
        if not os.path.exists(p): continue
        h = re.sub(r'(?is)<(script|style|head)[^>]*>.*?</\1>', '', open(p, encoding='utf-8', errors='replace').read())
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))
        for m in re.finditer(r'\[\s*(\d+)\s*\]\s*(.*?)(?=\[\s*\d+\s*\]|$)', t):
            put(tid, '%s %s' % (work, m.group(1)), m.group(2)[:3000])
def res_ll(c, tid):
    load(tid)
    wk = c['workKey'].split('.', 1)[1]
    vals = [num(e[1]) for e in main_els(c.get('loc', [])) if num(e[1]) is not None and e[0] in ('', 'book', 'chap', 'sect')]
    if not vals: return None, None, 'no numbers'
    if wk == 'germ': l = 'Germania %d' % vals[0]
    elif wk == 'ann':
        if len(vals) < 2 or vals[0] != 1: return None, None, 'only Annals I is in the text'
        l = 'Annales 1 %d' % vals[1]
    else:
        if len(vals) < 2 or vals[0] != 6: return None, None, 'only De bello Gallico VI is in the text'
        l = 'De bello Gallico 6 %d' % vals[1]
    return ([l], 'chapter', '') if l in TEXT.get(tid, {}) else (None, None, 'no ' + l)

# ---- the page transcriptions with markers: Barbeyrac's translations, Wolff
TRANS = {'grotius-barbeyrac-1724': ['GRO24T1', 'GRO24T2'], 'pufendorf-barbeyrac-1734': ['PUF34T1', 'PUF34T2'], 'pufendorf-devoirs-barbeyrac-1756': ['DEV56T1', 'DEV56T2'],
         'wolff-institutiones-1750': ['INST'], 'wolff-philosophia-practica-1738': ['PPU1'], 'wolff-theologia-naturalis-1739': ['TN1'],
         'wolff-discursus-praeliminaris-1740': ['LOG40']}
NOTES = {}   # (tid, locus) -> [note texts of its pages]
def load_trans(tid):
    book = chap = None; sect = None; cur = None
    for sig in TRANS[tid]:
        p = os.path.join(ROOT, 'texts', tid, sig + '.json')
        d = json.load(open(p))
        recs = d if isinstance(d, list) else d.get('pages') or next(v for v in d.values() if isinstance(v, list))
        for r in recs:
            body = r.get('body') or ''
            on_page = []
            for piece in re.split(r'(<<[^>]{1,30}>>)', body):
                m = re.fullmatch(r'<<\s*(LIVRE|CHAP|§|CAPUT|SECTIO)\s*(\w+)\s*>>', piece)
                if m:
                    k, v = m.group(1), num(m.group(2))
                    if k == 'LIVRE': book, chap, sect = v, None, None
                    elif k in ('CHAP', 'CAPUT'): chap, sect = v, None
                    elif k == '§': sect = v
                    cur = ('Liv. %s ch. %s § %s' % (roman(book), roman(chap), sect)) if book and chap and sect else ('Liv. %s ch. %s' % (roman(book), roman(chap)) if book and chap else ('§ %s' % sect if sect else None))
                    if TRANS[tid][0].startswith(('INST', 'PPU', 'TN', 'LOG')): cur = '§ %s' % sect if sect else None
                    elif not book and sect: cur = 'Disc. prél. § %s' % sect
                    continue
                if cur and piece.strip():
                    put(tid, cur, re.sub(r'<[^>]+>', '', piece).replace('\n', ' '))
                    on_page.append(cur)
            if cur and not on_page: on_page.append(cur)
            for n in r.get('notes') or []:
                for loc in dict.fromkeys(on_page):
                    NOTES.setdefault((tid, loc), []).append('%s %s' % (n.get('mark', ''), re.sub(r'<[^>]+>', '', n.get('text', '')).replace('\n', ' ')))
def res_trans(c, tid):
    load(tid)
    els = main_els(c.get('loc', []))
    T = TEXT.get(tid, {})
    if TRANS[tid][0].startswith(('INST', 'PPU', 'TN', 'LOG')):
        pt = next((num(e[1]) for e in c.get('loc', []) if e[0] == 'part'), None)
        if TRANS[tid][0].startswith(('PPU', 'TN')) and pt and pt != 1: return None, None, 'part %d is not in the collection: the text is part 1' % pt
        s = next((num(e[1]) for e in els if e[0] == 'sect'), None)
        if s is None:
            b = [num(e[1]) for e in els if e[0] == '']
            s = b[0] if len(b) == 1 else None
        l = '§ %s' % s
        return ([l], 'unit', '') if s and l in T else (None, None, 'no § %s' % s)
    r = collections.defaultdict(list)
    for e in els: r[e[0] or 'bare'].append(num(e[1]))
    bare = list(r.get('bare', []))
    b = (r.get('book') or [None])[0]; ch = (r.get('chap') or [None])[0]; s = (r.get('sect') or [None])[0]
    if b is None and bare: b = bare.pop(0)
    if ch is None and bare: ch = bare.pop(0)
    if s is None and bare: s = bare.pop(0)
    if not (b and ch): return None, None, 'no book and chapter'
    l = 'Liv. %s ch. %s § %s' % (roman(b), roman(ch), s) if s else None
    if l and l in T: return [l], 'unit', ''
    if not s:
        loci = [x for x in ORDER[tid] if x.startswith('Liv. %s ch. %s § ' % (roman(b), roman(ch)))]
        return (loci, 'chapter', '') if loci else (None, None, 'no chapter')
    return None, None, 'no ' + l
def notes_of(tid, loc):
    load(tid)
    return NOTES.get((tid, loc), [])

# ---- Locke's Two Treatises (the edition of 1764) and Hobbes's Humane Nature (1684)
def load_locke(tid):
    """The Two Treatises are the edition locke-two-treatises-1764 (cg_targets.res_locke resolves the places); its units by id, for passage()."""
    p = os.path.join(ROOT, 'editions', tid, 'text.json')
    if not os.path.exists(p): return
    for u in json.load(open(p))['units']: put(tid, u['id'], u.get('text', ''))
def load_hobbes(tid):
    p = os.path.join(WORK, 'hutcheson_occasional', 'sources', 'HOB84.json')
    if not os.path.exists(p): return
    for r in json.load(open(p))['pages']:
        m = re.match(r'(\d+)\.\s', r['text'])
        if m: last = 'ch. %s, §%s' % (r['chap'], m.group(1))
        elif not r['chap']: continue
        else: last = locals().get('last') or 'ch. %s' % r['chap']
        put(tid, last, r['text'])
def res_hobbes(c, tid):
    load(tid)
    els = main_els(c.get('loc', []))
    ch = next((num(e[1]) for e in els if e[0] in ('chap', '')), None)
    s = next((num(e[1]) for e in els if e[0] == 'sect'), None)
    if s is None:
        bare = [num(e[1]) for e in els if e[0] == '']
        s = bare[1] if len(bare) > 1 else None
    if not ch: return None, None, 'no chapter'
    l = 'ch. %s, §%s' % (ch, s)
    if s and l in TEXT.get(tid, {}): return [l], 'unit', ''
    loci = [x for x in ORDER.get(tid, []) if x.startswith('ch. %s,' % ch)]
    return (loci, 'chapter', '') if loci and not s else (None, None, 'no ' + l)

LOADERS = {'cicero-latin': load_latin, 'seneca-latin': load_latin, 'digest-latin': load_justinian, 'codex-latin': load_justinian, 'institutes-latin': load_justinian,
           'aquinas-summa-latin': load_aquinas, 'tacitus-latin': load_ll_chapters, 'caesar-latin': load_ll_chapters,
           'locke-two-treatises-1764': load_locke, 'hobbes-humane-nature-1684': load_hobbes}
LOADERS.update({k: load_trans for k in TRANS})
RES = {'cicero-latin': res_latin, 'seneca-latin': res_latin, 'digest-latin': res_law, 'codex-latin': res_law, 'institutes-latin': res_law,
       'aquinas-summa-latin': res_aquinas, 'tacitus-latin': res_ll, 'caesar-latin': res_ll, 'hobbes-humane-nature-1684': res_hobbes}
RES.update({k: res_trans for k in TRANS})

def resolve(c, tid):
    f = RES.get(tid)
    if not f: return None, None, 'the text has no locus map (OCR by page or chunk)'
    return f(c, tid)
