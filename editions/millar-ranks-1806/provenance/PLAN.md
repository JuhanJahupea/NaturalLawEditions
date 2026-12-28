# Plan: Millar, *The Origin of the Distinction of Ranks* (4th ed., Edinburgh 1806)

Rank 34 of `docs/NLEC_PLAN.md`, series no. 21. Liberty Fund prints: John Millar, *The Origin of the Distinction of Ranks: or, An Inquiry into the Circumstances Which Give Rise to Influence and Authority in the Different Members of Society*, ed. Aaron Garrett (Indianapolis: Liberty Fund, 2006). One edition of the collection, `millar-ranks-1806`:

| Siglum | Text | Witness | Copy for QC |
|---|---|---|---|
| R06 | *The Origin of the Distinction of Ranks*, 4th ed., "corrected", with John Craig's Account of Millar | Edinburgh: William Blackwood; London: Longman, Hurst, Rees, & Orme, 1806 | archive.org `india.history.resource.15221` (Asiatic Society of Mumbai; djvu OCR; page links) and `origindistincti00craigoog` (a Google copy; djvu OCR) |
| R79 | the same, 3rd ed., "corrected and enlarged" | London: J. Murray, 1779 | ECCO film on archive.org `bim_eighteenth-century_the-origin-of-the-distin_millar-john_1779`; the reissue of 1781, `bim_eighteenth-century_the-origin-of-the-distin_millar-john_1781` (the same setting, line for line; a new title page) |
| O71 | *Observations concerning the Distinction of Ranks in Society*, 1st ed. | London: John Murray, 1771 | ECCO film `bim_eighteenth-century_observations-concerning-_millar-john_1771` (page links for the 1771 Preface); the Dublin edition of 1771, `bim_eighteenth-century_observations-concerning-_millar-john-professsor_1771` |

No ECCO-TCP text of any edition is listed in `work/tcp/TCP.csv`. The film of the second edition (London 1773, `bim_eighteenth-century_observations-concerning-_millar-john_1773`) was downloaded and not used.

## Step 0: the base (2026-12-22)

Editions: London 1771 (*Observations concerning the Distinction of Ranks in Society*); London 1773 (the second); London 1779 (the third, retitled, corrected and enlarged; reissued in 1781); Edinburgh 1806 (the fourth, after Millar's death in 1801, with John Craig's Account of his life and writings). Garrett prints 1806, says that its text is that of 1779 but for the Account, and takes in the 1806 errata. He gives the 1771 Preface in an appendix.

Options:

1. London 1771. The row of `docs/NLEC_PLAN.md` names "London 1771 or 1779". Not chosen: Millar revised and enlarged the book in 1779, and Liberty Fund prints 1806. The 1771 Preface is kept in an appendix, as Garrett gives it.
2. London 1779, Millar's last revision. Considered first. The QC finds 1806 and 1779 different in 310 places of Garrett's text: mostly spelling the 1806 printer made modern (superiour → superior 22 times, inferiour → inferior 7, emperour, houshold → household, cloathing → clothing, encrease → increase, connexion → connection, intitled → entitled), and a few words (woman and women, convenient and inconvenient, effected and affected, offended and offender, belong and belonged). Not chosen: restoring 1779 would make the edition a new transcription of 1779 from the film's OCR, with no keyed text to check it against. The 1779 page breaks would have to be placed by OCR as well.
3. Edinburgh 1806 in Garrett's text. Chosen. It is Liberty Fund's copy text. It adds Craig's Account. The XML marks the 1806 page breaks. Two scans of 1806 with OCR exist on archive.org, one with page images for the page links.

The cost of the choice: the spelling is the 1806 printer's, not Millar's. Since 1.1 the readings of 1779 are a variants layer, `changes-1779` (step 8). The list of 310 places in `work/millar_ranks/qc.json` (`r79`) was not used for it: it was built from OCR that lacked most note lines, and it holds OCR noise.

## Witnesses

