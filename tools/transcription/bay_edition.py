# bay_edition.py <data.json>: write editions/bayle-commentaire-1686/edition.json for Bayle's Commentaire philosophique: the fixed
# fields below, the divisions and the go-to patterns from data.json (tools/transcription/bay_data.py). An existing file keeps its
# version, date, layers and reuse block.
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'bayle-commentaire-1686'
PREFIX = 'Bayle, Commentaire philosophique (1686–1688)'
IA = {'BAY86A': 'commentairephilo01bayl', 'BAY86B': 'commentairephilo02bayl', 'BAY87': 'commentairephilo03bayl', 'BAY88': 'suplementducomme00bayl'}
E = {'id': ED, 'author': 'Pierre Bayle',
     'title': "Commentaire philosophique sur ces paroles de Jésus-Christ, Contrain-les d'entrer; Suplément du Commentaire philosophique",
     'short': 'Commentaire philosophique · 1686–1688',
     'imprint': '"Cantorbery: chez Thomas Litwel" [Amsterdam: Wolfgang], tomes I–II 1686, troisième partie 1687; '
                'Suplément, "Hambourg: pour Thomas Litwel" [Amsterdam], 1688. Anonymous, "traduit de l\'Anglois du Sieur Jean Fox de Bruggs par M. J. F."',
     'date': '1686', 'lang': 'fr',
     'witness': {'copy': 'University of Toronto, Kelly Library: four volumes, archive.org commentairephilo01bayl, commentairephilo02bayl, '
                         'commentairephilo03bayl, suplementducomme00bayl',
                 'contents': "Tome I: the title, Le Libraire au lecteur, the Discours préliminaire (pp. v–lxx), the table of tomes I–II, Part I "
                             "(chapters I–X, pp. 1–192). Tome II: the title, Part II (chapters I–XI, pp. 193–584). Troisième partie (1687): the "
                             "title, the author's letter to his publisher, the preface, the commentary on Augustine's letters (40 extracts, each "
                             "with Bayle's answer, pp. 1–233), the table. Suplément (1688): the title, the preface, the table of chapters and "
                             "articles, chapters I–XXXI (pp. 1–395).",
                 'note': "The Toronto tome I repeats pp. 26–27 and lacks pp. 28–29: these come from the copy in Early English Books "
                         "(archive.org bim_early-english-books-1641-1700_commentaire-philosophiqu_bayle-pierre_1686). Letters hidden in the "
                         "gutter or under a stain (Suplément pp. 74 and 366, tome II p. 255) come from the edition of Rotterdam 1713. The errata "
                         "are applied: tome I's note on the title of Part II chapter X, Part III's one reading, the Suplément's seventeen and "
                         "its heading on p. 205. Left out: the errata lists, FIN., catchwords, signatures and running heads. Pages misprinted: "
                         "tome II p. 208 (\"108\"), Suplément p. 164 (\"64\"); Part III's extract XXIV is numbered \"XXVI\"."},
     'transcription': 'Vision transcription of the page images, one diplomatic file per scan (texts/bayle-commentaire-1686/BAY86A.json, '
                      'BAY86B.json, BAY87.json, BAY88.json), every page read twice. Reading text with long s as s, line-end hyphens joined '
                      '(kept in words the print hyphenates within a line, as "plus-grand"), no space before punctuation and one after a '
                      'comma, colon or semicolon; spelling, accents, capitals and italics as printed. Marks of doubt in brackets: [?] a '
                      'letter, [...] lost letters.'}
VIEW = {'brand': 'Bayle, Commentaire philosophique · 1686–1688', 'start': 'I.1.1', 'searchPlaceholder': 'Search, or go to I.3 ¶ 2, III.12, disc 4',
        'unitsWord': 'paragraphs', 'chapterWord': 'chap.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the chapter.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': ', p. {printed}',
        'pageLink': {'url': 'https://archive.org/details/commentairephilo01bayl/page/n{leaf}/mode/1up', 'title': 'Open the scan of the same page (p. {printed})'},
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
        'volumes': {v: {'label': l, 'pageMark': '', 'pageLink': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % IA[v]}
                    for v, l in (('BAY86A', 'tome I, 1686'), ('BAY86B', 'tome II, 1686'), ('BAY87', 'troisième partie, 1687'), ('BAY88', 'Suplément, 1688'))}}
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
div, goto = [], []
def one(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T.get(key, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})
def paras(key, label, ulabel, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': label, 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶', 'cite': cite, 'railUnits': True})
def table(key, label, cite):
    div.append({'key': key, 'label': label, 'chapterTitle': T[key], 'unitLabel': label + ' {n}', 'unitMark': '', 'cite': cite})
