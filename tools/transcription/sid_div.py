# sid_div.py verify | write <date> [--write]: the divergence layer of Sidney's Discourses (London 1698): where Sidney answers a passage
# of Filmer's Patriarcha (1680), Grotius (De iure belli ac pacis, 1646 text), Bellarmine (De laicis, III.6) or Suárez (De legibus,
# III.2) or Filmer's other tracts (London 1679, texts/filmer-tracts-1679) and the two answer the question differently. On the model of tools/transcription/culverwell_div.py: no separate screen. The
# pairs are
#   - each Sidney section and each Filmer unit that share wording (the candidates of tools/transcription/sid_reuse.py; Sidney answers
#     Filmer section by section, quoting him); the Sidney units of the section that share the wording are given, with the unit
#     before the first of them (the opening of the answer);
#   - each Sidney unit and each Grotius section that share wording (the same candidates), and the places Sidney cites (NAMED);
#   - each Sidney unit that names Bellarmine, with De laicis III.6 (the chapter Filmer quotes, Patriarcha I.2); each that names
#     Suárez, with De legibus III.2 (the chapter Filmer quotes, Patriarcha I.3).
#   verify: batches of 8 pairs or fewer, for DIV_VERIFY_PROMPT_SID.md (Claude Opus), each with the Sidney units and the whole source
#     unit (cut at 15000 characters): work/sidney/div/in/vNN.txt, the reader writes work/sidney/div/out/vNN.json.
#   write <date> [--write]: the kept verdicts (confidence >= 0.5) -> editions/sidney-discourses-1698/passes/divergences-<text id>.json.
#     The readers' passages are normalized to NFC before they are found (the Latin has ã, ẽ, æ as precomposed letters).
#     A Filmer pair whose reuse candidates were all judged phrase or noise (work/sidney/reuse/out/) is dropped.
import sys, os, re, json, html, glob, collections, textwrap, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find
ED = 'sidney-discourses-1698'; MODE = sys.argv[1]
DIR = os.path.join(WORK, 'sidney', 'div')
ST = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
U = {u['id']: u for u in ST['units']}; ORDER = [u['id'] for u in ST['units']]
TID = {'PAT': 'filmer-patriarcha-1680', 'FT': 'filmer-tracts-1679', 'JBP': 'grotius-de-jure-belli-1646', 'LAI': 'bellarmine-de-laicis-1620', 'LEG': 'suarez-de-legibus-1612'}
NAME = {'PAT': 'Filmer, Patriarcha (London 1680)', 'FT': 'Filmer, political tracts (London 1679)', 'JBP': 'Grotius, De iure belli ac pacis (Amsterdam 1646)',
        'LAI': 'Bellarmine, De laicis (Disputationes, ed. 1620)', 'LEG': 'Suárez, De legibus (Coimbra 1612)'}
TITLE = {'PAT': 'Patriarcha', 'FT': 'Filmer, tracts', 'JBP': 'De iure belli ac pacis', 'LAI': 'De laicis', 'LEG': 'De legibus'}
FAM = {'PAT': 'F', 'FT': 'T', 'JBP': 'G', 'LAI': 'B', 'LEG': 'U'}
# Grotius places Sidney names (his notes give the book, often wrongly): (Sidney unit, JBP unit), found by the words he gives
NAMED = [('II.7.5', 'JBP:I.3.11'), ('III.31.5', 'JBP:I.3.11'),     # summum imperium summo modo, modo non summo (the modus habendi)
         ('II.24.16', 'JBP:I.4.13'), ('III.1.15', 'JBP:I.4.13'), ('II.30.16', 'JBP:I.4.13'),   # quia eatenus imperium non habet
         ('III.9.4', 'JBP:Prol.27'),     # Sunt & belli, sicut & pacis jura
         ('III.10.4', 'JBP:I.4.7'),      # hominum salubre institutum Deus probavit
         ('III.23.1', 'JBP:I.4.10'),     # quae nulla sunt, nullum habent juris effectum
         ('III.29.5', 'JBP:II.18.2'), ('III.42.5', 'JBP:II.18.2')]   # reges regno exuti jus legandi perdiderunt

