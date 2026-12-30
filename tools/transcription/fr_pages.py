# fr_pages.py: Barbeyrac's French translations (nle-transcription/1 page files in texts/) as loci with reading text, page breaks,
# notes and margins, for the French translation layers (fr_off.py; later Grotius and De jure naturae).
#  - walk(vols, front): the pages in order. Markers <<LIVRE n>>, <<CHAP n>>, <<§ n>> open a locus; text after a book or chapter
#    marker and before its first § is the heading (§ 0). Front matter by first scan (front: vol -> [(scan, name)]); a name of None
#    leaves the pages out. Returns an ordered dict locus -> Seg. Locus: ('text', book, chap, §) or (front name, 0, 0, §).
#  - Reading text, as the collection's base texts: tags dropped, long s as s, line breaks as spaces. A line-end hyphen is joined
#    unless the hyphenated form stands inside a line elsewhere in the volume and the joined form does not ("c'est-|à-dire",
#    "peut-|être" keep it; "en-|tend" is joined). Spacing inside note calls is closed up ("( 1 )" as "(1)"). Spelling, accents,
#    punctuation and the readers' marks of doubt ([?], [mot?]) are kept.
#  - The catchword that a reader also wrote as the last line of the body is dropped (the last line equal to `catch`, the end of
#    the last line after a wide space, or a last line of one word that starts the next page), and so is the notes' catchword written as the last line of the page's last note where the
#    next page continues the note (equal to `catch_notes`, or one word that starts the continuation); the end-of-volume line
#    ("Fin du Tome Premier."); lines that only describe an ornament ("[ornament]", "[vignette ...]").
#  - Seg: text; pb [[offset, page]] where a page after the first starts; pages [page] (page: {vol, scan, printed, leaf});
#    notes [{mark, text, page, call}] (footnotes, by their group label, checked against the calls); marg: the marginal
#    summaries; lettered [{mark, text, page}] (marginal notes called by a letter in the text: Latin terms and references).
#  - printed: the page number as transcribed; an unnumbered page gets the number its neighbours imply, in brackets.
import os, re, json, collections
ROM = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100, 'd': 500, 'm': 1000, 'j': 1}
def unroman(s):
    s = s.lower(); t = 0
    for i, c in enumerate(s):
        v = ROM.get(c, 0); t += -v if i + 1 < len(s) and ROM.get(s[i + 1], 0) > v else v
    return t
