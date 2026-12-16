# en_extract_praedae.py <prize_booty_LF.pdf> <out.json>: Grotius, Commentary on the Law of Prize and Booty, Gwladys L. Williams's
# translation of the manuscript (Oxford 1950), revised and edited by Martine Julia van Ittersum (Liberty Fund, 2006), from Liberty
# Fund's print PDF (1350_LFeBk.pdf), supplied in chat on 2026-12-16. Read with PyMuPDF by font, size and place:
#  - body: the 11.2 and 10.5 point text of PDF pages 39-527 (chapters I-XV, then Grotius's list of documents after "the end");
#  - left out: running heads and page numbers, the footnotes (9.5 point: Grotius's lettered citations, the editors' numbered notes),
#    the note calls (superior letters and figures under 9 points), the side notes (8 point semibold: kept apart as "labels", the
#    English of Grotius's side notes), the manuscript folio marks "[5′]", "[5′a]" (kept apart as "folios", with their place);
#  - word spaces from the glyph positions (the PDF sets many lines without space characters);
#  - Greek (the PentaPorsonGreek font, a Latin-letter encoding) turned into Unicode Greek;
#  - a line-end hyphen is kept where the hyphenated word occurs elsewhere in the text, else the word is joined.
# -> {"chapters": [{"cap": 2, "title": "...", "paras": [{"text", "page", "heading", "labels": [[offset, label]],
#     "folios": [[offset, folio]]}]}], "documenta": {...}, "problems": [...]}
import sys, re, json, unicodedata, collections
import pymupdf
src, out = sys.argv[1:3]
D = pymupdf.open(src)
FIRST, LAST = 38, 526   # 0-based PDF pages: chapter I opens on 38; Grotius's list of documents ends on 526
ROM = {'i': 1, 'ii': 2, 'iii': 3, 'iv': 4, 'v': 5, 'vi': 6, 'vii': 7, 'viii': 8, 'ix': 9, 'x': 10, 'xi': 11, 'xii': 12, 'xiii': 13, 'xiv': 14, 'xv': 15}

# ---------- Greek ----------
GL = dict(zip('abgdezhjiklmnqoprsctufxywvABGDEZHJIKLMNQOPRSTUFXYW',
              'αβγδεζηθικλμνξοπρσςτυφχψωῃΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ'))
SM, RO, AC, GR, CI, YP = '\u0313', '\u0314', '\u0301', '\u0300', '\u0342', '\u0345'
GD = {'´': AC, '`': GR, '÷': CI, '◊': SM, 'ÿ': RO, '⁄': SM + AC, '¤': RO + AC, '‹': SM + GR, '›': RO + GR,
      'ﬁ': SM + CI, 'ﬂ': RO + CI, 'Í': RO + CI + YP, '‡': AC + YP, '˘': '', '‘': '', '•': ''}
VOW = set('αεηιουωῃΑΕΗΙΟΥΩ')
def greek(s):
    s = re.sub(r'÷ (?=[nsc]\b)', '÷', s)   # a space the PDF sets after a circumflex inside a word ("tw÷ n")
    out, pend = [], ''
    for ch in s:
        if ch in GL:
            g = GL[ch]
            if pend and g.isupper(): out.append(g + pend); pend = ''; continue
            out.append(g); continue
        if ch in GD:
            m = GD[ch]
            if ch == '◊' and out and out[-1] and out[-1][-1] not in VOW and out[-1][-1].isalpha() and unicodedata.combining(out[-1][-1]) == 0:
                out.append('’'); continue   # elision after a consonant
            if not out or not out[-1] or out[-1][-1] in ' (': pend += m; continue   # a breathing set before a capital
            out[-1] += m; continue
        out.append(ch)
    t = ''.join(out)
    t = re.sub(r'σ(?=$|[\s,.;:·)’])', 'ς', t)
    return unicodedata.normalize('NFC', t)

# ---------- lines ----------
def line_text(spans):
    """Text of a line from its glyphs; word spaces from the gaps. Note calls (under 9 points) are dropped."""
    parts, prev = [], None
    for s in spans:
        if s['size'] < 9 or 'Semibold' in s['font']: continue
        isgr = 'Greek' in s['font']; buf = ''
        for c in s['chars']:
            ch = c['c']; x0, x1 = c['bbox'][0], c['bbox'][2]
            if isgr and ch in GD:   # a Greek accent or breathing: no gap is measured to or from it
                buf += ch; continue
            if isgr and ch == ' ' and prev is not None and x1 <= prev[0] + 0.5: continue   # a space set inside a letter after its accent ("sw´ matoc")
            if prev is not None and ch != ' ' and prev[1] != ' ' and x0 - prev[0] > 0.1 * s['size']: buf += ' '
            buf += ch; prev = (x1, ch)
        parts.append(greek(buf) if isgr else buf)
    t = ''.join(parts).replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('ﬀ', 'ff').replace('ﬃ', 'ffi').replace('ﬄ', 'ffl')
    return re.sub(r' {2,}', ' ', t).strip()

def dom(spans):
    c = collections.Counter()
    for s in spans:
        c[(round(s['size'], 1), s['font'])] += len(s['text'].strip())
    return c.most_common(1)[0][0] if c else (0, '')

