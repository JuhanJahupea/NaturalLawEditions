# en_extract_off.py <pdf> <out>: Pufendorf, The Whole Duty of Man, According to the Law of Nature, Andrew Tooke's translation in its
# fifth edition (London 1735), edited by Ian Hunter and David Saunders (Liberty Fund, 2003), from Liberty Fund's PDF (OLL title 888,
# 0217_LFeBk.pdf) -> {"units": {id: {page, text}}, "notes": {id: [1716 notes]}, "ednotes": {id: [editors' notes]}, "lnn": {id: [refs]}}.
# Units: I.<chapter>.<§> and II.<chapter>.<§>, as the Latin; "Praef" is the author's preface (one unit). Book headings are 17.9 pt,
# chapter headings spaced small capitals at 13.9 pt ("c h a p t e r i v"); body text 11.2 pt. A § begins at the body line beside
# the margin label that opens with its roman number ("V. What is meant by ..."); the labels are 8 pt, in the outer margin.
# Margin references to the larger work ("L. N. N. l. 1. c. 3. §5.") go to "lnn". Footnotes are 9.5 pt: those that open with
# * † ‡ are the 1716 editors' notes (from Barbeyrac's French of 1707), kept without the bracketed comment Hunter and Saunders add
# at their end; those that open with a number are Hunter and Saunders's notes ("ednotes", not published). Note calls are left out
# of the text. Running heads and page numbers (y < 50, or the foot of a chapter's first page) are left out.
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
LIG = {'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff', 'ﬃ': 'ffi', 'ﬄ': 'ffl'}
def fix(t):
    for a, b in LIG.items(): t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()
def join(a, b):
    if not a: return b
    if re.search(r'[a-zA-Z]-$', a) and b[:1].islower(): return a[:-1] + b
    return a + ' ' + b
first = next(i for i in range(len(d)) if d[i].get_text().strip().startswith('15') and 'author’s preface' in d[i].get_text())
last = next(i for i in range(first + 100, len(d)) if re.match(r'\d+\s*index\b', d[i].get_text().strip().lower()))
units, notes, ednotes, lnn, problems = {}, {}, {}, {}, []
book, chap, sec, cur = 0, 0, 0, None
def unit(uid, page):
    global cur
    cur = units.setdefault(uid, {'page': page, 'text': ''})
    return cur
