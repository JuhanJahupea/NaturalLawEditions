# jfd_en_align.py: the English layer of Pufendorf's Jus feciale divinum (1695) from Theophilus Dorrington's translation, The
# Divine Feudal Law (London 1703), as Liberty Fund prints it (ed. Simone Zurbuchen, 2002): Dorrington's units in
# editions/pufendorf-jus-feciale-1695/provenance/english_dorrington.json (tools/transcription/jfd_english.py).
# Called by tools/convert_pufendorf_jus_feciale_1695.py (build_layer); run alone it prints the alignment counts:
#   python3 tools/transcription/jfd_en_align.py
#  - Units: Dorrington's §§ go with the Latin §§ of the same number (S.1 ... S.94); his § 13 is cut at the labels of the union
#    formula as the Latin is (S.13, F.1 ... F.24); his Epitomy goes with the Epitome, entry by entry (94 entries; the Latin entries
#    are cut at their printed numbers 2. ... 94.).
#  - Without English: Tit (Dorrington's title page is his own: The Divine Feudal Law, by Samuel Baron Pufendorf, translated by
#    Theophilus Dorrington, London 1703; it has no motto) and Lect (the heirs' address; Dorrington prints his own Advertisement in
#    its place, which retells its first sentences).
#  - The English sentences carry the page breaks of the 1703 print as <N>. page: the 1703 page where the unit starts ("unpaged"
#    for the Epitomy, which the print does not number).
#  - notes: Dorrington's side notes (the § summaries), in order.
#  - Sentences aligned by length (praedae_align.align, Gale-Church costs), one unit at a time, with anchors: a group gains for each
#    number (Roman figures in the Latin read as numbers) and each word stem (first five letters of a word of six or more) that its
#    Latin and English share. C, the English characters per Latin character, is fixed (all §§ and formula units when the layer
#    was first aligned), so that a change to one unit's English does not move the alignment, and the flags, of the others.
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from praedae_align import align, tidy, la_sentences, en_sentences
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'pufendorf-jus-feciale-1695'
C = 1.2111
W = 1.5
SOURCE = ("Samuel Pufendorf, The Divine Feudal Law: Or, Covenants with Mankind, Represented, translated by Theophilus Dorrington "
          "(London: John Wyat, 1703), the text Liberty Fund prints: ed. Simone Zurbuchen (Indianapolis: Liberty Fund, 2002), Online "
          "Library of Liberty XML (title 177). Zurbuchen's introduction and notes and Liberty Fund's page numbers are left out; slips of "
          "the XML are set right on the 1703 print (ECCO film, archive.org bim_eighteenth-century_the-divine-feudal-law-o_pufendorf-"
          "samuel-freih_1703; tools/transcription/jfd_english.py, FIX). page: the page of the 1703 print where the English unit starts; "
          "<N> in a sentence: a page break of the 1703 print (placed from an OCR of the film, tools/transcription/jfd_qc.py). Notes: "
          "Dorrington's side notes. Dorrington's title page and his Advertisement are left out; the heirs' address to the reader "
          "has no English.")
DESCRIPTION = ('page: page of the 1703 print where the English unit starts. sents: English sentences. notes: side notes. fr: spans of '
               'the Latin sentences in the unit text (for the Epitome, its entries). align: groups [[Latin sentence indices], [English '
               'sentence indices]], by sentence length with shared numbers and word stems as anchors. flags: translation problems.')

ROMAN = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
ROMAN_RX = re.compile(r'(?:C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})')
def roman(s):
    v = 0
    for i, c in enumerate(s):
        x = ROMAN[c]; v += -x if i + 1 < len(s) and ROMAN[s[i + 1]] > x else x
    return v
def numbers(t, la):
    out = {int(x) for x in re.findall(r'(?<!\d)(\d{1,3})(?!\d)', t)}
    if la: out |= {roman(x) for x in re.findall(r'\b([IVXLC]{1,7})\.', t) if ROMAN_RX.fullmatch(x)}
    return {('n', n) for n in out if n > 1}
