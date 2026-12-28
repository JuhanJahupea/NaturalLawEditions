# ken_align.py: the English layer of Pufendorf's De jure naturae et gentium (editions/pufendorf-de-jure-naturae-1688) from
# Kennett's translation, The Law of Nature and Nations, 5th edition, London 1749, with Barbeyrac's notes (the text Liberty Fund
# announced): the units of provenance/english_kennett.json (ken_data.py) aligned with the Latin units of text.json, written to
# layers/english.json. Run with python3 -I; it keeps the flags of a unit whose English, Latin spans and groups are unchanged.
#  - Units: the English §§ go with the Latin §§ of the same book, chapter and number (both print the § numbers; the English
#    lacks the numeral VIII in IV.12, and ken_data.py cuts its § VII where the Latin § 8 begins). Book and chapter headings go
#    with the Latin headings; Kennett's chapter CONTENTS follow the chapter title in the heading unit as English with no Latin
#    (the Latin edition prints its summary items as side titles of the §§). Tit: the title page of the translation (1749).
#  - No English: Praef2 and Praef1 (Pufendorf's prefaces; the 1749 print has Kennett's own preface, kept in
#    work/djng_en/kennett_front.json with the dedication, the advertisement and Barbeyrac's prefatory discourse) and Index.
#  - Sentences aligned by length within each unit (praedae_align.align, Gale-Church costs), with anchors as in jfd_en_align.py:
#    a group gains for each number (Roman figures read as numbers) and each word stem (first five letters of a word of six or
#    more) that its Latin and English share. C, the English characters per Latin character, is fixed (all §§, first run).
#  - VI.2: the 1749 print follows Barbeyrac's order; ken_data.py puts its §§ X, XI, XII with the Latin §§ 11, 12, 10.
#  - Flags: a unit whose English, Latin spans and groups are unchanged keeps its flags. In a unit where one of them changed (a
#    fresh split of a Latin text the slips corrected, a note call corrected in the English) each flag whose Latin phrase stands in
#    one group and whose English phrase stands in that group or the group before or after it is kept, with the index of that
#    group (carry); the others are dropped and listed. A unit whose English was paired anew (REPAIRED) loses its flags: they are
#    read again. The description keeps what the old layer's description says after "flags: translation problems." (the readings
#    of the flags).
#  - sents: the English sentences; note calls stay as printed, [a] (the author's references) and [1] (Barbeyrac's notes);
#    <N> is a page break of the 1749 print. notes: the notes of the unit in the order of their calls, each "[mark] Pufendorf: ..."
#    or "[mark] Barbeyrac: ..." (a § label of Barbeyrac's in brackets after his name).
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from praedae_align import align, tidy, la_sentences, en_sentences
from ken_common import EDDIR, ED
C = 1.1538
W = 1.5
SOURCE = ("Samuel Pufendorf, Of the Law of Nature and Nations, translated by Basil Kennett: The Law of Nature and Nations, the fifth "
          "edition, carefully corrected (London: J. and J. Bonwicke and others, 1749), the text Liberty Fund announced. Books V and "
          "VIII were translated by the Reverend Mr. Percivale (Book V) and the Reverend Mr. Itchiner (Book VIII), as Kennett's "
          "preface says. With M. Barbeyrac's notes, translated from his fourth edition (the translator is not named; J. Barrow "
          "says he added them). Transcribed from the ECCO film on archive.org (bim_eighteenth-century_the-law-of-nature-and-na_"
          "pufendorf-samuel-freih_1749), every page read twice. Kennett's preface, Barrow's dedication, the advertisement and "
          "Barbeyrac's prefatory discourse (Carew's English) are left out; Pufendorf's prefaces have no English in this print.")
