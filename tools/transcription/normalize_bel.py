# normalize_bel.py [--write] VOL...: mechanical fixes of the first readers' page files of Bellarmine (work/tr/LAI20, POT10)
# before the second reading: Cyrillic and dotless look-alike letters to Latin; soft hyphens removed; the spacing rule of
# TRANSCRIBE_PROMPT_BEL.md (no space before , ; : and one space after them where a word follows); a duplicated leaf of the
# Rome copy (scans 184-185 repeat pp. 180-181 of scans 182-183) marked kind "other". Prints the counts.
import os, re, sys, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
write = '--write' in sys.argv
LOOK = str.maketrans({'ј': 'j', 'т': 't', 'і': 'i', 'а': 'a', 'е': 'e', 'о': 'o', 'с': 'c', 'р': 'p', 'х': 'x', 'ı': 'i', '\u00ad': None})
DUP = {'POT10': {184: 182, 185: 183}}
L = r'[^\W\d_]'
def space(t):
    t = re.sub(r'[ \t]+([,;:.])(?!\.)', r'\1', t)
    t = re.sub(r'([,;:])(?=' + L + '|&)', r'\1 ', t)
    t = re.sub(r'([,;:])(<i>)', r'\1 \2', t)
    t = re.sub(r'([,;:])(</i>)(?=' + L + ')', r'\1\2 ', t)
    return t
for vol in [a for a in sys.argv[1:] if not a.startswith('--')]:
    n = collections.Counter()
    for f in sorted(glob.glob(WORK + '/tr/%s/s*.json' % vol)):
        p = json.load(open(f)); old = json.dumps(p, ensure_ascii=False)
        for z in ('body', 'head', 'catch'):
            v = p.get(z) or ''
            w = v.translate(LOOK)
            if w != v: n['look-alike'] += 1
            w2 = space(w) if z == 'body' else w
            if w2 != w: n['spacing pages'] += 1
            p[z] = w2
        for m in p.get('margin') or []: m['text'] = space(m['text'].translate(LOOK))
        if p['scan'] in DUP.get(vol, {}) and p.get('kind') != 'other':
            p['kind'] = 'other'; p['notes_scan'] = 'repeats scan %d (the Rome copy has this leaf twice); not exported' % DUP[vol][p['scan']]; n['duplicate'] += 1
        if json.dumps(p, ensure_ascii=False) != old:
            n['changed'] += 1
            if write: json.dump(p, open(f, "w"), ensure_ascii=False)
    print(vol, dict(n), 'written' if write else '(dry run)')
