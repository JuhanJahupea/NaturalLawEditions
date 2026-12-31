# cg_lex.py: the lexicon of the citation graph (tools/transcription/cg_extract.py): the authors and works the collection's
# editions cite, with the forms the prints give them (Latin cases, abbreviations, French and English names, capitals).
#  - AUTHORS: one entry an author: key, name, the forms of the name (regular expressions, matched case-blind but only where the
#    first letter is a capital), the works (key, title, forms of the title, the collection's text where it holds the work), and
#    the default work: the work a place after the bare name means (Grotius lib. 2. c. 3. § 4 is De iure belli ac pacis).
#  - TITLES: titles that name the author too (Leviathan, De cive, L'esprit des loix, Odyssea).
#  - BIBLE: the books of the Bible, Vulgate, French and English names.
#  - SELF: per citing edition, the forms that name the edition's own work or another work of its author (Wolff's "Jur. nat.").
#  - The collection's texts are named by id. A work held by an edition and by a translation (Grotius's De iure belli ac pacis and
#    Barbeyrac's Droit de la guerre et de la paix) names both: the Latin edition first, the translation for a citation of a note
#    of Barbeyrac or of the French text.
import re

def L(stem, ends='us|i|o|um|e'):
    """A Latin name in its cases: L('Liv') -> Liv(?:us|i|o|um|e)."""
    return stem + '(?:' + ends + ')'

# key, name, [forms], {work key: (title, [forms], target or None)}, default work
A = []
def au(key, name, forms, works=None, default=None, kind='modern'):
    A.append({'key': key, 'name': name, 'forms': forms, 'works': works or {}, 'default': default, 'kind': kind})

# ---- the authors of the collection
au('grotius', 'Hugo Grotius', [L('Grot', 'ius|ii|io|ium|ius’s|ius\'s'), r'Grot\.', r'Grotius', r'Hugo(?:nis)? Grot\w*', r'Groot'], {
    'jbp': ('De iure belli ac pacis', [r'(?:de\s+)?[IJ](?:ure|ur\.|\.)\s*B(?:elli|el\.|\.)\s*(?:&|et|ac|ac\.)?\s*P(?:acis|ac\.|\.)', r'de\s+[ij]ure\s+belli(?:\s+(?:ac|et|&)\s+pacis)?',
            r'B\.\s*(?:&|et|ac)\s*P\.', r'(?:du\s+)?D(?:roit|\.)\s*de\s+la\s+G(?:uerre|\.)\s*(?:&|et)\s*(?:de\s+la\s+)?P(?:aix|\.)', r'Rights?\s+of\s+War(?:\s+and\s+Peace)?',
            r'(?:Law|Laws)\s+of\s+War\s+and\s+Peace', r'War\s+and\s+Peace', r'Proleg(?:om)?(?:ena|\.)', r'Disc(?:ours|\.)\s+pr[ée]l(?:im)?'], 'grotius-de-jure-belli-1646'),
    'ver': ('De veritate religionis christianae', [r'de\s+verit(?:ate|\.)', r'V[ée]rit[ée]\s+de\s+la\s+Rel', r'Truth\s+of\s+the\s+Christian'], 'grotius-de-veritate-1724'),
    'ml': ('Mare liberum', [r'Mar(?:e|\.)\s*lib(?:erum|\.)'], 'grotius-mare-liberum-1609'),
    'ann': ('Annales et historiae de rebus Belgicis', [r'Ann(?:al(?:es|ibus)?|\.)', r'Hist(?:\.|oria)\s*Belg'], None),
    'goth': ('Historia Gothorum', [r'Hist(?:\.|oria)\s*Goth', r'Prol(?:eg)?\.?\s*(?:ad|in)\s*Hist'], None),
    'imp': ('De imperio summarum potestatum circa sacra', [r'de\s+imp(?:erio|\.)\s*(?:summ|circa)'], None),
    'annot': ('Annotationes in Vetus et Novum Testamentum', [r'ad\s+(?:Matth|Luc|Ioan|Joan|Rom|Act|Gen|Exod|Deut|Levit|Psalm|Cor)'], None),
    'flor': ('Florum sparsio ad ius Iustinianeum', [r'Flor(?:um|\.)\s*spars'], None),
    'apol': ('Apologeticus', [r'Apolog(?:etic)?'], None),
    'epist': ('Epistolae', [r'Epist(?:\.|olae|olis)'], None),
    'aequ': ('De aequitate, indulgentia et facilitate', [r'de\s+Aequit\w*\.?'], None),
}, 'jbp')
au('pufendorf', 'Samuel Pufendorf', [r'P[uü]ff?end(?:orf|orff)\w*', r'PUFF?ENDORFF?\w*', r'Puf(?:end)?\.', r'Pusend\w*\.?', r'Puffend\.', r'Puff\.', r'S\.\s*Puf\w*'], {
    'djn': ('De iure naturae et gentium', [r'(?:de\s+)?[IJ](?:ure|ur\.|\.)\s*N(?:at(?:urae|uræ|ur\.|\.)?|\.)\s*(?:&|et|ac)\s*G(?:ent(?:ium|\.)?|\.)', r'de\s+[ij]ure\s+nat\w*',
            r'(?:du\s+)?D(?:roit|\.)\s*de\s+la\s+N(?:at(?:ure|\.)?|\.)\s*(?:&|et)\s*des\s+G(?:ens|\.)', r'Law\s+of\s+Nature\s+(?:and|&)\s+Nations', r'majoris\s+Operis', r'N\.\s*(?:&|et)\s*G\.'], 'pufendorf-de-jure-naturae-1688'),
    'off': ('De officio hominis et civis', [r'de\s+off(?:icio|ic\.|\.)\s*(?:hom|H)', r'de\s+off(?:icio|ic\.|\.)', r'Devoirs\s+de\s+l\'?\s*Hom', r'Whole\s+Duty\s+of\s+Man', r'Duty\s+of\s+Man'], 'pufendorf-de-officio-1673'),
    'elem': ('Elementa iurisprudentiae universalis', [r'Elem(?:ent(?:a|is|\.)|\.)\s*(?:Jur|Iur|J\.)'], 'pufendorf-elementorum-1672'),
    'spec': ('Specimen controversiarum', [r'Specim(?:en|ine|\.)', r'Eris\s+Scand'], None),
    'sti': ('De statu imperii Germanici', [r'de\s+statu\s+imp', r'Monzamban'], 'pufendorf-de-statu-imperii-1667'),
    'einl': ('Einleitung zu der Historie der vornehmsten Reiche', [r'Einleitung', r'Introduction\s+(?:à|a)\s+l\'?Histoire', r'Introduction\s+to\s+the\s+History'], 'pufendorf-einleitung-1682'),
    'hab': ('De habitu religionis christianae ad vitam civilem', [r'de\s+habitu', r'de\s+H(?:ab)?\.\s*R(?:el)?\.', r'de\s+hab\.\s*rel\w*\.?'], 'pufendorf-de-habitu-1687'),
    'jfd': ('Jus feciale divinum', [r'[IJ]us\s+feciale'], 'pufendorf-jus-feciale-1695'),
    'diss': ('Dissertationes academicae selectiores', [r'Diss(?:ert)?\w*\.?', r'Exerc\w*\.?'], None),
}, 'djn')
au('cumberland', 'Richard Cumberland', [r'Cumberland\w*', r'CUMBERLAND\w*', r'Cumb\.'], {
    'dln': ('De legibus naturae', [r'de\s+leg(?:ibus|ib\.|\.)\s*nat', r'Loix\s+naturelles', r'Laws?\s+of\s+Nature'], 'cumberland-de-legibus-1672')}, 'dln')
au('heineccius', 'Johann Gottlieb Heineccius', [r'Heinecc\w*', r'HEINECC\w*', r'Hein\.'], {
    'elem': ('Elementa iuris naturae et gentium', [r'Elem(?:enta|\.)\s*(?:[ij]ur|I\.)\s*nat'], 'heineccius-elementa-1738'),
    'ant': ('Antiquitatum Romanarum syntagma', [r'Antiq(?:uit)?\w*\.?\s*Rom'], None),
    'phil': ('Elementa philosophiae rationalis et moralis', [r'Elem(?:enta|\.)\s*phil'], None)}, None)
au('carmichael', 'Gershom Carmichael', [r'Carmichael\w*', r'CARMICHAEL'], {
    'sup': ('Supplementa et observationes ad Pufendorfii De officio', [r'Supplem\w*', r'Not(?:es|ae)\s+on\s+P'], 'carmichael-supplementa-1724')}, 'sup')
au('thomasius', 'Christian Thomasius', [L('Thomas', 'ius|ii|io|ium'), r'THOMASI\w*', r'Thomasius'], {
    'inst': ('Institutiones jurisprudentiae divinae', [r'Inst(?:it(?:ut(?:iones|\.))?|\.)\s*(?:[ij]ur|I\.|J\.)\w*\.?\s*div', r'Jurisprud\w*\.?\s*div'], 'thomasius-institutiones-1688'),
    'fund': ('Fundamenta juris naturae et gentium', [r'Fund(?:am(?:enta|\.)|\.)'], None)}, 'inst')
au('hutcheson', 'Francis Hutcheson', [r'Hutch(?:e|i|in)son\w*', r'HUTCHESON', r'Hutch(?:es)?\.', r'Hutcheson'], {
    'inq': ('An Inquiry into the Original of our Ideas of Beauty and Virtue', [r'Inquiry', r'Enquiry\s+into\s+(?:the\s+)?(?:Original|Beauty)', r'Recherches?\s+sur\s+l\'?origine'], 'hutcheson-inquiry-1726'),
    'pas': ('An Essay on the Nature and Conduct of the Passions', [r'(?:Essay\s+on\s+the\s+)?Passions'], 'hutcheson-passions-1728'),
    'sys': ('A System of Moral Philosophy', [r'System\s+of\s+Moral'], 'hutcheson-system-1755'),
    'inst': ('Philosophiae moralis institutio compendiaria', [r'(?:Phil(?:os)?\w*\.?\s*)?Moral(?:is)?\.?\s*(?:Inst|Compend)\w*\.?', r'Instit(?:utio|\.)\s*(?:Phil|Mor)', r'Short\s+Introduction'], 'hutcheson-institutio-1745'),
    'syn': ('Synopsis metaphysicae', [r'Synops\w*\.?\s*Metaph'], 'hutcheson-synopsis-metaphysicae-1744'),
    'log': ('Logicae compendium', [r'Logic\w*\s+Compend'], 'hutcheson-logicae-compendium-1778')}, None)
au('kames', 'Henry Home, Lord Kames', [r'Lord\s+Kaims?e?s', r'Lord\s+Kames', r'Kaims'], {
    'crit': ('Elements of Criticism', [r'Elements\s+of\s+Criticism', r'Criticism'], 'kames-criticism-1785'),
    'sk': ('Sketches of the History of Man', [r'Sketches(?:\s+of\s+the\s+History\s+of\s+Man)?'], 'kames-sketches-1788'),
    'eq': ('Principles of Equity', [r'Principles\s+of\s+Equity'], 'kames-equity-1778'),
    'lt': ('Historical Law-Tracts', [r'(?:Historical\s+)?Law[- ]?Tracts?'], 'kames-law-tracts-1792'),
    'ess': ('Essays on the Principles of Morality and Natural Religion', [r'Essays\s+on\s+(?:the\s+)?(?:Principles\s+of\s+)?Morality'], 'kames-essays-1779'),
    'dict': ('The Decisions of the Court of Session (Dictionary)', [r'Dict(?:ionary|\.)\s+of\s+Dec', r'Fol\.\s*Dict', r'Dict\.\s*vol'], None)}, None)
au('millar', 'John Millar', [r'Millar\b', r'Mr\.?\s+Millar'], {
    'ranks': ('The Origin of the Distinction of Ranks', [r'(?:Origin\s+of\s+the\s+)?Distinction\s+of\s+Ranks', r'Ranks'], 'millar-ranks-1806'),
    'hv': ('An Historical View of the English Government', [r'Historical\s+View'], 'millar-historical-view-1803')}, None)
au('turnbull', 'George Turnbull', [r'Turnbull\w*'], {
    'princ': ('The Principles of Moral Philosophy', [r'Principles\s+of\s+Moral(?:\s+Philosophy)?'], 'turnbull-principles-1740'),
    'paint': ('A Treatise on Ancient Painting', [r'(?:Treatise\s+on\s+)?Ancient\s+Painting'], 'turnbull-ancient-painting-1740'),
    'obs': ('Observations upon Liberal Education', [r'(?:Observations\s+(?:up)?on\s+)?Liberal\s+Education'], 'turnbull-observations-1742')}, None)
au('mackintosh', 'James Mackintosh', [r'Mackintosh'], {
    'vind': ('Vindiciae Gallicae', [r'Vindici(?:ae|æ)\s+Gallic'], 'mackintosh-vindiciae-1791')}, None)
au('delolme', 'Jean Louis de Lolme', [r'(?:De|de)\s*Lolme', r'DE\s+LOLME'], {
    'const': ('The Constitution of England', [r'Constitution\s+(?:of|de\s+l\'?)\s*(?:England|Angleterre)'], 'delolme-constitution-1784')}, 'const')
au('fordyce', 'David Fordyce', [r'Fordyce'], {'elem': ('The Elements of Moral Philosophy', [r'Elements\s+of\s+Moral'], 'fordyce-elements-1754')}, 'elem')
au('culverwell', 'Nathaniel Culverwell', [r'Culverwel\w*'], {'lon': ('An Elegant and Learned Discourse of the Light of Nature', [r'Light\s+of\s+Nature'], 'culverwell-light-of-nature-1652')}, 'lon')
au('vattel', 'Emer de Vattel', [r'Vattel\w*', r'VATTEL', r'Wattel'], {
    'dg': ('Le droit des gens', [r'(?:du\s+)?Droit\s+des\s+Gens', r'Law\s+of\s+Nations', r'Jus\s+Gent(?:ium|\.)'], 'vattel-1773'),
    'essai': ('Essai sur le fondement du droit naturel', [r'Essai\s+sur\s+le\s+fondement'], 'vattel-essai-1747'),
    'loisir': ('Le loisir philosophique', [r'Loisir\s+philos'], 'vattel-loisir-1747'),
    'quest': ('Questions de droit naturel', [r'Questions\s+de\s+droit'], 'vattel-questions-1762'),
    'def': ('Défense du système leibnitien', [r'D[ée]fense\s+du\s+syst'], None)}, 'dg')
au('burlamaqui', 'Jean-Jacques Burlamaqui', [r'Burlamaqui\w*', r'BURLAMAQUI', r'Burlam\.'], {
    'pdn': ('Principes du droit naturel', [r'Principes\s+du\s+droit\s+nat', r'Principles\s+of\s+Natural\s+Law', r'Droit\s+naturel'], 'burlamaqui-1747'),
    'pdp': ('Principes du droit politique', [r'(?:Principes\s+du\s+)?droit\s+politique', r'Principles\s+of\s+(?:Political|Politic)\s+Law'], 'burlamaqui-droit-politique-1751'),
    'elem': ('Élémens du droit naturel', [r'[ÉE]l[ée]mens\s+du\s+droit'], 'burlamaqui-elemens-1783')}, 'pdn')
