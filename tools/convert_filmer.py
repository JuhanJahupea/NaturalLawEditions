# Convert Filmer's Patriarcha (London: Walter Davis, 1680) into the collection format (docs/FORMAT.md).
# Usage: python3 tools/convert_filmer.py <data.json>
# data.json and work/filmer/corrections.json are built by tools/transcription/fil_data.py from the EEBO-TCP keyed text A41308;
# edition.json by tools/transcription/fil_edition.py. Optional inputs, each made into a layer when present:
#   work/filmer/e1685/changes1685.json   the edition of 1685 against this text (tools/transcription/fil_1685.py merge)
#   editions/<id>/layers/glosses.json   written by tools/transcription/fil_gloss.py merge
# Reuse tables come from passes (editions/<id>/passes/<text id>.json; tools/transcription/fil_reuse.py, fil_cite.py); the divergences
# layer from the divergence passes (passes/divergences-<text id>.json; fil_cite.py merge).
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, provenance, update_catalogue, write_tables, write_text
import source_dating

DATA = sys.argv[1]
ED = 'filmer-patriarcha-1680'
OUT = os.path.join(ROOT, 'editions', ED)
WORK = os.path.join(ROOT, 'work', 'filmer')
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
# (siglum, text id, author, title, imprint, date, lang, layer, family)
TEXTS = [
    ('FT79', 'filmer-tracts-1679', 'Sir Robert Filmer', 'The Free-holders Grand Inquest ... with Observations upon Forms of Government',
     'London, 1679', '1679', 'en', 'The source text texts/filmer-tracts-1679/ (EEBO-TCP A41303, gaps filled from A41307).', 'F'),
    ('BEL20', 'bellarmine-de-laicis-1620', 'Robert Bellarmine', 'De laicis sive saecularibus', 'Paris: Pierre Billaine, 1620', '1620',
     'la', '', 'B'),
    ('SUA12', 'suarez-de-legibus-1612', 'Francisco Suárez', 'De legibus ac Deo legislatore', 'Coimbra: Diogo Gomes de Loureiro, 1612',
     '1612', 'la', '', 'S'),
    ('SUA13', 'suarez-defensio-fidei-1613', 'Francisco Suárez', 'Defensio fidei catholicae', 'Coimbra: Diogo Gomes de Loureiro, 1613',
     '1613', 'la', '', 'S'),
    ('GRO46', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De jure belli ac pacis', 'Amsterdam: Blaeu, 1646', '1646', 'la', '', 'G'),
]
FAMILIES = {'F': {'key': 'F', 'label': 'Filmer, other tracts', 'color': '#6a4c93', 'dark': '#c2a8e8', 'sourceLabel': 'Filmer'},
            'B': {'key': 'B', 'label': 'Bellarmine', 'color': '#8a3b2e', 'dark': '#e39a8c', 'sourceLabel': 'source (Bellarmine)'},
            'S': {'key': 'S', 'label': 'Suárez', 'color': '#2f6b4f', 'dark': '#7cc4a0', 'sourceLabel': 'source (Suárez)'},
            'G': {'key': 'G', 'label': 'Grotius', 'color': '#2c4f86', 'dark': '#8fb0ea', 'sourceLabel': 'source (Grotius)'}}
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS
         if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}
titles = {k: html.unescape(re.sub(r'<[^>]+>', '', v)).strip() for k, v in D['titles'].items()}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    if s.get('margin'): rec['margin'] = s['margin']
    return rec


_c85 = os.path.join(WORK, 'e1685', 'changes1685.json')
X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], load(_c85)['title'] if os.path.exists(_c85) else None)
write_text(ED, titles, X.units)
U = {u['id']: u for u in X.units}
inputs = [('data.json', DATA)]
lay = [l for l in MAN.get('layers', []) if l['id'] not in ('corrections', 'edition-1685', 'divergences', 'glosses')]

# ---------- corrections: what the edition changes in the keyed text ----------
cp = os.path.join(WORK, 'corrections.json')
C = load(cp); inputs.append(('corrections.json', cp)); items = []
c85 = os.path.join(WORK, 'e1685', 'changes1685.json'); C85 = load(c85) if os.path.exists(c85) else None
assert set(X.var_at) <= {c['id'] for c in C['items']} | set(C85['ids'] if C85 else []), sorted(X.var_at)
for c in C['items']:
    u = U[c['unit']]; t = u['text'] if c['part'] == 't' else u['notes'][int(c['part'][1:])]['text']
    at = X.var_at[c['id']]   # marked in data.json (span v73)
    assert len(at) == 1 and at[0][0] == c['part'] and t[at[0][1]:at[0][2]] == c['passage'], (c['id'], at)
    items.append({'id': c['id'], 'unit': c['unit'], 'type': c['type'], 'content': c['content'], 'placed': True,
                  'otherPassage': c['otherPassage'], 'passage': c['passage'], 'at': at})
ty = collections.Counter(i['type'] for i in items)
dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'corrections', 'kind': 'variants', 'base': 'London 1680 as this edition reads it',
      'other': 'the EEBO-TCP keyed text (A41308)',
      'description': "What this edition changes in the EEBO-TCP keyed text of the 1680 print (A41308). type 'erratum of 1680': the "
                     "one entry of the list of errata printed with the book, applied (otherPassage: the word as printed). type "
                     "'Greek read from the scan': the Greek the TCP keyers left out, read on the archive.org scan of the EEBO "
                     "microfilm, ligatures and abbreviations expanded, accents as printed. type 'keying slip corrected': a word "
                     "the keyers misread, where the independent keying of the same sheets (A41310), the OCR of the film or the "
                     "Online Library of Liberty text disagreed and the page image confirms the print (tools/transcription/fil_qc.py). "
                     "Counts: %s." % ', '.join('%s %d' % (k, v) for k, v in sorted(ty.items())),
      'items': items}, os.path.join(OUT, 'layers', 'corrections.json'))
