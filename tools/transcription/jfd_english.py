# jfd_english.py: Theophilus Dorrington's English of Pufendorf's Jus feciale divinum (The Divine Feudal Law, London 1703), from
# Liberty Fund's edition by Simone Zurbuchen (2002), Online Library of Liberty XML (title 177, Pufendorf_0123.xml, from the OLL S3
# bucket, in work/jus_feciale_en/oll/). Writes work/jus_feciale_en/english.json and
# editions/pufendorf-jus-feciale-1695/provenance/english_dorrington.json (the input of the converter's English layer).
# Usage: python3 -I tools/transcription/jfd_english.py
#
# What the XML holds and what this script does with it:
#  - Zurbuchen's introduction, her 78 numbered notes (the note calls in the text and the notes), the selected bibliography and the
#    index: left out. Liberty Fund's page breaks (<pb ed="current">, the pages of the 2002 book): left out of the text; kept apart
#    as pagesLF for reference.
#  - Liberty Fund's section labels ("§2.", and "(§2.)" for the §§ of the union formula in § 13): left out of the text; they give
#    the unit ids. The 1703 print numbers the §§ in Roman figures ("§. II.").
#  - Dorrington's side notes (the § summaries, one a §): kept as margins. Dorrington has no footnotes.
#  - Dorrington's title page and his Advertisement: kept apart (front); the Advertisement is his own address to the reader.
#  - The Epitomy (Dorrington's list of the 94 §§): one entry a line, without Liberty Fund's page column.
#  - The closing "S. D. G." stays with § 94; "F I N I S." is left out.
#  - Italics, small capitals: plain text. Hair spaces out; no-break spaces as spaces. Paragraphs as "\n".
#  - Units: Epit, S.1 ... S.94, and F.1 ... F.24 for the §§ I-XXIV of the union formula that § 13 quotes, with Pufendorf's notes
#    on each (F.24 runs on to the end of § 13, as the Latin unit does). S.13 is the text of § 13 before formula § 1.
#  - FIX: slips of the XML, set right on the 1703 print (work/jus_feciale_en/ia/, the ECCO film on archive.org); see jfd_qc.py.
#  - PAGES: the 1703 page breaks, placed by jfd_qc.py from the film's OCR (work/jus_feciale_en/pages1703.json), as pages1703.
import collections, html, json, os, re, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
D = os.path.join(WORK, 'jus_feciale_en')
X0 = open(os.path.join(D, 'oll', 'Pufendorf_0123.xml'), encoding='ascii').read()
ED = 'pufendorf-jus-feciale-1695'

# ---- FIX: (unit, XML words, 1703 words). Each old string must occur once in the unit's text. Found by jfd_qc.py (cands.tsv:
# the 77 places where the two OCR readings agree against the XML, and 118 single-reading word swaps) and checked on the images
# of the film (leaf in the comment). The 1703 spelling is kept ("lest" for "least"). LF's silent changes of the print's form
# (Bible references "Gen. 50:17." for "Gen. 50. 17.", "§2" for "§. II.", capitals) and its corrections of plain misprints of the
# print (S.77 "the Spirit if God", leaf 300) are left as LF has them. "[All]" (S.83, leaf 336) is Dorrington's own bracket.
FIX = [
    ('S.11', 'the Divine Wisdome thought', 'the Divine Wisdom thought'),          # leaf 53, p. 36
    ('S.11', 'would be the force in what Part', 'would be the same in what Part'),  # leaf 57, p. 40
    ('S.20', 'take it upon them or themselves', 'take it upon them of themselves'),  # leaf 106, p. 89
    ('S.46', 'this Master I think', 'this Matter I think'),                        # leaf 163, p. 146
    ('S.46', 'the Legal Works, bear the Fruits', 'the Legal Works, but the Fruits'),  # leaf 165, p. 148
    ('S.49', 'should be insisted to engage', 'should be invited to engage'),        # leaf 177, p. 158
    ('F.24', 'commonly are, the One or Two', 'commonly are, tho’ One or Two'),     # leaf 92, p. 75
    ('S.91', 'ought least of all', 'ought lest of all'),                           # leaf 370, p. 351
]

