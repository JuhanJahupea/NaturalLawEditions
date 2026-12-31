# thoess_links.py screen|batches|rows: incoming links to the six Thomasius essays (HAE97 1697, MAG01 1701, MIT05 1705, HNR07 1707,
# REL24 1724, KIR25 1725) from the later texts of the collection (open problem 25.10, J27, 2026-12-31). The rows belong to the
# citing editions. A citing edition among the six essays takes its rows into its own editions/<edition>/passes/additions.json
# (step IL, beside any rows of other steps there), and its converter adds them to its table against the essay. For any other
# citing edition this script keeps them in work/thomasius_links/rows/<citing edition>.json, in the same form, and writes nothing
# into that edition.
#  - Citing texts: every edition of the catalogue printed after the essay (`first`, else `date`). The essays among themselves were
#    searched for shared wording in version 1.0 (tools/transcription/thoess_shared.py, every candidate read by hand); here they are
#    searched for citations only.
#  - screen: two screens.
#    Citations: Thomasius's name (Thomasius, Thomasii, Thomasio, Thomasium, Thomasens) and the titles, respondents and topics that
#    name one essay (de jure principis circa adiaphora, Brenneisen; an haeresis sit crimen, Rube; de crimine magiae, Reiche;
#    Historie des Rechts der Natur; Recht eines christlichen Fürsten in Religions-Sachen; Kirchen-Gehen anzubefehlen) in the
#    text, notes and side notes. A name whose sentence names another work of Thomasius (Institutiones, Fundamenta, notes on the
#    Institutes, a dissertation by its title) is left out by rule (OTHER); so is a mention of Jacob Thomasius.
#    Shared wording: word 4-grams of the essays (text, notes, side notes; long s, u/v, i/j, accents and ligatures folded) found in at
#    most 3 parts of the essays; each part of a citing unit with such a 4-gram is aligned word by word with the essay part
#    (difflib); a run of 5 matched words or more with 3 content words is a candidate.
#    For each candidate the essay units that share the most rare word stems with the citing passage are named, for the reader.
#    Writes work/thomasius_links/cands.json.
#  - batches: text batches for Claude Sonnet (tools/transcription/LINKS_PROMPT_THOESS.md), work/thomasius_links/in/l<k>.txt, and
#    their jobs in work/open_problems/readers/thomasius_j27.json.
#  - rows: the readers' answers (work/thomasius_links/out/l<k>.json) to rows: one file a citing edition, form nle-additions/1,
#    step IL, ids above every id of that edition (its own earlier IL rows not counted): editions/<essay>/passes/additions.json
#    for an essay, else work/thomasius_links/rows/<edition>.json.
import sys, os, re, json, glob, difflib, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
STEP = sys.argv[1]
D = os.path.join(WORK, 'thomasius_links'); os.makedirs(D, exist_ok=True)
ESS = {'thomasius-an-haeresis-1697': ('HAE97', 'Thomasius, An haeresis sit crimen? (1697)', '1697'),
       'thomasius-de-crimine-magiae-1701': ('MAG01', 'Thomasius, De crimine magiae (1701)', '1701'),
       'thomasius-mitteldingen-1705': ('MIT05', 'Thomasius, Recht evangelischer Fürsten in Mittel-Dingen (1705)', '1705'),
       'thomasius-historie-naturrecht-1707': ('HNR07', 'Thomasius, Historie des Rechts der Natur (1707)', '1707'),
       'thomasius-religionssachen-1724': ('REL24', 'Thomasius, Recht eines christlichen Fürsten in Religions-Sachen (1724)', '1724'),
       'thomasius-kirchengehen-1725': ('KIR25', 'Thomasius, Kirchen-Gehen (1725)', '1725')}
