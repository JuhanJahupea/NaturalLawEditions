# cg_targets.py: the places of the citation graph resolved to units of the collection's texts (called by cg_extract.py).
# resolve(c, ed) sets c['target'] = {id, kind (edition or text), status, units, scope, note}:
#   status "resolved": the place names units of the text (scope "unit", or "chapter" where the place stops at the chapter);
#   "unresolved": the work is in the collection, the place is not found in it (reason in note);
#   "missing": the work is not in the collection.
# Resolvers by text are in RESOLVERS; the units of each text are loaded once (UNITS).
import os, re, json, glob, collections
from paths import ROOT, WORK
import cg_lex as LX

ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
def num(v):
    if v is None: return None
    v = str(v).strip().rstrip('.')
    if re.match(r'^\d+', v): return int(re.match(r'^\d+', v).group(0))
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

TARGET = {}   # work key -> text id
for a in LX.AUTHORS:
    for k, w in a['works'].items():
        if w[2]: TARGET[a['key'] + '.' + k] = w[2]
TARGET.update({'corpus.D': 'digest-latin', 'corpus.C': 'codex-latin', 'corpus.Inst': 'institutes-latin'})
import subprocess
EDITIONS = {e['id'] for e in json.loads(subprocess.run(['git', 'show', 'HEAD:catalogue.json'], cwd=ROOT, capture_output=True, text=True, check=True).stdout)['editions']}
# Editions a builder of wave 1 is adding, not yet in the HEAD catalogue: their citations resolve against the working tree's text.json,
# and the target carries a note. The Two Treatises: once the text locke-two-treatises-1690 (ECCO-TCP), now this edition.
BUILDING = {'locke-two-treatises-1764': 'an edition being built (wave 1), not yet in the HEAD catalogue'}
EDITIONS |= {k for k in BUILDING if os.path.exists(os.path.join(ROOT, 'editions', k, 'text.json'))}
def kind_of(tid): return 'edition' if os.path.exists(os.path.join(ROOT, 'editions', tid, 'text.json')) and tid in EDITIONS else 'text'

UNITS = {}
def units(tid):
    if tid not in UNITS:
        p = os.path.join(ROOT, 'editions', tid, 'text.json')
        UNITS[tid] = {u['id']: u for u in json.load(open(p))['units']} if os.path.exists(p) else {}
    return UNITS[tid]

def roles(els):
    els = [e for e in els if 'and' not in e[3:]]
    """The numbers of a place by role: book, chap, sect, part, tome, page, note, quaest, art, verse, bare (in order)."""
    r = collections.defaultdict(list)
    for e in els:
        k, v = e[0], e[1]
        r[k or 'bare'].append(e)
    return r
def first(r, k): return num(r[k][0][1]) if r.get(k) else None

def bcs(els, maxbook=None, bare3=True):
    """Book, chapter, § from a place: "lib. 2. c. 3. § 4", "II, 3, 4", "l. II. c. 3", "Liv. II. Chap. III. §. 4"."""
    r = roles(els)
    b, c, s = first(r, 'book'), first(r, 'chap'), first(r, 'sect')
    bare = [num(e[1]) for e in r.get('bare', [])]
    if b is None and r.get('lex'): b = num(r['lex'][0][1])      # "l. 2." read as lex: the book
    if b is None and r.get('verse') and r['verse'][0][1] and not c: b = None
    if b is None and r.get('part') and c is not None and maxbook: b = first(r, 'part')
    if b is None and bare: b = bare.pop(0)
    if c is None and bare: c = bare.pop(0)
    if s is None and bare: s = bare.pop(0)
    if s is None and r.get('page') and c is not None: s = None
    return b, c, s

def chapter_units(U, prefix):
    return [k for k, u in U.items() if k.startswith(prefix + '.') and k.count('.') == prefix.count('.') + 1 and u.get('kind') != 'heading']

