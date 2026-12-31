# Changelog: mackintosh-discourse-1799

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.3 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 2 rows labelled citation, in 1 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Vattel, *Le droit des gens* (1773) 1 (a new table); the Digest 1.
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.
- New source families in `edition.json`: Vattel (V).

## 1.2 (2026-12-30)

Built by `tools/transcription/mvg_data.py`, `mvg_1800.py`, `mvg_edition.py`, `mkw_1846.py`, `mvg_reuse.py` and `tools/convert_mackintosh.py`.

- Layer "1846 Works", new: the *Miscellaneous Works* (1846), edited by Mackintosh's son, against this text. 114 items (66 changed, 27 dropped, 20 added, 1 note added): the son's changes of wording, the references he moves into notes or rewrites, and the words and sentences he leaves out. Found by a collation of Winch's keyed text of 1846 with this text, by script (`tools/transcription/mkw_1846.py`). The OCR of the 1846 scan confirms 94 items. The 22 places it does not settle were read on the page images by Claude Opus, and a sample of 19 confirmed items checked the same way, none wrong. Not compared: spelling, word division, capitals, punctuation, accents, italics and paragraphs, the editor's notes of 1846, and the extracts from the lectures, which the Works do not print.
- Text: D.13 reads "If learning in this progress towards", as both copies of 1799 print it (read by Claude Opus); the keyed reprint of 1828 has "If this progress of learning towards". Corrections now 116.
- Layer "1800 edition": the D.13 change is left out, since 1799 reads as 1800: 190 changes of wording. The punctuation of the two notes at the foot of p. 37 and the semicolon after "Shipley's Works" were read on the film by Claude Opus, as the layer has them.

## 1.1 (2026-12-24)

Built by `tools/transcription/mvg_data.py`, `mvg_1800.py`, `mvg_edition.py`, `mvg_reuse.py` and `tools/convert_mackintosh.py`.

- Layer "1800 edition", new: the third edition (1800) against this text, read on the page images of the ECCO film (`tools/transcription/mvg_ds1800.py`, `mvg_1800.py`). Every page read by Claude Sonnet against the 1799 text. Each change confirmed where both OCRs of the film read the 1800 words at its place (110), or else checked by Claude Opus on a crop of its lines (81). 191 changes of wording in 175 items (131 changed, 18 added, 26 dropped), and 17 additions (13 notes, 4 passages), given as 1800 prints them, with Mackintosh's references and the Greek of the note on Aristotle. They replace the 15 additions in Winch's wording. Spelling, punctuation, capitals and paragraphs are not listed, nor a misprint of 1800 that leaves the wording as it was ("scarce to to be perceived").
- Text: "mangent leur prisonniers" (D.42), as both copies of 1799 print it (read by Claude Opus); 1800 reads the same. Corrections now 115.
- Reuse: the Montesquieu rows give the page of the Geneva text of 1749 ("Liv. I ch. 3, p. 5") and link to it.

## 1.0 (2026-12-23)

First version. Built by `tools/transcription/mvg_data.py`, `mvg_variants.py`, `mvg_edition.py` and `tools/convert_mackintosh.py`.

- Base: London 1799, the second edition. Liberty Fund (2006) prints Winch's text of the *Miscellaneous Works* (1846), which the son revised; the third edition (1800) rewords the second. The text here is the keyed reprint of 1828 (Project Gutenberg 29372), which follows 1799, corrected at 112 places where both copies of 1799 agree against it, each read on the page images, and at 2 more found by the slips reading. One of four editions of the volume (`provenance/PLAN.md`).
- Pages: the second edition's, each leaf of the Queen's University copy (archive.org `cihm_46536`) placed by its first words. The extracts from the lectures: Winch's text of the *Memoirs* (1836), with their pages.
- QC: the text against the OCR of two copies of 1799 and against Winch, word by word (`tools/transcription/mvg_qc.py`). Two readings of the whole text for slips (Claude Sonnet, then Claude Opus), each proposal checked on the page images.
- Units: the title page of 1799, the Discourse and the extracts from the lectures, by paragraph. A paragraph under 300 characters joins the next. 60 units; 33 notes.
- Layer "1800 edition": 15 notes and passages that the third edition adds, as Winch quotes them, each on its place in the text. The rewording of 1800 is not recorded.
- Reuse (`tools/transcription/mvg_reuse.py`): 61 candidates read; 16 kept. Cicero 9, the Digest 2, Montesquieu's *De l'esprit des loix* 3, Burke's *Reflections* 2.
- Glosses: 30 English translations of the Latin (22), French (6) and Greek (2) (Claude Sonnet).
