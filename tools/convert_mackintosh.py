# Convert the four Mackintosh editions into the collection format (docs/FORMAT.md): Vindiciae Gallicae (3rd ed., London 1791, vg),
# A Letter to the Right Honourable William Pitt (London 1792, lp), A Discourse on the Study of the Law of Nature and Nations (2nd ed.,
# London 1799, with the extracts from the lectures in the Memoirs, ds) and On the State of France in 1815 (Edinburgh Review, sf).
# Usage: python tools/convert_mackintosh.py <key> <data.json> [<variants.json>]
# data.json is built by tools/transcription/mvg_data.py; edition.json by tools/transcription/mvg_edition.py; for ds, variants.json
# (the additions of the third edition, 1800, that Winch quotes) by tools/transcription/mvg_variants.py. Reuse tables come from
# passes (editions/<id>/passes/).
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
_PRI = ('PRI90', 'price-love-of-country-1790', 'Richard Price', 'A Discourse on the Love of our Country',
        'London, 1789; Boston: Edward E. Powars, 1790', '1790', 'en',
        'Evans-TCP N17608: the keyed text of the Boston reprint (CC0), cut by printed page by tools/transcription/mvg_reuse.py; '
        'saved in work/mackintosh/tcp/, not kept in the repository.', 'P')
_LOC = ('LOC90', 'locke-two-treatises-1690', 'John Locke', 'Two Treatises of Government', 'London: Awnsham Churchill, 1690', '1690', 'en',
        'EEBO-TCP A48901: the keyed text (CC0), cut by printed page by tools/transcription/mvg_reuse.py; saved in work/mackintosh/tcp/, '
        'not kept in the repository.', 'L')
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

X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'])
write_text(ED, titles, X.units)
U = {u['id']: u for u in X.units}
inputs = [('data.json', DATA)]

# ---------- the 1800 edition: the additions Winch quotes ----------
lay = [l for l in MAN.get('layers', []) if l['id'] != 'edition-1800']
if KEY == 'ds':
    VARS = sys.argv[3]; inputs.append(('variants.json', VARS))
    V = load(VARS); items = []
    WHAT = {'note': 'The third edition adds a note.', 'passage': 'The third edition adds a passage with two notes.',
            'sentences': 'The third edition adds two sentences.', 'sentence in a note': 'The third edition adds a sentence to the note.'}
    for v in V:
        vid = 'D1800~%s' % v['n']
        it = {'id': vid, 'type': '1800 adds', 'content': '%s (Winch, note %s: “%s”.)' % (WHAT[v['kind']], v['n'], v['lead'])}
        at = X.var_at.get(vid, [])   # the clause before Winch's mark (mvg_data.py marks it)
        uid = next((s['id'] for s in D['sections'] if 'data-v="%s"' % vid in s['html']), None)
        if at and uid:
            it.update({'unit': uid, 'placed': True, 'at': at, 'passage': ' '.join(U[uid]['text'][a:b] for p, a, b in at if p == 't')})
        else:
            it.update({'unit': 'D.1', 'placed': False})
        it['otherPassage'] = v['quoted']
        items.append(it)
    order = {u['id']: i for i, u in enumerate(X.units)}
    items.sort(key=lambda i: (order[i['unit']], i['at'][0][1] if i['placed'] else 0))
    sims = ', '.join('%s %.2f' % (v['n'], v['film']) for v in V)
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'edition-1800', 'kind': 'variants',
          'base': 'London 1799, the second edition', 'other': 'London 1800, the third edition, corrected and enlarged',
          'description': "The notes and passages that the third edition (1800) adds, as Donald Winch quotes them in his notes to the "
                         "Discourse (Liberty Fund 2006), where they stand as \u201comitted in the son\u2019s edition\u201d (the "
                         "Miscellaneous Works, 1846, which follow the second edition). Winch's additions in square brackets, his "
                         "translations and his references are left out; Mackintosh's own short references in these notes are not "
                         "quoted by Winch and are missing. An item stands at the words before Winch's mark. The third edition also "
                         "changes the wording of the second in many places; those changes are not recorded here. Share of the word "
                         "pairs of each quotation found in the OCR of the 1800 film (archive.org "
                         "bim_eighteenth-century_a-discourse-on-the-study_mackintosh-james-sir_1800), by Winch's note number: " + sims + ". "
                         "The Greek of note 23 is Winch's, with his font's letters made regular (tools/transcription/mvg_variants.py).",
          'items': items}, os.path.join(OUT, 'layers', 'edition-1800.json'))
    lay.insert(0, {'id': 'edition-1800', 'file': 'layers/edition-1800.json', 'kind': 'variants', 'label': '1800 edition', 'default': False,
                   'tooltip': "The notes and passages the third edition (1800) adds, as Winch quotes them. Green: the words before the "
                              "addition. The third edition's changes of wording are not recorded.",
                   'tag': '1799', 'otherTag': '1800', 'otherLinkLabel': '', 'otherTitle': 'addition of the third edition (1800)'})
    print('1800 items', len(items), 'placed', sum(1 for i in items if i['placed']), [(i['id'], i['unit']) for i in items])

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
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
fams = [FAMILIES[k] for k in dict.fromkeys(t[8] for t in TEXTS if t[1] in used)]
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
