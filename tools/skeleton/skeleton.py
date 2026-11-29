# skeleton.py: skeletons of the texts, skeleton/<text id>.json (format nle-skeleton/1). One node per division, chapter and
# section, in order. A section's label is the summary printed beside it, cleaned (long s as s, line-end hyphens joined,
# line breaks as spaces, tags dropped); where the print has none, the first sentence of the section (labelSource
# "lead"); `lead` holds the first sentence of every section. For Latin texts, `labelFr` and `leadFr` are French renderings
# of the label and the lead made by a model reader (SKELETON_FR_PROMPT.md),
# merged from <WORK>/skeleton/fr/*.json when present.
import sys, os, re, json, glob, html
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
FR = {}
for f in glob.glob(os.path.join(WORK, 'skeleton', 'fr', '*.json')):
    for x in json.load(open(f))['labels']: FR[x['id']] = x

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
            if node['id'] in FR:
                node['labelFr'], node['leadFr'] = FR[node['id']]['fr'], FR[node['id']].get('leadFr', ''); node['labelFrSource'] = 'model'
            nodes.append(node)
    return nodes

TEXTS = {'vattel-1773': lambda: edition('vattel-1773', 'fr'), 'burlamaqui-1747': lambda: edition('burlamaqui-1747', 'fr'),
         'wolff-jus-gentium-1749': jus_gentium}
for tid in (sys.argv[1:] or TEXTS):
    nodes = TEXTS[tid]()
    secs = [n for n in nodes if n['level'] == 3]
    doc = {'format': 'nle-skeleton/1', 'text': tid, 'nodes': nodes}
    json.dump(doc, open(os.path.join(OUT, tid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(tid, len(nodes), 'nodes;', len(secs), 'sections;', sum(1 for n in secs if n['labelSource'] == 'margin'), 'with a printed summary;',
          sum(1 for n in secs if n.get('labelFr')), 'with labelFr')
