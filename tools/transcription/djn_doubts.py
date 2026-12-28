# djn_doubts.py: the places of Pufendorf, De jure naturae et gentium (Amsterdam 1688) whose reading is still in doubt, for a
# reading of the page images of three prints side by side: Amsterdam 1688 (the base, the DLI scan at 600 ppi), Lund 1672
# (archive.org samuelispufendor1672pufe) and Frankfurt 1706 (archive.org bub_gb_eLx22JS4RcAC). Run with python3 -I.
#   batch   the items and their images: work/djng/doubts/in/d1.txt (the 17 marks of doubt left in the text), d2.txt (the 11
#           readings applied with a doubt in the reader's note, and the 14 στ ligatures the builder settled alone), the images
#           work/djng/doubts/img/<key>.jpg (the three prints stacked, labelled) and work/djng/doubts/jobs.json (Claude Opus, two
#           tasks; prompt tools/transcription/DOUBTS_CHECK_PROMPT_DJN.md; outputs work/djng/doubts/out_1.json, out_2.json).
# Places: in 1688 the line of the page file that holds the place, found on the page image by the row profile of the type area
# (as tools/transcription/djn_slipcheck.py does); in 1672 and 1706 the letter of the 1688 text nearest before the place carried
# over the alignment of the two texts (tools/transcription/djn_1672.py: letters only, anchors of 10, 7 and 5 letters), and the
# OCR line that holds it. The 1672 and 1706 page images are downloaded from archive.org (work/djng/collate/img1672, img1706).
import ast, bisect, glob, json, os, re, sys, unicodedata, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import djn_1672 as C
ED = 'pufendorf-de-jure-naturae-1688'
W = os.path.join(WORK, 'djng'); OUT = os.path.join(W, 'doubts')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'DOUBTS_CHECK_PROMPT_DJN.md')
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'djn_data.py')).read()
SETTLE = ast.literal_eval(re.search(r'^SETTLE = (\[.*?^\])', SRC, re.S | re.M).group(1))
SLIPS = ast.literal_eval(re.search(r'^SLIPS = (\[.*?^\])', SRC, re.S | re.M).group(1))
TEXT = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']
DOUBTFUL = [   # (scan, settled reading as in SETTLE, what is in doubt): the readings applied with a doubt (OPEN_PROBLEMS)
    (98, 'ταῖς', 'the abbreviation read as ταῖς (the mark over τ), not τῶν'),
    (148, 'extrinſecæ', 'the final æ, partly blotted'),
    (259, '28', 'the first figure, barely inked (2?)'),
    (261, '15', 'the first figure, very faint (1?)'),
    (405, 'πλεονεξίας', 'the final ς: a joined tail, or a stray comma'),
    (479, 'l. 2. c. 15.', 'the faint figure after l. (2, or 7?)'),
    (648, '1585', 'the third figure, broken (8, or 6?)'),
    (650, 'fidæ', 'the italic ending: æ, a or e'),
    (892, 'l . cap. 6.', 'whether a figure is printed after l.'),
    (950, 'tranſmittere', 'a grave accent over the final e, or a speck'),
    (1004, 'terfugerè, aut', 'a grave accent over the final e, or a speck'),
]
LIG = 'the στ ligature, transcribed as ς'


def nfc(x): return unicodedata.normalize('NFC', x)


# --- the 1688 page files and their line bands (as djn_slipcheck.py)
PAGES = {}
for f in sorted(glob.glob(os.path.join(W, 'tr', 'DJN88', 's*.json'))):
    p = json.load(open(f)); s = int(p['scan']); body = p.get('body', '')
    lines = body.rstrip().split('\n')
    if len(lines) > 1 and p.get('catch') and re.sub(r'<[^>]+>|[\s\-]', '', lines[-1]).replace('ſ', 's') == re.sub(r'<[^>]+>|[\s\-]', '', p['catch']).replace('ſ', 's'):
        lines = lines[:-1]
    PAGES[s] = {'body': body, 'lines': lines, 'head': bool(p.get('head') or p.get('page'))}
