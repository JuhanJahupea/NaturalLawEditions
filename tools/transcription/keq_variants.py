# The readings of the first and second editions of Kames's Principles of Equity (Edinburgh 1760 and 1767), as Michael Lobban
# reports them (Liberty Fund 2014): his notes on the earlier editions, and the extracts of his appendix "Extracts from the First and
# Second Editions" (pp. 485-540 of his edition).
# Usage: python3 tools/transcription/keq_variants.py work/kames_equity
# Reads work/kames_equity/data.json (tools/transcription/keq_data.py: the variant notes, lobbanVariants, each with the unit whose
# sentence it marks) and the appendix in work/kames_equity/oll/Kames_1635.xml (div 117); writes work/kames_equity/variants.json,
# one item per variant note. An extract is joined to the note that sends the reader to it ("Appendix, p. 485, Extract [1st:
# iv-v]"), or to the note its own line "(Referred to at p. 20 n. 5 above.)" names. An extract that only Lobban's essay names is
# an item of its own, on the unit that shares most word 4-grams with it, not placed on a passage. Extracts of 1767 carry the page
# of the 1767 film (ECCO, archive.org) where their first words stand, found by the OCR.
# Each item: id, unit, part, placed, statement (Lobban's note, his number and his page references to the appendix left out),
# quoted (the extract: Kames's notes in parentheses after the paragraph that calls them, Lobban's notes and brackets left out),
# edition, pages, leaf (1767).
import collections, html, json, os, re, sys, unicodedata

D = sys.argv[1]
DATA = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
s = open(os.path.join(D, 'oll', 'Kames_1635.xml'), encoding='utf-8').read()
a = s.find('<div type="appendix" id="lf1635_div_117">'); b = s.find('<div type="letter" id="lf1635_div_118">')
x = s[a:b]


def norm(t):
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ')


def cut_brackets(t):
    """Lobban's square brackets: a bracket on a word expands an abbreviation ("Ess[ay]" -> "Ess."); any other is cut."""
    while True:
        m = re.search(r'\[[^\[\]]*\]', t)
        if not m: return t
        before = t[:m.start()]; after = t[m.end():]
        if before[-1:].isalpha(): t = before + ('' if after[:1] == '.' or after[:1].isalpha() else '.') + after
        else: t = before.rstrip() + after


def note(m):
    lab = html.unescape(re.sub(r'<[^>]+>', '', re.search(r'<label[^>]*>(.*?)</label>', m.group(0), re.S).group(1))).strip().rstrip('.')
    if re.fullmatch(r'\d+', lab): return ''
    body = re.sub(r'<label[^>]*>.*?</label>', '', m.group(0), count=1, flags=re.S)
    body = norm(html.unescape(re.sub(r'<[^>]+>', ' ', body))); body = cut_brackets(re.sub(r'\s+', ' ', body).strip())
    body = re.sub(r'\s+([,.;:])', r'\1', body).replace('..', '.')
    return ' \u2063(%s %s)\u2063 ' % (lab, body)


def clean(t):
    notes = re.findall(r'\u2063(.*?)\u2063', t, flags=re.S); t = re.sub(r'\u2063.*?\u2063', '', t, flags=re.S)
    t = norm(html.unescape(re.sub(r'<[^>]+>', ' ', t))); t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r' ([,.;:?!’”)])', r'\1', t).replace('“ ', '“').replace('( ', '(')
    return t, notes


x = re.sub(r'<ref type="footnote"[^>]*>.*?</ref>', '', x, flags=re.S)
x = re.sub(r'<pb [^>]*/>', '', x)
while '<note ' in x:   # innermost first
    x = re.sub(r'<note type="footnote"(?:(?!<note ).)*?</note>', note, x, flags=re.S)
