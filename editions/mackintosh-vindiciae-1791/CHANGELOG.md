# Changelog: mackintosh-vindiciae-1791

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/mvg_data.py`, `mvg_edition.py` and `tools/convert_mackintosh.py`.

- Base: London 1791, the third edition, "with additions" (August 1791), in Donald Winch's text as Liberty Fund prints it (2006), from the Online Library of Liberty XML (title 1665). His introduction, notes, square brackets, chronologies and index are left out. Mackintosh's notes are kept. One of four editions of the volume (`provenance/PLAN.md`).
- Pages: the third edition's, placed on the leaves of the ECCO film (archive.org `bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791_0`). The print's \*203 to \*205 and its numbers after them are kept; Winch numbers straight on.
- QC: the text against the OCR of two copies of the third edition (the film and the Osmania University copy), word by word (`tools/transcription/mvg_qc.py`). Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus), each proposal checked against both copies. 44 corrections: 30 references to Burke's *Reflections* given as the print gives them (Winch turns them into references to his own Burke), 14 slips of the XML. The print's own misprints are kept. One note of the print added. "Neckar" as the print spells it.
- Units: the title page, the two advertisements, the introduction, Sections I to VI, by paragraph. A paragraph under 300 characters joins the next. 218 units; 117 notes.
- Reuse (`tools/transcription/mvg_reuse.py`): 78 candidates read; 37 kept. Burke's *Reflections* (1790) 34, Price's *Discourse on the Love of our Country* 2, the Letter to Pitt 1.
- Glosses: 52 English translations of the Latin (27) and French (25) (Claude Sonnet).
