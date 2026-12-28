# cum_cite.py batch <dir> | merge <dir>: citation rows (step C) for Cumberland's mentions of Grotius, Cicero and Seneca that no reuse
# row covers (work/cum_reuse/gold.json, "covered": false; 14 of the 20 on 2026-12-24). As the citation rows of other editions:
# the mention, the passage of the source it refers to, label "citation".
#   batch: <dir>/items.json, one item a mention: the Cumberland passage around it (editions/cumberland-de-legibus-1672/text.json)
#     and candidate passages of the source.
#     - Grotius (the collection's edition grotius-de-jure-belli-1646): the section named ("lib. 2. cap. 2. sect. 2."); else the
#       sections of the chapter named ("lib. 2. c. 1."); else the whole work. Ranked by shared word stems (tf-idf, cosine).
#       Prol.1 also gets Prolegomena § 41, Grotius's proof from the testimonies of authors.
#     - Cicero and Seneca: the sections of work/latlib/segments.json (tools/transcription/latin_sources.py) of the work named, or
#       of all the author's prose works, ranked the same way.
#     At most 6 candidates, ranked against the sentences next to the mention, each cut at 1500 characters. The reuse rows the § already has go with the item. Prompt: tools/transcription/CITE_PROMPT_CUM.md (Claude Sonnet).
#   merge: <dir>/out.json (the reader's rows) -> work/cum_reuse/rows_C.json, which tools/transcription/cum_merge.py writes into
#     the passes with the other steps. A row whose Cumberland phrase is not in the unit, or whose candidate is not in the item, is
#     dropped and printed.
import collections, json, math, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'cumberland-de-legibus-1672'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
G = [u for u in json.load(open(os.path.join(ROOT, 'editions', 'grotius-de-jure-belli-1646', 'text.json')))['units'] if u['kind'] != 'heading']
SEG = json.load(open(os.path.join(WORK, 'latlib', 'segments.json')))
GOLD = json.load(open(os.path.join(WORK, 'cum_reuse', 'gold.json')))
AUTHOR = {'CIC': 'Cicero', 'SEN': 'Seneca', 'JBP': 'Grotius, De iure belli ac pacis (1646)'}
VERSE = {'Agamemnon', 'Hercules Oetaeus', 'Hercules furens', 'Medea', 'Octavia', 'Oedipus', 'Phaedra', 'Phoenissae', 'Thyestes', 'Troades', 'Apocolocyntosis'}
def fold(s):
    s = unicodedata.normalize('NFD', s.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('j', 'i').replace('v', 'u'))
    return ''.join(c for c in s if not unicodedata.combining(c))
STOP = set('et in est non ad cum quod qui quae ut sed si de ex a ab per esse aut nec quam etiam enim autem uel ac atque hoc id eius sunt quoque tamen ita iam nam se sua suum suis eo ea eam eos quibus quo qua quia neque nisi dum tam ne'.split())
def stems(s): return [w[:6] for w in re.findall(r'[a-z]{3,}', fold(s)) if w not in STOP]
def rank(query, cands):
    """cands: [(key, text)] -> keys by cosine of tf-idf stems"""
    docs = [collections.Counter(stems(t)) for _, t in cands]; N = len(docs)
    df = collections.Counter(w for d in docs for w in d)
    idf = {w: math.log((N + 1) / (df[w] + 0.5)) for w in df}
    q = collections.Counter(stems(query))
    def vec(c): return {w: (1 + math.log(n)) * idf.get(w, 0) for w, n in c.items()}
    qv = vec(q); qn = math.sqrt(sum(x * x for x in qv.values())) or 1
    out = []
    for (k, _), d in zip(cands, docs):
        dv = vec(d); dn = math.sqrt(sum(x * x for x in dv.values())) or 1
        out.append((sum(qv[w] * dv.get(w, 0) for w in qv) / qn / dn, k))
    return [k for _, k in sorted(out, reverse=True)]
