# mvg_lp_check.py: the Letter to Pitt (mackintosh-letter-pitt-1792) has one copy, the ECCO film; where archive.org's OCR of it
# fails, Winch's reading was not checked. A second OCR of the same film (Tesseract on the page images, work/mackintosh/dl_lp92/,
# tools/transcription/mvg_tess.py) is aligned with the text beside the first. A word of the text that neither OCR reads (as the
# same word, a confusion of a letter, or divided at a line end) is a place to read on the page image; so is a word that both OCRs
# read where the text has none. Places less than three words apart are one place.
# Usage: python3 tools/transcription/mvg_lp_check.py          -> work/mackintosh/lpcheck/places.json, crops/, batch_NN.txt, jobs_read.json
#        python3 tools/transcription/mvg_lp_check.py check    -> after the first reading (out_NN.json): batch2_NN.txt, jobs_check.json
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mvg_align import ROOT, W, Stream, align, crop_lines, wspans

ED = 'mackintosh-letter-pitt-1792'; FILM = 'bim_eighteenth-century_a-letter-to-the-right-ho_mackintosh-james-sir_1792'
OUT = os.path.join(W, 'lpcheck'); IMG = os.path.join(W, 'dl_lp92')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'LP_READ_PROMPT_MVG.md'); PROMPT2 = os.path.join(ROOT, 'tools', 'transcription', 'LP_CHECK_PROMPT_MVG.md')


def shown(t, brk, a, b):
    """t[a:b] with " ¶ " where a line or paragraph of the text ends with no character between (text.json "para")."""
    out = []
    for i in range(max(0, a), min(len(t), b)):
        if i in brk and i > a: out.append(' ¶ ')
        out.append(t[i])
    return ''.join(out)


def parts(u): return [('t', u['text'], u.get('para', []))] + [('n%d' % i, n['text'], n.get('para', [])) for i, n in enumerate(u.get('notes', []))]


