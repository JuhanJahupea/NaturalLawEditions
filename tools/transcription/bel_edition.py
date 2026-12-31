# bel_edition.py <VOL> <data.json>: write editions/<id>/edition.json for Bellarmine's De laicis (LAI20) or his Tractatus de
# potestate summi pontificis (POT10): the fixed fields below, the divisions and the go-to patterns from the chapter titles of
# data.json (tools/transcription/bel_data.py), and the version below. An existing file keeps its layers and reuse header.
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
VOL, DATA = sys.argv[1], sys.argv[2]
D = json.load(open(DATA)); T = D['titles']
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
def rom(s): return sum(ROM[c] * (-1 if i + 1 < len(s) and ROM[s[i + 1]] > ROM[c] else 1) for i, c in enumerate(s))
CHAP = [k for k in dict.fromkeys(x['book'] for x in D['sections']) if re.fullmatch(r'[IVXL]+', k)]
PREFIX = {'LAI20': 'Bellarmine, De laicis (Paris 1620)', 'POT10': 'Bellarmine, De potestate summi pontificis (Rome 1610)'}[VOL]
if VOL == 'LAI20':
    E = {'id': 'bellarmine-de-laicis-1620', 'author': 'Robert Bellarmine',
         'title': 'De laicis sive saecularibus (Disputationes de controversiis christianae fidei, tom. II, controversia generalis II, liber III)',
         'short': 'De laicis · 1620', 'imprint': 'Parisiis [Paris]: sumptibus Petri Billaine, 1620 (Disputationum Roberti Bellarmini … tomus secundus, "editio plurimis locis aucta et emendata")',
         'date': '1620', 'lang': 'la',
         'witness': {'copy': 'Google scan of a copy of the Paris 1620 Disputationes, tom. II, archive.org bub_gb_ro9lq_bPMkEC',
                     'contents': 'Liber tertius, De laicis sive saecularibus, chapters I–XXII (coll. 505–556, scans 270–295).',
                     'note': 'First printed at Ingolstadt in 1588 (Primi tomi pars altera, coll. 629–700). The Paris edition of 1620 follows the corrections Bellarmine printed in his Recognitio (Ingolstadt 1608). It lacks the passages he added by hand to his copy of the Venice edition of 1599 (Archivio della Pontificia Università Gregoriana, APUG 1364), which the Vivès edition (Paris 1870–1874) prints and the Liberty Fund translation sets in italics; the English layer marks them. The scan cuts off the outer edge of some right columns; the lost letters are supplied from the Ingolstadt print of 1588 (archive.org ARes14206) where the two agree. Columns 509–510 are misprinted 529–530, and 528 is misprinted 518; the page breaks give the columns as printed.'},
         'viewer': {'brand': 'Bellarmine, De laicis · 1620', 'start': 'I.1', 'searchPlaceholder': 'Search, or go to XIV 3',
                    'unitsWord': 'paragraphs', 'chapterWord': 'Caput', 'unnumberedLabel': 'no number in the print',
                    'unnumberedTitle': "A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the chapter.",
                    'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', coll. {printed}',
                    'pageLink': {'url': 'https://archive.org/details/bub_gb_ro9lq_bPMkEC/page/n{leaf}/mode/1up', 'title': 'Open the scan of the same page (coll. {printed})'},
                    'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> coll. {printed} </span>',
                    'volumes': {'LAI20': {'label': 'Paris 1620', 'pageMark': ''}}},
         'transcription': 'Vision transcription of the page images, one diplomatic file per scan (texts/bellarmine-de-laicis-1620/LAI20.json), every page read twice. Reading text with long s as s, line-end hyphens joined, no space before punctuation and one after a comma, colon or semicolon; spelling, tildes, e caudata, "q;", accents, capitals and italics as printed. Running heads, column numbers, the direction line, signatures and catchwords are left out. Marks of doubt in brackets: [?] a letter, [...] lost letters, [word?] a reading from the sense.'}
