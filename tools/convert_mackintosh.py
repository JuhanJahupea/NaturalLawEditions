# Convert the four Mackintosh editions into the collection format (docs/FORMAT.md): Vindiciae Gallicae (3rd ed., London 1791, vg),
# A Letter to the Right Honourable William Pitt (London 1792, lp), A Discourse on the Study of the Law of Nature and Nations (2nd ed.,
# London 1799, with the extracts from the lectures in the Memoirs, ds) and On the State of France in 1815 (Edinburgh Review, sf).
# Usage: python tools/convert_mackintosh.py <key> <data.json> [<changes1800.json>]
# data.json is built by tools/transcription/mvg_data.py; edition.json by tools/transcription/mvg_edition.py; for ds, changes1800.json
# (the third edition, 1800, against the second: its changes of wording and its additions, read on the page images) by
# tools/transcription/mvg_1800.py, which mvg_data.py marks in data.json. Reuse tables come from passes (editions/<id>/passes/).
import collections, html, json, os, re, sys, unicodedata
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
import source_dating

KEY, DATA = sys.argv[1], sys.argv[2]
ED = {'vg': 'mackintosh-vindiciae-1791', 'lp': 'mackintosh-letter-pitt-1792', 'ds': 'mackintosh-discourse-1799',
      'sf': 'mackintosh-state-of-france-1815'}[KEY]
MENU = {'vg': 'Mackintosh, Vindiciae Gallicae 1791', 'lp': 'Mackintosh, Letter to William Pitt 1792',
        'ds': 'Mackintosh, Discourse on the Law of Nature and Nations 1799', 'sf': 'Mackintosh, On the State of France 1815'}[KEY]
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
# (siglum, text id, author, title, imprint, date, lang, layer, family): the texts the reuse passes found (tools/transcription/mvg_reuse.py)
_BUR = ('BUR90', 'burke-reflections-1790', 'Edmund Burke', 'Reflections on the Revolution in France', 'London: J. Dodsley, 1790', '1790', 'en',
        'ECCO-TCP K043880.000: the keyed text of the British Library copy (CC0), cut by printed page by tools/transcription/mvg_reuse.py; '
        'saved in work/mackintosh/tcp/, not kept in the repository.', 'B')
_PRI = ('PRI89', 'price-love-of-country-1789', 'Richard Price', 'A Discourse on the Love of our Country',
        'London: George Stafford for T. Cadell, 1789', '1789', 'en',
        'The ECCO film of the first edition on archive.org (bim_eighteenth-century_a-discourse-on-the-love-_price-richard-dd_1789): the '
        'passages of the rows read on the page image. The screen ran on the keyed text of the Boston reprint of 1790 (Evans-TCP N17608, '
        'CC0), saved in work/mackintosh/tcp/ (tools/transcription/mvg_reuse.py), not kept in the repository.', 'P')
# Locke: read against the keyed text of 1690 (EEBO-TCP A48901), repointed to the edition of 1764 by tools/transcription/lok_reuse.py
_LOC = ('LOC64', 'locke-two-treatises-1764', 'John Locke', 'Two Treatises of Government', 'London: A. Millar and others, 1764', '1764', 'en',
        'The locke-two-treatises-1764 edition of this collection.', 'L')
_CIC = ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library',
        '1st c. BC', 'la', 'Perseus Digital Library (PerseusDL/canonical-latinLit, TEI, CC BY-SA 4.0); De legibus from The Latin Library. Fetched and cut '
        'into sections by tools/transcription/latin_sources.py; not kept in the repository.', 'C')
_DIG = ('DIG', 'digest-latin', 'Justinian', 'Digesta', 'The Latin Library', '533', 'la',
        'The Latin Library (thelatinlibrary.com/justinian.html): the Digest, cut by lex by tools/transcription/justinian_sources.py; not kept in the repository.', 'R')
_MON = ('MON49', 'montesquieu-esprit-des-loix-1749', 'Montesquieu', "De l'esprit des loix", 'Genève: Barrillot, 1749', '1749', 'fr',
        'archive.org OCR (bub_gb_qq8hNilO1RkC). Stands in for 1748.', 'M')
_MLP = ('MLP92', 'mackintosh-letter-pitt-1792', 'James Mackintosh', 'A Letter to the Right Honourable William Pitt', 'London: T. Gillet for H. D. Symonds, 1792',
        '1792', 'en', 'The mackintosh-letter-pitt-1792 edition of this collection.', 'K')
_MVG = ('MVG91', 'mackintosh-vindiciae-1791', 'James Mackintosh', 'Vindiciae Gallicae', 'London: G. G. J. and J. Robinson, 1791. 3rd ed.',
        '1791', 'en', 'The mackintosh-vindiciae-1791 edition of this collection.', 'K')
