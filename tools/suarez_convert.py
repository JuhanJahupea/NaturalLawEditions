# Shared conversion of the three Suárez editions (tools/convert_suarez_*.py) into the collection format (docs/FORMAT.md).
# data.json is built from the page transcriptions by tools/transcription/suarez_data.py <VOL> <data.json>.
# Reuse tables and divergences come from passes (editions/<id>/passes/).
# The English layer (layers/english.json) is aligned from provenance/english_carnegie.json by tools/transcription/suarez_en_align.py.
import collections, html, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'transcription'))
from suarez_en_align import build as english_units, C as EN_C

TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('STH', 'aquinas-summa-latin', 'Thomas Aquinas', 'Summa theologiae (I-II qq. 90-97; II-II qq. 1-16, 34-43, 57-60)', 'Corpus Thomisticum: the Leonine text, Rome 1891-1892', '1265-1274', 'la',
     'Corpus Thomisticum (corpusthomisticum.org), the Leonine text keyed by Roberto Busa SJ and revised by Enrique Alarcón, cut by article part (tools/transcription/aquinas_sources.py).'),
    ('LEG', 'suarez-de-legibus-1612', 'Francisco Suárez', 'Tractatus de legibus ac Deo legislatore (selections)', 'Coimbra: Diego Gomez de Loureyro, 1612', '1612', 'la',
     "The suarez-de-legibus-1612 edition's transcription (editions/suarez-de-legibus-1612/text.json)."),
    ('DFI', 'suarez-defensio-fidei-1613', 'Francisco Suárez', 'Defensio fidei catholicae et apostolicae (selections)', 'Coimbra: Diego Gomez de Loureyro, 1613', '1613', 'la',
     "The suarez-defensio-fidei-1613 edition's transcription (editions/suarez-defensio-fidei-1613/text.json)."),
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('SEN', 'seneca-latin', 'Lucius Annaeus Seneca', 'Tragedies, dialogues, De beneficiis, De clementia, Epistulae, Naturales quaestiones', 'Perseus Digital Library; The Latin Library', '1st c. AD', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); the Dialogi and Naturales quaestiones from The Latin Library (tools/transcription/latin_sources.py).'),
    ('DIG', 'digest-latin', 'Justinian', 'Digesta', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by lex (tools/transcription/justinian_sources.py).'),
    ('INST', 'institutes-latin', 'Justinian', 'Institutiones', 'The Latin Library', '533', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by paragraph (tools/transcription/justinian_sources.py).'),
    ('COD', 'codex-latin', 'Justinian', 'Codex', 'The Latin Library', '534', 'la',
     'The Latin Library (thelatinlibrary.com/justinian.html), cut by lex (tools/transcription/justinian_sources.py).'),
    # incoming links of the Bellarmine editions (rank 23)
    ('LAI', 'bellarmine-de-laicis-1620', 'Robert Bellarmine', 'De laicis sive saecularibus', 'Paris: Pierre Billaine, 1620 (Disputationes, tom. II)', '1620', 'la',
     "The bellarmine-de-laicis-1620 edition's transcription (editions/bellarmine-de-laicis-1620/text.json)."),
    ('POT', 'bellarmine-de-potestate-1610', 'Robert Bellarmine', 'Tractatus de potestate summi pontificis in rebus temporalibus adversus Gulielmum Barclaium',
     'Rome: Bartholomaeus Zannettus, 1610', '1610', 'la', "The bellarmine-de-potestate-1610 edition's transcription (editions/bellarmine-de-potestate-1610/text.json)."),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if t[1].startswith(('suarez-', 'bellarmine-'))}

def title(v):
    v = re.sub(r'-\n', '', v); v = re.sub(r'\s*\n\s*', ' ', v)
    return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()

def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    if s.get('margin'): rec['margin'] = s['margin']
    return rec

EN_SOURCE = ("Francisco Suárez, Selections from Three Works, translated by Gwladys L. Williams, Ammi Brown and John Waldron, with "
             "certain revisions by Henry Davis, S.J. (Carnegie Endowment for International Peace, The Classics of International Law, "
             "1944), the text Liberty Fund prints: ed. Thomas Pink (Indianapolis: Liberty Fund, 2015), Online Library of Liberty XML "
             "(title 2740), where Pink checked the translation against the Corpus Hispanorum de Pace texts and Deuringer's De fide and "
             "made \"some silent corrections\". A modern translation, used under the collection's academic and fair-use terms. Left out: "
             "Pink's introduction and notes, the translators' notes, Liberty Fund's page breaks, and the translators' bracketed "
             "references and corrections of references; the words the translators supply for the sense stay, in their square "
             "brackets (provenance/PLAN.md). Suárez's references in parentheses stay. page: the Liberty Fund page where the English "
             "of the unit begins. notes: the translators' renderings of Suárez's side notes (their italic subheadings) and Suárez's "
             "own notes (*).")
EN_DESC = ('page: Liberty Fund page where the English of the unit begins. sents: English sentences. notes: subheadings and Suárez\'s notes. '
           'fr: spans of the Latin sentences in the unit text. align: groups [[Latin sentence indices], [English sentence indices]], '
           'by sentence length (C = %.4f English characters per Latin character), names and numbers. flags: translation problems.' % EN_C)

def english(ED, OUT, DATA):
    """layers/english.json from provenance/english_carnegie.json; the unit texts are checked against data.json first"""
    src = os.path.join(OUT, 'provenance', 'english_carnegie.json')
    if not os.path.exists(src): return None
    D = load(DATA); T = {u['id']: u['text'] for u in load(os.path.join(OUT, 'text.json'))['units']}
    for s in D['sections']:      # the Latin spans index the text the viewer shows (plainOf: the html less .old and .pb)
        h = re.sub(r'<span class="(?:old|pb)"[^>]*>[^<]*</span>', '', s['html'])
        assert html.unescape(re.sub(r'<[^>]+>', '', h)) == T[s['id']], 'plain text differs: ' + s['id']
    p = os.path.join(OUT, 'layers', 'english.json')
    old = load(p)['units'] if os.path.exists(p) else None
    units, st, rep, missing, EC = english_units(ED, old)
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'english', 'kind': 'translation', 'source': EN_SOURCE,
          'description': EN_DESC, 'units': units}, p)
    print('english', dict(st)); print('  without English:', missing)
    for r in rep: print('  ' + r)
    return src, EC

