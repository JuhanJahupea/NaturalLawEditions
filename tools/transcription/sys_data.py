# Hutcheson, A System of Moral Philosophy (Glasgow 1755), from the Liberty Fund text (ed. Haakonssen and Maurer, 2025), as the user
# pasted the text of its PDF (Hutcheson_System_web.pdf): the working-edition data for the converter, and the manuscript readings.
# Usage: python tools/transcription/sys_data.py work/sys/lf_paste.txt work/sys
# Writes <out>/pages.json (the parsed pages), <out>/data.json (sections, titles, vars), <out>/report.json.
# Reads the 1755 OCR from <out> (archive.org systemmoralphilo01hutc and 02hutc, djvu text) to tell a continued note from the text.
#
# The paste keeps the PDF's layout in plain text: pages are separated by blank lines; a page is the running head (or the page number
# alone on a chapter's first page), the text, the notes (the editors' numbered notes and Hutcheson's *, †, ‡, §, ||), and at the end the
# marginal titles, in narrow lines. Lines end with \r; \x02 stands where a word was hyphenated at a line end. The 1755 page breaks
# stand as <n> (<ii>–<xlviii> in the preface).
# The editors' notes are left out; their calls are found on the page of the note. The notes that report a reading of the manuscript
# (GUL MS Gen. 110: "GUL Ms., p. n: ...") become the manuscript layer. The editors' [bracketed] additions inside Hutcheson's notes
# are removed; where one reports the manuscript it becomes a layer item too.
import collections, html, json, os, re, sys

PASTE, OUT = sys.argv[1], sys.argv[2]
SYM = ('||', '*', '†', '‡', '§')
HEAD = [r'\d+ Book I\.\d ', r'\d+ Book II\. ', r'\d+ Book III\. ', r'Chap\. \d+\. .*\D\d+\s*$', r'\d+\s*$',
        r'\d+ Preface by William Leechman', r'Preface by William Leechman \d+', r'\d+ the subscribers', r'the subscribers \d+']
TERM = '.?!:;)]”’'


def plines(page):
    out = []
    for l in page.split('\n'):
        l = l[:-1] if l.endswith('\r') else l
        # a word hyphenated at the foot of the text is joined to whatever line comes next (a note, a margin): cut it there,
        # keeping \x02 on the fragment (its word goes on at the top of the next page)
        out += [x for x in re.split(r'(?<=\x02)(?=[A-Z0-9*†‡§|‘“])', l)]
    return out


def parts(l): return [p.rstrip() for p in l.split('\x02')]


def kind(l):
    """S short, B body width, N note width, A between. A logical line may hold several printed lines (\x02, or a lost break)."""
    ws = [len(p) for p in parts(l.replace('\xad', ''))]
    full = [w / max(1, round(w / 72)) for w in ws if w >= 58]
    if not full: return 'S'
    e = max(full)
    return 'B' if e <= 77.5 else 'N' if e >= 79 else 'A'


def strip_call(t): return re.sub(r'(?<=[^\d\s])\d{1,2}$', '', t.rstrip())


def ends_open(t):
    t = strip_call(t)
    return not t or t[-1] not in TERM


# corrections to the paste: (old, new); each old occurs once
FIX = [
    ('obtaining moral62', 'obtaining moral6'),      # a stray figure after the call (1755: "moral approbation")
    ('the selfish 6 desires', 'the selfish6 desires'),  # a call set apart
    ('e<105 12>ducation', 'e<105>12ducation'),       # the call of note 12 (on the misprinted page number) inside the page mark
    ('9 GUL Ms., p.\xa0284', '9. GUL Ms., p.\xa0284'),  # a note number without its full stop
    ('Archbishop King,93the', 'Archbishop King,9 the'),  # a stray figure after the call
    ('impossible, 24 but', 'impossible,24 but'),     # a call set apart
    ('\nIf the legal names of our crown', '\n<59> If the legal names of our crown'),  # vol. II p. 59, unmarked: its first words in the 1755 copy
]
raw = open(PASTE, encoding='utf-8').read()
for a, b in FIX:
    assert raw.count(a) == 1, a
    raw = raw.replace(a, b)
PAGES = re.split(r'\n\n+', raw)


# the 1755 print, as archive.org's OCR has it: a line whose word triples are mostly not in it is the editors' (a note), not Hutcheson's
def owords(t):
    t = re.sub(r'\ue000\d+\ue001', '', t).lower().replace('\x02', '').replace('\xad', '').replace('s', 'f')
    return re.findall(r'[a-z]+', t)


OW = []
for v in (1, 2): OW += owords(open(os.path.join(OUT, 'systemmoralphilo0%dhutc.txt' % v), encoding='utf-8', errors='replace').read())
OG = {' '.join(OW[i:i + 3]) for i in range(len(OW) - 2)}


def hit(l):
    w = owords(l)
    if len(w) < 5: return None
    g = [' '.join(w[k:k + 3]) for k in range(len(w) - 2)]
    return sum(x in OG for x in g) / len(g)

i0 = next(i for i, p in enumerate(PAGES) if 'TO THE RIGHT REVEREND' in p)
i1 = next(i for i, p in enumerate(PAGES) if re.search(r'^THE END\s*$', p, re.M))


def call_rx(n):
    ns = re.escape(str(n))
    return re.compile(r'(?<=[^\s\d\x02<\ue000])%s(?![\d>\ue001])|^%s$|^%s (?=[A-Za-z‘“(])' % (ns, ns, ns), re.M)   # (not a page mark <n>)


def has_call(lines, n):
    t = '\n'.join(lines)
    if isinstance(n, int): return bool(call_rx(n).search(t))
    return n in t


