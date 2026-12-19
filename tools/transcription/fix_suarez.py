# fix_suarez.py [--write] [--after]: rule fixes to the page files of Suárez (work/tr/LEG12, DFI13, TRV21;
# TRANSCRIBE_PROMPT_SUAREZ.md), run before the second reading and again after it (apply_check_praedae.py) with --after:
#  - the slips the first readers reported and could not mend (each file is written once): FIXES below, applied where the
#    old text still stands;
#  - Cyrillic letters typed for Latin ones (о с е а р х у) made Latin; a dotless ı made i; soft hyphens out;
#  - signs the rules do not use: a macron for the abbreviation bar (ā ē ī ō ū) becomes the combining tilde; "ĉ" and "ć" (some
#    readers' mark for the ct ligature) become c; "ß" (the ſs ligature) becomes ſs; a raised ⁹ becomes ꝰ;
#  - a round s before a long s ("posſe") and in "post-" at a word start ("posterior") made long: the print has "poſſe",
#    "poſterior" (the base's OCR reads "pofte" 463 times, "poste" 3 times); "Syluester" made "Sylueſter" (TRV21 511, 512);
#  - a space before , ; : . taken out (the rules ask for none); with --after, a space set after , ; : where a letter follows
#    ("eſt,cum": the rules ask for one; after the second reading, whose corrections name lines as they stood); and in the
#    Coimbra prints (LEG12, DFI13) ſſ before i made ſs: they set "poſsit", "neceſsitas" (the base OCR: "pofsi" 1186 times,
#    "poffi" 10 in LEG12; 487 and 17 in DFI13), the first readers often wrote ſſ; the Lyon print (TRV21) sets ſſ (456, 52);
#    a space after a full stop between a word and a capital ("lis.Ita"; not after an initial, "D.Thom."); a ç that some
#    readers wrote for ę at a word end ("aliç", "malitiç") made ę, and inside a word ("diçendum") made c, except the print's
#    own "Mendoça" and "Epiſçopum" (LEG12 6, 10);
#  - the catchword copied as the last body line: where the last line is one word and the next leaf's first body line opens
#    with it, the line goes, and the word becomes the catch if the catch is empty;
#  - TRV21: the direction line at the foot of a signed leaf ("Franc.Suarez de fide,ſpe & charitate.") goes from the body to
#    "foot";
#  - margin sub-numbers inside a paragraph that a reader set as <<§ n>> (SUBNUM) made side notes;
#  - NFC. Prints the counts.
import os, sys, json, glob, re, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
write = '--write' in sys.argv
C = collections.Counter(); missed = []
CYR = str.maketrans('асеорхуАСЕОРХ', 'aceopxyACEOPX')
FIXES = [  # (vol, scan, zone, old, new)
    ('LEG12', 195, 'body', 'posſint', 'poſsint'),
    ('LEG12', 162, 'body', 'fa\nĉto contra', 'fa-\ncto contra'),
    ('LEG12', 32, 'body', 'posita', 'poſita'),
    ('LEG12', 182, 'body', 'ętcr', 'ęter'),
    ('LEG12', 182, 'body', 'grauius pręcep-', 'grauius prę-'),
    ('LEG12', 183, 'body', 'prouenientc', 'proueniente'),
    ('LEG12', 187, 'body', 'nã in pręcepto\ncepto', 'nã in prę\ncepto'),
    ('LEG12', 35, 'body', 'Aduueniens', 'Adueniens'),
    ('LEG12', 78, 'margin', 'subditos', 'ſubditos'),
    ('LEG12', 92, 'margin', 'perti neat', 'pertineat'),
    ('LEG12', 92, 'margin', 'per tineat', 'pertineat'),
    ('LEG12', 112, 'body', 'ętherna', 'ęterna'),
    ('LEG12', 153, 'head', 'ætern a', 'æterna'),
    ('LEG12', 684, 'body', 'ſingorũ', 'ſingulorũ'),
    ('LEG12', 808, 'body', 'ſenteritiã', 'ſententiã'),
    ('LEG12', 809, 'body', 'reſponẽ-', 'reſpondẽ-'),
    ('LEG12', 802, 'body', 'actiones sacrę', 'actiones ſacrę'),
    ('LEG12', 834, 'body', 'Poſteriori', 'poſteriori'),
    ('LEG12', 831, 'margin', 'Deciuſ.', 'Decius.'),
    ('LEG12', 861, 'body', '\niſi in ſimili occaſione', '\nniſi in ſimili occaſione'),
    ('LEG12', 852, 'margin', 'valet interpretari. Iſidor.', 'valet interpretari.'),
    ('DFI13', 355, 'body', 'illudnon', 'illud non'),
    ('DFI13', 735, 'body', 'propriiſſimum', 'propriiſsimum'),
    ('TRV21', 315, 'body', 'propríj', 'proprij'),
    ('TRV21', 503, 'body', 'Præklati', 'Prælati'),
    ('TRV21', 503, 'body', 'habeturqúe', 'habeturque'),
    ('TRV21', 315, 'body', 'ponſſe', 'poſſe'),
]
SUBNUM = [('LEG12', 867, ('1', '2'))]  # margin sub-numbers "1." "2." inside a paragraph, set by the reader as <<§ n>>
def subnum(p, ns):
    L = p['body'].split('\n'); out = []; marg = p.get('margin', [])
    for l in L:
        m = re.fullmatch(r'<<§ (\d+)>>', l)
        if m and m.group(1) in ns:
            k = len(out)
            for x in marg:
                if int(x['line']) > k: x['line'] = int(x['line']) - 1
            marg.append({'line': k + 1, 'text': m.group(1) + '.'}); C['sub-number'] += 1; continue
        out.append(l)
    p['body'] = '\n'.join(out); p['margin'] = sorted(marg, key=lambda x: int(x['line']))
