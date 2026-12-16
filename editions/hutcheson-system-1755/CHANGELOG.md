# Changelog: hutcheson-system-1755

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-16)

First version. Built by `tools/transcription/sys_data.py` and `tools/convert_hutcheson_system_1755.py`.

- Base: Glasgow: R. and A. Foulis, 1755, two volumes, in the text of Knud Haakonssen and Christian Maurer (Liberty Fund, 2025), from the Liberty Fund PDF (`provenance/PLAN.md`).
- Text: the PDF text without the editors' notes, calls and bracketed additions. Checked against the 1755 OCR (archive.org): 93.2% of 186,279 words match. The PDF text has no italics.
- Units: the dedication (Ded), Leechman's preface by paragraph (Pref.1–32), the subscribers (Subs), Books I–III by chapter and section (II.4.3). 384 units. Hutcheson's marginal titles are a field of the unit; his notes stay as notes.
- Manuscript layer (`layers/manuscript.json`): 235 readings of Glasgow University Library MS Gen. 110 as the editors report them: added 121, replaced 74, deleted 20, other 20.
- Page links open the 1755 scan on archive.org at the same page.
