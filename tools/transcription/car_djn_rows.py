# car_djn_rows.py: the check and the write of the reuse rows of Carmichael's Supplementa et observationes (1724) against
# Pufendorf, De iure naturae et gentium (Amsterdam 1688; edition pufendorf-de-jure-naturae-1688). Called by
# tools/transcription/car_merge.py with --src DJN; the rows are those of tools/transcription/car_shared.py --src DJN.
#  - Dropped by script: a passage that is only a citation of the Digest or the Code ("l. 5. D. de adqu. rer. dom."), or only a
#    book citation that both texts print ("Grotium, de J. B. & P", "Cumberland. De Legibus Naturæ").
#  - check <check dir>: every other row, for Claude Sonnet (LEAN_CHECK_PROMPT_CAR_DJN.md): <check dir>/kNNN.txt and kNNN.json,
#    36 items a batch or fewer, evenly filled. The rows of fewer than eight matched words also go, apart, to Claude Opus with the
#    same prompt: <check dir>/second/kNNN.txt and kNNN.json. Each item: Carmichael's passage in [[ ]] (400 characters before,
#    300 after), the DJN section cut around the matched passage (1,200 characters each side), the chapter title, and the rows of
#    Carmichael's other tables on the same letters ("ALSO MATCHED").
#  - write <check dir> <date> [--write]: the verdicts decide (keep; weak: possible, 0.3-0.45; drop: left out); on a row both
#    readers read, Claude Opus's verdict decides; a row with no verdict is left out. Rows go to
#    editions/carmichael-supplementa-1724/passes/pufendorf-de-jure-naturae-1688.json, ids 12000 + n; the citation rows of
#    tools/transcription/car_cite.py (step C, ids 12500 + n) are kept if the pass holds them, and car_cite.py write is run after.
#    Each row names the DJN unit (toUnit) and the DJN88 scan of its source passage (page "DJN88.s<scan>"). A kept row whose source
#    passage is a chapter heading (II.4.0) is left out: the viewer does not open a heading as the target of a row, and
#    tools/link_editions.py would point the row at it again; car_cite.py reads Carmichael's citation of the chapter. The counts include
#    the rows whose source passage stands in a 1684 addition (layers/additions-1684.json of the DJN edition): Carmichael (1724)
#    is later than 1684, so the rows are not marked.
import os, re, json, glob, collections, textwrap
from paths import ROOT
ED = 'carmichael-supplementa-1724'; TO = 'pufendorf-de-jure-naturae-1688'; SHORT = 8; PER = 36
DT = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', TO, 'text.json')))['units']}
TITLES = json.load(open(os.path.join(ROOT, 'editions', TO, 'text.json')))['titles']
ADD = collections.defaultdict(list)
for it in json.load(open(os.path.join(ROOT, 'editions', TO, 'layers', 'additions-1684.json')))['items']:
    if it['type'] == 'added in 1684' and it.get('at'): ADD[it['unit']] += [(a, b) for p, a, b in it['at'] if p == 't']
LEGAL = re.compile(r'^(?:\d+\.?|l\.|D\.|§\.|de|pr\.|[a-z]{2,8}\.?)$')
def legal(p):   # a passage that is only a citation of the Digest or the Code (as tools/transcription/hei_merge.py)
    t = p.split(); return bool(re.search(r'\b(?:l|ll)\.\s*\d|\bD\.\s*(?:de|ad|quib|fin|pro)\b', p)) and all(LEGAL.match(x) for x in t)
BOOK = re.compile(r'^\W*(?:Grot\w*|Cumberl\w*)\W*(?:de\s+J\.\s*B\.\s*(?:&|et)\s*P|de\s+Legibus\s+Natur\w*)\W*$', re.I)
def scripted(p): return 'legal citation' if legal(p) else 'book citation' if BOOK.match(p) else None
def src_span(r, SEG):
    t = SEG[r['seg']]['text']; i = t.find(r['source']); return (i, i + len(r['source'])) if i >= 0 else (0, 0)
def scan_of(uid, off):
    u = DT[uid]; sc = u['pages'][0]['scan'] if u.get('pages') else None
    for o, vol, scan, printed in u.get('pb', []):
        if o <= off: sc = scan
    return sc