else:
    E = {'id': 'bellarmine-de-potestate-1610', 'author': 'Robert Bellarmine',
         'title': 'Tractatus de potestate summi pontificis in rebus temporalibus adversus Gulielmum Barclaium',
         'short': 'De potestate summi pontificis · 1610', 'imprint': 'Romae [Rome]: ex typographia Bartholomaei Zannetti, 1610',
         'date': '1610', 'lang': 'la',
         'witness': {'copy': 'Google scan, archive.org bub_gb_SAPwFvAuMVMC',
                     'contents': 'The title page (scan 3); the imprimaturs (4); the preface (pp. 3–4); the testimonies of illustrious authors of Italy, France, Spain, Germany, England and Scotland, and of the councils (pp. 5–27); chapters I–XLII and the epilogue (pp. 28–277); the index of chapters (scans 282–284).',
                     'note': 'The first edition, against William Barclay, De potestate papae (1609). The errata of the print (scan 284) are applied: sixteen readings. The scan repeats pp. 180–181 (scans 184–185); they are left out. Left out: the half-title, FINIS and the errata list.'},
         'viewer': {'brand': 'Bellarmine, De potestate summi pontificis · 1610', 'start': 'Praef.1', 'searchPlaceholder': 'Search, or go to XXI 4, praef, s 3',
                    'unitsWord': 'paragraphs', 'chapterWord': 'Caput', 'unnumberedLabel': 'no number in the print',
                    'unnumberedTitle': "A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the chapter.",
                    'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
                    'pageLink': {'url': 'https://archive.org/details/bub_gb_SAPwFvAuMVMC/page/n{leaf}/mode/1up', 'title': 'Open the scan of the same page (p. {printed})'},
                    'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
                    'volumes': {'POT10': {'label': 'Rome 1610', 'pageMark': ''}}},
         'transcription': 'Vision transcription of the page images, one diplomatic file per scan (texts/bellarmine-de-potestate-1610/POT10.json), every page read twice. Reading text with long s as s, line-end hyphens joined, no space before punctuation and one after a comma, colon or semicolon; spelling, tildes, e caudata, "q;", accents, capitals, italics and the paragraph sign ¶ before Barclay\'s words as printed. Running heads, signatures and catchwords are left out. Marks of doubt in brackets: [?] a letter, [...] lost letters, [word?] a reading from the sense.'}
ED = E['id']; p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
div, goto = [], []
def add(key, label, ctitle, ulabel, mark, cite, rail=True):
    d = {'key': key, 'label': label, 'chapterTitle': ctitle, 'unitLabel': ulabel, 'unitMark': mark, 'cite': cite}
    if rail: d['railUnits'] = True
    div.append(d)
if VOL == 'POT10':
    add('Tit', 'Titulus', 'Titulus', 'Titulus', '', '{prefix}, title page{page}.', False)
    add('Imp', 'Imprimatur', 'Imprimatur', 'Imprimatur', '', '{prefix}, imprimatur{page}.', False)
    add('Praef', 'Praefatio', 'Praefatio', 'Praef. ¶ {n}', '¶', '{prefix}, praefatio, ¶ {n}{page}.')
    for k in range(1, 7):
        add('S%d' % k, 'Sententia %d' % k, T['S%d' % k], 'Sent. %d ¶ {n}' % k, '¶', '{prefix}, %s, ¶ {n}{page}.' % T['S%d' % k].rstrip('.'))
    goto += [{'re': '^tit(?:ulus)?$', 'id': 'Tit'}, {'re': '^imp(?:rimatur)?$', 'id': 'Imp'},
             {'re': '^praef(?:atio)?\\.?\\s*(?:¶\\s*)?(\\d+)?$', 'id': 'Praef.1'}, {'re': '^ind(?:ex)?$', 'id': 'Ind'},
             {'re': '^epil(?:ogus)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Epil.{1}'}, {'re': '^epil(?:ogus)?$', 'id': 'Epil.1'},
             {'re': '^s(?:ent)?\\.?\\s*([1-6])[\\s.,¶]+(\\d+)$', 'id': 'S{1}.{2}'}, {'re': '^s(?:ent)?\\.?\\s*([1-6])$', 'id': 'S{1}.1'}]
for k in CHAP:
    n = rom(k)
    add(k, 'Caput %s' % k, 'Caput %s. %s' % (k, T.get(k, '')), '%s ¶ {n}' % k, '¶', '{prefix}, cap. %s, ¶ {n}{page}.' % k)
    goto += [{'re': '^(?:c(?:ap)?\\.?\\s*)?(?:%d|%s)[\\s.,¶]+(\\d+)$' % (n, k), 'id': '%s.{1}' % k},
             {'re': '^(?:c(?:ap)?\\.?\\s*)?(?:%d|%s)$' % (n, k), 'id': '%s.1' % k}]
if VOL == 'POT10':
    add('Epil', 'Epilogus', 'Epilogus', 'Epil. ¶ {n}', '¶', '{prefix}, epilogus, ¶ {n}{page}.')
    add('Ind', 'Index', 'Index capitum huius operis', 'Index', '', '{prefix}, index of chapters{page}.', False)
E['viewer']['goto'] = goto
# the version and its date (docs/FORMAT.md: MINOR for any change to the text, its layers or its tables). LAI20 1.2 and POT10 1.1:
# the changes layers (tools/transcription/bel_changes.py) and the text corrections of 2026-12-30 and 2026-12-31.
VERSION = {'LAI20': ('1.2', '2026-12-31'), 'POT10': ('1.1', '2026-12-31')}[VOL]
out = {'format': 'nle-edition/1', 'id': ED, 'version': VERSION[0], 'changed': VERSION[1]}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
out['viewer'] = E['viewer']
if 'reuse' in old: out['reuse'] = old['reuse']   # written by tools/convert_bellarmine.py
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
