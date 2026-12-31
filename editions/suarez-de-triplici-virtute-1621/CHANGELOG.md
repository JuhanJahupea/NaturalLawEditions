# Changelog: suarez-de-triplici-virtute-1621

Versions are MAJOR.MINOR. MAJOR goes up when a unit id is retired or takes a new meaning. MINOR goes up for any other change to the text, its layers or its reuse tables. Unit ids are the stable part of a citation. A retired id gets an entry in `aliases` in `edition.json`, and the viewer resolves it.

## 1.5 (2026-12-31)

- Reuse table against Bellarmine's *De laicis* (`reuse/suarez-de-triplici-virtute-1621__bellarmine-de-laicis-1620.json`) and its pass (`passes/bellarmine-de-laicis-1620.json`): rows 9001 (XIII.1.4, Matthew 5:39) and 9004 (XIII.7.2, Luke 3:14) set from match to possible, label commonplace, confidence 0.4. Claude Sonnet read the match rows of the tables against the Bellarmine editions (`tools/transcription/bel_j25.py rows`, prompt `tools/transcription/READ_ROWS_PROMPT_BEL.md`): these two share only a verse of Scripture with *De laicis*. Each row's `review.edit` says so. The rows stay in the table. The other two match rows of this table are kept as they were. The table against the *Tractatus* (4 rows, all possible) was not read and does not change.

## 1.4 (2026-12-24)

- Translation flags read a second time (`layers/english.json`): first reading Claude Sonnet, second Claude Opus (`tools/transcription/flags_second.py`, prompt `tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of 46 flags read, 38 kept, 6 revised (type 2, severity 4, note only 0), 2 dropped (adequate 2). The layer had 46 flags and has 44.

## 1.3 (2026-12-23)

- New units XIII.4.0 and XIII.6.0: the paragraphs that sections XIII.4 and XIII.6 print before § 1 ("Fuit error Gentilium", with its side note citing Molina; "Distinguenda sunt tria genera personarum"). `tools/transcription/suarez_data.py` left out text before the first § of a section. It now makes it the unit `<section>.0`, unnumbered. No other section of the three editions has such text. 166 units. No unit id changes, and the other units' text does not change: every reuse row, divergence and gloss still matches its passage.
- English layer (`layers/english.json`, new): the Carnegie translation (1944) as Liberty Fund prints it, ed. Thomas Pink (2015); source and method as in the *De legibus* changelog (1.2). 165 of 166 units with English: Lect.3 has none, since the translation leaves out the last paragraph of Álvarez's address. 907 groups (523 one to one); 315 subheadings and Suárez's own 15 notes (marked "*") as the units' notes. Left out: 123 notes of the translators and of Pink, 243 bracketed references and 13 gap marks. Kept, in their brackets: 354 words the translators supply.
- Translation flags: 46 in 39 units (mistranslation 30, shift 12, terminology 3, omission 1; severity 1: 15, 2: 29, 3: 2; severity 1: worth knowing; 2: changes the sense of the sentence; 3: changes the doctrine or an argument). Readers and method as in the *De legibus* changelog. XIII.4.0 and XIII.6.0 came after the batches; Claude Opus read them with the same prompt and found nothing to flag. Machine judgements, not checked by hand.
- The reuse tables do not change.

## 1.2 (2026-12-22)

- Reuse tables against Bellarmine (`tools/transcription/suarez_shared.py trvb`, every candidate read by Claude Sonnet in `suarez_merge.py`; 10 candidates, 9 kept): *De laicis* (Paris 1620) 5 rows (4 match, 1 possible); the *Tractatus de potestate summi pontificis* (1610) 4 (possible). Each row links to the unit of the Bellarmine edition it comes from.

## 1.1 (2026-12-19)

- Reuse tables, Latin against Latin (`tools/transcription/suarez_shared.py`, `suarez_merge.py`): 33 candidates read by Claude Sonnet; 21 rows. Aquinas, *Summa theologiae*: 10 (1 match). *De legibus* 1612: 6. *Defensio fidei* 1613: 4. Cicero: 1. Aquinas: Aquinas, *Summa theologiae* I-II qq. 90–97 and II-II qq. 1–16, 34–43, 57–60, Leonine text from the Corpus Thomisticum (`tools/transcription/aquinas_sources.py`, 1,575 segments, one per objection, sed contra, response and reply).
- Divergences from Aquinas (`layers/divergences.json`): 8 (2 diverges, 6 partly). Claude Sonnet screened 157 units against Aquinas and Suárez's two earlier works; Claude Opus read the 13 it flagged. None against Suárez's earlier works.
- Glosses (`layers/glosses.json`): ἐκδικοῦντες (XIII.1.4), μονομαχία (XIII.9.1).
- English layer and translation flags: not yet (the OLL PDF of *Selections from Three Works*).

## 1.0 (2026-12-18)

First version. Built by `tools/transcription/suarez_data.py TRV21` and `tools/convert_suarez_de_triplici_virtute_1621.py` (shared code in `tools/suarez_convert.py`).

- Base: Lyon: Jacques Cardon and Pierre Cavellat, 1621, Boston College copy (archive.org rpfranciscisuare00suar_6). Carnegie translated the Coimbra print of the same year; its one scan found (Universidad de Granada) could not be reached (`provenance/PLAN.md`).
- Transcription: 41 pages read by Claude Sonnet; Claude Opus read 13 again and made 48 corrections and replaced 7 margins (`texts/suarez-de-triplici-virtute-1621/README.md`).
- Units: the title page (Tit), the dedication (Ded.1), Álvarez to the readers (Lect.1–3), De fide disputation XVIII (its introduction XVIII.0.n and sections 1–6), "Benevolo lectori" (BL.1), De charitate disputation XIII, De bello (XIII.0.n and sections 1–9; "Sectio ultima" is section 9, as Carnegie numbers it). 164 units, median 1,368 characters, longest 2,986.
- Reading text: long s as s; line-end hyphens joined; a word the print breaks at a line end without a hyphen is joined where the whole is a word of the three transcriptions and a part is not, or where both parts are words, the whole occurs three times and the two never stand side by side within a line; a space after commas, colons and semicolons; tildes, accents, ligatures, e caudata, q́ and "q;" as printed.
- The §§ of a chapter are numbered in order, as Carnegie numbers them ("The Latin text incorrectly has '34'"). Where the print's number differs, or the print leaves the paragraph unnumbered, the unit's margin opens with "[printed § n]" or "[printed without number]".
- English layer: not yet. It waits for the Online Library of Liberty PDF of *Selections from Three Works* (OLL answers 403 to this session).
