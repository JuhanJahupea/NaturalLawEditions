# Convert Hutcheson's An Inquiry into the Original of our Ideas of Beauty and Virtue (London 1726), in Wolfgang Leidhold's text
# (Liberty Fund 2008), into the collection format (docs/FORMAT.md).
# Usage: python tools/convert_hutcheson_inquiry_1726.py <data.json>
# data.json is built from the Online Library of Liberty XML by tools/transcription/inq_data.py; tools/transcription/inq_changes.py write
# then checks Leidhold's textual notes against the prints and writes the variants layer into it (varsEd) with its marks. Reuse tables and divergences come from passes (editions/<id>/passes/).
import collections, html, os, re, sys
from nle import ROOT, Split, dump, load, load_pass, provenance, update_catalogue, write_tables, write_text

DATA = sys.argv[1]
ED = 'hutcheson-inquiry-1726'
OUT = os.path.join(ROOT, 'editions', ED)
MAN = load(os.path.join(OUT, 'edition.json'))
LV = next(l for l in MAN['layers'] if l['kind'] == 'variants')
D = load(DATA)
TEXTS = [   # (siglum, text id, author, title, imprint, date, lang, layer): the texts of the reuse and divergence passes
    ('CIC', 'cicero-latin', 'Marcus Tullius Cicero', 'Speeches, rhetorical and philosophical works, letters', 'Perseus Digital Library; The Latin Library', '1st c. BC', 'la',
     'Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'),
    ('OFF73', 'pufendorf-de-officio-1673', 'Samuel Pufendorf', 'De officio hominis et civis juxta legem naturalem libri duo', 'Londini Scanorum [Lund]: Adam Junghans, 1673', '1673', 'la',
     'The pufendorf-de-officio-1673 edition of this collection.'),
    ('CUM72', 'cumberland-de-legibus-1672', 'Richard Cumberland', 'De legibus naturae disquisitio philosophica', 'Londini [London]: E. Flesher, 1672', '1672', 'la',
     'The cumberland-de-legibus-1672 edition of this collection.'),
]
EXTRA = {t[1]: {'toLayer': "The %s edition's transcription (editions/%s/text.json)." % (t[1], t[1])} for t in TEXTS if t[0] in ('OFF73', 'CUM72')}

titles = {k: html.unescape(re.sub(r'<[^>]+>', '', v)) for k, v in D['titles'].items()}


def unit_head(s):
    rec = {'id': s['id'], 'div': s['book'], 'chap': s['chap'], 'n': s['para'], 'kind': s['kind']}
    if s.get('unnumbered'): rec['unnumbered'] = True
    if s.get('margin'): rec['margin'] = s['margin']
    rec['pages'] = [{k: p[k] for k in ('vol', 'scan', 'printed', 'leaf') if k in p} for p in s['pages']]
    return rec


X = Split(D['sections'], unit_head, MAN['viewer']['pageBreak'], LV['otherTitle'])
write_text(ED, titles, X.units)
U = {u['id']: u for u in X.units}


# ---------- the readings of the other editions ----------
def part_text(u, part): return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


VI = D['varsEd']   # written by tools/transcription/inq_changes.py write
vids = {v['id'] for v in VI}
assert {v['id'] for v in D['vars']} <= vids, 'every note of Leidhold has its item'
items = []
for v in VI:
    at = v.get('at', [])
    if v.get('same'):   # two notes on the same words: the inner one marks them
        assert v['id'] not in X.var_at and X.var_at.get(v['same']) == at, v['id']
    else:
        assert X.var_at.get(v['id'], []) == at, v['id']
    assert X.older.get(v['id'], []) == v.get('otherReadings', []), v['id']
    assert bool(at or v.get('otherReadings')) == v['placed'], v['id']
    u = U[v['unit']]
    it = {'id': v['id'], 'unit': v['unit'], 'type': v['type'], 'content': v['content'], 'placed': v['placed']}
    if at:
        it['passage'] = ' … '.join(part_text(u, p)[a:b].strip() for p, a, b in at); it['at'] = at
    for k in ('same', 'otherPassage', 'otherReadings', 'otherPages', 'otherLink', 'checkedBy', 'checkResult'):
        if k in v: it[k] = v[k]
    items.append(it)
