# fix_jbp46.py [--write]: corrections to the page files of Grotius, De iure belli ac pacis (Amsterdam: Blaeu 1646; work/tr/JBP46),
# made after the second reading (apply_check_jbp46.py). Without --write it lists them. A correction already made is skipped.
#  1. Rules, applied to every page:
#     - Greek is set upright: the readers' <i> around Greek words is taken off (an italic span that holds Greek and Latin keeps
#       its Latin in italics).
#     - A space before a comma is taken out (the rules: "Do not keep an irregular space before a comma").
#     - On pages without a second reading, an italic word with ſ whose form with f is the book's usual form ("ſidei" for
#       "fidei"): the italic f and ſ look alike in the reduced images.
#     - A Cyrillic letter typed for its Latin look-alike (с, і) is set as the Latin letter.
#     - A numeral in small capitals read in mixed case ("vII", "xxIII"), or in lower case after lib., libro, c., cap., l., tit.
#       ("libro xxi"), is set in capitals, as the rules ask (the second readers found these numerals in small capitals).
#     - "sſ" inside a word is a reader's slip for "ſſ" (posſe, eſſe, iſſ...): the print sets ſſ.
#     - An annotation whose lemma has no <<NOTA>> line before it gets one: a line of the annotations that opens with a lemma
#       ("<i>words</i>]"), where the line before ends a sentence or another note, starts a new note.
#     - A catchword the reader wrote twice, as the last line of the body and as catch, is taken out of the body.
#     - A § the print numbers but the reader did not mark (a text line opening "IV. ") gets its <<§ n>> line, where the chapter
#       lacks § n and exactly one line of the chapter opens with that numeral.
#     - The paragraph starts of the dedication and the Prolegomena (work/tr/JBP46_para, PARA_PROMPT_JBP46.md) get <<P>> lines.
#     Margin notes keep their place: their line numbers move with the lines inserted or taken out above them.
#  2. FIXES: single corrections, each with its reason.
import os, re, sys, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
import qc_jbp46
write = '--write' in sys.argv
G = 'Ͱ-Ͽἀ-῿'
FIXES = [
    # (scan, field, old, new, reason)
    (436, 'body', 'cI\u0186 I\u0186 ', 'cI\u2183 I\u2183 ', 'the reversed C of "cIↄ Iↄ" (1583) typed as an open O'),
    (52, 'body', 'ſtura divinæ', 'ctura divinæ', '"conje-/ctura": the catchword of p. 19 (scan 51) reads "ctura"'),
    (456, 'body', 'ſ[?]r juſtitia', 'ſæ juſtitia', '"de cau-/ſæ juſtitia": the catchword of p. 412 (scan 455) reads "ſæ ju-"'),
    (510, 'body', '<i>bil horum', '<i>hil horum', '"ni-/hil horum": the catchword of p. 456 (scan 509) reads "hil horum"'),
    (36, 'body', '[Hebrew] quorum', 'חקים quorum', 'the Hebrew word as the catchword of p. 3 (scan 35) gives it'),
    (274, 'page', '24[?]', '240', 'the last digit is not inked; p. 240 stands between pp. 239 and 241'),
    (299, 'body', 'habeat•,', 'habeat,', 'a stray dot in the scan, not in the print'),
    (27, 'body', 'ſolantur pietatis', 'ſolantur pietatis</i>', 'the italic of the Philo passage, open from line 43, closed at the foot of the page'),
    (217, 'body', '<i>nullos\n<i>enim', '<i>nullos</i>\n<i>enim', 'an italic line left open'),
    (210, 'body', 'ctum, "Απασι', 'ctum, Ἅπασι', 'the rough breathing of Ἅπασι (Euripides, Andromache 418) typed as a quotation mark'),
    (210, 'body', '\n"Απασι δ', '\nἍπασι δ', 'the same word in the emended line'),
    (115, 'body', 'vata curentur. Xenophon', '<i>vata curentur.</i> Xenophon', 'the italic of "pri-/vata curentur" (p. 82) runs over the page'),
    (676, 'body', '<<§ 7>>\nVII.', '<<§ 6>>\nVII.', 'III.23: the text numbers § VI as "VII." (the summary has VI)'),
    (676, 'body', '<<§ 8>>\nVIII.', '<<§ 7>>\nVIII.', 'III.23: the text numbers § VII as "VIII." (the summary has VII)'),
    (676, 'body', '<<§ 9>>\nIX.', '<<§ 8>>\nIX.', 'III.23: the text numbers § VIII as "IX." (the summary has VIII)'),
    (676, 'body', '<<§ 10>>\nX.', '<<§ 9>>\nX.', 'III.23: the text numbers § IX as "X." (the summary has IX)'),
    (676, 'body', '<<§ 11>>\nXI.', '<<§ 10>>\nXI.', 'III.23: the text numbers § X as "XI." (the summary has X)'),
    (676, 'body', '<<§ 12>>\nXII.', '<<§ 11>>\nXII.', 'III.23: the text numbers § XI as "XII." (the summary has XI)'),
]
def toroman(n):
    out = ''
    for v, r in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += r; n -= v
    return out
