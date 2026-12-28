# source_dating.py: the `dating` header of the reuse tables whose source text is dated after the edition (docs/FORMAT.md).
# A table names its source by the text the collection holds. Where that text is a later printing, a later translation or a
# later work, the row labels ("Pufendorf-Barbeyrac, Le droit de la nature et des gens (1734)") read as if a later book were the
# source of an earlier one. The header gives the label the viewer shows instead (`work`), what the dates are and what the rows
# show (`note`), and, where the edition can only have drawn on the original, `via: "original"`: the heritage graph then draws
# the rows from the original (catalogue `original`), not from the translation. The rows themselves are left as they are.
# Applied by tools/link_editions.py, which runs after every converter.
DATING = {
    ('pufendorf-de-officio-1673', 'pufendorf-barbeyrac-1734'): {
        'work': "Pufendorf, De iure naturae et gentium (Lund 1672), in Barbeyrac's French",
        'note': "The source is Pufendorf's De iure naturae et gentium (Lund 1672), which De officio (1673) abridges. The rows rest on "
                "Barbeyrac's French (1706; the printing of 1734), which translates the revised Latin: the text of Frankfurt 1684, "
                "reprinted at Amsterdam in 1688. Passages added in 1684 are later than De officio: each row's earliest witness says whether "
                "its Latin stands in Lund 1672 (the 1684 changes layer of pufendorf-de-jure-naturae-1688). "
                "The wording was matched between Barbeyrac's two translations, so the source passages are Barbeyrac's French: the "
                "rows mark where the two works run parallel, not Pufendorf's Latin wording. Most rows also name the section of the "
                "Latin of 1688 that the passage translates.",
        'via': 'original'},
    ('pufendorf-de-officio-1673', 'grotius-barbeyrac-1724'): {
        'work': "Grotius, De iure belli ac pacis (Paris 1625), in Barbeyrac's French",
        'note': "The source is Grotius's De iure belli ac pacis (1625). The collection's text of it here is Barbeyrac's French of 1724, "
                "later than De officio, so the source passages are Barbeyrac's French. Each row also names the section of the Latin "
                "of 1646 that the passage translates.",
        'via': 'original'},
    ('burlamaqui-1747', 'pufendorf-devoirs-barbeyrac-1756'): {
        'work': "Pufendorf, Les devoirs de l'homme et du citoyen, trad. Barbeyrac (1707; the printing of 1756)",
        'note': "Barbeyrac's French of De officio (1673) first appeared in 1707; he revised it until his death in 1744. The collection "
                "holds the printing of 1756, later than the edition."},
    ('vattel-essai-1747', 'pufendorf-devoirs-barbeyrac-1756'): {
        'work': "Pufendorf, Les devoirs de l'homme et du citoyen, trad. Barbeyrac (1707; the printing of 1756)",
        'note': "Barbeyrac's French of De officio (1673) first appeared in 1707; he revised it until his death in 1744. The collection "
                "holds the printing of 1756, later than the edition."},
    ('burlamaqui-droit-politique-1751', 'pufendorf-devoirs-barbeyrac-1756'): {
        'work': "Pufendorf, Les devoirs de l'homme et du citoyen, trad. Barbeyrac (1707; the printing of 1756)",
        'note': "Barbeyrac's French of De officio (1673) first appeared in 1707; he revised it until his death in 1744. The collection "
                "holds the printing of 1756, later than the edition."},
    ('burlamaqui-1747', 'pouilly-theorie-1749'): {
        'work': "Lévesque de Pouilly, Théorie des sentimens agréables (Geneva 1747; the Dublin printing of 1749)",
        'note': "Burlamaqui cites the Geneva edition of 1747. The collection holds the Dublin printing of 1749, the only text layer found."},
    ('burlamaqui-1747', 'burlamaqui-elemens-1783'): {
        'work': "Burlamaqui, Élémens du droit naturel (the lecture course; printed 1783)",
        'note': "Burlamaqui's lecture course, printed at Lausanne in 1783 from students' copies, after his death in 1748. The rows show "
                "the text the two share; relation says whether the 1747 text expands, abridges or changes the lecture text."},
    ('burlamaqui-1747', 'burlamaqui-droit-politique-1751'): {
        'work': "Burlamaqui, Principes du droit politique (1751), a later text",
        'note': "A later text, printed in 1751 after Burlamaqui's death in 1748. The rows show where it repeats the edition; it is not a "
                "source of the edition."},
    ('pufendorf-elementorum-1672', 'pufendorf-de-officio-1673'): {
        'work': "Pufendorf, De officio hominis et civis (1673), a later text",
        'note': "A later text by the same author: the Elementorum first appeared in 1660, De officio in 1673. The rows show where "
                "De officio repeats the Elementorum; it is not a source of the edition."},
    ('wolff-jus-gentium-1749', 'wolff-institutiones-1750'): {
        'work': "Wolff, Institutiones (1750), a later text",
        'note': "A later text: Pars IV of the Institutiones (1750) condenses the Jus gentium (1749). The rows show where it repeats the "
                "edition; it is not a source of the edition."},
    ('hutcheson-de-socialitate-1756', 'hutcheson-institutio-1745'): {
        'work': "Hutcheson, Philosophiae moralis institutio compendiaria (1742; the edition of 1745), a later text",
        'note': "A later text by the same author: the oration was given and printed in 1730 (the collection holds the reprint of 1756); "
                "the Institutio first appeared in 1742. The rows show where the Institutio repeats the oration; it is not a source of it."},
    ('hutcheson-synopsis-metaphysicae-1744', 'hutcheson-institutio-1745'): {
        'work': "Hutcheson, Philosophiae moralis institutio compendiaria (1742; the edition of 1745)",
        'note': "The Synopsis metaphysicae and the Institutio both first appeared at Glasgow in 1742, for the same course; the collection "
                "holds the Synopsis of 1744 and the Institutio of 1745. The rows show the wording the two share, not which came first."},
    ('grotius-de-veritate-1724', 'grotius-de-jure-belli-1646'): {
        'work': "Grotius, De iure belli ac pacis (1625; Grotius's notes 1642; the edition of 1646)",
        'note': "The text of De iure belli ac pacis first appeared in 1625, before the Latin De veritate (1627). Grotius's notes to it "
                "first appeared in 1642, after his annotations to De veritate (Paris 1640). Where a row's source is a note of De iure "
                "belli ac pacis, the De veritate note is the earlier: the rows show where the two sets of notes repeat each other."},
    ('bellarmine-de-potestate-1610', 'bellarmine-de-laicis-1620'): {
        'work': "Bellarmine, De laicis (Ingolstadt 1588; the Paris edition of 1620)",
        'note': "De laicis first appeared at Ingolstadt in 1588 and was revised for the Venice edition of 1599. The collection holds the "
                "Paris print of 1620, later than the Tractatus (1610): the text of 1599 with the corrections Bellarmine printed in 1607 "
                "and 1608. The rows show where the Tractatus repeats the quotations and arguments of De laicis."},
    ('suarez-defensio-fidei-1613', 'bellarmine-de-laicis-1620'): {
        'work': "Bellarmine, De laicis (Ingolstadt 1588; the Paris edition of 1620)",
        'note': "De laicis first appeared at Ingolstadt in 1588 and was revised for the Venice edition of 1599. The collection holds the "
                "Paris print of 1620, later than the Defensio fidei (1613): the text of 1599 with the corrections Bellarmine printed in "
                "1607 and 1608."},
    ('bayle-commentaire-1686', 'pufendorf-barbeyrac-1734'): {
        'work': "Barbeyrac, preface to Pufendorf, Le droit de la nature et des gens (1706; the printing of 1734), a later text",
        'note': "Barbeyrac's translation first appeared in 1706; the collection holds the printing of 1734. Its preface quotes the "
                "Suplément of the Commentaire philosophique (1688). The rows show where it quotes the edition; it is not a source of it."},
    ('bayle-commentaire-1686', 'grotius-barbeyrac-1724'): {
        'work': "Barbeyrac's notes to Grotius, Le droit de la guerre et de la paix (1724), a later text",
        'note': "Barbeyrac's translation appeared in 1724, after Bayle's death in 1706. A note cites and quotes the Suplément of the "
                "Commentaire philosophique (1688). The rows show where it quotes the edition; it is not a source of it."},
    ('millar-historical-view-1803', 'millar-ranks-1806'): {
        'work': "Millar, The Origin of the Distinction of Ranks (1771; the fourth edition of 1806)",
        'note': "Ranks first appeared in 1771 (third edition 1779), before the Historical View (1787; the collection holds the edition of "
                "1803). The collection holds the fourth edition of 1806, later than the edition. The rows show where the Historical "
                "View repeats passages of Ranks."},
    ('millar-ranks-1806', 'millar-historical-view-1803'): {
        'work': "Millar, An Historical View of the English Government (1787; the edition of 1803), a later work",
        'note': "Ranks first appeared in 1771, the Historical View in 1787. The rows show where the later work repeats passages of "
                "Ranks, and where John Craig's Account of Millar, prefixed to the edition of 1806, quotes the Historical View."},
    ('turnbull-christianity-1732', 'turnbull-miracles-1739'): {
        'work': "Turnbull, A Philosophical Enquiry concerning the Connexion between the Miracles and Doctrines of Jesus Christ (1731; the third edition of 1739)",
        'note': "The Enquiry first appeared in 1731, before Christianity neither false nor useless (1732). The collection holds the "
                "third edition of 1739, later than the edition; wording added in 1739 cannot be told apart in the rows."},
    ('kames-equity-1778', 'kames-sketches-1788'): {
        'work': "Kames, Sketches of the History of Man (1774; the edition of 1788), a later work",
        'note': "The edition prints the Preliminary Discourse of 1767, the first form of Book III, Sketch II of the Sketches (1774). "
                "The collection holds the Sketches of 1788, later than the edition. The rows show where the Sketches repeat the "
                "Discourse and the Principles of Equity; the Sketches are not a source of them."},
    ('kames-equity-1778', 'kames-criticism-1785'): {
        'work': "Kames, Elements of Criticism (1762; the sixth edition of 1785)",
        'note': "Elements of Criticism first appeared in 1762, after the first edition of the Principles of Equity (1760) and before "
                "the third (1778). The collection holds the sixth edition of 1785, later than the edition. The rows show the wording "
                "the two books share, not which came first."},
    ('kames-equity-1778', 'kames-essays-1779'): {
        'work': "Kames, Essays on the Principles of Morality and Natural Religion (1751; the third edition of 1779)",
        'note': "The Essays first appeared in 1751. The collection holds the third edition of 1779, a year later than the edition; "
                "wording added in 1779 cannot be told apart in the rows."},
    ('kames-equity-1778', 'kames-law-tracts-1792'): {
        'work': "Kames, Historical Law-Tracts (1758; the fourth edition of 1792)",
        'note': "The Law-Tracts first appeared in 1758. The collection holds the fourth edition of 1792, later than the edition; "
                "wording added after 1778 cannot be told apart in the rows."},
    ('kames-sketches-1788', 'kames-law-tracts-1792'): {
        'work': "Kames, Historical Law-Tracts (1758; the fourth edition of 1792)",
        'note': "The Law-Tracts first appeared in 1758. The collection holds the fourth edition of 1792, printed after Kames's death "
                "in 1782 and later than the edition. The rows show the wording the two books share."},
    ('hutcheson-passions-1728', 'hutcheson-burnet-letters-1735'): {
        'work': "Hutcheson, letter 6 to Britannicus, on Burnet (London Journal, 1725; the reprint of 1735)",
        'note': "Hutcheson's letters in the exchange with Gilbert Burnet first appeared in the London Journal in 1725. The collection "
                "holds the reprint of 1735, later than the edition. Section I of the Illustrations on the Moral Sense (1728) reworks "
                "his letter 6: the letter is the earlier text."},
}


def apply(table):
    """Set or clear the table header's `dating`; True if the header changed."""
    d = DATING.get((table.get('from'), table.get('to')))
    if table.get('dating') == d: return False
    if d is None: table.pop('dating', None)
    else: table['dating'] = d
    return True
