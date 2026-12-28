# djn_data.py <out data.json> [--units work/djng/units.json]: Pufendorf, De jure naturae et gentium libri octo (Amsterdam 1688;
# Carnegie facsimile of 1934, DLI scan in.ernet.dli.2015.88506; siglum DJN88), from the page transcription
# (texts/pufendorf-de-jure-naturae-1688/DJN88.json; work/djng/tr/DJN88 before export) to a working-edition data.json for
# tools/convert_pufendorf_de_jure_naturae_1688.py.
#  - Units: Tit (the title page); Praef2 (the preface of 1684, "Praefatio alteri editioni praemissa"); Praef1 (the preface of
#    1672, "Lectori benevolo S. P."); I.0.0 ... VIII.0.0 (a book's heading); I.<c>.0 (a chapter's heading and title);
#    I.<c>.<n> (the §§, numbered in sequence within the chapter: where the print misnumbers a § the id takes the number due and
#    the text keeps the printed one; four places, listed in "misprints"); Index (the Index capitum). The prefaces' headings go
#    to the titles.
#  - The chapter's summary (<<SUMMARIUM>>): item n becomes the side title (margin) of § n. An item numbered for several §§
#    ("17. 18.") goes to each of them; a number with a lost figure ("[?]6") takes the number after the item before it.
#  - Reading text: long s as s, line-end hyphens joined, the space the print sets before , . ; : ? ! taken out everywhere
#    (decision 2026-12-23), a space after , ; : and after a stop before a word; accents, e caudata (ę), tildes, "q;", "ij",
#    italics and misprints as printed. The Greek ligature ȣ (ου) written out. Running heads, catchwords and signatures left out;
#    "FINIS. SOLI DEO GLORIA." stays at the end of VIII.12.9.
#  - Page numbers as printed; six misprinted numbers show the page due in brackets ("458 [478]"); unnumbered pages show the page
#    due in brackets ("[1]", the first pages of Books I and V, and p. 529, whose number did not print); the front matter
#    [i]-[viii] (the Carnegie numbering). Page links go to the archive.org scan (leaf = scan).
import sys, os, re, json, glob, collections, html, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
OUT = sys.argv[1]
TID = 'pufendorf-de-jure-naturae-1688'
VOL = 'DJN88'
PB = '<span class="pb" data-pg="%s:%d"> p. %s </span>'
ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
LINK = 'https://archive.org/details/in.ernet.dli.2015.88506/page/n{leaf}/mode/1up'
def _helpers(fn, names):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)).read(); ns = {'re': re, 'html': html}
    for name in names:
        m = re.search(r'^def %s\(.*?(?=^\S)' % name, src, re.S | re.M); exec(m.group(0), ns)
    return [ns[k] for k in names]
esc, _reading, balance = _helpers('off73_data.py', ('esc', 'reading', 'balance'))
flat_i, = _helpers('car24_data.py', ('flat_i',))
GREEK = [('ȣ̓', 'οὐ'), ('ȣ͂', 'οῦ'), ('ȣ', 'ου'), ('ϛ', 'στ'), ('τ\u0303', 'τῶν')]   # ligatures and the abbreviation of τῶν resolved
def reading(t):
    t = unicodedata.normalize('NFC', t)
    for a, b in GREEK: t = t.replace(a, b)
    t = re.sub(r'(\w)-\n<i>', r'<i>\1-\n', t); t = re.sub(r'-</i>\n(\w)', r'-\n\1</i>', t)
    t = flat_i(_reading(t))
    t = re.sub(r' +([,.:;?!])', r'\1', t)
    t = re.sub(r'([,;:])(?=(?:<i>)?[A-Za-zæœÆŒ&\u0370-\u03ff\u1f00-\u1fff])', r'\1 ', t)
    t = re.sub(r'([.?!])(?=(?:<i>)?[A-Za-zæœÆŒ])', r'\1 ', t)
    t = re.sub(r'([.?!]</i>)(?=[A-Za-zæœÆŒ])', r'\1 ', t)
    t = re.sub(r'(\d)\.(?=\d)', r'\1. ', t) if False else t
    return re.sub(r'(\))(?=[A-Za-zæœÆŒ])', r'\1 ', re.sub(r'([,;:])\(', r'\1 (', t))

