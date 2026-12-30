# tho_mentions.py prep | write <date> [--write]: Thomasius's mentions of Grotius and Pufendorf by name in the Institutiones jurisprudentiae
# divinae (1688) that no reuse row covers (OPEN_PROBLEMS item 28.7). tho_cite.py handles the citations of De jure naturae by book and
# chapter (step C of the DJN pass); this script takes the mentions by name (work/tho/reuse/gold.json, field covered false).
#  - prep: one item per § with such mentions: the § (whole up to 1,800 characters, else 900 before and 500 after each mention), the
#    mentions numbered, the rows the tables already have in the §, and candidate passages: Grotius, De jure belli ac pacis (1646) for a
#    mention of Grotius; Pufendorf, De jure naturae et gentium (1688), De officio (1673) and the Elementa (1672) for a mention of
#    Pufendorf. Candidates: windows of 700 characters of the source units, ranked by the rare word stems (first six letters, folded)
#    they share with the text around the mentions (inverse document frequency over the windows of the source texts); the best four
#    windows of distinct units. Batches of 14 items or fewer for Claude Sonnet (THO_MENTIONS_PROMPT.md): work/tho_mentions/in/mNN.txt;
#    the reader writes work/tho_mentions/out/mNN.json.
#  - write: each row the reader gives becomes a row of step M in editions/thomasius-institutiones-1688/passes/additions.json (its field
#    table names the reuse table; tools/nle.py write_tables adds it after the table's rows). Passages are placed by merge_find.find.
#    Ids 9800 + n (the passes use 1000-7xxx, the DJN pass 9000-9599).
import sys, os, re, json, math, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK

ED = 'thomasius-institutiones-1688'
OUT = os.path.join(WORK, 'tho_mentions')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'THO_MENTIONS_PROMPT.md')
SRC = {'JBP': [('grotius-de-jure-belli-1646', 'Grotius, De jure belli ac pacis (1646)')],
       'PUF': [('pufendorf-de-jure-naturae-1688', 'Pufendorf, De jure naturae et gentium (1688)'),
               ('pufendorf-de-officio-1673', 'Pufendorf, De officio hominis et civis (1673)'),
               ('pufendorf-elementorum-1672', 'Pufendorf, Elementorum jurisprudentiae universalis libri duo (1672)')]}
WIN, STEP = 700, 350


def fold(w):
    w = ''.join(c for c in unicodedata.normalize('NFD', w.replace('ſ', 's')) if not unicodedata.combining(c)).lower()
    return w.replace('æ', 'ae').replace('œ', 'oe').replace('v', 'u').replace('j', 'i')


def stems(t): return {fold(w)[:6] for w in re.findall(r'[^\W\d_]{4,}', t)}


def windows(text):
    if len(text) <= WIN: return [(0, len(text))]
    out = []
    for a in range(0, len(text) - STEP, STEP):
        s = text.rfind(' ', 0, a) + 1 if a else 0; e = text.find(' ', min(len(text), a + WIN)); e = len(text) if e < 0 else e
        out.append((s, e))
    return out


def load_sources():
    W = []   # (src, text id, title, unit, start, end, stems)
    for src, texts in SRC.items():
        for tid, title in texts:
            for u in json.load(open(os.path.join(ROOT, 'editions', tid, 'text.json'), encoding='utf-8'))['units']:
                t = u.get('text', '')
                for a, b in windows(t): W.append((src, tid, title, u['id'], a, b, stems(t[a:b]), t[a:b]))
    df = collections.Counter(s for w in W for s in w[6])
    return W, {s: math.log(len(W) / n) for s, n in df.items()}