# A citing work that numbers Grotius's Prolegomena otherwise than the English of 1738 (the collection's 62 §§): (from §, shift, note).
# Heineccius: §§ XI and XII hold as cited, §§ XVI, XVIIII, XL and XXXXVIII stand one § later (the reuse rows of steps S and C, round 1).
PROL_SHIFT = {('heineccius-elementa-1738', 'grotius-de-jure-belli-1646'): (14, 1, 'Heineccius numbers the Prolegomena one lower than the collection from about § 14: his § %s is read as the next')}
def upper_free(c):
    """For an "ibid." or "d. l." that gives no book or chapter: the citation it continues (its prolegomena or preface)."""
    return c.get('base', '') if c.get('base') and not any(e[0] in ('book', 'chap', 'part', 'tome') for e in c.get('loc', [])) else ''
def res_bcs(tid, divs=None, prol=None, nbooks=None):
    """Book.chapter.§ editions (unit "II.3.4"). divs: book number -> division key (default the roman numeral)."""
    def f(c, U):
        els = c.get('loc', [])
        r = roles(els)
        if prol and (re.search(r'Proleg|Prol\.|Disc(?:ours|\.)?\s*pr[ée]l|Preliminary\s+Discourse|Discours\s+pr', c.get('raw', '') + ' ' + c.get('title', '') + ' ' + upper_free(c), re.I)):
            s = first(r, 'sect') or (num(r['bare'][0][1]) if r.get('bare') else None)
            sh = PROL_SHIFT.get((c.get('_citing'), tid))
            if s and sh and s >= sh[0]:
                if '%s.%d' % (prol, s + sh[1]) in U: return ['%s.%d' % (prol, s + sh[1])], 'unit', sh[2]
            if s and '%s.%d' % (prol, s) in U: return ['%s.%d' % (prol, s)], 'unit', ''
            return None, None, 'no § in the prolegomena'
        b, ch, s = bcs(els)
        if b is not None and ch is None and any(e[0] == 'chap' and re.match(r'ult', e[1], re.I) for e in els):   # "Cap. ult.": the last chapter
            d0 = (divs or {}).get(b, roman(b)); cs = [int(k.split('.')[1]) for k in U if k.startswith(d0 + '.') and k.count('.') == 2 and k.split('.')[1].isdigit()]
            ch = max(cs) if cs else None
        if b is not None and ch is not None and s is None and any(e[0] == 'sect' and re.match(r'ult', e[1], re.I) for e in els):   # "§ ult."
            d0 = (divs or {}).get(b, roman(b)); ss = [int(k.split('.')[2]) for k in U if k.startswith('%s.%d.' % (d0, ch)) and k.split('.')[2].isdigit() and k.count('.') == 2]
            s = max(ss) if ss else None
        if b is None or ch is None: return None, None, 'no book and chapter'
        if nbooks and b > nbooks: return None, None, 'book %d: the work has %d' % (b, nbooks)
        d = (divs or {}).get(b, roman(b))
        if s is not None:
            ids = ['%s.%d.%d' % (d, ch, s)]
            for e in r.get('sect', [])[1:] + [x for x in r.get('sect', [])[:1] if len(x) > 2 and x[2]]:
                n2 = num(e[2] or e[1])
                if n2 and n2 != s and 0 < n2 - s < 6: ids += ['%s.%d.%d' % (d, ch, k) for k in range(s + 1, n2 + 1)]
            if any(len(e) > 3 for e in r.get('sect', [])): ids.append('%s.%d.%d' % (d, ch, s + 1))
            ids = [x for x in dict.fromkeys(ids) if x in U]
            if ids: return ids, 'unit', ''
            return None, None, 'no § %s.%d.%d in the edition' % (d, ch, s)
        ids = chapter_units(U, '%s.%d' % (d, ch))
        if ids: return ids, 'chapter', ''
        return None, None, 'no chapter %s.%d in the edition' % (d, ch)
    return f

