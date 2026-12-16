# off73_data.py <out data.json>: Pufendorf, De officio hominis et civis (Lund: Junghans 1673), from the page transcriptions
# (texts/pufendorf-de-officio-1673/OFF73.json, the Rome copy, archive.org bub_gb_ogpvvNQzwfwC; OFF73B.json, p. 160 from the
# Bamberg copy, MDZ bsb11706778) to a working-edition data.json for tools/convert_pufendorf_de_officio_1673.py.
#  - Units: Ded (the dedication), Praef (the preface "Lectori benevolo"), I.0.0 and II.0.0 (a book's heading), I.<c>.0 (a chapter's
#    heading and title), I.<c>.<n> (§ n of the chapter). n counts the §§ of the chapter in order: the print misnumbers nine of them
#    (MISPRINT below); the printed number stays in the text.
#  - Markers in the transcription: <<DEDICATIO>>, <<PRAEFATIO>>, <<ELENCHUS>>, <<LIBER n>>, <<CAPUT n>>, <<§ n>>. A § marker at the
#    top of a page with no text before it continues the § of the page before. The table of chapters is left out.
#  - Reading text: long s as s, line-end hyphens joined (also over a page break), italics kept, catchwords dropped, page breaks as
#    <span class="pb">; "q;" and the tildes stay as printed.
import sys, os, re, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
OUT = sys.argv[1]
TID = 'pufendorf-de-officio-1673'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
ROMB = {1: 'I', 2: 'II'}
def esc(s):
    parts = re.split(r'(</?i>)', s)
    return ''.join(p if p in ('<i>', '</i>') else html.escape(p, quote=False).replace("'", '&#x27;') for p in parts)
def reading(s):
    s = s.replace('ſ', 's')
    LOW = r'(?=[a-zàâçéèêëîïôûùüæœ\u03b1-\u03c9\u1f00-\u1fff])'
    s = re.sub(r'(\w)-</i>\s*\n\s*<i>' + LOW, r'\1', s)                    # a word broken inside italics
    s = re.sub(r'</i>(\s*)\n(\s*)<i>', ' ', s)
    s = re.sub(r'([A-ZÆŒ])-\n(?=[A-ZÆŒ])', r'\1', s)                     # capitals: "CA-\nROLINÆ"
    s = re.sub(r'(\w)-(</i>)?\n(<i>)?' + LOW, lambda m: m.group(1) + ('' if m.group(2) and m.group(3) else (m.group(2) or '') + (m.group(3) or '')), s)
    return re.sub(r'\s*\n\s*', ' ', s)
def balance(t):
    # italics within one page: a closing tag with none open gets an opening tag at the start, an open tag a closing tag at the end
    depth = 0; lead = 0
    for m in re.finditer(r'</?i>', t):
        if m.group(0) == '<i>': depth += 1
        elif depth: depth -= 1
        else: lead += 1
    return '<i>' * lead + t + '</i>' * depth
def pages():
    A = json.load(open(os.path.join(ROOT, 'texts', TID, 'OFF73.json')))['pages']
    B = json.load(open(os.path.join(ROOT, 'texts', TID, 'OFF73B.json')))['pages']
    out = []
    for p in A:
        out.append(('OFF73', p))
        if p['scan'] == 236: out.extend(('OFF73B', q) for q in B)
    return out
