# Convert the eight editions made from Education for Life (George Turnbull, ed. M. A. Stewart and Paul Wood, Liberty Fund 2014) into
# the collection format (docs/FORMAT.md): the correspondence (1718-1741), "The Religion of the State" (MS, c. 1723), the Philosophical
# Enquiry on miracles (1739), Christianity neither False nor Useless (1732), the Impartial Enquiry (1740), and Turnbull's parts of the
# Three Dissertations (1740), the Justin (1746) and the Treatise on Ancient Painting (1740). The plan:
# editions/turnbull-correspondence-1718/provenance/PLAN.md.
# Usage: python tools/convert_turnbull_life.py [edition id or key ...]   (default: all eight)
# data.json: work/turnbull_life/<key>/data.json, from tools/transcription/tel_data.py; edition.json from tel_edition.py.
# Reuse tables come from passes (editions/<id>/passes/), written by tools/transcription/tel_reuse.py.
import collections, html, json, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text
sys.path.insert(0, os.path.join(ROOT, 'tools', 'transcription'))
from tel_common import EDS, SHORTKEY, data_path
import source_dating

COR, RS, MIR, CHR, IMP, TD, JUS, PAI = list(EDS)
BYKEY = {v: k for k, v in SHORTKEY.items()}
CIC_T = ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
         'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).')
MIR_T = ('MIR39', 'turnbull-miracles-1739', 'George Turnbull', 'A Philosophical Enquiry concerning the Connexion betwixt the Doctrines and Miracles of Jesus Christ',
         'London 1739, 3rd ed.', '1739', 'en', 'The turnbull-miracles-1739 edition of this collection.', {'first': '1731'})
CHANGES = {   # the variants layers: the readings of the earlier prints (a layer as Vattel's changes-1773)
    MIR: {'id': 'changes-1731-1732', 'file': 'layers/changes-1731-1732.json', 'kind': 'variants', 'label': '1731 and 1732 editions', 'default': False,
          'tooltip': 'The readings of the first edition (London 1731) and the second (London 1732), read on the page images. Green: the 1739 '
                     'words that 1731 or 1732 has otherwise or has not; struck through: words of 1731 or 1732 that 1739 drops. The card names the print.',
          'tag': '1739', 'otherTag': '1731/1732', 'otherLinkLabel': 'page of the earlier print',
          'otherTitle': 'reading of 1731 or 1732 (the card names the print)'}}
TEXTS = {   # per edition: (siglum, text id, author, title, imprint, date, lang, layer[, extra fields]): the texts of its reuse passes
    MIR: [CIC_T],
    CHR: [CIC_T, MIR_T],
    IMP: [MIR_T,
          ('TUR40', 'turnbull-principles-1740', 'George Turnbull', 'The Principles of Moral and Christian Philosophy', 'London 1740', '1740', 'en',
           'The turnbull-principles-1740 edition of this collection.')],
    TD: [CIC_T,
         ('PAI40', 'turnbull-ancient-painting-1740', 'George Turnbull', 'A Treatise on Ancient Painting', 'London 1740', '1740', 'en',
          'The turnbull-ancient-painting-1740 edition of this collection.')],
    JUS: [CIC_T],
    PAI: [CIC_T,
          ('HUT28', 'hutcheson-passions-1728', 'Francis Hutcheson', 'An Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense', 'London 1728', '1728', 'en',
           'The hutcheson-passions-1728 edition of this collection.')],
}
TURNBULL = {'key': 'T', 'label': 'Turnbull', 'color': '#5b4a8a', 'dark': '#b9a8e8', 'sourceLabel': 'source (Turnbull)'}
FAMILIES = {   # the reuse families of each edition (MAN['reuse']['families']): the texts its kept rows name
    'TUR40': TURNBULL, 'MIR39': TURNBULL, 'PAI40': TURNBULL,
    'HUT28': {'key': 'H', 'label': 'Hutcheson', 'color': '#7a5c1e', 'dark': '#d9b871', 'sourceLabel': 'source (Hutcheson)'},
    'CIC': {'key': 'C', 'label': 'Cicero', 'color': '#8a3b2e', 'dark': '#e39a8c'},
}
SRC = 'work/turnbull_life/oll/Turnbull_1640.xml (OLL title 2830) via tools/transcription/tel_data.py'


