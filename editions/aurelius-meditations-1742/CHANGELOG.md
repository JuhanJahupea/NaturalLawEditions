# Changelog: aurelius-meditations-1742

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/mam_data.py`, `mam_edition.py`, `mam_gloss.py` and `tools/convert_aurelius.py`.

- Base: Glasgow 1742, the first edition of Hutcheson and Moor's translation, in James Moore and Michael Silverthorne's text as Liberty Fund prints it (2008), from the Online Library of Liberty XML (title 2133). Their introduction, notes and endnote calls are left out. The translators' notes are kept, marked as the editors mark them.
- Pages: the 1742 page numbers the XML marks, each linked to its leaf of the 1742 film on archive.org (311 pages, 259 page breaks).
- Errata: errata 1–3 are in the text, as the editors print them: two corrections and a note on IX.37 that 1742 prints only in the errata. The instruction of erratum 4, which the editors put into the note to X.8, is left out. The errata leaf is a unit.
- QC: the text against the OCR of the films of 1742, 1749 and 1752, word by word (`tools/transcription/mam_qc.py`). The places where the 1742 film reads otherwise were read on the page images. Two readings of the whole text for slips (Claude Sonnet, then Claude Opus), each proposal read on the 1742 page image. 32 corrections: 12 slips of the XML and 20 spellings of 1742 the XML modernizes. 5 spaces left where a note call stood after an opening quotation mark or before a question mark are dropped (`provenance/PLAN.md`).
- Units: the title page; the life of the emperor by paragraph; Books I–XII by the translators' articles (IV.12); the errata; Gataker's Maxims of the Stoics and Apology by paragraph; the printer's advertisement, read from the film. 552 units; 337 notes.
- Reuse (`tools/transcription/mam_reuse.py`): 26 candidates read; 1 kept: Cicero, *De officiis* 1.102, in the note to VII.24.
- Glosses: 15 English translations of the Latin and Greek in the notes (Claude Sonnet).
- No divergences and no English layer: the text is English.