def res_cs(tid, prefix=''):
    """Chapter.§ editions (Cumberland "V.51", Bellarmine "XIII.6", Mare liberum "V.7", De statu imperii "V.3")."""
    def f(c, U):
        r = roles(c.get('loc', []))
        if re.search(r'proleg|pr[ée]f|praef', c.get('raw', '') + ' ' + upper_free(c), re.I):
            s = first(r, 'sect') or first(r, 'chap') or (num(r['bare'][0][1]) if r.get('bare') else None)
            for k in ('Prol.%s' % s, 'Praef.%s' % s, 'Pref.%s' % s):
                if k in U: return [k], 'unit', ''
            return None, None, 'no § %s in the prolegomena' % s
        ch = first(r, 'chap'); s = first(r, 'sect')
        bare = [num(e[1]) for e in r.get('bare', [])]
        if ch is None and bare: ch = bare.pop(0)
        if s is None and bare: s = bare.pop(0)
        if ch is None: return None, None, 'no chapter'
        if s is not None:
            k = '%s%s.%d' % (prefix, roman(ch), s)
            return ([k], 'unit', '') if k in U else (None, None, 'no %s in the edition' % k)
        ids = chapter_units(U, prefix + roman(ch))
        return (ids, 'chapter', '') if ids else (None, None, 'no chapter %s' % roman(ch))
    return f

def res_sect(prefixes):
    """§-numbered texts (Wolff's Jus gentium "JG.534", Pufendorf's Jus feciale "S.34")."""
    def f(c, U):
        r = roles(c.get('loc', []))
        s = first(r, 'sect')
        if s is None and r.get('bare') and len(r['bare']) == 1: s = num(r['bare'][0][1])
        if s is None: return None, None, 'no §'
        for p in prefixes:
            k = '%s.%d' % (p, s)
            if k in U: return [k], 'unit', ''
        return None, None, 'no § %d' % s
    return f

def res_vattel(c, U):
    r = roles(c.get('loc', []))
    b = first(r, 'book') or (num(r['bare'][0][1]) if r.get('bare') else None); s = first(r, 'sect')
    if re.search(r'Pr[ée]lim', c.get('raw', '')): b = 0
    if s is None: return None, None, 'no §'
    k = ('Prelim.%d' % s) if b == 0 else '%s.%d' % (roman(b or 1), s)
    return ([k], 'unit', '') if k in U else (None, None, 'no ' + k)

def res_treatise(c, U):
    """Hutcheson's Inquiry and Passions: Treatise, Section, Article ("Treat. II. Sect. 5. Art. 7"; "Inquiry, Sect. II")."""
    r = roles(c.get('loc', []))
    bare = [num(e[1]) for e in r.get('bare', [])]
    tr = first(r, 'treat') or first(r, 'book') or first(r, 'tome') or (bare.pop(0) if bare and r.get('sect') and len(r['sect']) else None)
    ms = re.search(r'Treat(?:ise)?\.?\s*(I{1,3}|IV|[1-4])\b', c.get('raw', '') + ' ' + c.get('title', ''))
    if ms: tr = num(ms.group(1))
    secs = r.get('sect', [])
    if r.get('chap'): secs = [r['chap'][0]] + secs   # "b. i. c. 7. §. 4": treatise I, section 7, article 4
    se = num(secs[0][1]) if secs else (bare.pop(0) if bare else None)
    art = num(secs[1][1]) if len(secs) > 1 else (bare.pop(0) if bare else None)
    if tr is None: tr = 2 if c['target']['id'] == 'hutcheson-inquiry-1726' and se else None
    if tr is None or se is None: return None, None, 'no treatise and section'
    if art:
        k = '%s.%d.%d' % (roman(tr), se, art)
        return ([k], 'unit', '') if k in U else (None, None, 'no ' + k)
    ids = chapter_units(U, '%s.%d' % (roman(tr), se))
    return (ids, 'chapter', '') if ids else (None, None, 'no section %s.%d' % (roman(tr), se))

