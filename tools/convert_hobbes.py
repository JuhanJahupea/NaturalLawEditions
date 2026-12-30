# Convert Hobbes's Leviathan (London 1651, the Head edition) into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_hobbes.py <data.json>
# data.json is built from the EEBO-TCP text (A43998) by tools/transcription/hob_data.py, with the collation of
# tools/transcription/hob_qc.py. The corrections layer lists every change to the TCP text. Reuse tables come from passes
# (editions/hobbes-leviathan-1651/passes/); the glosses from tools/transcription/sys_gloss.py merge.
import collections, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'hobbes-leviathan-1651'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
LV = next(l for l in MAN['layers'] if l['kind'] == 'variants')
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer, family): the texts of the reuse passes
    ('HOB84', 'hobbes-humane-nature-1684', 'Thomas Hobbes', 'Humane Nature: or, the Fundamental Elements of Policy',
     'London: printed for Matthew Gilliflower, Henry Rogers, and Tho. Fox, 1684', '1684', 'en',
     'EEBO-TCP A43995 (tools/transcription/hoc_sources.py).', 'H'),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).', 'C'),
    ('SEN', 'seneca-latin', 'Lucius Annaeus Seneca', 'Tragedies, dialogues, De beneficiis, De clementia, Epistulae, Naturales quaestiones', 'Perseus Digital Library; The Latin Library', '1st c. AD', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); the Dialogi and Naturales quaestiones from The Latin Library (tools/transcription/latin_sources.py).', 'C'),
    ('DIG', 'digest-latin', 'Justinian', 'Digesta', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by lex (tools/transcription/justinian_sources.py).', 'C'),
    ('STH', 'aquinas-summa-latin', 'Thomas Aquinas', 'Summa theologiae (I-II qq. 90-97; II-II qq. 1-16, 34-43, 57-60)', 'Corpus Thomisticum: the Leonine text, Rome 1891-1892', '1265-1274', 'la',
     'Corpus Thomisticum (corpusthomisticum.org), the Leonine text keyed by Roberto Busa SJ and revised by Enrique Alarcón, cut by article part (tools/transcription/aquinas_sources.py).', 'C'),
    ('INST', 'institutes-latin', 'Justinian', 'Institutiones', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by paragraph (tools/transcription/justinian_sources.py).', 'C'),
]
# editions of the collection printed before 1651 that a pass names (hob_reuse.py screens them all)
_CAT = {e['id']: e for e in load(os.path.join(ROOT, 'catalogue.json'))['editions']}
_PD = os.path.join(ROOT, 'editions', 'hobbes-leviathan-1651', 'passes')
for _f in sorted(os.listdir(_PD)) if os.path.isdir(_PD) else []:
    _e = _CAT.get(_f[:-5])
    if _e and _e['id'] not in {t[1] for t in TEXTS}:
        TEXTS.append((_e['id'], _e['id'], _e['author'], _e['title'], _e['imprint'], _e['date'], _e['lang'],
                      "The %s edition's transcription (editions/%s/text.json)." % (_e['id'], _e['id']), 'E'))
FAMILIES = {'E': {'key': 'E', 'label': 'Editions of the collection', 'color': '#5b6b2e', 'dark': '#b9cc7e'},
            'H': {'key': 'H', 'label': 'Humane Nature', 'color': '#2e5c8a', 'dark': '#8fb8e3', 'sourceLabel': 'parallel (Humane Nature)'},
            'C': {'key': 'C', 'label': 'Ancient and scholastic', 'color': '#8a3b2e', 'dark': '#e39a8c'}}
EXTRA = {t[1]: {'toLayer': t[7]} for t in TEXTS if t[8] == 'E'}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    if s.get('margin'): rec['margin'] = s['margin']
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec


X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], LV['otherTitle'])
write_text(ED, D['titles'], X.units)
U = {u['id']: u for u in X.units}

# ---------- corrections ----------
TYPES = {'erratum': 'erratum of 1651', 'gap': 'letters from the 1909 reprint', 'stop': 'stop from the 1909 reprint',
         'hyphen': 'hyphen from the 1909 reprint', 'lig': 'ligature', 'fix': 'corrected by hand'}
QCREAD = {'greek': 'Greek', 'gap?': 'letters', 'stop?': 'stop', 'stop-ocr': 'stop', 'lig?': 'ligature', 'word-ocr': 'words',
          'word-freq': 'words', 'space-ocr': 'spacing'}
