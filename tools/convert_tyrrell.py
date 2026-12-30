# Convert James Tyrrell, Patriarcha non monarcha. The Patriarch Unmonarch'd (London 1681), into the collection format
# (docs/FORMAT.md): editions/tyrrell-patriarcha-1681/.
# Usage: python tools/convert_tyrrell.py work/tyrrell
# <work>/data.json and plain.json are built by tools/transcription/tyr_data.py from the EEBO-TCP text (A64092) with the readings of
# editions/tyrrell-patriarcha-1681/provenance/readings.json; edition.json by tools/transcription/tyr_edition.py. Layers: corrections
# (what the edition changes in the TCP text), errata (the print's errata and addenda, not applied: provenance/errata.json, by
# tools/transcription/tyr_errata.py), glosses (layers/glosses.json, by sys_gloss.py), divergences (layers/divergences.json). Reuse
# tables come from passes (editions/<id>/passes/).
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
import source_dating

W = sys.argv[1]
ED = 'tyrrell-patriarcha-1681'
MENU = 'Tyrrell, Patriarcha non monarcha 1681'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
D = load(os.path.join(W, 'data.json'))
PL = {u['id']: u for u in load(os.path.join(W, 'plain.json'))['units']}
RAW = load(os.path.join(W, 'plain_raw.json'))
GAPS = {g['id']: g for g in RAW['gaps']}
R = load(os.path.join(OUT, 'provenance', 'readings.json'))
GAPMARK = '\u25ca'
# (siglum, text id, author, title, imprint, date, lang, layer, family): the texts the passes found
TEXTS = [
    ('JBP46', 'grotius-de-jure-belli-1646', 'Hugo Grotius', 'De iure belli ac pacis libri tres', 'Amsterdam: Joh. Blaeu, 1646', '1646',
     'la', "The grotius-de-jure-belli-1646 edition of this collection.", 'G'),
    ('DJN88', 'pufendorf-de-jure-naturae-1688', 'Samuel Pufendorf', 'De jure naturae et gentium libri octo',
     'Amsterdam: Andreas ab Hoogenhuysen, 1688 (the text of Frankfurt 1684)', '1688', 'la',
     "The pufendorf-de-jure-naturae-1688 edition of this collection. Tyrrell read the first edition (Lund 1672); the layer "
     "\u201c1684 changes\u201d of that edition marks what 1684 added.", 'P'),
    ('FIL80', 'filmer-patriarcha-1680', 'Robert Filmer', 'Patriarcha: or the Natural Power of Kings', 'London: Walter Davis, 1680',
     '1680', 'en', 'The filmer-patriarcha-1680 edition of this collection.', 'F'),
    ('FT79', 'filmer-tracts-1679', 'Sir Robert Filmer', 'The Free-holders Grand Inquest ... with Observations upon Forms of Government',
     'London, 1679', '1679', 'en', 'The source text texts/filmer-tracts-1679/ (EEBO-TCP A41303, gaps filled from A41307).', 'T'),
]
FAMILIES = {'G': {'key': 'G', 'label': 'Grotius', 'color': '#2c4f86', 'dark': '#8fb0ea', 'sourceLabel': 'source (Grotius)'},
            'P': {'key': 'P', 'label': 'Pufendorf', 'color': '#2f6b4f', 'dark': '#7cc4a0', 'sourceLabel': 'source (Pufendorf)'},
            'F': {'key': 'F', 'label': 'Filmer', 'color': '#8a3b2e', 'dark': '#e39a8c', 'sourceLabel': 'source (Filmer)'},
            'T': {'key': 'T', 'label': 'Filmer, other tracts', 'color': '#6a4c93', 'dark': '#c2a8e8', 'sourceLabel': 'source (Filmer)'}}
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS
         if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}


def title(v): return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()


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
inputs = [('data.json', os.path.join(W, 'data.json')), ('readings.json', os.path.join(OUT, 'provenance', 'readings.json'))]


def part_text(u, part): return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