# ---- the Epitomy, from the table (x: namespace), before the table is cut out for ElementTree
tw = X0[X0.index('lf0123_table_001'):]; tw = tw[:tw.index('</table-wrap>')]
EPIT = []
for r in re.findall(r'<x:tr>(.*?)</x:tr>', tw, re.S):
    tds = [html.unescape(re.sub(r'<[^>]+>', '', t)).replace('\xa0', ' ').strip() for t in re.findall(r'<x:td>(.*?)</x:td>', r, re.S)]
    if tds[0]: EPIT.append(re.sub(r'\s+', ' ', tds[0]))
assert len(EPIT) == 94 and all(e.startswith('Sect. %d. ' % (k + 1)) for k, e in enumerate(EPIT)), EPIT[:3]

X = re.sub(r'<!DOCTYPE[^>]*>', '', X0)
X = re.sub(r'<table-wrap\b.*?</table-wrap>', '', X, flags=re.S)
ROOT_EL = ET.fromstring(X)
divs = {d.get('id'): d for d in ROOT_EL.iter('div')}

def clean(t):
    return re.sub(r'\s+', ' ', t.replace('\u200a', '').replace('\xa0', ' '))

STATS = collections.Counter()
# ---- tokens: ('s', text), ('P',), ('m', margin), ('lf', LF page), ('sec', n), ('form', n)
def walk(el, out, top=True):
    tag = el.tag
    if tag == 'note':
        if el.get('type') == 'margin': out.append(('m', clean(''.join(el.itertext())).strip()))
        else: STATS['Zurbuchen note left out'] += 1
    elif tag == 'ref' and el.get('type') == 'footnote':
        STATS['note call left out'] += 1
    elif tag == 'pb':
        out.append(('lf', el.get('n')))
    elif tag == 'label':
        t = clean(''.join(el.itertext())).strip()
        m = re.fullmatch(r'§(\d+)\.?', t) or re.fullmatch(r'\(§(\d+)\.\)', t)
        assert m, t
        out.append(('sec' if t.startswith('§') else 'form', int(m.group(1))))
    elif tag in ('div-meta', 'head'):
        pass
    elif tag == 'trailer':
        STATS['FINIS left out'] += 1
    else:
        if tag in ('p', 'closer'): out.append(('P',))
        if el.text: out.append(('s', el.text))
        for c in el: walk(c, out, False)
    if not top and el.tail: out.append(('s', el.tail))

chap = divs['lf0123_div_013']
tokens = []
for c in chap:
    if c.tag in ('head', 'div-meta'): continue
    walk(c, tokens)

# ---- units: a § label opens S.n; a formula label opens F.n
units = collections.OrderedDict(); cur = None
def unit(uid):
    return units.setdefault(uid, {'id': uid, 'parts': [], 'margins': [], 'pagesLF': [], 'paras': []})
for tk in tokens:
    if tk[0] == 'sec': cur = unit('S.%d' % tk[1]); continue
    if tk[0] == 'form': cur = unit('F.%d' % tk[1]); continue
    if cur is None:
        assert tk[0] in ('lf', 'P') or (tk[0] == 's' and not tk[1].strip()), tk; continue
    cur['parts'].append(tk)

def render(u):
    """the unit's text: spaces collapsed, paragraphs as \\n; margins and LF pages at their offsets"""
    out = ''; marg = []; lf = []; paras = []
    for tk in u['parts']:
        if tk[0] == 's':
            t = clean(tk[1])
            if out.endswith((' ', '\n')) or not out: t = t.lstrip()
            out += t
        elif tk[0] == 'P':
            out = out.rstrip(' ')
            if out and not out.endswith('\n'): out += '\n'
        elif tk[0] == 'm': marg.append([len(out), tk[1]])
        elif tk[0] == 'lf': lf.append([len(out), tk[1]])
    # a space before a stop or comma left where a note call stood
    T = out; omap = list(range(len(T) + 1))
    keep = []
    for i, ch in enumerate(T):
        if ch == ' ' and T[i + 1:i + 2] in (',', ';', ':', '.', ')', '?', '!', '\n', ''): STATS['space dropped'] += 1; continue
        keep.append(i)
    new = ''.join(T[i] for i in keep)
    pos = {}; j = 0
    for i in range(len(T) + 1):
        while j < len(keep) and keep[j] < i: j += 1
        pos[i] = j
    lead = len(new) - len(new.lstrip())
    text = new.strip()
    M = lambda o: max(0, min(pos[o] - lead, len(text)))
    return text, [[M(o), m] for o, m in marg], [[M(o), p] for o, p in lf]

