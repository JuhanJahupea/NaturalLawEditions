# fil_1685.py prep | merge: the edition of 1685 against this text (Patriarcha, 1680): Edmund Bohun's edition, "corrected according
# to the Original Manuscript" (London: for Ric. Chiswell, 1685; archive.org film below), for the variants layer "1685 edition".
# prep: places each leaf of the 1685 film in the 1680 text (by word triples shared with its OCR), cuts the leaves that hold
#       Filmer's text into batches with the 1680 text they cover (work/filmer/e1685/in/eNNN.txt); downloads the leaf images.
#       Bohun's dedication, preface, contents and "Conclusion" are not compared.
# merge: the readers' lists (work/filmer/e1685/out/eNNN.json; the second readings, which replace them, in out2/) ->
#        work/filmer/e1685/changes1685.json, which tools/transcription/fil_data.py marks in data.json and tools/convert_filmer.py
#        makes into the layer.
import collections, html, json, os, re, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'filmer'); E = os.path.join(W, 'e1685')
IA = 'bim_early-english-books-1641-1700_patriarcha-or-the-natu_filmer-sir-robert_1685'
ED = 'filmer-patriarcha-1680'
TITLE = ('Patriarcha, or the Natural Power of Kings. By the learned Sir Robert Filmer, Baronet. The second edition, corrected '
         'according to the Original Manuscript. London: printed for Ric. Chiswell, 1685')
# the film's leaves that hold Filmer's text, in the order of the text (the film has chapter III, sections 13-17, after Bohun's
# Conclusion), cut into batches; and the 1680 units each batch covers
BATCHES = [
    (list(range(120, 131)), 'I.0', 'I.3'), (list(range(131, 142)), 'I.3', 'I.9'), (list(range(142, 153)), 'I.9', 'II.2'),
    (list(range(153, 164)), 'II.1', 'II.5'), (list(range(164, 175)), 'II.5', 'II.10'), (list(range(175, 186)), 'II.10', 'II.14'),
    (list(range(186, 197)), 'II.14', 'II.18'), (list(range(197, 208)), 'II.17', 'III.3'), (list(range(208, 219)), 'III.2', 'III.7'),
    (list(range(219, 230)), 'III.7', 'III.10'), (list(range(230, 241)), 'III.9', 'III.12'), (list(range(241, 248)) + [280, 281, 282], 'III.12', 'III.14'),
    (list(range(283, 296)), 'III.14', 'III.17'), (list(range(248, 255)) + list(range(298, 303)), 'III.17', 'III.18'),
]
LETTER = list(range(298, 303))
mode = sys.argv[1]
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))
U = {u['id']: u for u in T['units']}; ORDER = [u['id'] for u in T['units']]

if mode == 'prep':
    for d in ('img', 'in', 'out'): os.makedirs(os.path.join(E, d), exist_ok=True)
    jobs = []
    for k, (leaves, a, b) in enumerate(BATCHES):
        units = ORDER[ORDER.index(a):ORDER.index(b) + 1]
        if set(leaves) & set(LETTER): units = ['Let'] + units
        txt = ['BATCH e%03d. The 1685 leaves: %s.' % (k, ', '.join(str(x) for x in leaves)), '',
               'THE 1680 TEXT (units in [[ ]]; a paragraph break is shown as " / "; page breaks of 1680 are not shown):', '']
        for uid in units:
            u = U[uid]; t = u['text']
            for p in sorted(u.get('para', []), reverse=True): t = t[:p] + ' / ' + t[p:]
            txt.append('[[%s]]%s %s' % (uid, (' (side title: %s)' % u['margin']) if u.get('margin') else '', t))
            for n in u.get('notes', []): txt.append('[[%s, marginal note]] %s' % (uid, n['text']))
            txt.append('')
        txt.append('THE 1685 LEAVES (images):')
        for lf in leaves:
            p = os.path.join(E, 'img', 'n%d.jpg' % lf)
            if not os.path.exists(p):
                raw = os.path.join(E, 'raw', 'n%d.jpg' % lf); os.makedirs(os.path.dirname(raw), exist_ok=True)
                if not os.path.exists(raw): urllib.request.urlretrieve('https://archive.org/download/%s/page/n%d.jpg' % (IA, lf), raw)
                from PIL import Image
                im = Image.open(raw).convert('L')
                if im.height > 2000: im = im.resize((int(im.width * 2000 / im.height), 2000))
                im.save(p, quality=85)
            txt.append('LEAF %d: %s' % (lf, p))
        open(os.path.join(E, 'in', 'e%03d.txt' % k), 'w', encoding='utf-8').write('\n'.join(txt) + '\n')
        jobs.append((k, len(leaves), units[0], units[-1]))
    print(len(BATCHES), 'batches', sum(len(b[0]) for b in BATCHES), 'leaves', jobs)