def narrow(l, nexp=None):
    """A line of a marginal title: narrow, and no figures but a note call at its end (a margin may start '1. ')."""
    t = strip_call(l)
    if re.fullmatch(r'\d{1,2}', t.strip()): return True    # a call on a line of its own
    if re.match(r'(\*|†|‡|§|\|\|) ?[A-Z‘’“(\d]', t): return False   # a short note of Hutcheson's
    if not t.strip() or not all(len(p) <= 24 for p in parts(t)): return False
    mm = re.match(r'(\d+)\.\s?\S', t)
    if mm: return nexp is not None and not (nexp <= int(mm.group(1)) <= nexp + 25)
    return not re.search(r'\d', t)


def narrow_run(L, lo, hi, nexp=None):
    """Start of the trailing run of narrow lines in L[lo:hi]."""
    m = hi
    while m - 1 >= lo and narrow(L[m - 1], nexp): m -= 1
    return m


pages = []
report_displaced = []
state = {'nexp': 1, 'open': None, 'last': None}
report_cont = []


# lines of a continued note that the rules below would leave in the text (checked against the 1755 print)
NOTE_LINES = ['practises, consequent upon corrupt tenets']   # Liberty Fund p. 572: the end of a manuscript reading (n. 5)


def notey(l, prev=None):
    """A line of a note continued from the page before: note width, or not in the 1755 print."""
    if any(l.startswith(x) for x in NOTE_LINES): return True
    if re.search(r'<[ivxl\d ]+>|[*†‡§]', l): return False    # a 1755 page mark, a call of Hutcheson's: the text
    k, h = kind(l), hit(l)
    if k == 'N': return True
    if k == 'A': return h is None or h < 0.5
    if h is None: return False
    if prev is not None and kind(prev) == 'N':
        hp = hit(prev)
        if h < 0.35 or (hp is not None and hp < 0.2 and h < 0.6): return True    # after a line of the editors'
    return h < 0.25