TEXTS = {'vg': [_BUR, _PRI, _MLP], 'lp': [_LOC, _MVG], 'ds': [_CIC, _DIG, _MON, _BUR], 'sf': []}[KEY]
FAMILIES = {'B': {'key': 'B', 'label': 'Burke', 'color': '#8a3b2e', 'dark': '#e39a8c', 'sourceLabel': 'source (Burke)'},
            'P': {'key': 'P', 'label': 'Price', 'color': '#2f6b4f', 'dark': '#7cc4a0', 'sourceLabel': 'source (Price)'},
            'L': {'key': 'L', 'label': 'Locke', 'color': '#2c4f86', 'dark': '#8fb0ea', 'sourceLabel': 'source (Locke)'},
            'C': {'key': 'C', 'label': 'Cicero', 'color': '#8a3b2e', 'dark': '#e39a8c'},
            'R': {'key': 'R', 'label': 'Roman law', 'color': '#7a5c1e', 'dark': '#d9b872', 'sourceLabel': 'source (Justinian)'},
            'M': {'key': 'M', 'label': 'Montesquieu', 'color': '#2c4f86', 'dark': '#8fb0ea', 'sourceLabel': 'source (Montesquieu)'},
            'K': {'key': 'K', 'label': 'Mackintosh', 'color': '#6a4c93', 'dark': '#c2a8e8', 'sourceLabel': 'Mackintosh'}}
if KEY == 'ds': FAMILIES['B'] = dict(FAMILIES['B'], color='#2f6b4f', dark='#7cc4a0')   # Cicero has the red
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS
         if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}


def title(v):
    v = re.sub(r'-\n', '', v); v = re.sub(r'\s*\n\s*', ' ', v)
    return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()
titles = {k: title(v) for k, v in D['titles'].items()}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    if s.get('margin'): rec['margin'] = s['margin']
    return rec

C1800 = load(sys.argv[3]) if KEY == 'ds' else None
# the Vindiciae's changes layer (the 1st and 2nd editions) is written by tools/transcription/mvg_vg12.py write, with its marks in data.json
VG12 = os.path.join(OUT, 'layers', 'changes-1791-1st-2nd.json')
VG12_TITLE = 'reading of the 1st or 2nd edition (the card names the print)'   # as mvg_vg12.OLD_TITLE
L12 = load(VG12) if KEY == 'vg' and os.path.exists(VG12) else None
# the layer "1846 edition" of ds and sf (the Miscellaneous Works, 1846) is written by tools/transcription/mkw_1846.py write, with its
# marks in data.json; its d58 spans carry its own title, read here as the other layer's for the split. For ds, the third argument
# is then work/mackintosh/w1846/ds_changes1800.json (the 1800 items as mkw_1846.py leaves them).
L46F = os.path.join(OUT, 'layers', 'edition-1846.json'); T46 = '1846 reading'   # as mkw_1846.TITLE
L46 = load(L46F) if KEY in ('ds', 'sf') and os.path.exists(L46F) else None
SEC = D['sections']; ids46 = set()
if L46:
    ids46 = {it['id'] for it in L46['items']}; SEC = json.loads(json.dumps(SEC))
    for s in SEC:
        for o in [s] + s['notes']:
            for m in re.finditer(r'<span class="d58" data-v="([^"]*)" title="([^"]*)"', o['html']):
                assert (m.group(2) == T46) == (m.group(1) in ids46), m.group(0)
            if C1800: o['html'] = o['html'].replace('title="%s"' % T46, 'title="%s"' % C1800['title'])
X = Split(SEC, unit_head, MAN['viewer']['pageBreak'], C1800['title'] if C1800 else (VG12_TITLE if L12 else (T46 if L46 else None)))
chars = lambda segs: sorted((p, q) for p, a, b in segs for q in range(a, b))
cover46 = collections.defaultdict(set)   # where both layers mark the same words the viewer shows the later layer's mark (1846)
for it in (L46['items'] if L46 else []):
    for p, a, b in it.get('at', []): cover46[(it['unit'], p)].update(range(a, b))
write_text(ED, titles, X.units)
U = {u['id']: u for u in X.units}
inputs = [('data.json', DATA)]

