# The variant readings of Kames's Essays from Moran's appendix "Significant Variant Readings" (Liberty Fund 2005, pp. 237-64).
# Usage: python3 tools/transcription/km_variants.py work/kames
# Reads work/kames/oll/Home_0995.xml and work/kames/marks.json (from km_data.py); writes work/kames/variants.json: one item per
# note of the appendix, keyed as the marks are (I.ii~iv: Part I, Essay II, note iv). Each item has Moran's statement (content), the
# earlier text she quotes (otherPassage) with Kames's notes in it, and the share of that text's words found in the same order in
# 1751 (ECCO-TCP K059833.000) where she quotes A. Moran's own notes are left out.
import collections, difflib, html, json, os, re, sys

D = sys.argv[1]
s = open(os.path.join(D, 'oll', 'Home_0995.xml'), encoding='utf-8').read()
a = s.find('<div type="section" id="lf0995_div_049">'); b = s.find('<div type="bibliography"')
x = s[a:b]
SEC = {'050': 'I.ii', '051': 'I.iii', '052': 'I.iv', '053': 'I.appendix', '055': 'II.ii', '056': 'II.iii', '057': 'II.iv', '058': 'II.viii'}


def note(m):
        lab = html.unescape(re.sub(r'<[^>]+>', '', re.search(r'<label[^>]*>(.*?)</label>', m.group(0), re.S).group(1))).strip().rstrip('.')
        if re.fullmatch(r'\d+', lab): return ''
        body = re.sub(r'<label[^>]*>.*?</label>', '', m.group(0), count=1, flags=re.S)
        body = html.unescape(re.sub(r'<[^>]+>', ' ', body)); body = re.sub(r'\s+', ' ', body).strip()
        body = re.sub(r'\s*\[[^\[\]]*\]\s*$', '', body)
        return ' \u2063(%s %s)\u2063 ' % (lab, body)   # kept with the text, set after it below


def clean(t):
    notes = re.findall(r'\u2063(.*?)\u2063', t, flags=re.S); t = re.sub(r'\u2063.*?\u2063', '', t, flags=re.S)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t)); t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r' ([,.;:?!’”)])', r'\1', t).replace('“ ', '“').replace('( ', '(')
    return t + (' ' + ' '.join(notes) if notes else '')


x = re.sub(r'<ref type="footnote"[^>]*>.*?</ref>', '', x, flags=re.S)
while '<note ' in x:   # innermost first: Moran's notes stand inside Kames's
    x = re.sub(r'<note type="footnote"(?:(?!<note ).)*?</note>', note, x, flags=re.S)
items = collections.OrderedDict(); key = None; cur = None
for m in re.finditer(r'<div type="section" id="lf0995_div_(\d+)">|<(p|cit)\b[^>]*>(.*?)</\2>', x, re.S):
    if m.group(1):
        key = SEC.get(m.group(1)); continue
    if key is None: continue
    tag, body = m.group(2), m.group(3)
    if tag == 'p' and re.search(r'</?cit\b', body): continue
    if tag == 'cit':
        if cur is not None: cur['seq'].append(('q', clean(body)))
        continue
    t = clean(body)
    if not t: continue
    mm = re.match(r'([ivx]+)\.\s+(.*)', t)
    # a p inside a cit is matched with the cit; a statement opens a new item
    if mm:
        cur = {'id': '%s~%s' % (key, mm.group(1)), 'statement': mm.group(2), 'seq': []}
        items[cur['id']] = cur
    elif cur is not None:
        cur['seq'].append(('s', t))

# 1751 from ECCO-TCP: the share of each quotation of A found there
tx = open(os.path.join(D, 'tcp', 'K059833.000.xml'), encoding='utf-8').read()
tx = re.sub(r'<g ref="char:EOLhyphen"/>\s*', '', tx[tx.find('<text'):]); tx = html.unescape(re.sub(r'<[^>]+>', ' ', tx)).replace('ſ', 's')
AW = re.findall(r'[a-z]+', tx.lower())
IX = collections.defaultdict(list)
for i in range(len(AW) - 5): IX[tuple(AW[i:i + 6])].append(i)


def in_A(q):
    w = re.findall(r'[a-z]+', q.lower())
    if len(w) < 12: return None
    hits = collections.Counter(j - i for i in range(len(w) - 5) for j in IX.get(tuple(w[i:i + 6]), [])[:2])
    if not hits: return 0.0
    off = hits.most_common(1)[0][0]; s0 = max(0, off - 50)
    sm = difflib.SequenceMatcher(None, w, AW[s0:s0 + len(w) + 200], autojunk=False)
    return round(sum(b.size for b in sm.get_matching_blocks()) / len(w), 3)


marks = {m['id']: m for m in json.load(open(os.path.join(D, 'marks.json'), encoding='utf-8'))}
out = []
for k, it in items.items():
    st = it['statement']
    # the quotations, with any later statement of Moran's between them ("B reads:")
    q = '\n\n'.join(t if kind == 'q' else '[%s]' % t for kind, t in it['seq'])
    if not any(kind == 'q' for kind, _ in it['seq']): st = ' '.join([st] + [t for _, t in it['seq']]); q = ''
    rec = {'id': k, 'statement': st, 'quoted': q}
    qa = [t for kind, t in it['seq'] if kind == 'q']
    if qa and re.search(r'\bA\b', st): rec['inA'] = in_A(qa[0])
    rec['mark'] = marks.get(k, {}).get('unit'); rec['head'] = marks.get(k, {}).get('head')
    out.append(rec)
json.dump(out, open(os.path.join(D, 'variants.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'items;', 'marks without an item:', sorted(set(marks) - set(items)), 'items without a mark:', sorted(set(items) - set(marks)))
for r in out: print(r['id'], r['mark'], r.get('inA'), '|', r['statement'][:110], '| quoted', len(r['quoted']))
