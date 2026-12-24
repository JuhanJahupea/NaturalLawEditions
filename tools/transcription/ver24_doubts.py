# ver24_doubts.py prep | apply [--write]: the marks of doubt left in the transcription of Grotius, De veritate (VER24; work/tr/VER24/), and
# the readings the second readers named as unsettled in their remarks (work/tr/VER24_check/): the italic æ against a of the notes and the
# abbreviated Greek articles, with a few other words they asked to be checked.
#  - prep: crops of the places from the Google scan's original page images (archive.org bub_gb_yT1XXJjh-24C, *_images.tar, PNG, about
#    1541 x 2500; work/ver24_doubts/png/s<NNNN>.png), enlarged twice; batch files for the readers (Claude Opus,
#    tools/transcription/VER24_DOUBTS_PROMPT.md) and the jobs file (work/ver24_doubts/jobs.txt).
#    A place in the body is found by its line; a place in the notes by its share of the page's note letters, spread over the lines of
#    the two note columns (lines found by the row profile of each column; the line pitch by autocorrelation). Each crop holds eleven
#    note lines around the estimate (seven body lines).
#  - apply: the readers' answers (work/ver24_doubts/out/<batch>.json) replace the marked words in the page files; --write saves them.
#    Then: export_tr.py grotius-de-veritate-1724 VER24, ver24_data.py, convert_grotius_de_veritate_1724.py.
import sys, os, re, json, glob, collections
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D = os.path.join(WORK, 'ver24_doubts'); PNG = os.path.join(D, 'png'); CROPS = os.path.join(D, 'crops'); BAT = os.path.join(D, 'batches')
TR = os.path.join(WORK, 'tr', 'VER24')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'VER24_DOUBTS_PROMPT.md')
MARK = re.compile(r'(?:[^\s\[\]<>]*\[(?:\?|\.\.\.|[^\]\^]*\?)\])+[^\s\[\]<>,.;:·]*')

# the readings the second readers left unsettled (scan, zone b = body or n = notes, the words as the file has them, the question)
AE = 'italic æ or a'
REMARKS = [
    (16, 'b', 'præcipuæ', AE), (46, 'n', 'Graciam', AE), (46, 'n', 'Gracia ', AE), (46, 'n', 'litteræ illæ', AE),
    (46, 'n', 'Κάδμυ', 'Κάδμυ or Κάδμου (ου ligature)'), (46, 'n', 'σήμαλα', 'σήμαλα or σήματα'),
    (56, 'n', 'cacoque', AE), (59, 'n', 'Luna', AE), (59, 'n', 'Hæreſcunt', AE),
    (71, 'n', 'Illa vero excepta', AE), (71, 'n', 'ἵτεραι', 'ἵτεραι or ἕτεραι'), (80, 'n', 'ad cœlum', 'italic œ or æ'),
    (86, 'n', 'τῆς Βαιτυλίων', 'the abbreviated article and the ending (-ίων or -ίαν)'), (86, 'n', 'Abrama', AE + ' (twice)'),
    (101, 'n', 'hamanæ', 'hamanæ or humanæ'), (106, 'n', 'Bræiverat', 'B or P, first letter (the catchword of p. 85 reads Præi-)'), (134, 'n', 'eruca', AE),
    (135, 'n', 'ſaculorum', AE + ' (twice)'), (135, 'n', 'qua eadem', AE),
    (143, 'n', 'gloriæ duceretur', AE), (143, 'n', 'gloria habebatur', AE), (147, 'n', 'fœdus', 'italic œ or æ'), (152, 'n', 'gloriæ', AE),
    (181, 'n', 'αὐτὸν', 'the abbreviated ending'), (198, 'n', 'catera', AE), (209, 'n', 'Hebræas', AE),
    (226, 'n', 'τὸν προεστῶτα', 'the abbreviated article'), (227, 'n', 'κατὰ ψυχὴν', 'κατὰ (κ compendium) or περὶ'),
    (250, 'n', 'Meſſala', AE), (261, 'n', 'cithara', AE), (265, 'n', 'ladit', AE), (265, 'n', 'qua ', AE),
    (279, 'n', 'hyana', AE), (279, 'n', 'muranam', AE), (284, 'n', 'victimæ', AE), (287, 'n', 'ſummæ', AE),
    (287, 'n', 'παρὰ τῶν τῆς', 'the abbreviated article after παρὰ (τῶν or τὸν)'), (289, 'n', 'τὸν Δανιήλον', 'the abbreviated article'),
    (292, 'n', 'Prophetæ', AE), (293, 'n', 'ædificare', AE), (297, 'n', 'Zacharia', AE), (297, 'n', 'Oſea', AE), (297, 'n', 'Eſaiæ', AE),
    (300, 'n', 'Meſſia', AE), (300, 'n', 'prater', AE), (300, 'n', 'Michææ', 'Michææ or Michæ'), (306, 'n', 'vita tadium', AE),
    (309, 'n', 'adificio', AE), (318, 'n', 'Prætextatus', AE), (319, 'n', 'παρὰ τ', 'the abbreviated articles after παρὰ, after τε and after ἐκ'),
    (337, 'n', 'Phariſais', AE), (340, 'n', 'cateros', AE), (341, 'n', 'avum', AE), (341, 'n', 'emendata vita', AE),
    (344, 'b', 'τῶν μὲν', 'the abbreviated articles (τῶν or τὸν), here and in the lines below'), (345, 'b', 'τῶν δὲ τυραννοῦντα', 'the abbreviated article'),
    (348, 'b', 'τοῦ', 'the abbreviated article of the first line (τοῦ or τῆς)'),
    # a screen of the italic words of the notes whose a-form is rare in the collection's Latin and whose æ-form is common
    (51, 'n', 'Judai', AE), (105, 'n', 'Sacula', AE), (123, 'n', 'Prater', AE), (191, 'n', 'ſape', AE), (200, 'n', 'atate', AE),
    (311, 'n', 'Praterea', AE),
]

