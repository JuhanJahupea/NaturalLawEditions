# bay_fix.py [--write] [VOL...]: mechanical repairs of the Bayle transcription (BAY86A, BAY86B, BAY87, BAY88) before the second
# reading. (1) A catchword copied into the body: the last body line, one word, equals the catch field or (catch empty)
# the next page's first word; it is dropped from the body and kept as the catch. (2) Letters from other scripts that
# look Latin (Cyrillic е о а с р, Armenian պ) are replaced. (3) "<<P>>" set inline is put on its own line. (4) A space before
# a comma or a full stop is removed (the print's spacing there is irregular and not read alike by the readers).
import os, json, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
W = '--write' in sys.argv
HOMO = {'е': 'e', 'о': 'o', 'а': 'a', 'с': 'c', 'р': 'p', 'і': 'i', 'պ': 'p', 'ѕ': 's'}
def norm(s): return re.sub(r'[\W_\d]', '', re.sub(r'<[^>]+>', '', s)).replace('ſ', 's').lower()
n = {'catch': 0, 'homo': 0, 'P': 0, 'space': 0}
VOLS = [a for a in sys.argv[1:] if not a.startswith('--')] or ['BAY86A', 'BAY86B', 'BAY87', 'BAY88']
for vol in VOLS:
    fs = sorted(glob.glob('%s/tr/%s/s*.json' % (WORK, vol)))
    P = [json.load(open(f)) for f in fs]
    for i, (f, d) in enumerate(zip(fs, P)):
        b0 = d['body']; b = b0
        for k, v in HOMO.items():
            if k in b: n['homo'] += b.count(k); b = b.replace(k, v)
        b2 = re.sub(r'(?<=\S)<<P>>', '\n<<P>>', b); b2 = re.sub(r'<<P>>(?=\S)', '<<P>>\n', b2)
        if b2 != b: n['P'] += 1; b = b2
        b2 = re.sub(r'(?<=\S)[ \t]+([,.])(?!\.)', r'\1', b)
        if b2 != b: n['space'] += 1; b = b2
        lines = b.split('\n'); last = lines[-1].strip() if lines else ''
        nxt = P[i + 1]['body'] if i + 1 < len(P) else ''
        nxt = re.sub(r'<<[^>]+>>\n?', '', nxt).lstrip()
        cat = (d.get('catch') or '').strip()
        if len(lines) > 3 and last and len(last.split()) == 1 and not last.startswith('<<'):
            if (cat and norm(last) == norm(cat)) or (not cat and norm(last) and norm(nxt).startswith(norm(last))):
                prev = lines[-2].rstrip()
                if not cat or norm(last) == norm(cat):
                    print(vol, d['scan'], 'catch', repr(last), '| prev', repr(prev[-20:]), '| next', repr(nxt[:20]))
                    n['catch'] += 1; lines = lines[:-1]; b = '\n'.join(lines); d['catch'] = cat or re.sub(r'<[^>]+>', '', last)
        if b != b0 or d.get('catch') != json.load(open(f)).get('catch'):
            d['body'] = b
            if W: json.dump(d, open(f, 'w'), ensure_ascii=False)
print(n, 'written' if W else '(dry run)')
