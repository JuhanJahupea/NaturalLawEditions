# The note marks of millar-ranks-1806 read on the Mumbai copy of 1806.
# Usage: python3 -I tools/transcription/mro_marks.py batches   crops of each note's anchor and of the note's first line, by page
#        python3 -I tools/transcription/mro_marks.py apply     after the readings: the marks 1806 prints, as MARKS_READ for mro_data.py
# The marks of the edition are set by rule in mro_data.py: 1806 starts its marks again on each page (*, †, ‡, §, ‖, ¶), in the
# order of the anchors on the page. Each anchor (work/millar_ranks/report.json, "note anchors", written by mro_data.py) is found
# on its leaf of the Mumbai copy by the OCR of the words before it, and the note by its first words; the lines are cropped and
# stacked, one image per page (work/millar_ranks/marks/img/). Claude Sonnet reads every mark (MARKS_PROMPT_MRO.md); Claude Opus
# reads the pages of the units that hold two notes with the same mark.
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc

ROOT = mc.ROOT
W = os.path.join(ROOT, 'work', 'millar_ranks'); M = os.path.join(W, 'marks')
PER = 26   # pages per reader


def find(Wt, leaves, q, last=True):
    """The stream index of the last (or first) word of the best match of the folded words q on the given leaves."""
    best = None
    if not hasattr(Wt, 'byleaf'):
        Wt.byleaf = collections.defaultdict(list)
        for i, t in enumerate(Wt.toks): Wt.byleaf[t[1]].append(i)
    idx = sorted(i for lf in leaves for i in Wt.byleaf.get(lf, []))
    for s in range(len(idx)):
        sc = 0; k = s; hit = []
        for w in q:
            for d in (0, 1):
                if k + d < len(idx) and Wt.toks[idx[k + d]][0] == w: sc += 1; hit.append(idx[k + d]); k += d + 1; break
            else: k += 1
        if hit and (best is None or sc > best[0]): best = (sc, hit)
    if not best or best[0] < max(2, len(q) // 2): return None
    return (best[1][-1] if last else best[1][0]), best[0]


def cmd_batches():
    for d in ('img', 'in', 'out'): os.makedirs(os.path.join(M, d), exist_ok=True)
    D = json.load(open(os.path.join(W, 'data.json'), encoding='utf-8'))
    A = json.load(open(os.path.join(W, 'report.json'), encoding='utf-8'))['note anchors']
    leaf = {}
    for s in D['sections']:
        for p in s['pages']:
            if p['vol'] == 'R06': leaf[p['printed']] = p['leaf']
    Wt = mc.Witness(os.path.join(W, 'ia', '15221_djvu.xml'), 'india.history.resource.15221', os.path.join(W, 'img06'), 'm06', vocab=None)
    pages = collections.OrderedDict()
    for a in A: pages.setdefault(a['page'], []).append(a)
    double = collections.Counter((a['unit'], a['mark']) for a in A)
    from concurrent.futures import ThreadPoolExecutor
    need = sorted({lf + d for pg in pages for lf in [leaf[pg]] for d in (-1, 0, 1)})
    with ThreadPoolExecutor(8) as ex: list(ex.map(Wt.image, need))
    recs = []; misses = []
    for pg, anchors in pages.items():
        lf = leaf[pg]; parts = []; items = []
        for k, a in enumerate(anchors, 1):
            key = '%s#%d' % (a['unit'], a['note'])
            qa = [t[0] for t in mc.tokens(a['before'])][-6:]
            qn = [t[0] for t in mc.tokens(a['start'])][:6]
            fa = find(Wt, {lf}, qa) or find(Wt, {lf - 1, lf + 1}, qa)
            fn = find(Wt, {lf}, qn, last=False) or find(Wt, {lf + 1}, qn, last=False)
            it = {'key': key, 'page': pg, 'label': 'A%d / N%d' % (k, k), 'before': a['before'][-60:].strip(), 'start': a['start'][:60].strip(),
                  'rule': a['mark'], 'double': double[(a['unit'], a['mark'])] > 1}
            if fa:
                alf = Wt.toks[fa[0]][1]
                if alf != lf: it['anchor_leaf'] = alf
                for l2, im in Wt.crop([fa[0]], below=1): parts.append(('A%d  p. %s  leaf %d   ...%s' % (k, pg, l2, ' '.join(a['before'].split()[-5:])), im))
            else: misses.append(('anchor', key, pg))
            if fn:
                for l2, im in Wt.crop([fn[0]]): parts.append(('N%d  p. %s  leaf %d   %s...' % (k, pg, l2, ' '.join(a['start'].split()[:4])), im))
            else: misses.append(('note', key, pg))
            items.append(it)
        if not parts or any(m[2] == pg for m in misses):   # the whole page where a crop is missing
            from PIL import Image
            im = Image.open(Wt.image(lf)).convert('L'); im.thumbnail((1500, 2600))
            parts.append(('p. %s  leaf %d  (whole page)' % (pg, lf), im))
        img = os.path.join(M, 'img', 'p%s.jpg' % pg)
        mc.stack(parts, img)
        recs.append({'page': pg, 'leaf': lf, 'image': img, 'items': items})
    json.dump({'pages': recs, 'misses': misses}, open(os.path.join(M, 'pages.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('pages', len(recs), 'anchors', sum(len(r['items']) for r in recs), 'misses', len(misses), misses[:20])
    jobs = []
    P = os.path.join(ROOT, 'tools', 'transcription', 'MARKS_PROMPT_MRO.md')

    def blind(rs):   # the readers do not see the marks the rule set
        return [{'page': r['page'], 'image': r['image'], 'items': [{k: i[k] for k in ('key', 'label', 'before', 'start')} for i in r['items']]} for r in rs]
    for b in range(0, len(recs), PER):
        n = b // PER
        fin = os.path.join(M, 'in', 'm%02d.json' % n); fout = os.path.join(M, 'out', 'm%02d.json' % n)
        json.dump({'pages': blind(recs[b:b + PER])}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'agent': n + 1, 'model': 'Claude Sonnet', 'pages': len(recs[b:b + PER]), 'notes': sum(len(r['items']) for r in recs[b:b + PER]),
                     'in': fin, 'out': fout, 'prompt': 'Read %s and follow it. Read %s and write %s.' % (P, fin, fout)})
    # the check: the pages of the units with two notes under one mark
    dp = [r for r in recs if any(i['double'] for i in r['items'])]
    fin = os.path.join(M, 'in', 'opus.json'); fout = os.path.join(M, 'out', 'opus.json')
    json.dump({'pages': blind(dp)}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    jobs.append({'agent': len(jobs) + 1, 'model': 'Claude Opus', 'pages': len(dp), 'notes': sum(len(r['items']) for r in dp),
                 'in': fin, 'out': fout, 'prompt': 'Read %s and follow it. Read %s and write %s.' % (P, fin, fout)})
    json.dump(jobs, open(os.path.join(M, 'jobs_read.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('jobs', [(j['model'], j['pages'], j['notes']) for j in jobs])


# ---------- round 2 (2026-12-24): the marks the first reading left open or read against the rule, read again (Claude Opus) on
# new crops (the OCR lines marked as captions now read), the whole page of the Mumbai copy and the same page of the Google copy
# (work/millar_ranks/marks/round2/)
NORM = lambda x: x.replace('||', '‖').replace('|', '‖').strip()


def first_reading():
    P = json.load(open(os.path.join(M, 'pages.json'), encoding='utf-8'))
    rule = {i['key']: (r['page'], i) for r in P['pages'] for i in r['items']}
    rd = {}
    for f in sorted(glob.glob(os.path.join(M, 'out', 'm*.json'))) + [os.path.join(M, 'out', 'opus.json')]:
        for x in json.load(open(f, encoding='utf-8'))['marks']: rd.setdefault(x['key'], []).append(x)
    return P, rule, rd


def open_keys(rule, rd):
    """Notes whose first readings leave the mark open: anchor and note differ, a mark not found or not read, or a mark other
    than the one the rule sets."""
    out = []
    for k, (pg, it) in rule.items():
        xs = rd.get(k, [])
        ms = {(NORM(x['anchor']), NORM(x['note'])) for x in xs}
        if len(ms) != 1: out.append(k); continue
        a, n = ms.pop()
        if a != n or a not in '*†‡§‖¶' or a != it['rule']: out.append(k)
    return out


def find_words(Wt, q):
    """The leaves where the folded words q stand one after another."""
    n = len(q)
    return sorted({Wt.toks[i][1] for i in range(len(Wt.toks) - n + 1) if all(Wt.toks[i + k][0] == q[k] for k in range(n))})


def cmd_round2():
    R2 = os.path.join(M, 'round2')
    for d in ('img', 'in', 'out'): os.makedirs(os.path.join(R2, d), exist_ok=True)
    P, rule, rd = first_reading()
    keys = open_keys(rule, rd)
    pages = sorted({rule[k][0] for k in keys}, key=lambda pg: [r['page'] for r in P['pages']].index(pg))
    print('open', len(keys), keys, 'pages', pages)
    Wt = mc.Witness(os.path.join(W, 'ia', '15221_djvu.xml'), 'india.history.resource.15221', os.path.join(W, 'img06'), 'm06')
    Wg = mc.Witness(os.path.join(W, 'ia', 'origindistincti00craigoog_djvu.xml'), 'origindistincti00craigoog', os.path.join(R2, 'imgg'), 'g06')
    recs = []
    for r in P['pages']:
        if r['page'] not in pages: continue
        lf = r['leaf']; parts = []
        for k, it in enumerate(r['items'], 1):
            qa = [t[0] for t in mc.tokens(it['before'])][-6:]; qn = [t[0] for t in mc.tokens(it['start'])][:6]
            fa = find(Wt, {lf}, qa) or find(Wt, {lf - 1, lf + 1}, qa)
            fn = find(Wt, {lf}, qn, last=False) or find(Wt, {lf + 1}, qn, last=False)
            if fa:
                for l2, im in Wt.crop([fa[0]], below=1): parts.append(('A%d  p. %s  leaf %d' % (k, r['page'], l2), im))
            if fn:
                for l2, im in Wt.crop([fn[0]], below=1): parts.append(('N%d  p. %s  leaf %d' % (k, r['page'], l2), im))
        whole = [os.path.join(R2, 'img', 'p%s_mumbai.jpg' % r['page'])]
        mc.stack([('p. %s  Mumbai copy, whole page, leaf %d' % (r['page'], lf), Wt.page(lf))], whole[0])
        it = r['items'][0]
        g = []
        for q in ([t[0] for t in mc.tokens(it['before'])][-4:], [t[0] for t in mc.tokens(it['start'])][:4]):
            g = find_words(Wg, q) if len(q) == 4 else []
            if len(g) == 1: break
        if len(g) == 1:
            whole.append(os.path.join(R2, 'img', 'p%s_google.jpg' % r['page']))
            mc.stack([('p. %s  Google copy, whole page, leaf %d' % (r['page'], g[0]), Wg.page(g[0]))], whole[-1])
        img = os.path.join(R2, 'img', 'p%s.jpg' % r['page'])
        mc.stack(parts, img)
        recs.append({'page': r['page'], 'image': img, 'pages': whole, 'items': [{x: i[x] for x in ('key', 'label', 'before', 'start')} for i in r['items']]})
    fin = os.path.join(R2, 'in', 'opus2.json'); fout = os.path.join(R2, 'out', 'opus2.json')
    json.dump({'pages': recs}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    Pr = os.path.join(ROOT, 'tools', 'transcription', 'MARKS_PROMPT_MRO.md')
    jobs = [{'job': 'ranks note marks, open marks read again', 'model': 'Claude Opus', 'pages': len(recs), 'notes': sum(len(r['items']) for r in recs),
             'in': fin, 'out': fout, 'prompt': 'Read %s and follow it. Read %s and write %s.' % (Pr, fin, fout)}]
    json.dump(jobs, open(os.path.join(R2, 'jobs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('pages', len(recs), 'notes', jobs[0]['notes'])


def cmd_apply():
    """The marks as read: round 2 (Claude Opus) where it read the note, else round 1 where Claude Sonnet read one mark at the anchor
    and the note (and Claude Opus, where it read the page, the same). Writes work/millar_ranks/marks/final.json and lists where
    the data (work/millar_ranks/report.json, "note anchors", written by mro_data.py) has another mark. After MARKS_READ in
    mro_data.py and a rebuild, the list is empty."""
    P, rule, rd = first_reading()
    r2 = {x['key']: x for x in json.load(open(os.path.join(M, 'round2', 'out', 'opus2.json'), encoding='utf-8'))['marks']}
    final = {}; open_ = []
    for k, (pg, it) in rule.items():
        xs = [r2[k]] if k in r2 else rd.get(k, [])
        ms = {(NORM(x['anchor']), NORM(x['note'])) for x in xs}
        a, n = next(iter(ms)) if len(ms) == 1 else (None, None)
        if a and a == n and a in '*†‡§‖¶': final[k] = {'page': pg, 'mark': a, 'by': 'round 2' if k in r2 else 'round 1'}
        else: open_.append(k)
    json.dump(final, open(os.path.join(M, 'final.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    A = json.load(open(os.path.join(W, 'report.json'), encoding='utf-8'))['note anchors']
    data = {'%s#%d' % (a['unit'], a['note']): a for a in A}
    diff = [(k, final[k]['page'], data[k]['mark'], final[k]['mark']) for k in final if data[k]['mark'] != final[k]['mark']]
    print('read', len(final), 'open', open_, 'data differs', len(diff))
    for d in diff: print('  %s p. %s: data %s, 1806 prints %s' % d)


if __name__ == '__main__':
    {'batches': cmd_batches, 'round2': cmd_round2, 'apply': cmd_apply}[sys.argv[1]]()
