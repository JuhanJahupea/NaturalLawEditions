# Changelog: turnbull-observations-1742

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/tob_data.py`, `tools/transcription/tob_edition.py`, `tools/transcription/tob_reuse.py`, `tools/transcription/tob_gloss_merge.py` and `tools/convert_turnbull_obs.py`.

- Base: London 1742, the only edition, in Terrence O. Moore, Jr.'s text as Liberty Fund prints it (2003), from the Online Library of Liberty XML (title 892). Moore takes in the errata. His introduction, notes, bracketed additions, bibliography and index are left out. Turnbull's notes are kept.
- Quotation marks: Moore supplies the marks Turnbull left open. The XML does not mark them, and they stay. A sample read on the film found 8 of 29 marks to be Moore's.
- Pages: the 1742 page breaks are placed from the OCR of the ECCO film and read on its images where unsure. An opening quotation mark stands after the page break, on the new page. The contents carry the 1742 page numbers, read on the film. Page links go to the film on archive.org.
- QC: the text against the OCR of the film, word by word (`tools/transcription/tob_qc.py`): 0.924 of the words match. 224 places where the OCR reads other words were read on the images. Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus): 88 proposals, each read on the film; 23 corrected, and one met by moving a page break. 52 places restored from the print in all: the title page, the half-titles and the heads of the contents as 1742 sets them, "country speech" (Moore's "country[’s]"), "run" (Moore's "runs"), "and enjoined the same tasks", 15 compounds the XML splits after the hyphen ("self-denial", "well-bred"), 9 words split or misread ("dangers", "shamefacedness", "benignest", "Burmannus", "Sectani", "Theages"), and two Greek phrases (`provenance/PLAN.md`).
- Units: the title page (Tit), the dedication (Ded), the contents (Cn), the three half-titles (HT1–HT3); the Introduction (Int); Part I (P1) and Part II (P2), by paragraph; Part III, An Essay on Liberal Education, by chapter and paragraph (P3.1–P3.5); the Conclusion (Concl). A paragraph under 300 characters joins the next. The reference under a quotation of verse ("HOR. Art. Poet. l. 312.") stays with the verse. 402 units; 75 notes.
- Reuse (`tools/transcription/tob_reuse.py`): shared wording against every edition of the collection and the Latin of Cicero and Seneca; 78 candidates read. Cicero 8 rows, Seneca 1, Turnbull's *Christian Philosophy* 6, his *Treatise on Ancient Painting* 15. Quotations both texts take from a common source are left out.
- Glosses: 75 English translations of the Latin (65) and Greek (10) in the text and the notes (Claude Sonnet). Two are set by hand where a correction changed the passage ("τα ουκ εφ ημιν" in Part II, paragraph 6; "Sectani" in Part III, chapter I).
- No divergences and no English layer: the text is English.
