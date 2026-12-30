# tyr_cite.py batches <dir> | write <dir> <date> [--write]: citation rows of tyrrell-patriarcha-1681 (James Tyrrell, Patriarcha non
# monarcha, London 1681): his citations of a place in Grotius's De iure belli ac pacis (grotius-de-jure-belli-1646) and Pufendorf's
# De iure naturae et gentium (pufendorf-de-jure-naturae-1688; Tyrrell read the first edition, Lund 1672), read against the cited
# place. Modelled on tools/transcription/car_cite.py. Tyrrell writes English and quotes neither in Latin; a shared-wording screen
# finds nothing (tyr_reuse.py), so a row comes only from a citation.
#  - CITES: every citation of a place in the two works, in the text and the side-notes (the list of side-notes and the mentions of
#    both authors read by hand, 2026-12-29). "Ib." sends back to the work cited before. Two misprints of the print are read as their
#    candidates: "Li. cap. 7" (C1.60, on succession: II.7, De successionibus) and "Lib. IV. Cap. 7" (C4.27, of Pufendorf: IV.7, De
#    accessione, has twelve §§ and does not hold the point; VII.7 was given too; the reader found it in neither, and the editor read
#    it as VII.4, below: EDITOR). A place given to the chapter only is read against
#    the whole chapter (its heading and each §, cut).
#  - Left out: Filmer's tracts (Patriarcha, the Observations upon Aristotle, Hobbes, Milton and Grotius, the Anarchy of a Limited or
#    Mixed Monarchy, the Freeholders Grand Inquest, the Directions for Obedience), which Tyrrell cites by page, until their text is in
#    the collection; Hobbes's De cive (5.6, 6.17; C4.89), not in the collection; Hobbes's Leviathan, named without a place.
#  - batches: 12 a batch or fewer, for Claude Sonnet (LEAN_CITE_PROMPT_TYR.md): Tyrrell's context (900 characters before the
#    citation, 400 after) and the cited §§ (cut at 6,000 characters) or, for a chapter, its heading and each § (side title and the
#    first 900 characters). <dir>/in/cNNN.txt and .json; the reader writes <dir>/out/cNNN.json.
#  - write: each verdict "row" becomes a row of step C in editions/tyrrell-patriarcha-1681/passes/<text id>.json. The passages are
#    placed by tools/transcription/merge_find.py. Ids 1000 + n (Grotius), 2000 + n (Pufendorf). EDITOR: c12, decided by the editor
#    (a misprint for Lib. VII. Cap. 4), and four translations of Pufendorf found with it (step E).
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
from merge_find import find

ED = 'tyrrell-patriarcha-1681'; MODE = sys.argv[1]
T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']
U = {u['id']: u for u in T}
SRC = {'JBP': ('grotius-de-jure-belli-1646', 'Grotius, De iure belli ac pacis (1646)', 'G', 'JBP46', 1000),
       'DJN': ('pufendorf-de-jure-naturae-1688', 'Pufendorf, De iure naturae et gentium (1688)', 'P', 'DJN88', 2000)}
TX = {k: json.load(open(os.path.join(ROOT, 'editions', v[0], 'text.json'), encoding='utf-8')) for k, v in SRC.items()}
DU = {k: {u['id']: u for u in v['units']} for k, v in TX.items()}
# (key, unit, part, the citation as printed, work, cited §§, cited chapters)
CITES = [
    ('c01', 'C1.26', 'n0', 'De J.B. l. 2. c. 5. § 2.', 'JBP', ['II.5.2'], []),
    ('c02', 'C1.60', 'n0', 'See Grotius de J. B. Li. cap. 7.', 'JBP', [], ['II.7']),
    ('c03', 'C4.18', 'n0', 'See Grotitius de I.B. Li. III. Cap. 7.', 'JBP', [], ['III.7']),
    ('c04', 'C4.18', 'n1', 'Ib. Cap. 8.', 'JBP', [], ['III.8']),
    ('c05', 'C4.18', 'n2', 'Ib. Cap. 8.', 'JBP', [], ['III.8']),
    ('c06', 'C4.18', 'n3', 'Lib. 11. Cap. 5. §. 26.', 'JBP', ['II.5.26', 'II.5.27'], []),
    ('c07', 'C4.18', 't', 'Lib. III. Cap. 7. 8.', 'JBP', [], ['III.7', 'III.8']),
    ('c08', 'C4.27', 't', 'Lib. 1. Cap. 3. §. 9. 17.', 'JBP', ['I.3.9', 'I.3.17'], []),
    ('c09', 'C4.66', 't', 'L. Ca. 3. §. 23.', 'JBP', ['I.3.23'], []),
    ('c10', 'C4.82', 't', 'Lib 1. c. 4. § 3.', 'JBP', ['I.4.3'], []),
    ('c11', 'C4.85', 't', 'Lib. 1. Cap. 3. § 16.', 'JBP', ['I.3.16'], []),
    ('c12', 'C4.27', 'n0', 'Lib. IV. Cap. 7. §. 9. 10. 11. 12. 13.', 'DJN', ['IV.7.9', 'IV.7.10', 'IV.7.11', 'IV.7.12',
                                                                          'VII.7.9', 'VII.7.10', 'VII.7.11', 'VII.7.12', 'VII.7.13'], []),
    ('c13', 'C4.77', 't', 'Lib. 7. Cap. 5. … §. 14.', 'DJN', ['VII.5.14'], []),
]