au('wolff', 'Christian Wolff', [r'Wolf(?:f|ius|ii|io|ium)?\b\.?', r'WOLFF?\w*', r'Wolfi\w*', r'Wolf\.'], {
    'jg': ('Jus gentium', [r'[IJ](?:us|ur\.?)\s*Gent(?:ium|\.)?', r'J\.\s*Gent\.'], 'wolff-jus-gentium-1749'),
    'jn': ('Jus naturae', [r'[IJ](?:us|ur(?:is)?\.?)\s*nat(?:urae|uræ|\.)?', r'J\.\s*N\.', r'Droit\s+de\s+la\s+Nature'], None),
    'inst': ('Institutiones juris naturae et gentium', [r'Instit(?:ut(?:iones|\.)?|\.)\s*(?:[ij]ur|J\.)', r'Inst\.\s*(?:[ij]ur|J\.)'], 'wolff-institutiones-1750'),
    'ppu': ('Philosophia practica universalis', [r'Phil(?:os(?:ophia|\.)?|\.)\s*pract(?:ica|\.)?(?:\s*univ(?:ersalis|\.)?)?'], 'wolff-philosophia-practica-1738'),
    'tn': ('Theologia naturalis', [r'Theol(?:ogia|\.)\s*nat(?:uralis|\.)?'], 'wolff-theologia-naturalis-1739'),
    'disc': ('Discursus praeliminaris de philosophia in genere', [r'Disc(?:ursus|\.)\s*pr(?:aeli|æli|\.)'], 'wolff-discursus-praeliminaris-1740'),
    'ont': ('Ontologia', [r'Ontol(?:ogia|\.)?'], None),
    'cosm': ('Cosmologia generalis', [r'Cosmol(?:ogia|\.)?'], None),
    'psem': ('Psychologia empirica', [r'Psych(?:ol(?:ogia|\.)?)?\.?\s*emp(?:ir(?:ica|\.)?)?'], None),
    'psra': ('Psychologia rationalis', [r'Psych(?:ol(?:ogia|\.)?)?\.?\s*rat(?:ion(?:alis|\.)?)?'], None),
    'log': ('Philosophia rationalis sive Logica', [r'Log(?:ica|\.)'], None),
    'oec': ('Oeconomica', [r'Oecon(?:omica|\.)?'], None),
    'pol': ('Politica (Vernünfftige Gedancken von dem gesellschaftlichen Leben)', [r'Polit(?:ica|\.)'], None),
    'eth': ('Philosophia moralis sive Ethica', [r'Eth(?:ica|ic\.|\.)'], None)}, None)
au('suarez', 'Francisco Suárez', [r'Su[aá]r(?:ez|es|ius|ii|io|ium)\w*', r'SUAREZ', r'Suar\.'], {
    'leg': ('De legibus ac Deo legislatore', [r'de\s+leg(?:ibus|ib\.|\.)', r'Tract(?:atus|\.)\s*de\s+leg'], 'suarez-de-legibus-1612'),
    'def': ('Defensio fidei catholicae', [r'Defens(?:io|ione|\.)\s*fid', r'Defens(?:io|ione|\.)'], 'suarez-defensio-fidei-1613'),
    'tv': ('De triplici virtute theologica', [r'de\s+(?:triplici|fide|charitate|spe)'], 'suarez-de-triplici-virtute-1621'),
    'met': ('Disputationes metaphysicae', [r'Metaph(?:ys)?\w*\.?'], None),
    'rel': ('De religione', [r'de\s+relig'], None)}, 'leg', 'scholastic')
au('bellarmine', 'Robert Bellarmine', [r'Bellarmin\w*', r'BELLARMIN\w*', r'Bellarm\.'], {
    'laic': ('De laicis', [r'de\s+laicis', r'de\s+Laic\.'], 'bellarmine-de-laicis-1620'),
    'pot': ('De potestate summi pontificis in rebus temporalibus', [r'de\s+potest(?:ate|\.)\s*(?:summi|pontif|Pap)', r'contra\s+Barclai'], 'bellarmine-de-potestate-1610'),
    'pont': ('De Romano pontifice', [r'de\s+(?:Rom(?:ano|\.)\s*)?Pont(?:ifice|\.)'], None),
    'contr': ('Disputationes de controversiis', [r'Controv\w*\.?'], None)}, None, 'scholastic')
au('bayle', 'Pierre Bayle', [r'Bayle\w*', r'BAYLE'], {
    'comm': ('Commentaire philosophique', [r'Comm(?:entaire|\.)\s*philos', r'Philosophical\s+Commentary'], 'bayle-commentaire-1686'),
    'dict': ('Dictionnaire historique et critique', [r'Dict(?:ionn?aire|ionary|\.)', r'Diction\w*', r'Remarq'], None),
    'pens': ('Pensées diverses sur la comète', [r'Pens[ée]es\s+div', r'Com[eè]te'], None),
    'rep': ('Réponse aux questions d\'un provincial', [r'R[ée]ponse\s+aux\s+questions'], None)}, None)
au('aurelius', 'Marcus Aurelius', [r'M(?:arc(?:us|\.)?|\.)?\s*Anton(?:inus|in|\.)', r'Antoninus', r'Marc[- ]Aur[eè]le', r'Marcus\s+Aurelius', r'M\.\s*Aurel\w*', r'Anton\.', r'Antonin\w*'], {
    'med': ('Meditations', [r'Medit(?:ations|\.)', r'(?:de\s+)?(?:rebus\s+)?suis', r'Reflexions'], 'aurelius-meditations-1742')}, 'med', 'classical')
au('mandeville', 'Bernard Mandeville', [r'Mandevil\w*'], {'fable': ('The Fable of the Bees', [r'Fable\s+of\s+the\s+Bees'], 'mandeville-fable-1725')}, 'fable')
au('montesquieu', 'Montesquieu', [r'Montesquieu\w*', r'MONTESQUIEU', r'Montesq\w*\.?', r'President\s+(?:de\s+)?Montesquieu'], {
    'edl': ('De l\'esprit des loix', [r'(?:l\'|L\')?Esprit\s+des\s+Lo(?:ix|is)', r'Spirit\s+of\s+(?:the\s+)?Laws?'], 'montesquieu-esprit-des-loix-1749'),
    'lp': ('Lettres persanes', [r'Lettres\s+Persan', r'Persian\s+Letters'], None),
    'cons': ('Considérations sur les causes de la grandeur des Romains', [r'Grandeur\s+des\s+Romains', r'Consid[ée]rations\s+sur\s+les\s+causes', r'Grandeur\s+and\s+Decl'], None)}, 'edl')
au('locke', 'John Locke', [r'Lock(?:e|ius|ii|e’s|e\'s)\b', r'LOCKE', r'Lock\b'], {
    'tt': ('Two Treatises of Government', [r'(?:Two\s+)?Treatises?\s+(?:of|on)\s+(?:Civil\s+)?Government', r'(?:on|of)\s+(?:Civil\s+)?Government', r'Gouvernement\s+civil', r'Du\s+Gouvernement', r'Tract(?:atus|\.)\s*(?:Post(?:erior|\.)\s*)?de\s+Imperio(?:\s+Civili)?', r'de\s+Imperio\s+Civili'], 'locke-two-treatises-1764'),
    'ess': ('An Essay concerning Human Understanding', [r'Essay\s+(?:concerning|on)\s+(?:the\s+)?Human\s+Understanding', r'(?:on\s+)?(?:the\s+)?Human\s+Understanding', r'Essai\s+(?:philosophique\s+)?(?:concernant|sur)\s+l\'?entendement', r'Entendement\s+humain', r'Essay\b'], 'locke-coste-1729'),
    'tol': ('A Letter concerning Toleration', [r'(?:Letters?\s+(?:concerning|on)\s+)?Toleration', r'Epistola\s+de\s+Tolerantia'], None),
    'edu': ('Some Thoughts concerning Education', [r'(?:Thoughts\s+(?:concerning|on)\s+)?Education', r'[ÉE]ducation\s+des\s+enfans'], None),
    'reas': ('The Reasonableness of Christianity', [r'Reasonableness\s+of\s+Christianity'], None)}, None)
au('hobbes', 'Thomas Hobbes', [r'Hobb(?:es|ius|ii|io|ium|esius|esii|esio|esium|esianus)\w*', r'HOBBES', r'Hobb\.', r'Hobs\b'], {
    'cive': ('De cive', [r'de\s+Cive', r'du\s+Citoyen', r'(?:Elementa\s+philosophica\s+)?de\s+Cive', r'Citizen', r'Rudiments', r'Elem(?:enta|\.)\s*Phil\w*\.?\s*de\s+Cive'], None),
    'lev': ('Leviathan', [r'Leviath(?:an|ano|anis|\.)\w*'], None),
    'hn': ('Humane Nature', [r'Hum(?:ane|an)\s+Nature', r'de\s+la\s+nature\s+humaine', r'Nature\s+humaine'], 'hobbes-humane-nature-1684'),
    'cp': ('De corpore politico', [r'de\s+Corpore\s+Polit\w*', r'Corpus\s+polit', r'Elements\s+of\s+Law'], None),
    'hom': ('De homine', [r'de\s+Homine'], None),
    'corp': ('De corpore', [r'de\s+Corpore\b(?!\s+Polit)'], None),
    'beh': ('Behemoth', [r'Behemoth'], None)}, None)
au('burke', 'Edmund Burke', [r'Burke\w*', r'BURKE', r'Mr\.\s*Burke'], {
    'refl': ('Reflections on the Revolution in France', [r'Reflections(?:\s+on\s+the\s+Revolution)?', r'R[ée]flexions\s+sur\s+la\s+R[ée]volution'], 'burke-reflections-1790'),
    'works': ('Works', [r'Works'], None)}, None)
au('price', 'Richard Price', [r'Dr\.?\s+Price', r'Price\'s', r'Price’s'], {'love': ('A Discourse on the Love of our Country', [r'Love\s+of\s+(?:our\s+)?Country'], 'price-love-of-country-1789')}, None)
au('clarke', 'Samuel Clarke', [r'Clark(?:e|ius|ii)\b', r'Dr\.?\s+Clarke?'], {
    'dem': ('A Demonstration of the Being and Attributes of God / Natural Religion', [r'Demonstration\s+of\s+the\s+Being', r'Being\s+and\s+Attributes', r'Existence\s+de\s+Dieu', r'Religion\s+naturelle', r'Natural\s+Religion', r'Unchangeable\s+Obligations', r'(?:Boyle\'?s?\s+)?Lectures', r'Discourse'], 'clarke-ricotier-1727')}, 'dem')
au('crousaz', 'Jean-Pierre de Crousaz', [r'Crousaz\w*', r'CROUSAZ'], {'log': ('La logique', [r'Logique', r'Logic'], 'crousaz-logique-1720'),
    'exam': ("Examen de l'Essai de M. Pope sur l'homme", [r'Examen'], None), 'comm': ("Commentaire sur la traduction de l'Essai sur l'homme", [r'Commentaire'], None)}, None)
au('king', 'William King', [r'King(?=\s*,?\s*(?:de\s+)?Orig)', r'Kingius', r'Kingii'], {'om': ('De origine mali', [r'(?:de\s+)?Orig(?:ine|\.)\s*Mali'], None)}, 'om')
au('acta', 'Acta Eruditorum', [r'Act(?:a|\.)\s*Erud(?:it(?:orum|\.)?|\.)', r'Actes\s+de\s+Leipsic'], {}, None, 'journal')
au('jhelv', 'Journal helvétique', [r'Journal\s+[Hh]elv[ée]t\w*', r'Mercure\s+[Ss]uisse'], {}, None, 'journal')
au('bibger', 'Bibliothèque germanique', [r'Biblioth[èe]que\s+[Gg]ermanique', r'Biblioth[èe]que\s+[Rr]aisonn[ée]e', r'Biblioth[èe]que\s+[Bb]ritannique'], {}, None, 'journal')
au('jsav', 'Journal des savants', [r'Journal\s+des\s+S[çc]?avans?', r'Hist(?:oire|\.)\s+des\s+Ouvr(?:ages|\.)\s+des\s+S[çc]?av\w*', r'Nouvelles\s+de\s+la\s+R[ée]publique\s+des\s+Lettres', r'M[ée]moires\s+de\s+Tr[ée]voux', r'Philosophical\s+Transactions', r'Phil\.\s*Trans\.'], {}, None, 'journal')
au('malebranche', 'Nicolas Malebranche', [r'Malebranch\w*', r'MALEBRANCHE', r'P\.\s*Malebranche'], {'rech': ('De la recherche de la vérité', [r'Recherche\s+de\s+la\s+V[ée]rit[ée]', r'Search\s+after\s+Truth', r'Recherche'], 'malebranche-recherche-1712')}, 'rech')
au('portroyal', 'Arnauld and Nicole', [r'Port[- ]Royal', r'Arnauld\w*', r'Nicole\b'], {'log': ('La logique ou l\'art de penser', [r'Art\s+de\s+penser', r'Logique'], 'port-royal-logique-1685')}, 'log')
au('descartes', 'René Descartes', [r'Des\s*Cartes', r'Descartes', r'Cartesi(?:us|i|o|um)', r'DESCARTES'], {
    'med': ('Meditationes de prima philosophia', [r'M[ée]dit(?:ations|ationes|\.)'], 'descartes-meditations-1724'),
    'princ': ('Principia philosophiae', [r'Princip(?:ia|es|\.)'], None),
    'meth': ('Discours de la méthode', [r'M[ée]thode'], None)}, None)
au('pouilly', 'Lévesque de Pouilly', [r'Pouilly', r'L[ée]vesque'], {'th': ('Théorie des sentimens agréables', [r'Th[ée]orie\s+des\s+sentimens'], 'pouilly-theorie-1749')}, 'th')
au('leclerc', 'Jean Le Clerc', [r'(?:Le\s+)?Clerc\b', r'Cleric(?:us|i|o|um)', r'LE\s+CLERC'], {
    'log': ('Logica, Ontologia et Pneumatologia', [r'Logic(?:a|\.)', r'Pneumat\w*', r'Ontolog\w*'], 'leclerc-logica-1716'),
    'ars': ('Ars critica', [r'Ar(?:s|t\.)\s*crit'], None),
    'bibl': ('Bibliothèque universelle / choisie / ancienne et moderne', [r'Biblioth(?:èque|eque|\.)\s*(?:univ|chois|anc)'], None)}, None)
au('wicquefort', 'Abraham de Wicquefort', [r'Wicquefort\w*', r'WICQUEFORT'], {'amb': ('L\'ambassadeur et ses fonctions', [r'Ambassadeur', r'Ambassador'], 'wicquefort-ambassadeur-1724')}, 'amb')
au('bynkershoek', 'Cornelius van Bynkershoek', [r'B[iy]nkersh(?:oek|œk|\.)\w*', r'BYNKERSHOEK'], {
    'jc': ('De foro legatorum (Traité du juge compétent)', [r'(?:du\s+)?Juge\s+comp[ée]tent', r'de\s+foro\s+leg'], 'bynkershoek-juge-competent-1723'),
    'qjp': ('Quaestiones juris publici', [r'Qu(?:aest|æst)(?:iones|\.)\s*(?:[ij]ur|J\.)'], 'bynkershoek-quaestiones-1737'),
    'dm': ('De dominio maris', [r'de\s+domin(?:io|\.)\s*mar'], None)}, None)
au('formey', 'Jean Henri Samuel Formey', [r'Formey'], {'pr': ('Principes du droit de la nature et des gens', [r'Principes\s+du\s+droit\s+de\s+la\s+nature'], 'formey-principes-1758')}, None)
au('addison', 'Addison and Steele (The Spectator)', [r'Addison\w*', r'Steele\b'], {'spec': ('The Spectator', [r'Spect(?:ator|ateur|\.)'], 'spectateur-1716')}, None)
au('barbeyrac', 'Jean Barbeyrac', [r'Barbeyrac\w*', r'BARBEYRAC', r'Barbeirac\w*', r'Barberack\w*', r'Barbeyr\.'], {
    'ngro': ('Notes on Grotius, Le droit de la guerre et de la paix (1724)', [r'(?:sur|on|in|ad)\s+(?:le\s+)?Grot\w*'], 'grotius-barbeyrac-1724'),
    'npuf': ('Notes on Pufendorf, Le droit de la nature et des gens (1706)', [r'(?:sur|on|in|ad)\s+(?:le\s+)?P[uü]ff?end\w*'], 'pufendorf-barbeyrac-1734'),
    'ndev': ('Notes on Pufendorf, Les devoirs de l\'homme et du citoyen (1707)', [r'Devoirs'], 'pufendorf-devoirs-barbeyrac-1756'),
    'ncum': ('Notes on Cumberland, Traité philosophique des loix naturelles (1744)', [r'(?:sur|on|in|ad)\s+Cumberland'], 'cumberland-barbeyrac-1744'),
    'pref': ('Préface du traducteur (Pufendorf, 1706)', [r'Pr[ée]face\s+(?:du\s+Traducteur|sur\s+P)'], 'pufendorf-barbeyrac-1734'),
    'morale': ('Traité de la morale des pères', [r'Morale\s+des\s+P[èe]res'], None),
    'jeu': ('Traité du jeu', [r'Trait[ée]\s+du\s+Jeu'], None)}, None)
