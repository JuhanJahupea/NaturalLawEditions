# hob_readers.py: the reader batches for the places hob_qc.py found (work/hobbes/qc/readers.json), and the merge of the
# readers' answers into work/hobbes/qc/readings.json, which hob_data.py applies. Run with python3 -I.
# Usage:
#   python3 -I tools/transcription/hob_readers.py batches   # crops and batch files, work/hobbes/read/
#   python3 -I tools/transcription/hob_readers.py merge     # work/hobbes/read/out_*/ -> work/hobbes/qc/readings.json
#
# Each place is read twice, independently, by Claude Sonnet: once on a crop of the Smithsonian copy (H2, colour) and once on a
# crop of the EEBO film (H1). Where the two readings agree, the reading stands; where they disagree or one is unsure, the place
# goes to Claude Opus with both crops (a later batch, `merge` writes it). The Greek the TCP did not key is read by Claude Opus
# on both crops at once. The folded table of chapter 9, the contents and the engraved title page are read whole by Claude Opus
# against the TCP text (tasks T1-T3).
import collections, json, os, re, subprocess, sys, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hob_shared import *

QC = os.path.join(W, 'qc'); RD = os.path.join(W, 'read')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'READ_PROMPT_HOB.md')
PROMPT_G = os.path.join(ROOT, 'tools', 'transcription', 'READ_GREEK_PROMPT_HOB.md')
PROMPT_W = os.path.join(ROOT, 'tools', 'transcription', 'READ_WHOLE_PROMPT_HOB.md')
PROMPT_O = os.path.join(ROOT, 'tools', 'transcription', 'READ_SECOND_PROMPT_HOB.md')
IMG = {'H2': os.path.join(W, 'img_h2'), 'H1': os.path.join(W, 'img_h1')}
WIDTH = {'H2': None, 'H1': 3200}   # page images: H2 at full size (about 2490 px wide), H1 halved (3370 px)
PER = 25


def img_path(key, leaf):
    return os.path.join(IMG[key], 'n%d.jpg' % leaf)


def fetch(key, leaf):
    p = img_path(key, leaf)
    if os.path.exists(p) and os.path.getsize(p) > 10000: return p
    os.makedirs(IMG[key], exist_ok=True)
    url = 'https://archive.org/download/%s/page/n%d%s.jpg' % (IA[key], leaf, '_w%d' % WIDTH[key] if WIDTH[key] else '')
    subprocess.run(['curl', '-sL', '--retry', '3', '-o', p, url], check=True)
    return p


