# car24_data.py <out data.json>: Carmichael's Pufendorf, De officio hominis et civis, cum supplementis et observationibus
# (Edinburgh 1724), from the page transcription (texts/carmichael-supplementa-1724/CAR24.json, the British Museum copy on
# microfilm; work/tr/CAR24 before export) to a working-edition data.json for tools/convert_carmichael_supplementa_1724.py.
#  - Units: Ded (the dedication); Praef.<n> (paragraph n of Carmichael's preface); AP.0 (the unnumbered opening of Pufendorf's
#    preface) and AP.<n> (its § n); S<k>.0 (the opening of Supplement k) and S<k>.<n> (its article n); I.<c>.<n> and II.<c>.<n>
#    (§ n of chapter c of a book; I.0.0 and I.<c>.0 are the headings of the book and of the chapter, with the chapter's summary);
#    App.0 (the opening of the Appendix) and App.<n> (thesis n). The Elenchus, the Index and the errata are left out.
#    Units follow the print: Supplements II and IV stand between chapters, Supplement III inside chapter I.5 (after § 2).
#  - Notes of a unit: Carmichael's observations on it, in order. An observation goes to the § its heading names ("§ VII. (1)");
#    one with no heading to the § of the observation before it; a continuation on the next page ("+") is joined to it.
#    The number in brackets that opens an observation is its mark ("(1)"), and leaves its text ("§ VII. Error …").
#  - Reading text: as tools/transcription/off73_data.py (long s as s, hyphens joined, italics kept, catchwords dropped).
#    Letters supplied in the second reading from the Basel reprint of 1739 keep their braces.
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'carmichael-supplementa-1724'
VOL = 'CAR24'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
ROMB = {1: 'I', 2: 'II'}
def fromroman(t): return sum({'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500}[c] * (-1 if j + 1 < len(t) and 'IVXLCD'.index(t[j + 1]) > 'IVXLCD'.index(c) else 1) for j, c in enumerate(t))
import importlib.util
_spec = importlib.util.spec_from_file_location('o73', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'off73_data.py'))
def _helpers():
    src = open(_spec.origin).read(); ns = {'re': re, 'html': __import__('html')}
    for name in ('esc', 'reading', 'balance'):
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return ns['esc'], ns['reading'], ns['balance']
esc, reading, balance = _helpers()
_reading = reading
def reading(t):   # an italic that opens or closes at a line-end hyphen is moved to the edge of the word
    t = re.sub(r'(\w+)-\n<i>', r'<i>\1-\n', t); t = re.sub(r'-</i>\n(\w+)', r'-\n\1</i>', t)
    return flat_i(_reading(t))
def flat_i(t):
    out, d, k = [], 0, 0
    for m in re.finditer(r'</?i>', t):
        out.append(t[k:m.start()]); k = m.end()
        if m.group() == '<i>' and d == 0: out.append('<i>'); d = 1
        elif m.group() == '</i>' and d == 1: out.append('</i>'); d = 0
    return ''.join(out) + t[k:] + ('</i>' if d else '')
def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/%s/s*.json' % VOL))]
    return sorted(P, key=lambda p: int(p['scan']))
MARK = re.compile(r'<<(DEDICATIO|PRAEFATIO|ELENCHUS|AUCTORIS PRAEFATIO|P|SUPPLEMENTUM|LIBER|CAPUT|§|APPENDIX|INDEX|ERRATA)(?: (\d+))?>>$')
secs, titles, misprint, problems = [], {}, [], []
cur = None; mode = None; book = 0; chap = 0; div = None; head = None; head_open = False; title_open = False
note = None; note_unit = None
index = {}; parts = []   # (div, chap) -> {n: unit}; the parts in order
def new(uid, kind, d, chp, para, **kw):
    x = dict({'id': uid, 'div': d, 'chap': str(chp), 'para': str(para), 'kind': kind, 'raw': [], 'pages': [], 'anns': []}, **kw)
    secs.append(x)
    key = (d, str(chp))
    if key not in index: index[key] = {}; parts.append(key)
    if kind == 'section' and isinstance(para, int): index[key][para] = x
    return x
def put(x, text, s, printed):
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))
def target(t, s):
    """The unit an observation with this text belongs to: the § its heading names, in the current part or the one before."""
    m = re.match(r'\s*§+\.?\s*((?:[IVXLC]+)|Ult)\b', t)
    if not m: return None
    key = (cur['div'], cur['chap']) if cur else None
    cands = [key] + [k for k in reversed(parts) if k != key][:2] if key else []
    if m.group(1) == 'Ult':
        return max(index[key].items())[1] if key and index.get(key) else None
    n = fromroman(m.group(1))
    for k in cands:
        if k in index and n in index[k]: return index[k][n]
    problems.append('scan %d: observation "%s" names § %d, not found near %s' % (s, t[:30].replace('\n', ' '), n, key)); return None