def page(s): return json.load(open(os.path.join(TR, 's%04d.json' % s)))
def plain(t): return re.sub(r'<[^>]+>', '', t)
def printed_lines(body): return [l for l in body.split('\n') if l.strip() and not re.fullmatch(r'\s*<<[^>]*>>\s*', l)]

# ---------- layout of a page ----------
def bands(prof, minh=18, rel=0.12):
    prof = np.convolve(prof.astype(float), np.ones(3) / 3, 'same'); pos = prof[prof > 0]
    if not len(pos): return []
    on = prof > rel * np.percentile(pos, 90); out = []; s = None
    for y, v in enumerate(list(on) + [False]):
        if v and s is None: s = y
        if not v and s is not None: out.append([s, y]); s = None
    big = [b for b in out if b[1] - b[0] >= minh]
    for b in out:
        if b[1] - b[0] >= minh: continue
        near = [c for c in big if c[0] - 15 <= b[1] and b[0] <= c[1] + 15]
        if near:
            c = min(near, key=lambda c: abs((c[0] + c[1]) / 2 - (b[0] + b[1]) / 2)); c[0] = min(c[0], b[0]); c[1] = max(c[1], b[1])
    return big

def pitch(prof, lo=28, hi=70):
    p = prof.astype(float) - prof.mean()
    return lo + int(np.argmax([np.dot(p[:-k], p[k:]) for k in range(lo, hi)]))

def peaks(prof, pt):
    sp = np.convolve(prof.astype(float), np.ones(9) / 9, 'same'); taken = np.zeros(len(sp), bool); out = []
    for y in np.argsort(-sp):
        if sp[y] < 0.08 * sp.max(): break
        if taken[max(0, y - int(0.6 * pt)):y + int(0.6 * pt)].any(): continue
        taken[y] = True; out.append(int(y))
    return sorted(out)