# ---------- the 1800 edition: its changes of wording and its additions ----------
lay = [l for l in MAN.get('layers', []) if l['id'] != 'edition-1800']
if KEY == 'ds':
    inputs.append(('changes1800.json', sys.argv[3])); items = []
    ids = {it['id'] for it in C1800['items']} | ids46
    assert set(X.var_at) <= ids and set(X.older) <= ids and not X.whole, (set(X.var_at) | set(X.older)) - ids
    for v in C1800['items']:
        u = U[v['unit']]; t = u['text'] if v['part'] == 't' else u['notes'][int(v['part'][1:])]['text']
        full = [[v['part']] + v['at']] if v['at'] else []; old = X.older.get(v['id'], [])
        at = X.var_at.get(v['id'], [])
        assert chars(at) == [c for c in chars(full) if c[1] not in cover46[(v['unit'], c[0])]], (v['id'], at)
        at = full
        assert old == ([[v['part'], v['pos'], v['reading']]] if v['reading'] is not None else []), (v['id'], old)
        it = {'id': v['id'], 'unit': v['unit'], 'type': v['type'], 'content': v['content'], 'placed': True,
              'passage': ' '.join(t[a:b] for p, a, b in at)}
        if at: it['at'] = at
        if v['otherPassage']: it['otherPassage'] = v['otherPassage']
        if old: it['otherReadings'] = old
        it.update({'otherPages': v['otherPages'], 'otherLink': v['otherLink']})
        items.append(it)
    n = C1800['counts']; ty = collections.Counter(i['type'] for i in items)
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'edition-1800', 'kind': 'variants',
          'base': 'London 1799, the second edition',
          'other': 'London 1800, the third edition, corrected and enlarged (the ECCO film, archive.org %s)' % C1800['film'],
          'description': "The third edition (London 1800, “corrected and enlarged”) against this text, the second (1799): its changes "
                         "of wording, and the notes and passages it adds, read on the page images of the ECCO film (archive.org %s). "
                         "Liberty Fund prints the text of the Miscellaneous Works (1846), which follows the second edition; Donald "
                         "Winch's notes quote the additions of 1800 as omitted there. Every page of 1800 was read against the 1799 text "
                         "by Claude Sonnet. Each change was then confirmed where both OCRs of the film (archive.org's and Tesseract's) "
                         "read the 1800 words at its place (%d), or else checked by Claude Opus on a crop of its lines (%d); each "
                         "addition was checked by Claude Opus on its pages. at: the 1799 words; otherReadings: the 1800 words, after "
                         "the 1799 words they replace or at the place of an addition; a note at its mark, as “(note: …)”, and "
                         "Mackintosh's notes inside an addition at their marks. Changes no more than two words apart are one item, "
                         "and changes up to six words apart when both have ten words or more: %d changes in %d items (%d changed, %d "
                         "added, %d dropped), and %d additions (%d notes, %d passages). Not listed: spelling, punctuation, capitals, "
                         "italics and paragraphs, and a misprint of 1800 that leaves the wording as it was (“scarce to to be "
                         "perceived”, p. 55). The 1800 words are given as printed, misprints included (“habits aud sentiments”, p. 36), "
                         "and the Greek of the note on Aristotle (p. 59) with the print's accents and breathings. "
                         "tools/transcription/mvg_ds1800.py, mvg_1800.py." % (
                             C1800['film'], n['confirmed by both OCRs'], n['checked by Claude Opus'], n['changes kept'],
                             sum(ty[k] for k in ('changed in 1800', 'added in 1800', 'dropped in 1800')), ty['changed in 1800'],
                             ty['added in 1800'], ty['dropped in 1800'], n['additions'], ty['note added in 1800'], ty['passage added in 1800'])
                         + ((' ' + n['note']) if n.get('note') else ''),
          'items': items}, os.path.join(OUT, 'layers', 'edition-1800.json'))
    lay.insert(0, {'id': 'edition-1800', 'file': 'layers/edition-1800.json', 'kind': 'variants', 'label': '1800 edition', 'default': False,
                   'tooltip': "The third edition (1800) against this text (1799): its changes of wording, and the notes and passages it "
                              "adds, read on the page images. Red: 1799 words that 1800 drops or changes. Underlined: the 1800 words.",
                   'tag': '1800', 'otherTag': '1800', 'baseTag': '1799', 'otherLinkLabel': '1800 page', 'otherTitle': C1800['title'],
                   'otherLater': True})
    print('1800 items', len(items), dict(ty))