MAC = {'ā': 'a', 'ē': 'e', 'ī': 'i', 'ō': 'o', 'ū': 'u', 'Ā': 'A', 'Ē': 'E', 'Ī': 'I', 'Ō': 'O', 'Ū': 'U'}
def rules(t):
    n = sum(1 for ch in t if '\u0400' <= ch <= '\u04ff'); t = t.translate(CYR); C['cyrillic'] += n
    t = unicodedata.normalize('NFC', unicodedata.normalize('NFD', t).replace('\u0304', '\u0303'))
    for a, b in MAC.items(): C['macron'] += t.count(a); t = t.replace(a, b + '\u0303')
    for a, b in (('ĉ', 'c'), ('ć', 'c'), ('ß', 'ſs'), ('⁹', 'ꝰ'), ('ı', 'i'), ('\u00ad', '')):
        C[a] += t.count(a); t = t.replace(a, b)
    k = t.count('sſ'); t = t.replace('sſ', 'ſſ'); C['sſ'] += k
    k = t.count('Syluester'); t = t.replace('Syluester', 'Sylueſter'); C['Sylueſter'] += k
    t, k = re.subn(r'\b([Pp])os(?=t)', r'\1oſ', t); C['post'] += k
    t, k = re.subn(r'[ \t]+([,;:.])', r'\1', t); C['space before point'] += k
    if '--after' in sys.argv:
        t, k = re.subn(r'([,;:])(?=[^\W\d_])', r'\1 ', t); C['space after point'] += k
        t, k = re.subn(r'(?<=[a-zſæœęàèìòùáéíóú]{2})\.(?=[A-ZÆŒ])', '. ', t); C['space after full stop'] += k
        t = unicodedata.normalize('NFC', t)
        t, k = re.subn(r'(?<!Mendo)(?<!Epiſ)ç(?=[^\W\d_])', 'c', t); C['ç inside a word'] += k
        t, k = re.subn(r'(?<=n)ç\b', 'c', t); C['ç inside a word'] += k
        t, k = re.subn(r'(?<=[^\W\d_])ç\b', 'ę', t); C['ç for ę'] += k
        if VOL[0] in ('LEG12', 'DFI13'): t, k = re.subn(r'ſſ(?=[iíìîĩ])', 'ſs', unicodedata.normalize('NFC', t)); C['ſs before i'] += k
    return unicodedata.normalize('NFC', t)
def first_line(p):
    for l in p.get('body', '').split('\n'):
        if l.strip() and not l.startswith('<<'): return l.strip()
    return ''
VOL = ['']
for vol in ('LEG12', 'DFI13', 'TRV21'):
    VOL[0] = vol
    files = sorted(glob.glob(WORK + '/tr/%s/s*.json' % vol)); P = {int(f[-9:-5]): json.load(open(f)) for f in files}
    old = {s: json.dumps(p, ensure_ascii=False) for s, p in P.items()}
    for v, s, z, a, b in FIXES:
        if v != vol or s not in P: continue
        p = P[s]; a, b = unicodedata.normalize('NFC', a), unicodedata.normalize('NFC', b)
        for m in p.get('margin', []): m['text'] = unicodedata.normalize('NFC', m['text'])
        if isinstance(p.get(z), str): p[z] = unicodedata.normalize('NFC', p[z])
        if z == 'margin':
            hit = [m for m in p.get('margin', []) if a in m['text']]
            for m in hit: m['text'] = m['text'].replace(a, b, 1)
        elif a in p.get(z, ''): p[z] = p[z].replace(a, b, 1); hit = [1]
        else: hit = []
        C['reported'] += len(hit)
        if not hit: missed.append((vol, s, a))
    for v, s, ns in SUBNUM:
        if v == vol and s in P: subnum(P[s], ns)
    for s, p in P.items():
        for z in ('body', 'head', 'catch'):
            if isinstance(p.get(z), str): p[z] = rules(p[z])
        for m in p.get('margin', []): m['text'] = rules(m['text'])
        if vol == 'TRV21':
            L = p['body'].split('\n'); D = [l for l in L if re.match(r'^(<i>)?Franc\. ?Suarez', l)]
            if D: p['body'] = '\n'.join(l for l in L if l not in D); p['foot'] = re.sub(r'</?i>', '', D[0]); C['direction line'] += 1
        if s + 1 in P:
            L = p['body'].rstrip('\n').split('\n'); w = L[-1].strip(); nx = first_line(P[s + 1])
            if w and ' ' not in w and len(w) <= 14 and nx.startswith(w.rstrip('-')) and len(L) > 3:
                L.pop(); p['body'] = '\n'.join(L); C['catch in body'] += 1
                if not p.get('catch'): p['catch'] = w; C['catch set'] += 1
                print('  catch', vol, s, repr(w), '->', repr(nx[:30]))
    for s, p in P.items():
        if write and json.dumps(p, ensure_ascii=False) != old[s]:
            json.dump(p, open(WORK + '/tr/%s/s%04d.json' % (vol, s), 'w', encoding='utf-8'), ensure_ascii=False)
print(dict(C), 'not found', missed)