def heading_line(ln):   # the title of a Supplement or the Appendix ends with the first line that ends with a full stop
    return re.sub(r'<[^>]+>|[\s*]+$', '', ln).strip().endswith('.')
for p in pages():
    body = p.get('body', ''); s = int(p['scan']); printed = (p.get('page') or '').strip()
    if p.get('kind') in ('blank', 'title') and not re.search(r'<<\w', body): continue
    if p.get('kind') == 'index': mode = 'SKIP'; cur = None   # scan 590: the end of the index, before the errata (its mark is on scan 575, not transcribed)
    lines = body.rstrip().split('\n'); nrm = lambda x: re.sub(r'<[^>]+>|\s', '', x).replace('ſ', 's')
    if len(lines) > 1 and p.get('catch') and nrm(lines[-1]) == nrm(p['catch']): lines = lines[:-1]
    for i, ln in enumerate(lines, 1):
        m = MARK.match(ln.strip())
        if m:
            kind, n = m.group(1), int(m.group(2)) if m.group(2) else None
            if kind == 'DEDICATIO': mode = 'TEXT'; cur = new('Ded', 'front', 'Ded', 0, 0)
            elif kind == 'PRAEFATIO': mode = 'HEAD'; div = 'Praef'; cur = None; head = 'Praef'; titles[head] = ''; praef = 0
            elif kind == 'AUCTORIS PRAEFATIO': mode = 'HEAD'; div = 'AP'; cur = None; head = 'AP'; titles[head] = ''
            elif kind in ('ELENCHUS', 'INDEX', 'ERRATA'): mode = 'SKIP'; cur = None
            elif kind == 'P':
                if div == 'Praef': praef += 1; mode = 'TEXT'; cur = new('Praef.%d' % praef, 'section', 'Praef', 0, praef, unnumbered=True)
                elif div == 'AP' and cur is None: mode = 'TEXT'; cur = new('AP.0', 'section', 'AP', 0, 0, unnumbered=True)
            elif kind == 'SUPPLEMENTUM':
                div = 'S%d' % n; mode = 'HEADS'; cur = None; head = div; titles[head] = ''; head_open = True
            elif kind == 'APPENDIX':
                div = 'App'; mode = 'HEADS'; cur = None; head = div; titles[head] = ''; head_open = True
            elif kind == 'LIBER':
                book = n; chap = 0; div = ROMB[book]; mode = 'HEADB'; head = div; titles[head] = ''; title_open = True
                cur = new('%s.0.0' % div, 'heading', div, 0, 0)
            elif kind == 'CAPUT':
                div = ROMB[book]
                if '%s.%d' % (div, n) in titles:   # a chapter resumed after a Supplement printed inside it
                    chap = n; mode = 'TEXT'; cur = None
                else:
                    chap = n; mode = 'HEADB'; head = '%s.%d' % (div, n); titles[head] = ''; title_open = True
                    cur = new('%s.%d.0' % (div, n), 'heading', div, n, 0)
            elif kind == '§':
                mode = 'TEXT'
                if div in ('I', 'II'): uid = '%s.%d.%d' % (div, chap, n); d, c = div, chap
                elif div == 'AP': uid = 'AP.%d' % n; d, c = 'AP', 0
                else: uid = '%s.%d' % (div, n); d, c = div, 0
                if any(x['id'] == uid for x in secs): problems.append('scan %d: %s again' % (s, uid)); uid += 'b'
                r = re.match(r'(?:§\.?\s*|Theſis\s+)?([IVXLC]+)\s*\.', lines[i].strip()) if i < len(lines) else None
                v = fromroman(r.group(1)) if r else None
                if v is not None and v != n: misprint.append('%s printed %s (scan %d, p. %s)' % (uid, lines[i].strip()[:20], s, printed))
                cur = new(uid, 'section', d, c, n)
            continue
        if mode == 'SKIP' or mode is None: continue
        if mode == 'HEAD':
            titles[head] = (titles[head] + '\n' + ln.strip()).strip(); continue
        if mode == 'HEADB':   # a book's or chapter's heading and summary: the heading unit; the title runs to the first full stop after "CAPUT n."
            if title_open:
                titles[head] = (titles[head] + '\n' + ln.strip()).strip()
                if '.' in head and heading_line(ln) and not re.match(r'CAPUT\b', ln.strip()): title_open = False
            put(cur, ln, s, printed); continue
        if mode == 'HEADS':   # a Supplement's or the Appendix's title, to its first full stop; then its unnumbered opening
            if head_open:
                titles[head] = (titles[head] + '\n' + ln.strip()).strip()
                if heading_line(ln) and not re.match(r'(SUPPLEMENTUM|APPENDIX)\b', ln.strip()): head_open = False
                continue
            mode = 'TEXT'; cur = new('%s.0' % div, 'section', div, 0, 0, unnumbered=True)
        if cur is None: problems.append('scan %d: text outside a unit: %s' % (s, ln[:40])); continue
        put(cur, ln, s, printed)
    for k, nt in enumerate(p.get('notes', [])):
        t = nt['text']; mk = nt.get('mark', '')
        if mk == '+' and note is not None:
            note['text'] += '\n' + t
            if note_unit['pages'][-1]['scan'] != s: note_unit['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
            continue
        if mk == '+': problems.append('scan %d: a continued observation with none open' % s)
        # an observation with no number and no § heading belongs to the § printed above it
        u = target(t, s) or (cur if mk == '' else None) or (note_unit if note_unit is not None and not re.match(r'\s*\(1\)', t) else None) or cur
        if u is None: problems.append('scan %d: observation outside a unit' % s); continue
        if mk.isdigit(): t = re.sub(r'^(\s*(?:§+\.?\s*(?:(?:[IVXLC]+|Ult)\.?\s*)+)?)\(%s\)\s*' % mk, r'\1', t, count=1)   # the number is the mark
        note = {'mark': '(%s)' % mk if mk.isdigit() else mk, 'text': t}; u['anns'].append(note); note_unit = u
        if u['pages'][-1]['scan'] != s: u['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
for x in secs:
    out = ''; pbs = []
    for r in x.pop('raw'):
        if r[0] == 'pb':
            pbs.append(PB % (r[1], r[2], r[3] or '[%s]' % r[2]))
            if re.search(r'(\w)-\s*(</i>)?\s*$', out): x['_hold'] = len(pbs) - 1
            else: out = out.rstrip() + ' \x00%d\x00 ' % (len(pbs) - 1)
            continue
        t = balance(esc(reading(r[1])))
        if '_hold' in x:
            k = x.pop('_hold'); m = re.search(r'(\w)-\s*(</i>)?\s*$', out)
            w = re.match(r'(<i>)?([\wàâçéèêëîïôûùüæœ̃{}]+)(.*)', t.lstrip(), re.S)
            if w and w.group(2)[:1].islower():
                ital = bool(m.group(2) and w.group(1))
                close = '</i>' if m.group(2) and not w.group(1) else ''   # an italic word whose second half the reader left roman
                rest = w.group(3).lstrip()
                if w.group(1) and not m.group(2): rest = '<i>' + rest   # the reverse: the italic opens after the break
                out = out[:m.start(1) + 1] + w.group(2) + close + ('</i> \x00%d\x00 <i>' if ital else ' \x00%d\x00 ') % k + rest; continue
            out = out.rstrip() + ' \x00%d\x00 ' % k
        out += t if out.endswith(' ') or not out else ' ' + t
    out = flat_i(re.sub(r'\s+', ' ', out).strip())
    x['html'] = re.sub(r'<i></i>', '', re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out))
    x['notes'] = [{'mark': n['mark'], 'html': balance(esc(reading(n['text']))).strip()} for n in x.pop('anns')]
    x['margin'] = ''
titles = {k: re.sub(r'<[^>]+>', '', reading(v)).strip() for k, v in titles.items()}
LINK = 'https://archive.org/details/bim_eighteenth-century_s-puffendorfii-de-offic_pufendorf-samuel-freih_1724/page/n{leaf}/mode/1up'
for x in secs:
    x['book'] = x.pop('div'); x['citedBy'] = []
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK.format(leaf=p['leaf'])
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'misprints': misprint, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'notes', sum(len(x['notes']) for x in secs),
      'duplicates', dup[:10])
print('misprinted § numbers:', len(misprint)); [print(' ', m) for m in misprint]
print('problems:', len(problems)); [print(' ', m) for m in problems[:60]]
