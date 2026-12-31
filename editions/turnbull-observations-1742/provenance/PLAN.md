# Plan: Turnbull, *Observations upon Liberal Education, in All Its Branches* (London 1742)

Rank 28 of `docs/NLEC_PLAN.md`, series no. 7. Liberty Fund prints: George Turnbull, *Observations upon Liberal Education, in All Its Branches*, ed. Terrence O. Moore, Jr. (Indianapolis: Liberty Fund, 2003). One edition of the collection, `turnbull-observations-1742`, in one volume:

| Siglum | Imprint | Copy for page links and QC |
|---|---|---|
| TOB42 | London: printed for A. Millar, at Buchanan's Head, over-against St. Clement's Church in the Strand, 1742 | ECCO film, archive.org `bim_eighteenth-century_observations-upon-libera_turnbull-george_1742`, 497 leaves |

## Step 0: the base (2026-12-22)

Editions: London 1742. No other eighteenth-century edition was found. Reprint: Liberty Fund 2003.

Options:

1. London 1742, transcribed from the film. Not chosen. About 490 octavo pages; the only copy online is a microfilm.
2. London 1742 in Moore's text. Chosen. Liberty Fund prints it. Moore's base is 1742. He takes in the errata, supplies quotation marks that Turnbull left open, and puts his identifications and translations in square brackets, in his own notes and inside Turnbull's. His page breaks are those of his own edition: the XML has no 1742 page breaks. The contents keep their 1742 wording with Liberty Fund page numbers. This is the course taken for Turnbull's *Principles* (rank 25).

Cost of option 2: the 1742 page breaks are placed from the OCR of the film, and the contents page numbers are read from the film.

## Witnesses

- Base: Moore's text in the Online Library of Liberty XML, title 892 (`Turnbull_0478.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/892/`, saved in `work/turnbull_obs/oll/` with the PDFs (`0478_LFeBk.pdf`, `Turnbull_0478_EBk_v6.0.pdf`). The XML has Turnbull's notes and Moore's notes in one sequence, Moore's page breaks (`<pb ed="current">`) and his speakers' names in small capitals.
- Check copy: the ECCO film above, its djvu OCR in `work/turnbull_obs/ia/`. Page links go to the film. No second copy was found on archive.org. ECCO-TCP has no text of the book (`work/tcp/TCP.csv`).
- Left out: Moore's introduction, editorial note, acknowledgments, notes, bracketed additions, bibliography and index.

## Units

- The title page (Tit), the dedication to Thomas Rundle, Bishop of Derry (Ded.n), the contents (Cn.n, by the parts and chapters they summarize), the three half-titles (HT1, HT2, HT3).
- The Introduction (Int.n); Part I (P1.n) and Part II (P2.n), the letters of Plutarchus Plasmatias to Fundanus, by paragraph; Part III, the Essay, by chapter and paragraph (P3.1.n to P3.5.n); the Conclusion, on travelling (Concl.n).
- A paragraph under 300 characters joins the next. The dialogue of Parts I and II has many short speeches: a unit holds several. The reference under a quotation of verse ("HOR. Art. Poet. l. 312.", eleven of them) stays with the verse, in the unit before (added 2026-12-23).

## Step 1: extraction (2026-12-22)