_mode = None
for s in sorted(PAGES):
    summ = []
    for li, ln in enumerate(PAGES[s]['lines']):
        m = re.match(r'\s*<<([A-Z§]+)', ln)
        if m: _mode = 'SUM' if m.group(1) == 'SUMMARIUM' else 'X'; continue
        if _mode == 'SUM' and ln.strip(): summ.append(li)
    PAGES[s]['summ'] = summ


def lines_of(a, box):
    import numpy as np
    x0, y0, x1, y1 = box; row = (a[:, x0:x1] < 128).sum(1).astype(float)
    sm = np.convolve(row, np.ones(15) / 15, mode='same'); thr = 0.2 * np.percentile(sm[y0:y1], 90)
    mins = [r for r in range(y0 + 20, y1 - 20) if sm[r] < thr and sm[r] == sm[max(0, r - 30):r + 31].min()]
    cuts = [y0 - 10]
    for m in mins:
        if m - cuts[-1] > 50: cuts.append(m)
    cuts.append(y1 + 10)
    return list(zip(cuts, cuts[1:]))


def band(s, li):
    lines = PAGES[s]['lines']; k = sum(1 for x in lines[:li + 1] if not re.match(r'\s*<<.*>>\s*$', x))
    sm = [x for x in PAGES[s]['summ'] if x < li]
    if li not in PAGES[s]['summ']: k -= len(sm) - (len(sm) + 1) // 2
    return k if PAGES[s]['head'] else k - 1


_DOC = {}
def crop88(s, li, width=1300):
    import numpy as np, pymupdf
    from PIL import Image
    if 'doc' not in _DOC:
        _DOC['doc'] = pymupdf.open(os.path.join(W, 'ia', 'in.ernet.dli.2015.88506', 'dli88506.pdf'))
        _DOC['clips'] = json.load(open(os.path.join(W, 'img', 'clips.json')))
    page = _DOC['doc'][s]; pix = pymupdf.Pixmap(_DOC['doc'], page.get_images()[0][0])
    if pix.n != 1: pix = pymupdf.Pixmap(pymupdf.csGRAY, pix)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    box = _DOC['clips'][str(s)]['box']; L = lines_of(a, box)
    nprint = sum(1 for x in PAGES[s]['lines'] if not re.match(r'\s*<<.*>>\s*$', x)) + (1 if PAGES[s]['head'] else 0)
    nprint -= len(PAGES[s]['summ']) - (len(PAGES[s]['summ']) + 1) // 2
    span = 3 if abs(nprint - len(L)) > 1 else 2
    i = min(max(0, band(s, li)), len(L) - 1)
    lo, hi = L[max(0, i - span)][0], L[min(len(L) - 1, i + span)][1]
    c = Image.fromarray(a[max(0, lo - 10):hi + 10, max(0, box[0] - 30):box[2] + 30])
    if c.width > width: c = c.resize((width, int(c.height * width / c.width)), Image.LANCZOS)
    return c, span


def squeeze(x): return C.fold(re.sub(r'<[^>]+>|\[[^\]]*\?\]', '', x))[0]


def unit_place(scan, needle, ctx):
    """the unit and offset of `needle` in the units printed on the page `scan`; ctx (folded letters before the place) picks one"""
    cands = []; needle = re.sub(r'<[^>]+>', '', needle).replace('ſ', 's').strip()
    pat = r'\s*'.join(re.escape(c) for c in needle if not c.isspace())   # the text spaces stops as the edition does
    for u in TEXT:
        if not any(p['scan'] == scan for p in u.get('pages', [])): continue
        for m in re.finditer(pat, u['text']): cands.append((u['id'], m.start(), squeeze(u['text'][max(0, m.start() - 200):m.start()]), m.end() - m.start()))
    if not cands: return None
    def sc(c): return max((k for k in range(1, min(40, len(ctx), len(c[2])) + 1) if c[2][-k:] == ctx[-k:]), default=0)
    return max(cands, key=sc)[1:2] and (max(cands, key=sc)[0], max(cands, key=sc)[1], max(cands, key=sc)[3])


