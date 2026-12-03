# en_extract_pdp.py <pdf> <out>: Burlamaqui, The Principles of Politic Law, Thomas Nugent's translation as printed in London 1763,
# edited by Petter Korkman (Liberty Fund, 2006), from Liberty Fund's PDF (1347_LFeBk.pdf) -> {unit id: {page, text}} and, apart,
# the editor's footnotes per unit (for the reuse gold set and the translation check; they are not published).
# Units: P<part>.<chapter>.<§>. Part headings carry an ornament (13.9 pt); chapter headings are spaced capitals at 13 pt
# ("c h a p t e r i v"); a § opens a paragraph with its roman number ("XIV."), accepted only as the next number in the
# chapter; the text before "II." in a chapter is § 1. Body text is 11.2 pt; running heads (y < 50), the editor's notes
# (9.5 pt), note calls (6.4 pt) and the 1763 page marks "<112>" are left out. Ligatures the PDF splits are joined.
import sys, re, json
import pymupdf as fitz
pdf, out = sys.argv[1:3]
d = fitz.open(pdf)
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(s):
    n = 0
    for i, c in enumerate(s):
        v = ROM[c]; n += -v if i + 1 < len(s) and ROM[s[i + 1]] > v else v
    return n
units, notes, cur = {}, {}, None
MIS = []; RESTART = []
def line_text(l):
    # the PDF often encodes no space between words of a justified line: put one where the gap between two glyphs is wide
    out = ''
    for s in l['spans']:
        if s['size'] < 9:
            out += '\x01' + ''.join(c['c'] for c in s['chars']) + '\x02'; continue
        prev = None
        for c in s['chars']:
            if prev is not None and c['c'] != ' ' and prev['c'] != ' ' and c['bbox'][0] - prev['bbox'][2] > 0.06 * s['size']: out += ' '
            out += c['c']; prev = c
    return out
part, chap, sec = 0, 0, 0
calls = {}   # note number -> unit
first = next(i for i in range(len(d)) if 'POLITIC LAW;' in d[i].get_text())
last = next(i for i in range(first, len(d)) if re.match(r'\s*(\d+\s*)?index\b', d[i].get_text().strip()[:30], re.I))
def add(u, t):
    if u['text'].endswith('-') and t[:1].islower(): u['text'] = u['text'][:-1] + t
    else: u['text'] += (' ' if u['text'] else '') + t
pend_note = None
for pi in range(first, last):
    pg = d[pi]; printed = None
    for b in pg.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans']; y = l['bbox'][1]; size = round(sp[0]['size'], 1); font = sp[0]['font']
            for s_ in sp: s_['text'] = ''.join(c['c'] for c in s_['chars'])
            t = ''.join(s['text'] for s in sp).strip()
            if y < 50:
                if re.fullmatch(r'\d+', t): printed = t
                continue
            if 'Arabesque' in font and re.search(r'part\s+([ivx]+)', t):
                part = rom(re.search(r'part\s+([ivx]+)', t).group(1).upper()); chap = 0; continue
            if abs(size - 13.0) < 0.3 and 'Regula' in font:
                m = re.fullmatch(r'chap(?:t)?er([ivxl]+)', t.replace(' ', '').lower())
                # chapters keep their printed numbers: Part II has no chapter VII in either print (VI is followed by VIII;
                # the French table of tome I calls it VII)
                if m:
                    prev = int(str(chap).replace('bis', '')); chap = rom(m.group(1).upper()); sec = 1; cur = None
                    if chap != prev + 1: MIS.append('P%d: chapter %d after %d' % (part, chap, prev))
                    continue
            if size > 12: continue                                   # titles
            if abs(size - 9.5) < 0.3:                                # the editor's notes
                m = re.match(r'(\d+)\.\s+(.*)', t)
                if m and int(m.group(1)) in calls: pend_note = int(m.group(1)); notes.setdefault(calls[pend_note], []).append({'n': pend_note, 'text': m.group(2)})
                elif pend_note and notes.get(calls.get(pend_note)): notes[calls[pend_note]][-1]['text'] += ' ' + t
                continue
            if not (10.8 < size < 11.6) or not part or not chap: continue
            lt = line_text(l)
            for c in re.findall(r'\x01\s*(\d+)\s*\x02', lt):
                if cur is not None: calls[int(c)] = cur['id']
            body = re.sub(r'\x01[^\x02]*\x02', '', lt)
            body = re.sub(r'<\s*\d+\s*>', '', body).strip()
            m = re.match(r'([IVXLC]+)\.\s+(.*)', body)
            if m and rom(m.group(1)) == sec + 1 and cur is not None:
                sec += 1; body = m.group(2)
            elif m and rom(m.group(1)) == 1 and sec == 1 and (cur is None or not cur['text']):
                body = m.group(2)
            elif m and rom(m.group(1)) == 1 and sec > 2 and cur is not None:
                # numbering restarts inside a chapter: the section on neutrality in Part IV ch. VIII (P4.8bis)
                chap = '%sbis' % chap; sec = 1; body = m.group(2); RESTART.append('P%d.%s after § %s' % (part, chap, cur['id'].rsplit('.', 1)[1]))
            uid = 'P%d.%s.%d' % (part, chap, sec)
            if cur is None or cur['id'] != uid:
                cur = units.setdefault(uid, {'id': uid, 'page': printed or '', 'text': ''})
            if body: add(cur, body)
LIG = {'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff', 'ﬃ': 'ffi', 'ﬄ': 'ffl'}
def fix(t):
    t = re.sub(r'([ﬁﬂﬀﬃﬄ]) (?=[a-z])', r'\1', t)
    for a, b in LIG.items(): t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()
for u in units.values(): u['text'] = fix(u['text'])
# §§ the English prints without their number, inside the § before: split where the French § begins
SPLIT = {'P1.8.10': ('To this part of the sovereignty we may refer', 'P1.8.11')}
for a, (at, b) in SPLIT.items():
    t = units[a]['text']; i = t.find(at)
    if i > 0 and b not in units:
        units[b] = {'id': b, 'page': units[a]['page'], 'text': t[i:]}; units[a]['text'] = t[:i].strip()
# §§ the English numbers where the French has none: merge into the § before and renumber the rest of the chapter
MERGE = ['P2.8.27']   # "As for the domestic interests of the state ..." is the second half of the French § XXVI
for b in MERGE:
    ch, n = b.rsplit('.', 1); n = int(n)
    units['%s.%d' % (ch, n - 1)]['text'] += ' ' + units.pop(b)['text']
    k = n + 1
    while '%s.%d' % (ch, k) in units:
        u = units.pop('%s.%d' % (ch, k)); u['id'] = '%s.%d' % (ch, k - 1); units[u['id']] = u
        notes_moved = notes.pop('%s.%d' % (ch, k), None)
        if notes_moved: notes[u['id']] = notes_moved
        k += 1
units = dict(sorted(units.items(), key=lambda kv: [(int(re.match(r'\d+', x).group()), x) for x in kv[0][1:].split('.')]))
json.dump({'units': {k: {'page': u['page'], 'text': u['text']} for k, u in units.items()}, 'notes': notes}, open(out, 'w'), ensure_ascii=False, indent=1)
import collections
per = collections.Counter(k.rsplit('.', 1)[0] for k in units)
print('chapter numbers:', MIS, '; numbering restarts:', RESTART)
print(len(units), 'units in', len(per), 'chapters;', sum(len(u['text']) for u in units.values()), 'chars;', sum(len(v) for v in notes.values()), 'editor notes;',
      'PDF pages', first + 1, '-', last)
