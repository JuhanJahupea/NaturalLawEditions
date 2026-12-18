# Changelog: suarez-de-legibus-1612

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-18)

First version. Built by `tools/transcription/suarez_data.py LEG12` and `tools/convert_suarez_de_legibus_1612.py` (shared code in `tools/suarez_convert.py`).

- Base: the first edition (Coimbra: Diego Gomez de Loureyro, 1612), Boston College copy (archive.org tractatusdelegib00suar). The parts Liberty Fund prints (`provenance/PLAN.md`).
- Transcription: 304 pages read from quarter-page images by Claude Sonnet; Claude Opus read 45 of them again (the pages with the most suspect words) and made 319 corrections and replaced 25 margins (`texts/suarez-de-legibus-1612/README.md`).
- Units: the title page (Tit), the dedication (Ded.1, one paragraph in the print), the Prooemium (Pro.1–7), the introductions of Books I, II, III and VII (I.0.n ...), and the numbered paragraphs (I.1.1 ... VII.20.n). 812 units, median 1,354 characters, longest 8,225 (the dedication). The text of omitted chapters on the pages where a kept chapter begins or ends is left out.
- Renumbered §§ (43 units): I.5.24 (printed 34); I.9.9–20 (8 and 10 printed twice); II.6.14–24 (printed 4–9, 11–15); II.15.6 (printed 7); VII.8.13–15 (printed 14, 15, 51); VII.16.8–15 (7 printed twice); VII.18.22–24 (printed 23–25; 25 printed twice). Unnumbered paragraphs given the missing number: II.5.6, VII.3.4, VII.8.2–3. The first § of VII.8 was transcribed "11"; the print has "1.".
- Pages 779, 786 and 806 are printed "77", "86" and "804"; the edition gives the true numbers.
- Reading text: long s as s; line-end hyphens joined; a word the print breaks at a line end without a hyphen is joined where the whole is a word of the three transcriptions and a part is not, or where both parts are words, the whole occurs three times and the two never stand side by side within a line (1,413 joins); a space after commas, colons and semicolons; tildes, accents, ligatures, e caudata, q́ and "q;" as printed.
- The §§ of a chapter are numbered in order, as Carnegie numbers them ("The Latin text incorrectly has '34'"). Where the print's number differs, or the print leaves the paragraph unnumbered, the unit's margin opens with "[printed § n]" or "[printed without number]".
- English layer: not yet. It waits for the Online Library of Liberty PDF of *Selections from Three Works* (OLL answers 403 to this session).
