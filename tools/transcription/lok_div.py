# lok_div.py: the divergence layer of Locke's Two Treatises (locke-two-treatises-1764): places where Locke, answering a passage of
# Filmer that he quotes or cites, holds otherwise than Filmer. Model: tools/transcription/car_div.py.
#   lok_div.py screen [most units a batch, default 12; batches of about 55,000 characters]: every unit of Locke with a passage of Filmer it answers: the passages of its
#     reuse rows (editions/locke-two-treatises-1764/passes/filmer-patriarcha-1680.json and filmer-tracts-1679.json) and the pages it
#     cites ("p. 12": Patriarcha, London 1680; "O. 245", "Observations, 158": Filmer's tracts by the pages of the collection of 1684,
#     texts/filmer-tracts-1679). A segment of Patriarcha is its unit cut to 3,500 characters around the words Locke takes (around
#     the page he cites); a segment of the tracts is the page of 1679 and the next. LEAN_DIV_SCREEN_PROMPT_LOK.md (Claude Sonnet).
#     Writes work/locke/div/screen/in/dNN.txt, .json.
#   lok_div.py verify [min confidence, default 0.5]: the pairs the screen flagged (diverges or partly) in batches of 10 for
#     LEAN_DIV_VERIFY_PROMPT_LOK.md (Claude Opus), with the whole unit and the whole Filmer unit or pages.
#   lok_div.py write <date>: the kept verdicts (confidence >= 0.5) -> editions/locke-two-treatises-1764/passes/divergences-<text>.json.
import collections, glob, json, os, re, sys, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lok_shared as S

MODE = sys.argv[1] if len(sys.argv) > 1 else ''
D = os.path.join(S.W, 'div')
T = S.load(os.path.join(S.ROOT, 'editions', S.ED, 'text.json'))['units']; U = {u['id']: u for u in T}; ORDER = [u['id'] for u in T]
FIL = S.load(os.path.join(S.ROOT, 'editions', 'filmer-patriarcha-1680', 'text.json'))['units']; FU = {u['id']: u for u in FIL}
FT = S.load(os.path.join(S.ROOT, 'texts', 'filmer-tracts-1679', 'FT79.json'))['pages']; FTN = {p['id']: k for k, p in enumerate(FT)}
PASS = os.path.join(S.ROOT, 'editions', S.ED, 'passes')
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'


def wrap(lines):
    t = '\n'.join(lines)
    return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l
                     for l in t.split('\n'))


def ptext(u, part): return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


def fil_page_off(u, printed):
    """The offset in a Patriarcha unit where the printed page begins (0 for its first page)."""
    for o, vol, scan, p in u.get('pb', []):
        if p == printed: return o
    return 0


def fil_units_of_page(n):
    return [u['id'] for u in FIL if u['id'][:1] in 'I' and any(p['printed'] == str(n) for p in u.get('pages', []))
            or u['id'][:2] in ('II', 'II') and any(p['printed'] == str(n) for p in u.get('pages', []))]


def tracts_of_page(n):
    return [p['id'] for p in FT if str(n) in p.get('pages1684', [])]


