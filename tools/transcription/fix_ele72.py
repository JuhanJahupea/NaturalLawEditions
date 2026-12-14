# fix_ele72.py [--write]: mechanical corrections of the first transcription of Pufendorf's Elementorum (Cambridge 1672; ELE72),
# before the second reading (CHECK_PROMPT_ELE72.md):
# - the foot line the first readers copied into the body: a last body line that is the catchword, the signature, or both;
# - a space before a comma (TRANSCRIBE_PROMPT_ELE72.md: "Do not keep an irregular space before a comma");
# - FIXES: single corrections checked against the image.
# A page is marked "footfix" once its foot line is handled, so a second run deletes nothing more.
import os, json, glob, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
write = '--write' in sys.argv

# scan, old, new: the print, read on the image
FIXES = [
    (212, '<<§ 16>>\n§. 16. Quod vero Legatos', '<<§ 26>>\n§. 26. Quod vero Legatos'),   # printed "§. 26."
]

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
    if write and (p['body'] != b0 or True): json.dump(p, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
print(n)
