# pdp_data.py <out data.json>: Burlamaqui, Principes du droit politique (Amsterdam: Chatelain 1751, 2 vols), from the page
# transcriptions (texts/burlamaqui-droit-politique-1751/PDP51T1.json, PDP51T2.json; MDZ bsb10040032/33) to a working-edition
# data.json for tools/convert_burlamaqui_droit_politique_1751.py.
#  - Units: P<part>.0.0 (a Part's heading and description), P<part>.<chap>.0 (a chapter's heading and title), P<part>.<chap>.<n>
#    (§ n of the chapter, numbered "§. I." in the print). Parts I-III are in tome I, Part IV in tome II.
#  - Markers in the transcription: <<PART n>>, <<CHAP n>>, <<§ n>>. A § marker repeated at the top of the next page continues
#    the §.
#  - Reading text: long s as s, line-end hyphens joined (also over a page break), italics kept, catchwords dropped, page
#    breaks as <span class="pb">; the printed "§. XIV." stays in the text.
#  - pages: vol (T1, T2), scan (MDZ canvas), printed page.
import sys, os, re, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
OUT = sys.argv[1]
TID = 'burlamaqui-droit-politique-1751'
PB = '<span class="pb" data-pg="%s:%d"> %s p. %s </span>'
def esc(s):
    parts = re.split(r'(</?i>)', s)
    return ''.join(p if p in ('<i>', '</i>') else html.escape(p, quote=False) for p in parts)
def reading(s):
    s = s.replace('ſ', 's')
    s = re.sub(r'</i>(\s*)\n(\s*)<i>', ' ', s)
    s = re.sub(r'(\w)-(</i>)?\n(<i>)?(?=[a-zàâçéèêëîïôûùüæœ])', lambda m: m.group(1) + ('' if m.group(2) and m.group(3) else (m.group(2) or '') + (m.group(3) or '')), s)
    return re.sub(r'\s*\n\s*', ' ', s)
secs, titles, cur = [], {}, None
CALL = {('T1', 113, '(5)'): '(2)'}   # the print marks the note (5) and its call (2) (t. I p. 107, § 31)
part = chap = 0
for vol in ('T1', 'T2'):
    P = json.load(open(os.path.join(ROOT, 'texts', TID, 'PDP51%s.json' % vol)))['pages']
    for p in P:
        if p.get('kind') not in ('text',): continue
        s = int(p['scan']); printed = (p.get('page') or '').strip(); body = p.get('body', '')
        lines = body.rstrip().split('\n'); norm = lambda x: re.sub(r'<[^>]+>|\s', '', x).replace('ſ', 's')
        if len(lines) > 1 and p.get('catch') and norm(lines[-1]) == norm(p['catch']): body = '\n'.join(lines[:-1])
        # the half-title over the first page of a Part ("PRINCIPES / DU DROIT POLITIQUE.") is not part of the text
        body = re.sub(r'^\s*(?:<i>)?PRINCIPES(?:</i>)?\s*\n\s*DU DROIT POLITIQUE\.?\s*\n(?=<<PART)', '', body)
        segs = re.split(r'<<(PART|CHAP|§) (\d+)>>\n?', body)
        chunks = [(None, None, segs[0])] + [(segs[i], int(segs[i + 1]), segs[i + 2]) for i in range(1, len(segs), 3)]
        for k, (kind, n, raw) in enumerate(chunks):
            if kind == 'PART':
                part = n; chap = 0
                cur = {'id': 'P%d.0.0' % part, 'part': part, 'chap': 0, 'para': 0, 'kind': 'heading', 'raw': [], 'pages': [], 'notes': []}; secs.append(cur)
            elif kind == 'CHAP':
                chap = n
                cur = {'id': 'P%d.%s.0' % (part, chap), 'part': part, 'chap': chap, 'para': 0, 'kind': 'heading', 'raw': [], 'pages': [], 'notes': []}; secs.append(cur)
            elif kind == '§':
                if cur is not None and cur['kind'] == 'section' and cur['para'] == n and k == 1 and not segs[0].strip(): pass   # repeated at the top of a page
                else:
                    if n == 1 and cur is not None and cur['kind'] == 'section' and cur['para'] > 2:
                        # the numbering restarts inside a chapter under an italic subheading ("De la Neutralité.", Part IV
                        # ch. VIII): a sub-chapter <chap>bis with the subheading as its heading unit
                        chap = '%sbis' % chap
                        prev = cur['raw'][-1][1] if cur['raw'] and cur['raw'][-1][0] == 't' else ''
                        m = re.search(r'\n\s*(<i>[^\n]*</i>)\s*$', prev)
                        head = {'id': 'P%d.%s.0' % (part, chap), 'part': part, 'chap': chap, 'para': 0, 'kind': 'heading', 'raw': [], 'pages': [dict(cur['pages'][-1])], 'notes': []}
                        if m:
                            cur['raw'][-1] = ('t', prev[:m.start()]) + tuple(cur['raw'][-1][2:]); head['raw'].append(('t', m.group(1), vol, s))
                        secs.append(head)
                    cur = {'id': 'P%d.%s.%d' % (part, chap, n), 'part': part, 'chap': chap, 'para': n, 'kind': 'section', 'raw': [], 'pages': [], 'notes': []}; secs.append(cur)
            if cur is None or not raw.strip(): continue
            if not cur['pages'] or (cur['pages'][-1]['vol'], cur['pages'][-1]['scan']) != (vol, s):
                if cur['raw']: cur['raw'].append(('pb', vol, s, printed))
                cur['pages'].append({'vol': vol, 'scan': s, 'printed': printed})
            cur['raw'].append(('t', raw.rstrip('\n'), vol, s))
        # footnotes: to the unit that calls them on this page; a note continued from the page before joins its note
        for nt in p.get('notes') or []:
            mk = (nt.get('mark') or '').strip(); tx = nt.get('text', '')
            if mk == 'cont':
                last_ = next((x for x in reversed(secs) if x['notes']), None)
                if last_: last_['notes'][-1]['raw'] += '\n' + tx
                continue
            host = None; bare = re.sub(r'[()\s]', '', CALL.get((vol, s, mk), mk))
            for x in reversed(secs):
                txt = ''.join(r[1] for r in x['raw'] if r[0] == 't' and r[2:] == (vol, s))
                if mk and (mk in txt or (bare and re.search(r'\(\s*%s\s*\)|%s' % (re.escape(bare), re.escape(mk)), txt))): host = x; break
            if host is None: host = cur; print('note without a call on its page', vol, s, repr(mk))
            host['notes'].append({'mark': mk, 'raw': tx})