FRONT = {74: '[i]', 75: '[ii]', 76: '[iii]', 77: '[iv]', 78: '[v]', 79: '[vi]', 80: '[vii]', 81: '[viii]'}
PRINTED = {559: '458 [478]', 672: '561 [591]', 694: '913 [613]', 702: '921 [621]', 857: '766 [776]', 990: '809 [909]'}
SETTLE = [   # (scan, text as transcribed, text as settled, reason): marks of doubt and doubtful readings settled on the images (600 ppi),
             # with the 1672 and 1706 editions (OCR) and the sources quoted as aids. Misprints the image confirms stay as printed.
 (83, 'opific[?]orum', 'opificiorum', 'letter lost in the print; 1706 reads opificiorum'),
 (104, 'mul[?]um', 'multum', 'letter lost; 1672 and 1706 read multum'),
 (104, 'l[?]ge', 'lege', 'letter lost; 1672 and 1706 read lege'),
 (104, 'A[?] in moralibus', 'At in moralibus', 'letter lost; the sense'),
 (106, 'qu[?]d', 'quod', 'letter lost; 1672 and 1706 read quod'),
 (184, 'γ[??]ος', 'γένος', 'ligature broken; Quintus Smyrnaeus 1, ὁμὸν γένος'),
 (207, 'quo[?]vis', 'quoſvis', 'letter lost (a broken long s); the sense'),
 (214, 'Apoſtoli [?].', 'Apoſtoli 1.', 'figure broken; 1 Cor. XI. 14 follows; 1706 reads 1'),
 (215, 'diſtraxiſſen[?]', 'diſtraxiſſent', 'letter lost; the sense'),
 (217, '[juſtitiam?]', 'juſtitiam', 'letters broken; the sense (Plutarch, Agesilaus)'),
 (242, 'pulare[?]', 'pulares', 'last letter faint; the sense (& ut vapulares)'),
 (254, 'divini[?]que', 'diviniſque', 'letter lost; 1706 reads divinisque'),
 (254, 'prim[?]s', 'primis', 'letter lost; the sense'),
 (255, 'deduct[?] ſunt', 'deducta ſunt', 'letter blotted; the sense (ea quae ... deducta sunt)'),
 (255, 'intemperant[?]a', 'intemperantia', 'letter lost; 1672 reads intemperantia'),
 (256, 'd[?]ſignat', 'deſignat', 'letter lost; 1706 reads designat'),
 (259, '[?]ubire', 'ſubire', 'letter broken (long s); 1706 reads subire'),
 (259, 'θά[?]ατον', 'θάνατον', 'letter lost; the sense'),
 (259, '§. [?]9. Illud', '§. 19. Illud', 'figure lost; the § due'),
 (260, 'ἑαυ[??] [?]ίκην', 'ἑαυτῷ δίκην', 'letters lost; Plato, Laws IX 873c'),
 (261, 'feſtinand[?]', 'feſtinandi', 'letter lost; Tacitus, Ann. VI 29'),
 (261, '[Hoſtem?]', 'Hoſtem', 'letters broken; 1672; Martial II 80'),
 (263, '[?]6 <i>De defen', '16 <i>De defen', 'figure lost; the item due'),
 (263, '[?]7.18.', '17.18.', 'figure lost; the item due'),
 (263, 'F[?]ebit', 'Flebit', 'letter lost; Horace, Sat. II 1 46; 1706 reads Flebit'),
 (264, 'm[?]lle', 'malle', 'letter lost; the sense'),
 (273, 'ſolic[?]tantum', 'ſolicitantum', 'letter lost; the print has -tantum (1672: solicitantem), kept as printed'),
 (311, 'ſt[?]ſſimam', 'ſtiſſimam', 'letter lost (inju-ſtiſſimam); 1672'),
 (311, 'ſuperb[?]re', 'ſuperbire', 'letter lost; 1672'),
 (312, 'pat[?].', 'pati.', 'letter lost; the sense'),
 (313, '[avaræ?]', 'avaræ', 'letters broken; Horace, Carm. IV 9 37; 1706'),
 (339, 'γιγνομέ[?]ων', 'γιγνομένων', 'letter lost; the sense'),
 (342, '[cogitationes?]', 'cogitationes', 'letters broken; Cicero, Pro Roscio Am. 67'),
 (342, '[?]ane [?]arci', 'ſane parci', 'letters lost; 1672 and 1706; Horace, Carm. I 34'),
 (342, 'conſult[?]', 'conſulti', 'letter lost; 1672 reads consulti'),
 (343, 'ſepo[?]uiſſe', 'ſepoſuiſſe', 'fourth letter tall (long s); the sense; 1672 reads seposuisse'),
 (353, 'qu[?]a', 'quia', 'letter lost; 1672'),
 (353, 'ſile[?]e', 'ſilere', 'letter broken; the sense'),
 (356, 'elic[?],', 'elici,', 'letter lost; 1706'),
 (365, '[negat?]', 'negat', 'last letters lost; 1706 reads negat'),
 (398, 'arti[...]ces', 'artifices', 'letters lost; 1672'),
 (401, 'aux[?]lium', 'auxilium', 'letter lost; 1672'),
 (401, 'ſuſtineb[?]t', 'ſuſtinebat', 'letter lost; the sense'),
 (409, 'inſid[?]oſis', 'inſidioſis', 'letter lost; the sense'),
 (409, 'inj[?]ciendo', 'injiciendo', 'letter lost; 1706'),
 (415, 'ἐ[?]απατῆσαι', 'ἐξαπατῆσαι', 'letter lost; the sense'),
 (425, 'l. 1[?] Add.', 'l. 18 Add.', 'second figure small and broken, read 8 on the image'),
 (458, 'poſsidendi [?]es', 'poſsidendi res', 'letter lost; the sense'),
 (458, '[Illam?]', 'Illam', 'letters broken; the image'),
 (461, 'μεγίστ[?]', 'μεγίστου', 'the print has the ου ligature (Plato has μεγίστη); kept as printed'),
 (469, '[?]artem', 'partem', 'letter lost; the sense'),
 (485, '[deſtinatæ?]', 'deſtinatæ', 'letters broken; 1672'),
 (485, '[addat?]', 'addet', 'last letters lost; 1672 and 1706 read addet'),
 (490, 'comparatum [?]it', 'comparatum it', 'no letter lost; 1672 reads comparatum it'),
 (502, '[haud?]quidquam', 'haudquidquam', 'first letter broken; the image'),
 (514, '[Abunde?]', 'Abunde', 'letters broken; Pliny, Panegyricus'),
 (517, 'devinciend[?]', 'devinciendi', 'letter lost; 1706'),
 (524, '[maleficia?]', 'maleficia', 'letters broken; 1672 and 1706'),
 (526, 'd[?]-', 'do-', 'the image and 1706 read do-mo (misprint for demo), kept as printed'),
 (529, 'f[?]-', 'fa-', 'letter lost; 1706 reads facti'),
 (550, '[removeas?]', 'removeas', 'letters broken; 1672'),
 (550, 'a[?] ferrum', 'ac ferrum', 'letter lost; 1672 and 1706'),
 (550, 'inc[...]ndarint', 'incolæ abundarint', 'letters lost; 1672 and 1706'),
 (551, '[qui?]', 'qui', 'letter lost; the sense'),
 (566, '2. [?]. 4.', '2. 3. 4.', 'figure lost; the sequence'),
 (634, 'adeoq; [...] [?]ræſciſſet', 'adeoq; ſi præſciſſet', 'letters lost; the sense'),
 (635, 'meretrici[?]', 'meretricis', 'letter lost; 1706'),
 (638, 'magn[?]r.', 'magnor.', 'letter lost; 1672'),
 (639, 'po[?]eſt', 'poteſt', 'letter lost; 1672 and 1706'),
 (640, 'imp[?]eri', 'impleri', 'letter lost; 1706'),
 (647, 'U[?] autem', 'Ut autem', 'letter lost; the sense'),
 (648, 'uti [?]d-', 'uti ad-', 'letter lost; 1706 reads adversari-'),
 (649, 'dec[?]ſionem', 'deciſionem', 'letter lost; the sense'),
 (660, 'ἄφρουρον, [??] δὲ', 'ἄφρουρον, τὸν δὲ', 'word lost; Aristotle, Pol. II 9 1270b'),
 (687, 'νάπτ[??] τοῦ γ[??]η', 'νάπτει τοῦ γένη', 'ligatures broken; the sense (συνάπτει ... γένη, gentes conciliat)'),
 (691, 'r[?][?]ionem', 'rationem', 'letters lost; the sense'),
 (693, 're[?]inuerunt', 'retinuerunt', 'letter lost; the sense'),
 (696, '& [?]llo', '& illo', 'letter lost; 1706'),
 (703, 'h[?]c ſolus', 'hic ſolus', 'letter lost; 1672 and 1706'),
 (710, 'ſci[?] non', 'ſcil. non', 'letter lost; the image'),
 (733, 'φαυλό[?]ατο', 'φαυλότατον', 'letters broken; Polybius XVIII 15'),
 (773, 'C[??] vero', 'Cum vero', 'letters lost; 1672'),
 (789, 'Divitibu[?]que', 'Divitibuſque', 'letter lost; the sense'),
 (789, '[?]peciem', 'ſpeciem', 'letter lost; the sense'),
 (794, 'ἔχ[?] δι', 'ἔχει δι', 'ligature; the image'),
 (808, '[aſſeruerit?]', 'aſſeruerit', 'letters broken; 1672'),
 (809, '[addere?]', 'addere', 'letters broken; 1672'),
 (818, 'Qu[?] ſpectat', 'Quo ſpectat', 'letter lost; 1672'),
 (821, '§. [?]7 Enimvero', '§. 17 Enimvero', 'figure lost; the § due; 1672'),
 (848, '[debuiſſet?]', 'debuiſſet', 'letters broken; Spartianus, Caracalla'),
 (867, 'ſerv[?]s', 'ſervis', 'letter lost; the sense'),
 (869, 'indic[?]ſſe', 'incidiſſe', 'letters broken; 1672 reads incidisse'),
 (872, 'ſimpl[?]cium', 'ſimplicium', 'letter lost; the sense'),
 (875, 'ſ[?]rium', 'ſarium', 'letter lost (neceſ-ſarium); 1672'),
 (876, 'facie[?]t', 'facient', 'letter lost; 1672'),
 (995, 'exolutum [?]at', 'exolutum ibat', 'letters lost; 1672 reads ibat'),
 (996, 'cor[?]atus', 'cordatus', 'letters broken; the image and the sense'),
 (996, 'ſalute[?]', 'ſalutem', 'letter lost; the sense'),
 (402, '§. [1]0.', '§. 10.', 'figure faint; the § due'),
 # word readings settled on the image (as printed, misprints kept)
 (84, 'reluctantem', 'reluctartem', 'the print reads reluctartem (misprint), kept'),
 (99, 'ὅτι τὸ', 'ἐπὶ τὸ', 'the ligature is ἐπὶ (D. 1.3.3, Theophrastus)'),
 (109, 'corrupto', 'corrupro', 'the print reads corrupro (misprint), kept'),
 (121, 'Utræque', 'Utraque', 'the print reads Utraque, as the catchword Utra-'),
 (134, 'Ε᾽ργον', 'Ἔργον', 'capital epsilon with breathing and accent'),
 (136, 'homo eum comparaverit', 'homo cum comparaverit', 'the print reads cum'),
 (137, 'eum pœnas', 'cum pœnas', 'the print reads cum (misprint for eum), kept'),
 (209, 'quiapiam', 'quidpiam', 'the image reads quidpiam'),
 (362, 'alus', 'aliis', 'the dots of ii are lost; 1706 reads aliis'),
 (511, 'luctanti', 'lactanti', 'the print reads lactanti (misprint; catchword luctan-), kept'),
 (902, 'omnia paria', 'omnia parta', 'the print reads parta, kept'),
]
SLIPS = [   # written by djn_slipcheck.py apply (103): slips of the transcription settled on the 1688 images, after the two slip readings
 (98, 'ων τῶν ἀν', 'ων ταῖς ἀν', 'image: abbreviated; the mark over the τ is taller and stacked, unlike the τ̃ for τῶν elsewhere in these lines, so it probably stands for ταῖς, but the scale mak (I.2.4, p0054)'),
 (114, 'c 4[?]', 'c 42', 'the OCR reads c42 (I.3.11, p0097)'),
 (128, 'αὐτοπώρῳ ἐςὶ', 'αὐτοπώρῳ ἐστὶ', 'the στ ligature, transcribed as ς'),
 (131, 'ἀκούσιόν ἐςιν', 'ἀκούσιόν ἐστιν', 'the στ ligature, transcribed as ς'),
 (133, 'προςτάττοι', 'προστάττοι', 'the στ ligature, transcribed as ς'),
 (143, 'aliene', 'alienæ', 'image: The final letter is the italic æ, wider than an e and shaped like the æ elsewhere in this italic. (I.6.5, p0192)'),
 (148, 'extrinſeca', 'extrinſecæ', 'image: The final letter is the italic æ, partly blotted; doubtful. (I.6.10, p0200)'),
 (161, 'Eninvero', 'Enimvero', 'image: The letter after Eni has three minims, an m with a faint first stroke, not n. (I.7.5, p0235)'),
 (162, 'ἔρινννυς', 'ἔριννυς', 'image: The word has the same glyphs as ἐριννύσιν in the same line, two nu after the iota; the type is cramped. (I.7.5, p0239)'),
 (169, 'cæde perdu-\nellum', 'cæde per du-\nellum', 'a word space stands between per and du- (I.7.13, p0272)'),
 (188, 'ſapidiſsimam-\nquamque', 'ſapidiſsimam,\nquamque', 'a comma stands at the line end, not a hyphen (II.2.2, p0311)'),
 (197, 'ἐπεὶ γὰρ κατὰ φύσιν ἡδὺ', 'ἐπεὶ τὸ κατὰ φύσιν ἡδὺ', 'one abbreviated word stands between ἐπεὶ and κατὰ: τὸ, not γὰρ (II.2.7, p0343)'),
 (198, 'conſideret', 'confideret', 'image: The long letter in the italic word has a crossbar (f). (II.2.8, p0350)'),
 (198, '<i>Cic. Off.</i> [?] <i>injurias</i>', '<i>Cic. Off.</i> <i>injurias</i>', 'no book figure is printed (II.2.8, p0354)'),
 (214, '6. ἅ, τι γὰρ', '6. ἕ, τι γὰρ', 'the print reads ἕ (for ὅ) (II.3.9, p0388)'),
 (217, 'Strateg</i> l. [...] an', 'Strateg</i> l. .. an', 'only stops are printed after l. (II.3.10, p0399)'),
 (251, 'Laért.', 'Laert.', 'no mark stands over the e (II.4.12, p0473)'),
 (254, 'præſidentia', 'præfidentia', 'image: The italic letter appears to have a full crossbar (f), not the long s. (II.4.13, p0485)'),
 (258, ' Qam ', ' Quam ', 'the OCR reads it (II.4.16, p0504)'),
 (258, 'Undé', 'Unde', "image: The slanted stroke stands in the space after the word, like the stray strokes in 'suam cuique' and 'est alienae' in the same crop; it is not an accent ov (II.4.16, p0505)"),
 (259, '[?]8', '28', 'image: The first figure is barely inked; the faint trace fits a 2, but the reading is uncertain. (II.4.18, p0509)'),
 (261, '[?]5', '15', 'image: The first figure is very faint; the small trace and the space fit a 1. (II.4.19, p0510)'),
 (264, 'f[??]et', 'foret', "image: The middle letters are faint; the traces and the space between f and et fit 'or'. (II.5.2, p0520)"),
 (285, 'ferius', 'feriis', "image: The type is worn; the two strokes after r look like separate i's, not a joined u. (II.6.2, p0609)"),
 (340, 'inſipienter', 'inſipientes', 'image: The italic word ends in -entes; the second i is faint. (III.4.4, p0775)'),
 (373, '1[?]', '14', 'image: the second figure is broken; only a stem and a dot to its left remain, which fits a damaged 4. (III.7.4, p0869)'),
 (401, '[propter?] [certas?] [circumſtantias?]', 'propter certas circumſtantias', 'image: The three words are very faintly inked, but the visible strokes support this reading. (IV.1.9, p0949)'),
 (401, 'Iude', 'Inde', 'image: as proposed (IV.1.9, p0952)'),
 (401, '[<i>ſublata?</i>] <i>ſit omnis</i> [<i>ſimulatio?</i>]', '<i>ſublata ſit omnis ſimulatio</i>', 'faintly inked; the strokes support the reading (IV.1.9, p0953)'),
 (402, 'falſiloqui[a n]on', 'falſiloquia non', 'image: The letters ia n are blotted, but the visible strokes support this reading. (IV.1.9, p0958)'),
 (405, 'πλεονεξία', 'πλεονεξίας', 'image: The final alpha has a joined tail that reads as the ας ligature; it could also be a stray comma. (IV.1.13, p0968)'),
 (415, 'prælect.</i> [?]. §. 6.', 'prælect.</i> . §. 6.', 'no figure is printed (IV.2.2, p0994)'),
 (415, 'προςάπτετε', 'προσάπτετε', 'the στ ligature, transcribed as ς'),
 (422, 'Interviſſet enim', 'Interviiſſet enim', 'two i-strokes stand between v and ſſ; no e is printed (IV.2.7, p1019)'),
 (466, 'præ ſe', 'præciſe', 'the print reads præciſe; the c is plain, the i faint (IV.5.8, p1130)'),
 (467, 'cluear', 'clueat', 'image: The last letter has the crossbar of a t, but it is faint. (IV.5.9, p1136)'),
 (474, 'Principii', 'Principis', 'the OCR reads it (IV.6.7, p1154)'),
 (477, 'maleſica', 'malefica', "image: The start of the word is damaged; the letter after 'le' shows the crossbar of an italic f. (IV.6.12, p1166)"),
 (479, 'l. [?]. c. 15.', 'l. 2. c. 15.', 'the faint figure reads 2 (IV.6.13, p1171)'),
 (491, '10. l. 1[?]. l. 12.', '10. l. 1. l. 12.', 'a blank gap follows the 1: the second figure did not print (IV.8.7, p1205)'),
 (491, 'l. 1[?]. §', 'l. 13. §', 'image: The second figure is faint; its strokes support 3. (IV.8.7, p1206)'),
 (491, '6[?]', '62', 'image: The second figure is broken to two dots; the strokes fit 2 best. (IV.8.7, p1207)'),
 (493, '[?]8', '38', 'image: The first figure is broken but shows the descending shape of 3, as in the 39 beside it. (IV.8.11, p1210)'),
 (493, '. 3[?]. ', '. 33. ', 'image: The second figure is faint, with only its top and descending tail showing; the strokes fit a broken 3. (IV.8.11, p1215)'),
 (506, 'Βιςόνων', 'Βιστόνων', 'image: The print has the στ ligature, not a sigma. (IV.10.9, p1250)'),
 (506, 'νοςήσαιμι', 'νοστήσαιμι', 'image: The print has the στ ligature, not a sigma. (IV.10.9, p1251)'),
 (508, ' Διαθέσθαι ', ' διαθέσθαι ', 'image: The print has the lower-case δια ligature, whose δ is shaped like a capital Δ. (IV.11.3, p1260)'),
 (508, ' Διαθέσθαι,', ' διαθέσθαι,', 'image: The print has the lower-case δια ligature, whose δ is shaped like a capital Δ. (IV.11.3, p1261)'),
 (508, 'ἔξεςι', 'ἔξεστι', 'image: The print has the στ ligature, not a sigma; the ξ is faint. (IV.11.3, p1262)'),
 (508, 'Διαδοχὰς', 'διαδοχὰς', 'image: The print has the lower-case δια ligature, whose δ is shaped like a capital Δ. (IV.11.3, p1264)'),
 (510, ', qui d', ', quid d', 'image: The line is faint, but a d is visible after qu and before de. (IV.11.7, p1270)'),
 (512, 'ἀγχιςείαν', 'ἀγχιστείαν', 'image: The print has the joined στ ligature (ϛ), which reads as στ. (IV.11.9, p1290)'),
 (515, 'ὅςις', 'ὅστις', 'image: The print has the joined στ ligature (ϛ), which reads as στ. (IV.11.15, p1314)'),
 (522, ' ἐςὶ ', ' ἐστὶ ', 'image: The print has the joined στ ligature (ϛ), not a final sigma; read as ἐστὶ. (IV.12.3, p1352)'),
 (541, 'Conſ', 'Conf', 'image: The letter has a crossbar through the stem (f), not long s. (V.1.5, p1425)'),
 (549, 'Numis', 'Numus', 'image: The letter after m has two minims and no dot, so it reads u, not i. (V.1.12, p1447)'),
 (574, 'Add §. [?] <i>Inſt.', 'Add §. . <i>Inſt.', 'no figure is printed (V.4.7, p1498)'),
 (592, 'ſint admo-\ndum', 'ſint ad mo-\ndum', 'a word space stands between ad and mo- (V.7.7, p1536)'),
 (597, 'ἀπατητόν', 'ἀπατηλόν', 'image: The letter after eta looks like lambda, not like the tau of the following τε. (V.7.10, p1553)'),
 (635, 'p[?]orum', 'ipſorum', 'image: The i and the long s are faint or broken (a wide gap before p and a fragment between p and o); the visible strokes and spacing fit ipsorum. (V.12.18, p1620)'),
 (648, '15[?]5', '1585', 'image: The third figure is broken; only a small raised loop shows, which fits the top of an old-style 8 (6 is not ruled out). (V.13.9, p1648)'),
 (650, 'fida', 'fidæ', 'image: The italic ending looks like the ae ligature, not a; it is small and could be read as e. (V.13.9, p1652)'),
 (659, 'veſut', 'velut', 'the OCR reads it (VI.1.7, p1672)'),
 (660, 'Ὅς τις ἅπαξ', 'Ὅ στις ἅπαξ', 'the print sets Ὅ, a space, then the στ ligature (VI.1.7, p1674)'),
 (670, '[?]e', 'ſe', 'image: Only the foot of the first letter printed; it is probably a long s. (VI.1.15, p1699)'),
 (672, 'Ariovifto', 'Arioviſto', 'image: The letter before t looks like long s in the st ligature, as in Christiani, not f; the image is small. (VI.1.16, p1703)'),
 (687, 'αἴρας', 'ἄρας', 'image: No iota is visible between alpha and rho; the breathing and accent stand over the alpha. (VI.1.26, p1737)'),
 (698, 'τέ ἐςι', 'τέ ἐστι', 'the στ ligature, transcribed as ς'),
 (699, 'ἀθεμιςίαν', 'ἀθεμιστίαν', 'the στ ligature, transcribed as ς'),
 (702, 'deducendum', 'deducendam', 'the OCR reads it (VI.2.2, p1791)'),
 (702, 'ςῆναι', 'στῆναι', 'the στ ligature, transcribed as ς'),
 (702, 'ὑποςάσης', 'ὑποστάσης', 'the στ ligature, transcribed as ς'),
 (703, 'ὅςις', 'ὅστις', 'the στ ligature, transcribed as ς'),
 (707, 'δυσμεταχειριςότατον', 'δυσμεταχειριστότατον', 'image: The print has the στ ligature (ϛ), which the transcription renders as ς elsewhere too (ςῆναι, ἐςι); read as στ by rule. (VI.2.6, p1805)'),
 (710, ' pater,', ' patet,', 'image: The final letter has the cross-stroke of a t; compare pater with r in the next line. (VI.2.9, p1821)'),
 (729, 'viro', 'vero', 'the OCR reads it (VII.1.2, p1871)'),
 (782, 'ςρατὸς', 'στρατὸς', 'image: The first glyph is the joined στ ligature (ϛ), not a plain sigma. (VII.5.3, p2015)'),
 (790, 'Calibrum', 'Calabrum', 'image: The italic reads Calabrum. (VII.5.11, p2035)'),
 (790, 'τούτων ἐςίν', 'τούτων ἐστίν', 'the στ ligature, transcribed as ς'),
 (790, 'ἕκαςοι', 'ἕκαστοι', 'the στ ligature, transcribed as ς'),
 (790, 'ςάναι', 'στάναι', 'the στ ligature, transcribed as ς'),
 (790, 'ὀνήϊςος ἔςω', 'ὀνήϊστος ἔστω', 'the στ ligature, transcribed as ς'),
 (805, 'i ex q', 'i rex q', 'image: A faint, broken letter stands between Si and ex, probably r (Si rex), as in Sirex in the line above. (VII.6.3, p2064)'),
 (809, '[princi]pum', 'principum', 'image: The start of the line is damaged; only faint strokes stand before pum, and they fit princi. (VII.6.7, p2076)'),
 (827, 'l. [?] c. 3.', 'l. . c. 3.', 'no figure is printed (VII.7.7, p2143)'),
 (853, 'pœna eo-\nrum', 'pœna co-\nrum', 'the print reads co-rum (no crossbar of e) (VIII.1.1, p2224)'),
 (857, 'νενόμιςο', 'νενόμιστο', 'image: The print has the st ligature (stigma form) before the omicron, which stands for sigma-tau. (VIII.1.3, p2241)'),
 (859, 'ἔςιν', 'ἔστιν', 'image: The print has the st ligature (stigma form) before the iota, which stands for sigma-tau. (VIII.1.5, p2248)'),
 (877, 'caluminæ', 'caluminę', 'the word ends in ę, not æ (VIII.3.4, p2316)'),
 (882, 'Minoè', 'Minoë', 'image: Two dots (a diaeresis) stand over the e, not a grave. (VIII.3.7, p2328)'),
 (892, 'l [?]. cap. 6.', 'l . cap. 6.', 'no figure is visible (VIII.3.16, p2370)'),
 (895, 'hahebat', 'habebat', 'image: The third letter looks closed like b at this scale, so the word reads habebat. (VIII.3.17, p2377)'),
 (896, 'pæna', 'pœna', 'image: The ligature is small but looks like œ, the same as in the pœnæ just before it. (VIII.3.17, p2381)'),
 (910, 'occidi oportet.</i>', 'occidi oporteret.</i>', 'the print reads oporteret; no non (VIII.3.27, p2447)'),
 (927, 'Φανήσομαι', 'φανήσομαι', 'image: This is the same tall phi the print uses for lowercase φ elsewhere (βλασφεμίας, φάμεν), not a distinct capital. (VIII.4.10, p2523)'),
 (928, 'levior miſeria Arria-', 'levior miſeriæ Arria-', 'the print reads miſeriæ, with no stop (VIII.4.12, p2528)'),
 (928, 'ἀρεστ[?][?]', 'ἀρεστόν', 'image: Faint; the ending reads as ον with an accent after στ ligature, and τὸν is abbreviated; the accent form is uncertain. (VIII.4.12, p2530)'),
 (948, 'γενναάδας', 'γεννάδας', 'image: only one alpha (with acute) stands between the double nu and delta (VIII.4.31, p2614)'),
 (950, 'tranſmitterè', 'tranſmittere', 'image: the mark over the final e looks like a speck of ink rather than a grave accent; uncertain (VIII.5.1, p2629)'),
 (957, ' τ̃ ', ' τῶν ', 'image: The print has the abbreviation τ with a circumflex above, which stands for τῶν. (VIII.5.8, p2665)'),
 (986, 'προςάγματα', 'προσάγματα', 'the στ ligature, transcribed as ς'),
 (987, 'περὶ', 'παρὰ', 'image: The ligature is small; it reads as the par- abbreviation ending in alpha with grave, not iota. (VIII.9.3, p2738)'),
 (1004, '<i>terfugere, aut', '<i>terfugerè, aut', 'a grave stands over the last e (VIII.11.7, p2800)'),
]
SETTLE = SETTLE + SLIPS
DOUBTS = [   # the marks of doubt, doubtful readings and στ ligatures read again on the 1688 images beside 1672 and 1706 (djn_doubts.py,
             # Claude Opus, 2026-12-28; work/djng/doubts/out_1.json, out_2.json). Applied after SLIPS. The other 15 marks of doubt stay.
 (283, 'l.</i> [?]. c. 19.', 'l.</i> 6. c. 19.', 'the damaged italic figure has the shape of a 6 with its loop broken; 1706 reads 6 (II.5.18)'),
 (365, 'quam [?] ſubjungit', 'quam <i>Is</i> ſubjungit', 'italic Is (Cicero), as 1672 and 1706 print (III.6.11)'),
 (415, 'προσάπτετε', 'προστάττετε', 'the στ ligature and then the ττ ligature, not πτ: the print reads προστάττετε; 1672 προσ-τάττετε (IV.2.2)'),
 (950, 'tranſmittere', 'tranſmitterè', 'a grave stands over the final e, shaped like the grave of ſubterfugerè on scan 1004: kept as printed (VIII.5.1)'),
 (986, 'προσάγματα', 'προστάγματα', 'the στ ligature: the print reads προστάγματα (VIII.9.3)'),
]
SETTLE = SETTLE + DOUBTS