for pi in range(i0, i1 + 1):
    L = plines(PAGES[pi]); L = [l for l in L if l.strip() not in ('}', '')]
    rec = {'pi': pi, 'lf': None, 'head': '', 'heading': None, 'title': [], 'body': [], 'notes': [], 'cont': [], 'margin': [], 'amb': None}
    k = 0
    if L and any(re.match(h, L[0]) for h in HEAD):
        rec['head'] = L[0]; m = re.search(r'(\d+)\s*$', L[0]) or re.match(r'(\d+)', L[0]); rec['lf'] = int(m.group(1)); k = 1
    if k < len(L) and '�' in L[k]:
        rec['heading'] = L[k].strip('� \t'); k += 1
        if rec['heading'].startswith('book') or not (pages and (pages[-1]['heading'] or '').startswith('book')): state['nexp'] = 1
        # (a chapter after a book page goes on with its numbers)
        while k < len(L) and len(L[k].rstrip()) <= 55 and not re.match(r'[IVXL]+\. ', L[k]) and not re.match(r'\d+\. [A-Z]', L[k]):
            rec['title'].append(L[k]); k += 1
    elif k < len(L) and L[k].strip() in ('the preface', 'the subscribers') and not re.search(r'Preface by|subscribers', rec['head']):
        rec['heading'] = L[k].strip(); k += 1; state['nexp'] = 1
        if rec['heading'] == 'the preface':
            while k < len(L) and len(L[k].rstrip()) <= 55: rec['title'].append(L[k]); k += 1
    elif k < len(L) and L[k].startswith('TO THE RIGHT REVEREND'):
        rec['heading'] = 'dedication'; state['nexp'] = 1
    R = L[k:]
    subs = rec['heading'] == 'the subscribers' or 'subscribers' in rec['head']

    def start_of(l):
        mm = re.match(r'(\d+)\.(?: |(?=[A-Z‘“]))', l)
        if mm: return ('ed', int(mm.group(1)))
        if l.startswith('† mandator. ['): return ('h', '†')    # Liberty Fund p. 374: the one note of Hutcheson's that starts in lower case
        for sy in SYM:
            if re.match(re.escape(sy) + r' ?[A-Z‘’“(\d]', l): return ('h', sy)
        return None

    # the notes begin at the first start with the expected number (or Hutcheson's mark) whose text has note width
    b = len(R)
    for j in range(len(R)):
        ns = start_of(R[j])
        if not ns or (ns[0] == 'ed' and ns[1] != state['nexp']): continue
        if ns[0] == 'ed' and any(start_of(R[jj]) == ns for jj in range(j + 1, len(R))): continue
        # its call stands in the text above it, in the title or in a margin (narrow lines anywhere below)
        in_head = rec['heading'] and ns[0] == 'ed' and re.search(r'\s%d\s*$' % ns[1], rec['heading'])
        if not in_head and not has_call(R[:j] + rec['title'] + [x for x in R[j:] if narrow(x, state['nexp'])], ns[1]): continue
        b = j; break
    pre, post = R[:b], R[b:]
    # marginal titles: the narrow run at the end of the page, and the one at the end of the text before the notes
    mpost, mpre = [], []
    if post:
        m2 = max(1, narrow_run(post, 0, len(post), state['nexp']))   # the first note line is never a margin
        mpost = post[m2:]; post = post[:m2]
        while mpost and re.fullmatch(r'\d{1,2}', mpost[0].strip()): post.append(mpost.pop(0))
        # a short line finishing an unfinished note line is the note's end
        if mpost and kind(post[-1]) in 'BNA' and ends_open(post[-1]) and not ends_open(mpost[0]) and \
                (not mpost[0][:1].isupper() or re.search(r'\d', strip_call(mpost[0])) or
                 (post[-1].count('“') > post[-1].count('”') and '”' in mpost[0])): post.append(mpost.pop(0))
    if not subs:
        m1 = narrow_run(pre, 0, len(pre), state['nexp'])
        mpre = pre[m1:]; pre = pre[:m1]
        while mpre and re.fullmatch(r'\d{1,2}', mpre[0].strip()): pre.append(mpre.pop(0))
        # after an unfinished text line, the first narrow line is a margin only if the next page goes on with the sentence
        if mpre and pre and kind(pre[-1]) in 'BNA' and ends_open(pre[-1]): rec['amb'] = True
    marg = mpre + mpost
    displaced = [x for x in marg if re.search(r'[*†‡§]', x)]
    marg = [x for x in marg if x not in displaced]
    # a note continued from the page before: lines of note width at the end of the text
    # (with no note open, as when a note's line ended with a full stop: a run with a line of note width, and one mostly not in the 1755 print)
    c = len(pre)
    tgt = state['open'] or state['last']
    if tgt is not None:
        while c - 1 >= 0:
            l, prev = pre[c - 1], pre[c - 2] if c - 2 >= 0 else None
            if re.fullmatch(r'\d{1,2}', l.strip()): break    # a note call on a line of its own
            if notey(l, prev): c -= 1; continue
            hl = hit(l)
            if kind(l) == 'S' and prev is not None and notey(prev, pre[c - 3] if c - 3 >= 0 else None) and (hl is None or hl < 0.5): c -= 1; continue
            if c == len(pre) and kind(l) == 'S' and state['open'] is not None and ends_open(state['open']['lines'][-1]): c -= 1; continue
            break
        if state['open'] is None and c < len(pre):
            run = pre[c:]
            if not any(kind(x) in 'NA' for x in run) or min((hit(x) for x in run if hit(x) is not None), default=1) >= 0.35: c = len(pre)
    if c < len(pre) and (state['open'] is None or any(kind(x) != 'N' for x in pre[c:])): report_cont.append((pi, len(pre) - c, state['open'] is None))
    # a page set out notes first: the text comes after the notes, from a line in the 1755 print after a closed note line
    ptext = []
    if not pre[:c] and post:
        for j in range(1, len(post)):
            if start_of(post[j]) or ends_open(post[j - 1]) or kind(post[j]) not in 'BS': continue
            h, h2 = hit(post[j]), hit(post[j + 1]) if j + 1 < len(post) else None
            if h is not None and h >= 0.6 and (h2 is None or h2 >= 0.5):
                ptext = post[j:]; post = post[:j]; break
    # a narrow line after the continued note is its last line, not a margin
    if c < len(pre) and rec['amb'] and marg and marg[0] == mpre[0]: pre.append(marg.pop(0)); rec['amb'] = None
    rec['body'] = pre[:c] + ptext + displaced; rec['cont'] = pre[c:]; rec['margin'] = marg
    if ptext: report_displaced.append((pi, 'text after the notes', len(ptext)))
    if rec['cont'] and state['open'] is None: state['open'] = tgt
    if displaced: report_displaced.append((pi, displaced))
    if rec['cont']: state['open']['lines'] += rec['cont']
    cur = None
    hcount = collections.Counter()
    def mark_ok(sy):
        # a note of Hutcheson's needs its mark in the text of the page, once for each note with that mark
        return sum(x.count(sy) for x in rec['body'] + rec['margin'] + rec['title']) > hcount[sy]
    for l in post:
        ns = start_of(l)
        if ns and ns[0] == 'h' and not mark_ok(ns[1]): ns = None
        if ns and ns[0] == 'h': hcount[ns[1]] += 1
        if ns and (ns[0] == 'h' or ns[1] == state['nexp']):
            if ns[0] == 'ed': state['nexp'] += 1
            cur = {'kind': ns[0], 'n': ns[1], 'lines': [l], 'pi': pi}; rec['notes'].append(cur)
        elif cur is not None: cur['lines'].append(l)
        else: rec['cont'].append(l); state['open'] and state['open']['lines'].append(l)
    # the note going on to the next page: the last one on the page that ends unfinished
    if rec['notes']: state['last'] = rec['notes'][-1]
    cand = rec['notes'][::-1] + ([state['open']] if rec['cont'] and state['open'] else [])
    state['open'] = next((x for x in cand if ends_open(x['lines'][-1])), None)
    pages.append(rec)

# ambiguous first margin lines after an unfinished text line: margin if the next page goes on with the sentence
for a, nx in zip(pages, pages[1:] + [None]):
    if not a['amb']: continue
    first = (nx['body'] or [''])[0] if nx else ''
    head = a['margin'][0]
    if first[:1].islower() or first[:1] in ',;:' or a['body'][-1].endswith('\x02') or ends_open(head): a['amb'] = 'margin'
    else: a['body'].append(a['margin'].pop(0)); a['amb'] = 'text'

# the dedication has no margins: its narrow last line is the signature
for a in pages:
    if a['heading'] == 'dedication': a['body'] += a['margin']; a['margin'] = []

json.dump(pages, open(os.path.join(OUT, 'pages.json'), 'w'), ensure_ascii=False, indent=0)
print('displaced text lines', report_displaced)
print('continued notes found by the 1755 print', report_cont)
print('pages', len(pages), 'notes', sum(len(p['notes']) for p in pages), 'ed', sum(1 for p in pages for n in p['notes'] if n['kind'] == 'ed'),
      'h', sum(1 for p in pages for n in p['notes'] if n['kind'] == 'h'), 'cont', sum(1 for p in pages if p['cont']),
      'margin lines', sum(len(p['margin']) for p in pages), 'amb', collections.Counter(p['amb'] for p in pages))