def res_aurelius(c, U):
    r = roles(c.get('loc', []))
    b = first(r, 'book'); bare = [num(e[1]) for e in r.get('bare', [])]
    if b is None and bare: b = bare.pop(0)
    s = first(r, 'sect') or first(r, 'chap') or (bare.pop(0) if bare else None)
    if b is None: return None, None, 'no book'
    if s is not None:
        k = '%s.%d' % (roman(b), s)
        return ([k], 'unit', '') if k in U else (None, None, 'no ' + k)
    return None, None, 'a book, no chapter'

def res_pages(c, U, tid):
    """An edition cited by printed page (Kames's Elements of Criticism "vol. I. page 446"): the units on that page."""
    r = roles(c.get('loc', []))
    pg = first(r, 'page')
    if pg is None: return None, None, 'no page'
    vol = first(r, 'tome')
    hits = []
    for k, u in U.items():
        for p in u.get('pages', []):
            pv = p.get('vol') or ''
            vn = (ord(pv[-1]) - 64) if re.search(r'\d[A-H]$', pv) else (num(re.sub(r'^\D*', '', pv)) if re.search(r'\d$', pv) else 1)
            if str(p.get('printed', '')) == str(pg) and (vol is None or not pv or vn == vol):
                hits.append(k); break
    mt = re.search(r'\btract\.?\s*(\d+|[IVX]+)', c.get('raw', ''), re.I)
    if mt and tid == 'kames-law-tracts-1792':   # "tract 4. p. 244": the page must fall in that tract
        k = num(mt.group(1)); inn = [h for h in hits if h.startswith('T%d.' % k)]
        if hits and not inn: return None, None, 'page %s is not in tract %d in the collection\'s printing (1792): the citing work used another' % (pg, k)
        hits = inn
    if hits: return hits[:4], 'page', 'cited by page; the cited printing may differ from the collection\'s'
    return None, None, 'no page %s' % pg

def res_locke(c, U):
    """Two Treatises (1764): units '<treatise>.<section>' (I.1 to I.169, II.1 to II.243), chapter in 'chap' (roman). Treatise from a
    book, part or tome number, 'first'/'post.', else the Second taken."""
    raw = c.get('raw', '')
    r = roles(c.get('loc', []))
    b = next((num(r[k][0][1]) for k in ('book', 'part', 'tome') if r.get(k)), None)
    note = ''
    if b is None:
        if re.search(r'\bfirst\b|\bprior|\bI\b\.?\s*Treat|Treat\w*\.?\s*I\b(?!I)', raw, re.I): b = 1
        elif re.search(r'post(?:erior)?\b|second|\bII\b\.?\s*Treat|Treat\w*\.?\s*II\b', raw, re.I): b = 2
        else: b, note = 2, 'the Second Treatise taken'
    T = 'I' if b == 1 else 'II'
    if r.get('sect') or r.get('bare'):
        e = (r.get('sect') or r.get('bare'))[-1 if not r.get('sect') else 0]
        s0 = num(e[1]); s1 = num(e[2]) if e[2] else s0
        ids = ['%s.%d' % (T, k) for k in range(s0, (s1 or s0) + 1) if '%s.%d' % (T, k) in U][:6] if s0 else []
        if ids: return ids, 'unit', note
        return None, None, 'no %s.%s' % (T, e[1])
    if r.get('chap'):
        ch = roman(num(r['chap'][0][1]))
        ids = [k for k, u in U.items() if u.get('div') == T and u.get('chap') == ch]
        return (ids, 'chapter', note) if ids else (None, None, 'no chapter %s of treatise %s' % (ch, T))
    return None, None, 'no section or chapter'