au('shaftesbury', 'Anthony Ashley Cooper, Earl of Shaftesbury', [r'Shaftes?bur[yi]\w*', r'Lord\s+Shaft\w*', r'Ld\.?\s*Shaft\w*', r'Shaftsbury'], {
    'char': ('Characteristicks of Men, Manners, Opinions, Times', [r'Characteristic?ks?', r'Charact\.'], None),
    'inq': ('An Inquiry concerning Virtue or Merit', [r'Inquiry\s+(?:concerning|into)\s+Virtue'], None),
    'mor': ('The Moralists', [r'Moralists'], None)}, 'char')
au('leibniz', 'Gottfried Wilhelm Leibniz', [r'Leibni[tz]\w*', r'Leibn\.', r'LEIBNI[TZ]\w*'], {
    'theod': ('Essais de Théodicée', [r'Th[ée]od(?:ic[ée]e|\.)'], None),
    'rem': ("Remarques sur le livre de l'origine du mal (King)", [r'Rem(?:arques|\.)\s+(?:de\s+\S+\s+(?:DE\s+)?\S+\s+)?sur\s+le\s+[Ll]ivre\s+(?:de\s+l\'|d\')\s*Orig\w*'], None),
    'conf': ('Discours de la conformité de la foi avec la raison', [r'Disc(?:ours|\.)\s+(?:sur\s+|de\s+)?la\s+Conformit[ée]'], None),
    'sn': ('Système nouveau de la nature', [r'Syst[èe]me\s+nouveau'], None),
    'mon': ('Monadologia', [r'Monadolog\w*'], None),
    'jud': ('Monita / Jugement d\'un anonyme sur Pufendorf', [r'Jugement', r'Monita'], None),
    'cod': ('Codex juris gentium diplomaticus', [r'Cod(?:ex|\.)\s*[ij]ur\w*\.?\s*gent', r'Mantissa'], None)}, None)

# ---- classical authors (works in the collection: Cicero, Seneca, Tacitus' Germania and Annals I, Caesar's Gallic War VI)
CICW = {
    'off': ('De officiis', [r'(?:de\s+)?Off(?:ic(?:iis|\.)|\.)', r'Offices'], 'cicero-latin'),
    'fin': ('De finibus', [r'(?:de\s+)?Fin(?:ib(?:us|\.)|\.)', r'Fins?\s+des\s+biens'], 'cicero-latin'),
    'tusc': ('Tusculanae disputationes', [r'Tusc(?:ul(?:an(?:ae|æ|\.|s)?|\.)?|\.)\w*\.?(?:\s*(?:Disp|Quaest|Qu)\w*\.?)?'], 'cicero-latin'),
    'nd': ('De natura deorum', [r'(?:de\s+)?N(?:at(?:ura|\.)?|\.)\s*D(?:eor(?:um|\.)|\.)', r'Nature\s+des\s+Dieux'], 'cicero-latin'),
    'leg': ('De legibus', [r'(?:de\s+)?Leg(?:ib(?:us|\.)|\.)', r'des\s+Loix'], 'cicero-latin'),
    'rep': ('De re publica', [r'(?:de\s+)?Rep(?:ub(?:lica|\.)|\.)', r'R\.\s*P\.'], 'cicero-latin'),
    'amic': ('De amicitia (Laelius)', [r'(?:de\s+)?Amic(?:itia|\.)', r'L(?:ael|æl)(?:ius|\.)'], 'cicero-latin'),
    'sen': ('De senectute (Cato maior)', [r'(?:de\s+)?Sen(?:ect(?:ute|\.)|\.)', r'Cato(?:ne)?\s+Ma[ij]'], 'cicero-latin'),
    'div': ('De divinatione', [r'(?:de\s+)?Divin(?:at(?:ione|\.)|\.)'], 'cicero-latin'),
    'fat': ('De fato', [r'de\s+Fato'], 'cicero-latin'),
    'acad': ('Academica', [r'Acad(?:em(?:ica|\.)|\.)\w*\.?(?:\s*Qu\w*\.?)?'], 'cicero-latin'),
    'par': ('Paradoxa Stoicorum', [r'Parad(?:ox(?:a|\.)|\.)'], 'cicero-latin'),
    'orat': ('De oratore', [r'de\s+Orat(?:ore|\.)', r'Orator(?:e)?\b'], 'cicero-latin'),
    'brut': ('Brutus', [r'(?:de\s+clar\w*\.?\s*Orat\w*|Brut(?:us|o|\.))'], 'cicero-latin'),
    'top': ('Topica', [r'Top(?:ic(?:a|is)|\.)'], 'cicero-latin'),
    'inv': ('De inventione', [r'(?:de\s+)?Invent(?:ione|\.)'], 'cicero-latin'),
    'part': ('Partitiones oratoriae', [r'Partit(?:iones|\.)'], 'cicero-latin'),
    'phil': ('Philippicae', [r'Philipp?(?:ic(?:a|ae|æ|\.)|\.)'], 'cicero-latin'),
    'verr': ('In Verrem', [r'(?:in\s+)?Verr(?:em|inis|in\.|\.)\w*'], 'cicero-latin'),
    'cat': ('In Catilinam', [r'(?:in\s+)?Catil(?:inam|in\.|\.)\w*'], 'cicero-latin'),
    'mil': ('Pro Milone', [r'(?:pro\s+)?Mil(?:one|on\.|\.)'], 'cicero-latin'),
    'balb': ('Pro Balbo', [r'(?:pro\s+)?Balb(?:o|\.)'], 'cicero-latin'),
    'sest': ('Pro Sestio', [r'(?:pro\s+)?Sest(?:io|\.)'], 'cicero-latin'),
    'mur': ('Pro Murena', [r'(?:pro\s+)?Mur(?:ena|\.)'], 'cicero-latin'),
    'clu': ('Pro Cluentio', [r'(?:pro\s+)?Cluent(?:io|\.)'], 'cicero-latin'),
    'caec': ('Pro Caecina', [r'(?:pro\s+)?C(?:aec|æc)(?:ina|\.)'], 'cicero-latin'),
    'quinct': ('Pro Quinctio', [r'(?:pro\s+)?Quinct(?:io|\.)'], 'cicero-latin'),
    'rosc': ('Pro Roscio Amerino', [r'(?:pro\s+)?(?:Sex\.\s*)?Rosc(?:io|\.)'], 'cicero-latin'),
    'arch': ('Pro Archia', [r'(?:pro\s+)?Arch(?:ia|\.)'], 'cicero-latin'),
    'flac': ('Pro Flacco', [r'(?:pro\s+)?Flacc(?:o|\.)'], 'cicero-latin'),
    'planc': ('Pro Plancio', [r'(?:pro\s+)?Planc(?:io|\.)'], 'cicero-latin'),
    'font': ('Pro Fonteio', [r'(?:pro\s+)?Font(?:eio|\.)'], 'cicero-latin'),
    'lig': ('Pro Ligario', [r'(?:pro\s+)?Ligar(?:io|\.)'], 'cicero-latin'),
    'marc': ('Pro Marcello', [r'(?:pro\s+)?Marcell(?:o|\.)'], 'cicero-latin'),
    'deiot': ('Pro rege Deiotaro', [r'(?:pro\s+)?(?:rege\s+)?Deiot(?:aro|\.)'], 'cicero-latin'),
    'pis': ('In Pisonem', [r'(?:in\s+)?Pis(?:onem|\.)'], 'cicero-latin'),
    'vat': ('In Vatinium', [r'(?:in\s+)?Vatin(?:ium|\.)'], 'cicero-latin'),
    'dom': ('De domo sua', [r'(?:pro\s+)?(?:de\s+)?Domo\s+sua'], 'cicero-latin'),
    'har': ('De haruspicum responso', [r'(?:de\s+)?Harusp\w*\.?'], 'cicero-latin'),
    'prov': ('De provinciis consularibus', [r'(?:de\s+)?Prov(?:inc(?:iis|\.)|\.)\s*Cons'], 'cicero-latin'),
    'leag': ('De lege agraria', [r'(?:de\s+)?Leg(?:e|\.)\s*Agr\w*\.?', r'Agrar\w*\.?'], 'cicero-latin'),
    'manil': ('De imperio Cn. Pompei (pro lege Manilia)', [r'(?:pro\s+)?(?:lege\s+)?Manil(?:ia|\.)', r'de\s+imp(?:erio|\.)\s*(?:Cn\.\s*)?Pomp'], 'cicero-latin'),
    'rab': ('Pro Rabirio', [r'(?:pro\s+)?Rabir(?:io|\.)'], 'cicero-latin'),
    'sull': ('Pro Sulla', [r'(?:pro\s+)?Sull(?:a|\.)'], 'cicero-latin'),
    'cael': ('Pro Caelio', [r'(?:pro\s+)?C(?:ael|æl)(?:io|\.)'], 'cicero-latin'),
    'redsen': ('Post reditum in senatu', [r'(?:post\s+)?red(?:itum|\.)'], 'cicero-latin'),
    'fam': ('Epistulae ad familiares', [r'(?:Epist(?:ol(?:ae|æ|is)|ul(?:ae|æ)|\.)|Ep\.)?\s*(?:ad\s+)?Fam(?:il(?:iares|\.)|\.)', r'Epist(?:\.|olae|olis)\s+fam'], 'cicero-latin'),
    'att': ('Epistulae ad Atticum', [r'(?:Epist(?:ol(?:ae|æ|is)|ul(?:ae|æ)|\.)|Ep\.)?\s*(?:ad\s+)?Att(?:ic(?:um|\.)|\.)'], 'cicero-latin'),
    'qfr': ('Epistulae ad Quintum fratrem', [r'(?:ad\s+)?Q(?:uint(?:um|\.)|\.)\s*(?:F|fr)(?:ratrem|r?\.)'], 'cicero-latin'),
    'ep': ('Epistulae', [r'Epist(?:ol(?:ae|æ|is|a)|ul(?:ae|æ)|\.)', r'Ep\.'], 'cicero-latin'),
    'somn': ('Somnium Scipionis', [r'Somn(?:ium|\.)\s*Scip'], 'cicero-latin'),
}
au('cicero', 'Cicero', [r'Cic(?:ero|eron(?:is|i|em|e)|\.)', r'CIC(?:ERO|ER\.|\.)', r'Cicéron', r'Tull(?:ius|ii|io|ium|y|\.)', r'M\.\s*T(?:ull)?\.\s*Cic\w*\.?', r'Tully', r'Ciceronian\w*', r'Cicer\.'], CICW, None, 'classical')
SENW = {
    'ben': ('De beneficiis', [r'(?:de\s+)?Benef(?:ic(?:iis|\.)|\.)', r'Bienfaits', r'Benefits'], 'seneca-latin'),
    'ira': ('De ira', [r'(?:de\s+)?Ira\b', r'Col[eè]re', r'Anger'], 'seneca-latin'),
    'clem': ('De clementia', [r'(?:de\s+)?Clem(?:ent(?:ia|\.)|\.)', r'Cl[ée]mence'], 'seneca-latin'),
    'vb': ('De vita beata', [r'(?:de\s+)?Vit(?:a|\.)\s*be(?:at(?:a|\.)|\.)', r'Vie\s+heureuse'], 'seneca-latin'),
    'prov': ('De providentia', [r'(?:de\s+)?Provid(?:entia|\.)'], 'seneca-latin'),
    'const': ('De constantia sapientis', [r'(?:de\s+)?Const(?:ant(?:ia|\.)|\.)\s*(?:Sap|S)'], 'seneca-latin'),
    'tranq': ('De tranquillitate animi', [r'(?:de\s+)?Tranq(?:uill(?:itate|\.)|\.)'], 'seneca-latin'),
    'brev': ('De brevitate vitae', [r'(?:de\s+)?Brev(?:it(?:ate|\.)|\.)'], 'seneca-latin'),
    'otio': ('De otio', [r'de\s+Otio'], 'seneca-latin'),
    'cons': ('Consolationes', [r'(?:ad\s+)?(?:Marc(?:iam|\.)|Helv(?:iam|\.)|Polyb(?:ium|\.))', r'Consol(?:at(?:ione|io|\.)|\.)'], 'seneca-latin'),
    'nq': ('Naturales quaestiones', [r'Nat(?:ur(?:ales|\.)|\.)\s*Qu(?:aest|æst)?\w*\.?', r'Quaest\.\s*Nat'], 'seneca-latin'),
    'ep': ('Epistulae morales', [r'Epist(?:ol(?:ae|æ|is|a)|ul(?:ae|æ)|\.)', r'Ep\.', r'Letters?', r'Lettres?'], 'seneca-latin'),
    'trag': ('Tragoediae', [r'(?:Herc(?:ul(?:es|e)|\.)\s*(?:Fur|Oet)\w*\.?|Thyest\w*\.?|Troad\w*\.?|Medea|Med\.|Phaedr\w*\.?|Oedip\w*\.?|Agam\w*\.?|Thebais|Phoeniss\w*\.?|Octavia|Hippol\w*\.?)'], 'seneca-latin'),
}
au('seneca', 'Seneca', [r'Senec(?:a|ae|æ|am|\.)', r'SENEC(?:A|\.)', r'Sénèque', r'Sen\.', r'SEN\.', r'L\.\s*Ann(?:aeus|æus|\.)\s*Sen\w*'], SENW, None, 'classical')
au('seneca_elder', 'Seneca the Elder', [r'Seneca\s+(?:Pater|Rhetor)', r'Senec(?:a|\.)\s+(?:Controv|Suas)\w*'], {
    'contr': ('Controversiae', [r'Controv(?:ers(?:iae|iæ|ia|\.)|\.)', r'Con\.'], None), 'suas': ('Suasoriae', [r'Suas(?:or(?:iae|iæ|\.)|\.)'], None)}, 'contr', 'classical')
au('tacitus', 'Tacitus', [r'Tacit(?:us|i|o|um|e|\.)', r'TACIT(?:US|\.)', r'Tac\.', r'Tacite'], {
    'germ': ('Germania', [r'(?:de\s+)?(?:mor(?:ibus|\.)\s*)?German(?:ia|orum|\.)\w*', r'(?:de\s+)?mor(?:ibus|\.)\s*Germ\.', r'Germ\.', r'Moeurs\s+des\s+Germains'], 'tacitus-latin'),
    'ann': ('Annales', [r'Ann(?:al(?:es|ium|ibus|\.)|\.)\w*', r'An\.'], 'tacitus-latin'),
    'hist': ('Historiae', [r'Hist(?:or(?:iae|iæ|iarum|\.)|\.)', r'H\.(?=\s*(?:\d|[IVX]+\b))'], None),   # "Tacitum. H. 1. 16": the Histories
    'agr': ('Agricola', [r'(?:vita\s+)?Agric(?:ol(?:a|ae)|\.)'], None),
    'dial': ('Dialogus de oratoribus', [r'Dial(?:og(?:us|o)|\.)'], None)}, 'ann', 'classical')
au('caesar', 'Caesar', [r'C(?:ae|æ)s(?:ar|aris|\.)\b', r'CÆSAR', r'C(?:AE|Æ)SAR', r'César', r'Jul(?:ius|\.)\s*C(?:ae|æ)s\w*'], {
    'bg': ('De bello Gallico', [r'(?:de\s+)?B(?:ell(?:o|\.)|\.)\s*Gall(?:ico|\.)', r'Comm(?:ent(?:arii|\.)|\.)\s*(?:de\s+)?B(?:ell|\.)', r'Gallic\s+War', r'Guerre\s+des\s+Gaules'], 'caesar-latin'),
    'bc': ('De bello civili', [r'(?:de\s+)?B(?:ell(?:o|\.)|\.)\s*Civ(?:ili|\.)'], None)}, 'bg', 'classical')