def title(v):
    v = re.sub(r'-\n', '', v); v = re.sub(r'\s*\n\s*', ' ', v)
    return html.unescape(re.sub(r'<[^>]+>', '', v)).strip()


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    if s.get('margin'): rec['margin'] = s['margin']
    return rec


def gloss_sources(ed, OUT):
    """The merge keeps a reader's source only where its first word stands within the 150 characters before or 300 after the run.
    Turnbull mostly abbreviates ("Cic.", "HOR.", "PERS.", "Per:") or names the author once for several quotations. A source dropped
    so is put back where the author's name, or its first three letters with a capital ("Cic", "HOR"), stands in the same text or note,
    or where a word of the work's title (six letters or more) stands next to the run. A reader's note that quotes a reading since
    corrected (FIX in tools/transcription/tel_data.py) loses that sentence. Returns the numbers of sources put back and notes cut."""
    gf = os.path.join(OUT, 'layers', 'glosses.json')
    if not os.path.exists(gf): return 0, 0
    D = os.path.join(ROOT, 'work', 'turnbull_life', 'gloss', SHORTKEY[ed])
    if not os.path.isdir(D + '/in') or not os.path.isdir(D + '/out'): return 0, 0
    R = {(r['unit'], r['part'], r['at'][0], r['at'][1]): r for f in sorted(os.listdir(D + '/in')) if f.endswith('.json') for r in load(D + '/in/' + f)}
    S = {x['id']: (x.get('source') or '').strip() for f in sorted(os.listdir(D + '/out')) if f.endswith('.json') for x in load(D + '/out/' + f).get('glosses', [])}
    T = {u['id']: u for u in load(os.path.join(OUT, 'text.json'))['units']}
    L = load(gf); n = 0
    for i, g in enumerate(L['items']):
        part, a, b = g['at'][0]; r = R.get((g['unit'], part, a, b)); src = S.get(r['id'], '') if r else ''
        if g.get('source') or not src: continue
        u = T[g['unit']]; t = u['text'] if part == 't' else (u.get('margin', '') if part == 'm' else u['notes'][int(part[1:])]['text'])
        a3 = re.sub(r'[^a-z]', '', src.split()[0].lower())[:3]
        near = (r['before'] + r['after']).lower()
        if re.search(r'(?:\b|(?<=[a-z]))(%s|%s)' % (a3.capitalize(), a3.upper()), t) or \
                any(len(w) >= 6 and w.lower() in near for w in re.findall(r'[A-Za-z]+', ' '.join(src.split(',')[1:]))):
            L['items'][i] = {k: v for k, v in list(g.items()) + [('source', src)] if k != 'note'}
            if g.get('note'): L['items'][i]['note'] = g['note']
            n += 1
    fix = [(u, o, w) for k_, u, o, w in load(os.path.join(ROOT, 'work', 'turnbull_life', 'report.json'))['slip of the XML corrected'] if k_ == SHORTKEY[ed]]
    m = 0
    for g in L['items']:
        if not g.get('note'): continue
        olds = {w for u, o, nw in fix if u == g['unit'] for w in re.findall(r'\w+', html.unescape(re.sub(r'<[^>]+>', '', o))) if w not in nw}
        sents = re.split(r'(?<=[.!?])\s+', g['note']); keep = [x for x in sents if not any(w in x for w in olds)]
        if len(keep) < len(sents):
            m += 1
            if keep: g['note'] = ' '.join(keep)
            else: del g['note']
    if n or m:
        with open(gf, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':'))
    return n, m


