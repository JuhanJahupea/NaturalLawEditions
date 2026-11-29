# skeleton.py: skeletons of the texts, skeleton/<text id>.json (format nle-skeleton/1). One node per division, chapter and
# section, in order. A section's label is the summary printed beside it, cleaned (long s as s, line-end hyphens joined,
# line breaks as spaces, tags dropped); where the print has none, the first sentence of the section (labelSource
# "lead"); `lead` holds the first sentence of every section. For Latin texts, `labelFr` and `leadFr` are French renderings
# of the label and the lead made by a model reader (SKELETON_FR_PROMPT.md),
# merged from <WORK>/skeleton/fr/<text id>/*.json when present.
import sys, os, re, json, glob, html, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'transcription'))
from paths import ROOT, WORK
OUT = os.path.join(ROOT, 'skeleton'); os.makedirs(OUT, exist_ok=True)
def clean(t):
    t = (t or '').replace('ſ', 's'); t = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', t)
    t = re.sub(r'<[^>]+>', '', t); t = html.unescape(t)
    return re.sub(r'\s+', ' ', t).strip()
def lead(t, n=30):
    t = clean(re.sub(r'<<[^>]*>>|\[p\. [^\]]*\]', ' ', t))
    m = re.match(r'(.{20,}?[.;:])\s', t)
    s = m.group(1) if m else t
    return ' '.join(s.split()[:n])
FRALL = collections.defaultdict(dict)                 # <WORK>/skeleton/fr/<text id>/*.json
for f in glob.glob(os.path.join(WORK, 'skeleton', 'fr', '*', '*.json')):
    for x in json.load(open(f))['labels']: FRALL[os.path.basename(os.path.dirname(f))][x['id']] = x

def edition(ed, lang):
    T = json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))
    nodes, seen = [], set()
    for u in T['units']:
        if u.get('kind') == 'heading': continue
        div, chap = u.get('div'), u.get('chap')
        if div and ('D.' + div) not in seen:
            seen.add('D.' + div); nodes.append({'id': div, 'level': 1, 'parent': None, 'label': div, 'labelSource': 'title', 'lang': lang})
        ck = '%s.%s' % (div, chap) if chap else None
        if ck and ('C.' + ck) not in seen:
            seen.add('C.' + ck)
            nodes.append({'id': ck, 'level': 2, 'parent': div, 'label': clean(T['titles'].get(ck, '')), 'labelSource': 'title', 'lang': lang})
        m = clean(u.get('margin'))
        nodes.append({'id': u['id'], 'level': 3, 'parent': ck or div, 'label': m or lead(u.get('text', '')),
                      'labelSource': 'margin' if m else 'lead', 'lang': lang, 'lead': lead(u.get('text', ''))})
    return nodes

