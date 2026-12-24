# Changelog: kames-law-tracts-1792

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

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