def pages():
    f = os.path.join(ROOT, 'texts', TID, VOL + '.json')
    P = json.load(open(f))['pages'] if os.path.exists(f) else [json.load(open(x)) for x in sorted(glob.glob(WORK + '/djng/tr/%s/s*.json' % VOL))]
    return sorted(P, key=lambda p: int(p['scan']))

def label(p):
    s = int(p['scan']); pg = (p.get('page') or '').strip()
    if s in FRONT: return FRONT[s]
    if s in PRINTED: return PRINTED[s]
    return pg or '[%d]' % (s - 81)

secs = []; titles = {}; problems = []; misprints = []; summ = {}; settled = 0
def new(uid, kind, book, chap, para, **kw):
    x = dict({'id': uid, 'book': uid.split('.')[0], 'chap': str(chap), 'para': str(para), 'kind': kind, 'raw': [], 'pages': [], 'b': book}, **kw)
    secs.append(x); return x
def put(x, text, s, printed, para=False):
    if not x['pages'] or x['pages'][-1]['scan'] != s:
        if x['raw']: x['raw'].append(('pb', VOL, s, printed))
        x['pages'].append({'vol': VOL, 'scan': s, 'printed': printed})
    if para and x['raw'] and any(r[0] == 't' for r in x['raw']): x['raw'].append(('para',))
    if x['raw'] and x['raw'][-1][0] == 't' and x['raw'][-1][3] == s: x['raw'][-1] = ('t', x['raw'][-1][1] + '\n' + text, VOL, s)
    else: x['raw'].append(('t', text, VOL, s))

