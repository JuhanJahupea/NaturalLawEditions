# Changelog: suarez-defensio-fidei-1613

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-18)

First version. Built by `tools/transcription/suarez_data.py DFI13` and `tools/convert_suarez_defensio_fidei_1613.py` (shared code in `tools/suarez_convert.py`).

- Base: the first edition (Coimbra: Diego Gomez de Loureyro, 1613), Boston College copy (archive.org defensiofideicat00suar). The parts Liberty Fund prints: Book III, chapters 5 and 23; Book VI, chapter 4 (`provenance/PLAN.md`).
- Transcription: 40 pages read by Claude Sonnet; Claude Opus read 19 again and made 136 corrections and replaced 10 margins (`texts/suarez-defensio-fidei-1613/README.md`).
- Units: the title page (Tit), the dedication (Ded.1–2), and the numbered paragraphs (III.5.1 ... VI.4.n). 70 units, median 1,567 characters, longest 2,470.
- III.5: the print has no § 14. Carnegie's § 13 begins at "Quę omnia rectê confirmant", an unnumbered paragraph inside the print's § 12: it is III.5.13, and the print's 13 is III.5.14. From 15 on the numbers agree.
- Page 338 is printed "344"; the edition gives the true number.
- Reading text: long s as s; line-end hyphens joined; a word the print breaks at a line end without a hyphen is joined where the whole is a word of the three transcriptions and a part is not, or where both parts are words, the whole occurs three times and the two never stand side by side within a line (265 joins); a space after commas, colons and semicolons; tildes, accents, ligatures, e caudata, q́ and "q;" as printed.
- The §§ of a chapter are numbered in order, as Carnegie numbers them ("The Latin text incorrectly has '34'"). Where the print's number differs, or the print leaves the paragraph unnumbered, the unit's margin opens with "[printed § n]" or "[printed without number]".
- English layer: not yet. It waits for the Online Library of Liberty PDF of *Selections from Three Works* (OLL answers 403 to this session).
