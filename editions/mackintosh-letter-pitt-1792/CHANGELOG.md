# Changelog: mackintosh-letter-pitt-1792

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/mvg_data.py`, `mvg_edition.py` and `tools/convert_mackintosh.py`.

- Base: the pamphlet, London 1792, in Donald Winch's text as Liberty Fund prints it (2006), from the Online Library of Liberty XML (title 1665). His introduction, notes, square brackets and index are left out. One of four editions of the volume (`editions/mackintosh-vindiciae-1791/provenance/PLAN.md`).
- Pages: the pamphlet's, placed on the leaves of the ECCO film (archive.org `bim_eighteenth-century_a-letter-to-the-right-ho_mackintosh-james-sir_1792`), the one copy found.
- QC: the text against the OCR of the film, word by word (`tools/transcription/mvg_qc.py`). Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus), each proposal checked on the page images. 8 corrections. Winch's "[…]" at the breaks of the appendix are left out: the print has a space or a rule there. The two columns of appendix No. IX are given one after the other.
- Units: the title page, the advertisement, the letter, the appendix (Nos. I to IX and the extracts from Pitt's speech of 30 April 1792), by paragraph. A paragraph under 300 characters joins the next. 69 units; 5 notes.
- Reuse (`tools/transcription/mvg_reuse.py`): 10 candidates read; 6 kept. Locke's Second Treatise (1690) 5, the Vindiciae Gallicae 1.
- Glosses: 3 English translations of the Latin (Claude Sonnet).
