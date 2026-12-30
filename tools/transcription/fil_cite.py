# fil_cite.py batches | merge <date>: Filmer's English of Bellarmine (De laicis, Disputationes ed. 1620) and Suárez (De legibus,
# Coimbra 1612) in Patriarcha (London 1680), read against the Latin of the collection.
# Filmer names his authors but no book, chapter or page: he quotes Bellarmine "in those places we cited at first" (II.9) and gives
# Suárez's arguments in English. So the places are found here, not read from the text: for each Patriarcha unit that names Bellarmine
# or Suárez, the units of the named work nearest to it by vocabulary, Filmer's English against the English layer of the Latin edition
# (Tutino's Bellarmine; the Carnegie Suárez, which covers De legibus III); at most four candidates a unit.
#   batches: work/filmer/cite/in/pNNN.txt for LEAN_PARALLEL_PROMPT_FIL.md (Claude Sonnet): each item a Patriarcha unit with its
#     candidates, the Latin and the English of each; the reader quotes both passages, labels the rendering and says where Filmer's
#     answer diverges from the source.
#   merge <date>: the rows (work/filmer/cite/out/pNNN.json; the Claude Opus check of the flagged pairs in out2/, which replaces them)
#     -> editions/filmer-patriarcha-1680/passes/<text id>.json (step P), and the pairs marked alters, partly or diverges ->
#     work/filmer/cite/flags.json for the check.
import collections, glob, json, math, os, re, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ED = 'filmer-patriarcha-1680'; D = os.path.join(ROOT, 'work', 'filmer', 'cite')
SRC = {'Bellarmine': ('bellarmine-de-laicis-1620', 'Bellarmine, De laicis (Disputationes, ed. 1620)', None),
       'Suarez': ('suarez-de-legibus-1612', 'Suárez, De legibus (Coimbra 1612)', 'III.')}
mode = sys.argv[1]
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8')); U = {u['id']: u for u in T['units']}
STOP = set('which their there these those other being would should could about against without within before after because whereas'
           ' himself themselves itself every never under great people power'.split())


def stems(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if not unicodedata.combining(c))
    return [w[:6] for w in re.findall(r'[a-z]+', t) if len(w) >= 5 and w not in STOP]


def load(ed, prefix):
    tx = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']}
    en = json.load(open(os.path.join(ROOT, 'editions', ed, 'layers', 'english.json'), encoding='utf-8'))['units']
    keys = [k for k in en if k in tx and (prefix is None or k.startswith(prefix)) and tx[k].get('kind') != 'heading']
    return tx, en, keys


