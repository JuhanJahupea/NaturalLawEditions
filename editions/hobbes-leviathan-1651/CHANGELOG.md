# Changelog: hobbes-leviathan-1651

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.0 (2026-12-30)

First version. Built by `tools/transcription/hob_data.py`, `tools/transcription/hob_edition.py` and `tools/convert_hobbes.py`.

- Base: the first edition (London: for Andrew Crooke, 1651), the "Head" issue (Wing H2246), which the Oxford reprint of 1909 (the OLL text) follows (`provenance/PLAN.md`). Text: the EEBO-TCP keyed text (A43998, CC0) of the Yale copy.
- Checks: the OLL text of the 1909 reprint, and the OCR of two copies of the Head (the EEBO film; the Smithsonian copy on archive.org).
- Corrections from the OLL text, where it fits the letters the keyers read: 283 gaps, 55 stops, 83 line-end hyphens, 168 æ and œ for ae and oe.
- Errata: 35 of the 36 entries applied. The entry for p. 275 ("haven") was already corrected by the keyers.
- Readings on the scans: each place where the TCP text disagrees with the checks and neither settles it (199), read twice by Claude Sonnet on crops of the two copies, and by Claude Opus where the two readings differ or one is unsure (119): 126 changes, 64 places where the TCP text stands. At 7 places the two copies are in different press states; the reading of the copy the TCP keyed stands, and the other is listed in `provenance/PLAN.md`. The Greek the keyers left out (59), read by Claude Opus. The folded table of chapter 9, the contents and the engraved title page, read whole by Claude Opus (34 changes).
- Units: the engraved title page, the title page, the dedication, the contents, the Introduction, chapters 1-47 in four parts, A Review and Conclusion. A unit is a paragraph of the print; the table has a paragraph a box. 1289 units. 734 units carry margin notes.
- Pages: the printed page numbers; the front matter in brackets. 397 page breaks. Page links open the Smithsonian copy.
- Corrections layer: every change to the TCP text, with the TCP words (845 items).
- Reuse: Humane Nature (1684), the first part of the Elements of Law: 157 parallel rows in chapters 1-12 (36 close paraphrases, 44 loose paraphrases, 77 shared arguments), read by Claude Sonnet. The shared-wording screen found only Bible verses both quote. Cicero (6 rows) and Justinian's Institutes (1), where Hobbes names them and gives their words in English.
- Glosses: English translations of 126 Latin and Greek passages, by Claude Sonnet. Not checked by hand.
