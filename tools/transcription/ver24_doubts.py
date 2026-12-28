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
#    Only the answers with status "read" are applied; "unsure", "unread" and "not in crop" leave the file as it is, and so do the
#    answers held for a second look (HOLD). FIX gives a place whose ⟦ ⟧ ended inside a word; EXTRA the readings outside the ⟦ ⟧ that a
#    reader saw on the same crop and named in the note.
#    Then: export_tr.py grotius-de-veritate-1724 VER24, ver24_data.py, convert_grotius_de_veritate_1724.py.
#  - glosses <old text.json>: after a rebuild, moves the glosses of layers/glosses.json to the new text (offsets mapped through the
#    changes between the old and the new text.json), and sets the text, translation and note of the glosses on the places read
#    (GLOSS: a run whose words changed, or whose note spoke of a doubt now settled). Every gloss must then quote its passage.
#  - passes <old text.json>: the same for the rows of the reuse passes (editions/<ed>/passes/*.json): spans mapped to the new text; a
#    row whose passage holds a changed reading takes the new wording. Then run the converter again (it writes the reuse tables).
#  - prep2: the second look (round 2): the places not settled in round 1, on wider crops and on enlargements three times, with the
#    whole page reduced for orientation. Batch w01; the answers go to out/w01.json; apply --round 2 [--write] applies them.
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

# round 1 answers held for a second look: the reader called the print a misprint (d004, d012) or saw only part of a compendium (d042)
HOLD = {'d004', 'd012', 'd042'}
# the ⟦ ⟧ of d100 ended inside τῷ: the whole word is the article
FIX = {'d100': ('παρὰ τῷ', 'παρὰ τὸν')}
# readings outside the ⟦ ⟧ that the reader saw on the crop and named in the note: (by item, scan, zone, note index, file text, print)
EXTRA = [
    ('d068', 135, 'n', 3, 'ſaculorum certis', 'ſæculorum certis'),
    ('d082', 265, 'n', 0, 'ea qua capiant', 'ea quæ capiant'),
    ('d100', 319, 'n', 2, 'Πρέσβεις ἐν Βυζαντίου', 'Πρέσβεις ἐκ Βυζαντίου'),
    ('d100', 319, 'n', 2, 'τε τῷ Ἐφέσου', 'τε τῆς Ἐφέσου'),
    ('d100', 319, 'n', 2, 'ἐκ τῆς ἐν Μακεδόσι', 'ἐκ τῶν ἐν Μακεδόσι'),
    ('d105', 344, 'b', -1, 'τῶν\nδὲ ἀέρα', 'τὸν\nδὲ ἀέρα'),
]

# round 2: "unsure" or "unread" answers applied all the same, because they put the doubt where the print has it (a word read from the
# sense where round 1 also read it so, a letter not read where the file named it): the mark of doubt stays. d051 (æ or a) is not
# applied: the reader could not tell the letter and gave the grammar's form.
R2_APPLY = {'d001', 'd003', 'd010', 'd022', 'd023', 'd028', 'd032', 'd036', 'd063', 'd076'}
# d022: the file's stop after the first I is not in the print ("I[?]I." = III)
FIX2 = {'d022': ('I. [?].', 'I[?]I.')}
EXTRA2 = [('d059', 59, 'n', 1, 'munere vita,', 'munere vitæ,')]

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

def answers(rnd):
    pat = 'v*.json' if rnd == 1 else 'w*.json'
    V = {}
    for f in sorted(glob.glob(os.path.join(D, 'out', pat))):
        for v in json.load(open(f)).get('items', []): V[v['id']] = v
    return V

