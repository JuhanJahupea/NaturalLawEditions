# mkw_1846.py: the Miscellaneous Works of Sir James Mackintosh, ed. Robert James Mackintosh (London 1846), against two editions
# of this collection: the layer "1846 edition" (edition-1846) of
#   ds  mackintosh-discourse-1799        the Discourse (Works, vol. I, pp. 341-387; archive.org miscellaneouswor01mackuoft)
#   sf  mackintosh-state-of-france-1815  On the State of France in 1815 (Works, vol. III, pp. 185-202; miscellaneouswor03mackuoft)
# Liberty Fund (Winch, 2006) prints the text of 1846, which the son revised. Winch's keyed text of it (the OLL XML, title 1665,
# work/mackintosh/oll/Mackintosh_1301.xml) is collated with each edition's text by script, unit by unit; the OCR of the 1846 scan
# gives the page of each item and tells where a difference is Winch's keying and not the print of 1846.
# Usage: python3 -I tools/transcription/mkw_1846.py collate <key>   the collation: work/mackintosh/w1846/<key>_places.json
#        python3 -I tools/transcription/mkw_1846.py sample           the check of a sample by Claude Opus on the 1846 page images
#        python3 -I tools/transcription/mkw_1846.py write <key>      the layer editions/<ed>/layers/edition-1846.json, its marks
#                                                                    in work/mackintosh/<key>/data.json, the version in edition.json;
#                                                                    for ds also the corrections of FIX in data.json and the 1800
#                                                                    items as the converter takes them (work/mackintosh/w1846/
#                                                                    ds_changes1800.json). It reads the check (check/out_*.json) and
#                                                                    stops while a place is not read on the page images.
# Build order. ds: mvg_data.py ds work/mackintosh/ds; mvg_1800.py make; mvg_data.py ds work/mackintosh/ds; mvg_qc.py ds;
#   mvg_edition.py ds work/mackintosh/ds/data.json; mkw_1846.py write ds; (in tools/) convert_mackintosh.py ds
#   ../work/mackintosh/ds/data.json ../work/mackintosh/w1846/ds_changes1800.json; mvg_reuse.py ds --write; the converter again;
#   mvg_gloss_check.py ds. mvg_1800.py make reads the text of data.json as mvg_data.py writes it, before this script corrects it.
# sf: mvg_data.py sf work/mackintosh/sf; mvg_qc.py sf; mvg_edition.py sf work/mackintosh/sf/data.json; mkw_1846.py write sf;
#   (in tools/) convert_mackintosh.py sf ../work/mackintosh/sf/data.json.
# Method.
# - Winch's text: the stretch of the XML (div 043 for the Discourse, div 045 for the State of France; div 046, Winch's appendix,
#   is the Review's end of the article, which 1846 leaves out), less Winch's notes (arabic numbers), his additions in square
#   brackets and the headings; Mackintosh's notes (*, †, ‡) apart, each with the place of its call; Winch's page breaks
#   (<pb ed="1838ed">) are the pages of 1846.
# - Words: letters and digits (kames_collate.WORD, norm); capitals, accents, long s, punctuation, italics and paragraphs set
#   aside. A difference of spelling or word division only (kames_collate.spell) is counted, not listed.
# - The text of each division, run on, is aligned with Winch's (difflib); each note of the edition with the note of Winch's that
#   shares most of its words. Differences two equal words apart or less make one place (kames_collate.groups).
# - The 1846 OCR (mil_collate.Witness, notes read): each part is found in it and aligned; at each place the OCR reads Winch's
#   words (confirmed), the edition's words (Winch's keying: not an item of 1846), or neither (read on the page image).
import collections, difflib, html, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mil_collate as mc
import kames_collate as kc
from paths import ROOT, WORK

W = os.path.join(WORK, 'mackintosh'); R = os.path.join(W, 'w1846')
XML = os.path.join(W, 'oll', 'Mackintosh_1301.xml'); PRE = 'lfGallicae'
CFG = {
    'ds': {'ed': 'mackintosh-discourse-1799', 'div': ('043', '044'), 'book': 'D', 'item': 'miscellaneouswor01mackuoft', 'vol': 'I',
           'off': 13, 'data': os.path.join(W, 'ds', 'data.json')},
    'sf': {'ed': 'mackintosh-state-of-france-1815', 'div': ('045', '046'), 'book': 'F', 'item': 'miscellaneouswor03mackuoft', 'vol': 'III',
           'off': 9, 'data': os.path.join(W, 'sf', 'data.json')},
}
LINK = 'https://archive.org/details/{item}/page/n{leaf}/mode/1up'
TAG = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)
PG = '\x01'; NT = '\x02'   # markers in Winch's text: a page break (\x01<page>\x01), a note call (\x02<k>\x02)


def edd(key): return os.path.join(ROOT, 'editions', CFG[key]['ed'])


# Corrections of the text found by this collation (unit, old, new), read on the page images of the base. They are applied to
# data.json by the write step (mvg_data.py, shared with other builders, is not changed), so that the text, its layers and
# tables agree; the old and new strings have the same length, so no span of a layer or table moves.
FIX = {'ds': [
    # both copies of 1799 (cihm_46536, adiscourseonstu01mackgoog) and 1800 print "If learning in this progress"; the keyed text of
    # 1828 has the order of the ECCO film of 1799 (bim_..._1799) and of 1846, "If this progress of learning". The 1800 layer had it
    # as a change of 1800 (D1800~089 of mvg_1800.py), which it is not.
    ('D.13', 'If this progress of learning towards', 'If learning in this progress towards')],
    'sf': []}


def fix_text(key, uid, t):
    for u, a, b in FIX[key]:
        if u == uid and a in t: assert len(a) == len(b) and t.count(a) == 1; t = t.replace(a, b)
    return t


def text_units(key):
    U = json.load(open(os.path.join(edd(key), 'text.json'), encoding='utf-8'))['units']
    for u in U: u['text'] = fix_text(key, u['id'], u['text'])
    return U


def part_text(u, p): return u['text'] if p == 't' else u['notes'][int(p[1:])]['text']


# ---------- Winch's text ----------
def winch(key):
    """{'text': str with page and note markers, 'notes': [{'mark', 'text'}]} of the stretch of the XML."""
    s = open(XML, encoding='utf-8').read()
    a, b = CFG[key]['div']
    i = s.rfind('<div', 0, s.find('id="%s_div_%s"' % (PRE, a))); j = s.rfind('<div', 0, s.find('id="%s_div_%s"' % (PRE, b)))
    toks = TAG.findall(s[i:j]); k = 0
    out = []; notes = []; head = 0

    def note_body(toks, k):
        depth = 1; body = []
        while depth:
            y = toks[k]; k += 1
            if re.match(r'<note\b', y): depth += 1
            elif y.startswith('</note'): depth -= 1
            if depth: body.append(y)
        return ''.join(body), k

    def plain(x):   # a note's text: tags dropped, Winch's page breaks dropped
        x = re.sub(r'<pb[^>]*>[^<]*</pb>|<pb[^>]*/>', '', x)
        x = re.sub(r'<label[^>]*>.*?</label>', '', x, count=1, flags=re.S)
        x = re.sub(r'<ref[^>]*>.*?</ref>', '', x, flags=re.S)
        x = re.sub(r'<note\b.*?</note>', '', x, flags=re.S)   # a note inside a note: Winch's
        return html.unescape(re.sub(r'<[^>]+>', '', x))
    while k < len(toks):
        t = toks[k]; k += 1
        if t.startswith('<!--'): continue
        if not t.startswith('<'):
            if not head: out.append(html.unescape(t))
            continue
        m = re.match(r'<(/?)([\w:-]+)([^>]*?)(/?)>', t, re.S)
        cl, tag, attrs = m.group(1), m.group(2), m.group(3)
        if tag == 'pb':
            if 'ed="1838ed"' in attrs:
                n = re.search(r'n="([^"]*)"', attrs).group(1)
                while not toks[k].startswith('</pb'): k += 1
                k += 1; out.append(PG + n + PG)
            continue
        if tag == 'head': head += -1 if cl else 1; continue
        if tag == 'ref':
            while not toks[k].startswith('</ref'): k += 1
            k += 1; continue
        if tag == 'note' and not cl:
            body, k = note_body(toks, k)
            lab = re.search(r'<label[^>]*>(.*?)</label>', body, re.S)
            lab = html.unescape(re.sub(r'<[^>]+>', '', lab.group(1))).strip().rstrip('.').strip() if lab else ''
            if re.fullmatch(r'\d+', lab): continue   # Winch's note
            notes.append({'mark': lab, 'text': plain(body)}); out.append(NT + str(len(notes) - 1) + NT)
            continue
        if tag == 'p' and not cl: out.append('\n')
    txt = ''.join(out)

    def nobr(x):   # Winch's additions in square brackets, markers inside them kept
        while True:
            y = re.sub(r'\[([^\[\]]*)\]', lambda m: ''.join(re.findall(r'\x01[^\x01]*\x01|\x02\d+\x02', m.group(1))), x)
            if y == x: return y
            x = y
    txt = nobr(txt)
    for n in notes: n['text'] = re.sub(r'\s+', ' ', nobr(n['text'])).strip()
    return {'text': txt, 'notes': notes}