def on_addition(uid, a, b): return sum(max(0, min(b, y) - max(a, x)) for x, y in ADD.get(uid, [])) / max(1, b - a)
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
def batches(todo, d, per=PER):
    os.makedirs(os.path.join(d, 'out'), exist_ok=True)
    n = -(-len(todo) // per); per = -(-len(todo) // n) if n else per
    return [(os.path.join(d, 'k%03d' % (k // per)), todo[k:k + per]) for k in range(0, len(todo), per)]
def run(D, MODE, rows, SEG, U, part_text, argv, C):
    order = {uid: i for i, uid in enumerate(U)}
    OTHER = {}   # the rows of Carmichael's other tables, by unit and part
    for f in sorted(glob.glob(os.path.join(ROOT, 'editions', ED, 'passes', '*.json'))):
        P = json.load(open(f))
        if 'rows' not in P or P['text'] == TO: continue
        for r in P['rows']:
            for p, a, b in r['at']: OTHER.setdefault((r['unit'], p), []).append((a, b, '%s, %s, row %d (%s)' % (r['work'], r['locus'], r['id'], r['label'])))
    if MODE == 'check':
        CD = argv[3]
        todo = sorted([r for r in rows if not scripted(r['passage'])], key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][1]))
        def item(r):
            t = part_text(r['unit'], r['part']); a, b = r['at'][1], r['at'][2]
            ctx = t[max(0, a - 400):a] + ' [[' + t[a:b] + ']] ' + t[b:b + 300]
            s = SEG[r['seg']]; i, j = src_span(r, SEG); x, y = max(0, i - 1200), j + 1200
            seg = ('[...] ' if x else '') + s['text'][x:y] + (' [...]' if y < len(s['text']) else '')
            ch = '.'.join(s['unit'].split('.')[:2]); title = TITLES.get(ch, '')
            also = ['ALSO MATCHED ON THESE WORDS: ' + w for x2, y2, w in OTHER.get((r['unit'], r['part']), []) if x2 < b and a < y2]
            where = 'text' if r['part'] == 't' else 'observation %d (%s)' % (int(r['part'][1:]), U[r['unit']]['notes'][int(r['part'][1:])]['mark'])
            return ('ITEM %s | Carmichael %s, %s | label %s | matched words %d\nCARMICHAEL (the passage in [[ ]], with its context):\n%s\n'
                    'SOURCE SEGMENT: %s %s (chapter: %s)\n%s\nSOURCE PASSAGE: %s\n%s' % (
                        r['key'], r['unit'], where, r['label'], r['matched'], ctx, s['work'], s['locus'], title, seg, r['source'], ''.join(z + '\n' for z in also)))
        made = []
        for d, sub in (CD, todo), (os.path.join(CD, 'second'), [r for r in todo if r['matched'] < SHORT]):
            for name, part in batches(sub, d):
                open(name + '.txt', 'w').write(wrap([item(r) for r in part])); json.dump([r['key'] for r in part], open(name + '.json', 'w'))
                made.append((os.path.relpath(name, CD), len(part)))
        drop = collections.Counter(scripted(r['passage']) for r in rows if scripted(r['passage']))
        print(len(rows), 'rows;', len(todo), 'to Claude Sonnet;', sum(r['matched'] < SHORT for r in todo), 'of fewer than %d words also to Claude Opus;' % SHORT,
              'dropped by script', dict(drop)); print(made)
        return
    CD, DATE = argv[3], argv[4]
    V1 = {v['key']: v for f in glob.glob(os.path.join(CD, 'out', '*.json')) for v in json.load(open(f)).get('verdicts', [])}
    V2 = {v['key']: v for f in glob.glob(os.path.join(CD, 'second', 'out', '*.json')) for v in json.load(open(f)).get('verdicts', [])}
    out, stat, agree = [], collections.Counter(), collections.Counter()
    for r in sorted(rows, key=lambda r: (order[r['unit']], r['part'] != 't', r['part'], r['at'][1])):
        why = scripted(r['passage'])
        if why: stat['dropped by script: ' + why] += 1; continue
        v1, v2 = V1.get(r['key']), V2.get(r['key'])
        if r['matched'] < SHORT:
            if v1 and v2: agree['same' if v1['verdict'] == v2['verdict'] else '%s (Sonnet) / %s (Opus)' % (v1['verdict'], v2['verdict'])] += 1
            elif not v2: stat['short row without a Claude Opus verdict'] += 1
        v, step = (v2, 'K2') if (r['matched'] < SHORT and v2) else (v1, 'K')
        if not v: stat['no verdict'] += 1; continue
        stat[step + ' ' + v['verdict']] += 1
        if v['verdict'] == 'drop': continue
        lab = (v.get('label') or r['label']).lower(); lab = lab if lab in C['LABELS'] else r['label']
        conf = round(float(v.get('confidence', r['confidence'])), 2)
        if v['verdict'] == 'weak': conf = min(conf, 0.45)
        conf = max(conf, 0.3)
        s = SEG[r['seg']]; i, j = src_span(r, SEG)
        if DT[s['unit']]['kind'] == 'heading': stat['kept, but on a chapter heading: left out'] += 1; continue
        row = {'unit': r['unit'], 'at': [r['at']], 'family': 'P', 'work': s['work'], 'locus': s['locus'], 'page': 'DJN88.s%d' % scan_of(s['unit'], i),
               'inNote': r['part'] != 't', 'label': lab, 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': 'S',
               'passage': r['passage'], 'source': r['source'], 'reason': '%d words shared in a run (coverage %.2f).' % (r['matched'], r['cov']),
               'links': [], 'toUnit': s['unit'],
               'review': {'step': step, 'verdict': v['verdict'], 'confidence': conf, 'reason': v.get('reason', ''), 'date': DATE}}
        if on_addition(s['unit'], i, j) > 0: stat['kept rows whose source passage touches a 1684 addition'] += 1
        if on_addition(s['unit'], i, j) >= 0.5: stat['kept rows whose source passage stands in a 1684 addition (half or more)'] += 1
        out.append(row)
    print('verdicts', dict(stat)); print('short rows read by both readers:', dict(agree))
    print(len(out), dict(collections.Counter(x['status'] for x in out)), dict(collections.Counter(x['label'] for x in out)))
    if '--write' in argv:
        f = os.path.join(ROOT, 'editions', ED, 'passes', TO + '.json')
        old = json.load(open(f)) if os.path.exists(f) else None
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TO, 'date': DATE, 'textLayer': C['LAYER'],
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, TO),
                       'steps': {'S': "Shared wording, Latin against Latin, in Carmichael's own text and observations: rare word 4-grams, then word alignment; a run of four matched words or more; a row gives way to a Cicero or Seneca row on the same words; a row whose words stand in the De officio text Carmichael prints above the observation (its lemma) is left out (tools/transcription/car_shared.py --src DJN)",
                                 'K': 'Every row read again by Claude Sonnet (LEAN_CHECK_PROMPT_CAR_DJN.md): keep, weak (possible) or drop; a shared legal or book citation dropped by script',
                                 'K2': 'The rows of fewer than eight matched words read again, apart, by Claude Opus (the same prompt); its verdict decides'},
                       'description': "Carmichael's quotations and paraphrases of Pufendorf's De iure naturae et gentium (the Latin of 1688) in his preface, Supplementa, "
                                      "observations and Appendix (1724). De officio abridges the work: a passage that matches both has a row in each table. "
                                      'status match: confidence >= 0.5; possible: 0.3-0.5.',
                       'sourceLabel': 'source (Pufendorf, De iure naturae et gentium)'},
             'rows': [dict({'id': C['BASE'] + n}, **r) for n, r in enumerate(out)]}
        if old:   # the citation rows of car_cite.py stay until it is run again
            P['rows'] += [r for r in old['rows'] if r.get('step') == 'C']
            if 'C' in old['table']['steps']: P['table']['steps']['C'] = old['table']['steps']['C']
        json.dump(P, open(f, 'w'), ensure_ascii=False, indent=1)
        print('written', f)
