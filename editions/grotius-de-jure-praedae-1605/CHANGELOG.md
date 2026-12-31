# Changelog: grotius-de-jure-praedae-1605

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.4 (2026-12-31)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 1 more row labelled citation, in 1 unit, from the citations whose first reading was unsure. Claude Opus read it again at the place the resolver gives now and found that the unit holds the point. The method is that of 1.3; the other citation rows of 1.3 stay as they were.
- By table: the Institutes 1.

## 1.3 (2026-12-30)

- Citation rows (`passes/additions.json`, step CG; `tools/transcription/cg_rows.py`): 13 rows labelled citation, in 13 units. Each is a place the edition names in another text of the collection, read against the cited unit and found to hold the point.
- By table: Aquinas, *Summa theologiae* 9 (a new table); the Digest 2; Seneca 1; the Institutes 1 (a new table).
- Method: the citations were found and resolved by script (`tools/transcription/cg_extract.py`, `cg_targets.py`, `cg_sources.py`). Claude Sonnet read each against the citing passage and the cited unit; Claude Opus read a third of them again, and the cases Claude Sonnet called unsure (`CG_CHECK_PROMPT.md`, `CG_CHECK_PROMPT_R2.md`, `CG_CHECK_PROMPT_FULL.md`). A row stands only where the last reading found that the unit holds the point. `passage` is the reader's citing passage, found in the unit (in the note of the citation, or in the text it is called from); `source` is the reader's words from the cited unit. `toUnit`, for a table against an edition, is the cited unit.
- Left out: a citation whose place a row of the table already holds, and a second citation of the same place in the same part of a unit.
- New source families in `edition.json`: Aquinas (T).

## 1.2 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 77 flags read, 40 kept, 21 revised (type 7, severity 12, note only 2), 16 dropped (adequate 14, slip 1, misquote 1). The layer had 77 flags and has 61.

## 1.1 (2026-12-16)

- Reuse tables against Cicero and Seneca (Perseus Digital Library; The Latin Library) and Justinian's Digest and Codex (The Latin Library, cut by lex by `tools/transcription/justinian_sources.py`): 128 rows (Cicero 47, Seneca 48, Digest 30, Codex 3; 125 match, 3 possible). Shared word runs gave 152 rows and stems near Grotius's citations 2 more. Claude Sonnet read every row: 125 kept, 3 weak, 26 dropped (`tools/transcription/praedae_shared.py`, `praedae_merge.py`, `LEAN_CHECK_PROMPT_PRAEDAE.md`). The one Institutes row was dropped.
- Incoming links: *Mare liberum* (136 rows) and *De iure belli ac pacis* (268 rows) now have tables against this edition; the viewer shows them as "reused in".
- Divergences: none in this edition. Its rows are quotations of authorities Grotius cites in support. Grotius's later departures from it stand in the divergence layer of *De iure belli ac pacis* (1.2).
- English realigned (`tools/transcription/en_align_praedae.py`): lines of verse and of block quotations, which the PDF sets as paragraphs, are joined to the sentence they belong to; unit boundaries and sentence groups now count shared names, numbers and Greek words as well as length. 320 units, 3,093 groups, 2,059 one to one. Units whose Latin names share more with a neighbour's English than with their own: 12 before, 5 after.
- Translation flags: 77 in 59 units (mistranslation 34, terminology 19, shift 9, false friend 6, addition 6, omission 3; severity 2: 22), read by Claude Sonnet (`tools/transcription/TRANSLATE_CHECK_PROMPT_PRAEDAE.md`). Examples: XIII.11, "ne longissimi quidem temporis exceptione" (not even by the plea of the longest time) as "not even the exceptional conditions"; VIII.34, "ex tacito civitatum consensu" (of states) as "of the citizens".
- Glosses: English for 256 Greek passages (`tools/transcription/jbp_gloss.py --ed`, `GLOSS_PROMPT_PRAEDAE.md`); 88 name their source where Grotius names it, 11 carry a note on the reading.

## 1.0 (2026-12-16)

First version. Built by `tools/transcription/ham68_data.py` and `tools/convert_grotius_de_jure_praedae_1605.py`.

- Base: H. G. Hamaker's edition of the manuscript (The Hague: Nijhoff, 1868), the only printing of the whole Latin text; the Internet Archive copy HugonisGrotiiDeJurePraedaeCommentariusByH.G.Hamaker. The manuscript (Leiden University Library, BPL 917) is not transcribed (`provenance/PLAN.md`).
- Transcription: 359 pages read from the images by Claude Sonnet; Claude Opus read 101 of them again (the pages with most Greek, most unknown words, marks of doubt) and made 96 corrections (`texts/grotius-de-jure-praedae-1605/README.md`). Hamaker's errata (p. XII) are applied in 15 places. His own notes, set in square brackets, are left out with their calls (44); his brackets inside Grotius's notes are removed.
- Units: Capita I–XV by Hamaker's paragraphs, split again where one of Grotius's divisional side notes (Regula, Lex, Articulus, Pars, Conclusio, Corollarium, Problema and the like) stands beside a new sentence, and, in 77 places, where a paragraph of more than 6,000 characters meets a paragraph start of the English of 2006. Ids are chapter and number: II.10 = Caput II, ¶ 10. The numbers are the edition's, not Hamaker's (he prints none). Grotius's list of the documents to be appended (p. 345) is the unit Doc; Hamaker's Documenta are left out. 322 units.
- Seven of Grotius's notes have no call in the print (scans 52, 53, 71 (2), 257, 296); they stand with the unit that holds the last line of their page. On scan 257 the note printed "2" answers the call 3.
- Page links open the same page of the Internet Archive copy.
- English layer: Gwladys L. Williams's translation, revised by Martine Julia van Ittersum (*Commentary on the Law of Prize and Booty*, Liberty Fund, 2006), from the text of Liberty Fund's PDF (`tools/transcription/en_extract_praedae.py`). Each chapter is aligned with the Latin by sentence length, the English divided among the units, and each unit aligned again (`en_align_praedae.py`): 320 units, 3,103 groups, 1,947 of them one sentence to one. Without English: II.4 and II.9, short units whose Latin is translated inside one English sentence with the unit before or after. The editors' folio marks, side labels, notes and introduction are left out.