def nle_at(uid, part, a, b):
    """Offsets of plain.json (a newline at each paragraph break) as offsets of text.json (no character there)."""
    if part == 't':
        t = PL[uid]['text']; a, b = a - t[:a].count('\n'), b - t[:b].count('\n')
    return a, b


def word_span(t, a, b):
    while a > 0 and t[a - 1].isalpha(): a -= 1
    while b < len(t) and t[b].isalpha(): b += 1
    return a, b


# ---------- the corrections layer: what this edition changes in the TCP text ----------
items = []; ty = collections.Counter()
FIX = {'f%d' % i: f for i, f in enumerate(R['fixes'], 1)}
for uid, pu in PL.items():
    u = U[uid]
    for cid, (part, a, b) in sorted(pu['corr'].items(), key=lambda x: (x[1][0], x[1][1])):
        t = part_text(u, part); a, b = nle_at(uid, part, a, b)
        if cid.startswith('g'):
            r = R['gaps'][cid]; g = GAPS[cid]
            assert t[a:b] == r['text'], (cid, t[a:b], r['text'])
            wa, wb = (a, b) if g['reason'] == 'foreign' else word_span(t, a, b)
            other = t[wa:a] + ('\u3008in non-Latin alphabet\u3009' if g['reason'] == 'foreign' else '\u3008' + GAPMARK + '\u3009') + t[b:wb]
            if r.get('keyed'): other = r['keyed'].replace(GAPMARK, '\u3008' + GAPMARK + '\u3009')   # letters the keyers set in place of the print's
            if r.get('kept'): kind = 'illegible on the film, left as the TCP text marks it'
            elif g['reason'] == 'foreign': kind = 'Greek read from the page image'
            elif r['by'] == 'auto': kind = 'illegible in the TCP text, filled from the OLL text'
            else: kind = 'illegible in the TCP text, read from the page image'
            content = {'Greek read from the page image': 'Greek not keyed in the TCP text, read from the scan of the 1681 print. ',
                       'illegible in the TCP text, filled from the OLL text': 'Letters the TCP keyers marked illegible (%s); the OLL text '
                       'fills them, its reading fits the keyed letters around them and %s. ' % (
                           g['extent'] or 'illegible', 'agrees with the OCR of the scan' if 'OCR' in r.get('note', '') else 'makes a word found elsewhere in the text'),
                       'illegible in the TCP text, read from the page image': 'Letters or words the TCP keyers marked illegible (%s), read '
                       'from the scan of the 1681 print. ' % (g['extent'] or 'illegible'),
                       'illegible on the film, left as the TCP text marks it': 'Letters or words the TCP keyers marked illegible (%s), '
                       'which the scan does not show either. ' % (g['extent'] or 'illegible')}[kind] + r.get('note', '')
            items.append({'id': cid, 'unit': uid, 'type': kind, 'content': content.strip(), 'placed': True,
                          'otherPassage': other, 'passage': t[wa:wb], 'at': [[part, wa, wb]]})
        else:
            f = FIX[cid]
            assert t[a:b] == re.sub(r'</?i>', '', f['new']), (cid, t[a:b], f['new'])
            kind = {'misprint': "the print's misprint restored", 'kept': 'doubtful on the film, the TCP reading kept'}.get(
                'kept' if f.get('kept') else f.get('kind'), 'keying slip corrected')
            items.append({'id': cid, 'unit': uid, 'type': kind, 'content': f['why'] + '.', 'placed': True,
                          'otherPassage': f['old'], 'passage': t[a:b], 'at': [[part, a, b]]})
        ty[kind] += 1
        # the v73 spans of data.json (tools/transcription/tyr_data.py) mark the same words
        # (a mark of the errata, drawn after the corrections, may cover all or part of one)
        cov = {(p_, k) for p_, a_, b_ in items[-1]['at'] for k in range(a_, b_)}
        assert all((p_, k) in cov for p_, a_, b_ in X.var_at.get(cid, []) for k in range(a_, b_)), (cid, X.var_at.get(cid), items[-1]['at'])
