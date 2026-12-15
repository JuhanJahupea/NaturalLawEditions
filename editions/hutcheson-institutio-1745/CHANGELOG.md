# Changelog: hutcheson-institutio-1745

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-15)

First version. Built by `tools/transcription/hut_data.py` and `tools/convert_hutcheson_institutio_1745.py`.

- Base: the second edition, Glasgow: Robert Foulis, 1745, in Luigi Turco's text (Liberty Fund, 2007), from the OLL PDF (title 2059). No scan of 1745 was found; the first edition (1742) survives as a layer (`provenance/PLAN.md`).
- Text: the PDF text. Greek it lost restored in 49 places, 45 of them read on the Dublin reprint of 1787 (`provenance/greek.json`). 54 corrections against the 1787 OCR: words run together, letters misread, broken brackets, Turco's comments. Turco's note numbers removed.
- Units: the title page (Tit), the preface by paragraph (Praef.1–5, unnumbered in the print), the mottos (Mot), Libri I–III by chapter and section (II.4.3). 216 units.
- 1742 readings (`layers/changes-1745.json`): 883 items from Turco's marks: added in 1745 451, changed 330, dropped 102; the 432 1742 readings stand struck through where 1745 drops them.
- English layer: *A Short Introduction to Moral Philosophy* (Glasgow 1747), the 1747 reading of Turco's text, aligned by sentence length (`tools/transcription/en_align_hut.py`): 215 units, 1,742 groups, 1,244 one to one; 110 notes. Turco's comments in the notes removed.
- Page links open the OLL PDF at the same page.