def fil_cut(uid, at=None, printed=None, n=3500):
    t = FU[uid]['text']
    c = t.find(at[:60]) if at else -1
    if c < 0 and printed: c = fil_page_off(FU[uid], printed)
    if c < 0: c = 0
    a = max(0, c - n // 3); b = min(len(t), a + n)
    return ('[...] ' if a else '') + t[a:b] + (' [...]' if b < len(t) else '')


def ft_text(pid):
    k = FTN[pid]; p = FT[k]; nx = FT[k + 1] if k + 1 < len(FT) else None
    return p['body'] + (' | ' + nx['body'] if nx else '')


def ft_label(pid):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lok_reuse import tract
    p = FT[FTN[pid]]
    pg = pid.split('.', 1)[1]; p84 = ', '.join(p.get('pages1684', []))
    where = '1679, preface, scan %s' % p['scan'] if p.get('kind') == 'front' or not p.get('page') else '1679 p. %s' % pg
    return '%s, %s%s' % (tract(pid), where, ' (1684 p. %s)' % p84 if p84 else '')


def segments():
    """Per Locke unit: {key: (text id, place, why, words Locke takes)}."""
    seg = collections.defaultdict(dict)
    for tid in ('filmer-patriarcha-1680', 'filmer-tracts-1679'):
        P = S.load(os.path.join(PASS, tid + '.json'))
        for r in P['rows']:
            to = r['toUnit'] if tid == 'filmer-patriarcha-1680' else r['locus']
            if tid == 'filmer-tracts-1679':
                pid = next(p['id'] for p in FT if p['url'] and p['url'] == r['links'][0][1]) if r['links'] else None
                if not pid: continue
                key = ('T', pid)
            else:
                key = ('P', to)
            d = seg[r['unit']].setdefault(key, {'words': 0, 'source': r['source'], 'cited': False})
            d['words'] += len(r['passage'].split())
    # pages Locke cites
    for u in T:
        if u['div'] not in ('I', 'II'): continue
        parts = [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
        for part, t in parts:
            for m in re.finditer(r'(Observations?,?|O\.)\s*(?:p\.\s*)?(\d{2,3})\b|\b[Pp]\.\s*(\d{1,3})\b', t):
                if m.group(2):
                    for pid in tracts_of_page(m.group(2))[:1]:
                        seg[u['id']].setdefault(('T', pid), {'words': 0, 'source': '', 'cited': True})['cited'] = True
                elif m.group(3):
                    before = t[max(0, m.start() - 30):m.start()]
                    if re.search(r'Observ|O\.\s*$', before): continue
                    for fid in [f['id'] for f in FIL if f['id'][0] in 'I' and any(p['printed'] == m.group(3) for p in f.get('pages', []))][:2]:
                        d = seg[u['id']].setdefault(('P', fid), {'words': 0, 'source': '', 'cited': True, 'page': m.group(3)})
                        d['cited'] = True; d.setdefault('page', m.group(3))
    return seg


if MODE == 'screen':
    per = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    out = os.path.join(D, 'screen'); os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    seg = segments()
    todo = [uid for uid in ORDER if uid in seg]
    nseg = 0; batches = []
    blocks = []
    for uid in todo:
        o = []; its = []
        if True:
            u = U[uid]
            body = u['text'] + ''.join('\n[note %s] %s' % (n.get('mark', ''), n['text']) for n in u.get('notes', []))
            o.append('ITEM %s\nLOCKE (%s):\n%s\nSEGMENTS:' % (uid, 'First Treatise' if uid.startswith('I.') else 'Second Treatise', cap(body, 6000)))
            for k, (key, d) in enumerate(sorted(seg[uid].items(), key=lambda x: (-x[1]['words'], x[0]))[:4]):
                kind, place = key; sk = '%s.s%d' % (uid, k)
                why = ('shared wording, %d words' % d['words'] if d['words'] else '') + ('; ' if d['words'] and d['cited'] else '') + \
                      ('Locke cites the page' if d['cited'] else '')
                if kind == 'P':
                    label = 'Patriarcha (1680), %s' % place + (', p. %s' % d['page'] if d.get('page') else '')
                    text = fil_cut(place, d['source'] or None, d.get('page'))
                else:
                    label = ft_label(place); text = cap(ft_text(place), 3500)
                o.append('SEGMENT %s | %s | %s\n%s' % (sk, label, why, text))
                its.append({'unit': uid, 'key': sk, 'text': 'filmer-patriarcha-1680' if kind == 'P' else 'filmer-tracts-1679', 'place': place,
                            'label': label}); nseg += 1
            o.append('')
        blocks.append((o, its))
    groups = [[]]; size = 0
    for o, its in blocks:   # batches of about 55,000 characters and at most `per` units
        n = sum(len(x) for x in o)
        if groups[-1] and (size + n > 55000 or len(groups[-1]) >= per): groups.append([]); size = 0
        groups[-1].append((o, its)); size += n
    for k, g in enumerate(groups, 1):
        name = 'd%02d' % k
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap([x for o, _ in g for x in o]))
        S.dump([i for _, its in g for i in its], '%s/in/%s.json' % (out, name)); batches.append(name)
    jobs = [{'task': n, 'model': 'Claude Sonnet', 'in': '%s/in/%s.txt' % (out, n), 'out': '%s/out/%s.json' % (out, n),
             'prompt': 'Read %s and follow it. Your batch: read %s/in/%s.txt and write %s/out/%s.json.'
                       % (os.path.join(S.ROOT, 'tools', 'transcription', 'LEAN_DIV_SCREEN_PROMPT_LOK.md'), out, n, out, n)} for n in batches]
    S.dump(jobs, os.path.join(D, 'jobs_screen.json'))
    print(len(todo), 'units', nseg, 'segments;', len(batches), 'batches; chars', [os.path.getsize('%s/in/%s.txt' % (out, n)) for n in batches])
    sys.exit()


def flagged(P):
    """The pairs Claude Opus verifies: "diverges" at confidence 0.6 or more, and every "partly" and "follows". "diverges" under
    0.6 is dropped unchecked."""
    rel = P.get('relation'); c = float(P.get('confidence', 0) or 0)
    return P.get('same_question') and (rel in ('partly', 'follows') or rel == 'diverges' and c >= 0.6)


def seg_text(it):
    if it['text'] == 'filmer-patriarcha-1680': return cap(FU[it['place']]['text'], 12000)
    return cap(ft_text(it['place']), 8000)


if MODE == 'verify':
    sd = os.path.join(D, 'screen'); out = os.path.join(D, 'verify'); os.makedirs(out + '/in', exist_ok=True); os.makedirs(out + '/out', exist_ok=True)
    ins = {i['key']: i for f in glob.glob(sd + '/in/d*.json') for i in S.load(f)}
    V = {}; Q = {}
    for f in sorted(glob.glob(sd + '/out/d*.json')):
        for it in S.load(f)['items']:
            Q[it['unit']] = it.get('question', '')
            for p in it['pairs']: V[p['key']] = p
    st = collections.Counter((p.get('relation') if p.get('same_question') else 'not the same question') for p in V.values())
    todo = collections.defaultdict(list)
    for k, p in V.items():
        if k in ins and flagged(p): todo[ins[k]['unit']].append((ins[k], p))
    blocks = []
    for uid in [u for u in ORDER if u in todo]:
        u = U[uid]; o = []; its = []
        body = u['text'] + ''.join('\n[note %s] %s' % (n.get('mark', ''), n['text']) for n in u.get('notes', []))
        o.append('UNIT %s\nLOCKE (%s, the whole section):\n%s\n' % (uid, 'First Treatise' if uid.startswith('I.') else 'Second Treatise', body))
        for it, p in sorted(todo[uid], key=lambda x: x[0]['key']):
            o.append('ITEM %s | %s\nFILMER:\n%s\nFIRST READER (check it; do not trust it): question: %s | relation: %s | confidence %s\nFilmer: %s\nLocke: %s\n' % (
                it['key'], it['label'], seg_text(it), Q.get(uid, ''), p.get('relation'), p.get('confidence'),
                p.get('filmer_answer', ''), p.get('locke_answer', '')))
            its.append({'unit': uid, 'key': it['key'], 'text': it['text'], 'place': it['place'], 'label': it['label'], 'screen': p,
                        'question': Q.get(uid, '')})
        blocks.append((o, its))
    groups = [[]]; size = 0
    for o, its in blocks:   # batches of about 60,000 characters and at most 10 items
        n = sum(len(x) for x in o)
        if groups[-1] and (size + n > 60000 or sum(len(i) for _, i in groups[-1]) + len(its) > 10): groups.append([]); size = 0
        groups[-1].append((o, its)); size += n
    jobs = []
    for k, g in enumerate(groups, 1):
        name = 'v%02d' % k
        open('%s/in/%s.txt' % (out, name), 'w').write(wrap([x for o, _ in g for x in o]))
        S.dump([i for _, its in g for i in its], '%s/in/%s.json' % (out, name))
        jobs.append({'task': name, 'model': 'Claude Opus', 'in': '%s/in/%s.txt' % (out, name), 'out': '%s/out/%s.json' % (out, name),
                     'items': sum(len(i) for _, i in g),
                     'prompt': 'Read %s and follow it. Your batch: read %s/in/%s.txt and write %s/out/%s.json.'
                               % (os.path.join(S.ROOT, 'tools', 'transcription', 'LEAN_DIV_VERIFY_PROMPT_LOK.md'), out, name, out, name)})
    S.dump(jobs, os.path.join(D, 'jobs_verify.json'))
    print('screened', len(V), dict(st), ';', sum(len(v) for v in todo.values()), 'flagged in', len(todo), 'units;', len(jobs), 'batches',
          [(j['task'], j['items'], os.path.getsize(j['in'])) for j in jobs])
    sys.exit()

if MODE == 'write':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from merge_find import find
    DATE = sys.argv[2]; vd = os.path.join(D, 'verify')
    ins = {i['key']: i for f in glob.glob(vd + '/in/v*.json') for i in S.load(f)}
    items = collections.defaultdict(list); fails = collections.Counter(); seen = set()
    for f in sorted(glob.glob(vd + '/out/v*.json')):
        for v in S.load(f)['items']:
            k = v.get('key')
            if k not in ins or k in seen: fails['unknown or repeated item'] += 1; continue
            seen.add(k); it = ins[k]
            if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
            if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
            u = U[it['unit']]
            a = find(u['text'], v.get('locke_passage', '')); src = FU[it['place']]['text'] if it['text'] == 'filmer-patriarcha-1680' else ft_text(it['place'])
            b = find(src, v.get('source_passage', ''))
            if not a: fails['Locke passage not found'] += 1; continue
            if not b: fails['Filmer passage not found'] += 1; continue
            if it['text'] == 'filmer-patriarcha-1680':
                locus = 'Filmer, Patriarcha (1680), %s' % it['label'].split(', ', 1)[1]; sid = 'FIL80.%s' % it['place']
                links = [['Patriarcha %s' % it['place'], '?ed=filmer-patriarcha-1680#%s' % it['place']]]
            else:
                p = FT[FTN[it['place']]]; locus = 'Filmer, %s' % it['label']; sid = 'FT79.%s' % it['place']
                links = [['1679, %s' % ('scan %s' % p['scan'] if p.get('kind') == 'front' or not p.get('page') else 'p. %s' % p['page']), p['url']]] if p.get('url') else []
                locus = 'Filmer, %s' % ft_label(it['place'])
            items[it['text']].append({'unit': it['unit'], 'text': it['text'], 'locus': locus, 'sourceId': sid, 'relation': v['relation'],
                                      'severity': int(v['severity']), 'question': (v.get('question') or it['question']).strip(),
                                      'comment': v['comment'].strip(), 'passage': u['text'][a[0]:a[1]], 'sourcePassage': src[b[0]:b[1]],
                                      'confidence': round(float(v['confidence']), 2), 'family': 'F' if it['text'] == 'filmer-patriarcha-1680' else 'T',
                                      'links': links})
    order = {uid: i for i, uid in enumerate(ORDER)}
    SRC = {'filmer-patriarcha-1680': "Filmer's Patriarcha (London 1680; the collection's edition filmer-patriarcha-1680)",
           'filmer-tracts-1679': "Filmer's tracts (London 1679; the source text texts/filmer-tracts-1679, cited by Locke by the pages of 1684)"}
    for tid in SRC:
        L = sorted(items.get(tid, []), key=lambda d: (order[d['unit']], -d['severity']))
        f = os.path.join(PASS, 'divergences-%s.json' % tid)
        if not L:
            if os.path.exists(f): os.remove(f)
            continue
        S.dump({'format': 'nle-pass/1', 'edition': S.ED, 'text': tid, 'date': DATE,
                'source': '%s: every section of Locke that quotes or cites a passage of it screened by Claude Sonnet against the passage; '
                          'the flagged pairs kept or rejected by Claude Opus (tools/transcription/lok_div.py)' % SRC[tid], 'items': L}, f)
        print(tid, len(L), 'items', dict(collections.Counter(d['relation'] for d in L)), 'severity', dict(collections.Counter(d['severity'] for d in L)))
    print('dropped', dict(fails))