if mode == 'batches':
    for d in ('in', 'out'): os.makedirs(os.path.join(D, d), exist_ok=True)
    items = []
    for name, (ed, label, prefix) in SRC.items():
        tx, en, keys = load(ed, prefix)
        docs = {k: collections.Counter(stems(' '.join(en[k].get('sents', [])))) for k in keys}
        df = collections.Counter(w for b in docs.values() for w in b); n = len(docs)
        def vec(b): return {w: c * math.log(n / df[w]) for w, c in b.items() if w in df}
        V = {k: vec(b) for k, b in docs.items()}
        def cos(a, b): return sum(a[w] * b.get(w, 0) for w in a) / (math.sqrt(sum(x * x for x in a.values())) * math.sqrt(sum(x * x for x in b.values())) or 1)
        for u in T['units']:
            if u['div'] not in ('I', 'II', 'III') or u['n'] == '0' or name not in u['text'].replace('Suárez', 'Suarez'): continue
            q = vec(collections.Counter(stems(u['text'])))
            best = sorted(keys, key=lambda k: -cos(q, V[k]))[:4]
            items.append({'unit': u['id'], 'author': name, 'edition': ed, 'label': label,
                          'candidates': [{'key': k, 'score': round(cos(q, V[k]), 3)} for k in best]})
    B = [items[i:i + 3] for i in range(0, len(items), 3)]
    for k, part in enumerate(B):
        out = []
        for j, it in enumerate(part):
            u = U[it['unit']]; t = u['text']
            for p in sorted(u.get('para', []), reverse=True): t = t[:p] + ' / ' + t[p:]
            out.append('ITEM %d: %s (names %s)\nENGLISH (Filmer): %s\n' % (j + 1, it['unit'], it['author'], t))
            tx, en, keys = load(it['edition'], None)
            for c in it['candidates']:
                out.append('CANDIDATE %s (%s)\nLATIN: %s\nENGLISH OF THE LATIN (a modern translation, for the sense only): %s\n' % (
                    c['key'], it['label'], tx[c['key']]['text'][:6000], ' '.join(en[c['key']].get('sents', []))[:4000]))
        open(os.path.join(D, 'in', 'p%03d.txt' % k), 'w', encoding='utf-8').write('\n'.join(out))
    json.dump(items, open(os.path.join(D, 'items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(items), 'items', collections.Counter(i['author'] for i in items), len(B), 'batches',
          [(i['unit'], i['author'], [c['key'] for c in i['candidates']]) for i in items])

elif mode == 'check':
    # the check by Claude Opus (CITE_CHECK_PROMPT_FIL.md): the pairs with a rendering marked alters or a relation partly, a sample of
    # the pairs marked diverges (SAMPLE), and candidates the first reader said were missing (EXTRA): work/filmer/cite/in2/k000.txt
    SAMPLE = [('I.2', 'VI.3'), ('II.2', 'III.2.3'), ('II.5', 'VI.5')]
    EXTRA = [('I.2', 'VI.4', 'bellarmine-de-laicis-1620', 'Bellarmine, De laicis (Disputationes, ed. 1620)')]
    os.makedirs(os.path.join(D, 'in2'), exist_ok=True); os.makedirs(os.path.join(D, 'out2'), exist_ok=True)
    items = json.load(open(os.path.join(D, 'items.json'), encoding='utf-8'))
    by = {(i['unit'], c['key']): i for i in items for c in i['candidates']}
    for i in items:
        for j in items:
            if j['edition'] == i['edition']:
                for c in j['candidates']: by.setdefault((i['unit'], c['key']), i)
    got = {}
    for f in sorted(glob.glob(os.path.join(D, 'out', 'p*.json'))):
        for it in json.load(open(f, encoding='utf-8')).get('items', []):
            for p in it.get('pairs', []): got[(it['unit'], p['key'])] = p
    pick = [k for k, p in got.items() if p.get('parallel') and (p.get('relation') == 'partly' or any(r.get('rendering') == 'alters' for r in p.get('rows', [])))]
    pick += [k for k in SAMPLE if k not in pick]
    out = []; n = 0
    def unit_text(uid):
        u = U[uid]; t = u['text']
        for q in sorted(u.get('para', []), reverse=True): t = t[:q] + ' / ' + t[q:]
        return t
    for (uid, key) in pick:
        it = by[(uid, key)]; tx, en, _ = load(it['edition'], None); n += 1
        out.append('PAIR %d: %s with %s (%s)\nENGLISH (Filmer): %s\nLATIN (%s): %s\nENGLISH OF THE LATIN (for the sense only): %s\nFIRST READING: %s\n' % (
            n, uid, key, it['label'], unit_text(uid), key, tx[key]['text'][:6000], ' '.join(en[key].get('sents', []))[:4000], json.dumps(got[(uid, key)], ensure_ascii=False)))
    for uid, key, ed, label in EXTRA:
        tx, en, _ = load(ed, None); n += 1
        out.append('PAIR %d: %s with %s (%s)\nENGLISH (Filmer): %s\nLATIN (%s): %s\nENGLISH OF THE LATIN (for the sense only): %s\nFIRST READING: none (a candidate the first reader did not have)\n' % (
            n, uid, key, label, unit_text(uid), key, tx[key]['text'][:6000], ' '.join(en[key].get('sents', []))[:4000]))
        it = next(i for i in items if i['unit'] == uid and i['edition'] == ed)
        if key not in [c['key'] for c in it['candidates']]: it['candidates'].append({'key': key, 'score': None, 'added': 'check'})
    json.dump(items, open(os.path.join(D, 'items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(D, 'in2', 'k000.txt'), 'w', encoding='utf-8').write('\n'.join(out))
    print(n, 'pairs', pick, EXTRA)

elif mode == 'merge':
    from merge_find import find
    DATE = sys.argv[2]; items = json.load(open(os.path.join(D, 'items.json'), encoding='utf-8'))
    by = {(i['unit'], c['key']): i for i in items for c in i['candidates']}
    for i in items:
        for j in items:
            if j['edition'] == i['edition']:
                for c in j['candidates']: by.setdefault((i['unit'], c['key']), i)
    got = {}
    for sub in ('out', 'out2'):
        for f in sorted(glob.glob(os.path.join(D, sub, '[pk]*.json'))):
            for it in json.load(open(f, encoding='utf-8')).get('items', []):
                for p in it.get('pairs', []): got[(it['unit'], p['key'])] = dict(p, _from=sub)
    rows = collections.defaultdict(list); flags = []; st = collections.Counter(); divs = collections.defaultdict(list)
    BASE = {'bellarmine-de-laicis-1620': (1000, 'B', 'source (Bellarmine)'), 'suarez-de-legibus-1612': (2000, 'S', 'source (Suárez)')}
    TITLE_OF = {'bellarmine-de-laicis-1620': 'De laicis', 'suarez-de-legibus-1612': 'De legibus'}
    SID = {'bellarmine-de-laicis-1620': 'LAI', 'suarez-de-legibus-1612': 'LEG'}
    for (uid, key), p in got.items():
        it = by.get((uid, key))
        if not it or not p.get('parallel'): st['no parallel'] += 1; continue
        ed = it['edition']; tx = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']}
        for r in p.get('rows', []):
            a = find(U[uid]['text'], r.get('filmer', '')); b = find(tx[key]['text'], r.get('latin', ''))
            if not a or not b: st['passage not found'] += 1; continue
            rows[ed].append({'unit': uid, 'at': [['t', a[0], a[1]]], 'work': it['label'], 'locus': key, 'label': r['label'],
                             'confidence': r.get('confidence', 0.5), 'passage': U[uid]['text'][a[0]:a[1]], 'source': tx[key]['text'][b[0]:b[1]],
                             'toUnit': key, 'rendering': r.get('rendering'), 'renderingNote': r.get('rendering_note', ''),
                             'review': {'step': 'P2' if p['_from'] == 'out2' else 'P', 'date': DATE}})
            st['row'] += 1
            if p['_from'] == 'out' and r.get('rendering') == 'alters': flags.append({'kind': 'rendering', 'unit': uid, 'key': key, 'row': r})
        if p.get('relation') in ('partly', 'diverges'):
            st[p['relation']] += 1
            if p['_from'] == 'out': flags.append({'kind': 'relation', 'unit': uid, 'key': key, 'pair': p})
            # a divergence item: the passages of the pair's first row that both texts hold; severity from the check reader, or by rule
            # (diverges 3: Filmer rejects the thesis; partly 2)
            for r in sorted(p.get('rows', []), key=lambda r: -float(r.get('confidence') or 0)):
                a = find(U[uid]['text'], r.get('filmer', '')); b = find(tx[key]['text'], r.get('latin', ''))
                if a and b: break
            else: st['divergence without passage'] += 1; continue
            sev = int(p.get('severity') or (3 if p['relation'] == 'diverges' else 2))
            divs[ed].append({'unit': uid, 'text': ed, 'locus': '%s, %s' % (TITLE_OF[ed], key), 'sourceId': '%s.%s' % (SID[ed], key),
                             'relation': p['relation'], 'severity': sev, 'question': (p.get('question') or '').strip(),
                             'comment': ('%s %s' % ((p.get('source_answer') or '').strip(), (p.get('filmer_answer') or '').strip())).strip(),
                             'passage': U[uid]['text'][a[0]:a[1]], 'sourcePassage': tx[key]['text'][b[0]:b[1]],
                             'confidence': round(float(p.get('confidence') or 0.5), 2), 'family': BASE[ed][1],
                             'links': [['%s %s' % (TITLE_OF[ed], key), '?ed=%s#%s' % (ed, key)]], '_from': p['_from'], '_new': p.get('verdict') == 'new'})
    os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
    ORDER_U = [u['id'] for u in T['units']]
    SRC = {'bellarmine-de-laicis-1620': "Bellarmine, De laicis (Paris 1620), the collection's Latin edition",
           'suarez-de-legibus-1612': "Suárez, De legibus (Coimbra 1612), the collection's Latin edition"}
    for ed, dd in divs.items():
        dd.sort(key=lambda d: (ORDER_U.index(d['unit']), -d['severity']))
        n2 = sum(1 for d in dd if d['_from'] == 'out2'); nn = sum(1 for d in dd if d.get('_new'))
        for d in dd: d.pop('_from'); d.pop('_new', None)
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': ed, 'date': DATE,
             'source': '%s: the pairs that Filmer answers, found by vocabulary (tools/transcription/fil_cite.py), marked partly or diverges by the parallel reader (Claude Sonnet)%s; %d of %d read by Claude Opus. severity: from Claude Opus where read; otherwise 3 for diverges, 2 for partly. comment: the source\'s answer, then Filmer\'s' % (SRC[ed], ' or added at the check (%d)' % nn if nn else '', n2, len(dd)),
             'items': dd}
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % ed), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        st['divergence items'] += len(dd)
    for ed, rr in rows.items():
        b0, fam, slab = BASE[ed]
        rr.sort(key=lambda r: ([u['id'] for u in T['units']].index(r['unit']), r['at'][0][1]))
        for k, r in enumerate(rr):
            r.update({'id': b0 + k, 'family': fam, 'page': '', 'inNote': False, 'links': [['%s %s' % ('De laicis' if fam == 'B' else 'De legibus', r['locus']), '?ed=%s#%s' % (ed, r['locus'])]], 'status': 'match' if r['confidence'] >= 0.5 else 'possible', 'step': r['review']['step']})
        out = [{k: r[k] for k in ('id', 'unit', 'at', 'family', 'work', 'locus', 'page', 'inNote', 'label', 'confidence', 'status', 'step',
                                 'passage', 'source', 'links', 'toUnit', 'rendering', 'renderingNote', 'review') if k in ('page', 'links') or r.get(k) not in (None, '')} for r in rr]
        table = {'pass': 'editions/%s/passes/%s.json' % (ED, ed),
                 'steps': {'P': "Filmer's English read against the Latin: for each unit that names the author, the four units of the work nearest by vocabulary (Filmer's English against the English layer of the Latin edition; tools/transcription/fil_cite.py); read by Claude Sonnet, who quotes both passages and labels the rendering (faithful, free, alters)",
                           'P2': "Checked by Claude Opus: the pairs with a rendering marked alters or a relation marked partly, a sample of three pairs marked diverges, and the candidates added at the check"},
                 'description': "Filmer's English renderings and reports of %s in Patriarcha (1680). Filmer names the author but not the place; the place is found by the reader. rendering: how Filmer's English renders the Latin. status match: confidence >= 0.5; possible: 0.3-0.5." % ('Bellarmine, De laicis' if fam == 'B' else 'Suárez, De legibus'),
                 'sourceLabel': slab}
        json.dump({'table': table, 'rows': out}, open(os.path.join(ROOT, 'editions', ED, 'passes', ed + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(flags, open(os.path.join(D, 'flags.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(dict(st), 'flags', len(flags))