# ---------------------------------------------------------------- stage 2: calls, notes, text streams
EDN = []    # the editors' notes, in order: {'g', 'n', 'pi', 'text', 'ms', 'chap'}
CALL = '%d'
report = collections.defaultdict(list)


def join_lines(lines):
    """Join printed lines: \x02 joins a hyphenated word, a hyphen or a dash at a line end joins without a space."""
    out = ''
    for l in lines:
        l = l.rstrip()
        if not out: out = l.lstrip(); continue
        if out.endswith('\x02'): out = out[:-1] + l.lstrip()
        elif out.endswith(('-', '—', '–')) and not out.endswith(' -'): out += l.lstrip()
        else: out += ' ' + l.lstrip()
    return out


def bracket_free(t):
    """Hutcheson's notes without the editors' [additions]; the additions are returned for the manuscript layer."""
    adds = re.findall(r'\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*(?:\]|$)', t)    # (one left open runs to the end)
    for a in adds: t = t.replace(a, '')
    return re.sub(r'\s+([.,;:])', r'\1', re.sub(r' {2,}', ' ', t)).strip(), adds


chap = None
for p in pages:
    if p['heading'] and p['heading'] != 'the subscribers': chap = p['heading']
    p['chap'] = chap
    eds = [n for n in p['notes'] if n['kind'] == 'ed']
    for n in eds:
        n['g'] = len(EDN)
        txt = join_lines(n['lines'])
        EDN.append({'g': n['g'], 'n': n['n'], 'pi': p['pi'], 'chap': chap, 'text': re.sub(r'^\d+\.\s?', '', txt), 'ms': 'GUL Ms' in txt.split(':')[0]})
    # find each call on its page: in the text in order, else in the title, the margins, Hutcheson's notes
    segs = {'body': '\n'.join(p['body']), 'title': '\n'.join(p['title']), 'margin': '\n'.join(p['margin']),
            'h': '\n'.join('\n'.join(n['lines']) for n in p['notes'] if n['kind'] == 'h')}
    if p['heading'] and re.search(r'\s\d+\s*$', p['heading']): segs['heading'] = p['heading']
    pos = 0
    for n in eds:
        rx = call_rx(n['n']); done = False
        m = rx.search(segs['body'], pos)
        if m:
            segs['body'] = segs['body'][:m.start()] + CALL % n['g'] + segs['body'][m.end():].lstrip(' ') if m.group().endswith(' ') else \
                segs['body'][:m.start()] + CALL % n['g'] + segs['body'][m.end():]
            pos = m.start() + len(CALL % n['g']); done = True; n['at'] = 'body'
        else:
            for sg in ('title', 'margin', 'h', 'heading'):
                t = segs.get(sg, '')
                m = rx.search(t) if sg != 'heading' else re.search(r'\s(%d)\s*$' % n['n'], t)
                if m:
                    a, b = m.span(1) if sg == 'heading' else m.span()
                    segs[sg] = t[:a] + CALL % n['g'] + t[b:]; done = True; n['at'] = sg; break
        if not done: report['call not found'].append((p['pi'], n['n'], chap))
    # own-line calls: the marker stands alone on a line; join it to the line before
    for sg in segs:
        # (a line going on with a space is the rest of the same printed line: the call split it)
        n_split = len(re.findall(r'\n\d+\n ', segs[sg])); report['printed line split by a call, joined'].append(n_split) if n_split else None
        segs[sg] = re.sub(r'\n(\d+)\n ', r'\1 ', segs[sg])
        segs[sg] = re.sub(r'\n(\d+)\n', r'\1\n', segs[sg])
        segs[sg] = re.sub(r'\n(\d+)$', r'\1', segs[sg])
    p['body'] = segs['body'].split('\n') if segs['body'] else []
    p['title'] = segs['title'].split('\n') if segs['title'] else []
    p['margin'] = segs['margin'].split('\n') if segs['margin'] else []
    p['heading_called'] = segs.get('heading')
    hl = segs['h'].split('\n') if segs['h'] else []
    for n in p['notes']:
        if n['kind'] == 'h': n['lines'] = hl[:len(n['lines'])]; hl = hl[len(n['lines']):]

print('editors\' notes', len(EDN), 'manuscript notes', sum(e['ms'] for e in EDN), 'calls not found', len(report['call not found']))
print(report['call not found'][:20])


# ---------------------------------------------------------------- stage 3: paragraphs, units, margins, notes
ROMAN = {'i': 1, 'v': 5, 'x': 10, 'l': 50}


def roman(s):
    s = s.lower(); v = 0
    for a, b in zip(s, s[1:] + ' '):
        v += -ROMAN[a] if b != ' ' and ROMAN[b] > ROMAN[a] else ROMAN[a]
    return v


SCAN_URL = {'I': 'https://archive.org/details/systemmoralphilo01hutc/page/n%d/mode/1up',
            'II': 'https://archive.org/details/systemmoralphilo02hutc/page/n%d/mode/1up'}


def scan_no(vol, printed):
    """The archive.org leaf number of a 1755 page (vol. I systemmoralphilo01hutc, vol. II systemmoralphilo02hutc), as in the items'
    page_numbers.json. The BookReader's page index (/page/n...) is one less."""
    if vol == 'I' and not printed.isdigit(): return roman(printed) + 10
    return int(printed) + (66 if vol == 'I' else 10)


def bare(l):
    # the line without call markers, page marks, Hutcheson's note marks and edge spaces
    t = re.sub(r'\ue000\d+\ue001|<\s?(?:\d+|[ivxl]+)\s?>', '', l)
    return re.sub(r'[*†‡§|\s]+$', '', re.sub(r'^[*†‡§|\s]+', '', t))


