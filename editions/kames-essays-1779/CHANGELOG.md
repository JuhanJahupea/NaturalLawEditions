# Changelog: kames-essays-1779

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.3 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 3 rows labelled citation, in 3 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Kames, *Elements of Criticism* (1785) 3 (a new table).
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.
- New source families in `edition.json`: Kames, Elements of Criticism (K).

## 1.2 (2026-12-30)

- Variants layer: the collation is now run by `tools/transcription/kames_readings.py km`, with `kames_collate.build` wrapped. The changes come after the numbering, so the ids stay.
- Third readings of 1758: Claude Sonnet and Claude Opus read on the page images the 38 places where the OCR of 1758 read words of neither 1751 nor 1779. At 20 there is no difference of words: the OCR misread the print, or its words were set against other words of the page. At the other 18, 1758 has its own words.
  - 10 items give them in content, with the page of 1758. 7 of these are dated anew, "in 1779": c51.0237, c51.0454, c51.1253 and c51.1755, c51.2080 (from "in 1758"); c51.1190 and c51.1535 (from "after 1751"). c51.1790, c51.1958 and c51.1322 keep their date.
  - 4 new items, c51.t01 to c51.t04, type "1758 only": a word of 1758 where 1751 and 1779 agree ("cases" for "instances", "example" for "instance", "he" for "we", "have" for "has"). Each links its page of 1758.
  - Dates now: 897 in 1758, 982 in 1779, 359 after 1751. 2242 items.
- Sample of the collation: Claude Opus read 50 items on the page images of 1751 (the ECCO film); six were read in a second round on the whole page. At all 50 the print reads as the keyed text: error 0 of 50.
- The layer's link label is now "page of the earlier print": the items c51.t link a page of 1758.
- Not compared: 1758 with 1779 in the 135 units that 1751 lacks (28798 words). The 359 items the OCR of 1758 does not decide were not read.
- The text does not change. No unit id is retired.

## 1.1 (2026-12-24)

- Variants layer: a collation of the keyed text of 1751 (ECCO-TCP K059833.000) with 1779, unit by unit (`tools/transcription/kames_collate.py km`). 2238 items, c51.0001 to c51.2238, beside Moran's 23: 1450 changed, 485 dropped, 246 added, 47 notes added, 10 notes dropped. Each is dated by the OCR of 1758 (the ECCO film): 902 in 1758, 975 in 1779 (1758 reads as 1751), 361 after 1751 (the OCR does not decide). 157 are not placed: 124 stand inside a paragraph that one of Moran's notes marks and are listed under their unit; the others are passages of more than 40 words. 135 units of 1779 were not found in 1751; each is one item, added. Not listed: differences of spelling or word division only (133).
- The text does not change. No unit id is retired.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/km_data.py`, `km_variants.py`, `km_edition.py` and `tools/convert_kames.py`.

- Base: Edinburgh 1779, the third edition, Kames's last revision, in Mary Catherine Moran's text as Liberty Fund prints it (2005), from the Online Library of Liberty XML (title 1352). Her introduction, notes, square brackets, bibliography and index are left out. Kames's notes are kept.
- No scan of 1779 was found. The XML has no page numbers, so the edition has no page breaks and no page links.
- QC: the text against 1751 (ECCO-TCP keyed text) and 1758 (OCR of the ECCO film), word by word (`tools/transcription/km_qc.py`). 306 places where both agree against the text were read: Kames's revisions. Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus), each proposal checked against 1751 and 1758. 90 slips corrected (`provenance/PLAN.md`). The title page reads "Corrected and Improved", as the edition's title does; the XML has "Approved".
- Units: the title page, the two prefaces and the contents; Part I, Essays I–IV and the Appendix; Part II, Essays I–VIII. Part I Essay II by chapter, Part II Essays II and VIII by section. A paragraph under 300 characters joins the next. 394 units; 77 notes.
- Variants layer `editions`: Moran's appendix of significant readings of 1751 and 1758, 23 notes on their place in the text, her sigla given as years, her quotations of the earlier text kept.
- Reuse (`tools/transcription/km_reuse.py`): 30 candidates read; 5 kept. Cicero 3 (*De fato* 13 and 28, *De natura deorum* 1.84); Hutcheson's *Inquiry* 2 (the definitions of moral goodness and of obligation Kames quotes).
- Glosses: 17 English translations of the Latin (Claude Sonnet).
- No divergences and no English layer: the text is English.