def convert(ed):
    OUT = os.path.join(ROOT, 'editions', ed); DATA = data_path(ed)
    MAN = load(os.path.join(OUT, 'edition.json')); D = load(DATA)
    titles = {k: title(v) for k, v in D['titles'].items()}
    lf = os.path.join(OUT, CHANGES[ed]['file']) if ed in CHANGES else None
    old = CHANGES[ed]['otherTitle'] if lf and os.path.exists(lf) else None
    X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], old)
    if old:   # the marks of the changes layer (tools/transcription/mir_changes.py write) read back as the layer has them
        L = load(lf); ids = {it['id'] for it in L['items']}
        for it in L['items']:
            assert X.var_at.get(it['id'], []) == it.get('at', []), (it['id'], X.var_at.get(it['id']), it.get('at'))
            assert X.older.get(it['id'], []) == it.get('otherReadings', []), it['id']
            assert X.whole.get(it['id'], []) == it.get('wholeNotes', []), it['id']
        assert set(X.var_at) | set(X.older) | set(X.whole) <= ids
    else: assert not X.var_at and not X.older
    write_text(ed, titles, X.units)
    T = TEXTS.get(ed, [])
    TX = [dict({'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]}, **(t[8] if len(t) > 8 else {}))
          for t in T]
    EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in T
             if os.path.isdir(os.path.join(ROOT, 'editions', t[1]))}
    cat_reuse, replaced = write_tables(ed, {}, TX, {}, '', EXTRA)
    for c in cat_reuse:   # the dating header of this edition's own tables (tools/link_editions.py is not run: docs/OPEN_PROBLEMS.md)
        f = os.path.join(ROOT, c['path']); TB = load(f)
        if source_dating.apply(TB): dump(TB, f)
    provenance(ed, SRC, [('data.json', DATA)], script='convert_turnbull_life')
    info = EDS[ed]
    entry = {'id': ed, 'path': 'editions/%s/' % ed, 'author': MAN['author'], 'authorShort': 'Turnbull', 'title': MAN['title'], 'short': MAN['short'],
             'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': info['menu']}
    if info.get('first'): entry['first'] = info['first']   # the year of the first printing: the heritage graph reads it (viewer/app.js)
    used = {c['to'] for c in cat_reuse}
    update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
    p = os.path.join(OUT, 'edition.json'); MAN = load(p)
    fams = []
    for t in T:
        if t[1] in used and FAMILIES[t[0]]['key'] not in [f['key'] for f in fams]: fams.append(FAMILIES[t[0]])
    if fams: MAN['reuse'] = {'baseTag': 'Turnbull', 'sourceLabel': 'source', 'families': fams}
    else: MAN.pop('reuse', None)
    lay = [l for l in MAN.get('layers', []) if l['id'] != 'glosses']
    gf = os.path.join(OUT, 'layers', 'glosses.json'); nsrc, nnote = gloss_sources(ed, OUT) if os.path.exists(gf) else (0, 0)
    if os.path.exists(gf):   # the glosses of tools/transcription/sys_gloss.py merge (work/turnbull_life/gloss/<key>)
        G = load(gf)['items']
        langs = ' and '.join(n for c, n in (('la', 'Latin'), ('grc', 'Greek')) if any(g['lang'] == c for g in G))
        where = ' and '.join(w for w, has in (('the text', any(g['at'][0][0] == 't' for g in G)), ('the notes', any(g['at'][0][0][0] == 'n' for g in G))) if has)
        lay.append({'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations', 'default': True,
                    'tooltip': 'English translations of the %s in %s. Dotted underline in the text: hover to read; the list follows each section.' % (langs, where)})
        GL = load(gf)   # the merge's description says "in the text and the notes": say where the runs stand
        if 'in the text and the notes.' in GL['description'] and where != 'the text and the notes':
            GL['description'] = GL['description'].replace('in the text and the notes.', 'in %s.' % where)
            with open(gf, 'w', encoding='utf-8') as f: json.dump(GL, f, ensure_ascii=False, separators=(',', ':'))
    lay = [l for l in lay if l['id'] != CHANGES.get(ed, {}).get('id')]
    if old: lay.append(dict(CHANGES[ed]))
    MAN['layers'] = lay
    with open(p, 'w', encoding='utf-8') as f: json.dump(MAN, f, ensure_ascii=False, indent=1); f.write('\n')
    print(ed, 'units', len(X.units), dict(collections.Counter(u['div'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
          'notes', sum(len(u.get('notes', [])) for u in X.units), 'tables', [(c['to'], c['rows']) for c in cat_reuse],
          'glosses', len(load(gf)['items']) if os.path.exists(gf) else 0, 'sources put back', nsrc, 'notes cut', nnote)


for a in (sys.argv[1:] or list(EDS)): convert(BYKEY.get(a, a))
