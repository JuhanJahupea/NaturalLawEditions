# Changelog: bellarmine-de-laicis-1620

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): no first reading: the flags were set by tools/transcription/en_align_bel.py from the translator's notes; read by Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 4 flags read, 4 kept, 0 revised (type 0, severity 0, note only 0), 0 dropped. The layer had 4 flags and has 4.

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/bel_data.py`, `tools/transcription/bel_edition.py` and `tools/convert_bellarmine.py`.

- Base: *Disputationes de controversiis christianae fidei*, tom. II (Paris: Pierre Billaine, 1620), coll. 505–556. Rome copy, Google scan (archive.org bub_gb_ro9lq_bPMkEC). The text of Venice 1599 with the corrections Bellarmine printed in 1607 and 1608; the last text printed in his lifetime. It lacks the passages he added by hand in 1608, which the posthumous editions print (`provenance/PLAN.md`).
- Transcription: 26 pages (52 columns) read from the images by Claude Sonnet; Claude Opus read all of them again: 452 corrections, 87 of them letters lost at the cut edge of the scan, supplied from the first edition (Ingolstadt 1588). 34 marks of doubt remain (`texts/bellarmine-de-laicis-1620/README.md`).
- Reading text: long s as s; line-end hyphens joined; italics, accents, tildes and abbreviations as printed. The Hebrew of coll. 507–508, set left to right in the print, stands in Hebrew order.
- Units: chapters I–XXII, by the print's paragraphs (XIV.3 = chapter 14, paragraph 3; a paragraph under 300 characters joined to the next). 253 units.
- English layer: Stefania Tutino's translation (*On Temporal and Spiritual Authority*, Liberty Fund 2012), from the Online Library of Liberty, aligned by sentence within each unit (253 units, 650 groups, 347 one to one). Tutino translates the Vivès edition (Paris 1870–1874). Four passages of her English that Bellarmine added by hand in 1608 have no Latin here; they are flagged as additions (III.8, XI.11, XX.18, XXII.19). Her introduction and notes are left out.
- Reuse (`tools/transcription/suarez_shared.py lai`, every candidate read by Claude Sonnet in `suarez_merge.py`; 44 candidates, 39 kept): Aquinas, *Summa theologiae* 38 rows (3 match, 35 possible); Cicero 1.
- Divergences (`tools/transcription/suarez_div.py lai`): Claude Sonnet screened 65 units against the *Summa* (68 pairs): 26 follow, 2 partly, 1 diverges. Claude Opus kept 2, both partly. XV.2: the prince's authority is needed for offensive war only, against II-II q. 40 a. 1. XXII.18: the command to Peter to sheathe the sword forbids the sword under private authority, against q. 40 a. 2, which reads it as barring clerics from fighting.
- Glosses: English for 10 Greek and Hebrew passages (`tools/transcription/bel_glosses.py`).
- Incoming links: Suárez's *Defensio fidei* (1 row) and *De triplici virtute* (5), Grotius's *De iure belli ac pacis* (15), Bellarmine's *Tractatus* of 1610 (32). Each row links to the unit of *De laicis* it quotes.