def items():
    out = []
    # the marks of doubt left in the text
    for u in TEXT:
        for m in re.finditer(r'\[[^\]\s]{0,6}\?\]', u['text']):
            pos = m.start(); scan = u['pages'][0]['scan']
            for off, vol, sc, pr in u.get('pb', []):
                if off <= pos: scan = sc
            ctx = squeeze(u['text'][max(0, pos - 200):pos]); body = PAGES[scan]['body']
            best = None
            for mm in re.finditer(re.escape(m.group()), body):
                bc = squeeze(body[max(0, mm.start() - 200):mm.start()])
                k = max((k for k in range(1, min(40, len(ctx), len(bc)) + 1) if bc[-k:] == ctx[-k:]), default=0)
                if not best or k > best[0]: best = (k, mm.start())
            li = body[:best[1]].count('\n') if best else None
            out.append({'kind': 'doubt', 'unit': u['id'], 'pos': pos, 'scan': scan, 'line': li, 'reading': m.group(),
                        'context': u['text'][max(0, pos - 70):pos] + '⟦' + m.group() + '⟧' + u['text'][m.end():m.end() + 50],
                        'question': 'The transcriber could not read this (%s). What does 1688 print here?' % m.group()})
    for kind, rows in (('reading', [(s, old, new, why) for s, old, new, why in SETTLE + SLIPS for (ds, dn, dq) in DOUBTFUL if s == ds and dn in new]),
                       ('ligature', [x for x in SLIPS if x[3] == LIG])):
        for s, old, new, why in rows:
            body = PAGES[s]['body']; k = body.index(old); li = body[:k].count('\n')
            ctx = squeeze(body[max(0, k - 200):k]); pl = unit_place(s, new, ctx)
            q = next((dq for ds, dn, dq in DOUBTFUL if ds == s and dn in new), None)
            uid, pos, ln = pl if pl else (None, None, 0)
            t = next((x['text'] for x in TEXT if x['id'] == uid), '')
            out.append({'kind': kind, 'unit': uid, 'pos': pos, 'scan': s, 'line': li, 'reading': new, 'old': old,
                        'context': (t[max(0, pos - 70):pos] + '⟦' + t[pos:pos + ln] + '⟧' + t[pos + ln:pos + ln + 50]) if pl else new,
                        'question': ('Applied with a doubt: %s. Is "%s" what 1688 prints?' % (q, new.strip())) if kind == 'reading' else
                                    ('The transcription had ς; the text now reads "%s". Does 1688 print the στ ligature here, or σ (ς)?' % new.strip())})
    return out