- `tools/transcription/tob_data.py` reads the XML: the text, Turnbull's 75 notes and the speakers' names (small capitals become capitals). Moore's 103 notes are left out (each opens with a bracket), and 21 bracketed additions of his are cut from Turnbull's notes.
- 1742 page breaks. A page of the film is found in the text by content-word 4-grams that occur once in both; its first word is then found by reading back from the first such 4-gram. A start is taken as sure when the matched word opens the first line below the running head. 154 starts were not sure; all 154 were read on the images (`sheets/u00`–`u19` in the scratch folder), and 91 were set by hand (`START` in `tob_data.py`). A sample of 24 sure starts was read on the images: all 24 were right. The starts of the dedication and contents pages were read on the images and set by hand. 484 pages are placed: 4 of the dedication, 19 of the contents and 461 of the text. None is skipped. Where the XML has an opening quotation mark just before a page break, the mark is set after the break, on the new page (P3.1.29). Where a unit then opens with a page break (P2.2, P3.2.25), that page is its first page (added 2026-12-23).
- Unnumbered leaves. Pages in the 1742 count but unnumbered carry their number in brackets ([iii], [vii], [173]). The title page and the half-titles of Parts I and II, outside the count, carry their scan number in brackets, as in rank 25.
- Notes. The 1742 marks (\*, †, ‡ …) start again on each page. Moore's `<?page?>` marks show where a Liberty Fund page starts in a note; they are dropped.
- The contents. The XML gives Liberty Fund's page numbers. The 1742 numbers were read on leaves 6–24 of the film and put in their place (`CN_PAGES`): 91 numbers. Three items have no page number in 1742 and Moore adds one: the last item of Part II, the last item of chapter II and the Conclusion. These are left out.
- Errata. The errata on the last leaf of the contents list 17 corrections. Moore takes them all in: p. 48 harmonies, analogies; p. 101 introspection; p. 109 of that; p. 120 inequalities (the print repeats "irregularities"); p. 160 question; p. 201 immediately; p. 266 upon an article; p. 331 into; p. 348 genial; p. 366 them; p. 390 when; p. 395 distribution; p. 418 Grecian; p. 438 Gataker; p. 446 to be able, to know. The erratum of p. 367 concerns the layout only. These stay.
- Moore's brackets in the text. "country[’s] speech" (p. 257) is Moore's: the print reads "country speech", which is restored. The two other bracketed passages (pp. 381, 385–386) are Turnbull's: the print has the brackets.
- Quotation marks. Moore says he supplies the quotation marks Turnbull left open. The XML does not mark them. They stay as Moore prints them. (Changed in step 9: the marks 1742 does not print are left out.)
- `FIX` in `tob_data.py` restores the print in 28 places, and `NFIX` in one note (22 more in step 6, 52 in all):
  - the title page and the half-titles as 1742 sets them (Moore runs lines together, prints "Part I" for "PART FIRST." and puts the authors of the mottoes after a dash);
  - "country speech" (above) and "Cicero, in fine, run through" (p. 311; Moore prints "runs");
  - the heads of the contents ("CHAP. I." where Moore prints "Chapter I");
  - three words split by a space in the XML, two of them at a Liberty Fund page break: "dangers" (p. 272), "competent" (p. 309), "philosophy" (p. 460);
  - a note of Part II, paragraph 6: 1742 prints "the τα εφ ημιν and τα ȣκ, &c."; the XML has "πα ουκ" and puts the "&c." inside Moore's bracket, which is left out. The edition reads "τα ουκ, &c.".

## Step 2: QC (2026-12-22)

- `tools/transcription/tob_qc.py` aligns each unit, text and notes, with the OCR of its own leaves of the film and the next leaf. Long s is read as f in the OCR; the text is folded the same way. 0.924 of the words match. All 401 units with text align.
- Places where the OCR reads other words than the text: a place counts when three equal words stand on each side, the OCR word is a word of the collection's English texts (20 times or more), and it is not a known OCR confusion. 218 places. All were read on the images (`tools/transcription/tob_sheet.py`, contact sheets of 16 crops). One is a reading of the print that Moore changed: "run" (P3.3.26), restored. The others are OCR misreadings, or errata that Moore took in.
- Runs of four words or more found in no OCR: 200. All are OCR garble of verse, Greek, small type or a damaged line.
- Quotation marks. Moore says he supplies the marks Turnbull left open, and the XML does not mark his additions. The OCR rarely reads a mark: of 252 marks in the text, 52 have a mark beside them in the OCR, 179 have none, 21 stand where the alignment fails. A sample was read on the film: of 16 opening marks, 12 are in the print and 4 are Moore's (P1.65, P1.66, P3.1.29, P3.3.18); of 13 closing marks, 9 are in the print and 4 are Moore's (P1.33, P1.43, P3.5.26, the note of P3.4.23); 3 crops could not be read. Moore's marks stay, as in the text Liberty Fund prints. They are not told apart in the edition. (Changed in step 9.)
- Word-division screen (`tools/transcription/tob_slips.py`): each word of the text against a vocabulary made of the OCR and the collection's English editions. 37 words that split into two, 6 pairs that join into one, 337 unknown words (Latin, names, spellings of 1742). Read: three split words, corrected in `FIX` (above). The rest stand.

## Step 3: build (2026-12-22)

- `tools/transcription/tob_edition.py` writes `edition.json`: 11 divisions, the cite prefix "Turnbull, Observations upon Liberal Education (1742)", go-to patterns for parts, chapters and paragraphs, and page links to the film.
- `tools/convert_turnbull_obs.py` writes `text.json`, the reuse tables and the catalogue entry (menu "Turnbull, Observations upon Liberal Education 1742"). 402 units, 463 page breaks, 75 notes (461 page breaks after step 6).
- `node tools/check_edition.js turnbull-observations-1742 work/turnbull_obs/data.json`: OK. The shared server at port 8000 was down; the checks ran against a server started for this build at port 8761.
- `node tools/check_links.js`: no problem in this edition once `CHANGELOG.md` was written. It reports problems in other editions.
- Screenshot: `work/turnbull_obs/shot_P1.43.png` and `shot_P1.43_notes.png` (Part I, paragraph 43, with its note).