cur = None; mode = None; book = chap = 0; head = []; ppara = False; last_n = 0; split = None
norm = lambda x: re.sub(r'<[^>]+>|[\s\-]', '', x).replace('ſ', 's')
for p in pages():
    s = int(p['scan']); body = p.get('body', '')
    if p.get('kind') == 'blank' and not body.strip(): continue
    for sc, old, new_, why in SETTLE:
        if sc == s:
            assert body.count(old) == 1, (s, old); body = body.replace(old, new_); settled += 1
    printed = label(p)
    lines = body.rstrip().split('\n')
    if len(lines) > 1 and p.get('catch') and norm(lines[-1]) == norm(p['catch']): lines = lines[:-1]; problems.append('scan %d: last line is the catchword, dropped' % s)
    if s == 74: cur = new('Tit', 'title', 0, 0, 0, div='Tit'); mode = 'TEXT'
    for i, ln in enumerate(lines, 1):
        st = ln.strip()
        m = re.match(r'<<([A-Z§]+)(?: (\d+))?>>$', st)
        if m:
            k = m.group(1); n = int(m.group(2)) if m.group(2) else None
            if k == 'PRAEFATIO':
                key = {1684: 'Praef2', 1672: 'Praef1'}[n]; cur = new(key, 'front', 0, 0, 0); mode = 'PH'; head = []
            elif k == 'P':
                if mode == 'PH': titles[cur['id']] = '\n'.join(head); mode = 'TEXT'; ppara = False
                else: ppara = True
            elif k == 'LIBER':
                book = n; chap = 0; mode = 'HEAD'
                if book != len([x for x in secs if x['kind'] == 'heading' and x['chap'] == '0']) + 1: problems.append('scan %d: LIBER %d out of order' % (s, n))
                cur = new('%s.0.0' % ROM[book], 'heading', book, 0, 0)
            elif k == 'CAPUT':
                chap = n; mode = 'HEAD'; last_n = 0
                cur = new('%s.%d.0' % (ROM[book], chap), 'heading', book, chap, 0)
            elif k == 'SUMMARIUM': mode = 'SUM'; summ[(book, chap)] = []
            elif k == '§':
                mode = 'TEXT'; seq = last_n + 1; last_n = seq
                nxt = lines[i].strip() if i < len(lines) else ''
                r = re.match(r'(?:<i>)?§\s*[.,]?\s*(\d+)\s*[.,]?', nxt)
                if n != seq: misprints.append('%s.%d: § %d printed "§. %d." (scan %d, p. %s)' % (ROM[book], chap, seq, n, s, printed))
                if seq > 1 and not r: problems.append('scan %d: § %d opens without its number: %s' % (s, n, nxt[:30]))
                elif r and int(r.group(1)) != n: problems.append('scan %d: marker § %d, printed %s' % (s, n, r.group(0)))
                prev = cur; cur = new('%s.%d.%d' % (ROM[book], chap, seq), 'section', book, chap, seq, printedNo=n)
                if not r and seq > 1: split = (n, prev)
            elif k == 'INDEX': cur = new('Index', 'contents', 0, 0, 0); mode = 'IH'; head = []
            continue
        if not st: continue
        if split:   # the § begins inside the line ("... paneg. §. 6. Circa"): the words before it stay with the § before
            n, prev = split; split = None
            j = re.search(r'§\s*\.?\s*%d\s*[.,]' % n, ln)
            if j and j.start() > 0:
                put(prev, ln[:j.start()].rstrip(), s, printed); ln = ln[j.start():]; st = ln.strip()
                problems[:] = [q for q in problems if not q.startswith('scan %d: § %d opens without' % (s, n))]
                misprints.append('%s: begins inside a line (scan %d)' % (cur['id'], s))
        if mode == 'PH': head.append(st); continue
        if mode == 'SKIP': continue
        if cur is not None and cur['id'] == 'Index' and st.startswith('INDEX RERUM'): mode = 'SKIP'; continue
        if mode == 'IH':
            head.append(st)
            if st.startswith('INDEX'): titles['Index'] = st; mode = 'TEXT'
            continue
        if mode == 'SUM': summ[(book, chap)].append((s, ln)); continue
        if cur is None: problems.append('scan %d line %d: text outside a unit: %s' % (s, i, st[:40])); continue
        para = ppara; ppara = False
        if cur['id'] == 'Index' and re.match(r'(?:<i>)?(?:CAP\.?\s*I\b|[IVX]+\.\s|LIBER\s)', st): para = True
        if cur['kind'] == 'heading' and cur['raw'] and not cur['raw'][-1][1].rstrip().endswith('-'): para = True   # each heading line its own line
        put(cur, ln, s, printed, para=para)
    if mode == 'HEAD' and p.get('kind') == 'text': pass

