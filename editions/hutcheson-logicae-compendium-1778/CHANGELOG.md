# Changelog: hutcheson-logicae-compendium-1778

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-20)

First version. Built by `tools/transcription/hutlat_data.py` and `tools/convert_hutcheson_latin.py`.

- Base: the Glasgow reprint of 1778 (Andrew Foulis), ECCO film (archive.org bim_eighteenth-century_logicae-compendium-prae_hutcheson-francis_1778). Liberty Fund translates the first edition (Glasgow 1756); no copy of 1756 is open to this collection (`provenance/PLAN.md` of the *Synopsis metaphysicae* edition).
- Transcription: 109 pages read from the images by Claude Sonnet; Claude Opus read all of them again and made 66 corrections (`texts/hutcheson-logicae-compendium-1778/README.md`). 3 marks of doubt remain, under dark patches of the film.
- Reading text: long s as s; line-end hyphens joined; the quotation marks at the line starts of a quotation dropped; no space before a comma, colon, semicolon, question or exclamation mark. The two-column passages are read left column, then right.
- Units: the title page (Tit); the dissertation *De philosophiae origine* by sect (D.0 … D.8); the Prolegomena (Prol); the chapters of Parts I–III (I.1 … III.8; Part I has no chapter IV, so there is no I.4); the three chapters of the Appendix (App.1 … App.3). 37 units. An untitled chapter is named by its first words.
- English layer: Silverthorne's translation (Liberty Fund 2006), from the Online Library of Liberty XML, aligned by sentence to the 37 units (607 sentences). Liberty Fund's chapter 4 of Part I stands in I.3. The editors' notes and their amendments from the manuscript of 1746–49 are left out.
- Reuse: 1 row, read by hand (`tools/transcription/hutlat_shared.py`, `hutlat_merge.py`): the Cassian maxim "cui bono" (App.1), as Cicero gives it. Left out: 3 runs of four shared words.
- Divergences: none. No text of the collection treats logic.
- Incoming links: none. No text of the collection cites the *Logicae compendium*.
- Glosses: English for 18 Greek passages.
