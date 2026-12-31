# jbp_1631.py <mode>: the changes between Grotius, De iure belli ac pacis, Amsterdam: Blaeu 1646 (grotius-de-jure-belli-1646) and
# the editions of 1631 and 1632 (Amsterdam: Blaeu), for a variants layer of the edition (job 20 of
# docs/handoff-open-problems/CHANGES_LAYERS.md). Run with python3 -I (the OCR and the page images are downloaded data).
# Witnesses (archive.org): 1631 bub_gb_VIRn0A4gKxwC (National Central Library of Rome, Google scan); 1632 hugonisgrotiidei00grot
# (Robbins Collection, UC Berkeley). Paris 1625 and Amsterdam 1642 have no scan on archive.org. Working files: work/jbp_changes/.
#   tess     the page images of both prints (archive.org, 2000 px at most) and a second OCR of each page by Tesseract 5
#            (--psm 6, TSV with word boxes): work/jbp_changes/img/<print>/n<leaf>.jpg, tess/<print>/n<leaf>.tsv. A page already
#            read is skipped.
#   streams  the four OCRs (archive.org's djvu OCR and Tesseract's, of each print) as djvu-like XML of the main column only
#            (work/jbp_changes/main/<print>_<ocr>.xml): words in the margin (Grotius's citations), the running head, the
#            "Digitized by Google" line and the catchword line left out. Also every word of each OCR (<print>_<ocr>_raw.xml), for
#            the places where the filter may have cut a word, and the OCR text layer of the 1646 scan (1646_pdf.xml, from
#            work/scans/pdf/JBP46.pdf), to see what the base print has at a place.
#   collate  each unit of 1646 (its text; the annotations of 1642, the marginal citations and the chapter summaries apart)
#            aligned word by word with each stream (tools/transcription/mil_collate.py); the places where an OCR of 1631 or
#            1632 reads otherwise, with what each OCR reads there (work/jbp_changes/collation.json, with counts).
#   sort     the classes of the places (decide()), counted.
#   batches  the first reading (work/jbp_changes/read/): crops of the places the script cannot settle, for Claude Sonnet, with
#            80 places of the class "ocr" drawn at random; 50 of the places the script confirms drawn at random, for Claude
#            Opus. One prompt: tools/transcription/READ_PROMPT_JBP_1631.md. Each crop shows the lines in 1646, 1631 and 1632.
#   flag     the places of the class flag, read as in round 1 by Claude Sonnet (work/jbp_changes/read/in3; jobs file
#            work/open_problems/readers/grotius_1646_flag.json).
#   stats    what round 1 read: per class and print, the readers' verdicts (status(): the copy against 1646's words at the place,
#            spelling, word division and marks of abbreviation aside); the script's error on the confirmed places Claude Opus read;
#            the changes in the sample of the class ocr.
#   write    [--write] the layer editions/grotius-de-jure-belli-1646/layers/changes-1631-1632.json and its marks in work/jbp46_data.json
#            (run after jbp46_data.py, before the converter): the copies as round 2 left them (final_readings()) against the text
#            as it is now (the places, found on the text of 1.4 in work/jbp_changes/base/text_1.4.json, moved by a character diff);
#            one item per difference, the prints that read alike in one; then one item per annotation, added in 1642.
#   check    round 2 (work/jbp_changes/read/in2): Claude Opus checks the copies (CHECK_PROMPT_JBP_1631.md): every place a copy
#            was unsure or cut off (with whole pages where the crop did not show the place), every place where the copy of 1646
#            differs from the text, a third of the others drawn at random; and the confirmed places round 1 did not check.
# Method. Words are compared folded (fold): accents off, lower case, long s and f as one letter, u and v, i and j as one, æ and
# œ as ae and oe; "&" is "et". Greek, Hebrew and superscript letters are not compared: their words are taken out, and a place
# next to them is left out (the OCRs do not read them). Places at the edge of a unit and places with a mark of doubt of 1646
# ("[?]", J15) are left out. A difference of spelling only (spelled(): the spellings the prints vary in, word division, the
# marks of abbreviation an OCR drops) or of Roman figures is counted, not an item. Where an OCR reads 1646's words, or 1646's
# letters run together with the words beside them, that print has no change there. The classes (decide()):
#   confirmed  the two OCRs of a print read the same other words, each a word of the collection's Latin editions and not a usual
#              misreading of 1646's words (confusable()), nor words lost or cut at a line end: the script takes it.
#   read       the OCRs share a reading that the script cannot take (a misreading of 1646's words two OCRs share, words lost
#              or cut, words more), or two OCRs read the same word more: a reader looks.
#   single     one OCR reads other words of the collection's Latin and the other OCR of that print a misreading nearer to them
#              than to 1646's words: a reader looks.
#   flag       (added after round 1) two OCRs make the same edit of 1646's letters, ligatures and letters both engines misread
#              alike aside (shared_edit()), or both OCRs of a print read nothing where 1646 has a word of four letters or more
#              (lost()): a reader looks. In round 1's sample of the class ocr, 4 of its 6 changes fall here.
#   ocr        misreadings only. one: a word of one letter (à) the OCRs lose. letter: a mark of 1646's text not set in 1631-32.

import collections, difflib, glob, html, json, os, re, subprocess, sys, time, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import mil_collate as mc

ED = 'grotius-de-jure-belli-1646'
EDD = os.path.join(ROOT, 'editions', ED)
W = os.path.join(WORK, 'jbp_changes')
PRINTS = {'1631': 'bub_gb_VIRn0A4gKxwC', '1632': 'hugonisgrotiidei00grot'}
OCRS = ('djvu', 'tess')


def ia_xml(p): return os.path.join(W, 'ia', PRINTS[p], PRINTS[p] + '_djvu.xml')
def img_path(p, lf): return os.path.join(W, 'img', p, 'n%d.jpg' % lf)
def tsv_path(p, lf): return os.path.join(W, 'tess', p, 'n%d.tsv' % lf)


def leaves(p):
    """[(width, height)] of the leaves of a print's djvu OCR, in order (the /page/n<leaf> numbering of archive.org)."""
    x = open(ia_xml(p), encoding='utf-8', errors='replace').read()
    return [(int(a), int(b)) for a, b in re.findall(r'<OBJECT[^>]*?width="(\d+)" height="(\d+)"', x)]


# ---------- tess ----------
def fetch(p, lf):
    fn = img_path(p, lf)
    if os.path.exists(fn) and os.path.getsize(fn) > 5000: return fn
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    url = 'https://archive.org/download/%s/page/n%d_w2000.jpg' % (PRINTS[p], lf)
    for t in range(5):
        r = subprocess.run(['curl', '-sfL', '--max-time', '120', '-o', fn, url])
        if r.returncode == 0 and os.path.exists(fn) and os.path.getsize(fn) > 5000: return fn
        time.sleep(5 * (t + 1))
    raise RuntimeError('download failed: ' + url)


def tess_one(job):
    p, lf = job
    out = tsv_path(p, lf)
    if os.path.exists(out): return 0
    fn = fetch(p, lf)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    env = dict(os.environ, OMP_THREAD_LIMIT='1')
    r = subprocess.run(['tesseract', fn, out[:-4], '--psm', '6', 'tsv'], capture_output=True, text=True, env=env)
    if r.returncode != 0: raise RuntimeError('tesseract %s %d: %s' % (p, lf, r.stderr[-300:]))
    return 1


def cmd_tess():
    from concurrent.futures import ThreadPoolExecutor
    jobs = [(p, lf) for p in PRINTS for lf in range(len(leaves(p)))]
    done = 0
    with ThreadPoolExecutor(4) as ex:
        for n in ex.map(tess_one, jobs):
            done += n
            if done and done % 50 == 0: print('read', done, flush=True)
    print('pages', len(jobs), 'read now', done)


# ---------- streams ----------
def djvu_pages(p):
    """[(width, height, [[(text, x0, y0, x1, y1)]])] of the djvu OCR of print p (every LINE, captions too)."""
    x = open(ia_xml(p), encoding='utf-8', errors='replace').read()
    out = []
    for obj in re.findall(r'<OBJECT.*?</OBJECT>', x, re.S):
        wd = int(re.search(r'width="(\d+)"', obj).group(1)); ht = int(re.search(r'height="(\d+)"', obj).group(1))
        lines = []
        for l in re.findall(r'<LINE[^>]*>(.*?)</LINE>', obj, re.S):
            ws = []
            for c, t in re.findall(r'<WORD coords="([^"]*)"[^>]*>([^<]*)</WORD>', l):
                a = list(map(int, c.split(',')[:4])); t = html.unescape(t).strip()
                if t: ws.append((t, a[0], min(a[1], a[3]), a[2], max(a[1], a[3])))
            if ws: lines.append(ws)
        out.append((wd, ht, lines))
    return out


def tess_pages(p, sizes):
    """The same from the Tesseract TSV of each leaf (lines as Tesseract groups them), scaled to the djvu page size."""
    out = []
    for lf, (wd, ht) in enumerate(sizes):
        fn = tsv_path(p, lf)
        if not os.path.exists(fn): out.append((wd, ht, [])); continue
        rows = [r.split('\t') for r in open(fn, encoding='utf-8', errors='replace').read().split('\n')[1:] if r.strip()]
        pw = next((int(r[8]) for r in rows if r[0] == '1'), wd); f = wd / pw
        lines = collections.OrderedDict()
        for r in rows:
            if r[0] != '5' or len(r) < 12 or not r[11].strip(): continue
            x0, y0, w, h = (int(v) for v in r[6:10])
            lines.setdefault((r[2], r[3], r[4]), []).append((r[11].strip(), int(x0 * f), int(y0 * f), int((x0 + w) * f), int((y0 + h) * f)))
        out.append((wd, ht, list(lines.values())))
    return out


def column(lines, wd):
    """(x0, x1) of the main column of a page: the left and right edges that most lines of three words or more reach."""
    L = [l for l in lines if len(l) >= 3]
    if len(L) < 5: return None
    best = (0, None)
    for x in sorted({w[3] for l in L for w in l if w[3] > 0.5 * wd}):
        n = sum(1 for l in L if any(x - 14 <= w[3] <= x + 4 for w in l))
        if n > best[0]: best = (n, x)
    c1 = best[1]; best = (0, None)
    for x in sorted({w[1] for l in L for w in l if w[1] < 0.5 * wd}):
        n = sum(1 for l in L if any(x - 4 <= w[1] <= x + 14 for w in l))
        if n > best[0]: best = (n, x)
    c0 = best[1]
    return (c0, c1) if c0 is not None and c1 is not None and c1 - c0 > 0.4 * wd else None


HEADW = ('belli', 'pacis', 'prolegom', 'iure', 'lib', 'index', 'capita')


def head_line(l):
    t = re.sub(r'[^a-z]', '', mc.fold(' '.join(w[0] for w in l)).replace('f', 's'))
    if any(k in t for k in HEADW) and len(t) < 40: return True
    return len(l) <= 3 and not re.search(r'[a-zA-Z]{3}', ' '.join(w[0] for w in l))   # a page number, a stray mark