cur_id = None
for pi in range(first, last):
    pg = d[pi]; printed = None; L = []
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text']]
            if not sp: continue
            big = max(sp, key=lambda s: len(s['text'].strip()))
            L.append({'x': l['bbox'][0], 'y': l['bbox'][1], 'size': round(big['size'], 1), 'font': big['font'], 'spans': sp,
                      'text': ''.join(s['text'] for s in sp).strip()})
    for l in L:
        if re.fullmatch(r'\d+', l['text']) and l['size'] == 10.5: printed = l['text']
    # margin labels: 8 pt lines grouped by vertical proximity
    M = sorted([l for l in L if l['size'] == 8.0], key=lambda l: l['y']); labels = []
    for l in M:
        if labels and l['y'] - labels[-1]['y1'] < 13: labels[-1]['text'] = join(labels[-1]['text'], l['text']); labels[-1]['y1'] = l['y']
        else: labels.append({'y': l['y'], 'y1': l['y'], 'text': l['text']})
    body_lines = sorted([l for l in L if l['size'] == 11.2 and l['y'] >= 50], key=lambda l: l['y'])
    for lb in labels:
        t = fix(lb['text'])
        m = re.match(r'([IVXL]+)\.?\s+(.*)', t)       # the period is missing after two numbers (XVI, VII)
        if m and not t.startswith('L. N. N') and body_lines:
            # the § begins at the body line nearest the label
            near = min(body_lines, key=lambda l: abs(l['y'] - lb['y']))
            if abs(near['y'] - lb['y']) < 20: near['start'] = rom(m.group(1))
            else: problems.append('label far from text: %r (p. %s)' % (t[:30], printed))
        lb['refs'] = re.findall(r'L\. ?N\. ?N\.\s*(?:l\.\s*\d+\.?\s*c\.\s*\d+\.?\s*(?:§\s*\d+[,.]?\s*(?:&c\.)?)?)', t)
    if printed is None:
        foot = [l for l in L if l['size'] == 10.5 and re.fullmatch(r'\d+', l['text'])]
        if foot: printed = foot[0]['text']
    events = sorted([l for l in L if l['size'] in (17.9, 13.9)] + body_lines, key=lambda l: l['y'])
    for l in events:
        if l['size'] == 17.9:
            t = l['text'].lower()
            if t.startswith('book'): book = 2 if 'ii' in t else 1; chap = 0
            elif 'preface' in t: book = 0; unit('Praef', printed or ''); cur_id = 'Praef'
            continue
        if l['size'] == 13.9:
            m = re.fullmatch(r'chapter([ivxl]+)', l['text'].replace(' ', '').lower())
            if m and 'SC' in l['font']:
                c = rom(m.group(1).upper())
                if c != chap + 1: problems.append('book %d: chapter %d after %d' % (book, c, chap))
                chap = c; sec = 0
            continue
        if book:
            if 'start' in l:
                n = l['start']
                if n != sec + 1 and not (sec == 1 and n == 1): problems.append('%d.%d: § %d after § %d (p. %s)' % (book, chap, n, sec, printed))
                sec = n
            elif sec == 0: sec = 1
            uid = '%s.%d.%d' % ('I' if book == 1 else 'II', chap, sec)
            if cur_id != uid: unit(uid, printed or ''); cur_id = uid
        elif cur_id != 'Praef': continue
        t = ''
        for s in l['spans']:
            if s['size'] < 9: continue                                          # note calls
            t += s['text']
        t = t.replace('*', '').strip()
        if t: cur['text'] = join(cur['text'], t)
    # margin references belong to the § beside them
    for lb in labels:
        if lb['refs'] and cur_id:
            below = [l for l in body_lines if l['y'] <= lb['y'] + 9]
            lnn.setdefault(cur_id, []).extend(fix(r) for r in lb['refs'])
    # footnotes: a note opens on an indented line
    N = sorted([l for l in L if l['size'] == 9.5 or (l['size'] < 6 and l['y'] > 300)], key=lambda l: l['y']); groups = []
    left = min([l['x'] for l in N] or [0])
    for l in N:
        if l['size'] != 9.5 and not l['text']: continue
        if not groups or l['x'] > left + 6: groups.append(l['text'])
        else: groups[-1] = join(groups[-1], l['text'])
    for g in groups:
        g = fix(g)
        m = re.match(r'(\d+)\.\s+(.*)', g)
        if m: ednotes.setdefault(cur_id, []).append({'n': int(m.group(1)), 'text': m.group(2)}); continue
        m = re.match(r'([*†‡§‖¶]+)\s*(.*)', g)
        if m:
            txt = m.group(2); com = ''
            k = txt.rfind(' [')
            if k > 0 and txt.endswith(']'): txt, com = txt[:k].strip(), txt[k + 2:-1]
            notes.setdefault(cur_id, []).append({'mark': m.group(1), 'text': txt, 'ed': com})
        elif cur_id:
            # a note continued from the page before
            if notes.get(cur_id): notes[cur_id][-1]['text'] = join(notes[cur_id][-1]['text'], g)
for u in units.values(): u['text'] = fix(u['text'])
import collections
per = collections.Counter(k.rsplit('.', 1)[0] for k in units if k != 'Praef')
json.dump({'units': units, 'notes': notes, 'ednotes': ednotes, 'lnn': lnn}, open(out, 'w'), ensure_ascii=False, indent=1)
print(len(units), 'units in', len(per), 'chapters;', sum(len(u['text']) for u in units.values()), 'chars;',
      sum(len(v) for v in notes.values()), '1716 notes;', sum(len(v) for v in ednotes.values()), 'editors\' notes;',
      sum(len(v) for v in lnn.values()), 'L.N.N. refs; PDF pages', first + 1, '-', last)
print('problems:', problems)
print(' '.join('%s:%d' % (k, v) for k, v in per.items()))