def apply(write, rnd=1):
    rows = {r['id']: r for r in json.load(open(os.path.join(D, 'items.json')))}
    V = answers(rnd)
    if rnd == 2: rows = {k: r for k, r in rows.items() if k in V}
    W = os.path.join(D, 'written.json'); done = json.load(open(W)) if os.path.exists(W) else []   # ids already written to the page files
    pages, stat, log = {}, collections.Counter(), []
    for k, r in rows.items():
        if k in done: stat['written before'] += 1; continue
        v = V.get(k)
        if not v: stat['no answer'] += 1; continue
        new, st = v.get('reading', ''), v.get('status', '')
        if rnd == 1 and k in HOLD: stat['held'] += 1; log.append((k, r['scan'], r['old'], r['old'], 'held: ' + v.get('note', ''))); continue
        if (st != 'read' and not (rnd == 2 and k in R2_APPLY)) or not new: stat[r['kind'] + ' ' + (st or 'no reading')] += 1; log.append((k, r['scan'], r['old'], r['old'], st + ': ' + v.get('note', ''))); continue
        if new == r['old']: stat[r['kind'] + ' confirmed'] += 1; log.append((k, r['scan'], r['old'], new, v.get('note', ''))); continue
        old = r['old']; fx = FIX if rnd == 1 else FIX2
        if k in fx: old, new = fx[k]
        P = pages.setdefault(r['scan'], page(r['scan']))
        fld = (P, 'body') if r['zone'] == 'b' else (P['notes'][r['note']], 'text'); t = fld[0][fld[1]]
        occ = [m.start() for m in re.finditer(re.escape(old), t)]   # the occurrence nearest the place (earlier readings move it a little)
        i = (min(occ, key=lambda x: abs(x - r['start'])) if r['start'] >= 0 else occ[0]) if occ else -1
        if i < 0:   # applied before (the page file already has the reading), or the words are gone
            if new in t[max(0, r['start'] - 40):r['start'] + len(new) + 40] if r['start'] >= 0 else new in t: stat['applied before'] += 1; continue
            stat['not placed'] += 1; print('not placed', k, r['scan'], old); continue
        fld[0][fld[1]] = t[:i] + new + t[i + len(old):]
        stat[r['kind'] + ' changed'] += 1; log.append((k, r['scan'], old, new, v.get('note', '')))
    tag = 'EXTRA' if rnd == 1 else 'EXTRA2'
    if tag not in done:
        for k, s, z, ni, old, new in (EXTRA if rnd == 1 else EXTRA2):
            P = pages.setdefault(s, page(s)); fld = (P, 'body') if z == 'b' else (P['notes'][ni], 'text')
            t = fld[0][fld[1]]
            if t.count(old) == 0 and t.count(new) == 1: stat['applied before'] += 1; continue
            assert t.count(old) == 1, (k, old, t.count(old))
            fld[0][fld[1]] = t.replace(old, new); stat['outside the place, changed'] += 1; log.append((k + '+', s, old, new, 'seen on the crop of ' + k))
    for k, s, o, n, note in log:
        if o != n: print(k, s, repr(o), '->', repr(n), '|', note[:110])
    print(dict(stat))
    if write:
        json.dump([{'id': k, 'scan': s, 'old': o, 'new': n, 'note': note} for k, s, o, n, note in log],
                  open(os.path.join(D, 'applied%s.json' % ('' if rnd == 1 else '_r2')), 'w'), ensure_ascii=False, indent=1)
        json.dump(sorted(set(done) | {x[0] for x in log if x[2] != x[3] and not x[0].endswith('+')} | {tag}), open(W, 'w'))
        for s, P in pages.items():
            f = os.path.join(TR, 's%04d.json' % s); ind = 1 if open(f).read(2) == '{\n' else None   # keep each file's layout
            json.dump(P, open(f, 'w'), ensure_ascii=False, indent=ind)
        print('written', len(pages), 'pages')

