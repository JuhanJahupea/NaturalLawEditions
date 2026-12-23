# Changelog: pufendorf-einleitung-1682

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/pei_data.py`, `tools/transcription/pei_edition.py`, `tools/convert_pufendorf_einleitung_1682.py`, `tools/transcription/pei_en.py` and `tools/transcription/pei_gloss.py`.

- Base: the first edition (Frankfurt am Main: Friedrich Knoch, 1682). The 1684 issue, "verbessert", is page for page with it; no revision was found (`provenance/PLAN.md`).
- Text: the Deutsches Textarchiv's double-keyed transcription of the SLUB Dresden copy (CC BY-SA 4.0), read again against the images of the same copy. Claude Sonnet listed the differences on 932 pages; Claude Opus decided each of them on the image. 226 corrections, the side notes of 137 pages, and one correction by hand (`texts/pufendorf-einleitung-1682/README.md`).
- Reading text: long s as s; line-end hyphens joined, a hyphen before a capital kept; no space before a comma, colon, semicolon, question or exclamation mark or before a virgule; spelling, umlauts, tildes and "ꝛc." as printed.
- Units: the title page (Tit), Knoch's dedication (Ded), the Vorrede (Vorr), the 248 §§ of chapters I–XII (C.1.1 … C.12.41), the Register (Reg, one entry a paragraph) and the Errata (Err, not applied). 253 units. Side notes (600) stand as the margin text of their §. Three §§ are numbered wrong in the print (C.2.12, C.8.17, C.12.16); the text keeps the print.
- Page links: every page opens the DTA's image of the same page.
- English layer: Jodocus Crull's translation (London 1695) in Michael J. Seidler's text (Liberty Fund, 2013), 250 units, with Crull's shoulder notes and marginal dates and the page breaks of 1695. Sentence alignment by machine. Crull's dedication and his chapter XIII (Sweden) have no German counterpart and are left out.
- Reuse: none. The screen (`tools/transcription/pei_reuse.py`) found one candidate, two names in a side note that Grotius also names; dropped.
- Divergences: not applicable to this history.
- Incoming links: none.
- Glosses: English for 93 Latin, French and Portuguese phrases the print sets in roman type (70 Latin, 22 French, 1 Portuguese), found from the DTA's marking of roman type and translated by Claude Sonnet. Names, place lists and German loanwords are left out. Three notes corrected by Claude Opus.