DESCRIPTION = ("page: page of the 1749 print where the English unit starts (the last figure printed: 232[240] is 240). sents: English "
               "sentences; <N>: a page break of the 1749 print; [a], [b]: calls of the author's references, [1], [2]: calls of "
               "Barbeyrac's notes, as printed. notes: the unit's notes in the order of their calls, each marked Pufendorf (the "
               "references and quotations above the rule, which the print calls the author's) or Barbeyrac (below the rule). In a "
               "chapter heading the chapter's CONTENTS follow the title, with no Latin. fr: spans of the Latin sentences in the unit "
               "text. align: groups [[Latin sentence indices], [English sentence indices]], by sentence length with shared numbers "
               "and word stems as anchors. In VI.2 the 1749 print follows Barbeyrac's order: its §§ X, XI and XII stand with the Latin "
               "§§ 11, 12 and 10 they translate. flags: translation problems.")
TAIL = 'flags: translation problems.'

ROMAN = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
ROMAN_RX = re.compile(r'(?:C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})')
def roman(s):
    v = 0
    for i, c in enumerate(s):
        x = ROMAN[c]; v += -x if i + 1 < len(s) and ROMAN[s[i + 1]] > x else x
    return v
def bare(t): return re.sub(r'<\d+>|\[[^\]]{1,4}\]', '', t)
def numbers(t):
    t = bare(t)
    out = {int(x) for x in re.findall(r'(?<!\d)(\d{1,3})(?!\d)', t)}
    out |= {roman(x) for x in re.findall(r'\b([IVXLC]{1,7})\.', t) if ROMAN_RX.fullmatch(x)}
    return {('n', n) for n in out if n > 1}
def stems(t):
    out = set()
    for w in re.findall(r'[A-Za-zÆæŒœ]+', bare(t)):
        w = w.lower().replace('æ', 'ae').replace('œ', 'oe').replace('j', 'i').replace('v', 'u').replace('y', 'i')
        if len(w) >= 6: out.add(('s', w[:5]))
    return out

def note_string(n):
    """a note as the layer gives it: "[a] Pufendorf: ..." or "[1] Barbeyrac (§.V.): ..." """
    lab = '[%s] %s' % (n['mark'], n['by'])
    if n.get('sect'): lab += ' (%s)' % n['sect']
    return lab + ': ' + n['text']

def ensents(text):
    """English sentences of a unit: paragraphs on lines; note calls masked for the splitter (a call after a full stop)"""
    S = []
    for para in text.split('\n'):
        masked = re.sub(r'\[[^\]]{1,4}\]', lambda m: ' ' * len(m.group(0)), para)
        sp = [list(x) for x in en_sentences(masked)]
        for k, (x, y) in enumerate(sp):   # a call after a full stop goes with the sentence before it
            nx = sp[k + 1][0] if k + 1 < len(sp) else len(para)
            m = re.match(r'(?:\s*\[[^\]]{1,4}\])+', para[y:nx])
            if m: sp[k][1] = y + m.end()
            if k + 1 < len(sp) and sp[k][1] > sp[k + 1][0]: sp[k + 1][0] = sp[k][1]
        for x, y in sp:
            s = para[x:y].strip()
            if s: S.append(s)
        assert re.sub(r'\s', '', ''.join(para[x:y] for x, y in sp)) == re.sub(r'\s', '', para), para[:80]
    return S

REPAIRED = {'VI.2.10', 'VI.2.11', 'VI.2.12'}   # units whose English was paired anew (ken_data.ORDER): their old flags are dropped

def carry(o, rec, text, st, log):
    """the flags of the old unit o placed on the groups of the new unit rec: the group whose Latin holds the flag's Latin phrase,
    with its English phrase in that group or the group before or after; flags that find none are dropped (listed in log)"""
    la = [' '.join(text[a:b] for a, b in (rec['fr'][i] for i in g[0])) for g in rec['align']]
    en = [' '.join(rec['sents'][j] for j in g[1]) for g in rec['align']]
    out = []
    for f in o['flags']:
        fr, e = (f.get('fr') or '').strip(), (f.get('en') or '').strip()
        ks = [k for k in range(len(la)) if (fr and fr in la[k]) or (not fr and e and e in en[k])]
        ks = [k for k in ks if not e or any(e in en[x] for x in (k - 1, k, k + 1) if 0 <= x < len(en))]
        if not ks: log.append((f, 'no group holds its phrases')); st['flags dropped (phrases not found)'] += 1; continue
        k = min(ks, key=lambda x: (not (e and e in en[x]), abs(x - f['k'])))
        g = dict(f); g['k'] = k; out.append(g); st['flags carried to the new groups'] += 1
    return out