def prep(per=14):
    T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
    G = [m for m in json.load(open(os.path.join(WORK, 'tho', 'reuse', 'gold.json'), encoding='utf-8')) if m['src'] in SRC and not m['covered']]
    rows = collections.defaultdict(list)
    for tid in [t for v in SRC.values() for t, _ in v]:
        p = os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json')
        for r in json.load(open(p, encoding='utf-8'))['rows'] if os.path.exists(p) else []:
            rows[r['unit']].append('%s %s: "%s"' % (tid.split('-')[0].capitalize(), r.get('locus', ''), r['passage'][:120]))
    W, idf = load_sources()
    by = collections.OrderedDict()
    for m in G: by.setdefault(m['unit'], []).append(m)
    items = []
    for uid, ms in by.items():
        t = T[uid]['text']; pos = []
        for m in ms:
            a = t.find(m['raw'][:40]); a = t.find(m['raw'][:15]) if a < 0 else a
            pos.append(max(0, a))
        if len(t) <= 1800: shown = t
        else:
            cuts = sorted((max(0, a - 900), min(len(t), a + 500)) for a in pos); mer = []
            for a, b in cuts:
                if mer and a <= mer[-1][1]: mer[-1] = (mer[-1][0], max(mer[-1][1], b))
                else: mer.append((a, b))
            shown = ' […] '.join(t[a:b] for a, b in mer)
        q = set()
        for a in pos: q |= stems(t[max(0, a - 350):a + 350])
        cands = []
        for src in sorted({m['src'] for m in ms}):
            sc = sorted(((sum(idf[s] for s in q & w[6] if idf[s] > 2.0), k) for k, w in enumerate(W) if w[0] == src), reverse=True)
            seen = set()
            for score, k in sc:
                w = W[k]
                if (w[1], w[3]) in seen: continue
                seen.add((w[1], w[3])); cands.append({'src': src, 'text': w[1], 'title': w[2], 'unit': w[3], 'at': [w[4], w[5]], 'excerpt': w[7], 'score': round(score, 1)})
                if len(seen) == 4: break
        items.append({'id': 'm%03d' % (len(items) + 1), 'unit': uid, 'mentions': [{'n': k + 1, 'src': m['src'], 'raw': m['raw']} for k, m in enumerate(ms)],
                      'text': shown, 'rows': rows.get(uid, []), 'cands': cands})
    os.makedirs(os.path.join(OUT, 'in'), exist_ok=True); os.makedirs(os.path.join(OUT, 'out'), exist_ok=True)
    jobs = []
    for bi in range(0, len(items), per):
        b = items[bi:bi + per]; name = 'm%02d' % (bi // per)
        with open(os.path.join(OUT, 'in', name + '.txt'), 'w', encoding='utf-8') as f:
            f.write('BATCH %s: %d items\n\n' % (name, len(b)))
            for it in b:
                f.write('ITEM %s (Institutiones %s)\n' % (it['id'], it['unit']))
                for m in it['mentions']: f.write('mention %d (%s): "%s…"\n' % (m['n'], 'Grotius' if m['src'] == 'JBP' else 'Pufendorf', m['raw']))
                f.write('text: %s\n' % it['text'])
                f.write('rows already in the tables for this §: %s\n' % ('; '.join(it['rows']) or 'none'))
                for k, c in enumerate(it['cands']):
                    f.write('candidate %s%d: %s, %s: %s\n' % (it['id'], k + 1, c['title'], c['unit'], c['excerpt']))
                f.write('\n')
        jobs.append({'task': 'THO mentions %s: %d §§ that name Grotius or Pufendorf, against candidate passages' % (name, len(b)), 'model': 'Claude Sonnet',
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (PROMPT, os.path.join(OUT, 'in', name + '.txt'), os.path.join(OUT, 'out', name + '.json'))})
    json.dump(items, open(os.path.join(OUT, 'items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(jobs, open(os.path.join(OUT, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
    print('mentions', len(G), collections.Counter(m['src'] for m in G), 'items (§§)', len(items), 'batches', len(jobs))


def readings():
    import glob
    R = {}
    for f in sorted(glob.glob(os.path.join(OUT, 'out', 'm*.json'))):
        for it in json.load(open(f, encoding='utf-8'))['items']: R[it['id']] = it
    return R


def cut(text, around, n=4000):
    """text cut to n characters around the window with most of the stems of `around`."""
    if len(text) <= n: return text
    q = stems(around)
    a = max(range(0, len(text) - n + 1, 500), key=lambda a: len(q & stems(text[a:a + n])))
    return ('[cut ...] ' if a else '') + text[a:a + n] + (' [... cut]' if a + n < len(text) else '')


def prep2(per=10):
    """Round 2 (Claude Opus): every row of round 1 checked. A row with a candidate: against the candidate's whole unit. A row whose
    reader named the place from memory (no candidate): against the cited unit of the edition (for a mention of Pufendorf, the unit
    of that id in each of the three works that has one; a chapter cited whole: its first §). Writes work/tho_mentions/in2/nNN.txt."""
    items = {it['id']: it for it in json.load(open(os.path.join(OUT, 'items.json'), encoding='utf-8'))}
    R = readings()
    TX = {tid: {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', tid, 'text.json'), encoding='utf-8'))['units']}
          for v in SRC.values() for tid, _ in v}
    TITLE = {tid: t for v in SRC.values() for tid, t in v}
    out = []; st = collections.Counter()
    for iid, r in R.items():
        it = items[iid]
        for row in r.get('rows', []):
            m = next((x for x in it['mentions'] if x['n'] == row.get('mention')), it['mentions'][0])
            cands = []
            c = next((c for k, c in enumerate(it['cands']) if '%s%d' % (iid, k + 1) == row.get('candidate')), None)
            if c: cands.append((c['text'], c['unit'])); st['with candidate'] += 1
            else:
                loc = row.get('locus', '').strip(); st['from memory'] += 1
                for tid, _ in SRC[m['src']]:
                    U = TX[tid]
                    if loc in U: cands.append((tid, loc))
                    elif re.fullmatch(r'[IVX]+\.\d+', loc):   # a chapter: its first §
                        first = next((k for k in U if k.startswith(loc + '.')), None)
                        if first: cands.append((tid, first))
            if not cands: st['place not in the editions'] += 1
            out.append({'id': 'n%03d' % (len(out) + 1), 'item': iid, 'unit': it['unit'], 'mention': m, 'row': row, 'text': it['text'],
                        'cands': [{'text': tid, 'title': TITLE[tid], 'unit': uid, 'excerpt': cut(TX[tid][uid].get('text', ''), row.get('passage', '') + ' ' + it['text'])} for tid, uid in cands]})
    os.makedirs(os.path.join(OUT, 'in2'), exist_ok=True); os.makedirs(os.path.join(OUT, 'out2'), exist_ok=True)
    jobs = []
    for bi in range(0, len(out), per):
        b = out[bi:bi + per]; name = 'n%02d' % (bi // per)
        with open(os.path.join(OUT, 'in2', name + '.txt'), 'w', encoding='utf-8') as f:
            f.write('BATCH %s: %d rows to check\n\n' % (name, len(b)))
            for x in b:
                row = x['row']
                f.write('ITEM %s (Institutiones %s; mention of %s: "%s…")\ntext: %s\n' % (x['id'], x['unit'], 'Grotius' if x['mention']['src'] == 'JBP' else 'Pufendorf', x['mention']['raw'], x['text']))
                f.write('first reader (check it, do not trust it): locus %s; label %s; confidence %s; passage "%s"; source "%s"; reason: %s\n' % (
                    row.get('locus', ''), row.get('label', ''), row.get('confidence', ''), row.get('passage', ''), row.get('source', ''), row.get('reason', '')))
                for k, c in enumerate(x['cands']): f.write('source %s%s: %s, %s: %s\n' % (x['id'], 'abc'[k], c['title'], c['unit'], c['excerpt']))
                if not x['cands']: f.write('source: (the place named is not in the collection\'s edition)\n')
                f.write('\n')
        jobs.append({'task': 'THO mentions check %s: %d citation rows against the source passages' % (name, len(b)), 'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (os.path.join(ROOT, 'tools', 'transcription', 'THO_MENTIONS_CHECK_PROMPT.md'),
                                                                               os.path.join(OUT, 'in2', name + '.txt'), os.path.join(OUT, 'out2', name + '.json'))})
    json.dump(out, open(os.path.join(OUT, 'items2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(jobs, open(os.path.join(OUT, 'jobs2.json'), 'w'), ensure_ascii=False, indent=1)
    print('rows', len(out), dict(st), 'none (no row)', sum(len(r.get('none', [])) for r in R.values()), 'batches', len(jobs))


STEP_M = ("Thomasius's mentions of Grotius or Pufendorf by name that no other row covers (work/tho/reuse/gold.json): for each, candidate "
          "passages ranked by the rare word stems they share with the text around the mention, read by Claude Sonnet, who proposed a row "
          "or none (tools/transcription/tho_mentions.py, THO_MENTIONS_PROMPT.md); every row then read by Claude Opus against the text of "
          "the place, the candidate's whole section or the section the first reader named (THO_MENTIONS_CHECK_PROMPT.md); its verdict "
          "decides, and it gives the passages")


def write(date, do_write=False):
    """The rows the Claude Opus check keeps (work/tho_mentions/out2/) become rows of step M in passes/additions.json (ids 9800 + n,
    in the order of the Institutiones). Both passages are placed in the texts (merge_find.find); a row whose passage is not found is
    left out. status: match from confidence 0.5, as in the passes."""
    import glob
    from merge_find import find
    items = {x['id']: x for x in json.load(open(os.path.join(OUT, 'items2.json'), encoding='utf-8'))}
    V = {}
    for f in sorted(glob.glob(os.path.join(OUT, 'out2', 'n*.json'))):
        for v in json.load(open(f, encoding='utf-8'))['items']: V[v['id']] = v
    assert set(V) == set(items), (len(V), len(items))
    T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']
    U = {u['id']: u for u in T}; order = {u['id']: i for i, u in enumerate(T)}
    TX = {}
    def src(tid):
        if tid not in TX: TX[tid] = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', tid, 'text.json'), encoding='utf-8'))['units']}
        return TX[tid]
    WORK_ = {}
    for tid in [t for v in SRC.values() for t, _ in v]:
        P = json.load(open(os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json'), encoding='utf-8'))
        WORK_[tid] = P['rows'][0]['work']
    rows = []; st = collections.Counter()
    for nid, v in sorted(V.items()):
        x = items[nid]
        if v.get('verdict') != 'keep': st['dropped by the check'] += 1; continue
        k = 'abc'.index(v['source_id'][len(nid):]) if v.get('source_id', '').startswith(nid) else -1
        if not 0 <= k < len(x['cands']): st['source not given'] += 1; continue
        c = x['cands'][k]; tid = c['text']; su = src(tid)[c['unit']]
        t = U[x['unit']]['text']; a = find(t, v['passage']); b = find(su.get('text', ''), v['source'])
        if not a: st['passage not found'] += 1; print('  passage not found', nid, x['unit'], v['passage'][:80]); continue
        if not b: st['source not found'] += 1; print('  source not found', nid, c['unit'], v['source'][:80]); continue
        conf = round(float(v['confidence']), 2)
        locus = to = c['unit']
        if su.get('kind') == 'heading':   # a chapter cited whole: the row points to its first § (the viewer shows no heading unit)
            locus = c['unit'].rsplit('.', 1)[0]
            to = next(k for k, x in src(tid).items() if x.get('kind') != 'heading' and k.startswith(locus + '.'))
        rows.append({'table': tid, 'id': 0, 'unit': x['unit'], 'at': [['t', a[0], a[1]]], 'family': 'G' if tid.startswith('grotius') else 'P',
                     'work': WORK_[tid], 'locus': locus, 'page': '', 'inNote': False, 'label': v['label'], 'confidence': conf,
                     'status': 'match' if conf >= 0.5 else 'possible', 'step': 'M', 'passage': t[a[0]:a[1]], 'source': su['text'][b[0]:b[1]],
                     'toUnit': to, 'reason': v['reason'].strip(), 'links': [],
                     'review': {'step': 'M', 'verdict': 'keep', 'confidence': conf, 'reason': v['reason'].strip(), 'date': date},
                     'firstReading': {k2: x['row'].get(k2) for k2 in ('locus', 'label', 'confidence') if k2 in x['row']}})
        st['kept'] += 1
    rows.sort(key=lambda r: (order[r['unit']], r['at'][0][1]))
    for n, r in enumerate(rows): r['id'] = 9800 + n
    # two rows on the same words of the same table: the first is kept
    seen = set(); out = []
    for r in rows:
        key = (r['table'], r['unit'], r['at'][0][1], r['at'][0][2], r['toUnit'])
        if key in seen: st['repeated'] += 1; continue
        seen.add(key); out.append(r)
    print(dict(st), 'rows', len(out), dict(collections.Counter(r['table'] for r in out)), dict(collections.Counter(r['label'] for r in out)))
    if do_write:
        path = os.path.join(ROOT, 'editions', ED, 'passes', 'additions.json')
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({'format': 'nle-pass/1', 'edition': ED, 'date': date, 'steps': {'M': STEP_M}, 'rows': out}, f, ensure_ascii=False, indent=1); f.write('\n')
        print('written', path)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'prep': prep()
    elif mode == 'prep2': prep2()
    elif mode == 'write': write(sys.argv[2], '--write' in sys.argv)
    else: sys.exit('usage: tho_mentions.py prep | prep2 | write <date> [--write]')
