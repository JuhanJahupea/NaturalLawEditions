# suarez_manifest.py: writes editions/<id>/edition.json for the three Suárez editions (run once at step 2; later edits go in the files).
import json, os
ROOT = '/home/user/NaturalLawEditions'
def div_front(key, label, ctitle, word, cite):
    return {'key': key, 'label': label, 'chapterTitle': ctitle, 'unitLabel': '%s ¶ {n}' % word, 'unitMark': '¶', 'cite': '{prefix}, %s, ¶ {n}{page}.' % cite, 'railUnits': True}
def div_book(key, label, lib, chapword=None, citebook=None):
    d = {'key': key, 'label': label, 'chapters': True, 'unitLabel': key + '.{chap} § {n}', 'unitMark': '§',
         'cite': '{prefix}, %s, cap. {chap}, § {n}{page}.' % (citebook or 'lib. ' + key),
         'introWord': 'intr.', 'introLabel': key + ' intr. § {n}', 'citeIntro': '{prefix}, %s, introduction, § {n}{page}.' % (citebook or 'lib. ' + key)}
    if chapword: d['chapterWord'] = chapword; d['cite'] = '{prefix}, %s, sect. {chap}, § {n}{page}.' % citebook
    return d
def goto(keys):
    out = []
    for k, num in keys:
        out.append({'re': '^(?:l(?:ib)?\\.?\\s*)?(?:%s|%s)[\\s.,]+(?:c(?:ap)?\\.?\\s*)?(\\d+)[\\s.,§]+(\\d+)$' % (num, k), 'id': k + '.{1}.{2}'})
    return out
def viewer(brand, start, ph, chapword, prefix, item, vol, vlabel, keys):
    return {'brand': brand, 'start': start, 'searchPlaceholder': ph, 'unitsWord': '§§', 'chapterWord': chapword,
            'unnumberedLabel': 'no number in the print',
            'unnumberedTitle': 'The print numbers the §§ of a chapter in the margin. The front matter and most introductions have no numbers: the unit number counts their paragraphs.',
            'citeUnnumbered': '', 'citePrefix': prefix, 'citePage': ', p. {printed}',
            'pageLink': {'url': 'https://archive.org/details/%s/page/n{leaf}/mode/1up' % item, 'title': 'Open the scan of the same page (p. {printed})'},
            'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>',
            'volumes': {vol: {'label': vlabel, 'pageMark': ''}}, 'goto': goto(keys)}
LF = ("Liberty Fund prints these parts in Selections from Three Works, ed. Thomas Pink (2015), the Carnegie translation (1944) by Gwladys L. Williams, "
      "Ammi Brown and John Waldron, revised by Henry Davis.")
REN = ("The §§ of a chapter are numbered in order, as Carnegie numbers them; where the print's number differs, or the print leaves a paragraph "
       "unnumbered, the unit's margin opens with it ([printed § 34]).")
TR = ("Vision transcription of the page images, one diplomatic file per scan (texts/{id}/{vol}.json), {second}. Reading text with long s as s, "
      "line-end hyphens joined, and words the print breaks at a line end without a hyphen joined; spelling, tildes, accents, ligatures, e caudata "
      "and punctuation as printed. Running heads, column letters, signatures and catchwords are left out. Side notes stand as the unit's margin text; "
      "the paragraph numbers are the unit numbers.")
REUSE = {'baseTag': 'Suárez', 'sourceLabel': 'source', 'families': []}
M = {}
M['suarez-de-legibus-1612'] = {
 'author': 'Francisco Suárez', 'title': 'Tractatus de legibus ac Deo legislatore in decem libros distributus (selections)',
 'short': 'De legibus · 1612', 'imprint': 'Conimbricae [Coimbra]: apud Didacum Gomez de Loureyro, 1612', 'date': '1612', 'lang': 'la',
 'witness': {'copy': 'Boston College, Burns Library, archive.org tractatusdelegib00suar',
   'contents': 'The title page (scan 6), the dedication to Afonso Furtado de Mendoça, bishop of Egitania (10–12), the Prooemium (pp. 1–5), and the chapters '
               'Liberty Fund prints: Book I, the introduction and chapters 1–7, 9, 12, 18; Book II entire; Book III, the introduction and chapters 1–4, 32, 33; '
               'Book VI, chapter 9; Book VII entire (pp. 7–865). ' + LF,
   'note': 'The first edition (colophon 1611), the text the Carnegie translation follows. Pages 779, 786 and 806 are misprinted 77, 86 and 804. ' + REN +
           ' Left out: the licences and censurae, the indexes, the omitted chapters (where a kept chapter begins or ends on a page, the rest of the page), "FINIS LIBRI".'},
 'transcription': TR.format(id='suarez-de-legibus-1612', vol='LEG12', second='45 pages read a second time'),
 'divisions': [
   {'key': 'Tit', 'label': 'Titulus', 'chapterTitle': 'Titulus', 'unitLabel': 'Titulus', 'unitMark': '', 'cite': '{prefix}, title page{page}.'},
   div_front('Ded', 'Dedicatio', 'Ad Alphonsum Furtado à Mendoça, episcopum Egitaniensem', 'Ded.', 'dedication'),
   div_front('Pro', 'Prooemium', 'Prooemium. Subiectum, & rationem totius operis continens.', 'Pro.', 'prooemium'),
   div_book('I', 'Liber I', 'I'), div_book('II', 'Liber II', 'II'), div_book('III', 'Liber III', 'III'), div_book('VI', 'Liber VI', 'VI'), div_book('VII', 'Liber VII', 'VII')],
 'viewer': viewer('Suárez, De legibus · 1612', 'I.1.1', 'Search, or go to II.6 § 14', 'Caput', 'Suárez, De legibus (Coimbra 1612)',
                  'tractatusdelegib00suar', 'LEG12', 'Coimbra 1612', [('I', 1), ('II', 2), ('III', 3), ('VI', 6), ('VII', 7)])}