# lines that stand alone: the preface signature, the book and volume ends, and the lines of the two Latin verse quotations (pp. 156, 236 of vol. I)
OWN_LINE = re.compile(r'W\. Leechman\.|glasgow-college,|Dec\. 24\. 1754\.|the end of the \w+ (?:book|volume)|Si quis,? (?:quae|in adversum)|———num triste|Quicquam\? nonne')


def width_end(l):
    return len(parts(re.sub(r'\d+', '', l))[-1])


STOP = set('the and of to in a that is as be it by for or not are which this with their our his from have they all any we its but so these those such more than other own may can will shall very most what when where there whose some each one upon them been were also'.split())


def stems(t): return {w[:5] for w in re.findall(r'[a-z]+', t.lower().replace('\x02', '')) if len(w) > 3 and w not in STOP}


# units: Ded, Pref.n, Subs, then Book.Chap.Sec; every paragraph keeps its page, its lines, and whether it starts on the page
paras = []      # {'pi', 'lines', 'unit' (later), 'top': continues from the page before}
book = None; cur_ch = None; chapters = []; titles = {}; parts_head = {}
for p in pages:
    h = p['heading']
    if h == 'dedication': cur_ch = {'key': 'Ded', 'paras': []}; chapters.append(cur_ch)
    elif h == 'the preface': cur_ch = {'key': 'Pref', 'paras': []}; chapters.append(cur_ch); titles['Pref'] = join_lines(p['title'])
    elif h == 'the subscribers': cur_ch = {'key': 'Subs', 'paras': []}; chapters.append(cur_ch)
    elif h and h.startswith('book'):
        mm = re.match(r'book (i+|I)\.? ?(part ii)?', h)
        book = {'i': 'I', 'ii': 'II', 'iii': 'III', 'I': 'I'}[mm.group(1)]
        t = re.sub(r'\d+', '', join_lines(p['title']))
        if mm.group(2): parts_head['I.6'] = 'Part II. ' + t
        else: titles[book] = 'Book %s. %s' % (book, t)
        continue
    elif h and h.startswith('chapter'):
        n = roman(h.split()[1]); key = '%s.%d' % (book, n)
        cur_ch = {'key': key, 'paras': []}; chapters.append(cur_ch)
        titles[key] = 'Chapter %s. %s' % (h.split()[1].upper(), re.sub(r'\d+', '', join_lines(p['title'])))
    p['ch'] = cur_ch['key']
    lines = p['body']
    for j, l in enumerate(lines):
        # a section number at a line start begins a paragraph when it is the next number (or skips one)
        mm = re.match(r'([IVXL]+)(?:\.|\s(?=\[))(?:\s*\[[IVXL]+\]\.?)?\s*(?:\ue000\d+\ue001)?\s*[A-Z‘“’\d\[]', l)
        if mm and cur_ch['key'] not in ('Ded', 'Subs', 'Pref') and roman(mm.group(1)) in (cur_ch.get('secv', 0) + 1, cur_ch.get('secv', 0) + 2):
            if cur_ch['paras']: cur_ch['paras'][-1]['end'] = True
            cur_ch['secv'] = roman(mm.group(1))
        elif mm and cur_ch['paras'] and roman(mm.group(1)) == cur_ch.get('secv', -1) and \
                re.sub(r'\ue000\d+\ue001', '', cur_ch['paras'][-1]['lines'][-1]).rstrip()[-1:] in '.?!:”':
            cur_ch['paras'][-1]['end'] = True    # the print repeats a number
        new = not cur_ch['paras'] or cur_ch['paras'][-1]['end'] or bool(OWN_LINE.match(bare(l)))
        # a line that starts lowercase continues a paragraph that a short line seemed to close
        if new and cur_ch['paras'] and cur_ch['paras'][-1]['end'] == 'soft' and re.match(r'[a-z]', bare(l)): new = False
        if new: cur_ch['paras'].append({'pi': p['pi'], 'lines': [], 'end': False, 'pages': [p['pi']]})
        para = cur_ch['paras'][-1]
        if p['pi'] not in para['pages']: para['pages'].append(p['pi'])
        para['lines'].append(l)
        # a short line ends a paragraph only when it ends a sentence
        short = width_end(l) < 62 and not l.endswith('\x02') and bare(l)[-1:] in '.?!:”’)'
        para['end'] = 'soft' if short else False
        if cur_ch['key'] == 'Subs' or OWN_LINE.match(bare(l)): para['end'] = True
        # the dedication: address and closing lines are paragraphs each; the full-width body is one
        if cur_ch['key'] == 'Ded': para['end'] = width_end(l) < 60

