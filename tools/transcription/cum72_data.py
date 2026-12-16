# cum72_data.py <out data.json>: Cumberland, De legibus naturae disquisitio philosophica (London 1672), from the page transcription
# (texts/cumberland-de-legibus-1672/CUM72.json, the Berkeley copy, archive.org delegibusnaturae00cumb; CUM72M.json, the Prolegomena
# from the Michigan copy, archive.org delegibusnatura00cumbgoog, which the Berkeley copy lacks; work/tr/CUM72 and CUM72M before export)
# to a working-edition data.json for tools/convert_cumberland_de_legibus_1672.py.
#  - Units: Ded (the dedication to Orlando Bridgeman, signed R. C.); Allo.<n> (paragraph n of the Alloquium ad Lectorem, signed H. B.);
#    Prol.<n> (§ n of the Prolegomena); <chapter>.<n> (§ n of Caput I-IX, chapter in Roman numerals: V.23). A § keeps its printed
#    number: Caput IX prints no § IX. The text of a chapter before its first marked § is its § 1, which most chapters leave
#    unnumbered.
#  - Titles: the Prolegomena's heading and each chapter's (I = Caput I). The Contenta and the errata are left out (they stay in the
#    transcription); paragraph breaks inside a unit are kept.
#  - The margin notes (the dedication's references to Hobbes) are the unit's margin.
#  - Reading text: as tools/transcription/hei38_data.py (long s as s, hyphens joined, italics kept, catchwords dropped).
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'cumberland-de-legibus-1672'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
PARA = '\x01'
def toroman(n):
    out = ''
    for v, r in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += r; n -= v
    return out
import importlib.util
_spec = importlib.util.spec_from_file_location('o73', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'off73_data.py'))
def _helpers():
    src = open(_spec.origin).read(); ns = {'re': re, 'html': __import__('html')}
    for name in ('esc', 'reading', 'balance'):
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return ns['esc'], ns['reading'], ns['balance']
esc, reading, balance = _helpers()
_reading = reading
def reading(t):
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
    def load(v):
        f = os.path.join(ROOT, 'texts', TID, v + '.json')
        P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/%s/s*.json' % v))]
        return [dict(p, vol=v) for p in sorted(P, key=lambda p: int(p['scan'])) if not p.get('repeat_of')]
    B, M = load('CUM72'), load('CUM72M')   # the Berkeley copy lacks the Prolegomena: the Michigan copy's, before Caput I (scan 37)
    return [p for p in B if p['scan'] < 37] + M + [p for p in B if p['scan'] >= 37]
MARK = re.compile(r'<<(DEDICATIO|ALLOQUIUM|CONTENTA|CONT|PROLEGOMENA|CAPUT|§|P|ERRATA)(?: (\d+))?>>$')
secs, titles, gaps, problems = [], {}, [], []
cur = None; mode = None; div = None; chap = 0; allo = 0; head = None
def new(uid, kind, d, para=0, **kw):
    x = dict({'id': uid, 'div': d, 'chap': toroman(chap) if chap else 0, 'para': para, 'kind': kind, 'raw': [], 'pages': [], 'margins': []}, **kw)
    secs.append(x); return x