EX = []
for m in re.finditer(r'<p\b[^>]*>(.*?)</p>', x, re.S):
    t, notes = clean(m.group(1))
    if not t: continue
    h = re.match(r'Extract \[(1st|2nd): ([^\]]+)\](?:, (.*?))?:\s*(?=“)', t, re.I)
    if h:
        EX.append({'id': 'X%02d' % (len(EX) + 1), 'edition': {'1st': '1760', '2nd': '1767'}[h.group(1)], 'pages': h.group(2),
                   'label': 'Extract [%s: %s]' % (h.group(1), h.group(2)), 'desc': cut_brackets(h.group(3) or ''), 'paras': [], 'refs': []})
        t = t[h.end():]
    if not EX: continue
    r = re.search(r'\s*\(Referred to at ([^)]*?) above\.\)\s*$', t)
    if r:
        for p_, n_ in re.findall(r'p\. ([0-9ivxlc]+)(?: n\. ([0-9*]+))?', r.group(1)): EX[-1]['refs'].append((p_, n_))
        t = t[:r.start()]
    EX[-1]['paras'].append(cut_brackets(t) + (' ' + ' '.join(notes) if notes else ''))
for e in EX: e['quoted'] = '\n\n'.join(e['paras'])

# the variant notes and the notes the extracts name
V = DATA['lobbanVariants']
bylab = {(v['lfPage'], v['label']): v for v in V}
items = []
for v in V:
    st = re.sub(r'^\d+\.\s*', '', v['text'])
    st = re.sub(r'\s*Appendix, pp?\. [0-9–-]+, (Extract \[)', r' \1', st)
    st = re.sub(r'\b(see|in) (Extract \[)', r'\1 \2', st)
    items.append({'id': v['id'], 'unit': v['unit'], 'part': v.get('part', 't'), 'placed': v['placed'], 'statement': st,
                  'lfPage': v['lfPage'], 'label': v['label'], 'extracts': []})
byid = {i['id']: i for i in items}
for e in EX:
    hit = [i for i in items if e['label'] in i['statement']]
    for p_, n_ in e['refs']:
        if not n_: continue
        for dp in (0, -1, 1):
            q = str(int(p_) + dp) if p_.isdigit() else p_
            if (q, n_) in bylab: hit.append(byid[bylab[(q, n_)]['id']]); break
        else: e.setdefault('unresolved', []).append('p. %s n. %s' % (p_, n_))
    seen = set(); e['items'] = [i['id'] for i in hit if not (i['id'] in seen or seen.add(i['id']))]
    for i in hit:
        if e['id'] not in i['extracts']: i['extracts'].append(e['id'])

# the extracts no note names: on the unit that shares most content-word 4-grams, or, where they share fewer than five (the
# passage was rewritten), on the first unit of the 1778 chapter that answers to the 1760 one Lobban names
PLACE = {'X03': 'I1c4.0.1',   # 1760 b. 1, p. 1, c. 3, opening: Defects in common law with respect to rights founded on will
         'X05': 'I1.1',       # 1760 b. 1, p. 2, opening: the injustice of common law (1778 joins the two parts)
         'X06': 'I1c4.0.1',   # 1760 b. 1, p. 2, c. 1, opening: Injustice of common law with respect to rights founded on will
         'X11': 'I1c2.1',     # 1760 b. 1, p. 2, c. 1, s. 5, art. I: Deeds procured from persons weak and facile
         'X12': 'I1c2.1'}     # the same article, continued
STOP = set('the of and to a in that is it be as by or for which this not with his he but are an at on from was have by their they '
           'is if what when where there no so may can any all one other such than will been has had would should must were these those '
           'him them we our us i me my you your shall upon more'.split())


def grams(t):
    w = [x for x in re.findall(r'[a-z]+', t.lower().replace('ſ', 's')) if x not in STOP]
    return {tuple(w[k:k + 4]) for k in range(len(w) - 3)}