def wtokens(txt):
    """[(norm, start, end, page, note calls before)] of Winch's text with markers."""
    out = []; page = None; calls = []
    for m in re.finditer(r'\x01([^\x01]*)\x01|\x02(\d+)\x02|' + kc.WORD.pattern, txt):
        if m.group(1) is not None: page = m.group(1); continue
        if m.group(2) is not None: calls.append(int(m.group(2))); continue
        out.append((kc.norm(m.group()), m.start(), m.end(), page, calls)); calls = []
    return out


def ntokens(t): return [(kc.norm(m.group()), m.start(), m.end()) for m in kc.WORD.finditer(t)]


def ptokens(u, p):   # the words of a part; in the text a line break (a para offset) divides a word, as in verse
    return kc.base_tokens(u['text'], u.get('para', [])) if p == 't' else ntokens(part_text(u, p))


# ---------- the collation ----------
# kames_collate.spell takes two words alike in their consonants as one word spelt two ways; in the Latin of the Discourse these
# are other words (the son's Lucretius, De rerum natura V.1013 and 1019): listed. All that kames_collate.spell sets aside here
# was looked at (farther/further, subtlety/subtilty, shown/shewn, p./pp., law givers/lawgivers and the like).
NOT_SPELL = {('coortam', 'creatam'), ('finitima', 'finitimi')}
# spellings that kames_collate.spell does not know: set aside like the rest
SPELL_PAIRS = {('connexion', 'connection'), ('embassadors', 'ambassadors'), ('hazard', 'hasard')}


def spelling(B, O):
    """A difference of spelling or word division only (kames_collate.spell), -ise for -ize, or a hyphen of a compound."""
    if any((x, y) in NOT_SPELL for x, y in zip(B, O)): return False
    if len(B) == len(O) and B and all(x == y or (x, y) in SPELL_PAIRS for x, y in zip(B, O)): return True
    if kc.spell(B, O): return True
    z = lambda x: re.sub(r'is(e|ed|es|ing|ation|ations)$', r'iz\1', x)
    return len(B) == len(O) and all(z(x) == z(y) for x, y in zip(B, O))


def match_notes(BN, WN):
    """Pairs (base note index, Winch note index) in order: an alignment of the two lists that maximizes the summed likeness
    of the pairs (difflib ratio of their words, 0.2 or more)."""
    sim = [[difflib.SequenceMatcher(None, b, w, autojunk=False).ratio() for w in WN] for b in BN]
    n, m = len(BN), len(WN); best = [[0.0] * (m + 1) for _ in range(n + 1)]; how = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            opts = [(best[i + 1][j], 'b'), (best[i][j + 1], 'w')]
            if sim[i][j] >= 0.2: opts.append((best[i + 1][j + 1] + sim[i][j], 'm'))
            best[i][j], how[i][j] = max(opts)
    out = []; i = j = 0
    while i < n and j < m:
        h = how[i][j]
        if h == 'm': out.append((i, j, sim[i][j])); i += 1; j += 1
        elif h == 'b': i += 1
        else: j += 1
    return out


MULTI = []
def collate(key):
    cfg = CFG[key]; U = [u for u in text_units(key) if u['div'] == cfg['book']]
    Wn = winch(key); WT = wtokens(Wn['text']); ww = [x[0] for x in WT]
    # the edition's text, run on: (norm, unit, start, end, index of the word in its unit)
    BT = [(w, u['id'], a, b, k) for u in U for k, (w, a, b) in enumerate(ptokens(u, 't'))]
    bw = [x[0] for x in BT]
    places = []; cnt = collections.Counter()

    def page_of(j1, j2):
        ps = [WT[j][3] for j in range(max(0, j1 - 1), min(len(WT), j2 + 1)) if WT[j][3]]
        return sorted(set(ps), key=int)
    # the opcodes, each cut at the boundaries of units; an op over several units gives Winch's words to the piece that shares most of them
    ops = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, bw, ww, autojunk=False).get_opcodes():
        us = [] if i1 == i2 else sorted({BT[i][1] for i in range(i1, i2)}, key=lambda x: next(i for i in range(i1, i2) if BT[i][1] == x))
        if len(us) <= 1: ops.append((tag, i1, i2, j1, j2)); continue
        if tag == 'equal':
            for x in us:
                a = min(i for i in range(i1, i2) if BT[i][1] == x); b = max(i for i in range(i1, i2) if BT[i][1] == x) + 1
                ops.append(('equal', a, b, j1 + a - i1, j1 + b - i1))
            continue
        cnt['op over several units'] += 1; MULTI.append((tag, [BT[i1][1], BT[i2 - 1][1]], ww[j1:j2][:8]))
        pieces = [(min(i for i in range(i1, i2) if BT[i][1] == x), max(i for i in range(i1, i2) if BT[i][1] == x) + 1) for x in us]
        def score(q):   # the words shared, and a match at the edge where the piece meets the text that follows or goes before
            a, b = pieces[q]; bls = [bl for bl in difflib.SequenceMatcher(None, bw[a:b], ww[j1:j2], autojunk=False).get_matching_blocks() if bl.size]
            edge = any((q == len(pieces) - 1 and bl.a == 0 and bl.b == 0) or (q == 0 and bl.a + bl.size == b - a and bl.b + bl.size == j2 - j1) for bl in bls)
            return sum(bl.size for bl in bls) + (0.5 if edge else 0)
        k = max(range(len(pieces)), key=lambda q: (score(q), -q)) if j1 < j2 else 0
        for q, (a, b) in enumerate(pieces):
            if q != k: ops.append(('delete', a, b, j1 if q < k else j2, j1 if q < k else j2)); continue
            for t2, x1, x2, y1, y2 in difflib.SequenceMatcher(None, bw[a:b], ww[j1:j2], autojunk=False).get_opcodes():
                ops.append((t2, a + x1, a + x2, j1 + y1, j1 + y2))
    ops.sort(key=lambda o: (o[1], o[3]))
    # differences two equal words apart or less, in one unit, make one place
    groups = []
    for op in ops:
        if op[0] == 'equal': continue
        u = BT[op[1]][1] if op[1] < op[2] else BT[max(0, op[1] - 1)][1]
        g = groups[-1] if groups else None
        if g and g['unit'] == u and op[1] - g['i2'] <= 2 and op[3] - g['j2'] <= 2:
            g['i2'] = max(g['i2'], op[2]); g['j2'] = max(g['j2'], op[4])
        else: groups.append({'unit': u, 'i1': op[1], 'i2': op[2], 'j1': op[3], 'j2': op[4]})
    for g in groups:
        i1, i2, j1, j2 = g['i1'], g['i2'], g['j1'], g['j2']
        bws, wws = bw[i1:i2], ww[j1:j2]
        if spelling(bws, wws): cnt['spelling or word division'] += 1; continue
        u = g['unit']
        if i1 < i2: a, b, k1, k2 = BT[i1][2], BT[i2 - 1][3], BT[i1][4], BT[i2 - 1][4] + 1
        else:
            pv = i1 - 1
            if pv >= 0 and BT[pv][1] == u: a = b = BT[pv][3]; k1 = k2 = BT[pv][4] + 1
            else: a = b = BT[i1][2]; k1 = k2 = 0
        wa = WT[j1][1] if j1 < j2 else (WT[j1 - 1][2] if j1 else 0); wb = WT[j2 - 1][2] if j1 < j2 else wa
        places.append({'unit': u, 'part': 't', 'at': [a, b], 'k': [k1, k2], 'w': 't', 'j': [j1, j2], 'base': bws, 'winch': wws,
                       'winchText': Wn['text'][wa:wb], 'wab': [wa, wb], 'pages1846': page_of(j1, j2)})
    # Winch's note calls: the word of WT before which each stands
    callat = {}
    for j, t in enumerate(WT):
        for c in t[4]: callat[c] = j
    for c in range(len(Wn['notes'])): callat.setdefault(c, len(WT))
    # the notes, matched in order
    BN = [(u['id'], ni, nt) for u in U for ni, nt in enumerate(u.get('notes', []))]
    btok = [ntokens(nt['text']) for _, _, nt in BN]; wtok = [ntokens(n['text']) for n in Wn['notes']]
    loose = lambda t: re.findall(r'[^\W_]+', t.lower())
    pairs = match_notes([loose(nt['text']) for _, _, nt in BN], [loose(n['text']) for n in Wn['notes']])
    pb = {i: (j, r) for i, j, r in pairs}; used = {j for _, j, _ in pairs}
    for i, (uid, ni, nt) in enumerate(BN):
        bt = btok[i]; b_ = [x[0] for x in bt]
        if i not in pb:
            places.append({'unit': uid, 'part': 'n%d' % ni, 'at': [0, len(nt['text'])], 'k': [0, len(bt)], 'w': None, 'j': [0, 0], 'note': 'not in Winch',
                           'base': b_, 'winch': [], 'winchText': '', 'pages1846': []}); continue
        k, r = pb[i]; wt = wtok[k]; w_ = [x[0] for x in wt]
        pg = [WT[j][3] for j in range(min(callat[k], len(WT) - 1), -1, -1) if WT[j][3]][:1]
        for i1, i2, j1, j2, gg in kc.groups(difflib.SequenceMatcher(None, b_, w_, autojunk=False).get_opcodes()):
            if spelling(b_[i1:i2], w_[j1:j2]): cnt['spelling or word division'] += 1; continue
            if i1 < i2: a, b = bt[i1][1], bt[i2 - 1][2]
            else: a = b = bt[i1 - 1][2] if i1 > 0 else 0
            wa = wt[j1][1] if j1 < j2 else (wt[j1 - 1][2] if j1 else 0); wb = wt[j2 - 1][2] if j1 < j2 else wa
            places.append({'unit': uid, 'part': 'n%d' % ni, 'at': [a, b], 'k': [i1, i2], 'w': k, 'j': [j1, j2], 'base': b_[i1:i2], 'winch': w_[j1:j2],
                           'winchText': Wn['notes'][k]['text'][wa:wb], 'wab': [wa, wb], 'pages1846': pg, 'likeness': round(r, 2)})
    # Winch's notes that no note of the edition takes: notes of 1846, at the place of their call
    imap = {}
    for tag, i1, i2, j1, j2 in ops:
        if tag == 'equal':
            for q in range(j2 - j1): imap[j1 + q] = i1 + q
    for k, n in enumerate(Wn['notes']):
        if k in used: continue
        j = callat[k]
        host = [p for p in places if p['part'] == 't' and p['j'][0] <= j <= p['j'][1] and p['unit'] == (BT[imap[j - 1]][1] if j - 1 in imap else p['unit'])]
        pg = [WT[q][3] for q in range(min(j, len(WT) - 1), -1, -1) if WT[q][3]][:1]
        if host:
            host[0].setdefault('winchNotes', []).append(k); continue
        i = imap.get(j - 1)
        if i is None: cnt['1846 note not placed'] += 1; continue
        u, b = BT[i][1], BT[i][3]
        wa = WT[j - 1][2]
        places.append({'unit': u, 'part': 't', 'at': [b, b], 'k': [BT[i][4] + 1, BT[i][4] + 1], 'w': 't', 'j': [j, j], 'base': [], 'winch': [],
                       'winchText': '', 'wab': [wa, wa], 'winchNotes': [k], 'pages1846': pg})
    for p in places:
        p['winchNoteText'] = [Wn['notes'][k]['mark'] + ' ' + Wn['notes'][k]['text'] for k in p.get('winchNotes', [])]
    order = {u['id']: i for i, u in enumerate(U)}
    places.sort(key=lambda p: (order[p['unit']], p['part'] != 't', p['part'], p['at']))
    return places, cnt, Wn


