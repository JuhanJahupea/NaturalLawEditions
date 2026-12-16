# fix_tho88.py: mechanical repairs of the first readers' slips in work/tr/THO88 (Thomasius, Institutiones jurisprudentiae divinae,
# 1688), run once after the transcription and before the second reading. Each change is logged to work/tho/fix_log.json.
#  1. Soft hyphens (U+00AD) inside words deleted.
#  2. The catchword copied as the last line of the body deleted (the line equals the catch, letters compared).
#  3. A foot line "§. n." written as a body line with its own <<§ n>> marker while catch is empty: the marker and the line removed,
#     the line set as catch.
#  4. A § printed in the middle of a line ("tio. §. 122."), where the reader put <<§ n>> before the whole line: the words before
#     "§." are moved to a line of their own above the marker.
#  6. A <<§ n>> marker written inside a line moved to a line of its own.
#  7. A <<§ n>> marker left as the last body line, where the foot line "§. n." is the catchword: deleted.
#  5. A Cyrillic letter that looks like a Latin one (а е о р с у х і), written inside a Latin word, replaced by the Latin letter.
import os, sys, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
nrm = lambda x: re.sub(r'<[^>]+>|[\s.,;:]', '', x).replace('ſ', 's').lower()
log = json.load(open(WORK + '/tho/fix_log.json')) if os.path.exists(WORK + '/tho/fix_log.json') else []   # runs append
n0 = len(log)
CYR = str.maketrans('аеорсухіАЕОРСХ', 'aeopcyxiAEOPCX')
for f in sorted(glob.glob(WORK + '/tr/THO88/s*.json')):
    p = json.load(open(f)); s = p['scan']; old = json.dumps(p, ensure_ascii=False)
    for k in ('body', 'catch', 'head'):
        if '­' in p.get(k, ''): p[k] = p[k].replace('­', ''); log.append([s, 1, k])
    for k in ('body', 'catch', 'head'):
        v = p.get(k, '')
        if re.search('[а-яА-Яі]', v):
            p[k] = v.translate(CYR); log.append([s, 5, k])
    L = p.get('body', '').rstrip('\n').split('\n')
    if any(re.search(r'\S\s*<<§ \d+>>|<<§ \d+>>\s*\S', ln) for ln in L):
        M = []
        for ln in L:
            parts = [x.strip() for x in re.split(r'(<<§ \d+>>)', ln)]
            mixed = len([x for x in parts if x]) > 1
            if mixed: log.append([s, 6, ln])
            M += [x for x in parts if x] if mixed else [ln]
        L = M
    c = (p.get('catch') or '').strip()
    if len(L) > 1 and re.match(r'<<§ (\d+)>>$', L[-1].strip()) and re.fullmatch(r'§\s*[.:,]?\s*%s\s*[.,]?' % re.match(r'<<§ (\d+)>>', L[-1].strip()).group(1), c):
        log.append([s, 7, L[-1]]); L = L[:-1]
    if len(L) > 1 and c and nrm(L[-1]) == nrm(c) and not L[-1].startswith('<<'):
        log.append([s, 2, L[-1]]); L = L[:-1]
        if re.match(r'<<§ \d+>>$', L[-1].strip()): L = L[:-1]
    if not c and len(L) > 2 and re.match(r'<<§ \d+>>$', L[-2].strip()) and re.fullmatch(r'§\s*[.:,]?\s*\d+\s*[.,]?', L[-1].strip()):
        log.append([s, 3, L[-1]]); p['catch'] = L[-1].strip(); L = L[:-2]
    out = []
    for i, ln in enumerate(L):
        m = re.match(r'<<§ (\d+)>>$', ln.strip())
        if m and i + 1 < len(L):
            nx = L[i + 1]; k = re.search(r'§\s*[.:,]?\s*%s\b' % m.group(1), nx)
            if k and k.start() > 0 and re.search(r'\w', nx[:k.start()]):
                out.append(nx[:k.start()].rstrip()); L[i + 1] = nx[k.start():]
                log.append([s, 4, nx])
        out.append(ln)
    p['body'] = '\n'.join(out)
    if json.dumps(p, ensure_ascii=False) != old: json.dump(p, open(f, 'w'), ensure_ascii=False)
json.dump(log, open(WORK + '/tho/fix_log.json', 'w'), ensure_ascii=False, indent=0)
import collections
print(len(log) - n0, 'changes', dict(collections.Counter(x[1] for x in log[n0:])))
