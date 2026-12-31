# Changelog: fordyce-elements-1754

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.1 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 1 rows labelled citation, in 1 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Hutcheson, *Philosophiae moralis institutio compendiaria* (1745) 1 (a new table).
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.
- New source families in `edition.json`: Hutcheson (H).

## 1.0 (2026-12-22)

First version. Built by `tools/transcription/fd_data.py`, `tools/transcription/fd_edition.py` and `tools/convert_fordyce.py`.

- Base: London 1754 in Thomas Kennedy's text as Liberty Fund prints it (2003), from the Online Library of Liberty XML (title 886). Kennedy corrects printer's errors and keeps the spelling and Fordyce's quotation marks. His introduction, notes, bracketed additions and index are left out.
- The Greek epigraph of Book I (Plato, *Republic* X) is read from the print (Google copy, p. 3). Kennedy prints a shorter and different text.
- Page breaks: the XML has none. The 1754 breaks are placed by aligning the OCR of the Google copy with the text, page by page; four pages where that OCR fails are placed by the ECCO film.
- QC: the text against the OCR of both copies (`tools/transcription/tur_qc.py`, `tur_vote.py`): 0.859 of the words match. The places where both copies agree against the text, and those where one copy reads a word against it, were read on the images. Three are restored from the print: "drawing" (B1.4.3), "repel such are salutary" (B1.4.3), "practises" (B3.1.20).
- Units: the title page (Tit); Books I–III (B1–B3) by section and paragraph, Book I's preliminaries as section 0; the conclusion (Concl); *A brief Account of the Nature, Progress, and Origin of Philosophy* (Acc) and *A Few advices … Concerning Reading* (Adv) from the manuscript, in Kennedy's transcription, by Fordyce's numbered paragraphs. A paragraph under 300 characters joins the next. 296 units; 28 notes; 267 side-notes. Page links go to the Google copy on archive.org.
- Kennedy's angle brackets in the manuscript texts: the two words he supplies for the sense are kept; his dates, glosses and translations are left out (`provenance/PLAN.md`).
- Reuse (`tools/transcription/fd_reuse.py`): shared wording against every edition of the collection and the Latin of Cicero and Seneca, with a wider screen than Turnbull's (4-grams, runs of four words). 28 candidates read, none kept: set phrases and two verses of Scripture. No reuse table.
- Glosses: 39 English translations of the Greek and Latin (Claude Sonnet).
- No divergences and no English layer: the text is English.
