# Convert the four editions made for rank 41 (Hutcheson, Correspondence and Occasional Writings, ed. M. A. Stewart and James Moore,
# Liberty Fund 2022) into the collection format (docs/FORMAT.md): the letters on laughter (Dublin Weekly Journal 1725; London 1729),
# the letters on the Fable of the Bees (1726; London 1729), the letters between Gilbert Burnet and Hutcheson (London Journal 1725;
# London 1735) and Considerations on Patronages (London 1735). The plan: editions/hutcheson-laughter-1729/provenance/PLAN.md.
# Usage: python tools/convert_hutcheson_occasional.py [edition id or key ...]   (default: all four; keys lau, fab, bur, pat)
# data.json: work/hutcheson_occasional/<key>/data.json, from tools/transcription/hoc_data.py; edition.json from hoc_edition.py.
# The layer "Dublin Weekly Journal" (layers/journal.json) of the two Dublin editions: from the marks and items that
# tools/transcription/hoc_variants.py writes into data.json (run it after hoc_data.py). Reuse tables come from passes (editions/<id>/passes/), written by tools/transcription/hoc_reuse.py.
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, provenance, update_catalogue, write_tables, write_text
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription'))
from hoc_common import EDS, BYKEY, data_path
import hoc_variants
import source_dating

LAU, FAB, BUR, PAT = list(EDS)
CIC_T = ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
         'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).')
TEXTS = {   # per edition: (siglum, text id, author, title, imprint, date, lang, layer[, extra fields]): the texts of its reuse passes
    LAU: [('HOB84', 'hobbes-humane-nature-1684', 'Thomas Hobbes', 'Humane Nature, or, The Fundamental Elements of Policy', 'London 1684', '1684', 'en',
           'EEBO-TCP A43995: the keyed text of London 1684 (CC0), cut by paragraph by tools/transcription/hoc_sources.py; saved in '
           'work/hutcheson_occasional/tcp/, not kept in the repository.', {'first': '1650'})],
    FAB: [('MAN25', 'mandeville-fable-1725', 'Bernard Mandeville', 'The Fable of the Bees: or, Private Vices, Publick Benefits. The fourth edition',
           'London: J. Tonson, 1725', '1725', 'en',
           'The 1725 print (ECCO film, archive.org bim_eighteenth-century_the-fable-of-the-bees-o_mandeville-bernard_1725), one record a leaf '
           '(tools/transcription/hoc_sources.py): the 31 leaves of the pages the footnotes cite and of the first paragraph of the Preface read '
           "on the page images (Claude Sonnet, then Claude Opus; tools/transcription/hoc_srcpages.py), the rest archive.org's uncorrected "
           'OCR; kept in work/hutcheson_occasional/, not in the repository.', {'first': '1714'})],
    BUR: [CIC_T,
          ('INQ26', 'hutcheson-inquiry-1726', 'Francis Hutcheson', 'An Inquiry into the Original of our Ideas of Beauty and Virtue', 'London 1726, 2nd ed.',
           '1726', 'en', 'The hutcheson-inquiry-1726 edition of this collection.', {'first': '1725'}),
          ('BUR35', 'hutcheson-burnet-letters-1735', 'Francis Hutcheson and Gilbert Burnet', 'Letters between the Late Mr. Gilbert Burnet, and Mr. Hutchinson',
           'London 1735', '1735', 'en', 'This edition (the letters quote one another).', {'first': '1725'})],
}
LETTER_FAMS = {   # the families of the rows of hutcheson-burnet-letters-1735 to itself (tools/transcription/hoc_reuse.py LETTER_FAM)
    'H': {'key': 'H', 'label': 'Hutcheson', 'color': '#7a5c1e', 'dark': '#d9b871', 'sourceLabel': 'source (Hutcheson)'},
    'G': {'key': 'G', 'label': 'Burnet', 'color': '#2e6b5e', 'dark': '#86cbbb', 'sourceLabel': 'source (Burnet)'},
    'P': {'key': 'P', 'label': 'Philopatris', 'color': '#8a5a7a', 'dark': '#d8a6c8', 'sourceLabel': 'source (Philopatris)'},
}
FAMILIES = {   # the reuse families of each edition (MAN['reuse']['families']): the texts its kept rows name
    'CIC': {'key': 'C', 'label': 'Cicero', 'color': '#8a3b2e', 'dark': '#e39a8c'},
    'INQ26': {'key': 'H', 'label': 'Hutcheson', 'color': '#7a5c1e', 'dark': '#d9b871', 'sourceLabel': 'source (Hutcheson)'},
    'BUR35': None,   # the letters among themselves: one family for the writer of the earlier letter (LETTER_FAMS)
    'MAN25': {'key': 'M', 'label': 'Mandeville', 'color': '#5b4a8a', 'dark': '#b9a8e8', 'sourceLabel': 'source (Mandeville)'},
    'HOB84': {'key': 'B', 'label': 'Hobbes', 'color': '#3b5a8a', 'dark': '#9ab8e8', 'sourceLabel': 'source (Hobbes)'},
}
SRC = 'work/hutcheson_occasional/tr/ (page transcription) via tools/transcription/hoc_data.py'