def jus_gentium():
    JGCH = [(1, 'Prol', 'Prolegomena'), (27, 'I', 'De officiis Gentium erga seipsas & inde nascentibus Juribus'),
            (156, 'II', 'De Officiis Gentium erga se invicem ac inde nascentibus Juribus'), (274, 'III', 'De Dominio Gentium & Juribus cum eodem connexis'),
            (368, 'IV', 'De Foederibus & aliis pactionibus Gentium, ac sponsionibus'), (562, 'V', 'De modo componendi controversias Gentium'),
            (607, 'VI', 'De Jure belli Gentium'), (777, 'VII', 'De Jure Gentium in bello'), (959, 'VIII', 'De Pace & Pactione pacis'),
            (1041, 'IX', 'De Jure Legationum')]
    d = json.load(open(os.path.join(ROOT, 'texts', 'wolff-jus-gentium-1749', 'JG.json')))
    body = ''; marg = {}
    for p in d['pages']:
        body += p['body'] + '\n'
        for m in p.get('margin') or []:
            n = re.sub(r'\D', '', m.get('para', ''))
            if n: marg.setdefault(int(n), []).append(m.get('text', ''))
    secs = {int(m.group(1)): m.group(2) for m in re.finditer(r'<<§ (\d+)>>(.*?)(?=<<§ \d+>>|\Z)', body, re.S)}
    nodes = []
    for i, (first, cid, title) in enumerate(JGCH):
        last = JGCH[i + 1][0] - 1 if i + 1 < len(JGCH) else max(secs)
        nodes.append({'id': cid, 'level': 2, 'parent': None, 'label': title, 'labelSource': 'title', 'lang': 'la'})
        for n in range(first, last + 1):
            if n not in secs: continue
            lab = clean(' '.join(marg.get(n, [])))
            node = {'id': '§ %d' % n, 'level': 3, 'parent': cid, 'label': lab or lead(secs[n]),
                    'labelSource': 'margin' if lab else 'lead', 'lang': 'la', 'lead': lead(secs[n])}
            FR = FRALL['wolff-jus-gentium-1749']
            if node['id'] in FR:
                node['labelFr'], node['leadFr'] = FR[node['id']]['fr'], FR[node['id']].get('leadFr', ''); node['labelFrSource'] = 'model'
            nodes.append(node)
    return nodes

ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI']
def barbeyrac(tid, files, kinds=None, front=None):
    """Grotius, Pufendorf and the Devoirs in Barbeyrac's translation: <<LIVRE n>>, <<CHAP n>> and <<§ n>> markers.
    Ids as the reuse tables write loci: "Liv. I ch. III § 21"; Grotius's Discours préliminaire "Discours préliminaire § n"
    (front = (volume file, first scan) where it starts). Labels: the summaries printed in the margin (the Devoirs), given to
    a § when it is the only § that begins on its page; else the first sentence."""
    nodes = []; liv = chap = None; started = False
    for f in files:
        d = json.load(open(os.path.join(ROOT, 'texts', tid, f)))
        cur = None
        for pg in d['pages']:
            if kinds and pg.get('kind') not in kinds: continue
            body = pg['body']; toks = re.split(r'(<<(?:LIVRE|CHAP|§) \d+>>)', body)
            summ = [clean(m['text']) for m in pg.get('margin') or [] if not (m.get('mark') or '').strip()]
            starts = []
            for t in toks:
                m = re.match(r'<<(LIVRE|CHAP|§) (\d+)>>', t)
                if m:
                    k, n = m.group(1), int(m.group(2))
                    if k == 'LIVRE':
                        liv, chap, started = ROM[n], None, True
                        nodes.append({'id': 'Liv. %s' % liv, 'level': 1, 'parent': None, 'label': 'Livre %s' % liv, 'labelSource': 'title', 'lang': 'fr'})
                        cur = nodes[-1]; cur['_t'] = ''
                    elif k == 'CHAP' and started:
                        chap = ROM[n]
                        nodes.append({'id': 'Liv. %s ch. %s' % (liv, chap), 'level': 2, 'parent': 'Liv. %s' % liv, 'label': '', 'labelSource': 'title', 'lang': 'fr'})
                        cur = nodes[-1]; cur['_t'] = ''
                    elif k == '§':
                        if started and chap:
                            cid = 'Liv. %s ch. %s' % (liv, chap); sid = '%s § %d' % (cid, n)
                        elif front and f == front[0] and pg['scan'] >= front[1]:
                            cid = 'Discours préliminaire'; sid = 'Discours préliminaire § %d' % n
                            if not any(x['id'] == cid for x in nodes):
                                nodes.append({'id': cid, 'level': 2, 'parent': None, 'label': cid, 'labelSource': 'title', 'lang': 'fr'})
                        else:
                            cur = None; continue
                        nodes.append({'id': sid, 'level': 3, 'parent': cid, 'label': '', 'labelSource': 'lead', 'lang': 'fr'})
                        cur = nodes[-1]; cur['_t'] = ''; starts.append(cur)
                    continue
                if cur is not None: cur['_t'] += t
            if len(starts) == 1 and summ: starts[0]['label'] = ' '.join(summ); starts[0]['labelSource'] = 'margin'
    for n in nodes:
        t = n.pop('_t', '')
        if n['level'] == 2 and not n['label']: n['label'] = ' '.join(clean(re.sub(r'<<[^>]*>>', ' ', t)).split()[:30])
        if n['level'] == 3:
            n['lead'] = lead(re.sub(r'^\s*§\.\s*[IVXLC]+\.\s*(\d+\.)?', '', clean(t)))
            if not n['label']: n['label'] = n['lead']
    seen, out = set(), []
    for n in nodes:                                   # a heading repeated on a later page keeps its first node
        if n['id'] in seen: continue
        seen.add(n['id']); out.append(n)
    return out

