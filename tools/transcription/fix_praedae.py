# fix_praedae.py [--write]: rule fixes to the page files of Hamaker's De jure praedae (work/tr/HAM68) and of Mare liberum 1609
# (work/tr/MLB09), run after the second reading (apply_check_praedae.py):
#  - both: soft hyphens (U+00AD) taken out;
#  - HAM68: a <<P>> set at the start of a text line goes on its own line; the side notes below it move down a line (the readers
#    counted the printed lines: scan 121, checked);
#  - MLB09: an abbreviation bar written as a precomposed macron (ā ē ī ō ū) becomes the vowel and a combining tilde (U+0303), as
#    TRANSCRIBE_PROMPT_MLB09.md asks (the second readers found the first readers' macrons on many pages); a space before a comma
#    is taken out. Prints the counts.
import os, sys, json, glob, re, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
write = '--write' in sys.argv
MAC = {'ā': 'a', 'ē': 'e', 'ī': 'i', 'ō': 'o', 'ū': 'u', 'Ā': 'A', 'Ē': 'E', 'Ī': 'I', 'Ō': 'O', 'Ū': 'U'}
C = collections.Counter()
def fix(vol, t):
    n = t.count('\u00ad'); t = t.replace('\u00ad', ''); C[vol, 'soft hyphen'] += n
    if vol == 'MLB09':
        t = unicodedata.normalize('NFD', t).replace('\u0304', '\u0303'); t = unicodedata.normalize('NFC', t)
        for a, b in MAC.items():
            C[vol, 'macron'] += t.count(a); t = t.replace(a, b + '\u0303')
        k = len(re.findall(r' +,', t)); t = re.sub(r' +,', ',', t); C[vol, 'space before comma'] += k
    return t
for vol in ('HAM68', 'MLB09'):
    for f in sorted(glob.glob(WORK + '/tr/%s/s*.json' % vol)):
        p = json.load(open(f)); q = json.dumps(p, ensure_ascii=False)
        for k in ('body', 'catch', 'head'):
            if isinstance(p.get(k), str): p[k] = fix(vol, p[k])
        for m in p.get('margin', []):
            if isinstance(m, dict): m['text'] = fix(vol, m['text'])
        for n in p.get('notes', []): n['text'] = fix(vol, n['text'])
        if vol == 'HAM68':
            L = p['body'].split('\n'); out = []
            for i, l in enumerate(L, 1):
                if l.startswith('<<P>>') and l != '<<P>>':
                    out += ['<<P>>', l[5:]]; C[vol, 'inline P'] += 1
                    for m in p.get('margin', []):
                        if isinstance(m, dict) and int(m.get('line') or 0) >= len(out) - 1: m['line'] = int(m['line']) + 1
                else: out.append(l)
            p['body'] = '\n'.join(out)
        if write and json.dumps(p, ensure_ascii=False) != q: json.dump(p, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
print(dict(C))