def shift(p, at, d):
    """Body line `at` (1-based) was inserted (d=1) or taken out (d=-1): move the margin notes below it."""
    for m in p.get('margin', []):
        if (m.get('line') or 0) >= at + (1 if d < 0 else 0): m['line'] = m['line'] + d
def insert(p, i, line):
    L = p['body'].split('\n'); L.insert(i, line); p['body'] = '\n'.join(L); shift(p, i + 1, 1)
def greek_upright(s):
    def one(m):
        t = m.group(1)
        if not re.search('[' + G + ']', t): return m.group(0)
        parts = re.split(r'((?:[%s̀-ͯ][%s̀-ͯ\s,.;:·\'’᾽ʼ\-]*)+)' % (G, G), t)
        out = []
        for k, x in enumerate(parts):
            if not x: continue
            if k % 2 == 1 or not re.search(r'[A-Za-zſæœÆŒ]', x): out.append(x)
            else:
                lead = re.match(r'^[\s,.;:()]*', x).group(0); tail = re.search(r'[\s,.;:()]*$', x[len(lead):]).group(0)
                core = x[len(lead):len(x) - len(tail)]
                out.append(lead + '<i>' + core + '</i>' + tail)
        return ''.join(out)
    return re.sub(r'<i>(.*?)</i>', one, s, flags=re.S)
counts = collections.Counter(); log = []
P = {int(p['scan']): p for p in qc_jbp46.pages()}
order = [int(p['scan']) for p in qc_jbp46.in_order(list(P.values()))]
orig = {s: json.dumps(p, ensure_ascii=False, sort_keys=True) for s, p in P.items()}
# --- Greek upright; sſ
for s, p in P.items():
    for f in ('body',):
        v = p.get(f, ''); w = greek_upright(v)
        if w != v: counts['greek upright'] += v.count('<i>') - w.count('<i>') or 1; p[f] = w
    for m in p.get('margin', []):
        w = greek_upright(m['text'])
        if w != m['text']: counts['greek upright'] += 1; m['text'] = w
    v = p['body']; w = re.sub(r'(?<=\S) +,', ',', re.sub(r'(?<=\S) +,(?=[A-Za-zſæœÆŒ])', ', ', v))   # "dolo ,non": "dolo, non"
    if w != v: counts['space before comma'] += len(re.findall(r'(?<=\S) +,', v)); p['body'] = w
    for m in p.get('margin', []): m['text'] = re.sub(r'(?<=\S) +,', ',', m['text'])
    CYR = str.maketrans('асеіорхАСЕІОРХ', 'aceiopxACEIOPX')   # Cyrillic letters the readers typed for Latin ones
    w = p['body'].translate(CYR)
    if w != p['body']: counts['Cyrillic letter'] += sum(a != b for a, b in zip(p['body'], w)); p['body'] = w
    MIX = r'\b[ivxlc]+[IVXLC]+\b'   # a numeral in small capitals, its first letters read as lower case ("vII", "xxIII")
    CTX = r'(\b(?:[Ll]ib|[Cc]ap|[Cc]|[Ll]|[Tt]it)\.\s*|\b(?:[Ll]ibro|[Ll]ib|[Cc]ap)\s+)([ivxl]{1,7})(?=[\s.,;:]|$)'   # "lib. xxi", "c. iv": small capitals too
    v = p['body']; w = re.sub(CTX, lambda m: m.group(1) + m.group(2).upper(), v)
    if w != v: counts['numeral case'] += len(re.findall(CTX, v)); p['body'] = w
    for m in p.get('margin', []): m['text'] = re.sub(CTX, lambda x: x.group(1) + x.group(2).upper(), m['text'])
    v = p['body']; w = re.sub(MIX, lambda m: m.group(0).upper(), v)
    if w != v: counts['numeral case'] += len(re.findall(MIX, v)); p['body'] = w
    for m in p.get('margin', []):
        w = re.sub(MIX, lambda x: x.group(0).upper(), m['text'])
        if w != m['text']: counts['numeral case'] += 1; m['text'] = w
    v = p['body']; w = re.sub(r'(?<=[pP]o)sſ|(?<=[eiæ])sſ(?=[eiu])', 'ſſ', v)
    if w != v: counts['sſ'] += len(re.findall('sſ', v)) - len(re.findall('sſ', w)); log.append((s, 'sſ', re.findall(r'\w*sſ\w*', v))); p['body'] = w