lay = [l for l in MAN.get('layers', []) if l['id'] not in ('corrections', 'errata', 'glosses', 'divergences')]
dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'corrections', 'kind': 'variants', 'base': 'London 1681 as this edition reads it',
      'other': 'the EEBO-TCP keyed text (A64092)',
      'description': "What this edition changes in the EEBO-TCP keyed text of the 1681 print. The TCP keyers left out the Greek and marked "
                     "letters and words they could not read on the film; the TCP text was collated word by word with the Online Library of "
                     "Liberty text (title 2168, a transcription of the same print) and the OCR of the archive.org scan of the EEBO film "
                     "(tools/transcription/tyr_qc.py). type 'illegible in the TCP text, filled from the OLL text': the OLL reading fits the "
                     "letters the TCP keyed around the gap, and agrees with the OCR or makes a word found elsewhere in the text. type "
                     "'... read from the page image': read on crops of the scan by Claude Sonnet and Claude Opus independently, and checked "
                     "where they differed. type 'keying slip corrected': a slip of the TCP keying (long s keyed as f, a letter dropped), "
                     "corrected where the page image (or the vocabulary of the text, for long s and f) shows it; misprints of the 1681 "
                     "print stay. type \"the print's misprint restored\": the TCP keyers corrected a misprint of the print; this edition "
                     "keeps the print's reading. types 'illegible on the film, left as the TCP text marks it' and 'doubtful on the film, "
                     "the TCP reading kept': the gutter of the film, a blot or the edge hides the letters, or the readers disagree; the TCP "
                     "reading stays and the readers' readings are given. otherPassage: the TCP reading, a gap as \u3008\u25ca\u3009. %s." % '; '.join('%d %s' % (n, k) for k, n in ty.items()),
      'items': items}, os.path.join(OUT, 'layers', 'corrections.json'))
lay.append({'id': 'corrections', 'file': 'layers/corrections.json', 'kind': 'variants', 'label': 'Corrections', 'default': False,
            'tooltip': 'What this text changes in the EEBO-TCP keyed text: the Greek and the illegible letters read on the scans, and '
                       'slips of the keying corrected. Green: the words concerned.',
            'tag': '1681', 'otherTag': 'TCP', 'otherLinkLabel': '', 'otherTitle': 'TCP reading'})
print('corrections', len(items), dict(ty))

