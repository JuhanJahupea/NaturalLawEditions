# fil_qc.py prep | merge: collate the reading text of Patriarcha (1680; editions/filmer-patriarcha-1680/text.json, from the
# EEBO-TCP keyed text A41308) with its check witnesses, and send the disagreements to readers with crops of the page images.
# Witnesses (work/filmer/, not kept in the repository):
#   K2   EEBO-TCP A41310, Political Discourses (1680): the same Davis sheets of Patriarcha, keyed independently from another copy
#   OCR  the archive.org OCR of the film of A41308's copy (the page images the readers see)
#   OCR2 the archive.org OCR of the film of A41310's copy (Political Discourses)
#   OLL  the Online Library of Liberty text (title 221): the Chiswell setting of 1680, modernized; a weak witness
# A word is sent to the readers where the base differs from K2 and from OCR (letters; case where OCR has a capital), or where
# K2 has a gap and both OCRs agree against the base, or where K2 and OCR agree on a stop the base lacks or changes.
# prep: work/filmer/fil_qc/flags.json, crops in work/filmer/fil_qc/img/, batches in work/filmer/fil_qc/in/qNNN.txt
# merge: the readers' outputs (work/filmer/fil_qc/out/qNNN.json, the second readings in out2/) -> work/filmer/fil_qc/fixes.json,
#        which tools/transcription/fil_data.py applies.
import collections, difflib, html, json, os, re, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'filmer'); Q = os.path.join(W, 'fil_qc')
DAVIS = 'bim_early-english-books-1641-1700_patriarcha-or-the-natu_filmer-sir-robert_1680'
PD = 'bim_early-english-books-1641-1700_political-discourses-of-_filmer-sir-robert_1680'
ED = 'filmer-patriarcha-1680'
mode = sys.argv[1]


def letters(w): return re.sub(r'[^A-Za-zſ\'’]', '', w).replace('ſ', 's')


def low(w): return letters(w).lower()


def punct(w): return re.sub(r'[A-Za-zſ0-9\'’]', '', w)


def tcp_tokens(path, section):
    """EEBO-TCP XML -> the body as {page number: [tokens]} (pages by order of the body's page breaks), or a front div
    (section 'letter' or 'table_of_contents') as one list of tokens."""
    s = open(path, encoding='utf-8').read()
    if section == 'body': s = s[s.index('<body'):s.index('</body>')]
    else:
        m = re.search(r'<div type="%s">' % section, s); s = s[m.start():s.index('</div>', m.end()) if section == 'letter' else s.index('</front>')]
    s = re.sub(r'<g ref="char:EOLhyphen"/>\s*(<pb [^>]*/>)?\s*', lambda m: m.group(1) or '', s)
    s = re.sub(r'<gap reason="illegible"[^>]*>\s*<desc>[^<]*</desc>\s*</gap>', '\u2022', s)
    s = re.sub(r'<gap reason="(?:foreign|duplicate)"[^>]*>\s*<desc>[^<]*</desc>\s*</gap>', ' \u3008G\u3009 ', s)
    s = re.sub(r'<note[^>]*>.*?</note>', ' ', s, flags=re.S)
    s = re.sub(r'<expan>.*?<ex>([^<]*)</ex>\s*</expan>', r'\1', s, flags=re.S)
    s = re.sub(r'</(?:p|head|l|item|salute|signed|closer|trailer|dateline)>', ' ', s)
    if section != 'body': return html.unescape(re.sub(r'<[^>]+>', '', s)).split()
    parts = re.split(r'<pb [^>]*/>', s); out = {}
    for k, p in enumerate(parts[1:], 1):
        out.setdefault(k, []).extend(html.unescape(re.sub(r'<[^>]+>', '', p)).split())
    return out