def batch():
    from PIL import Image
    os.makedirs(os.path.join(OUT, 'img'), exist_ok=True); os.makedirs(os.path.join(OUT, 'in'), exist_ok=True)
    for f in glob.glob(os.path.join(OUT, 'img', '*.jpg')): os.remove(f)
    IT = items()
    A, PA, U = C.units88(); idx = {u['id']: k for k, u in enumerate(U)}
    starts = {}
    for n, (k, c) in enumerate(PA):
        starts.setdefault(k, []).append((c, n))
    other = {}
    for year in ('1672', '1706'):
        B, PB, D = C.stream(year); cache = os.path.join(OUT, 'align_%s.json' % year)
        key = [len(A), len(B), zlib.crc32(A.encode()), zlib.crc32(B.encode())]
        got = json.load(open(cache)) if os.path.exists(cache) else None
        blocks = got['blocks'] if got and got['key'] == key else C.align(A, B)
        json.dump({'key': key, 'blocks': blocks}, open(cache, 'w'))
        other[year] = (PB, blocks, [b[0] for b in blocks])
        print(year, 'aligned:', len(blocks), 'blocks')
    rows = {'d1': [], 'd2': []}; keys = []
    for q, it in enumerate(IT, 1):
        key = 'D%02d' % q; it['key'] = key
        parts = []; im, span = crop88(it['scan'], it['line'])
        parts.append(('Amsterdam 1688 (the base), scan %d, the place on the middle line or near it' % it['scan'], im))
        where = {}; notes = []
        if it['unit'] in idx and it['pos'] is not None:
            L = starts[idx[it['unit']]]; n = L[max(0, bisect.bisect_right([c for c, _ in L], it['pos']) - 1)][1]
            for year in ('1672', '1706'):
                PB, blocks, bi = other[year]; x = max(0, bisect.bisect_right(bi, n) - 1); i, j, m = blocks[x]
                inside = i <= n < i + m; jj = j + (n - i) if inside else j + m - 1   # in a gap: the last letter matched before it
                name = 'Lund 1672' if year == '1672' else 'Frankfurt 1706'
                if not inside and x == len(blocks) - 1:
                    notes.append('%s: not shown (the scan of this print, archive.org %s, stops before this place)' % (name, C.IA[year])); continue
                if not inside:   # in a gap of the alignment: where the print has about as many letters there, the place by proportion
                    ga, gb = blocks[x + 1][0] - (i + m), blocks[x + 1][1] - (j + m)
                    if ga > 60 and gb < 0.5 * ga:
                        notes.append('%s: not shown (the place stands in a passage of 1688 that the OCR of this print does not have; '
                                     'for 1672 most such passages are additions of 1684)' % name); continue
                    jj = j + m + int((n - i - m) * gb / max(1, ga))
                leaf, line, _ = PB[min(max(0, jj), len(PB) - 1)]
                where[year] = (leaf, line, inside)
                parts.append(('%s, leaf n%d (archive.org %s)%s' % (name, leaf, C.IA[year], '' if inside else ', near the place (the OCR differs there)'),
                              C.crop_lines(year, leaf, line - 2, line + 2)))
        fn = os.path.join(OUT, 'img', key + '.jpg'); C.stack(parts, fn)
        tr = '\n'.join(('   > ' if li == it['line'] else '     ') + PAGES[it['scan']]['lines'][li]
                       for li in range(max(0, it['line'] - 1), min(len(PAGES[it['scan']]['lines']), it['line'] + 2)))
        rows['d1' if it['kind'] == 'doubt' else 'd2'].append(
            'ITEM %s | %s | %s\nIMAGE: %s (the prints one under another: 1688 first%s)%s\n'
            'THE 1688 TEXT AS NOW READ (the place in ⟦ ⟧):\n   %s\nTHE 1688 PAGE FILE (> marks the line with the place):\n%s\nQUESTION: %s\n' % (
                key, it['unit'], it['kind'], fn, ''.join(', then ' + y for y in ('1672', '1706') if y in where),
                ''.join('\n' + x for x in notes), it['context'], tr, it['question']))
        keys.append({k: it[k] for k in ('key', 'kind', 'unit', 'pos', 'scan', 'line', 'reading')} | {'old': it.get('old'), 'where': where})
    jobs = []
    for n, name in enumerate(('d1', 'd2'), 1):
        fin = os.path.join(OUT, 'in', name + '.txt'); open(fin, 'w').write('\n'.join(rows[name]))
        jobs.append({'task': 'DB%02d' % n, 'model': 'Claude Opus', 'items': len(rows[name]),
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (PROMPT, fin, os.path.join(OUT, 'out_%d.json' % n))})
    json.dump(jobs, open(os.path.join(OUT, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump(keys, open(os.path.join(OUT, 'items.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(IT), 'items:', {k: len(v) for k, v in rows.items()}, '->', os.path.join(OUT, 'jobs.json'))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'batch': batch()
    elif mode == 'list':
        for it in items(): print(it['kind'], it['unit'], it['pos'], it['scan'], it['line'], repr(it['reading']), '|', it['context'][:110])
    else: sys.exit('usage: djn_doubts.py batch | list')
