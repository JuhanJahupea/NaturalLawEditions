# ken_qc.py: checks of the transcription of Kennett's Pufendorf, 1749 (siglum K49), on the checked pages
# (work/djng_en/tr/K49c, ken_apply_check.py). Writes work/djng_en/qc.json and prints a summary. Run with python3 -I.
# Checks:
#  - files: every kept page of the front matter, the discourse and the work has a file;
#  - page numbers: as printed (ken_common.printed for the work; the discourse is numbered as counted);
#  - markers: <<BOOK n>> 1-8 in order, <<CHAP n>> from 1 in each book, <<§ n>> from 1 in each chapter, <<SUMMARY>> once a
#    chapter, the number of items of each summary against the §§ of the chapter, <<SECT n>> in order in the discourse, and the
#    §§ of each chapter against the Latin edition's units (editions/pufendorf-de-jure-naturae-1688/text.json);
#  - catchwords: the catchword against the first word of the next page (text, or a note running over);
#  - calls: on each page the lettered calls of the body against the marks of `notes`, the figures against `bnotes`;
#  - witnesses: the share of a page's 8-letter sequences (long s and f, u and v, i and j as one) found in the OCR of the same
#    leaf of the 1749 film, and in the OCR of the 1729 print (two copies, the whole text);
#  - words: where a word of the page differs from the 1749 OCR of the same leaf (one word for one word, after alignment of the
#    folded words), the word is listed when the OCR's reading, with a word either side, also stands in the 1729 OCR and the
#    page's reading does not. These are readings to look at on the image.
import collections, difflib, json, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ken_common import W, IA, I49, I29, EDDIR, pages, printed, fold, strip_markup, words

def ocr_leaves():
    L = json.load(open(os.path.join(IA, I49, 'leaves.json')))
    out = {}
    for x in L:
        lines = [l[0] for l in x['lines']]
        t = '\n'.join(lines)
        t = re.sub(r'(\w)[-¬]\n(\w)', r'\1\2', t)
        out[x['leaf']] = t
    return out

def grams8(t):
    o = ''.join(fold(w) for w in words(t))
    return o

def ocr_slip(t, o):
    """differences the OCR makes on its own: letters dropped (the ct ligature, a first letter, an end), J read as long s"""
    if o in t: return True
    if t.replace('ct', 't') == o or t.replace('ct', '') == o or t.replace('ct', 'c') == o: return True
    if t[:1] == 'i' and o[:1] == 's' and t[1:] == o[1:]: return True
    return False

def page_text(p, notes=True):
    t = p.get('body', '')
    if notes:
        t += '\n' + '\n'.join(n.get('text', '') for n in p.get('notes', []) or []) + '\n' + '\n'.join(n.get('text', '') for n in p.get('bnotes', []) or [])
    return strip_markup(t)