# summaries: item n is the side title of § n
for (b, c), ls in summ.items():
    items = []; prev = 0; split = []
    for s, ln in ls:   # an item that begins inside a line ("7. <i>Quid inter regnum,</i> 8. <i>& inter reges.</i>")
        for k, part in enumerate(re.split(r'(?<=</i>)\s+(?=\d+\.\s*<i>)', ln)): split.append((s, part))
    for s, ln in split:
        m = re.match(r'\s*(?:<i>)?((?:\[\?\])?\d*(?:\s*[.,]\s*\d+)*)\s*[.,]?\s*(.*)$', ln)
        numpart = m.group(1) if m and re.search(r'\d|\[\?\]', m.group(1) or '') and (m.group(1).strip()[:1].isdigit() or m.group(1).startswith('[?]')) else ''
        if numpart:
            nums = [int(x) for x in re.findall(r'\d+', numpart)]
            if numpart.startswith('[?]'): nums = [prev + 1] + nums[1:]
            if nums[0] <= prev:
                misprints.append('%s.%d: summary item %d printed "%s" (scan %d)' % (ROM[b], c, prev + 1, numpart, s)); nums = [prev + 1 + k for k in range(len(nums))]
            items.append([nums, (ln[:m.start(2)].count('<i>') and '<i>' or '') + m.group(2)]); prev = max(nums)
        elif items: items[-1][1] += '\n' + ln
        else: problems.append('%s.%d: summary line before the first item: %s' % (ROM[b], c, ln[:40]))
    units = {int(x['para']): x for x in secs if x['kind'] == 'section' and x['b'] == b and x['chap'] == str(c)}
    covered = set()
    for nums, txt in items:
        t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', reading(txt))).strip()
        for k in nums:
            covered.add(k)
            if k in units: units[k]['summary'] = (units[k].get('summary', '') + ' ' + t).strip()
            else: problems.append('%s.%d: summary item %d has no §' % (ROM[b], c, k))
    top = max(covered) if covered else 0
    if top != len(units): problems.append('%s.%d: summary numbers up to %d, %d §§' % (ROM[b], c, top, len(units)))
    gaps = sorted(set(range(1, len(units) + 1)) - covered)
    if gaps: problems.append('%s.%d: §§ the summary does not number: %s' % (ROM[b], c, gaps))