# sections
units = []; flags = collections.defaultdict(list)
SEC = re.compile(r'^(?P<num>[IVXL]+)(?P<dot>\.)?\s*(?P<br>\[[IVXL]+\]\.?)?\s*')
for ch in chapters:
    k = ch['key']
    if k in ('Ded', 'Subs'):
        units.append({'id': k, 'kind': 'front', 'paras': ch['paras']}); continue
    if k == 'Pref':
        # one unit a paragraph; the signature lines at the end (name, place, date) go with the last paragraph
        groups = [[pa] for pa in ch['paras']]
        while len(groups) > 1 and all(len(join_lines(pa['lines'])) < 40 for pa in groups[-1]):
            last = groups.pop(); groups[-1] = groups[-1] + last
        for i, g_ in enumerate(groups, 1): units.append({'id': 'Pref.%d' % i, 'kind': 'front', 'paras': g_, 'unnumbered': True})
        continue
    secs = []; prev = 0
    for pa in ch['paras']:
        t = join_lines(pa['lines'])
        m = SEC.match(t)
        v = roman(m.group('num')) if m and (m.group('dot') or m.group('br')) else None
        if v is not None and v in (prev + 1, prev, prev + 2) and (prev or v in (1, 2)):
            label = m.group('num')
            if m.group('br'): flags['bracket numeral'].append((k, label, m.group('br')))
            sid = '%s.%d' % (k, v)
            if v == prev:
                sid += 'b'; flags['repeated number'].append(sid)
            if v == prev + 2 and prev: flags['skipped number'].append('%s.%d' % (k, v - 1))
            if not secs and v == 2: secs.append({'id': '%s.1' % k, 'label': 'I', 'unnumbered': True, 'paras': []})
            secs.append({'id': sid, 'label': label, 'paras': [pa]}); prev = v; pa['strip'] = m.end()
            continue
        if not secs: secs.append({'id': '%s.0' % k, 'label': '', 'unnumbered': True, 'paras': []})
        secs[-1]['paras'].append(pa)
    # an opening without number: a preamble (.0) before I., or section I without its number before II.
    if secs and secs[0]['id'].endswith('.0') and len(secs) > 1 and secs[1]['label'] == 'II':
        secs[0]['id'] = '%s.1' % k; secs[0]['label'] = 'I'; secs[0]['unnumbered'] = True
    if secs and secs[0]['id'].endswith('.1') and secs[0].get('unnumbered') and not secs[0]['paras']:
        secs.pop(0)
    for s_ in secs:
        units.append(dict(s_, kind='section'))
for u in units:
    for pa in u['paras']: pa['unit'] = u['id']

print('units', len(units), collections.Counter(u['kind'] for u in units), 'preambles', [u['id'] for u in units if u['id'].endswith('.0')])
print('unnumbered sections', [u['id'] for u in units if u.get('unnumbered') and u['kind'] == 'section'])
print({k: v for k, v in flags.items()})


# ---------------------------------------------------------------- stage 4: margins to sections
para_of_page = collections.defaultdict(list)
for ch in chapters:
    for k, pa in enumerate(ch['paras']):
        pa['ch'] = ch['key']
        for pi in pa['pages']: para_of_page[pi].append(pa)
first_para = {}
for u in units:
    if u['paras']: first_para[id(u['paras'][0])] = u


def split_titles(lines):
    out = []; cur = []
    for l in lines:
        cur.append(l)
        if re.sub(r'\d+', '', l).rstrip()[-1:] in '.;?!:': out.append(cur); cur = []
    if cur: out.append(cur)
    return [join_lines(t) for t in out]


def call_page_para(pi, g):
    for j, pa in enumerate(para_of_page[pi]):
        if any(CALL % g in l for l in pa['lines']): return j
    return None


assigned = collections.defaultdict(list)    # unit id -> titles
margin_report = []
for p in pages:
    if not p['margin'] or p['pi'] not in para_of_page: continue
    T = split_titles(p['margin']); C = para_of_page[p['pi']]
    # candidate paragraphs: what of them stands on this page
    info = []
    for pa in C:
        here = [l for l, pg in zip(pa['lines'], pa.get('lpages', [])) if pg == p['pi']] if pa.get('lpages') else pa['lines']
        info.append({'sec': id(pa) in first_para and first_para[id(pa)]['kind'] == 'section', 'start': pa['pi'] == p['pi'],
                     'stems': stems(' '.join(here)[:400])})
    # bounds from the calls: a title with the call of note n stands between the calls of n-1 and n+1
    lo_hi = []
    for t in T:
        lo, hi = 0, len(C) - 1
        for g in map(int, re.findall(r'(\d+)', t)):
            n = EDN[g]['n']
            for e in EDN:
                if e['pi'] == p['pi'] and e['chap'] == EDN[g]['chap']:
                    j = call_page_para(p['pi'], e['g'])
                    if j is None: continue
                    if e['n'] < n: lo = max(lo, j)
                    if e['n'] > n: hi = min(hi, j)
        lo_hi.append((lo, max(lo, hi)))
    n, m = len(T), len(C)
    NEG = -1e9
    def gain(i, j, first):
        if not (lo_hi[i][0] <= j <= lo_hi[i][1]): return NEG
        st = stems(T[i]); sim = len(st & info[j]['stems']) / max(1, len(st))
        base = (3 if info[j]['sec'] else 1 if info[j]['start'] else 0) if first else -0.5
        return base + 2 * sim
    def skip(a, b): return -1.5 * sum(1 for j in range(a, b) if info[j]['sec'])
    dp = [[NEG] * m for _ in range(n)]; bk = [[None] * m for _ in range(n)]
    for j in range(m): dp[0][j] = skip(0, j) + gain(0, j, True)
    for i in range(1, n):
        for j in range(m):
            for jp in range(j + 1):
                v = dp[i - 1][jp] + (gain(i, j, False) if jp == j else skip(jp + 1, j) + gain(i, j, True))
                if v > dp[i][j]: dp[i][j] = v; bk[i][j] = jp
    j = max(range(m), key=lambda j: dp[n - 1][j] + skip(j + 1, m))
    seq = [j]
    for i in range(n - 1, 0, -1): j = bk[i][j]; seq.append(j)
    seq.reverse()
    for t, j in zip(T, seq):
        assigned[C[j]['unit']].append(t)
        margin_report.append((p['pi'], C[j]['unit'], re.sub(r'\d+', '', t)))

secs = [u for u in units if u['kind'] == 'section']
print('margin titles', len(margin_report), 'sections with titles', sum(1 for u in secs if assigned[u['id']]), 'of', len(secs),
      'titles per section', collections.Counter(len(assigned[u['id']]) for u in secs))
json.dump(margin_report, open(os.path.join(OUT, 'margins.json'), 'w'), ensure_ascii=False, indent=0)


