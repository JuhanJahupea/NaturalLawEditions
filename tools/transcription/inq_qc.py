# QC of the Inquiry text (work/inquiry/data.json) against the archive.org OCR of the Boston copy of London 1726 (djvu text).
# Usage: python3 tools/transcription/inq_qc.py work/inquiry
# Each unit's words are aligned with the OCR words of its pages (long s read as f: s and f are made one letter). Lists the runs of
# three words or more where the two differ on both sides, which hold the misreadings of either; the OCR's own noise is most of them.
import difflib, html, json, os, re, sys

D = sys.argv[1]
data = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
x = open(os.path.join(D, 'ia', 'djvu.xml'), encoding='utf-8', errors='replace').read()
LEAVES = [' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p)) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def words(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t)
    return re.findall(r"[a-z]+(?:'[a-z]+)?", t)


def strip(h): return re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', h))


out = {}; tot = [0, 0]
for s in data['sections']:
    A = words(strip(s['html']))
    side = words(' '.join(strip(n['html']) for n in s['notes']) + ' ' + s.get('margin', ''))
    lv = [p['leaf'] for p in s['pages'] if p.get('leaf')]
    if not lv or not A: continue
    O = words(' '.join(LEAVES[l] for l in range(min(lv), max(lv) + 2)))
    sm = difflib.SequenceMatcher(None, A, O, autojunk=False)
    m = sum(b.size for b in sm.get_matching_blocks())
    tot[0] += m; tot[1] += len(A)
    diffs = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        a, o = ' '.join(A[i1:i2]), ' '.join(O[j1:j2])
        if tag == 'insert': continue                       # OCR words the unit lacks: running heads, margins, notes, the next unit
        if tag == 'replace' and (i2 - i1) <= 2 and (j2 - j1) <= 3 and difflib.SequenceMatcher(None, a, o).ratio() > 0.6: continue
        if all(w in side for w in A[i1:i2]): continue
        diffs.append([a, o[:120]])
    out[s['id']] = {'words': len(A), 'matched': round(m / len(A), 3), 'diffs': diffs}
json.dump(out, open(os.path.join(D, 'qc.json'), 'w'), ensure_ascii=False, indent=1)
low = sorted(out.items(), key=lambda kv: kv[1]['matched'])[:12]
print('matched', round(tot[0] / tot[1], 3), 'units', len(out), 'diffs', sum(len(v['diffs']) for v in out.values()))
for k, v in low: print(' ', k, v['words'], v['matched'], len(v['diffs']))
