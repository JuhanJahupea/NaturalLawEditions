# Changelog: kames-law-tracts-1792

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.3 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 2 rows labelled citation, in 2 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: the Codex 1; the Digest 1.
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.

## 1.2 (2026-12-30)

- Text: "landrent" (T14.23) becomes "land-rent". 1792 divides the word at a line end. 1758 (the keyed text) and 1761 print "land rent" in mid-line; Claude Opus read 1761 on the page image. 1792 prints "land-rent" in mid-line in T14.21 and T14.24, so the hyphen is taken, as for "admiral-court" (LINE_END in `klt_data.py`). The one collation item of T14.23 (c58.2114) stands before the word. No gloss, reuse row or pass stands on T14.23.
- Variants layer: the collation is now run by `tools/transcription/kames_readings.py klt`, with `kames_collate.build` wrapped. `kames_collate.py` reads no word for a standalone "&" of the keyed text. So where 1758 has "&" and 1792 "and" or "et", the collation listed the word as added. These 16 items are set aside after the numbering: c58.0058, c58.0059, c58.0076, c58.0078, c58.0193, c58.0195, c58.0196, c58.0312, c58.0313, c58.0592, c58.0913, c58.1205, c58.1829, c58.2138, c58.2139, c58.2141. Their ids are left unused; the other ids stay. At c58.0418 the words of 1758 now have the "&" ("dei; & multos"). 2181 items.
- Sample of the collation: Claude Opus read 50 items on the page images of 1758 (the ECCO film); three were read in a second round on the whole page. At 48 the print reads as the keyed text. At 2 (4%) the item was wrong, both by the "&": c58.0196 (an "et" of 1792 listed as added) and c58.0418 (the "&" missing from the words of 1758). Both are right now: error 0 of 50.
- Third readings of 1761: Claude Sonnet and Claude Opus read the 14 places where the OCR of 1761 read words of neither 1758 nor 1792. At none is there a difference of words: the OCR misread the print (at one place, a note mark "†"). No date changes.
- Page 318 (leaf 335 of the 1792 film), placed between its neighbours, was read on the image by Claude Opus: the head reads "318 LAW-TRACTS.". The link stands.
- Not compared: 1776 (no scan). The 442 items the OCR of 1761 does not decide were not read.
- No unit id is retired.

## 1.1 (2026-12-24)

- Variants layer: a collation of the keyed text of 1758 (ECCO-TCP K057665.001-.002) with 1792, unit by unit (`tools/transcription/kames_collate.py klt`). 2197 items, c58.0001 to c58.2197, beside Harris's 55: 1435 changed, 619 dropped, 109 added, 15 notes added, 19 notes dropped. 12 are not placed: passages of more than 40 words, listed under their unit. Each is dated by the OCR of 1761 (the Boston copy): 91 in 1761, 1664 after 1761 (1761 reads as 1758), 442 after 1758 (the OCR does not decide). The items name the page of 1758 and link its leaf on the ECCO film. Not listed: differences of spelling or word division only (441), and 60 places inside a passage that one of Harris's notes reports.
- Text: four compounds that 1792 divides at a line end take the form that 1758 and 1761 print in mid-line: "with-held" (T6.2), "birthright" (T6.6), "new-comers" (T3.11), "land-rent" (T14.24). "market-cross", "jury-trial", "paterfamilias" and "admiral-court" stay as Harris prints them (`provenance/PLAN.md`, step 8).
- No unit id is retired.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/klt_data.py`, `klt_edition.py` and `tools/convert_kames_tracts.py`.

- Base: Edinburgh 1792, the fourth edition, in James A. Harris's text as Liberty Fund prints it (2019), from the Online Library of Liberty XML (title 2793). His introduction, explanatory notes, additions in double square brackets, glossary, bibliography and index are left out. Kames's notes are kept.
- Page breaks: the 1792 pages Harris marks, each linked to its leaf of the ECCO film on archive.org. In the titles of the appendix and in one note of Tract VIII, Harris gives the page numbers of his own edition; the 1792 page numbers are restored (12 places).
- QC: the text and notes against the 1792 OCR (ECCO film), the 1761 OCR (Boston copy) and the 1758 keyed text (ECCO-TCP), word by word (`tools/transcription/klt_qc.py`). Places where the 1792 OCR agrees with 1761 or 1758 against the XML were read, some in the page images. A screen for joined and unknown words (`klt_slips.py`). Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus): 69 proposals, each read in the 1792 film; 15 accepted. 126 slips of the XML corrected, and 2 in Harris's notes that quote the earlier editions (`provenance/PLAN.md`). Slips of 1792 itself stay, such as "pefidious", "inquity" and "Henry IV." for Henry VI.
- Units: the title page, the preface, Tracts I–XIV and the eleven Numbers of the Appendix. A paragraph under 300 characters joins the next. 486 units; 362 notes.
- Variants layer `editions`: Harris's notes on the readings of 1758, 1761 and 1776, 55 items. 54 are placed on the 1792 words they concern; 17 give the older words in the text; 5 concern a whole note of Kames.
- Reuse (`tools/transcription/klt_reuse.py`): 90 candidates read; 15 kept. Justinian's Digest 7 and Code 3; Tacitus's *Germania* 3; Caesar's *Gallic War* 1; Cicero's *De oratore* 1.
- Glosses: 212 English translations of the Latin (211) and French (1) in the text and the notes (Claude Sonnet). The passages were found by script (`tools/transcription/klt_gloss.py`) with 38 added by hand, and placed on the corrected text by `klt_glossfix.py`.
- No divergences and no English layer: the text is English.
