# qc_ver24.py: checks of the transcription of Grotius, De veritate religionis christianae, ed. Le Clerc (The Hague 1724;
# VER24): every scan has a file (5-209, 224-416; scans 210-223 repeat pages 178-189 and 192-193 and are not transcribed);
# printed page numbers in sequence; the piece markers once each and in order; the § markers of each book in order; the
# testimonies T 1-3; catchwords against the next page's first word; note calls against notes (each call [^n] is matched to the
# next note with mark n, in reading order). The OCR check: qc_shingle.py VER24.
import os, json, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
SCANS = list(range(5, 210)) + list(range(224, 417))
PIECES = ['TITULUS', 'DEDICATIO', 'LECTORI', 'BIGNONIO', 'ANALYSIS'] + ['LIBER %d' % i for i in range(1, 7)] + \
         ['TYPOGRAPHUS', 'LOCA', 'ELIGENDA', 'INDIFFERENTIA', 'TESTIMONIA']
def pages(d=WORK + '/tr/VER24'): return [json.load(open(d + '/s%04d.json' % s)) for s in SCANS if os.path.exists(d + '/s%04d.json' % s)]
def stream(P):
    """(scan, kind, value) in reading order: markers, calls in the body, then the page's notes."""
    for p in P:
        for m in re.finditer(r'<<([^<>]+)>>|\[\^([0-9*]+)\]', p.get('body', '')):
            yield (p['scan'], 'mark', m.group(1)) if m.group(1) else (p['scan'], 'call', m.group(2))
        for n in p.get('notes', []): yield (p['scan'], 'note', n['mark'])
if __name__ == '__main__':
    P = pages(); print(len(P), 'page files;', dict(collections.Counter(p['kind'] for p in P)))
    print('missing scans', [s for s in SCANS if not os.path.exists(WORK + '/tr/VER24/s%04d.json' % s)])
    pp = [(p['scan'], p['page']) for p in P if re.fullmatch(r'\d+', p.get('page') or '')]
    print('page-number breaks (scan, page, previous page):', [(s, n, m) for (r, m), (s, n) in zip(pp, pp[1:]) if int(n) != int(m) + 1])
    print('repeated page numbers:', [n for n, c in collections.Counter(n for s, n in pp).items() if c > 1])
    marks = [(v, s) for s, k, v in stream(P) if k == 'mark' and not v.startswith(('§', 'P', 'PAG'))]
    pieces = [v for v, s in marks if v in PIECES]
    print('pieces:', 'all once, in order' if pieces == PIECES else marks)
    other = [(v, s) for v, s in marks if v not in PIECES and not re.fullmatch(r'T \d', v)]
    print('other markers:', other, '; T:', [v for v, s in marks if v.startswith('T ')])
    book, secs = None, collections.defaultdict(list)
    for s, k, v in stream(P):
        if k == 'mark' and v in PIECES: book = v
        if k == 'mark' and v.startswith('§ '): secs[book].append((int(v[2:]), s))
    for b, L in secs.items():
        bad = [x for j, x in enumerate(L) if x[0] != j + 1]
        print('  §§ of %s: %d, last %d; out of order: %s' % (b, len(L), L[-1][0], bad[:6]))
    print('PAG:', [v for s, k, v in stream(P) if k == 'mark' and v.startswith('PAG')])
    cw = []
    for a, b in zip(P, P[1:]):
        c = re.sub(r'<[^>]+>|\[\^[^\]]*\]', '', a.get('catch') or '').strip()
        if not c or b['kind'] in ('blank', 'other'): continue
        nb = re.sub(r'<<[^>]+>>|<[^>]+>|\[\^[^\]]*\]|[\W_“]', '', b.get('body', '')).replace('ſ', 's').lower()
        cc = re.sub(r'[\W_]', '', c).replace('ſ', 's').lower()
        if nb and not nb.startswith(cc): cw.append((a['scan'], c, b.get('body', '')[:20]))
    print('catchwords that differ from the next first word:', len(cw), cw[:30])
    open_calls, unmatched_notes = [], []
    for s, k, v in stream(P):
        if k == 'call': open_calls.append((v, s))
        elif k == 'note' and v != 'cont':
            j = next((i for i, (w, t) in enumerate(open_calls) if w == v), None)
            if j is None: unmatched_notes.append((v, s))
            else: open_calls = open_calls[:j] + open_calls[j + 1:]
    print('calls', sum(1 for x in stream(P) if x[1] == 'call'), 'notes', sum(1 for x in stream(P) if x[1] == 'note' and x[2] != 'cont'))
    print('notes without an earlier call:', len(unmatched_notes), unmatched_notes[:30])
    print('calls without a note:', len(open_calls), open_calls[:30])
    print('doubts [?]/[...]/[word?]:', sum(len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]\^]+\?\]', p.get('body', '') + json.dumps(p.get('notes', []), ensure_ascii=False))) for p in P),
          '; [Hebrew]:', sum((p.get('body', '') + json.dumps(p.get('notes', []), ensure_ascii=False)).count('[Hebrew]') for p in P))
    print('notes_scan:', [(p['scan'], p['notes_scan'][:80]) for p in P if p.get('notes_scan')][:60])