assert set(X.var_at) | set(X.older) <= vids and not X.whole, (set(X.var_at) | set(X.older)) - vids
CR = collections.Counter(i['checkResult'] for i in items)
NL = sum(1 for i in items if i['checkResult'] != 'not in Leidhold')
dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'editions', 'kind': 'variants',
      'base': 'London 1726, the second edition (Leidhold 2008)',
      'other': "London 1725, 1729 and 1738 and the Alterations and Additions (1726), on the page images of archive.org: the ECCO films of 1725 "
               "(bim_eighteenth-century_an-inquiry-into-the-orig_hutcheson-francis_1725), 1729 (..._1729), 1738 (..._1738) and of the Alterations "
               "(bim_eighteenth-century_alterations-and-addition_hutcheson-francis_1726); the Michigan copy of 1729 (aninquiryintoor00hutcgoog); "
               "the Toronto copy (aninquiryintothe00hutcuoft, D3, with the appendix) and the Boston copy (inquiryintoorigi00hutc, D1) of 1738; "
               "the errata of 1726 in the edition's own scan (inquiryintoorigi1726hutc)",
      'description': "The readings of the other editions of Hutcheson's lifetime: Wolfgang Leidhold's textual notes (Liberty Fund 2008), each checked "
                     "against the prints, and the changes his notes do not record (tools/transcription/inq_changes.py). "
                     "His sigla: A the first edition (1725, versions A1-A3), B the second (1726, the text), C the third (1729), D the fourth (1738, versions D1-D3), "
                     "Alterations and Additions the booklet of 1726; 'Corrigenda' is the appendix of D2 and D3. The ECCO film of 1738 reads as D3, but as D1 on pp. 29-38. "
                     "content is his note, then a check sentence for each print the note speaks of: 'as Leidhold' and how it was checked, what the print "
                     "has where it has otherwise, or 'not compared'. Methods: the OCR (the djvu OCR of a copy reads his words at their place; a second "
                     "OCR where the first is unclear; the OCR of the lists and of the booklet), Claude Sonnet (read on a crop of the page), Claude Opus "
                     "(read on the page, or checked Claude Sonnet's reading). checkedBy names them. checkResult: 'as Leidhold' (every print checked "
                     "agrees); 'corrected' (a print has otherwise, read by Claude Opus or by both models; the check sentence and otherPassage give what it has); "
                     "'unconfirmed' (Claude Sonnet reads otherwise and Claude Opus did not check the reading); 'in part' (some prints checked, the rest not compared); "
                     "'not compared'; 'not in Leidhold' (a change his notes do not record: the words, the marginal titles and the title pages "
                     "that Claude Sonnet and Claude Opus read where the OCR of the print differs from his text). "
                     "at marks the 1726 words between his bars; where he gives a reading without bars (another edition adds words there), the word before. "
                     "otherReadings gives the print's words after them, where the note gives one reading for all the prints it names; otherPassage gives the "
                     "readings, by print where they differ. Two notes on the same words share their span (same). A note on a marginal title or a heading is not "
                     "placed (placed: false). A note whose bars run on into the next unit has a second item there (id .2). otherPages gives the page in each "
                     "print; otherLink opens the first. The changes his notes do not record are sought in the wording only: spelling, contractions, "
                     "word division, capitals and changes of punctuation alone are set aside. %d of Leidhold's items: %s. %d new items."
                     % (NL, ', '.join('%d %s' % (n, k) for k, n in CR.most_common() if k != 'not in Leidhold'), CR['not in Leidhold']),
      'items': items}, os.path.join(OUT, 'layers', 'editions.json'))

# ---------- divergences ----------
div, div_sources = [], []
for t in TEXTS:
    P = load_pass(ED, 'divergences-' + t[1])
    if P: div += P['items']; div_sources.append(P['source'])
if div:
    order = {u['id']: i for i, u in enumerate(X.units)}
    div.sort(key=lambda d: (order[d['unit']], -d['severity']))
    dump({'format': 'nle-layer/1', 'edition': ED, 'layer': 'divergences', 'kind': 'comments',
          'description': "Places where a source answers the question of an article and Hutcheson answers it differently. Sources: %s. "
                         "relation: diverges or partly. severity: 3 incompatible answers, 2 different ground or a condition that changes cases, 1 a qualification. "
                         "Machine judgements, not checked by hand." % '; '.join(div_sources),
          'items': div}, os.path.join(OUT, 'layers', 'divergences.json'))

# ---------- reuse tables, provenance, catalogue ----------
TX = [{'id': t[1], 'sigla': [t[0]], 'author': t[2], 'title': t[3], 'imprint': t[4], 'date': t[5], 'lang': t[6], 'layer': t[7]} for t in TEXTS]
cat_reuse, replaced = write_tables(ED, {}, TX, {}, '', EXTRA)
provenance(ED, "the Online Library of Liberty XML (Hutcheson_1458.xml) via tools/transcription/inq_data.py; the variants checked against the prints by tools/transcription/inq_changes.py", [('data.json', DATA)])
entry = {'id': ED, 'path': 'editions/%s/' % ED, 'author': MAN['author'], 'authorShort': 'Hutcheson', 'title': MAN['title'], 'short': MAN['short'],
         'imprint': MAN['imprint'], 'date': MAN['date'], 'lang': MAN['lang'], 'status': 'working edition', 'menu': 'Hutcheson, Inquiry 1726'}
used = {c['to'] for c in cat_reuse} | {d['text'] for d in div}
update_catalogue(entry, [t for t in TX if t['id'] in used], cat_reuse)
print('units', len(X.units), dict(collections.Counter(u['kind'] for u in X.units)), 'pb', sum(len(u.get('pb', [])) for u in X.units),
      'notes', sum(len(u.get('notes', [])) for u in X.units), 'para', sum(len(u.get('para', [])) for u in X.units),
      'margins', sum(1 for u in X.units if u.get('margin')))
print('variants', len(items), dict(CR), 'spans', sum(len(i.get('at', [])) for i in items),
      'other readings', sum(1 for i in items if i.get('otherReadings')), 'unplaced', sum(1 for i in items if not i['placed']))
print('divergences', len(div), 'tables', [(c['to'], c['rows']) for c in cat_reuse])