def cl(key, name, forms, works=None, default=None): au(key, name, forms, works, default, 'classical')
def pa(key, name, forms, works=None, default=None): au(key, name, forms, works, default, 'patristic')
def sc(key, name, forms, works=None, default=None): au(key, name, forms, works, default, 'scholastic')
def lw(key, name, forms, works=None, default=None): au(key, name, forms, works, default, 'law')
cl('aristotle', 'Aristotle', [L('Aristot', r'eles|elis|eli|elem|ele|\.'), r'Arist(?:ot)?\.', r'ARIST\w*\.?', r'Aristote', r'Aristotle\w*', r'Philosophus'], {
    'ne': ('Nicomachean Ethics', [r'(?:Eth(?:ic(?:orum|a|s)?|\.)\s*)?(?:ad\s+)?Nic(?:om(?:ach\w*|\.)|\.)\w*\.?', r'Eth(?:ic(?:orum|a|s)?|\.)', r'de\s+moribus', r'Morales', r'Morale'], None),
    'pol': ('Politics', [r'Pol(?:it(?:ic(?:orum|a|s)?|\.)|\.)\w*\.?', r'Politique'], None),
    'rhet': ('Rhetoric', [r'Rhet(?:or(?:ic(?:orum|a|s)?|\.)|\.)\w*\.?'], None),
    'top': ('Topics', [r'Top(?:ic(?:orum|a|s)?|\.)'], None),
    'mag': ('Magna moralia', [r'Magn(?:a|\.)\s*Mor\w*\.?', r'M\.\s*Mor\.'], None),
    'eud': ('Eudemian Ethics', [r'Eud(?:em\w*|\.)'], None),
    'oec': ('Oeconomica', [r'Oec(?:on\w*|\.)'], None),
    'met': ('Metaphysics', [r'Metaph(?:ys)?\w*\.?'], None),
    'phys': ('Physics', [r'Phys(?:ic\w*|\.)'], None),
    'an': ('De anima', [r'de\s+Anima'], None),
    'hist': ('History of Animals', [r'Hist(?:or\w*|\.)\s*An(?:im\w*|\.)'], None),
    'poet': ('Poetics', [r'Poet(?:ic\w*|\.)'], None),
    'probl': ('Problems', [r'Probl(?:em\w*|\.)'], None)}, None)
cl('plato', 'Plato', [L('Plat', 'o|onis|oni|onem|one'), r'PLATO\w*', r'Platon', r'Plat\.'], {
    'rep': ('Republic', [r'(?:de\s+)?Rep(?:ub(?:lica|\.)?|\.)\w*\.?', r'Republic', r'R[ée]publique', r'Politia'], None),
    'leg': ('Laws', [r'(?:de\s+)?Leg(?:ib(?:us|\.)|\.)', r'Laws', r'Loix'], None),
    'gorg': ('Gorgias', [r'Gorg(?:ias|ia|\.)'], None), 'crit': ('Crito', [r'Crit(?:on|o|\.)'], None), 'apol': ('Apology', [r'Apol(?:og\w*|\.)'], None),
    'phaed': ('Phaedo', [r'Ph(?:ae|æ)d(?:on|o|\.)'], None), 'tim': ('Timaeus', [r'Tim(?:ae|æ)(?:us|o)'], None), 'pol': ('Statesman', [r'Polit(?:ic(?:o|us)|\.)'], None),
    'alc': ('Alcibiades', [r'Alcib\w*'], None), 'prot': ('Protagoras', [r'Protag\w*'], None), 'symp': ('Symposium', [r'Symp\w*', r'Conviv\w*'], None),
    'hipp': ('Hippias', [r'Hipp(?:ias|\.)'], None), 'men': ('Menexenus / Meno', [r'Men(?:ex\w*|on|o)\b'], None), 'theaet': ('Theaetetus', [r'Theaet\w*'], None),
    'ep': ('Epistles', [r'Epist\w*\.?'], None), 'phaedr': ('Phaedrus', [r'Ph(?:ae|æ)dr(?:us|o)'], None), 'phil': ('Philebus', [r'Phileb\w*'], None)}, None)
cl('livy', 'Livy', [L('Liv', 'ius|ii|io|ium|ie'), r'T(?:it)?\.\s*Liv(?:ius|\.)', r'TIT\.\s*LIV\w*\.?', r'Tite[- ]Live', r'Livy\w*', r'LIVIUS', r'Liv\.(?!\s*[IVXLC]+\.?\s*,?\s*(?:Ch|Chap|C)\.)'], {'hist': ('Ab urbe condita', [r'Dec(?:ad|\.)\w*'], None)}, 'hist')
cl('pliny', 'Pliny the Elder', [L('Plin', 'ius|ii|io|ium'), r'Plin\.', r'PLIN\w*\.?', r'Pline', r'Pliny'], {
    'nh': ('Naturalis historia', [r'(?:Hist(?:or(?:ia|iae|\.)|\.)\s*)?Nat(?:ur(?:alis|\.)|\.)', r'H\.\s*N\.', r'Hist\.'], None)}, 'nh')
cl('pliny_younger', 'Pliny the Younger', [r'Plin(?:ius|\.)\s+(?:Junior|Secundus|Jun\.|Sec\.|Minor)', r'Plinius\s+Caecilius', r'Plin(?:ius|ii|\.)(?=\s*,?\s*(?:in\s+)?Paneg)'], {
    'ep': ('Epistulae', [r'Epist\w*\.?', r'Ep\.'], None), 'pan': ('Panegyricus', [r'Paneg\w*\.?'], None)}, 'ep')
cl('plutarch', 'Plutarch', [L('Plutarch', 'us|i|o|um'), r'Plut(?:arch)?\.', r'PLUTARCH\w*', r'Plutarque', r'Plutarch'], {
    'vit': ('Lives', [r'(?:in\s+)?Vit(?:a|is|\.)', r'Lives', r'Vies'], None), 'mor': ('Moralia', [r'Moral(?:ia|ibus|\.)', r'Apopht\w*', r'Sympos\w*', r'Quaest\w*\.?\s*Rom'], None)}, None)
cl('diodorus', 'Diodorus Siculus', [L('Diodor', 'us|i|o|um'), r'Diod(?:or)?\.', r'Diodore', r'DIODOR\w*'], {}, None)
cl('strabo', 'Strabo', [L('Strab', 'o|onis|oni|onem|one'), r'Strab\.', r'Strabon'], {}, None)
cl('polybius', 'Polybius', [L('Polyb', 'ius|ii|io|ium'), r'Polyb\.', r'Polybe'], {}, None)
cl('herodotus', 'Herodotus', [L('Herodot', 'us|i|o|um'), r'Herod(?:ot)?\.', r'H[ée]rodote'], {}, None)
cl('thucydides', 'Thucydides', [L('Thucydid', 'es|is|i|em|e'), r'Thuc(?:yd)?\.', r'Thucydide'], {}, None)
cl('xenophon', 'Xenophon', [L('Xenoph', 'on|ontis|onti|ontem|onte'), r'Xen(?:oph)?\.', r'X[ée]nophon'], {
    'cyr': ('Cyropaedia', [r'(?:de\s+)?(?:Inst(?:it(?:ut(?:ione|\.))?|\.)\s*)?Cyr(?:op(?:aed|æd)\w*|i|\.)\w*\.?'], None), 'mem': ('Memorabilia', [r'Memor(?:ab)?\w*\.?', r'(?:Apomn|Ἀπομν)\w*\.?'], None),
    'oec': ('Oeconomicus', [r'Oecon\w*\.?'], None), 'hell': ('Hellenica', [r'Hellen\w*\.?', r'Hist(?:or)?\.?\s*Gr(?:aec|æc)\w*\.?'], None), 'anab': ('Anabasis', [r'(?:Exped\w*\.?|Anab\w*\.?)'], None)}, None)
cl('dionysius', 'Dionysius of Halicarnassus', [L('Dionys', 'ius|ii|io|ium'), r'Dionys\.', r'Denys\s+d\'Halicarnasse', r'Dion(?:ys)?\.\s*Halic\w*\.?'], {}, None)
cl('valerius', 'Valerius Maximus', [r'Val(?:er(?:ius|ii|io|ium)|\.)\s*Max(?:imus|imi|imo|imum|\.)', r'VALER\.\s*MAX\.?', r'Valère\s+Maxime', r'Valerius'], {}, None)
cl('gellius', 'Aulus Gellius', [L('Gell', 'ius|ii|io|ium'), r'Gell\.', r'A(?:ul)?\.\s*Gell\w*\.?', r'Aulu[- ]Gelle', r'Agellius'], {'na': ('Noctes Atticae', [r'Noct(?:es|ium|\.)\s*Att\w*\.?', r'N\.\s*A\.'], None)}, 'na')
cl('quintilian', 'Quintilian', [L('Quintilian', 'us|i|o|um'), r'Quintilian', r'Quint(?:il)?\.', r'Quintilien', r'Quintil\.'], {
    'inst': ('Institutio oratoria', [r'Inst(?:it(?:ut(?:io|ionis|\.))?|\.)\s*(?:Orat|Or)\w*\.?', r'Inst\.'], None), 'decl': ('Declamationes', [r'Decl(?:am\w*|\.)'], None)}, 'inst')
cl('sallust', 'Sallust', [L('Sallust', 'ius|ii|io|ium'), r'Sall(?:ust)?\.', r'Salluste', r'Sallust'], {'cat': ('Bellum Catilinae', [r'(?:Bell\.\s*)?Catil\w*\.?'], None), 'jug': ('Bellum Iugurthinum', [r'(?:Bell\.\s*)?[IJ]ug(?:urth)?\w*\.?'], None)}, None)
cl('suetonius', 'Suetonius', [L('Sueton', 'ius|ii|io|ium'), r'Suet(?:on)?\.', r'Su[ée]tone'], {}, None)
cl('curtius', 'Quintus Curtius', [r'Q(?:uint(?:us|\.)|\.)\s*Curt(?:ius|ii|io|ium|\.)', L('Curt', 'ius|ii|io|ium'), r'Curt\.', r'Quinte[- ]Curce'], {}, None)
cl('justin', 'Justin (epitomator)', [L('Justin', 'us|i|o|um'), L('Iustin', 'us|i|o|um'), r'Just(?:in)?\.', r'Iust(?:in)?\.'], {}, None)
cl('florus', 'Florus', [L('Flor', 'us|i|o|um'), r'Flor\.'], {}, None)
cl('ammianus', 'Ammianus Marcellinus', [L('Ammian', 'us|i|o|um'), r'Amm(?:ian)?\.', r'Ammien'], {}, None)
cl('procopius', 'Procopius', [L('Procop', 'ius|ii|io|ium'), r'Procop\.', r'Procope'], {}, None)
cl('dio', 'Dio Cassius', [r'Dio(?:n|nis|ne|nem)?\b(?!ny)', r'Dio\s+Cass\w*', r'Xiphilin\w*'], {}, None)
cl('appian', 'Appian', [L('Appian', 'us|i|o|um'), r'Appian\.', r'Appien'], {}, None)
cl('arrian', 'Arrian', [L('Arrian', 'us|i|o|um'), r'Arr(?:ian)?\.', r'Arrien'], {'epict': ('Epicteti dissertationes', [r'(?:in\s+)?Epict\w*\.?', r'Dissert\w*\.?'], None), 'anab': ('Anabasis Alexandri', [r'(?:de\s+)?Exped\w*\.?', r'Anab\w*\.?'], None)}, None)
cl('epictetus', 'Epictetus', [L('Epictet', 'us|i|o|um'), r'Epict\.', r'Épictète', r'Epictetus'], {'ench': ('Enchiridion', [r'Ench(?:ir)?\w*\.?', r'Manuel'], None)}, None)
cl('josephus', 'Flavius Josephus', [L('Joseph', 'us|i|o|um'), L('Ioseph', 'us|i|o|um'), r'Joseph\.', r'Ioseph\.', r'Jos[eè]phe', r'Fl(?:av)?\.\s*Joseph\w*'], {'ant': ('Antiquitates Judaicae', [r'Ant(?:iq(?:uit\w*)?|\.)\w*\.?'], None), 'bj': ('De bello Judaico', [r'(?:de\s+)?B(?:ell(?:o|\.)|\.)\s*[IJ]ud\w*\.?'], None), 'ap': ('Contra Apionem', [r'(?:contra\s+)?Ap(?:ion\w*|p?\.)'], None)}, None)
cl('philo', 'Philo of Alexandria', [r'Philo(?:n|nis|ni|nem|ne)?\b', r'Philon\s+(?:le\s+)?Juif', r'Philo\s+Jud\w*'], {}, None)
cl('homer', 'Homer', [L('Homer', 'us|i|o|um'), r'Hom(?:er)?\.', r'Hom[eè]re', r'Homer'], {'il': ('Iliad', [r'Il(?:iad\w*|\.)', r'Iliade'], None), 'od': ('Odyssey', [r'Od(?:yss\w*|\.)', r'Odyss[ée]e'], None)}, None)
cl('virgil', 'Virgil', [L('Virgil', 'ius|ii|io|ium'), L('Vergil', 'ius|ii|io|ium'), r'Virg(?:il)?\.', r'Virgile', r'Virgil'], {'aen': ('Aeneid', [r'(?:Ae|Æ)n(?:eid\w*|\.)\w*\.?', r'[ÉE]n[ée]ide'], None), 'georg': ('Georgics', [r'Georg(?:ic\w*|\.)'], None), 'ecl': ('Eclogues', [r'Ecl(?:og\w*|\.)', r'Bucol\w*\.?'], None)}, None)
cl('horace', 'Horace', [L('Horat', 'ius|ii|io|ium'), r'Hor(?:at)?\.', r'HOR(?:AT)?\.', r'Horace'], {'carm': ('Odes', [r'Carm(?:in\w*|\.)', r'Od(?:e|ar\w*|\.)', r'Odes?'], None), 'sat': ('Satires', [r'Sat(?:yr\w*|\.)', r'Serm(?:on\w*|\.)', r'Satires?'], None),
    'ep': ('Epistles', [r'Ep(?:ist(?:ol\w*|\.)|\.)', r'EP\.'], None), 'ap': ('Ars poetica', [r'(?:de\s+)?Art(?:e|\.)\s*Poet\w*\.?', r'A\.\s*P\.'], None)}, None)
