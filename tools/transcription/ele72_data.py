# ele72_data.py <out data.json>: Pufendorf, Elementorum jurisprudentiae universalis libri duo (Cambridge 1672), from the page
# transcription (texts/pufendorf-elementorum-1672/ELE72.json, the Berkeley copy; work/tr/ELE72 before export) to a
# working-edition data.json for tools/convert_pufendorf_elementorum_1672.py.
#  - Units: Ded (the dedication); Praef.<n> (page n of the preface, scans 11–16; the print sets the preface as one paragraph, checked on the images 2026-12-30); Def.<d>.0 (Definition d with the summary of its §§)
#    and Def.<d>.<n> (its § n); App.0 (the appendix on the moral sphere, printed after Definition XVIII); Ax.<a>.0 and
#    Ax.<a>.<n> (Axioms I–II of Book II); Obs.<o>.0 and Obs.<o>.<n> (Observations I–V). Def.0.0 and Ax.0.0 are the headings
#    of Books I and II. The index of definitions, axioms and observations and the index of things are left out.
#  - A § marker carries the number the sequence requires; a § printed with another number is listed as a misprint.
#  - Reading text: as tools/transcription/car24_data.py (long s as s, line-end hyphens joined, italics kept, catchwords
#    dropped; spelling, accents, abbreviations such as "usq;" and the space before ";" and ":" as printed).
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'pufendorf-elementorum-1672'
VOL = 'ELE72'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
def _helpers(fn, names):   # functions taken from another builder without running it
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read(); ns = {'re': re, 'html': __import__('html')}
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
esc, _reading, balance = _helpers('off73_data.py', ('esc', 'reading', 'balance'))
flat_i, = _helpers('car24_data.py', ('flat_i',))
def reading(t):   # an italic that opens or closes at a line-end hyphen is moved to the edge of the word
    t = re.sub(r'(\w+)-\n<i>', r'<i>\1-\n', t); t = re.sub(r'-</i>\n(\w+)', r'-\n\1</i>', t)
    return flat_i(_reading(t))
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI']
def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/tr/%s/s*.json' % VOL))]
    return sorted(P, key=lambda p: int(p['scan']))
MARK = re.compile(r'<<(DEDICATIO|PRAEFATIO|INDEX|P|LIBER|DEF|AXIOMA|OBSERVATIO|SUMMARY|APPENDIX|§|FIGURE)(?: (\d+))?>>$')
DIV = {'DEF': 'Def', 'AXIOMA': 'Ax', 'OBSERVATIO': 'Obs'}
secs, titles, misprint, problems = [], {}, [], []
cur = None; mode = None; div = None; chap = 0; head = None; head_open = False; praef = 0
def new(uid, kind, d, chp, para, **kw):
    x = dict({'id': uid, 'div': d, 'chap': str(chp), 'para': str(para), 'kind': kind, 'raw': [], 'pages': []}, **kw)
    secs.append(x); return x