- Base: Garrett's text in the Online Library of Liberty XML, title 287 (`Millar_1342.xml`), from `oll-resources.s3.us-east-2.amazonaws.com/oll3/store/titles/287/`, saved in `work/millar_ranks/oll/` with the PDF. The XML marks the 1806 page breaks, Millar's and Craig's notes (*, †, ‡), Garrett's numbered notes and his additions in double square brackets.
- Check texts: the djvu OCR of the two copies of 1806, of the 1779 and 1781 films and of the two 1771 films, in `work/millar_ranks/ia/`; page images of the Mumbai copy and the London 1771 film in `work/millar_ranks/img/`.
- Left out: Garrett's introduction, note on the text, acknowledgments, numbered notes (56), additions in double square brackets (245 cut from the notes; the English translations of the Latin and Greek among them), his note on the editions, his appendix of Millar's Lectures on Government, bibliography and index. Garrett's title page is replaced by the 1806 title page, read from the Mumbai copy (leaf 4).

## Units

- The title page (Tit), Craig's dedication to John Young (Ded), the contents (Cn, read from the Mumbai copy, pp. v–viii).
- Craig's Account of the Life and Writings of John Millar (Acc, pp. i–cxxxiv) and the Introduction (Int) by paragraph (Acc.12, Int.3).
- Chapters I–VI by section and paragraph (C1.1.5 is chapter I, section 1, paragraph 5).
- In an appendix, the Preface to the first edition (P71, London 1771, pp. i–xv) by paragraph.
- A paragraph under 300 characters joins the next. 581 units; 235 notes of Millar and Craig. 378 page breaks: 1806 throughout, London 1771 in the Preface.

## Step 1: extraction and QC (2026-12-22)

- `tools/transcription/mro_data.py` reads the XML. A page break of 1806 that falls inside a word moves before the word, and the line-end hyphen goes, but for a hyphen the text prints elsewhere (91 hyphens dropped, 1 kept: "self-command"). A break at the end of a unit moves to the start of the next (69). Each 1806 page is placed on its leaf of the Mumbai copy by matching words of the OCR (429 pages). Three leaves have no OCR text (pp. 289, 291, 292); their place follows from their neighbours and was checked on the images.
- The 1806 page breaks were checked against the Mumbai copy: 363 checked, 3 flagged, all three right on the image.
- Note marks: Garrett's marks (*, †, ‡ …) follow neither 1806 nor 1779. 1806 starts its marks again on each page, in the order of the anchors. Each note takes the mark of its place on the page of its anchor: 81 of 235 marks changed. Pages 36, 40, 41, 54 and liv were checked on the Mumbai copy. A unit that spans a page can hold two notes with the same mark.
- Garrett adds a period after Mr, Mrs, Dr and St. 1806 prints none but in "Mr. Mylne". The 257 periods he adds are taken away.
- The 1806 errata leaf (Mumbai leaf 444: xi, xxviii, xxxii, cxxxiv) is taken in by Garrett. His notes call it the errata of the third edition.
- Garrett corrects the 1806 misprints in silence ("logded", "beween", "vritue", "father" for "farther", "from" for "form", "beloged", "fatres" in the Caesar quotation). His corrections are kept. "Edinbugh" in the first paragraph of the Account stands in 1806 and in his text, and is kept.
- The 1771 Preface: Garrett gives its last paragraph as a note in brackets ("The final paragraph is identical with the final paragraph of the text of the fourth edition."). It is not identical: it differs from the last paragraph of the 1806 Introduction in about eight places. It is transcribed from the London film (leaves 15–18), with the page breaks xiii–xv.
- QC (`tools/transcription/mro_qc.py`): each unit and note is found in each witness by 5-grams and aligned word by word, long s folded. Mean share of the words of the text matched: 1806 Mumbai 0.967, 1806 Google 0.915, 1779 0.976, 1781 0.976 (the Ranks only, 422 units); the Preface: London 1771 0.297 (a poor OCR), Dublin 1771 0.982. 228 places where both copies of 1806 (for the Preface, both 1771 editions) agree against the text were listed and read: 115 word divisions, 113 words. 310 places where both 1779 films agree against the text and 1806 has the text's reading were listed and read: the 1806 changes above.
- A vocabulary screen (`tools/transcription/mro_slips.py`): words of the text in no witness's OCR and in no English edition of the collection; joined and split forms. 75 candidates, read.
- Slips of the XML corrected (FIX in `mro_data.py`) before the readings, 26: four spellings Garrett made modern where both copies of 1806 and both 1779 films print the period form ("dependance", "has born", "analagous", "occured"); 11 slips in the 1806 text ("rein d" → "rien d", "chap.= 56", "he= laid", "lib. 2].", "group" → "groupes", "vol-untary", "thir-teenth", "them-selves", "a-new", "dèterminê" → "déterminé", "τρισκαιδέκα ος" → "τρισκαιδέκατος", the tau ligature on Mumbai leaf 327); 11 slips in the 1771 Preface, read on the London film and found the same in the Dublin edition ("customs of a people", "blameable", "too apt", "gentle improvements", "acquisition of wealth", "this branch", "this early magistrate", "tranquillity", "endeavoured", a comma and a semicolon).
- Not checked: punctuation, beyond the places above. The OCR is too noisy for commas and semicolons.
- Three square brackets left in the notes (C1.1.5, C1.6.6, C1.6.8) are Millar's: the 1806 OCR has them.