# ---------------------------------------------------------------- stage 5: Hutcheson's notes, pages, manuscript readings, data.json
def clean(t):
    t = t.replace('\x02', '').replace('\xad', '').replace('\xa0', ' ')
    return re.sub(r' {2,}', ' ', t)


FIXT = [('dublin,', 'Dublin,'), ('glasgow-college,', 'Glasgow-College,')]   # small capitals of the Liberty Fund text

# Hutcheson's (and Leechman's) notes go to the unit where their mark first stands on their page
hnotes = collections.defaultdict(list)
for p in pages:
    hs = [n for n in p['notes'] if n['kind'] == 'h']
    if not hs: continue
    paras_here = [pa for pa in para_of_page.get(p['pi'], [])]
    used = collections.Counter()
    for n in hs:
        mark = n['n']; target = None; cnt = 0
        for pa in paras_here:
            c = sum(l.count(mark) for l in pa['lines'])
            if cnt + c > used[mark]: target = pa['unit']; break
            cnt += c
        used[mark] += 1
        if target is None: target = (paras_here[-1]['unit'] if paras_here else None); report['note mark not found'].append((p['pi'], mark))
        txt, adds = bracket_free(clean(join_lines(n['lines'])))
        pm = re.search(r'<\s?(\d+|[ivxl]+)>', txt)
        if pm: report['page mark in a note, dropped'].append((p['pi'], mark, pm.group()))
        txt = re.sub(r'\s*<\s?(\d+|[ivxl]+)>\s*', ' ', txt)
        txt = txt[len(mark):].strip()
        for a, b in FIXT: txt = txt.replace(a, b)
        hnotes[target].append({'mark': mark, 'text': txt, 'adds': adds, 'pi': p['pi']})

PB = re.compile(r'<\s?(\d+|[ivxl]+)\s?>')    # (one is printed '<100 >')
TAG_OPEN, TAG_CLOSE = '', ''
vol, printed = 'I', ''
pages_seen = []
sections, vars_ = [], []


def find_anchor(text, pos, quotes):
    """The span of the 1755 words a manuscript note speaks of: the quoted phrase nearest before the call; else the word before it."""
    best = None
    for q in quotes:
        q = q.split('. . .')[0].split('…')[0].strip(' .,;:')
        toks = re.findall(r"[A-Za-z’']+|[^\sA-Za-z’']", q)
        if not toks: continue
        sep = r'[\s\x02]*(?:<\s?\w+>[\s\x02]*|\d+[\s\x02]*)?'
        rx = re.compile(sep.join(re.escape(t) for t in toks), re.I)
        for m in rx.finditer(text, max(0, pos - 700), pos + 5):
            if m.end() <= pos + 5 and (best is None or m.end() > best[1]): best = (m.start(), m.end())
    if best: return best, True
    m = list(re.finditer(r'[A-Za-z’\-]+', text[:pos]))
    return ((m[-1].start(), m[-1].end()) if m else (pos, pos)), False


def ms_type(t):
    if re.search(r'insertion|addition|interpolation|is inserted|added', t): return 'added in the manuscript'
    if re.search(r'revision|correction|corrected|replac|at first read|originally|changed to|instead of', t): return 'replaced in the manuscript'
    if re.search(r'crossed out|deleted|erased|lined through|cancelled|struck out', t): return 'deleted in the manuscript'
    return 'manuscript'


def ms_sentences(t):
    """Of an editors' [addition] to a note of Hutcheson's, the sentences on the manuscript."""
    ss = re.split(r'(?<=[.”])\s+(?=[A-Z“])', t)
    return ' '.join(x for x in ss if re.search(r'GUL|\bMs\.|manuscript', x))


