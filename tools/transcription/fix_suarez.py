# fix_suarez.py [--write]: rule fixes to the page files of Suárez (work/tr/LEG12, DFI13, TRV21; TRANSCRIBE_PROMPT_SUAREZ.md),
# run before the second reading:
#  - the slips the first readers reported and could not mend (each file is written once): FIXES below, applied where the
#    old text still stands;
#  - Cyrillic letters typed for Latin ones (о с е а р х у) made Latin; a dotless ı made i; soft hyphens out;
#  - signs the rules do not use: a macron for the abbreviation bar (ā ē ī ō ū) becomes the combining tilde; "ĉ" (some readers'
#    mark for the ct ligature) becomes c; "ß" (the ſs ligature) becomes ſs; a raised ⁹ becomes ꝰ;
#  - a round s before a long s ("posſe") and in "post-" at a word start ("posterior") made long: the print has "poſſe",
#    "poſterior" (the base's OCR reads "pofte" 463 times, "poste" 3 times);
#  - a space before , ; : . taken out (the rules ask for none);
#  - the catchword copied as the last body line: where the last line is one word and the next leaf's first body line opens
#    with it, the line goes, and the word becomes the catch if the catch is empty;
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
]
MAC = {'ā': 'a', 'ē': 'e', 'ī': 'i', 'ō': 'o', 'ū': 'u', 'Ā': 'A', 'Ē': 'E', 'Ī': 'I', 'Ō': 'O', 'Ū': 'U'}
def rules(t):
    n = sum(1 for ch in t if '\u0400' <= ch <= '\u04ff'); t = t.translate(CYR); C['cyrillic'] += n
    t = unicodedata.normalize('NFC', unicodedata.normalize('NFD', t).replace('\u0304', '\u0303'))
    for a, b in MAC.items(): C['macron'] += t.count(a); t = t.replace(a, b + '\u0303')
    for a, b in (('ĉ', 'c'), ('ß', 'ſs'), ('⁹', 'ꝰ'), ('ı', 'i'), ('\u00ad', '')):
        C[a] += t.count(a); t = t.replace(a, b)
    k = t.count('sſ'); t = t.replace('sſ', 'ſſ'); C['sſ'] += k
    t, k = re.subn(r'\b([Pp])os(?=t)', r'\1oſ', t); C['post'] += k
    t, k = re.subn(r'[ \t]+([,;:.])', r'\1', t); C['space before point'] += k
    return unicodedata.normalize('NFC', t)
def first_line(p):
    for l in p.get('body', '').split('\n'):
        if l.strip() and not l.startswith('<<'): return l.strip()
    return ''
for vol in ('LEG12', 'DFI13', 'TRV21'):
    files = sorted(glob.glob(WORK + '/tr/%s/s*.json' % vol)); P = {int(f[-9:-5]): json.load(open(f)) for f in files}
    old = {s: json.dumps(p, ensure_ascii=False) for s, p in P.items()}
    for v, s, z, a, b in FIXES:
        if v != vol or s not in P: continue
        p = P[s]
        if z == 'margin':
            hit = [m for m in p.get('margin', []) if a in m['text']]
            for m in hit: m['text'] = m['text'].replace(a, b, 1)
        elif a in p.get(z, ''): p[z] = p[z].replace(a, b, 1); hit = [1]
        else: hit = []
        C['reported'] += len(hit)
        if not hit: missed.append((vol, s, a))
    for s, p in P.items():
        for z in ('body', 'head', 'catch'):
            if isinstance(p.get(z), str): p[z] = rules(p[z])
        for m in p.get('margin', []): m['text'] = rules(m['text'])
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
