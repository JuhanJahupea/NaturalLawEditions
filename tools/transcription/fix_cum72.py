# fix_cum72.py [--write]: corrections to the page files of Cumberland, De legibus naturae (London 1672; work/tr/CUM72, the
# Berkeley copy, and CUM72M, the Prolegomena from the Michigan copy). Without --write it lists them. A correction already made is skipped.
#  - A catchword the reader also set as the last line of the body: the body line goes.
#  - Typing slips: Cyrillic look-alike letters, soft hyphens, stray combining marks, "sſ" for "ſſ", a double space inside a line.
#  - Greek: a final sigma inside a word is the στ ligature ("ςοργήν" → "στοργήν").
#  - FIXES: single corrections, each with its reason (the first readers' own reports of their slips, checked on the image).
import os, re, sys, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
WRITE = '--write' in sys.argv
CYR = str.maketrans('оаесрхіѕј', 'oaecpxisj')
FIXES = [   # (vol, scan, field, old, new, why)
    ('CUM72', 141, 'body', 'ſubindeadilas', 'ſubinde ad illas', "reader's slip, image"),
    ('CUM72', 274, 'body', 'maniſeſtum', 'manifeſtum', "reader's slip"),
    ('CUM72', 283, 'body', 'inva ſionem', 'invaſionem', "reader's slip"),
    ('CUM72', 285, 'body', 'negle ctus', 'neglectus', "reader's slip"),
    ('CUM72', 285, 'body', 'negle ctu', 'neglectu', "reader's slip"),
    ('CUM72', 285, 'body', 'perniciofiſſimam', 'pernicioſiſſimam', "reader's slip"),
    ('CUM72', 286, 'body', 'negle ctu', 'neglectu', "reader's slip"),
    ('CUM72', 286, 'body', 'accijam', 'acciſam', "reader's slip"),
    ('CUM72', 243, 'body', 'illäſas', 'illæſas', "reader's slip"),
    ('CUM72', 254, 'body', 'fundetur', 'fundatur', "reader's slip, image"),
    ('CUM72', 210, 'body', 'præerequiri', 'prærequiri', "reader's slip"),
    ('CUM72', 398, 'body', 'exedémque', 'exædémque', "reader's slip, image"),
    ('CUM72', 345, 'body', 'tur æ.', 'turæ.', "reader's slip"),
    ('CUM72', 113, 'body', 'ſugam', 'fugam', "reader's slip, image"),
    ('CUM72', 174, 'body', 'soliditatis', 'ſoliditatis', "reader's slip"),
    ('CUM72', 217, 'catch', 'induſtriâ', 'duſtriâ.', "the catchword as printed"),
    # marks of doubt read again by Claude Opus on full-resolution crops of two copies (2026-12-28; cum_doubt_batch.py)
    ('CUM72', 200, 'body', 'contingit u[?]', 'contingit ut', "Berkeley shows the u only; the Michigan copy reads 'ut'"),
    ('CUM72', 322, 'body', 'ac[?][?]mò', 'ac primò', "Berkeley rubbed; the Michigan copy reads 'ac primò'"),
    ('CUM72', 428, 'body', '<i>de Ci[v?]. c.</i>', '<i>de Civ. c.</i>', "a stain in Berkeley; the Michigan copy reads 'Civ.'"),
    ('CUM72M', 52, 'body', 'levoli [certum?] indicium', 'levoli certum indicium', "heavy ink in Michigan; the EEBO film reads 'certum'"),
]
P = {(v, int(os.path.basename(f)[1:5])): json.load(open(f)) for v in ('CUM72', 'CUM72M') for f in sorted(glob.glob(WORK + '/tr/%s/s*.json' % v))}
counts = collections.Counter(); log = []; changed = set()
norm = lambda x: re.sub(r'<[^>]+>|\s', '', x)
for key, p in P.items():
    b0 = p.get('body', ''); L = b0.rstrip('\n').split('\n')
    while L and not L[-1].strip(): L.pop()
    if p.get('catch') and len(L) > 1 and norm(L[-1]) == norm(p['catch']) and not L[-1].startswith('<<'):
        L.pop(); counts['catchword in body'] += 1
    b = '\n'.join(L)
    b = b.translate(CYR) if re.search('[оаесрхіѕј]', b) else b
    b = b.replace('­', '')
    b = re.sub(r'[̶̵̷̸]', '', b)
    b = b.replace('sſ', 'ſſ')
    b = re.sub(r'ς(?=[α-ωἀ-῾])', 'στ', b)
    b = re.sub(r'(?<=\S)  +(?=\S)', ' ', b)
    if b != b0:
        for name, pat in (('Cyrillic', '[оаесрхіѕј]'), ('soft hyphen', '­'), ('combining stroke', '[̵-̸]'), ('sſ', 'sſ'), ('Greek στ', r'ς(?=[α-ωἀ-῾])'), ('double space', r'(?<=\S)  +(?=\S)')):
            counts[name] += len(re.findall(pat, b0))
        p['body'] = b; changed.add(key)
for v, scan, field, old, new, why in FIXES:
    p = P[(v, scan)]; val = p.get(field, '')
    if old not in val or (old in new and new in val): log.append((v, scan, 'skip', repr(old)[:40])); continue
    p[field] = val.replace(old, new, 1); changed.add((v, scan)); counts['single'] += 1; log.append((v, scan, why, repr(old)[:40], '->', repr(new)[:40]))
# a catchword the reader set as the body's last line and left the catch empty (CUM72 338)
p = P.get(('CUM72', 338))
if p and not p.get('catch'):
    L = p['body'].rstrip().split('\n')
    if L[-1].strip() == 'præſertim': p['catch'] = L.pop().strip(); p['body'] = '\n'.join(L); changed.add(('CUM72', 338)); counts['single'] += 1
for x in log: print(*x)
print(dict(counts), len(changed), 'pages changed', '' if WRITE else '(not written)')
if WRITE:
    for v, s in changed: json.dump(P[(v, s)], open(WORK + '/tr/%s/s%04d.json' % (v, s), 'w'), ensure_ascii=False)
