# tyr_errata.py prep|apply <work dir>: the errata and addenda of tyrrell-patriarcha-1681 (James Tyrrell, Patriarcha non monarcha,
# London 1681), placed in the text. The text keeps the print; the errata are a layer (the collection's rule of 2026-12-29: errata
# become a corrections layer).
#  prep   cuts the ERRATA (units Err.1-2) at each page they name (p. N, Page N, or a bare three-figure N before l., r. or d.); for
#         each page writes the erratum words, the text of that page (the TCP text with its readings, <work>/plain.json), and the
#         OCR lines of the scan around the line it names, numbered from the first line under the headline. The print numbers pp.
#         97-136 twice: an erratum before "[Chap. IV.]" names the first run, after it the second. The preface has six pages: an
#         erratum on p. 1-6 before the first page of chapter I is looked for in both. Batches <work>/errata/in/eNN.txt; prompt
#         tools/transcription/ERRATA_PROMPT_TYR.md; readers write <work>/errata/out/eNN.json.
#  apply  checks each placed erratum (its old words must stand once in the page's text), finds its unit, and writes
#         editions/tyrrell-patriarcha-1681/provenance/errata.json: [{key, page, line, erratum, unit, old, new, kind, sure, note}].
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

CMD, W = sys.argv[1], sys.argv[2]
ED = 'tyrrell-patriarcha-1681'
P = json.load(open(os.path.join(W, 'plain.json'), encoding='utf-8'))
U = P['units']
D = os.path.join(W, 'errata')
PAGES = P['pages']    # [k, printed, leaf]


# ---------- the text of each page (k = TCP page index) ----------
def page_texts():
    out = collections.defaultdict(list)   # k -> [(unit, start, end)]
    for u in U:
        starts = [(0, u['first'])] + [(o, s - 1) for o, s in u['pb']]
        for i, (o, lf) in enumerate(starts):
            e = starts[i + 1][0] if i + 1 < len(starts) else len(u['text'])
            k = next(p[0] for p in PAGES if p[2] == lf)
            out[k].append((u['id'], o, e))
    return out


PT = page_texts()
UT = {u['id']: u for u in U}


def text_of(k): return ' '.join(UT[uid]['text'][a:b] for uid, a, b in PT.get(k, []))


def note_of(k):
    ns = []
    for uid, a, b in PT.get(k, []):
        u = UT[uid]
        for i, at in enumerate(u['noteAt']):
            if a <= at <= b: ns.append(u['notes'][i])
    return ns


def ocr_lines():
    s = open(os.path.join(W, 'ia', 'T81_djvu.xml'), encoding='utf-8', errors='replace').read()
    leaves = []
    for o in re.findall(r'<OBJECT.*?</OBJECT>', s, re.S):
        lines = []
        for l in re.findall(r'<LINE>(.*?)</LINE>', o, re.S):
            ws = re.findall(r'<WORD coords="([^"]+)"[^>]*>([^<]*)</WORD>', l)
            if not ws: continue
            cs = [tuple(int(c) for c in co.split(',')) for co, w in ws]
            lines.append({'x0': min(c[0] for c in cs), 'x1': max(c[2] for c in cs), 'y': min(c[3] for c in cs), 'text': ' '.join(w for co, w in ws)})
        leaves.append(lines)
    return leaves