def ocr_leaves(ia):
    """archive.org djvu.xml -> per leaf: {'size', 'words': [(word, box)]}, line-end hyphens joined."""
    s = open(os.path.join(W, 'ia', ia, ia + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    out = []
    for o in re.findall(r'<OBJECT.*?</OBJECT>', s, re.S):
        wh = re.search(r'width="(\d+)" height="(\d+)"', o)
        j = []
        for c, w in re.findall(r'<WORD coords="([^"]+)"[^>]*>([^<]*)</WORD>', o):
            w = html.unescape(w); c = tuple(map(int, c.split(',')[:4]))
            if j and j[-1][0].endswith('-') and len(j[-1][0]) > 1 and w[:1].islower(): j[-1] = (j[-1][0][:-1] + w, j[-1][1])
            else: j.append((w, c))
        out.append({'size': (int(wh.group(1)), int(wh.group(2))), 'words': j})
    return out


def base_segments(T):
    """text.json -> segments of the reading text: each body page (1-141) and the letter and the contents, as
    [(unit, start, end, token)], split at white space and at paragraph breaks, with the corrected spans left out."""
    C = json.load(open(os.path.join(ROOT, 'editions', ED, 'layers', 'corrections.json'), encoding='utf-8'))['items']
    skip = collections.defaultdict(list)
    for c in C:
        for p, a, b in c.get('at', []): skip[c['unit']].append((a, b))
    seg = collections.defaultdict(list)
    for u in T['units']:
        if u['div'] not in ('I', 'II', 'III', 'Let', 'Cn'): continue
        t = u['text']; brk = sorted([(b[0], b[3]) for b in u.get('pb', [])]); pg0 = u['pages'][0]['printed']
        cuts = sorted(set(u.get('para', [])))
        for m in re.finditer(r'\S+', t):
            pieces = [m.start()] + [c for c in cuts if m.start() < c < m.end()] + [m.end()]
            for a, b in zip(pieces, pieces[1:]):
                if any(x < b and a < y for x, y in skip[u['id']]): continue
                if u['div'] in ('Let', 'Cn'): key = u['div']
                else:
                    key = pg0
                    for at, pr in brk:
                        if at <= a: key = pr
                    key = int(key)
                seg[key].append((u['id'], a, b, t[a:b]))
    return seg


def align(base, wit, key):
    """[(base index, witness index or None)] by difflib on the key function."""
    a = [key(x) for x in base]; b = [key(x) for x in wit]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False); out = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): out[i1 + k] = j1 + k
    return out