# ---------- the OCR of 1846 ----------
class ZipWitness(mc.Witness):
    """The page images of the two volumes of 1846 come from the item's JPEG zip (archive.org's page server answers 404 for
    them); leaf n is the file numbered n + 1, of the size of the OCR's coordinates."""
    def image(self, lf):
        os.makedirs(self.imgdir, exist_ok=True)
        fn = os.path.join(self.imgdir, '%s_n%d.jpg' % (self.prefix, lf))
        if not os.path.exists(fn) or os.path.getsize(fn) < 1000:
            url = 'https://archive.org/download/{0}/{0}_jpg.zip/{0}_jpg%2F{0}_{1:04d}.jpg'.format(self.item, lf + 1)
            for k in range(4):   # the zip server drops a connection now and then
                if subprocess.run(['curl', '-sfL', '--retry', '3', '--retry-all-errors', '-o', fn, url]).returncode == 0: break
            else: raise RuntimeError('download failed: ' + url)
        return fn


_V = {}
def witness(key):
    cfg = CFG[key]
    if 'V' not in _V: _V['V'] = mc.vocabulary()
    return ZipWitness(os.path.join(W, 'ia', cfg['item'] + '_djvu.xml'), cfg['item'], os.path.join(R, 'img'), cfg['item'], vocab=_V['V'])


def ocr_map(words, O, leaves):
    """{i: j}: the words of a part matched to the OCR stream O, within the given leaves (difflib blocks of two words or more)."""
    js = [j for j, t in enumerate(O.toks) if t[1] in leaves]
    if not js: return {}
    ow = [O.words[j] for j in js]
    m = {}
    for bl in difflib.SequenceMatcher(None, words, ow, autojunk=False).get_matching_blocks():
        if bl.size >= 2 or (bl.size == 1 and len(words) <= 3):
            for k in range(bl.size): m[bl.a + k] = js[bl.b + k]
    return m


def ocr_reading(m, n, j1, j2, O, span=6):
    """What the OCR reads at words j1..j2 of a part of n words (m: word -> OCR index): (OCR words, words of the part before,
    after) from the nearest matched words on either side, or None."""
    lo = next((k for k in range(j1 - 1, max(-1, j1 - 1 - span), -1) if k in m), None)
    hi = next((k for k in range(j2, min(n, j2 + span)) if k in m), None)
    if lo is None and j1 == 0: lo = -1
    if hi is None and j2 == n: hi = n
    if lo is None or hi is None: return None
    o1 = m[lo] + 1 if lo >= 0 else (m[hi] - (hi - j1) if hi in m else None)
    o2 = m[hi] if hi < n else (m[lo] + 1 + (j2 - lo - 1) if lo in m else None)
    if o1 is None or o2 is None or o2 < o1 or o2 - o1 > 3 * (hi - lo) + 8: return None
    return O.words[o1:o2], (lo + 1, j1), (j2, hi), (o1, o2)


def judge(ow, before, after, wws, bws):
    """'1846' where the OCR reads Winch's words, 'base' where it reads the edition's, else 'like 1846', 'like base' or '?' by
    the letters."""
    F = lambda xs: [mc.fold(x) for x in xs]
    ow, before, after, wws, bws = F(ow), F(before), F(after), F(wws), F(bws)
    if ow == before + wws + after: return '1846'
    if ow == before + bws + after: return 'base'
    o = ''.join(ow); a = ''.join(before + wws + after); b = ''.join(before + bws + after)
    ra = difflib.SequenceMatcher(None, o, a, autojunk=False).ratio(); rb = difflib.SequenceMatcher(None, o, b, autojunk=False).ratio()
    if ra >= 0.8 and ra - rb >= 0.08: return 'like 1846'
    if rb >= 0.8 and rb - ra >= 0.08: return 'like base'
    return '?'


