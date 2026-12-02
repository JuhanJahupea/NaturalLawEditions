# jg_data.py <out data.json>: Wolff, Jus gentium methodo scientifica pertractatum (Halle 1749), from the page transcriptions
# (texts/wolff-jus-gentium-1749/JG.json, the Google Books copy, scans 28-876; the Praefatio from WJG_praef_prol.json, the MDZ copy
# bsb10008059) to a working-edition data.json for tools/convert_wolff_jus_gentium_1749.py:
#  - Praef.1: the Praefatio, one unit (MDZ scans 17-26, unnumbered pages);
#  - Prol.1 ... Prol.26: the Prolegomena; JG.27 ... JG.1068: chapters I-IX (chapter ranges from skeleton/wolff-jus-gentium-1749.json).
#    The print has § 392 twice and no § 393: the second 392 is JG.392bis. A § marker repeated at the top of the next page (a
#    heading printed at the foot of a page) continues the section.
#  - the printed heading "§. n." is dropped where the transcription has it (the viewer shows the number).
#  - margin: Wolff's marginal summary of the §. Reading text: long s as s, line-end hyphens joined, italics kept, running heads and
#    catchwords dropped, page breaks as <span class="pb">.
#  - Wolff's references to this work, "(§. 23.)", "(§. 23. 25.)", are links (<a class="xr">); a parenthesis that names another
#    work ("part. 1. Jur. nat.", "Phil. pract. univ.", ...) keeps its numbers as text.
#  - pages: scan (Google PDF page), printed page, and mdz (the scan of the same printed page in the MDZ copy, from its IIIF labels).
import sys, os, re, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
P = {int(p['scan']): p for p in json.load(open(os.path.join(ROOT, 'texts', 'wolff-jus-gentium-1749', 'JG.json')))['pages']}
W = json.load(open(os.path.join(ROOT, 'texts', 'wolff-jus-gentium-1749', 'WJG_praef_prol.json')))
SK = json.load(open(os.path.join(ROOT, 'skeleton', 'wolff-jus-gentium-1749.json')))['nodes']
MDZ = {}
mf = os.path.join(WORK, 'mdz_jg_manifest.json')   # https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb10008059/manifest
if os.path.exists(mf):
    for i, c in enumerate(json.load(open(mf))['sequences'][0]['canvases'], 1):
        m = re.match(r'(\d+) \(', c.get('label', ''))
        if m: MDZ.setdefault(m.group(1), i)
CH = [(n['id'], n['label']) for n in SK if n['level'] == 2]
FIRST = {}
for n in SK:
    if n['level'] == 3: FIRST.setdefault(n['parent'], int(re.sub(r'\D', '', n['id'])))
STARTS = sorted((FIRST[k], k) for k, _ in CH)
def chap_of(n): return [k for f, k in STARTS if f <= n][-1]
TITLES = {('Prol' if k == 'Prol' else 'JG.' + k): ('Prolegomena' if k == 'Prol' else t) for k, t in CH}

def esc(s):
    parts = re.split(r'(</?i>)', s)
    return ''.join(p if p in ('<i>', '</i>') else html.escape(p) for p in parts)
def reading(s):
    s = s.replace('ſ', 's')
    s = re.sub(r'</i>(\s*)\n(\s*)<i>', ' ', s)                   # italics split over a line break
    s = re.sub(r'(\w)-(</i>)?\n(<i>)?(?=[a-zæœ])', lambda m: m.group(1) + ('' if m.group(2) and m.group(3) else (m.group(2) or '') + (m.group(3) or '')), s)
    return re.sub(r'\s*\n\s*', ' ', s)
OTHER = re.compile(r'part\.|Jur\.|Phil\.|Philos\.|Ontol\.|Cosmol\.|Psych|Theol\.|Log\.|Logic|Instit|Disc\.|Oecon|Polit|Eth\.|Mor\.|Not\.|Element|Mathes|Physic|Jus nat|Juris nat', re.I)
def links(h, max_n):
    """Wolff's references inside parentheses to §§ of this work -> <a class="xr" href="#ID">n</a>."""
    def par(m):
        inner = m.group(1)
        if '§' not in inner or OTHER.search(inner): return m.group(0)
        out = re.sub(r'(?<![\w.])(\d{1,4})(?=\s*\.)', lambda k: ('<a class="xr" href="#%s">%s</a>' % (uid(int(k.group(1))), k.group(1)) if 1 <= int(k.group(1)) <= max_n else k.group(1)), inner)
        return '(' + out + ')'
    return re.sub(r'\(([^()<]*)\)', par, h)
def uid(n): return ('Prol.%d' % n) if n <= 26 else ('JG.%d' % n)

PB = '<span class="pb" data-pg="%d"> p. %s </span>'
def pg(scan, printed):
    d = {'scan': scan, 'printed': printed}
    if printed and printed in MDZ: d['mdz'] = MDZ[printed]
    return d

# the Praefatio (MDZ copy)
U = W['pages'] if 'pages' in W else W['units']
pr = next(u for u in U if u['id'] == 'WJG.Praef')
secs = [{'id': 'Praef.1', 'div': 'Praef', 'chap': 0, 'para': 0, 'kind': 'front', 'margin': '', 'notes': [], 'citedBy': [],
         'html': esc(reading(pr['text'])), 'pages': [dict({'scan': int(p.split(':s')[1]), 'printed': '', 'vol': 'MDZ', 'mdz': int(p.split(':s')[1])}) for p in pr['pages'] if ':s' in p]}]