if mode == 'prep':
    os.makedirs(os.path.join(Q, 'img'), exist_ok=True); os.makedirs(os.path.join(Q, 'in'), exist_ok=True)
    os.makedirs(os.path.join(Q, 'out'), exist_ok=True)
    T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))
    B = base_segments(T)
    K2 = tcp_tokens(os.path.join(W, 'tcp', 'A41310', 'A41310.xml'), 'body')
    # A41310 photographs pp. 22-23 twice (gap "duplicate"): those pages are left out of its sequence
    k2 = {}; n = 0
    for k in sorted(K2):
        if '\u3008G\u3009' in K2[k] and len(K2[k]) <= 2: continue
        n += 1; k2[n] = K2[k]
    k2['Let'] = tcp_tokens(os.path.join(W, 'tcp', 'A41310', 'A41310.xml'), 'letter')
    k2['Cn'] = tcp_tokens(os.path.join(W, 'tcp', 'A41310', 'A41310.xml'), 'table_of_contents')
    OCR = ocr_leaves(DAVIS); OCR2 = ocr_leaves(PD)
    LEAVES = {'Let': range(4, 9), 'Cn': range(9, 15)}
    def best_leaf(toks, lo, hi):
        ws = set(zip([low(x) for x in toks], [low(x) for x in toks[1:]])); sc = []
        for c in range(max(0, lo), min(len(OCR2), hi)):
            lw = [low(w) for w, _ in OCR2[c]['words']]; sc.append((len(ws & set(zip(lw, lw[1:]))) / max(1, len(ws)), c))
        return max(sc) if sc else (0, None)
    oll = open(os.path.join(W, 'oll', 'Filmer_0140.xml'), encoding='utf-8').read()
    oll = html.unescape(re.sub(r'<[^>]+>', ' ', oll[oll.find('<body'):] if '<body' in oll else oll)).split()
    flags = []; stats = collections.Counter(); pd_prev = 0
    TU = {u['id']: u for u in T['units']}
    def page_of(uid, pos):
        u = TU[uid]; pg = u['pages'][0]['printed']
        for b in sorted(u.get('pb', [])):
            if b[0] <= pos: pg = b[3]
        return int(pg)
    GR = [dict(c, at=c['at'][0][1:], page=page_of(c['unit'], c['at'][0][1])) for c in json.load(open(os.path.join(ROOT, 'editions', ED, 'layers', 'corrections.json'), encoding='utf-8'))['items'] if c['id'].startswith('G')]
    ollmap_key = [low(w) for w in oll]
    for key in ['Let', 'Cn'] + sorted(k for k in B if isinstance(k, int)):
        base = B[key]; toks = [x[3] for x in base]; wit_k2 = k2.get(key, [])
        leaves = LEAVES.get(key, [key + 15 if isinstance(key, int) else 0])
        o1 = [(lf, i, w) for lf in leaves for i, (w, c) in enumerate(OCR[lf]['words'])]
        o2 = []
        for part in ([toks] if isinstance(key, int) else [toks[i:i + 200] for i in range(0, len(toks), 200)]):
            sc2, leaf2 = best_leaf(part, pd_prev - 2, pd_prev + 30 if pd_prev else len(OCR2))
            if leaf2 is not None and sc2 > 0.3:
                pd_prev = leaf2; o2 += [w for w, c in OCR2[leaf2]['words']]
        A_k2 = align(toks, wit_k2, low); A_o1 = align(toks, [w for lf, i, w in o1], low); A_o2 = align(toks, o2, low)
        for i, (uid, a, b, w) in enumerate(base):
            if '\u3008' in w or re.search(r'[\u0370-\u03ff\u1f00-\u1fff]', w): continue
            kw = wit_k2[A_k2[i]] if i in A_k2 else None
            ow = o1[A_o1[i]][2] if i in A_o1 else None
            ow2 = o2[A_o2[i]] if i in A_o2 else None
            why = None
            if kw is not None and '\u2022' not in kw:
                if letters(kw) != letters(w):
                    if letters(kw).lower() != letters(w).lower():
                        if ow is None or low(ow) != low(w): why = 'letters: K2 %s' % kw
                    elif ow is not None and letters(ow) == letters(kw) and letters(ow)[:1].isupper() != letters(w)[:1].isupper():
                        why = 'capital: K2 and OCR %s' % kw
                elif punct(kw).replace('-', '') != punct(w).replace('-', '') and ow is not None and punct(ow) == punct(kw) and low(ow) == low(w):
                    why = 'stop: K2 and OCR %s' % kw
            elif kw is None or '\u2022' in (kw or ''):
                if ow is not None and ow2 is not None and low(ow) == low(ow2) != low(w) and len(low(ow)) > 1:
                    why = 'letters: OCR and OCR2 %s' % ow
            if why and why.startswith('letters: K2') and re.sub(r'ae|oe|æ|œ', 'e', low(kw or '')) == re.sub(r'ae|oe|æ|œ', 'e', low(w)): why = None   # æ keyed ae or oe
            if why:
                lf, box = (o1[A_o1[i]][0], OCR[o1[A_o1[i]][0]]['words'][o1[A_o1[i]][1]][1]) if i in A_o1 else (leaves[0], None)
                if box is None and len(leaves) > 1:
                    # the leaf of the word: the leaf of the nearest aligned word before it
                    near = [j for j in A_o1 if j < i]
                    if near: lf = o1[A_o1[max(near)]][0]
                flags.append({'id': 'q%d' % (len(flags) + 1), 'page': key if isinstance(key, int) else None, 'leaf': lf, 'unit': uid, 'at': [a, b], 'word': w,
                              'k2': kw, 'ocr': ow, 'ocr2': ow2, 'why': why, 'box': box})
                stats[why.split(':')[0]] += 1
        # the Greek, which the TCP keyers left out and the editor read on the page images: one item each, a crop from the line of
        # the word before it
        for g in GR:
            if g['unit'] not in {x[0] for x in base}: continue
            before = [i for i, x in enumerate(base) if x[0] == g['unit'] and x[2] <= g['at'][0]]
            if not before or (isinstance(key, int) and int(key) != g['page']): continue
            i = max(before)
            while i > 0 and i not in A_o1: i -= 1
            lf, box = (o1[A_o1[i]][0], OCR[o1[A_o1[i]][0]]['words'][o1[A_o1[i]][1]][1]) if i in A_o1 else (leaves[0], None)
            flags.append({'id': g['id'], 'page': g['page'], 'leaf': lf, 'unit': g['unit'], 'at': g['at'], 'word': g['passage'], 'greek': True,
                          'k2': None, 'ocr': None, 'ocr2': None, 'why': 'Greek', 'box': box})
            stats['Greek'] += 1
    # OLL reading at each flag: by the words around it
    T = {u['id']: u for u in T['units']}
    for f in flags:
        t = T[f['unit']]['text']; ctx_b = [low(x) for x in t[max(0, f['at'][0] - 60):f['at'][0]].split()[-3:]]
        f['oll'] = None
        for j in range(len(ollmap_key) - len(ctx_b)):
            if ctx_b and ollmap_key[j:j + len(ctx_b)] == ctx_b:
                f['oll'] = oll[j + len(ctx_b)] if j + len(ctx_b) < len(oll) else None; break
        a, b = f['at']; lo, hi = max(0, a - 90), b + 60
        mark = {a: '[[', b: ']]'}
        for q in T[f['unit']].get('para', []):
            if lo < q < hi: mark[q] = mark.get(q, '') + ' / ' if q != a else ' / [['
        c = ''; last = lo
        for q in sorted(mark): c += t[last:q] + mark[q]; last = q
        f['context'] = c + t[last:hi]
    # crops: three lines around the word on the leaf of the film (full-size image)
    from PIL import Image
    imgdir = os.path.join(W, 'img_davis', 'full')
    for f in flags:
        p = os.path.join(imgdir, 'n%d.jpg' % f['leaf'])
        if not os.path.exists(p):
            urllib.request.urlretrieve('https://archive.org/download/%s/page/n%d.jpg' % (DAVIS, f['leaf']), p)
        im = Image.open(p); Wd, Hd = OCR[f['leaf']]['size']; sx, sy = im.width / Wd, im.height / Hd
        if f['box']:
            x0, y1, x1, y0 = f['box']   # djvu coords: x0, y-bottom, x1, y-top
            f['ybox'] = [min(y0, y1), max(y0, y1)]
            ya, yb = min(y0, y1), max(y0, y1); h = yb - ya
            up, down = (1.5, 9) if f.get('greek') else (2.2, 2.2)
            box = (0, max(0, int((ya - up * h) * sy)), im.width, min(im.height, int((yb + down * h) * sy)))
        else:
            box = (0, 0, im.width, im.height)
        c = im.crop(box)
        if c.width > 1600: c = c.resize((1600, max(1, int(c.height * 1600 / c.width))))
        f['img'] = os.path.join(Q, 'img', '%s.jpg' % f['id']); c.convert('L').save(f['img'], quality=85)
        f['crop'] = 'lines' if f['box'] else 'page'
    json.dump(flags, open(os.path.join(Q, 'flags.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # batches of 20 items
    for k in range(0, len(flags), 20):
        part = flags[k:k + 20]; n = k // 20
        txt = []
        for f in part:
            if f.get('greek'):
                txt.append('ITEM %s | p. %s | unit %s | GREEK\nIMAGE: %s (%s)\nTEXT: %s\nGREEK AS READ BY THE EDITOR: %s\n' % (
                    f['id'], f['page'], f['unit'], f['img'], 'from the line before the Greek, about ten lines' if f['crop'] == 'lines' else 'the whole page',
                    f['context'], f['word']))
                continue
            txt.append('ITEM %s | p. %s | unit %s\nIMAGE: %s (%s)\nTEXT: %s\nWORD: %s\nOTHER READINGS: independent keying %s; OCR %s; OCR of a second copy %s; modernized edition of another setting %s\n' % (
                f['id'], f['page'] or 'unnumbered', f['unit'], f['img'], 'three lines around the word' if f['crop'] == 'lines' else 'the whole page',
                f['context'], f['word'], json.dumps(f['k2']), json.dumps(f['ocr']), json.dumps(f['ocr2']), json.dumps(f['oll'])))
        open(os.path.join(Q, 'in', 'q%03d.txt' % n), 'w', encoding='utf-8').write('\n'.join(txt))
    print(len(flags), 'flags', dict(stats), (len(flags) + 19) // 20, 'batches')

elif mode == 'prep2':
    # second QC batch, for Claude Opus (work/filmer/fil_qc/in/q006.txt, out2/q006.json): q2 again with the right crop (its first crop
    # shows the chapter heading, not the word), and three words with I for J that the collation did not flag (A41310 has I there
    # too or does not align): the contents (twice) and III.7. Crops placed by hand from the OCR of the leaves.
    from PIL import Image
    flags = json.load(open(os.path.join(Q, 'flags.json'), encoding='utf-8'))
    T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
    OCR = ocr_leaves(DAVIS)
    EXTRA = [('q2', None, None, 16, (0.0, 0.18, 1.0, 0.55)),
             ('q112', 'Cn', 'The King Iudge in', 14, 'Iudge'), ('q113', 'Cn', 'Or by His Iudges.', 14, (0.0, 0.35, 1.0, 1.0)),
             ('q114', 'III.7', 'thy Iudgments indifferent', 110, 'indifferent')]
    have = {f['id']: f for f in flags}; batch = []
    for fid, uid, ctx, leaf, where in EXTRA:
        f = have.get(fid)
        if f is None:
            t = T[uid]['text']; a = t.index(ctx) + ctx.index('Iud'); b = a + len(re.match(r'\S+', t[a:]).group())
            pgs = [x['printed'] for x in T[uid]['pages']]; pb = [q[0] for q in T[uid].get('pb', [])]
            f = {'id': fid, 'page': None if uid == 'Cn' else int(pgs[sum(1 for q in pb if q <= a)]), 'leaf': leaf, 'unit': uid, 'at': [a, b], 'word': t[a:b], 'k2': None, 'ocr': None,
                 'ocr2': None, 'why': 'letters: I for J not flagged', 'box': None, 'oll': None}
            f['context'] = t[max(0, a - 90):a] + '[[' + t[a:b] + ']]' + t[b:b + 60]; flags.append(f)
        p = os.path.join(W, 'img_davis', 'full', 'n%d.jpg' % leaf)
        if not os.path.exists(p): urllib.request.urlretrieve('https://archive.org/download/%s/page/n%d.jpg' % (DAVIS, leaf), p)
        im = Image.open(p).convert('L')
        if isinstance(where, tuple): box = (int(where[0] * im.width), int(where[1] * im.height), int(where[2] * im.width), int(where[3] * im.height)); kind = 'part of the page'
        else:
            Wd, Hd = OCR[leaf]['size']; sy = im.height / Hd
            c = next(c for w, c in OCR[leaf]['words'] if w.startswith(where)); ya, yb = min(c[1], c[3]), max(c[1], c[3]); h = yb - ya
            box = (0, int((ya - 2.5 * h) * sy), im.width, int((yb + 2.5 * h) * sy)); kind = 'three lines around the word'
        c = im.crop(box)
        if c.width > 1600: c = c.resize((1600, int(c.height * 1600 / c.width)))
        f['img'] = os.path.join(Q, 'img', '%s_2.jpg' % fid); c.save(f['img'], quality=85); f['crop'] = kind; f['single'] = True
        batch.append('ITEM %s | p. %s | unit %s\nIMAGE: %s (%s)\nTEXT: %s\nWORD: %s\nOTHER READINGS: none (%s)\n' % (
            fid, f['page'] or 'unnumbered', f['unit'], f['img'], kind, f['context'], f['word'],
            'the first crop showed the chapter heading only' if fid == 'q2' else 'a capital I where the print may have J; not flagged by the collation'))
    json.dump(flags, open(os.path.join(Q, 'flags.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(Q, 'in', 'q006.txt'), 'w', encoding='utf-8').write('\n'.join(batch))
    print(len(batch), 'items in q006')

elif mode == 'merge':
    flags = {f['id']: f for f in json.load(open(os.path.join(Q, 'flags.json'), encoding='utf-8'))}
    got = {}
    for d in ('out', 'out2'):
        p = os.path.join(Q, d)
        if not os.path.isdir(p): continue
        for fn in sorted(os.listdir(p)):
            for x in json.load(open(os.path.join(p, fn), encoding='utf-8')).get('items', []):
                got.setdefault(x['id'], {})[d] = x
    fixes = []; st = collections.Counter(); greek = {}; differ = []
    fixes_prev = collections.defaultdict(list)   # the fixes already in text.json (fil_data.py applied them), undone to get the keyed text
    fp = os.path.join(Q, 'fixes.json')
    for fx in (json.load(open(fp, encoding='utf-8'))['fixes'] if os.path.exists(fp) else []): fixes_prev[fx['unit']].append(fx)
    dp = os.path.join(Q, 'decide.json'); decide = json.load(open(dp, encoding='utf-8')) if os.path.exists(dp) else {}
    T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
    for fid, f in flags.items():
        r = got.get(fid, {})
        x = r.get('out2') or r.get('out')
        if not x: st['no reading'] += 1; continue
        if f.get('greek'):
            a = (r.get('out') or {}).get('print'); b = (r.get('out2') or {}).get('print')
            if fid in decide: a = b = decide[fid]
            if a and b and a == b and a != f['word']: greek[str(int(fid[1:]) - 1)] = a; st['Greek changed'] += 1
            elif a and b and a != b: st['Greek: readers differ'] += 1; differ.append((fid, a, b))
            else: st['Greek confirmed'] += 1
            continue
        # two readings, Claude Sonnet (out/) and Claude Opus (out2/); where they differ, the editor's reading in decide.json
        def said(y): return None if not y or y.get('verdict') == 'unsure' else f['word'] if y.get('verdict') == 'text' else y.get('print')
        a, b = said(r.get('out')), said(r.get('out2'))
        if f.get('single'): a = b   # the second batch (q006) has one reading, by Claude Opus
        if fid in decide: a = b = decide[fid]
        if a is None or a != b: st['readers differ'] += 1; differ.append((fid, f['word'], a, b)); continue
        if a == f['word']: st['text confirmed'] += 1; continue
        x = {'print': a}
        t = T[f['unit']]['text']; a, b = f['at']; k = 8
        for fx in fixes_prev.get(f['unit'], []):
            i = t.find(fx['before'] + fx['new'])
            if i >= 0: t = t[:i + len(fx['before'])] + fx['old'] + t[i + len(fx['before']) + len(fx['new']):]
        t = t[:a] + f['word'] + t[b:]
        while k < a and t.count(t[a - k:b]) > 1: k += 8
        fixes.append({'unit': f['unit'], 'before': t[max(0, a - k):a], 'old': f['word'], 'new': x['print'], 'page': f['page'],
                      'note': 'The TCP keyers read \u201c%s\u201d; the print has \u201c%s\u201d (p. %s).' % (f['word'], x['print'], f['page'] or 'unnumbered')})
        st['change'] += 1
    json.dump({'fixes': fixes}, open(os.path.join(Q, 'fixes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump({'greek': greek}, open(os.path.join(Q, 'greek.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(dict(st)); [print('readers differ', d) for d in differ]