out_units = []
# Epit
out_units.append({'id': 'Epit', 'text': '\n'.join(EPIT), 'entries': EPIT, 'margins': [], 'pagesLF': [], 'title': 'An EPITOMY Of the following BOOK.'})
order = ['S.%d' % n for n in range(1, 14)] + ['F.%d' % n for n in range(1, 25)] + ['S.%d' % n for n in range(14, 95)]
assert sorted(units) == sorted(order), set(units) ^ set(order)
for uid in order:
    t, m, lf = render(units[uid])
    out_units.append({'id': uid, 'text': t, 'margins': m, 'pagesLF': lf})

# ---- S.94 ends with "S. D. G." (the closer's signed line); FINIS left out above
u94 = out_units[-1]
assert u94['text'].endswith('S. D. G.'), u94['text'][-40:]

# ---- FIX
done = collections.Counter()
for uid, old, new in FIX:
    u = next(x for x in out_units if x['id'] == uid)
    assert u['text'].count(old) == 1, (uid, old, u['text'].count(old))
    i = u['text'].index(old); d = len(new) - len(old)
    u['text'] = u['text'][:i] + new + u['text'][i + len(old):]
    for k in ('margins', 'pagesLF'):
        u[k] = [[o + d if o > i else o, v] for o, v in u[k]]
    done[uid] += 1
STATS['fixes'] = sum(done.values())

# ---- 1703 page breaks (jfd_qc.py): {unit: [[offset, page], ...]}, offsets in the fixed text, and the 1703 page where each unit starts
PG = os.path.join(D, 'pages1703.json'); PAGES = None
if os.path.exists(PG):
    P = json.load(open(PG))
    PAGES = {k: P.get(k) for k in ('note', 'approx', 'misprints')}
    for u in out_units:
        u['page1703'] = P['start'].get(u['id'])
        u['pages1703'] = P['breaks'].get(u['id'], [])
        STATS['1703 page breaks'] += len(u['pages1703'])

# ---- front matter kept apart: Dorrington's title page and his Advertisement
def paras_of(div):
    ps = []
    for d in div.iter('div'):
        if d.get('type') == 'para':
            ps.append(clean(''.join(d.itertext())).strip())
    return ps
adv = divs['lf0123_div_011']
adv_t = clean(''.join(x for p in adv.iter('p') for x in p.itertext())).strip()
front = {'titlePage': paras_of(divs['lf0123_div_010']),
         'advertisement': {'title': 'Advertisement', 'text': adv_t,
                           'note': "Dorrington's own address to the reader. Its first sentences retell what the heirs' address (Lect) says: "
                                   "the last work, a sudden sickness, the charge to publish it after his death. Not a translation of Lect."}}

out = {'format': 'jfd-english/1',
       'source': "Theophilus Dorrington, The Divine Feudal Law: Or, Covenants with Mankind, Represented (London: John Wyat, 1703), as Liberty "
                 "Fund prints it: Samuel Pufendorf, The Divine Feudal Law, ed. Simone Zurbuchen (Indianapolis 2002). Online Library of "
                 "Liberty XML, title 177 (Pufendorf_0123.xml).",
       'method': open(__file__, encoding='utf-8').read().split('\nimport ')[0].replace('# ', '').replace('#', ''),
       'counts': {'units': len(out_units), 'margins': sum(len(u['margins']) for u in out_units),
                  'chars': sum(len(u['text']) for u in out_units), 'stats': STATS},
       'pages1703': PAGES, 'front': front, 'units': out_units}
json.dump(out, open(os.path.join(D, 'english.json'), 'w'), ensure_ascii=False, indent=1)
ED_OUT = os.path.join(ROOT, 'editions', ED, 'provenance', 'english_dorrington.json')
pv = {k: out[k] for k in ('source', 'method', 'counts', 'pages1703', 'units')}
pv['format'] = 'jfd-english/1'
pv['units'] = [{k: v for k, v in u.items() if k != 'pagesLF'} for u in out_units]
pv['note'] = ("Dorrington's text only, as the converter reads it. Liberty Fund's pages (pagesLF), Dorrington's title page and his "
              "Advertisement are in work/jus_feciale_en/english.json.")
json.dump(pv, open(ED_OUT, 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out['counts'], indent=1))