RESOLVERS = {
    'locke-two-treatises-1764': res_locke,
    'grotius-de-jure-belli-1646': res_bcs('grotius-de-jure-belli-1646', prol='Prol', nbooks=3),
    'pufendorf-de-jure-naturae-1688': res_bcs('pufendorf-de-jure-naturae-1688', nbooks=8),
    'pufendorf-de-officio-1673': res_bcs('pufendorf-de-officio-1673', nbooks=2),
    'suarez-de-legibus-1612': res_bcs('suarez-de-legibus-1612', nbooks=10),
    'suarez-defensio-fidei-1613': res_bcs('suarez-defensio-fidei-1613', nbooks=6),
    'hutcheson-institutio-1745': res_bcs('hutcheson-institutio-1745', nbooks=3),
    'hutcheson-system-1755': res_bcs('hutcheson-system-1755', nbooks=3),
    'thomasius-institutiones-1688': res_bcs('thomasius-institutiones-1688', nbooks=3),
    'burlamaqui-1747': res_bcs('burlamaqui-1747', divs={1: 'P1', 2: 'P2'}, nbooks=2),
    'burlamaqui-droit-politique-1751': res_bcs('burlamaqui-droit-politique-1751', divs={1: 'P1', 2: 'P2', 3: 'P3', 4: 'P4'}, nbooks=4),
    'pufendorf-einleitung-1682': res_bcs('pufendorf-einleitung-1682', divs={k: 'C' for k in range(1, 40)}),
    'cumberland-de-legibus-1672': res_cs('cumberland-de-legibus-1672'),
    'bellarmine-de-laicis-1620': res_cs('bellarmine-de-laicis-1620'),
    'bellarmine-de-potestate-1610': res_cs('bellarmine-de-potestate-1610'),
    'grotius-mare-liberum-1609': res_cs('grotius-mare-liberum-1609'),
    'pufendorf-de-statu-imperii-1667': res_cs('pufendorf-de-statu-imperii-1667'),
    'grotius-de-veritate-1724': res_cs('grotius-de-veritate-1724'),
    'wolff-jus-gentium-1749': res_sect(['JG', 'Prol']),
    'pufendorf-jus-feciale-1695': res_sect(['S']),
    'pufendorf-de-habitu-1687': res_sect(['S']),
    'vattel-1773': res_vattel,
    'vattel-essai-1747': res_sect(['E']),
    'hutcheson-inquiry-1726': res_treatise,
    'hutcheson-passions-1728': res_treatise,
    'aurelius-meditations-1742': res_aurelius,
}
PAGED = {'kames-criticism-1785', 'kames-sketches-1788', 'kames-equity-1778', 'kames-law-tracts-1792', 'kames-essays-1779', 'millar-ranks-1806',
         'millar-historical-view-1803', 'delolme-constitution-1784', 'turnbull-principles-1740', 'mackintosh-vindiciae-1791', 'fordyce-elements-1754',
         'culverwell-light-of-nature-1652', 'bayle-commentaire-1686', 'turnbull-ancient-painting-1740', 'turnbull-observations-1742', 'carmichael-supplementa-1724',
         'heineccius-elementa-1738', 'pufendorf-elementorum-1672', 'suarez-de-triplici-virtute-1621'}

import cg_sources as SRC   # the source texts outside editions/ (Cicero, Seneca, the Corpus iuris, Aquinas, Barbeyrac's translations, Wolff)

ONE_TEXT = {}   # an author whose works in the collection are all in one source text (Cicero, Seneca): a citation naming no work is in the collection
for a in LX.AUTHORS:
    ts = {w[2] for w in a['works'].values() if w[2]}
    if len(ts) == 1 and len(a['works']) >= 5 and all(w[2] for w in a['works'].values()): ONE_TEXT[a['key']] = ts.pop()