ms_unplaced = []
ed_unit = {}   # editors' note -> the unit its call stands in (work/sys/ednotes.json: for finding loci, not for the edition)
for u in units:
    # the unit's text: its paragraphs, with the page marks
    paras_txt = []
    for pa in u['paras']:
        t = join_lines(pa['lines'])
        if u['kind'] == 'section' and pa is u['paras'][0] and u.get('label'):
            t = re.sub(r'^([IVXL]+)\.?\s*\[[IVXL]+\]\.?\s*', r'\1. ', t)   # the editors' corrected numbers dropped
        for a, b in FIXT: t = t.replace(a, b)
        paras_txt.append(t)
    if u['id'] == 'Subs': paras_txt = [' '.join(paras_txt)]
    text = ''.join(paras_txt)
    for g in map(int, re.findall(r'\ue000(\d+)\ue001', text + ' '.join(assigned.get(u['id'], [])) + ' '.join(n['text'] for n in hnotes.get(u['id'], [])))):
        ed_unit.setdefault(g, u['id'])
    # the manuscript readings: wrap their words
    spans = []
    for g in map(int, re.findall(r'(\d+)', text)):
        e = EDN[g]
        if not e['ms']: continue
        pos = text.index(CALL % g)
        quotes = re.findall(r'“([^”]+)”', e['text'])
        (a, b), found = find_anchor(text, pos, quotes)
        vid = '%s~m%d' % (u['id'], len([v for v in vars_ if v['unit'] == u['id']]))
        typ = ms_type(e['text'])
        vars_.append({'id': vid, 'unit': u['id'], 'type': typ, 'content': clean(e['text']), 'anchored': found, 'g': g})
        spans.append((a, b, vid))
    # the calls that are not in the text (title, margin) and the manuscript notes on them
    for e in EDN:
        if e['ms'] and CALL % e['g'] not in text and any(CALL % e['g'] in t for t in assigned.get(u['id'], [])):
            ms_unplaced.append((u['id'], e['g']))
            vid = '%s~m%d' % (u['id'], len([v for v in vars_ if v['unit'] == u['id']]))
            vars_.append({'id': vid, 'unit': u['id'], 'type': ms_type(e['text']), 'content': clean(e['text']), 'anchored': False,
                          'placed': False, 'g': e['g']})    # its call stands in a marginal title: shown under the unit
    # insert span tags from the end
    for a, b, vid in sorted(spans, key=lambda x: -x[0]):
        seg = text[a:b]
        cut = max(seg.rfind(''), max((m.end() for m in PB.finditer(seg)), default=-1))
        if cut >= 0: a = a + cut + (1 if seg[cut:cut + 1] == '' else 0)
        text = text[:a] + TAG_OPEN + vid + TAG_CLOSE + text[a:b] + '' + text[b:]
    text = re.sub(r'\d+', '', text)
    text = clean(text)
    # pages
    if u['id'] == 'Ded': vol, printed = 'I', ''
    elif u['id'] == 'Pref.1': vol, printed = 'I', 'i'
    elif u['id'] == 'Subs': vol, printed = 'I', ''
    elif u['id'] == 'I.1.1': vol, printed = 'I', '1'
    sc = {'Ded': 9, 'Subs': 61}.get(u['id']) if not printed else scan_no(vol, printed)
    pg = [{'vol': vol, 'scan': sc, 'printed': printed, 'leaf': sc - 1}]
    def pb(m):
        global vol, printed
        n = m.group(1).strip()
        if m.group(0) == '< 1>' or (n == '1' and vol == 'I' and printed and printed.isdigit() and int(printed) > 300): vol = 'II'
        printed = n
        sc = scan_no(vol, n)
        rec = {'vol': vol, 'scan': sc, 'printed': n, 'leaf': sc - 1}
        pg.append(rec)
        return '%s:%d:%s' % (vol, sc, n)
    text = PB.sub(pb, text)
    h = html.escape(text, quote=False)
    h = re.sub(r'([^:]+):(\d+):([^]+)', r'<span class="pb" data-pg="\1:\2"> \1 p. \3 </span>', h)
    h = re.sub(r'([^]+)', r'<span class="v73" data-v="\1">', h).replace('', '</span>')
    h = h.replace('', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h).strip()
    # a page break before a paragraph comes after the paragraph mark; one at the end of the unit belongs to the next unit, whose pages
    # begin there
    h = re.sub(r'(<span class="pb"[^>]*>[^<]*</span>)(<span class="para"></span>)', r'\2\1', h)
    m_end = re.search(r'\s*<span class="pb"[^>]*>[^<]*</span>\s*$', h)
    if m_end: h = h[:m_end.start()]; pg.pop(); report['page break at the end of a unit, moved on'].append(u['id'])
    rec = {'id': u['id'], 'book': u['id'].split('.')[0] if u['kind'] == 'section' else u['id'].split('.')[0],
           'chap': u['id'].split('.')[1] if u['kind'] == 'section' else '0',
           'para': u['id'].split('.')[-1] if u['id'].count('.') else '0', 'kind': u['kind'], 'html': h,
           'notes': [], 'pages': [dict(q, z=SCAN_URL[q['vol']] % q['leaf']) for q in pg], 'margin': ' · '.join(clean(re.sub(r'\d+', '', t)) for t in assigned.get(u['id'], []))}
    rec['citedBy'] = []
    if u.get('unnumbered'): rec['unnumbered'] = True
    if u.get('label'): rec['label'] = u['label']
    for n in hnotes.get(u['id'], []):
        nh = html.escape(n['text'], quote=False)
        rec['notes'].append({'mark': n['mark'], 'html': nh})
        for a in n['adds']:
            if 'GUL Ms' in a or 'the Ms.' in a:
                vid = '%s~m%d' % (u['id'], len([v for v in vars_ if v['unit'] == u['id']]))
                mt = ms_sentences(clean(a.strip('[]')))
                vars_.append({'id': vid, 'unit': u['id'], 'type': ms_type(mt), 'content': mt, 'anchored': False, 'note': len(rec['notes']) - 1})
                w = re.match(r'\S+', nh).group()
                rec['notes'][-1]['html'] = '<span class="v73" data-v="%s">%s</span>' % (vid, w) + nh[len(w):]
    sections.append(rec)

titles['I.6'] = parts_head['I.6'] + ' ' + titles['I.6'] if 'I.6' in parts_head else titles.get('I.6')
titles = {k: clean(v) for k, v in titles.items()}
data = {'sections': sections, 'titles': titles, 'rows': [],
        'vars': [{k: v[k] for k in ('id', 'unit', 'type', 'content', 'placed', 'note') if k in v} for v in vars_]}
json.dump(data, open(os.path.join(OUT, 'data.json'), 'w'), ensure_ascii=False, indent=1)
rep = {'units': len(sections), 'sections': sum(1 for s_ in sections if s_['kind'] == 'section'), 'flags': flags,
       'editors_notes': len(EDN), 'ms_notes': sum(e['ms'] for e in EDN), 'ms_items': len(vars_),
       'ms_anchored_by_quote': sum(v['anchored'] for v in vars_), 'ms_on_margin_or_title': ms_unplaced,
       'hutcheson_notes': sum(len(s_['notes']) for s_ in sections), 'margin_titles': len(margin_report),
       'report': {k: v for k, v in report.items()}}
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w'), ensure_ascii=False, indent=1)
json.dump([{'g': e['g'], 'unit': ed_unit.get(e['g']), 'text': clean(e['text'])} for e in EDN], open(os.path.join(OUT, 'ednotes.json'), 'w'), ensure_ascii=False, indent=0)
print({k: v for k, v in rep.items() if k not in ('flags',)})