def title(v):
    v = re.sub(r'-\n', '', v); v = re.sub(r'\s*\n\s*', ' ', v)
    return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    if s.get('margin'): rec['margin'] = s['margin']
    return rec


def convert(ed):
    OUT = os.path.join(ROOT, 'editions', ed); DATA = data_path(ed)
    MAN = load(os.path.join(OUT, 'edition.json')); D = load(DATA)
    titles = {k: title(v) for k, v in D['titles'].items()}
    X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], hoc_variants.OLD_TITLE if D.get('vars') else None)
    write_text(ed, titles, X.units)
    lay = [l for l in MAN.get('layers', []) if l['id'] not in ('journal', 'glosses')]
    nvar = None
    if D.get('vars'):   # the journal's readings, marked in data.json by tools/transcription/hoc_variants.py
        U = {u['id']: u for u in X.units}; items = []
        for v in D['vars']:
            it = dict(v)
            if X.var_at.get(v['id']): it['at'] = X.var_at[v['id']]
            if X.whole.get(v['id']): it['wholeNotes'] = X.whole[v['id']]
            if X.older.get(v['id']): it['otherReadings'] = X.older[v['id']]
            assert it.get('at') or it.get('otherReadings') or not it['placed'], v['id']
            items.append(it)
        vids = {v['id'] for v in D['vars']}
        assert set(X.var_at) <= vids and set(X.older) <= vids and set(X.whole) <= vids
        J = load(os.path.join(os.path.dirname(DATA), 'journal.json'))
        n = collections.Counter(it['type'] for it in items); nvar = len(items)
        dump({'format': 'nle-layer/1', 'edition': ed, 'layer': 'journal', 'kind': 'variants',
              'base': "London 1729: Arbuckle's Collection of Letters and Essays, vol. I",
              'other': "The Dublin Weekly Journal (Dublin 1725–26), the letters' first print; Oxford copy, Google scan (archive.org %s)" % hoc_variants.DJ,
              'description': ("Where the first print of the letters, the Dublin Weekly Journal (%s), differs from the text of 1729. The "
                              "journal's text is a new transcription of the Google scan of the Oxford copy, read and checked as the base "
                              "was (work/hutcheson_occasional/tr/HDJ25). The words of each paper are aligned (tools/transcription/"
                              "hoc_variants.py); capitals, stops and italics are set aside. Types: \"word\" (other words, %d), \"spelling\" "
                              "(the same words spelt, shortened or divided otherwise, %d), \"added in 1729\" (not in the journal, %d), "
                              "\"not in 1729\" (the journal's words, struck through after the word before, %d), \"note added in 1729\" "
                              "(the journal has no footnotes, %d). The journal's own heading, motto line and address, and Hibernicus's "
                              "covering letter to No X, are among the items. The copy is blotted and the scan has holes, chiefly round the "
                              "decorated initial of each issue: a difference that touches a word lost there is not reported (%d places).")
                             % ('; '.join(hoc_variants.ISSUE[p.split('.')[1]] for p in J), n['word'], n['spelling'], n['added in 1729'],
                                n['not in 1729'], n['note added in 1729'], D.get('varsLost', 0)),
              'items': items}, os.path.join(OUT, 'layers', 'journal.json'))
        lay.append({'id': 'journal', 'file': 'layers/journal.json', 'kind': 'variants', 'label': 'Dublin Weekly Journal', 'default': False,
                    'tooltip': "Readings of the first print, the Dublin Weekly Journal (1725–26), where its words differ from the Collection "
                               "of 1729: words, spelling and word division; capitals, stops and italics are not compared. Words lost in the "
                               "journal's copy are not reported.",
                    'tag': '1729', 'otherTag': 'Journal', 'otherLinkLabel': 'scan', 'otherTitle': hoc_variants.OLD_TITLE})
    T = TEXTS.get(ed, [])
    TX = [dict({'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]}, **(t[8] if len(t) > 8 else {}))
          for t in T]
    EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in T
             if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}
    cat_reuse, replaced = write_tables(ed, {}, TX, {}, '', EXTRA)
    for c in cat_reuse:
        f = os.path.join(ROOT, c['path']); TB = load(f)
        if source_dating.apply(TB): dump(TB, f)
    provenance(ed, SRC, [('data.json', DATA)], script='convert_hutcheson_occasional')
    info = EDS[ed]
    entry = {'id': ed, 'path': 'editions/%s/' % ed, 'author': MAN['author'], 'authorShort': 'Hutcheson and Burnet' if ed == BUR else 'Hutcheson', 'title': MAN['title'], 'short': MAN['short'],
             'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': info['menu']}
    if info.get('first'): entry['first'] = info['first']   # the year of the first printing: the heritage graph reads it (viewer/app.js)
    used = {c['to'] for c in cat_reuse}
    update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
    p = os.path.join(OUT, 'edition.json'); MAN = load(p)
    fams = []
    for t in T:
        if t[1] not in used: continue
        if FAMILIES[t[0]] is None:   # the self-table: the families its rows use
            keys = {r['family'] for r in load(os.path.join(OUT, 'passes', t[1] + '.json'))['rows']}
            new = [LETTER_FAMS[k] for k in LETTER_FAMS if k in keys]
        else: new = [FAMILIES[t[0]]]
        for f in new:
            if f['key'] not in [x['key'] for x in fams]: fams.append(f)
    if fams: MAN['reuse'] = {'baseTag': 'Hutcheson' if ed != BUR else 'Letters', 'sourceLabel': 'source', 'families': fams}
    else: MAN.pop('reuse', None)
    if ed == BUR and fams:   # the rows against the Inquiry (1726) carry the words of its first edition (1725): tools/transcription/hoc_reuse.py
        MAN['reuse']['earliest'] = {'witnessLabels': {'Hutcheson, Inquiry 1725': 'the first edition of the Inquiry (London 1725)'},
                                    'showReason': True}
    gf = os.path.join(OUT, 'layers', 'glosses.json')
    if os.path.exists(gf):   # the glosses of tools/transcription/sys_gloss.py merge (work/hutcheson_occasional/gloss/<key>)
        G = load(gf)['items']
        langs = ' and '.join(n for c, n in (('la', 'Latin'), ('grc', 'Greek')) if any(g['lang'] == c for g in G))
        where = ' and '.join(w for w, has in (('the text', any(g['at'][0][0] == 't' for g in G)), ('the notes', any(g['at'][0][0][0] == 'n' for g in G))) if has)
        lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                    'tooltip': 'English translations of the %s in %s. Dotted underline in the text: hover to read; the list follows each section.' % (langs, where)})
        GL = load(gf)
        if 'in the text and the notes.' in GL['description'] and where != 'the text and the notes':
            GL['description'] = GL['description'].replace('in the text and the notes.', 'in %s.' % where)
            with open(gf, 'w', encoding='utf-8') as f: json.dump(GL, f, ensure_ascii=False, separators=(',', ':'))
    MAN['layers'] = lay
    with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
    print(ed, 'units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
          'notes', sum(len(u.get('notes', [])) for u in X.units), 'tables', [(c['to'], c['rows']) for c in cat_reuse],
          'journal variants', nvar, 'glosses', len(load(gf)['items']) if os.path.exists(gf) else 0)


for a in (sys.argv[1:] or list(EDS)): convert(BYKEY.get(a, a))