cl('ovid', 'Ovid', [L('Ovid', 'ius|ii|io|ium'), L('Ouid', 'ius|ii|io|ium'), r'O[vu]id\.', r'Ovide', r'Ovid'], {'met': ('Metamorphoses', [r'Metam(?:orph)?\w*\.?'], None), 'fast': ('Fasti', [r'Fast(?:or\w*|\.)'], None), 'trist': ('Tristia', [r'Trist\w*\.?'], None), 'her': ('Heroides', [r'Her(?:oid\w*|\.)'], None), 'pont': ('Ex Ponto', [r'(?:ex\s+)?Pont(?:o|\.)'], None), 'ars': ('Ars amatoria', [r'(?:de\s+)?Art(?:e|\.)\s*Am\w*\.?'], None)}, None)
cl('juvenal', 'Juvenal', [L('Juvenal', 'is|i|em'), L('Iuuenal', 'is|i|em'), r'Juv(?:en)?\.', r'Juvénal', r'Juvenal'], {'sat': ('Satires', [r'Sat(?:yr\w*|\.)'], None)}, 'sat')
cl('lucan', 'Lucan', [L('Lucan', 'us|i|o|um'), r'Lucan\.', r'Lucain'], {}, None)
cl('lucretius', 'Lucretius', [L('Lucret', 'ius|ii|io|ium'), r'Lucret\.', r'Lucrèce'], {}, None)
cl('martial', 'Martial', [L('Martial', 'is|i|em'), r'Mart\.', r'Martial'], {}, None)
cl('terence', 'Terence', [L('Terent', 'ius|ii|io|ium'), r'Ter(?:ent)?\.', r'Térence'], {}, None)
cl('plautus', 'Plautus', [L('Plaut', 'us|i|o|um'), r'Plaut\.', r'Plaute'], {}, None)
cl('euripides', 'Euripides', [L('Euripid', 'es|is|i|em|e'), r'Eurip\.', r'Euripide'], {}, None)
cl('sophocles', 'Sophocles', [L('Sophocl', 'es|is|i|em|e'), r'Soph(?:ocl)?\.', r'Sophocle'], {}, None)
cl('aeschylus', 'Aeschylus', [r'(?:Ae|Æ)schyl\w*', r'Eschyle'], {}, None)
cl('aelian', 'Aelian', [r'(?:Ae|Æ)lian(?:us|i|o|um)?\b', r'(?:Ae|Æ)l(?:ian)?\.', r'[ÉE]lien'], {'vh': ('Varia historia', [r'Var(?:ia|\.)\s*Hist\w*\.?', r'V\.\s*H\.'], None), 'na': ('De natura animalium', [r'(?:de\s+)?(?:Nat(?:ura|\.)\s*)?Anim\w*\.?'], None)}, None)
cl('athenaeus', 'Athenaeus', [r'Athen(?:ae|æ)(?:us|i|o|um)', r'Athen(?:ae|æ)?\.', r'Athénée'], {}, None)
cl('diogenes', 'Diogenes Laertius', [r'Diog(?:enes|enis|eni|enem|ene|\.)\s*La(?:ert|ërt)\w*\.?', r'Laert(?:ius|ii|io|ium|\.)', r'Laërt\w*', r'Diogène\s+Laërce', r'Diog\.'], {}, None)
cl('sextus', 'Sextus Empiricus', [r'Sext(?:us|i|o|um|\.)\s*Emp\w*\.?', r'Sextus'], {}, None)
cl('stobaeus', 'Stobaeus', [r'Stob(?:ae|æ)(?:us|i|o|um)', r'Stob\.', r'Stobée'], {}, None)
cl('porphyry', 'Porphyry', [L('Porphyr', 'ius|ii|io|ium'), r'Porph\.', r'Porphyre'], {}, None)
cl('iamblichus', 'Iamblichus', [r'[IJ]amblich\w*'], {}, None)
cl('macrobius', 'Macrobius', [L('Macrob', 'ius|ii|io|ium'), r'Macrob\.'], {}, None)
cl('servius', 'Servius', [L('Serv', 'ius|ii|io|ium'), r'Serv\.'], {}, None)
cl('solinus', 'Solinus', [L('Solin', 'us|i|o|um')], {}, None)
cl('mela', 'Pomponius Mela', [r'(?:Pomp(?:on(?:ius)?|\.)\s*)?Mela\b', r'Mel\.'], {}, None)
cl('vegetius', 'Vegetius', [L('Veget', 'ius|ii|io|ium'), r'Veget\.'], {}, None)
cl('frontinus', 'Frontinus', [L('Frontin', 'us|i|o|um')], {}, None)
cl('polyaenus', 'Polyaenus', [r'Poly(?:ae|æ)n(?:us|i|o|um)', r'Polyæn\.'], {}, None)
cl('simplicius', 'Simplicius', [L('Simplic', 'ius|ii|io|ium')], {}, None)
cl('hierocles', 'Hierocles', [L('Hierocl', 'es|is|i|em|e')], {}, None)
cl('isocrates', 'Isocrates', [L('Isocrat', 'es|is|i|em|e'), r'Isocr(?:at)?\.', r'Isocrate'], {}, None)
cl('demosthenes', 'Demosthenes', [L('Demosthen', 'es|is|i|em|e'), r'Demosth\.', r'Démosthène'], {}, None)
cl('aristophanes', 'Aristophanes', [L('Aristophan', 'es|is|i|em|e'), r'Aristoph\.'], {}, None)
cl('pausanias', 'Pausanias', [r'Pausan(?:ias|iae|iæ|\.)', r'Paus\.'], {}, None)
cl('herodian', 'Herodian', [L('Herodian', 'us|i|o|um'), r'Hérodien'], {}, None)
cl('zonaras', 'Zonaras', [r'Zonar(?:as|ae|æ|am|\.)'], {}, None)
cl('agathias', 'Agathias', [r'Agathi(?:as|ae|æ|am|\.)'], {}, None)
cl('nicetas', 'Nicetas Choniates', [r'Nicet(?:as|ae|æ|am|\.)'], {}, None)
cl('chalcocondylas', 'Laonicus Chalcocondylas', [r'Chalcocondyl\w*'], {}, None)
cl('gregoras', 'Nicephorus Gregoras', [r'Gregor(?:as|ae|am)\b'], {}, None)
cl('velleius', 'Velleius Paterculus', [r'Vell(?:e|ej|ei)(?:us|i|o|um)', r'Paterc\w*', r'Vell\.'], {}, None)
cl('silius', 'Silius Italicus', [r'Sil(?:ius|ii|io|\.)\s*(?:Ital\w*\.?)?'], {}, None)
cl('statius', 'Statius', [L('Stat', 'ius|ii|io|ium'), r'Stat\.\s*(?:Theb|Silv)'], {}, None)
cl('claudian', 'Claudian', [L('Claudian', 'us|i|o|um'), r'Claud\.'], {}, None)
cl('manilius', 'Manilius', [L('Manil', 'ius|ii|io|ium')], {}, None)
cl('oppian', 'Oppian', [L('Oppian', 'us|i|o|um')], {}, None)
cl('lucian', 'Lucian', [L('Lucian', 'us|i|o|um'), r'Lucien'], {}, None)
cl('marcellinus', 'Ammianus', [r'Marcellin(?:us|i|o)\b'], {}, None)
cl('cassiodorus', 'Cassiodorus', [L('Cassiodor', 'us|i|o|um'), r'Cassiod\.'], {}, None)
cl('varro', 'Varro', [L('Varr', 'o|onis|oni|onem|one'), r'Varr\.'], {}, None)
cl('columella', 'Columella', [r'Columell\w*'], {}, None)
cl('vitruvius', 'Vitruvius', [L('Vitruv', 'ius|ii|io|ium')], {}, None)
cl('festus', 'Festus', [r'Fest(?:us|i|o)\b'], {}, None)
cl('nonius', 'Nonius Marcellus', [r'Noni(?:us|i)\b'], {}, None)
cl('phaedrus', 'Phaedrus', [r'Ph(?:ae|æ)dr(?:us|i|o)\b'], {}, None)
cl('hesiod', 'Hesiod', [L('Hesiod', 'us|i|o|um'), r'Hésiode'], {}, None)
cl('pindar', 'Pindar', [L('Pindar', 'us|i|o|um'), r'Pindare'], {}, None)
cl('theophrastus', 'Theophrastus', [L('Theophrast', 'us|i|o|um')], {}, None)
cl('menander', 'Menander', [L('Menandr', 'i|o|um'), r'Menander', r'Ménandre'], {}, None)
cl('photius', 'Photius', [L('Phot', 'ius|ii|io|ium')], {}, None)
cl('eunapius', 'Eunapius', [L('Eunap', 'ius|ii|io|ium')], {}, None)
cl('zosimus', 'Zosimus', [L('Zosim', 'us|i|o|um')], {}, None)
cl('nepos', 'Cornelius Nepos', [r'(?:Corn(?:el(?:ius)?|\.)\s*)?Nep(?:os|otis|\.)', r'Aemil(?:ius)?\.\s*Prob\w*'], {}, None)
cl('suidas', 'Suidas', [r'Suid(?:as|ae|æ|am|\.)'], {}, None)
cl('pomponius', 'Sextus Pomponius', [r'Pomponi(?:us|i)\b'], {}, None)
cl('marcus_cato', 'Cato the Elder', [r'Cato\s+(?:de\s+)?R(?:e|\.)\s*R(?:ust|\.)'], {}, None)

# ---- the Fathers and the councils
pa('augustine', 'Augustine', [L('Augustin', 'us|i|o|um'), r'Aug(?:ust)?\.', r'August\.', r'S\.\s*Augustin', r'Augustin', r'Austin', r'AUGUST\w*'], {
    'cd': ('De civitate Dei', [r'(?:de\s+)?Civ(?:it(?:ate|\.)|\.)\s*Dei', r'Cit[ée]\s+de\s+Dieu', r'City\s+of\s+God', r'C\.\s*D\.', r'ciuit\.?\s*Dei', r'Ciuit\.'], None),
    'conf': ('Confessiones', [r'Conf(?:ess(?:ion\w*|\.)|\.)'], None),
    'faust': ('Contra Faustum', [r'(?:contra\s+|cont\.\s*|c\.\s*)Faust\w*\.?', r'Faust(?:um|\.)'], None),
    'ep': ('Epistulae', [r'Ep(?:ist(?:ol(?:a|ae|æ|is)|\.)|\.)', r'Lettres?'], None),
    'lib': ('De libero arbitrio', [r'(?:de\s+)?lib(?:ero|\.)\s*arb\w*\.?'], None),
    'ps': ('Enarrationes in Psalmos', [r'(?:in\s+)?Ps(?:al(?:m\w*)?|\.)\w*\.?'], None),
    'qq': ('Quaestiones in Heptateuchum', [r'Qu(?:aest|æst)\w*\.?'], None),
    'retr': ('Retractationes', [r'Retract\w*\.?'], None),
    'doc': ('De doctrina christiana', [r'(?:de\s+)?Doct(?:r(?:ina)?|\.)\w*\.?\s*Christ\w*\.?'], None),
    'serm': ('Sermones', [r'Serm(?:on\w*|\.)'], None),
    'trin': ('De Trinitate', [r'(?:de\s+)?Trin(?:it\w*|\.)'], None),
    'jul': ('Contra Julianum', [r'(?:contra\s+)?[IJ]ul(?:ian\w*|\.)'], None)}, None)
pa('jerome', 'Jerome', [L('Hieronym', 'us|i|o|um'), r'Hieron(?:ym)?\.', r'S\.\s*J[ée]r[ôo]me', r'J[ée]r[ôo]me', r'Jerom\w*'], {}, None)
pa('ambrose', 'Ambrose', [L('Ambros', 'ius|ii|io|ium'), r'Ambr(?:os)?\.', r'S\.\s*Ambroise', r'Ambroise', r'Ambrose'], {'off': ('De officiis ministrorum', [r'(?:de\s+)?Off(?:ic(?:iis|\.)|\.)'], None)}, None)
pa('chrysostom', 'John Chrysostom', [L('Chrysostom', 'us|i|o|um'), r'Chrys(?:ost)?\.', r'Chrysostome', r'Chrysostom'], {}, None)
pa('tertullian', 'Tertullian', [L('Tertullian', 'us|i|o|um'), r'Tert(?:ull)?\.', r'Tertullien', r'Tertullian'], {}, None)
pa('lactantius', 'Lactantius', [L('Lactant', 'ius|ii|io|ium'), r'Lact(?:ant)?\.', r'Lactance'], {'inst': ('Divinae institutiones', [r'(?:Div(?:in\w*|\.)\s*)?Inst(?:it\w*|\.)'], None)}, None)
pa('cyprian', 'Cyprian', [L('Cyprian', 'us|i|o|um'), r'Cypr\.', r'S\.\s*Cyprien'], {}, None)
pa('gregory', 'Gregory the Great', [r'Greg(?:or(?:ius|ii|io|ium)|\.)(?:\s*(?:Magn\w*|M\.|Papa))?', r'S\.\s*Gr[ée]goire', r'GREGOR\.'], {'mor': ('Moralia in Job', [r'Moral(?:ia|ium|\.)'], None), 'reg': ('Registrum epistolarum', [r'Regist\w*\.?', r'Ep(?:ist\w*|\.)'], None)}, None)
pa('gregory_naz', 'Gregory of Nazianzus', [r'Greg(?:or(?:ius|ii|io)|\.)\s*Naz\w*\.?', r'Nazianz\w*'], {}, None)
pa('gregory_nyssa', 'Gregory of Nyssa', [r'Greg(?:or(?:ius|ii|io)|\.)\s*Nyss\w*\.?'], {}, None)
pa('basil', 'Basil of Caesarea', [L('Basil', 'ius|ii|io|ium'), r'Basil\.', r'S\.\s*Basile'], {}, None)
pa('origen', 'Origen', [r'Origen(?:es|is|i|em|e)\b', r'Orig\.', r'Orig[èe]ne'], {'cels': ('Contra Celsum', [r'(?:contra\s+|adv\.\s*)Cels\w*\.?', r'Cels(?:um|\.)'], None)}, None)
pa('clement', 'Clement of Alexandria', [r'Clem(?:ens|entis|enti|entem|\.)\s*Alex\w*\.?', r'Clément\s+d\'Alexandrie'], {'strom': ('Stromata', [r'Strom\w*\.?'], None)}, None)
pa('eusebius', 'Eusebius', [L('Euseb', 'ius|ii|io|ium'), r'Euseb\.', r'Eus[èe]be'], {'he': ('Historia ecclesiastica', [r'Hist(?:or\w*|\.)\s*Eccl\w*\.?', r'H\.\s*E\.'], None), 'pe': ('Praeparatio evangelica', [r'Pr(?:aep|æp)\w*\.?\s*(?:Evang\w*\.?)?'], None), 'vc': ('Vita Constantini', [r'(?:de\s+)?Vit(?:a|\.)\s*Const\w*\.?'], None)}, None)
pa('irenaeus', 'Irenaeus', [r'Iren(?:ae|æ)(?:us|i|o|um)', r'Iren\.', r'Irénée'], {}, None)
pa('justin_martyr', 'Justin Martyr', [r'Iustin(?:us)?\s+Mart\w*', r'Justin(?:us)?\s+Mart\w*', r'Justin\s+Martyr'], {}, None)
pa('athanasius', 'Athanasius', [L('Athanas', 'ius|ii|io|ium'), r'Athan\.'], {}, None)
pa('epiphanius', 'Epiphanius', [L('Epiphan', 'ius|ii|io|ium'), r'Epiph\.'], {}, None)
pa('theodoret', 'Theodoret', [L('Theodoret', 'us|i|o|um'), r'Theod(?:or)?et\.', r'Théodoret'], {}, None)
pa('socrates_sch', 'Socrates Scholasticus', [r'Socrat(?:es|is|i|em|e)\s+(?:Schol\w*|Hist\w*|lib)', r'Socr\.\s*Hist'], {}, None)
pa('sozomen', 'Sozomen', [L('Sozomen', 'us|i|o|um'), r'Sozom\.'], {}, None)
pa('evagrius', 'Evagrius', [L('Euagr', 'ius|ii|io|ium'), L('Evagr', 'ius|ii|io|ium')], {}, None)
pa('nicephorus', 'Nicephorus Callistus', [r'Niceph(?:or(?:us|i|o)|\.)'], {}, None)
pa('isidore', 'Isidore of Seville', [L('Isidor', 'us|i|o|um'), r'Isid\.', r'Isidore'], {'etym': ('Etymologiae', [r'Etym(?:ol\w*|\.)', r'Orig(?:in\w*|\.)'], None)}, None)
pa('bede', 'Bede', [L('Bed', 'a|ae|æ|am'), r'Bède', r'Bede\b'], {}, None)
pa('bernard', 'Bernard of Clairvaux', [r'Bern(?:ard(?:us|i|o|um)|\.)', r'S\.\s*Bernard'], {}, None)
pa('arnobius', 'Arnobius', [L('Arnob', 'ius|ii|io|ium')], {}, None)
pa('salvian', 'Salvian', [L('Salvian', 'us|i|o|um'), L('Saluian', 'us|i|o|um')], {}, None)
pa('optatus', 'Optatus', [L('Optat', 'us|i|o|um')], {}, None)
pa('hilary', 'Hilary of Poitiers', [L('Hilar', 'ius|ii|io|ium'), r'Hilar\.'], {}, None)
pa('leo', 'Leo the Great', [r'Leo(?:nis|ni|nem|ne)?\s+(?:Magn\w*|Papa|I\b)', r'S\.\s*L[ée]on'], {}, None)
pa('gratian', 'Gratian (Decretum)', [r'Gratian(?:us|i|o|um)?\b', r'Decret(?:um|i|o|\.)(?!al)', r'Decr\.'], {}, None)
pa('decretales', 'Decretales (Liber Extra)', [r'Decretal(?:es|ium|ibus|\.)\w*', r'Extra\b', r'Sext(?:o|us)\b', r'Clementin\w*', r'in\s+VI\b'], {}, None)
pa('councils', 'Councils', [r'Conc(?:il(?:ium|ii|io|e)|\.)\s*\w+', r'Concile\s+de\s+\w+'], {}, None)
pa('canones', 'Canones apostolorum', [r'Can(?:on(?:es|\.)|\.)\s*Apost\w*\.?'], {}, None)