CONTENT = {'gap': 'Letters the TCP keyers could not read, from the OLL text of the 1909 reprint, which fits the letters they read.',
           'stop': 'A stop the TCP keyers could not read, from the OLL text of the 1909 reprint.',
           'hyphen': 'A compound broken at a line end, which the TCP keyers joined; the hyphen from the 1909 reprint.',
           'lig': 'The TCP text keys the ligature as two letters; the print has it, as the 1909 reprint does.'}
items = []
for v in D['vars']:
    u = U[v['unit']]; at = X.var_at.get(v['id'], [])
    it = {'id': v['id'], 'unit': v['unit']}
    c = v['cls']
    if c == 'erratum':
        it['type'] = TYPES[c]
        it['content'] = 'Errata of the print: %s%s' % (v['erratum'], '' if v.get('sure', True) else ' Placed by its line number; not sure.')
        if not v['new']: it['content'] += ' The words before the deleted word are marked.'
    elif c == 'read':
        kind = QCREAD.get(v['qc'], 'words')
        it['type'] = '%s read from the scan%s' % (kind, '' if v.get('sure', True) else ' (not sure)')
        it['content'] = 'The TCP text and the 1909 reprint (%s) disagree; read on the page images of two copies of the 1651 print by %s%s.%s' % (
            '“%s”' % v['oll'] if v.get('oll') else 'nothing', v.get('by', 'Claude Sonnet'), ', and again by Claude Opus' if v.get('second') else '',
            '' if v.get('sure', True) else ' Not sure.')
        if v['qc'] == 'greek': it['content'] = 'Greek, which the TCP keyers did not key; read on the page images of two copies of the 1651 print by Claude Opus.%s' % ('' if v.get('sure', True) else ' Not sure.')
    elif c == 'whole':
        it['type'] = 'read whole on the scan%s' % ('' if v.get('sure', True) else ' (not sure)')
        it['content'] = {'T1': 'The folded table of chapter 9', 'T2': 'The contents', 'T3': 'The engraved title page'}[v['task']] + \
            ', read whole on the page images of two copies of the 1651 print by Claude Opus against the TCP text, which keys it in fragments or with slips.'
    elif c == 'unfound':
        it['type'] = 'from the 1909 reprint, not found on the scans'
        it['content'] = 'A stop or letters the TCP keyers could not read; neither reader found the place on the page images, so the OLL text of the 1909 reprint stands (or, where it has nothing, nothing).'
    elif c == 'provisional':
        it['type'] = 'from the 1909 reprint, to be read on the scan'
        it['content'] = '%s that the TCP text lacks or could not read, from the OLL text of the 1909 reprint until the page image is read.' % QCREAD.get(v['qc'], 'Words').capitalize()
    else:
        it['type'] = TYPES[c]
        it['content'] = CONTENT.get(c, v.get('note', ''))
    it['otherPassage'] = v['old']
    if at:
        assert len(at) == 1, (v['id'], at)
        it['placed'] = True; it['passage'] = (u['text'] if at[0][0] == 't' else u['notes'][int(at[0][0][1:])]['text'])[at[0][1]:at[0][2]]
        it['at'] = at
    else:
        it['placed'] = False; it['passage'] = v['new']
        if v['part'] != 't': it['content'] += ' In the margin.'
    items.append(it)