## Step 4: reuse (2026-12-22)

`tools/transcription/tob_reuse.py`: content-word 5-grams against every edition of the collection, the Latin of Cicero and Seneca (`work/latlib/segments.json`) and the French corpora, then word alignment; runs of five words or more. 78 candidates. All were read. The verdict is in the script's header.

- Kept: Cicero 8 rows (*De oratore* 3.178–181, *Tusculanae* 5.5, *De amicitia* 4, *De officiis* 1.1 and 2.77); Seneca 1 row (*Epistulae* 6.5); Turnbull's *Christian Philosophy* (the *Principles*, vol. II) 6 rows, the passage on deficiencies in distributive justice that Part II, paragraph 5 quotes (C4.6.4); Turnbull's *Treatise on Ancient Painting* 15 rows, the epistle dedicatory (Ep.7–Ep.17), given again in chapter V of the Essay. Runs of English under eleven words are left out.
- Dropped: what both texts take from a common source. Verses of Juvenal, Horace, Persius, Milton and Pope that Grotius, Culverwell, Cumberland, Hutcheson, Kames and Turnbull's other books quote too. Cicero's *De oratore* 3.178–181 in *Ancient Painting* and the *Principles*. Shaftesbury's *Characteristicks* in the *Principles* (Pref.13, M1.4.21, M1.5.4, M2.3.18) and in *Ancient Painting* (C7.36, C7.38). Pope's "The Design" of the *Essay on Man* in the *Principles* (Pref.16). Newton's *Opticks*, Query 28, in *Ancient Painting* (C7.16). Locke's *Education* in the *Principles* (C3.3.2).
- 30 rows in `passes/`: `cicero-latin.json`, `seneca-latin.json`, `turnbull-principles-1740.json`, `turnbull-ancient-painting-1740.json`. Families: Turnbull, Cicero, Seneca.

## Step 5: batches for the readers (2026-12-22)

- Slips: `work/turnbull_obs/slips/batch_01.json` to `batch_26.json`, 388 units (the title page, half-titles and contents left out), about 40,000 characters each, with the notes. Prompt: `tools/transcription/SLIPS_PROMPT_TOB.md`.
- Glosses: `sys_gloss.py batches work/turnbull_obs/gloss --ed turnbull-observations-1742` found 180 runs. `tools/transcription/tob_gloss_prep.py` drops 14 (names and titles of books) and sets 53 quotations by hand from the first word to the last, where the finder cut them. 75 runs (65 Latin, 10 Greek) in one batch, `work/turnbull_obs/gloss/in/g000.txt`. Prompt: `tools/transcription/GLOSS_PROMPT_TOB.md`.

## Step 6: slips (2026-12-23)

- Two readings of the whole text for slips of the XML (`SLIPS_PROMPT_TOB.md`, 26 batches each): first by Claude Sonnet, then by Claude Opus. The first reading proposed 52, the second 36, most of them marked unsure. Some of the second compare a quotation with its source (Locke, the *Spectator*, Pope, Persius); quotations stay as Turnbull prints them.
- `tools/transcription/tob_slipcheck.py` finds each proposal in the text and in the OCR of its leaf (84 of 88; the other four are Greek, or a unit misnamed by the reader, found by hand). Each was read on the film (`tob_sheet.py`, six contact sheets). The verdicts are in `work/turnbull_obs/slips/verdicts.json`.
- Accepted 23 (22 in `FIX`, one in `NFIX`):
  - 15 compounds the XML splits after the hyphen, which 1742 prints whole with the hyphen, in the line or at its end: "play-fellows", "self-denial", "self-command", "school-boys", "love-potions", "belles-lettres", "self-approving", "self-preservation", "hanging-sleeves", "tale-bearing", "well-bred", "such-like", "soul-rouzing", "all-perfect", "co-exist";
  - "shamefacedness" and "benignest" (one word in 1742), "Burmannus" (the XML "Barmannus"), "Sectani" in Horace (the XML "Scetani"), "In some fair body" (the XML "n some"), "Theages" in a note (the XML "The ages");
  - "the τα ουκ εφ ημιν with respect to them" (P2.6; the XML drops "ουκ"; 1742 "τα ȣκ εφ ημιν");
  - "and enjoined the same tasks" (P3.4.26; the XML adds "in").