def put(x, text, s, printed, vol):
    if not x['pages'] or (x['pages'][-1]['scan'], x['pages'][-1]['vol']) != (s, vol):
        if x['raw']: x['raw'].append(('pb', vol, s, printed))
        x['pages'].append({'vol': vol, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s and x['raw'][-1][2] == vol: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, vol, s)
    else: x['raw'].append(('t', text, vol, s))
def para(x):
    if x and x['raw']: x['raw'].append(('para',))
ital = lambda ln: ln.startswith('<i>') and ln.endswith('</i>')
for p in pages():
    VOL = p['vol']; body = p.get('body', '')
    if p.get('kind') in ('blank', 'title', 'imprimatur', 'other', 'contents', 'errata') and not re.search(r'<<(DEDICATIO|ALLOQUIUM|PROLEGOMENA|CAPUT|§)', body): continue
    s = int(p['scan']); printed = (p.get('page') or '').strip()
    lines = body.rstrip().split('\n'); norm = lambda x: re.sub(r'<[^>]+>|\s', '', x).replace('ſ', 's')
    if len(lines) > 1 and p.get('catch') and norm(lines[-1]) == norm(p['catch']): lines = lines[:-1]
    at_line = {}
    if VOL == 'CUM72' and s == 37:   # the work's half-title above Caput I
        k = next(i for i, ln in enumerate(lines) if ln.startswith('<<CAPUT')); titles['Work'] = ' '.join(lines[:k]); lines = [''] * k + lines[k:]
    for i, ln in enumerate(lines, 1):
        st = ln.strip(); m = MARK.match(st)
        if not st: continue
        if m:
            kind, n = m.group(1), int(m.group(2)) if m.group(2) else None
            if kind == 'DEDICATIO': mode = 'HEAD'; div = 'Ded'; head = 'Ded'; titles['Ded'] = ''; cur = new('Ded', 'front', 'Ded')
            elif kind == 'ALLOQUIUM': mode = 'HEAD'; div = 'Allo'; head = 'Allo'; titles['Allo'] = ''; allo = 0; cur = None
            elif kind in ('CONTENTA', 'CONT', 'ERRATA'): mode = 'SKIP'; cur = None
            elif kind == 'PROLEGOMENA': mode = 'HEAD'; div = 'Prol'; head = 'Prol'; titles['Prol'] = ''; cur = None
            elif kind == 'CAPUT': mode = 'HEAD'; chap = n; div = toroman(n); head = div; titles[head] = ''; cur = None
            elif kind == 'P':
                if div == 'Allo': mode = 'TEXT'; allo += 1; cur = new('Allo.%d' % allo, 'section', 'Allo', allo, unnumbered=True)
                elif div == 'Ded': mode = 'TEXT'; para(cur)
                elif mode == 'HEAD' and div not in ('Ded', 'Allo', 'Prol'):   # the chapter's unnumbered § 1 opens with a paragraph mark
                    mode = 'TEXT'; cur = new('%s.1' % div, 'section', div, 1, unnumbered=True)
                else: para(cur)
            elif kind == '§':
                if cur and cur['kind'] == 'section' and cur['div'] == div and n == cur['para'] and not any(l.strip() for l in lines[:i - 1]):
                    pass   # the § repeated at the top of a page
                else:
                    last = max([x['para'] for x in secs if x['kind'] == 'section' and x['div'] == div] or [0])
                    if n != last + 1: gaps.append('%s § %d follows § %d (%s scan %d, p. %s)' % (div, n, last, VOL, s, printed or '-'))
                    mode = 'TEXT'; cur = new('%s.%d' % (div, n), 'section', div, n)
            at_line[i] = cur; continue
        if mode == 'SKIP' or mode is None: continue
        if mode == 'HEAD':
            if div == 'Ded':   # the address lines up to the first paragraph mark
                titles['Ded'] = (titles['Ded'] + ' ' + st).strip(); at_line[i] = cur; continue
            if div in ('Allo', 'Prol') or re.match(r'CAP', st) or ital(st):
                titles[head] = (titles[head] + ' ' + st).strip(); continue
            mode = 'TEXT'; cur = new('%s.1' % div, 'section', div, 1, unnumbered=True)
        if cur is None: problems.append('%s scan %d line %d: text outside a unit' % (VOL, s, i)); continue
        put(cur, ln, s, printed, VOL); at_line[i] = cur
    for mg in p.get('margin', []):
        k = mg.get('line') or 1; t = mg.get('text', '').strip()
        u = at_line.get(k) or at_line.get(max([j for j in at_line if j <= k] or [0])) or cur
        if u is not None and t: u['margins'].append(t)
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
for x in secs:
    out = ''; pbs = []
    for r in x.pop('raw'):
        if r[0] == 'para':
            out = out.rstrip() + ' ' + PARA + ' '; continue
        if r[0] == 'pb':
            pbs.append(PB % (r[1], r[2], r[3] or '[%s]' % r[2]))
            if re.search(r'(\w)-\s*(</i>)?\s*$', out): x['_hold'] = len(pbs) - 1
            else: out = out.rstrip() + ' \x00%d\x00 ' % (len(pbs) - 1)
            continue
        t = balance(esc(reading(r[1])))
        if '_hold' in x:
            k = x.pop('_hold'); m = re.search(r'(\w)-\s*(</i>)?\s*$', out)
            w = re.match(r'(<i>)?([\wàâçéèêëîïôûùüæœ̃]+)(.*)', t.lstrip(), re.S)
            if w and w.group(2)[:1].islower():
                it = bool(m.group(2) and w.group(1))
                out = out[:m.start(1) + 1] + w.group(2) + ('</i> \x00%d\x00 <i>' if it else ' \x00%d\x00 ') % k + w.group(3).lstrip(); continue
            out = out.rstrip() + ' \x00%d\x00 ' % k
        out += t if out.endswith(' ') or not out else ' ' + t
    out = re.sub(r'[ \t\n]+', ' ', out).strip().strip(PARA).strip()
    out = re.sub(r'\s*' + PARA + r'\s*', PARA, out)
    out = re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))] + ' ', out)
    out = re.sub(r'\s+', ' ', out).strip()
    # a paragraph mark goes before a page break at the same place, as the build order wants
    out = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)\s*' + PARA, PARA + r'\1', out)
    x['html'] = re.sub(r'<i></i>', '', out).replace(PARA, '<span class="para"></span>')
    x['notes'] = []
    x['margin'] = ' '.join(re.sub(r'<[^>]+>', '', reading(t)).strip() for t in x.pop('margins'))
titles = {k: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', reading(v))).strip() for k, v in titles.items()}
LINK = {'CUM72': 'https://archive.org/details/delegibusnaturae00cumb/page/n{leaf}/mode/1up',
        'CUM72M': 'https://archive.org/details/delegibusnatura00cumbgoog/page/n{leaf}/mode/1up'}
for x in secs:
    x['book'] = x.pop('div'); x['chap'] = str(x['chap']); x['para'] = str(x['para']); x['citedBy'] = []
    for p in x['pages']: p['leaf'] = p['scan'] - 1; p['z'] = LINK[p['vol']].format(leaf=p['leaf'])
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'misprints': gaps, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'margins', sum(1 for x in secs if x['margin']), 'duplicates', dup[:10])
print('titles', titles)
print('§ numbers out of sequence:', len(gaps)); [print(' ', m) for m in gaps]
print('problems:', len(problems)); [print(' ', m) for m in problems[:40]]