# ---------- the errata of the print (not applied) ----------
EF = os.path.join(OUT, 'provenance', 'errata.json')
if os.path.exists(EF):
    inputs.append(('errata.json', EF)); eitems = []; miss = []
    ty_e = collections.Counter()
    for e in load(EF):
        if not e.get('unit'): miss.append('%s (%s)' % (e['key'], e.get('why') or 'not found')); continue
        uid, _, part = e['unit'].partition(':'); part = part or 't'
        sp = PL[uid].get('errata', {}).get(e['key'])
        if not sp: miss.append(e['key']); continue
        t = part_text(U[uid], part); a, b = sp[1], sp[2]
        assert t[a:b] == e['oldText'].replace('\n', ''), (e['key'], t[a:b], e['oldText'])
        # the spans of data.json (tools/transcription/tyr_data.py) mark the same words
        assert all(p_ == part and a <= a_ and b_ <= b for p_, a_, b_ in X.var_at.get(e['key'], [])), (e['key'], X.var_at.get(e['key']), sp)
        kind = 'addendum of 1681' if e.get('addendum') else 'erratum of 1681'; ty_e[kind] += 1
        eitems.append({'id': e['key'], 'unit': uid, 'type': kind,
                       'content': ('Addenda' if e.get('addendum') else 'Errata') + ', p. %s%s: \u201c%s\u201d.%s%s' % (
                           e['page'], (', l. %s' % e['line']) if e.get('line') else '', e['erratum'], (' ' + e['note']) if e.get('note') else '',
                           ' Placed by the editor.' if e.get('by') == 'editor' else '' if e.get('addendum') else ' Placed by Claude Sonnet%s.' % ('' if e.get('sure', True) else ', not sure')),
                       'placed': True, 'at': [sp], 'passage': t[a:b], 'otherPassage': e['newText'] if 'newText' in e else e['new']})
    # in the order tools/transcription/tyr_data.py draws the marks: by unit, the longer first (a mark inside another stays visible)
    UO = {u['id']: i for i, u in enumerate(X.units)}
    eitems.sort(key=lambda x: (UO[x['unit']], x['at'][0][0], -(x['at'][0][2] - x['at'][0][1]), x['at'][0][1]))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'errata', 'kind': 'variants', 'base': 'London 1681, the text as printed',
          'other': 'the errata and addenda printed at the end of the book',
          'description': "The list of errata printed at the end of the 1681 print, and its addenda, placed in the text and not applied: the "
                         "text keeps the print. Each correction placed by Claude Sonnet on the page text, with the OCR lines of the scan "
                         "for the line number; those Claude Sonnet did not find placed by the editor on the OCR and the scan "
                         "(tools/transcription/tyr_errata.py). The four addenda are placed at the place each names; otherPassage gives "
                         "the addition. passage: the words as printed; otherPassage: the words as the errata correct them. %s. Not "
                         "placed: %s." % ('%d errata and %d addenda placed' % (ty_e['erratum of 1681'], ty_e['addendum of 1681']), '; '.join(miss) or 'none'),
          'items': eitems}, os.path.join(OUT, 'layers', 'errata.json'))
    lay.append({'id': 'errata', 'file': 'layers/errata.json', 'kind': 'variants', 'label': 'Errata', 'default': False,
                'tooltip': "The errata printed at the end of the book, not applied. Green: the words the errata correct.",
                'tag': '1681', 'otherTag': 'Errata', 'otherLinkLabel': '', 'otherTitle': 'as the errata read'})
    print('errata', len(eitems), 'not placed', len(miss))

# ---------- divergences: the passes divergences-<text>.json (tools/transcription/tyr_filmer.py divwrite) ----------
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
DF = os.path.join(OUT, 'layers', 'divergences.json')
if div:
    UO2 = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (UO2[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where Tyrrell answers a passage of Filmer and the two answer the question differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, "
                         "1 a qualification. Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, DF)
    print('divergences', len(div))
elif os.path.exists(DF): os.remove(DF)

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
for c in cat_reuse:
    f = os.path.join(ROOT, c['path']); T = load(f)
    if source_dating.apply(T): dump(T, f)
provenance(ED, 'work/tyrrell/tcp/A64092.xml (EEBO-TCP, CC0) via tools/transcription/tyr_data.py', inputs, script='convert_tyrrell')
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Tyrrell', 'title': MAN['title'],
         'short': MAN['short'], 'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition',
         'menu': MENU}
used = {c['to'] for c in cat_reuse}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
p = os.path.join(OUT, 'edition.json'); MAN = load(p)
fams = [FAMILIES[k] for k in dict.fromkeys(t[8] for t in TEXTS if t[1] in used)]
if fams: MAN['reuse'] = {'baseTag': 'Tyrrell', 'sourceLabel': 'source', 'families': fams}
else: MAN.pop('reuse', None)
if os.path.exists(os.path.join(OUT, 'layers', 'divergences.json')):
    lay.append({'id': 'divergences', 'file': 'layers/divergences.json', 'kind': 'comments', 'label': 'Divergences', 'default': True,
                'tooltip': 'Places where Filmer answers a question of Patriarcha non monarcha differently. Shown as notes under the section.',
                'chip': '\u2260', 'chipTitle': 'Tyrrell answers this differently from Filmer', 'sourceTag': 'Filmer', 'baseTag': 'Tyrrell', 'family': 'F'})
if os.path.exists(os.path.join(OUT, 'layers', 'glosses.json')):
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