def to_html(x):
    out = ''; pbs = []
    for r in x['raw']:
        if r[0] == 'para': out = out.rstrip() + ' \x01 '; continue
        if r[0] == 'pb':
            pbs.append(PB % (r[1], r[2], r[3]))
            if re.search(r'(\w)-\s*(</i>)?\s*$', out): x['_hold'] = len(pbs) - 1
            else: out = out.rstrip() + ' \x00%d\x00 ' % (len(pbs) - 1)
            continue
        t = balance(esc(reading(r[1])))
        if '_hold' in x:
            k = x.pop('_hold'); m = re.search(r'(\w)-\s*(</i>)?\s*$', out)
            w = re.match(r'(<i>)?([\w\u0300-\u036f]+)(.*)', t.lstrip(), re.S)
            if w and w.group(2)[:1].islower():
                ital = bool(m.group(2) and w.group(1))
                close = '</i>' if m.group(2) and not w.group(1) else ''
                rest = w.group(3).lstrip(); word = w.group(2)
                pm = re.match(r'([.,;:?!)]+)\s*', rest)   # a stop after the word goes before the page break
                if pm and not ital: word += pm.group(1); rest = rest[pm.end():]
                if w.group(1) and not m.group(2): rest = '<i>' + rest
                out = out[:m.start(1) + 1] + word + close + ('</i> \x00%d\x00 <i>' if ital else ' \x00%d\x00 ') % k + rest; continue
            out = out.rstrip() + ' \x00%d\x00 ' % k
        out += t if out.endswith(' ') or not out else ' ' + t
    out = flat_i(re.sub(r'[ \t\n]+', ' ', out).strip())
    # a stop set at the head of a page goes before the page break ("accusatur</i> | <i>, quod" -> "accusatur</i>, | <i>quod")
    out = re.sub(r'<i></i>', '', out)
    out = re.sub(r'\s*\x00(\d+)\x00\s*(<i>)?([.,;:?!]+)\s*', lambda m: m.group(3) + ' \x00%s\x00 ' % m.group(1) + (m.group(2) or ''), out)
    out = re.sub(r'\s*\x00(\d+)\x00\s*', lambda m: ' ' + pbs[int(m.group(1))], out)
    out = re.sub(r'\s*\x01\s*', ' <span class="para"></span>', out)
    out = re.sub(r'(</i>) +([,.:;?!])', r'\1\2', out)
    return re.sub(r'(<span class="pb"[^>]*>[^<]*</span>) +(?!<span)', r'\1', re.sub(r'<i></i>', '', out))   # no space after a page break
