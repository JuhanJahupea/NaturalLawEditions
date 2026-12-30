# Open problems of the Marcus Aurelius edition (TRIAGE job J23): page 249, the places where only the 1742 film reads against the
# text, the note marks of 1742, the advertisement.
# Usage: python3 -I tools/transcription/mam_j23.py prepare|round2|marks (round2 after mam_1749.py round2: it writes the one jobs file of
# round 2; marks writes editions/aurelius-meditations-1742/provenance/marks-1742.json from the readings, for mam_data.py)
# Reads work/aurelius/data.json, qc.json (mam_qc.py), pages.json, the djvu OCR of the 1742 film (work/aurelius/ia/) and the
# Tesseract reading of the leaf of p. 249 (work/aurelius/j23/p249.txt: tesseract 5.3.4, eng, on the leaf image n250).
# - P. 249: the film's OCR has no words on its leaf. The page breaks of the XML before p. 249 and p. 250 are checked against the
#   first and last words Tesseract reads on the leaf (the page body, without the running head, the catchword and the notes).
# - The places where only the 1742 film reads against the text (qc.json, a_only: 447): settled by script where the film's reading
#   is no English word (under five times in the English editions), or a word the OCR makes of the text's (long s, like letters);
#   the rest are read on crops of the film by Claude Sonnet.
# - The note marks: the XML gives the editors' marks (anew on each page of their edition). The script lists the notes of each 1742
#   page in the order of their calls; Claude Opus reads the marks on sample pages, chosen where marks anew on each 1742 page and
#   marks anew in each article would differ, and where a page has four notes or more.
# - The advertisement (last leaf, n311), transcribed from the film for version 1.0: Claude Opus reads it a second time.
# Writes work/aurelius/j23/ (in/, img/, keys.json) and work/open_problems/readers/aurelius_j23_round1.json.
import collections, difflib, json, os, random, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc
import mam_1749 as M

ROOT = mc.ROOT
W = os.path.join(ROOT, 'work', 'aurelius')
J = os.path.join(W, 'j23')
IA42 = 'bim_eighteenth-century_the-meditations-of-the-e_marcus-aurelius-emperor_1742'
PROMPTS = os.path.join(ROOT, 'tools', 'transcription')
JOBS = os.path.join(ROOT, 'work', 'open_problems', 'readers')
SONNET = 25
MARK_PAGES = 12