def tract(pid):
    """The tract of a page of the 1679 volume (texts/filmer-tracts-1679/README.md)."""
    seq, n = pid.split('.', 1); k = int(re.sub(r'\D', '', n) or 0); u = n.startswith('u')
    if seq == 'F': return 'The Free-holders Grand Inquest'
    if seq == 'O': return 'Observations upon Aristotles Politiques' if u or k <= 64 else 'Directions for Obedience to Government'
    if seq == 'H':
        if u: return 'Observations concerning the Original of Government, preface'
        return 'Observations concerning the Original of Government: ' + ('on Hobbes' if k <= 16 else 'on Milton' if k <= 32 else 'on Grotius')
    return 'The Anarchy of a Limited or Mixed Monarchy' if u and k <= 6 or not u and k <= 312 else 'An Advertisement to the Jury-men of England'


SEG = {}
for k, tid in TID.items():
    if k == 'FT': continue
    for u in json.load(open(os.path.join(ROOT, 'editions', tid, 'text.json')))['units']:
        if u.get('text'):
            SEG['%s:%s' % (k, u['id'])] = {'src': k, 'unit': u['id'], 'text': u['text'] + ''.join('\n[note %s] %s' % (x.get('mark', ''), x['text']) for x in u.get('notes', []))}
# Filmer's tracts (texts/filmer-tracts-1679): a printed page of 1679 and the next, with the marginal notes
FT79 = json.load(open(os.path.join(ROOT, 'texts', 'filmer-tracts-1679', 'FT79.json')))['pages']
plain = lambda h: html.unescape(re.sub(r'<[^>]+>', '', h))
FTP = {}
for k, p in enumerate(FT79):
    nx = FT79[k + 1] if k + 1 < len(FT79) else None
    loc = '%s, %s' % (tract(p['id']), 'p. %s' % p['page'] if p['page'] else 'unnumbered page')
    FTP[p['id']] = {'locus': loc, 'url': p.get('url', '')}
    SEG['FT:' + p['id']] = {'src': 'FT', 'unit': p['id'], 'text': plain(p['body']) + ''.join('\n[margin] ' + plain(m) for m in p.get('margin', []))
                            + ('\n[next page, %s] %s' % (nx['page'] or nx['id'], plain(nx['body'])) if nx else '')}
# De laicis chapter VI (Bellarmine's book III, chapter 6, "De potestate politica": the chapter Filmer quotes) as one segment. The pairs
# of reader stop 1 (source LAI:III.6) were given the edition's unit III.6, a paragraph of chapter III, by mistake: they are not written,
# and the pairs are made again with LAI:VI (verify_lai).
SEG['LAI:VI'] = {'src': 'LAI', 'unit': 'VI.1', 'text': '\n'.join('[%s] %s' % (k.split(':')[1], SEG[k]['text']) for k in sorted(
    (k for k in SEG if re.match(r'LAI:VI\.\d+$', k)), key=lambda k: int(k.rsplit('.', 1)[1])))}
# De legibus III.2 as one segment
SEG['LEG:III.2'] = {'src': 'LEG', 'unit': 'III.2.1', 'text': '\n'.join('[%s] %s' % (k.split(':')[1], SEG[k]['text']) for k in sorted(
    (k for k in SEG if re.match(r'LEG:III\.2\.\d+$', k)), key=lambda k: int(k.rsplit('.', 1)[1])))}
cap = lambda t, n: t if len(t) <= n else t[:n] + ' [... cut]'
def wrap(out): return '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))


def show(uid):   # the unit's text with a space at each paragraph start, and its notes
    u = U[uid]; t = u['text']; br = sorted(u.get('para', []))
    cuts = [0] + br + [len(t)]
    s = ' '.join(t[a:b] for a, b in zip(cuts, cuts[1:]))
    return s + ''.join('\n[note %s] %s' % (n.get('mark', ''), n['text']) for n in u.get('notes', []))