def main_lines(lines):
    """The lines of the text column, in order from the top, the headline left out; side-notes (short lines outside the column) go."""
    if not lines: return []
    wide = sorted(l['x1'] - l['x0'] for l in lines)
    med = wide[len(wide) * 3 // 4] if wide else 0
    col = [l for l in lines if l['x1'] - l['x0'] >= 0.45 * med]
    col.sort(key=lambda l: l['y'])
    if col and (re.search(r'\d', col[0]['text']) and len(col[0]['text']) < 40): col = col[1:]
    return col


def printed_to_k():
    first, second = {}, {}
    seen97 = 0
    for k, pr, lf in PAGES:
        if pr == '97': seen97 += 1
        (second if seen97 >= 2 else first).setdefault(pr, k)
    return first, second


if CMD == 'prep':
    os.makedirs(os.path.join(D, 'in'), exist_ok=True); os.makedirs(os.path.join(D, 'out'), exist_ok=True)
    err = UT['Err.1']['text'] + ' ' + UT['Err.2']['text']
    cut = re.compile(r'(?:PReface Page|\bp\.|\bP\.)\s*([0-9\u25ca]{1,3})\.?|(?<=\s)(\d{3})\.(?=\s+(?:l\.|r\.|d\.))')
    ms = list(cut.finditer(err)); groups = []
    chap4 = err.find('[Chap.')
    for i, m in enumerate(ms):
        e = ms[i + 1].start() if i + 1 < len(ms) else len(err)
        groups.append({'page': m.group(1) or m.group(2), 'text': err[m.start():e].strip(), 'run': 2 if 0 <= chap4 < m.start() else 1, 'at': m.start()})
    if ms and ms[0].start() > 0: groups[0]['text'] = err[:ms[0].start()] + groups[0]['text']
    first, second = printed_to_k(); L = ocr_lines()
    body1 = next(k for k, pr, lf in PAGES if pr == '1')
    items = []
    for gi, g in enumerate(groups):
        pages = []
        pg = g['page']
        if re.fullmatch(r'\d+', pg):
            n = int(pg)
            if g['run'] == 1 and n <= 6 and gi < 4: pages.append(('[Pref. %d]' % n, next((k for k, pr, lf in PAGES if pr == '[Pref. %d]' % n), None)))
            k = (second if g['run'] == 2 else first).get(pg)
            if k is None and g['run'] == 2: k = first.get(pg)
            pages.append((pg, k))
            if pg in ('158', '159'):   # the print numbers 159 before 158
                pages.append(('159' if pg == '158' else '158', first.get('159' if pg == '158' else '158')))
        g['pages'] = [(pr, k) for pr, k in pages if k is not None]
        g['key'] = 'e%03d' % gi
        items.append(g)
    batches = [items[i:i + 24] for i in range(0, len(items), 24)]
    for bi, b in enumerate(batches):
        out = ['BATCH e%02d: %d errata groups.' % (bi, len(b)), '']
        for g in b:
            out.append('=============== GROUP %s ===============' % g['key'])
            out.append('ERRATUM (as printed, cut at its page number): ' + g['text'])
            lines_named = [x for x in re.findall(r'\bl\.\s*(\d+|ult|penult|ead)', g['text'])]
            for pr, k in g['pages']:
                lf = PAGES[k][2]
                out.append('--- PAGE %s of the print (scan leaf %d) ---' % (pr, lf))
                out.append('TEXT: ' + text_of(k).replace('\n', ' / '))
                for i, n in enumerate(note_of(k)): out.append('SIDE-NOTE %d: %s' % (i + 1, n))
                ml = main_lines(L[lf]) if lf < len(L) else []
                want = set()
                for x in lines_named:
                    if x.isdigit(): want |= set(range(int(x) - 3, int(x) + 4))
                    elif x in ('ult', 'penult'): want |= set(range(len(ml) - 4, len(ml) + 1))
                if ml and want:
                    out.append('OCR LINES (numbered from the first line under the headline; the OCR is poor and may miss or split lines):')
                    for i, l in enumerate(ml, 1):
                        if i in want: out.append('  %d: %s' % (i, l['text']))
            out.append('')
        open(os.path.join(D, 'in', 'e%02d.txt' % bi), 'w', encoding='utf-8').write('\n'.join(out))
    json.dump(items, open(os.path.join(D, 'groups.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('groups', len(items), 'batches', len(batches), 'pages missing', [g['key'] + ':' + g['page'] for g in items if not g['pages']])
    sys.exit()

# Errata placed or left by the editor on the OCR and the page images (2026-12-30), where the reader found the words 0 times or not
# at all. k: the TCP page index; old: the words of the text (as this edition reads them); new: as the erratum corrects them.
MANUAL = {
    'e000.2': {'k': 4, 'old': 'but hy creating', 'new': 'but by creating', 'note': 'The print reads "hy" (Pref. p. 2, l. 19 of the scan); the TCP keyers set "by" (tools/transcription/tyr_read.py, EDITOR).'},
    'e012.1': {'k': 65, 'old': 'and puzzle the Estates', 'new': 'and distract the Estates', 'note': 'The errata print "p. 37. 57."; the word stands on p. 57, l. 28.'},
    'e026.1': {'k': 103, 'old': 'for an Obligation cannot be drawn', 'new': 'but an Obligation cannot be drawn'},
    'e047.3': {'k': 158, 'old': 'against Theft, not', 'new': 'against the Thief, not', 'note': 'The errata quote "the thest"; the text has "Theft" without "the".'},
    'e056.1': {'k': 178, 'old': 'alter, that it could', 'new': 'alter, that is could', 'note': 'The errata print "p. 133"; the words stand on p. 130 (second run), l. 2, between the errata for pp. 129 and 131.'},
    'e062.1': {'k': 188, 'old': 'King by which was', 'new': 'King which was', 'note': 'The page number, partly illegible in the TCP text, reads "p. 140" on the scan; the words stand on l. 20.'},
    'e088.1': {'k': 233, 'old': 'means hvae proved', 'new': 'means have proved', 'note': 'The errata print "p. 223" (Err. p. 4); the words stand on p. 233, l. 4; the errata quote "means had" for the print\'s "means hvae".'},
    'e088.2': {'k': 233, 'old': 'drie Arguments', 'new': 'drie Argument', 'note': 'The errata print "p. 223"; the word stands on p. 233, l. 12.'},
    'e090.1': {'k': 234, 'old': 'the Son does exercise', 'new': 'the Son may exercise', 'note': 'An erratum for p. 234 (penult.), after "p. 234. Anno 125. r. Anno 1252."'},
    'e094.1': {'k': 242, 'old': 'and of all these he', 'new': 'and in all these he', 'note': 'The page number, partly illegible in the TCP text, reads "p. 242" on the scan.'},
    'e094.2': {'k': 242, 'old': 'rightly perswades himself', 'new': 'rightly commands himself', 'note': 'p. 242, l. 12-13.'},
    'e095.2': {'k': 243, 'old': 'degrees bf Liberty', 'new': 'degrees of Liberty', 'note': 'The print reads "bf" (p. 243, penult.); the errata quote it as "if"; the TCP keyers set "of" (tools/transcription/tyr_read.py, EDITOR).'},
}
# not placed: why
LEFT = {
    'e001.1': 'The erratum names no words to correct ("p. 5. r. despise observe"). Pref. p. 5 reads "dispise"; p. 5 of chapter I reads "observe".',
    'e055.1': 'The errata read "p. 129. l. 3. d. &" (checked on the scan of the errata page). P. 129 of the second run (leaf n178), l. 3, has no "&" in this copy; its l. 33 holds the next erratum ("Mediperssans").',
    'e055.2': 'The errata read "l. 4. d &". P. 129 of the second run, l. 4, reads "and makes", without "&", in this copy.',
    'e069.2': 'No "he" to delete on p. 149, l. 25, or near it (checked on the scan).',
    'e073.1': 'P. 210, l. 6 already reads "nor" in this copy.',
    'e094.3': 'P. 242, l. 13 already reads "need of Prudence" in this copy.',
}
# The addenda (Add.1), placed at the place each names; items of the same layer.
ADDENDA = [
    {'key': 'a1', 'k': 58, 'unit': 'C1.57:n0', 'old': 'Vid. Mezeray Abregé Chron. An. 1317. Phil. le Long.', 'page': '50',
     'erratum': 'The quotation in the Margin, p. 50. vid. Mezeray Abrege Chronologique belongs to p. 59. l. 22.',
     'new': 'belongs to p. 59, l. 22 ("between Philip the Long King of France, and David King of Scots")'},
    {'key': 'a2', 'k': 125, 'old': 'his life if occasion be', 'page': '117', 'line': '5',
     'erratum': 'To p. 117. l. 5. That even in the Christian Religion, Men are Masters of their own lives: when Gods Glory or the avoiding of imminent sin requires it, see the examples of the primitive Martyrs Eusebius Eecl. Hist. Lib. 8. Cap. 9. 12.',
     'new': 'his life if occasion be [That even in the Christian Religion, Men are Masters of their own lives ... Eusebius Eecl. Hist. Lib. 8. Cap. 9. 12.]'},
    {'key': 'a3', 'k': 171, 'old': 'have not power to sell or give it away', 'page': '123 (second run)', 'line': '24',
     'erratum': 'To Chap. 4. p. 123. l. 24. And that the French look upon their Kings to have but an usufructuary right in the Crown of France, appears from the Declaration of the Assembly des Notables ... Mezeray Abrege Chron. Francis I. Anno 1527.',
     'new': 'have not power to sell or give it away [And that the French look upon their Kings to have but an usufructuary right in the Crown of France ... Mezeray Abrege Chron. Francis I. Anno 1527.]'},
    {'key': 'a4', 'k': 199, 'old': 'limited by Law,', 'page': '151', 'line': '29',
     'erratum': 'P. 151. l. 29. after Law, add the same Author (the Book is quoted there, but the Quotation omited) Que quidem fuerint approbata concensu utentius & Sacramento Regam confirmata non possunt mutari neo destruitine communi consen u corum omnium quorum consilio & consensu fuerint promulgata.',
     'new': 'limited by Law, [the same Author: Que quidem fuerint approbata concensu utentius & Sacramento Regam confirmata non possunt mutari ...]',
     'note': '"Law," found on p. 151 by its words, not by the line.'},
]


def flex(old): return r'\s*'.join(re.escape(t) for t in re.findall(r'\w+|[^\w\s]', old))


def ctx_for(text, a, b):
    """The shortest stretch around [a, b) that stands once in the text: (ctx, offset of a in it)."""
    for pad in range(0, 80, 4):
        lo, hi = max(0, a - pad), min(len(text), b + pad)
        if text.count(text[lo:hi]) == 1: return text[lo:hi], a - lo
    return None, None


if CMD == 'apply':
    G = {g['key']: g for g in json.load(open(os.path.join(D, 'groups.json'), encoding='utf-8'))}
    rows = []; n = collections.Counter()
    got = []
    for f in sorted(os.listdir(os.path.join(D, 'out'))):
        got += json.load(open(os.path.join(D, 'out', f), encoding='utf-8')).get('items', [])
    for r in got + [dict(a, addendum=True, found=True, kind='addendum', sure=True) for a in ADDENDA]:
        key = r['key']; g = G.get(key.split('.')[0])
        if key in MANUAL:
            m = MANUAL[key]; r = {**r, 'old': m['old'], 'new': m['new'], 'found': True, 'by': 'editor', 'note': m.get('note', r.get('note', ''))}
            pages = [(None, m['k'])]
        elif r.get('addendum'): pages = [(None, r['k'])]
        else: pages = g['pages'] if g else []
        if key in LEFT: rows.append({**r, 'unit': None, 'why': LEFT[key]}); n['left'] += 1; continue
        if not r.get('found') or not r.get('old'):
            rows.append({**r, 'unit': None}); n['not placed'] += 1; continue
        hits = []
        for pr, k in pages:
            for uid, a, b in PT.get(k, []):
                t = UT[uid]['text']
                for mm in re.finditer(flex(r['old']), t):
                    if a - 60 <= mm.start() <= b + 60: hits.append((uid, 't', mm.start(), mm.end()))
                for j, nt in enumerate(UT[uid]['notes']):
                    if a <= UT[uid]['noteAt'][j] <= b:
                        for mm in re.finditer(flex(r['old']), nt): hits.append((uid, 'n%d' % j, mm.start(), mm.end()))
        hits = sorted(set(hits))
        if len(hits) != 1:
            rows.append({**r, 'unit': None, 'why': 'old words found %d times' % len(hits)}); n['not unique'] += 1; continue
        uid, part, a, b = hits[0]
        t = UT[uid]['text'] if part == 't' else UT[uid]['notes'][int(part[1:])]
        # mark only the words the erratum changes (the reader's words around them are context): the words that differ between the
        # text and the corrected words; for an insertion, the word before it (or after it)
        if not r.get('addendum'):
            o, w = t[a:b], r['new']
            pre = 0
            while pre < min(len(o), len(w)) and o[pre] == w[pre]: pre += 1
            suf = 0
            while suf < min(len(o), len(w)) - pre and o[-1 - suf] == w[-1 - suf]: suf += 1
            x0, x1 = a + pre, b - suf; y0, y1 = pre, len(w) - suf
            # out to whole words, where the change starts or ends inside one
            while x0 > a and t[x0 - 1].isalnum() and (x0 == x1 or t[x0].isalnum()): x0 -= 1; y0 -= 1
            while x1 < b and t[x1].isalnum() and (x0 == x1 or t[x1 - 1].isalnum()): x1 += 1; y1 += 1
            if x0 == x1:   # an insertion between words: the word before it
                while x0 > a and t[x0 - 1] == ' ': x0 -= 1; y0 -= 1
                x1 = x0
                while x0 > a and not t[x0 - 1].isspace(): x0 -= 1; y0 -= 1
            while x1 > x0 + 1 and t[x1 - 1] == ' ': x1 -= 1
            if x0 < x1:
                a, b = x0, x1; r = {**r, 'newText': w[max(0, y0):max(0, y1)].strip()}
        ctx, off = ctx_for(t, a, b)
        if ctx is None or '\n' in t[a:b]:
            rows.append({**r, 'unit': None, 'why': 'no unique context'}); n['no context'] += 1; continue
        rows.append({**r, 'unit': uid if part == 't' else '%s:%s' % (uid, part), 'oldText': t[a:b], 'ctx': ctx, 'ctxAt': off})
        n['addendum placed' if r.get('addendum') else 'placed'] += 1
    json.dump(rows, open(os.path.join(ROOT, 'editions', ED, 'provenance', 'errata.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(dict(n), 'rows', len(rows))
    for r in rows:
        if not r.get('unit'): print('  not placed', r['key'], r.get('erratum'), '|', r.get('why') or (r.get('note') or '')[:120])
