# latin_sources.py [--fetch]: Cicero and Seneca in Latin, the sources Grotius quotes most, as text segments for the reuse pass of
# De iure belli ac pacis (1646). Writes work/latlib/segments.json: [{id, src, work, locus, text, url}].
#  - Perseus Digital Library (PerseusDL/canonical-latinLit on GitHub, TEI, CC BY-SA 4.0): Cicero (phi0474, the works below) and
#    Seneca's tragedies, De beneficiis, De clementia and Epistulae (phi1017). A segment is the innermost numbered textpart (book,
#    section; book, letter, section); verse in runs of ten lines. Editors' notes and heads are left out.
#  - The Latin Library (thelatinlibrary.com): Cicero's De legibus and Seneca's Dialogi and Naturales quaestiones, which Perseus lacks. A segment is a
#    paragraph; the locus is the book (or dialogue) and the chapter numbers the page prints.
#  - --fetch downloads the files into work/latlib/xml and work/latlib/ll first. The texts are not kept in the repository.
import sys, os, re, json, html, subprocess, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'latlib'); os.makedirs(D + '/xml', exist_ok=True); os.makedirs(D + '/ll', exist_ok=True)
RAW = 'https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/master/data/%s/%s/%s.%s.%s.xml'
CIC = {1: 'Pro Quinctio', 2: 'Pro Roscio Amerino', 3: 'Pro Roscio comoedo', 4: 'Divinatio in Caecilium', 5: 'In Verrem', 6: 'Pro Tullio',
       7: 'Pro Fonteio', 8: 'Pro Caecina', 9: 'De imperio Cn. Pompei', 10: 'Pro Cluentio', 11: 'De lege agraria', 12: 'Pro Rabirio perduellionis reo',
       13: 'In Catilinam', 14: 'Pro Murena', 15: 'Pro Sulla', 16: 'Pro Archia', 17: 'Pro Flacco', 18: 'Post reditum ad Quirites',
       19: 'Post reditum in senatu', 20: 'De domo sua', 21: 'De haruspicum responso', 22: 'Pro Sestio', 23: 'In Vatinium', 24: 'Pro Caelio',
       25: 'De provinciis consularibus', 26: 'Pro Balbo', 27: 'In Pisonem', 28: 'Pro Plancio', 29: 'Pro Scauro', 30: 'Pro Rabirio Postumo',
       31: 'Pro Milone', 32: 'Pro Marcello', 33: 'Pro Ligario', 34: 'Pro rege Deiotaro', 35: 'Philippicae', 36: 'De inventione', 37: 'De oratore',
       38: 'Partitiones oratoriae', 39: 'Brutus', 40: 'Orator', 41: 'De optimo genere oratorum', 42: 'Topica', 43: 'De re publica',
       45: 'Academica', 46: 'Lucullus', 47: 'Paradoxa Stoicorum', 48: 'De finibus', 49: 'Tusculanae disputationes',
       50: 'De natura deorum', 51: 'De senectute', 52: 'De amicitia', 53: 'De divinatione', 54: 'De fato', 55: 'De officiis',
       56: 'Epistulae ad familiares', 57: 'Epistulae ad Atticum', 58: 'Epistulae ad Quintum fratrem', 59: 'Epistulae ad Brutum'}
SEN = {1: 'Hercules furens', 2: 'Troades', 3: 'Phoenissae', 4: 'Medea', 5: 'Phaedra', 6: 'Oedipus', 7: 'Agamemnon', 8: 'Thyestes',
       9: 'Hercules Oetaeus', 10: 'Octavia', 11: 'Apocolocyntosis', 13: 'De beneficiis', 14: 'De clementia', 15: 'Epistulae morales'}
ED = {('phi0474', 44): 'perseus-lat1', ('phi0474', 53): 'perseus-lat3'}
LL = {'cicero/leg1': 'De legibus 1', 'cicero/leg2': 'De legibus 2', 'cicero/leg3': 'De legibus 3', 'sen.consolatione1': 'Ad Polybium de consolatione', 'sen.consolatione2': 'Ad Marciam de consolatione', 'sen.consolatione3': 'Ad Helviam matrem de consolatione',
      'sen.ira1': 'De ira 1', 'sen.ira2': 'De ira 2', 'sen.ira3': 'De ira 3', 'sen.prov': 'De providentia', 'sen.constantia': 'De constantia sapientis',
      'sen.otio': 'De otio', 'sen.brevita': 'De brevitate vitae', 'sen.tranq': 'De tranquillitate animi', 'sen.vita': 'De vita beata',
      **{'sen.qn%d' % b: 'Naturales quaestiones %d' % b for b in range(1, 8)}}