## Step 2: build (2026-12-22)

- `tools/transcription/mro_edition.py` writes `edition.json` (12 divisions, 8 go-to patterns, page links to the Mumbai copy and, in the Preface, to the London 1771 film). `tools/convert_millar_ranks.py` writes `text.json`, the reuse tables and the catalogue entry.
- `node tools/check_edition.js millar-ranks-1806 work/millar_ranks/data.json` prints OK, before and after step 7. Screenshots of C1.1.5 (with the glosses), Acc.1, C4.1.7 and C1.1.44 in the viewer were looked at.

## Steps 3–5: sources, reuse, divergences (2026-12-22)

- `tools/transcription/mro_reuse.py`: the screen of `km_reuse.py` (content-word 4-grams) against every edition of the collection, the Latin of Cicero and Seneca and the French corpora. 178 candidates, read by Claude Opus. Kept 15 pairs, 19 rows, all with Millar's *Historical View of the English Government* (`millar-historical-view-1803`):
  - 12 passages of the Ranks that Millar repeats in the Historical View: the feudal incidents (C4.2.16, C4.2.19, C4.2.21, C4.2.22), the extent of the modern kingdoms (C4.1.17), the tribes withdrawn to their places of abode (C4.1.6), the judge and the friends of either party (C1.4.11), the independent proprietors (C4.2.23), the trades and professions (C5.2.3), the first union of the sexes (C1.1.6–8). The Historical View's builder kept the same 12 pairs from the other side.
  - 3 quotations of the Historical View in Craig's Account (Acc.107, Acc.113, Acc.126).
- Dropped: the titles of the Historical View; Millar's quotations of Tacitus, Caesar and Aristotle, which other editions of the collection also quote; short shared phrases; one coincidence with Kames's *Law Tracts*; French phrases and book titles.
- No divergence screen: the rows are Millar's own repetitions and Craig's quotations.

## Step 6: slips and glosses (2026-12-22)

- Slips: two readings of the whole text for word divisions and letters that leave a non-word (`SLIPS_PROMPT_MRO.md`), 15 batches of about 40,000 characters (`work/millar_ranks/slips/batch_NN.json`, from `mro_slips.py --batches`): first by Claude Sonnet (28 proposals), then by Claude Opus (25 proposals, most marked unsure). See step 7 for the checks.
- Glosses: `sys_gloss.py batches work/millar_ranks/gloss --ed millar-ranks-1806` finds 206 runs (202 Latin, 4 Greek). `tools/transcription/mro_gloss_prep.py` edits the batch: 41 runs dropped (book titles, French words taken for Latin, an English phrase), 108 joined to the run before, 21 quotations or terms set by hand where the finder cut them (the French phrase "maladie du pays" among them), 16 French quotations added. 65 runs (45 Latin, 17 French, 3 Greek) in one batch, read by a Claude Sonnet agent (`GLOSS_PROMPT_MRO.md`). 64 translated; 1 skipped (a book title, "Binckershook de jure occidendi liberos"). Merged with `sys_gloss.py merge work/millar_ranks/gloss 2026-12-22 --ed millar-ranks-1806` into `layers/glosses.json`: 44 Latin, 17 French, 3 Greek; 23 with a source the context names.

## Step 7: the slips checked, glosses merged (2026-12-22)

