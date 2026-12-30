# Plan: Locke, *Two Treatises of Government* (London 1764)

Wave 1 of `docs/OLL_PLAN.md`. Online Library of Liberty title 222 (`Locke_0057.xml`): John Locke, *Two Treatises of Government*, the edition of 1764 by Thomas Hollis. One edition of the collection, `locke-two-treatises-1764`:

| Siglum | Text | Witness | Copy |
|---|---|---|---|
| L64 | *Two Treatises of Government*, "reprinted, the sixth time" | London: A. Millar and others, 1764 | the John Carter Brown Library copy, archive.org `twotreatisesofgo00lock_0` (page links); checked against the ECCO film of the British Library copy and the York University copy |
| L90 | the same, first edition | London: Awnsham Churchill, 1690 (Wing L2766) | EEBO-TCP keyed text A48901 (CC0); the EEBO film and the Illinois copy on archive.org |
| L94, L98, L13 | the second (1694), third (1698) and fourth (1713) editions | London: Churchill | the EEBO and ECCO films on archive.org (djvu OCR) |

## Step 0: the base (2026-12-29)

Editions: 1690 (printed with many errors, which Locke complained of), 1694 (revised), 1698 (revised again; Locke still called it faulty), the fourth edition of 1713 and the *Works* of 1714, which used a copy with Locke's last corrections, and Hollis's edition of 1764, the first to print the corrections of the copy Locke gave Pierre Coste (now at Christ's College, Cambridge), "collated with the first three Editions".

Options:

1. 1690, the first edition, from the keyed text of EEBO-TCP. Not chosen: Locke revised the text three times and disowned the errors of 1690. It is in the collection as the source text `locke-two-treatises-1690`, and it is the other text of the changes layer.
2. 1698, the last edition Locke saw through the press. Not chosen: no keyed text; its OCR is good (0.91 of words aligned) but it is not a transcription, and Locke corrected it further.
3. 1764 in the Liberty Fund text. Chosen. It is the OLL text, it carries Locke's last corrections, and the XML keeps the spelling, italics and lower-case nouns of 1764 with its page breaks.
4. Laslett's critical edition (Cambridge, 1960 and later), from the Christ's College copy. Not usable: it is in copyright.

The coordinator accepted 1764 as the base (2026-12-30): no keyed text of 1764 exists, the XML keeps the spelling of 1764, and 1764 carries Locke's last revision.

The coordinator's rule for wave 1 (where the OLL text is modernized and a complete keyed TCP text of the base edition is open, the TCP text is the base) does not apply. The XML is not modernized: it keeps the spelling, capitals, italics and stops of 1764. No keyed text of 1764 is open: EEBO-TCP has only 1690 (A48901), and Evans-TCP has the Boston reprint of the Second Treatise (1773, N10104), not 1764.

## Witnesses

- Base: the Liberty Fund XML, OLL title 222 (`Locke_0057.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/222/`, with the PDF of the copy it was keyed from (`0057_Bk.pdf`); saved in `work/locke/oll/`.
- 1764 copies for QC (`lok_shared.COPIES`): J, the John Carter Brown Library copy (`twotreatisesofgo00lock_0`); E, the ECCO film of the British Library copy (`bim_eighteenth-century_two-treatises-of-governm_locke-john_1764`); Y, the York University copy (`ytwotreatisesofg00lockuoft`); their djvu OCR in `work/locke/ia/`.
- 1690: EEBO-TCP A48901 (`work/mackintosh/tcp/A48901.xml`, fetched for the Mackintosh edition from raw.githubusercontent.com), with its paragraph numbers and ordinal superscripts taken out (`work/locke/tcp/A48901.xml`); the EEBO film (`bim_early-english-books-1641-1700_two-treatises-of-governm_locke-john_1690`) and the University of Illinois copy (`twotreatisesofgo00lock_1`).
- 1694, 1698, 1713: the EEBO and ECCO films on archive.org (`lok_shared.EDS`), djvu OCR. Share of the words of a unit aligned: 1694 median 0.58 (159 of 415 units below 0.5: a poor film), 1698 0.91, 1713 0.93.
- Left out: the editor's matter of OLL (its introduction and notes), the frontispiece portrait.

## Units

- Front matter: the title page (Tit), Hollis's note on its verso (Adv), the half-title (HT), the preface (Pref.1–3), the contents of the two books (CnI, CnII). The front pages carry no numbers; they are counted in brackets from the title page ([1]–[10]).
- Book I (the First Treatise) and Book II (the Second Treatise), by section: I.1–I.169, II.1–II.243. The print gives the paragraph between I §§ 158 and 160 no number (I.159, marked unnumbered) and prints II § 241 as "§. 141." (the id is II.241).
- Locke's notes (11), on their place in the text. 385 page breaks of 1764. 420 units.

## Step 1: extraction and QC (2026-12-29)

- `tools/transcription/lok_data.py` reads the XML into `work/locke/data.json`: the page breaks of 1764, Locke's notes, small capitals as capitals. `FIX` holds the corrections of the XML (each with its reason), `GLYPHS` the Greek and Hebrew read on the page images.
- QC (`tools/transcription/lok_qc.py`): each unit and note is aligned word by word with the OCR of the three copies (long s and f as one letter; numbers as words). Results (`work/locke/qc.json`): 14 places where two or three copies agree against the text (5 where all three do); 32 non-words of the text that fewer than two copies confirm; 8 words that have the wrong one of s and f (a word no English text of the collection has, whose form with the other letter they have); 7 numbers; 208 spelling differences, all OCR noise; 29 runs of OCR words that match no text: chapter headings (the edition gives them as headings, not in the units), running heads and catchwords, and passages of the text that the OCR of damaged leaves of the E film garbles. Three misprints of the print stand in all three copies and stay: "satisfacton" (Pref.2), "governwent" (II.1), "inconviency".
- The collation with 1690 adds the s/f differences between the XML and the keyed text of 1690 (`collation.json` sf): 22 before the corrections, 12 after.
- Readings: 121 places on crops of copy J (`tools/transcription/lok_read.py`, `READ_PROMPT_LOK.md`, Claude Sonnet): the s/f words, the votes, the non-words and the 63 readings of the changes layer dated "in 1764" (where an XML slip would stand as a change of 1764). The print reads as the XML at 97, otherwise at 23, other words at 1; one place was cut from the wrong leaf (I § 35: the crop showed the same quotation repeated in § 37).
- Corrected (`lok_data.py FIX`): 24 slips of the XML, each read on the page image: 11 of s and f ("slatter", "defire", "consute"), 3 of b and h in the italic ("disinberit", "abborred", "præbehit"), "oocasion", "Cunsed", "Mases", "rebeliion", "nor" for "not" (II § 137), "quite" for "quit" (II § 223), "be" for "he" (II § 184), "the" for "she" (II § 186), "proratione" (I § 51). Misprints of the print stay as printed: "satisfacton", "governwent", "inconviency", "ove", "n" for "in".
- The Greek of I § 6 and the Hebrew and Greek of I §§ 25–27, which the XML gives in wrong letters and the Hebrew in visual order: 11 places, read letter by letter by Claude Opus and by Claude Sonnet, each on its own (`GLYPH_PROMPT_LOK.md`). Where they differ (one Hebrew letter, one breathing), the reading of Claude Opus. Set as printed, the Hebrew in logical order (`lok_data.py GLYPHS`). Two Hebrew words are misprinted in 1764 and stay: חרמשת for הרמשת (I § 25) and דרמש for רמש (I § 27); the glosses give the intended form.
- Check (2026-12-30): Claude Opus read again the 31 places where the first reading disagrees with the text or the collation (`lok_read.py check`, `CHECK_PROMPT_LOK.md`), I § 35 on a new crop of leaf 55. It agrees at 29. At I § 35 it reads "disinherit", where the first crop showed the wrong leaf; at I § 32 (1690) it reads "&" as "and", as the first reader's "other" meant. `lok_read.py merge` writes the final readings (`work/locke/read/readings.json`); `lok_data.py` asserts that each correction rests on its reading.

## Step 2: build (2026-12-29)

- `tools/transcription/lok_edition.py` writes `edition.json` (divisions, citation forms, go-to patterns, the page links of copy J).
- `tools/convert_locke.py` writes `text.json`, the changes layer, the divergences and glosses where their passes exist, and the reuse tables, through `tools/nle.py`.

## Step 3: the changes layer (2026-12-29)

- Made because Locke revised the text for 1694, 1698 and the copy behind 1713 and 1764 (decision 7). Compared: the keyed text of 1690 with 1764, unit by unit (`tools/transcription/lok_1690.py`, with `kames_collate.py`). The three later editions date each change from the OCR of their films.
- Folded before comparing: long s, u/v, i/j, "-ick"/"-ic", "then"/"than", abbreviations of 1690 ("A—" for "our Author"), roman and arabic numbers. Differences of spelling or word division only (2,241) are set aside; so are 12 differences of s and f only (slips of the keyers, read on the page images).
- The keyed text of 1690 before the comparison (`lok_1690.py TCPFIX`): 5 keying slips corrected, each read on the EEBO film ("trouble by Reader" for "my", I § 9; "those" for "these", I § 69; "aud", I § 93; "father" for "farther", II § 152; "Son" for "Sons", II § 202); the keyers' "seseque" given back as the print's "seseq;" (II § 232); two "&" read as "and". The 11 gaps the keyers left for Greek and Hebrew take the Greek and Hebrew of 1764, so that they make no items.
- 818 items, c90.0001 to c90.0818: 550 changed, 139 added, 121 dropped, 6 titles, 2 notes. Dating (the OCR of 1694, 1698 and 1713 reads as 1690 or as 1764): "in 1694" 67, "by 1698" 180, "in 1698" 6, "after 1698" 272, "by 1713" 107, "in 1764" 60, "after 1690" 126 (not decided). The verdict of 1694 is used only where the unit aligns at 0.5 or more (36 verdicts set aside). Not found in 1690: II § 20 (271 words, added in 1694), and the note to I § 6 marked †.
- Readings (Claude Sonnet, `READ_PROMPT_LOK.md`; the places that disagree checked by Claude Opus): the 9 changes where both OCR copies of 1690 read as 1764 (6 are keying slips, corrected above; at 3 the film reads as keyed, and the doubt is cleared), a sample of 40 other changes on the 1690 film (34 placed; 33 read as keyed; the other is an "&", read as "and"), and samples of 20, 30 and 15 dated changes on the films of 1694, 1698 and 1713: every one reads as the OCR dated it. Three dropped words keep the doubt (I §§ 86, 89): they have no place in 1764 to crop.
- Not compared: the *Works* of 1714 and the Christ's College copy (no scan found), Laslett's apparatus (in copyright).

## Step 4: sources and reuse (2026-12-29)

- `tools/transcription/lok_reuse.py`: the screen of `mvg_reuse.py` (content-word 4-grams, runs of four words or more) against every edition of the collection, the Latin of Cicero and Seneca, Hooker's *Laws* Books I and III, and Filmer's tracts. 593 candidates; every one read by Claude Opus with both passages.
- Kept: Filmer, *Patriarcha* (London 1680, `filmer-patriarcha-1680`), 78 rows: Locke's quotations in the First Treatise, most with the page of 1680. Filmer's other tracts (`filmer-tracts-1679`, the source text the Filmer edition built), 59 rows: the Observations on Aristotle, on Hobbes, Milton and Grotius, the Anarchy and the Directions for Obedience, which Locke cites by the pages of the collection of 1684 ("O. 245"). Hooker, *Of the Laws of Ecclesiastical Polity* (`hooker-laws-1888`), 16 rows: the Second Treatise's quotations of Book I (chapters 6, 7, 8, 10, 16) and Book III (chapter 9), cited "Eccl. Pol. l. i. sect. 10" (Keble's chapter). Grotius, *De iure belli ac pacis* (`grotius-de-jure-belli-1646`), 2 citation rows: "generatione jus acquiritur parentibus in liberos" (I §§ 18, 50), which Locke takes from Filmer.
- Hooker is a new source text: the sections Locke quotes, from Keble's text (OLL title 921), in `texts/hooker-laws-1888/` (`lok_hooker.py --text`).
- Pufendorf: Locke does not name him, and no wording is shared.
- Mackintosh's *Letter to Pitt* (1792): its table of the Appendix's quotation of II §§ 157–158, read against 1690, is repointed to this edition (`tools/transcription/lok_mackintosh.py`): 5 rows, the source passages in the words of 1764, the page of 1690 in each row's note. `mvg_reuse.py lp --write` still finds the rows on the keyed text of 1690 and writes them through `lok_mackintosh.repoint`; `lok_reuse.py --write` redoes the pass on the current text; `tools/convert_mackintosh.py lp` writes the table `reuse/mackintosh-letter-pitt-1792__locke-two-treatises-1764.json` and the catalogue entry. The 1690 pass and table are gone.
- Dropped: Sidney (58 candidates) and Tyrrell (239): they quote the same passages of Filmer and James I. Romans 13.2 in Barclay's Latin and "Salus populi suprema lex": commonplaces of the collection. Set phrases ("power of life and death over").

## Step 5: divergences (2026-12-30)

- `tools/transcription/lok_div.py screen`: 84 units of the First Treatise with 158 passages of Filmer they answer (the passages of the reuse rows and the pages Locke cites), 10 batches for Claude Sonnet (`LEAN_DIV_SCREEN_PROMPT_LOK.md`). Result: "diverges" 111 (96 at confidence 0.6 or more), "partly" 5, "follows" 1, not the same question 41.
- `lok_div.py verify`: Claude Opus checks the 102 pairs flagged (every "diverges" at 0.6 or more, every "partly" and "follows") in 11 batches, with the whole Locke section and the whole Filmer passage (`LEAN_DIV_VERIFY_PROMPT_LOK.md`). The 15 "diverges" under 0.6 are dropped unchecked.
- Kept 59, rejected 43. The rejected: Locke only reports or quotes Filmer in the section and answers in the sections that follow; he complains of a want of proof without an answer of his own; or the pair repeats another pair of the same section on the same question. `lok_div.py write 2026-12-30` places both passages in their texts (none failed) and writes `passes/divergences-filmer-patriarcha-1680.json` (34 items: diverges 32, partly 2; severity 3: 17, 2: 17) and `passes/divergences-filmer-tracts-1679.json` (25 items: diverges 21, partly 4; severity 3: 15, 2: 9, 1: 1). 58 units of the First Treatise carry one.

## Step 6: glosses (2026-12-30)

- `tools/transcription/lok_gloss.py`: 20 runs of Latin and French, chosen from the runs `sys_gloss.py` finds and from a search of the text (`GLOSS_PROMPT_LOK.md`), translated by Claude Sonnet. The reader gave sources with book and line numbers from memory; the merge keeps author and work only. Barclay's Latin (II §§ 232, 235, 236) has no gloss: Locke gives it in English in the sections that follow.
- The Greek (3) and Hebrew (8) as read on the page images, translated by Claude Opus, with the verse of Genesis Locke names. 31 glosses in `layers/glosses.json`.

## Checklist

- [x] 0. Witness: base, copies, the earlier editions
- [x] 1. Extraction from the XML; QC against three copies of 1764
- [x] 1b. Readings of the QC places, the Greek and the Hebrew; corrections; check by Claude Opus
- [x] 2. Units, ids, page breaks, edition.json
- [x] 3. Changes layer: collation of 1690, dating by 1694, 1698 and 1713
- [x] 3b. Reader checks of the collation
- [x] 4. Sources and reuse passes
- [x] 5. Divergences
- [x] 6. Glosses
- [x] 7. Changelog, checks