problems = []
recs = []   # (kind, text, page, x0, pdfpage): kind body / head / chap / title / label / end
for pn in range(FIRST, LAST + 1):
    pg = D[pn]; printed = None; lines = []
    for b in pg.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['chars']]
            if not sp: continue
            for s in sp: s['text'] = ''.join(c['c'] for c in s['chars'])
            y0 = l['bbox'][1]; x0 = l['bbox'][0]; raw = ''.join(s['text'] for s in sp).strip()
            if y0 < 50 or y0 > 575:
                m = re.search(r'\b(\d{1,3})\b', raw)
                if m and re.fullmatch(r'[\d\s]+|\d+\s+.*|.*\s+\d+', raw): printed = int(m.group(1))
                continue
            size, font = dom(sp)
            if all('Semibold' in s['font'] for s in sp if s['text'].strip()):
                lines.append(('label', raw, y0, x0, l['bbox'][3])); continue
            if 'Arabesque' in font or raw in ('u', ''): continue
            if size >= 12:
                t = re.sub(r'\s+', '', raw).lower()
                m = re.match(r'chapter([ivx]+)\d*$', t)
                lines.append(('chap', ROM[m.group(1)], y0, x0, 0) if m else ('title', line_text(sp), y0, x0, 0)); continue
            if size < 10: lines.append(('note', raw, y0, x0, 0)); continue
            t = line_text(sp)
            kind = 'sc' if 'RegularSC' in font else 'body'
            lines.append((kind, t, y0, x0, l['bbox'][3]))
    lines.sort(key=lambda r: (r[2], r[3]))
    body = [r for r in lines if r[0] in ('body', 'sc')]
    left = min([r[3] for r in body] or [0])
    labels = [r for r in lines if r[0] == 'label']
    for r in lines:
        if r[0] in ('note', 'label'): continue
        lab = [x[1] for x in labels if r[0] in ('body', 'sc') and x[2] - 3 <= r[2] + 2 and x[2] + 2 >= r[2] - 3]
        recs.append((r[0], r[1], printed, r[3] - left, pn, lab))
    if printed is None: problems.append('pdf page %d: no page number' % pn)

# ---------- paragraphs ----------
HYPH = set()
alltext = '\n'.join(r[1] for r in recs if r[0] in ('body', 'sc'))
for m in re.finditer(r'[A-Za-z]+-[A-Za-z]+', alltext):
    if not m.group(0).endswith('-'): HYPH.add(m.group(0).lower())
FOLIO = re.compile(r'\s*\[(\d{1,3}′?[a-z]?)\]')
chapters, cur, para, doc = [], None, None, None
def flush():
    global para
    if para and para['text'].strip():
        t = para['text']
        fol = []
        while True:
            m = FOLIO.search(t)
            if not m: break
            fol.append([m.start(), m.group(1)]); t = t[:m.start()] + t[m.end():]
        para['text'] = re.sub(r'\s+', ' ', t).strip(); para['folios'] = fol
        lab = []   # a side note of two or more lines: its lines join
        for o, x in para['labels']:
            if lab and o - lab[-1][0] < 160 and not re.match(r'(Rule|Law|Article|Part|Question|Problem|Conclusion|Corollary|Thesis)\b', x):
                lab[-1][1] = (lab[-1][1][:-1] if lab[-1][1].endswith('-') else lab[-1][1] + ' ') + x
            else: lab.append([o, x])
        para['labels'] = lab
        (doc if doc is not None else cur)['paras'].append(para)
    para = None
def add(text, page, labels):
    global para
    t = para['text']
    if t.endswith('-') and re.match(r'[a-z]', text):
        a = re.search(r'([A-Za-z]+)-$', t); b = re.match(r'([A-Za-z]+)', text)
        if a and b and (a.group(1) + '-' + b.group(1)).lower() not in HYPH: para['text'] = t[:-1] + text
        else: para['text'] = t + text
    else: para['text'] = (t + ' ' + text) if t else text
    for lab in labels: para['labels'].append([len(para['text']) - len(text), lab])
prev_title = False
for kind, text, page, dx, pn, labs in recs:
    if doc is None and kind == 'sc' and text.strip().lower() == 'the end':
        flush(); doc = {'paras': []}; continue
    if kind == 'chap':
        flush(); cur = {'cap': text, 'title': '', 'paras': [], 'pdf': pn}; chapters.append(cur); prev_title = True; continue
    if kind == 'title':
        if cur is not None and prev_title: cur['title'] = (cur['title'] + ' ' + re.sub(r'\s+\d+$', '', text)).strip()
        continue
    prev_title = False
    if cur is None: continue
    if kind == 'sc':
        flush(); para = {'text': text, 'page': page, 'heading': True, 'labels': []}; flush(); continue
    if para is None or para.get('heading') or dx > 6:
        flush(); para = {'text': '', 'page': page, 'heading': False, 'labels': []}
    add(text, page, labs)
flush()
res = {'source': 'Liberty Fund 2006, 1350_LFeBk.pdf', 'chapters': chapters, 'documenta': doc, 'problems': problems}
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
for c in chapters:
    print(c['cap'], len(c['paras']), sum(len(p['text']) for p in c['paras']), sum(len(p['labels']) for p in c['paras']),
          sum(len(p['folios']) for p in c['paras']), c['title'][:60])
print('documenta', len(doc['paras']) if doc else None, 'problems', len(problems), problems[:5])