def title(v): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', reading(v.strip()))).strip()

out = []
for x in secs:
    h = to_html(x).strip()
    if x['kind'] == 'heading':
        plain = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="pb"[^>]*>.*?</span>', '', h))).strip()
        titles[x['book'] if x['chap'] == '0' else '%s.%s' % (x['book'], x['chap'])] = plain
    for pg in x['pages']: pg['leaf'] = pg['scan']; pg['z'] = LINK.format(leaf=pg['leaf'])
    rec = {'id': x['id'], 'book': x['book'], 'chap': x['chap'] if x['book'] in ROM[1:] else '0', 'para': x['para'], 'kind': x['kind'], 'html': h,
           'pages': x['pages'], 'notes': [], 'margin': x.get('summary', ''), 'citedBy': []}
    if x.get('printedNo') and x['printedNo'] != int(x['para']): rec['printedNo'] = x['printedNo']
    out.append(rec)
titles = {k: title(v) for k, v in titles.items()}
titles['Tit'] = 'Titulus'
titles.setdefault('Praef2', 'Praefatio alteri editioni praemissa'); titles.setdefault('Praef1', 'Lectori benevolo S. P.')
ids = [x['id'] for x in out]; dup = sorted({i for i in ids if ids.count(i) > 1})
json.dump({'sections': out, 'rows': [], 'titles': titles, 'problems': problems, 'misprints': misprints, 'link': LINK,
           'settled': [{'scan': a, 'was': b, 'now': c, 'reason': d} for a, b, c, d in SETTLE]},
          open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(out), 'units', dict(collections.Counter(x['kind'] for x in out)), 'duplicates', dup, 'settled', settled, 'of', len(SETTLE))
L = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in out); print('length min/median/max', L[0], L[len(L) // 2], L[-1], 'total', sum(L))
print('with side title', sum(1 for x in out if x['margin']), 'of', sum(1 for x in out if x['kind'] == 'section'))
left = sum(len(re.findall(r'\[\?\]|\[\.\.\.\]|\[[^\]<]+\?\]', x['html'])) for x in out); print('marks of doubt left', left)
print('misprinted § numbers:', misprints)
print('problems:', len(problems)); [print(' ', m) for m in problems[:80]]
if '--units' in sys.argv:   # the unit list for the English builder: id, first page, first words
    U = []
    for x in out:
        plain = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="pb"[^>]*>.*?</span>', ' ', x['html']))).strip()
        plain = html.unescape(plain); U.append({'id': x['id'], 'kind': x['kind'], 'page': x['pages'][0]['printed'] if x['pages'] else '', 'scan': x['pages'][0]['scan'] if x['pages'] else None,
                  'first': ' '.join(plain.split()[:12]), 'title': titles.get(x['id'].rsplit('.', 1)[0] if x['kind'] == 'heading' and not x['id'].endswith('.0.0') else x['book'], '') if x['kind'] == 'heading' else '',
                  'side': x['margin']})
    f = sys.argv[sys.argv.index('--units') + 1]
    json.dump({'edition': TID, 'note': 'Units of the Latin edition (book.chapter.§; § numbered in sequence within the chapter). page = printed page of the first page (bracketed: not printed or misprinted); first = first words of the reading text; side = the summary item of the §.', 'units': U},
              open(f, 'w'), ensure_ascii=False, indent=0)
    print('units ->', f, len(U))