def filter_page(wd, ht, lines):
    """The lines of the main column: margin words out (a word whose middle or whole box lies beyond the column's edge); the
    running head (the first two lines, where they look like one), the "Digitized by Google" line (at the foot of the page) and the
    catchword and signature lines (short last lines that do not start at the column's left edge) out."""
    col = column(lines, wd)
    out = []
    for l in lines:
        if re.search(r'(?i)digiti[sz]ed|google|goog', ' '.join(w[0] for w in l)): continue
        if len(l) <= 4 and min(w[2] for w in l) > 0.955 * ht: continue
        if col:
            c0, c1 = col
            l = [w for w in l if w[1] < c1 - 3 and w[3] > c0 + 3 and c0 <= (w[1] + w[3]) / 2 <= c1]
        if l: out.append(l)
    out.sort(key=lambda l: sorted(w[2] for w in l)[len(l) // 2])
    k = 0
    while k < min(2, len(out)) and head_line(out[k]): k += 1
    out = out[k:]
    if col and len(out) > 8:
        c0, c1 = col
        for _ in range(2):
            l = out[-1]
            if len(l) <= 3 and sum(len(re.sub(r'\W', '', w[0])) for w in l) <= 22 and min(w[1] for w in l) > c0 + 0.25 * (c1 - c0): out = out[:-1]
            else: break
    return out, col


def write_xml(pages, fn):
    with open(fn, 'w', encoding='utf-8') as f:
        f.write('<DjVuXML><BODY>\n')
        for wd, ht, lines in pages:
            f.write('<OBJECT width="%d" height="%d">\n' % (wd, ht))
            for l in lines:
                f.write('<LINE>' + ''.join('<WORD coords="%d,%d,%d,%d">%s</WORD>' % (w[1], w[4], w[3], w[2], html.escape(w[0], quote=False)) for w in l) + '</LINE>\n')
            f.write('</OBJECT>\n')
        f.write('</BODY></DjVuXML>\n')


PDF46 = os.path.join(WORK, 'scans', 'pdf', 'JBP46.pdf')
Z46 = 2500 / 300   # pixels per PDF point of the 1646 scan


def pdf_pages():
    """The OCR text layer of the 1646 scan (the PDF archive.org serves), as pages of lines of words in pixels; leaf = scan - 1."""
    import pymupdf
    out = []
    for pg in pymupdf.open(PDF46):
        lines = collections.OrderedDict()
        for x0, y0, x1, y1, t, bl, li, wn in pg.get_text('words'):
            if t.strip(): lines.setdefault((bl, li), []).append((t.strip(), int(x0 * Z46), int(y0 * Z46), int(x1 * Z46), int(y1 * Z46)))
        out.append((int(pg.rect.width * Z46), int(pg.rect.height * Z46), list(lines.values())))
    return out


def render46(lf):
    """The image of leaf lf of the 1646 scan (scan lf + 1), rendered from the PDF at its resolution."""
    fn = img_path('1646', lf)
    if os.path.exists(fn) and os.path.getsize(fn) > 5000: return fn
    import pymupdf
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    pm = pymupdf.open(PDF46)[lf].get_pixmap(matrix=pymupdf.Matrix(Z46, Z46), colorspace=pymupdf.csGRAY, annots=False)
    pm.save(fn.replace('.jpg', '.png')); from PIL import Image
    Image.open(fn.replace('.jpg', '.png')).save(fn, quality=88); os.remove(fn.replace('.jpg', '.png'))
    return fn


def cmd_streams():
    os.makedirs(os.path.join(W, 'main'), exist_ok=True)
    P = pdf_pages(); F = [(wd, ht, filter_page(wd, ht, ls)[0]) for wd, ht, ls in P]
    write_xml(F, os.path.join(W, 'main', '1646_pdf.xml'))
    print('1646 pdf', 'leaves', len(F), 'words', sum(len(l) for _, _, ls in F for l in ls))
    for p in PRINTS:
        D = djvu_pages(p); sizes = [(wd, ht) for wd, ht, _ in D]
        for o, pages in (('djvu', D), ('tess', tess_pages(p, sizes))):
            F = []; nocol = 0
            for wd, ht, lines in pages:
                ls, col = filter_page(wd, ht, lines); F.append((wd, ht, ls)); nocol += col is None and len(lines) > 5
            fn = os.path.join(W, 'main', '%s_%s.xml' % (p, o)); write_xml(F, fn)
            print(fn, 'leaves', len(F), 'words', sum(len(l) for _, _, ls in F for l in ls), 'of', sum(len(l) for _, _, ls in pages for l in ls),
                  'pages without a column', nocol)
            # the raw stream: every word, lines in the order of their height; for the places where the filter may have cut a word
            R = [(wd, ht, sorted([l for l in lines if l], key=lambda l: sorted(w[2] + w[4] for w in l)[len(l) // 2])) for wd, ht, lines in pages]
            write_xml(R, os.path.join(W, 'main', '%s_%s_raw.xml' % (p, o)))


# ---------- collate ----------
GREEK = re.compile('[\u0370-\u03ff\u1f00-\u1fff\u0590-\u05ff\u1d2c-\u1dbf]')   # Greek, Hebrew, superscript letters: not compared
ROMAN = re.compile(r'^[iuxlcdm]+$')   # folded (v as u)
SKIP = ('Prol.0', 'I.0.0', 'II.0.0', 'III.0.0')   # the headings of the Prolegomena and the books: set otherwise in 1631
SHORT = set('a e o ab ac ad an at de do ea ei eo ex id ii in ii ia ne ob os fe fi re te tu ut ue nc'.split())   # short words (folded)
AMP = {'af', 'c', 'et', 'ec', 'fc', 'ac', 'oc', 'x', 'e', 'cc', 'ct', 'at', 'ft', 'xc', 'fx', 'al', 'k', 'z'}   # what an OCR makes of &


def f2(w): return w.replace('j', 'i').replace('v', 'u').replace('ß', 'ff')


def fold(w): return f2(mc.fold(w))


WORD46 = re.compile(r'[^\W\d_]+(?:\u00ad[^\W\d_]+)*')   # a soft hyphen of the transcription inside a word (3 in the text) joins


def tokens(text):
    """[(folded word, start, end, greek)] of a part of the 1646 text."""
    return [(fold(m.group().replace('\u00ad', '')), m.start(), m.end(), bool(GREEK.search(m.group()))) for m in WORD46.finditer(text)]


def witness(p, o, V):
    Wt = mc.Witness(os.path.join(W, 'main', '%s_%s.xml' % (p, o)), PRINTS.get(p, 'JBP46'), os.path.join(W, 'img', p), 'x', vocab=V, head=False)
    Wt.image = (lambda lf: render46(lf)) if p == '1646' else (lambda lf, p=p: fetch(p, lf))
    Wt.words = [f2(t[0]) for t in Wt.toks]
    Wt.ix = collections.defaultdict(list)
    for i in range(len(Wt.words) - 4): Wt.ix[tuple(Wt.words[i:i + 5])].append(i)
    Wt.name = '%s %s' % (p, o)
    return Wt


def skel(w):
    """A word with the spellings of the period that the prints vary in made one: ae and oe as e, y as i, k as c, ch as h, a
    double letter single, ci before a vowel as ti, m before q or d as n, quu as cu, mpt and mps as mt and ms."""
    w = w.replace('ae', 'e').replace('oe', 'e').replace('y', 'i').replace('k', 'c').replace('ch', 'h').replace('quu', 'cu')
    w = re.sub(r'ci(?=[aeiou])', 'ti', w); w = re.sub(r'm(?=[qd])', 'n', w); w = w.replace('xf', 'x').replace('dq', 'cq')
    w = re.sub(r'mp(?=[tf])', 'm', w)   # promptus and promtus, sumpsit and sumsit
    return re.sub(r'(.)\1+', r'\1', w)


def untilde(ws):
    """Words with the marks of abbreviation the OCR drops written out as far as they can be: "q" at a word's end as "que"."""
    return [w + 'ue' if w.endswith('q') and len(w) >= 2 else w for w in ws]


def spelled(B, R):
    """R differs from B only in spelling or word division, or by a mark of abbreviation the OCR drops (the stroke over a vowel
    for m or n: "ide" for "idem"; "q;" for "que")."""
    if ''.join(B) == ''.join(R): return True
    if ''.join(skel(w) for w in B) == ''.join(skel(w) for w in R): return True
    R = untilde(R)
    if ''.join(B) == ''.join(R): return True
    if len(B) == len(R) and all(b == r or (len(r) >= 2 and r[-1] in 'aeiou' and b in (r + 'm', r + 'n')) or
                               (len(b) >= 2 and b[-1] in 'aeiou' and r in (b + 'm', b + 'n')) for b, r in zip(B, R)): return True
    return False


# letters one OCR engine takes for others (folded forms: long s and s are f)
CONF = set(mc.PAIRS) | {(a, b) for x, y in [('ae', 'a'), ('ae', 'e'), ('ae', 'x'), ('ae', 'z'), ('ae', 'af'), ('ae', 'ac'),
    ('oe', 'e'), ('oe', 'ce'), ('oe', 'ae'), ('ct', 'd'), ('ct', 'dt'), ('ct', 'di'), ('ct', 'de'), ('ct', 'a'), ('ct', 't'), ('ct', 'c'),
    ('ct', 'ci'), ('ct', 'fl'), ('ct', 'cl'), ('m', 'in'), ('m', 'ni'), ('m', 'rn'), ('m', 'iii'), ('n', 'ii'), ('u', 'ii'), ('ri', 'n'),
    ('h', 'li'), ('h', 'b'), ('f', 'l'), ('f', 'i'), ('f', 't'), ('f', 'b'), ('f', 'r'), ('i', 't'), ('r', 't'), ('l', 't'), ('a', 'o'),
    ('u', 'o'), ('q', 'g'), ('d', 'cl'), ('ff', 'ft'), ('fi', 'h'), ('fl', 'h'), ('ri', 'u'), ('c', 'r'), ('e', 'r'), ('n', 'm'),
    ('a', 'x'), ('o', 'a'), ('b', 'l'), ('b', 'h'), ('i', 'j'), ('rn', 'n')] for a, b in ((x, y), (y, x))}
SYS = {(a, b) for x, y in [('ae', 'a'), ('ae', 'e'), ('ae', 'x'), ('ae', 'z'), ('ae', 'af'), ('oe', 'e'), ('oe', 'ce'), ('ct', 'd'),
    ('ct', 'dt'), ('ct', 'di'), ('ct', 'a'), ('ct', 'fl'), ('ct', 'cl')] for a, b in ((x, y), (y, x))}
THIN = set('iltfrje')


def confusable(B, R, pairs=CONF):
    """R is a usual misreading of B: each difference of letters is a pair the OCR confuses, or one thin letter lost or added.
    With pairs=SYS: R is B with one or two ligatures (ae, oe, ct) read as the OCR reads them, a misreading two engines share."""
    a, b = ''.join(B), ''.join(R)
    if not a or not b: return False
    if pairs is SYS:
        seen = {a}; front = {a}
        for _ in range(2):
            nxt = set()
            for x in front:
                for u, v in SYS_SUB:
                    k = x.find(u)
                    while k >= 0:
                        nxt.add(x[:k] + v + x[k + len(u):]); k = x.find(u, k + 1)
            if b in nxt: return True
            front = nxt - seen; seen |= nxt
        return False
    ops = mc.ops_of(a, b)
    if not ops or len(ops) > max(2, len(a) // 4): return False
    for tag, i1, i2, j1, j2 in ops:
        x, y = a[i1:i2], b[j1:j2]
        if (x, y) in pairs: continue
        if pairs is CONF and ((tag == 'delete' and x in THIN) or (tag == 'insert' and y in THIN)) and len(a) >= 4: continue
        return False
    return True


SYS_SUB = [('ae', 'a'), ('ae', 'e'), ('ae', 'x'), ('ae', 'z'), ('ae', 'af'), ('oe', 'e'), ('oe', 'ce'), ('ct', 'd'), ('ct', 'dt'),
           ('ct', 'di'), ('ct', 'a'), ('ct', 'fl'), ('ct', 'cl'), ('ct', 'ft')]


def wordlike(w, V): return V.get(w, 0) > 0 and (len(w) >= 3 or w in SHORT)


def kind(B, R, V, orig=''):
    """What one OCR reads at a place of 1646 (B: folded words; R: the OCR's, or None): same, spell (spelling or division only),
    abbr (one word written out in one print and cut short with a stop in the other: "Levit." and "Lev."), numeral (Roman figures,
    which the OCR reads as it may), noise (a word that is no word of the collection's Latin texts, a scrap of one or two letters, or
    a word cut in pieces), conf (a usual misreading of B), real (other words). orig: the 1646 words as printed."""
    if R is None: return '?'
    if R == B: return 'same'
    if spelled(B, R): return 'spell'
    if len(B) == 1 and len(R) == 1 and min(len(B[0]), len(R[0])) >= 2 and (B[0].startswith(R[0]) or R[0].startswith(B[0])) \
            and (orig[:1].isupper() or orig.rstrip().endswith('.')): return 'abbr'
    if B and all(ROMAN.match(w) for w in B) and all(ROMAN.match(w) or len(w) <= 2 for w in R): return 'numeral'
    if len(R) > len(B) and B and sim(''.join(B), ''.join(R)) >= 0.75: return 'noise'
    if any(not wordlike(w, V) for w in R): return 'noise'
    if confusable(B, R): return 'conf'
    if not R and B and all(ROMAN.match(w) for w in B): return 'numeral'
    return 'real'


def sim(a, b): return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def pair_tokens(B, R):
    """The words of a replaced stretch paired: [(base indices, OCR indices)], each base word with none, one, two or three OCR
    words (a word the OCR cut), two base words with one OCR word (words it ran together), an OCR word with no base word."""
    n, m = len(B), len(R)
    INF = float('inf'); D = [[INF] * (m + 1) for _ in range(n + 1)]; P = [[None] * (m + 1) for _ in range(n + 1)]; D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i][j] == INF: continue
            for di, dj in ((1, 0), (0, 1), (1, 1), (1, 2), (1, 3), (2, 1)):
                if i + di > n or j + dj > m: continue
                if di and dj: c = 1 - sim(''.join(B[i:i + di]), ''.join(R[j:j + dj])) + 0.15 * (di + dj - 2)
                else: c = 0.8
                if D[i][j] + c < D[i + di][j + dj]: D[i + di][j + dj] = D[i][j] + c; P[i + di][j + dj] = (di, dj)
    out = []; i, j = n, m
    while i or j:
        di, dj = P[i][j]; out.append((list(range(i - di, i)), list(range(j - dj, j)))); i -= di; j -= dj
    return out[::-1]


def statuses(T, al, Wt, V, amp, O):
    """Per base word and per gap (before word g) what one OCR shows: st[i] in exact / noise / conf / real / missing, rk[i] the
    OCR words paired with it; ins[g] the OCR words it has there that 1646 lacks, ist[g] noise or real."""
    n = len(T); st = [None] * n; rk = [[] for _ in range(n)]; ins = collections.defaultdict(list); ist = {}
    if not al: return None
    m = al[3]
    for i, j in m.items(): st[i] = 'exact'; rk[i] = [j]
    for tag, i1, i2, j1, j2 in al[1]:
        if tag == 'delete':
            for i in range(i1, i2): st[i] = 'missing'
            continue
        if tag == 'insert':
            ins[i1] += list(range(j1, j2)); continue
        for bis, rjs in pair_tokens(T[i1:i2], Wt.words[j1:j2]):
            bis = [i1 + x for x in bis]; rjs = [j1 + x for x in rjs]
            if not bis:
                # an OCR word with no base word: an insertion before the next base word of the stretch
                nxt = [i for i in range(i1, i2) if st[i] is None]
                ins[nxt[0] if nxt else i2] += rjs; continue
            if not rjs:
                for i in bis: st[i] = 'missing'
                continue
            B = [T[i] for i in bis]; R = [Wt.words[j] for j in rjs]; k = kind(B, R, V, ' '.join(O[i] for i in bis))
            s_ = {'same': 'exact', 'spell': 'exact', 'abbr': 'exact', 'numeral': 'exact', 'noise': 'noise', 'conf': 'conf', 'real': 'real'}[k]
            if s_ == 'noise' and sim(''.join(B), ''.join(R)) < 0.4 and all(wordlike(w, V) for w in R if len(w) >= 3) and any(len(w) >= 3 for w in R): s_ = 'real'
            for i in bis: st[i] = s_; rk[i] = rjs
    for g, js in ins.items():
        R = [Wt.words[j] for j in js]
        if g in amp and all(w in AMP for w in R): ist[g] = 'noise'
        elif all(not wordlike(w, V) for w in R): ist[g] = 'noise'
        else: ist[g] = 'real'
    for i in range(n):
        if st[i] is None: st[i] = 'missing'
    return st, rk, ins, ist


def print_places(T, S):
    """The places where a print may differ from 1646, from the statuses of its OCRs S (None for an OCR not aligned):
    [(a, b)], b > a, or b == a for words the print has before base word a."""
    Ss = [x for x in S if x]
    if not Ss: return [], False
    n = len(T)
    bad = [not any(x[0][i] == 'exact' for x in Ss) and not all(x[0][i] == 'noise' for x in Ss) for i in range(n)]
    gbad = {}
    for g in range(n + 1):
        has = [x for x in Ss if g in x[3]]
        if len(has) < len(Ss) or not has: continue   # an OCR reads no words there
        if all(x[3][g] == 'noise' for x in has): continue
        gbad[g] = True
    out = []; i = 0
    while i < n:
        if bad[i]:
            j = i
            while j < n and bad[j]: j += 1
            out.append([i, j]); i = j
        else: i += 1
    for g in sorted(gbad):
        if any(a <= g <= b for a, b in out): continue
        out.append([g, g])
    return sorted(tuple(x) for x in out), True


def reading(T, x, Wt, a, b):
    """The words of one OCR at base words a..b-1 (with the words it adds inside and at the edges of the place), or None."""
    if not x: return None, None
    st, rk, ins, ist = x
    js = set()
    for i in range(a, b): js.update(rk[i])
    for g in range(a, b + 1):
        if g in ins and (a < g < b or ist.get(g) == 'real' or a == b): js.update(ins[g])
    js = sorted(js)
    return [Wt.words[j] for j in js], ((js[0], js[-1] + 1) if js else None)


def verdict(ks, rs, B):
    """The verdict of one print from its two OCRs (kinds ks, readings rs): base (an OCR reads 1646), agree (both read the same
    other words, words of the collection), ocr (misreadings only), odd (both read the same letters, no word), read (to be read
    on the page), none (neither OCR aligned there). Where one OCR reads other words and the other a misreading closer to 1646, or
    the one has no word where the other has a misreading, the other words are taken for a misreading too."""
    if any(k in ('same', 'spell', 'abbr', 'numeral') for k in ks): return 'base'
    if rs[0] is not None and rs[0] == rs[1]:
        if confusable(B, rs[0], pairs=SYS): return 'ocr'
        return 'agree' if ks[0] in ('real', 'conf') else 'odd'
    real = [i for i, k in enumerate(ks) if k == 'real']
    if not real: return 'ocr' if any(k != '?' for k in ks) else 'none'
    if len(real) == 1 and len(ks) == 2:
        r, o = real[0], 1 - real[0]
        b = ''.join(B)
        if ks[o] in ('noise', 'conf') and rs[o] and (not rs[r] or sim(b, ''.join(rs[o])) > sim(b, ''.join(rs[r]))): return 'ocr'
    return 'read'


def latin_vocabulary():
    """The folded words of the collection's Latin editions (edition.json lang "la"), with their counts; and the vocabulary of all
    editions in mil_collate's form (for joining words divided at a line end)."""
    la = {os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(ROOT, 'editions', '*', 'edition.json'))
          if json.load(open(f, encoding='utf-8')).get('lang') == 'la'}
    other = [os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(ROOT, 'editions', '*', 'text.json'))
             if os.path.basename(os.path.dirname(f)) not in la]
    V = mc.vocabulary(skip=other); V2 = collections.Counter()
    for k, v in V.items(): V2[f2(k)] += v
    return V, V2


def collate_units(V, V2, Ws, units, out):
    """The places of 1631 and 1632 that may differ from 1646 in the units: appended to out. Returns the counts."""
    cnt = collections.Counter(); share = collections.defaultdict(list)
    for ui, u in enumerate(units):
        text = u['text']; tk = tokens(text)
        keep = [k for k, t in enumerate(tk) if not t[3]]
        T = [tk[k][0] for k in keep]
        if len(T) < 6: cnt['units too short'] += 1; continue
        n = len(T)
        gap = lambda g: text[(tk[keep[g - 1]][2] if g else 0):(tk[keep[g]][1] if g < n else len(text))]
        O = [text[tk[keep[i]][1]:tk[keep[i]][2] + 1] for i in range(n)]
        gk = {g for g in range(n + 1) if GREEK.search(gap(g))}
        amp = {g for g in range(n + 1) if '&' in gap(g)}
        als = {k: mc.align(T, Ws[k]) for k in Ws}
        for k, al in als.items(): share[k].append(al[0] if al else 0)
        S = {k: statuses(T, als[k], Ws[k], V2, amp, O) for k in Ws}
        pp = {p: print_places(T, [S[(p, o)] for o in OCRS])[0] for p in PRINTS}
        merged = []   # places of the two prints that overlap or touch are one
        for a, b in sorted({x for p in PRINTS for x in pp[p]}):
            if merged and a <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], b)
            else: merged.append([a, b])
        for a, b in merged:
            cnt['places'] += 1
            if a == 0 or b >= n: cnt['at the edge of a unit'] += 1; continue
            if any(a <= g <= b for g in gk): cnt['next to Greek or Hebrew'] += 1; continue
            s0 = tk[keep[a]][1] if b > a else tk[keep[a - 1]][2]; s1 = tk[keep[b - 1]][2] if b > a else s0
            if '[' in text[max(0, s0 - 3):s1 + 3] or ']' in text[max(0, s0 - 3):s1 + 3]:
                cnt['a mark of doubt in 1646 (J15)'] += 1; continue
            B = T[a:b]; orig = text[s0:s1 + 1]
            rd = {}; sp = {}
            for k in Ws: rd[k], sp[k] = reading(T, S[k], Ws[k], a, b)
            ks = {k: kind(B, rd[k], V2, orig) for k in Ws}
            pv = {}
            for p in PRINTS:
                if not any(a2 <= b and b2 >= a for a2, b2 in pp[p]) and any(S[(p, o)] for o in OCRS): pv[p] = 'base'; continue
                pv[p] = verdict([ks[(p, o)] for o in OCRS], [rd[(p, o)] for o in OCRS], B)
            # words run together or cut at a line end by the OCR: 1646's words with the end of the word before or the start of the
            # word after stand in the OCR's letters there, read without spaces
            bw = ''.join(B); ctx = [T[a - 1][-3:] + bw, bw + T[b][:3]] if bw else [T[a - 1][-3:] + T[b][:3]]
            for p in PRINTS:
                if pv[p] == 'base' or len(bw) == 1: continue
                for o in OCRS + tuple(x + '_raw' for x in OCRS):
                    nr = mc.near(als[(p, o)], a, b, 3) if als.get((p, o)) else None
                    if nr and any(c in ''.join(Ws[(p, o)].words[nr[0]:nr[1]]) for c in ctx): pv[p] = 'base'; cnt['run together, %s' % p] += 1; break
            if all(v == 'base' for v in pv.values()): cnt['both prints read 1646'] += 1; continue
            K = lambda k: '%s %s' % k
            pl = {'unit': u['id'], 'a': a, 'b': b, 'at': [s0, s1], 'text': text[s0:s1],
                  'big': len(B) > 8 or any(r is not None and len(r) > 8 for r in rd.values()),
                  'before': text[tk[keep[max(0, a - 4)]][1]:tk[keep[a - 1]][2]], 'after': text[tk[keep[b]][1]:tk[keep[min(n - 1, b + 3)]][2]],
                  'B': B, 'read': {K(k): rd[k] for k in Ws}, 'kind': {K(k): ks[k] for k in Ws}, 'print': pv,
                  'ocr': {K(k): Ws[k].original(*sp[k]) for k in Ws if sp[k]},
                  'span': {K(k): list(sp[k]) for k in Ws if sp[k]},
                  'near': {K(k): list(mc.near(als[k], a, b, 4) or []) for k in Ws if als[k]},
                  'anchor': {K(k): als[k][3][min(als[k][3], key=lambda i: abs(i - a))] for k in Ws if als[k] and als[k][3]}}
            out.append(pl); cnt['to sort'] += 1
        if ui % 200 == 0: print(ui, len(units), len(out), flush=True)
    for k in sorted(share): print(k, 'mean share', round(sum(share[k]) / len(share[k]), 3))
    return cnt


def cmd_collate():
    V, V2 = latin_vocabulary()
    Ws = {(p, o): witness(p, o, V) for p in PRINTS for o in OCRS}
    Ws[('1646', 'pdf')] = witness('1646', 'pdf', V)
    for p in PRINTS:
        for o in OCRS: Ws[(p, o + '_raw')] = witness(p, o + '_raw', V)
    for k, Wt in Ws.items(): print(k, 'words', len(Wt.words), flush=True)
    TX = json.load(open(os.path.join(EDD, 'text.json'), encoding='utf-8'))
    units = [u for u in TX['units'] if u['id'] not in SKIP]
    places = []
    cnt = collate_units(V, V2, Ws, units, places)
    C = collections.Counter(tuple(sorted(pl['print'].items())) for pl in places)
    json.dump({'counts': dict(cnt), 'verdicts': {repr(k): v for k, v in C.most_common()}, 'places': places},
              open(os.path.join(W, 'collation.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(dict(cnt)); [print(' ', k, v) for k, v in C.most_common(30)]


# ---------- sort: what the script settles and what goes to a reader ----------
BASEK = ('same', 'spell', 'abbr', 'numeral')
OC = [(p, o) for p in PRINTS for o in OCRS]


def K(p, o): return '%s %s' % (p, o)


def extra_words(pl, k, V):
    """The words of the collection's Latin that OCR k reads at the place and 1646 does not have there."""
    R = pl['read'][k]
    if R is None: return set()
    return {w for w in R if wordlike(w, V) and w not in pl['B'] and len(w) >= 2
            and not any(confusable([b], [w], pairs=SYS) or confusable([b], [w]) or spelled([b], [w]) for b in pl['B'])}


def shape(B, R):
    """How a reading R differs from 1646's words B: omit (no words), add (1646 has none), part (a part of 1646's one word, as an
    OCR leaves it when a word is divided at a line end), conf (a usual misreading of B), words (other words)."""
    if not R: return 'omit'
    if not B: return 'add'
    b, r = ''.join(B), ''.join(R)
    if len(B) == 1 and len(R) == 1 and (b.startswith(r) or b.endswith(r)): return 'part'
    if confusable(B, R) or confusable(B, R, pairs=SYS): return 'conf'
    return 'words'


def decide(pl, V):
    """The class of a place and, per print, what the script reads there: B (1646's words), other words, or None (to be read).
    Classes: ocr (misreadings only), letter (a letter of 1646's text that 1631 and 1632 do not set: a mark), one (a word of one
    letter that the OCRs lose), confirmed (a print's two OCRs read the same other words, not a usual misreading of 1646's: the
    script takes it), read (a reader looks: the OCRs share a reading, or a print's two OCRs agree on words lost, cut or misread)."""
    B = pl['B']; R = pl['read']; Kd = pl['kind']
    if len(B) == 1 and len(B[0]) == 1 and pl['text'] not in ('à', 'á', 'è', 'é', 'ò', 'ó', 'ô', 'â', 'O', 'o') \
            and all(R[K(p, o)] in ([], None) for p, o in OC):
        return 'letter', {}
    st = {}
    for p in PRINTS:
        ks = [Kd[K(p, o)] for o in OCRS]; rs = [R[K(p, o)] for o in OCRS]
        raw = [Kd.get(K(p, o + '_raw')) for o in OCRS]
        if any(k in BASEK for k in ks + raw) or pl['print'][p] == 'base': st[p] = ('base', B)
        elif all(r == [] for r in rs) and any(k in BASEK + ('conf',) for k in raw if k): st[p] = ('base', B)   # the filter cut it
        elif rs[0] is not None and rs[0] == rs[1] and ks[0] in ('real', 'conf') and not confusable(B, rs[0], pairs=SYS): st[p] = ('agree', rs[0])
        else: st[p] = ('open', None)
    agree = [p for p in PRINTS if st[p][0] == 'agree']
    live = [K(p, o) for p, o in OC if st[p][0] != 'base']   # the OCRs of a print that reads 1646 there do not count
    if agree:
        sh = {shape(B, st[p][1]) for p in agree}
        if sh == {'omit'} and len(B) == 1 and len(B[0]) == 1: return 'one', {}
        out = {}
        for p in PRINTS:
            if st[p][0] != 'open': out[p] = st[p][1]; continue
            q = agree[0]; got = [R[K(p, o)] for o in OCRS if R[K(p, o)] == st[q][1]]
            out[p] = st[q][1] if got else None
        if sh == {'words'}: return 'confirmed', out
        return 'read', {p: (B if st[p][0] == 'base' else None) for p in PRINTS}
    reads = [(k, tuple(R[k])) for k in live if R[k] is not None and Kd[k] in ('real', 'conf')]
    cnt = collections.Counter(r for _, r in reads)
    shared = [r for r, n in cnt.items() if n >= 2 and not confusable(B, list(r), pairs=SYS)]
    ew = collections.Counter(w for k in live for w in extra_words(pl, k, V))
    if shared or any(n >= 2 for n in ew.values()):
        if all(st[p][0] == 'base' for p in PRINTS): return 'ocr', {}
        if shared and all(len(r) == 0 for r in shared) and len(B) == 1 and len(B[0]) == 1: return 'one', {}
        return 'read', {p: (B if st[p][0] == 'base' else None) for p in PRINTS}
    # one OCR reads other words of the collection's Latin, and the other OCR of that print a misreading nearer to them than to
    # 1646's words (or nothing aligned there, and the words are long and far from 1646's)
    b = ''.join(B)
    for p in PRINTS:
        if st[p][0] == 'base': continue
        rs = [R[K(p, o)] for o in OCRS]; ks = [Kd[K(p, o)] for o in OCRS]
        for i in range(2):
            r, other = rs[i], rs[1 - i]
            if r is None or not r or ks[i] != 'real' or shape(B, r) != 'words' or not all(wordlike(w, V) for w in r): continue
            x = ''.join(r)
            if (other is None and len(x) >= 5 and sim(b, x) < 0.7) or (other is not None and sim(''.join(other), x) > sim(''.join(other), b) + 0.1):
                return 'single', {q: (B if st[q][0] == 'base' else None) for q in PRINTS}
    if shared_edit(B, [R[k] for k in live]) or lost(B, {p: [R[K(p, o)] for o in OCRS] for p in PRINTS if st[p][0] != 'base'}):
        return 'flag', {q: (B if st[q][0] == 'base' else None) for q in PRINTS}
    return 'ocr', {}


# ligatures the OCRs read alike (1646's ae, oe and ct as one letter, and what an OCR makes of it), and letters both engines
# misread alike (long s as l or i or lost, i as t or l, ...): an edit of these two OCRs share is no sign of a change
LIG = {'\u00e6': {'a', 'e', 'x', 'z', 'af', 'ae', 'ac', 'f', ''}, '\u0153': {'e', 'ce', 'oe', 'ae', 'o', ''},
       '\u0109': {'d', 'dt', 'di', 'a', 'fl', 'cl', 'ft', 't', 'c', 'ct', 'de', 'ci'}}
SHARED_OCR = {('f', 'l'), ('f', ''), ('ae', ''), ('i', 't'), ('i', 'l'), ('ae', 'f'), ('fi', ''), ('ct', ''), ('q', ''), ('if', 'u'),
              ('n', 'ri'), ('h', 'b'), ('l', ''), ('f', 'i'), ('t', 'f'), ('e', 'c'), ('u', 'a'), ('d', ''), ('n', 'h'), ('n', 'p'), ('c', 'f')}


def edits(b, r):
    """The edits that turn 1646's letters b into an OCR's letters r, as (start, end, new letters), less those that are no sign
    of a change: a ligature read as OCRs read it, a letter both engines misread alike, a run of letters lost, words run on at
    the ends."""
    out = set()
    b = b.replace('ae', '\u00e6').replace('oe', '\u0153').replace('ct', '\u0109')
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, b, r, autojunk=False).get_opcodes():
        if tag == 'equal': continue
        x, y = b[i1:i2], r[j1:j2]
        if len(x) == 1 and x in LIG and y in LIG[x]: continue
        if len(x) == 2 and x[0] in LIG and y[:len(y) - 1] in LIG[x[0]] and y[-1:] == x[1]: continue
        if tag == 'insert' and (i1 == 0 or i1 == len(b)): continue
        if (x, y) in SYS or (y, x) in SYS or (x, y) in SHARED_OCR: continue
        if not y and len(x) >= 2: continue
        out.add((i1, i2, y))
    return out


def shared_edit(B, reads):
    """Two OCRs (of either print) make the same edit of 1646's letters at the place: the sign of a change the OCRs read
    alike, though neither reads a word of the collection's Latin."""
    b = ''.join(B)
    cnt = collections.Counter(e for r in reads if r is not None for e in edits(b, ''.join(r)))
    return any(n >= 2 for n in cnt.values())


def lost(B, byprint):
    """Both OCRs of a print read nothing, or a scrap of three letters at most unlike them, where 1646 has a word of four
    letters or more: a word the print may lack."""
    b = ''.join(B)
    if len(b) < 4: return False
    for p, rs in byprint.items():
        rs = [r for r in rs if r is not None]
        if len(rs) == 2 and all(len(''.join(r)) <= 3 and sim(b, ''.join(r)) < 0.5 for r in rs): return True
    return False


def cmd_sort():
    V, V2 = latin_vocabulary()
    C = json.load(open(os.path.join(W, 'collation.json'), encoding='utf-8'))
    cls = collections.Counter(); ex = collections.defaultdict(list)
    for pl in C['places']:
        c, out = decide(pl, V2)
        key = c + (' ' + ' '.join('%s:%s' % (p, 'base' if out.get(p) == pl['B'] else '?' if out.get(p) is None else 'other') for p in PRINTS) if c in ('confirmed', 'read', 'single', 'flag') else '')
        cls[key] += 1; ex[key].append(pl)
    for k, v in cls.most_common(): print(v, k)
    return ex


# ---------- crops and reader batches ----------
RD = os.path.join(W, 'read')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'READ_PROMPT_JBP_1631.md')
ORDER = {'1646': ('pdf',), '1631': ('tess', 'djvu', 'tess_raw', 'djvu_raw'), '1632': ('tess', 'djvu', 'tess_raw', 'djvu_raw')}


def crop_parts(pl, Ws, maxw=1100):
    """[(label, image)]: the lines of the place in each print (1646 from the PDF, 1631 and 1632 from archive.org), found by the
    OCR that aligned there (Tesseract first, then the djvu OCR, then the unfiltered streams); one line above and below. Where no
    OCR aligned near the place, the lines round the nearest word an OCR aligned (three above and below). Returns the parts and
    the prints with no crop."""
    out = []; missing = []
    lim = 16 if pl['big'] else 9
    for p in ('1646',) + tuple(PRINTS):
        got = False
        for o in ORDER[p]:
            nr = pl['near'].get(K(p, o))
            if not nr or nr[1] - nr[0] > 80: continue
            Wt = Ws[(p, o)]; spans = Wt.lines_of(range(*nr), pad_lines=1)
            if len(spans) > 2 or sum(hi - lo + 1 for _, lo, hi in spans) > lim: continue
            for n, (lf, c) in enumerate(Wt.crop(range(*nr), pad_lines=1, maxw=maxw)):
                out.append(('%s%s' % (p, '' if n == 0 else ' (next page)'), c))
            got = True; break
        if not got:
            for o in ORDER[p]:
                j = pl['anchor'].get(K(p, o))
                if j is None: continue
                for n, (lf, c) in enumerate(Ws[(p, o)].crop([j], pad_lines=3, maxw=maxw)):
                    out.append(('%s%s' % (p, '' if n == 0 else ' (next page)'), c))
                got = True; break
        if not got: missing.append(p)
    return out, missing


def trim(t, side, n=70):
    """The context of a place no longer than n letters, cut at a space (side -1: the end of t kept; 1: the start)."""
    if len(t) <= n: return t
    if side < 0: k = t.find(' ', len(t) - n); return t[k + 1:] if k >= 0 else t[-n:]
    k = t.rfind(' ', 0, n); return t[:k] if k > 0 else t[:n]


def all_witnesses(V):
    Ws = {(p, o): witness(p, o, V) for p in PRINTS for o in ORDER[p]}
    Ws[('1646', 'pdf')] = witness('1646', 'pdf', V)
    return Ws


def cmd_batches():
    """The reader batches of round 1 (work/jbp_changes/read/): R, for Claude Sonnet: the places the script leaves open (read,
    single), the confirmed places where a print is not settled or the 1646 OCR does not read 1646's words, and 80 places of the
    class ocr drawn at random (to measure what the script lets pass); K, for Claude Opus: 50 of the other confirmed places drawn
    at random (to measure the script's error). The reader copies the stretch in each print; one prompt for both."""
    import random
    V, V2 = latin_vocabulary()
    C = json.load(open(os.path.join(W, 'collation.json'), encoding='utf-8'))
    R, Kc, ocr = [], [], []
    for n, pl in enumerate(C['places']):
        c, out = decide(pl, V2)
        pl['n'] = n; pl['class'] = c
        if c in ('read', 'single'): R.append(pl)
        elif c == 'confirmed':
            if any(v is None for v in out.values()) or pl['kind']['1646 pdf'] not in BASEK: pl['class'] = 'confirmed, open'; R.append(pl)
            else: Kc.append(pl)
        elif c == 'ocr': ocr.append(pl)
    rnd = random.Random(1631)
    sample = rnd.sample(ocr, 80)
    for pl in sample: pl['class'] = 'ocr, sample'
    check = rnd.sample(Kc, 50)
    for pl in check: pl['class'] = 'confirmed, check'
    # R in three groups, each in the order of the text, so that the batches of one group can be run or left alone: the places
    # the script leaves open (read, confirmed open), the class single, the sample of the class ocr
    grp = lambda pl: 0 if pl['class'] in ('read', 'confirmed, open') else 1 if pl['class'] == 'single' else 2
    R = sorted(R + sample, key=lambda pl: (grp(pl), pl['n'])); check = sorted(check, key=lambda pl: pl['n'])
    Ws = all_witnesses(V)
    for d in ('in', 'out', 'img'): os.makedirs(os.path.join(RD, d), exist_ok=True)
    items = []; miss = collections.Counter()
    for grp, pls in (('r', R), ('k', check)):
        for i, pl in enumerate(pls):
            key = '%s%04d' % (grp, i + 1)
            fn = os.path.join(RD, 'img', key + '.jpg')
            parts, missing = crop_parts(pl, Ws)
            for p in missing: miss[p] += 1
            if parts: mc.stack(parts, fn, width=1100)
            items.append({'key': key, 'n': pl['n'], 'class': pl['class'], 'unit': pl['unit'], 'at': pl['at'], 'image': fn if parts else '',
                          'missing': missing, 'before': trim(pl['before'], -1), 'words': pl['text'], 'after': trim(pl['after'], 1)})
        print(grp, len(pls), 'images made', flush=True)
    json.dump({'counts': {'R': len(R), 'K': len(check), 'missing crops': dict(miss)}, 'items': items},
              open(os.path.join(RD, 'items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # batches: 25 items for Claude Sonnet, 25 for Claude Opus
    jobs = []
    WHAT = {'read': 'places the script leaves open', 'confirmed, open': 'places the script leaves open', 'single': 'places one OCR reads otherwise',
            'ocr, sample': 'places the script takes for misreadings, a sample', 'confirmed, check': 'places the script confirmed, read again to check it'}
    nb = collections.Counter()
    for g, model, per in (('r', 'Claude Sonnet', 25), ('k', 'Claude Opus', 25)):
        groups = collections.OrderedDict()
        for it in items:
            if it['key'][0] == g and it['image']: groups.setdefault(WHAT[it['class']], []).append(it)
        B = []
        for what, its in groups.items():
            bb = [its[k:k + per] for k in range(0, len(its), per)]
            if len(bb) > 1 and len(bb[-1]) < 10: last = bb.pop(); bb[-1] += last
            B += [(what, b) for b in bb]
        for k, (what, part) in enumerate(B):
            name = '%s%02d' % (g, k + 1); grp = g
            fin = os.path.join(RD, 'in', name + '.json'); fout = os.path.join(RD, 'out', name + '.json')
            json.dump({'items': [{x: it[x] for x in ('key', 'unit', 'image', 'before', 'words', 'after')} for it in part]},
                      open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            jobs.append({'task': 'JBP46 changes %s: De iure belli ac pacis, 1631 and 1632 against 1646 on the page, %s, %d places' %
                         (name, what, len(part)),
                         'model': model, 'prompt': 'Read %s and follow it. Read %s and write %s.' % (PROMPT, fin, fout)})
    json.dump(jobs, open(os.path.join(RD, 'jobs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('R', len(R), 'K', len(check), 'missing crops', dict(miss), 'batches', collections.Counter(j['model'] for j in jobs))


# ---------- what the readers read ----------
CUT = re.compile(r'cut off|cut-off|not in (the )?(image|crop)|not shown|not visible|not found|outside|does not show|doesn.t show|not present in|missing|beyond the crop|below the crop|above the crop|ends before|starts after|truncat', re.I)
YEARS = ('1646', '1631', '1632')


def rtokens(t):
    """The folded words of a reader's copy: a word divided at a line end joined ("occi-|dantur", "conser|vatio")."""
    t = re.sub(r'-\s*\|\s*', '', t or ''); t = re.sub(r'\s*\|\s*(?=\w)', lambda m: ' ' if m.group(0).strip() == '|' and ' ' in m.group(0) else '', t)
    t = unicodedata.normalize('NFD', t).replace('\u0303', '\u0167')   # a tilde over a vowel (m or n): kept as a letter, then ~
    t = t.replace('[?]', '\u01c2')   # a letter not read: kept as a letter
    return [fold(m.group()).replace('\u0167', '~') for m in mc.WORDRE.finditer(t) if not GREEK.search(m.group())]


def tilde_eq(B, R):
    """R is B with m or n written as a stroke over the vowel before it (~ in R)."""
    if len(B) != len(R) or not any('~' in r for r in R): return False
    return all(b == r or re.fullmatch('[mn]'.join(re.escape(x) for x in r.split('~')), b) for b, r in zip(B, R))   # re.escape escapes ~ too


def compare(it, reads):
    """The reader's copy of one print against 1646's words at the place: (verdict, differences [(1646's words, the print's)],
    covered). same: the same words, spelling, word division and the marks of abbreviation aside; differ: other words; unsure: a
    letter the reader could not read in the differing words. covered: the copy agrees with 1646 on a word on each side of the
    place (or the place is at an end of the stretch)."""
    T = rtokens(' '.join(x for x in (it['before'], it['words'], it['after']) if x)); Rr = rtokens(reads)
    w0 = len(rtokens(it['before'])); w1 = w0 + len(rtokens(it['words']))
    out = []; left = w0 == 0; right = w1 >= len(T)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, T, Rr, autojunk=False).get_opcodes():
        if tag == 'equal':
            left |= i1 <= w0 - 1 < i2; right |= i1 <= w1 < i2; continue
        Bw, Rw = T[i1:i2], Rr[j1:j2]
        if spelled(Bw, Rw) or tilde_eq(Bw, Rw) or spelled(Bw, [r.replace('~', 'n') for r in Rw]) or spelled(Bw, [r.replace('~', 'm') for r in Rw]):
            left |= i1 <= w0 - 1 < i2; right |= i1 <= w1 < i2; continue
        if i1 == 0 and not Bw or i2 == len(T) and not Bw: continue   # words more beyond the stretch
        if not (i1 < w1 and i2 > w0) and not (i1 == i2 and w0 <= i1 <= w1) and not (w0 == w1 and i1 <= w0 <= i2): continue   # elsewhere
        out.append((Bw, Rw))
    if not out: return 'same', [], True
    if any('\u01c2' in w for _, Rw in out for w in Rw): return 'unsure', out, left and right
    return 'differ', out, left and right


def readings():
    """{key: {'item': item, 'sonnet': reading or None, 'opus': reading or None}} from the outputs of round 1."""
    I = json.load(open(os.path.join(RD, 'items.json'), encoding='utf-8'))['items']
    out = {it['key']: {'item': it, 'r1': None} for it in I}
    for f in sorted(glob.glob(os.path.join(RD, 'out', '*.json'))):
        for r in json.load(open(f, encoding='utf-8'))['readings']:
            if r.get('key') in out: out[r['key']]['r1'] = r
    return out


def status(it, r):
    """Per print: (verdict, differences). Verdicts: same, differ, unsure (the reader says so, or a letter not read), cut (no crop
    of the print, no copy, or a copy that stops short of the place where the reader says the crop is cut)."""
    st = {}
    note = (r or {}).get('note', '') or ''
    for y in YEARS:
        rd = (r or {}).get('reads' + y, '') or ''
        if y in it['missing'] or not rd.strip(): st[y] = ('cut', []); continue
        v, d, cov = compare(it, rd)
        if (r or {}).get('same' + y) == 'unsure': v = 'unsure'
        if v == 'differ' and not cov and CUT.search(note): v = 'cut'
        st[y] = (v, d)
    return st


def cmd_stats():
    """What round 1 read: per class and print, the verdicts; the script's error on the confirmed places Claude Opus read; what
    the script let pass in the sample of the class ocr."""
    V, V2 = latin_vocabulary()
    C = json.load(open(os.path.join(W, 'collation.json'), encoding='utf-8'))['places']
    RS = readings(); cnt = collections.Counter(); ex = collections.defaultdict(list)
    for k, x in RS.items():
        it, r = x['item'], x['r1']
        if r is None: cnt[(it['class'], 'no reading')] += 1; continue
        st = status(it, r)
        for y in YEARS: cnt[(it['class'], y, st[y][0])] += 1
        if it['class'] == 'confirmed, check':
            c, out = decide(C[it['n']], V2)
            for y in PRINTS:
                exp = out.get(y); v, d = st[y]
                got = 'base' if v == 'same' else 'other' if v == 'differ' else v
                want = 'base' if exp == C[it['n']]['B'] else 'other'
                cnt[('check', y, want, got)] += 1
                if want != got: ex['check'].append((k, y, want, got, it['words'], r.get('reads' + y), r.get('note')))
        if it['class'] == 'ocr, sample':
            for y in YEARS:
                if st[y][0] == 'differ': ex['sample'].append((k, y, it['words'], st[y][1], r.get('reads' + y)))
    for k in sorted(cnt, key=str): print(k, cnt[k])
    for k, v in ex.items():
        print('==', k, len(v))
        for e in v: print('  ', e)


# ---------- round 2: Claude Opus checks ----------
CHECK_PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'CHECK_PROMPT_JBP_1631.md')


def leaf_of(pl, p, Ws, C):
    """The leaf of print p at the place: from the OCR that aligned nearest; else from the places nearest it in the collation."""
    for o in ORDER[p]:
        nr = pl['near'].get(K(p, o)); j = nr[0] if nr else pl['anchor'].get(K(p, o))
        if j is not None: return Ws[(p, o)].place(j)[0][0]
    n = C.index(pl)
    for d in range(1, 40):
        for q in (n - d, n + d):
            if 0 <= q < len(C):
                for o in ORDER[p]:
                    j = C[q]['anchor'].get(K(p, o))
                    if j is not None: return Ws[(p, o)].place(j)[0][0]
    return None


def cmd_check():
    """Round 2 (work/jbp_changes/read/in2, out2): Claude Opus checks Claude Sonnet's copies (CHECK_PROMPT_JBP_1631.md). Groups:
    every place with a copy the reader was unsure of or the crop cut off (with whole pages of the prints the crop did not show
    whole); every place where the copy of 1646 differs from the edition's text (a correction of the text if it holds); a third
    of the other places where a copy of 1631 or 1632 differs, and a third of those where all three agree with 1646, drawn at
    random; and the 50 places the script confirmed that round 1 did not check (read afresh with READ_PROMPT_JBP_1631.md, since
    the 50 it checked showed the script wrong at 8 of 76 prints it called changed)."""
    import random
    V, V2 = latin_vocabulary()
    C = json.load(open(os.path.join(W, 'collation.json'), encoding='utf-8'))['places']
    RS = readings(); groups = collections.defaultdict(list)
    for k, x in RS.items():
        it, r = x['item'], x['r1']
        if it['class'] in ('single', 'confirmed, check') or r is None: continue
        st = status(it, r); vs = [st[y][0] for y in YEARS]
        g = 'cut' if 'cut' in vs else 'unsure' if 'unsure' in vs else 'base' if st['1646'][0] == 'differ' else 'differ' if 'differ' in vs else 'same'
        groups[g].append((it, r, st))
    rnd = random.Random(1632)
    pick = {'cut': groups['cut'] + groups['unsure'], 'base': groups['base'],
            'differ': rnd.sample(groups['differ'], round(len(groups['differ']) / 3)),
            'same': rnd.sample(groups['same'], round(len(groups['same']) / 3))}
    for g in pick: pick[g].sort(key=lambda x: x[0]['n'])
    # the confirmed places round 1 left unchecked
    checked = {x['item']['n'] for x in RS.values() if x['item']['class'] == 'confirmed, check'}
    conf = []
    for n, pl in enumerate(C):
        c, out = decide(pl, V2)
        if c == 'confirmed' and not any(v is None for v in out.values()) and pl['kind']['1646 pdf'] in BASEK and n not in checked: conf.append(n)
    print({g: len(v) for g, v in groups.items()}, {g: len(v) for g, v in pick.items()}, 'confirmed unchecked', len(conf), flush=True)
    Ws = all_witnesses(V)
    for d in ('in2', 'out2', 'img2'): os.makedirs(os.path.join(RD, d), exist_ok=True)
    items = []
    for g in ('cut', 'base', 'differ', 'same'):
        for it, r, st in pick[g]:
            pl = C[it['n']]; pages = []
            if g == 'cut':
                for y in YEARS:
                    if st[y][0] in ('cut', 'unsure') and (st[y][0] == 'cut' or y in it['missing']):
                        lf = leaf_of(pl, y, Ws, C)
                        if lf is None: continue
                        Wt = Ws[(y, ORDER[y][0])]
                        for l2 in (lf, lf + 1):
                            if l2 < len(Wt.leaves):
                                fn = os.path.join(RD, 'img2', '%s_%s_n%d.jpg' % (it['key'], y, l2)); Wt.page(l2, width=1300).save(fn, quality=80)
                                pages.append(fn)
            items.append({'key': it['key'], 'group': 'pages' if pages else g, 'unit': it['unit'], 'image': it['image'], 'pages': pages, 'before': it['before'],
                          'words': it['words'], 'after': it['after'], 'reading1646': r.get('reads1646', ''), 'reading1631': r.get('reads1631', ''),
                          'reading1632': r.get('reads1632', ''), 'reader_note': r.get('note', '')})
    # the confirmed places, read afresh (as round 1)
    for i, n in enumerate(conf):
        pl = C[n]; key = 'q%04d' % (i + 1); fn = os.path.join(RD, 'img2', key + '.jpg')
        parts, missing = crop_parts(pl, Ws)
        if parts: mc.stack(parts, fn, width=1100)
        items.append({'key': key, 'group': 'confirmed', 'n': n, 'unit': pl['unit'], 'at': pl['at'], 'image': fn if parts else '', 'missing': missing,
                      'before': trim(pl['before'], -1), 'words': pl['text'], 'after': trim(pl['after'], 1)})
    json.dump({'items': items}, open(os.path.join(RD, 'items2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    WHAT = {'pages': ('places the crop cut off, with whole pages', 10), 'cut': ('places the first reader was unsure of', 25), 'base': ('places where the copy of 1646 differs from the text', 25),
            'differ': ('a third of the places where 1631 or 1632 differs', 25), 'same': ('a third of the places where the prints agree with 1646', 25),
            'confirmed': ('places the script confirmed, read afresh', 25)}
    jobs = []; nb = 0
    for g, (what, per) in WHAT.items():
        its = [x for x in items if x['group'] == g and x['image']]
        bb = [its[k:k + per] for k in range(0, len(its), per)]
        if len(bb) > 1 and len(bb[-1]) < per // 2: last = bb.pop(); bb[-1] += last
        for part in bb:
            nb += 1; name = 's%02d' % nb
            fin = os.path.join(RD, 'in2', name + '.json'); fout = os.path.join(RD, 'out2', name + '.json')
            keys = ('key', 'unit', 'image', 'before', 'words', 'after') if g == 'confirmed' else \
                   ('key', 'unit', 'image', 'pages', 'before', 'words', 'after', 'reading1646', 'reading1631', 'reading1632', 'reader_note')
            json.dump({'items': [{x: it[x] for x in keys} for it in part]}, open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            pr = PROMPT if g == 'confirmed' else CHECK_PROMPT
            jobs.append({'task': 'JBP46 changes %s: De iure belli ac pacis, 1631 and 1632 against 1646 on the page, %s, %d places' % (name, what, len(part)),
                         'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (pr, fin, fout)})
    json.dump(jobs, open(os.path.join(RD, 'jobs2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('items', len(items), 'pages', sum(len(x.get('pages', [])) for x in items), 'batches', len(jobs),
          collections.Counter(x['group'] for x in items))


def cmd_flag():
    """The places of the class flag (work/jbp_changes/read/in3, out3, img3), read as in round 1 by Claude Sonnet
    (READ_PROMPT_JBP_1631.md), crops of the place in 1646, 1631 and 1632; five batches."""
    V, V2 = latin_vocabulary()
    C = json.load(open(os.path.join(W, 'collation.json'), encoding='utf-8'))['places']
    F = [n for n, pl in enumerate(C) if decide(pl, V2)[0] == 'flag']
    Ws = all_witnesses(V)
    for d in ('in3', 'out3', 'img3'): os.makedirs(os.path.join(RD, d), exist_ok=True)
    items = []; miss = collections.Counter()
    for i, n in enumerate(F):
        pl = C[n]; key = 'f%04d' % (i + 1); fn = os.path.join(RD, 'img3', key + '.jpg')
        parts, missing = crop_parts(pl, Ws)
        for p in missing: miss[p] += 1
        if parts: mc.stack(parts, fn, width=1100)
        items.append({'key': key, 'n': n, 'class': 'flag', 'unit': pl['unit'], 'at': pl['at'], 'image': fn if parts else '', 'missing': missing,
                      'before': trim(pl['before'], -1), 'words': pl['text'], 'after': trim(pl['after'], 1)})
    json.dump({'items': items}, open(os.path.join(RD, 'items3.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    its = [it for it in items if it['image']]
    nb = 5; per = -(-len(its) // nb); jobs = []
    for k in range(nb):
        part = its[k * per:(k + 1) * per]
        if not part: continue
        name = 'f%02d' % (k + 1)
        fin = os.path.join(RD, 'in3', name + '.json'); fout = os.path.join(RD, 'out3', name + '.json')
        json.dump({'items': [{x: it[x] for x in ('key', 'unit', 'image', 'before', 'words', 'after')} for it in part]},
                  open(fin, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'JBP46 changes %s: De iure belli ac pacis, 1631 and 1632 against 1646 on the page, places two OCRs read alike or both lose, %d places' % (name, len(part)),
                     'model': 'Claude Sonnet', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (PROMPT, fin, fout)})
    out = os.path.join(WORK, 'open_problems', 'readers', 'grotius_1646_flag.json')
    json.dump(jobs, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('flag places', len(F), 'with image', len(its), 'missing crops', dict(miss), 'jobs', len(jobs), out)


# ---------- the layer ----------
LINK = 'https://archive.org/details/{item}/page/n{leaf}/mode/1up'
OLD_TITLE = 'reading of 1631 or 1632 (the card names the print)'   # the otherTitle of the layer (tools/convert_grotius_de_jure_belli_1646.py)
LAYER = os.path.join(EDD, 'layers', 'changes-1631-1632.json')
DATA = os.path.join(WORK, 'jbp46_data.json')
BASE = os.path.join(W, 'base')   # the text of version 1.4 (text_1.4.json), on which the places were found
# the two checks of round 2 that found a print without the words (verdict "absent"): what the print has there, from the check's note
ABSENT = {('r0584', '1631'): 'quod | alibi explicatur intra præsidia. Cui consequens esse videtur',
          ('r0613', '1631'): 'non fiunt: id enim nec naturali juri congruit'}
NAMES = {'1631': 'Claude Sonnet', '1632': 'Claude Sonnet'}


def mover(O, N):
    """f(unit, x, end): an offset of the 1.4 text of a unit in the text as it is now (a character diff, as remap_text.py)."""
    maps = {}
    def f(u, x, end=False):
        if u not in maps:
            a, b = O[u]['text'], N[u]['text']
            maps[u] = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if a != b else [('equal', 0, len(a), 0, len(a))]
        for tag, i1, i2, j1, j2 in maps[u]:
            if tag == 'equal' and ((i1 < x <= i2) if end else (i1 <= x < i2)): return j1 + x - i1
        for tag, i1, i2, j1, j2 in maps[u]:
            if tag == 'equal' and i1 <= x <= i2: return j1 + x - i1
            if i1 <= x <= i2 and tag != 'equal': return j2 if end else j1
        raise ValueError((u, x))
    return f


def copy_tokens(t):
    """A reader's copy: (the copy with the line ends joined, its words [(folded, start, end)]), as rtokens() reads it."""
    t = re.sub(r'-\s*\|\s*', '', t or ''); t = re.sub(r'\s*\|\s*(?=\w)', lambda m: ' ' if m.group(0).strip() == '|' and ' ' in m.group(0) else '', t)
    t = t.replace('|', ' ')
    t = unicodedata.normalize('NFD', t).replace('\u0303', '\u0167').replace('[?]', '\u01c2')
    return t, [(fold(m.group()).replace('\u0167', '~'), m.start(), m.end()) for m in mc.WORDRE.finditer(t) if not GREEK.search(m.group())]


def shown(t):
    """A stretch of a copy as the card shows it."""
    return unicodedata.normalize('NFC', t.replace('\u0167', '\u0303').replace('\u01c2', '[?]')).strip(' ,.;:')


def turned(Bw, Rw):
    """1646 has a turned letter (n for u, u for n: "qnisque", "cœperuut"), which the text keeps: the same word."""
    return len(Bw) == len(Rw) == 1 and len(Bw[0]) == len(Rw[0]) and \
        sum(a != b for a, b in zip(Bw[0], Rw[0])) == 1 and all({a, b} == {'u', 'n'} for a, b in zip(Bw[0], Rw[0]) if a != b)


def spelled_more(B, R):
    """Spellings the prints vary in, beyond skel(), set aside in the layer: m and n before t, c or n ("dumtaxat", "veruntamen",
    "quicunque"), th and t ("Sabbathi", "Othonem"), -iens- and -ens- in Carthaginiensis, haud and haut; an abbreviation of liber
    ("lib.", "libr.")."""
    def k(w):
        w = skel(w); w = re.sub(r'm(?=[tcn])', 'n', w).replace('th', 't').replace('ginien', 'ginen')
        w = re.sub(r'^haut$', 'haud', w)
        return 'lib' if re.fullmatch(r'libr?o?', w) else w
    return [k(w) for w in B] == [k(w) for w in R] or ''.join(k(w) for w in B) == ''.join(k(w) for w in R)


def diffs_at(text, a, b, it, copy):
    """The differences of a copy from the text as it is now, at the place [a, b) (words of 1646 that a reader saw beside the place:
    as many as the item showed, before and after, and further where the copy's first or last three words stand further off: a
    print that lacks a long passage): [(start, end, the print's words, 1646's folded words, the print's)]. start == end: the print
    has words more there. Words are aligned by their spelling made one (skel(); the stroke for m or n and "q;" written out), then
    spelling, word division, marks of abbreviation, a turned letter of 1646 and words of one letter (the marks of the notes) set
    aside; words more or fewer beyond the copy's ends are where the copy stops, not differences."""
    BT = [x for x in tokens(text) if not x[3]]
    i0 = next((k for k, x in enumerate(BT) if x[1] >= a), len(BT)); i1 = i0
    while i1 < len(BT) and BT[i1][2] <= b: i1 += 1
    if a == b: i1 = i0
    t2, RT = copy_tokens(copy); R = [x[0] for x in RT]
    kb = [skel(x[0]) for x in BT]; kset = set(kb)
    def rkey(w):
        if '~' in w:
            for c in ('', 'n', 'm'):   # the stroke as the text has it (the transcription keeps "Põpejo", "habẽt"), or written out
                if skel(w.replace('~', c)) in kset: return skel(w.replace('~', c))
            w = w.replace('~', 'n')
        return skel(untilde([w])[0])
    kr = [rkey(w) for w in R]
    nb, na = len(rtokens(it['before'])), len(rtokens(it['after']))
    s0, s1 = max(0, i0 - nb), min(len(BT), i1 + na)
    def find(seq, lo, hi, last):
        hits = [q for q in range(max(0, lo), min(len(kb), hi) - len(seq) + 1) if kb[q:q + len(seq)] == seq]
        return (hits[-1] if last else hits[0]) if hits else None
    if len(kr) >= 3 and kb[s1 - 3:s1] != kr[-3:]:
        q = find(kr[-3:], s1, s1 + 150, False)
        if q is not None: s1 = q + 3
    if len(kr) >= 3 and kb[s0:s0 + 3] != kr[:3]:
        q = find(kr[:3], s0 - 150, s0, True)
        if q is not None: s0 = q
    S = BT[s0:s1]; T = [x[0] for x in S]; KT = kb[s0:s1]; w0, w1 = i0 - s0, i1 - s0
    def tform(x):   # a word of 1646 with the stroke over a vowel for m or n (the text keeps it: "habẽt") as ~
        return fold(unicodedata.normalize('NFD', text[x[1]:x[2]]).replace('\u0303', '\u0167')).replace('\u0167', '~')
    keep = []
    for tag, k1, k2, j1, j2 in difflib.SequenceMatcher(None, KT, kr, autojunk=False).get_opcodes():
        if tag == 'equal': continue
        Bw, Rw = T[k1:k2], R[j1:j2]
        if spelled(Bw, Rw) or tilde_eq(Bw, Rw) or spelled(Bw, [r.replace('~', 'n') for r in Rw]) or spelled(Bw, [r.replace('~', 'm') for r in Rw]): continue
        if tilde_eq(Rw, [tform(x) for x in S[k1:k2]]): continue
        if turned(Bw, Rw) or all(len(w) == 1 for w in Bw + Rw) or spelled_more(Bw, Rw): continue
        if any('\u01c2' in w for w in Rw): continue   # a letter the reader could not read: not a difference
        if (k1 == 0 or k2 == len(T)) and not Bw: continue   # words more beyond the stretch
        if (j1 == 0 or j1 == len(R)) and not Rw: continue   # the copy stops short
        if not (k1 < w1 and k2 > w0) and not (k1 == k2 and w0 <= k1 <= w1) and not (w0 == w1 and k1 <= w0 <= k2): continue   # elsewhere
        if keep and k1 - keep[-1][1] <= 3 and j1 - keep[-1][3] <= 3:   # differences three words apart or less: one passage worded otherwise
            keep[-1] = (keep[-1][0], k2, keep[-1][2], j2)
        else: keep.append((k1, k2, j1, j2))
    out = []
    for k1, k2, j1, j2 in keep:
        if k1 < k2: x0, x1 = S[k1][1], S[k2 - 1][2]
        else: x0 = x1 = S[k1 - 1][2]
        out.append((x0, x1, shown(t2[RT[j1][1]:RT[j2 - 1][2]]) if j1 < j2 else '', tuple(T[k1:k2]), tuple(R[j1:j2])))
    return out


def final_readings():
    """Per place read: {key: {'item', 'place', 'prints': {year: (copy or None, reader)}}}; None: the print not read there. Round 1
    (Claude Sonnet; the k places Claude Opus), the flag places (Claude Sonnet), as round 2 checked them (Claude Opus): right, the
    first copy; corrected, Claude Opus's copy; absent, what the note says the print has (ABSENT); unsure or none, not read. A copy
    round 2 did not check is used where the first reader was sure of it and the crop showed the place."""
    I = {it['key']: it for f in ('items.json', 'items3.json') for it in json.load(open(os.path.join(RD, f), encoding='utf-8'))['items']}
    r1 = {}
    for d in ('out', 'out3'):
        for f in sorted(glob.glob(os.path.join(RD, d, '*.json'))):
            for r in json.load(open(f, encoding='utf-8'))['readings']: r1[r['key']] = r
    ck = {}
    for f in sorted(glob.glob(os.path.join(RD, 'out2', '*.json'))):
        for r in json.load(open(f, encoding='utf-8'))['checks']: ck[r['key']] = (os.path.basename(f)[:-5], r)
    out = {}; st = collections.Counter()
    for k, it in I.items():
        r = r1.get(k)
        if r is None: st['not read: ' + it['class']] += 1; continue
        first = 'Claude Opus' if k.startswith('k') else 'Claude Sonnet'
        s1 = status(it, r); c = ck.get(k); pr = {}
        for y in YEARS:
            copy = r.get('reads' + y) or ''
            if c:
                vd = c[1].get('verdict' + y)
                if vd == 'right' and copy.strip(): pr[y] = (copy, first + ', checked by Claude Opus')
                elif vd == 'corrected' and (c[1].get('reads' + y) or '').strip(): pr[y] = (c[1]['reads' + y], 'Claude Opus')
                elif vd == 'absent' and (k, y) in ABSENT: pr[y] = (ABSENT[(k, y)], 'Claude Opus')
                else: pr[y] = (None, '')
            else:
                pr[y] = (copy, first) if s1[y][0] in ('same', 'differ') else (None, '')
            st[(y, 'read' if pr[y][0] is not None else 'not read')] += 1
        out[k] = {'item': it, 'prints': pr, 'check': c[0] if c else '', 'first': {y: (r.get('reads' + y) or '') if s1[y][0] in ('same', 'differ') else None for y in YEARS}}
    return out, st


def page_map(Wt):
    """leaf -> printed page: the offset leaf - page that two running heads or more within three leaves give, and none other."""
    got = {}
    for lf, t in Wt.head.items():
        ns = [int(n) for n in re.findall(r'\b(\d{1,3})\b', t)]
        if len(ns) == 1: got[lf] = ns[0]
    out = {}
    for lf in range(len(Wt.leaves)):
        offs = collections.Counter(k - got[k] for k in got if abs(k - lf) <= 3)
        if not offs: continue
        o, c = offs.most_common(1)[0]
        if c >= 2 and all(v < 2 for oo, v in offs.items() if oo != o) and lf - o > 0: out[lf] = lf - o
    return out


def lev1(a, b):
    """a and b are one letter apart (one put for another, one more or fewer)."""
    if a == b: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    if abs(len(a) - len(b)) != 1: return False
    s_, l_ = (a, b) if len(a) < len(b) else (b, a)
    return any(l_[:k] + l_[k + 1:] == s_ for k in range(len(l_)))


def cmd_write():
    """The layer layers/changes-1631-1632.json and its marks in work/jbp46_data.json (run after jbp46_data.py, before the converter).
    One item per difference the readers saw between the words of 1646 and those of 1631 or 1632 at a place they read (the place in
    the text of 1.4 moved to the text as it is now); the prints that read alike make one item. Then one item per annotation (the notes
    "*"), which Grotius added in 1642: 1631 and 1632 have none of them."""
    O = {u['id']: u for u in json.load(open(os.path.join(BASE, 'text_1.4.json'), encoding='utf-8'))['units']}
    TX = json.load(open(os.path.join(EDD, 'text.json'), encoding='utf-8')); N = {u['id']: u for u in TX['units']}
    mv = mover(O, N)
    FR, st = final_readings()
    V, V2 = latin_vocabulary()
    # the words of the other Latin editions (for the misprints of 1646)
    la = [os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(ROOT, 'editions', '*', 'edition.json'))
          if json.load(open(f, encoding='utf-8')).get('lang') != 'la' or os.path.basename(os.path.dirname(f)) == ED]
    V3 = collections.Counter()
    for w_, c_ in mc.vocabulary(skip=la).items(): V3[f2(w_)] += c_
    C = json.load(open(os.path.join(W, 'collation.json'), encoding='utf-8'))['places']
    Ws = all_witnesses(V)
    pn = {}
    for p in PRINTS:
        Wh = mc.Witness(ia_xml(p), PRINTS[p], os.path.join(W, 'img', p), 'x', head=True); pn[p] = page_map(Wh)
    def where(p, lf):
        if lf is None: return p
        n = pn[p].get(lf)
        return '%s, p. %d' % (p, n) if n else '%s, leaf %d of the scan' % (p, lf)
    raw = []; base_left = []; sample = collections.Counter()
    # per unit and print, the differences of all the places read, with the leaf of the place
    per = collections.defaultdict(list); readat = collections.defaultdict(list)
    for k, x in sorted(FR.items(), key=lambda kv: kv[1]['item']['n']):
        it = x['item']; u = it['unit']; text = N[u]['text']
        a, b = mv(u, it['at'][0]), mv(u, it['at'][1], True)
        if a > b: b = a
        got = {}
        for y in YEARS:
            copy, who = x['prints'][y]
            got[y] = None if copy is None else diffs_at(text, a, b, it, copy)
        if got['1646']: base_left.append((k, u, got['1646']))
        if it['class'] in ('ocr, sample', 'confirmed, check'):   # the controls of round 1: what the script let pass, and its error
            for y in PRINTS: sample[(it['class'], y, 'not read' if got[y] is None else 'differs' if got[y] else 'reads as 1646')] += 1
        if x['check'] in ('s14', 's17'):   # the error of the copies round 2 did not check: the sample's first copies against the final
            for y in PRINTS:
                f0 = x['first'][y]
                if f0 is None or got[y] is None: sample[(x['check'], y, 'not compared')] += 1; continue
                d0 = diffs_at(text, a, b, it, f0)
                sample[(x['check'], y, 'same verdict' if bool(d0) == bool(got[y]) else 'verdict changed')] += 1
                if [d[2:] for d in d0] != [d[2:] for d in got[y]]: sample[(x['check'], y, 'differences changed')] += 1
        pl = C[it['n']]
        for y in PRINTS:
            if got[y] is None: continue
            readat[(u, y)].append((a, b))
            if got[y]:
                lf = leaf_of(pl, y, Ws, C)
                for d in got[y]: per[(u, y)].append(dict(x0=d[0], x1=d[1], other=d[2], B=d[3], R=d[4], leaf=lf, who=x['prints'][y][1], key=k,
                                                         parts=[(d[0], d[1], d[2], d[4])]))
    # one print: differences that overlap (two places on one passage) made one; an addition in both spans their union
    merged = 0
    for key_, ds in per.items():
        ds.sort(key=lambda d: (d['x0'], d['x1'])); out = []
        for d in ds:
            m = out[-1] if out else None
            if m and (d['x0'] < m['x1'] or (d['x0'] == d['x1'] == m['x1'] and d['R'] == m['R'])):
                if not m['R'] and not d['R']:
                    m['x1'] = max(m['x1'], d['x1']); m['B'] = m['B'] + d['B']; m['parts'] = [(m['x0'], m['x1'], '', ())]
                elif (d['x1'] - d['x0']) > (m['x1'] - m['x0']): out[-1] = d
                merged += 1; continue
            if m and d['key'] != m['key'] and d['x0'] >= m['x1'] and len(tokens(N[key_[0]]['text'][m['x1']:d['x0']])) <= 2 and (m['R'] or d['R']):
                # two places on one passage worded otherwise
                m['x1'] = d['x1']; m['B'] = m['B'] + d['B']; m['R'] = m['R'] + d['R']; m['parts'] = m['parts'] + d['parts']
                m['other'] = ' … '.join(x for x in (m['other'], d['other']) if x); merged += 1; continue
            out.append(d)
        per[key_] = out
    def was_read(u, y, x0, x1):
        return any(a <= x1 and x0 <= b for a, b in readat[(u, y)])
    items = []; types = collections.Counter()
    for u in sorted({k_[0] for k_ in per}, key=lambda v: list(N).index(v)):
        text = N[u]['text']
        ds = sorted([dict(d, y=y) for y in PRINTS for d in per.get((u, y), [])], key=lambda d: (d['x0'], d['x1'], d['y']))
        groups = []
        for d in ds:
            g = groups[-1] if groups else None
            if g and (d['x0'] < g['x1'] or (d['x0'] == g['x0'] and d['x1'] == g['x1']) or (d['x0'] == d['x1'] and g['x0'] < d['x0'] < g['x1'])):
                g['x1'] = max(g['x1'], d['x1']); g['ds'].append(d)
            else: groups.append({'x0': d['x0'], 'x1': d['x1'], 'ds': [d]})
        for g in groups:
            x0, x1 = g['x0'], g['x1']; by = collections.defaultdict(list)
            for d in g['ds']: by[d['y']].append(d)
            ps = sorted(by)
            read = {y: y in by or was_read(u, y, x0, x1) for y in PRINTS}
            spans_ = {(d['x0'], d['x1']) for d in g['ds']}
            one = len(spans_) == 1
            alike = one and len(ps) == 2 and [q[3] for d in by['1631'] for q in d['parts']] == [q[3] for d in by['1632'] for q in d['parts']]
            dropped = one and x0 == x1
            added = one and not dropped and all(not q[3] for d in g['ds'] for q in d['parts'])
            # perhaps a misprint of 1646: its word is in no other Latin text of the collection, and the earlier prints have a word of it
            # one letter apart, or the word of 1646 has a space or a mark inside it
            misprint = False
            if one and not dropped and not added:
                inner = re.search(r'\w[^\w]+\w', text[x0:x1].strip(' ,.;:')) is not None
                misprint = all(V3[''.join(d['B'])] == 0 and len(d['R']) == 1 and V3[d['R'][0]] > 0 and (len(d['B']) == 1 or inner)
                               and lev1(''.join(d['B']), d['R'][0]) for d in g['ds'])
            if len(ps) == 2: when = 'after 1632'
            elif ps == ['1631']: when = 'in 1632' if read['1632'] else 'after 1631'
            else: when = '1632' if read['1631'] else 'after 1632'
            if when == '1632': typ = 'only in 1632' if dropped else 'not in 1632' if added else '1632 reads otherwise'
            else: typ = ('dropped ' if dropped else 'added ' if added else 'changed ') + when
            lf = {y: by[y][0]['leaf'] for y in ps}
            pages = '; '.join(where(y, lf[y]) for y in ps)
            tail = ''
            others = [y for y in PRINTS if y not in by and read[y]]
            if others: tail += ' %s reads as 1646.' % ' and '.join(others)
            nor = [y for y in PRINTS if not read[y]]
            if nor: tail += ' %s not read here.' % ' and '.join(nor)
            def say(y):
                return ' … '.join(q[2] if q[3] else 'without "%s"' % text[q[0]:q[1]].strip(' ,.;:') for d in by[y] for q in d['parts'])
            other = ' … '.join(q[2] for d in by[ps[0]] for q in d['parts'] if q[2])
            if len(ps) == 2 and not alike:
                content = '%s (%s).%s' % ('; '.join('%s: %s' % (y, say(y)) for y in ps), pages, tail)
                other = ' / '.join('%s: %s' % (y, say(y)) for y in ps)
            elif dropped: content = '%s %s these words here: %s (%s).%s' % (' and '.join(ps), 'have' if len(ps) == 2 else 'has', other, pages, tail)
            elif added: content = 'Not in %s (%s).%s' % (' and '.join(ps), pages, tail)
            else: content = '%s: %s (%s).%s' % (' and '.join(ps), say(ps[0]), pages, tail)
            if misprint: content += ' Perhaps a misprint of 1646 (its word is in no other Latin text of the collection), which the text keeps.'
            content += ' Read by %s.' % ' and '.join(sorted({d['who'] for d in g['ds']}))
            itm = {'id': '', 'unit': u, 'type': typ, 'content': content, 'placed': True}
            if not dropped:   # the passage from its first letter to its last
                while x0 < x1 and not text[x0].isalnum(): x0 += 1
                while x1 > x0 and not text[x1 - 1].isalnum(): x1 -= 1
            if dropped: itm.update({'otherPassage': other, 'otherReadings': [['t', x0, ' ' + other]]})
            else:
                itm.update({'passage': text[x0:x1], 'at': [['t', x0, x1]]})
                if other and not added: itm['otherPassage'] = other
            itm['otherPages'] = pages
            if lf[ps[0]] is not None: itm['otherLink'] = LINK.format(item=PRINTS[ps[0]], leaf=lf[ps[0]])
            itm['_o'] = (u, 't', x0); items.append(itm); types[typ] += 1
    print('differences of one print merged across places', merged)
    # the annotations of 1642
    ann = 0
    for un in TX['units']:
        for n, nt in enumerate(un.get('notes', [])):
            if nt['mark'] != '*': continue
            items.append({'id': '', 'unit': un['id'], 'type': 'added in 1642', 'placed': True,
                          'content': 'Not in 1631 or 1632: one of the annotations Grotius added in the edition of 1642.',
                          'passage': nt['text'], 'at': [['n%d' % n, 0, len(nt['text'])]], 'wholeNotes': [n], '_o': (un['id'], 'n%d' % n, 0)})
            ann += 1
    order = {un['id']: i for i, un in enumerate(TX['units'])}
    items.sort(key=lambda i: (order[i['_o'][0]], i['_o'][1] != 't', int(i['_o'][1][1:]) if i['_o'][1] != 't' else 0, i['_o'][2]))
    sp = collections.defaultdict(list)
    for i in items:
        for p_, a_, b_ in i.get('at', []): sp[(i['unit'], p_)].append((a_, b_))
    overlap = [(k_, x_, y_) for k_, v in sp.items() for x_, y_ in zip(sorted(v), sorted(v)[1:]) if y_[0] < x_[1]]
    assert not overlap, overlap[:5]
    for n, i in enumerate(items, 1): i['id'] = 'c31.%04d' % n; i.pop('_o')
    print('places read', len(FR), dict(st))
    print('items', len(items), 'changes', len(items) - ann, dict(types), 'annotations', ann)
    print('samples (round 1: the classes ocr, sample and confirmed, check; round 2: s14, places that differ, s17, places alike)', dict(sorted(sample.items())))
    print('places where the copy of 1646 still differs from the text', len(base_left))
    for b_ in base_left: print('  ', b_)
    return items, ann, types


DESCRIPTION = (
    "The readings of the editions of 1631 and 1632 (Amsterdam: Blaeu) where their words differ from this text, Amsterdam: Blaeu 1646, in "
    "the main text; and the annotations (the notes \"*\"), which Grotius added in the edition of 1642 (Amsterdam: Blaeu) and which 1631 "
    "and 1632 do not have. Found by a collation of two OCRs of each print (archive.org's and Tesseract's) with this text, unit by unit: "
    "8,074 places where an OCR reads otherwise. Only places a reader read are items. The places the script could not settle, and 80 of those it set aside as misreadings "
    "(drawn at random), were read on crops of the three prints by Claude Sonnet; Claude Opus read 50 of the places the script confirmed "
    "and checked the copies that were unsure or cut short by the crop, every place where the copy of 1646 differed from this text (150 words of the "
    "text were corrected: CHANGELOG 1.5), and 25 places where a print differs and 25 where all three agree, drawn at random (it changed "
    "no print's verdict there). Each item names the prints that differ, their pages (or the leaf of the scan where the page number is "
    "not certain) and the readers. Types: changed, added (1646 has words the earlier print lacks), dropped (the earlier print has words "
    "1646 lacks); after 1632 (1631 and 1632 differ alike: the change came in 1642 or in 1646), in 1632 (1631 differs, 1632 reads as "
    "1646), after 1631 (1631 differs, 1632 was not read there); 1632 reads otherwise, not in 1632, only in 1632 (1632 alone differs). "
    "Many items are misprints of 1646, which the text keeps as printed; an item says \"perhaps a misprint of 1646\" where the word of "
    "1646 is in no other Latin text of the collection and one letter from the earlier word. Not compared: the marginal citations, the "
    "chapter summaries, punctuation, capitals, accents, word division, spelling (ae and e, y and i, m and n before a consonant, double "
    "letters and the like), Roman figures, the marks of the notes; Greek and Hebrew and the 683 places next to them; 182 places at the "
    "edge of a unit and 63 at a mark of doubt; 63 words of one letter and 12 letters. Not read: 170 places where only one OCR of a print "
    "reads otherwise; 5,025 places where the script took the OCRs' words for misreadings of 1646's (in the sample of 80 read, 6 "
    "places differ, 1631 at 4 and 1632 at 4, which puts some 380 places that differ, roughly 140 to 780, among those not read); 50 "
    "places the script confirmed that no reader read (at the 50 read, 58 of 100 prints differ); 36 places where the crop cut a print short and the whole page was not read. "
    "tools/transcription/jbp_1631.py write.")


def cmd_write_layer():
    items, ann, types = cmd_write()
    if '--write' not in sys.argv: return
    L = {'format': 'nle-layer/1', 'edition': ED, 'layer': 'changes-1631-1632', 'kind': 'variants',
         'base': 'Amsterdam: Blaeu 1646, the Naples copy (archive.org bub_gb_9GTcjhD3wRgC)',
         'other': 'Amsterdam 1631 (Blaeu; archive.org %s, the copy of the National Central Library of Rome) and Amsterdam 1632 (Blaeu; '
                  'archive.org %s, the Robbins Collection copy)' % (PRINTS['1631'], PRINTS['1632']),
         'date': '2026-12-30', 'description': DESCRIPTION, 'items': items}
    with open(LAYER, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')
    PBT = json.load(open(os.path.join(EDD, 'edition.json'), encoding='utf-8'))['viewer']['pageBreak']
    D = mc.mark_data(DATA, items, OLD_TITLE, PBT)
    # an annotation is flagged "added" in data.json (nle.Split reads the flag into wholeNotes; the viewer shows it so), as dlc_1775.py
    whole = {(i['unit'], n) for i in items for n in i.get('wholeNotes', [])}
    for sec in D['sections']:
        for n, nt in enumerate(sec['notes']):
            if (sec['id'], n) in whole: nt['added'] = True
    with open(DATA, 'w', encoding='utf-8') as f: json.dump(D, f, ensure_ascii=False, indent=1)
    print('written', LAYER, 'marks in', DATA, 'whole notes', len(whole))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'tess': cmd_tess()
    elif mode == 'streams': cmd_streams()
    elif mode == 'collate': cmd_collate()
    elif mode == 'sort': cmd_sort()
    elif mode == 'batches': cmd_batches()
    elif mode == 'stats': cmd_stats()
    elif mode == 'check': cmd_check()
    elif mode == 'flag': cmd_flag()
    elif mode == 'write': cmd_write_layer()
    else: sys.exit('usage: jbp_1631.py tess|streams|collate|batches')
