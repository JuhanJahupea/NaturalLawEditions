# Changelog: hutcheson-institutio-1745

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.2 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 7 rows labelled citation, in 7 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Grotius, *De iure belli ac pacis* (1646) 5 (a new table); Cumberland, *De legibus naturae* (1672) 1 (a new table); Cicero 1.
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.
- New source families in `edition.json`: Cumberland (Cu), Grotius (G).

## 1.1 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 114 flags read, 70 kept, 19 revised (type 6, severity 10, note only 3), 25 dropped (adequate 25). The layer had 114 flags and has 89.

## 1.0 (2026-12-15)

First version. Built by `tools/transcription/hut_data.py` and `tools/convert_hutcheson_institutio_1745.py`.

- Base: the second edition, Glasgow: Robert Foulis, 1745, in Luigi Turco's text (Liberty Fund, 2007), from the OLL PDF (title 2059). No scan of 1745 was found; the first edition (1742) survives as a layer (`provenance/PLAN.md`).
- Text: the PDF text. Greek it lost restored in 49 places, 45 of them read on the Dublin reprint of 1787 (`provenance/greek.json`). 54 corrections against the 1787 OCR: words run together, letters misread, broken brackets, Turco's comments. Turco's note numbers removed.
- Units: the title page (Tit), the preface by paragraph (Praef.1–5, unnumbered in the print), the mottos (Mot), Libri I–III by chapter and section (II.4.3). 216 units.
- 1742 readings (`layers/changes-1745.json`): 883 items from Turco's marks: added in 1745 451, changed 330, dropped 102; the 432 1742 readings stand struck through where 1745 drops them.
- English layer: *A Short Introduction to Moral Philosophy* (Glasgow 1747), the 1747 reading of Turco's text, aligned by sentence length (`tools/transcription/en_align_hut.py`): 215 units, 1,742 groups, 1,244 one to one; 110 notes. Turco's comments in the notes removed.
- Page links open the OLL PDF at the same page.
- Reuse tables, Latin against Latin (`tools/transcription/hut_shared.py`, `hut_merge.py`): Cicero 47 rows (44 match, 3 possible; most of them quotations Hutcheson marks with quotation marks, from *De officiis*, *De finibus* and the *Tusculans*); Carmichael's own words 17 rows (Supplementa II–IV, the observations); Pufendorf, *De officio* 4. Claude Sonnet read all 92 candidates and dropped 24.
- Divergences: 32 in 26 sections (diverges 12, partly 20; severity 3: 3, 2: 20, 1: 9). From *De officio* 25: the source of moral knowledge (I.1.10), the husband's authority (III.1.5), the children of servants (III.3.1), the punishment of corporate bodies (III.8.10), the declaration of war (III.9.1) among them. From Carmichael 7: promises extorted by unjust force (II.9.9) among them. Claude Sonnet screened 220 pairs on 80 sections; Claude Opus read the 39 flagged and kept 32 (`tools/transcription/hut_div.py`).
- Glosses: English for 50 Greek passages, Claude Sonnet (`tools/transcription/jbp_gloss.py --ed hutcheson-institutio-1745`).
- Translation flags: 114 in 82 units (shift 35, terminology 28, addition 20, omission 18, mistranslation 10, false friend 3; severity 2: 25, 1: 89), Claude Sonnet (`tools/transcription/en_flags.py`, `TRANSLATE_CHECK_PROMPT_HUT.md`). Example: II.6.3, where "quinquennio primo aut decennio" becomes "ten or twelve years".