def stems(t):
    out = set()
    for w in re.findall(r'[A-Za-zÆæŒœ]+', re.sub(r'<\d+>', '', t)):
        w = w.lower().replace('æ', 'ae').replace('œ', 'oe').replace('j', 'i').replace('v', 'u').replace('y', 'i')
        if len(w) >= 6: out.add(('s', w[:5]))
    return out

def with_pages(u):
    """the unit's English with the 1703 page breaks put in as <N> (before the word where the page begins)"""
    t = u['text']; out = []; k = 0
    for o, lab in sorted(u.get('pages1703', [])):
        out.append(t[k:o]); out.append('<%s>' % lab); k = o
    out.append(t[k:])
    return ''.join(out)

def ensents(t):
    S = []
    for para in t.split('\n'):
        for x, y in en_sentences(para):
            s = para[x:y].strip()
            if s: S.append(s)
    return S

def epit_spans(t):
    """the Latin Epitome cut at its printed numbers 2. ... 94."""
    cuts = [0]; pos = 0
    for n in range(2, 95):
        m = re.compile(r'(?<=[\s;.,:?])%d\. ' % n).search(t, pos)
        assert m, n
        cuts.append(m.start()); pos = m.end()
    spans = []
    for k, a in enumerate(cuts):
        b = cuts[k + 1] if k + 1 < len(cuts) else len(t)
        seg = t[a:b]; b = a + len(seg.rstrip())
        spans.append([a, b])
    return spans

def build_layer(T, EN, old=None, stats=None):
    """T: text.json; EN: english_dorrington.json; old: the units of the current layer (flags are kept where a unit's English,
    Latin spans and groups are unchanged). Returns the layer."""
    st = stats if stats is not None else collections.Counter()
    E = {u['id']: u for u in EN['units']}
    layer = {}
    for tu in T['units']:
        uid = tu['id']; e = E.get(uid)
        if not e: continue
        if uid == 'Epit':
            F = epit_spans(tu['text']); S = list(e['entries'])
            assert len(F) == len(S) == 94
            g = [[[k], [k]] for k in range(94)]
            rec = {'page': 'unpaged', 'sents': S, 'notes': [], 'fr': F, 'align': g, 'flags': []}
        else:
            F = la_sentences(tu['text']); S = ensents(with_pages(e))
            Ft = [tu['text'][a:b] for a, b in F]
            FA = [numbers(x, True) | stems(x) for x in Ft]; EA = [numbers(re.sub(r'<\d+>', '', x), False) | stems(x) for x in S]
            g = tidy(align([b - a for a, b in F], [len(re.sub(r'<\d+>', '', s)) for s in S], C, FA=FA, EA=EA, W=W))
            assert sorted(i for x in g for i in x[0]) == list(range(len(F))) and sorted(j for x in g for j in x[1]) == list(range(len(S))), uid
            p = e.get('page1703')
            rec = {'page': p if p is not None else 'unpaged', 'sents': S, 'notes': [m for o, m in e['margins']],
                   'fr': [[a, b] for a, b in F], 'align': g, 'flags': []}
        o = (old or {}).get(uid)
        if o and o.get('flags') and o['sents'] == rec['sents'] and o['fr'] == rec['fr'] and o['align'] == rec['align']:
            rec['flags'] = o['flags']; st['flags kept'] += len(o['flags'])
        elif o and o.get('flags'): st['flags dropped (unit changed)'] += len(o['flags'])
        layer[uid] = rec
        st['units'] += 1; st['groups'] += len(rec['align']); st['1-1'] += sum(1 for a, b in rec['align'] if len(a) == 1 and len(b) == 1)
        st['la sents'] += len(rec['fr']); st['en sents'] += len(rec['sents']); st['notes'] += len(rec['notes'])
    return {'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation', 'source': SOURCE,
            'description': DESCRIPTION, 'units': layer}

if __name__ == '__main__':
    T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))
    EN = json.load(open(os.path.join(ROOT, 'editions', ED, 'provenance', 'english_dorrington.json')))
    st = collections.Counter(); L = build_layer(T, EN, None, st)
    print(dict(st))
    print('Latin units without English:', [u['id'] for u in T['units'] if u['id'] not in L['units']])