# ---- the scholastics and the jurists of the schools
sc('aquinas', 'Thomas Aquinas', [r'(?:D(?:iv(?:us|i|o)|\.)|S(?:anct(?:us|i|o)|\.)|B\.)\s*Thom(?:as|ae|æ|am|\.)', r'Thom(?:as|ae|æ|am)?\.?(?=\s*(?:in\s+)?(?:\d|[IV]+\b|p\.|par|q\.|qu|prima|1\.\s*2|2\.\s*2|Sum|contra))', r'Th\.(?=\s*(?:\d|q\.|qu|1\.\s*2|2\.\s*2|2,\s*2))', r'S\.\s*Thomas', r'St\.?\s+Thomas', r'Aquin(?:as|at\w*|o)', r'D\.\s*Th\.', r'Thomas\s+(?:d\'|of\s+)Aquin\w*'], {
    'st': ('Summa theologiae', [r'Sum(?:ma|m\.|\.)(?:\s*Theol\w*\.?)?', r'(?:prima|secunda|tertia)\s+(?:secundae|secundæ|partis)', r'(?:1|I|2|II|3|III)\.?\s*(?:,|\.)?\s*(?:2|II|2ae|2æ)?\.?\s*q'], 'aquinas-summa-latin'),
    'scg': ('Summa contra gentiles', [r'(?:contra|cont\.)\s*Gent\w*\.?'], None),
    'sent': ('Commentum in Sententias', [r'(?:in\s+)?(?:\d|[IV]+)\.?\s*Sent(?:ent\w*|\.)', r'in\s+(?:\d|[IV]+)\.?\s*(?:Sent|d\.|dist)'], None),
    'reg': ('De regimine principum', [r'(?:de\s+)?Reg(?:im\w*|\.)\s*Princ\w*\.?'], None),
    'pol': ('In libros Politicorum', [r'(?:in\s+)?Pol(?:it\w*|\.)'], None),
    'eth': ('In libros Ethicorum', [r'(?:in\s+)?Eth(?:ic\w*|\.)'], None)}, 'st')
sc('scotus', 'John Duns Scotus', [r'Scotus', r'Scoti(?=\s+(?:in|Sent|d\.|dist))', r'Duns\b'], {}, None)
sc('cajetan', 'Cajetan', [L('Ca(?:i|j)etan', 'us|i|o|um'), r'Ca(?:i|j)et(?:an)?\.', r'CAIET\w*'], {}, None)
sc('soto', 'Domingo de Soto', [r'(?:Domin(?:icus|ic\w*|\.)\s*(?:à\s+|a\s+|de\s+)?)?Sot(?:o|us|i)\b', r'Sot\.'], {'iur': ('De iustitia et iure', [r'(?:de\s+)?[IJ]ust(?:it(?:ia|\.)|\.)\s*(?:&|et)\s*[IJ]ur\w*\.?', r'de\s+[IJ]ust\w*\.?'], None)}, 'iur')
sc('vitoria', 'Francisco de Vitoria', [r'Vict(?:oria|or(?:iae|iæ|ia)|\.)\b', r'Vitori\w*', r'Franc(?:iscus|\.)\s*(?:à\s+|a\s+|de\s+)?Vict\w*'], {'relind': ('Relectio de Indis', [r'(?:de\s+)?Ind(?:is|\.)'], None), 'reljb': ('Relectio de iure belli', [r'(?:de\s+)?[IJ]ur(?:e|\.)\s*bell\w*'], None)}, None)
sc('vasquez', 'Fernando Vázquez de Menchaca / Gabriel Vázquez', [r'Vasq(?:u(?:ez|es|ius|ii|io|ium)|\.)', r'V[aá]zq?u?ez', r'Vasq\.'], {'cont': ('Controversiae illustres', [r'(?:Contr(?:ov\w*|\.)\s*)?(?:Illustr\w*|ill\.)'], None)}, None)
sc('molina', 'Luis de Molina', [L('Molin', r'a|ae|æ|am|\.'), r'Molin\.'], {'iur': ('De iustitia et iure', [r'(?:de\s+)?[IJ]ust\w*\.?'], None)}, 'iur')
sc('lessius', 'Leonardus Lessius', [L('Less', 'ius|ii|io|ium'), r'Less\.'], {'iur': ('De iustitia et iure', [r'(?:de\s+)?[IJ]ust\w*\.?'], None)}, 'iur')
sc('covarruvias', 'Diego de Covarrubias', [r'Co[vu]arr?(?:uvias|ubias|uu?ias|\.)\w*', r'Covar\.', r'Couar\.', r'Couarr\.', r'Covarr\.'], {}, None)
sc('navarrus', 'Martín de Azpilcueta (Navarrus)', [r'Na[vu]arr(?:us|i|o|um|\.)', r'Nauar\.', r'Navar\.', r'Nauarr?\.'], {}, None)
sc('sylvester', 'Sylvester Prierias', [r'S[yi]l[vu]est(?:er|ri|ro|rum|\.)', r'S[yi]lu?\.', r'Silv\.', r'Syl\.', r'Sylu\.'], {}, None)
sc('banez', 'Domingo Báñez', [r'Ba[ñn](?:n)?es\b', r'Ba[ñn]ez', r'Bann\.'], {}, None)
sc('medina', 'Bartolomé de Medina / Juan de Medina', [r'Medin(?:a|ae|æ|\.)'], {}, None)
sc('gerson', 'Jean Gerson', [L('Gerson', '|is|i|em|e')], {}, None)
sc('durandus', 'Durandus of Saint-Pourçain', [L('Durand', 'us|i|o|um'), r'Durand\.'], {}, None)
sc('ockham', 'William of Ockham', [r'O(?:c|cc)ham\w*', r'Ochamus'], {}, None)
sc('biel', 'Gabriel Biel', [r'Biel\b', r'Gabr(?:iel|\.)\s*(?:Biel)?'], {}, None)
sc('almain', 'Jacques Almain', [r'Almain\w*'], {}, None)
sc('maior', 'John Major', [r'Maior\b', r'Ioan(?:nes|\.)\s*Maior'], {}, None)
sc('henricus', 'Henry of Ghent', [r'Henr(?:icus|\.)\s*(?:de\s+)?Gand\w*'], {}, None)
sc('alensis', 'Alexander of Hales', [r'Alens(?:is|\.)', r'Alex(?:ander|\.)\s*(?:de\s+)?Ales\w*'], {}, None)
sc('bonaventure', 'Bonaventure', [r'Bona[vu]entur\w*', r'Bonau\.'], {}, None)
sc('albertus', 'Albertus Magnus', [r'Albert(?:us|i|o|um)\s+Magn\w*', r'Alb(?:ert)?\.\s*Magn\w*'], {}, None)
sc('richardus', 'Richard of Middleton', [r'Ricard(?:us|\.)'], {}, None)
sc('turrecremata', 'Juan de Torquemada', [r'Turrecrem\w*'], {}, None)
sc('castro', 'Alfonso de Castro', [r'(?:Alph(?:ons(?:us|\.)|\.)\s*)?(?:à\s+|a\s+|de\s+)Castr(?:o|\.)'], {}, None)
sc('azor', 'Juan Azor', [r'Azor\b'], {}, None)
sc('valentia', 'Gregory of Valencia', [r'(?:Greg(?:or(?:ius)?|\.)\s*(?:de\s+)?)?Valent(?:ia|\.)'], {}, None)
sc('driedo', 'Johannes Driedo', [r'Dried(?:o|\.)'], {}, None)
sc('sanchez', 'Tomás Sánchez', [r'Sanch(?:ez|ius|\.)\w*'], {}, None)
sc('lorca', 'Pedro de Lorca', [r'Lorc(?:a|\.)'], {}, None)
sc('salon', 'Miguel Bartolomé Salón', [r'Salon\b'], {}, None)
sc('aragon', 'Pedro de Aragón', [r'Aragon\b'], {}, None)
sc('mariana', 'Juan de Mariana', [L('Marian', r'a|ae|æ|am|\.')], {}, None)
sc('ayala', 'Balthazar Ayala', [r'Ayal(?:a|ae|æ|am|à|\.)'], {}, None)
sc('gentili', 'Alberico Gentili', [r'Gentil(?:is|ius|ii|io|i)\b', r'Alberic(?:us|\.)\s*Gent\w*', r'Alb(?:er)?\.\s*Gent\w*'], {}, None)
sc('laudensis', 'Martinus Laudensis', [r'Mart(?:in(?:us)?|\.)\s*Laud\w*\.?'], {}, None)
sc('pezantius', 'Joannes Pezantius', [r'Pezant\w*'], {}, None)
sc('restaurus', 'Restaurus Castaldus', [r'Restaur\w*'], {}, None)
sc('simancas', 'Diego de Simancas', [r'Siman(?:c\w*|\.)'], {}, None)
sc('arias', 'Arias Pinelus', [r'Arias\b', r'Arias\s+Pinel\w*'], {}, None)
sc('panormitanus', 'Panormitanus (Nicolaus de Tudeschis)', [r'Panorm(?:it\w*|\.)', r'Abbas\b', r'Abb\.'], {}, None)
sc('hostiensis', 'Hostiensis', [r'Hosti(?:ens\w*|\.)', r'Host\.'], {}, None)
sc('innocent', 'Innocent IV (commentator)', [r'Innoc(?:ent(?:ius|ii|io)|\.)'], {}, None)
sc('ioannes_andreae', 'Johannes Andreae', [r'Io(?:an|h)?\.\s*Andr\w*', r'Joan(?:nes)?\.\s*Andr\w*'], {}, None)
sc('glossa', 'Glossa ordinaria', [r'Gloss(?:a|ae|æ|\.)', r'Gl\.'], {}, None)

lw('bartolus', 'Bartolus de Saxoferrato', [L('Bartol', 'us|i|o|um'), r'Bart(?:ol)?\.', r'Bartole'], {}, None)
lw('baldus', 'Baldus de Ubaldis', [L('Bald', 'us|i|o|um'), r'Bald\.', r'Balde'], {}, None)
lw('jason', 'Jason de Mayno', [r'Ias(?:on|\.)\b', r'Jas(?:on|\.)\b'], {}, None)
lw('alciatus', 'Andrea Alciato', [L('Alciat', 'us|i|o|um'), r'Alciat\.'], {}, None)
lw('cujacius', 'Jacques Cujas', [L('Cuiac', 'ius|ii|io|ium'), L('Cujac', 'ius|ii|io|ium'), r'Cu[ij]ac\.', r'Cujas'], {}, None)
lw('donellus', 'Hugues Doneau', [L('Donell', 'us|i|o|um'), r'Donell?\.', r'Doneau'], {}, None)
lw('duarenus', 'François Douaren', [L('Duaren', 'us|i|o|um'), r'Duar\.'], {}, None)
lw('connanus', 'François de Connan', [L('Connan', 'us|i|o|um'), r'Conan\w*'], {}, None)
lw('vinnius', 'Arnold Vinnius', [L('Vinn', 'ius|ii|io|ium')], {}, None)
lw('huber', 'Ulrich Huber', [r'Huber(?:us|i|o|um)?\b'], {}, None)
lw('voet', 'Johannes Voet', [r'Vo[eë]t(?:ius|ii|io|ium)?\b'], {}, None)
lw('gail', 'Andreas Gail', [r'Ga(?:i|il)l(?:ius|ii|io|ium)?\b', r'Gail\.'], {}, None)
lw('mynsinger', 'Joachim Mynsinger', [r'Myns(?:ing\w*|\.)'], {}, None)
lw('carpzov', 'Benedict Carpzov', [r'Carpz(?:ov(?:ius|ii|io|ium)?|\.)\w*'], {}, None)
lw('farinacius', 'Prospero Farinacci', [r'Farin(?:ac\w*|\.)'], {}, None)
lw('brunnemann', 'Johann Brunnemann', [r'Brunnem\w*'], {}, None)
lw('ziegler', 'Caspar Ziegler', [L('Ziegler', 'us|i|o|um'), r'Ziegl(?:er)?\.', r'Ziegler'], {}, None)
lw('boecler', 'Johann Heinrich Boecler', [r'B(?:oe|œ|ö)cler(?:us|i|o|um)?\b', r'B(?:oe|œ)cl(?:er)?\.'], {}, None)
lw('hertius', 'Johann Nikolaus Hert', [r'Hert(?:ius|ii|io|ium|\.)\b'], {}, None)
lw('conring', 'Hermann Conring', [r'Conring\w*'], {}, None)
lw('arnisaeus', 'Henning Arnisaeus', [r'Arnis(?:ae|æ)\w*'], {}, None)
lw('besold', 'Christoph Besold', [r'Besold\w*'], {}, None)
lw('reinking', 'Dietrich Reinking', [r'Reinking\w*'], {}, None)
lw('limnaeus', 'Johannes Limnaeus', [r'Limn(?:ae|æ)\w*'], {}, None)
lw('schilter', 'Johann Schilter', [r'Schilter\w*'], {}, None)
lw('bodin', 'Jean Bodin', [L('Bodin', 'us|i|o|um'), r'Bodin\.', r'Bod\.', r'Bodin'], {'rep': ('Les six livres de la République', [r'(?:de\s+)?Rep(?:ub(?:lica|\.)?|\.)\w*\.?', r'R[ée]publique', r'Commonwealth'], None)}, 'rep')
lw('selden', 'John Selden', [L('Selden', 'us|i|o|um'), r'Seld\.', r'Selden', r'SELDEN\w*', r'Felden\w*'], {
    'jng': ('De jure naturali et gentium juxta disciplinam Ebraeorum', [r'(?:de\s+)?[IJ](?:ure|ur\.|\.)\s*N(?:at\w*|\.)\s*(?:&|et)\s*G(?:ent\w*|\.)\w*\.?(?:\s*(?:juxta|secundum)\s+disc\w*\.?\s*(?:Ebr|Hebr)\w*\.?)?', r'(?:juxta|secundum)\s+disc'], None),
    'mc': ('Mare clausum', [r'Mar(?:e|\.)\s*claus\w*\.?'], None),
    'syn': ('De synedriis', [r'(?:de\s+)?Synedr\w*\.?'], None),
    'ux': ('Uxor Ebraica', [r'Ux(?:or|\.)\s*(?:Ebr|Hebr)\w*\.?'], None),
    'diis': ('De diis Syris', [r'(?:de\s+)?D(?:iis|\.)\s*Syr\w*\.?'], None),
    'tit': ('Titles of Honour', [r'Titles\s+of\s+Hon\w*'], None),
    'succ': ('De successionibus', [r'(?:de\s+)?Succ(?:ess\w*|\.)'], None)}, 'jng')