def check_ocr(key, places, Wn):
    cfg = CFG[key]; O = witness(key); off = cfg['off']
    WT = wtokens(Wn['text']); ww = [mc.fold(x[0]) for x in WT]
    pages = sorted({int(t[3]) for t in WT if t[3] and t[3].isdigit()})
    leaves = set(range(pages[0] + off - 1, pages[-1] + off + 2))
    M = ocr_map(ww, O, leaves)
    NM = {}
    for k, n in enumerate(Wn['notes']):
        call = Wn['text'].find(NT + str(k) + NT); pg = [t[3] for t in WT if t[1] < call and t[3]]
        lf = int(pg[-1]) + off if pg else None
        nw = [mc.fold(x[0]) for x in ntokens(n['text'])]
        NM[k] = (nw, ocr_map(nw, O, {lf, lf + 1}) if lf else {}, lf)
    claimed = set(M.values()) | {j for _, nm, _ in NM.values() for j in nm.values()}

    def note_end(m, n, j1, nb):
        """At the end of a note Winch's words give no right edge: the OCR words after the last matched word of the note that no
        word of Winch's text or notes claims, up to the length of the edition's words and four more."""
        lo = next((k for k in range(j1 - 1, max(-1, j1 - 7), -1) if k in m), None)
        if lo is None: return None
        own = {m[k] for k in range(j1, n) if k in m}   # the place's own words of Winch, where the OCR reads them
        o1 = m[lo] + 1; o2 = o1
        while o2 < len(O.toks) and (o2 not in claimed or o2 in own) and o2 - o1 < nb + (j1 - lo - 1) + 4 and O.toks[o2][1] in (O.toks[o1 - 1][1], O.toks[o1 - 1][1] + 1): o2 += 1
        return O.words[o1:o2], (lo + 1, j1), (n, n), (o1, o2)
    for p in places:
        for k in p.get('winchNotes', []):   # a note of 1846: the share of its words the OCR of its page reads
            nw, nm, _ = NM[k]; p.setdefault('noteOcr', []).append(round(len(nm) / max(1, len(nw)), 2))
            if nm: p.setdefault('noteSpans', []).append([min(nm.values()), max(nm.values()) + 1])
        if p.get('note') == 'not in Winch': p['ocr'] = 'note not in 1846'; continue
        if p['part'] == 't': words, m = ww, M
        else:
            words, m, _ = NM[p['w']]
            if m: p['noteSpan'] = [min(m.values()), max(m.values()) + 1]
        j1, j2 = p['j']
        if p['part'] != 't' and j2 == len(words): r = note_end(m, len(words), j1, len(p['base'])); p['noteEnd'] = True
        else: r = ocr_reading(m, len(words), j1, j2, O)
        if r is None: p['ocr'] = '?'; p['ocrWords'] = None; continue
        ow, (b1, b2), (a1, a2), (o1, o2) = r
        before, after = words[b1:b2], words[a1:a2]
        p['ocr'] = judge(ow, before, after, p['winch'], p['base'])
        p['ocrWords'] = O.original(o1, o2) if o2 > o1 else ''; p['ocrSpan'] = [o1, o2]
        p['ctx'] = [' '.join(before), ' '.join(after)]
        lv = sorted({O.toks[q][1] for q in range(max(0, o1 - 1), min(len(O.toks), max(o2, o1 + 1)))})
        p['leaves'] = lv; p['pages1846'] = sorted({str(x - off) for x in lv}, key=int)
    return O


# ---------- the Discourse: the two copies of 1799 ----------
COPIES99 = ['cihm_46536', 'adiscourseonstu01mackgoog']


def check_1799(places):
    """What the OCR of each copy of 1799 reads at each place: 'base' (the edition's words), '1846' (Winch's words), '?'.
    A place where a copy reads Winch's words may be a slip of the edition's text, not a change of 1846."""
    U = {u['id']: u for u in text_units('ds')}
    for c in COPIES99:
        O = mc.Witness(os.path.join(W, 'ia', c + '_djvu.xml'), c, os.path.join(R, 'img99'), c, vocab=_V.setdefault('V', mc.vocabulary()))
        AL = {}
        for p in places:
            key = (p['unit'], p['part'])
            if key not in AL:
                toks = [mc.fold(x[0]) for x in ptokens(U[p['unit']], p['part'])]
                AL[key] = (toks, mc.align(toks, O))
            toks, al = AL[key]
            if al is None: p.setdefault('w1799', {})[c] = '?'; continue
            k1, k2 = p['k']
            r = ocr_reading(al[3], len(toks), k1, k2, O)
            if r is None: p.setdefault('w1799', {})[c] = '?'; continue
            ow, (b1, b2), (a1, a2), _ = r
            p.setdefault('w1799', {})[c] = judge(ow, toks[b1:b2], toks[a1:a2], p['winch'], p['base'])