def institutiones():
    """Wolff, Institutiones juris naturae et gentium (1750): §§ by marker, parts and chapters by their headings."""
    d = json.load(open(os.path.join(ROOT, 'texts', 'wolff-institutiones-1750', 'INST.json')))
    body = ''; marg = {}
    for pg in d['pages']:
        body += pg['body'] + '\n'
        for m in pg.get('margin') or []:
            n = re.sub(r'\D', '', m.get('para', ''))
            if n: marg.setdefault(int(n), []).append(m.get('text', ''))
    heads = [(m.start(), m.group(1), m.group(2), clean(m.group(3))) for m in re.finditer(r'(PARS|CAPUT)\s+([IVX]+)\.?\s*([^<]{0,160})', body)]
    nodes = []; pars = cap = None; hi = 0
    for m in re.finditer(r'<<§ (\d+)>>(.*?)(?=<<§ \d+>>|\Z)', body, re.S):
        while hi < len(heads) and heads[hi][0] < m.start():
            _, k, r, title = heads[hi]; hi += 1
            if k == 'PARS':
                pars = r; nodes.append({'id': 'Pars %s' % r, 'level': 1, 'parent': None, 'label': 'Pars %s' % r, 'labelSource': 'title', 'lang': 'la'})
            else:
                cap = 'Pars %s cap. %s' % (pars, r)
                nodes.append({'id': cap, 'level': 2, 'parent': 'Pars %s' % pars, 'label': ' '.join(title.split()[:25]), 'labelSource': 'title', 'lang': 'la'})
        n = int(m.group(1)); lab = clean(' '.join(marg.get(n, [])))
        node = {'id': '§ %d' % n, 'level': 3, 'parent': cap or ('Pars %s' % pars if pars else None), 'label': lab or lead(m.group(2)),
                'labelSource': 'margin' if lab else 'lead', 'lang': 'la', 'lead': lead(m.group(2))}
        FR = FRALL['wolff-institutiones-1750']
        if node['id'] in FR:
            node['labelFr'], node['leadFr'] = FR[node['id']]['fr'], FR[node['id']].get('leadFr', ''); node['labelFrSource'] = 'model'
        nodes.append(node)
    seen, out = set(), []
    for x in nodes:
        if x['id'] in seen: continue
        seen.add(x['id']); out.append(x)
    return out

TEXTS = {'pufendorf-devoirs-barbeyrac-1756': lambda: barbeyrac('pufendorf-devoirs-barbeyrac-1756', ['DEV56T1.json', 'DEV56T2.json'], kinds={'text'}),
         'pufendorf-barbeyrac-1734': lambda: barbeyrac('pufendorf-barbeyrac-1734', ['PUF34T1.json', 'PUF34T2.json']),
         'grotius-barbeyrac-1724': lambda: barbeyrac('grotius-barbeyrac-1724', ['GRO24T1.json', 'GRO24T2.json'], front=('GRO24T1.json', 55)),
         'wolff-institutiones-1750': institutiones,
'vattel-1773': lambda: edition('vattel-1773', 'fr'), 'burlamaqui-1747': lambda: edition('burlamaqui-1747', 'fr'),
         'wolff-jus-gentium-1749': jus_gentium}
for tid in (sys.argv[1:] or TEXTS):
    nodes = TEXTS[tid]()
    secs = [n for n in nodes if n['level'] == 3]
    doc = {'format': 'nle-skeleton/1', 'text': tid, 'nodes': nodes}
    json.dump(doc, open(os.path.join(OUT, tid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(tid, len(nodes), 'nodes;', len(secs), 'sections;', sum(1 for n in secs if n['labelSource'] == 'margin'), 'with a printed summary;',
          sum(1 for n in secs if n.get('labelFr')), 'with labelFr')