lw('machiavelli', 'Niccolò Machiavelli', [r'Machiav(?:el(?:li|lus|li\'s)?|\.)\w*', r'Machiavel'], {'pr': ('The Prince', [r'Prince', r'Princip\w*'], None), 'disc': ('Discourses on Livy', [r'Disc(?:ours\w*|orsi|\.)'], None)}, None)
lw('charron', 'Pierre Charron', [r'Charron\w*', r'Charon\b'], {'sag': ('De la sagesse', [r'(?:de\s+la\s+)?Sagesse', r'Sapient\w*'], None)}, 'sag')
lw('montaigne', 'Michel de Montaigne', [r'Montaign\w*', r'MONTAGNE', r'Montagne'], {'ess': ('Essais', [r'Essais?', r'Essays?'], None)}, 'ess')
lw('bacon', 'Francis Bacon', [L('Bacon', '|is|i|em|e'), r'Baco\b', r'Bac\.', r'Lord\s+Bacon', r'Verulam\w*'], {'aug': ('De augmentis scientiarum', [r'(?:de\s+)?Aug(?:m\w*|\.)\s*Sc\w*\.?'], None), 'ess': ('Essays', [r'Ess(?:ays?|\.)', r'Serm\w*\.?\s*Fid\w*'], None), 'no': ('Novum organum', [r'Nov(?:um|\.)\s*Org\w*\.?'], None)}, None)
lw('hooker', 'Richard Hooker', [r'Hooker\w*'], {'eccl': ('Of the Laws of Ecclesiastical Polity', [r'Eccl(?:es(?:iastical)?|\.)\s*Pol\w*\.?'], None)}, 'eccl')
lw('filmer', 'Robert Filmer', [r'Filmer\w*', r'Sir\s+Rob(?:ert)?\.?\s+Filmer'], {'patr': ('Patriarcha', [r'Patriarcha'], None)}, 'patr')
lw('sidney', 'Algernon Sidney', [r'Sidney\w*', r'Sydney\b'], {'disc': ('Discourses concerning Government', [r'Discourses?\s+(?:concerning|on)\s+Government'], None)}, 'disc')
lw('harrington', 'James Harrington', [r'Harrington\w*'], {'oc': ('Oceana', [r'Oceana'], None)}, None)
lw('milton', 'John Milton', [L('Milton', '|i|o|um'), r'Milton'], {'pl': ('Paradise Lost', [r'Par(?:adise|\.)\s*Lost'], None), 'def': ('Defensio pro populo Anglicano', [r'Defens\w*\.?\s*(?:pro\s+)?Pop\w*'], None)}, None)
lw('hume', 'David Hume', [r'Hume\w*', r'Mr\.?\s+Hume', r'HUME'], {'hist': ('History of England', [r'Hist(?:ory|\.)\s+(?:of\s+)?(?:England|Eng\.)', r'History'], None), 'ess': ('Essays, Moral and Political', [r'Essays?'], None), 'treat': ('A Treatise of Human Nature', [r'Treatise\s+of\s+Human\s+Nature'], None), 'enq': ('Enquiries', [r'Enquiry\s+concerning'], None)}, None)
lw('smith', 'Adam Smith', [r'Dr\.?\s+Smith', r'Adam\s+Smith', r'Smith\'s', r'Smith’s'], {'wn': ('The Wealth of Nations', [r'Wealth\s+of\s+Nations'], None), 'tms': ('The Theory of Moral Sentiments', [r'Theory\s+of\s+Moral\s+Sentiments', r'Moral\s+Sentiments'], None)}, None)
lw('robertson', 'William Robertson', [r'Dr\.?\s+Robertson', r'Robertson\w*'], {}, None)
lw('ferguson', 'Adam Ferguson', [r'Dr\.?\s+Ferguson', r'Ferguson\w*'], {}, None)
lw('blackstone', 'William Blackstone', [r'Blackst(?:one|\.)\w*', r'Bl\.\s*Comm?\.'], {'comm': ('Commentaries on the Laws of England', [r'Comm(?:entaries|\.)'], None)}, 'comm')
lw('coke', 'Edward Coke', [r'Coke\w*', r'Co\.\s*(?:Litt|Inst|Rep)\w*\.?', r'Lord\s+Coke', r'Sir\s+Edward\s+Coke'], {'inst': ('Institutes of the Laws of England', [r'Inst(?:it\w*|\.)', r'(?:on\s+)?Litt(?:leton|\.)'], None), 'rep': ('Reports', [r'Rep(?:orts|\.)'], None)}, 'inst')
lw('bracton', 'Bracton', [r'Bract(?:on|\.)\w*'], {}, None)
lw('glanvill', 'Glanvill', [r'Glanvil\w*', r'Glanv\.'], {}, None)
lw('littleton', 'Thomas Littleton', [r'Littleton\w*', r'Litt\.'], {}, None)
lw('fleta', 'Fleta', [r'Fleta\b'], {}, None)
lw('hale', 'Matthew Hale', [r'(?:Sir\s+Matthew\s+|Lord\s+Chief\s+Justice\s+)?Hale(?:\'s|’s)?\b(?!\w)', r'Hale\'s\s+Hist'], {}, None)
lw('spelman', 'Henry Spelman', [r'Spelm(?:an|\.)\w*'], {'gloss': ('Glossarium', [r'Gloss(?:ar\w*|\.)'], None)}, None)
lw('madox', 'Thomas Madox', [r'Madox\w*'], {}, None)
lw('dugdale', 'William Dugdale', [r'Dugdale\w*'], {}, None)
lw('brady', 'Robert Brady', [r'Brady\w*', r'Dr\.?\s+Brady'], {}, None)
lw('rymer', 'Thomas Rymer (Foedera)', [r'Rymer\w*', r'F(?:oe|œ)dera'], {}, None)
lw('wilkins', 'David Wilkins (Leges Anglo-Saxonicae)', [r'Wilkins\w*', r'Leges\s+Anglo'], {}, None)
lw('lambard', 'William Lambarde', [r'Lambard\w*'], {}, None)
lw('matthew_paris', 'Matthew Paris', [r'M(?:at(?:th)?\.|atth(?:ew|aeus)|\.)\s*Paris'], {}, None)
lw('hoveden', 'Roger of Hoveden', [r'Hoveden\w*', r'Hov\.'], {}, None)
lw('stair', 'James Dalrymple, Viscount Stair', [r'Stair\w*', r'Lord\s+Stair'], {'inst': ('Institutions of the Law of Scotland', [r'Inst(?:itutions?|\.)'], None)}, 'inst')
lw('craig', 'Thomas Craig', [r'Craig(?:ius|ii|io)?\b'], {'feud': ('Jus feudale', [r'[IJ]us\s+feud\w*', r'de\s+feud\w*'], None)}, 'feud')
lw('erskine', 'John Erskine', [r'Erskine\w*'], {}, None)
lw('mackenzie', 'George Mackenzie', [r'Mackenzie\w*', r'M\'Kenzie', r'Sir\s+George\s+Mackenzie'], {}, None)
lw('bankton', 'Andrew McDouall, Lord Bankton', [r'Bankton\w*'], {}, None)
lw('regiam', 'Regiam Majestatem', [r'Reg(?:iam|\.)\s*Maj(?:est\w*|\.)', r'Quon(?:iam|\.)\s*Attach\w*\.?', r'Leges\s+Burgorum', r'Stat(?:uta|\.)\s*Gild\w*'], {}, None)
lw('rousseau', 'Jean-Jacques Rousseau', [r'Rousseau\w*', r'ROUSSEAU'], {'cs': ('Du contrat social', [r'Contrat\s+social', r'Social\s+Contract'], None), 'em': ('Émile', [r'[ÉE]mile'], None), 'ineg': ('Discours sur l\'inégalité', [r'In[ée]galit[ée]'], None)}, None)
lw('voltaire', 'Voltaire', [r'Voltaire\w*', r'M\.\s*de\s+Voltaire'], {}, None)
lw('paine', 'Thomas Paine', [r'Paine\w*', r'Mr\.?\s+Paine'], {'rom': ('Rights of Man', [r'Rights\s+of\s+Man'], None)}, None)
lw('helvetius', 'Helvétius', [r'Helv[ée]tius'], {}, None)
lw('spinoza', 'Spinoza', [r'Spinos\w*', r'Spinoz\w*'], {}, None)
lw('butler', 'Joseph Butler', [r'(?:Bishop|Dr\.?)\s+Butler', r'Butler\'s'], {}, None)
lw('wollaston', 'William Wollaston', [r'Wollaston\w*'], {}, None)
lw('berkeley', 'George Berkeley', [r'Berkel(?:e)?y\w*', r'Bishop\s+of\s+Cloyne'], {}, None)
lw('pope', 'Alexander Pope', [r'Pope(?:\'s|’s)\b', r'Mr\.?\s+Pope'], {'em': ('An Essay on Man', [r'Essay\s+on\s+Man'], None)}, None)
lw('swift', 'Jonathan Swift', [r'Swift\w*', r'Dean\s+Swift'], {}, None)
lw('dryden', 'John Dryden', [r'Dryden\w*'], {}, None)
lw('shakespeare', 'Shakespeare', [r'Shak(?:e|s)?spe(?:a)?r\w*'], {}, None)
lw('lipsius', 'Justus Lipsius', [L('Lips', 'ius|ii|io|ium'), r'Lips\.'], {'pol': ('Politica', [r'Polit\w*\.?'], None), 'const': ('De constantia', [r'(?:de\s+)?Const\w*\.?'], None)}, None)
lw('casaubon', 'Isaac Casaubon', [r'Casaub(?:on|\.)\w*'], {}, None)
lw('scaliger', 'Joseph Justus Scaliger', [r'Scalig(?:er|\.)\w*'], {}, None)
lw('salmasius', 'Claudius Salmasius', [L('Salmas', 'ius|ii|io|ium'), r'Saumaise'], {}, None)
lw('vossius', 'Gerardus Vossius', [L('Voss', 'ius|ii|io|ium')], {}, None)
lw('heinsius', 'Daniel Heinsius', [L('Heins', 'ius|ii|io|ium')], {}, None)
lw('gronovius', 'Johann Friedrich Gronovius', [L('Gronov', 'ius|ii|io|ium'), r'Gronov\.'], {}, None)
lw('meursius', 'Johannes Meursius', [L('Meurs', 'ius|ii|io|ium')], {}, None)
lw('buddeus', 'Johann Franz Buddeus', [L('Budd(?:ae|æ|e)', 'us|i|o|um')], {}, None)
lw('coccejus', 'Samuel / Heinrich Cocceji', [r'Cocce(?:j|i)\w*'], {}, None)
lw('titius', 'Gottlieb Gerhard Titius', [L('Tit', 'ius|ii|io|ium')], {}, None)
lw('becmann', 'Johann Christoph Becmann', [r'Becman\w*'], {}, None)
lw('velthuysen', 'Lambert van Velthuysen', [r'Velthu(?:y|i)s\w*'], {}, None)
lw('spinola', 'Spinola', [r'Spinol\w*'], {}, None)
lw('garcilasso', 'Garcilaso de la Vega', [r'Garcil(?:ass|as)\w*'], {}, None)
lw('acosta', 'José de Acosta', [r'Acost(?:a|ae|æ|\.)'], {}, None)
lw('busbequius', 'Ogier Ghiselin de Busbecq', [r'Busbeq\w*', r'Busbec\w*'], {}, None)
lw('olearius', 'Adam Olearius', [r'Olear\w*'], {}, None)
lw('lerius', 'Jean de Léry', [r'Ler(?:ius|ii|y)\b'], {}, None)
lw('thuanus', 'Jacques-Auguste de Thou', [r'Thuan(?:us|i|o|um)\b', r'(?:de\s+)?Thou\b'], {}, None)
lw('guicciardini', 'Francesco Guicciardini', [r'Guicciard\w*'], {}, None)
lw('paruta', 'Paolo Paruta', [r'Parut\w*'], {}, None)
lw('commines', 'Philippe de Commynes', [r'Com(?:m)?in(?:e)?s\b', r'Comin(?:aeus|æus)\w*'], {}, None)
lw('rochefort', 'Charles de Rochefort', [r'Rochefort\w*'], {}, None)
lw('marselaer', 'Frederik van Marselaer', [r'Marselaer\w*'], {}, None)
lw('zouch', 'Richard Zouche', [r'Zouch\w*'], {}, None)
lw('albericus', 'Albericus Gentilis', [r'Alberic(?:us|i|o)\b'], {}, None)
lw('maimonides', 'Maimonides', [r'Maimon(?:ides|idis|ide|\.)\w*', r'Moses\s+(?:Aegyptius|Ægyptius)'], {}, None)
lw('koran', 'The Koran', [r'Alcoran\w*', r'Koran\w*', r'Azoara\w*'], {}, None)
lw('talmud', 'The Talmud', [r'Talmud\w*', r'Gemar(?:a|ae|æ)\w*', r'Misn(?:a|ah)\w*', r'Baba\s+(?:Kama|Bathra|Metzia)\w*'], {}, None)


# Titles that name the author: form -> (author key, work key)
cl('persius', 'Persius', [r'Pers(?:ius|ii|io|\.)(?=\s*(?:sat|Sat|\d|[IVX]+\b))', r'Persius'], {}, None)
cl('lysias', 'Lysias', [r'Lysias', r'Lysiae'], {}, None)
cl('libanius', 'Libanius', [r'Libani(?:us|i|o)'], {}, None)
cl('themistius', 'Themistius', [r'Themisti(?:us|i|o)'], {}, None)
cl('philostratus', 'Philostratus', [L('Philostrat', 'us|i|o|um')], {}, None)
cl('hesiod', 'Hesiod', [r'Hesiod(?:us|i|o|um|e|\.)?'], {}, None) if 'hesiod' not in {a['key'] for a in A} else None
lw('statutes', 'Acts of Parliament (England, Scotland, Great Britain)', [r'(?:Edw(?:ard|\.)|Hen(?:ry|\.)|Geo(?:rge|\.)|Ja(?:mes|c\.|\.)|Car(?:\.|oli)|Eliz(?:abeth|\.)|Will(?:iam|\.)|Ric(?:hard|\.)|Rob(?:ert|\.)|Dav(?:id|\.)|Alex(?:ander|\.)|Ph(?:il)?\.\s*(?:&|and)\s*M(?:ar)?\.)\s+(?:[IVX]+|\d+)\.?(?=\s*,?\s*(?:c(?:ap|h)?\.|chap|st(?:at)?\.|§))'], {}, None)
AUTHORS = A
BYKEY = {a['key']: a for a in A}
TITLES = [   # (form, author, work[, 'place']): 'place' counts the title only with a place next to it
    (r'Th[ée]od\.', 'leibniz', 'theod'),
    (r'Essay\s+on\s+the\s+Pass(?:ions|\.)', 'hutcheson', 'pas'),
    (r'Inquiry\s+into\s+(?:the\s+)?(?:Original|Beauty|Virtue)\w*', 'hutcheson', 'inq'),
    (r'Rem(?:arques|\.)\s+sur\s+le\s+[Ll]ivre\s+(?:de\s+l[\'’]|d[\'’])\s*Orig\w*(?:\s+du\s+Mal)?', 'leibniz', 'rem'),
    (r'Monadolog\w*', 'leibniz', 'mon'),
    (r'Syst[èe]me\s+nouveau(?:\s+de\s+la\s+Nature)?', 'leibniz', 'sn'),
    (r'Disc(?:ours|\.)\s+(?:sur\s+|de\s+)?la\s+Conformit[ée]\s+de\s+la\s+Foi', 'leibniz', 'conf'),
    (r'(?:de\s+)?Orig(?:ine|\.)\s*Mali', 'king', 'om'),
    (r'Psych(?:ol(?:ogia|ogie|\.)?)?\.?\s*rat(?:ion(?:alis|\.)?|\.)', 'wolff', 'psra', 'place'),
    (r'Psych(?:ol(?:ogia|ogie|\.)?)?\.?\s*emp(?:ir(?:ica|\.)?|\.)', 'wolff', 'psem', 'place'),
    (r'Cosmolog(?:ia|ie|\.)', 'wolff', 'cosm', 'place'),
    (r'Ontolog(?:ia|ie|\.)', 'wolff', 'ont', 'place'),
    (r'Theol(?:ogia|\.)\s*nat(?:uralis|\.)', 'wolff', 'tn', 'place'),
    (r'Phil(?:os(?:ophia|\.)?|\.)\s*pract(?:ica|\.)\s*univ(?:ersalis|\.)', 'wolff', 'ppu', 'place'),
    (r'(?:de\s+)?[IJ]\.\s*N\.\s*(?:&|et)\s*G\.', 'pufendorf', 'djn'),
    (r'de\s+[IJ]ure\s+Natur(?:ae|æ)\s*(?:&|et)\s*Gentium', 'pufendorf', 'djn'),
    (r'(?:de\s+)?[IJ]\.\s*B\.\s*(?:&|et|ac)\s*P\.', 'grotius', 'jbp'),
    (r'de\s+[IJ]ure\s+Belli\s*(?:&|et|ac)\s*Pacis', 'grotius', 'jbp'),
    (r'Leviath(?:an|ano|anis|\.)\w*', 'hobbes', 'lev'),
    (r'de\s+Cive', 'hobbes', 'cive'),
    (r'(?:l\'|L\'|L’|l’)?Esprit\s+des\s+Lo(?:ix|is)', 'montesquieu', 'edl'),
    (r'Spirit\s+of\s+(?:the\s+)?Laws', 'montesquieu', 'edl'),
    (r'Characteristic?ks', 'shaftesbury', 'char'),
    (r'Fable\s+of\s+the\s+Bees', 'mandeville', 'fable'),
    (r'Paradise\s+Lost', 'milton', 'pl'),
    (r'(?:the\s+)?Spectat(?:or|eur)', 'addison', 'spec'),
    (r'Odyss(?:ea|eae|ey|ée|\.)\w*', 'homer', 'od'),
    (r'Iliad(?:e|is|os|\.)?\w*', 'homer', 'il'),
    (r'(?:Ae|Æ)neid(?:os|is|\.)?\w*', 'virgil', 'aen'),
    (r'(?:Ae|Æ)n\.(?=\s*(?:lib|l\.|\d|[IVX]))', 'virgil', 'aen'),
    (r'Georgic(?:a|on|s|\.)\w*', 'virgil', 'georg'),
    (r'Metamorph(?:os(?:es|eon)|\.)\w*', 'ovid', 'met'),
    (r'Nicom(?:ach\w*|\.)', 'aristotle', 'ne'),
    (r'Eth(?:ic(?:orum|a)?|\.)\s*(?:ad\s+)?Nic\w*\.?', 'aristotle', 'ne'),
    (r'de\s+Civ(?:it(?:ate|\.)|\.)\s*Dei', 'augustine', 'cd'),
    (r'Tusc(?:ul(?:an(?:ae|æ|\.)?)?|\.)\w*\.?\s*(?:Disp|Quaest|Qu)\w*\.?', 'cicero', 'tusc'),
    (r'Tusc(?:ulan|\.)', 'cicero', 'tusc'),
    (r'de\s+Off(?:ic(?:iis|\.)|\.)(?!\s*(?:hom|H))', 'cicero', 'off'),
    (r'de\s+Fin(?:ib(?:us|\.)|\.)', 'cicero', 'fin'),
    (r'de\s+Nat(?:ur(?:a|\.)|\.)\s*Deor(?:um|\.)', 'cicero', 'nd'),
    (r'de\s+Benef(?:ic(?:iis|\.)|\.)', 'seneca', 'ben'),
    (r'(?:de\s+)?mor(?:ibus|\.)\s*German(?:orum|\.)\w*', 'tacitus', 'germ'),
    (r'de\s+B(?:ell(?:o|\.)|\.)\s*Gall(?:ico|\.)', 'caesar', 'bg'),
    (r'Noct(?:es|ium|\.)\s*Att(?:ic(?:ae|æ|\.)|\.)', 'gellius', 'na'),
    (r'Cyrop(?:aed|æd)\w*\.?', 'xenophon', 'cyr'),
    (r'Memorab(?:il\w*|\.)', 'xenophon', 'mem'),
    (r'Hist(?:or(?:ia|iae)|\.)\s*Eccl(?:es(?:iast\w*)?|\.)\w*\.?', 'eusebius', 'he'),
    (r'Antiq(?:uit(?:at\w*)?|\.)\s*[IJ]ud(?:aic\w*|\.)', 'josephus', 'ant'),
    (r'Essay\s+(?:concerning|on)\s+(?:the\s+)?Human\s+Understanding', 'locke', 'ess'),
    (r'Two\s+Treatises\s+(?:of|on)\s+Government', 'locke', 'tt'),
    (r'Wealth\s+of\s+Nations', 'smith', 'wn'),
    (r'Theory\s+of\s+Moral\s+Sentiments', 'smith', 'tms'),
    (r'Elements\s+of\s+Criticism', 'kames', 'crit'),
    (r'Sketches\s+of\s+the\s+History\s+of\s+Man', 'kames', 'sk'),
    (r'(?:Historical\s+)?Law[- ]Tracts', 'kames', 'lt'),
    (r'Principles\s+of\s+Equity', 'kames', 'eq'),
    (r'Commentaries\s+on\s+the\s+Laws\s+of\s+England', 'blackstone', 'comm'),
    (r'Reflections\s+on\s+the\s+Revolution\s+in\s+France', 'burke', 'refl'),
    (r'Contrat\s+social', 'rousseau', 'cs'),
    (r'Mare\s+claus\w*', 'selden', 'mc'),
    (r'Mare\s+liberum', 'grotius', 'ml'),
    (r'Specim(?:en|ine)\s+contr\w*', 'pufendorf', 'spec'),
    (r'Eris\s+Scand\w*', 'pufendorf', 'spec'),
    (r'(?:Severin(?:us|i)\s+de\s+)?Monzamban\w*', 'pufendorf', 'sti'),
    (r'Dict(?:ionn?aire|\.)\s+(?:hist(?:orique)?\.?\s*(?:&|et)\s*crit\w*\.?|de\s+Bayle)', 'bayle', 'dict'),
    (r'(?:Th[ée]odic[ée]e|Theodic(?:aea|æa)|Essais\s+de\s+Th[ée]odic[ée]e)', 'leibniz', 'theod'),
    (r'Defensio\s+(?:pro\s+)?populo\s+Anglic\w*', 'milton', 'def'),
    (r'Oceana', 'harrington', 'oc'),
    (r'Patriarcha', 'filmer', 'patr'),
    (r'Regiam\s+Majestatem', 'regiam', ''),
    (r'Leges\s+Burgorum', 'regiam', ''),
]

