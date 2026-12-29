# fix_hei38.py [--write]: corrections to the page files of Heineccius, Elementa iuris naturae et gentium (Halle 1738;
# work/tr/HEI38, and HEI38N for pp. 190-191 from the Naples copy). Without --write it lists them. A correction already made is skipped.
#  - § markers: where the reader's number breaks the sequence of the book and the value of the printed numeral on the next
#    line continues it, the numeral's value ("§. LXXXXVII." is 97: the readers misvalued some long additive numerals).
#    Other breaks are listed, not changed.
#  - Greek: a final sigma inside a word is the στ ligature ("ἀποςραφῆναι" → "ἀποστραφῆναι").
#  - "sſ" for "ſſ"; a Latin s for a final sigma after a Greek letter; Cyrillic look-alike letters (о а е с р) in Latin words.
#  - Leaves the Getty scan holds twice (REPEAT): the second scan gets repeat_of and is not read.
#  - FIXES: single corrections, each with its reason.
import os, re, sys, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
WRITE = '--write' in sys.argv
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500}
def rom(s): return sum(ROM[c] * (-1 if i + 1 < len(s) and ROM[s[i + 1]] > ROM[c] else 1) for i, c in enumerate(s))
CYR = str.maketrans('оаеср', 'oaecp')
REPEAT = {234: 232, 235: 233}   # pp. 198-199 scanned twice
FIXES = [   # (scan, field, old, new, why)
    (9, 'body', '<<DEDICATIO>>\n<i>SERENISSIME', '<i>SERENISSIME', 'the dedication opens on scan 7 (the address); the letter continues it'),
    (335, 'body', '<<§ 364>>\n§. CCCLXIIII.', '<<§ 363>>\n§. CCCLXIIII.', 'the next § (scan 336) is CCCLXIIII; this is 363 (English section ccclxiii)'),
    (('HEI38N', 224), 'body', 'δ[?][?], εὐσεβεστάτης,', 'δρα, εὐσεβεστάτους,', 'image read (Scymnus: σφόδρα εὐσεβεστάτους)'),
    (('HEI38N', 224), 'body', 'tradit lam-', 'tradit Iam-', 'image read (Iamblich.)'),
    (308, 'body', '<<§ 333>>\n§. CCCXXXIII.', '<<§ 334>>\n§. CCCXXXIII.', 'print repeats CCCXXXIII; the § is 334 (English section cccxxxiv)'),
    # J16 (2026-12-29): the marks of doubt and the Greek the glosses called corrupt, read by Claude Opus on crops of the Getty and
    # Naples copies (tools/transcription/hei_crops.py, GREEK_DOUBT_PROMPT_HEI.md). Misprints of the print stay as printed.
    (37, 'body', '[?]ius durationem', 'eius durationem', 'image read: the e is lost in the gutter of the Getty copy; Naples "eius"'),
    (147, 'body', 'ſaeuiu[...]on cum', 'ſaeuiunt: non cum', 'image read: an ink blot in the Getty copy; Naples clean'),
    (147, 'body', 'ſibi i[...]nt manus', 'ſibi inferunt manus', 'image read: an ink blot in the Getty copy; Naples clean'),
    (198, 'body', '[Hebrew] <i>Tom. IIII.', 'שבועות <i>Tom. IIII.', 'image read: the tractate Shevuot; at this resolution the print could also be שבעות'),
    (313, 'body', 'Iliad. [η?]. v. 482.', 'Iliad. η. v. 482.', 'image read: an italic η in both copies'),
    (418, 'body', 'con[?]eniant', 'conueniant', 'image read: an ink blot in the Getty copy; Naples "conueniant"'),
    (111, 'body', 'πεϱίστασιν', 'περίστασιν', 'the curly rho of the print is ρ, not the symbol ϱ (U+03F1)'),
    (125, 'body', 'Οὐδ᾽ ἃς γε', 'Οὐδ᾽ ἅς γε', 'image read: the print has an acute (ἅς, itself a misprint for ὅς)'),
    (125, 'body', 'Ἀλλ᾽ ὃς, τις ἄδολον γνησίαν τ᾽ ἔχων Φύσιν', 'Ἀλλ᾽ ὅς, τις ἄδολον γνησίαν τ᾽ ἔχων φύσιν', 'image read: acute on ὅς; the tall φ is lower case'),
    (225, 'body', 'ſimul vocat τὰς σφό-\nδρα,', 'ſimul vocat τοὺς σφό-', 'image read: τȣ̀ς is τοὺς; "δρα," below the last line is the catchword (Naples p. 190 begins "δρα, εὐσεβεστάτους")'),
    (225, 'catch', '', 'δρα,', 'the catchword of p. 189, taken into the body by the transcription'),
    (241, 'body', 'θρύλητον,', 'θρύλλητον,', 'image read: the λλ ligature, both copies'),
    (331, 'body', 'πρεοτιμήσεως', 'προτιμήσεως', 'image read: the curly rho was read as ρε; the print is sound'),
    (509, 'body', 'Ὅιος Ὀδυσσεὺς', 'Ὁ͂ιος Ὀδυσσεὺς', 'image read: rough breathing and circumflex on the capital (οἷος)'),
]
# keys (vol, scan); the Naples pp. 190-191 (HEI38N 224-225) stand after Getty scan 225 in the order of the § sequence
P = {(v, int(os.path.basename(f)[1:5])): json.load(open(f)) for v in ('HEI38', 'HEI38N') for f in sorted(glob.glob(WORK + '/tr/%s/s*.json' % v))}
ORDER = [k for k in P if k[0] == 'HEI38' and k[1] <= 225] + [k for k in P if k[0] == 'HEI38N'] + [k for k in P if k[0] == 'HEI38' and k[1] > 225]
counts = collections.Counter(); log = []; changed = set()
prev = 0
for key in ORDER:
    p = P[key]; s = key[1] if key[0] == 'HEI38' else key
    b0 = p.get('body', ''); L = b0.split('\n')
    if p.get('repeat_of') or s in REPEAT: continue
    for i, ln in enumerate(L[:-1]):
        if ln.startswith('<<LIBER'): prev = 0
        m = re.match(r'<<§ (\d+)>>$', ln.strip()); r = re.match(r'§\.?\s*([IVXLCDG]+)\s*\.?', L[i + 1].strip().replace(' ', ''))
        if not m: continue
        n = int(m.group(1)); v = rom(r.group(1).replace('G', 'C')) if r else None
        if n == prev and i == 0: continue   # a § printed again at the top of a page
        if n != prev + 1 and v == prev + 1: L[i] = '<<§ %d>>' % v; counts['§ marker'] += 1; log.append((s, '§', n, '->', v)); n = v
        elif n != prev + 1: log.append((s, '§ out of sequence', prev, n, 'numeral', v))
        prev = n
    b = '\n'.join(L)
    b = re.sub(r'ς(?=[α-ωἀ-῾])', 'στ', b)
    b = b.replace('sſ', 'ſſ')
    b = re.sub(r'(?<=[α-ωά-ώἀ-῾])s\b', 'ς', b)   # a Latin s for final sigma
    b = b.translate(CYR)   # Cyrillic look-alikes in Latin words
    if b != b0:
        counts['Greek στ'] += len(re.findall(r'ς(?=[α-ωἀ-῾])', b0)); counts['sſ'] += b0.count('sſ')
        counts['final s'] += len(re.findall(r'(?<=[α-ωά-ώἀ-῾])s\b', b0)); counts['Cyrillic'] += len(re.findall('[оаеср]', b0))
        p['body'] = b; changed.add(key)
for s, o in REPEAT.items():
    k = ('HEI38', s)
    if k in P and P[k].get('repeat_of') != o: P[k]['repeat_of'] = o; changed.add(k); counts['repeat'] += 1
for scan, field, old, new, why in FIXES:
    key = scan if isinstance(scan, tuple) else ('HEI38', scan); p = P[key]; v = p.get(field, '')
    if old not in v or (old in new and new in v): log.append((scan, 'skip', repr(old)[:40])); continue
    p[field] = v.replace(old, new, 1); changed.add(key); counts['single'] += 1; log.append((scan, why[:80], repr(old)[:40], '->', repr(new)[:40]))
for x in log: print(*x)
print(dict(counts), len(changed), 'pages changed', '' if WRITE else '(not written)')
if WRITE:
    for v, s in changed: json.dump(P[(v, s)], open(WORK + '/tr/%s/s%04d.json' % (v, s), 'w'), ensure_ascii=False)