lay.append({'id': 'corrections', 'file': 'layers/corrections.json', 'kind': 'variants', 'label': 'Corrections', 'default': False,
            'tooltip': 'What this text changes in the EEBO-TCP keyed text: the erratum of 1680, applied, the Greek read from the scan, '
                       'and the keyers\u2019 slips corrected on the page images. Green: the words concerned.',
            'tag': '1680', 'otherTag': 'TCP', 'otherLinkLabel': '', 'otherTitle': 'TCP reading'})

# ---------- the edition of 1685 ----------
if C85:
    inputs.append(('changes1685.json', c85)); items = []
    for v in C85['items']:
        u = U[v['unit']]; t = u['text']
        at = X.var_at.get(v['id'], []); old = X.older.get(v['id'], [])
        assert at == ([['t', t.index(v['before'] + v['passage']) + len(v['before']),
                        t.index(v['before'] + v['passage']) + len(v['before']) + len(v['passage'])]] if v['passage'] else []), (v['id'], at)
        assert [o[2] for o in old] == ([v['reading']] if v.get('reading') else []), (v['id'], old)
        it = {'id': v['id'], 'unit': v['unit'], 'type': v['type'], 'content': v['content'], 'placed': True, 'passage': v['passage']}
        if at: it['at'] = at
        if old: it['otherReadings'] = old
        it.update({'otherPages': v['otherPages'], 'otherLink': v['otherLink']})
        items.append(it)
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'edition-1685', 'kind': 'variants', 'base': 'London 1680 (Walter Davis)',
          'other': C85['other'], 'description': C85['description'], 'items': items},
         os.path.join(OUT, 'layers', 'edition-1685.json'))
    lay.insert(0, {'id': 'edition-1685', 'file': 'layers/edition-1685.json', 'kind': 'variants', 'label': '1685 edition',
                   'default': False,
                   'tooltip': "Edmund Bohun's edition (London 1685), \u201ccorrected according to the Original Manuscript\u201d, against "
                              "this text: its changes of wording and the passages and notes it adds, read on the page images. Red: 1680 "
                              "words that 1685 drops or changes. Underlined: the 1685 words.",
                   'tag': '1685', 'otherTag': '1685', 'baseTag': '1680', 'otherLinkLabel': '1685 page', 'otherTitle': C85['title'],
                   'otherLater': True})
    print('1685 items', len(items), dict(collections.Counter(i['type'] for i in items)))

# ---------- divergences ----------
div, div_sources = [], []
for t in TEXTS:
    f = os.path.join(OUT, 'passes', 'divergences-%s.json' % t[1])
    if os.path.exists(f): P = load(f); div += P['items']; div_sources.append(P['source'])
dfile = os.path.join(OUT, 'layers', 'divergences.json')
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where Filmer answers a passage of his source and answers its question differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 Filmer rejects the thesis or argues the contrary, 2 he turns the passage "
                         "to another end or answers part of it, 1 a difference of emphasis or scope. Machine judgements, not checked by hand."
                         % '; '.join(div_sources),
          'items': div}, dfile)
elif os.path.exists(dfile): os.remove(dfile)
print('divergences', len(div))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
for c in cat_reuse:
    f = os.path.join(ROOT, c['path']); T = load(f)
    if source_dating.apply(T): dump(T, f)
provenance(ED, 'work/filmer/tcp/A41308/A41308.xml (EEBO-TCP A41308) via tools/transcription/fil_data.py', inputs,
           script='convert_filmer')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Filmer', 'title': MAN['title'],
         'short': MAN['short'], 'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'Filmer, Patriarcha 1680'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
fams = [FAMILIES[k] for k in dict.fromkeys(t[8] for t in TEXTS if t[1] in used)]
if fams: MAN['reuse'] = {'baseTag': 'Filmer', 'sourceLabel': 'source', 'families': fams}
else: MAN.pop('reuse', None)
if os.path.exists(os.path.join(OUT, 'layers', 'divergences.json')):
    lay.append({'id': 'divergences', 'file': 'layers/divergences.json', 'kind': 'comments', 'label': 'Divergences', 'default': True,
                'tooltip': 'Places where Bellarmine or Suárez answer a question of Patriarcha and Filmer answers it differently. '
                           'Shown as notes under the section.',
                'chip': '\u2260', 'chipTitle': 'Filmer answers this differently from his source', 'sourceTag': 'Source', 'baseTag': 'Filmer',
                'family': 'B'})
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')):
    GL = load(os.path.join(OUT, 'layers', 'glosses.json'))
    names = [n for c, n in (('la', 'Latin'), ('grc', 'Greek'), ('fr', 'French')) if any(g['lang'] == c for g in GL['items'])]
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the %s in the text. Dotted underline in the text: hover to read; the list follows '
                           'each section.' % (' and '.join(names) if len(names) < 3 else ', '.join(names[:-1]) + ' and ' + names[-1])})
MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print(ED, 'units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units), 'corrections', len(C['items']))
print('tables', [(c['to'], c['rows']) for c in cat_reuse])
