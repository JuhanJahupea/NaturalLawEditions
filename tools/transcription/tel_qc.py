# QC of the editions made from Education for Life (tools/transcription/tel_data.py) against the archive.org OCR of their scans.
# Usage: python3 -I tools/transcription/tel_qc.py [key ...]   (keys: mir chr imp td jus pai; default all)
# The letters and the manuscript treatise have no witness and are not checked here (their check is the reading for slips, step 5).
# Each unit's words (text, then notes) are aligned with the OCR words of its leaves and the next in the base scan (long s read as f:
# s and f are made one letter). Where a second copy was scanned (Miracles 1732 for pp. 1-86 and 1731, Three Dissertations: the Michigan
# copy, Justin: 1742) the unit is found in it too, and the places where both copies read the same word against the text are listed
# ("agree"). For every edition the places where the text has a word the OCR does not have, and the OCR has, in its place, a word of
# the same shape that the collection knows, are listed as well ("near"): the OCR's own noise is most of them; a slip of the XML is
# among them. Writes work/turnbull_life/<key>/qc.json. The verdicts on the lists are in tel_data.py (FIX) and in the plan.
import collections, difflib, glob, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tel_common import EDS, W, ROOT, SHORTKEY, data_path

KEYS = sys.argv[1:] or ['mir', 'chr', 'imp', 'td', 'jus', 'pai']
BYKEY = {v: k for k, v in SHORTKEY.items()}


def fold(t):
    t = html.unescape(t).lower().replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('’', "'")
    t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', t)
    return t


def words(t): return re.findall(r'[a-z]+', fold(t))


def fs(w): return w.replace('s', 'f')


def ocr_leaves(item):
    x = open(os.path.join(W, 'ia', item + '_djvu.xml'), encoding='utf-8', errors='replace').read()
    return [[fs(w) for w in words(' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', p)))] for p in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S)]


def strip(h): return re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="pb"[^>]*>[^<]*</span>', ' ', h))


# the collection's vocabulary (all editions' texts and notes), long s folded
VOC = collections.Counter()
for f in glob.glob(os.path.join(ROOT, 'editions', '*', 'text.json')):
    try: T = json.load(open(f, encoding='utf-8'))
    except Exception: continue
    for u in T.get('units', []):
        VOC.update(fs(w) for w in words(u.get('text', '')))
        for n in u.get('notes', []) or []:
            VOC.update(fs(w) for w in words(n.get('text', '') if isinstance(n, dict) else str(n)))


def index(Wd):
    ix = collections.defaultdict(list)
    for i in range(len(Wd) - 4): ix[tuple(Wd[i:i + 5])].append(i)
    return ix


def locate(uw, Wd, pos, ix):
    """The window of Wd that best matches the unit's words: after pos, or where most of its 5-grams fall (km_qc.py)."""
    best = None; hits = collections.Counter()
    for i in range(len(uw) - 4):
        for j in ix.get(tuple(uw[i:i + 5]), [])[:3]: hits[(j - i) // 500] += 1
    for start in [pos, max(0, pos - 3000)] + [max(0, k * 500 - 1000) for k, _ in hits.most_common(2)]:
        win = Wd[start:start + len(uw) * 3 + 2000]
        sm = difflib.SequenceMatcher(None, uw, win, autojunk=False)
        bl = [b for b in sm.get_matching_blocks() if b.size >= 4]
        got = sum(b.size for b in bl)
        if best is None or got > best[0]: best = (got, start, bl)
        if got / max(1, len(uw)) > 0.6: break
    got, start, bl = best
    if not bl: return None
    return start + bl[0].b, start + bl[-1].b + bl[-1].size, got / max(1, len(uw))


def repl(a, o):
    """The 1:1 and 2:2 word replacements of an alignment of a with o."""
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, o, autojunk=False).get_opcodes():
        if tag == 'replace' and i2 - i1 == j2 - j1 and i2 - i1 <= 2:
            for k in range(i2 - i1): out.append((i1 + k, o[j1 + k]))
    return out


for key in KEYS:
    ed = BYKEY[key]; info = EDS[ed]
    data = json.load(open(data_path(ed), encoding='utf-8'))
    A = ocr_leaves(info['ia'])
    second = [q for q in info.get('qc', []) if q != info['ia']]
    B = [w for q in second for L in ocr_leaves(q) for w in L]; IB = index(B) if B else None
    CVOC = collections.Counter()
    seqs = []
    for s in data['sections']:
        for part, h in [('text', s['html'])] + [('note ' + n['mark'], n['html']) for n in s['notes']]:
            uw = [fs(w) for w in words(strip(h))]; CVOC.update(uw); seqs.append((s, part, uw))
    out = {'units': {}, 'agree': [], 'near': [], 'spelling': []}; tot = [0, 0]; pb = 0
    for s, part, uw in seqs:
        lv = [p['leaf'] for p in s['pages'] if p.get('scan')]
        if not lv or len(uw) < 3: continue
        O = [w for l in range(min(lv), min(max(lv) + 2, len(A))) for w in A[l]]
        sm = difflib.SequenceMatcher(None, uw, O, autojunk=False)
        m = sum(b.size for b in sm.get_matching_blocks()); tot[0] += m; tot[1] += len(uw)
        rec = out['units'].setdefault(s['id'], {'words': 0, 'matched': 0})
        rec['words'] += len(uw); rec['matched'] += m
        ra = dict(repl(uw, O))
        rb = {}
        if B and len(uw) >= 12:
            loc = locate(uw, B, max(0, pb - 500), IB)
            if loc and loc[2] > 0.5:
                pb = loc[0]; rb = dict(repl(uw, B[loc[0]:loc[1]]))
        for i, oa in ra.items():
            c = uw[i]; ctx = ' '.join(uw[max(0, i - 6):i + 7])
            item = {'unit': s['id'], 'part': part, 'C': c, 'OCR': oa, 'ctx': ctx}
            if rb.get(i) == oa:
                out['agree'].append(item); continue
            if len(c) >= 3 and VOC[oa] >= 2 and difflib.SequenceMatcher(None, c, oa).ratio() >= 0.7 and (VOC[c] <= 2 or CVOC[c] <= 1):
                out['near'].append(item)
            elif len(c) >= 4 and VOC[oa] >= 1 and sorted(set(c)) == sorted(set(oa)) and c != oa:
                out['spelling'].append(item)   # the same letters, one doubled or single: a spelling the XML may have changed
    for r in out['units'].values(): r['matched'] = round(r['matched'] / max(1, r['words']), 3)
    json.dump(out, open(os.path.join(W, key, 'qc.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('== %s: words matched in the base OCR %.3f; units %d; two copies agree against the text %d; near words %d; spellings %d' % (
        key, tot[0] / max(1, tot[1]), len(out['units']), len(out['agree']), len(out['near']), len(out['spelling'])))
    low = sorted(out['units'].items(), key=lambda kv: kv[1]['matched'])[:5]
    print('   lowest units:', ', '.join('%s %.2f' % (k, v['matched']) for k, v in low))
    for it in out['agree']: print('   A', it['unit'], it['part'], '|', it['C'], '→', it['OCR'], '|', it['ctx'])
    for it in out['near']: print('   N', it['unit'], it['part'], '|', it['C'], '→', it['OCR'], '|', it['ctx'])
    for it in out['spelling']: print('   S', it['unit'], it['part'], '|', it['C'], '→', it['OCR'], '|', it['ctx'])