CAT = json.load(open(os.path.join(ROOT, 'catalogue.json')))
DATE = {e['id']: (e.get('first') or e['date']) for e in CAT['editions']}
def year(d): return int(re.match(r'\D*(\d{4})', d).group(1))
def text_of(ed): return json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))
def parts(u):
    out = [('t', u['text'])] if u.get('text') else []
    out += [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', [])) if n.get('text')]
    if u.get('margin'): out.append(('m', u['margin']))
    return out
STOP = set('et in est non ad ut cum quod qui quae quam si sed de ex a ab e nec aut atque ac quid esse sit se sunt enim autem etiam per hoc '
           'id ea eius eo eam haec hic illa ille ita tam vel neque nam pro sine sub tamen quoque iam tum ne an quidem nos uos me te mihi tibi '
           'sibi suis suo sua suam is erat fuit esset omnia omnes quibus quo qua quem cuius rem re res ius iure iuris'.replace('v', 'u').split())
STOP |= set('der die das den dem des ein eine einen einem einer eines und oder aber auch nicht nur so als wie wenn daß dass da '
            'ist sind war waren seyn sein seine seiner seinen seinem sich er sie es wir ihr ich mich mir uns man zu zum zur von vom mit '
            'auf auff aus bey bei nach vor vnd an im in ob noch doch schon sehr sey welche welcher welches welchen dieser diese dieses '
            'diesem diesen jener solche solcher solchen kan kann können muß müssen will wollen soll sollen hat haben hatte wird werden '
            'worden durch gegen über unter umb um alle allen aller alles was wer wo hier dann denn weil also'.replace('v', 'u').replace('j', 'i').split())
STOP |= set('the of and to a in that is it be as by for not this which with or are was his he they their but from on at an'.split())
CITE = set('d l ll c lib cap tit leg sect num n ff cod inst nou dig pr ibid p pag vid conf cf seq sqq part art'.split())
def fold(w):
    w = unicodedata.normalize('NFD', w.lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe'))
    w = ''.join(c for c in w if not unicodedata.combining(c)).replace('j', 'i').replace('v', 'u')
    return 'cum' if w == 'quum' else w
def toks(s): return [(fold(m.group(0)), m.start(), m.end()) for m in re.finditer(r'[A-Za-zÀ-ÿſæœÆŒ]+', s)]
def stretches(a, b):
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    bl = [m for m in sm.get_matching_blocks() if m.size >= 2]; out = []; cur = None
    for m in bl:
        if cur and m.a - cur[1] <= 4 and m.b - cur[3] <= 4 and m.a >= cur[1] and m.b >= cur[3]:
            cur = [cur[0], m.a + m.size, cur[2], m.b + m.size, cur[4] + [m]]
        else:
            if cur: out.append(cur)
            cur = [m.a, m.a + m.size, m.b, m.b + m.size, [m]]
    if cur: out.append(cur)
    return out
NAME = re.compile(r'\b(?:Christ(?:ian)?\.?\s+|Chr\.\s+)?Thomas(?:ius|ii|io|ium|ens|en)\b|\bTHOMASI(?:US|I|O|UM)\b')
JACOB = re.compile(r'Iac(?:ob)?\.?\s+Thomas|Jac(?:ob)?\.?\s+Thomas')
OTHER = re.compile(r'Iurisprud\.?\s*diu|Inst(?:it)?\w*\.?\s*(?:Iur|Jur)\w*\.?\s*div|Fund(?:am)?\w*\.?\s*(?:iur|jur)|Not\.?\s+ad\s+Inst|'
                   r'de\s+fundam\.\s+definiendi|de\s+iure\s+adgrat|sponsionibus|dominio\s+maris|pretio\s+adfectionis|Sitten-Lehre', re.I)
TITLE = {   # essay -> the words that name it
    'thomasius-mitteldingen-1705': r'[IJ]ure\s+Princ\w*\.?\s+circa\s+adiap|Recht\s+Evangelischer\s+Fürsten|Brenn[ae][iy]s\w*',
    'thomasius-an-haeresis-1697': r'h(?:ae|æ|e)resis\s+sit\s+crimen|Ketzerey\s+ein\s+straf+bares|\bRube\b',
    'thomasius-de-crimine-magiae-1701': r'crimine\s+magi(?:ae|æ)|Laster\s+der\s+Zauberey|\bReichi[io]?\b|Io(?:h)?(?:ann)?\.?\s+Reiche',
    'thomasius-historie-naturrecht-1707': r'Historie\s+des\s+Rechts\s+der\s+Natur|Vorrede.{0,40}Grot|Grot.{0,60}Vorrede',
    'thomasius-religionssachen-1724': r'Recht\s+eines\s+Christlichen\s+Fürsten\s+in\s+Religions|Lehr-Sätze\s+vom\s+Recht',
    'thomasius-kirchengehen-1725': r'Kirchen-?\s?Gehen\s+anzubefehlen|fleiß\w*\s+Kirchen-?\s?Gehen',
}
def sentence(t, a, b):
    x = max(t.rfind('. ', 0, a), t.rfind('; ', 0, a)); y = min([k for k in (t.find('. ', b), t.find('; ', b)) if k >= 0] or [len(t)])
    return t[x + 2 if x >= 0 else 0:y + 1]

if STEP == 'screen':
    E = {ed: text_of(ed) for ed in ESS}
    SEG = []   # (essay, unit, part, text, tokens)
    for ed, T in E.items():
        for u in T['units']:
            for p, t in parts(u): SEG.append((ed, u['id'], p, t, toks(t)))
    df = collections.defaultdict(set)
    for i, s in enumerate(SEG):
        w = [x[0] for x in s[4]]
        for k in range(len(w) - 3): df[tuple(w[k:k + 4])].add(i)
    RARE = {g: v for g, v in df.items() if len(v) <= 3 and sum(1 for x in g if x not in STOP and x not in CITE and len(x) > 2) >= 2}
    del df
    STEMS = [collections.Counter(x[0][:5] for x in s[4] if x[0] not in STOP and len(x[0]) > 3) for s in SEG]
    sdf = collections.Counter(k for c in STEMS for k in c)
    def near(ed, text, k=3, only=None):   # the essay units that share the most rare stems with the passage
        q = collections.Counter(x[0][:5] for x in toks(text) if x[0] not in STOP and len(x[0]) > 3)
        sc = collections.Counter()
        for i, s in enumerate(SEG):
            if s[0] != ed or (only and not re.match(only, s[1])): continue
            sc[(s[1], s[2])] += sum(min(q[w], STEMS[i][w]) / sdf[w] for w in q if w in STEMS[i])
        return [{'unit': u, 'part': p, 'score': round(v, 2)} for (u, p), v in sc.most_common(k) if v > 0]
    C = []; st = collections.Counter()
    for e in CAT['editions']:
        ced = e['id']
        if year(DATE[ced]) < 1697 or not os.path.exists(os.path.join(ROOT, 'editions', ced, 'text.json')): continue
        targets = [ed for ed in ESS if year(DATE[ced]) > int(ESS[ed][2])]
        if not targets: continue
        st['citing editions'] += 1
        held = [r for ed in targets if os.path.exists(os.path.join(ROOT, 'reuse', '%s__%s.json' % (ced, ed)))
                for r in json.load(open(os.path.join(ROOT, 'reuse', '%s__%s.json' % (ced, ed))))['rows']]
        def covered(uid, p, a, b): return any(r['unit'] == uid and any(x[0] == p and x[1] < b + 200 and a < x[2] + 200 for x in r.get('at', [])) for r in held)
        for u in text_of(ced)['units']:
            for p, t in parts(u):
                # citations (not on a title page: the author's own name)
                for m in (NAME.finditer(t) if u.get('kind') != 'title' else ()):
                    ctx = sentence(t, m.start(), m.end())
                    if JACOB.search(t[max(0, m.start() - 12):m.end()]): st['name: Jacob Thomasius'] += 1; continue
                    if OTHER.search(t[m.start():m.end() + 300]) or OTHER.search(ctx): st['name: another work named'] += 1; continue
                    if covered(u['id'], p, m.start(), m.end()): st['name: a row holds it'] += 1; continue
                    C.append({'kind': 'name', 'edition': ced, 'unit': u['id'], 'part': p, 'at': [m.start(), m.end()], 'raw': m.group(0),
                              'context': t[max(0, m.start() - 400):m.end() + 400], 'targets': targets,
                              'near': {ed: near(ed, t[max(0, m.start() - 400):m.end() + 400]) for ed in targets}})
                    st['name: candidate'] += 1
                for ed in targets:
                    for m in re.finditer(TITLE[ed], t, re.I):
                        if covered(u['id'], p, m.start(), m.end()): st['title: a row holds it'] += 1; continue
                        ctx = t[max(0, m.start() - 400):m.end() + 400]
                        # MIT05: a cited § ("circa adiap. §. 1.": chapter I, § 1) comes first; "Programma" is the Erinnerung (E.*)
                        sec = re.match(r'[.\s]*§\.?\s*(\d+)', t[m.end():m.end() + 15]) if ed == 'thomasius-mitteldingen-1705' else None
                        prog = ed == 'thomasius-mitteldingen-1705' and re.search(r'Programm', t[max(0, m.start() - 150):m.start()])
                        nr = near(ed, ctx, only=r'E\.' if prog else None)
                        if sec: nr = [{'unit': 'H.1.%s' % sec.group(1), 'part': 't', 'score': 'cited'}] + [x for x in nr if x['unit'] != 'H.1.%s' % sec.group(1)]
                        C.append({'kind': 'title', 'edition': ced, 'unit': u['id'], 'part': p, 'at': [m.start(), m.end()], 'raw': m.group(0),
                                  'context': ctx, 'targets': [ed], 'near': {ed: nr}})
                        st['title: candidate'] += 1
                # shared wording (the essays among themselves: searched in version 1.0)
                if ced in ESS: continue
                tk = toks(t); w = [x[0] for x in tk]
                hits = collections.Counter()
                for k in range(len(w) - 3):
                    for i in RARE.get(tuple(w[k:k + 4]), ()):
                        if SEG[i][0] in targets: hits[i] += 1
                for i in hits:
                    sw = [x[0] for x in SEG[i][4]]
                    for a0, a1, b0, b1, bl in stretches(w, sw):
                        matched = sum(m.size for m in bl)
                        content = sum(1 for m in bl for x in range(m.a, m.a + m.size) if w[x] not in STOP and w[x] not in CITE and len(w[x]) > 2)
                        grams = {tuple(w[k:k + 4]) for k in range(a0, a1 - 3)}
                        if matched < 5 or content < 3 or not any(g in RARE and i in RARE[g] for g in grams): continue
                        s = SEG[i]
                        C.append({'kind': 'shared', 'edition': ced, 'unit': u['id'], 'part': p, 'at': [tk[a0][1], tk[a1 - 1][2]],
                                  'raw': t[tk[a0][1]:tk[a1 - 1][2]], 'context': t[max(0, tk[a0][1] - 300):tk[a1 - 1][2] + 300],
                                  'targets': [s[0]], 'toUnit': s[1], 'toPart': s[2], 'source': s[3][s[4][b0][1]:s[4][b1 - 1][2]],
                                  'sourceContext': s[3][max(0, s[4][b0][1] - 300):s[4][b1 - 1][2] + 300], 'matched': matched, 'content': content})
                        st['shared: candidate'] += 1
    # one candidate a place: overlapping candidates of the same kind and essay in the same part are joined (the longest kept); a
    # name next to the title of an essay goes with the title
    C = [c for c in C if not (c['kind'] == 'name' and any(d['kind'] == 'title' and d['edition'] == c['edition'] and d['unit'] == c['unit'] and d['part'] == c['part']
                                                     and abs(d['at'][0] - c['at'][0]) < 120 for d in C))]
    C.sort(key=lambda c: (c['edition'], c['unit'], c['part'], c['at'][0], -(c['at'][1] - c['at'][0])))
    keep = []
    for c in C:
        if any(k['edition'] == c['edition'] and k['unit'] == c['unit'] and k['part'] == c['part'] and k['kind'] == c['kind'] and k['targets'] == c['targets']
               and c['at'][0] < k['at'][1] + 200 and k['at'][0] < c['at'][1] + 200 for k in keep[-8:]): continue
        keep.append(c)
    for k, c in enumerate(keep): c['key'] = 'L%03d' % (k + 1)
    json.dump(keep, open(os.path.join(D, 'cands.json'), 'w'), ensure_ascii=False, indent=1)
    print(dict(st)); print('candidates', len(keep), dict(collections.Counter((c['kind'], c['edition']) for c in keep)))
    for c in keep: print(' ', c['key'], c['kind'], c['edition'], c['unit'], c['part'], c['targets'], '|', c['raw'][:100].replace('\n', ' '))

def unit_text(ed, uid, part):
    u = next(x for x in text_of(ed)['units'] if x['id'] == uid)
    return u.get('text', '') if part == 't' else u.get('margin', '') if part == 'm' else u['notes'][int(part[1:])]['text']

if STEP == 'batches':
    C = json.load(open(os.path.join(D, 'cands.json')))
    ind = os.path.join(D, 'in'); os.makedirs(ind, exist_ok=True); os.makedirs(os.path.join(D, 'out'), exist_ok=True)
    for f in glob.glob(os.path.join(ind, '*.txt')): os.remove(f)
    nb = max(1, round(len(C) / 30)); per = -(-len(C) // nb); jobs = []
    for b in range(nb):
        out = []
        for c in C[b * per:(b + 1) * per]:
            lines = ['=== %s' % c['key'], 'CITING: %s (%s), unit %s, %s' % (c['edition'], DATE[c['edition']], c['unit'],
                     {'t': 'text'}.get(c['part'], 'side note' if c['part'] == 'm' else 'note ' + c['part'][1:])),
                     'FOUND (%s): %s' % ({'name': "Thomasius's name", 'title': 'words that name an essay', 'shared': 'shared wording'}[c['kind']], c['raw']),
                     'CITING PASSAGE (context): ' + c['context'].replace('\n', ' ')]
            if c['kind'] == 'shared':
                ed = c['targets'][0]
                lines += ['ESSAY: %s = %s, unit %s, %s' % (ed, ESS[ed][1], c['toUnit'], 'text' if c['toPart'] == 't' else c['toPart']),
                          'ESSAY PASSAGE (context): ' + c['sourceContext'].replace('\n', ' ')]
            else:
                for ed in c['targets']:
                    for n in c['near'].get(ed, [])[:2 if c['kind'] == 'name' else 3]:
                        tx = unit_text(ed, n['unit'], n['part'])
                        lines += ['ESSAY CANDIDATE: %s = %s, unit %s (%s): %s' % (ed, ESS[ed][1], n['unit'], 'text' if n['part'] == 't' else n['part'],
                                                                                  tx[:1500].replace('\n', ' ') + (' …' if len(tx) > 1500 else ''))]
            out.append('\n'.join(lines))
        fn = os.path.join(ind, 'l%02d.txt' % (b + 1)); open(fn, 'w').write('\n\n'.join(out) + '\n')
        jobs.append({'task': 'J27 links l%02d: incoming links to the six Thomasius essays, %d candidates' % (b + 1, len(C[b * per:(b + 1) * per])),
                     'model': 'Claude Sonnet',
                     'prompt': 'Read %s and follow it. Input %s, output %s.' % (os.path.join(ROOT, 'tools', 'transcription', 'LINKS_PROMPT_THOESS.md'), fn,
                                                                            os.path.join(D, 'out', 'l%02d.json' % (b + 1)))})
    jf = os.path.join(WORK, 'open_problems', 'readers', 'thomasius_j27.json')
    old = [j for j in (json.load(open(jf)) if os.path.exists(jf) else []) if not j['task'].startswith('J27 links')]
    json.dump(old + jobs, open(jf, 'w'), ensure_ascii=False, indent=1)
    print('candidates', len(C), 'batches', nb)

if STEP == 'rows':
    C = {c['key']: c for c in json.load(open(os.path.join(D, 'cands.json')))}
    R = {}
    for f in sorted(glob.glob(os.path.join(D, 'out', 'l*.json'))):
        for r in json.load(open(f))['answers']: R[r['key']] = r
    print('answers', len(R), 'of', len(C), 'missing', [k for k in C if k not in R])
    rows = collections.defaultdict(list); st = collections.Counter(); problems = []
    for k, r in R.items():
        c = C[k]; st[r.get('verdict')] += 1
        if r.get('verdict') != 'row': continue
        ed = r['essay']; uid = r['essayUnit']
        T = text_of(c['edition']); ut = unit_text(c['edition'], c['unit'], c['part'])
        a = ut.find(r['passage'])
        if a < 0: problems.append('%s: passage not found in %s %s' % (k, c['unit'], c['part'])); continue
        eu = next((x for x in text_of(ed)['units'] if x['id'] == uid), None)
        if not eu: problems.append('%s: no unit %s in %s' % (k, uid, ed)); continue
        if r.get('source') and not any(r['source'] in t for _, t in parts(eu)): problems.append('%s: source not found in %s %s' % (k, ed, uid))
        conf = float(r.get('confidence', 0.5))
        row = {'table': ed, 'unit': c['unit'], 'at': [[c['part'] if c['part'] != 'm' else 't', a, a + len(r['passage'])]] if c['part'] != 'm' else [],
               'family': 'T', 'work': ESS[ed][1], 'locus': uid, 'page': '', 'inNote': c['part'].startswith('n'),
               'label': r['label'], 'confidence': conf, 'status': 'match' if conf >= 0.5 else 'possible', 'step': 'IL',
               'passage': r['passage'], 'source': r.get('source', ''), 'toUnit': uid, 'reason': r['reason'], 'links': []}
        if c['part'] == 'm': row['where'] = 'margin'
        if r['label'] == 'citation': row['citation'] = r.get('citation') or c['raw']
        rows[c['edition']].append(row)
    rd = os.path.join(D, 'rows'); os.makedirs(rd, exist_ok=True)
    for f in glob.glob(os.path.join(rd, '*.json')): os.remove(f)
    for ced, rs in rows.items():
        ids = [0]; own = ced in ESS
        for f in glob.glob(os.path.join(ROOT, 'reuse', ced + '__*.json')):
            ids += [r['id'] for r in json.load(open(f))['rows'] if not (own and r.get('step') == 'IL')]
        for f in glob.glob(os.path.join(ROOT, 'editions', ced, 'passes', '*.json')):
            ids += [r['id'] for r in json.load(open(f)).get('rows', []) if 'id' in r and not (own and r.get('step') == 'IL')]
        base = (max(ids) // 100 + 1) * 100
        for j, r in enumerate(rs): r['id'] = base + j
        rs = [{k: r[k] for k in ['id'] + [x for x in r if x != 'id']} for r in rs]
        doc = {'format': 'nle-additions/1', 'edition': ced, 'date': '2026-12-31',
               'description': 'Incoming links to the six Thomasius essays (step IL): places where this edition cites one of the essays or repeats its words.',
               'steps': {'IL': 'Incoming links to the six Thomasius essays (J27, open problem 25.10): Thomasius\'s name, the titles of the essays and their '
                               'shared wording (rare word 4-grams, then word alignment) screened in the later texts of the collection '
                               '(tools/transcription/thoess_links.py); each candidate read by Claude Sonnet against the essay '
                               '(tools/transcription/LINKS_PROMPT_THOESS.md); a row only where the reader found a citation or a reuse'},
               'rows': rs}
        if own:   # an essay: its own passes/additions.json, beside the rows of other steps (CG)
            ap = os.path.join(ROOT, 'editions', ced, 'passes', 'additions.json')
            if os.path.exists(ap):
                A = json.load(open(ap))
                A['steps'] = {k: v for k, v in A['steps'].items() if k != 'IL'} | doc['steps']
                A['rows'] = [r for r in A['rows'] if r.get('step') != 'IL'] + rs
                if 'step IL' not in A['description']: A['description'] += ' Incoming links to the six Thomasius essays (step IL).'
                A['date'] = doc['date']; doc = A
            with open(ap, 'w', encoding='utf-8') as f: json.dump(doc, f, ensure_ascii=False, indent=1); f.write('\n')
            print('written', os.path.relpath(ap, ROOT)); continue
        json.dump(doc, open(os.path.join(rd, ced + '.json'), 'w'), ensure_ascii=False, indent=1)
    print(dict(st)); print('rows', {k: len(v) for k, v in rows.items()})
    for p in problems: print(' ', p)
