# mvg_fr_crops.py: the French of the Vindiciae Gallicae (mackintosh-vindiciae-1791) for a reading letter by letter on the page
# images of the two copies of the third edition (the ECCO film and the Osmania copy, DLI 81047).
# Items: the French runs of the gloss layer (25), the French titles and references of the notes and the French words in the English
# (EXTRA, WORDS below); runs of one part less than GAP characters apart make one item. Each item is found in the djvu OCR of each copy
# (word alignment, as tools/transcription/mvg_qc.py) and the lines that hold it are cut from the page image, one crop for each leaf.
# Usage: python3 tools/transcription/mvg_fr_crops.py   -> work/mackintosh/vgfr/items.json, crops/*.jpg, batch_NN.txt, jobs_read.json
#        python3 tools/transcription/mvg_fr_crops.py check   -> after the first reading (out_NN.json): batch2_NN.txt, jobs_check.json
# The readings that differ from the text after the check (out2_NN.json) go into FIX_VG of mvg_data.py, each with its item.
import difflib, html, json, os, re, subprocess, sys, time, unicodedata
from collections import defaultdict
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'mackintosh'); OUT = os.path.join(W, 'vgfr')
ED = os.path.join(ROOT, 'editions', 'mackintosh-vindiciae-1791')
COPIES = [('film', 'bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791_0', 'james-sir_1791_0'),
          ('dli', 'dli81047', 'dli81047')]
IAID = {'dli81047': 'in.ernet.dli.2015.81047'}
GAP = 250
# French titles and references of the notes (unit, part, the words as the text has them)
EXTRA = [('S1.11', 'n0', 'Histoire de la Revolution en 1789'),
         ('S1.20', 'n0', 'Lettre du Roi pour la convocation des Etats Generaux & reglement pour l’execution des lettres de convocation, donné le 24 Janvier'),
         ('S1.22', 'n0', 'Discours de M. Lally Tolendahl à l’Assemblée Nationale. 31 Aout, 1789, dans ses Pieces Justificatifs'),
         ('S1.55', 'n0', 'Adresse aux François par l’Eveque d’Autun—11 Fevrier 1790'),
         ('S2.12', 'n1', 'sur l’Instruction Publique'),
         ('S3.4', 'n0', 'Addresse aux François, 11 Fev. 1790'),
         ('S3.12', 't', 'Exposé de Mounier'),
         ('S3.17', 'n0', 'Procedure Criminelle fait au Chatelet de Paris, &c. deux Parties'),
         ('S3.20', 'n0', 'Discours de M. l’Abbé Maury dans l’Assemblée Nationale, 1 Octobre, 1790'),
         ('S4.13', 'n1', 'Procès verbaux'),
         ('S4.26', 'n1', 'Decret sur la nouvelle Division du Royaume'),
         ('S4.26', 'n1', 'Procés Verbal'),
         ('S4.31', 'n1', 'Lettre au Roi'),
         ('S4.31', 'n1', 'Sur l’Etat de France'),
         ('S4.43', 'n0', 'Rapport fait au Roi dans son Conseil, par le premier Ministre des Finances, à Versailles, le 11 Sept.'),
         ('S4.48', 'n0', 'Considerations sur le Gouvernement de Pologne')]
# Items the alignment does not find on the film (copy 1), or finds on the wrong leaf (F22: the next page): the film leaf, the first
# OCR word of the item's lines there and the number of words to cut (found by hand in the djvu OCR, round 1 of the reading)
FILM_AT = {}
# Items read on copy 2 only in round 1 (the djvu OCR of copy 1 had lost its notes, <LINE x-struct="caption">, or the crop was of the
# next page): checked in round 2 on both copies
RECHECK = {'F12', 'F18', 'F22', 'F25'}
# French words in the English, each place (accented, or a word that could carry an accent)
WORDS = ['Abbé', 'Curé', 'Dauphiné', 'Chatelet', 'Etat', 'Etats', 'Eveque', 'Orleans', 'Generaux']


def norm(t):
    t = ''.join(c for c in unicodedata.normalize('NFKD', html.unescape(t)) if not unicodedata.combining(c))
    t = t.lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t).replace('-', '')
    return t


def wspans(t):
    """The words of t with their character spans: [(word, start, end)]."""
    out = []
    for m in re.finditer(r"[^\W_]+", t):
        for w in re.findall(r'[a-z0-9]+', norm(m.group())): out.append((w, m.start(), m.end()))
    return out


def parts(u): return [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]


