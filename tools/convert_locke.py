# Convert Locke, Two Treatises of Government (London 1764, Hollis's edition) into the collection format (docs/FORMAT.md).
# Usage: python3 tools/convert_locke.py [<data.json>]
# data.json is built by tools/transcription/lok_data.py from the Online Library of Liberty XML (title 222) and marked with the
# readings of 1690 by tools/transcription/lok_1690.py write (work/locke/collation.json); edition.json by
# tools/transcription/lok_edition.py. Layers: the changes of 1690 (layers/editions.json), the translations of the Latin, Greek and
# Hebrew (layers/glosses.json, written by tools/transcription/sys_gloss.py merge), the divergences from Filmer
# (layers/divergences.json, from passes/divergences-<text>.json). Reuse tables come from passes (editions/<id>/passes/).
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
import kames_collation

ED = 'locke-two-treatises-1764'
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'work', 'locke', 'data.json')
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(DATA)
OLD = 'reading of 1690'
# (siglum, text id, author, title, imprint, date, lang, layer, family): the texts the reuse passes name
# (tools/transcription/lok_reuse.py)
_FIL = ('FIL80', 'filmer-patriarcha-1680', 'Robert Filmer', 'Patriarcha: or the Natural Power of Kings', 'London: Walter Davis, 1680',
        '1680', 'en', 'The filmer-patriarcha-1680 edition of this collection.', 'F')
_HOO = ('HOO88', 'hooker-laws-1888', 'Richard Hooker', 'Of the Laws of Ecclesiastical Polity, Books I and III',
        'The Works of Richard Hooker, ed. John Keble, 7th ed. revised by R. W. Church and F. Paget, vol. 1 (Oxford: Clarendon Press, 1888)',
        '1594', 'en', "The Online Library of Liberty XML of Keble's edition (OLL title 921, Hooker_0172-01.xml): Book I and Book III, cut "
        "by chapter and section by tools/transcription/lok_hooker.py; saved in work/locke/hooker/, not kept in the repository. Keble's "
        "notes, his marginal summaries and his bracketed additions are left out. The sections Locke quotes: texts/hooker-laws-1888/.", 'H')
_FT79 = ('FT79', 'filmer-tracts-1679', 'Sir Robert Filmer', 'The Free-holders Grand Inquest ... with Observations upon Forms of Government',
         'London, 1679', '1679', 'en', 'The source text texts/filmer-tracts-1679/ (EEBO-TCP A41303, gaps filled from A41307).', 'T')
_GRO = ('GRO46', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De iure belli ac pacis libri tres', 'Amstelaedami [Amsterdam]: Ioannes Blaeu, 1646',
        '1646', 'la', 'The grotius-de-jure-belli-1646 edition of this collection.', 'G')
TEXTS = [_FIL, _FT79, _HOO, _GRO]
FAMILIES = {'F': {'key': 'F', 'label': 'Filmer', 'color': '#8a3b2e', 'dark': '#e39a8c', 'sourceLabel': 'source (Filmer)'},
            'T': {'key': 'T', 'label': 'Filmer, other tracts', 'color': '#6a4c93', 'dark': '#c2a8e8', 'sourceLabel': 'source (Filmer)'},
            'G': {'key': 'G', 'label': 'Grotius', 'color': '#2c4f86', 'dark': '#8fb0ea', 'sourceLabel': 'source (Grotius)'},
            'H': {'key': 'H', 'label': 'Hooker', 'color': '#2f6b4f', 'dark': '#7cc4a0', 'sourceLabel': 'source (Hooker)'}}
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS
         if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}


def title(v): return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()
titles = {k: title(v) for k, v in D['titles'].items()}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec


X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], OLD)
write_text(ED, titles, X.units)
U = {u['id']: u for u in X.units}
inputs = [('data.json', DATA)]