def part(key, label, lab, word=None):
    d = {'key': key, 'label': label, 'chapters': True, 'unitLabel': '%s.{chap} ¶ {n}' % key, 'unitMark': '¶',
         'cite': '{prefix}, %s, chap. {chap}, ¶ {n}{page}.' % lab, 'introWord': 'titre' if key != 'III' else 'intr.',
         'introLabel': '%s intr. ¶ {n}' % key, 'citeIntro': '{prefix}, %s, heading and introduction, ¶ {n}{page}.' % lab}
    if word: d['chapterWord'] = word; d['cite'] = '{prefix}, %s, %s {chap}, ¶ {n}{page}.' % (lab, word)
    div.append(d)
one('TitA', 'Titre, tome I', '{prefix}, t. I, title page{page}.')
one('Lib', 'Le Libraire au lecteur', '{prefix}, Le Libraire au lecteur{page}.')
paras('Disc', 'Discours préliminaire', 'Disc.', '{prefix}, Discours préliminaire, ¶ {n}{page}.')
table('TabA', 'Table, tomes I–II', '{prefix}, t. I, table{page}.')
part('I', 'Première partie', 'part. I')
one('TitB', 'Titre, tome II', '{prefix}, t. II, title page{page}.')
part('II', 'Seconde partie', 'part. II')
one('TitC', 'Titre, troisième partie', '{prefix}, part. III, title page{page}.')
one('Let', "Lettre de l'auteur à son libraire", "{prefix}, part. III, Lettre de l'auteur à son libraire{page}.")
paras('PrC', 'Préface, troisième partie', 'Préf. III', '{prefix}, part. III, préface, ¶ {n}{page}.')
part('III', 'Troisième partie', 'part. III', 'extr.')
table('TabC', 'Table, troisième partie', '{prefix}, part. III, table{page}.')
one('TitD', 'Titre, Suplément', '{prefix}, Suplément, title page{page}.')
paras('PrD', 'Préface, Suplément', 'Préf. Supl.', '{prefix}, Suplément, préface, ¶ {n}{page}.')
table('TabD', 'Table, Suplément', '{prefix}, Suplément, table{page}.')
part('IV', 'Suplément', 'Suplément')
for i, k in enumerate(['I', 'II', 'III', 'IV'], 1):
    goto += [{'re': '^(?:p(?:art)?\\.?\\s*)?(?:%d|%s)[\\s.,]+(?:(?:c(?:hap)?|extr)\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$' % (i, k), 'id': '%s.{1}.{2}' % k},
             {'re': '^(?:p(?:art)?\\.?\\s*)?(?:%d|%s)[\\s.,]+(?:(?:c(?:hap)?|extr)\\.?\\s*)?(\\d+)$' % (i, k), 'id': '%s.{1}.1' % k}]
goto += [{'re': '^supl?(?:ément)?\\.?\\s*(\\d+)[\\s.,¶]+(\\d+)$', 'id': 'IV.{1}.{2}'}, {'re': '^supl?(?:ément)?\\.?\\s*(\\d+)$', 'id': 'IV.{1}.1'},
         {'re': '^disc(?:ours)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Disc.{1}'}, {'re': '^disc(?:ours)?$', 'id': 'Disc.1'},
         {'re': '^lib(?:raire)?$', 'id': 'Lib'}, {'re': '^(?:let|lettre)$', 'id': 'Let'},
         {'re': '^pr(?:éf|ef)?\\.?\\s*(?:III|3)\\s*(?:¶\\s*)?(\\d+)?$', 'id': 'PrC.1'}, {'re': '^pr(?:éf|ef)?\\.?\\s*(?:supl?|IV|4)\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'PrD.{1}'},
         {'re': '^tit(?:re)?$', 'id': 'TitA'}]
VIEW['goto'] = goto
out = {'format': 'nle-edition/1', 'id': ED, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-22')}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