def put(x, text, s, printed):
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))
def ends(ln): return re.sub(r'<[^>]+>|\s+$', '', ln).strip().endswith('.')
for p in pages():
    body = p.get('body', ''); s = int(p['scan']); printed = (p.get('page') or '').strip()
    if p.get('kind') in ('blank', 'title') and not re.search(r'<<\w', body): continue
    lines = body.rstrip().split('\n'); nrm = lambda x: re.sub(r'<[^>]+>|\s', '', x).replace('ſ', 's')
    if len(lines) > 1 and p.get('catch') and nrm(lines[-1]) == nrm(p['catch']): lines = lines[:-1]
    for i, ln in enumerate(lines, 1):
        m = MARK.match(ln.strip())
        if m:
            kind, n = m.group(1), int(m.group(2)) if m.group(2) else None
            if kind == 'DEDICATIO': mode = 'TEXT'; div = 'Ded'; cur = new('Ded', 'front', 'Ded', 0, 0)
            elif kind == 'PRAEFATIO': mode = 'HEAD'; div = 'Praef'; cur = None; head = 'Praef'; titles[head] = ''
            elif kind == 'INDEX': mode = 'SKIP'; div = 'Index'; cur = None
            elif kind == 'P':
                if div == 'Praef': mode = 'PRAEF'
            elif kind == 'LIBER':
                div = 'Def' if n == 1 else 'Ax'; chap = 0; mode = 'HEADB'; head = div; titles[head] = ''
                cur = new('%s.0.0' % div, 'heading', div, 0, 0)
            elif kind in DIV:
                div = DIV[kind]; chap = n; mode = 'DEF'; head = '%s.%d' % (div, n); titles[head] = ''; head_open = True
                cur = new('%s.%d.0' % (div, n), 'section', div, n, 0, unnumbered=True)
            elif kind == 'SUMMARY': mode = 'TEXT'; head_open = False
            elif kind == 'APPENDIX':
                div = 'App'; chap = 0; mode = 'HEADS'; cur = None; head = 'App'; titles[head] = ''; head_open = True
            elif kind == '§':
                mode = 'TEXT'; uid = '%s.%d.%d' % (div, chap, n)
                if any(x['id'] == uid for x in secs): problems.append('scan %d: %s again' % (s, uid)); uid += 'b'
                r = re.match(r'§\s*[.,]?\s*(\d(?: ?\d)*)\s*[.,]?(?=\s)', lines[i].strip()) if i < len(lines) else None   # "§. 3 8.", "§.4", "§ 3" as printed
                v = int(r.group(1).replace(' ', '')) if r else None
                if v is None: problems.append('scan %d: %s opens without its number: %s' % (s, uid, lines[i][:30] if i < len(lines) else ''))
                elif v != n: misprint.append('%s printed "%s" (scan %d, p. %s)' % (uid, r.group(0), s, printed))
                cur = new(uid, 'section', div, chap, n)
            continue   # FIGURE: the line after it, "[Figura: …]", stays in the text of the §
        if mode == 'SKIP' or mode is None: continue
        if mode == 'HEAD':
            titles[head] = (titles[head] + '\n' + ln.strip()).strip(); continue
        if mode == 'PRAEF':   # the preface has no paragraph breaks the readers marked: one unit per page, as printed (unnumbered pages)
            if cur is None or cur['pages'][0]['scan'] != s:
                praef += 1; cur = new('Praef.%d' % praef, 'page', 'Praef', 0, praef)
        if mode == 'HEADB':   # a book's heading lines: the heading unit and the title
            titles[head] = (titles[head] + '\n' + ln.strip()).strip(); put(cur, ln, s, printed); continue
        if mode == 'DEF':     # "DEFINITIO I." and its statement, to the summary: the text of unit .0; the statement is the title
            if not re.match(r'(DEFINITIO|AXIOMA|OBSERVATIO)\s+[IVXL]+\s*\.?$', ln.strip()): titles[head] = (titles[head] + '\n' + ln.strip()).strip()
            put(cur, ln, s, printed); continue
        if mode == 'HEADS':   # the appendix's title, to its first full stop after "APPENDIX"; then its text
            if head_open:
                titles[head] = (titles[head] + '\n' + ln.strip()).strip()
                if ends(ln) and not re.match(r'APPENDIX\b', ln.strip()): head_open = False
                continue
            mode = 'TEXT'; cur = new('App.0', 'section', 'App', 0, 0, unnumbered=True)
        if cur is None: problems.append('scan %d: text outside a unit: %s' % (s, ln[:40])); continue
        put(cur, ln, s, printed)
ids = [x['id'] for x in secs]; dup = sorted({i for i in ids if ids.count(i) > 1})
for d in ('Def', 'Ax', 'Obs'):   # the §§ of each definition, axiom and observation in sequence
    by = collections.defaultdict(list)
    for x in secs:
        if x['div'] == d and x['para'] != '0': by[x['chap']].append(int(x['para']))
    for c, ns in by.items():
        if ns != list(range(1, len(ns) + 1)): problems.append('%s %s: §§ %s' % (d, c, ns))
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
                close = '</i>' if m.group(2) and not w.group(1) else ''
                rest = w.group(3).lstrip()
                if w.group(1) and not m.group(2): rest = '<i>' + rest
                out = out[:m.start(1) + 1] + w.group(2) + close + ('</i> \x00%d\x00 <i>' if ital else ' \x00%d\x00 ') % k + rest; continue
            out = out.rstrip() + ' \x00%d\x00 ' % k
        out += t if out.endswith(' ') or not out else ' ' + t
    out = flat_i(re.sub(r'\s+', ' ', out).strip())
    x['html'] = re.sub(r'<i></i>', '', re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out))
    x['notes'] = []; x['margin'] = ''
titles = {k: re.sub(r'<[^>]+>', '', reading(v)).strip() for k, v in titles.items()}
titles['Obs'] = 'Observationes'
LINK = 'https://archive.org/details/samuelispufendor00pufe/page/n{leaf}/mode/1up'
for x in secs:
    x['book'] = x.pop('div'); x['citedBy'] = []
    for p in x['pages']:
        # PDF page s is image s of the archive.org item (0-based) up to 245; two leaves shot twice (images 246–247) follow
        p['leaf'] = p['scan'] if p['scan'] < 246 else p['scan'] + 2; p['z'] = LINK.format(leaf=p['leaf'])
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'misprints': misprint, 'problems': problems}, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(secs), 'units', dict(collections.Counter(x['book'] for x in secs)), 'duplicates', dup[:10])
print('misprinted § numbers:', len(misprint)); [print(' ', m) for m in misprint]
print('problems:', len(problems)); [print(' ', m) for m in problems[:60]]
