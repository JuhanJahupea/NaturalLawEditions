# Plan: Hutcheson, *An Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense* (London 1728)

Rank 19 of `docs/NLEC_PLAN.md`, series no. 2. Edition id `hutcheson-passions-1728`. The collection's text `hutcheson-passions-1730` (archive.org OCR of the "second edition" of 1730) stays in the catalogue for Burlamaqui 1747's rows; the *System*'s rows move to this edition.

## Step 0: the base (2026-12-20)

Editions in Hutcheson's lifetime (Garrett's sigla): 1a London 1728 (Darby and Browne for Smith and Bruce, Dublin; sold by Osborn and Longman); 1b London and Dublin 1728 (Powell for Crampton and Benson), a Dublin reprint with more errors; 2 London 1730, the sheets of 1a with a new title page and Hutcheson's name; 3 London 1742, "the third edition, with Additions", revised. The posthumous editions (Dublin 1751, London 1756, Glasgow 1772) follow 3.

Options:

1. London 1742 (3), the last text Hutcheson revised, with his additions, mostly to the *Illustrations*. Not chosen. It would have to be transcribed from a scan.
2. London 1728 (1a), transcribed from a scan. Not chosen. Garrett has already set its text and collated it with 3.
3. London 1728 in Garrett's text. Chosen. Liberty Fund prints it: Francis Hutcheson, *An Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense*, ed. Aaron Garrett (Indianapolis: Liberty Fund, 2002). 1a is his copy text; his textual notes give the readings of 3 by page and line of his edition, and the footnotes 3 adds stand in his text, marked as added. His text keeps the italics of the print. The readings of 3 become a variants layer: the edition gives both texts, as the *Inquiry* (rank 18) does with Leidhold's.

## Witnesses

- Base: Garrett's text in the Online Library of Liberty XML, title 885 (`Hutcheson_0150.xml`, from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/885/`), saved in `work/passions/oll/` with the PDF (`0150_LFeBk.pdf`). The XML keeps the pages of 1a (italic numbers in brackets) and of 3 (roman), Hutcheson's notes, his marginal titles, Garrett's notes (arabic numbers, and his additions in double brackets inside Hutcheson's notes), his textual notes (by page and line of his edition: the XML keeps his line numbers every five lines) and the index.
- Check copy and page links: London 1728 (1a), ECCO film, archive.org `bim_eighteenth-century_an-essay-on-the-nature-a_hutcheson-francis_1728`, 362 leaves, complete; djvu OCR in `work/passions/ecco/`. Leaf (0-based) = p. + 23 to p. 103; the film repeats pp. 104–105, so from p. 104 leaf = p. + 25. Preface: leaf = page − 1 (p. iii = leaf 2).
- Other copies: `essayonnaturecon00hutciala` (1a, UCLA, a better scan, but pp. 2–3 are missing; OCR in `work/passions/ia/`); `bim_…_1728_0` (236 leaves); 1730: `bim_…_1730`, `bim_…_1730_0`; 1742: `bim_…_1742`, `essayonnaturecon0000hutc`; 1756: `essayonnaturecon1756hutc`. Not collated: the readings of 3 are Garrett's.
- Left out: Garrett's introduction, remarks on the editions, editorial principles, acknowledgments, notes and index.

## Layers and sources (as planned)

- No translation: the text is English. Glosses: the Latin and Greek.
- Sources in the collection: Grotius (Treatise IV cites *De iure belli ac pacis* II.1.1 on the reasons of war), Cumberland and Pufendorf if named; Hutcheson's references to his *Inquiry* (Treatises I and II) link to `hutcheson-inquiry-1726`. Divergences against *De officio* and Cumberland where Hutcheson names them.
- Incoming: the *System* (25 rows) cites the 1730 text by archive.org leaf; its rows can link to the edition's units. Burlamaqui 1747's rows stay on the 1730 text.

## Steps 1–2: extraction and units (2026-12-20)

- `tools/transcription/pas_data.py` reads Garrett's XML into `work/passions/data.json`; `tools/convert_hutcheson_passions_1728.py` writes the edition.
- XML repairs: a space after 141 italic runs and before 2 small-capital runs ("Good</hi>is"); one 1728 page mark inside a word; seven page marks with a hair space before the bracket and four with a line mark inside them, which the first runs left in the text as "[48]"; "flaking" for "slaking" (III.5.5) and "surca" for "furca" (III.6.2), both checked on the film; three Greek letters coded wrongly (Latin Ḱ for Κ in III.1.1; the unassigned U+1F17 for ί in III.3.5; ῃ for ὲ in the 1742 reading of 9/20); Garrett's [265] inside p. 260 removed and his second [210] read as [220] (both checked on the film). Five other marks stand a line or two from the film's page break; they are kept.
- 212 units: title page, preface 19, contents, Treatise III 42 (articles; III.6 has no article I, so III.6.0), Treatise IV 149 (introduction and sections I–V by paragraphs, 140; section VI by articles, 9; its units have book `IV6`).
- 55 notes of Hutcheson, 93 marginal titles.
- Variants: 420 of Garrett's textual notes have a lemma and a line; 416 are placed by their lemma, page and line (a match in the lemma's case preferred); 4 are not (two lemmas in marginal titles, a remark, a punctuation mismatch). Garrett's 5 remarks without a lemma and the 12 footnotes 1742 adds are unplaced items. 437 items.
- QC against the djvu OCR of the film (`tools/transcription/pas_qc.py`): 0.91 of the words match; the differences are OCR noise, page-boundary offsets, and Garrett's word division ("ourselves" where 1728 prints "our selves"; "SelfPreservation"). Garrett's text is kept.

## Checklist

- [x] 0. Witness: base text, check copy, scope
- [x] 1. Extraction, variants, QC
- [x] 2. Units, ids, variants layer
- [ ] 3. Sources
- [ ] 4. Reuse passes; incoming links
- [ ] 5. Divergences
- [ ] 6. Glosses
- [ ] 7. Changelog, catalogue, checks, PR