def zone_words(LX, zone):
    """The OCR words of the text column (zone 'body') or of the margins ('margin'). The OCR runs a margin note into the
    lines of the text beside it; the column is told by the median left edge of the lines and the median right edge."""
    ls = [l for l in LX['lines'] if l]
    if not ls: return []
    xs = sorted(l[0][1] for l in ls); xe = sorted(l[-1][3] for l in ls)
    bl, br = xs[len(xs) // 2], xe[len(xe) // 2]; pad = 0.012 * LX['w']
    out = []
    for l in ls:
        for w in l:
            m = w[3] < bl - pad or w[1] > br + pad
            if (zone == 'margin') == m: out.append(w)
    return out


def locate(key, leaf, ctx_before, words, ctx_after, zone=None):
    """The box of the words on the leaf by the OCR: (ratio, [x0, y0, x1, y1] of the words, [y0, y1] of the context, page w, h)."""
    from difflib import SequenceMatcher
    LX = leaves_xy(key)[leaf]
    ws = [(fold(w[0]), w) for w in zone_words(LX, zone)] if zone else [(fold(w[0]), w) for l in LX['lines'] for w in l]
    ws = [x for x in ws if x[0]]
    fb = [fold(x) for x in ctx_before.split() if fold(x)][-6:]
    fw = [fold(x) for x in words.split() if fold(x)]
    fa = [fold(x) for x in ctx_after.split() if fold(x)][:6]
    target = fb + fw + fa
    if not target or not ws: return None
    best = (0, 0, 0)
    n = len(target); fl = [x[0] for x in ws]; tset = set(target)
    for s in range(len(fl)):
        if fl[s] not in tset: continue
        e = min(len(fl), s + n + 2)
        r = SequenceMatcher(None, ' '.join(target), ' '.join(fl[s:e]), autojunk=False).ratio()
        if r > best[0]: best = (r, s, e)
    r, s, e = best
    if r < 0.45: return None
    seg = ws[s:e]
    sm = SequenceMatcher(None, target, [x[0] for x in seg], autojunk=False)
    mid = []
    for i, j, k in sm.get_matching_blocks():
        for d in range(k):
            if len(fb) <= i + d < len(fb) + len(fw): mid.append(seg[j + d][1])
    allb = [x[1] for x in seg]
    y0 = min(w[2] for w in allb); y1 = max(w[4] for w in allb)
    box = None
    if mid: box = [[min(w[1] for w in mid), min(w[2] for w in mid), max(w[3] for w in mid), max(w[4] for w in mid)]]
    else:   # the words were not read by the OCR (or the keyed text has none there): box the word before and the word after
        bef = [seg[j + d][1] for i, j, k in sm.get_matching_blocks() for d in range(k) if i + d < len(fb)]
        aft = [seg[j + d][1] for i, j, k in sm.get_matching_blocks() for d in range(k) if i + d >= len(fb) + len(fw)]
        if bef and aft: box = [list(bef[-1][1:5]), list(aft[0][1:5])]
    return r, box, [y0, y1], LX['w'], LX['h']


def crop(key, leaf, loc, out):
    from PIL import Image, ImageDraw
    p = fetch(key, leaf)
    im = Image.open(p).convert('RGB')
    W_, H_ = im.size
    if loc is None:
        im.thumbnail((1400, 2200)); im.save(out, quality=85); return False
    r, box, (y0, y1), pw, ph = loc
    sx = W_ / pw; sy = H_ / ph
    lh = max(40, (y1 - y0) / 3)
    top = max(0, int((y0 - 2.2 * lh) * sy)); bot = min(H_, int((y1 + 2.2 * lh) * sy))
    c = im.crop((0, top, W_, bot))
    if box:
        d = ImageDraw.Draw(c)
        for b in box: d.rectangle([b[0] * sx - 6, b[1] * sy - top - 6, b[2] * sx + 6, b[3] * sy - top + 6], outline=(220, 0, 0), width=4)
    if c.size[0] > 1800: c = c.resize((1800, int(c.size[1] * 1800 / c.size[0])))
    c.save(out, quality=88)
    return 'words' if box and len(box) == 1 else 'between' if box else False


def zoom(key, leaf, loc, out):
    """A close crop of the boxed words at full resolution (for the Greek, which the type sets small), at most 1600 px wide."""
    from PIL import Image, ImageDraw
    r, box, _, pw, ph = loc
    if not box: return None
    im = Image.open(fetch(key, leaf)).convert('RGB'); W_, H_ = im.size; sx = W_ / pw; sy = H_ / ph
    lh = max(b[3] - b[1] for b in box)
    x0 = max(0, int((min(b[0] for b in box) - 0.12 * pw) * sx)); x1 = min(W_, int((max(b[2] for b in box) + 0.12 * pw) * sx))
    y0 = max(0, int((min(b[1] for b in box) - 1.6 * lh) * sy)); y1 = min(H_, int((max(b[3] for b in box) + 1.6 * lh) * sy))
    c = im.crop((x0, y0, x1, y1))
    d = ImageDraw.Draw(c)
    for b in box: d.rectangle([b[0] * sx - x0 - 4, b[1] * sy - y0 - 4, b[2] * sx - x0 + 4, b[3] * sy - y0 + 4], outline=(220, 0, 0), width=2)
    f = min(1600 / c.size[0], 3.0)
    c = c.resize((int(c.size[0] * f), int(c.size[1] * f)), Image.LANCZOS)
    c.save(out, quality=90)
    return out


def items():
    R = json.load(open(os.path.join(QC, 'readers.json'), encoding='utf-8'))['readers']
    pages = {p['i']: p for p in json.load(open(os.path.join(QC, 'pages.json'), encoding='utf-8'))['pages']}
    skip = set()
    ep = os.path.join(QC, 'edits.json')
    if os.path.exists(ep):   # places that an erratum or a correction by hand already settles
        for e in json.load(open(ep, encoding='utf-8'))['edits']:
            if e['cls'] in ('erratum', 'fix'):
                for k, r in enumerate(R):
                    if r['unit'] == e['unit'] and r['part'] == e['part'] and r['start'] < e['end'] and e['start'] < r['end']: skip.add(k)
    out = []
    for k, r in enumerate(R):
        if k in skip or r['unit'] in ('Cn', 'I.9.3'): continue
        r = dict(r); r['id'] = 'Q%03d' % (k + 1)
        pg = pages.get(r['pi']) if r.get('pi') is not None else None
        r['leaves'] = {key: (pg[key] if pg else None) for key in ('H1', 'H2')}
        out.append(r)
    return out


def keyed(r):
    old = r['old'] if r['old'] else ''
    return '%s ⟦%s⟧ %s' % (r['before'][-110:], old, r['after'][:110])


def batches():
    os.makedirs(os.path.join(RD, 'crops'), exist_ok=True)
    for d in ('in_h2', 'in_h1', 'in_g'): os.makedirs(os.path.join(RD, d), exist_ok=True)
    its = items()
    stats = collections.Counter(); jobs = []
    plain_ = [r for r in its if r['cls'] != 'greek']; greek = [r for r in its if r['cls'] == 'greek']
    for r in its:
        r['crop'] = {}
        for key in ('H2', 'H1'):
            lf = r['leaves'][key]
            if lf is None: stats['no leaf ' + key] += 1; continue
            loc = None
            for cand in (lf, lf - 1, lf + 1):
                if cand < 0: continue
                l2 = locate(key, cand, r['before'], r['old'] or '', r['after'])
                if l2 and (loc is None or l2[0] > loc[0][0]): loc = (l2, cand)
                if loc and loc[0][0] > 0.75: break
            out = os.path.join(RD, 'crops', '%s_%s.jpg' % (r['id'], key))
            if loc: boxed = crop(key, loc[1], loc[0], out); r['crop'][key] = (out, boxed, loc[1])
            else: crop(key, lf, None, out); r['crop'][key] = (out, False, lf); stats['whole page ' + key] += 1
            if r['cls'] == 'greek' and loc:
                z = zoom(key, loc[1], loc[0], out[:-4] + '_z.jpg')
                if z: r.setdefault('zoom', {})[key] = z
    def write(lst, key, name, kind):
        lines = ['# Batch %s: %d places' % (name, len(lst)), '']
        for r in lst:
            part = 'text' if r['part'] == 't' else 'a marginal note'
            lines.append('## %s' % r['id'])
            lines.append('where: %s, %s; page %s' % (r['unit'], part, r['page']))
            keys = [key] if key != 'both' else ['H2', 'H1']
            for kk in keys:
                if kk not in r['crop']: continue
                p, boxed, lf = r['crop'][kk]
                lines.append('image%s: %s' % ('' if key != 'both' else ' (%s)' % ('Smithsonian copy' if kk == 'H2' else 'EEBO film'), p))
                lines.append('boxed: %s' % {'words': 'yes', 'between': 'the place lies between the two boxed words'}.get(boxed, 'no, find the words by the text around them'))
                if r.get('zoom', {}).get(kk): lines.append('close-up%s: %s' % ('' if key != 'both' else ' (%s)' % ('Smithsonian copy' if kk == 'H2' else 'EEBO film'), r['zoom'][kk]))
            if True:
                lines.append('keyed: %s' % keyed(r).replace(FOREIGN, '〈Greek〉'))
                o = re.sub(r'\s+([,.;:?!)])', r'\1', r.get('oll') or '')
                o = re.sub(r'&\s*frac(\d+)over(\d+)\s*;', r'\1/\2', o); o = re.sub(r'&\s+c\b', '&c', o)
                lines.append('reprint: %s' % ('“%s”' % o if o else 'nothing'))
            lines.append('')
        open(os.path.join(RD, kind if kind == 'in_g' else ('in_' + key.lower()), name + '.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
    n = 0
    for i in range(0, len(plain_), PER):
        lst = plain_[i:i + PER]; n += 1
        for key in ('H2', 'H1'):
            name = 'q%02d' % n
            write(lst, key, name, 'plain')
            jobs.append({'task': 'Leviathan 1651: read the places where the TCP text disagrees with the check witnesses (%s, %s, %d places)' % (
                         name, 'Smithsonian copy' if key == 'H2' else 'EEBO film', len(lst)), 'model': 'Claude Sonnet',
                         'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (
                             PROMPT, os.path.join(RD, 'in_' + key.lower(), name + '.txt'), os.path.join(RD, 'out_' + key.lower(), name + '.json'))})
    for i in range(0, len(greek), 15):
        lst = greek[i:i + 15]; name = 'g%02d' % (i // 15 + 1)
        write(lst, 'both', name, 'in_g')
        jobs.append({'task': 'Leviathan 1651: read the Greek the TCP keyers left out (%s, %d places, two crops each)' % (name, len(lst)),
                     'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (
                         PROMPT_G, os.path.join(RD, 'in_g', name + '.txt'), os.path.join(RD, 'out_g', name + '.json'))})
    for d in ('out_h2', 'out_h1', 'out_g', 'out_w'): os.makedirs(os.path.join(RD, d), exist_ok=True)
    jobs += whole_tasks()
    json.dump({'items': [{k: v for k, v in r.items() if k != 'ocrcheck'} for r in its]}, open(os.path.join(RD, 'items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(jobs, open(os.path.join(RD, 'jobs_read.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('places', len(its), 'plain', len(plain_), 'greek', len(greek), dict(stats), 'jobs', len(jobs))


def whole_tasks():
    """T1 the folded table of chapter 9; T2 the contents; T3 the engraved title page: read whole against the TCP text."""
    os.makedirs(os.path.join(RD, 'in_w'), exist_ok=True)
    U, T, _ = tcp_units(); d = {u.id: u for u in U}
    def lines_of(u):
        out = []; cur = ''
        for x in u.items:
            if x[0] == 'c': cur += x[1]
            elif x[0] == 'para': out.append(cur.strip()); cur = ''
        out.append(cur.strip())
        return [l for l in out if l]
    tasks = [('T1', 'I.9.3', [('H2', 54), ('H1', 50)], 'the folded table of chapter 9, "Of the severall Subjects of Knowledge", '
              'printed on a leaf between pages 40 and 41; under it, the binder\'s direction "Place this Table between folio 40. and 41."'),
             ('T2', 'Cn', [('H2', 10), ('H2', 11), ('H1', 6), ('H1', 7)], 'the contents of the chapters, two pages'),
             ('T3', 'Fr', [('H2', 4), ('H1', 0)], 'the engraved title page (the words engraved on it, not the picture)')]
    jobs = []
    for tid, uid, imgs, what in tasks:
        paths = []
        for key, lf in imgs:
            p = fetch(key, lf)
            out = os.path.join(RD, 'crops', '%s_%s_n%d.jpg' % (tid, key, lf))
            from PIL import Image
            im = Image.open(p).convert('RGB')
            if im.size[0] > 2400: im = im.resize((2400, int(im.size[1] * 2400 / im.size[0])))
            im.save(out, quality=90); paths.append((key, out))
            if tid == 'T1':   # the table is large: its halves too
                w, h = im.size
                for k2, bx in (('top', (0, 0, w, h * 55 // 100)), ('bottom', (0, h * 45 // 100, w, h))):
                    o2 = out.replace('.jpg', '_%s.jpg' % k2); im.crop(bx).save(o2, quality=90); paths.append((key + ' ' + k2 + ' half', o2))
        txt = ['# Task %s: %s' % (tid, what), '', 'unit: %s' % uid, '']
        for key, p in paths: txt.append('image (%s): %s' % ({'H2': 'Smithsonian copy', 'H1': 'EEBO film'}.get(key.split()[0], key) + (' ' + ' '.join(key.split()[1:]) if ' ' in key else ''), p))
        txt += ['', 'TCP text, one line per entry (◊ marks letters the keyers could not read):', '']
        txt += lines_of(d[uid])
        open(os.path.join(RD, 'in_w', tid + '.txt'), 'w', encoding='utf-8').write('\n'.join(txt) + '\n')
        jobs.append({'task': 'Leviathan 1651: read %s whole against the TCP text (%s)' % (what.split(',')[0], tid), 'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (PROMPT_W, os.path.join(RD, 'in_w', tid + '.txt'), os.path.join(RD, 'out_w', tid + '.json'))})
    return jobs


def recrop(r):
    """New crops of a place the first readers did not find on its crop: the margin notes looked for among the margin words
    only, the text among the column words, on the leaf and two leaves either side; where nothing is found, the two halves of
    the page."""
    zone = 'body' if r['part'] == 't' else 'margin'
    out = {}
    for key in ('H2', 'H1'):
        lf = r['leaves'][key]
        if lf is None: continue
        best = None
        for cand in (lf, lf - 1, lf + 1, lf - 2, lf + 2):
            if cand < 0 or cand >= len(leaves_xy(key)): continue
            b, a = (r['before'], r['after'])
            l2 = locate(key, cand, b, r['old'] or '', a, zone=zone)
            if l2 and (best is None or l2[0] > best[0][0]): best = (l2, cand)
        if best and best[0][0] >= 0.5:
            l2, cand = best
            r2, box, (y0, y1), pw, ph = l2
            lh = max(40, (y1 - y0) / 3)
            loc = (r2, box, (y0 - 2 * lh, y1 + 2 * lh), pw, ph)   # two lines more above and below than the first crop
            p = os.path.join(RD, 'crops', '%s_%s_r.jpg' % (r['id'], key))
            out[key] = [(p, crop(key, cand, loc, p), cand)]
        else:
            from PIL import Image
            im = Image.open(fetch(key, lf)).convert('RGB'); W_, H_ = im.size; lst = []
            for k, (t, b) in enumerate(((0, int(H_ * 0.55)), (int(H_ * 0.45), H_))):
                c = im.crop((0, t, W_, b))
                if c.size[0] > 1800: c = c.resize((1800, int(c.size[1] * 1800 / c.size[0])))
                p = os.path.join(RD, 'crops', '%s_%s_half%d.jpg' % (r['id'], key, k + 1)); c.save(p, quality=88); lst.append((p, False, lf))
            out[key] = lst
    return out


def merge():
    its = {r['id']: r for r in json.load(open(os.path.join(RD, 'items.json'), encoding='utf-8'))['items']}
    def load_dir(d):
        out = {}
        dd = os.path.join(RD, d)
        if not os.path.isdir(dd): return out
        for f in sorted(os.listdir(dd)):
            if f.endswith('.json'):
                for x in json.load(open(os.path.join(dd, f), encoding='utf-8'))['items']: out[x['id']] = x
        return out
    A = load_dir('out_h2'); B = load_dir('out_h1'); G = load_dir('out_g'); O = load_dir('out_o')
    readings = []; doubt = []
    norm = lambda s: re.sub(r'\s+', ' ', (s or '').replace('ſ', 's')).strip()
    place = lambda r: {k: r[k] for k in ('unit', 'part', 'start', 'old')}
    for i, r in its.items():
        if r['cls'] == 'greek':
            g = G.get(i)
            if g and g.get('print'): readings.append(dict(place(r), id=i, print=norm(g['print']), sure=g.get('sure', True), second=False, by='Claude Opus'))
            continue
        if i in O:   # the second reading decides; where Claude Opus did not find the place either, print is null
            readings.append(dict(place(r), id=i, print=None if O[i].get('print') is None else norm(O[i]['print']),
                                 sure=O[i].get('sure', True), second=True, note=O[i].get('note', ''))); continue
        a, b = A.get(i), B.get(i)
        if a and b and norm(a.get('print')) == norm(b.get('print')) and a.get('print') and a.get('sure', True) and b.get('sure', True):
            readings.append(dict(place(r), id=i, print=norm(a['print']), sure=True, second=False))
        elif a or b: doubt.append(i)
    json.dump({'readings': readings}, open(os.path.join(QC, 'readings.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('readings', len(readings), 'to Claude Opus', len(doubt))
    lost = [i for i in doubt if any(x is not None and x.get('print') is None for x in (A.get(i), B.get(i)))]
    for i in lost: its[i]['recrop'] = recrop(its[i])
    print('cropped again', len(lost), collections.Counter('half' if any('half' in p for p, *_ in v) else 'found' for i in lost for v in its[i]['recrop'].values()))
    if doubt:   # the batch for Claude Opus, both crops
        os.makedirs(os.path.join(RD, 'in_o'), exist_ok=True); os.makedirs(os.path.join(RD, 'out_o'), exist_ok=True)
        jobs = []
        for n, k in enumerate(range(0, len(doubt), 12)):
            lst = doubt[k:k + 12]; name = 'o%02d' % (n + 1)
            lines = ['# Batch %s: %d places, read twice before with different results' % (name, len(lst)), '']
            for i in lst:
                r = its[i]
                lines += ['## %s' % i, 'where: %s, %s; page %s' % (r['unit'], 'text' if r['part'] == 't' else 'a marginal note', r['page'])]
                if r.get('recrop'):   # the first crops missed the place: new crops, or the halves of the page
                    lines.append('note: the first readers did not find this place on their crops; these are new crops%s.' % (
                        ', or the two halves of the page where the place was not found by machine' if any('half' in p for v in r['recrop'].values() for p, *_ in v) else ''))
                    for key, lst in r['recrop'].items():
                        for p, boxed, lf in lst:
                            lines += ['image (%s): %s' % ('Smithsonian copy' if key == 'H2' else 'EEBO film', p),
                                      'boxed: %s' % {'words': 'yes', 'between': 'the place lies between the two boxed words'}.get(boxed, 'no, find the place by the words around it')]
                else:
                    for key, (p, boxed, lf) in r['crop'].items():
                        lines += ['image (%s): %s' % ('Smithsonian copy' if key == 'H2' else 'EEBO film', p), 'boxed: %s' % {'words': 'yes', 'between': 'the place lies between the two boxed words'}.get(boxed, 'no')]
                o = re.sub(r'\s+([,.;:?!)])', r'\1', r.get('oll') or '')
                o = re.sub(r'&\s*frac(\d+)over(\d+)\s*;', r'\1/\2', o); o = re.sub(r'&\s+c\b', '&c', o)
                lines += ['keyed: %s' % keyed(r).replace(FOREIGN, '〈Greek〉'), 'reprint: %s' % ('“%s”' % o if o else 'nothing')]
                for lab, x in (('first reading, Smithsonian copy', A.get(i)), ('first reading, EEBO film', B.get(i))):
                    if x: lines.append('%s: %s%s%s' % (lab, 'not found' if x.get('print') is None else '“%s”' % x['print'],
                                                        '' if x.get('sure', True) or x.get('print') is None else ' (not sure)',
                                                        ('; note: ' + x['note']) if x.get('note') else ''))
                lines.append('')
            open(os.path.join(RD, 'in_o', name + '.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
            jobs.append({'task': 'Leviathan 1651: second reading of the places the first readers disagreed on (%s)' % name, 'model': 'Claude Opus',
                         'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (PROMPT_O, os.path.join(RD, 'in_o', name + '.txt'), os.path.join(RD, 'out_o', name + '.json'))})
        json.dump(jobs, open(os.path.join(RD, 'jobs_opus.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('jobs', os.path.join(RD, 'jobs_opus.json'), len(jobs))


if __name__ == '__main__':
    {'batches': batches, 'merge': merge}[sys.argv[1]]()