def build_layer(T, EN, old=None, stats=None, log=None):
    st = stats if stats is not None else collections.Counter()
    E = {u['id']: u for u in EN['units']}
    layer = collections.OrderedDict()
    for tu in T['units']:
        uid = tu['id']; e = E.get(uid)
        if not e: continue
        F = la_sentences(tu['text'])
        S = ensents(e['text'])
        Ft = [tu['text'][a:b] for a, b in F]
        FA = [numbers(x) | stems(x) for x in Ft]; EA = [numbers(x) | stems(x) for x in S]
        g = tidy(align([b - a for a, b in F], [len(bare(s)) for s in S], C, FA=FA, EA=EA, W=W)) if F and S else (
            [[list(range(len(F))), list(range(len(S)))]] if F or S else [])
        if e.get('contents'):
            k0 = len(S); S += e['contents']; g.append([[], list(range(k0, len(S)))]); st['contents'] += len(e['contents'])
        assert sorted(i for x in g for i in x[0]) == list(range(len(F))) and sorted(j for x in g for j in x[1]) == list(range(len(S))), uid
        rec = {'page': e['page'], 'sents': S, 'notes': [note_string(n) for n in e['notes']], 'fr': [[a, b] for a, b in F], 'align': g, 'flags': []}
        o = (old or {}).get(uid)
        if o and o.get('flags') and o['sents'] == rec['sents'] and o['fr'] == rec['fr'] and o['align'] == rec['align']:
            rec['flags'] = o['flags']; st['flags kept'] += len(o['flags'])
        elif o and o.get('flags') and uid not in REPAIRED:
            rec['flags'] = carry(o, rec, tu['text'], st, log if log is not None else []); st['units realigned'] += 1
        elif o and o.get('flags'): st['flags dropped (English paired anew)'] += len(o['flags'])
        layer[uid] = rec
        st['units'] += 1; st['groups'] += len(g); st['1-1'] += sum(1 for a, b in g if len(a) == 1 and len(b) == 1)
        st['la sents'] += len(F); st['en sents'] += len(S); st['notes'] += len(rec['notes'])
    return {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation', 'source': SOURCE,
            'description': DESCRIPTION, 'units': layer}

def ratio(T, EN):
    E = {u['id']: u for u in EN['units']}; a = b = 0
    for tu in T['units']:
        e = E.get(tu['id'])
        if e and tu.get('kind') == 'section':
            a += sum(len(bare(s)) for s in ensents(e['text'])); b += sum(y - x for x, y in la_sentences(tu['text']))
    return a / b

if __name__ == '__main__':
    T = json.load(open(os.path.join(EDDIR, 'text.json')))
    EN = json.load(open(os.path.join(EDDIR, 'provenance', 'english_kennett.json')))
    if '--ratio' in sys.argv: print('C = %.4f' % ratio(T, EN)); sys.exit()
    fn = os.path.join(EDDIR, 'layers', 'english.json')
    old = json.load(open(fn))['units'] if os.path.exists(fn) else None
    st = collections.Counter(); log = []; L = build_layer(T, EN, old, st, log)
    od = json.load(open(fn)).get('description', '') if os.path.exists(fn) else ''
    if TAIL in od: L['description'] = DESCRIPTION + od.split(TAIL, 1)[1]
    for f, why in log: print('flag dropped:', why, json.dumps(f, ensure_ascii=False)[:200])
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    with open(fn, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
    print(dict(st))
    print('Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in L['units']])
