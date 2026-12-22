# Plan: Marcus Aurelius, *The Meditations*, tr. Francis Hutcheson and James Moor (Glasgow 1742)

Rank 40 of `docs/NLEC_PLAN.md`, series no. 30. Liberty Fund prints: *The Meditations of the Emperor Marcus Aurelius Antoninus*, translated by Francis Hutcheson and James Moor, ed. James Moore and Michael Silverthorne (Indianapolis: Liberty Fund, 2008). One edition of the collection, `aurelius-meditations-1742`:

| Siglum | Text | Witness | Copy for QC |
|---|---|---|---|
| MAM42 (A) | *The Meditations of the Emperor Marcus Aurelius Antoninus. Newly translated from the Greek: with notes, and an account of his life* | Glasgow: Robert Foulis, 1742 | film of the series The Eighteenth Century on archive.org, `bim_eighteenth-century_the-meditations-of-the-e_marcus-aurelius-emperor_1742` (djvu OCR, page images); the page links |
| MAM49 (B) | the same, 2nd ed., two volumes | Glasgow: Robert and Andrew Foulis, 1749 | films `…_1749_1` and `…_1749_2` (djvu OCR); Google copies `meditationsempe00gatagoog`, `meditationsempe02gatagoog` |
| MAM52 (C) | the same, 3rd ed. | Glasgow: Robert and Andrew Foulis, 1752 | film `…_1752` (djvu OCR); Google copy `meditationsempe03gatagoog` |

The fourth edition (Glasgow 1764, two volumes, films `…_1764_1` and `…_1764_2`) was downloaded and not used. `work/tcp/TCP.csv` has no keyed text of this translation (only the Casaubon translation of 1634, EEBO A23187).

## Step 0: the base (2026-12-22)