# --- italic f read as long s: on pages without a second reading, an italic word with ſ whose form with f is the book's usual
#     form (3 times or more, 3 times as often) and which never stands in roman type; line-end fragments left alone
words = collections.Counter(); roman = collections.Counter()
for p in P.values():
    b = re.sub(r'-\n\S+', ' ', p['body']); b = re.sub(r'\S+-\n', ' ', b)
    for w in re.findall(r'[A-Za-zſæœ]+', b): words[w] += 1
    for w in re.findall(r'[A-Za-zſæœ]+', re.sub(r'<i>.*?</i>', ' ', b, flags=re.S)): roman[w] += 1
KEEP = {'Hieroſolymis', 'ſata', 'ſeris', 'ſere'}
def f_for_s(m):
    w = m.group(0)
    if w in KEEP or roman[w]: return w
    for i, ch in enumerate(w):
        v = w[:i] + 'f' + w[i + 1:]
        if ch == 'ſ' and words[v] >= 3 and words[v] >= 3 * words[w]: return v
    return w
for s, p in P.items():
    if p.get('checked'): continue
    def ital(m): return re.sub(r'(?<![\w-])[A-Za-zſæœ]*ſ[A-Za-zſæœ]*(?![\w-])', f_for_s, m.group(0))
    w = re.sub(r'<i>.*?</i>', ital, p['body'], flags=re.S)
    if w != p['body']:
        d = [(a, b) for a, b in zip(re.findall(r'\S+', p['body']), re.findall(r'\S+', w)) if a != b]
        counts['italic f'] += len(d); log.append((s, 'f', d)); p['body'] = w
# --- <<NOTA>> before lemmas without one
mode = 'TEXT'
for s in order:
    p = P[s]; closed = True; i = 0
    L = p['body'].split('\n')
    while i < len(L):
        ln = L[i]; m = re.match(r'<<(\w+|§)', ln)
        if m:
            k = m.group(1); mode = 'ANN' if k in ('ANNOTATA', 'NOTA') else (mode if k == 'P' else 'TEXT')
            if k == 'NOTA': closed = False
            i += 1; continue
        t = re.sub(r'\[[^\]\n]{0,40}\]', '', ln)
        if mode != 'TEXT' and re.match(r'(<i>)?[^\]<>]{2,90}(</i>)?\s*\]', t):
            prev = L[i - 1] if i else ''
            if closed and re.match(r'(<i>)?[A-ZÆŒ]', t) and (i == 0 or re.search(r'[.;:?!\])]\s*(</i>)?\s*$', prev)):
                insert(p, i, '<<NOTA>>'); L = p['body'].split('\n'); counts['NOTA added'] += 1; log.append((s, 'NOTA', ln[:40])); i += 1
            closed = True
        i += 1
# --- kind: a page that holds annotations only (some were filed as "text")
mode = 'TEXT'
for s in order:
    p = P[s]; start = mode; ms = re.findall(r'<<(\w+|§)', p['body'])
    for k in ms: mode = 'ANN' if k in ('ANNOTATA', 'NOTA') else (mode if k == 'P' else 'TEXT')
    first = re.sub(r'\s+', '', p['body'].split('<<')[0])
    if p.get('kind') == 'text' and ms and set(ms) <= {'NOTA', 'ANNOTATA'} and (start == 'ANN' or not first):
        p['kind'] = 'annotations'; counts['kind annotations'] += 1; log.append((s, 'kind', 'annotations'))