def files():
    for auth, W in (('phi0474', CIC), ('phi1017', SEN)):
        for n, title in W.items():
            w = 'phi%03d' % n; e = ED.get((auth, n), 'perseus-lat2')
            yield auth, w, title, RAW % (auth, w, auth, w, e), os.path.join(D, 'xml', '%s.%s.xml' % (auth, w))
def fetch():
    for auth, w, title, url, path in files():
        if not os.path.exists(path) and subprocess.run(['curl', '-s', '--max-time', '120', '-f', '-o', path, url]).returncode:
            print('not fetched:', title, url)
    for k in LL:
        path = os.path.join(D, 'll', k.replace('/', '_') + '.html')
        if not os.path.exists(path): subprocess.run(['curl', '-s', '--max-time', '60', '-f', '-o', path, 'https://www.thelatinlibrary.com/%s.shtml' % ll_path(k)], check=True)
def ll_path(k): return k if '/' in k else 'sen/' + k
TEI = '{http://www.tei-c.org/ns/1.0}'
def text_of(el):
    out = []
    def walk(e):
        tag = e.tag.replace(TEI, '')
        if tag in ('note', 'head', 'bibl', 'del', 'label'):
            if e.tail: out.append(e.tail)
            return
        if tag == 'l': out.append(' ')
        if e.text: out.append(e.text)
        for c in e: walk(c)
        if e.tail: out.append(e.tail)
    if el.text: out.append(el.text)
    for c in el: walk(c)
    return re.sub(r'\s+', ' ', ''.join(out)).strip()
def perseus(auth, w, title, path):
    root = ET.parse(path).getroot(); body = root.find('.//' + TEI + 'body'); segs = []
    def walk(div, path):
        kids = [c for c in div if c.tag == TEI + 'div' and c.get('type') == 'textpart']
        if kids:
            for c in kids: walk(c, path + [c.get('n')])
            return
        lines = div.findall('.//' + TEI + 'l')
        if lines and not div.findall('.//' + TEI + 'p'):
            for i in range(0, len(lines), 10):
                ch = lines[i:i + 10]; t = ' '.join(text_of(l) for l in ch)
                segs.append((path + ['%s-%s' % (ch[0].get('n') or '', ch[-1].get('n') or '')], t))
        else:
            segs.append((path, text_of(div)))
    ed = [c for c in body if c.tag == TEI + 'div'][0]
    walk(ed, [])
    urn = 'urn:cts:latinLit:%s.%s' % (auth, w)
    for p, t in segs:
        if not t: continue
        loc = '.'.join(x for x in p if x)
        yield {'src': 'CIC' if auth == 'phi0474' else 'SEN', 'work': title, 'locus': loc, 'text': t,
               'url': 'https://scaife.perseus.org/reader/%s.%s:%s/' % (urn, ED.get((auth, int(w[3:])), 'perseus-lat2'), loc.split('-')[0])}
def latlib(k, title):
    h = open(os.path.join(D, 'll', k.replace('/', '_') + '.html'), encoding='utf-8', errors='replace').read()
    h = re.sub(r'(?is)<(script|style|head)[^>]*>.*?</\1>', '', h)
    for p in re.split(r'(?i)<p[^>]*>', h)[1:]:
        t = html.unescape(re.sub(r'<[^>]+>', ' ', p)); t = re.sub(r'\s+', ' ', t).strip()
        m = re.match(r'\[?(\d+)\]?\.?\s', t) or re.match(r'([IVXL]+)\.\s', t)
        if len(t) < 40 or 'Latin Library' in t: continue
        yield {'src': 'CIC' if k.startswith('cicero/') else 'SEN', 'work': title, 'locus': '', 'text': t, 'url': 'https://www.thelatinlibrary.com/%s.shtml' % ll_path(k)}
if __name__ == '__main__':
    if '--fetch' in sys.argv: fetch()
    S = []
    for auth, w, title, url, path in files():
        if os.path.exists(path): S += list(perseus(auth, w, title, path))
    for k, title in LL.items():
        ch = 0
        for s in latlib(k, title):
            ch += 1; s['locus'] = '§ %d' % ch; S.append(s)
    for i, s in enumerate(S): s['id'] = i
    json.dump(S, open(os.path.join(D, 'segments.json'), 'w'), ensure_ascii=False)
    import collections
    c = collections.Counter(s['src'] for s in S); w = collections.Counter(); 
    for s in S: w[s['src']] += len(s['text'].split())
    print(len(S), 'segments', dict(c), 'words', dict(w))