def even(xs, most):
    """xs cut into the fewest batches of at most most items, of even sizes."""
    n = -(-len(xs) // most) if xs else 0
    return [xs[len(xs) * i // n:len(xs) * (i + 1) // n] for i in range(n)]


def witness42(V):
    return mc.Witness(os.path.join(W, 'ia', IA42 + '_djvu.xml'), IA42, os.path.join(J, 'img'), 'a42', vocab=V)


def p249():
    """The words Tesseract reads at the head and the foot of the body of p. 249, and the text of data.json after the break of
    p. 249 and before that of p. 250."""
    t = open(os.path.join(J, 'p249.txt'), encoding='utf-8').read()
    body = t.split('\n\n')
    lines = [l for l in t.splitlines() if l.strip()]
    first = ' '.join(lines[1:3]); end = None
    for i, l in enumerate(lines):
        if l.strip().rstrip(',') == 'foon': end = lines[i - 1]; catch = l; break
    D = json.load(open(os.path.join(W, 'data.json'), encoding='utf-8'))
    s = json.dumps(D, ensure_ascii=False)
    a = re.search(r'p\. 249 </span>([^<]{0,80})', s).group(1)
    b = re.search(r'([^>]{0,80})<span class=\\"pb\\" data-pg=\\"[^"\\]*\\"> p\. 250 ', s).group(1)
    f = lambda x: [w for w in mc.tokens(x)]
    ok_a = [w[0] for w in f(a)][:8] == [w[0] for w in f(first)][:8]
    ok_b = [w[0] for w in f(b)][-6:] == [w[0] for w in f(end)][-6:]
    print('p. 249: Tesseract begins', repr(first[:60]), '| data.json after the break:', repr(a[:60]), '| same:', ok_a)
    print('p. 249: Tesseract ends', repr(end), 'catchword', repr(catch), '| data.json before the break of p. 250:', repr(b[-60:]), '| same:', ok_b)
    return ok_a and ok_b


def a_only(V):
    """The a_only places of qc.json, each settled by script or kept for a reader."""
    E = M.english()
    q = json.load(open(os.path.join(W, 'qc.json'), encoding='utf-8'))['a_only']
    keep = []; why = collections.Counter()
    for it in q:
        t, r = it['text'], it['read']
        tw, rw = t.split(), r.split()
        if rw and not all(E.get(w, 0) >= 5 for w in rw): why['the film reads no English word'] += 1; continue   # (a word the film adds or reads for the text's)
        if tw and rw and len(tw) == len(rw) == 1 and (mc.longs(t, r) or mc.ocr_letters(t, r) or M.noise(t, r)):
            why['the film reads a word the OCR makes of the text\'s (long s, like letters)'] += 1; continue
        if tw and rw and len(tw) == len(rw) == 1 and (t.startswith(r) or t.endswith(r)) and len(t) - len(r) == 1 and (len(r) <= 2 or E.get(r, 0) < 5):
            why['the film loses a letter at the edge of a word'] += 1; continue
        keep.append(it)
    return keep, why


def locate(W42, units, it):
    """The stream tokens of the 1742 film at an a_only place: (j1, j2) or None."""
    u = units.get(it['unit'])
    if not u: return None
    text = u['text'] if it['part'] == 't' else u['notes'][int(it['part'][1:])]['text']
    T = [x[0] for x in mc.tokens(text)]
    al = M.align_full(T, W42)
    if not al: return None
    ws = it['ctx'].split(); tw = it['text'].split()
    k = min((k for k in range(len(ws) - len(tw) + 1) if ws[k:k + len(tw)] == tw), key=lambda k: abs(k - 6), default=None) if tw else min(6, len(ws))
    if k is None: return None
    tl = ''.join(T); cl = ''.join(ws); off = tl.find(cl)
    if off < 0:
        sm = difflib.SequenceMatcher(None, tl, cl, autojunk=False); m = sm.find_longest_match(0, len(tl), 0, len(cl))
        if m.size < 10: return None
        off = m.a - m.b
    a = off + len(''.join(ws[:k]))
    ti = 0; acc = 0
    while ti < len(T) and acc + len(T[ti]) <= a: acc += len(T[ti]); ti += 1
    for tag, i1, i2, j1, j2 in al[1]:
        if i1 <= ti <= i2:
            j = j1 + (ti - i1) if tag == 'equal' else j1
            return max(0, j - 1), j + max(1, len(tw)) + 1
    return None


def foot(Wk, lf, P):
    """The lines of the footnotes of a 1742 page, (leaf, first line, last line) or None. The notes are set closer than the text
    (their rows about 0.8 of its pitch) and stand after a wider gap (the catchword line): the first row in the lower half of the
    page after which every row is closer than 0.9 of the page's median pitch, or a last row after a gap of 1.25 pitches or more.
    Lines outside the text block (the edge of the facing page) are left out."""
    lines = Wk.leaves[lf][2]; body = Wk.body[lf]
    real = lambda w: re.search(r'[^\W_]', w[0])
    ends = [(min(w[1][0] for w in lines[li]), max(w[1][2] for w in lines[li])) for li in body if any(real(w) for w in lines[li])]
    if len(ends) < 4: return None
    x0 = sorted(a for a, b in ends)[len(ends) // 2]; x1 = sorted(b for a, b in ends)[len(ends) // 2]; wd = Wk.leaves[lf][0]
    keep = [li for li in body if any(real(w) for w in lines[li]) and not all(w[1][2] < x0 - 0.02 * wd or w[1][0] > x1 + 0.02 * wd for w in lines[li])
            and sum(len(w[0]) for w in lines[li]) > 2]
    rows = M.rows_of(lines, keep, P)
    ys = [r[0] for r in rows]; d = [y2 - y1 for y1, y2 in zip(ys, ys[1:])]
    if len(d) < 4: return None
    pp = sorted(d)[len(d) // 2]
    for r in range(len(rows) // 2, len(rows)):
        rest = d[r:]
        if rest and all(x < 0.9 * pp for x in rest) and d[r - 1] > 1.05 * pp:
            return (lf, min(li for y, l in rows[r:] for li in l), len(lines) - 1)
        if not rest and d[r - 1] > 1.25 * pp:
            return (lf, rows[r][1][0], len(lines) - 1)
    return None


def foot_by_words(Wk, lf, firsts):
    """The first line, in the lower two thirds of the page, that begins with the first words of one of the page's notes."""
    lines = Wk.leaves[lf][2]; body = Wk.body[lf]
    if not body: return None
    lo = body[len(body) // 3] if len(body) > 3 else body[0]
    best = None
    for f in firsts:
        fw = ''.join(x[0] for x in mc.tokens(f)[:4])
        if len(fw) < 6: continue
        for li in body:
            if li < lo: continue
            lw = ''.join(x[0] for x in mc.tokens(' '.join(w for w, _ in lines[li]))[:6])
            if difflib.SequenceMatcher(None, fw, lw[:len(fw) + 2], autojunk=False).ratio() >= 0.75:
                if best is None or li < best: best = li
                break
    return (lf, best, len(lines) - 1) if best is not None else None


def note_pages():
    """The notes of each 1742 page in the order of their calls, from the parse of mam_data.py: {page: [(unit, mark, first words)]},
    and the order of the notes within each article."""
    sys.argv = [sys.argv[0], os.path.join(J, 'parse')]
    os.makedirs(sys.argv[1], exist_ok=True)
    os.environ['MAM_EDMARKS'] = '1'   # the editors' marks, as the readers' items name them (mam_data.py takes 1742's since 1.1)
    import mam_data as MD
    pages = collections.OrderedDict()
    for p in MD.paras:
        pg = p.start
        for itm in p.items:
            if itm[0] == 'pb': pg = itm[1]
            elif itm[0] == 'note':
                n = p.notes[itm[1]]
                words = ''.join(c[1] for q in n['paras'] for c in q.items if c[0] == 'c')
                pages.setdefault(pg, []).append({'target': '.'.join(p.target) if p.target else '', 'mark': n['mark'],
                                                 'first': re.sub(r'\s+', ' ', words).strip()[:60]})
    return pages, MD


def prepare():
    os.makedirs(os.path.join(J, 'in'), exist_ok=True); os.makedirs(os.path.join(J, 'out'), exist_ok=True)
    os.makedirs(os.path.join(J, 'crops'), exist_ok=True)
    keys = {}; jobs = []
    ok = p249()
    V = mc.vocabulary(); W42 = witness42(V)
    units = {u['id']: u for u in M.text_units()}
    keep, why = a_only(V)
    print('a_only places settled by script:', dict(why), '| kept for readers:', len(keep))
    items = []
    for n, it in enumerate(keep):
        jj = locate(W42, units, it)
        key = 'a%03d' % n
        if not jj: print('not located', it['unit'], it['part'], it['text'], '|', it['ctx']); continue
        parts = [('1742, film, leaf %d' % lf, im) for lf, im in W42.crop(list(range(*jj)), pad_lines=1, maxw=1400)]
        img = os.path.join(J, 'crops', key + '.jpg'); mc.stack(parts, img, width=800)
        u = units[it['unit']]; text = u['text'] if it['part'] == 't' else u['notes'][int(it['part'][1:])]['text']
        ws = it['ctx'].split(); tw = it['text'].split()
        k = min((k for k in range(len(ws) - len(tw) + 1) if ws[k:k + len(tw)] == tw), key=lambda k: abs(k - 6), default=6) if tw else min(6, len(ws))
        # the stretch in the text's own spelling: the tokens of the context, found in the text
        tk = mc.tokens(text); T = [x[0] for x in tk]
        tl = ''.join(T); off = tl.find(''.join(ws))
        if off < 0: before, words, after = ' '.join(ws[max(0, k - 4):k]), it['text'], ' '.join(ws[k + len(tw):k + len(tw) + 4])
        else:
            acc = 0; starts = []
            for x in T: starts.append(acc); acc += len(x)
            ti = starts.index(off) if off in starts else None
            if ti is None: before, words, after = ' '.join(ws[max(0, k - 4):k]), it['text'], ' '.join(ws[k + len(tw):k + len(tw) + 4])
            else:
                a = ti + k; b = a + len(tw)
                sp = lambda x, y: text[tk[x][1]:tk[y - 1][2]] if y > x else ''
                before, words, after = sp(max(ti, a - 4), a), sp(a, b), sp(b, min(len(tk), b + 4))
        items.append({'key': key, 'unit': it['unit'], 'where': 'text' if it['part'] == 't' else 'note', 'image': img,
                      'before': before, 'words': words, 'after': after})
        keys[key] = it
    for b, its in enumerate(even(items, SONNET)):
        f = os.path.join(J, 'in', 'r%02d.json' % b)
        json.dump({'items': its}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'MAM42 r%02d: the Meditations, Glasgow 1742, places only the film reads otherwise, %d places' % (b, len(its)),
                     'model': 'Claude Sonnet', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (
                         os.path.join(PROMPTS, 'READ42_PROMPT_MAM.md'), f, os.path.join(J, 'out', 'r%02d.json' % b))})
    # the note marks
    pages, MD = note_pages()
    leaf_of = json.load(open(os.path.join(W, 'pages.json'), encoding='utf-8'))['leaf_of']
    seq = ['*', '†', '‡', '§', '||', '¶']

    def per_page(ns): return [seq[i] if i < len(seq) else '?' for i in range(len(ns))]
    art = collections.Counter(); per_art = {}
    for pg, ns in pages.items():
        for i, n in enumerate(ns):
            per_art[(pg, i)] = seq[art[n['target']]] if art[n['target']] < len(seq) else '?'; art[n['target']] += 1
    differ = [pg for pg, ns in pages.items() if per_page(ns) != [per_art[(pg, i)] for i in range(len(ns))] and not pg.startswith('[')]
    many = [pg for pg, ns in pages.items() if len(ns) >= 4 and not pg.startswith('[')]
    rnd = random.Random(1742)
    pick = sorted(set(rnd.sample(differ, min(6, len(differ))) + rnd.sample(many, min(MARK_PAGES - 6, len(many)))), key=lambda p: int(p) if p.isdigit() else 0)
    print('note pages', len(pages), '| marks anew per page and per article differ on', len(differ), 'pages | four notes or more on', len(many), '| sample', pick)
    mitems = []
    for pg in pick:
        lf = leaf_of.get(pg)
        if lf is None: continue
        img = os.path.join(J, 'crops', 'p%s.jpg' % pg)
        W42.page(lf, width=1000).save(img, quality=82)
        mitems.append({'key': 'p%s' % pg, 'page': pg, 'image': img, 'notes': [{'article': n['target'], 'first': n['first']} for n in pages[pg]]})
        keys['p%s' % pg] = {'page': pg, 'leaf': lf, 'notes': pages[pg], 'per_page': per_page(pages[pg]),
                            'per_article': [per_art[(pg, i)] for i in range(len(pages[pg]))]}
    img = os.path.join(J, 'crops', 'adv.jpg'); W42.page(311, width=1200).save(img, quality=85)
    keys['adv'] = {'leaf': 311, 'text': MD.ADV}
    f = os.path.join(J, 'in', 'o00.json')
    json.dump({'pages': mitems, 'advertisement': {'key': 'adv', 'image': img}}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs.append({'task': 'MAM42 o00: the Meditations, Glasgow 1742, note marks on %d pages and the advertisement' % len(mitems), 'model': 'Claude Opus',
                 'prompt': 'Read %s and follow it. Read %s and write %s.' % (os.path.join(PROMPTS, 'MARKS42_PROMPT_MAM.md'), f, os.path.join(J, 'out', 'o00.json'))})
    # every page with notes: the marks at the foot, read by Claude Sonnet on crops of the notes (the sample above checks them)
    P = M.pitch(W42); fitems = []
    for pg, ns in pages.items():
        lf = leaf_of.get(pg)
        if lf is None or pg.startswith('['): continue
        img = os.path.join(J, 'crops', 'f%s.jpg' % pg)
        spans = foot_by_words(W42, lf, [n['first'] for n in ns]) or foot(W42, lf, P)
        if not spans and W42.body[lf]:
            b = W42.body[lf]; spans = (lf, b[int(len(b) * 0.6)], len(W42.leaves[lf][2]) - 1)   # the lower part of the page
        parts = W42.crop([], spans=[spans], maxw=1400) if spans else []
        if not parts:   # a leaf without OCR (p. 249): the whole page
            parts = [(lf, W42.page(lf, width=900))]; print('the whole page for the notes of p.', pg)
        mc.stack([('1742, p. %s, foot of the page' % pg, parts[0][1])], img, width=800)
        fitems.append({'key': 'f%s' % pg, 'page': pg, 'image': img, 'notes': [n['first'] for n in ns]})
        keys['f%s' % pg] = {'page': pg, 'leaf': lf, 'notes': ns}
    for b, its in enumerate(even(fitems, SONNET)):
        f = os.path.join(J, 'in', 'f%02d.json' % b)
        json.dump({'items': its}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'MAM42 f%02d: the Meditations, Glasgow 1742, the marks of the footnotes on %d pages' % (b, len(its)),
                     'model': 'Claude Sonnet', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (
                         os.path.join(PROMPTS, 'FOOT42_PROMPT_MAM.md'), f, os.path.join(J, 'out', 'f%02d.json' % b))})
    json.dump(keys, open(os.path.join(J, 'keys.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(jobs, open(os.path.join(JOBS, 'aurelius_j23_round1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('p. 249 settled by script:', ok, '| a_only items', len(items), '| mark pages', len(mitems), '| jobs', len(jobs))



# ---------- round 2: the foot crops of round 1 that missed notes, read again on the whole page (Claude Sonnet and Claude Opus);
# Claude Opus checks a third of the Sonnet readings of the a_only places (every reading that differs, the rest at random)
FOOT2 = ['45', '241', '299', '300', '302']   # p. 223 is not among them: its third note is the editors' (left out in 1.1)


def round2():
    keys = json.load(open(os.path.join(J, 'keys.json'), encoding='utf-8'))
    V = mc.vocabulary(); W42 = witness42(V); jobs = []
    items = []
    for pg in FOOT2:
        k = keys['f' + pg]; img = os.path.join(J, 'crops', 'g%s.jpg' % pg)
        mc.stack([('1742, p. %s, the whole page' % pg, W42.page(k['leaf'], width=1000))], img, width=1000)
        items.append({'key': 'g%s' % pg, 'page': pg, 'image': img, 'notes': [n['first'] for n in k['notes']]})
    f = os.path.join(J, 'in', 'g00.json')
    json.dump({'items': items}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for out, model in (('g00', 'Claude Sonnet'), ('g01', 'Claude Opus')):
        jobs.append({'task': 'MAM42 %s: the Meditations, Glasgow 1742, the marks of the footnotes on %d whole pages (round 2)' % (out, len(items)),
                     'model': model, 'prompt': 'Read %s and follow it. Read %s and write %s.' % (
                         os.path.join(PROMPTS, 'FOOT42_PROMPT_MAM.md'), f, os.path.join(J, 'out', out + '.json'))})
    I = {}; O = {}
    for f in sorted(os.listdir(os.path.join(J, 'in'))):
        if f.startswith('r'): I.update({it['key']: it for it in json.load(open(os.path.join(J, 'in', f), encoding='utf-8'))['items']})
    for f in sorted(os.listdir(os.path.join(J, 'out'))):
        if f.startswith('r'): O.update({r['key']: r for r in json.load(open(os.path.join(J, 'out', f), encoding='utf-8'))['readings']})
    differ = sorted(k for k in O if O[k].get('same') != 'yes')
    rnd = random.Random(17422)
    pick = differ + rnd.sample(sorted(k for k in O if O[k].get('same') == 'yes'), round(len(O) / 3) - len(differ))
    pick = [I[k] for k in pick]; rnd.shuffle(pick)
    for b, its in enumerate(even(pick, SONNET + 1)):
        f = os.path.join(J, 'in', 'k%02d.json' % b)
        json.dump({'items': its}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'MAM42 k%02d: the Meditations, Glasgow 1742, a check of %d places only the film reads otherwise (round 2)' % (b, len(its)),
                     'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (
                         os.path.join(PROMPTS, 'READ42_PROMPT_MAM.md'), f, os.path.join(J, 'out', 'k%02d.json' % b))})
    print('foot pages', len(items), '| a_only check', len(pick), 'of', len(O), '(differ', len(differ), ')')
    # one jobs file for round 2: the 1749 jobs (mam_1749.py round2), then these
    j49 = json.load(open(os.path.join(W, 'c1749', 'jobs2.json'), encoding='utf-8'))
    alljobs = [j for j in j49 + jobs if j['model'] == 'Claude Sonnet'] + [j for j in j49 + jobs if j['model'] == 'Claude Opus']
    f = os.path.join(JOBS, 'aurelius_round2.json')
    json.dump(alljobs, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f, collections.Counter(j['model'] for j in alljobs))



# ---------- the note marks of 1742, from the readings: Claude Opus on whole pages (o00, 12 pages; g01, the 5 pages whose foot crop
# missed notes) where it read them, else Claude Sonnet on the foot crops (f00-f06). Written to the edition's provenance, where
# mam_data.py reads them.
MARKS_OUT = os.path.join(ROOT, 'editions', 'aurelius-meditations-1742', 'provenance', 'marks-1742.json')
MARKSET = {'*', '†', '‡', '§', '||', '¶', '**', '††', '§§'}


def marks():
    keys = json.load(open(os.path.join(J, 'keys.json'), encoding='utf-8'))
    got = {}; by = {}
    for f in sorted(os.listdir(os.path.join(J, 'out'))):
        if f.startswith('f'):
            for r in json.load(open(os.path.join(J, 'out', f), encoding='utf-8'))['marks']:
                got[r['key'][1:]] = r['marks']; by[r['key'][1:]] = 'Claude Sonnet, foot of the page'
    for r in json.load(open(os.path.join(J, 'out', 'g01.json'), encoding='utf-8'))['marks']:
        got[r['key'][1:]] = r['marks']; by[r['key'][1:]] = 'Claude Opus, whole page'
    for r in json.load(open(os.path.join(J, 'out', 'o00.json'), encoding='utf-8'))['pages']:
        got[r['key'][1:]] = r['marks']; by[r['key'][1:]] = 'Claude Opus, whole page'
    sonnet_g = {r['key'][1:]: r['marks'] for r in json.load(open(os.path.join(J, 'out', 'g00.json'), encoding='utf-8'))['marks']}
    assert all(sonnet_g[k] == got[k] for k in sonnet_g), 'g00 and g01 differ'
    pages = {}; stats = collections.Counter()
    for k, v in keys.items():
        if not k.startswith('f'): continue
        pg = k[1:]; ns = v['notes']; ms = list(got[pg])
        if pg == '223':   # its third note is the editors' note made from erratum 3, left out in 1.1
            assert ns[2]['first'].startswith('Others thus read') and ms[2] == ''; ns = ns[:2]; ms = ms[:2]
        assert len(ms) == len(ns), pg
        for m in ms: assert m in MARKSET or re.fullmatch(r'[a-z]', m), (pg, m)
        pages[pg] = ms; stats[by[pg]] += 1
    json.dump({'source': 'the marks 1742 prints before its footnotes, page by page, in the order of the calls (tools/transcription/mam_j23.py marks)',
               'by': {pg: by[pg] for pg in pages}, 'pages': pages}, open(MARKS_OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(MARKS_OUT, len(pages), 'pages', sum(len(v) for v in pages.values()), 'notes', dict(stats))


if __name__ == '__main__':
    if sys.argv[1:2] == ['prepare']: prepare()
    elif sys.argv[1:2] == ['round2']: round2()
    elif sys.argv[1:2] == ['marks']: marks()
    else: sys.exit('usage: mam_j23.py prepare|round2|marks')