secs, titles, cur = [], {}, None
book = chap = 0; mode = None; misprint = []
for vol, p in pages():
    if p.get('kind') not in ('text', 'dedication', 'preface', 'contents'): continue
    s = int(p['scan']); printed = (p.get('page') or '').strip(); body = p.get('body', '')
    lines = body.rstrip().split('\n'); norm = lambda x: re.sub(r'<[^>]+>|\s', '', x).replace('ſ', 's')
    if len(lines) > 1 and p.get('catch') and norm(lines[-1]) == norm(p['catch']): body = '\n'.join(lines[:-1])
    segs = re.split(r'<<(DEDICATIO|PRAEFATIO|ELENCHUS|LIBER|CAPUT|§)(?: (\d+))?>>\n?', body)
    chunks = [(None, None, segs[0])] + [(segs[i], int(segs[i + 1]) if segs[i + 1] else None, segs[i + 2]) for i in range(1, len(segs), 3)]
    for k, (kind, n, raw) in enumerate(chunks):
        if kind in ('DEDICATIO', 'PRAEFATIO'):
            mode = kind; uid = 'Ded' if kind == 'DEDICATIO' else 'Praef'
            cur = {'id': uid, 'div': uid, 'book': 0, 'chap': 0, 'para': 0, 'kind': 'front', 'raw': [], 'pages': []}; secs.append(cur)
        elif kind == 'ELENCHUS': mode = 'ELENCHUS'; cur = None
        elif kind == 'LIBER':
            mode = 'TEXT'; book = n; chap = 0
            # the author and title lines over the book heading belong to it
            head = {'id': '%s.0.0' % ROMB[book], 'div': ROMB[book], 'book': book, 'chap': 0, 'para': 0, 'kind': 'heading', 'raw': [], 'pages': []}
            if k == 1:
                # the author and title lines over the book heading belong to it; text before them ends the last § of the book before
                pre = chunks[0][2]; i = pre.find('SAMUELIS')
                if i > 0 and cur is not None:
                    if not cur['pages'] or (cur['pages'][-1]['vol'], cur['pages'][-1]['scan']) != (vol, s):
                        if cur['raw']: cur['raw'].append(('pb', vol, s, printed))
                        cur['pages'].append({'vol': vol, 'scan': s, 'printed': printed})
                    cur['raw'].append(('t', pre[:i].rstrip('\n'), vol, s))
                raw = pre[max(i, 0):] + raw
            cur = head; secs.append(cur)
        elif kind == 'CAPUT':
            chap = n; cnt = 0
            cur = {'id': '%s.%d.0' % (ROMB[book], chap), 'div': ROMB[book], 'book': book, 'chap': chap, 'para': 0, 'kind': 'heading', 'raw': [], 'pages': []}; secs.append(cur)
        elif kind == '§':
            if cur is not None and cur['kind'] == 'section' and k == 1 and not segs[0].strip() and n == cur['printed']: pass   # repeated at the top of a page
            else:
                cnt = sum(1 for x in secs if x['kind'] == 'section' and x['book'] == book and x['chap'] == chap) + 1
                if n != cnt: misprint.append('%s.%d: § %d printed %d (%s %d, p. %s)' % (ROMB[book], chap, cnt, n, vol, s, printed))
                cur = {'id': '%s.%d.%d' % (ROMB[book], chap, cnt), 'div': ROMB[book], 'book': book, 'chap': chap, 'para': cnt, 'printed': n,
                       'kind': 'section', 'raw': [], 'pages': []}; secs.append(cur)
        if kind is None and k == 0 and len(chunks) > 1 and chunks[1][0] == 'LIBER': continue   # taken by the book heading
        if cur is None or mode == 'ELENCHUS' or not raw.strip(): continue
        if not cur['pages'] or (cur['pages'][-1]['vol'], cur['pages'][-1]['scan']) != (vol, s):
            if cur['raw']: cur['raw'].append(('pb', vol, s, printed))
            cur['pages'].append({'vol': vol, 'scan': s, 'printed': printed})
        cur['raw'].append(('t', raw.rstrip('\n'), vol, s))
ids = [x['id'] for x in secs]
dup = sorted({i for i in ids if ids.count(i) > 1})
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
            w = re.match(r'(<i>)?([\wàâçéèêëîïôûùüæœ̃]+)(.*)', t.lstrip(), re.S)
            if w and w.group(2)[:1].islower():
                # a word in italics broken over the page: the italics close before the page break and open again after it
                ital = bool(m.group(2) and w.group(1))
                out = out[:m.start(1) + 1] + w.group(2) + ('</i> \x00%d\x00 <i>' if ital else ' \x00%d\x00 ') % k + w.group(3).lstrip(); continue
            out = out.rstrip() + ' \x00%d\x00 ' % k
        out += t if out.endswith(' ') or not out else ' ' + t
    out = re.sub(r'\s+', ' ', out).strip()
    x['html'] = re.sub(r'<i></i>', '', re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out))
    x['notes'] = []
    if x['kind'] == 'heading':
        plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<span class="pb"[^>]*>.*?</span>', '', x['html']))).strip()
        titles[x['div'] if not x['chap'] else '%s.%d' % (x['div'], x['chap'])] = plain
# the fields as the viewer rebuilds them (tools/check_edition.js): book = the division, chap and para as strings, page links
LINK = {'OFF73': 'https://archive.org/details/bub_gb_ogpvvNQzwfwC/page/n{leaf}/mode/1up', 'OFF73B': 'https://www.digitale-sammlungen.de/en/view/bsb11706778?page={scan}'}
for x in secs:
    x['book'] = x.pop('div'); x['chap'] = str(x['chap']); x['para'] = str(x['para']); x['margin'] = ''; x['citedBy'] = []
    for p in x['pages']:
        if p['vol'] == 'OFF73': p['leaf'] = p['scan'] - 1
        p['z'] = LINK[p['vol']].format(leaf=p.get('leaf'), scan=p['scan'])
json.dump({'sections': secs, 'rows': [], 'titles': titles, 'misprints': misprint}, open(OUT, 'w'), ensure_ascii=False, indent=1)
import collections
print(len(secs), 'units', dict(collections.Counter(x['kind'] for x in secs)), 'chapters', len([x for x in secs if x['kind'] == 'heading' and x['chap'] != '0']),
      'duplicates', dup[:10])
print('misprinted § numbers:', len(misprint)); [print(' ', m) for m in misprint]
