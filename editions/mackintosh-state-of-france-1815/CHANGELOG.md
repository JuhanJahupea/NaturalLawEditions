# Changelog: mackintosh-state-of-france-1815

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-30)

Built by `tools/transcription/mvg_data.py`, `mvg_edition.py`, `mkw_1846.py` and `tools/convert_mackintosh.py`.

- Layer "1846 Works", new: the *Miscellaneous Works* (1846), edited by Mackintosh's son, against this text. 44 items (14 changed, 20 dropped, 10 added). The 14 paragraphs 1846 leaves out are one item each: the extracts from Birkbeck and the comment on them (F.3 to F.9), and the end of the article (F.32 to F.38). Found by a collation of Winch's keyed text of 1846 with this text, by script (`tools/transcription/mkw_1846.py`). The OCR of the 1846 scan confirms every item. A sample of 9 items and both ends of the cuts were checked on the page images by Claude Opus, none wrong. Left out: a misprint of 1846 ("desposed", F.14) and a slip of Winch's ("then", F.29). Not compared: spelling, word division, capitals, punctuation, accents, italics and paragraphs, and the editor's note of 1846.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/mvg_data.py`, `mvg_collate.py`, `mvg_edition.py` and `tools/convert_mackintosh.py`.

- Base: the *Edinburgh Review* 24, no. 48 (February 1815), art. XIV, pp. 518 to 537, the stretch Liberty Fund prints (2006). Winch prints the text of the *Miscellaneous Works* (1846), which the son cut and restyled. The text here is Winch's, corrected to the Review at 174 places where both copies of the Review agree against it, or on the page images. The quotations from Birkbeck and Scott with the Review's two notes (pp. 519 to 522) and four clauses are put back. One of four editions of the volume (`editions/mackintosh-vindiciae-1791/provenance/PLAN.md`).
- Pages: the Review's, each leaf of the University of Toronto copy (archive.org `edinburghreviewo24londuoft`) placed by its first words.
- Units: by paragraph. A paragraph under 300 characters joins the next. 38 units; 2 notes.
- Reuse (`tools/transcription/mvg_reuse.py`): no candidate.
- Two readings of the whole text for slips (Claude Sonnet, then Claude Opus): 2 proposals, both rejected; the Review reads as the text.
- No Latin, French or Greek to gloss.