- Met by moving a page break: 1. At P2.2 the XML sets the opening mark of "’Tis" before the page break (step 1).
- Kept 64. 1742 reads as the text: "momentuous" (three times), "moatly", "Janius", "arangement", "cochylium", "fecility", "cogenial", "chocked", "agreably", "rebuted", "fidilia", "portaiting", "exhibites", "placade", "novicate", "desoret", "Diodatus", "Pisistrates", "PERSEUS", "Thusos", "Seca fuit", "knowledg" (at a line end), "Tis" without an apostrophe, "with regard us", "enables to measure", "Verse and sculpture bore" (Pope's "The" is not in 1742), the Greek "Απολλω", "τυρραννοι" and "συνοισιά". "found" in P1.98 is kept: 1742 prints an f with its crossbar, though the sense wants "sound". The double space at P2.45 marks a page break: the text keeps a space on each side of a page break, as the collection's other editions from the OLL XML do.
- Rebuilt; the 30 reuse rows placed again and checked against the text.

## Step 7: glosses (2026-12-23)

- 75 runs (65 Latin, 10 Greek) in one batch, read by a Claude Sonnet agent (`GLOSS_PROMPT_TOB.md`, `work/turnbull_obs/gloss/out/g000.json`). All 75 translated, none skipped.
- The batch was cut before the corrections of step 6. `tools/transcription/tob_gloss_merge.py` finds each run again in the corrected text (6 moved), gives two runs their corrected wording ("τα ουκ εφ ημιν", "τα ουκ"), and calls `sys_gloss.py merge`. Two translations are set by hand: "the things not in our power" for "τα ουκ εφ ημιν" in P2.6, where the reader had translated the XML's "τα εφ ημιν" and noted the missing negative; the reader's note on "Scetani" in P3.1.11 is dropped. Every gloss is checked against the text at its offsets. The batch as cut in step 5 is kept in `work/turnbull_obs/gloss/in_partB/`.
- `layers/glosses.json`: 75 glosses. 15 sources the reader named are not in the context of the passage and are left out by `sys_gloss.py`.

## Step 8: checks (2026-12-23)

- `node tools/check_edition.js turnbull-observations-1742 work/turnbull_obs/data.json` against the shared server at port 8000: OK, 402 units, 30 reuse rows.
- `node tools/check_links.js`: 196 tables, 18012 rows, 6284 link targets; no problem in this edition.
- QC run again on the corrected text: 0.924 of the words match; 224 places, the 6 new ones read on the film (OCR misreadings, and the erratum "introspection").
- Screenshots: `work/turnbull_obs/shot_P3.1.11_glosses.png` (Horace with its gloss and reference), `work/turnbull_obs/shot_P2.6_greek.png`.

## Step 9: Moore's quotation marks (2026-12-31, version 1.1)

- TRIAGE J13, item 11.1. `tools/transcription/tob_quotes.py` places each of the 252 double marks on its leaf by the djvu OCR (the word after an opening mark, the word before a closing mark). The OCR reads 54 itself; 11 of them were read on the film as a sample. 209 crops of the line, with the word in a light band, were read by Claude Sonnet (`QUOTES_PROMPT_TOB.md`; 9 batches). 57 leaves not on disk were fetched from archive.org for the crops and deleted afterwards.
- `tob_quotes.py recrop` checks each placement by script: the leaf must be the leaf of the edition's page breaks, and the sixteen words around the mark must stand in the OCR at the place. 241 of 252 pass. Of the 11 that fail, one was read as present; the other 10 were cut again (5 on the line, 5 as the page in two halves). It adds the two single marks of P1.40, which the first reading of the closing mark there showed.
- `tob_quotes.py check` sends the 69 marks not read as present and the two single marks to Claude Opus (3 batches). `tob_quotes.py apply` writes `provenance/quotes.json`: 188 print, 63 Moore (46 opening, 17 closing), 1 unclear, and for P1.40 one single mark Moore's and one printed double. The 43 marks the OCR reads outside the sample are "print" by the OCR.
- `tob_data.py` (`MOORE_QM`) drops the Moore marks and sets the double mark, each named by its index among the marks of its kind in its unit's text or note in version 1.0, with its context checked.
- Build order: `cp editions/turnbull-observations-1742/text.json <scratch>/tob_old.json`; `python3 tools/transcription/tob_data.py work/turnbull_obs`; `python3 tools/transcription/tob_edition.py work/turnbull_obs/data.json` (version 1.1); `python3 convert_turnbull_obs.py ../work/turnbull_obs/data.json` (run from `tools/`); `python3 tools/transcription/turnbull_migrate.py turnbull-observations-1742 <scratch>/tob_old.json --write` (2 reuse rows and 14 glosses move with the text); the converter again. Do not run `tob_quotes.py prep` again after the drops: the indices count the marks of version 1.0.

## Checklist

- [x] 0. Base
- [x] 1. Extraction
- [x] 2. QC
- [x] 3. Build and checks
- [x] 4. Reuse
- [x] 5. Batches
- [x] 6. Slips read and checked against the film
- [x] 7. Glosses
- [x] 8. Checks again, CHANGELOG 1.0 completed
- [x] 9. Moore's quotation marks read on the film; version 1.1
