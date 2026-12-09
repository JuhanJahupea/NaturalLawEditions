# Changelog: heineccius-elementa-1738

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-09)

First version. Built by `tools/transcription/hei38_data.py` and `tools/convert_heineccius_elementa_1738.py`.

- Base: Halle: Orphanotropheum 1738, the first edition, the text Turnbull translated in 1741; the Getty Research Institute copy (Internet Archive scan, archive.org gottlheineccii00hein). Pp. 190–191, missing from it, come from the Naples copy (Google scan, archive.org bub_gb_QeiUgZDCT_4C). Later Halle editions and the *Opera* were the other candidates (`provenance/PLAN.md`).
- Transcription: 610 scans read from the images by Claude Sonnet; Claude Opus read 338 pages again against the images and made 1,044 corrections (`texts/heineccius-elementa-1738/README.md`).
- Units: the dedication (Ded); the preface as one unit (Praef.1; the print has no paragraph indents); Libri I–II by § (I.104 = Liber I, § 104; the §§ run through each book): 417 and 231 §§, in 15 and 10 chapters. The § number of the id is the § by place in its book, as in the English of 1741. 241 §§ print another numeral; the numeral stays at the head of the text (the list: `texts/heineccius-elementa-1738/README.md`).
- The marginal summaries stand as the margin of their § (648). Notes of a §: Heineccius's notes (532, mark *).
- Each page carries its scan; the page links open it on archive.org. A unit lists every page its text or its notes reach.
- English: *A Methodical System of Universal Law* (London 1741), George Turnbull's translation, edited by Thomas Ahnert and Peter Schröder (Liberty Fund, 2008), aligned by sentence within each § (648 units, 1,224 groups, 804 one to one). The dedication and the preface have no English: Turnbull's are his own. Turnbull's notes, remarks, supplements and discourse and the editors' apparatus are left out.
- Not yet: reuse tables, divergences, translation flags, glosses.