assert set(X.var_at) <= {v['id'] for v in D['vars']} and not X.older and not X.whole
cnt = collections.Counter(i['type'] for i in items)
dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'corrections', 'kind': 'variants', 'base': 'London 1651 (the Head edition) as this edition reads it',
      'other': 'the EEBO-TCP keyed text (A43998)',
      'description': "What this edition changes in the EEBO-TCP keyed text of the Head edition (passage: this text; otherPassage: the TCP "
                     "words). type 'erratum of 1651': a correction from the errata leaf of the print, applied. '... read from the scan': "
                     "a place where the TCP text disagrees with the OLL text of the Oxford reprint of 1909 and the OCR of a copy of the "
                     "Head reads with the OLL, or where the keyers marked letters illegible or did not key the Greek; read on the "
                     "archive.org page images by Claude Sonnet, and the unsure ones again by Claude Opus. 'letters', 'stop', 'hyphen "
                     "from the 1909 reprint' and 'ligature': changes by rule where the OLL text fits the letters the keyers read "
                     "(tools/transcription/hob_qc.py). 'from the 1909 reprint, to be read on the scan': the OLL reading, standing "
                     "until the page image is read. Not checked by hand. Counts: %s." % ', '.join('%s %d' % kv for kv in sorted(cnt.items())),
      'items': items}, os.path.join(OUT, 'layers', 'corrections.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
TX = [t for t in TX if load_pass(ED, t['id'])]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
provenance(ED, 'work/hobbes/tcp/A43998.xml (EEBO-TCP) via tools/transcription/hob_data.py', [('data.json', DATA)], script='convert_hobbes')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Hobbes', 'title': MAN['title'],
         'short': MAN['short'], 'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'Hobbes, Leviathan 1651'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
fams = [FAMILIES[k] for k in dict.fromkeys(t[8] for t in TEXTS if t[1] in used)]
if fams: MAN['reuse'] = {'baseTag': 'Hobbes', 'sourceLabel': 'source', 'families': fams}
else: MAN.pop('reuse', None)
lay = [l for l in MAN['layers'] if l['id'] != 'glosses']
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')):
    GL = load(os.path.join(OUT, 'layers', 'glosses.json'))
    if 'where Hutcheson names them' in GL['description']:   # sys_gloss.py names the author by the edition id's prefix; it does not know Hobbes
        GL['description'] = GL['description'].replace('where Hutcheson names them', 'where Hobbes names them')
        with open(os.path.join(OUT, 'layers', 'glosses.json'), 'w', encoding='utf-8') as f: json.dump(GL, f, ensure_ascii=False, separators=(',', ':'))
    # The glosses were placed on the text of their batches; the readers' readings may have moved or changed a passage since. Each is
    # placed again: the same words nearest the old offset, else (Greek read anew) the Greek run nearest it. A passage not found is left out.
    GR = re.compile(r'[Ͱ-Ͽἀ-῿][Ͱ-Ͽἀ-῿̀-ͯ’᾽\'·;:,.\sòóàáèéìíùú]*[Ͱ-Ͽἀ-῿̀-ͯ]|[Ͱ-Ͽἀ-῿]')
    moved = collections.Counter(); keep = []
    for g in GL['items']:
        part, a, b = g['at'][0]; t = U[g['unit']]['text'] if part == 't' else U[g['unit']]['notes'][int(part[1:])]['text']
        if t[a:b] == g['text']: keep.append(g); continue
        hits = [m.start() for m in re.finditer(re.escape(g['text']), t)]
        if hits: a2 = min(hits, key=lambda h: abs(h - a)); g['at'] = [[part, a2, a2 + len(g['text'])]]; moved['moved'] += 1; keep.append(g); continue
        gr = [m for m in GR.finditer(t)] if g['lang'] == 'grc' else []
        if gr:
            m = min(gr, key=lambda m: abs(m.start() - a)); g['text'] = m.group().rstrip(',:;·. ').strip(); g['at'] = [[part, m.start(), m.start() + len(g['text'])]]
            g.pop('note', None)   # the translator's note is on the Greek of the batch (the 1909 reprint's), not on the reading
            moved['Greek read anew'] += 1; keep.append(g); continue
        # a Latin passage the readers changed (a ligature, a letter): the most like stretch of about the same length
        import difflib
        f_ = lambda z: z.lower().replace('æ', 'ae').replace('œ', 'oe'); L = len(g['text']); best = (0, 0, 0)
        for k in range(len(t)):
            if f_(t[k]) != f_(g['text'][0]): continue
            for L2 in range(max(1, L - 3), L + 4):
                r = difflib.SequenceMatcher(None, f_(t[k:k + L2]), f_(g['text']), autojunk=False).ratio()
                if r > best[0]: best = (r, k, L2)
        if best[0] >= 0.85:
            k, L2 = best[1], best[2]; g['text'] = t[k:k + L2]; g['at'] = [[part, k, k + L2]]; moved['Latin read anew'] += 1; keep.append(g); continue
        moved['left out'] += 1; print('gloss left out', g['unit'], g['text'])
    if moved:
        GL['items'] = keep
        with open(os.path.join(OUT, 'layers', 'glosses.json'), 'w', encoding='utf-8') as f: json.dump(GL, f, ensure_ascii=False, separators=(',', ':'))
    print('glosses', len(GL['items']), dict(moved))
    names = [n for c, n in (('la', 'Latin'), ('grc', 'Greek'), ('fr', 'French'), ('he', 'Hebrew')) if any(g['lang'] == c for g in GL['items'])]
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the %s in the text. Dotted underline in the text: hover to read; the list follows each '
                           'paragraph.' % (' and '.join(names) if len(names) < 3 else ', '.join(names[:-1]) + ' and ' + names[-1])})
MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print(ED, 'units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'margins', sum(1 for u in X.units if u.get('margin')), 'para', sum(len(u.get('para', [])) for u in X.units))
print('corrections', len(items), dict(cnt), 'unplaced', sum(1 for i in items if not i['placed']))
print('tables', [(c['to'], c['rows']) for c in cat_reuse])
