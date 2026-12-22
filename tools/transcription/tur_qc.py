# QC of the Turnbull text (work/turnbull/data.json) against the archive.org OCR of the two ECCO films of London 1740 (djvu text),
# and of vol. I against the Boston copy as well.
# Usage: python3 tools/transcription/tur_qc.py work/turnbull
# Each unit's words are aligned with the OCR words of its leaves and the next (long s read as f: s and f are made one letter).
# Lists the runs where the two differ on both sides, which hold the misreadings of either; the OCR's own noise is most of them.
import difflib, html, json, os, re, sys

D = sys.argv[1]
data = json.load(open(os.path.join(D, 'data.json'), encoding='utf-8'))
FILMS = {'TUR40A': 'bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_1',
         'TUR40B': 'bim_eighteenth-century_the-principles-of-moral-_turnbull-george_1740_2'}
SECOND = {'TUR40A': 'principlesofmora00turn', 'TUR40B': 'bim_eighteenth-century_christian-philosophy-or_turnbull-george_1740'}
if os.path.basename(os.path.normpath(D)) == 'fordyce':   # Fordyce 1754 (tools/transcription/fd_data.py): the Google copy and the ECCO film
    FILMS = {'FOR54': 'elementsmoralph00fordgoog'}; SECOND = {'FOR54': 'bim_eighteenth-century_the-elements-of-moral-ph_fordyce-david_1754'}


def words(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)-\s+(\w)', r'\1\2', t)
    return re.findall(r"[a-z]+", t)


LEAVES = {}
for v, f in FILMS.items():
    x = open(os.path.join(D, 'ia', f + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    LEAVES[v] = [words(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p))) for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def strip(h): return re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', h))


out = {}; tot = [0, 0]
for s in data['sections']:
    if not s['pages']: continue
    v = s['pages'][0]['vol']
    A = words(strip(s['html']))
    side = set(words(' '.join(strip(n['html']) for n in s['notes']) + ' ' + s.get('margin', '')))
    lv = [p['leaf'] for p in s['pages'] if p.get('scan')]
    if not lv or not A: continue
    O = [w for l in range(min(lv), min(max(lv) + 2, len(LEAVES[v]))) for w in LEAVES[v][l]]
    sm = difflib.SequenceMatcher(None, A, O, autojunk=False)
    m = sum(b.size for b in sm.get_matching_blocks())
    tot[0] += m; tot[1] += len(A)
    diffs = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ('equal', 'insert'): continue
        a, o = ' '.join(A[i1:i2]), ' '.join(O[j1:j2])
        if tag == 'replace' and (i2 - i1) <= 2 and (j2 - j1) <= 3 and difflib.SequenceMatcher(None, a, o).ratio() > 0.6: continue
        if all(w in side for w in A[i1:i2]): continue
        diffs.append([a, o[:120]])
    out[s['id']] = {'words': len(A), 'matched': round(m / len(A), 3), 'diffs': diffs}
json.dump({'units': out}, open(os.path.join(D, 'qc.json'), 'w'), ensure_ascii=False, indent=1)
print('matched', round(tot[0] / tot[1], 3), 'units', len(out), 'diffs', sum(len(v['diffs']) for v in out.values()))
for k, v in sorted(out.items(), key=lambda kv: kv[1]['matched'])[:15]: print(' ', k, v['words'], v['matched'], len(v['diffs']))
long_ = [(k, d) for k, v in out.items() for d in v['diffs'] if len(d[0].split()) >= 3]
print('runs of three words or more in the text that the OCR lacks:', len(long_))
for k, d in long_[:40]: print('  ', k, '|', d[0][:100], '|', d[1][:80])

# a run of four words or more of the text that neither OCR of the volume holds anywhere: the candidates for a slip of the XML
ALL = {}
for v in FILMS:
    x = open(os.path.join(D, 'ia', SECOND[v] + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    ALL[v] = ' ' + ' '.join(w for L in LEAVES[v] for w in L) + ' ' + ' '.join(words(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', x)))) + ' '
vol = {s['id']: s['pages'][0]['vol'] for s in data['sections'] if s['pages']}
sus = []
for k, v in out.items():
    for d in v['diffs']:
        ws = d[0].split()
        if len(ws) < 4: continue
        # every 3-word window of the run missing from both OCRs
        miss = [i for i in range(len(ws) - 2) if ' %s ' % ' '.join(ws[i:i + 3]) not in ALL[vol[k]]]
        if len(miss) == len(ws) - 2: sus.append((k, d[0], d[1]))
json.dump(sus, open(os.path.join(D, 'qc_suspects.json'), 'w'), ensure_ascii=False, indent=1)
print('runs in neither OCR:', len(sus))
for k, a, o in sus[:60]: print('  ', k, '|', a[:110], '|', o[:70])