# ---------- the Vindiciae: the changes of the 1st and 2nd editions (layer written by mvg_vg12.py; its marks are read back here) ----------
lay = [l for l in lay if l['id'] != 'changes-1791-1st-2nd']
if L12:
    inputs.append(('changes-1791-1st-2nd.json', VG12))
    ids = {it['id'] for it in L12['items']}
    assert set(X.var_at) <= ids and set(X.older) <= ids and not X.whole, (set(X.var_at) | set(X.older)) - ids
    for it in L12['items']:
        assert X.var_at.get(it['id'], []) == it.get('at', []), (it['id'], X.var_at.get(it['id']), it.get('at'))
        assert X.older.get(it['id'], []) == it.get('otherReadings', []), (it['id'], X.older.get(it['id']), it.get('otherReadings'))
    lay.insert(0, {'id': 'changes-1791-1st-2nd', 'file': 'layers/changes-1791-1st-2nd.json', 'kind': 'variants',
                   'label': '1st and 2nd editions', 'default': False,
                   'tooltip': 'The readings of the first edition (April 1791) and the second (July 1791), read on the page images, and '
                              'the passages the third (August 1791) adds. Green: the words of the third that the 1st or the 2nd has '
                              'otherwise or has not; struck through: words of the 1st or the 2nd that the third drops. The card names the print.',
                   'tag': '3rd ed.', 'otherTag': '1st/2nd ed.', 'otherLinkLabel': 'page of the earlier print', 'otherTitle': VG12_TITLE})
    print('1st/2nd items', len(L12['items']))

# ---------- the Miscellaneous Works (1846): the son's text against ds and sf (layer written by mkw_1846.py; its marks are read back here) ----------
lay = [l for l in lay if l['id'] != 'edition-1846']
if L46:
    inputs.append(('edition-1846.json', L46F))
    if not C1800: assert set(X.var_at) <= ids46 and set(X.older) <= ids46 and not X.whole, (set(X.var_at) | set(X.older)) - ids46
    for it in L46['items']:
        assert chars(X.var_at.get(it['id'], [])) == chars(it.get('at', [])), (it['id'], X.var_at.get(it['id']), it.get('at'))
        assert X.older.get(it['id'], []) == it.get('otherReadings', []), (it['id'], X.older.get(it['id']), it.get('otherReadings'))
    k = next((i + 1 for i, l in enumerate(lay) if l['id'] == 'edition-1800'), 0)
    lay.insert(k, {'id': 'edition-1846', 'file': 'layers/edition-1846.json', 'kind': 'variants', 'label': '1846 Works', 'default': False,
                   'tooltip': "The Miscellaneous Works (1846), edited by Mackintosh's son, against this text: the son's changes of wording, "
                              "the references he moves into notes and the passages he leaves out. Red: words of this text that 1846 drops "
                              "or changes. Underlined: the 1846 words.",
                   'tag': '1846', 'otherTag': '1846', 'baseTag': {'ds': '1799', 'sf': '1815'}[KEY], 'otherLinkLabel': '1846 page',
                   'otherTitle': T46, 'otherLater': True})
    print('1846 items', len(L46['items']), dict(collections.Counter(i['type'] for i in L46['items'])))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription')); import cg_tables
TX, EXTRA = cg_tables.texts(ED, TX, EXTRA)   # the texts that only the citation rows name (passes/additions.json, step CG)
cat_reuse, replaced = write_tables(ED, {}, TX, {}, cg_tables.DESCRIPTION, EXTRA)   # the description of a table with no pass: the citation rows
for c in cat_reuse:   # the `dating` header of a table whose source is dated after the edition (tools/source_dating.py)
    f = os.path.join(ROOT, c['path']); T = load(f)
    if source_dating.apply(T): dump(T, f)
provenance(ED, 'work/mackintosh/oll/Mackintosh_1301.xml (OLL title 1665) via tools/transcription/mvg_data.py %s' % KEY, inputs,
           script='convert_mackintosh')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Mackintosh', 'title': MAN['title'],
         'short': MAN['short'], 'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': MENU}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
fams = cg_tables.families(ED, [FAMILIES[k] for k in dict.fromkeys(t[8] for t in TEXTS if t[1] in used)])   # and the families of the citation rows
if fams: MAN['reuse'] = {'baseTag': 'Mackintosh', 'sourceLabel': 'source', 'families': fams}
else: MAN.pop('reuse', None)
lay = [l for l in lay if l['id'] != 'glosses']
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')):   # written by sys_gloss.py merge, checked by mvg_gloss_check.py
    GL = load(os.path.join(OUT, 'layers', 'glosses.json'))
    names = [n for c, n in (('la', 'Latin'), ('fr', 'French'), ('grc', 'Greek')) if any(g['lang'] == c for g in GL['items'])]
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the %s in the text and the notes. Dotted underline in the text: hover to read; '
                           'the list follows each section.' % (' and '.join(names) if len(names) < 3 else ', '.join(names[:-1]) + ' and ' + names[-1])})
MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print(ED, 'units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units))
print('tables', [(c['to'], c['rows']) for c in cat_reuse])