def convert(ED, VOL, DATA, SIGLA, author_short, menu, base_tag):
    TX0 = [t for t in TEXTS if t[0] in SIGLA]
    OUT = os.path.join(ROOT, 'editions', ED)
    MAN = load(os.path.join(OUT, 'edition.json'))
    D = load(DATA)
    titles = {k: title(v) for k, v in D['titles'].items()}
    X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'])
    write_text(ED, titles, X.units)
    div, div_sources = [], []
    for t in TX0:
        P = load_pass(ED, 'divergences-' + t[1])
        if P: div += P['items']; div_sources.append(P['source'])
    if div:
        order = {u['id']: i for i, u in enumerate(X.units)}
        div.sort(key=lambda d: (order[d['unit']], -d['severity']))
        dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
              'description': "Places where a source answers the question of a unit and %s answers it differently. Sources: %s. "
                             "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                             "Machine judgements, not checked by hand." % (base_tag, '; '.join(div_sources)),
              'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))
    TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TX0]
    cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
    # the `dating` header of a table whose source is a later print (tools/source_dating.py; tools/link_editions.py sets it too)
    import source_dating
    for c in cat_reuse:
        p = os.path.join(ROOT, c['path']); tb = load(p)
        if source_dating.apply(tb): dump(tb, p)
    en = english(ED, OUT, DATA)
    inputs = [('data.json', DATA)]; note = ''
    if en:
        inputs.append(('english_carnegie.json', en[0])); x = en[1]['xml']
        note = ('`english_carnegie.json`: the Carnegie English (*Selections from Three Works*, 1944) as Liberty Fund prints it (ed. Thomas Pink, '
                '2015), written by `tools/transcription/suarez_en_extract.py` from the Online Library of Liberty XML (%s, %d bytes, SHA-256 `%s`); '
                'the input of `tools/transcription/suarez_en_align.py`, which the converter runs for `layers/english.json`. '
                '`PLAN.md`: the choice of base and witnesses, and what the English layer leaves out.' % (x['url'], x['bytes'], x['sha256']))
    provenance(ED, 'texts/%s/%s.json via tools/transcription/suarez_data.py %s' % (ED, VOL, VOL), inputs, note)
    entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': author_short, 'title': MAN['title'], 'short': MAN['short'],
             'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': menu}
    used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
    update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
    print('units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
          'margins', sum(1 for u in X.units if u.get('margin')))
    print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