# ---------- glosses (layers/glosses.json) after the readings of round 1 ----------
ED = 'grotius-de-veritate-1724'
N_ = None   # a note to drop
GLOSS = {
    # runs whose words changed
    'g30': {'note': N_},
    'g260': {'text': 'περιέποντες', 'translation': 'upholding (the resurrection)', 'note': N_},
    'g265': {'text': 'ένων χρόνων, εἰς ὃ νῦν ἐσμὲν ἀποκαταστήσεσθαι σχῆμα', 'note': 'Begins with the end of εἰλυμένων, cut from the run before.'},
    'g288': {'translation': 'Strife, the destroyer of mortals, goes about shrieking emptily, sister of man-slaying Neikos (Contention) and of Eris',
             'note': 'The last word, ἔριδος, is cut between this run and the next.'},
    'g289': {'note': 'Begins with the end of ἔριδος, cut from the run before.'},
    'g290': {'text': 'περὶ πάντα κυλίνδεται· αὐτὰρ ἔπειτα Ἔς τε βροτὸς στήριξε κάρη, καὶ ἐς ἐλπίδα βάλλει',
             'translation': 'rolls about all things; but then it settles on the head of mortals and casts them into hope.', 'note': N_},
    'g332': {'text': 'κατὰ', 'translation': 'against (κατὰ δὲ τῶν, "but against those that")', 'note': N_},
    'g410': {'note': 'The Greek breaks off after τὸν Δανιῆλον; the sense is completed by the Latin (Daniel honoured by God).'},
    'g446': {'text': 'ὥσπερ ὁ ἡμέτερος λόγος ἐκ τοῦ νοῦ γινεταινοούμενος', 'translation': 'just as our word comes to be from the mind, being conceived',
             'note': 'The print runs γίνεται and νοούμενος together.'},
    # notes that spoke of a doubt now settled
    'g2': {'note': 'Opens with the ending -ας of the word cut in the run before. The run ends before κατὰ: καὶ κατὰ τὸ εἰκός, "and in all likelihood".'},
    'g3': {'note': 'The run starts after κατὰ and is cut in mid-word at περι- (περιεσῶσθαι, "have been preserved").'},
    'g7': {'note': N_}, 'g9': {'note': N_}, 'g11': {'note': N_},
    'g10': {'note': 'With οὐκ before it (the run before): "man is not an aquatic animal but a land animal".'},
    'g94': {'note': 'The run is cut in mid-word at κεκ- (κεκτήμεθα, "we possess"); the next run completes it.'},
    'g259': {'note': 'The participle περιέποντες follows in the next run.'},
    'g264': {'note': 'The last word, εἰλυμένων ("revolved"), is cut between this run and the next.'},
    'g267': {'note': 'The verb προσραίνεται, "is sprinkled", is split between this run and the next.'},
    'g268': {'note': 'Begins with the end of προσραίνεται, split from the run before.'},
    'g283': {'note': 'Begins in the middle of the sentence; the article τὸν stands between this run and the one before.'},
    'g291': {'note': N_},
    'g296': {'note': 'The text continues in the next runs.'},
    'g297': {'note': 'The Latin (ex inertia) supports "slackness".'},
    'g298': {'note': N_}, 'g305': {'note': N_}, 'g309': {'note': N_}, 'g334': {'note': N_}, 'g445': {'note': N_},
    'g315': {'note': 'The next word is τὸν, "him"; its τ ends this run.'},
    'g355': {'note': 'The run ends inside ἑλομένου, "of the one who chooses".'},
    'g360': {'note': 'The run ends with the τ of τῶν; the sentence continues in the following runs.'},
    'g361': {'note': 'The last word, τὸν, is cut between this run and the next.'},
    'g365': {'note': 'The run ends with the τ of τὸν.'}, 'g366': {'note': 'The run ends with the τ of τὸν.'},
    'g375': {'note': 'The run begins inside οὗτος and ends inside οὐρανοῦ, which the next run completes.'},
    'g376': {'note': 'Begins with the end of οὐρανοῦ, "heaven", cut from the run before.'},
    'g377': {'note': 'The verb τρέπεσθαι, "to be changed", is cut between this run and the next.'},
}

# round 2 (glosses <old text.json> <date> --round 2)
GLOSS2 = {
    'g1': {'note': 'The run stops in mid-word; the next run begins with the ending of χωρίτας, as printed (for χωρίσας).'},
    'g13': {'note': "The word before this run prints as [?]φ: its vowel is not clear and no apostrophe printed; the sense wants ὑφ' ἑαυτῇ."},
    'g133': {'note': 'The run is cut in mid-word at ἐπιχ-; the print has ἐπιχαρίοισι, a misprint for ἐπιχωρίοισι, "natives".'},
    'g134': {'translation': '(to the natives) it furnished', 'note': 'Completes ἐπιχαρίοισι (so printed, for ἐπιχωρίοισι) παρίχετο, "it provided for the natives".'},
    'g208': {'text': 'τῶν Βαιτυλί[?]ν', 'note': 'The ending is not clear in the print: -ίων or -ίαν.'},
    'g338': {'text': 'οὖκ', 'note': 'Printed οὖκ, a misprint for οὖν.'},
    'g350': {'text': 'Σῶμα μὲν', 'note': 'The next word is doubtful in the print: [ἀδεξίβιν?].'},
    'g351': {'text': 'βασάνοις αἰεὶ προβέβληται. Ψυχὴ δ᾽ εὐσεβέων εἰς οὐράνιον πόλον ἵζει',
             'note': 'The word before, [ἀδεξίβιν?], is doubtful in the print: the δ is clear, the letters after ε crowded and smudged. From the Latin (invalidos dolores) the sense is of a feeble or short-lived body.'},
    'g367': {'text': 'δερματινὸν οὐχ ἁγνὸν προσήκει διατηρεῖν, καὶ με',
             'note': 'The sense is a rhetorical question, as the Latin shows: should not the outermost leather garment (the body) be kept pure? The print has με before ἁγνοῦ, where the sense wants μεθ᾽ ("with").'},
}