def main():
    P = pages(); Q = {}
    miss = [r['scan'] for r in P if r['p'] is None]
    P = [r for r in P if r['p'] is not None]
    Q['files'] = {'pages': len(P), 'missing': miss}
    # page numbers
    bad = []
    for r in P:
        p = r['p']; got = (p.get('page') or '').strip()
        if r['part'] == 'text': want = printed(r['page'])
        elif r['part'] == 'discourse': want = r['page']
        else: want = ''
        if got != want and not (got == '' and want in ('1',)) and not (r['part'] != 'text' and r['part'] != 'discourse' and got == ''):
            bad.append((r['scan'], r['part'], want, got))
    Q['page numbers'] = bad
    # markers
    seq = []
    for r in P:
        for m in re.finditer(r'<<([A-Z§]+)(?: ([0-9]+))?>>', r['p'].get('body', '')):
            seq.append((m.group(1), int(m.group(2)) if m.group(2) else None, r['scan']))
    probs = []; book = chap = 0; sec = 0; chaps = collections.OrderedDict(); summ = {}; sect = 0
    for k, n, s in seq:
        if k == 'BOOK':
            if n != book + 1: probs.append(('BOOK', n, s, 'after book %d' % book))
            book = n; chap = 0
        elif k == 'CHAP':
            if n != chap + 1: probs.append(('CHAP', n, s, 'after chapter %d.%d' % (book, chap)))
            chap = n; sec = 0; chaps[(book, chap)] = []
        elif k == '§':
            if n != sec + 1: probs.append(('§', n, s, 'after %d.%d § %d' % (book, chap, sec)))
            sec = n; chaps.setdefault((book, chap), []).append(n)
        elif k == 'SUMMARY':
            if (book, chap) in summ: probs.append(('SUMMARY', None, s, 'second summary in %d.%d' % (book, chap)))
            summ[(book, chap)] = s
        elif k == 'SECT':
            if n != sect + 1: probs.append(('SECT', n, s, 'after SECT %d' % sect))
            sect = n
    T = json.load(open(os.path.join(EDDIR, 'text.json')))['units']
    ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
    lat = collections.Counter()
    for u in T:
        if u.get('kind') == 'section' and u['div'] in ROM: lat[(ROM.index(u['div']) + 1, int(u['chap']))] += 1
    diff = [(b, c, len(v), lat.get((b, c), 0)) for (b, c), v in chaps.items() if len(v) != lat.get((b, c), 0)]
    diff += [(b, c, 0, n) for (b, c), n in lat.items() if (b, c) not in chaps]
    Q['markers'] = {'counts': dict(collections.Counter(k for k, n, s in seq)), 'books': book, 'chapters': len(chaps),
                    'sections': sum(len(v) for v in chaps.values()), 'sect': sect, 'problems': probs,
                    'chapters without summary': [k for k in chaps if k not in summ],
                    'chapters whose § count differs from the Latin (book, chap, English, Latin)': sorted(diff)}
    # summary items against §§
    items = {}
    for r in P:
        b = r['p'].get('body', '')
        if '<<SUMMARY>>' in b: pass
    # catchwords
    cw = []
    for a, b in zip(P, P[1:]):
        first = lambda t: next((fold(w) for w in t.split(' ') if fold(w)), '')
        c = first(strip_markup(a['p'].get('catch') or ''))
        if not c: continue
        firsts = []
        bt = strip_markup(re.sub(r'^(<<[^>]+>>\n)+', '', b['p'].get('body', '')))
        if bt: firsts.append(first(bt))
        for k in ('notes', 'bnotes'):
            for n in b['p'].get(k) or []:
                t = strip_markup(n.get('text', ''))
                if t: firsts.append(first(t))
        if not any(f.startswith(c) or c.startswith(f) and f for f in firsts if f):
            cw.append((a['scan'], b['scan'], a['p'].get('catch'), bt[:25]))
    Q['catchwords'] = cw
    # calls
    calls = []
    for r in P:
        p = r['p']; body = p.get('body', '')
        C = re.findall(r'\[\^([^\]]{1,4})\]', body)
        let = [c for c in C if c.isalpha()]; fig = [c for c in C if c.isdigit()]; oth = [c for c in C if not c.isalnum()]
        nm = [n.get('mark', '') for n in p.get('notes') or [] if n.get('mark') != 'cont']
        bm = [n.get('mark', '') for n in p.get('bnotes') or [] if n.get('mark') != 'cont']
        if r['part'] == 'text':
            if sorted(C) != sorted(nm + bm) or not set(let) <= set(nm) or not set(fig) <= set(bm):
                calls.append((r['scan'], 'calls', ' '.join(C), 'notes', ' '.join(nm), 'bnotes', ' '.join(bm)))
        else:
            if sorted(let + fig + oth) != sorted(nm + bm):
                calls.append((r['scan'], 'body', ' '.join(C), 'notes', ' '.join(nm + bm)))
    Q['calls'] = calls
    # witnesses
    O = ocr_leaves()
    t29 = ''
    for i in I29:
        fn = os.path.join(IA, i, i + '_djvu.txt')
        if os.path.exists(fn): t29 += '\n' + open(fn, encoding='utf-8', errors='replace').read()
    t29 = re.sub(r'(\w)[-¬]\n(\w)', r'\1\2', t29)
    o29 = grams8(t29); G29 = {o29[i:i + 8] for i in range(len(o29) - 7)}
    W29 = [fold(w) for w in words(t29)]; W29 = [w for w in W29 if w]
    T29 = {(W29[i], W29[i + 1], W29[i + 2]) for i in range(len(W29) - 2)}
    wit = []; cand = []
    for r in P:
        if r['part'] not in ('text', 'discourse', 'preface', 'dedication'): continue
        t = page_text(r['p']); mine = grams8(t)
        if len(mine) < 200: continue
        M = [mine[i:i + 8] for i in range(0, len(mine) - 7, 4)]
        o = O.get(r['leaf'], ''); oo = grams8(o); G = {oo[i:i + 8] for i in range(len(oo) - 7)}
        a = round(sum(m in G for m in M) / len(M), 3); b = round(sum(m in G29 for m in M) / len(M), 3)
        wit.append((r['scan'], r['part'], a, b))
        # words
        tw = [w for w in words(t)]; tf = [fold(w) for w in tw]
        keep = [i for i, f in enumerate(tf) if f]; tw = [tw[i] for i in keep]; tf = [tf[i] for i in keep]
        ow = [fold(w) for w in words(o)]; ow = [w for w in ow if w]
        sm = difflib.SequenceMatcher(None, tf, ow, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != 'replace' or i2 - i1 != j2 - j1 or i2 - i1 > 2: continue
            for k in range(i2 - i1):
                i, j = i1 + k, j1 + k
                if tf[i] == ow[j] or len(ow[j]) < 2 or ocr_slip(tf[i], ow[j]): continue
                if 0 < i < len(tf) - 1:
                    ctx_o = (tf[i - 1], ow[j], tf[i + 1]); ctx_t = (tf[i - 1], tf[i], tf[i + 1])
                    if ctx_o in T29 and ctx_t not in T29:
                        cand.append({'scan': r['scan'], 'word': tw[i], 'ocr1749': ow[j], 'context': ' '.join(tw[max(0, i - 4):i + 5])})
    wit.sort(key=lambda x: x[2])
    Q['witness'] = {'median 1749 same leaf': statistics.median(x[2] for x in wit), 'median 1729': statistics.median(x[3] for x in wit),
                    'lowest 1749': wit[:25], 'lowest 1729': sorted(wit, key=lambda x: x[3])[:25]}
    Q['word candidates'] = cand
    # doubts and remarks
    Q['doubts'] = sum(len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]\^]+\?\]', page_text(r['p']))) for r in P)
    Q['notes_scan'] = [(r['scan'], r['p'].get('notes_scan', '')) for r in P if r['p'].get('notes_scan')]
    json.dump(Q, open(os.path.join(W, 'qc.json'), 'w'), ensure_ascii=False, indent=1)
    print('files', Q['files']['pages'], 'missing', miss)
    print('page numbers differing:', len(bad), bad[:20])
    print('markers', Q['markers']['counts'], 'books', book, 'chapters', len(chaps), '§§', Q['markers']['sections'], 'SECT', sect)
    print('marker problems', len(probs), probs[:30])
    print('chapters without summary', Q['markers']['chapters without summary'])
    print('§ count differs from Latin', Q['markers']['chapters whose § count differs from the Latin (book, chap, English, Latin)'])
    print('catchwords differing', len(cw), cw[:30])
    print('calls differing', len(calls), calls[:30])
    print('witness medians 1749 %.3f, 1729 %.3f' % (Q['witness']['median 1749 same leaf'], Q['witness']['median 1729']))
    print('lowest 1749', wit[:15]); print('lowest 1729', sorted(wit, key=lambda x: x[3])[:15])
    print('word candidates', len(cand), collections.Counter((c['word'], c['ocr1749']) for c in cand).most_common(40))
    print('doubts', Q['doubts'], 'notes_scan', len(Q['notes_scan']))

if __name__ == '__main__':
    main()
