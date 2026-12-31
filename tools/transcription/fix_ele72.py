# fix_ele72.py [--write]: mechanical corrections of the first transcription of Pufendorf's Elementorum (Cambridge 1672; ELE72),
# before the second reading (CHECK_PROMPT_ELE72.md):
# - the foot line the first readers copied into the body: a last body line that is the catchword, the signature, or both;
# - a space before a comma (TRANSCRIBE_PROMPT_ELE72.md: "Do not keep an irregular space before a comma");
# - FIXES: single corrections checked against the image (also later ones: the run is idempotent).
# A page is marked "footfix" once its foot line is handled, so a second run deletes nothing more.
import os, json, glob, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
write = '--write' in sys.argv

# scan, old, new: the print, read on the image
FIXES = [
    (212, '<<§ 16>>\n§. 16. Quod vero Legatos', '<<§ 26>>\n§. 26. Quod vero Legatos'),   # printed "§. 26."
    # misprinted § numbers: the marker takes the number of the sequence, the text keeps the print
    (317, '<<§ 4>>\n§. 4. Ulterius', '<<§ 14>>\n§. 4. Ulterius'),          # Obs. IV, § 14 printed "§. 4."
    (338, '<<§ 39>>\n§. 39. Ex quibus', '<<§ 35>>\n§. 39. Ex quibus'),     # Obs. IV, § 35 printed "§. 39."
    # second-reading changes whose line an earlier change had already altered
    (23, 'ámque nihil aliud eſſe, quàm agens', 'ámque nihil aliud eſſe, quam agens'),
    (199, '\ncceretur, inter eruditos', '\nceretur, inter eruditos'),
    # marks of doubt: type that did not print, in this copy and in the British Library copy (ELE72E OCR: "dit o", "in uirere");
    # the letters supplied from the sense, in braces
    (111, 'tradi[?]io', 'tradi{t}io'), (111, 'h[?]c hæres', 'h{i}c hæres'), (111, 'n[?]tantibus', 'n{o}tantibus'),
    (111, 'pleru[?]q;', 'pleru{n}q;'), (111, 'declara[?]ur', 'declara{t}ur'), (111, 'di[?]o tempore', 'di{ct}o tempore'),
    (111, 'j[?]m transfertur', 'j{a}m transfertur'), (112, 'di[?]ionalis', 'di{t}ionalis'), (112, 'n[?]s aliquid', 'n{o}s aliquid'),
    (163, 'exem[?]li', 'exem{p}li'), (182, 'ca[?]u debuerit', 'ca{ſ}u debuerit'), (222, 'in[?]uirere', 'in{q}uirere'),
    (189, '[κοινὰς συνθήκας?]', 'κοινὰς συνθή{κας}'),   # printed "κοινὰ: συνθή" and a broken sort
    (249, 'παρ: ργῳ', 'παρ{έ}ργῳ'),   # a broken sort in place of the epsilon
    # J34 (2026-12-31): the preface read again on the image by Claude Opus; the print sets a narrow space (archive.org OCR "prava  trium")
    (12, 'aluit pravatrium\n', 'aluit prava trium\n'),
]

# scan, old, new: the reader's notes on the page that a later reading settled
NOTE_FIXES = [(12, "'pravatrium' read as printed (uncertain)", "'prava trium': a narrow space (J34, 2026-12-31)")]

n = {'foot': 0, 'comma': 0, 'fix': 0}
for f in sorted(glob.glob(WORK + '/tr/ELE72/s*.json')):
    p = json.load(open(f)); b0 = p['body']
    if not p.get('footfix'):
        L = p['body'].split('\n'); c = (p.get('catch') or '').strip(); g = (p.get('sig') or '').strip()
        foot = {x for x in (c, g, g + ' ' + c, c + ' ' + g) if x.strip()}
        if L and L[-1].strip() in foot: L.pop(); n['foot'] += 1
        p['body'] = '\n'.join(L); p['footfix'] = True
    k = len(re.findall(r' +,', p['body'])); p['body'] = re.sub(r' +,', ',', p['body']); n['comma'] += k
    for s, old, new in FIXES:
        if p['scan'] == s and old in p['body']: p['body'] = p['body'].replace(old, new); n['fix'] += 1
    for s, old, new in NOTE_FIXES:
        if p['scan'] == s and old in p.get('notes_scan', ''): p['notes_scan'] = p['notes_scan'].replace(old, new); n['fix'] += 1
    if write and (p['body'] != b0 or True): json.dump(p, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
print(n)