UG = {sec['id']: grams(re.sub(r'<[^>]+>', ' ', sec['html'])) for sec in DATA['sections']}
for e in EX:
    if e['items']: continue
    g = grams(e['quoted'])
    best = max(UG, key=lambda u: len(g & UG[u]))
    e['bestUnit'] = best; e['shared'] = len(g & UG[best])
    if e['shared'] < 5: assert e['id'] in PLACE, (e['id'], best, e['shared'])
    unit = PLACE.get(e['id'], best)
    assert unit in UG, unit
    st = 'Lobban prints this passage of the %s edition (%s) in his appendix, %s%s.' % (
        {'1760': 'first', '1767': 'second'}[e['edition']], e['edition'], e['label'], (': ' + e['desc']) if e['desc'] else '')
    it = {'id': e['id'], 'unit': unit, 'part': 't', 'placed': False, 'statement': st, 'lfPage': None, 'label': None, 'extracts': [e['id']]}
    items.append(it); e['items'] = [it['id']]

# Lobban's pages. The units of this edition whose text stands on each page of his edition (<pb ed="current">), by shared word
# 4-grams of the text and Kames's notes (his own notes left out). His references to his own pages are mapped by it:
# - the "Referred to at p. P n. N" lines of the extracts that name no variant note of his: a note of Kames's on that page (n. *),
#   a note of his essay on the editions (pp. 454-466: editor's matter, left out), or a variant note on that page that the extract
#   is already joined to by its label (his line gives another number);
# - the pages in his notes ("above, p. 102", "p. 434 below"), and the pages of the third edition he gives ("vol. 2 of the third
#   edition, p. 112"): the unit is named after the page; REFUNIT chooses where his page holds more than one unit;
# - ESSAY: the page of the third edition his essay gives for part of an extract that is placed on another unit.
SEC = {sec['id']: sec for sec in DATA['sections']}; ORDER = [sec['id'] for sec in DATA['sections']]
UGN = {u: grams(re.sub(r'<[^>]+>', ' ', SEC[u]['html'] + ' ' + ' '.join(n['html'] for n in SEC[u]['notes']))) for u in ORDER}
ESSAY_AT = s.find('<div type="section" id="lf1635_div_114">'); ESSAY_END = s.find('<div type="appendix" id="lf1635_div_117">')
ESSAYPAGES = set(re.findall(r'<pb ed="current" n="([^"]+)"/>', s[ESSAY_AT:ESSAY_END]))
LFP = {}
for m in re.finditer(r'<pb ed="current" n="([^"]+)"/>(.*?)(?=<pb ed="current"|\Z)', s[:ESSAY_AT], re.S):
    seg = re.sub(r'<note type="footnote"[^>]*>\s*<label[^>]*>\s*\d+\.?\s*</label>.*?</note>', ' ', m.group(2), flags=re.S)
    g = grams(html.unescape(re.sub(r'<[^>]+>', ' ', seg)))
    LFP[m.group(1)] = [u for u in ORDER if g and UGN[u] and len(g & UGN[u]) >= max(2, 0.2 * min(len(g), len(UGN[u])))]
KMARK = {'*', '†', '‡', '§', '||', 'a', 'b'}
for e in EX:
    for ref in e.pop('unresolved', []):
        p_, n_ = re.fullmatch(r'p\. (\S+) n\. (\S+)', ref).groups()
        if p_ in ESSAYPAGES: r = 'his essay on the editions, note %s (editor\'s matter, left out)' % n_
        elif n_ in KMARK:
            us = [u for u in LFP.get(p_, []) if any(n['mark'] == n_ for n in SEC[u]['notes'])]
            assert len(us) == 1, (e['id'], ref, us)
            r = 'Kames\'s note %s in %s (Lobban\'s bracket in it names the extract)' % (n_, us[0])
        else:
            js = [i for i in items if e['id'] in i['extracts'] and i['lfPage'] == p_]
            assert len(js) == 1, (e['id'], ref, [i['id'] for i in js])
            r = 'his note %s on that page (%s), which the extract is joined to' % (js[0]['label'], js[0]['id'])
        e.setdefault('resolved', []).append('%s: %s' % (ref, r))
REFUNIT = {('L071', '102'): 'I1c3.2a1.18'}   # Street contra Mason: Kames's note * on his p. 102 (X23's line names it)