Editions: 1742 (the first, anonymous; the editors follow Thomas Reid's note that Moor translated Books IX and X and Hutcheson the rest), 1749 (second, revised), 1752 (third), 1764 (fourth). Robert Foulis printed 1742, Robert and Andrew Foulis the later editions. The later editions change the wording ("intended only for himself" in 1742, "intended for himself alone" in 1749 and 1752).

Options:

1. Glasgow 1742 in Moore and Silverthorne's text. Chosen. It is Liberty Fund's copy text. The XML marks the 1742 page breaks, so the edition links each page to the 1742 film.
2. Glasgow 1742 transcribed from the film. Not needed: the XML has the 1742 text and pages. The film's OCR is the check.
3. A later edition (1749, 1752, 1764). Not chosen: revised after 1742, and Liberty Fund prints 1742.

The cost of the choice: the note marks are Moore and Silverthorne's (*, †, ‡ … anew on each page of their edition), not 1742's. The errata of 1742 are taken into the text, as Moore and Silverthorne take them in. Their modernized spellings in 20 places are put back to 1742's (Step 2).

## Witnesses

- Base: Moore and Silverthorne's text in the Online Library of Liberty XML, title 2133 (`Aurelius_1464.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/2133/`, saved in `work/aurelius/oll/` with the PDFs.
- Check texts: the djvu OCR of the films of 1742, 1749 and 1752, `work/aurelius/ia/`. The 1742 page images (`https://archive.org/download/<id>/page/n<leaf>_w1800.jpg`) for reading.
- Left out: the editors' introduction, note on the text, acknowledgments, numbered endnotes (286 calls), the footnote on the errata and their page references in the errata.

## Units

- The title page (Tit).
- The introduction, the life of the emperor (Life), by paragraph: Life.1–Life.54.
- Books I–XII by article as the translators number them: I.1 … XII.36. Book I numbers its articles in roman figures in 1742; the ids use arabic figures.
- The errata (Err), one unit: the unnumbered leaf after Book XII.
- Gataker's Maxims of the Stoics (Max), by part and paragraph: Max.0.1, Max.1.1–2, Max.2.1–3.
- Gataker's Apology (Apol), by paragraph: Apol.1–5.
- The printer's advertisement (Adv), the last leaf, read from the film: Liberty Fund does not print it.
- 552 units; 337 notes (the translators' notes and the notes of the Maxims and the Apology); 259 page breaks.

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/mam_data.py` reads the XML. It keeps the translators' notes, drops the editors' endnote calls and keeps the 1742 page numbers. A word cut by a page break is joined (50) and the break moved after it. Each printed page is placed on its leaf of the 1742 film: 311 pages, 218 by the running head, the rest by the words of the page; p. 249 has no OCR and is placed between its neighbours.
- Errata: Moore and Silverthorne take errata 1–3 into the text and link them: "arguing" in I.7, "who, perhaps" in IX.30, and a note on IX.37 that 1742 prints only in the errata ("Others thus read the text: …", called after "come at length to"). The words are kept and the links dropped. They also put the instruction of erratum 4 ("Read numbers for these references by the small letters") into the note to X.8; it is dropped: 1742's note does not print it.
- QC (`tools/transcription/mam_qc.py`): each part of a unit (text, note) aligned word by word with the 1742 leaves of its pages (A) and with the stretch of 1749 (B) and 1752 (C) its 5-grams point to. Long s folded with f. Mean share of words matched: A 0.916, B 0.859, C 0.937.
- 209 places where two or three witnesses agree against the text (BC 176, AB 15, AC 15, ABC 3). Where only B and C agree, the reading is the revision of 1749. The 30 places where the 1742 film does not read as the text were read on the page images (`tools/transcription/mam_sheet.py`), with the AB, AC and ABC places and the words found in no witness.
- The places where the 1742 film alone reads otherwise (`a_only` in `work/aurelius/qc.json`, 447) are mostly OCR: dropped words, words of the facing page. 93 picked by hand were read on the page images: a word in another spelling, a word or two the film lacks or adds. They gave the 20 spellings and the slip in X.8 below; the rest are OCR.

## Step 2: corrections (2026-12-22)

FIX in `mam_data.py`, 32 corrections, each read on the 1742 page image (29 from the QC, 3 from the slips readings, step 5):

- 9 slips of the XML: "under[xnvalue" (V.3), "B.= I. 14" (Life.47), "withsout" (II.5), "the sailorsr the other" (VI.55), "’tisimpossible" (V.17), "themselves; selves; as" (X.8, note), the words of the third erratum in the note to IX.37 ("Nay towards … behave with &" for the errata's "Nay toward … behave with,"), and two slips in the errata leaf.
- 3 slips of the XML found by the slips readings: "Caius Pompey" for 1742's "Caius, Pompey" (VIII.3), a note mark printed in the text before its call ("which ‡ cannot", VIII.7), a space in "(f )" (X.8, note).
- In the extraction: 1742 prints a note call after an opening quotation mark or before a question mark ("“† how", "advantage † ?"). With the call gone, the space left there is dropped (5 places: VI.10, IX.3, XI.4, XI.6, Apol.1).
- 20 spellings of 1742 that the XML modernizes: atchievments, ministring, some how (twice), head-ach, liver ("the shortest liver"), antient, eccho, then (for "than"), arm-pits, immediatly, any thing, seperate, jaws, behaviour, practised, Tropaeophorus, forrest, miln, denizon.
- Kept as the XML has them: "their masters" in VIII.37 (1742 misprints "there"; an emendation of the editors), the ligature æ printed as ae (aetherial, Aeneid), the spellings of the time that the XML keeps (sacrifising, suffise, cou'd, t'other).

## Step 3: build (2026-12-22)

- `tools/transcription/mam_edition.py` writes `edition.json`: 18 divisions, 31 go-to patterns ("4.12", "IV 12", "book 4 art 12", "life 3", "max 1 2", "apol 4"), page links to the 1742 film.
- `tools/convert_aurelius.py` writes `text.json`, the catalogue entry and the reuse tables, and adds the glosses layer once it exists.
- `node tools/check_edition.js aurelius-meditations-1742 work/aurelius/data.json`: OK.

## Step 4: reuse (2026-12-22)

- `tools/transcription/mam_reuse.py`: the screen of `fd_reuse.py` against every edition of the collection (Hutcheson's among them), the Latin of Cicero and Seneca and the French corpora. 26 candidates, read by Claude Opus. Kept 1: Cicero, *De officiis* 1.102, quoted and named in the note to VII.24.
- Dropped: the same lines of Cicero in Hutcheson's *Institutio* (1745) and *System* (1755), later books with the same source; Latin verse other editions quote too (Persius, Juvenal, Lucan, Virgil); verses of Scripture; set phrases. No shared wording with Hutcheson's English works beyond these.

## Step 5: slips and glosses (2026-12-22)

- Slips: `tools/transcription/mam_batches.py` writes 9 batches of the text and notes (`work/aurelius/slips/`), prompt `tools/transcription/SLIPS_PROMPT_MAM.md`. Two readings: Claude Sonnet (54 proposals), then Claude Opus (18). Each proposal was read on the 1742 page image (`mam_sheet.py`), and on the 1749 and 1752 films where 1742 was in doubt.
  - Rejected: 43 "joined" proposals. Each stands at a paragraph or verse-line break, which the batch text joins with no separator.
  - Accepted: the 3 slips and the 5 spaces at note calls in step 2.
  - Rejected as 1742's readings (21): "This either" (I.11, note), "it’s" (IV.40, VII.23), "is not completed" (V.31), "or atoms" (VII.32), "he could persist" (VI.30), "Hypocrisy", "Works", "Action", "Sentiments" (capitals of 1742), "oftimes" (IX.1; 1742 "of-|times"), "Or time" (X.1), "This a proverbial simile" (X.17, note), "see the Lord" (Apol.5, note; Acts 17.27 reads "seek"), "not withstanding" (I.6), "then" (IV.20), "possesss" (VI.16, 1742's misprint, which the XML keeps), "later branch" (VI.24, note), "in seipse" (VIII.41, note), "with out-doors" (IX.15; 1749 has the same, 1752 "without-doors"), "apointed" (XII.27, note).
- Glosses: `sys_gloss.py batches work/aurelius/gloss --ed aurelius-meditations-1742` finds 37 runs (Latin 33, Greek 4). `tools/transcription/mam_gloss.py` drops 12 (names, an English phrase, a reference) and joins the pieces of the quotations the finder cut (Virgil, Cicero, Horace, Persius, Lucan): 15 runs in one batch, prompt `tools/transcription/GLOSS_PROMPT_MAM.md`, translated by Claude Sonnet. All 15 translated and kept (11 Latin, 4 Greek). `sys_gloss.py merge work/aurelius/gloss 2026-12-22 --ed aurelius-meditations-1742` writes `layers/glosses.json`. It drops 4 source labels whose author the note names only in short or not at all ("Virg. Geor.", "Aeneid." twice, "HOR. sat."). Every gloss matches its text at its offsets after the corrections.

## Checklist

- [x] 0. Witness: base, Liberty Fund's copy text, the later editions
- [x] 1. Extraction from the XML; page placement on the 1742 film; QC against 1742, 1749 and 1752
- [x] 2. Corrections read on the page images
- [x] 3. Units, ids, go-to patterns, page links; edition check
- [x] 4. Reuse passes
- [x] 5. Slips readings (9 batches, two readings) checked against the films; glosses (1 batch) merged
- [x] 6. Changelog, catalogue, checks (check_edition, check_links, screenshots)
- [ ] 7. PR (the main session)