# ---------- the changes: the readings of 1690 ----------
lay = [l for l in MAN.get('layers', []) if l['id'] not in ('editions', 'glosses', 'divergences')]
items, C = kames_collation.collation(X, DATA, 'c90')
kames_collation.editor_ids(X, [], 'c90')
if items:
    inputs.append(('collation.json', os.path.join(os.path.dirname(os.path.abspath(DATA)), 'collation.json')))
    n = C['counts']; ty = collections.Counter(i['type'] for i in items)
    def cnt(word): return sum(v for k, v in ty.items() if k.startswith(word + ' '))
    def when(y): return sum(v for k, v in ty.items() if k.endswith(' ' + y))
    for it in items: it.pop('dating', None); it.pop('leaves', None); it.pop('doubt', None)
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'editions', 'kind': 'variants',
          'base': 'London 1764, Hollis\'s edition, from the copy Locke corrected (Christ\'s College, Cambridge)',
          'other': 'London 1690, the first edition (EEBO-TCP A48901); dated by the OCR of 1694, 1698 and 1713',
          'description': "The readings of the first edition (London: Awnsham Churchill, 1690) against this text: a collation of the keyed "
                         "text of EEBO-TCP A48901 with the 1764 text, unit by unit (tools/transcription/lok_1690.py, on the method of "
                         "kames_collate.py). Every passage where 1690 has other words (changed), more words (dropped: struck through at their "
                         "place; a passage of more than 40 words is listed under its unit, placed: false) or fewer (added): %d items, %d "
                         "changed, %d added, %d dropped, %d notes and %d chapter titles. Not listed: differences of spelling, capitals, stops, "
                         "italics and word division, the abbreviations of 1690 (A— for Author, O. for Observations, Sr. Robt.), roman and "
                         "arabic numerals in references (%d places), and words the keyers could not read (%d). type says when the change came "
                         "as far as the OCR of the editions between tells (archive.org films: 1694 and 1698, EEBO; 1713, ECCO): in 1694 (%d); "
                         "in 1698 or by 1698 (1698 reads as 1764, %d); by 1713 (1713 reads as 1764, 1698 not decided, %d); after 1698 "
                         "(1698 reads as 1690, %d): Locke's later corrections, in the copy behind 1713, in the Christ's College copy behind "
                         "1764, or both; in 1764 (1698 and 1713 read as 1690, %d); after 1690 (the OCR does not decide, %d). The OCR of 1694 "
                         "is poor on many pages: its verdicts count only where it reads half a unit's words or more. content names the page "
                         "of 1690; otherLink opens it on the EEBO film. A sample of the items and the doubtful places were read on the page "
                         "images (provenance/PLAN.md)." % (
                             len(items), cnt('changed'), cnt('added'), cnt('dropped'), cnt('note added') + cnt('note dropped'),
                             cnt('title changed'), n.get('spelling', 0), n.get('gap', 0), when('1694'), when('1698'), when('1713'),
                             ty.get('changed after 1698', 0) + ty.get('added after 1698', 0) + ty.get('dropped after 1698', 0),
                             when('1764'), when('1690')),
          'items': items}, os.path.join(OUT, 'layers', 'editions.json'))
    lay.insert(0, {'id': 'editions', 'file': 'layers/editions.json', 'kind': 'variants', 'label': '1690 edition', 'default': False,
                   'tooltip': "The readings of the first edition (1690) where this text (1764) differs, dated by the editions of 1694, 1698 "
                              "and 1713. Green: the 1764 words a change concerns; struck through: words of 1690 that 1764 drops.",
                   'tag': '1764', 'otherTag': '1690', 'otherLinkLabel': '1690 page', 'otherTitle': OLD})
    print('changes', len(items), dict(ty))

# ---------- divergences ----------
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where Locke, answering a passage of Filmer that he quotes or cites, holds otherwise than Filmer. Sources: "
                         "%s. relation: diverges or partly. severity: 3 incompatible answers, 2 a different ground or a condition that "
                         "changes cases, 1 a qualification. Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))
    lay.append({'id': 'divergences', 'file': 'layers/divergences.json', 'kind': 'comments', 'label': 'Divergences', 'default': True,
                'tooltip': 'Places where Locke rejects, corrects or qualifies what Filmer holds in the passage he answers. Shown as notes '
                           'under the section.', 'chip': '≠', 'chipTitle': 'Locke answers this otherwise than Filmer',
                'sourceTag': 'Filmer', 'baseTag': 'Locke', 'family': 'F'})

# ---------- glosses ----------
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')):   # written by sys_gloss.py merge
    GL = load(os.path.join(OUT, 'layers', 'glosses.json'))
    names = [nm for c, nm in (('la', 'Latin'), ('grc', 'Greek'), ('he', 'Hebrew'), ('fr', 'French')) if any(g['lang'] == c for g in GL['items'])]
    lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                'tooltip': 'English translations of the %s in the text and the notes. Dotted underline in the text: hover to read; '
                           'the list follows each section.' % (' and '.join(names) if len(names) < 3 else ', '.join(names[:-1]) + ' and ' + names[-1])})

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
provenance(ED, 'work/locke/oll/Locke_0057.xml (OLL title 222) via tools/transcription/lok_data.py and lok_1690.py', inputs,
           script='convert_locke')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Locke', 'title': MAN['title'],
         'short': MAN['short'], 'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': 'Locke, Two Treatises of Government 1764'}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
fams = [FAMILIES[k] for k in dict.fromkeys(t[8] for t in TEXTS if t[1] in used)]
if fams: MAN['reuse'] = {'baseTag': 'Locke', 'sourceLabel': 'source', 'families': fams}
else: MAN.pop('reuse', None)
MAN['layers'] = lay
with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
print(ED, 'units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units))
print('tables', [(c['to'], c['rows']) for c in cat_reuse])