# --- catchword written twice
for s, p in P.items():
    L = p['body'].split('\n'); c = (p.get('catch') or '').strip()
    if c and L and L[-1].strip() == c and len(L) > 1:
        p['body'] = '\n'.join(L[:-1]); counts['catchword out of body'] += 1; log.append((s, 'catch', c))
# --- § markers the reader left out
chap = None; lines = collections.defaultdict(list); have = collections.defaultdict(set); book = 0
for s in order:
    p = P[s]; mode = 'TEXT'
    for i, ln in enumerate(p['body'].split('\n')):
        m = re.match(r'<<([A-Z§]+)(?: (\d+))?>>', ln)
        if m:
            k = m.group(1)
            if k == 'LIBER': book = int(m.group(2))
            elif k == 'CAPUT': chap = (book, int(m.group(2))); mode = 'TEXT'
            elif k == '§': have[chap].add(int(m.group(2))); mode = 'TEXT'
            elif k in ('ANNOTATA', 'NOTA'): mode = 'ANN'
            elif k == 'SUMMARIUM': mode = 'SUM'
            continue
        if chap and mode == 'TEXT':
            r = re.match(r'([IVXL]+)\.\s+\*?\s*[A-ZÆŒ]', ln)
            if r: lines[chap].append((s, i, r.group(1)))
for ch in have:
    top = max(have[ch]); n = 1
    while True:
        n += 1; hit = [(s, i) for s, i, r in lines[ch] if r == toroman(n)]
        if n > top and len(hit) != 1: break
        if n in have[ch]: continue
        if len(hit) == 1 and hit[0][1] and P[hit[0][0]]['body'].split('\n')[hit[0][1] - 1].startswith('<<§'): continue   # marked as another §
        if len(hit) == 1:
            s, i = hit[0]; insert(P[s], i, '<<§ %d>>' % n); counts['§ marker added'] += 1; log.append((s, '§', '%d.%d § %d' % (ch[0], ch[1], n)))
        else: log.append((None, '§ not placed', '%d.%d § %d: %d candidates' % (ch[0], ch[1], n, len(hit))))
# --- <<P>> in the dedication and the Prolegomena
for f in sorted(glob.glob(WORK + '/tr/JBP46_para/*.json')):
    for pg in json.load(open(f))['pages']:
        p = P.get(int(pg['scan']))
        for st in sorted(pg['starts'], key=lambda x: -int(x['line'])):
            L = p['body'].split('\n'); w = re.sub(r'<[^>]+>', '', st['words']).strip()
            hit = [i for i, ln in enumerate(L) if re.sub(r'<[^>]+>', '', ln).strip().startswith(w)]
            if len(hit) == 1 and not (hit[0] and L[hit[0] - 1] == '<<P>>'):
                insert(p, hit[0], '<<P>>'); counts['P added'] += 1; log.append((p['scan'], 'P', w))
            elif len(hit) != 1: log.append((p['scan'], 'P not placed', w))
# --- single corrections
for scan, field, old, new, why in FIXES:
    p = P[scan]
    if field == 'margin':
        hit = [m for m in p['margin'] if m['text'] == old[1] and m['line'] == old[0]]
        if not hit: log.append((scan, 'skip', repr(old)[:40])); continue
        hit[0]['line'], hit[0]['text'] = new
    else:
        v = p.get(field, '')
        if old not in v or (field != 'body' and v != old) or (old in new and new in v):
            log.append((scan, 'skip', repr(old)[:40])); continue
        p[field] = v.replace(old, new, 1)
    counts['single'] += 1; log.append((scan, why, repr(old)[:30] + ' -> ' + repr(new)[:30]))
changed = [s for s, p in P.items() if json.dumps(p, ensure_ascii=False, sort_keys=True) != orig[s]]
for x in log: print(*x)
print(dict(counts), len(changed), 'pages changed', '(written)' if write else '(not written)')
if write:
    for s in changed:
        p = P[s]; p['margin'] = sorted(p.get('margin', []), key=lambda m: m.get('line') or 0)
        json.dump(p, open('%s/tr/JBP46/s%04d.json' % (WORK, s), 'w', encoding='utf-8'), ensure_ascii=False)