cur = None; seen = set(); last_marker = None
for s in sorted(P):
    p = P[s]; body = p['body']
    printed = (p.get('page') or '').strip() or str(s - 27)
    lines = body.rstrip().split('\n'); norm = lambda x: re.sub(r'<[^>]+>|\s', '', x).replace('ſ', 's')
    if len(lines) > 1 and p.get('catch') and norm(lines[-1]) == norm(p['catch']): body = '\n'.join(lines[:-1])
    # the printed heading "§. 909." stands before or after its marker in 148 places, and is missing in the rest: drop it (the
    # viewer shows the number)
    body = re.sub(r'\n*§\.?\s*(\d+)\.\s*\n+(<<§ \1>>)', r'\n\2', body)
    body = re.sub(r'(<<§ (\d+)>>)\n?§\.?\s*\2\.\s*', r'\1\n', body)
    # the heading at the foot of a page (after a signature mark, "R 3  §. 172.") whose § begins on the next page, and the
    # heading repeated at the top of a page for the § begun at the foot of the page before
    nb = P.get(s + 1, {}).get('body', '')
    m1 = re.match(r'\s*(?:§\.?\s*\d+\.\s*\n+)?<<§ (\d+)>>', nb) or re.match(r'\s*§\.?\s*(\d+)\.\s*\n', nb)
    if m1: body = re.sub(r'\n+(?:[A-Z][a-z]?\s*\d?\s+)?§\.?\s*%s\.\s*$' % m1.group(1), '', body.rstrip())
    if cur is not None: body = re.sub(r'^\s*§\.?\s*%d\.\s*\n' % cur['para'], '', body)
    segs = re.split(r'<<§ (\d+)>>\n?', body)
    chunks = [(None, segs[0])] + [(int(segs[i]), segs[i + 1]) for i in range(1, len(segs), 2)]
    for k, (n, raw) in enumerate(chunks):
        if n is not None:
            cont = cur is not None and n == cur['para'] and k == 1 and not segs[0].strip() and last_marker == s - 1
            if not cont:
                i = uid(n) if uid(n) not in seen else uid(n) + 'bis'
                seen.add(i); c = chap_of(n)
                cur = {'id': i, 'div': 'Prol' if n <= 26 else 'JG', 'chap': 0 if n <= 26 else c, 'para': n, 'kind': 'section', 'margin': '',
                       'raw': [], 'notes': [], 'pages': [], 'citedBy': []}
                secs.append(cur)
            last_marker = s
        if cur is None or not raw.strip(): continue
        if not cur['pages'] or cur['pages'][-1]['scan'] != s:
            if cur['raw']: cur['raw'].append(('pb', s, printed))
            cur['pages'].append(pg(s, printed))
        cur['raw'].append(('t', raw.rstrip('\n'), s))
    # marginal summaries: by the § they stand beside; an entry with no § continues the summary before it
    for m in p.get('margin') or []:
        if not isinstance(m, dict): continue
        t = re.sub(r'\s+', ' ', re.sub(r'</?i>', '', reading(m.get('text', '')))).strip()
        mm = re.match(r'§\.?\s*(\d+)', m.get('para', '') or '')
        tgt = None
        if mm:
            n = int(mm.group(1)); cand = [x for x in secs if x.get('para') == n and x['div'] != 'Praef']
            tgt = next((x for x in reversed(cand) if any(q['scan'] == s for q in x['pages'])), cand[-1] if cand else None)
        else:
            tgt = next((x for x in reversed(secs) if x['margin']), None)
        if tgt is not None: tgt['margin'] = (tgt['margin'] + ' ' + t).strip()

for x in secs:
    if x['id'] == 'Praef.1': continue
    out = ''; pbs = []
    for r in x.pop('raw'):
        if r[0] == 'pb':
            pbs.append(PB % (r[1], r[2]))
            m = re.search(r'(\w)-\s*(</i>)?\s*$', out)
            if m: x['_hold'] = len(pbs) - 1
            else: out = out.rstrip() + ' \x00%d\x00 ' % (len(pbs) - 1)
            continue
        t = esc(reading(r[1]))
        # italics left open (or closed without opening) at a page's edge in the transcription
        while t.count('<i>') > t.count('</i>'): t += '</i>'
        while t.count('</i>') > t.count('<i>'): t = '<i>' + t
        if '_hold' in x:
            k = x.pop('_hold'); m = re.search(r'(\w)-\s*(</i>)?\s*$', out)
            w = re.match(r'(<i>)?([\wæœ]+)(.*)', t.lstrip(), re.S)
            if w and w.group(2)[:1].islower():
                out = out[:m.start(1) + 1] + w.group(2) + ' \x00%d\x00 ' % k + w.group(3).lstrip(); continue
            out = out.rstrip() + ' \x00%d\x00 ' % k
        out += t if out.endswith(' ') or not out else ' ' + t
    out = re.sub(r'\s+', ' ', out).strip()
    out = links(out, 1068)
    x['html'] = re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out)
json.dump({'sections': secs, 'rows': [], 'titles': TITLES}, open(OUT, 'w'), ensure_ascii=False, indent=1)
nx = sum(x['html'].count('class="xr"') for x in secs)
print(len(secs), 'units;', sum(1 for x in secs if x['margin']), 'with a margin;', nx, 'links;', sum(len(x['html']) for x in secs), 'chars;',
      'mdz pages', sum(1 for x in secs for q in x['pages'] if 'mdz' in q), 'of', sum(len(x['pages']) for x in secs))