def stream(f):
    x = open(os.path.join(W, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    ws, pos, size, lines = [], [], [], defaultdict(list)
    for leaf, o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)):
        size.append((int(re.search(r'width="(\d+)"', o).group(1)), int(re.search(r'height="(\d+)"', o).group(1))))
        for ln in re.findall(r'<LINE[^>]*>(.*?)</LINE>', o, re.S):   # notes are <LINE x-struct="caption">
            el = re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)[^"]*"[^>]*>([^<]*)</WORD>', ln)
            if el: lines[leaf].append((min(int(e[0]) for e in el), min(int(e[3]) for e in el), max(int(e[2]) for e in el), max(int(e[1]) for e in el)))
            for e in el:
                c = (leaf, int(e[0]), int(e[3]), int(e[2]), int(e[1]))   # leaf, left, top, right, bottom
                for w in re.findall(r'[a-z0-9]+', norm(e[4])): ws.append(w); pos.append(c)
    idx = defaultdict(list)
    for i in range(len(ws) - 3): idx[tuple(ws[i:i + 4])].append(i)
    return ws, pos, idx, size, lines


def locate(S, A, i0, i1, leaves):
    """The OCR boxes of the words A[i0:i1] (A with context words around them), on the given leaves of the copy."""
    ws, pos, idx, size, lines = S
    ok = [j for j in range(len(ws)) if pos[j][0] in leaves]
    if not ok: return []
    lo, hi = ok[0], ok[-1] + 1
    hits = sorted((q, i) for i in range(len(A) - 3) for q in [[x for x in idx.get(tuple(A[i:i + 4]), ()) if lo <= x < hi]] if len(q) == 1)
    hits = [(q[0], i) for q, i in hits]
    if hits:
        c = sorted(p - i for p, i in hits)[len(hits) // 2]
        near = [(p, i) for p, i in hits if abs((p - i) - c) < 2 * len(A) + 100]
        a = max(lo, min(p - i for p, i in near) - 30); b = min(hi, max(p + len(A) - i for p, i in near) + 30)
    else: a, b = lo, hi   # no anchor: the whole of the leaves
    sm = difflib.SequenceMatcher(None, A, ws[a:b], autojunk=False)
    got = {}
    for blk in sm.get_matching_blocks():
        if blk.size >= (2 if hits else 3):
            for k in range(blk.size): got[blk.a + k] = a + blk.b + k
    inside = sorted(got[k] for k in range(i0, i1) if k in got)
    if not inside:   # the item's own words not read: the words on both sides
        left = [got[k] for k in range(i0 - 1, -1, -1) if k in got][:1]; right = [got[k] for k in range(i1, len(A)) if k in got][:1]
        inside = sorted(left + right)
    if not inside: return []
    return [pos[j] for j in range(inside[0], inside[-1] + 1)]


def image(f, short, leaf):
    for d in ('img', 'dl_vgfr'):
        p = os.path.join(W, d, '%s_%d.jpg' % (short, leaf))
        if os.path.exists(p): return p
    p = os.path.join(W, 'dl_vgfr', '%s_%d.jpg' % (short, leaf)); os.makedirs(os.path.dirname(p), exist_ok=True)
    for i in range(8):
        r = subprocess.run(['curl', '-sL', '--fail', '-o', p + '.part', 'https://archive.org/download/%s/page/n%d_w1800.jpg' % (IAID.get(f, f), leaf)])
        if r.returncode == 0: os.rename(p + '.part', p); return p
        time.sleep(4)
    raise SystemExit('no image %s %d' % (f, leaf))


def crop(S, f, short, boxes, name):
    """One crop for each leaf: the lines of the boxes, one line above and below, the width of the text block."""
    ws, pos, idx, size, lines = S
    out = []
    for leaf in sorted({b[0] for b in boxes}):
        bb = [b for b in boxes if b[0] == leaf]
        t0, b0 = min(b[2] for b in bb), max(b[4] for b in bb)
        ls = sorted(lines[leaf], key=lambda l: l[1])
        hs = sorted(l[3] - l[1] for l in ls) or [60]; lh = hs[len(hs) // 2]
        x0 = min(l[0] for l in ls if l[2] - l[0] > 0.3 * size[leaf][0]) if ls else 0
        x1 = max(l[2] for l in ls if l[2] - l[0] > 0.3 * size[leaf][0]) if ls else size[leaf][0]
        im = Image.open(image(f, short, leaf)).convert('L'); s = im.size[0] / size[leaf][0]
        y0 = max(0, int((t0 - 1.6 * lh) * s)); y1 = min(im.size[1], int((b0 + 1.6 * lh) * s))
        c = im.crop((max(0, int((x0 - 40) * s)), y0, min(im.size[0], int((x1 + 40) * s)), y1))
        if c.size[0] > 1500: c = c.resize((1500, int(c.size[1] * 1500 / c.size[0])), Image.LANCZOS)
        p = os.path.join(OUT, 'crops', '%s_%s_%d.jpg' % (name, short.split('_')[0] if short == 'dli81047' else 'film', leaf))
        c.save(p, quality=90); out.append(p)
    return out


def items():
    T = json.load(open(os.path.join(ED, 'text.json'), encoding='utf-8'))['units']
    G = json.load(open(os.path.join(ED, 'layers', 'glosses.json'), encoding='utf-8'))['items']
    U = {u['id']: u for u in T}
    spans = defaultdict(list)
    for g in G:
        if g['lang'] != 'fr': continue
        for p, a, b in g['at']: spans[(g['unit'], p)].append((a, b))
    for uid, p, s in EXTRA:
        t = dict(parts(U[uid]))[p]; assert t.count(s) == 1, (uid, p, s, t.count(s)); a = t.index(s); spans[(uid, p)].append((a, a + len(s)))
    for u in T:
        for p, t in parts(u):
            for m in re.finditer(r'\b(%s)\b' % '|'.join(WORDS), t):
                if not any(a <= m.start() < b for a, b in spans[(u['id'], p)]): spans[(u['id'], p)].append((m.start(), m.end()))
    out = []
    order = {u['id']: i for i, u in enumerate(T)}
    for (uid, p), ss in sorted(spans.items(), key=lambda k: (order[k[0][0]], k[0][1])):
        ss = sorted(ss); grp = [list(ss[0])]
        for a, b in ss[1:]:
            if a - grp[-1][1] < GAP: grp[-1][1] = max(grp[-1][1], b)
            else: grp.append([a, b])
        t = dict(parts(U[uid]))[p]
        for a, b in grp:
            out.append({'id': 'F%02d' % (len(out) + 1), 'unit': uid, 'part': p, 'at': [a, b], 'text': t[a:b],
                        'before': t[max(0, a - 80):a], 'after': t[b:b + 60]})
    return out, U


def make():
    os.makedirs(os.path.join(OUT, 'crops'), exist_ok=True)
    IT, U = items()
    SS = {f: stream(f) for _, f, _ in COPIES}
    for it in IT:
        t = dict(parts(U[it['unit']]))[it['part']]
        a, b = it['at']; W0 = wspans(t)
        i0 = next((k for k, w in enumerate(W0) if w[2] > a), len(W0)); i1 = next((k for k, w in enumerate(W0) if w[1] >= b), len(W0))
        lo, hi = max(0, i0 - 10), min(len(W0), i1 + 10)
        A = [w[0] for w in W0[lo:hi]]
        it['crops'] = {}
        fl = [q['leaf'] for q in U[it['unit']]['pages']]   # the film's leaves of the unit; the Osmania copy runs 2 to 4 leaves ahead
        for cname, f, short in COPIES:
            leaves = set(range(min(fl), max(fl) + 2)) if cname == 'film' else set(range(min(fl) + 1, max(fl) + 7))
            boxes = locate(SS[f], A, i0 - lo, i1 - lo, leaves)
            if cname == 'film' and it['id'] in FILM_AT:
                leaf, w0, nw = FILM_AT[it['id']]; ws, pos = SS[f][0], SS[f][1]; w0 = re.findall(r'[a-z0-9]+', norm(w0))[0]
                j = next(j for j in range(len(ws)) if pos[j][0] == leaf and ws[j] == w0)
                boxes = pos[j:j + nw]
            it['crops'][cname] = crop(SS[f], f, short, boxes, it['id']) if boxes else []
        print(it['id'], it['unit'], it['part'], len(it['text']), {k: len(v) for k, v in it['crops'].items()}, it['text'][:50])
    json.dump(IT, open(os.path.join(OUT, 'items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # batches: about 20 items each, for a first reading (Claude Sonnet)
    n = max(1, round(len(IT) / 20)); size = -(-len(IT) // n); jobs = []
    for k in range(n):
        B = IT[k * size:(k + 1) * size]
        p = os.path.join(OUT, 'batch_%02d.txt' % (k + 1))
        with open(p, 'w', encoding='utf-8') as fh:
            for it in B:
                w = it['text'].split()
                fh.write('ITEM %s (%s, %s)\n' % (it['id'], it['unit'], 'text' if it['part'] == 't' else 'note'))
                fh.write('FROM: %s\nTO: %s\n' % (' '.join(w[:3]), ' '.join(w[-3:])))
                fh.write('BEFORE (our text, for finding the place): …%s\n' % it['before'][-60:])
                for cname, _, _ in COPIES:
                    for c in it['crops'][cname]: fh.write('IMAGE %s: %s\n' % ('copy 1' if cname == 'film' else 'copy 2', c))
                fh.write('\n')
        jobs.append({'agent': k + 1, 'model': 'Claude Sonnet', 'batch': 'vgfr-r%d' % (k + 1), 'items': len(B),
                     'images': sum(len(v) for it in B for v in it['crops'].values()),
                     'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (os.path.join(ROOT, 'tools', 'transcription', 'FRENCH_READ_PROMPT_MVG.md'), p,
                                                                                  os.path.join(OUT, 'out_%02d.json' % (k + 1)))})
    json.dump(jobs, open(os.path.join(OUT, 'jobs_read.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(IT), 'items', n, 'batches', sum(j['images'] for j in jobs), 'images')


def fold_cmp(t):
    """What the comparison ignores: long s, the shape of quotation marks and apostrophes, spaces."""
    t = unicodedata.normalize('NFC', t).replace('ſ', 's').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', t).strip()


def diff_words(a, b):
    """The differing stretches of two readings, word by word: [(ours, theirs)]."""
    A, B = fold_cmp(a).split(' '), fold_cmp(b).split(' ')
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if tag != 'equal': out.append((' '.join(A[i1:i2]), ' '.join(B[j1:j2])))
    return out


def check():
    IT = {it['id']: it for it in json.load(open(os.path.join(OUT, 'items.json'), encoding='utf-8'))}
    R = {}
    for f in sorted(os.listdir(OUT)):
        if re.fullmatch(r'out_\d+\.json', f):
            for r in json.load(open(os.path.join(OUT, f), encoding='utf-8'))['items']: R[r['id']] = r
    miss = [k for k in IT if k not in R]
    todo = []
    for k, it in IT.items():
        r = R.get(k)
        if r is None: todo.append((it, None, [])); continue
        d = diff_words(it['text'], r['reading'])
        if d or r.get('unsure') or r.get('copies_differ') or k in RECHECK: todo.append((it, r, d))
    print(len(R), 'read', len(miss), 'missing', miss, len(todo), 'to check')
    n = max(1, -(-len(todo) // 25)); size = -(-len(todo) // n); jobs = []
    for k in range(n):
        B = todo[k * size:(k + 1) * size]
        p = os.path.join(OUT, 'batch2_%02d.txt' % (k + 1))
        with open(p, 'w', encoding='utf-8') as fh:
            for it, r, d in B:
                fh.write('ITEM %s (%s, %s)\n' % (it['id'], it['unit'], 'text' if it['part'] == 't' else 'note'))
                fh.write('READING A: %s\n' % it['text'])
                if r is not None:
                    fh.write('READING B: %s\n' % r['reading'])
                    if d: fh.write('WHERE THEY DIFFER (A | B): %s\n' % ' ; '.join('%s | %s' % (x or '(nothing)', y or '(nothing)') for x, y in d))
                    if r.get('unsure'): fh.write('FIRST READER UNSURE: %s\n' % r['unsure'])
                    if r.get('copies_differ'): fh.write('FIRST READER, COPIES DIFFER: %s\n' % r['copies_differ'])
                    if it['id'] in RECHECK and not r.get('unsure'): fh.write('FIRST READER: read on copy 2 only (copy 1 had no image)\n')
                for cname, _, _ in COPIES:
                    for c in it['crops'][cname]: fh.write('IMAGE %s: %s\n' % ('copy 1' if cname == 'film' else 'copy 2', c))
                fh.write('\n')
        jobs.append({'agent': k + 1, 'model': 'Claude Opus', 'batch': 'vgfr-c%d' % (k + 1), 'items': len(B),
                     'images': sum(len(v) for it, r, d in B for v in it['crops'].values()),
                     'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (os.path.join(ROOT, 'tools', 'transcription', 'FRENCH_CHECK_PROMPT_MVG.md'), p,
                                                                                  os.path.join(OUT, 'out2_%02d.json' % (k + 1)))})
    json.dump(jobs, open(os.path.join(OUT, 'jobs_check.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(n, 'batches')


if __name__ == '__main__':
    {'check': check}.get(sys.argv[1] if len(sys.argv) > 1 else '', make)()