def part_text(uid, part): return U[uid]['text'] if part == 't' else U[uid]['notes'][int(part[1:])]['text']


def cap(s, n): return s if len(s) <= n else s[:n] + ' […]'


def secs(w, ch): return [k for k, u in DU[w].items() if k.rsplit('.', 1)[0] == ch and u.get('kind') == 'section']


PL = {u['id']: u for u in json.load(open(os.path.join(WORK, 'tyrrell', 'plain.json'), encoding='utf-8'))['units']}


def anchor(uid, part, raw):
    """Where the citation stands in the unit text: the place of the side-note's mark (tyr_data.py's plain.json, a newline at each
    paragraph break), or the words of the citation."""
    t = U[uid]['text']
    if part != 't':
        pt = PL[uid]['text']; at = PL[uid]['noteAt'][int(part[1:])]
        return at - pt[:at].count('\n')
    key = raw.split('…')[0].strip()[:12]
    i = t.find(key)
    return i if i >= 0 else None


if MODE == 'batches':
    D = sys.argv[2]; os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True)
    o = []; its = []
    for key, uid, part, raw, w, loci, chaps in CITES:
        t = U[uid]['text']; i = anchor(uid, part, raw)
        ctx = t[:4000] if i is None else (t[max(0, i - 900):i] + ('' if part == 't' else ' [[side-note: %s]] ' % raw) + t[i:i + 400])
        title = SRC[w][1]
        o.append('=============== ITEM %s | unit %s %s | %s ===============' % (key, uid, 'text' if part == 't' else 'side-note', title))
        o.append('CITATION: ' + raw)
        o.append('TYRRELL: ' + (ctx.replace(raw.split('…')[0].strip()[:12], '[[' + raw.split('…')[0].strip()[:12] + ']]', 1) if part == 't' else ctx))
        for ch in chaps:
            h = ch + '.0'
            o.append('--- CITED CHAPTER %s (heading id %s): %s ---' % (ch, h, TX[w]['titles'].get(ch, '')))
            for x in secs(w, ch): o.append('[%s] (side title: %s) %s' % (x, DU[w][x].get('margin', ''), cap(DU[w][x].get('text', ''), 900)))
        for x in loci:
            o.append('--- CITED § %s (chapter: %s) ---\n(side title: %s) %s' % (x, TX[w]['titles'].get(x.rsplit('.', 1)[0], ''), DU[w][x].get('margin', ''), cap(DU[w][x].get('text', ''), 6000)))
        o.append('')
        its.append({'key': key, 'unit': uid, 'part': part, 'raw': raw, 'work': w, 'loci': loci, 'chapters': chaps})
    open(D + '/in/c000.txt', 'w', encoding='utf-8').write('\n'.join(o)); json.dump(its, open(D + '/in/c000.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(its), 'citations, 1 batch', len('\n'.join(o)), 'characters')
    sys.exit()

D, DATE = sys.argv[2:4]
ins = {c['key']: c for f in sorted(glob.glob(D + '/in/c*.json')) for c in json.load(open(f, encoding='utf-8'))}
V = [v for f in sorted(glob.glob(D + '/out/c*.json')) for v in json.load(open(f, encoding='utf-8')).get('items', [])]
LABELS = {'translation', 'close paraphrase', 'loose paraphrase', 'shared argument', 'open disagreement', 'citation'}
order = {u['id']: i for i, u in enumerate(T)}
rows = collections.defaultdict(list); st = collections.Counter()


def scan_of(w, uid, off):
    u = DU[w][uid]; sc = u['pages'][0]['scan'] if u.get('pages') else None
    for o, vol, scan, printed in u.get('pb', []):
        if o <= off: sc = scan
    return sc


for v in V:
    c = ins.get(v.get('key'))
    if not c: st['unknown key'] += 1; continue
    if v.get('verdict') != 'row': st['none'] += 1; continue
    w = c['work']; loc = v.get('cited')
    ok = loc in c['loci'] or any(loc in secs(w, ch) or loc == ch + '.0' for ch in c['chapters'])
    if not ok: st['cited outside the place'] += 1; print('outside:', c['key'], loc); continue
    head = loc.endswith('.0')
    if head: loc = secs(w, loc[:-2])[0]
    t = part_text(c['unit'], c['part']); a = find(t, v.get('tyrrell_passage', ''))
    if not a and c['part'] != 't': a = [0, len(t)]
    s = DU[w][loc]; stext = s.get('text', ''); src = stext
    if head:
        m = re.search(r'^.{40,}?[.;:]', stext, re.S); b = [0, m.end() if m else min(len(stext), 200)]
    else: b = find(stext, v.get('source_passage', ''))
    if not b and s.get('margin'): src = s['margin']; b = find(src, v.get('source_passage', ''))
    if not a: st['Tyrrell passage not found'] += 1; print('not found (T):', c['key'], v.get('tyrrell_passage', '')[:80]); continue
    if not b: st['source passage not found'] += 1; print('not found (S):', c['key'], loc, v.get('source_passage', '')[:80]); continue
    lab = (v.get('label') or 'citation').lower(); lab = lab if lab in LABELS else 'citation'
    conf = round(min(0.95, max(0.3, float(v.get('confidence', 0.5)))), 2)
    sig = SRC[w][3]; sc = scan_of(w, loc, b[0] if src is stext else 0)
    rows[w].append({'unit': c['unit'], 'at': [[c['part'], a[0], a[1]]], 'family': SRC[w][2], 'work': SRC[w][1], 'locus': loc,
                    'page': ('%s.s%d' % (sig, sc)) if sc else '', 'inNote': c['part'] != 't', 'label': lab, 'confidence': conf,
                    'status': 'match' if conf >= 0.5 else 'possible', 'step': 'C', 'passage': t[a[0]:a[1]], 'source': src[b[0]:b[1]],
                    'toUnit': loc, 'reason': ((v.get('reason') or '').strip() + (' The citation names the whole chapter: the row points to its first §.' if head else '')).strip(),
                    'links': [], 'citation': c['raw']})
    st['row'] += 1

# c12 and what it led to, decided by the editor on both texts (2026-12-30). The reader found the point in neither IV.7 nor VII.7.
# "Lib. IV. Cap. 7" is a misprint for Lib. VII. Cap. 4 (De partibus summi imperii, earumque nexu): the last sentence of C4.26
# translates VII.4.11, and the reply to Grotius in C4.27 translates VII.4.14, which follows the cited §§ 9-13 (the numbering of Lund
# 1672 is the same: leaves n940-n944 of archive.org samuelispufendor1672pufe). Tyrrell renders a reading of Lund 1672 that the 1684
# revision dropped (the layer "1684 changes" of the Pufendorf edition, VII.4.14~0). (key, unit, part, work, locus, Tyrrell's first
# and last words, the source's first and last words, label, confidence, step, reason)
EDITOR = [
    ('c12', 'C4.27', 'n0', 'DJN', 'VII.4.9', None, None, 'Proximum est, ut ostendamus', 'regularis forma civitatis plane destruatur.',
     'citation', 0.9, 'C', 'The print reads "Lib. IV. Cap. 7", a misprint for Lib. VII. Cap. 4, De partibus summi imperii (IV.7 is on accession '
     'of property). §§ 9-13 argue that the parts of supreme power cannot be divided without spoiling the regular form of the state, the '
     'point of C4.26-27. The row points to § 9. Claude Sonnet found the point in neither IV.7 nor VII.7; decided by the editor.'),
    ('e1', 'C4.26', 't', 'DJN', 'VII.4.11', 'there is so great a conjunction', 'hold well together', 'tantam esse inter omnes partes',
     'male firmo duntaxat pacto cohærens', 'translation', 0.95, 'E', 'Tyrrell renders the first sentence of § 11 as his own conclusion '
     '("I am so far of their opinion"); the side-note to the next paragraph cites §§ 9-13.'),
    ('e2', 'C4.27', 't', 'DJN', 'VII.4.14', 'if a People yet free should command', 'this Precept or Command signifies nothing',
     'si populus adhuc liber futuro regi', 'præceptum inane erit.', 'translation', 0.95, 'E', 'Tyrrell names Grotius (I.3.9, 17) and replies '
     'to him in Pufendorf\'s words: the Latin "per modum manentis praecepti" and the reply that a standing precept needs a coactive force '
     'the people either keeps or gives up. § 14 follows the §§ 9-13 that his side-note cites.'),
    ('e3', 'C4.27', 't', 'DJN', 'VII.4.14', 'If in the conferring of the royal power', 'contradicts the nature of a Commonwealth',
     'si in ejusdem delatione quid additum sit', 'quod naturæ civitatis repugnat.', 'translation', 0.9, 'E', 'Grotius\'s third way of '
     'dividing sovereignty and Pufendorf\'s reply, sentence by sentence; Tyrrell adds "as I have already laid down".'),
    ('e4', 'C4.27', 't', 'DJN', 'VII.4.14', 'Though compulsion by force of Armes', 'subject to perpetual distempers',
     'Ast coactio per violentiam bellicam', 'atque morbidum constituere.', 'translation', 0.9, 'E', 'The creditor example and the '
     'conclusion, sentence by sentence. "it does not presently follow that there can be no such Government ... for right is not to be '
     'measured" renders the words of Lund 1672 "non statim inferri debere, istud plane non posse dari. Jus quippe", which the 1684 '
     'revision dropped (the Pufendorf edition, layer "1684 changes", VII.4.14~0): Tyrrell read the first edition.'),
]


def span(t, first, last):
    a = t.find(first)
    if a < 0: return None
    b = t.find(last, a)
    return [a, b + len(last)] if b >= 0 else None


for key, uid, part, w, loc, tf, tl, sf, sl, lab, conf, step, reason in EDITOR:
    t = part_text(uid, part); a = [0, len(t)] if tf is None else span(t, tf, tl)
    src = DU[w][loc]['text']; b = span(src, sf, sl)
    assert a and b, (key, a, b)
    sig = SRC[w][3]; sc = scan_of(w, loc, b[0])
    rows[w].append({'unit': uid, 'at': [[part, a[0], a[1]]], 'family': SRC[w][2], 'work': SRC[w][1], 'locus': loc,
                    'page': ('%s.s%d' % (sig, sc)) if sc else '', 'inNote': part != 't', 'label': lab, 'confidence': conf,
                    'status': 'match', 'step': step, 'passage': t[a[0]:a[1]], 'source': src[b[0]:b[1]], 'toUnit': loc,
                    'reason': reason, 'links': [], **({'citation': 'Lib. IV. Cap. 7. §. 9. 10. 11. 12. 13.'} if key == 'c12' else {})})
    st['editor row'] += 1
# Grotius I.3.17 (c08): the words come to Tyrrell through Pufendorf
for r in rows['JBP']:
    if r['locus'] == 'I.3.17' and 'manentis' in r['passage']:
        r['reason'] += (' Tyrrell has the Latin words, and the reply to them, from Pufendorf, De iure naturae et gentium VII.4.14, which '
                        'quotes this place (the Pufendorf pass, step E).')
print(dict(st), {w: len(r) for w, r in rows.items()})
if '--write' in sys.argv:
    for w, rs in rows.items():
        to, work, fam, sig, base = SRC[w]
        rs = sorted(rs, key=lambda r: (order[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': to, 'date': DATE,
             'textLayer': "The collection's edition %s (editions/%s/text.json)." % (to, to),
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, to),
                       'steps': dict({'C': "Tyrrell's citations of a place (book, chapter and §, or book and chapter) in %s, in his text and side-notes, each read "
                                      "against the cited place by Claude Sonnet (tools/transcription/tyr_cite.py, LEAN_CITE_PROMPT_TYR.md); a "
                                      "verdict of no row on a misprinted place decided by the editor on both texts. Tyrrell writes English and "
                                      "quotes neither work at length in Latin: the shared-wording screen (tools/transcription/tyr_reuse.py) found "
                                      "no row." % work.split(' (')[0]},
                                 **({'E': "Translations without a citation of the place, found by the editor (Claude Opus) while deciding a "
                                          "citation, and read sentence by sentence on both texts (tools/transcription/tyr_cite.py, EDITOR)."}
                                    if any(r['step'] == 'E' for r in rs) else {})),
                       'description': "Tyrrell's citations of %s, read against the place. status match: confidence >= 0.5; possible: 0.3-0.5." % work.split(' (')[0]
                                      + (" Tyrrell read the first edition (Lund 1672); the 1684 additions are marked in that edition's layer \u201c1684 changes\u201d." if w == 'DJN' else ''),
                       'sourceLabel': 'source (%s)' % work.split(',')[0]},
             'rows': [dict({'id': base + i}, **r) for i, r in enumerate(rs)]}
        os.makedirs(os.path.join(ROOT, 'editions', ED, 'passes'), exist_ok=True)
        json.dump(P, open(os.path.join(ROOT, 'editions', ED, 'passes', to + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('written')