- Each of the 53 proposals was checked against the OCR of both copies of 1806 and of the 1779 film (`tools/transcription/mro_slipcheck.py`, `work/millar_ranks/slipcheck.json`) and, where the OCR was unclear or missing, against the Mumbai page image. A proposal is accepted only where 1806 prints the proposed reading.
- Accepted 7 (FIX in `mro_data.py`): the Greek of Herodotus "απικρεμασας" → "αποκρεμασας" (C1.1.21, leaf 175); "Trib, pleb." → "Trib. pleb." (C1.6.6, leaf 250); "pre- eminence" → "pre-eminence", a space after the hyphen (C3.1.19, leaf 299); "lib. l." → "lib. 1." (C6.2.5, leaf 400); "1." → "l." twice, the letter of *lex* (C6.3.10, leaf 413); "&ad;", an entity the XML leaves unresolved → "A. D." (C6.3.26, leaf 425). 33 corrections in all.
- Rejected 46: 1806 prints the reading of the text. In 12 of them 1779 has the proposed reading or near it, and 1806 has a misprint or a change, kept as 1806 prints it: "usuage" (Int.7), "irrationibus" for Tacitus's "irritationibus" (C1.1.5), "at the same it" without "time" (Int.2), "descripions" (C1.4.25), "whereever" (C2.1.16; 1806 "where-ever" broken at a line end, 1779 "wherever"), "honeurs" (C3.2.12), "several part" (C4.2.31), "effect" for "affect" (C1.1.20), "compano" (C1.2.4), "not convenient" for "not inconvenient" (C2.1.3), "in practice" for "in the practice" (C6.3.17), "Histoire general" (C3.2.14). The other 34 are readings 1806 prints where the proposal is not a reading of 1806: the French of Millar's sources ("destinction", "le chefs", "des ces", "disordre", "soutirent", "l'en venoit", "ni fi respectueux", "d'une voyage", "Nouveaux voyage", "le distinguer", "d'une autre village", "Esprit de Loix", "moeurs de sauvages"); references ("Genesis, chap. xxiv.", "ve. 32.", "Marculsi", "Potters'", "Parl. des France", "qui ont. servi", "d'une Philosophe", "chevalrie"); Craig's "Cheaulieu" and "hypothesis"; "priveleges"; "Whereever" (C5.3.9; 1806 "Where-ever" broken at a line end, 1779 "Where ever"); and English that reads as written ("met with", "And I will give", "conditio furtiva", "most especially", "as that of a master", "or in those parts", "of large territory", "his influence", "their obedience").
- `tools/transcription/mro_layers_check.py`, run after the merge: every gloss and every reuse row matches its text at its offsets (64 glosses, 19 rows; the seven corrections move no offset that a gloss or a row uses; `mro_reuse.py --write` was run again all the same). Three gloss notes made moot are edited: the Herodotus note no longer lists "απικρεμασας"; the notes on "Trib, pleb." and on "maladie du pays" as French are taken away.
- The Historical View's 17 rows that point to units of this edition were checked: every unit exists and holds the quoted passage. No unit was renumbered.

## Step 8: the 1779 layer and the note marks (2026-12-24 to 2026-12-28, version 1.1)