def first_page(u):
    pg = SEC[u]['pages'][0]
    return '%s, p. %s' % ({'I': 'vol. I', 'II': 'vol. II', '1767': '1767'}[pg['vol']], pg['printed'])


def lf_ref(i, m):
    p_ = m.group(2) or m.group(3)
    us = LFP.get(p_, [])
    u = REFUNIT.get((i['id'], p_)) or (us[0] if len(us) == 1 else None)
    assert u and u in us, (i['id'], p_, us)
    return '%s%s [his page: %s here, %s]' % (m.group(1), m.group(4) or '', u, first_page(u))


def ed3_ref(i, m):
    us = [u for u in ORDER if any(pg['vol'] == {'1': 'I', '2': 'II'}[m.group(1)] and pg['printed'] == m.group(2) for pg in SEC[u]['pages'])]
    assert len(us) == 1, (i['id'], m.group(0), us)
    return '%s [%s here]' % (m.group(0), us[0])


for i in items:
    st = re.sub(r'(above, p\. (\d+)|p\. (\d+))( below)?', lambda m: lf_ref(i, m) if 'above' in m.group(1) or m.group(4) else m.group(0), i['statement'])
    st = re.sub(r'vol\. (\d) of the third edition, p\. (\d+)', lambda m: ed3_ref(i, m), st)
    if st != i['statement']: i['statement'] = st; i['pageRefs'] = True
ESSAY = {'X13': ('I', '164', -1, 'note 11, p. 456', 'on fraud by a third person')}
for xid, (vol, pg, para, where, what) in ESSAY.items():
    e = next(x for x in EX if x['id'] == xid); it = next(i for i in items if i['id'] == xid)
    g = grams(e['paras'][para]); us = [u for u in ORDER if any(q['vol'] == vol and q['printed'] == pg for q in SEC[u]['pages'])]
    u = max(us, key=lambda u: len(g & UGN[u]))
    assert u != it['unit'] and len(g & UGN[u]) >= 5, (xid, u, len(g & UGN[u]))
    it['statement'] += ' Its last paragraph, %s, answers to %s (vol. %s, p. %s), the page Lobban\'s essay gives for it (his %s).' % (what, u, vol, pg, where)
    e['essayUnit'] = u

# 1767 extracts: the leaf of the film with the first words
F67 = 'bim_eighteenth-century_principles-of-equity_kames-henry-home-lord_1767'
fx = open(os.path.join(D, 'ia', F67 + '_djvu.xml'), encoding='utf-8', errors='replace').read()
LEAVES = []
for p in re.findall(r'<OBJECT.*?</OBJECT>', fx, re.S):
    w = re.findall(r'[a-z]+', html.unescape(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))).lower().replace('ſ', 's').replace('s', 'f'))
    LEAVES.append({(w[k], w[k + 1]) for k in range(len(w) - 1)})
for e in EX:
    if e['edition'] != '1767': continue
    w = re.findall(r'[a-z]+', e['paras'][0].lower().replace('s', 'f'))[:60]
    pr = {(w[k], w[k + 1]) for k in range(len(w) - 1)}
    sc = [(len(pr & L) / max(1, len(pr)), k) for k, L in enumerate(LEAVES)]
    best = max(sc); e['leaf'] = best[1] if best[0] >= 0.3 else None; e['leafScore'] = round(best[0], 2)

out = {'extracts': EX, 'items': items}
json.dump(out, open(os.path.join(D, 'variants.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(EX), 'extracts', collections.Counter(e['edition'] for e in EX), len(items), 'items')
for e in EX:
    print(e['id'], e['label'], e['refs'], '->', e['items'], e.get('resolved', ''), e.get('bestUnit', ''), e.get('shared', ''), e.get('leaf', ''), e.get('leafScore', ''), e.get('essayUnit', ''))
for i in items:
    if i.get('pageRefs'): print(i['id'], i['unit'], re.findall(r'[^.;]*here[^.;]*', i['statement']))