def resolve(c, ed):
    wk = c.get('workKey') or ''
    tid = TARGET.get(wk)
    if not tid and not wk and c.get('authorKey') in ONE_TEXT:
        c['target'] = {'id': ONE_TEXT[c['authorKey']], 'kind': 'text', 'status': 'unresolved', 'note': 'no work named'}; return
    if not tid:
        c['target'] = {'status': 'missing'}; return
    if tid == ed: c['target'] = {'status': 'own'}; return
    T = {'id': tid, 'kind': 'edition' if tid in EDITIONS else 'text', 'status': 'unresolved'}
    c['target'] = T
    try:
        if T['kind'] == 'edition':
            U = units(tid)
            f = RESOLVERS.get(tid)
            c['_citing'] = ed
            ids, scope, note = f(c, U) if f else (None, None, '')
            c.pop('_citing', None)
            if note and '%s' in note: note = note % (first(roles(c.get('loc', [])), 'sect') or '')
            if not ids and tid in PAGED or (not f): ids, scope, note = res_pages(c, U, tid)
        else:
            ids, scope, note = SRC.resolve(c, tid)
    except Exception as ex:
        ids, scope, note = None, None, 'error: %s' % ex
    if ids:
        T.update(status='resolved', units=ids, scope=scope)
        if note: T['note'] = note
    else:
        T['note'] = note or 'no resolver for the place'
    if tid in BUILDING: T['note'] = (T.get('note', '') + '; ' if T.get('note') else '') + BUILDING[tid]

# ---- a citation of an annotator's note (cg_extract.annotation): where the note stands in the collection, if it does
BARB = {'grotius-de-jure-belli-1646': 'grotius-barbeyrac-1724', 'pufendorf-de-jure-naturae-1688': 'pufendorf-barbeyrac-1734',
        'pufendorf-de-officio-1673': 'pufendorf-devoirs-barbeyrac-1756', 'cumberland-de-legibus-1672': 'cumberland-barbeyrac-1744'}
def trans_locus(u):
    """A unit of Grotius, Pufendorf or De officio ("II.3.23", "Prol.11") as a locus of Barbeyrac's translation ("Liv. II ch. III § 23")."""
    p = u.split('.')
    if p[0] == 'Prol' and len(p) == 2: return 'Disc. prél. § %s' % p[1]
    if len(p) == 3 and re.match(r'[IVX]+$', p[0]) and p[1].isdigit(): return 'Liv. %s ch. %s § %s' % (p[0], roman(int(p[1])), p[2])
    return None
def annot_target(c):
    A = c.get('annotation'); T = c.get('target') or {}
    if not A: return
    A['in'] = None
    if T.get('status') != 'resolved' and 'Carmichael' not in ' '.join(A['by']): return
    tid = T['id']; by = ' '.join(A['by'])
    if A.get('sect') and T.get('scope') == 'chapter':   # the § the words before name
        k = '.'.join(T['units'][0].split('.')[:2]) + '.' + A['sect']
        if k in units(tid): T.update(units=[k], scope='unit')
    if 'Carmichael' in by and tid.startswith('pufendorf'):   # Carmichael annotated De officio
        f = RESOLVERS['pufendorf-de-officio-1673']
        ids, scope, note = f(c, units('pufendorf-de-officio-1673'))
        c['target'] = T = {'id': 'pufendorf-de-officio-1673', 'kind': 'edition', 'status': 'resolved' if ids else 'unresolved', 'note': 'Carmichael annotated De officio' + ('; ' + note if note else '')}
        if ids: T.update(units=ids, scope=scope)
        A.update({'in': 'carmichael-supplementa-1724', 'locus': ids[0] if ids and ids[0] in units('carmichael-supplementa-1724') else None})
        return
    if 'Barbeyrac' in by and tid in BARB:
        tx = BARB[tid]; loc = trans_locus(T['units'][0])
        A.update({'in': tx, 'locus': loc})
        if tx in SRC.TRANS and loc:
            ns = SRC.notes_of(tx, loc)
            A['notes'] = len(ns)
            if not ns: A['in'] = None; A['why'] = 'no notes found at %s in %s' % (loc, tx)
        else: A['in'] = None; A['why'] = '%s has no locus map' % tx
    elif 'Carmichael' in by and tid == 'pufendorf-de-officio-1673':
        A.update({'in': 'carmichael-supplementa-1724', 'locus': T['units'][0]})
    else:
        A['why'] = "the commentator's work is not in the collection" if A.get('how', '').startswith(('the commentary', 'a number')) else "the annotator's work is not in the collection"
