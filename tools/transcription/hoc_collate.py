# hoc_collate.py [VOL ...]: word collation of the transcription of rank 41 (work/hutcheson_occasional/tr/<VOL>/s<NNNN>.json,
# after the second reading) with archive.org's OCR of other copies of the same print and of the later prints. Run with python3 -I.
# Each text is cut into words (tags, markers and doubt marks out; line-end hyphens joined; long s and f, u and v, i and j as one
# letter; case and stops ignored). The transcription is aligned with each witness by difflib, inside the stretch of the witness
# its 6-word sequences point to. Two lists are written to work/hutcheson_occasional/collate/<VOL>.json and printed:
#  doubts: every line that holds a doubt mark ([?], [...], [word?]) with what each witness has for that line;
#  against: the places (one to three words) where two witnesses or more, one of them at least of the same print, agree on a
#  reading other than the transcription's. The OCR is noisy; two OCRs of different films seldom make the same mistake, so an
#  agreement is worth reading. A later print (1750, 1772, 1774) can differ by revision: its reading is shown, and it counts
#  towards the agreement only with a witness of the same print.
# The readings are judged by eye on the page images; the corrections go to FIX in tools/transcription/hoc_data.py.
import collections, difflib, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
D = os.path.join(WORK, 'hutcheson_occasional')
E29 = 'bim_eighteenth-century_a-collection-of-letters-_arbuckle-james_1729_1'
E34 = 'bim_eighteenth-century_hibernicuss-letters-or_arbuckle-james_1734_1'
L50 = 'bim_eighteenth-century_reflections-upon-laughte_hutcheson-francis_1750'
L72 = 'bim_eighteenth-century_letters-concerning-the-t_burnet-gilbert_1772'
# witnesses: (siglum, archive.org id, same print?)
WIT = {
    'HLC29': [('29ocr', E29, True), ('34', E34, True), ('29ox', 'acollectionlett00arbugoog', True), ('50', L50, False), ('72', L72, False)],
    'HDJ25': [('dwj', 'dublinweeklyjou00unkngoog', True), ('29ocr', E29, False), ('50', L50, False), ('72', L72, False)],
    'HBL35': [('35ocr', 'bim_eighteenth-century_letters-between-the-late_burnet-gilbert_1735', True), ('72', L72, False)],
    'HCP35': [('35ocr', 'bim_eighteenth-century_considerations-on-patron_hutcheson-francis_1735', True),
              ('74', 'bim_eighteenth-century_considerations-on-patron_hutcheson-francis_1774', False)],
}
# the stretches aligned one by one (scans)
PARTS = {'HLC29': [(1, 1), (85, 115), (378, 415)], 'HDJ25': [(311, 414), (1711, 1815)], 'HBL35': [(1, 8), (9, 80), (81, 93)], 'HCP35': [(1, 24)]}


def norm(w):
    w = w.lower().replace('ſ', 's').replace('f', 's').replace('v', 'u').replace('j', 'i')
    return re.sub(r'[^a-z]', '', w)


def transcription(vol, a, b):
    """[(word, scan, line no, line text)] for the scans a..b, line-end hyphens joined."""
    out = []; carry = None
    for f in sorted(glob.glob(os.path.join(D, 'tr', vol, 's*.json'))):
        p = json.load(open(f, encoding='utf-8'))
        if not a <= p['scan'] <= b or p.get('kind') in ('other', 'blank'): continue
        for k, line in enumerate(p.get('body', '').split('\n')):
            if line.startswith('<<'): continue
            t = re.sub(r'<[^>]+>', '', line); t = re.sub(r'\[(\?|\.\.\.)\]', ' ', t); t = re.sub(r'\[([^\[\]]*?)\?\]', r'\1', t)
            ws = t.split()
            if carry:   # the half-word joins the first word of the next line, past the quotation marks the print repeats
                k0 = next((j for j, w in enumerate(ws) if re.search(r'\w', w)), None)
                if k0 is not None: ws[k0] = carry + ws[k0]; carry = None
            if ws and ws[-1].endswith('-') and len(ws[-1]) > 1: carry = ws.pop()[:-1]
            for w in ws:
                n = norm(w)
                if n: out.append((n, p['scan'], k, line))
    return out