def cmd_collate(key):
    places, cnt, Wn = collate(key)
    check_ocr(key, places, Wn)
    if key == 'ds':
        check_1799(places)
        cnt.update('1799 ' + '/'.join(sorted(set(p['w1799'].values()))) for p in places)
    cnt.update('ocr ' + p['ocr'] for p in places)
    os.makedirs(R, exist_ok=True)
    json.dump({'places': places, 'counts': cnt}, open(os.path.join(R, key + '_places.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(key, 'places', len(places), dict(cnt))
    for p in places: print(' ', p['unit'], p['part'], '|', ' '.join(p['base'])[:70], '=>', ' '.join(p['winch'])[:70], p['pages1846'], p['ocr'], '|', (p.get('ocrWords') or '')[:80])


# ---------- the items of the layer ----------
# The State of France: 1846 cuts the extracts from Birkbeck's Notes on a Journey through France and the reviewer's comment on
# them (F.3 to F.9, and "to return" of F.10), and ends the essay with F.31 (Winch prints F.32 to F.38, the rest of the article in
# the Review, as his appendix). Each paragraph is one item, dropped.
# Both ends read on the page images by Claude Opus: p. 186 (leaf 195, lines 22 to 30) reads "must be allowed to be / of high value."
# and then "But whatever may have been the benefits conferred" (check K054: its crop showed another sentence of the page, "of
# some weight in this question", and was read again on the right lines); p. 202 (leaf 211) ends with "regular / government."
# and blank paper, and the next leaf is the half-title of "On the Right of Parliamentary Suffrage" (check K055).
CUT = ['F.%d' % i for i in range(3, 10)]; END = ['F.%d' % i for i in range(32, 39)]
WHOLE = {'ds': {}, 'sf': dict([(u, 'cut') for u in CUT] + [(u, 'end') for u in END])}
# places moved by hand (unit, part, start of the passage of the collation, shift of its start, of its end, the passage then):
# the alignment gives the first word of D.40 ("The next great division") to the sentence of D.39 that 1846 leaves out.
ADJUST = {'ds': [('D.39', 't', 'whole subject of my lectures', -4, 0, 'The whole subject of my lectures'),
                 ('D.40', 't', 'V. The', 0, -4, 'V.')],
          'sf': [('F.10', 't', 'But to return', 4, 0, 'to return')]}
# misprints of 1846 that leave the wording as it was: not listed (Winch and the OCR both read them)
MISPRINT = {'ds': {}, 'sf': {('F.14', 'deposed'): 'desposed'}}
# notes of 1846 that Winch's text lacks (he sets his own in their place): (unit, part, the words the mark follows, the note, page).
# D.24: "A celebrated ancient orator†," with the note "† C. Licinius Calvus." at the foot of p. 368, read on the page image by
# Claude Opus (the reference "Frag. C. Licin. Calvi." that closes the verses of D.25 is dropped: check K013).
NOTE_EXTRA = {'ds': [('D.24', 't', 'A celebrated ancient orator', 'C. Licinius Calvus.', '368')], 'sf': []}
# answers of the check that the reader's own note corrects (place key -> verdict, the 1846 words, the notes, why)
OVERRIDE = {'ds': {
    'D.36|n2|0|31': ('other', 'Burke, Works, vol. iii. p. 134', [], 'K020: the reader chose "Burke" of the two readings and gives the '
                     'whole note: "* Burke, Works, vol. iii. p. 134."'),
    'D.37|n0|491|502': ('other', '12 Mod. Rep. 482', [], 'K021: the reader chose "(nothing)" for the span and notes that the print '
                        'has "—12 Mod. Rep. 482." after the closing quotation mark.'),
    'D.35|t|0|2': ('1846', '', [], 'K019: no "IV." printed; the reader was not sure only of the † after "axiom.”", which is the '
                   'mark of the note of D.34 (This principle is expressed ...), read on the OCR of p. 379.')}, 'sf': {}}
WHAT = {'changed in 1846': 'Other words in 1846.', 'added in 1846': '1846 adds these words.',
        'dropped in 1846': '1846 leaves these words out.', 'note added in 1846': '1846 adds a note here.',
        'moved': '1846 puts this reference in a note.'}
HOW = {'ocr': ' Winch’s keyed text of 1846 and the OCR of the 1846 scan read the same words.',
       'sample': ' Winch’s keyed text of 1846 and the OCR of the 1846 scan read the same words; checked on the page image by Claude Opus.',
       'opus': ' Read on the 1846 page image by Claude Opus.'}


def wclean(x):
    x = re.sub(r'\x01[^\x01]*\x01|\x02\d+\x02', ' ', x)
    x = re.sub(r'\s+', ' ', x).strip()
    return re.sub(r'\(\s+', '(', re.sub(r'\s+([.,;:!?)])', r'\1', x))   # the spaces Winch's tags leave before a stop


def load_places(key): return json.load(open(os.path.join(R, key + '_places.json'), encoding='utf-8'))['places']


def pkey(p): return '%s|%s|%d|%d' % (p['unit'], p['part'], p['at'][0], p['at'][1])


def page_link(key, page):
    cfg = CFG[key]; return LINK.format(item=cfg['item'], leaf=int(page) + cfg['off'])


def adjust(key, places, U):
    for uid, part, pre, da, db, want in ADJUST[key]:
        hit = [p for p in places if p['unit'] == uid and p['part'] == part and part_text(U[uid], part)[p['at'][0]:p['at'][1]].startswith(pre)]
        assert len(hit) == 1, (uid, pre, hit)
        p = hit[0]; t = part_text(U[uid], part); a, b = p['at'][0] + da, p['at'][1] + db
        assert t[a:b].startswith(want) and (db or t[a:b] == want or da), (uid, t[a:b][:60])
        p['at'] = [a, b]; p['adjusted'] = True
    return places


def items_of(key, checks=None):
    """The items of the layer from the collation, and the check of Claude Opus where there is one (checks: place key -> the 1846
    words the reader gives, as {'reads': str, 'note': str|None}, or None while unread). Returns (items, log)."""
    cfg = CFG[key]; U = {u['id']: u for u in text_units(key)}; Wn = winch(key)
    places = adjust(key, load_places(key), U); checks = checks or {}
    log = collections.Counter(); out = []
    whole = WHOLE[key]
    for p in places:
        uid, part = p['unit'], p['part']; t = part_text(U[uid], part); a, b = p['at']; passage = t[a:b]
        if uid in whole: log['in a paragraph 1846 leaves out'] += 1; continue
        if (uid, passage) in MISPRINT[key]: log['misprint of 1846'] += 1; continue
        if not p['base'] and p['winch'] in (['et'], ['and']) and '&' in t[max(0, a - 2):a + 3]: log['& for et'] += 1; continue
        k = pkey(p); ck = checks.get(k)
        if k in OVERRIDE[key]: ck = dict(ck or {}, verdict=OVERRIDE[key][k][0], words=OVERRIDE[key][k][1], notes=OVERRIDE[key][k][2])
        how = 'ocr' if p['ocr'] == '1846' else None
        wtext = wclean(p['winchText']); notes = [wclean(Wn['notes'][q]['text']) for q in p.get('winchNotes', [])]
        if ck is not None:
            if ck['verdict'] == 'base': log['the print reads the edition (Winch’s slip)'] += 1; continue
            if ck['verdict'] == 'other':   # the reader's words: the words both sides share at the ends are not part of the item
                wtext, notes = ck['words'], ck['notes']
                if not notes:
                    tr = trim(t, a, b, wtext)
                    if tr is None: log['the print reads the edition but for accents or stops (Winch’s slip)'] += 1; continue
                    a, b, wtext = tr; passage = t[a:b]
            if ck['verdict'] == '1846' and k in OVERRIDE[key]: wtext, notes = ck['words'], ck['notes']
            how = 'sample' if how == 'ocr' else 'opus'
        elif p['ocr'] == 'base': log['OCR reads the edition (Winch’s slip), not checked'] += 1; continue
        if how is None: how = 'unread'
        note_r = ''.join(' (note: %s)' % n for n in notes)
        it = {'unit': uid, 'part': part, 'key': k, 'how': how, 'pages': p.get('pages1846') or []}
        if a == b:
            pos = a
            if wtext:
                W = Wn['text'] if part == 't' else Wn['notes'][p['w']]['text']
                pre = re.sub(r'[\s\x01\x02\d]*$', '', re.sub(r'\x01[^\x01]*\x01|\x02\d+\x02', '', W[:p['wab'][0]]))
                if pre[-1:] in ',;:.!?' and t[pos:pos + 1] in ',;:.!?':
                    while pos < len(t) and t[pos] in ',;:.!?”’': pos += 1
                if pos == 0:   # at the start of a part, with the stop that follows the words in Winch's text
                    stop = re.match(r'[.,;:]*', W[p['wab'][1]:]).group(); wtext += stop
                rd = (wtext + ' ') if pos == 0 else (' ' + wtext)
                it.update({'type': 'added in 1846', 'what': 'added in 1846', 'at': [], 'otherPassage': wtext + note_r,
                           'otherReadings': [[part, pos, rd + note_r]]})
            elif notes:
                it.update({'type': 'note added in 1846', 'what': 'note added in 1846', 'at': [], 'otherPassage': ' '.join(notes),
                           'otherReadings': [[part, pos, note_r]]})
            else: log['empty'] += 1; continue
        else:
            if wtext:
                it.update({'type': 'changed in 1846', 'what': 'changed in 1846', 'at': [[part, a, b]], 'otherPassage': wtext + note_r,
                           'otherReadings': [[part, b, ' ' + wtext + note_r]]})
            elif notes:
                it.update({'type': 'changed in 1846', 'what': 'moved', 'at': [[part, a, b]], 'otherPassage': note_r.strip(),
                           'otherReadings': [[part, b, note_r]]})
            else:
                it.update({'type': 'dropped in 1846', 'what': 'dropped in 1846', 'at': [[part, a, b]]})
        out.append(it)
    for uid, part, words, note, pg in NOTE_EXTRA[key]:   # notes of 1846 Winch lacks
        t = part_text(U[uid], part); assert t.count(words) == 1, (uid, words); pos = t.index(words) + len(words)
        out.append({'unit': uid, 'part': part, 'key': '%s|%s|%d|%d' % (uid, part, pos, pos), 'how': 'opus', 'pages': [pg],
                    'type': 'note added in 1846', 'what': 'note added in 1846', 'at': [], 'otherPassage': note,
                    'otherReadings': [[part, pos, ' (note: %s)' % note]]})
    # the paragraphs 1846 leaves out
    order = [u for u in U]
    if whole:
        cutpage = next(p['pages1846'] for p in places if p['unit'] == 'F.10' and p.get('adjusted'))
        for uid in [u for u in order if u in whole]:
            u = U[uid]; ats = [['t', 0, len(u['text'])]] + [['n%d' % i, 0, len(n['text'])] for i, n in enumerate(u.get('notes', []))]
            # how: the OCR, and the page images at both ends of each cut (checks K054 and K055, read by Claude Opus)
            out.append({'unit': uid, 'part': 't', 'key': 'whole|' + uid, 'how': 'sample', 'type': 'dropped in 1846', 'what': whole[uid],
                        'at': ats, 'pages': cutpage if whole[uid] == 'cut' else ['202']})
    rank = {u: i for i, u in enumerate(order)}
    out.sort(key=lambda i: (rank[i['unit']], i['part'] != 't', i['part'], (i['at'][0][1] if i['at'] else i['otherReadings'][0][1]), bool(i['at'])))
    pre = {'ds': 'D1846~', 'sf': 'F1846~'}[key]
    for n, it in enumerate(out):
        it['id'] = pre + '%03d' % (n + 1)
        u = U[it['unit']]
        it['passage'] = ' '.join(part_text(u, q)[x:y] for q, x, y in it['at'])
        if it['what'] == 'cut':
            it['content'] = ('1846 leaves this paragraph out. The cut runs from F.3 to F.9, the extracts from Birkbeck’s Notes on a '
                             'Journey through France and the reviewer’s comment on them, and takes “to return” from F.10.') + HOW[it['how']]
        elif it['what'] == 'end':
            it['content'] = ('1846 leaves this paragraph out: the essay ends with F.31. F.32 to F.38 are the rest of the article in '
                             'the Review, which Winch prints as an appendix.') + HOW[it['how']]
        else:
            it['content'] = WHAT[it['what']] + HOW.get(it['how'], ' Not yet read.')
            if it['unit'] == 'F.10' and it['type'] == 'dropped in 1846': it['content'] += ' With the cut of F.3 to F.9.'
        pg = it['pages'][0] if it['pages'] else None
        if it['what'] == 'end':
            it['otherPages'] = '1846, vol. %s, p. 202 (the end of the essay)' % cfg['vol']
        elif pg:
            it['otherPages'] = '1846, vol. %s, %s' % (cfg['vol'], ('p. %s' % pg) if len(it['pages']) == 1 else 'pp. %s–%s' % (it['pages'][0], it['pages'][-1]))
        if pg: it['otherLink'] = page_link(key, pg)
    log.update('item ' + i['type'] for i in out); log.update('how ' + i['how'] for i in out)
    return out, log


def trim(t, a, b, words):
    """The base passage t[a:b] against the 1846 words the reader gives: (a, b, words) less the words both share at the ends
    (letters compared without accents, case or stops: kames_collate.norm), or None when they share all."""
    B = [(m.start() + a, m.end() + a, kc.norm(m.group())) for m in kc.WORD.finditer(t[a:b])]
    O = [(m.start(), m.end(), kc.norm(m.group())) for m in kc.WORD.finditer(words)]
    i = 0
    while i < min(len(B), len(O)) and B[i][2] == O[i][2]: i += 1
    j = 0
    while j < min(len(B), len(O)) - i and B[-1 - j][2] == O[-1 - j][2]: j += 1
    Bd, Od = B[i:len(B) - j], O[i:len(O) - j]
    if not Bd and not Od: return None
    if Bd: na, nb = Bd[0][0], Bd[-1][1]
    else:   # an addition: after the shared word before it and the stops that follow that word
        na = B[i - 1][1] if i else a
        while na < b and t[na] in '.,;:!?': na += 1
        nb = na
    if Od:
        oa = Od[0][0]; ob = O[len(O) - j][0] if j else len(words)
        ow = words[oa:ob].strip()
        if not Bd: ow = ow.rstrip()
    else: ow = ''
    return na, nb, ow


def layer_items(items):
    """The items as the layer gives them (the fields of the format)."""
    out = []
    for i in items:
        it = {'id': i['id'], 'unit': i['unit'], 'type': i['type'], 'content': i['content'], 'placed': True, 'passage': i['passage']}
        if i['at']: it['at'] = i['at']
        if i.get('otherPassage'): it['otherPassage'] = i['otherPassage']
        if i.get('otherReadings'): it['otherReadings'] = i['otherReadings']
        if i.get('otherPages'): it['otherPages'] = i['otherPages']
        if i.get('otherLink'): it['otherLink'] = i['otherLink']
        out.append(it)
    return out


# ---------- the check by Claude Opus on the page images ----------
# Every place the OCR does not settle (it reads neither Winch's words nor the edition's, or reads them only nearly, or reads the
# edition's: a slip of Winch's), the notes of 1846 that Winch lacks, the misprint of 1846 left out, and a sample of the confirmed
# items, read on crops of the 1846 page images; with the Discourse's D.13 on the two copies of 1799, and three places of the
# layer "1800 edition" on the film of 1800 (the punctuation of the notes at the foot of p. 37; "Shipley's Works" p. 54; the
# Greek of p. 59).
CK = os.path.join(R, 'check'); PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'CHECK_PROMPT_MKW46.md')
JOBS = os.path.join(WORK, 'open_problems', 'readers', 'mkw_1846.json')
SAMPLE = {'ds': 19, 'sf': 9}; FORCE = {'ds': ['D.13|t|1443|1468', 'D.27|t|652|658', 'D.2|n0|0|0'], 'sf': []}
IMG1800 = os.path.join(W, 'dl_ds1800')   # the pages of the 1800 film, n<leaf>.jpg, downloaded for mvg_ds1800.py
X1800 = os.path.join(W, 'ia', 'bim_eighteenth-century_a-discourse-on-the-study_mackintosh-james-sir_1800_djvu.xml')
# (1800 item, leaf, first line, last line, the question)
CHECK1800 = [('D1800~135', 40, 22, 32, 'The two notes at the foot of the page (marked * and †): their words and every stop.'),
             ('D1800~171', 57, 36, 37, 'The note that begins "I quote this passage from Bishop Shipley": the stop after "Works".'),
             ('D1800~182', 62, 21, 25, 'The first Greek passage, from "Περι" to "in fine.": every accent, breathing and stop.')]


def words_around(text, a, b, n=8):
    bw = re.findall(r'\S+', wclean(text[:a]))[-n:]; aw = re.findall(r'\S+', wclean(text[b:]))[:n]
    return ' '.join(bw), ' '.join(aw)


def find_lines(O, leaves, words, pad=2):
    """The lines of a leaf that best hold the given words (folded), with pad lines either side: [(leaf, lo, hi)]."""
    ws = set(words); best = None
    for lf in leaves:
        if lf >= len(O.leaves): continue
        for li in range(len(O.leaves[lf][2])):
            sc = len(ws & set(O.line_text(lf, li).split()))
            if best is None or sc > best[0]: best = (sc, lf, li)
    if not best or not best[0]: return None
    _, lf, li = best; n = len(O.leaves[lf][2])
    return [(lf, max(0, li - pad), min(n - 1, li + pad))]


def crop_parts(O, key, p, U):
    off = CFG[key]['off']; parts = []
    lab = lambda lf: '1846, vol. %s, leaf %d (p. %d)' % (CFG[key]['vol'], lf, lf - off)
    sp = p.get('ocrSpan')
    if sp:
        idx = list(range(max(0, sp[0] - 2), min(len(O.toks), max(sp[1], sp[0] + 1) + 2)))
        parts += [(lab(lf), im) for lf, im in O.crop(idx, pad_lines=1)]
    elif p.get('noteSpan'):   # the note of Winch's that the part is matched with
        a_, b_ = p['noteSpan']; parts += [(lab(lf), im) for lf, im in O.crop(list(range(a_, b_)), pad_lines=1)]
    else:
        t = part_text(U[p['unit']], p['part']); a, b = p['at']
        ws = [mc.fold(x) for x in re.findall(r'[^\W\d_]+', t[max(0, a - 60):b + 60])]
        lv = sorted({int(x) + off for x in p.get('pages1846') or []}) or []
        spans = None if p['part'] != 't' else find_lines(O, lv + [x + 1 for x in lv], ws)
        if spans: parts += [(lab(lf), im) for lf, im in O.crop([], spans=spans)]
        elif p['part'] != 't' and lv:   # a note the OCR does not read (Greek): the foot of its page, below the last lines of text
            from PIL import Image
            lf = lv[0]; wd, ht, ls = O.leaves[lf]; im = Image.open(O.image(lf)); f = im.width / wd
            y0 = ls[-2][0][1][1] if len(ls) > 1 else int(0.7 * ht)
            c = im.crop((0, int(y0 * f), im.width, min(im.height, int((y0 + 0.2 * ht) * f)))).convert('L')
            if c.width > 1500: c = c.resize((1500, int(c.height * 1500 / c.width)))
            parts.append((lab(lf) + ', the foot of the page', c))
    for a_, b_ in p.get('noteSpans', []):
        parts += [(lab(lf) + ', the note', im) for lf, im in O.crop(list(range(a_, b_)), pad_lines=0)]
    return parts


def cmd_sample():
    import hashlib, random
    os.makedirs(os.path.join(CK, 'crops'), exist_ok=True)
    rng = random.Random(1846); checks = []; key_of = {}
    for key in ('ds', 'sf'):
        U = {u['id']: u for u in text_units(key)}; Wn = winch(key); O = witness(key)
        places = adjust(key, load_places(key), U); P = {pkey(p): p for p in places}
        items, _ = items_of(key)
        unsettled = [i for i in items if i['how'] == 'unread']
        slips = [P[pkey(p)] for p in places if p['ocr'] == 'base']
        mis = [p for p in places if (p['unit'], part_text(U[p['unit']], p['part'])[p['at'][0]:p['at'][1]]) in MISPRINT[key]]
        conf = [i for i in items if i['how'] == 'ocr' and not i['key'].startswith('whole')]
        forced = [i for i in conf if i['key'] in FORCE[key]]
        pool = [i for i in conf if i['key'] not in FORCE[key]]
        smp = forced + rng.sample(pool, SAMPLE[key] - len(forced))
        todo = [('unsettled', P[i['key']], i) for i in unsettled] + [('slip', p, None) for p in slips] + \
               [('misprint', p, None) for p in mis] + [('sample', P[i['key']], i) for i in sorted(smp, key=lambda i: i['id'])]
        for kind, p, it in todo:
            t = part_text(U[p['unit']], p['part']); a, b = p['at']
            W_ = Wn['text'] if p['part'] == 't' else Wn['notes'][p['w']]['text']
            wa, wb = p['wab']
            before, after = words_around(W_, wa, wb)
            if kind in ('slip', 'misprint') or it is None:
                r1 = wclean(p['winchText']) or '(nothing)'
            else:
                r1 = it.get('otherPassage') or '(nothing)'
                if it['what'] == 'moved': r1 = it['otherPassage']
            r2 = t[a:b] or '(nothing)'
            cid = 'K%03d' % (len(checks) + 1)
            parts = crop_parts(O, key, p, U)
            if not parts: print('no crop', key, pkey(p)); continue
            fn = os.path.join(CK, 'crops', cid + '.jpg'); mc.stack(parts, fn)
            flip = int(hashlib.md5(pkey(p).encode()).hexdigest(), 16) % 2
            rd = {'1': r2, '2': r1} if flip else {'1': r1, '2': r2}
            checks.append({'id': cid, 'image': fn, 'task': 'between', 'before': before, 'after': after, 'readings': rd})
            key_of[cid] = {'ed': key, 'kind': kind, 'place': pkey(p), 'winch': '2' if flip else '1', 'base': '1' if flip else '2',
                           'item': it['id'] if it else None}
        if key == 'sf':   # the cut and the end of the essay
            for bef, nxt, kind in (('must be allowed to be of high value.', ('But whatever may have been the benefits conferred by the Revolution',
                                    '‘Montpellier, Aug. 18. From Dieppe to this place, we have seen'), 'cut'),
                                   ('in the ordinary course of quiet and regular government.',
                                    ('ON THE RIGHT OF PARLIAMENTARY SUFFRAGE', 'We have no time to say much at present on the remaining divisions'), 'end')):
                lf_words = re.findall(r'[^\W\d_]+', bef)
                spans = find_lines(O, range(194, 213), [mc.fold(w) for w in lf_words], pad=3)
                cid = 'K%03d' % (len(checks) + 1); fn = os.path.join(CK, 'crops', cid + '.jpg')
                mc.stack([('1846, vol. III, leaf %d (p. %d)' % (lf, lf - 9), im) for lf, im in O.crop([], spans=spans)], fn)
                checks.append({'id': cid, 'image': fn, 'task': 'next', 'before': bef, 'after': '',
                               'readings': {'1': nxt[0], '2': nxt[1]}})
                key_of[cid] = {'ed': 'sf', 'kind': kind, 'winch': '1', 'base': '2'}
    # D.13 on the two copies of 1799
    V = _V.setdefault('V', mc.vocabulary()); parts = []
    for c, lab in ((COPIES99[0], 'Queen’s copy'), (COPIES99[1], 'Michigan copy')):
        O9 = mc.Witness(os.path.join(W, 'ia', c + '_djvu.xml'), c, os.path.join(R, 'img99'), c, vocab=V)
        T = [mc.fold(x) for x in 'than in the days of our ancestors if learning in this progress towards popularity has engendered'.split()]
        r = mc.locate(T, O9)
        parts += [('1799, %s (%s), leaf %d' % (lab, c, lf), im) for lf, im in O9.crop(list(range(r[0], r[1])), pad_lines=1)]
    cid = 'K%03d' % (len(checks) + 1); fn = os.path.join(CK, 'crops', cid + '.jpg'); mc.stack(parts, fn)
    checks.append({'id': cid, 'image': fn, 'task': 'between', 'before': 'than in the days of our ancestors. If', 'after': 'towards popularity has engendered',
                   'readings': {'1': 'this progress of learning', '2': 'learning in this progress'}, 'note': 'The image shows two copies; answer for each.'})
    key_of[cid] = {'ed': 'ds', 'kind': '1799 D.13', 'winch': '1', 'base': '2'}
    # the 1800 film
    from PIL import Image
    O8 = mc.Witness(X1800, 'film', os.path.join(R, 'img1800'), 'film')
    C1800 = {it['id']: it for it in json.load(open(os.path.join(W, 'ds', 'changes1800.json'), encoding='utf-8'))['items']}
    for iid, lf, lo, hi, q in CHECK1800:
        wd, ht, lines = O8.leaves[lf]
        boxes = [bx for li in range(lo, hi + 1) for _, bx in lines[li]]
        x0 = min(bx[0] for bx in boxes); x1 = max(bx[2] for bx in boxes); y0 = min(bx[1] for bx in boxes); y1 = max(bx[3] for bx in boxes)
        im = Image.open(os.path.join(IMG1800, 'n%d.jpg' % lf)); f = im.width / wd
        c = im.crop((max(0, int((x0 - 60) * f)), max(0, int((y0 - 60) * f)), min(im.width, int((x1 + 60) * f)), min(im.height, int((y1 + 60) * f)))).convert('L')
        cid = 'K%03d' % (len(checks) + 1); fn = os.path.join(CK, 'crops', cid + '.jpg')
        mc.stack([('1800, leaf %d' % lf, c)], fn, width=2000)
        txt = C1800[iid]['otherPassage']
        if iid == 'D1800~135': txt = '* ' + ' † '.join(re.findall(r'\(note: (.*?)\)(?=[;.]|$)', txt))
        elif iid == 'D1800~171': txt = txt[:txt.index('Greater vigour')].strip()
        elif iid == 'D1800~182': txt = txt[txt.index('Περι'):txt.index('in fine.') + 8]
        checks.append({'id': cid, 'image': fn, 'task': 'transcribe', 'question': q, 'text': txt})
        key_of[cid] = {'ed': 'ds', 'kind': '1800', 'item': iid}
    # batches: three agents
    n = len(checks); k = 3; size = -(-n // k)
    jobs = []
    for b in range(k):
        part = checks[b * size:(b + 1) * size]
        if not part: continue
        bf = os.path.join(CK, 'batch_%02d.json' % (b + 1)); of = os.path.join(CK, 'out_%02d.json' % (b + 1))
        json.dump({'output': of, 'items': part}, open(bf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        jobs.append({'task': 'mkw_1846 check %d' % (b + 1), 'model': 'Claude Opus',
                     'prompt': 'Read %s and follow it. Your batch file: %s. Write your answers to %s.' % (PROMPT, bf, of)})
    json.dump(key_of, open(os.path.join(CK, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    os.makedirs(os.path.dirname(JOBS), exist_ok=True)
    json.dump(jobs, open(JOBS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('checks', n, collections.Counter(v['kind'] for v in key_of.values()), 'agents', len(jobs), JOBS)


def load_checks(key):
    """place key -> {'verdict': '1846' | 'base' | 'other', 'words', 'notes', 'sure'} from the answers of the check (none yet: {})."""
    kf = os.path.join(CK, 'key.json')
    if not os.path.exists(kf): return {}
    K = json.load(open(kf, encoding='utf-8')); out = {}
    for f in sorted(os.listdir(CK)):
        if not re.fullmatch(r'out_\d+\.json', f): continue
        for a in json.load(open(os.path.join(CK, f), encoding='utf-8'))['items']:
            k = K.get(a['id'])
            if not k or k['ed'] != key or 'place' not in k: continue
            v = '1846' if a['agrees'] == k['winch'] else 'base' if a['agrees'] == k['base'] else 'other'
            reads = a.get('reads') or ''
            notes = [x.strip() for x in re.findall(r'\(note: (.*?)\)\s*$|\(note: (.*?)\)(?= )', reads) for x in x if x]
            words = re.sub(r'\s*\(note: .*?\)', '', reads).strip()
            if words == '(nothing)': words = ''
            out[k['place']] = {'verdict': v, 'words': words, 'notes': notes, 'sure': a.get('sure', True), 'kind': k['kind'], 'id': a['id'],
                               'note': a.get('note', '')}
    return out


def cmd_items(key):
    items, log = items_of(key, load_checks(key))
    print(key, len(items), dict(log))
    for i in items:
        print(' ', i['id'], i['unit'], i['type'], i['how'], '|', i['passage'][:50], '=>', (i.get('otherPassage') or '')[:70], '|', i.get('otherPages'))


# ---------- the layer file, the marks in data.json, the version ----------
LAYER = 'edition-1846'; TITLE = '1846 reading'   # the layer's otherTitle: the title of its d58 spans (tools/convert_mackintosh.py reads it)
VERSION = {'ds': '1.2', 'sf': '1.1'}; DATE = '2026-12-30'
# the layer "1800 edition" (tools/transcription/mvg_1800.py make, work/mackintosh/ds/changes1800.json), as the converter takes it:
# work/mackintosh/w1846/ds_changes1800.json, less the changes that the corrections of this script (FIX) make readings of 1799 too,
# and with the readings that the check of the 1800 film corrects (PATCH1800: item -> [(old, new)], new content).
C1800_IN = os.path.join(W, 'ds', 'changes1800.json'); C1800_OUT = os.path.join(R, 'ds_changes1800.json'); TITLE1800 = '1800 reading'
DROP1800 = {'D1800~089': ('D.13', 'this progress of learning', 'learning in this progress',
                          'both copies of 1799 read "learning in this progress" as well: the text is corrected (tools/transcription/mkw_1846.py, FIX)')}
PATCH1800 = {}


def make_1800():
    C = json.load(open(C1800_IN, encoding='utf-8'))
    keep = []; cnt = C['counts']
    for it in C['items']:
        if it['id'] in DROP1800:
            u, a, b, why = DROP1800[it['id']]; assert (it['unit'], it['passage'], it['otherPassage']) == (u, a, b), it['id']
            cnt['changes kept'] -= it['changes']; cnt['changes left out'].append([u, a, b, why])
            for h in it['how']: cnt['confirmed by both OCRs' if h == 'ocr' else 'checked by Claude Opus'] -= it['changes'] if len(it['how']) == 1 else 0
            cnt['items'][it['type']] -= 1
            continue
        for old, new in PATCH1800.get(it['id'], {}).get('text', []):
            for f in ('otherPassage', 'reading'):
                assert it[f].count(old) == 1, (it['id'], old); it[f] = it[f].replace(old, new)
        if it['id'] in PATCH1800: it['content'] = PATCH1800[it['id']]['content']
        keep.append(it)
    C['items'] = keep
    C['counts']['note'] = ('One change of the first reading (D.13, “this progress of learning” to “learning in this progress”) is the '
                           'reading of both copies of 1799 as well: the text is corrected to it (tools/transcription/mkw_1846.py), and '
                           'the change left out.')
    json.dump(C, open(C1800_OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return C


def marks_1800(C):
    return [{'id': it['id'], 'unit': it['unit'], 'at': [[it['part']] + it['at']] if it['at'] else [],
             'otherReadings': [[it['part'], it['pos'], it['reading']]] if it['reading'] is not None else []} for it in C['items']]


def retitle(data, old, new, ids=None):
    """Set the title of the d58 spans (of the given item ids, or all) in data.json."""
    D = json.load(open(data, encoding='utf-8')); n = 0
    pat = re.compile(r'(<span class="d58" data-v="([^"]*)" title=")%s(")' % re.escape(old))
    def sub(m):
        nonlocal n
        if ids is None or m.group(2) in ids: n += 1; return m.group(1) + new + m.group(3)
        return m.group(0)
    for s_ in D['sections']:
        s_['html'] = pat.sub(sub, s_['html'])
        for nt in s_['notes']: nt['html'] = pat.sub(sub, nt['html'])
    with open(data, 'w', encoding='utf-8') as f: json.dump(D, f, ensure_ascii=False, indent=1)
    return n


def fix_data(key, data):
    """The corrections of FIX in data.json (the marks of the items on their words are written after)."""
    D = json.load(open(data, encoding='utf-8')); n = 0
    for uid, a, b in FIX[key]:
        s_ = next(x for x in D['sections'] if x['id'] == uid)
        if s_['html'].count(b) == 1 and a not in s_['html']: continue   # done already
        assert s_['html'].count(a) == 1, (uid, a); s_['html'] = s_['html'].replace(a, b); n += 1
    with open(data, 'w', encoding='utf-8') as f: json.dump(D, f, ensure_ascii=False, indent=1)
    return n


def description(key, items, log, checks):
    n = collections.Counter(i['how'] for i in items)
    smp = [c for c in checks.values() if c['kind'] == 'sample']; bad = [c for c in smp if c['verdict'] != '1846']
    uns = [c for c in checks.values() if c['kind'] == 'unsettled']
    pl = lambda k, one, many: '%d %s' % (k, one if k == 1 else many)
    slips = (log['the print reads the edition (Winch’s slip)'] + log['OCR reads the edition (Winch’s slip), not checked']
             + log['the print reads the edition but for accents or stops (Winch’s slip)'])
    vol = CFG[key]['vol']
    mis = ''.join('a misprint of 1846 that leaves the wording as it was (“%s”, %s), ' % (v, u) for (u, w), v in MISPRINT[key].items())
    if key == 'ds':
        head = ('The Miscellaneous Works (London 1846, vol. I, pp. 341–387), edited by Robert James Mackintosh, against this text, the '
                'second edition (1799): the son’s changes of wording, the references he moves into notes or rewrites, the notes he adds, '
                'and the words and sentences he leaves out. Liberty Fund prints the text of 1846. ')
        tail = ('The 1846 words are given as printed, misprints included (“leaning”, D.13; “descent”, D.27). One note of 1846 that '
                'Winch’s text lacks (D.24, “C. Licinius Calvus.”) was read on the page image. D.13 of this text is corrected to both '
                'copies of 1799 (“learning in this progress”). The extracts from the lectures (Lec) are not in the Works and are not '
                'compared. ')
    else:
        head = ('The Miscellaneous Works (London 1846, vol. III, pp. 185–202), edited by Robert James Mackintosh, against this text, '
                'the Edinburgh Review (1815): the son’s changes of wording; the extracts from Birkbeck’s Notes on a Journey through '
                'France and the reviewer’s comment on them, which he cuts (F.3 to F.9 and “to return” of F.10, one item a paragraph); '
                'the clauses of the Review he leaves out; and the end of the article, F.32 to F.38, which the Works do not print '
                '(Winch gives it as an appendix). Liberty Fund prints the text of 1846. ')
        tail = ''
    return (head + 'Found by a collation of Donald Winch’s keyed text of 1846 (the OLL XML, title 1665) with this text, word by word, '
            'unit by unit; the archive.org OCR of the 1846 scan (%s) gives the page of each item and tells Winch’s keying from the '
            'print. %s where Winch’s text and the OCR read the same words%s; a sample of %d of the confirmed items checked on the '
            'page images by Claude Opus, %d of them wrong. Places where the '
            'print reads this text and Winch does not (his slips) are not items (%d). at: the words of this text; otherReadings: the '
            '1846 words, after the words they replace or at their place; a note of 1846 at its mark, as “(note: …)”. Differences no '
            'more than two words apart are one item. Not listed: spelling and word division (-ise and -ize, connexion and connection, '
            'farther and further, shewn and shown, embassadors and ambassadors, and the like), capitals, punctuation, accents, italics '
            'and paragraphs, “&” written “et”, %sWinch’s own notes and the '
            'editor’s notes of 1846. ' % (CFG[key]['item'], pl(n['ocr'] + n['sample'], 'item', 'items'), ('; %s the OCR does not settle, read on the page images by Claude Opus' % pl(len(uns), 'place', 'places')) if uns else '', len(smp), len(bad), slips,
                                           mis) + tail + 'tools/transcription/mkw_1846.py.')


def cmd_write(key, provisional=False):
    checks = load_checks(key)
    items, log = items_of(key, checks)
    unread = [i['id'] for i in items if i['how'] == 'unread']
    if unread and not provisional: sys.exit('not read on the page images: %s' % unread)
    cfg = CFG[key]; ed = cfg['ed']; data = cfg['data']
    L = {'format': 'nle-layer/1', 'edition': ed, 'layer': LAYER, 'kind': 'variants',
         'base': {'ds': 'London 1799, the second edition', 'sf': 'The Edinburgh Review, vol. XXIV, no. XLVIII (February 1815), art. XIV'}[key],
         'other': 'The Miscellaneous Works of the Right Honourable Sir James Mackintosh, ed. Robert James Mackintosh, 3 vols. (London: '
                  'Longman, Brown, Green, and Longmans, 1846), vol. %s (archive.org %s), in Donald Winch’s keyed text (Liberty Fund, '
                  '2006)' % (cfg['vol'], cfg['item']),
         'description': description(key, items, log, checks), 'items': layer_items(items)}
    os.makedirs(os.path.join(edd(key), 'layers'), exist_ok=True)
    with open(os.path.join(edd(key), 'layers', LAYER + '.json'), 'w', encoding='utf-8') as f:
        json.dump(L, f, ensure_ascii=False, indent=1); f.write('\n')
    E = json.load(open(os.path.join(edd(key), 'edition.json'), encoding='utf-8')); PB = E['viewer']['pageBreak']
    m46 = [{'id': i['id'], 'unit': i['unit'], 'at': i['at'], 'otherReadings': i.get('otherReadings', [])} for i in items]
    if key == 'ds':   # after mvg_data.py ds, which marks the 1800 items
        C = make_1800(); m00 = marks_1800(C)
        retitle(data, TITLE, TITLE1800)                 # a mark of an earlier run of this step
        mc.mark_data(data, m00, TITLE1800, PB)          # the 1800 marks only
        nfix = fix_data(key, data)
        mc.mark_data(data, m00 + m46, TITLE1800, PB)    # the viewer composes the layers in this order: 1846 is shown where both mark
        nt = retitle(data, TITLE1800, TITLE, {i['id'] for i in items})
    else:
        mc.mark_data(data, m46, TITLE, PB); nfix = 0; nt = None
    E['version'] = VERSION[key]; E['changed'] = DATE
    with open(os.path.join(edd(key), 'edition.json'), 'w', encoding='utf-8') as f: json.dump(E, f, ensure_ascii=False, indent=1); f.write('\n')
    rep = {'items': len(items), 'log': log, 'fixes applied': nfix, 'unread': unread,
           'checks': {k: v for k, v in checks.items()}}
    json.dump(rep, open(os.path.join(R, key + '_write_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(key, 'items', len(items), dict(log), 'fixes', nfix, '1846 titles', nt, 'unread', len(unread))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['collate']: cmd_collate(a[1])
    elif a[:1] == ['items']: cmd_items(a[1])
    elif a[:1] == ['sample']: cmd_sample()
    elif a[:1] == ['write']: cmd_write(a[1], provisional='--provisional' in a)
    else: sys.exit('usage: mkw_1846.py collate <key> | sample | write <key>')