def layout(s, P):
    a = np.asarray(Image.open(os.path.join(PNG, 's%04d.png' % s)).convert('L')) < 128; h, w = a.shape
    xs = np.where(a.sum(0) > 0.01 * h)[0]; x0, x1 = (int(xs[0]), int(xs[-1])) if len(xs) else (0, w)
    full = bands(a[:, x0:x1].sum(1)); nb = len(printed_lines(P.get('body', ''))); nhead = 1 if (P.get('head') or P.get('page')) else 0
    body = full[nhead:nhead + nb]; yb = body[-1][1] + 3 if body else (full[0][1] + 3 if full else 0)
    notes = []
    if P.get('notes'):
        W = x1 - x0; lo, hi = int(0.3 * W), int(0.7 * W); best = (0, 0)
        # the gutter between the note columns: the widest run of near-empty pixel columns in the middle of the notes region (the
        # signature and catchword lines above the notes may cross it, so lower starts are tried too)
        for start in (yb, yb + 60, yb + 120, yb + 180):
            reg = a[start:, x0:x1]
            if reg.shape[0] < 30: break
            z = reg.sum(0)[lo:hi]; cand = np.where(z <= z.min() + 2)[0]; best, run, bs, prev = (0, 0), 0, 0, -2
            for i in cand:
                run = run + 1 if i == prev + 1 else 1
                if run == 1: bs = i
                if run > best[0]: best = (run, bs)
                prev = i
            if best[0] >= 6: break
        g = x0 + lo + best[1] + best[0] // 2
        for cx0, cx1 in ([(x0, g), (g, x1)] if best[0] >= 6 else [(x0, x1)]):
            sub = a[yb:, cx0:cx1]; prof = sub.sum(1); pt = pitch(prof) if prof.sum() else 42; pk = peaks(prof, pt)
            def span(y):
                q = np.where(sub[max(0, y - pt // 3):y + pt // 3].sum(0) > 0)[0]
                return (q[0], q[-1]) if len(q) else (0, 0)
            # signature and catchword lines above the notes (short, at the top of a column) and the notes catchword at the foot (a
            # last line set in the right half of the column) are not note lines
            while pk and span(pk[0])[1] - span(pk[0])[0] < 0.4 * (cx1 - cx0): pk = pk[1:]
            if pk and span(pk[-1])[0] > 0.5 * (cx1 - cx0): pk = pk[:-1]
            notes.append({'x': [int(cx0), int(cx1)], 'pitch': pt, 'lines': [yb + y for y in pk]})
    return {'size': [w, h], 'x': [x0, x1], 'body': body, 'notes': notes}

def crop_box(L, zone, frac=None, line=None):
    """(x0, y0, x1, y1) around a body line (index) or a share of the note letters (frac)."""
    w, h = L['size']
    if zone == 'b':
        b = L['body'][min(line, len(L['body']) - 1)]; pt = 68
        return (max(0, L['x'][0] - 15), max(0, b[0] - 3 * pt), min(w, L['x'][1] + 15), min(h, b[1] + 3 * pt))
    cols = [c for c in L['notes'] if c['lines']]; n = sum(len(c['lines']) for c in cols); k = min(int(frac * n), n - 1)
    for c in cols:
        if k < len(c['lines']): break
        k -= len(c['lines'])
    y = c['lines'][k]; pt = c['pitch']
    return (max(0, c['x'][0] - 15), max(0, y - int(5.5 * pt)), min(w, c['x'][1] + 15), min(h, y + int(5.5 * pt)))

# ---------- items ----------
def items():
    out = []
    for f in sorted(glob.glob(os.path.join(TR, 's*.json'))):
        P = json.load(open(f)); s = P['scan']
        fields = [('b', -1, P.get('body', ''))] + [('n', i, n.get('text', '')) for i, n in enumerate(P.get('notes', []))]
        for z, i, t in fields:
            for m in MARK.finditer(t):
                out.append({'scan': s, 'zone': z, 'note': i, 'old': m.group(0), 'start': m.start(), 'kind': 'mark',
                            'question': 'a mark of doubt: read the letters or words in brackets'})
    for s, z, w, q in REMARKS:
        P = page(s); fields = [('b', -1, P.get('body', ''))] if z == 'b' else [('n', i, n.get('text', '')) for i, n in enumerate(P.get('notes', []))]
        hits = [(i, t.find(w)) for zz, i, t in fields if w in t] if z == 'n' else [(-1, fields[0][2].find(w))] if w in fields[0][2] else []
        if not hits:
            # italics may split the words: search the text without tags
            hits = [(i, -1) for zz, i, t in fields if w in plain(t)]
        if not hits: print('not found', s, z, w); continue
        i, st = hits[0]
        out.append({'scan': s, 'zone': z, 'note': i, 'old': w.strip(), 'start': st, 'kind': 'remark', 'question': q})
    return out

def context(P, it):
    if it['zone'] == 'b':
        lines = P['body'].split('\n'); off = 0
        for k, l in enumerate(lines):
            if off <= it['start'] < off + len(l) + 1: break
            off += len(l) + 1
        a, b = max(0, k - 1), min(len(lines), k + 2)
        ctx = '\n'.join(lines[a:b]); pos = it['start'] - sum(len(x) + 1 for x in lines[:a])
        pl = [l for l in lines if l.strip() and not re.fullmatch(r'\s*<<[^>]*>>\s*', l)]
        line = len([l for l in lines[:k] if l.strip() and not re.fullmatch(r'\s*<<[^>]*>>\s*', l)])
        return ctx[:pos] + '⟦' + it['old'] + '⟧' + ctx[pos + len(it['old']):] if pos >= 0 else ctx, None, line
    t = P['notes'][it['note']]['text']; st = it['start'] if it['start'] >= 0 else plain(t).find(it['old'])
    src = t if it['start'] >= 0 else plain(t)
    ctx = src[max(0, st - 160):st] + '⟦' + it['old'] + '⟧' + src[st + len(it['old']):st + len(it['old']) + 160]
    # the share of the page's note letters before the place (tags left out)
    allp = [plain(n['text']) for n in P['notes']]; before = sum(len(x) for x in allp[:it['note']]) + len(plain(t[:st]) if it['start'] >= 0 else src[:st])
    return ctx, (before + len(it['old']) / 2) / max(1, sum(len(x) for x in allp)), None

def prep():
    os.makedirs(CROPS, exist_ok=True); os.makedirs(BAT, exist_ok=True); os.makedirs(os.path.join(D, 'out'), exist_ok=True)
    its = items(); lay = {}; rows = []; crops = []   # crops: [scan, box, name]
    for k, it in enumerate(its):
        s = it['scan']; P = page(s)
        if s not in lay: lay[s] = layout(s, P)
        ctx, frac, line = context(P, it)
        box = crop_box(lay[s], it['zone'], frac, line)
        # a place whose crop overlaps another crop of the page by more than half takes that crop, widened to hold both
        name = None
        for c in crops:
            if c[0] != s: continue
            b = c[1]; ov = max(0, min(b[3], box[3]) - max(b[1], box[1])) * max(0, min(b[2], box[2]) - max(b[0], box[0]))
            if ov > 0.5 * (box[2] - box[0]) * (box[3] - box[1]):
                c[1] = (min(b[0], box[0]), min(b[1], box[1]), max(b[2], box[2]), max(b[3], box[3])); name = c[2]; break
        if not name:
            name = 'c%03d_s%04d.jpg' % (len(crops) + 1, s); crops.append([s, box, name])
        rows.append(dict(it, id='d%03d' % (k + 1), crop=os.path.join(CROPS, name), context=ctx, box=box,
                         where='body' if it['zone'] == 'b' else 'note %s (%s)' % (it['note'] + 1, P['notes'][it['note']].get('mark', ''))))
    for f in glob.glob(os.path.join(CROPS, '*.jpg')): os.remove(f)
    body = {r['crop'] for r in rows if r['zone'] == 'b'}
    for s, box, name in crops:
        im = Image.open(os.path.join(PNG, 's%04d.png' % s)).convert('L').crop(box)
        f = 1.3 if os.path.join(CROPS, name) in body else 2   # the body type is large; the notes are enlarged twice
        im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS).save(os.path.join(CROPS, name), quality=92)
    json.dump(rows, open(os.path.join(D, 'items.json'), 'w'), ensure_ascii=False, indent=1)
    # batches of at most 20 crops; the places of one page stay together
    by = collections.OrderedDict()
    for r in rows: by.setdefault(r['scan'], []).append(r)
    batches, cur = [], []
    for s, rs in by.items():
        if len({r['crop'] for r in cur + rs}) > 20 and cur: batches.append(cur); cur = []
        cur += rs
    if cur: batches.append(cur)
    jobs = []
    for b, rs in enumerate(batches, 1):
        name = 'v%02d' % b; lines = []
        for r in rs:
            lines.append('ITEM %s | scan %d (p. %s) | %s | %s\nIMAGE: %s\nQUESTION: %s\nFILE TEXT (the place in ⟦ ⟧): %s\n' % (
                r['id'], r['scan'], page(r['scan']).get('page', ''), r['where'], r['kind'], r['crop'], r['question'], r['context'].replace('\n', ' / ')))
        open(os.path.join(BAT, name + '.txt'), 'w').write('\n'.join(lines))
        jobs.append('Read %s and follow it. Batch %s: %s (%d items, %d crops). Write: %s' % (
            PROMPT, name, os.path.join(BAT, name + '.txt'), len(rs), len({r['crop'] for r in rs}), os.path.join(D, 'out', name + '.json')))
    open(os.path.join(D, 'jobs.txt'), 'w').write('\n'.join(jobs) + '\n')
    print('items', len(rows), collections.Counter(r['kind'] for r in rows), 'pages', len(by), 'crops', len(crops), 'batches', len(batches),
          [(len(b), len({r['crop'] for r in b})) for b in batches])

def apply(write):
    rows = {r['id']: r for r in json.load(open(os.path.join(D, 'items.json')))}
    V = {}
    for f in sorted(glob.glob(os.path.join(D, 'out', '*.json'))):
        for v in json.load(open(f)).get('items', []): V[v['id']] = v
    pages, stat, log = {}, collections.Counter(), []
    for k, r in rows.items():
        v = V.get(k)
        if not v: stat['no answer'] += 1; continue
        new = v.get('reading', '')
        if not new or v.get('status') == 'unread': stat[r['kind'] + ' unread'] += 1; log.append((k, r['scan'], r['old'], r['old'], v.get('note', ''))); continue
        if new == r['old']: stat[r['kind'] + ' confirmed'] += 1; log.append((k, r['scan'], r['old'], new, v.get('note', ''))); continue
        P = pages.setdefault(r['scan'], page(r['scan']))
        if r['zone'] == 'b':
            t = P['body']; i = t.find(r['old'], max(0, r['start'] - 5)) if r['start'] >= 0 else t.find(r['old'])
            assert i >= 0, (k, r['old']); P['body'] = t[:i] + new + t[i + len(r['old']):]
        else:
            n = P['notes'][r['note']]; t = n['text']
            i = t.find(r['old'], max(0, r['start'] - 5)) if r['start'] >= 0 else t.find(r['old'])
            if i < 0: stat['not placed'] += 1; print('not placed', k, r['scan'], r['old']); continue
            n['text'] = t[:i] + new + t[i + len(r['old']):]
        stat[r['kind'] + ' changed'] += 1; log.append((k, r['scan'], r['old'], new, v.get('note', '')))
    for k, s, o, n, note in log:
        if o != n: print(k, s, o, '->', n, '|', note[:120])
    print(dict(stat))
    json.dump([{'id': k, 'scan': s, 'old': o, 'new': n, 'note': note} for k, s, o, n, note in log], open(os.path.join(D, 'applied.json'), 'w'), ensure_ascii=False, indent=1)
    if write:
        for s, P in pages.items(): json.dump(P, open(os.path.join(TR, 's%04d.json' % s), 'w'), ensure_ascii=False)
        print('written', len(pages), 'pages')

if __name__ == '__main__':
    if sys.argv[1] == 'prep': prep()
    else: apply('--write' in sys.argv)