def roman(n, j=True):
    out = ''
    for v, s in ((100, 'c'), (90, 'xc'), (50, 'l'), (40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while n >= v: out += s; n -= v
    return out[:-1] + 'j' if j and out.endswith('i') and len(out) > 1 else out
ORN = re.compile(r'^\s*\[(?:ornament|vignette|tailpiece|fleuron|rule|head-?piece)[^\]]*\]\s*$', re.I)
END = re.compile(r'^\s*fin du tome\b', re.I)   # the end-of-volume line
CALL = re.compile(r'\(\s*(\d{1,3}|[a-z])\s*\)')
WORD = r"[A-Za-zÀ-ÿſŒœÆæ]+"
def clean(s): return s.replace('ſ', 's')
def line_tidy(x): return CALL.sub(lambda m: '(%s)' % m.group(1), re.sub(r'\s+', ' ', clean(x).strip()))
class Vocab:
    """Words and hyphenated pairs standing inside a line (not at its end), for the hyphen rule."""
    def __init__(self, texts):
        self.w, self.pair = collections.Counter(), collections.Counter()
        for t in texts:
            for line in re.sub(r'</?i>', '', t).split('\n'):
                ws = list(re.finditer(WORD + r'(?:-' + WORD + r')*', clean(line)))
                if line.rstrip().endswith('-'): ws = ws[:-1]
                for m in ws:
                    parts = m.group(0).lower().split('-')
                    if len(parts) == 1: self.w[parts[0]] += 1
                    for a, b in zip(parts, parts[1:]): self.pair[a + '-' + b] += 1
    def keep(self, a, b):
        """a: the text before a line-end hyphen, b: the text after. True: keep the hyphen."""
        a = re.findall(WORD + '$', a); b = re.findall('^' + WORD, b)
        if not a or not b: return False
        a, b = a[0].lower(), b[0].lower()
        return self.pair[a + '-' + b] > 0 and self.w[a + b] == 0
LOW, UP = 'a-zàâäéèêëîïôöùûüç', 'A-ZÀÂÄÉÈÊËÎÏÔÖÙÛÜÇ'
def hyphen_end(out, x):
    """out ends with a line-end hyphen inside a word that x goes on with (lower case, or capitals after capitals)."""
    return out.endswith('-') and (re.search(r'\w-$', out) and re.match('[%s]' % LOW, x) or re.search('[%s]-$' % UP, out) and re.match('[%s]' % UP, x))
def join_lines(lines, V):
    """Lines of one zone (tags already dropped) as one reading string; returns (text, offsets of each line's start)."""
    out, starts = '', []
    for line in lines:
        x = line_tidy(line)
        if not x: starts.append(len(out)); continue
        if hyphen_end(out, x):
            if V.keep(out[:-1], x): starts.append(len(out))
            else: out = out[:-1]; starts.append(len(out))
        else:
            if out: out += ' '
            starts.append(len(out))
        out += x
    return out, starts
def tidy(t): return re.sub(r'  +', ' ', CALL.sub(lambda m: '(%s)' % m.group(1), t)).strip()
class Loci(collections.OrderedDict): pass
def margin_reading(s, V):
    """A margin as read: also a hyphen the reader left inside a word where the line break was lost ("Enten-dement"), joined when
    the joined word stands inside a line of the volume and the hyphenated form does not."""
    t = reading(s, V)
    return re.sub(r'(' + WORD + r')-(' + WORD + r')', lambda m: m.group(1) + m.group(2) if V.w[(m.group(1) + m.group(2)).lower()] and not V.pair[m.group(0).lower()] else m.group(0), t)
def reading(s, V):
    t, _ = join_lines(re.sub(r'</?i>', '', s).split('\n'), V)
    return tidy(t)
def sec_parse(sec):
    """'§. VII' -> (None, None, 7); 'CH. II. §. I' -> (None, 2, 1); 'LIV. II. CH. I. §. I' -> (2, 1, 1)."""
    s = sec.upper().replace(' ', '')
    lv = re.search(r'LIV\.?([IVXL]+)', s); ch = re.search(r'CH(?:AP)?\.?([IVXL]+)', s); pa = re.findall(r'§\.?([IVXLC]+)', s)
    return (unroman(lv.group(1)) if lv else None, unroman(ch.group(1)) if ch else None, unroman(pa[-1]) if pa else None)   # the last §: "CH. §. XIII. §. III" is § 3
class Seg:
    def __init__(self): self.parts, self.pb, self.pages, self.notes, self.marg, self.lettered = [], [], [], [], [], []
def load(text_dir, vols):
    out = []
    for v in vols:
        D = json.load(open(os.path.join(text_dir, v + '.json')))
        for p in D['pages']: out.append((v, p))
    return out
def printed_pages(pages, item=None):
    """(vol, scan) -> printed page: as transcribed; an unnumbered text page by its neighbours, in brackets."""
    P, seq = {}, collections.defaultdict(list)
    for v, p in pages: seq[v].append(p)
    for v, L in seq.items():
        for i, p in enumerate(L):
            pg = (p.get('page') or '').strip()
            if pg or p.get('kind') in ('blank', 'plate', 'title', 'other', 'toc', 'index'): P[(v, p['scan'])] = pg; continue
            guess = ''
            for d in (1, 2):
                if i - d >= 0 and (L[i - d].get('page') or '').strip():
                    q = L[i - d]['page'].strip()
                    guess = str(int(q) + d) if q.isdigit() else roman(unroman(q) + d) if re.fullmatch(r'[ivxlcdmj]+', q) else ''
                    break
                if i + d < len(L) and (L[i + d].get('page') or '').strip():
                    q = L[i + d]['page'].strip()
                    guess = str(int(q) - d) if q.isdigit() else roman(unroman(q) - d) if re.fullmatch(r'[ivxlcdmj]+', q) else ''
                    break
            P[(v, p['scan'])] = '[%s]' % guess if guess else ''
    return P
def walk(pages, front, V=None):
    """pages: [(vol, page)] in order. front: vol -> [(first scan, name or None, 'text' for the body)]."""
    V = V or Vocab([p.get('body', '') for v, p in pages] + [n.get('text', '') for v, p in pages for n in p.get('notes', [])])
    PR = printed_pages(pages)
    # pages whose last note the next page of the volume continues
    CONT = {(v, p['scan']): re.sub(r'</?i>', '', q['notes'][0].get('text', '')).lstrip() for (v, p), (w, q) in zip(pages, pages[1:])
            if v == w and q.get('notes') and (q['notes'][0].get('mark') or '').strip() == 'cont'}
    # the first line of the next page's text in the volume
    def first(q):
        for l in re.sub(r'</?i>', '', q.get('body', '')).split('\n'):
            l = re.sub(r'<<[^>]*>>', '', l).strip()
            if l: return l
        return ''
    NEXT = {(v, p['scan']): first(q) for (v, p), (w, q) in zip(pages, pages[1:]) if v == w}
    S = Loci(); st = {'sect': None, 'book': 0, 'chap': 0, 'para': 0}
    def cur():
        if st['sect'] is None: return None
        if st['sect'] == 'text': return ('text', st['book'], st['chap'], st['para'])
        return (st['sect'], 0, 0, st['para'])
    def seg(k):
        if k not in S: S[k] = Seg()
        return S[k]
    lastnote, lastsec, lastmarg = None, '', None
    unc = []   # lettered marginal notes whose letter no text on their page calls
    seen = []   # loci in order of their start
    for v, p in pages:
        for first, name in front.get(v, []):
            if p['scan'] == first:
                st.update(sect=name, para=0)
                if name == 'text': st.update(book=0, chap=0)
        if st['sect'] is None or p.get('kind') in ('blank', 'plate', 'title', 'other', 'toc', 'index') and not p.get('body', '').strip(): continue
        page = {'vol': v, 'scan': p['scan'], 'printed': PR[(v, p['scan'])], 'leaf': p['scan'] - 1}
        lines = re.sub(r'</?i>', '', p.get('body', '')).split('\n')
        while lines and not lines[-1].strip(): lines.pop()
        ct = re.sub(r'</?i>', '', p.get('catch') or '').strip()
        if lines and ct and ct == lines[-1].strip(): lines.pop()
        elif lines and ct and re.search(r'\s{2,}' + re.escape(ct) + r'\s*$', lines[-1]): lines[-1] = re.sub(r'\s{2,}' + re.escape(ct) + r'\s*$', '', lines[-1])
        elif lines and len(lines) > 1 and re.fullmatch(r'\S+', lines[-1].strip()) and NEXT.get((v, p['scan']), '').startswith(lines[-1].strip().rstrip('-')): lines.pop()
        lines = [l for l in lines if not ORN.match(l) and not END.match(l)]
        # the page's lines by locus
        runs, k0 = [], cur(); runs.append([k0, []]); starts = []; ptext = {}
        for line in re.sub(r'[ \t]*(<<\s*(?:LIVRE|CHAP|§)\s*\d+\s*>>)[ \t]*', r'\n\1\n', '\n'.join(lines)).split('\n'):
            m = re.match(r'\s*<<\s*(LIVRE|CHAP|§)\s*(\d+)\s*>>\s*$', line)
            if m:
                kind, n = m.group(1), int(m.group(2))
                if kind == '§' and n == st['para'] and st['sect'] is not None: continue   # the same § marked again on the next page
                pre = runs[-1][0] == ('text', 0, 0, 0)
                if kind == 'LIVRE': st.update(sect='text', book=n, chap=0, para=0)
                elif kind == 'CHAP': st.update(sect='text', chap=n, para=0)
                else: st['para'] = n
                k = cur(); starts.append(k)
                if kind == 'LIVRE' and pre: runs[-1][0] = k   # the title before the book's marker: part of the book's heading
                else: runs.append([k, []])
                if k not in seen: seen.append(k)
                continue
            runs[-1][1].append(line)
        if k0 is not None and k0 not in seen: seen.append(k0)
        for k, L in runs:
            if k is None or not any(x.strip() for x in L): continue
            g = seg(k); new = not g.pages or g.pages[-1] != page
            text = ''.join(g.parts)
            t, _ = join_lines(L, V)
            if text and new:
                if hyphen_end(text, t):
                    if not V.keep(text[:-1], t): text = text[:-1]
                    g.pb.append([len(text), page])
                else: text += ' '; g.pb.append([len(text), page])
            elif text:
                if hyphen_end(text, t) and not V.keep(text[:-1], t): text = text[:-1]
                else: text += ' '
            g.parts = [text + t]; ptext[k] = ptext.get(k, '') + ' ' + t
            if new: g.pages.append(page)
        here = [k for k, L in runs if k is not None and any(x.strip() for x in L)] or ([k0] if k0 else [])
        body = {k: ''.join(S[k].parts) for k in here if k in S}
        # margins: summaries to the §§ that start on the page, in order; extra ones to the § the page continues; lettered notes
        # to the § whose text calls their letter on this page
        summ = [m for m in p.get('margin', []) if (m.get('mark') or '') == '']
        conts = [m for m in p.get('margin', []) if m.get('mark') == 'cont']
        for m in conts:
            if lastmarg is not None: lastmarg['text'] = margin_reading(join_lines([lastmarg['text'], reading(m['text'], V)], V)[0], V)
        ks = [k for k in starts if k in S and (k[0] != 'text' or k[3] > 0)] or here[-1:]
        extra = len(summ) - len(ks)
        tgt = ([here[0]] * extra if extra > 0 and here and here[0] not in ks else []) + ks
        for i, m in enumerate(summ):
            k = tgt[i] if i < len(tgt) else (tgt[-1] if tgt else None)
            if k is None: continue
            x = {'text': margin_reading(m['text'], V), 'page': page}; S[k].marg.append(x); lastmarg = x
        used = set()
        for m in p.get('margin', []):
            mk = (m.get('mark') or '')
            if not re.fullmatch(r'\(\w\)', mk): continue
            k = next((k for k in here if mk in ptext.get(k, '') and (k, mk) not in used), None)
            if k is None: k = here[0] if here else None; unc.append((page['vol'], page['scan'], mk))
            if k is None: continue
            used.add((k, mk)); x = {'mark': mk, 'text': margin_reading(m['text'], V), 'page': page}; S[k].lettered.append(x); lastmarg = x
        # footnotes: the group label names the §; continued notes join the note before
        for i, nt in enumerate(p.get('notes', [])):
            mk = (nt.get('mark') or '').strip(); tx = reading(nt.get('text', ''), V)
            if i == len(p['notes']) - 1 and (v, p['scan']) in CONT:   # the notes' catchword, written again as the note's last line
                nl = nt.get('text', '').rstrip().split('\n'); last = re.sub(r'</?i>', '', nl[-1]).strip()
                if len(nl) > 1 and last and (last == re.sub(r'</?i>', '', p.get('catch_notes') or '').strip()
                                             or (' ' not in last and CONT[(v, p['scan'])].startswith(last.rstrip('-')))): tx = reading('\n'.join(nl[:-1]), V)
            if mk == 'cont' and lastnote is not None:
                lastnote['text'] = tidy(join_lines([lastnote['text'], tx], V)[0]); continue
            if mk == '' and lastnote is not None:
                lastnote['text'] = tidy(lastnote['text'] + ' ' + tx); continue
            sec = (nt.get('sec') or '').strip() or lastsec
            if nt.get('sec'): lastsec = nt['sec'].strip()
            lv, ch, pa = sec_parse(sec) if sec else (None, None, None)
            k = None
            if pa is not None:
                for c in reversed(seen[-60:]):
                    if c[0] == (here[0][0] if here else st['sect']) and c[3] == pa and (ch is None or c[2] == ch) and (lv is None or c[1] == lv): k = c; break
            k = k or (here[-1] if here else cur())
            call = '(%s)' % re.sub(r'[()]', '', mk)
            if k in S and call not in ''.join(S[k].parts):   # the label is wrong or missing: the § on this page that calls the note
                alt = [c for c in here if call in body.get(c, '')]
                if alt: k = alt[0]
            x = {'mark': mk, 'text': tx, 'page': page, 'sec': sec}
            seg(k).notes.append(x); lastnote = x
    for k, g in S.items(): g.text = ''.join(g.parts); del g.parts
    S.uncalled = unc
    return S
