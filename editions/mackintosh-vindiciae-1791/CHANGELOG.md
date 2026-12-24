# Changelog: mackintosh-vindiciae-1791

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-24)

Built by `tools/transcription/mvg_data.py`, `mvg_edition.py`, `mvg_reuse.py` and `tools/convert_mackintosh.py`.

- The French: 41 places (the French quotations, titles and references of the text and the notes) read letter by letter on the page images of both copies of the third edition (`tools/transcription/mvg_fr_crops.py`), first by Claude Sonnet, then by Claude Opus where the first reading differs from the text or read one copy only (11). 6 corrections: "cœurs" and "Assemblée Nationale, 31 Aout" (S1.22 note), "salaries" without an accent (S1.45 note), no closing quotation mark after "ERREURS!" (S3.4 note), "M. M. d’Orleans" (S3.16), "ex parte, See" (S3.17). The rest reads as the text, the print's accents and misprints with it ("tous le sentiments", "pours"). Corrections now 50.
- Not shown: the note call after "Mirabeau" (S3.20; the edition does not mark note calls), and the paragraph that begins "Il en est d’autres" inside the note to S6.8 (a note is one paragraph in the format).
- Reuse: the two rows of Price's *Discourse on the Love of our Country* are set on the first edition (London 1789, p. 34), their words read on the page image of the ECCO film by Claude Opus. The table is `price-love-of-country-1789`; it replaces `price-love-of-country-1790`, the Boston reprint.
- Glosses: two glosses (S1.22, S1.45) follow the corrected words.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/mvg_data.py`, `mvg_edition.py` and `tools/convert_mackintosh.py`.

- Base: London 1791, the third edition, "with additions" (August 1791), in Donald Winch's text as Liberty Fund prints it (2006), from the Online Library of Liberty XML (title 1665). His introduction, notes, square brackets, chronologies and index are left out. Mackintosh's notes are kept. One of four editions of the volume (`provenance/PLAN.md`).
- Pages: the third edition's, placed on the leaves of the ECCO film (archive.org `bim_eighteenth-century_vindici-gallic-defenc_mackintosh-james-sir_1791_0`). The print's \*203 to \*205 and its numbers after them are kept; Winch numbers straight on.
- QC: the text against the OCR of two copies of the third edition (the film and the Osmania University copy), word by word (`tools/transcription/mvg_qc.py`). Two readings of the whole text for slips of the XML (Claude Sonnet, then Claude Opus), each proposal checked against both copies. 44 corrections: 30 references to Burke's *Reflections* given as the print gives them (Winch turns them into references to his own Burke), 14 slips of the XML. The print's own misprints are kept. One note of the print added. "Neckar" as the print spells it.
- Units: the title page, the two advertisements, the introduction, Sections I to VI, by paragraph. A paragraph under 300 characters joins the next. 218 units; 117 notes.
- Reuse (`tools/transcription/mvg_reuse.py`): 78 candidates read; 37 kept. Burke's *Reflections* (1790) 34, Price's *Discourse on the Love of our Country* 2, the Letter to Pitt 1.
- Glosses: 52 English translations of the Latin (27) and French (25) (Claude Sonnet).
