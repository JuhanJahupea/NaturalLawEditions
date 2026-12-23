# Changelog: kames-equity-1778

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/keq_data.py`, `keq_variants.py`, `keq_edition.py` and `tools/convert_kames_equity.py`.

- Base: Edinburgh 1778, the third edition, Kames's last revision, in Michael Lobban's text as Liberty Fund prints it (2014), from the Online Library of Liberty XML (title 2644). The Preliminary Discourse and the Notandum Bene of the second edition (1767) come first, with the 1767 pages; the contents of 1760 and 1767 come last. Lobban's introduction, notes, square brackets, essay, glossary, bibliography and index are left out. Kames's notes are kept.
- Pages: the 1778 pages Lobban marks, placed on the leaves of the ECCO films on archive.org and linked to them; the 1767 pages of the Discourse, found by OCR on the 1767 film. 793 page breaks.
- QC: the text against two OCRs of the 1778 films (archive.org's and Tesseract's), the keyed text of 1767 (ECCO-TCP) and the OCR of the reprint of 1825, word by word (`tools/transcription/keq_qc.py`). Lobban's text follows a later printing in many small places. Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus), each proposal checked in the 1778 films. 129 readings and 46 spellings of the 1778 print are restored, the words the XML drops from Ulpian's quotation of Labeo (I.1.1 §5) among them (`provenance/PLAN.md`).
- Units: the Discourse by chapter and paragraph; the letter to Lord Mansfield, the two prefaces, the contents, the explanation of Scotch law terms, the Introduction; Book I (two parts), Book II and Book III by chapter, section or article, and paragraph; the principles founded on in the work. A paragraph under 300 characters joins the next. 751 units; 506 notes.
- Variants layer `editions`: Lobban's notes on the readings of 1760 and 1767 and the 36 extracts of his appendix. 90 items, 78 placed. The extracts of 1767 link to the 1767 film.
- Reuse (`tools/transcription/keq_reuse.py`): 667 candidates read; 260 rows kept from 167. Justinian's Digest 37, Code 1, Institutes 3, each cited in Kames's note. Kames's Sketches of the History of Man 188: the Discourse of 1767 is the first form of Book III, Sketch II. Kames's Essays 14, Elements of Criticism 12, Historical Law-Tracts 5.
- Glosses: 410 English translations of the Latin in the text and the notes (Claude Sonnet).
- No divergences and no English layer: the text is English.