- A new collation, `tools/transcription/mro_r79.py` with the helpers of `tools/transcription/mil_collate.py`. Each unit and note of the Ranks (not the Account, the dedication or the 1771 Preface) is aligned word by word with the djvu OCR of the 1779 film and of its 1781 reissue (s and f one letter, accents dropped). The OCR marks many lines of the notes `<LINE x-struct="caption">`; the QC of step 1 read only `<LINE>` and so lacked them. With them, the share of words matched in 1779 is 0.981 in the text and 0.864 in the notes (0.937 and 0.757 before).
- A place is a candidate where a film differs from the text in one to three words. Candidates are sorted by rule (`mil_collate.classify`): long s, word division, figures, initials, OCR letter confusions and words that are no words are set aside; the rest are read. 441 candidates, 234 of them to read.
- Round 1 (2026-12-24): 239 places read on crops of the 1779 and 1781 lines by Claude Sonnet (`READ79_PROMPT_MRO.md`, `work/millar_ranks/r79/`). Round 2 (`r79n/`): 25 places new with the caption lines or flagged by the readers, read by Claude Sonnet with whole pages; Claude Opus checked 93 readings of round 1 (`CHECK79_PROMPT_MRO.md`): every reading that differs from the films' OCR, and 30 of the 158 that the OCR confirms. Round 3 (`r79n/round3/`): Claude Opus checked the 25 readings of round 2 and r509, left unsure: 23 right, 3 corrected (n407 is on leaf 343, not 344; n439 "ano-|ther"; r509 "inhabitante", a misprint 1779 and 1781 share, kept).
- The places set aside by rule were listed and scanned (`r79n/cands.json`, classes "no word", "letters", "unrelated", "note in the text", "cut short"). Nine that could hold a reading were read by Claude Opus on the 1779 images (`SELF` in `mro_r79.py`): seven do ("irritationibus", "ali hoc vires", "faeta", "pastorage", "Divitiis", "inferiour military", "in the practice"); n088 and n320 read as the text. "pudicitia" and "inter" (C1.1.5) are left: the type is broken on the film.
- `mro_r79.py write` writes `layers/changes-1779.json`: 179 items, 172 "changed after 1779", 5 "dropped after 1779" (struck through at their place), 2 "added after 1779". Where a candidate of two words and one of a word in it give the same change, the shorter item stands (6 joined). The command also marks `work/millar_ranks/data.json` with the items (spans v73 and d58, `mil_collate.mark_data`), as `hoc_variants.py` and `kames_collate.py` do, so that `check_edition.js` rebuilds the HTML with the layer; `convert_millar_ranks.py` reads the marks back and checks them against the layer. A reading is compared with the text by its letters: capitals, accents, punctuation and word division aside. Each item gives the 1779 page (from the running heads of the film, leaf minus 7) and links to the film. `tools/convert_millar_ranks.py` adds the layer to `edition.json`, as Vattel's `changes-1773`. The 12 places of step 7 where 1779 has the reading that the slips proposed are all in the layer.
- Note marks (14.4 of `docs/OPEN_PROBLEMS.md`): every mark was read on the Mumbai and Google copies of 1806 (`tools/transcription/mro_marks.py`, `MARKS_PROMPT_MRO.md`; Claude Sonnet, then Claude Opus for the 14 open marks and all notes of their pages). 232 marks are those of the rule. The three others print †: C2.2.10 (p. 134), C4.2.32 (p. 216), C6.3.10 (p. 266); the only anchored note of each of those pages is marked †, as the foot of the page begins with the end of a note carried over. `MARKS_READ` in `mro_data.py`. `mro_marks.py apply` finds no difference between the readings and `work/millar_ranks/data.json`. 11 units hold two notes with one mark, as 1806 prints them on two pages.
- Rebuilt by the build order below; `mro_layers_check.py`: every gloss and reuse row matches. Version 1.1.

## Build order

`mro_data.py work/millar_ranks` → `convert_millar_ranks.py work/millar_ranks/data.json` → `mro_reuse.py --write` → `mro_edition.py work/millar_ranks/data.json` → `convert_millar_ranks.py` again → for the glosses, `sys_gloss.py batches`, `mro_gloss_prep.py`, the reading, `sys_gloss.py merge`, then `mro_layers_check.py`. The 1779 layer: `python3 -I tools/transcription/mro_r79.py write` (from the readings in `work/millar_ranks/r79/`, `r79n/`), after `mro_data.py` and before `convert_millar_ranks.py`: it writes the layer and its marks in data.json. `mro_qc.py` and `mro_slips.py` read data.json as `mro_data.py` writes it, without the marks: run them before `mro_r79.py write`. Do not rerun `mro_r79.py cands` or `round2`: they rewrite the batches of the readings.

## Checklist

- [x] 0. Witness: base, Liberty Fund's copy text, the earlier editions
- [x] 1. Extraction from the XML; QC against the two copies of 1806, the 1779 films and the 1771 films
- [x] 2. Units, ids, title page and contents of 1806; the 1771 Preface completed
- [x] 3. Sources
- [x] 4. Reuse passes
- [x] 5. Divergences (none: no screen needed)
- [x] 6. Slips readings (two) and glosses
- [x] 7. Changelog, catalogue, checks, PR (the PR is the main session's)
- [x] 8. The 1779 layer (`changes-1779`) and the note marks read (1.1)