if MODE == 'verify':
    os.makedirs(DIR + '/in', exist_ok=True); os.makedirs(DIR + '/out', exist_ok=True)
    C = json.load(open(os.path.join(WORK, 'sidney', 'reuse', 'candidates.json')))
    items = []; seen = set()
    sec_units = collections.defaultdict(set)
    for c in C:
        for k in ('PAT', 'FT'):
            if c['tid'] == TID[k]: sec_units[(c['unit'].rsplit('.', 1)[0], '%s:%s' % (k, c['pid']))].add(c['unit'])
    for (sec, ref), us in sec_units.items():
        us = sorted(us, key=ORDER.index); first = ORDER.index(us[0])
        prev = ORDER[first - 1] if first and ORDER[first - 1].rsplit('.', 1)[0] == sec else None
        units = ([prev] if prev else []) + us
        items.append({'units': units, 'source_ref': ref, 'why': 'shared wording (Sidney quotes or answers the passage)'})
    for c in C:
        if c['tid'] == TID['JBP'] and (c['unit'], 'JBP:' + c['pid']) not in seen:
            seen.add((c['unit'], 'JBP:' + c['pid'])); items.append({'units': [c['unit']], 'source_ref': 'JBP:' + c['pid'], 'why': 'shared wording'})
    for uid, ref in NAMED:
        if (uid, ref) not in seen: seen.add((uid, ref)); items.append({'units': [uid], 'source_ref': ref, 'why': 'Sidney cites the place in a note'})
    for uid in ORDER:
        x = show(uid)
        if re.search(r'Bellarmin', x): items.append({'units': [uid], 'source_ref': 'LAI:III.6', 'why': 'Sidney names Bellarmine; Filmer quotes this chapter'})
        if re.search(r'Suarez', x): items.append({'units': [uid], 'source_ref': 'LEG:III.2', 'why': 'Sidney names Suárez; Filmer quotes this chapter'})
    order = {u: i for i, u in enumerate(ORDER)}; items.sort(key=lambda it: (order[it['units'][0]], it['source_ref']))
    for k, it in enumerate(items, 1): it['id'] = 'D%03d' % k
    nb = (len(items) + 7) // 8; size = (len(items) + nb - 1) // nb; jobs = []
    for b in range(nb):
        its = items[b * size:(b + 1) * size]; name = 'v%02d' % (b + 1); o = []
        for it in its:
            s = SEG[it['source_ref']]
            o.append('=============== %s: Sidney %s × %s ===============' % (it['id'], ', '.join(it['units']), it['source_ref']))
            o.append('The pair comes from: %s.' % it['why'])
            o.append('SIDNEY, DISCOURSES CONCERNING GOVERNMENT (London 1698):')
            budget = 15000
            for uid in it['units']:
                t = cap(show(uid), budget); budget = max(2000, budget - len(t))
                o.append('[%s] %s\n' % (uid, t))
            o.append('--- SOURCE %s ---\n[%s, %s]\n%s\n' % (it['source_ref'], NAME[s['src']], it['source_ref'].split(':')[1], cap(s['text'], 15000)))
        fin = '%s/in/%s.txt' % (DIR, name); fout = '%s/out/%s.json' % (DIR, name)
        open(fin, 'w').write(wrap(o)); json.dump(its, open('%s/in/%s.json' % (DIR, name), 'w'), ensure_ascii=False)
        jobs.append({'task': 'Sidney 1698: divergences from Filmer, Grotius, Bellarmine, Suárez (%s, %d pairs)' % (name, len(its)), 'model': 'Claude Opus',
                     'batch': name, 'items': len(its), 'in': fin, 'out': fout,
                     'prompt': 'Read %s/tools/transcription/DIV_VERIFY_PROMPT_SID.md and follow it. Input: %s. Output: %s.' % (ROOT, fin, fout)})
    json.dump(jobs, open(os.path.join(DIR, 'jobs_div.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(items), 'pairs', dict(collections.Counter(it['source_ref'].split(':')[0] for it in items)), ';', len(jobs), 'batches')
    sys.exit()

if MODE == 'verify_lai':   # the Bellarmine pairs again, with chapter VI of De laicis: work/sidney/div/in/v17.txt, out/v17.json
    items = []
    for uid in ORDER:
        if re.search(r'Bellarmin', show(uid)): items.append({'units': [uid], 'source_ref': 'LAI:VI', 'why': 'Sidney names Bellarmine; Filmer quotes this chapter'})
    for k, it in enumerate(items, 1): it['id'] = 'L%02d' % k
    name = 'v17'
    o = ['Every item of this batch has the same SOURCE, given once here: LAI:VI, %s, book III (De laicis), chapter 6 ("De potestate '
         'politica"), its paragraphs marked [VI.n]. Cite it as "Bellarmine, De laicis III.6".\n' % NAME['LAI'],
         '--- SOURCE LAI:VI ---\n%s\n' % SEG['LAI:VI']['text']]
    for it in items:
        o.append('=============== %s: Sidney %s × %s ===============' % (it['id'], ', '.join(it['units']), it['source_ref']))
        o.append('The pair comes from: %s.' % it['why'])
        o.append('SIDNEY, DISCOURSES CONCERNING GOVERNMENT (London 1698):')
        o.append('[%s] %s\n' % (it['units'][0], cap(show(it['units'][0]), 15000)))
    fin = '%s/in/%s.txt' % (DIR, name); fout = '%s/out/%s.json' % (DIR, name)
    open(fin, 'w').write(wrap(o)); json.dump(items, open('%s/in/%s.json' % (DIR, name), 'w'), ensure_ascii=False)
    json.dump([{'task': 'Sidney 1698: divergences from Bellarmine, De laicis III.6 (%s, %d pairs)' % (name, len(items)), 'model': 'Claude Opus',
                'batch': name, 'items': len(items), 'in': fin, 'out': fout,
                'prompt': 'Read %s/tools/transcription/DIV_VERIFY_PROMPT_SID.md and follow it. Input: %s. Output: %s.' % (ROOT, fin, fout)}],
              open(os.path.join(DIR, 'jobs_lai.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(items), 'pairs', sum(len(x) for x in o), 'characters'); sys.exit()

DATE = sys.argv[2]
from sid_remap import OLD, remap
# D027 rests on the same Sidney passage as D026 (the fifth commandment, against two pages of the Anarchy): one item
MERGE = {'D027': 'D026'}
ins = {it['id']: it for f in sorted(glob.glob(DIR + '/in/v*.json')) for it in json.load(open(f))}
# Filmer pairs whose reuse candidates were all judged phrase or noise
verd = {v['id']: v['verdict'] for f in glob.glob(os.path.join(WORK, 'sidney', 'reuse', 'out', 'r*.json')) for v in json.load(open(f))['items']}
C = json.load(open(os.path.join(WORK, 'sidney', 'reuse', 'candidates.json')))
good = {(c['unit'], c['pid']) for c in C if c['tid'] in (TID['PAT'], TID['FT']) and verd.get(c['id']) in ('quotation', 'borrowing', 'shared', None)}
items, fails, seen = [], collections.Counter(), set()
for f in sorted(glob.glob(DIR + '/out/v*.json')):
    for v in json.load(open(f))['items']:
        it = ins.get(v.get('id'))
        if not it: fails['unknown pair'] += 1; continue
        if it['source_ref'] == 'LAI:III.6': fails['Bellarmine pairs of the wrong chapter'] += 1; continue
        if v.get('verdict') != 'keep': fails['rejected'] += 1; continue
        if float(v.get('confidence', 0)) < 0.5: fails['below 0.5'] += 1; continue
        k = it['source_ref'].split(':')[0]
        if k in ('PAT', 'FT') and not any((u, it['source_ref'].split(':')[1]) in good for u in it['units']): fails['reuse candidates dropped'] += 1; continue
        uid = v.get('unit') if v.get('unit') in it['units'] else None
        for x in ('sidney_passage', 'source_passage'): v[x] = unicodedata.normalize('NFC', v.get(x) or '')
        a = None
        for u in ([uid] if uid else []) + it['units']:
            a = find(U[u]['text'], v.get('sidney_passage', ''))
            if not a:   # quoted from the text before the keying slips were corrected
                a = find(OLD[u]['text'], v.get('sidney_passage', ''))
                if a: a = list(remap(u, 't', a[0], a[1])) + [a[2]]
            if a: uid = u; break
        s = SEG[it['source_ref']]; b = find(s['text'], v.get('source_passage', ''))
        if not b:   # the reader's I for J (Iudah, Iames): the letters folded, offsets unchanged
            fj = lambda x: x.replace('J', 'I').replace('j', 'i')
            b = find(fj(s['text']), fj(v.get('source_passage', '')))
        if not a: fails['Sidney passage'] += 1; continue
        if not b: fails['source passage'] += 1; continue
        key = (uid, it['source_ref'], a[0])
        if key in seen: fails['repeated'] += 1; continue
        seen.add(key)
        su = s['unit']
        if it['source_ref'] == 'LEG:III.2':   # the § of the chapter that holds the passage
            m = list(re.finditer(r'\[(III\.2\.\d+)\] ', s['text'][:b[0]])); su = m[-1].group(1) if m else 'III.2.1'
        if it['source_ref'] == 'LAI:VI':   # the paragraph of chapter VI that holds the passage
            m = list(re.finditer(r'\[(VI\.\d+)\] ', s['text'][:b[0]])); su = m[-1].group(1) if m else 'VI.1'
        if k == 'FT':   # the passage may stand on the next page
            nxt = s['text'].find('\n[next page, ')
            if nxt >= 0 and b[0] > nxt:
                pid = FT79[[p['id'] for p in FT79].index(su) + 1]['id']; su = pid
        it_id = v['id']
        items.append({'_id': it_id, 'unit': uid, 'text': TID[k], 'locus': FTP[su]['locus'] if k == 'FT' else '%s, %s' % (TITLE[k], su), 'sourceId': '%s.%s' % (k, su),
                      'relation': v['relation'], 'severity': int(v['severity']), 'question': (v.get('question') or '').strip(),
                      'comment': v['comment'].strip(), 'passage': U[uid]['text'][a[0]:a[1]],
                      'sourcePassage': re.sub(r'^\[(III\.2\.\d+|VI\.\d+|margin|next page, [^\]]+)\] ', '', s['text'][b[0]:b[1]]),
                      'confidence': round(float(v['confidence']), 2), 'family': FAM[k],
                      'links': [['archive.org, 1679', FTP[su]['url']]] if k == 'FT' else [['%s %s' % (TITLE[k], su), '?ed=%s#%s' % (TID[k], su)]]})
byid = {d['_id']: d for d in items}
for x, y in MERGE.items():
    if x in byid and y in byid and byid[x]['unit'] == byid[y]['unit'] and byid[x]['passage'] == byid[y]['passage']:
        a, b = byid[y], byid.pop(x)
        a['locus'] = a['locus'] + ' and ' + b['locus'].rsplit(', ', 1)[1]
        a['comment'] = a['comment'] + ' Filmer says the same on %s.' % b['locus'].rsplit(', ', 1)[1]
        a['links'] = a['links'] + b['links']; fails['merged with another item'] += 1
items = [dict((k, v) for k, v in d.items() if k != '_id') for d in byid.values()]
order = {uid: i for i, uid in enumerate(ORDER)}
items.sort(key=lambda d: (order[d['unit']], -d['severity']))
print(len(items), 'items', dict(collections.Counter(d['relation'] for d in items)), 'severity', dict(collections.Counter(d['severity'] for d in items)),
      'by source', dict(collections.Counter(d['text'] for d in items)), 'dropped', dict(fails))
if '--write' in sys.argv:
    SRC = {'PAT': "Filmer, Patriarcha (London 1680), the collection's edition: every Sidney section that shares wording with a unit of it",
           'FT': "Filmer, political tracts (London 1679; texts/filmer-tracts-1679): every Sidney section that shares wording with a page of them",
           'JBP': "Grotius, De iure belli ac pacis (Amsterdam 1646), the collection's Latin edition: every place Sidney quotes or cites",
           'LAI': "Bellarmine, De laicis III.6 (chapter VI of the collection's Latin edition): every unit where Sidney names Bellarmine",
           'LEG': "Suárez, De legibus III.2, the collection's Latin edition: every unit where Sidney names Suárez"}
    for k in TID:
        fn = os.path.join(ROOT, 'editions', ED, 'passes', 'divergences-%s.json' % TID[k])
        its = [d for d in items if d['text'] == TID[k]]
        if not its:
            if os.path.exists(fn): os.remove(fn)
            continue
        os.makedirs(os.path.dirname(fn), exist_ok=True)
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': TID[k], 'date': DATE, 'source': '%s; kept or rejected by Claude Opus' % SRC[k], 'items': its}
        json.dump(P, open(fn, 'w'), ensure_ascii=False, indent=1)
    # the items kept at the threshold go into provenance/open.json (written by sid_qc_resolve.py, which keeps them)
    OPF = os.path.join(ROOT, 'editions', ED, 'provenance', 'open.json')
    O = json.load(open(OPF))
    O['divergences'] = [{'unit': d['unit'], 'text': d['text'], 'locus': d['locus'], 'relation': d['relation'], 'confidence': d['confidence'],
                         'question': d['question'], 'why': 'kept at confidence 0.5, the lowest kept'} for d in items if d['confidence'] <= 0.5]
    SENT = 'Then the divergence items kept at confidence 0.5, the lowest kept (divergences): the reader judged them with the least certainty. Written by tools/transcription/sid_div.py write --write.'
    if SENT not in O['description']: O['description'] += ' ' + SENT
    json.dump(O, open(OPF, 'w'), ensure_ascii=False, indent=1)
    print('written;', len(O['divergences']), 'items at the threshold in open.json')