def glosses(old_path, day, table=None):
    GLOSS_ = GLOSS if table is None else table
    import difflib
    O = {u['id']: u for u in json.load(open(old_path))['units']}
    F = os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'); L = json.load(open(F))
    Nw = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
    def part(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']
    st = collections.Counter(); sm = {}
    for g in L['items']:
        p, a, b = g['at'][0]; ot, nt = part(O[g['unit']], p), part(Nw[g['unit']], p); fix = GLOSS_.get(g['id'], {})
        assert ot[a:b] == g['text'], g['id']
        key = (g['unit'], p)
        if key not in sm: sm[key] = difflib.SequenceMatcher(None, ot, nt, autojunk=False).get_opcodes()
        def mp(x):   # the new offset of old offset x (in an unchanged stretch), else the start of the changed stretch
            for tag, i1, i2, j1, j2 in sm[key]:
                if i1 <= x < i2: return j1 + (x - i1) if tag == 'equal' else j1
            return len(nt)
        na = mp(a); nb = mp(b - 1) + 1
        want = fix.get('text', nt[na:nb] if nt[na:nb] == g['text'] else None)
        if want is None:   # the run's own words changed: take the mapped span
            want = nt[na:nb]; st['text changed'] += 1
        if nt[na:na + len(want)] != want:
            hits = [m.start() for m in re.finditer(re.escape(want), nt)]
            assert hits, (g['id'], want); na = min(hits, key=lambda h: abs(h - na)); st['placed by text'] += 1
        nb = na + len(want)
        if [na, nb] != [a, b]: st['moved'] += 1
        g['at'] = [[p, na, nb]]; g['text'] = want
        if 'translation' in fix: g['translation'] = fix['translation']; st['translation'] += 1
        if 'note' in fix:
            if fix['note'] is None: g.pop('note', None)
            else: g['note'] = fix['note']
            st['note'] += 1
    for g in L['items']:
        p, a, b = g['at'][0]; assert part(Nw[g['unit']], p)[a:b] == g['text'], g['id']
    L['date'] = day
    if 'In version 1.1' not in L['description']:
        L['description'] += (' In version 1.1 the glosses on the places read again from the page images were moved to the new text, and their '
                             'notes, and the translation where the reading changed the sense, revised by Claude Opus.')
    json.dump(L, open(F, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(dict(st), 'glosses', len(L['items']), 'all quote their passage')

def passes(old_path):
    import difflib
    O = {u['id']: u for u in json.load(open(old_path))['units']}
    Nw = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
    def part(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']
    st = collections.Counter(); sm = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'editions', ED, 'passes', '*.json'))):
        P = json.load(open(f)); ch = False
        for r in P['rows']:
            new_at = []
            for p, a, b in r['at']:
                ot, nt = part(O[r['unit']], p), part(Nw[r['unit']], p)
                if ot == nt: new_at.append([p, a, b]); continue
                key = (r['unit'], p)
                if key not in sm: sm[key] = difflib.SequenceMatcher(None, ot, nt, autojunk=False).get_opcodes()
                def mp(x, end=False):
                    for tag, i1, i2, j1, j2 in sm[key]:
                        if i1 <= x < i2 or (end and x == i2): return j1 + (x - i1) if tag == 'equal' else (j2 if end else j1)
                    return len(nt)
                na, nb = mp(a), mp(b - 1) + 1
                new_at.append([p, na, nb])
            if new_at != r['at']:
                r['at'] = new_at; ch = True; st['moved'] += 1
                if len(new_at) == 1:
                    p, a, b = new_at[0]; nt = part(Nw[r['unit']], p)
                    if nt[a:b] != r['passage']: r['passage'] = nt[a:b]; st['passage changed'] += 1
        for r in P['rows']:
            if len(r['at']) == 1:
                p, a, b = r['at'][0]; assert part(Nw[r['unit']], p)[a:b] == r['passage'], (f, r['id'])
        if ch: json.dump(P, open(f, 'w'), ensure_ascii=False, indent=1); st['files'] += 1
    print(dict(st))

# ---------- round 2: the second look ----------
CROPS2 = os.path.join(D, 'crops2'); PROMPT2 = os.path.join(ROOT, 'tools', 'transcription', 'VER24_DOUBTS2_PROMPT.md')
ASK2 = {   # what round 1 left open, in the reader's words, as the question of round 2
    'd004': 'Round 1 read χωρίτας, a τ where the sense wants σ (χωρίσας). Look again at the letter after ί: τ or σ?',
    'd012': 'Round 1 read ἐπιχαρίοισι, an α where the sense wants ω (ἐπιχωρίοισι). Look again at the letter after χ: α or ω?',
    'd042': 'Round 1 saw only μ and ε, then a speck, where the sense wants μεθ᾽. Is there a θ, an apostrophe or a compendium sign?',
    'd064': 'Find "Abrama autem in Damaſcena regione" (round 1 thought it stands on the page before, scan 85) and read the last letter of Abrama: italic a or æ.',
    'd114': 'Read the last letter of Abrama in "Abrama habitaculum" (Abra- / ma at a line break, at the head of the notes; the round 1 reader of d064 saw it in this crop): italic a or æ.',
}
MORE_PAGES = {'d064': [85]}   # d114 stands in the crop of d064 (round 1 saw it there)

def region(L, zone):
    w, h = L['size']
    if zone == 'b':
        b = L['body']; return (max(0, L['x'][0] - 15), max(0, b[0][0] - 40), min(w, L['x'][1] + 15), min(h, b[-1][1] + 40))
    cols = [c for c in L['notes'] if c['lines']]
    top = min(c['lines'][0] for c in cols) - 40; bot = max(c['lines'][-1] for c in cols) + 40
    return (max(0, L['x'][0] - 15), max(0, top), min(w, L['x'][1] + 15), min(h, bot))

def save(im, box, f, name):
    c = im.crop(box); c = c.resize((int(c.width * f), int(c.height * f)), Image.LANCZOS); c.save(os.path.join(CROPS2, name), quality=92)
    return os.path.join(CROPS2, name)

def prep2():
    os.makedirs(CROPS2, exist_ok=True)
    for f in glob.glob(os.path.join(CROPS2, '*.jpg')): os.remove(f)
    rows = json.load(open(os.path.join(D, 'items.json'))); V = answers(1)
    if not any(r['id'] == 'd114' for r in rows):   # the second Abrama of scan 86, asked "twice" in round 1
        P = page(86); t = P['notes'][0]['text']; st = t.find('Abrama habitaculum'); r0 = next(r for r in rows if r['id'] == 'd064')
        rows.append(dict(r0, id='d114', old='Abrama habitaculum', start=st, kind='remark',
                         context=t[max(0, st - 160):st] + '⟦Abrama habitaculum⟧' + t[st + 18:st + 178]))
        json.dump(rows, open(os.path.join(D, 'items.json'), 'w'), ensure_ascii=False, indent=1)
    todo = [r for r in rows if r['id'] in HOLD or r['id'] == 'd114' or V.get(r['id'], {}).get('status') in ('unsure', 'unread', 'not in crop')]
    lay = {}; lines = []; shared = {}
    for r in todo:
        s = r['scan']; P = page(s); L = lay.setdefault(s, layout(s, P)); im = Image.open(os.path.join(PNG, 's%04d.png' % s)).convert('L')
        v = V.get(r['id'], {}); nic = v.get('status') == 'not in crop'; imgs = []
        if not nic:
            # the crop of round 1 for orientation; its box enlarged three times (the text 2.5 times), in a left and a right half
            imgs.append(('the crop of round 1', r['crop']))
            x0, y0, x1, y1 = r['box']; mid = (x0 + x1) // 2; f = 2.5 if r['zone'] == 'b' else 3
            imgs.append(('left half, enlarged', save(im, (x0, y0, mid + 40, y1), f, '%s_z1.jpg' % r['id'])))
            imgs.append(('right half, enlarged', save(im, (mid - 40, y0, x1, y1), f, '%s_z2.jpg' % r['id'])))
        elif (s, r['zone'], tuple(MORE_PAGES.get(r['id'], []))) in shared:   # the same pages as an item before: the same images
            imgs = shared[(s, r['zone'], tuple(MORE_PAGES.get(r['id'], [])))]
        else:
            shared[(s, r['zone'], tuple(MORE_PAGES.get(r['id'], [])))] = imgs
            for ps in [s] + MORE_PAGES.get(r['id'], []):
                Pp = page(ps); Lp = lay.setdefault(ps, layout(ps, Pp)); imp = Image.open(os.path.join(PNG, 's%04d.png' % ps)).convert('L')
                bx = region(Lp, r['zone']); x0, y0, x1, y1 = bx
                imgs.append(('scan %d, the whole %s' % (ps, 'text' if r['zone'] == 'b' else 'notes'), save(imp, bx, 1, '%s_s%04d_all.jpg' % (r['id'], ps))))
                if r['zone'] == 'b':   # four bands of the text, 1.5 times
                    hh = (y1 - y0) // 4
                    for k in range(4):
                        imgs.append(('scan %d, text band %d of 4' % (ps, k + 1), save(imp, (x0, y0 + k * hh - 30 if k else y0, x1, min(y1, y0 + (k + 1) * hh + 30)), 1.5, '%s_s%04d_b%d.jpg' % (r['id'], ps, k + 1))))
                else:                  # each note column in an upper and a lower half, twice
                    for c, col in enumerate([c for c in Lp['notes'] if c['lines']]):
                        cx0, cx1 = max(0, col['x'][0] - 15), min(Lp['size'][0], col['x'][1] + 15); hh = (y1 - y0) // 2
                        for k in range(2):
                            imgs.append(('scan %d, %s column, %s half' % (ps, 'left' if c == 0 else 'right', 'upper' if k == 0 else 'lower'),
                                         save(imp, (cx0, y0 if k == 0 else y0 + hh - 40, cx1, y0 + hh + 40 if k == 0 else y1), 2, '%s_s%04d_c%d%d.jpg' % (r['id'], ps, c + 1, k + 1))))
        # the file text as it stands now (round 1 changed letters near some places)
        t = P['body'] if r['zone'] == 'b' else P['notes'][r['note']]['text']; occ = [m.start() for m in re.finditer(re.escape(r['old']), t)]
        if occ and r['start'] >= 0: r = dict(r, start=min(occ, key=lambda x: abs(x - r['start']))); r['context'] = context(P, r)[0]
        q = ASK2.get(r['id'], r['question'])
        r1 = 'status %s, reading %s: %s' % (v.get('status', ''), v.get('reading', ''), v.get('note', '')) if v else 'not asked'
        lines.append('ITEM %s | scan %d (p. %s) | %s | %s\nQUESTION: %s\nROUND 1: %s\nIMAGES:\n%s\nFILE TEXT (the place in ⟦ ⟧): %s\n' % (
            r['id'], s, P.get('page', ''), r['where'], r['kind'], q, r1, '\n'.join('- %s: %s' % (a, b) for a, b in imgs), r['context'].replace('\n', ' / ')))
    open(os.path.join(BAT, 'w01.txt'), 'w').write('\n'.join(lines))
    job = 'Read %s and follow it. Batch w01: %s (%d items). Write: %s' % (PROMPT2, os.path.join(BAT, 'w01.txt'), len(todo), os.path.join(D, 'out', 'w01.json'))
    J = os.path.join(D, 'jobs2.txt')   # the jobs file of the second round; other jobs in it (Thomasius, tho_doubts.py) are kept
    keep = [l for l in (open(J).read().splitlines() if os.path.exists(J) else []) if 'Batch w01' not in l]
    open(J, 'w').write('\n'.join([job] + keep) + '\n')
    print('round 2:', len(todo), 'items', len(glob.glob(os.path.join(CROPS2, '*.jpg'))), 'images')

if __name__ == '__main__':
    if sys.argv[1] == 'prep': prep()
    elif sys.argv[1] == 'prep2': prep2()
    elif sys.argv[1] == 'glosses': glosses(sys.argv[2], sys.argv[3], GLOSS2 if '--round' in sys.argv else None)
    elif sys.argv[1] == 'passes': passes(sys.argv[2])
    else: apply('--write' in sys.argv, 2 if '--round' in sys.argv and sys.argv[sys.argv.index('--round') + 1] == '2' else 1)