ids = [x['id'] for x in secs]
dup = sorted({i for i in ids if ids.count(i) > 1})
for x in secs:
    out = ''; pbs = []
    for r in x.pop('raw'):
        if r[0] == 'pb':
            pbs.append(PB % (r[1], r[2], r[1], r[3]))
            if re.search(r'(\w)-\s*(</i>)?\s*$', out): x['_hold'] = len(pbs) - 1
            else: out = out.rstrip() + ' \x00%d\x00 ' % (len(pbs) - 1)
            continue
        t = esc(reading(r[1]))
        while t.count('<i>') > t.count('</i>'): t += '</i>'
        while t.count('</i>') > t.count('<i>'): t = '<i>' + t
        if '_hold' in x:
            k = x.pop('_hold'); m = re.search(r'(\w)-\s*(</i>)?\s*$', out)
            w = re.match(r'(<i>)?([\wàâçéèêëîïôûùüæœ]+)(.*)', t.lstrip(), re.S)
            if w and w.group(2)[:1].islower():
                out = out[:m.start(1) + 1] + w.group(2) + ' \x00%d\x00 ' % k + w.group(3).lstrip(); continue
            out = out.rstrip() + ' \x00%d\x00 ' % k
        out += t if out.endswith(' ') or not out else ' ' + t
    out = re.sub(r'\s+', ' ', out).strip()
    x['html'] = re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out)
    x['notes'] = [{'mark': n['mark'], 'html': re.sub(r'\s+', ' ', esc(reading(n['raw']))).strip()} for n in x['notes']]
    if x['kind'] == 'heading':
        plain = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<span class="pb"[^>]*>.*?</span>', '', x['html']))).strip()   # titles are plain text
        titles['P%d' % x['part'] if not x['chap'] else 'P%d.%s' % (x['part'], x['chap'])] = plain
json.dump({'sections': secs, 'rows': [], 'titles': titles}, open(OUT, 'w'), ensure_ascii=False, indent=1)
import collections
print(len(secs), 'units', dict(collections.Counter(x['kind'] for x in secs)), 'parts', sorted({x['part'] for x in secs}),
      'chapters', len([x for x in secs if x['kind'] == 'heading' and x['chap']]), 'duplicates', dup[:10])
