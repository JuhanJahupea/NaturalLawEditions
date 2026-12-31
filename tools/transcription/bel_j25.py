# bel_j25.py <mode>: three open problems of Bellarmine's De laicis (Paris 1620) and Tractatus de potestate (Rome 1610), job J25
# of docs/handoff-open-problems/TRIAGE.md. Run with python3 -I.
#  23.3  The letters lost at the cut edge of the Paris scan (87 supplied by the second reader from Ingolstadt 1588) and the 34
#        marks of doubt of De laicis. The three other Paris 1620 copies on archive.org (bub_gb_WHtBVsdQlYYC, tom. I;
#        bub_gb_sgPYoqULmXQC, tom. III; bub_gb_Pwb42lHL_aUC, tom. IV) do not hold tom. II, so none has De laicis. The places
#        are read instead in Venice 1599, tom. II (bub_gb_qJrRFGGyVPcC, coll. 457ff.), the text Paris 1620 reprints.
#        edges: each place found in the text (the last word of the line the second reader corrected; the word at each [?]),
#        looked up in the two OCRs of 1599 and of 1588 (bel_changes.py collate v99, a88). A supplied word that both OCRs of 1599
#        read so is confirmed by script; the others and every mark of doubt go to Claude Opus on crops of 1599
#        (work/bellarmine/j25/in/e*.json, READ_PROMPT_BEL.md).
#  23.6  The four known misalignments of the English layers: en_align_bel.py START (no mode here).
#  23.7  The incoming rows of Suárez (Defensio fidei 1613, De triplici virtute 1621) and Grotius (De jure belli 1646) against
#        both works whose shared words are a verse of Scripture: rows: the rows marked match, for Claude Sonnet
#        (work/bellarmine/j25/in/rows.json, READ_ROWS_PROMPT_BEL.md); apply: the rows the reader finds to be Scripture are set
#        to possible in the pass file of the citing edition (editions/<from>/passes/<to>.json) and in its table
#        (reuse/<from>__<to>.json), alike, with review.edit naming this script.
#  Modes: edges, rows (batches and work/bellarmine/j25/jobs.json, which bel_changes.py read adds to the jobs file); apply
#  [--write] (after the readers).
import collections, glob, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
import bel_changes as B

J = os.path.join(WORK, 'bellarmine', 'j25')
PROMPT_READ = os.path.join(ROOT, 'tools', 'transcription', 'READ_PROMPT_BEL.md')
PROMPT_ROWS = os.path.join(ROOT, 'tools', 'transcription', 'READ_ROWS_PROMPT_BEL.md')
FROM = ['suarez-defensio-fidei-1613', 'suarez-de-triplici-virtute-1621', 'grotius-de-jure-belli-1646']
TO = ['bellarmine-de-laicis-1620', 'bellarmine-de-potestate-1610']
DATE = '2026-12-31'
PER = 20


def load(p): return json.load(open(p, encoding='utf-8'))


def norm(w):
    """a word as letters for comparing a supplied word with an OCR word: lower case, long s as s, accents off (a tilde as n),
    j as i, v as u"""
    w = w.replace('ſ', 's').lower(); out = ''
    for ch in w:
        d = unicodedata.normalize('NFD', ch)
        if not d[0].isalpha(): continue
        out += {'j': 'i', 'v': 'u', 'æ': 'ae', 'œ': 'oe'}.get(d[0], d[0]) + ('n' if '\u0303' in d else '')
    return out


def plain(line):
    return re.sub(r'<[^>]+>', '', line).replace('ſ', 's')


