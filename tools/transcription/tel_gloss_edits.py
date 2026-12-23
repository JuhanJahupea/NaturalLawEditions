# tel_gloss_edits.py: the hand edits of the gloss runs (read by Claude Opus, 2026-12-22), applied by tel_gloss.py after its own joins.
# ('drop', id, why), ('set', id, passage), ('join', [ids], passage or None), ('add', unit, part, passage, lang). Ids are the finder's
# (sys_gloss.py) ids of the first run of each joined group.
EDITS = {
    'cor': [('set', 'r1', 'Macte Virtute'),
            ('drop', 'r3', "a book title: Otto's Thesaurus juris Romani")],
    'rs': [],
    'mir': [('join', ['r1', 'r4', 'r5'], None),                              # Cicero, De senectute 85, cut at the parenthesis
            ('drop', 'r9', "a title: Leibniz's discourse de Fide & Ratione"),
            ('drop', 'r10', 'French (Seris, Traité sur les miracles)'), ('drop', 'r11', 'French'), ('drop', 'r12', 'French: a title'),
            ('drop', 'r13', "a title: Limborch's Amica collatio cum erudito Judaeo"),
            ('set', 'r14', 'Compositum jus fasque animo, sanctosque recessusMentis, & incoctum generoso pectus honesto.Haec cedo ut admoveam templis & farre litabo'),
            ('add', 'P3.8.2', 'n1', 'ut tamen & poscas aliquid', 'la'),
            ('join', ['r16', 'r17'], None),                                       # Absque divino afflatu (says Cicero) nunquam vir bonus aut fortis
            ('set', 'r19', 'ΞΕΝΟΦΩΝΤΟΣ ΑΠΟΜΝΗΜΟΝΕΥΜΑΤΩΝΚεϕ.δʹ. ιςʹ')],
    'chr': [('add', 'Tit', 't', 'Εἶτα τὸν λοιπὸν βίον καθεύδοντες διατελοῖτε ἄν, εἰ μή τινα ἄλλον ὁ θεὸς ὑμῖν ἐπιπέμψειεν κηδόμενος ὑμῶν', 'grc')],
    'imp': [('add', 'Tit', 't', 'Scilicet uni Aequus virtuti, atque ejus amicis', 'la')],
    'td': [('drop', 'r12', 'a name: Asinius Pollio'),
           ('set', 'r13', 'Benignissimo invento, ——— inventor muneris etiam Diis invidiosi'),
           ('set', 'r19', 'Humanitas—politior humanitas literae humaniores—quae ad humanitatem pertinent intelligis artes quibus ad humanitatem animus informari solet'),
           ('set', 'r21', 'Solebat Plato, quoties e schola descederet, dicere: Videte, pueri, ut ocio ad honestam aliquam rem utamini'),
           ('set', 'r27', 'Vires instigat alitqueTempestiva quies, major post otia virtus')],
    'jus': [('drop', 'r0', 'names: Epaminondas, Pelopidas, Titus'), ('drop', 'r1', 'names: the Camilli, the Curii, the Fabricii'),
            ('add', 'Disc.14', 't', 'Nihil honestum esse potest quod justitia vacat', 'la')],
    'pai': [('add', 'Tit', 't', 'Est etiam illa Platonis vera, & tibi Catule, certe non inaudita vox, omnem doctrinam harum ingenuarum, & humanarum Artium, uno quodam Societatis vinculo contineri, ubi enim perspecta vis est rationis ejus, qua causae rerum, atque exitus cognoscuntur, merus quidam quasi omnium consensus doctrinarum, concentusque reperitur', 'la'),
            ('add', 'Tit', 't', 'Ὅστις μὴ ἀσπάζεται τὴν ζωγραϕίαν, ἀδικεῖ τὴν ἀλήθειαν, ἀδικεῖ δὲ καὶ σοϕίαν, ὁπόση ἐς ποιητὰς ἥκει – ϕορὰ γὰρ ἴση ἀμϕοῖν ἐς τὰ τῶν ἡρώων εἴδη καὶ ἔργα – ξυμμετρίαν τε οὐκ ἐπαινεῖ, δι᾿ ἣν καὶ λόγου ἡ τέχνη ἅπτεται', 'grc'),
            ('drop', 'r1', 'names of painters'), ('drop', 'r2', 'a title: Franciscus Junius, De pictura veterum'),
            ('set', 'r37', 'Ergo Instituto veterum'),
            ('drop', 'r39', 'a title: Junius, De pictura veterum'),
            ('join', ['r41', 'r49'], None),                                       # Longinus 35 in Latin, cut at "exiles"
            ('drop', 'r90', 'a title: Cicero, De partitione oratoria'),
            ('drop', 'r127', 'the Greek word is inside the Latin run r148'),
            ('drop', 'r151', 'French: a title (Du Bos)'), ('drop', 'r152', 'French (Du Bos)'), ('drop', 'r153', 'French'), ('drop', 'r155', 'French'),
            ('drop', 'r196', 'a title: Minturno, De poeta'), ('drop', 'r197', 'names of painters'),
            ('set', 'r198', 'Haud omnibus idem est judicium videndi: Etenim visus visu, ut auditus auditu, vel natura perfectior est, vel arte exercitatior ad pulchri explorationem. Ad harmonias nimirum & modulos musici, ad formas vero & species judicandas pictores ingenio sensuque plus valent. Quemadmodum aliquando Nicomachum respondisse ferunt cuidam idiotae, qui Helenam minime pulchram sibi videri dixerat, Sume oculos meos, & dea tibi videbitur'),
            ('drop', 'r203', 'a title: Plutarch, De genio Socratis'),
            ('drop', 'r213', 'the Greek word is inside the Latin run r215'), ('drop', 'r214', 'the Greek word is inside the Latin run r215'),
            ('join', ['r215', 'r222', 'r223'], 'Enimvero morum conformandorum, quod ethicus philosophus praerogativae jure quodam quasi proprium sibi assumit, non una est a veteribus sapientibus inventa & exculta ratio. Nam idem hic, si propius attendimus, et ethici philosophi, et historici, & poetae finis est. ——— Quare tendunt quidem eodem omnes quodammodo, sed diversis tamen itineribus. ——— Omnis enim poeta μιμητὴς, ait Plato. ——— Fit autem hoc a Theophrasto magna ex parte μιμητικῶς. ——— Mores hominum ita hic olim erant descripti, ut liceret tanquam in speculo hinc virtutis splendorem et pulcherrimam intueri faciem'),   # Casaubon on Theophrastus, Greek words inside; the title before it left out
            ('drop', 'r245', 'French: a title (Du Bos)')],
}