# The books of the Bible: canonical name, forms (case as printed; followed by a chapter number)
BIBLE = [
    ('Genesis', r'Gen(?:es(?:is|eos|i|\.)?|\.)?', True), ('Exodus', r'Ex(?:od(?:us|i|o|\.)?|\.)', True), ('Leviticus', r'Lev(?:it(?:ic(?:us|i|o)|\.)?|\.)', True),
    ('Numbers', r'Num(?:er(?:i|orum|\.)|b(?:ers|\.)|\.)', False), ('Deuteronomy', r'Deut(?:er(?:onom(?:ium|ii|io|y)|\.)?|\.)?', True),
    ('Joshua', r'Jos(?:u(?:e|ae|æ|a)|\.)|Iosu(?:e|ae)|Joshua', False), ('Judges', r'(?:Judic(?:um|\.)|Iudic(?:um|\.)|Judg(?:es|\.)|Juges|Jud\.)', False),
    ('Ruth', r'Ruth', False), ('1 Samuel', r'(?:1|I)\.?\s*Sam(?:uel(?:is)?|\.)|(?:1|I)\.?\s*Reg(?:um|\.)', True), ('2 Samuel', r'(?:2|II)\.?\s*Sam(?:uel(?:is)?|\.)|(?:2|II)\.?\s*Reg(?:um|\.)', True),
    ('1 Kings', r'(?:1|I)\.?\s*(?:Kings|Rois)|(?:3|III)\.?\s*Reg(?:um|\.)', True), ('2 Kings', r'(?:2|II)\.?\s*(?:Kings|Rois)|(?:4|IV|IIII)\.?\s*Reg(?:um|\.)', True),
    ('Samuel', r'Sam(?:uel(?:is)?|\.)', False), ('Kings', r'Reg(?:um|\.)', False),
    ('Chronicles', r'(?:(?:1|2|I|II)\.?\s*)?(?:Paral(?:ip(?:omen(?:on)?)?\w*|\.)|Chron(?:icles?|\.)|Chroniques)', True),
    ('Ezra', r'Esdr(?:as|ae|æ|\.)|Ezra', True), ('Nehemiah', r'Neh(?:em(?:iah|iae|ias)|\.)', True), ('Tobit', r'Tob(?:ias|iae|it|\.)', True), ('Judith', r'Judith|Iudith', False),
    ('Esther', r'Esth(?:er|\.)', True), ('Job', r'Job\b|Iob\b', False), ('Psalms', r'Ps(?:al(?:m(?:us|i|o|um|orum|s|e|\.)?|\.)?|\.)|Ps\.', True),
    ('Proverbs', r'Prov(?:erb(?:ia|iorum|s|es)?|\.)', True), ('Ecclesiastes', r'Eccl(?:es(?:iast(?:es|ae|æ|\.)?)?|\.)(?!ias|iae|iæ|\w*\s*(?:Hist|Pol))', True), ('Song of Songs', r'Cant(?:ic(?:um|orum)?|\.)', False),
    ('Wisdom', r'Sap(?:ient(?:ia|iae|iæ)|\.)|Wisd(?:om|\.)', True), ('Sirach', r'Eccli(?:\.|astic\w*)|Sirac\w*|Ecclus\.', True), ('Isaiah', r'(?:Es|Is)a(?:i(?:as|ae|æ|ah|e)|\.)|Isai\.|Esai\.|Isa\.|Is\.', True),
    ('Jeremiah', r'Jer(?:em(?:ias|iae|iæ|iah|ie)|\.)|Ier(?:em\w*|\.)', True), ('Lamentations', r'Thren(?:\.|orum)|Lam(?:ent\w*|\.)', True), ('Baruch', r'Baruch|Bar\.', False),
    ('Ezekiel', r'Ezech(?:iel(?:is)?|\.)|Ezek\.|Ez[ée]chiel', True), ('Daniel', r'Dan(?:iel(?:is)?|\.)', False), ('Hosea', r'Hos(?:e(?:a|ae)|\.)|Osee|Os\.', True),
    ('Joel', r'Joel|Ioel', False), ('Amos', r'Amos', False), ('Obadiah', r'Abd(?:ias|\.)|Obad\.', True), ('Jonah', r'Jon(?:as|ae|\.)|Ion(?:as|ae|\.)', False),
    ('Micah', r'Mich(?:(?:ae|æ)(?:as|ae)|\.)|Mic\.', False), ('Nahum', r'Nah(?:um|\.)', True), ('Habakkuk', r'Hab(?:ac(?:uc)?|\.)', True), ('Zephaniah', r'Soph(?:on(?:ias|iae)|\.)|Zeph\.', False),
    ('Haggai', r'Agg(?:\.|aei)|Hag\.', True), ('Zechariah', r'Zach(?:ar(?:ias|iae|iæ)|\.)|Zech\.', True), ('Malachi', r'Malach(?:ias|iae|\.)|Mal\.', True),
    ('Maccabees', r'(?:(?:1|2|I|II)\.?\s*)?Mac(?:h|c)?(?:ab(?:aeorum|æorum|\.)|\.)\w*', True),
    ('Matthew', r'Matt?h(?:(?:ae|æ)(?:us|i|o|um)|\.)|Matt?h\.|Mat\.|Matt\.|S\.\s*Matth\w*|Matthew', True), ('Mark', r'Marc(?:us|i|\.)(?=\s*(?:\d|[IVX]+\b|c\.|cap|Ch))|Mark\b', False),
    ('Luke', r'Luc(?:(?:ae|æ)|as|\.)(?=\s*(?:\d|[IVX]+\b|c\.|cap|Ch))|Luke|S\.\s*Luc\b', False), ('John', r'Jo(?:h|an)(?:an(?:nes|nis|ni|nem)|\.)|Ioan(?:n(?:es|is))?\.|Joh\.|Ioh\.|S\.\s*Jean|John\b', False),
    ('Acts', r'Act(?:or(?:um)?|us|s|\.)(?=\s*(?:Apost\w*\.?\s*)?(?:\d|[IVX]+\b|c\.|cap|Ch))|Actes', False), ('Romans', r'Rom(?:an(?:os|ns)|\.)(?=\s*(?:\d|[IVX]+\b|c\.|cap|Ch))|Romains', True),
    ('1 Corinthians', r'(?:1|I)\.?\s*(?:Ep\.\s*(?:aux\s+)?)?Cor(?:inth(?:ios|ians|\.)?|\.)', True), ('2 Corinthians', r'(?:2|II)\.?\s*(?:Ep\.\s*(?:aux\s+)?)?Cor(?:inth(?:ios|ians|\.)?|\.)', True),
    ('Corinthians', r'Cor(?:inth(?:ios|ians|\.)?|\.)(?=\s*(?:\d|[IVX]+\b|c\.|cap|Ch))', True),
    ('Galatians', r'Gal(?:at(?:as|ians|\.)?|\.)(?=\s*(?:\d|[IVX]+\b|c\.|cap|Ch))', True), ('Ephesians', r'Eph(?:es(?:ios|ians|\.)?|\.)', True), ('Philippians', r'Phil(?:ipp(?:enses|ians|\.)|\.)(?=\s*(?:\d|[IVX]+\b|c\.|cap|Ch))', False),
    ('Colossians', r'Col(?:oss(?:enses|ians|\.)?|\.)(?=\s*(?:\d|[IVX]+\b|c\.|cap|Ch))', True), ('Thessalonians', r'(?:(?:1|2|I|II)\.?\s*)?Thess(?:al(?:on\w*)?|\.)', True),
    ('Timothy', r'(?:(?:1|2|I|II)\.?\s*)?Tim(?:oth(?:eum|eus|y|\.)|\.)(?=\s*(?:\d|[IVX]+\b|c\.|cap|Ch))', True), ('Titus', r'Tit(?:um|\.)(?=\s*(?:\d|[IVX]+\b)\s*[,.:]?\s*(?:\d|v\.|vers))', False),
    ('Hebrews', r'Hebr(?:(?:ae|æ)(?:os|us)|ews|\.)|Heb\.', True), ('James', r'Jac(?:ob(?:i)?|\.)(?=\s*(?:\d|[IVX]+\b))|Iac\.|James\b', False),
    ('Peter', r'(?:(?:1|2|I|II)\.?\s*)?Pet(?:r(?:i|\.)|er|\.)(?=\s*(?:\d|[IVX]+\b))', True), ('1 John', r'(?:1|I)\.?\s*(?:Jo(?:h|an)\.|Ioan\.)\s*Ep\w*\.?', True),
    ('Jude', r'Jud(?:ae|æ|\.)(?=\s*v)', False), ('Revelation', r'Apoc(?:al(?:ypsis|ypse)?|\.)|Revel(?:ation|\.)', True),
]
# The Corpus iuris: how a citation names the part (after the lex and paragraph): ff., D., Dig., C., Cod., Inst., Nov., Auth.
LAW_PART = r'(?:ff|ff\.|D\.|Dig(?:est(?:\.|is|a)?|\.)|C\.|Cod(?:ic(?:e|is)|\.)|Inst(?:it(?:ut(?:ionibus|\.))?|\.)|Nov(?:ell(?:a|ae|æ)|\.)|Auth\.|Authent\.)'
# Ibid. and the like: words that send back to the place cited before
IBID = r'(?:Ibid(?:em|\.)?|Ib(?:id)?\.|ibid(?:em|\.)?|ib\.|Eod(?:em)?\.?(?:\s*(?:loco|cap(?:ite)?\.?|lib(?:ro)?\.?))?|eod(?:em)?\.?|Ubi\s+supra|ubi\s+supra|loc(?:o)?\.\s*cit(?:at[oa])?\.?|l\.\s*c\.|L\.\s*c\.|(?-i:d)\.\s*l\.|(?-i:d)\s+l(?=[\s.,;])|(?-i:d)\.\s*loco|(?-i:d)\.(?=\s*(?:§|cap\b|Cap\b|c\.|n\.|num\b))|dicto\s+loco|cit\.\s*loc\.|supra\s+cit(?:at\w*)?\.?|ubi\s+sup\.|au\s+m[êe]me\s+endroit|in\s+the\s+same\s+place)'
IDEM = r'(?:Id(?:em|\.)|id(?:em|\.)|Eund(?:em)?\.?|eund(?:em)?\.?|Ejusd(?:em)?\.?|ejusd(?:em)?\.?|Eiusd(?:em)?\.?|eiusd(?:em)?\.?|the\s+same\s+[Aa]uthor|le\s+m[êe]me\s+[Aa]uteur|même\s+[Aa]uteur)'
# Words that stand before a citation and are not its author
CUE = set('vid vide videatur videantur add adde addatur addantur conf confer cf see voy voyez voiez voïez v et and & de la le les du des in the item cit cité citè quoted apud ap qui quem quos quae quod cum ex e a ab sic ita nam sed at ut also aussi chez bey siehe vgl vergleiche besiehe'.split())
STOP_HEAD = set('''quod et nam sed in sic idem id ita non deo deus dei deum gentes gens gentis genti gentem gentium gentibus ut cum si ex ac at quid qui quae quam unde inde hoc haec
hinc enim etiam igitur ergo quamobrem quoniam quia quare denique nec neque vel aut seu sive tum tamen iam jam nunc tunc ubi item ast immo imo quin quidem equidem nisi licet etsi
quanquam quamvis sunt est esse erat fuit omnes omnia nos vos ego tu ille illa ipse ipsa is ea eo eam eum eorum earum his iis eius ejus vt vnde
le la les un une des du de et mais car or donc ni ou si que qui quoi dont ce cet cette ces il ils elle elles on nous vous je tu y en au aux par pour sur dans sans avec comme
celui celle ceux celles c'est c’est l'on ainsi enfin alors puis aussi même tout tous toute toutes non oui dieu roi prince princes etat état souverain nation nations peuple
the a an and but or for if as so then thus this that these those it is was are were be he she they we you i my his her its our their what which who whom when where why how
not no all any some such there here now also yet still god man men king law laws one two three first second
der die das und oder aber denn wenn als wie so auch nicht ein eine einer ist sind war gott'''.split())