# ---------- 23.3 ----------
def edge_places(X):
    """the 87 edge corrections and the 34 marks of doubt as places in the text: [(kind, text words [t1, t2], note)]"""
    pages = {p['scan']: p['body'].split('\n') for p in load(os.path.join(ROOT, 'texts', 'bellarmine-de-laicis-1620', 'LAI20.json'))['pages']}
    out = []
    for f in sorted(glob.glob(os.path.join(WORK, 'tr', 'LAI20_check', 'c0*.json'))):
        for pg in load(f)['pages']:
            for c in pg['changes']:
                if c['kind'] != 'edge': continue
                s = pg['scan']
                line = re.sub(r'\b[IVXLCDM]+\b\.?', ' ', plain(c['new']))   # roman numerals are not in the text's letters
                hits = []
                for n_ in (30, 1000):
                    tail = ''.join(B.fw(m_.group()) for m_ in B.WORDB.finditer(line))[-n_:]
                    hits = [m.start() for m in re.finditer(re.escape(tail), X.S)]
                    if len(hits) > 1:   # the unit on the page of the correction
                        hits = [h for h in hits if s in {p_.get('scan') for p_ in X.U[X.words[X.wof[h]][0]].get('pages', [])}]
                    if len(hits) == 1: break
                if len(hits) != 1: out.append(('edge', None, 'scan %d line %d: not found once (%d)' % (s, c['line'], len(hits)), c, s)); continue
                end = hits[0] + len(tail) - 1
                t = X.wof[end]
                out.append(('edge', [t, t + 1], 'scan %d, line %d: %s -> %s' % (s, c['line'], c['old'].split()[-1] if c['old'].split() else '',
                                                                              c['new'].split()[-1]), c, s))
    for k, u in enumerate(X.units):
        if u['id'] in B.OUT_UNITS: continue
        for m in re.finditer(r'\[\?\]', u['text']):
            ws = [t for t, w in enumerate(X.words) if w[0] == u['id'] and w[1] == 't']
            before = [t for t in ws if X.words[t][3] <= m.start()]; after = [t for t in ws if X.words[t][2] >= m.end()]
            t1 = before[-1] if before else after[0]
            t2 = (after[0] + 1) if after and u['text'][m.end():m.end() + 2].strip()[:1].islower() else t1 + 1
            out.append(('doubt', [t1, t2], '%s: %s' % (u['id'], u['text'][max(0, m.start() - 25):m.end() + 15]), None, None))
    return out


def ocr_words(X, O, M, t1, t2):
    jp = [M[i] for i in range(X.lstart[t1], X.lend[t2 - 1]) if M[i] >= 0]
    if not jp: return None
    return O.raw(O.wof[min(jp)], O.wof[max(jp)] + 1)