def gtext(u): return u['text'] + ''.join(' [note] ' + n['text'] for n in u.get('notes', []))
def window(uid, raw, n=700):
    t = U[uid]['text']; key = raw[:40]; i = t.find(key)
    if i < 0: i = t.replace('  ', ' ').find(key)
    assert i >= 0, (uid, raw)
    a = max(0, t.rfind('. ', 0, max(0, i - n // 2)) + 2 if i > n // 2 else 0); b = t.find('. ', i + len(raw) + n // 2)
    return t[a:(b + 1 if b > 0 else len(t))]
ROM = {'1': 'I', '2': 'II', '3': 'III'}
ROWS = [r for f in ('cicero-latin', 'seneca-latin', 'grotius-de-jure-belli-1646')
        for r in json.load(open(os.path.join(ROOT, 'editions', ED, 'passes', f + '.json')))['rows']]
mode, d = sys.argv[1], sys.argv[2]
if mode == 'batch':
    items = []
    for n, m in enumerate([x for x in GOLD if not x['covered']], 1):
        uid = m['unit']; ctx = window(uid, m['raw'])
        it = {'id': 'c%02d' % n, 'unit': uid, 'source': AUTHOR[m['src']] + (', ' + m['work'] if m['work'] and m['src'] != 'JBP' else ''),
              'mention': m['raw'], 'passage': ctx, 'candidates': []}
        ex = [{'work': r['work'], 'locus': r['locus'], 'words': r['passage'][:200]} for r in ROWS if r['unit'] == uid]
        if ex: it['rows_in_this_section'] = ex
        if m['src'] == 'JBP':
            loc = re.search(r'[Ll]ib\.\s*(\d)\.\s*c(?:ap)?\.\s*(\d+)\.(?:\s*sect\.\s*(\d+))?', ctx[ctx.find(m['raw'][:20]):][:200])
            pool = G
            first = []
            if loc:
                ch = '%s.%s.' % (ROM[loc.group(1)], loc.group(2)); pool = [u for u in G if u['id'].startswith(ch)]
                if loc.group(3): first = [ch + loc.group(3)]
            if uid == 'Prol.1': first = ['Prol.41']
            keys = first + [k for k in rank(window(uid, m['raw'], 260), [(u['id'], gtext(u)) for u in pool]) if k not in first]
            GU = {u['id']: u for u in G}
            for k in keys[:6]:
                it['candidates'].append({'cid': k, 'locus': k, 'text': gtext(GU[k])[:1500]})
        else:
            pool = [(i, s) for i, s in enumerate(SEG) if s['src'] == m['src'] and s['work'] not in VERSE and (not m['work'] or s['work'].startswith(m['work']))]
            keys = rank(window(uid, m['raw'], 260), [(i, s['text']) for i, s in pool])
            for i in keys[:6]:
                s = SEG[i]; it['candidates'].append({'cid': 's%d' % i, 'locus': '%s %s' % (s['work'], s['locus']), 'text': s['text'][:1500]})
        items.append(it)
    os.makedirs(d, exist_ok=True)
    json.dump({'items': items}, open(os.path.join(d, 'items.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(items), 'items', len(json.dumps(items, ensure_ascii=False)), 'characters')
    for it in items: print(it['id'], it['unit'], it['source'], [c['locus'] for c in it['candidates']])
else:
    # loci the reader gave from memory, with no candidate (2026-12-28): each found word for word in the source text by the main loop
    CHECKED = {'c06': ('s7557', 'cumulata bonorum complexio', 0.7),          # Tusculanae disputationes 5.29
               'c08': ('s8835', 'natura, id est iure gentium', 0.9),          # De officiis 3.23
               'c10': ('s7700', 'sua sapientia et virtute gaudet', 0.9)}      # De natura deorum 1.51
    items = {it['id']: it for it in json.load(open(os.path.join(d, 'items.json')))['items']}
    out = json.load(open(os.path.join(d, 'out.json')))['items']; rows = []
    for o in out:
        it = items[o['id']]
        if o.get('verdict') != 'row': print('no row', o['id'], it['unit'], o.get('reason', '')[:100]); continue
        if o['id'] in CHECKED:
            cid, words, conf = CHECKED[o['id']]; seg = SEG[int(cid[1:])]
            assert words in seg['text'], (o['id'], words)
            o = dict(o, cid=cid, source_words=words, confidence=conf, reason=o['reason'] + ' The place was checked in the source text.')
            it = dict(it, candidates=it['candidates'] + [{'cid': cid, 'locus': '%s %s' % (seg['work'], seg['locus']), 'text': seg['text']}])
        t = U[it['unit']]['text']; i = t.find(o['phrase'])
        c = next((c for c in it['candidates'] if c['cid'] == o.get('cid')), None)
        if i < 0 or t.find(o['phrase'], i + 1) >= 0 or (o.get('cid') and not c): print('dropped', o['id'], 'phrase not once in the unit' if i < 0 or t.find(o['phrase'], i + 1) >= 0 else 'candidate unknown'); continue
        if o.get('source_words') and c: assert o['source_words'] in c['text'], (o['id'], 'source words not in the candidate')
        src = it['source'].split(',')[0]
        row = {'unit': it['unit'], 'at': [['t', i, i + len(o['phrase'])]], 'family': {'Cicero': 'C', 'Seneca': 'S'}.get(src, 'G'),
               'work': o.get('work', ''), 'locus': o['locus'], 'label': 'citation', 'confidence': o['confidence'], 'step': 'C',
               'passage': o['phrase'], 'source': o.get('source_words') or (c['text'][:300] if c else ''), 'reason': o['reason'], 'links': []}
        if c and c['cid'].startswith('s') and SEG[int(c['cid'][1:])].get('url'):
            u = SEG[int(c['cid'][1:])]['url']; row['links'] = [['Perseus' if 'perseus' in u else 'The Latin Library', u]]
        if row['family'] == 'G' and c: row['toUnit'] = c['cid']
        rows.append(row)
    json.dump(rows, open(os.path.join(WORK, 'cum_reuse', 'rows_C.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(rows), 'rows -> work/cum_reuse/rows_C.json')