elif mode == 'merge':
    # the readers' passages are copied from the text before the QC corrections ("Iudges"); the corrections are applied to them
    FIXES = collections.defaultdict(list)
    fp = os.path.join(W, 'fil_qc', 'fixes.json')
    for f in (json.load(open(fp, encoding='utf-8'))['fixes'] if os.path.exists(fp) else []): FIXES[f['unit']].append((f['old'], f['new']))
    def locate(uid, ps):
        t = U[uid]['text']
        if ps and t.count(ps) == 1: return ps
        q = ps
        for old, new in FIXES[uid]: q = q.replace(old, new)
        return q if q and t.count(q) == 1 else None
    def fold(w): return re.sub(r"[^a-z]", '', w.lower().replace('j', 'i').replace('v', 'u'))
    def unique_before(t, a, b):
        k = 12
        while k < a and t.count(t[a - k:b]) > 1: k += 12
        return t[max(0, a - k):a]
    DESC = ("The second edition (London 1685, edited by Edmund Bohun, \u201ccorrected according to the Original Manuscript\u201d) against "
            "this text, read on the page images of the EEBO film (archive.org %s). Listed: words changed, dropped or added, the passages "
            "1685 adds, and the notes and references it adds in the margin. A change of wording is given as the words that differ: words the "
            "two editions share at either end are left out. Not listed: spelling, capitals, italics, stops, the paragraph numbers that "
            "1685 adds, and the chapter headings. The side titles of this edition are the items of the chapter lists, which both editions print at the "
            "head of each chapter, not beside the text; they are not items. Pages are given as 1685 prints them; it misnumbers pp. 53 and "
            "102 to 111. %s. Not checked by hand.")
    items = []; st = collections.Counter(); bad = []
    for k in range(len(BATCHES)):
        p2 = os.path.join(E, 'out2', 'e%03d.json' % k); p1 = os.path.join(E, 'out', 'e%03d.json' % k)
        p = p2 if os.path.exists(p2) else p1
        if not os.path.exists(p): st['batch missing'] += 1; continue
        st['batches read (check)' if p == p2 else 'batches read (first reading)'] += 1
        for L in json.load(open(p, encoding='utf-8')).get('leaves', []):
            for c in L.get('changes', []):
                if c.get('check'): st['check: ' + str(c['check'])] += 1
                uid = c.get('unit'); u = U.get(uid)
                if not u: bad.append(('unit', c)); continue
                t = u['text']; ty = c.get('type')
                if ty == 'dropped' and u.get('margin') and c.get('passage_1680', '').strip() in u['margin']:
                    st['side title (in the description)'] += 1; continue   # the edition's side titles: see DESC
                if ty in ('changed', 'dropped'):
                    ps = locate(uid, c.get('passage_1680', ''))
                    if not ps: bad.append(('passage not found once', c)); continue
                    a = t.index(ps); b = a + len(ps); rd = c.get('reading_1685', '') if ty == 'changed' else ''
                    if ty == 'changed':
                        # only the words that differ: common words at both ends (spelling, case and stops aside) are left out
                        A = [(m.group(), m.start() + a, m.end() + a) for m in re.finditer(r'\S+', ps)]; R = rd.split(); n0 = 0
                        while A and R and fold(A[0][0]) == fold(R[0]) and fold(A[0][0]): last = A.pop(0); R.pop(0); n0 += 1
                        while A and R and fold(A[-1][0]) == fold(R[-1]) and fold(A[-1][0]): A.pop(); R.pop()
                        if not A and not R: st['spelling only, left out'] += 1; continue
                        rd = ' '.join(R)
                        if A: a, b = A[0][1], A[-1][2]
                        else: a = b = last[2] if n0 else a   # a pure addition: after the last common word at the start
                    typ = ('changed in 1685' if a < b and rd else 'dropped in 1685' if a < b else 'words added in 1685')
                    it = {'unit': uid, 'part': 't', 'passage': t[a:b], 'before': unique_before(t, a, b), 'reading': rd, 'type': typ}
                elif ty in ('added', 'note added'):
                    bf = locate(uid, (c.get('before_1680') or '').split(' / ')[-1])
                    if not bf: bad.append(('place not found once', c)); continue
                    b = t.index(bf) + len(bf)
                    it = {'unit': uid, 'part': 't', 'passage': '', 'before': unique_before(t, b, b),
                          'reading': ('(note: %s)' % c['reading_1685']) if ty == 'note added' else c.get('reading_1685', ''),
                          'type': 'passage added in 1685' if ty == 'added' else 'note added in 1685'}
                else: bad.append(('type', c)); continue
                it['content'] = c.get('note', '') or ''
                it['otherPages'] = [str(c.get('page1685') or L.get('page1685') or '')]
                it['otherLink'] = 'https://archive.org/details/%s/page/n%d/mode/1up' % (IA, int(L['leaf']))
                items.append(it); st[it['type']] += 1
    def pos(x): return U[x['unit']]['text'].index(x['before'] + x['passage']) + len(x['before'])
    items.sort(key=lambda x: (ORDER.index(x['unit']), pos(x), x['passage'] == ''))
    # two items on the same words: the later one goes (the check reader is asked to list each place once)
    keep = []
    for x in items:
        if keep and keep[-1]['unit'] == x['unit'] and x['passage'] and keep[-1]['passage'] and pos(x) < pos(keep[-1]) + len(keep[-1]['passage']):
            bad.append(('overlaps the item before', x)); st['overlap, left out'] += 1; continue
        keep.append(x)
    items = keep
    for i, it in enumerate(items): it['id'] = 'v%d' % (i + 1)
    json.dump({'format': 'fil-1685/1', 'title': TITLE, 'film': IA, 'ids': [i['id'] for i in items],
               'other': 'London 1685, the second edition, "corrected according to the Original Manuscript" (the EEBO film, archive.org %s)' % IA,
               'description': DESC % (IA,
                                      'Read by Claude Sonnet; checked on the page images by Claude Opus' if st['batches read (check)'] == len(BATCHES) else
                                      'Read by Claude Sonnet (first reading; %d of %d batches checked by Claude Opus)' % (st['batches read (check)'], len(BATCHES))),
               'counts': dict(st), 'items': items, 'rejected': bad},
              open(os.path.join(E, 'changes1685.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(dict(st), 'rejected', len(bad))