def witness(ident):
    lv = os.path.join(D, 'ia', ident, 'leaves.json')
    if os.path.exists(lv):
        lines = [(l[0], x['leaf']) for x in json.load(open(lv, encoding='utf-8')) for l in x['lines']]
    else:
        lines = [(l, None) for l in open(os.path.join(D, 'ia', ident, ident + '_djvu.txt'), encoding='utf-8', errors='replace').read().split('\n')]
    out = []; carry = None
    for t, leaf in lines:
        ws = t.split()
        if carry:
            k0 = next((j for j, w in enumerate(ws) if re.search(r'[A-Za-zſ]', w)), None)
            if k0 is not None: ws[k0] = carry + ws[k0]; carry = None
        if ws and re.search(r'\w[-¬=—]$', ws[-1]): carry = ws.pop()[:-1]
        for w in ws:
            n = norm(w)
            if n: out.append((n, leaf, w))
    return out


def region(T, W):
    ix = collections.defaultdict(list)
    for i in range(len(W) - 5): ix[tuple(W[i:i + 6])].append(i)
    hits = []
    for i in range(0, len(T) - 5, 3):
        js = ix.get(tuple(T[i:i + 6]), [])
        if len(js) == 1: hits.append(js[0] - i)
    if not hits: return None
    hits.sort(); off = hits[len(hits) // 2]
    return max(0, off - 400), min(len(W), off + len(T) + 400)


def collate(vol):
    res = {'doubts': [], 'against': []}
    for a, b in PARTS[vol]:
        T = transcription(vol, a, b)
        if len(T) < 30: continue
        tw = [x[0] for x in T]
        ALIGN = {}   # siglum -> (T index -> witness reading for the opcode it is in, words)
        for sig, ident, same in WIT[vol]:
            Wx = witness(ident); W = [x[0] for x in Wx]
            r = region(tw, W)
            if not r: continue
            w0, w1 = r
            sm = difflib.SequenceMatcher(None, tw, W[w0:w1], autojunk=False)
            m = {}; eq = 0
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == 'equal':
                    eq += i2 - i1
                    for k in range(i2 - i1): m[i1 + k] = ('=', Wx[w0 + j1 + k][2], Wx[w0 + j1 + k][1])
                else:
                    seg = ' '.join(x[2] for x in Wx[w0 + j1:w0 + j2]); leaf = Wx[w0 + j1][1] if j2 > j1 else None
                    for k in range(i1, max(i2, i1 + 1)): m[k] = (op, seg, leaf, i1, i2, ' '.join(W[w0 + j1:w0 + j2]))
            ALIGN[sig] = (m, same)
            print('  %s scans %d-%d: %s %d of %d words equal' % (vol, a, b, sig, eq, len(tw)))
        # doubts
        bylines = collections.OrderedDict()
        for i, (w, scan, k, line) in enumerate(T): bylines.setdefault((scan, k), []).append(i)
        for (scan, k), idx in bylines.items():
            line = T[idx[0]][3]
            if not re.search(r'\[(\?|\.\.\.|[^\[\]]*\?)\]', line): continue
            span = list(range(idx[0], min(len(T), idx[-1] + 3)))
            rd = {}
            for sig, (m, same) in ALIGN.items():
                ws = []
                for i in span:
                    x = m.get(i)
                    if not x: continue
                    s = x[1]
                    if not ws or ws[-1] != s: ws.append(s)
                rd[sig] = ' '.join(ws)
            res['doubts'].append({'scan': scan, 'line': k, 'text': line, 'witnesses': rd})
        # agreements against
        seen = set()
        for i in range(len(T)):
            reads = collections.defaultdict(list); later = {}
            for sig, (m, same) in ALIGN.items():
                x = m.get(i)
                if not x or x[0] == '=': continue
                if x[4] - x[3] > 3 or len(x[5].split()) > 4: continue
                key = (x[3], x[4], x[5])
                reads[key].append(sig)
                if not same: later[sig] = x[1]
            for key, sigs in reads.items():
                if len(sigs) < 2 or not any(ALIGN[s][1] for s in sigs) or key in seen: continue
                seen.add(key)
                i1, i2, rw = key
                res['against'].append({'scan': T[i][1], 'line': T[i][2], 'text': T[i][3], 'tr': ' '.join(t[0] for t in T[i1:i2]),
                                       'reading': rw, 'witnesses': sigs, 'later': later})
    os.makedirs(os.path.join(D, 'collate'), exist_ok=True)
    json.dump(res, open(os.path.join(D, 'collate', vol + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return res


if __name__ == '__main__':
    for vol in (sys.argv[1:] or list(WIT)):
        r = collate(vol)
        print('==', vol, len(r['doubts']), 'doubt lines,', len(r['against']), 'places where two witnesses of the print agree against it')
        for x in r['against']:
            print('  A %d.%d [%s] -> [%s] %s | later %s | %s' % (x['scan'], x['line'], x['tr'], x['reading'], x['witnesses'], x['later'], x['text'][:80]))