def make():
    os.makedirs(os.path.join(OUT, 'crops'), exist_ok=True)
    T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']
    S = {'djvu': Stream.djvu(FILM), 'tess': Stream.tess(os.path.join(OUT, 'tess.json'))}
    places = []; counts = {'words': 0, 'read by both': 0, 'by one': 0, 'by none': 0, 'parts not aligned': 0}
    for u in T:
        lv = [p['leaf'] for p in u['pages']]
        for part, t, brk in parts(u):
            W0 = wspans(t, brk); A = [w[0] for w in W0]
            if not A: continue
            al = {}
            for k, s in S.items():
                ok = [i for i, p in enumerate(s.pos) if min(lv) - 1 <= p[0] <= max(lv) + 2]
                al[k] = align(A, s, ok[0], ok[-1] + 1) if ok and len(A) >= 3 else None
            if all(v is None for v in al.values()):
                counts['parts not aligned'] += 1
                bad = list(range(len(A)))
            else:
                bad = []
                for i in range(len(A)):
                    n = sum(1 for v in al.values() if v and v[0][i])
                    counts['words'] += 1; counts['read by both' if n == 2 else 'by one' if n == 1 else 'by none'] += 1
                    if n == 0: bad.append(i)
                # a word both OCRs read where the text has none (not a number, not the catchword or the word beside it)
                if all(al.values()):
                    for i in range(len(A) + 1):
                        x = set(al['djvu'][1][i]) & set(al['tess'][1][i])
                        x = {w for w in x if not w.isdigit() and len(w) > 1 and w not in A[max(0, i - 1):i + 1]}
                        if x: bad.append(min(i, len(A) - 1))
            bad = sorted(set(bad)); grp = []
            for i in bad:
                if grp and i - grp[-1][-1] <= 3: grp[-1].append(i)
                else: grp.append([i])
            for g in grp:
                i0, i1 = g[0], g[-1] + 1
                a, b = W0[i0][1], W0[i1 - 1][2]
                ocr = {k: ' '.join(s.ws[j] for j in range(min(x for x in v[2][i0:i1] if x is not None), max(x for x in v[2][i0:i1] if x is not None) + 1))
                       if v and any(x is not None for x in v[2][i0:i1]) else '' for k, v in al.items() for s in [S[k]]}
                # the crop: the leaf and lines of the stretch, by the Tesseract alignment, else the djvu's
                crops = []
                for k in ('tess', 'djvu'):
                    v = al[k]
                    if not v: continue
                    js = [x for x in v[2][max(0, i0 - 3):i1 + 3] if x is not None]
                    if not js: continue
                    s = S[k]; boxes = [s.pos[j] for j in range(min(js), max(js) + 1)]
                    for leaf in sorted({bx[0] for bx in boxes}):
                        bb = [bx for bx in boxes if bx[0] == leaf]
                        img = os.path.join(IMG, 'n%d.jpg' % leaf)
                        p = os.path.join(OUT, 'crops', 'L%03d_%d.jpg' % (len(places) + 1, leaf))
                        crops.append(crop_lines(s, img, leaf, min(bx[2] for bx in bb), max(bx[4] for bx in bb), p))
                    break
                places.append({'id': 'L%03d' % (len(places) + 1), 'unit': u['id'], 'part': part, 'at': [a, b], 'text': t[a:b],
                               'context': shown(t, brk, max(0, a - 120), a) + '[[' + shown(t, brk, a, b) + ']]' + shown(t, brk, b, b + 80),
                               'ocr': ocr, 'crops': crops})
    # the page breaks of the second column of appendix No. IX (William Pitt's speech, pp. 13-17), set by COLUMN_LP in
    # tools/transcription/mvg_data.py from the Tesseract boxes: the foot of each page's right half and the head of the next
    from PIL import Image
    U = {u['id']: u for u in T}
    for k, (unit, words, leaf) in enumerate([('App.10.1', 'their consideration; the first', 69), ('App.10.2', 'stitution he was perfectly ready', 70),
                                             ('App.10.2', 'tion, he had reason to think', 71), ('App.10.2', 'the mind of the public, a desire', 72)]):
        t = U[unit]['text']; a = t.index(words); crops = []
        for lf, (y0, y1) in ((leaf - 1, (0.72, 1.0)), (leaf, (0.0, 0.25))):
            im = Image.open(os.path.join(IMG, 'n%d.jpg' % lf)).convert('L'); w, h = im.size
            c = im.crop((int(0.42 * w), int(y0 * h), w, int(y1 * h)))
            if c.size[0] > 1500: c = c.resize((1500, int(c.size[1] * 1500 / c.size[0])), Image.LANCZOS)
            q = os.path.join(OUT, 'crops', 'K%d_%d.jpg' % (k + 1, lf)); c.save(q, quality=88); crops.append(q)
        places.append({'id': 'K%d' % (k + 1), 'kind': 'column', 'unit': unit, 'part': 't', 'at': [a, a], 'text': '',
                       'context': t[max(0, a - 120):a] + '[[PAGE BREAK]]' + t[a:a + 80], 'ocr': {}, 'crops': crops})
    json.dump({'counts': counts, 'places': places}, open(os.path.join(OUT, 'places.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(counts, len(places), 'places', sum(1 for p in places if not p['crops']), 'without a crop')
    batches(places, 'batch', 'out', 'Claude Sonnet', PROMPT, 'jobs_read.json', 'lp-r', 35)


def batches(items, stem, ostem, model, prompt, jobs_name, tag, per, extra=None):
    n = max(1, -(-len(items) // per)); size = -(-len(items) // n); jobs = []
    for k in range(n):
        B = items[k * size:(k + 1) * size]
        p = os.path.join(OUT, '%s_%02d.txt' % (stem, k + 1))
        with open(p, 'w', encoding='utf-8') as fh:
            for it in B:
                fh.write('ITEM %s (%s, %s)\n' % (it['id'], it['unit'], 'text' if it['part'] == 't' else 'note'))
                fh.write('OUR TEXT: …%s…\n' % it['context'].replace('\n', ' '))
                if extra: fh.write(extra(it))
                for c in it['crops']: fh.write('IMAGE: %s\n' % c)
                fh.write('\n')
        jobs.append({'agent': k + 1, 'model': model, 'batch': '%s%d' % (tag, k + 1), 'items': len(B), 'images': sum(len(it['crops']) for it in B),
                     'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (prompt, p, os.path.join(OUT, '%s_%02d.json' % (ostem, k + 1)))})
    json.dump(jobs, open(os.path.join(OUT, jobs_name), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(n, 'batches', jobs_name)


# round 2: the first reading (Claude Sonnet) is checked by Claude Opus where the print differs from our text or the reader was unsure,
# except NOCHECK, where the reader's remark is not a doubt (a drop capital, a faint letter read with no doubt); RECHECK: the
# reader's answer is the same as our text in other letters (L014: the print's ligatures æ); RECROP: the crops did not hold the
# words (the date of the title page, FINIS): a part of the page instead (leaf, fractions of the width and height)
NOCHECK = {'L004', 'L009', 'L032', 'L052'}
RECHECK = {'L014'}
RECROP = {'L003': (2, (0.10, 0.70, 0.90, 0.88)), 'L073': (74, (0.20, 0.10, 0.95, 0.58))}


def check():
    P = json.load(open(os.path.join(OUT, 'places.json'), encoding='utf-8'))['places']
    R = {}
    for f in sorted(os.listdir(OUT)):
        if re.fullmatch(r'out_\d+\.json', f):
            for r in json.load(open(os.path.join(OUT, f), encoding='utf-8'))['items']: R[r['id']] = r
    todo = []
    from PIL import Image
    for p in P:
        r = R.get(p['id'])
        if p['id'] in NOCHECK: continue
        if r is None or not r.get('same') or r.get('unsure') or p['id'] in RECHECK: p['first'] = r; todo.append(p)
        if p['id'] in RECROP:
            leaf, (x0, y0, x1, y1) = RECROP[p['id']]
            im = Image.open(os.path.join(IMG, 'n%d.jpg' % leaf)).convert('L'); w, h = im.size
            c = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
            if c.size[0] > 1500: c = c.resize((1500, int(c.size[1] * 1500 / c.size[0])), Image.LANCZOS)
            q = os.path.join(OUT, 'crops', '%s_%d_page.jpg' % (p['id'], leaf)); c.save(q, quality=88); p['crops'] = [q]
    print(len(R), 'read', len(P) - len(R), 'missing', len(todo), 'to check')

    def extra(it):
        r = it.get('first')
        if not r: return 'FIRST READER: no answer\n'
        return 'FIRST READER: the print reads [[%s]]%s\n' % (r.get('print', ''), ('; unsure: ' + r['unsure']) if r.get('unsure') else '')
    batches(todo, 'batch2', 'out2', 'Claude Opus', PROMPT2, 'jobs_check.json', 'lp-c', 30, extra)


if __name__ == '__main__':
    {'check': check}.get(sys.argv[1] if len(sys.argv) > 1 else '', make)()