def edges_mode():
    os.makedirs(os.path.join(J, 'in'), exist_ok=True); os.makedirs(os.path.join(J, 'out'), exist_ok=True)
    B.RD = J; os.makedirs(os.path.join(J, 'img'), exist_ok=True)
    C99 = B.collate('v99'); C88 = B.collate('a88'); X = C99['X']
    places = edge_places(X)
    res = []; items = []; st = collections.Counter()
    for n, (kind, tt, note, c, scan) in enumerate(places):
        rec = {'n': n, 'kind': kind, 'note': note, 't': tt, 'change': c, 'scan': scan}
        if tt is None: st['not found'] += 1; res.append(rec); continue
        t1, t2 = tt
        word = ' '.join(X.words[t][4] for t in range(t1, t2))
        rec['word'] = word; rec['unit'] = X.words[t1][0]
        for C, w in ((C99, '1599'), (C88, '1588')):
            rec[w] = {O.name: ocr_words(X, O, M, t1, t2) for O, M in zip(C['O2'], C['M2'])}
        target = norm(''.join(X.words[t][4] for t in range(t1, t2)))
        ok99 = all(v and target in norm(v) and abs(len(norm(v)) - len(target)) <= 3 for v in rec['1599'].values())
        rec['confirmed'] = kind == 'edge' and ok99
        if rec['confirmed']: st['edge confirmed by both OCRs of 1599'] += 1
        else:
            r = B.item_of('v99', C99, 'j25_e%03d' % n, t1, t2, 'reader')
            if r:
                it, meta = r; it['words'] = B.text_of(X, t1, t2); items.append(it); rec['item'] = it['key']; rec['pages'] = meta['pages']
                st['%s to Claude Opus' % kind] += 1
            else: st['no crop'] += 1
        res.append(rec)
    with open(os.path.join(J, 'edges.json'), 'w', encoding='utf-8') as f: json.dump(res, f, ensure_ascii=False, indent=1)
    jobs = load(os.path.join(J, 'jobs.json')) if os.path.exists(os.path.join(J, 'jobs.json')) else []
    jobs = [j for j in jobs if not j['task'].startswith('BEL j25e')]
    nb = -(-len(items) // PER); size = -(-len(items) // max(1, nb))
    for b in range(nb):
        part = items[b * size:(b + 1) * size]; fi = os.path.join(J, 'in', 'e%02d.json' % b); fo = os.path.join(J, 'out', 'e%02d.json' % b)
        with open(fi, 'w', encoding='utf-8') as f: json.dump({'items': part}, f, ensure_ascii=False, indent=1)
        jobs.append({'task': 'BEL j25e%02d: De laicis, the cut-edge letters and the marks of doubt of Paris 1620, read in Venice 1599, %d places' % (b, len(part)),
                     'model': 'Claude Opus', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (PROMPT_READ, fi, fo), 'n': len(part)})
    with open(os.path.join(J, 'jobs.json'), 'w', encoding='utf-8') as f: json.dump(jobs, f, ensure_ascii=False, indent=1)
    print(len(places), 'places', dict(st), 'batches', nb)


# ---------- 23.7 ----------
def context(text, a, b, n=300):
    return text[max(0, a - n):a] + '[[' + text[a:b] + ']]' + text[b:b + n]


def rows_mode():
    os.makedirs(os.path.join(J, 'in'), exist_ok=True); os.makedirs(os.path.join(J, 'out'), exist_ok=True)
    items = []
    for fr in FROM:
        FT = {u['id']: u for u in load(os.path.join(ROOT, 'editions', fr, 'text.json'))['units']}
        for to in TO:
            tp = os.path.join(ROOT, 'reuse', '%s__%s.json' % (fr, to))
            if not os.path.exists(tp): continue
            TT = {u['id']: u for u in load(os.path.join(ROOT, 'editions', to, 'text.json'))['units']}
            for r in load(tp)['rows']:
                if r.get('status') != 'match': continue
                fu = FT.get(r['unit']); p, a, b = r['at'][0] if r.get('at') else (None, 0, 0)
                ftxt = fu['text'] if fu and p == 't' else (fu['notes'][int(p[1:])]['text'] if fu and p else '')
                tu = TT.get(r.get('toUnit') or r.get('locus')); ttxt = tu['text'] if tu else ''
                src = r.get('source', ''); i = ttxt.find(src[:40]) if src else -1
                items.append({'key': '%s|%s|%d' % (fr, to, r['id']), 'citing': fr, 'cited': to,
                              'citing_passage': r.get('passage', ''), 'bellarmine_passage': src,
                              'citing_context': context(ftxt, a, b) if ftxt else '',
                              'bellarmine_context': context(ttxt, i, i + len(src)) if i >= 0 else '',
                              'label': r.get('label'), 'reason': (r.get('review') or {}).get('reason', '') or r.get('reason', '')})
    fi = os.path.join(J, 'in', 'rows.json'); fo = os.path.join(J, 'out', 'rows.json')
    with open(fi, 'w', encoding='utf-8') as f: json.dump({'items': items}, f, ensure_ascii=False, indent=1)
    jobs = load(os.path.join(J, 'jobs.json')) if os.path.exists(os.path.join(J, 'jobs.json')) else []
    jobs = [j for j in jobs if not j['task'].startswith('BEL j25rows')]
    jobs.append({'task': 'BEL j25rows: Suárez and Grotius rows against Bellarmine, Scripture or not, %d rows' % len(items),
                 'model': 'Claude Sonnet', 'prompt': 'Read %s and follow it. Read %s and write %s.' % (PROMPT_ROWS, fi, fo), 'n': len(items)})
    with open(os.path.join(J, 'jobs.json'), 'w', encoding='utf-8') as f: json.dump(jobs, f, ensure_ascii=False, indent=1)
    print(len(items), 'rows', collections.Counter(it['key'].split('|')[0] + ' > ' + it['key'].split('|')[1] for it in items))


# ---------- apply ----------
# 23.3, the marks of doubt: each "[?]" of the page transcription (texts/bellarmine-de-laicis-1620/LAI20.json), read in Venice 1599
# by Claude Opus (work/bellarmine/j25/out/e*.json). All but two stand at the cut edge of a right-hand column (scans 270-295), where
# a line ends in a divided word or a stop. Where 1599 prints the word whole, the line ends in a hyphen (joined by bel_data.py);
# where 1599 has letters or a stop there, they are supplied as 1599 prints them. Scan 294: "Luc. [?]." is a blot over the number;
# 1599 prints "Lucę 11.". Scan 295: "Baptiſmu[?]", 1599 "Baptismum". doubt_fixes() derives the table; FIX is that table as
# applied by bel_data.py (scan, the line as transcribed, the line as corrected, 1599's word).
FIX = [
    (270, 'tot etiam ſunt aduerſariorum fundamenta. Prim[?]', 'tot etiam ſunt aduerſariorum fundamenta. Primò,', 'Primò,'),
    (272, 'rectè probant, principatum eſſe bonum, quia ho[?]', 'rectè probant, principatum eſſe bonum, quia ho-', 'homines'),
    (272, 'mines boni non vtuntur rebus malis: præterea, e[?]', 'mines boni non vtuntur rebus malis: præterea, e-', 'etiam'),
    (272, 'tiam Principes mali plus proſunt ſæpe, quàm ob[?]', 'tiam Principes mali plus proſunt ſæpe, quàm ob-', 'obsint'),
    (272, 'nullum, vbi enim nullus eſt, non poteſt diu conſi[?]', 'nullum, vbi enim nullus eſt, non poteſt diu conſi-', 'consistere'),
    (272, 'conſeruatur vnitas populi. Vide B. Thomam in o[?]', 'conſeruatur vnitas populi. Vide B. Thomam in o-', 'opusc (written short)'),
    (272, 'fuerit bonus, ad inſignem Dei prouidentiam perti[?]', 'fuerit bonus, ad inſignem Dei prouidentiam perti-', 'pertinere'),
    (272, 'Hæreticorum ab Eccleſia, vt Eucherius docet in fi[?]', 'Hæreticorum ab Eccleſia, vt Eucherius docet in fi-', 'fine'),
    (272, 'ne lib.3. ſuper libros Regũ. ſicut enim inter Catho[?]', 'ne lib.3. ſuper libros Regũ. ſicut enim inter Catho-', 'Catholicos'),
    (272, 'poteſt eſſe bonus, ita quoque inter Reges Iuda mul[?]', 'poteſt eſſe bonus, ita quoque inter Reges Iuda mul-', 'multi'),
    (272, 'no generi, vt tolli nõ poſſit quin natura ipſa deſtrua[?]', 'no generi, vt tolli nõ poſſit quin natura ipſa deſtrua-', 'destruatur'),
    (272, 'tur: hominis enim natura eſt, vt ſit animal ſociale[?]', 'tur: hominis enim natura eſt, vt ſit animal ſociale;', 'sociale;'),
    (272, 'indiget, vt ſolus viuere nullo modo poſſit: nam bru[?]', 'indiget, vt ſolus viuere nullo modo poſſit: nam bru-', 'bruta'),
    (272, 'bent ita determinatam ad omnia, quæ ſibi conue[?]', 'bent ita determinatam ad omnia, quæ ſibi conue-', 'conueniunt'),
    (272, 'niunt, vt naturaliter ſine vllo doctore ſtatim noue[?]', 'niunt, vt naturaliter ſine vllo doctore ſtatim noue-', 'nouerint'),
    (272, 'rint nidos ædificare, alimenta quærere, & medici[?]', 'rint nidos ædificare, alimenta quærere, & medici-', 'medicinam'),
    (272, 'egenus, & quanquam habet manus, & rationem[?]', 'egenus, & quanquam habet manus, & rationem,', 'rationẽ,'),
    (272, 'quibus omnia inſtrumenta parare poteſt, tamẽ ſin[?]', 'quibus omnia inſtrumenta parare poteſt, tamẽ ſin-', 'singula'),
    (272, 'ſit impoſſibile ſibi vnum hominũ ſufficere ad om[?]', 'ſit impoſſibile ſibi vnum hominũ ſufficere ad om-', 'omnia'),
    (272, 'Præterea, etiamſi quiſque ſufficeret ſibi ad viuen[?]', 'Præterea, etiamſi quiſque ſufficeret ſibi ad viuen-', 'viuẽdum'),
    (272, 'ſe ab impetu ferarum, & latronum, ſed ad hoc ne[?]', 'ſe ab impetu ferarum, & latronum, ſed ad hoc ne-', 'necesse'),
    (272, 'licet ſufficeret ſibi etiam contra hoſtes, tamen ſem[?]', 'licet ſufficeret ſibi etiam contra hoſtes, tamen ſem-', 'semper'),
    (272, 'nati ſimus, vt mentem & voluntatem præcipuè ex[?]', 'nati ſimus, vt mentem & voluntatem præcipuè ex-', 'exerceamus'),
    (272, 'percipiendi diſtinctè verba, quorſum homini colla[?]', 'percipiendi diſtinctè verba, quorſum homini colla-', 'collatum'),
    (272, 'tum eſt ſi debeat ſolitarius viuere ? Itaq; rectè Ari[?]', 'tum eſt ſi debeat ſolitarius viuere ? Itaq; rectè Ari-', 'Aristoteles'),
    (272, 'noſtros. Nã qui penitus ſolitarij vixerunt, vt Pau[?]', 'noſtros. Nã qui penitus ſolitarij vixerunt, vt Pau-', 'Paulus'),
    (272, 'lus 1. Eremita, Maria Magdalena, Maria Ægypti[?]', 'lus 1. Eremita, Maria Magdalena, Maria Ægyptia-', 'Aegyptiaca'),
    (286, 'Sed hæc ſententia tantam abſurditatem, & impie[?]', 'Sed hæc ſententia tantam abſurditatem, & impie-', 'impietatem'),
    (286, 'ſcripſerit. Sic enim ait in lib. de viſitatione Saxoni[?]', 'ſcripſerit. Sic enim ait in lib. de viſitatione Saxoni-', 'Saxonica'),
    (286, 'ca <i>Clamant</i>, inquit, <i>aliqui prædicatores temerariè, non re[?]</i>', 'ca <i>Clamant</i>, inquit, <i>aliqui prædicatores temerariè, non re-</i>', 'resistẽdum'),
    (286, '<i>neque permitti debet: tenentur igitur poteſtates reſiſtere Tur[?]</i>', '<i>neque permitti debet: tenentur igitur poteſtates reſiſtere Tur-</i>', 'Turcis'),
    (288, 'AERIVS, etiam quoad ſenſum, in Symbolo conue[?]', 'AERIVS, etiam quoad ſenſum, in Symbolo conue-', 'conueniebat'),
    (294, 'Argumentum Nonum. Luc. [?]. Diſcipulis cupien-', 'Argumentum Nonum. Luc. 11. Diſcipulis cupien-', 'Lucę 11'),
    (295, 'ci ſe per Baptiſmu[?] obligauerunt. Secundo, quia', 'ci ſe per Baptiſmum obligauerunt. Secundo, quia', 'Baptismum'),
]


def doubt_fixes():
    """FIX from the readings of 1599: [(scan, line, corrected line, 1599's words)]"""
    R = {}
    for f in sorted(glob.glob(os.path.join(J, 'out', 'e*.json'))):
        for r in load(f)['readings']: R[int(r['key'][5:])] = r
    D = [e for e in load(os.path.join(J, 'edges.json')) if e['kind'] == 'doubt']
    P = {p['scan']: p for p in load(os.path.join(ROOT, 'texts', 'bellarmine-de-laicis-1620', 'LAI20.json'))['pages']}
    k = 0; out = []
    for scan in sorted(P):
        L = P[scan]['body'].split('\n')
        for i, l in enumerate(L):
            ms = list(re.finditer(r'\[\?\]', l))
            if not ms: continue
            assert len(ms) == 1, (scan, i)
            m = ms[0]; e = D[k]; k += 1; r = R[e['n']]
            left = re.search(r'([^\W\d_]*)$', plain(l[:m.start()])).group(1)
            rest = plain(l[m.end():]); eol = not rest.strip()
            nxt = plain(L[i + 1]) if eol else rest
            right = re.match(r'\s*([^\W\d_]*)', nxt).group(1) if eol else ''
            rd = B.clean_read(r['reads']); T = [(x.group(), x.start(), x.end()) for x in re.finditer(r"[^\W\d_]+|\d+", rd)]
            fl, fr = B.fw(left), B.fw(right); new = None; why = ''
            if eol and right and left:
                for w, a, b in T:   # one word in 1599: left + letters + right (1599 may write it shorter: opusc. for opuscul.)
                    f, pos = B.fold(w)
                    if not f.startswith(fl): continue
                    tail = f[len(fl):]
                    if f.endswith(fr) and len(tail) >= len(fr) and len(tail) - len(fr) <= 3:
                        mid = tail[:len(tail) - len(fr)]
                        new = (w[pos[len(fl)]:pos[len(fl) + len(mid) - 1] + 1] if mid else '') + '-'; why = w; break
                    if len(tail) >= 3 and fr.startswith(tail) and w.lower() not in ('in', 'et'):
                        new = '-'; why = w + ' (written short)'; break
            if new is None and left:
                for x, (w, a, b) in enumerate(T):   # the word ends at the mark: its last letters and the stop after it in 1599
                    f, pos = B.fold(w)
                    if f.startswith(fl) and len(f) - len(fl) <= 2 and (not right or (x + 1 < len(T) and B.fw(T[x + 1][0]) == fr)):
                        stop = re.match(r'\s*([,;:.?!]?)', rd[b:]).group(1)
                        new = (w[pos[len(fl)]:] if len(f) > len(fl) else '') + stop; why = w + stop; break
            if new is None and not left:   # a number after a reference
                lw = re.findall(r'[^\W\d_]+', plain(l[:m.start()]))[-1]
                for x, (w, a, b) in enumerate(T):
                    if B.fw(w)[:3] == B.fw(lw)[:3] and x + 1 < len(T) and T[x + 1][0].isdigit(): new = T[x + 1][0]; why = '%s %s' % (w, new); break
            assert new is not None, (scan, i + 1, l)
            out.append((scan, l, l[:m.start()] + new + l[m.end():], why))
    assert k == len(D) == 34
    return out


def apply_rows(write):
    """23.7: the rows of the reading (work/bellarmine/j25/out/rows.json) that are a verse of Scripture, set to possible in the pass
    file and the table of the citing edition, alike. The rows of Grotius are left as they are: Grotius's table is open in another
    job (none of its seven rows was read as Scripture)."""
    out = load(os.path.join(J, 'out', 'rows.json'))['rows']
    touched = collections.defaultdict(list)
    for r in out:
        if r['verdict'] != 'scripture': continue
        fr, to, rid = r['key'].split('|'); rid = int(rid)
        if fr.startswith('grotius'): continue
        for f in (os.path.join(ROOT, 'editions', fr, 'passes', to + '.json'), os.path.join(ROOT, 'reuse', '%s__%s.json' % (fr, to))):
            T = load(f); row = [x for x in T['rows'] if x['id'] == rid]
            assert len(row) == 1, (f, rid)
            x = row[0]
            if x.get('status') == 'possible' and (x.get('review') or {}).get('edit', '').startswith('Set to possible ('): touched[fr].append((f, rid, 'already')); continue
            assert x['status'] == 'match', (f, rid, x['status'])
            x.update({'label': 'commonplace', 'confidence': 0.4, 'status': 'possible'})
            x.setdefault('review', {})['edit'] = ('Set to possible (%s, tools/transcription/bel_j25.py, read by Claude Sonnet): a verse '
                                                  'of Scripture both works quote (%s), not a reuse of %s.' % (DATE, r['verse'], 'De laicis' if 'laicis' in to else 'the Tractatus'))
            touched[fr].append((f, rid, 'set'))
            if write:   # the pass file as the pass writers leave it (indent 1); the table as nle.dump writes it (compact)
                with open(f, 'w', encoding='utf-8') as fh:
                    if '/passes/' in f: json.dump(T, fh, ensure_ascii=False, indent=1)
                    else: json.dump(T, fh, ensure_ascii=False, separators=(',', ':'))
                    fh.write('\n')
    return touched


def apply_mode(write):
    fx = doubt_fixes()
    print('FIX = [')
    for scan, old, new, why in fx: print('    (%d, %r, %r, %r),' % (scan, old, new, why))
    print(']')
    t = apply_rows(write)
    for fr, v in t.items(): print(fr, v)
    for fr, v in t.items():   # the citing edition's MINOR version step, once, dated DATE (its CHANGELOG entry is written with it)
        if not write or not any(s == 'set' for f, rid, s in v): continue
        p = os.path.join(ROOT, 'editions', fr, 'edition.json'); E = load(p)
        if E.get('changed') != DATE:
            a, b = E['version'].split('.'); E['version'] = '%s.%d' % (a, int(b) + 1); E['changed'] = DATE
            with open(p, 'w', encoding='utf-8') as fh: json.dump(E, fh, ensure_ascii=False, indent=1); fh.write('\n')
        print(fr, 'version', E['version'], E['changed'])


if __name__ == '__main__':
    if sys.argv[1] == 'apply': apply_mode('--write' in sys.argv)
    else: {'edges': edges_mode, 'rows': rows_mode}[sys.argv[1]]()