M['suarez-defensio-fidei-1613'] = {
 'author': 'Francisco Suárez', 'title': 'Defensio fidei catholicae et apostolicae adversus Anglicanae sectae errores (selections)',
 'short': 'Defensio fidei · 1613', 'imprint': 'Conimbricae [Coimbra]: apud Didacum Gomez de Loureyro, 1613', 'date': '1613', 'lang': 'la',
 'witness': {'copy': 'Boston College, Burns Library, archive.org defensiofideicat00suar',
   'contents': 'The title page (scan 4), the dedication to the Catholic kings and princes (6–7), and the chapters Liberty Fund prints: Book III, chapters 5 and 23; '
               'Book VI, chapter 4 (pp. 237–244, 333–340, 715–724). ' + LF,
   'note': 'The first edition, the text the Carnegie translation follows. Page 338 is misprinted 344. ' + REN +
           ' The print sets circumflex accents (â, ê, ô) where the De legibus has graves. Left out: the censurae, licences and privilege, the indexes, the other chapters.'},
 'transcription': TR.format(id='suarez-defensio-fidei-1613', vol='DFI13', second='19 pages read a second time'),
 'divisions': [
   {'key': 'Tit', 'label': 'Titulus', 'chapterTitle': 'Titulus', 'unitLabel': 'Titulus', 'unitMark': '', 'cite': '{prefix}, title page{page}.'},
   div_front('Ded', 'Dedicatio', 'Serenissimis regibus, ac principibus Romanae, & Catholicae Ecclesiae filiis, ac defensoribus', 'Ded.', 'dedication'),
   div_book('III', 'Liber III', 'III'), div_book('VI', 'Liber VI', 'VI')],
 'viewer': viewer('Suárez, Defensio fidei · 1613', 'III.5.1', 'Search, or go to III.23 § 4', 'Caput', 'Suárez, Defensio fidei (Coimbra 1613)',
                  'defensiofideicat00suar', 'DFI13', 'Coimbra 1613', [('III', 3), ('VI', 6)])}
M['suarez-de-triplici-virtute-1621'] = {
 'author': 'Francisco Suárez', 'title': 'Opus de triplici virtute theologica, fide, spe, et charitate (selections)',
 'short': 'De triplici virtute · 1621', 'imprint': 'Lugduni [Lyon]: sumptibus Iacobi Cardon et Petri Cavellat, 1621', 'date': '1621', 'lang': 'la',
 'witness': {'copy': 'Boston College, Burns Library, archive.org rpfranciscisuare00suar_6',
   'contents': 'The title page (scan 4), the dedication of the Coimbra college to João Manuel, bishop of Viseu (6–7), Baltasar Álvarez to the readers (8–9), '
               'De fide, disputation XVIII (pp. 282–297), "Benevolo lectori" before De spe and De charitate (p. 387), De charitate, disputation XIII, De bello (pp. 481–498). ' + LF,
   'note': 'Published after Suárez\'s death by Baltasar Álvarez. Carnegie translated the Coimbra print of the same year (Nicolau Carvalho, 1621); its one scan found, '
           'at the Universidad de Granada, could not be reached, and the Lyon print stands in for it. De charitate XIII, "Sectio ultima", is section 9, as Carnegie numbers it. '
           'Left out: the approbations and licences, the indexes, the other disputations, "LAVS DEO".'},
 'transcription': TR.format(id='suarez-de-triplici-virtute-1621', vol='TRV21', second='13 pages read a second time'),
 'divisions': [
   {'key': 'Tit', 'label': 'Titulus', 'chapterTitle': 'Titulus', 'unitLabel': 'Titulus', 'unitMark': '', 'cite': '{prefix}, title page{page}.'},
   div_front('Ded', 'Dedicatio', 'Illustrissimo domino D. Ioanni Emmanueli Visensium praesuli', 'Ded.', 'dedication'),
   div_front('Lect', 'Ad lectores', 'Balthasar Alvarus ad lectores pro authore', 'Lect.', 'Álvarez to the readers'),
   div_book('XVIII', 'De fide, disp. XVIII', 'XVIII', 'Sectio', 'De fide, disp. XVIII'),
   div_front('BL', 'Benevolo lectori', 'Benevolo lectori (before De spe and De charitate)', 'BL', 'Benevolo lectori'),
   div_book('XIII', 'De charitate, disp. XIII', 'XIII', 'Sectio', 'De charitate, disp. XIII')],
 'viewer': viewer('Suárez, De triplici virtute · 1621', 'XIII.1.1', 'Search, or go to XIII.4 § 2', 'Sectio', 'Suárez, De triplici virtute (Lyon 1621)',
                  'rpfranciscisuare00suar_6', 'TRV21', 'Lyon 1621', [('XVIII', 18), ('XIII', 13)])}
for ed, m in M.items():
    out = {'format': 'nle-edition/1', 'id': ed, 'version': '1.0', 'changed': '2026-12-18'}
    out.update({k: m[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
    out.update({'text': 'text.json', 'aliases': {}, 'divisions': m['divisions'], 'layers': [], 'reuse': REUSE, 'viewer': m['viewer']})
    json.dump(out, open(os.path.join(ROOT, 'editions', ed, 'edition.json'), 'w'), ensure_ascii=False, indent=1)
    print(ed, len(m['divisions']))
